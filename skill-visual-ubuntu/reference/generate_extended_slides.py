import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Projetos\colab2")
ASSETS = ROOT / "assets"
USECASES = ASSETS / "usecases"
EXT_DIR = ASSETS / "slides_extended"
LOGO_PATH = ROOT / "logo.png"
TOPIC_TAG = "COLAB CLI · CLOUD GPU"


def img_to_data_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Ubuntu+Mono:wght@400;700&family=Ubuntu:wght@300;400;500;700&display=swap');
* { box-sizing:border-box; margin:0; padding:0; }
body {
  width:1920px; height:1080px; overflow:hidden;
  background:#262626; color:#FFFFFF;
  font-family:'Ubuntu','Segoe UI',sans-serif; position:relative;
  -webkit-font-smoothing:antialiased;
}
.bg-facets { position:absolute; left:0; bottom:0; width:1920px; height:360px; pointer-events:none; z-index:0; opacity:0.9; }
.chrome-header {
  position:relative; z-index:5; height:76px; padding:0 96px;
  display:flex; align-items:center; justify-content:space-between;
  border-bottom:1px solid #3D3D3D;
}
.chrome-logo { height:38px; width:auto; display:block; }
.chrome-topic { font-size:16px; font-weight:500; color:#9E9E9E; letter-spacing:0.14em; text-transform:uppercase; }
.main-stage {
  position:relative; z-index:5; padding:52px 96px 52px 96px;
  height:calc(1080px - 76px - 4px); display:flex; flex-direction:column;
}
.eyebrow {
  display:inline-flex; align-items:center; gap:12px;
  font-size:16px; font-weight:500; color:#AEA79F;
  letter-spacing:0.14em; text-transform:uppercase; margin-bottom:20px;
}
.eyebrow::before { content:""; display:inline-block; width:9px; height:9px; background:#E95420; }
h2.title { font-size:54px; font-weight:300; line-height:1.15; letter-spacing:-0.01em; color:#FFFFFF; }
.accent { color:#E95420; }
.subtitle { font-size:24px; font-weight:300; line-height:1.45; color:#D4D4D4; margin-top:16px; }
.mono { font-family:'Ubuntu Mono',Consolas,monospace; }
.pill { display:inline-flex; align-items:center; padding:6px 16px; border-radius:999px; font-size:14px; font-weight:500; letter-spacing:0.04em; }
.pill-orange { background:#E95420; color:#FFFFFF; }
.pill-warm { background:#4A2615; color:#FFB08E; border:1px solid #7A3B1E; }
.pill-dark { background:#1B1B1B; color:#D4D4D4; border:1px solid #3D3D3D; }
.pill-green { background:#1F3519; color:#8AE234; border:1px solid #487837; }
.progress-track { position:absolute; left:0; bottom:0; width:1920px; height:4px; background:#333333; z-index:20; }
.progress-fill { height:100%; background:#E95420; }
.dim { opacity:0.10; }
.hidden-step { opacity:0.0; }
"""

BG_FACETS_SVG = """
<svg class="bg-facets" viewBox="0 0 1920 360" fill="none" xmlns="http://www.w3.org/2000/svg">
  <polygon points="0,360 0,210 420,360" fill="#202020"/>
  <polygon points="420,360 0,210 680,275" fill="#2B2B2B"/>
  <polygon points="420,360 680,275 1120,360" fill="#222222"/>
  <polygon points="1120,360 680,275 1440,220" fill="#2A2A2A"/>
  <polygon points="1120,360 1440,220 1920,360" fill="#1F1F1F"/>
  <polygon points="1440,220 1920,145 1920,360" fill="#2C2C2C"/>
</svg>
"""


def wrap_page(body_html: str, progress_pct: float, extra_css: str = "") -> str:
    logo_uri = img_to_data_uri(LOGO_PATH)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><style>{BASE_CSS}{extra_css}</style></head>
<body>
  {BG_FACETS_SVG}
  <header class="chrome-header">
    <div><img class="chrome-logo" src="{logo_uri}" alt="Google Colab"></div>
    <div class="chrome-topic">{TOPIC_TAG}</div>
  </header>
  <main class="main-stage">{body_html}</main>
  <div class="progress-track"><div class="progress-fill" style="width:{progress_pct}%;"></div></div>
</body></html>"""


def main():
    EXT_DIR.mkdir(parents=True, exist_ok=True)
    u_media = img_to_data_uri(USECASES / "usecase_image_video.jpg")
    u_voice = img_to_data_uri(USECASES / "usecase_voice_audio.jpg")
    u_train = img_to_data_uri(USECASES / "usecase_training.jpg")
    u_infer = img_to_data_uri(USECASES / "usecase_inference.jpg")

    pages: dict[Path, str] = {}

    # 1. ANIMATED 4-CARD USE-CASE OVERVIEW (stages 0..4)
    uc_items = [
        ("01", "Image &amp; Video Gen", "Flux.1 · SDXL · Wan 2.2 · ComfyUI", "16–96 GB VRAM", "T4 / L4 / G4", u_media),
        ("02", "Voice &amp; Audio AI", "Whisper v3 · Kokoro · XTTS · Bark", "8–16 GB VRAM", "Free T4 ready", u_voice),
        ("03", "Training &amp; LoRA", "Unsloth · QLoRA · PyTorch 2", "24–80 GB VRAM", "L4 / A100 / H100", u_train),
        ("04", "LLM Inference", "llama.cpp · vLLM · Qwen4 · DeepSeek", "16–96 GB VRAM", "Private via CLI", u_infer),
    ]
    for st in range(1, 5):
        cards = ""
        for idx, (num, title, stack, vram, tier, uri) in enumerate(uc_items):
            vis = "" if idx < st else "hidden-step"
            active = "active-uc" if idx == st - 1 else ""
            cards += f"""
            <div class="uc-card {vis} {active}">
              <div class="uc-img"><img src="{uri}" alt="{title}"></div>
              <div class="uc-body">
                <div class="uc-top"><span class="uc-num">{num}</span><span class="pill pill-warm mono" style="font-size:12px;padding:3px 10px;">{tier}</span></div>
                <h3>{title}</h3>
                <div class="uc-stack mono">{stack}</div>
                <div class="uc-vram">{vram}</div>
              </div>
            </div>"""
        pages[EXT_DIR / f"usecases_grid_s{st}.png"] = wrap_page(
            f"""
            <div class="eyebrow">2 · AI WORKLOADS ON GOOGLE COLAB</div>
            <h2 class="title">One cloud backend for <span class="accent">every AI workload</span></h2>
            <p class="subtitle">From free speech &amp; image pipelines to multi-billion-parameter training and uncensored LLM inference.</p>
            <div class="uc-grid">{cards}</div>
            """,
            progress_pct=18 + st * 2,
            extra_css="""
            .uc-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:24px; margin-top:40px; flex:1; }
            .uc-card { background:#1B1B1B; border:1px solid #363636; border-top:2px solid #555; display:flex; flex-direction:column; }
            .uc-card.active-uc { border-color:#E95420; border-top:4px solid #E95420; background:#231915; }
            .uc-img { background:#111; padding:10px; border-bottom:1px solid #2D2D2D; }
            .uc-img img { width:100%; height:225px; object-fit:cover; display:block; }
            .uc-body { padding:22px; display:flex; flex-direction:column; flex:1; }
            .uc-top { display:flex; align-items:center; justify-content:space-between; margin-bottom:14px; }
            .uc-num { font-size:32px; font-weight:300; color:#666; }
            .uc-card h3 { font-size:26px; font-weight:500; margin-bottom:10px; }
            .uc-stack { font-size:15px; color:#AEA79F; line-height:1.5; }
            .uc-vram { margin-top:auto; padding-top:18px; font-size:20px; font-weight:700; color:#E95420; }
            """,
        )

    # 2. INDIVIDUAL ANIMATED USE-CASE DEEP DIVES (3 stages each: image+title -> bullets -> recommended GPU/VRAM bar)
    uc_spotlights = [
        ("uc_media", "AI USE CASE · 01", "Image &amp; Video", "Generation", u_media,
         "Run diffusion and video-generation pipelines without melting a local desktop GPU.",
         ["Flux.1 Dev / SDXL / ControlNet workflows in ComfyUI", "Text-to-Video &amp; Image-to-Video with Wan 2.2 / CogVideoX", "Save checkpoints &amp; LoRAs once in Google Drive"],
         "NVIDIA L4 (24 GB) or G4 Blackwell (96 GB)", 85, 24),
        ("uc_voice", "AI USE CASE · 02", "Voice, Speech", "&amp; Audio AI", u_voice,
         "Real-time transcription, dubbing, and neural voice synthesis — even on the Free T4 tier.",
         ["Whisper Large v3 for fast multilingual speech-to-text", "Kokoro TTS, XTTS-v2 &amp; Bark for expressive voice cloning", "Low VRAM footprint (8–16 GB) runs great on Free T4"],
         "NVIDIA T4 (16 GB — Free Tier)", 22, 27),
        ("uc_train", "AI USE CASE · 03", "Model Training", "&amp; LoRA Fine-Tuning", u_train,
         "Fine-tune open-weights models on your own dataset and export GGUF directly to Drive.",
         ["Unsloth &amp; QLoRA 4-bit training up to 2× faster on Colab", "Swap from L4 (24 GB) to A100/H100 (80 GB) for large batches", "Pay only for training hours — stop the VM when done"],
         "NVIDIA A100 / H100 (80 GB HBM)", 88, 30),
        ("uc_infer", "AI USE CASE · 04", "Uncensored LLM", "Inference &amp; Agents", u_infer,
         "Host private, OpenAI-compatible AI endpoints for coding agents like OpenCode.",
         ["Compile llama.cpp natively for your Colab GPU architecture", "Expose privately over Tailscale Mesh (zero public ports)", "Run Qwen4-35B-A3B Abliterated at 44.9 tok/s on L4"],
         "NVIDIA L4 (24 GB · ~2.73 CU/hr)", 35, 33),
    ]
    for slug, eb, t1, t2, uri, sub, bullets, rec_gpu, bar_pct, prog in uc_spotlights:
        for st in range(1, 4):
            bl_html = ""
            for b_idx, b_txt in enumerate(bullets):
                b_cls = "" if st >= 2 else "hidden-step"
                bl_html += f'<li class="{b_cls}">{b_txt}</li>'
            rec_cls = "" if st >= 3 else "hidden-step"
            pages[EXT_DIR / f"{slug}_s{st}.png"] = wrap_page(
                f"""
                <div class="eyebrow">{eb}</div>
                <div class="spot-uc-grid">
                  <div class="spot-uc-img"><img src="{uri}" alt="{t1}"></div>
                  <div class="spot-uc-info">
                    <h2 class="title">{t1} <span class="accent">{t2}</span></h2>
                    <p class="subtitle">{sub}</p>
                    <ul class="uc-bullets">{bl_html}</ul>
                    <div class="rec-strip {rec_cls}">
                      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                        <span class="pill pill-orange">RECOMMENDED HARDWARE</span>
                        <span class="mono" style="font-size:18px;color:#FFF;">{rec_gpu}</span>
                      </div>
                      <div style="width:100%;height:7px;background:#333;"><div style="width:{bar_pct}%;height:100%;background:#E95420;"></div></div>
                    </div>
                  </div>
                </div>
                """,
                progress_pct=prog,
                extra_css="""
                .spot-uc-grid { display:grid; grid-template-columns:1.0fr 1.0fr; gap:60px; align-items:center; flex:1; }
                .spot-uc-img { background:#111; border:1px solid #3D3D3D; border-top:3px solid #E95420; padding:18px; box-shadow:0 28px 65px rgba(0,0,0,0.6); }
                .spot-uc-img img { width:100%; display:block; }
                .uc-bullets { list-style:none; margin-top:34px; display:flex; flex-direction:column; gap:20px; }
                .uc-bullets li { font-size:22px; font-weight:300; color:#E0E0E0; padding-left:24px; position:relative; line-height:1.4; }
                .uc-bullets li::before { content:"■"; position:absolute; left:0; top:3px; font-size:11px; color:#E95420; }
                .rec-strip { margin-top:42px; background:#1D1D1D; border:1px solid #3D3D3D; padding:22px 24px; }
                """,
            )

    # 3. TECHNICAL DEEP DIVE 1: MoE + Quantization + Flash Attention (4 stages)
    tech_rows = [
        ("01 · BASELINE (FP16 DENSE)", "35B Dense Model (FP16)", "~70 GB VRAM", 100, "pill-dark", "DOES NOT FIT ON L4",
         "Standard 16-bit weights require ~2 bytes per parameter — forcing multi-GPU rigs or $30k H100s."),
        ("02 · MIXTURE OF EXPERTS", "Qwen4-35B-A3B (MoE)", "3B Active / Token", 42, "pill-warm", "10× FASTER INFERENCE",
         "Routes each token through only 3B active parameters — giving 35B reasoning quality at small-model speed."),
        ("03 · 4-BIT QUANTIZATION", "UD-IQ4_XS (GGUF)", "~19.8 GB Weights", 28, "pill-warm", "3.5× SMALLER FOOTPRINT",
         "Dynamic 4-bit importance quantization compresses weights to fit cleanly inside a single 24 GB NVIDIA L4."),
        ("04 · KERNEL OPTIMIZATION", "Flash Attention + Q8_0 KV", "16K Context · 44.9 tok/s", 24, "pill-green", "FITS ON 24 GB L4 ✓",
         "Compiled with CUDA sm_89 (-fa on -ctk q8_0 -ctv q8_0 -ngl 99) for maximum throughput &amp; long context."),
    ]
    for st in range(1, 5):
        rows_html = ""
        for idx, (tag, name, metric, pct, pcls, badge, desc) in enumerate(tech_rows):
            vis = "" if idx < st else "hidden-step"
            hi = "tech-hi" if idx == st - 1 else ""
            rows_html += f"""
            <div class="tech-row {vis} {hi}">
              <div class="tr-left">
                <div class="mono tr-tag">{tag}</div>
                <div class="tr-name">{name}</div>
                <div class="tr-desc">{desc}</div>
              </div>
              <div class="tr-right">
                <div class="tr-metric mono">{metric}</div>
                <div class="tr-bar-bg"><div class="tr-bar-fill" style="width:{pct}%;"></div></div>
                <span class="pill {pcls}" style="margin-top:12px;align-self:flex-end;">{badge}</span>
              </div>
            </div>"""
        pages[EXT_DIR / f"tech_moe_quant_s{st}.png"] = wrap_page(
            f"""
            <div class="eyebrow">4 · TECHNICAL DEEP DIVE · MEMORY &amp; SPEED</div>
            <h2 class="title">How a 35B model runs at <span class="accent">44.9 tok/s on 24 GB VRAM</span></h2>
            <div class="tech-stack">{rows_html}</div>
            """,
            progress_pct=48 + st,
            extra_css="""
            .tech-stack { display:flex; flex-direction:column; gap:18px; margin-top:34px; flex:1; justify-content:center; }
            .tech-row {
              background:#1D1D1D; border:1px solid #363636; border-left:3px solid #555;
              padding:22px 30px; display:grid; grid-template-columns:1.35fr 0.65fr; gap:36px; align-items:center;
            }
            .tech-row.tech-hi { background:#241A15; border-color:#7A3B1E; border-left:4px solid #E95420; }
            .tr-tag { font-size:13px; letter-spacing:0.12em; color:#9E9E9E; margin-bottom:6px; }
            .tr-name { font-size:26px; font-weight:500; color:#FFFFFF; margin-bottom:6px; }
            .tr-desc { font-size:18px; font-weight:300; color:#D4D4D4; line-height:1.4; }
            .tr-right { display:flex; flex-direction:column; }
            .tr-metric { font-size:26px; font-weight:700; color:#FFFFFF; text-align:right; margin-bottom:10px; }
            .tr-bar-bg { width:100%; height:8px; background:#333; }
            .tr-bar-fill { height:100%; background:#E95420; }
            """,
        )

    # 4. TECHNICAL DEEP DIVE 2: Abliteration & Private WireGuard Mesh (3 stages)
    for st in range(1, 4):
        c1_cls = "" if st >= 1 else "hidden-step"
        c2_cls = "" if st >= 2 else "hidden-step"
        f_cls = "" if st >= 3 else "hidden-step"
        pages[EXT_DIR / f"tech_abliteration_s{st}.png"] = wrap_page(
            f"""
            <div class="eyebrow">5 · TECHNICAL DEEP DIVE · UNCENSORED &amp; PRIVATE</div>
            <h2 class="title">What is <span class="accent">Abliteration</span> &amp; why <span class="accent">Tailscale Mesh</span>?</h2>
            <div class="two-col">
              <div class="deep-card {c1_cls}">
                <span class="pill pill-orange" style="align-self:flex-start;margin-bottom:22px;">MODEL ENGINEERING</span>
                <h3>Abliterated (Uncensored) Weights</h3>
                <p class="dc-p">Instead of expensive retraining, <strong>abliteration</strong> identifies the refusal direction in the model's residual stream and orthogonalizes weights along that vector.</p>
                <ul class="dc-list">
                  <li>Preserves full coding, math &amp; reasoning accuracy</li>
                  <li>Eliminates false-positive refusals on security &amp; red-team prompts</li>
                  <li>Runs locally/privately — zero cloud moderation filters</li>
                </ul>
              </div>
              <div class="deep-card {c2_cls}">
                <span class="pill pill-warm" style="align-self:flex-start;margin-bottom:22px;">ZERO-TRUST NETWORKING</span>
                <h3>Tailscale WireGuard Mesh</h3>
                <p class="dc-p">Public tunnels like ngrok expose your inference API to the internet. <strong>Tailscale</strong> builds a private, end-to-end encrypted WireGuard tunnel directly to your laptop.</p>
                <ul class="dc-list">
                  <li>Private MagicDNS HTTPS endpoint (<span class="mono">*.ts.net/v1</span>)</li>
                  <li>Auth keys stay scoped &amp; expire automatically</li>
                  <li>Direct SSH + OpenAI-compatible API over one mesh</li>
                </ul>
              </div>
            </div>
            <div class="deep-foot {f_cls}">
              <span class="pill pill-green mono">RESULT</span>
              <span>Private, uncensored 35B AI endpoint that feels 100% local inside OpenCode.</span>
            </div>
            """,
            progress_pct=55 + st,
            extra_css="""
            .two-col { display:grid; grid-template-columns:1fr 1fr; gap:36px; margin-top:40px; flex:1; }
            .deep-card { background:#1D1D1D; border:1px solid #3D3D3D; border-top:3px solid #E95420; padding:38px 40px; display:flex; flex-direction:column; }
            .deep-card h3 { font-size:32px; font-weight:500; margin-bottom:18px; }
            .dc-p { font-size:20px; font-weight:300; line-height:1.5; color:#D4D4D4; margin-bottom:28px; }
            .dc-p strong { color:#FFFFFF; font-weight:500; }
            .dc-list { list-style:none; display:flex; flex-direction:column; gap:18px; }
            .dc-list li { font-size:19px; font-weight:300; color:#E0E0E0; padding-left:22px; position:relative; line-height:1.4; }
            .dc-list li::before { content:"■"; position:absolute; left:0; top:3px; font-size:10px; color:#E95420; }
            .deep-foot { margin-top:28px; display:flex; align-items:center; gap:18px; font-size:21px; color:#FFFFFF; font-weight:300; }
            """,
        )

    # 5. ANIMATED CTA: LIKE & SUBSCRIBE BEFORE LIVE DEMO (4 stages)
    for st in range(1, 5):
        like_on = "cta-btn-active" if st >= 2 else ""
        sub_on = "cta-btn-active" if st >= 3 else ""
        next_vis = "" if st >= 4 else "hidden-step"
        pages[EXT_DIR / f"cta_subscribe_s{st}.png"] = wrap_page(
            f"""
            <div class="cta-center">
              <div class="eyebrow">BEFORE THE LIVE TERMINAL LAB</div>
              <h2 class="title" style="font-size:66px;text-align:center;">Enjoying the guide?<br><span class="accent">Like &amp; Subscribe</span> to support the channel.</h2>
              <p class="subtitle" style="text-align:center;max-width:960px;">
                Every week we break down open-source AI, cloud GPUs, and terminal workflows — no fluff, pure hands-on engineering.
              </p>
              <div class="cta-actions">
                <div class="cta-btn {like_on}">
                  <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/>
                  </svg>
                  <span>LIKE THIS VIDEO</span>
                </div>
                <div class="cta-btn {sub_on}">
                  <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
                    <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
                  </svg>
                  <span>SUBSCRIBE &amp; HIT THE BELL</span>
                </div>
              </div>
              <div class="cta-next {next_vis}">
                <span class="pill pill-warm mono">NEXT UP · HANDS-ON DEMO</span>
                <span>Provisioning NVIDIA L4 + Tailscale + Qwen4-35B Live</span>
                <span class="accent" style="font-weight:700;">→</span>
              </div>
            </div>
            """,
            progress_pct=62,
            extra_css="""
            .cta-center { flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; }
            .cta-actions { display:flex; gap:36px; margin-top:52px; }
            .cta-btn {
              display:inline-flex; align-items:center; gap:18px;
              padding:26px 46px; font-size:24px; font-weight:700; letter-spacing:0.06em;
              background:#1D1D1D; color:#D4D4D4; border:2px solid #4A4A4A;
            }
            .cta-btn-active {
              background:#E95420; color:#FFFFFF; border-color:#FF7A4D;
              box-shadow:0 18px 50px rgba(233,84,32,0.42);
            }
            .cta-next {
              margin-top:56px; display:flex; align-items:center; gap:18px;
              font-size:24px; font-weight:300; color:#FFFFFF;
              padding-top:32px; border-top:1px solid #3D3D3D;
            }
            """,
        )

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        for out_p, html in pages.items():
            page.set_content(html, wait_until="networkidle")
            page.screenshot(path=str(out_p))
            print(f"[EXT] {out_p.name}")
        browser.close()


if __name__ == "__main__":
    main()
