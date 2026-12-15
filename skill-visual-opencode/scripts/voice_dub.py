"""Narração com a voz clonada do Daniel, usando o pipeline de C:\\Projetos\\ai-google-voice-clone.
Mesmo fluxo do projeto: Gemini TTS com a voz registrada -> ASR independente com timestamps
-> conferência do conteúdo -> limpeza de ruído medida nas pausas.
Uso (Python com google-genai): python voice_dub.py [s0,s1,...]
Saída: video/narration_daniel/sN.wav + sN.json ({duration, words:[{w,start,end}]}), no formato da narração TTS."""
import json, os, re, sys, wave
from difflib import SequenceMatcher
from pathlib import Path

VC = Path(os.environ.get('VOICE_CLONE_DIR', r'C:\Projetos\ai-google-voice-clone'))   # projeto da voz clonada
sys.path.insert(0, str(VC))
import config                                     # carrega o .env do projeto
from config import get_genai_client, DEFAULT_TTS_MODEL, NOISE_REDUCTION_DB, NOISE_FLOOR_DB, API_RETRY_ATTEMPTS
import audio_processor as audio
from continuous_dubber import write_response_audio, recognize
from speech_alignment import tokens
from retry_utils import retry_call, InvalidGeneration

BUILD = Path(__file__).resolve().parent
OUT = Path(os.environ.get('NARR_DIR', BUILD.parent / 'narration_daniel'))
OUT.mkdir(exist_ok=True)
cfg = json.load(open(os.environ.get('SCENES_JSON', BUILD / 'scenes.json'), encoding='utf-8'))
VOICE = os.getenv('GEMINI_VOICE_ID') or json.load(open(VC / 'voice_profile.json'))['voice_id']
# A grafia fonética {exibido|falado} foi feita para o edge-tts. Para a voz clonada (Gemini),
# nomes de produto ficam como escritos; siglas e comandos continuam soletrados.
KEEP_DISPLAY = {'Chrome'}

def parse(text):
    toks = []
    for m in re.finditer(r'\{([^}|]+)\|([^}]+)\}(\S*)|(\S+)', text):
        if m.group(1):
            tail = m.group(3) or ''
            disp, spk = m.group(1) + tail, m.group(2) + tail
            if m.group(1) in KEEP_DISPLAY:
                spk = disp
            toks.append((disp, spk))
        else:
            toks.append((m.group(4), m.group(4)))
    return toks

def synth(client, sid):
    toks = parse(cfg['scenes'][sid])
    spoken = ' '.join(s for _, s in toks)
    raw, clean = OUT / f'{sid}_raw.wav', OUT / f'{sid}.wav'

    def generate():
        response = client.models.generate_content(model=DEFAULT_TTS_MODEL,
            contents=[{'role': 'user', 'parts': [{'text': spoken, 'speech_metadata': {'style': config.TTS_STYLE}}]}],
            config={'response_modalities': ['AUDIO'],
                    'speech_config': {'voice_config': {'voice': VOICE}, 'language_code': 'pt-BR'},
                    'automatic_function_calling': {'disable': True}})
        pending = raw.with_suffix('.pending.wav')
        write_response_audio(response, pending)
        words = recognize(client, pending)
        # conferência do conteúdo (tolerante a números por extenso e siglas soletradas)
        exp = [t for _, s in toks for t in tokens(s)]
        obs = [t for w in words for t in tokens(w['word'])]
        sm = SequenceMatcher(None, exp, obs, autojunk=False)
        err = sum(max(b - a, d - c) for tag, a, b, c, d in sm.get_opcodes() if tag != 'equal')
        biggest = max([max(b - a, d - c) for tag, a, b, c, d in sm.get_opcodes() if tag != 'equal'] or [0])
        if err / max(1, len(exp)) > .15 or biggest >= 6:
            json.dump({'expected': spoken, 'words': words}, open(OUT / f'{sid}_rejected.json', 'w', encoding='utf-8'), ensure_ascii=False)
            raise InvalidGeneration(f'{sid}: áudio não confere com o roteiro (erro {err}/{len(exp)}, maior trecho {biggest}).')
        pending.replace(raw)
        return words, err, len(exp)

    words, err, n = retry_call(generate, f'Narração {sid} (voz {VOICE})', API_RETRY_ATTEMPTS)
    # limpeza de ruído como no projeto: perfil medido nas pausas reais
    pauses = [{'start': a['end'], 'end': b['start']} for a, b in zip(words, words[1:]) if b['start'] - a['end'] >= .28]
    audio.clean_audio_noise(raw, clean, noise_reduction_db=NOISE_REDUCTION_DB, noise_floor_db=NOISE_FLOOR_DB,
                            noise_intervals=pauses, diagnostics={})
    dur = audio.wav_duration(clean)

    # tempo de cada palavra do roteiro (grafia exibida) a partir do reconhecimento
    exp, owner = [], []
    for i, (_, s) in enumerate(toks):
        for t in tokens(s) or ['_']:
            exp.append(t); owner.append(i)
    obs, wown = [], []
    for j, w in enumerate(words):
        for t in tokens(w['word']):
            obs.append(t); wown.append(j)
    hit = {}
    sm = SequenceMatcher(None, exp, obs, autojunk=False)
    for tag, a, b, c, d in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and b - a == d - c):
            for k in range(b - a):
                hit.setdefault(owner[a + k], []).append(wown[c + k])
        elif tag == 'replace':                         # ex.: "zero ponto zero ponto dezesseis" x "0.0.16"
            for k in range(b - a):
                hit.setdefault(owner[a + k], []).extend(wown[c:d])
    out = []
    for i, (disp, _) in enumerate(toks):
        js = hit.get(i)
        if js:
            out.append({'w': disp, 'start': round(words[min(js)]['start'], 3), 'end': round(words[max(js)]['end'], 3)})
        else:
            out.append({'w': disp, 'start': None, 'end': None})
    # interpola palavras sem correspondência entre as vizinhas
    for i, o in enumerate(out):
        if o['start'] is None:
            prev = next((out[k]['end'] for k in range(i - 1, -1, -1) if out[k]['start'] is not None), 0.0)
            nxt = next((out[k]['start'] for k in range(i + 1, len(out)) if out[k]['start'] is not None), dur)
            o['start'], o['end'] = round(prev, 3), round(max(prev, nxt), 3)
    json.dump({'duration': dur, 'voice_id': VOICE, 'content_errors': f'{err}/{n}', 'words': out},
              open(OUT / f'{sid}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    return sid, dur, err, n, sum(1 for i in range(len(toks)) if i not in hit)

if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else list(cfg['scenes'])
    client = get_genai_client()
    print(f'voz: {VOICE}  modelo: {DEFAULT_TTS_MODEL}')
    for sid in only:
        s, d, e, n, miss = synth(client, sid)
        print(f'{s}: {d:6.1f}s  erros de conteúdo {e}/{n}  palavras interpoladas {miss}', flush=True)
