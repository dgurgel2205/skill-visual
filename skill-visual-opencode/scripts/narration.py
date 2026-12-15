"""Gera a narração (edge-tts) por cena e alinha cada palavra no tempo.
Uso: python narration.py <ffprobe> <saida_dir> [s2,s3,...]   (lê scenes.json ao lado deste script ou $SCENES_JSON)
Markup no texto: {exibido|falado} troca a grafia falada (TTS) mantendo a legenda."""
import asyncio, json, re, subprocess, sys, os
import edge_tts

FFPROBE, OUT = sys.argv[1], sys.argv[2]
cfg = json.load(open(os.environ.get('SCENES_JSON', os.path.join(os.path.dirname(__file__), 'scenes.json')), encoding='utf-8'))

def parse(text):
    """-> lista de (exibido, falado) por palavra; pontuação colada ao bloco {a|b} fica junto"""
    toks = []
    for m in re.finditer(r'\{([^}|]+)\|([^}]+)\}(\S*)|(\S+)', text):
        if m.group(1):
            tail = m.group(3) or ''
            toks.append((m.group(1) + tail, m.group(2) + tail))
        else:
            toks.append((m.group(4), m.group(4)))
    return toks

def alnum(s):
    return re.sub(r'[\W_]+', '', s.lower())

async def synth(name, text):
    toks = parse(text)
    spoken = ' '.join(t[1] for t in toks)
    com = edge_tts.Communicate(spoken, cfg['voice'], rate=cfg['rate'], pitch=cfg['pitch'], boundary='WordBoundary')
    mp3 = os.path.join(OUT, f'{name}.mp3')
    events = []
    with open(mp3, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                events.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
    dur = float(subprocess.check_output([FFPROBE, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3]).decode().strip())
    # alinha eventos -> tokens por contagem de caracteres alfanuméricos
    out, ei = [], 0
    for disp, spk in toks:
        need = max(1, len(alnum(spk)))
        got, st, en = 0, None, None
        while ei < len(events) and got < need:
            s, e, t = events[ei]
            if st is None: st = s
            en = e; got += len(alnum(t)); ei += 1
        if st is None:  # sem evento: estima
            st = out[-1]['end'] if out else 0.0; en = st + 0.2
        out.append({'w': disp, 'start': round(st, 3), 'end': round(en, 3)})
    json.dump({'duration': dur, 'words': out}, open(os.path.join(OUT, f'{name}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return name, dur, len(out), len(events)

async def main():
    only = sys.argv[3].split(',') if len(sys.argv) > 3 else None   # ex.: s2,s3,s5
    res = await asyncio.gather(*[synth(k, v) for k, v in cfg['scenes'].items() if not only or k in only])
    tot = 0
    for n, d, w, e in sorted(res):
        print(f'{n}: {d:6.1f}s  palavras={w} eventos={e}'); tot += d
    print(f'TOTAL fala: {tot:.1f}s = {tot/60:.2f} min')
asyncio.run(main())
