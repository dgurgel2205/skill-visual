"""Monta o vídeo OpenCode + Browse (v2).
Uso: python build.py <scratch_dir> [720|1080]
- narração: video/narration/sN_cut.wav + sN_cut.json (pausas encurtadas por jumpcut.py)
- tela:     0-conf.mp4 (sem a barra do navegador)
- zoom:     só onde ajuda (terminais). Zoom animado é renderizado quadro a quadro com
            precisão subpixel (PIL, caixa em float) -> sem tremor. Punch-in estático = corte seco.
- chips:    recortados do PNG de 1920x1080 e posicionados por shot (bl/br/tl/tr ou x,y)
Saída: video/preview-720p.mp4 + preview-720p-sem-trilha.mp4 (ou final-1080p*.mp4)"""
import json, math, os, re, subprocess, sys, wave, struct, random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

SP = Path(sys.argv[1])
RES = int(sys.argv[2]) if len(sys.argv) > 2 else 720
W, H = {320: (568, 320), 720: (1280, 720), 1080: (1920, 1080), 1440: (2560, 1440)}[RES]
K = W / 1920.0
FPS = 30
PROJ = Path(r'C:\Projetos\bcode')
SRC = PROJ / '0-conf.mp4'
SRC_END = 255.3
HI = RES > 1080                         # QHD: cartões e chips renderizados nativamente em 2560x1440
MOT = PROJ / 'assets' / 'motion' / ('final-1440' if HI else 'final')
CAP = PROJ / 'assets' / 'captures'
OVL = PROJ / 'video' / ('overlays-1440' if HI else 'overlays')
NAR = Path(os.environ.get('NARR_DIR', PROJ / 'video' / 'narration'))   # narration_daniel = voz clonada
SUF = f'preview-{RES}p' if RES < 1080 else f'final-{RES}p'
OUT = PROJ / 'video' / f'{SUF}.mp4'
OUT_NM = PROJ / 'video' / f'{SUF}-sem-trilha.mp4'
FF = str(SP / 'tools/node_modules/ffmpeg-static/ffmpeg.exe')
FP = str(SP / 'tools/node_modules/ffprobe-static/bin/win32/x64/ffprobe.exe')
WORK = SP / f'work{RES}v2'
WORK.mkdir(parents=True, exist_ok=True)
(WORK / 'fonts').mkdir(exist_ok=True)
(WORK / 'chips').mkdir(exist_ok=True)
sys.path.insert(0, str(SP / 'pylib'))
from PIL import Image

# pacing
TITLE_DUR = 2.6
CHAPTER_DUR = 1.2
NOFF = 0.45                             # respiro antes da fala de cada cena
TAIL = 0.35                             # respiro depois da fala
FIRST = CHAPTER_DUR - NOFF              # 'start' nominal do 1º shot após o cartão de capítulo
REC = (2560, 1440)                      # gravação sem a barra do navegador
NOBANNER = (0, 206, 2196, 1234)         # corta o banner "instalado no Microsoft Edge" (Web Store, fonte < 40 s)

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError('ffmpeg falhou:\n' + ' '.join(map(str, cmd))[:600] + '\n' + r.stderr[-1800:])
    return r

# ------------------------------------------------------------------ narração
def norm(s):
    return re.sub(r'[^\w]+', '', s.lower())

NARR = {}
for sid in ['s0', 's1', 's2', 's3', 's4', 's5', 's6', 's7']:
    NARR[sid] = json.load(open(NAR / f'{sid}_cut.json', encoding='utf-8'))

def tw(sid, phrase, nth=1, pre=0.06):
    """tempo (na narração) em que 'phrase' começa"""
    ws = [norm(w['w']) for w in NARR[sid]['words']]
    ps = [norm(p) for p in phrase.split()]
    seen = 0
    for i in range(len(ws) - len(ps) + 1):
        if ws[i:i + len(ps)] == ps:
            seen += 1
            if seen == nth:
                return max(0.0, NARR[sid]['words'][i]['start'] - pre)
    raise KeyError(f'{sid}: frase não encontrada: {phrase}')

# ------------------------------------------------------------------ ativos preparados
def prep_assets():
    bg = WORK / 'bg.png'
    run([FF, '-y', '-f', 'lavfi', '-i', 'color=c=0x0c0c0c:s=1920x1080', '-vf', 'drawgrid=x=60:y=60:w=120:h=120:t=1:c=0x1a1a1a', '-frames:v', '1', str(bg)])
    def comp(name, src, box_w, box_h, x=None):
        out = WORK / f'comp_{name}.png'
        X = f'{x}' if x is not None else '(W-w)/2'
        bx = f'{x - 1}' if x is not None else f'(iw-{box_w})/2-1'
        run([FF, '-y', '-i', str(bg), '-i', str(src), '-filter_complex',
             f'[1:v]scale={box_w}:{box_h}:flags=lanczos[i];[0:v][i]overlay=x={X}:y=(H-h)/2,'
             f'drawbox=x={bx}:y=(ih-{box_h})/2-1:w={box_w+2}:h={box_h+2}:color=0x2e2e2e:t=1',
             '-frames:v', '1', str(out)])
    comp('feed_top_r', CAP / 'x-feed-top.png', 828, 1024, x=1920 - 828 - 160)   # deixa a esquerda livre p/ o lower third
    comp('feed_02', CAP / 'x-feed-02.png', 828, 1024)
    comp('feed_04', CAP / 'x-feed-04.png', 828, 1024)
    comp('tweet', CAP / 'x-tweet-opencode.png', 1160, 899)

def chip(name):
    """recorta o chip (alpha bbox) do PNG 1920x1080 -> (png, w, h) em coordenadas 1920"""
    out = WORK / 'chips' / f'{name}.png'
    im = Image.open(OVL / f'{name}.png').convert('RGBA')
    s = im.size[0] / 1920.0                  # PNG renderizado em escala maior (QHD)
    bb = im.getchannel('A').getbbox()
    c = im.crop(bb)
    if not out.exists():
        c.save(out)
    return out, c.size[0] / s, c.size[1] / s

FRAMES = {}
def grab(t):
    key = f'{t:.2f}'.replace('.', '_')
    out = WORK / f'frame_{key}.png'
    if not out.exists():
        run([FF, '-y', '-ss', str(t), '-i', str(SRC), '-frames:v', '1', '-vf', 'crop=2560:1440:0:110', str(out)])
    return out

# ------------------------------------------------------------------ overlays
MARGIN = 64
def ovc(name, t0, t1=99, pos='bl'):
    """chip posicionado. pos: bl | br | tl | tr | (x, y) em coords 1920x1080"""
    return dict(kind='chip', name=name, t0=t0, t1=t1, pos=pos)

def ovf(path, t0, t1=99, dx=0, dy=0):
    """overlay de quadro inteiro (hook, lower thirds), deslocado por dx, dy"""
    return dict(kind='full', png=Path(path), t0=t0, t1=t1, dx=dx, dy=dy)

def chip_xy(pos, w, h):
    if isinstance(pos, tuple): return pos
    x = MARGIN if pos[1] == 'l' else 1920 - MARGIN - w
    y = MARGIN if pos[0] == 't' else 1080 - MARGIN - h
    return x, y

# ------------------------------------------------------------------ zoom
def smoother(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)

def zoom_box(z, t, region):
    """caixa (x0, y0, x1, y1) em pixels da fonte, em float, no tempo t do shot"""
    rx, ry, rw, rh = region
    if z.get('static'):
        e = 1.0
    else:
        e = smoother((t - z['t0']) / z['d0'])
    Z = math.exp(e * math.log(z['z']))
    px = rx + z['cx'] / 1920.0 * rw
    py = ry + z['cy'] / 1080.0 * rh
    cx = rx + rw / 2 + (px - (rx + rw / 2)) * e
    cy = ry + rh / 2 + (py - (ry + rh / 2)) * e
    bw, bh = rw / Z, rh / Z
    x0 = min(max(cx - bw / 2, rx), rx + rw - bw)
    y0 = min(max(cy - bh / 2, ry), ry + rh - bh)
    return x0, y0, x0 + bw, y0 + bh

# ------------------------------------------------------------------ renderização de um shot
def overlay_graph(sh, dur, first_input):
    ins, parts, last = [], [], 'b0'
    k = first_input
    for o in sh.get('overlays', []):
        t0 = max(0.0, o['t0']); t1 = min(dur, o['t1'])
        if t1 - t0 < 0.3: continue
        if o['kind'] == 'chip':
            png, w, h = chip(o['name'])
            x, y = chip_xy(o['pos'], w, h)
            ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', str(png)]
            parts.append(f"[{k}:v]scale={max(2, round(w*K))}:{max(2, round(h*K))}:flags=lanczos,format=rgba,"
                         f"fade=t=in:st={t0:.3f}:d=0.15:alpha=1,fade=t=out:st={max(t0, t1 - 0.15):.3f}:d=0.15:alpha=1[o{k}]")
            parts.append(f"[{last}][o{k}]overlay=x={x*K:.0f}:y={y*K:.0f}:format=auto[b{k}]")
        else:
            ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', str(o['png'])]
            parts.append(f"[{k}:v]scale={W}:{H},format=rgba,fade=t=in:st={t0:.3f}:d=0.18:alpha=1,fade=t=out:st={max(t0, t1 - 0.18):.3f}:d=0.18:alpha=1[o{k}]")
            parts.append(f"[{last}][o{k}]overlay=x={o['dx']*K:.0f}:y={o['dy']*K:.0f}:format=auto[b{k}]")
        last = f'b{k}'; k += 1
    # destaques (caixa azul) em cartões estáticos
    for (x, y, w, h, t0, t1) in sh.get('hl', []):
        t1 = min(dur, t1)
        parts.append(f"[{last}]drawbox=x={x*K:.0f}:y={y*K:.0f}:w={w*K:.0f}:h={h*K:.0f}:color=0x5c9cf5:t={max(2, round(5*K))}:"
                     f"enable='between(t,{t0:.3f},{t1:.3f})'[h{k}]")
        last = f'h{k}'; k += 1
    return ins, parts, last

ENC = ['-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium' if HI else 'veryfast', '-crf', '16' if HI else '18', '-pix_fmt', 'yuv420p', '-an']

def src_pre(sh):
    a, _ = sh['src']; sp = sh['speed']
    return (['-ss', f'{a:.3f}', '-t', f"{sh['dur'] * sp + 1:.3f}", '-i', str(SRC)],
            f"setpts=(PTS-STARTPTS)/{sp:.4f},tpad=stop_mode=clone:stop_duration=3,fps={FPS},crop=2560:1440:0:110")

def render_shot(i, sh):
    out = WORK / f'shot_{i:03d}.mp4'
    dur = sh['dur']
    n = max(2, round(dur * FPS))
    zm = sh.get('zoom')
    animated = zm is not None and not zm.get('static')
    gfile = WORK / f'shot_{i:03d}.txt'
    if sh['kind'] == 'vid':
        region = sh.get('region', (0, 0) + REC)
    else:
        iw, ih = Image.open(sh['png']).size
        region = (0, 0, iw, ih)

    if not animated:
        # base em ffmpeg: recorte fixo (região ou punch-in) + escala. Nada se move -> nada treme.
        x0, y0, x1, y1 = zoom_box(zm, 0, region) if zm else (region[0], region[1], region[0] + region[2], region[1] + region[3])
        cw, ch = int(round(x1 - x0)), int(round(y1 - y0))
        crop = f"crop={cw}:{ch}:{int(round(x0))}:{int(round(y0))},scale={W}:{H}:flags=lanczos"
        if sh['kind'] == 'vid':
            ins, pre = src_pre(sh)
            base = f"[0:v]{pre},{crop},format=yuv420p[b0]"
        else:
            ins = ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', str(sh['png'])]
            base = f"[0:v]{crop},format=yuv420p[b0]"
        oins, parts, last = overlay_graph(sh, dur, 1)
        gfile.write_text(';'.join([base] + parts + [f'[{last}]null[vout]']), encoding='utf-8')
        run([FF, '-y', *ins, *oins, '-filter_complex_script', str(gfile), '-map', '[vout]', '-frames:v', str(n), *ENC, str(out)])
        return out

    # zoom animado: quadro a quadro em Python, caixa em float (subpixel) + reamostragem bicúbica
    oins, parts, last = overlay_graph(sh, dur, 1)
    gfile.write_text(';'.join(['[0:v]format=yuv420p[b0]'] + parts + [f'[{last}]null[vout]']), encoding='utf-8')
    elog = open(WORK / f'shot_{i:03d}.log', 'w+b')        # stderr em arquivo (pipe enche e trava o ffmpeg)
    enc = subprocess.Popen([FF, '-y', '-nostats', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            *oins, '-filter_complex_script', str(gfile), '-map', '[vout]', '-frames:v', str(n), *ENC, str(out)],
                           stdin=subprocess.PIPE, stderr=elog)
    dec = None
    try:
        if sh['kind'] == 'vid':
            ins, pre = src_pre(sh)
            dec = subprocess.Popen([FF, '-v', 'error', *ins, '-vf', pre, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                   stdout=subprocess.PIPE)
            fsz = REC[0] * REC[1] * 3
        else:
            still = Image.open(sh['png']).convert('RGB')
        frame = None
        for f in range(n):
            if sh['kind'] == 'vid':
                buf = dec.stdout.read(fsz)
                if len(buf) == fsz:
                    frame = Image.frombuffer('RGB', REC, buf, 'raw', 'RGB', 0, 1)
                src_im = frame
            else:
                src_im = still
            box = zoom_box(zm, f / FPS, region)
            enc.stdin.write(src_im.resize((W, H), Image.BICUBIC, box=box).tobytes())
        enc.stdin.close()
        if enc.wait() != 0:
            elog.seek(0)
            raise RuntimeError('encoder falhou: ' + elog.read().decode(errors='replace')[-1500:])
    finally:
        elog.close()
        if dec:
            dec.stdout.close(); dec.wait()
    return out

# ------------------------------------------------------------------ definição das cenas
P = lambda n: OVL / f'{n}.png'
M = lambda n: MOT / f'{n}.png'
DOCS = CAP / 'docs-dark-viewport.png'
# caixas dos itens do cartão "O que o Browse faz" (features.png, coords 1920)
FEAT = {1: (104, 352, 420, 210), 2: (536, 352, 420, 210), 3: (968, 352, 420, 210), 4: (1400, 352, 420, 210),
        5: (104, 604, 420, 236), 6: (536, 604, 420, 236), 7: (968, 604, 420, 236), 8: (1400, 604, 420, 236)}
def hl(n, t0, t1=99):
    x, y, w, h = FEAT[n]
    return (x, y, w, h, t0, t1)
LT_DOCS_TOP = dict(dx=-56, dy=-507)     # lower third da documentação sobe para a coluna lateral (livre)

def scene_defs():
    A = lambda sid, ph, nth=1: tw(sid, ph, nth)
    S = []
    # ---------------- S0: gancho
    s0 = 's0'
    S.append(dict(id=s0, chapter=None, narr_off=0.12, tail=0.3, shots=[
        dict(start=-0.12, kind='vid', src=(136, 147), ov=[ovf(P('hook1'), 0.15, 3.0)]),
        dict(start=A(s0, 'o seu mesmo'), kind='vid', src=(16, 30), region=NOBANNER),
        dict(start=A(s0, 'eu pedi pra ela'), kind='vid', src=(120.4, 127.3), speed=1.0,
             zoom=dict(z=2.0, cx=1165, cy=545, t0=0.15, d0=1.1),
             ov=[ovf(P('hook2'), A(s0, 'e ela fez') - A(s0, 'eu pedi pra ela'), A(s0, 'enquanto eu só') - A(s0, 'eu pedi pra ela'), 0, 330)]),
        dict(start=A(s0, 'isso é o opencode'), kind='still', png=DOCS),
        dict(start=A(s0, 'neste vídeo'), kind='vid', src=(62, 74)),
        dict(start=A(s0, 'fica até o final'), kind='vid', src=(226, 250),
             ov=[ovc('tag-err', A(s0, 'dá erro') - A(s0, 'fica até o final'), 99, 'tl')]),
    ]))
    S.append(dict(id='title', card='title', dur=TITLE_DUR))
    # ---------------- S1: anúncio
    s1 = 's1'
    S.append(dict(id=s1, chapter='chapter-01', narr_off=NOFF, tail=TAIL, shots=[
        dict(start=FIRST, kind='still', png=WORK / 'comp_tweet.png', zoom=dict(z=1.12, cx=960, cy=420, t0=0.0, d0=11.0)),
        dict(start=A(s1, 'e o post explodiu'), kind='still', png=M('xcard'),
             zoom=dict(z=1.06, cx=960, cy=540, t0=0.0, d0=3.5)),
        dict(start=A(s1, 'na busca do x'), kind='still', png=WORK / 'comp_feed_02.png'),
        dict(start=A(s1, 'espanhol'), kind='still', png=WORK / 'comp_feed_04.png'),
        dict(start=A(s1, 'e repara'), kind='still', png=M('features'),
             hl=[hl(6, A(s1, 'qualquer cliente') - A(s1, 'e repara'))]),
    ]))
    # ---------------- S2: o que é
    s2 = 's2'
    t_pecas = A(s2, 'são duas peças')
    S.append(dict(id=s2, chapter='chapter-02', narr_off=NOFF, tail=TAIL, shots=[
        dict(start=FIRST, kind='still', png=DOCS, ov=[ovf(M('lt-docs'), 0.2, 2.8, **LT_DOCS_TOP)]),
        dict(start=t_pecas, kind='still', png=DOCS,
             ov=[ovc('tag-mcp', A(s2, 'servidor mcp') - t_pecas, 99, (40, 330)),
                 ovc('tag-ext', A(s2, 'extensão') - t_pecas, 99, (40, 430))]),
        dict(start=A(s2, 'o agente abre'), kind='vid', src=(128, 152),
             ov=[ovc('tag-pw', A(s2, 'usando playwright') - A(s2, 'o agente abre'), A(s2, 'usando playwright') - A(s2, 'o agente abre') + 3.0, 'bl')]),
        dict(start=A(s2, 'tudo isso em abas'), kind='still', png=M('features'),
             hl=[hl(2, 0.0, A(s2, 'funciona no') - A(s2, 'tudo isso em abas')),
                 hl(1, A(s2, 'funciona no') - A(s2, 'tudo isso em abas'))]),
        dict(start=A(s2, 'e aqui vem'), kind='vid', src=(140, 152),
             ov=[ovc('tag-nokey', A(s2, 'sem chave') - A(s2, 'e aqui vem'), 99, 'bl')]),
        dict(start=A(s2, 'e quando o agente'), kind='still', png=M('handoff')),
    ]))
    # ---------------- S3: instalação
    s3 = 's3'
    ps_t0 = A(s3, 'no windows')
    ps_dur = A(s3, 'ele baixa') - ps_t0
    S.append(dict(id=s3, chapter='chapter-03', narr_off=NOFF, tail=TAIL, shots=[
        dict(start=FIRST, kind='vid', src=(16, 21), region=NOBANNER),
        dict(start=A(s3, 'chrome web store'), kind='vid', src=(21, 34), region=NOBANNER, ov=[ovf(M('lt-ext'), 0.2, 3.0)]),
        dict(start=A(s3, 'assim que instala'), kind='vid', src=(40, 52)),
        dict(start=A(s3, 'se você prefere'), kind='still', png=M('install'),
             hl=[(96, 556, 1728, 96, A(s3, 'powershell') - A(s3, 'se você prefere'), 99)]),
        dict(start=ps_t0, kind='vid', src=(54.4, 54.4 + ps_dur), speed=1.0,
             zoom=dict(z=2.2, cx=680, cy=165, t0=0.2, d0=1.1),
             ov=[ovc('tag-cmd', 0.3, 99, 'bl')]),
        dict(start=A(s3, 'ele baixa'), kind='vid', src=(54.4 + ps_dur, 68.6),
             zoom=dict(z=1.55, cx=690, cy=330, static=True),
             ov=[ovc('tag-ver', 0.25, 99, 'bl')]),
        dict(start=A(s3, 'olha que legal'), kind='frame', t=68.6, zoom=dict(z=1.35, cx=700, cy=330, static=True)),
        dict(start=A(s3, 'opencode claude code'), kind='frame', t=72.4, zoom=dict(z=1.45, cx=900, cy=540, static=True),
             ov=[ovc('tag-agents', 0.1, A(s3, 'só o antigravity') - A(s3, 'opencode claude code') - 0.1, (1450, 330)),
                 ovc('tag-warn', A(s3, 'só o antigravity') - A(s3, 'opencode claude code'), 99, 'bl')]),
    ]))
    # ---------------- S4: conectando
    s4 = 's4'
    S.append(dict(id=s4, chapter='chapter-04', narr_off=NOFF, tail=TAIL, shots=[
        dict(start=FIRST, kind='vid', src=(76, 80), speed=1.0),
        dict(start=A(s4, 'nas configurações'), kind='vid', src=(88, 100)),
        dict(start=A(s4, 'no opencode'), kind='vid', src=(112.6, 118.6),        # tela de /status inteira, sem pressa
             zoom=dict(z=2.0, cx=1160, cy=500, t0=0.2, d0=1.1),
             ov=[ovc('tag-status', A(s4, 'um servidor') - A(s4, 'no opencode'), 99, 'tl')]),
    ]))
    # ---------------- S5: demo
    s5 = 's5'
    S.append(dict(id=s5, chapter='chapter-05', narr_off=NOFF, tail=TAIL, shots=[
        dict(start=FIRST, kind='vid', src=(118.6, 127), speed=1.0,
             zoom=dict(z=2.0, cx=1165, cy=545, t0=0.25, d0=1.1)),
        dict(start=A(s5, 'o agente chama'), kind='vid', src=(126, 131), speed=1.0,
             zoom=dict(z=1.8, cx=850, cy=400, static=True),
             ov=[ovc('tag-session', A(s5, 'browse_session_new') - A(s5, 'o agente chama'), 99, 'bl')]),
        dict(start=A(s5, 'depois browse_execute'), kind='vid', src=(130, 138), speed=1.0,
             zoom=dict(z=1.8, cx=850, cy=470, static=True),
             ov=[ovc('tag-exec', A(s5, 'browse_execute') - A(s5, 'depois browse_execute'), 99, 'bl')]),
        dict(start=A(s5, 'uma janela do chrome'), kind='vid', src=(133, 145), speed=1.0,
             ov=[ovc('tag-debug', A(s5, 'o próprio navegador') - A(s5, 'uma janela do chrome'), 99, 'bl')]),
        dict(start=A(s5, 'ele lê a página'), kind='vid', src=(163.0, 172), speed=1.0,          # resposta surge em 164 s: fica ~3 s na tela
             zoom=dict(z=2.0, cx=916, cy=578, t0=0.2, d0=1.1),
             ov=[ovc('tag-ans1', A(s5, 'qual é o último') - A(s5, 'ele lê a página'), 99, 'bl')]),
        dict(start=A(s5, 'e repara'), kind='vid', src=(138.2, 142.4), speed=1.0,
             zoom=dict(z=2.2, cx=700, cy=540, static=True)),
        dict(start=A(s5, 'eu não encostei'), kind='vid', src=(148, 162),
             ov=[ovc('tag-nomouse', 0.2, 99, 'bl')]),
        dict(start=A(s5, 'mas calma'), kind='vid', src=(183.9, 191), speed=1.0,
             zoom=dict(z=2.0, cx=942, cy=715, t0=0.2, d0=1.1)),
        dict(start=A(s5, 'esse dá mais trabalho'), kind='vid', src=(192, 236)),
        dict(start=A(s5, 'toma um erro'), kind='vid', src=(237, 247.8), ov=[ovc('tag-err', 0.1, 99, 'bl')]),
        dict(start=A(s5, 'sem eu falar'), kind='vid', src=(247.8, 255.2), speed=1.0,        # resposta surge em 249 s
             zoom=dict(z=2.0, cx=916, cy=578, t0=0.2, d0=1.1),
             ov=[ovc('tag-ans2', A(s5, 'ele acha') - A(s5, 'sem eu falar'), 99, 'bl')]),
        dict(start=A(s5, 'tudo isso sem'), kind='vid', src=(139, 150),
             ov=[ovc('tag-nomouse', 0.2, 99, 'bl')]),
    ]))
    # ---------------- S6: handoff / allowlist
    s6 = 's6'
    S.append(dict(id=s6, chapter='chapter-06', narr_off=NOFF, tail=TAIL, shots=[
        dict(start=FIRST, kind='still', png=M('handoff'),
             ov=[ovc('tag-handoff', A(s6, 'a aba volta') + NOFF - CHAPTER_DUR, 99, 'bl')]),
        dict(start=A(s6, 'quer deixar o agente'), kind='still', png=M('features'),
             hl=[hl(8, 0.3)], ov=[ovc('tag-allow', 0.3, 99, 'bl')]),
        dict(start=A(s6, 'e dá pra emprestar'), kind='still', png=M('features'),
             hl=[hl(4, 0.2)], ov=[ovc('tag-lend', 0.2, 99, 'bl')]),
    ]))
    # ---------------- S7: fechamento
    s7 = 's7'
    S.append(dict(id=s7, chapter='chapter-07', narr_off=NOFF, tail=TAIL, shots=[
        dict(start=FIRST, kind='still', png=M('features'),
             hl=[hl(3, A(s7, 'com handoff') + NOFF - CHAPTER_DUR, A(s7, 'e allowlist') + NOFF - CHAPTER_DUR),
                 hl(8, A(s7, 'e allowlist') + NOFF - CHAPTER_DUR)]),
        dict(start=A(s7, 'instala em poucos'), kind='still', png=M('install')),
        dict(start=A(s7, 'o link da'), kind='still', png=DOCS, ov=[ovf(M('lt-docs'), 0.2, 99, **LT_DOCS_TOP)]),
        dict(start=A(s7, 'testa aí'), kind='vid', src=(146, 162)),
        dict(start=A(s7, 'se curtiu'), kind='still', png=M('outro')),
    ]))
    return S

# ------------------------------------------------------------------ montagem da linha do tempo
def build_timeline():
    shots, audio, sfx, caps = [], [], [], []
    g = 0.0
    for sc in scene_defs():
        if 'card' in sc:
            shots.append(dict(kind='still', png=M(sc['card']), dur=sc['dur'], t_global=g))
            sfx.append((g, 'sting', 0.9)); g += sc['dur']; continue
        sid = sc['id']; A_dur = NARR[sid]['duration']
        off = sc['narr_off']; block = off + A_dur + sc['tail']
        audio.append((g + off, NARR[sid]['mp3']))
        for w in NARR[sid]['words']:
            caps.append((g + off + w['start'], g + off + w['end'], w['w']))
        local = 0.0
        if sc['chapter']:
            shots.append(dict(kind='still', png=M(sc['chapter']), dur=CHAPTER_DUR, t_global=g))
            sfx.append((g, 'whoosh', 0.8)); local = CHAPTER_DUR
        sh = sc['shots']
        starts = [(s['start'] + off) for s in sh]
        starts[0] = local
        ends = starts[1:] + [block]
        for s, a, b in zip(sh, starts, ends):
            d = max(0.5, b - a)
            s = dict(s); s['dur'] = d; s['t_global'] = g + a
            # tempos de overlay/destaque são relativos ao 'start' nominal do shot; corrige se o shot começou antes
            shift = (s['start'] + off) - a
            s['ov'] = [dict(o, t0=o['t0'] + shift, t1=o['t1'] + shift) for o in s.get('ov', [])]
            s['hl'] = [(x, y, w, h, t0 + shift, t1 + shift) for (x, y, w, h, t0, t1) in s.get('hl', [])]
            for o in s['ov']:
                if o['kind'] == 'chip': sfx.append((g + a + max(0, o['t0']), 'pop', 0.5))
            shots.append(s)
        g += block
    return shots, audio, sfx, caps, g

def finalize_shot(s):
    d = s['dur']
    if s['kind'] == 'vid':
        a, b = s['src']
        sp = s.get('speed')
        if sp is None:
            sp = min(6.0, max(0.5, (b - a) / d))
        s['speed'] = sp
        win = (a, a + d * sp)
        if win[1] > SRC_END:
            win = (max(0, SRC_END - d * sp), SRC_END)
        s['src'] = win
    if s['kind'] == 'frame':
        s['kind'] = 'still'; s['png'] = grab(s['t'])
    ov = list(s.get('ov', []))
    s['overlays'] = [dict(o, t1=min(o['t1'], d)) for o in ov]
    return s

# ------------------------------------------------------------------ áudio: sfx, música, mix
def synth_sfx():
    d = WORK / 'sfx'; d.mkdir(exist_ok=True)
    def gen(name, args):
        out = d / f'{name}.wav'
        if not out.exists(): run([FF, '-y', *args, str(out)])
    gen('whoosh', ['-f', 'lavfi', '-i', 'anoisesrc=d=0.8:c=pink:a=0.7:r=44100', '-af',
                   'highpass=f=250,lowpass=f=5500,afade=t=in:d=0.4,afade=t=out:st=0.4:d=0.4,volume=0.9'])
    gen('pop', ['-f', 'lavfi', '-i', 'sine=f=1320:d=0.09:r=44100', '-af', 'afade=t=out:st=0.02:d=0.07,volume=0.6'])
    gen('sting', ['-f', 'lavfi', '-i', 'aevalsrc=0.35*(sin(2*PI*261.63*t)+sin(2*PI*329.63*t)+sin(2*PI*392*t))*exp(-3*t):d=1.2:s=44100', '-af', 'volume=1.0'])
    return d

def synth_music(total):
    """cama sintética simples (kick + baixo + pad), 100 BPM, em A menor"""
    out = WORK / 'bed.wav'
    if out.exists(): return out
    sr = 44100; bpm = 100; beat = 60.0 / bpm; bars = 8; n = int(sr * beat * 4 * bars)
    random.seed(7)
    chords = [(110.0, 130.81, 164.81), (87.31, 130.81, 174.61), (98.0, 123.47, 146.83), (82.41, 123.47, 164.81)]
    buf = [0.0] * n
    for i in range(n):
        t = i / sr
        bt = t / beat
        bar = int(bt // 4) % 4
        pos = bt % 1.0
        kt = pos * beat
        k = math.sin(2 * math.pi * (48 * kt + 60 * (1 - math.exp(-35 * kt)) / 35)) * math.exp(-9 * kt) * 0.55
        ht = ((bt + 0.5) % 1.0) * beat
        hat = (random.random() * 2 - 1) * math.exp(-70 * ht) * 0.07
        f0 = chords[bar][0]
        bs = math.sin(2 * math.pi * f0 * t) * 0.22 * (0.6 + 0.4 * math.exp(-4 * kt))
        pad = sum(math.sin(2 * math.pi * f * t) for f in chords[bar][1:]) * 0.06 * (0.8 + 0.2 * math.sin(2 * math.pi * 0.25 * t))
        buf[i] = k + hat + bs + pad
    mx = max(abs(x) for x in buf) or 1
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, x / mx)) * 30000)) for x in buf))
    return out

def mix_audio(audio, sfx, total, with_music=True, name='mix.wav'):
    sfxd = synth_sfx()
    inputs, filt, labels = [], [], []
    for i, (t, mp3) in enumerate(audio):
        inputs += ['-i', str(mp3)]
        filt.append(f'[{len(labels)}:a]loudnorm=I=-15:TP=-1.5:LRA=9,adelay={int(t*1000)}|{int(t*1000)},volume=1.0[a{len(labels)}]')
        labels.append(f'a{len(labels)}')
    for (t, nm, vol) in sfx:
        inputs += ['-i', str(sfxd / f'{nm}.wav')]
        filt.append(f'[{len(labels)}:a]adelay={int(t*1000)}|{int(t*1000)},volume={vol*0.5:.2f}[a{len(labels)}]')
        labels.append(f'a{len(labels)}')
    if with_music:
        bed = synth_music(total)
        inputs += ['-stream_loop', '-1', '-i', str(bed)]
        filt.append(f'[{len(labels)}:a]atrim=0:{total:.2f},afade=t=in:d=2,afade=t=out:st={total-4:.2f}:d=4,volume=0.075[a{len(labels)}]')
        labels.append(f'a{len(labels)}')
    filt.append(''.join(f'[{l}]' for l in labels) + f'amix=inputs={len(labels)}:duration=longest:normalize=0,alimiter=limit=0.95,aformat=sample_rates=44100:channel_layouts=stereo[mix]')
    gfile = WORK / (name + '.txt'); gfile.write_text(';'.join(filt), encoding='utf-8')
    out = WORK / name
    run([FF, '-y', *inputs, '-filter_complex_script', str(gfile), '-map', '[mix]', '-t', f'{total:.2f}', str(out)])
    return out

# ------------------------------------------------------------------ main
def main():
    prep_assets()
    shots, audio, sfx, caps, total = build_timeline()
    shots = [finalize_shot(s) for s in shots]
    print(f'{len(shots)} shots; duração total {total:.1f}s ({total/60:.2f} min)')
    for i, s in enumerate(shots):
        tag = s['kind'] + (f" x{s['speed']:.2f} src={s['src'][0]:.1f}-{s['src'][1]:.1f}" if s['kind'] == 'vid' else '')
        z = s.get('zoom')
        tag += (' zoom-static' if z and z.get('static') else ' zoom-anim' if z else '')
        print(f"  {i:02d} t={s['t_global']:6.1f} dur={s['dur']:5.1f} {tag}")
    json.dump([{k: (str(v) if isinstance(v, Path) else v) for k, v in s.items() if k in ('t_global', 'dur', 'overlays', 'kind')}
               for s in shots], open(WORK / 'timeline.json', 'w'), default=str, indent=0)
    with ThreadPoolExecutor(max_workers=5) as ex:
        outs = list(ex.map(lambda a: render_shot(*a), list(enumerate(shots))))
    lst = WORK / 'concat.txt'
    lst.write_text('\n'.join(f"file '{o.name}'" for o in outs), encoding='utf-8')
    run([FF, '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', 'silent.mp4'], cwd=str(WORK))
    mix_audio(audio, sfx, total, True, 'mix.wav')
    mix_audio(audio, sfx, total, False, 'mix_nomusic.wav')
    for wav, out in [('mix.wav', OUT), ('mix_nomusic.wav', OUT_NM)]:
        run([FF, '-y', '-i', 'silent.mp4', '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k' if HI else '160k',
             '-shortest', '-movflags', '+faststart', str(out)], cwd=str(WORK))
        print('OK ->', out)

if __name__ == '__main__':
    main()
