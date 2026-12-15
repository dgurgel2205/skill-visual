"""Cortes rápidos na narração: encurta as pausas (estilo YouTube) e remapeia o tempo das palavras.
Uso: python jumpcut.py <ffmpeg> <pasta da narração>
Entrada: sN.wav (ou sN.mp3) + sN.json  ->  Saída: sN_cut.wav + sN_cut.json
Processa todas as cenas sN encontradas na pasta, em ordem numérica."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

FF = sys.argv[1]
NAR = Path(sys.argv[2])                  # pasta com sN.json + sN.wav/mp3 (narration/ ou narration_daniel/)
SR = 44100
WIN = 0.01            # janela de análise (s)
THR_DB = -38.0        # abaixo disso é silêncio
MIN_SIL = 0.25        # pausas menores que isso ficam como estão
KEEP_SENT = 0.42      # pausa de fim de frase vira isso
KEEP_COMMA = 0.22     # pausa curta (vírgula) vira isso
HEAD, TAIL = 0.02, 0.08
FADE = 0.006

def load(mp3):
    raw = subprocess.run([FF, '-v', 'error', '-i', str(mp3), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

def silences(x):
    n = int(WIN * SR)
    m = len(x) // n
    rms = np.sqrt(np.mean(x[:m * n].reshape(m, n) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    quiet = db < THR_DB
    runs, i = [], 0
    while i < m:
        if quiet[i]:
            j = i
            while j < m and quiet[j]: j += 1
            runs.append((i * WIN, j * WIN)); i = j
        else:
            i += 1
    return runs

def process(sid):
    src = NAR / f'{sid}.wav' if (NAR / f'{sid}.wav').exists() else NAR / f'{sid}.mp3'
    x = load(src)
    dur = len(x) / SR
    keep = []          # trechos (a, b) do original que ficam
    cur = 0.0
    for a, b in silences(x):
        d = b - a
        if a <= 0.001:                              # silêncio inicial
            cur = max(0.0, b - HEAD); continue
        if b >= dur - 0.02:                         # silêncio final
            keep.append((cur, min(dur, a + TAIL))); cur = None; break
        if d < MIN_SIL: continue
        k = KEEP_SENT if d > 0.5 else KEEP_COMMA
        if d <= k: continue
        # mantém metade da pausa encolhida de cada lado do corte
        keep.append((cur, a + k / 2)); cur = b - k / 2
    if cur is not None: keep.append((cur, dur))
    # monta o áudio com micro-fades nas emendas
    f = int(FADE * SR); parts, tmap, t_new = [], [], 0.0
    for a, b in keep:
        seg = x[int(a * SR):int(b * SR)].copy()
        if len(seg) > 2 * f:
            seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        parts.append(seg); tmap.append((a, b, t_new)); t_new += len(seg) / SR
    y = np.concatenate(parts)
    def remap(t):
        for a, b, n in tmap:
            if t < a: return n                      # caiu num corte: cola no início do trecho seguinte
            if t <= b: return n + (t - a)
        return t_new
    meta = json.load(open(NAR / f'{sid}.json', encoding='utf-8'))
    words = [{'w': w['w'], 'start': round(remap(w['start']), 3), 'end': round(remap(w['end']), 3)} for w in meta['words']]
    wav = NAR / f'{sid}_cut.wav'
    subprocess.run([FF, '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', str(wav)],
                   input=(np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes(), check=True)
    json.dump({'duration': t_new, 'mp3': str(wav), 'words': words}, open(NAR / f'{sid}_cut.json', 'w', encoding='utf-8'), ensure_ascii=False)
    return sid, dur, t_new

tot0 = tot1 = 0
SIDS = sorted({p.stem for p in NAR.glob('s*.json') if re.fullmatch(r's\d+', p.stem)}, key=lambda x: int(x[1:]))
for sid in SIDS:
    s, a, b = process(sid); tot0 += a; tot1 += b
    print(f'{s}: {a:6.1f}s -> {b:6.1f}s  (-{a - b:4.1f}s)')
print(f'TOTAL: {tot0:.1f}s -> {tot1:.1f}s  (-{tot0 - tot1:.1f}s)')
