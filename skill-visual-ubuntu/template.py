"""skill-visual-ubuntu — minimal slide template (Playwright -> PNG 1920x1080).

Usage:
    python template.py   # renders example.png next to this file
Edit LOGO_PATH / TOPIC_TAG, then build slides with wrap_page(body_html, progress_pct).
"""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
BASE_CSS = (HERE / "base.css").read_text(encoding="utf-8")
LOGO_PATH = None            # e.g. Path("logo.png"); None = text placeholder
TOPIC_TAG = "TOPIC · SUBTOPIC"

BG_FACETS_SVG = """
<svg class="bg-facets" viewBox="0 0 1920 360" fill="none" xmlns="http://www.w3.org/2000/svg">
  <polygon points="0,360 0,210 420,360" fill="#202020"/>
  <polygon points="420,360 0,210 680,275" fill="#2B2B2B"/>
  <polygon points="420,360 680,275 1120,360" fill="#222222"/>
  <polygon points="1120,360 680,275 1440,220" fill="#2A2A2A"/>
  <polygon points="1120,360 1440,220 1920,360" fill="#1F1F1F"/>
  <polygon points="1440,220 1920,145 1920,360" fill="#2C2C2C"/>
</svg>"""


def img_uri(p: Path) -> str:
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


def wrap_page(body_html: str, progress_pct: float = 0, extra_css: str = "", transparent: bool = False) -> str:
    logo = (f'<img class="chrome-logo" src="{img_uri(Path(LOGO_PATH))}">' if LOGO_PATH
            else '<span style="font-size:24px;font-weight:500">LOGO</span>')
    bg = "body{background:transparent!important}" if transparent else ""
    facets = "" if transparent else BG_FACETS_SVG
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<style>{BASE_CSS}{bg}{extra_css}</style></head><body>
{facets}
<header class="chrome-header"><div>{logo}</div><div class="chrome-topic">{TOPIC_TAG}</div></header>
<main class="main-stage">{body_html}</main>
<div class="progress-track"><div class="progress-fill" style="width:{progress_pct}%"></div></div>
</body></html>"""


def render(html: str, out: Path):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.set_content(html, wait_until="networkidle")
        pg.wait_for_timeout(400)  # let webfonts settle
        pg.screenshot(path=str(out))
        b.close()


if __name__ == "__main__":
    body = """
    <div class="eyebrow">Section label</div>
    <h1 class="display">Big light headline.<br><span class="accent">Orange emphasis.</span></h1>
    <p class="subtitle">Subtitle in Ubuntu Light, 26px, <span class="mono">mono inline</span>.</p>
    <div style="display:flex;gap:10px;margin-top:30px">
      <span class="pill pill-orange">PRIMARY</span><span class="pill pill-warm">WARM</span><span class="pill pill-dark">DARK</span>
    </div>
    <div class="ubuntu-term" style="margin-top:40px;width:900px">
      <div class="term-bar"><div class="term-dots"><span class="dot close"></span><span class="dot"></span><span class="dot"></span></div><span>user@host: ~</span><span></span></div>
      <div class="term-body"><span class="t-prompt">$</span>command --flag<br><span class="t-ok">✔ done</span></div>
    </div>"""
    render(wrap_page(body, 40), HERE / "example.png")
