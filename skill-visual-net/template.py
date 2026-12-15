"""skill-visual-net — minimal slide template (Playwright -> PNG 1920x1080).

Microsoft.com / Fluent 2 design system (Light default + Dark theme support).

Usage:
    python template.py   # renders example.png and example_dark.png next to this file
Edit LOGO_PATH / TOPIC_TAG, then build slides with wrap_page(body_html, progress_pct, theme="light").
"""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
BASE_CSS = (HERE / "base.css").read_text(encoding="utf-8")
LOGO_PATH = None            # e.g. Path("logo.png"); None = built-in Microsoft 4-square SVG
TOPIC_TAG = "MICROSOFT · FLUENT 2"

MS_LOGO_SVG = """
<div style="display:inline-flex;align-items:center;gap:12px;">
  <svg width="26" height="26" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
    <rect x="1"  y="1"  width="10" height="10" fill="#F25022"/>
    <rect x="13" y="1"  width="10" height="10" fill="#7FBA00"/>
    <rect x="1"  y="13" width="10" height="10" fill="#00A4EF"/>
    <rect x="13" y="13" width="10" height="10" fill="#FFB900"/>
  </svg>
  <span style="font-size:22px;font-weight:600;letter-spacing:-0.01em;color:var(--text);">Microsoft</span>
</div>"""

BG_FLUENT_LIGHT_SVG = """
<svg class="bg-fluent" viewBox="0 0 1920 1080" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="msGlow1" cx="85%" cy="18%" r="45%">
      <stop offset="0%" stop-color="#0078D4" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#0078D4" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="msGlow2" cx="15%" cy="88%" r="40%">
      <stop offset="0%" stop-color="#50E6FF" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#50E6FF" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="1920" height="1080" fill="url(#msGlow1)"/>
  <rect width="1920" height="1080" fill="url(#msGlow2)"/>
</svg>"""

BG_FLUENT_DARK_SVG = """
<svg class="bg-fluent" viewBox="0 0 1920 1080" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="msGlowDark1" cx="85%" cy="18%" r="48%">
      <stop offset="0%" stop-color="#2899F5" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#2899F5" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="msGlowDark2" cx="14%" cy="88%" r="42%">
      <stop offset="0%" stop-color="#512BD4" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#512BD4" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="1920" height="1080" fill="url(#msGlowDark1)"/>
  <rect width="1920" height="1080" fill="url(#msGlowDark2)"/>
</svg>"""


def img_uri(p: Path) -> str:
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


def wrap_page(
    body_html: str,
    progress_pct: float = 0,
    extra_css: str = "",
    transparent: bool = False,
    theme: str = "light",
) -> str:
    logo = (
        f'<img class="chrome-logo" src="{img_uri(Path(LOGO_PATH))}">'
        if LOGO_PATH
        else MS_LOGO_SVG
    )
    bg = "body{background:transparent!important}" if transparent else ""
    backdrop = "" if transparent else (BG_FLUENT_DARK_SVG if theme == "dark" else BG_FLUENT_LIGHT_SVG)
    base_href = HERE.resolve().as_uri() + "/"
    return f"""<!DOCTYPE html><html lang="en" data-theme="{theme}"><head><meta charset="UTF-8">
<base href="{base_href}">
<style>{BASE_CSS}{bg}{extra_css}</style></head><body>
{backdrop}
<header class="chrome-header"><div>{logo}</div><div class="chrome-topic">{TOPIC_TAG}</div></header>
<main class="main-stage">{body_html}</main>
<div class="progress-track"><div class="progress-fill" style="width:{progress_pct}%"></div></div>
</body></html>"""


def render(html: str, out: Path):
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.set_content(html, wait_until="networkidle")
        pg.wait_for_timeout(400)  # let local fonts settle
        pg.screenshot(path=str(out))
        b.close()


if __name__ == "__main__":
    body = """
    <div class="eyebrow">Fluent 2 Design System</div>
    <h1 class="display">Build for the <span class="accent">modern web</span><br>and .NET ecosystem.</h1>
    <p class="subtitle">Clean Segoe UI typography, Microsoft Blue (#0067B8) hierarchy, and Windows Terminal precision.</p>
    <div style="display:flex;gap:12px;margin-top:28px;align-items:center;">
      <span class="pill pill-brand">PRIMARY</span>
      <span class="pill pill-tint">FLUENT TINT</span>
      <span class="pill pill-dotnet">.NET 9</span>
      <span class="pill pill-green">READY</span>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1.25fr;gap:28px;margin-top:36px;">
      <div class="card-fluent">
        <div class="stat-lbl">Throughput</div>
        <div class="stat-val" style="margin:8px 0;">4.8×</div>
        <p style="font-size:18px;color:var(--text-muted);line-height:1.5;">
          Sharp, accessible Fluent 2 surfaces with 8px radius, hairline borders, and soft elevation.
        </p>
        <div class="vram-bar-bg" style="margin-top:20px;"><div class="vram-bar-fill" style="width:78%;"></div></div>
      </div>
      <div class="win-term">
        <div class="term-bar">
          <div class="term-tab"><span>PowerShell 7</span></div>
          <div class="term-dots"><span class="dot"></span><span class="dot"></span><span class="dot close"></span></div>
        </div>
        <div class="term-body">
          <div><span class="t-prompt">PS C:\\&gt;</span>dotnet new webapi -n CloudService</div>
          <div class="t-muted">The template "ASP.NET Core Web API" was created successfully.</div>
          <div style="margin-top:8px;"><span class="t-prompt">PS C:\\&gt;</span>dotnet run --launch-profile https</div>
          <div class="t-ok">✔ Now listening on: https://localhost:7142</div>
        </div>
      </div>
    </div>"""
    render(wrap_page(body, 40, theme="light"), HERE / "example.png")
    render(wrap_page(body, 40, theme="dark"), HERE / "example_dark.png")
