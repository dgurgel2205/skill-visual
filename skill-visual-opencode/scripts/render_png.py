"""Renderiza elementos de elements.html / overlays.html em PNG (Edge headless, fundo transparente).
Uso: python render_png.py <saida_dir> <arquivo.html> <id>[:WxH] [<id> ...]"""
import os, subprocess, sys, time          # RENDER_SCALE=1.3333 -> PNG 2560x1440
from pathlib import Path

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
out_dir, html = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
src = html.read_text(encoding='utf-8')
for spec in sys.argv[3:]:
    eid, _, size = spec.partition(':')
    w, h = (size.split('x') if size else ('1920', '1080'))
    inject = ("<style>*{animation-play-state:paused!important;animation-delay:-60s!important;transition:none!important}"
              "body{margin:0!important;padding:0!important}.label{display:none!important}</style>"
              "<script>document.body.classList.add('render');"
              f"document.querySelectorAll('.wrap').forEach(w=>w.classList.toggle('on',w.dataset.id==='{eid}'));</script></body>")
    tmp = html.with_name(f'_render_{eid}.html')
    tmp.write_text(src.replace('</body>', inject), encoding='utf-8')
    out = out_dir / f'{eid}.png'
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', f"--force-device-scale-factor={os.environ.get('RENDER_SCALE', '1')}",
                    f'--window-size={w},{h}', '--default-background-color=00000000', '--virtual-time-budget=4000',
                    f'--screenshot={out}', tmp.as_uri()], capture_output=True)
    time.sleep(0.3)
    tmp.unlink()
    print(eid, out.exists())
