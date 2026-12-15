import base64
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Projetos\colab2")
ASSETS = ROOT / "assets"
GPUS_DIR = ASSETS / "gpus"
SLIDES_DIR = ASSETS / "slides"
OVERLAYS_DIR = ASSETS / "overlays"
PREVIEWS_SCRATCH = Path(
    r"C:\Users\Daniel\.gemini\antigravity\brain\e41ca42d-6648-40b0-a481-dd0027694c70\scratch\previews"
)

CHANNEL_HANDLE = "@ColabAI"
TOPIC_TAG = "COLAB CLI · CLOUD GPU"
LOGO_PATH = ROOT / "logo.png"

OPENCODE_SVG = """<svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style="display:inline-block;vertical-align:middle;">
  <path fill-rule="evenodd" clip-rule="evenodd" d="M3 2H21V22H3V2ZM8 7V17H16V7H8Z" fill="#FFFFFF"/>
  <rect x="8" y="11" width="8" height="6" fill="#7A7A7A"/>
</svg>"""


def img_to_data_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Ubuntu+Mono:wght@400;700&family=Ubuntu:wght@300;400;500;700&display=swap');

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  width: 1920px;
  height: 1080px;
  overflow: hidden;
  background: #262626;
  color: #FFFFFF;
  font-family: 'Ubuntu', 'Segoe UI', sans-serif;
  position: relative;
  -webkit-font-smoothing: antialiased;
}

.bg-facets {
  position: absolute;
  left: 0;
  bottom: 0;
  width: 1920px;
  height: 360px;
  pointer-events: none;
  z-index: 0;
  opacity: 0.9;
}

.chrome-header {
  position: relative;
  z-index: 5;
  height: 76px;
  padding: 0 96px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #3D3D3D;
}

.chrome-handle {
  display: inline-flex;
  align-items: center;
  gap: 12px;
}

.chrome-logo {
  height: 38px;
  width: auto;
  display: block;
}

.chrome-topic {
  font-size: 16px;
  font-weight: 500;
  color: #9E9E9E;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.main-stage {
  position: relative;
  z-index: 5;
  padding: 58px 96px 56px 96px;
  height: calc(1080px - 76px - 4px);
  display: flex;
  flex-direction: column;
}

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  font-size: 16px;
  font-weight: 500;
  color: #AEA79F;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  margin-bottom: 22px;
}

.eyebrow::before {
  content: "";
  display: inline-block;
  width: 9px;
  height: 9px;
  background: #E95420;
}

h1.display {
  font-size: 76px;
  font-weight: 300;
  line-height: 1.1;
  letter-spacing: -0.015em;
  color: #FFFFFF;
}

h2.title {
  font-size: 56px;
  font-weight: 300;
  line-height: 1.15;
  letter-spacing: -0.01em;
  color: #FFFFFF;
}

.accent {
  color: #E95420;
}

.subtitle {
  font-size: 26px;
  font-weight: 300;
  line-height: 1.45;
  color: #D4D4D4;
  margin-top: 20px;
}

.mono {
  font-family: 'Ubuntu Mono', Consolas, monospace;
}

.pill {
  display: inline-flex;
  align-items: center;
  padding: 6px 16px;
  border-radius: 999px;
  font-size: 15px;
  font-weight: 500;
  letter-spacing: 0.04em;
}

.pill-orange {
  background: #E95420;
  color: #FFFFFF;
}

.pill-warm {
  background: #4A2615;
  color: #FFB08E;
  border: 1px solid #7A3B1E;
}

.pill-dark {
  background: #1B1B1B;
  color: #D4D4D4;
  border: 1px solid #3D3D3D;
}

.cta-link {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  font-size: 24px;
  font-weight: 400;
  color: #FFFFFF;
  margin-top: 34px;
}

.cta-link .arrow {
  color: #E95420;
  font-weight: 700;
}

.progress-track {
  position: absolute;
  left: 0;
  bottom: 0;
  width: 1920px;
  height: 4px;
  background: #333333;
  z-index: 20;
}

.progress-fill {
  height: 100%;
  background: #E95420;
}

.card-sharp {
  background: #1D1D1D;
  border-top: 2px solid #E95420;
  border-right: 1px solid #333333;
  border-bottom: 1px solid #333333;
  border-left: 1px solid #333333;
  padding: 32px;
}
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


def wrap_page(body_html: str, progress_pct: float, extra_css: str = "", transparent_body: bool = False) -> str:
    bg_override = "body { background: transparent !important; }" if transparent_body else ""
    facets = "" if transparent_body else BG_FACETS_SVG
    logo_uri = img_to_data_uri(LOGO_PATH)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
{BASE_CSS}
{bg_override}
{extra_css}
</style>
</head>
<body>
  {facets}
  <header class="chrome-header">
    <div class="chrome-handle"><img class="chrome-logo" src="{logo_uri}" alt="Google Colab"></div>
    <div class="chrome-topic">{TOPIC_TAG}</div>
  </header>
  <main class="main-stage">
    {body_html}
  </main>
  <div class="progress-track">
    <div class="progress-fill" style="width: {progress_pct}%;"></div>
  </div>
</body>
</html>
"""


def build_slides():
    gpu_t4 = img_to_data_uri(GPUS_DIR / "gpu_t4.jpg")
    gpu_l4 = img_to_data_uri(GPUS_DIR / "gpu_l4.jpg")
    gpu_a100 = img_to_data_uri(GPUS_DIR / "gpu_a100.jpg")
    gpu_h100 = img_to_data_uri(GPUS_DIR / "gpu_h100.jpg")
    gpu_g4 = img_to_data_uri(GPUS_DIR / "gpu_g4_rtx_pro_6000.jpg")

    slides = {}

    # 01 HOOK HERO
    slides[SLIDES_DIR / "01_hook_hero.png"] = wrap_page(
        f"""
        <div class="hero-grid">
          <div class="hero-left">
            <div class="eyebrow">GOOGLE COLAB · CLOUD GPU TUTORIAL</div>
            <h1 class="display">Skip the $10,000 GPU rig.<br><span class="accent">Run uncensored AI from your terminal.</span></h1>
            <p class="subtitle">
              Provision NVIDIA T4, L4, A100, H100, and 96 GB Blackwell GPUs on demand via <span class="mono" style="color:#FFFFFF;">colab-cli</span> — and run <strong style="color:#FFFFFF;font-weight:500;">Qwen4-35B Abliterated</strong> at 45 tok/s with zero local hardware investment.
            </p>
            <div class="hero-stats">
              <div class="stat">
                <div class="stat-val accent">96 GB</div>
                <div class="stat-lbl">MAX CLOUD VRAM</div>
              </div>
              <div class="stat">
                <div class="stat-val">44.9 <span style="font-size:24px;color:#AEA79F;">tok/s</span></div>
                <div class="stat-lbl">QWEN4-35B ON L4</div>
              </div>
              <div class="stat">
                <div class="stat-val">$0</div>
                <div class="stat-lbl">HARDWARE UPFRONT</div>
              </div>
            </div>
            <div class="cta-link">
              <span>Google Colab CLI + Tailscale + OpenCode</span>
              <span class="arrow">→</span>
            </div>
          </div>
          <div class="hero-right">
            <div class="hero-gpu-frame">
              <img src="{gpu_h100}" alt="Cloud GPU">
              <div class="hero-gpu-caption">
                <span class="pill pill-orange">CLOUD DATACENTER GPU</span>
                <span class="mono" style="color:#D4D4D4;font-size:15px;">colab new -s qwen4 --gpu L4</span>
              </div>
            </div>
          </div>
        </div>
        """,
        progress_pct=5,
        extra_css="""
        .hero-grid {
          display: grid;
          grid-template-columns: 1.15fr 0.85fr;
          gap: 64px;
          align-items: center;
          flex: 1;
        }
        .hero-stats {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 24px;
          margin-top: 44px;
          padding-top: 32px;
          border-top: 1px solid #3D3D3D;
        }
        .stat-val {
          font-size: 46px;
          font-weight: 300;
          color: #FFFFFF;
        }
        .stat-lbl {
          font-size: 13px;
          letter-spacing: 0.12em;
          color: #9E9E9E;
          margin-top: 6px;
        }
        .hero-gpu-frame {
          background: #111111;
          border: 1px solid #3D3D3D;
          border-top: 3px solid #E95420;
          padding: 18px;
          box-shadow: 0 28px 70px rgba(0,0,0,0.55);
        }
        .hero-gpu-frame img {
          width: 100%;
          display: block;
        }
        .hero-gpu-caption {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding-top: 16px;
          margin-top: 14px;
          border-top: 1px solid #2A2A2A;
        }
        """,
    )

    # 02 WHAT YOU'LL LEARN
    slides[SLIDES_DIR / "02_what_youll_learn.png"] = wrap_page(
        """
        <div class="eyebrow">WHAT YOU'LL LEARN</div>
        <h2 class="title">From zero local hardware to a <span class="accent">private AI endpoint</span></h2>
        <p class="subtitle">Four steps to turn Google Colab into an on-demand GPU backend controlled straight from your terminal.</p>
        <div class="cards-4">
          <div class="card-sharp">
            <div class="card-num">01</div>
            <h3>What is Google Colab</h3>
            <p>How Colab provisions cloud Linux VMs with datacenter NVIDIA GPUs and persistent Google Drive storage.</p>
            <div class="card-tag mono">colab.research.google.com</div>
          </div>
          <div class="card-sharp">
            <div class="card-num">02</div>
            <h3>GPUs & Google AI Plans</h3>
            <p>Compare T4 (16 GB), L4 (24 GB), A100 (80 GB), H100 (80 GB), and G4 Blackwell (96 GB) across Free & AI Plans.</p>
            <div class="card-tag mono">Free · Plus · Pro · Ultra</div>
          </div>
          <div class="card-sharp">
            <div class="card-num">03</div>
            <h3>Google Colab CLI Setup</h3>
            <p>Install <span class="mono">google-colab-cli</span>, spin up GPU sessions, mount Drive, and stream execution from PowerShell or Bash.</p>
            <div class="card-tag mono">uv tool install google-colab-cli</div>
          </div>
          <div class="card-sharp">
            <div class="card-num">04</div>
            <h3>Qwen4 Abliterated Live</h3>
            <p>Compile <span class="mono">llama.cpp</span> for CUDA, expose an OpenAI-compatible API via Tailscale, and chat in OpenCode.</p>
            <div class="card-tag mono">Qwen4-35B-A3B · 44.9 tok/s</div>
          </div>
        </div>
        """,
        progress_pct=12,
        extra_css="""
        .cards-4 {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 28px;
          margin-top: 54px;
          flex: 1;
          align-items: stretch;
        }
        .card-sharp {
          display: flex;
          flex-direction: column;
        }
        .card-num {
          font-size: 56px;
          font-weight: 300;
          color: #555555;
          line-height: 1;
          margin-bottom: 28px;
        }
        .card-sharp h3 {
          font-size: 28px;
          font-weight: 500;
          color: #FFFFFF;
          margin-bottom: 16px;
        }
        .card-sharp p {
          font-size: 20px;
          font-weight: 300;
          line-height: 1.5;
          color: #D4D4D4;
          flex: 1;
        }
        .card-tag {
          margin-top: 28px;
          padding-top: 18px;
          border-top: 1px solid #333333;
          font-size: 15px;
          color: #E95420;
        }
        """,
    )

    # 03 WHAT IS COLAB (Local Rig vs Cloud Colab)
    slides[SLIDES_DIR / "03_what_is_colab.png"] = wrap_page(
        """
        <div class="eyebrow">1 · WHY GOOGLE COLAB</div>
        <h2 class="title">Cloud NVIDIA GPUs without <span class="accent">buying a local workstation</span></h2>
        <p class="subtitle">Google Colab gives you instant, isolated Linux containers backed by datacenter GPUs — now accessible without even opening a browser.</p>
        <div class="compare-grid">
          <div class="compare-box muted-box">
            <div class="box-header">
              <span class="pill pill-dark">TRADITIONAL APPROACH</span>
              <h3>Local GPU Rig</h3>
            </div>
            <ul class="cmp-list">
              <li><strong>$2,000 – $10,000+</strong> upfront for 24–96 GB VRAM</li>
              <li><strong>450W–1000W</strong> heat, fan noise, and electricity bills</li>
              <li><strong>Fixed VRAM ceiling</strong> — outgrown by every new model release</li>
              <li><strong>Hours of CUDA</strong> driver & dependency troubleshooting</li>
            </ul>
          </div>
          <div class="compare-box highlight-box">
            <div class="box-header">
              <span class="pill pill-orange">RECOMMENDED</span>
              <h3>Google Colab + CLI</h3>
            </div>
            <ul class="cmp-list">
              <li><strong>$0 hardware investment</strong> — start free on T4 (16 GB VRAM)</li>
              <li><strong>Swap GPUs in seconds</strong> — L4, A100, H100, or G4 (96 GB)</li>
              <li><strong>Google Drive cache</strong> — download GGUF models once, reuse anytime</li>
              <li><strong>Native CLI workflow</strong> — scriptable, reproducible, pay only when active</li>
            </ul>
          </div>
        </div>
        """,
        progress_pct=20,
        extra_css="""
        .compare-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 36px;
          margin-top: 48px;
          flex: 1;
        }
        .compare-box {
          padding: 40px 44px;
          display: flex;
          flex-direction: column;
        }
        .muted-box {
          background: #1D1D1D;
          border: 1px solid #3D3D3D;
          border-top: 2px solid #666666;
        }
        .highlight-box {
          background: #231915;
          border: 1px solid #7A3B1E;
          border-top: 3px solid #E95420;
        }
        .box-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding-bottom: 24px;
          border-bottom: 1px solid #3D3D3D;
          margin-bottom: 28px;
        }
        .box-header h3 {
          font-size: 34px;
          font-weight: 400;
        }
        .cmp-list {
          list-style: none;
          display: flex;
          flex-direction: column;
          gap: 24px;
        }
        .cmp-list li {
          font-size: 22px;
          font-weight: 300;
          line-height: 1.45;
          color: #D4D4D4;
          padding-left: 24px;
          position: relative;
        }
        .cmp-list li::before {
          content: "■";
          position: absolute;
          left: 0;
          top: 2px;
          font-size: 12px;
          color: #666666;
        }
        .highlight-box .cmp-list li::before {
          color: #E95420;
        }
        .cmp-list strong {
          color: #FFFFFF;
          font-weight: 500;
        }
        """,
    )

    # 04 GPU HARDWARE SHOWCASE (ALL 5 GPUS WITH STUDIO RENDERS + VRAM BARS)
    gpus_meta = [
        ("NVIDIA T4", "16 GB", 17, "GDDR6 · Turing", "FREE TIER", gpu_t4, False, "Best for 7B–14B models & testing"),
        ("NVIDIA L4", "24 GB", 25, "GDDR6 · Ada", "USED IN THIS LAB", gpu_l4, True, "Sweet spot: Qwen4-35B MoE @ 45 tok/s"),
        ("NVIDIA A100", "40–80 GB", 83, "HBM2e · Ampere", "COLAB PRO", gpu_a100, False, "Heavy fine-tuning & 70B quants"),
        ("NVIDIA H100", "80 GB", 83, "HBM3 · Hopper", "COLAB PRO+", gpu_h100, False, "Flagship FP8 throughput & training"),
        ("G4 · RTX PRO 6000", "96 GB", 100, "GDDR7 · Blackwell", "COLAB PRO+", gpu_g4, False, "Massive 96 GB VRAM for huge LLMs"),
    ]
    gpu_cards_html = ""
    for name, vram, pct, arch, badge, uri, featured, note in gpus_meta:
        cls = "gpu-col featured" if featured else "gpu-col"
        pill_cls = "pill pill-orange" if featured else "pill pill-dark"
        gpu_cards_html += f"""
        <div class="{cls}">
          <div class="gpu-img-wrap">
            <img src="{uri}" alt="{name}">
          </div>
          <div class="gpu-body">
            <span class="{pill_cls}" style="font-size:12px;padding:4px 12px;">{badge}</span>
            <div class="gpu-name">{name}</div>
            <div class="gpu-arch mono">{arch}</div>
            <div class="vram-row">
              <span class="vram-num">{vram}</span>
              <span class="vram-lbl">VRAM</span>
            </div>
            <div class="vram-bar-bg">
              <div class="vram-bar-fill" style="width:{pct}%;"></div>
            </div>
            <div class="gpu-note">{note}</div>
          </div>
        </div>
        """

    slides[SLIDES_DIR / "04_gpu_hardware_showcase.png"] = wrap_page(
        f"""
        <div class="eyebrow">2 · AVAILABLE CLOUD HARDWARE</div>
        <h2 class="title">From 16 GB Free to <span class="accent">96 GB Blackwell VRAM</span></h2>
        <p class="subtitle">Pick the exact NVIDIA datacenter GPU your model needs — switch cards with a single <span class="mono" style="color:#FFFFFF;">--gpu</span> flag.</p>
        <div class="gpu-grid-5">
          {gpu_cards_html}
        </div>
        """,
        progress_pct=32,
        extra_css="""
        .gpu-grid-5 {
          display: grid;
          grid-template-columns: repeat(5, 1fr);
          gap: 20px;
          margin-top: 38px;
          flex: 1;
        }
        .gpu-col {
          background: #1B1B1B;
          border: 1px solid #363636;
          border-top: 2px solid #555555;
          display: flex;
          flex-direction: column;
        }
        .gpu-col.featured {
          background: #241914;
          border: 1px solid #E95420;
          border-top: 4px solid #E95420;
          box-shadow: 0 18px 40px rgba(233, 84, 32, 0.16);
        }
        .gpu-img-wrap {
          background: #111111;
          padding: 12px;
          border-bottom: 1px solid #2E2E2E;
        }
        .gpu-img-wrap img {
          width: 100%;
          height: 185px;
          object-fit: cover;
          display: block;
        }
        .gpu-body {
          padding: 20px;
          display: flex;
          flex-direction: column;
          flex: 1;
        }
        .gpu-body .pill {
          align-self: flex-start;
        }
        .gpu-name {
          font-size: 24px;
          font-weight: 500;
          color: #FFFFFF;
          margin-top: 14px;
        }
        .gpu-arch {
          font-size: 14px;
          color: #9E9E9E;
          margin-top: 4px;
        }
        .vram-row {
          display: flex;
          align-items: baseline;
          gap: 8px;
          margin-top: 22px;
        }
        .vram-num {
          font-size: 36px;
          font-weight: 700;
          color: #FFFFFF;
        }
        .gpu-col.featured .vram-num {
          color: #E95420;
        }
        .vram-lbl {
          font-size: 13px;
          letter-spacing: 0.1em;
          color: #9E9E9E;
        }
        .vram-bar-bg {
          width: 100%;
          height: 6px;
          background: #2F2F2F;
          margin-top: 10px;
        }
        .vram-bar-fill {
          height: 100%;
          background: #E95420;
        }
        .gpu-note {
          margin-top: auto;
          padding-top: 18px;
          font-size: 16px;
          font-weight: 300;
          line-height: 1.4;
          color: #D4D4D4;
        }
        """,
    )

    # INDIVIDUAL GPU SPOTLIGHT CARDS (for dynamic zoom/carousel animation in video)
    spotlight_specs = [
        ("card_t4.png", "NVIDIA Tesla T4", "16 GB GDDR6", "Turing Architecture · 70W", "FREE TIER & PAID", "Ideal entry point: $0 to test notebooks, run quantized 7B–14B models, and experiment with Colab CLI.", "colab new --gpu T4", gpu_t4, 34),
        ("card_l4.png", "NVIDIA L4", "24 GB GDDR6", "Ada Lovelace (sm_89) · 72W", "USED IN THIS TUTORIAL · ~2.73 CU/hr", "The price-to-performance champion on Colab. Runs Qwen4-35B-A3B Abliterated at ~45 tok/s with 16K context.", "colab new -s qwen4 --gpu L4", gpu_l4, 36),
        ("card_a100.png", "NVIDIA A100", "40 GB / 80 GB HBM2e", "Ampere Architecture · 2 TB/s", "COLAB PRO / PAY-AS-YOU-GO", "Workhorse datacenter accelerator for heavy LoRA fine-tuning, batch inference, and large 70B quantized models.", "colab new --gpu A100", gpu_a100, 38),
        ("card_h100.png", "NVIDIA H100", "80 GB HBM3", "Hopper Architecture · FP8 Transformer Engine", "COLAB PRO+ PRIORITY", "Flagship AI training and ultra-fast inference card — hardware that costs $25,000+ to buy locally.", "colab new --gpu H100", gpu_h100, 40),
        ("card_g4.png", "G4 · NVIDIA RTX PRO 6000", "96 GB GDDR7", "Blackwell Architecture · Server Edition", "COLAB PRO+ · HIGHEST VRAM", "Massive 96 GB unified VRAM pool for unquantized models, massive context windows, and generative video workflows.", "colab new --gpu G4", gpu_g4, 42),
    ]
    for fname, name, vram, arch, tier, desc, cmd, uri, prog in spotlight_specs:
        slides[GPUS_DIR / fname] = wrap_page(
            f"""
            <div class="eyebrow">HARDWARE SPOTLIGHT · GOOGLE COLAB</div>
            <div class="spot-grid">
              <div class="spot-img-box">
                <img src="{uri}" alt="{name}">
              </div>
              <div class="spot-info">
                <span class="pill pill-orange" style="align-self:flex-start;margin-bottom:24px;">{tier}</span>
                <h2 class="title" style="font-size:64px;">{name}</h2>
                <div class="spot-vram accent">{vram}</div>
                <div class="spot-arch mono">{arch}</div>
                <p class="subtitle" style="margin-top:28px;">{desc}</p>
                <div class="cmd-strip mono">
                  <span style="color:#E95420;">$</span> {cmd}
                </div>
              </div>
            </div>
            """,
            progress_pct=prog,
            extra_css="""
            .spot-grid {
              display: grid;
              grid-template-columns: 1.05fr 0.95fr;
              gap: 64px;
              align-items: center;
              flex: 1;
            }
            .spot-img-box {
              background: #111111;
              border: 1px solid #3D3D3D;
              border-top: 3px solid #E95420;
              padding: 20px;
              box-shadow: 0 30px 70px rgba(0,0,0,0.6);
            }
            .spot-img-box img {
              width: 100%;
              display: block;
            }
            .spot-info {
              display: flex;
              flex-direction: column;
            }
            .spot-vram {
              font-size: 54px;
              font-weight: 700;
              margin-top: 16px;
            }
            .spot-arch {
              font-size: 20px;
              color: #9E9E9E;
              margin-top: 8px;
            }
            .cmd-strip {
              margin-top: 40px;
              background: #300A24;
              border: 1px solid #5A284A;
              padding: 20px 26px;
              font-size: 22px;
              color: #FFFFFF;
            }
            """,
        )

    # 05 GOOGLE AI PLANS & COLAB TIERS
    slides[SLIDES_DIR / "05_google_ai_plans.png"] = wrap_page(
        """
        <div class="eyebrow">3 · GOOGLE AI PLANS & COMPUTE UNITS</div>
        <h2 class="title">How Colab plans work inside <span class="accent">Google AI Plans</span></h2>
        <p class="subtitle">Monthly Compute Units (CUs) are bundled into Google One AI subscriptions — and stack with standalone Colab Pro or Pay-As-You-Go.</p>
        <table class="u-table">
          <thead>
            <tr>
              <th>PLAN TIER</th>
              <th>FREE TIER</th>
              <th>GOOGLE AI PLUS</th>
              <th class="rec-col">GOOGLE AI PRO <span class="pill pill-orange" style="margin-left:10px;font-size:11px;padding:3px 10px;">RECOMMENDED</span></th>
              <th>GOOGLE AI ULTRA</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td class="row-lbl">MONTHLY COMPUTE UNITS</td>
              <td>Dynamic Free Quota</td>
              <td class="mono">50 CUs / mo</td>
              <td class="rec-col mono" style="color:#FFFFFF;font-weight:700;">200 CUs / mo</td>
              <td class="mono">1,000 – 2,000 CUs / mo</td>
            </tr>
            <tr>
              <td class="row-lbl">GPU ACCESS</td>
              <td>NVIDIA T4 (16 GB)</td>
              <td>T4 · L4 (24 GB)</td>
              <td class="rec-col" style="color:#FFFFFF;">T4 · L4 · A100 (40/80 GB)</td>
              <td>Priority H100 & G4 (96 GB)</td>
            </tr>
            <tr>
              <td class="row-lbl">L4 RUNTIME ESTIMATE</td>
              <td>—</td>
              <td class="mono">~18 hrs / mo</td>
              <td class="rec-col mono" style="color:#FFB08E;">~73 hrs / mo (2.73 CU/hr)</td>
              <td class="mono">360+ hrs / mo</td>
            </tr>
            <tr>
              <td class="row-lbl">COLAB CLI & TERMINAL</td>
              <td><span class="pill pill-orange" style="font-size:13px;padding:3px 12px;">Yes</span></td>
              <td><span class="pill pill-orange" style="font-size:13px;padding:3px 12px;">Yes</span></td>
              <td class="rec-col"><span class="pill pill-orange" style="font-size:13px;padding:3px 12px;">Yes</span></td>
              <td><span class="pill pill-orange" style="font-size:13px;padding:3px 12px;">Yes + Background 24h</span></td>
            </tr>
            <tr>
              <td class="row-lbl">BUNDLED EXTRAS</td>
              <td>Basic Colab</td>
              <td>Gemini + Storage</td>
              <td class="rec-col">Gemini Advanced + 2 TB Drive</td>
              <td>Max AI Limits + Priority Queue</td>
            </tr>
          </tbody>
        </table>
        <div class="table-footnote">
          <span class="pill pill-warm">STACKABLE CREDITS</span>
          <span>Existing Colab Pro (100 CUs), Pro+ (600 CUs), and Pay-As-You-Go balances combine seamlessly at <span class="mono" style="color:#FFFFFF;">one.google.com/about/google-ai-plans</span></span>
        </div>
        """,
        progress_pct=48,
        extra_css="""
        .u-table {
          width: 100%;
          border-collapse: collapse;
          margin-top: 38px;
        }
        .u-table th {
          text-align: left;
          font-size: 14px;
          font-weight: 500;
          letter-spacing: 0.12em;
          color: #9E9E9E;
          padding: 20px 22px;
          border-bottom: 2px solid #3D3D3D;
        }
        .u-table td {
          font-size: 20px;
          font-weight: 300;
          color: #D4D4D4;
          padding: 24px 22px;
          border-bottom: 1px solid #363636;
        }
        .u-table .row-lbl {
          font-size: 14px;
          font-weight: 500;
          letter-spacing: 0.1em;
          color: #AEA79F;
        }
        .u-table th.rec-col {
          background: #3D2214;
          color: #FFFFFF;
          border-top: 3px solid #E95420;
          border-bottom: 2px solid #E95420;
        }
        .u-table td.rec-col {
          background: #321C11;
          border-bottom: 1px solid #59321E;
        }
        .table-footnote {
          margin-top: auto;
          display: flex;
          align-items: center;
          gap: 18px;
          font-size: 18px;
          color: #AEA79F;
        }
        """,
    )

    # 06 COLAB CLI INSTALL
    slides[SLIDES_DIR / "06_colab_cli_install.png"] = wrap_page(
        """
        <div class="eyebrow">4 · INSTALLING GOOGLE COLAB CLI</div>
        <h2 class="title">Control Colab GPUs directly <span class="accent">from your terminal</span></h2>
        <div class="cli-grid">
          <div class="ubuntu-term">
            <div class="term-bar">
              <div class="term-left"><span style="color:#E95420;">■</span> colab-cli-setup</div>
              <div class="term-center mono">dev@workstation: ~</div>
              <div class="term-dots">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot close">×</span>
              </div>
            </div>
            <div class="term-body mono">
              <div class="t-comment"># 1. Install with uv (recommended) or pip</div>
              <div><span class="t-prompt">$</span> uv tool install google-colab-cli</div>
              <div class="t-muted">Installed 1 executable: colab</div>
              <br>
              <div class="t-comment"># 2. Verify installation &amp; authenticate once</div>
              <div><span class="t-prompt">$</span> colab version</div>
              <div class="t-muted">google-colab-cli 0.2.x</div>
              <br>
              <div class="t-comment"># 3. Provision an NVIDIA L4 GPU session</div>
              <div><span class="t-prompt">$</span> colab new -s qwen4 --gpu L4</div>
              <div class="t-ok">[colab] Creating session 'qwen4'...</div>
              <div class="t-ok">[colab] Session READY.</div>
              <br>
              <div class="t-comment"># 4. Mount Google Drive for persistent GGUF models</div>
              <div><span class="t-prompt">$</span> colab drivemount -s qwen4</div>
              <div class="t-ok">Mounted at /content/drive</div>
            </div>
          </div>
          <div class="cli-side">
            <div class="cmd-card">
              <div class="mono cmd-key">colab new --gpu L4</div>
              <div class="cmd-desc">Spins up a fresh cloud GPU VM (T4, L4, A100, H100, G4).</div>
            </div>
            <div class="cmd-card">
              <div class="mono cmd-key">colab drivemount</div>
              <div class="cmd-desc">Links Google Drive so huge models stay cached between runs.</div>
            </div>
            <div class="cmd-card">
              <div class="mono cmd-key">colab exec -f script.py</div>
              <div class="cmd-desc">Streams local Python scripts directly onto the remote GPU.</div>
            </div>
            <div class="cmd-card">
              <div class="mono cmd-key">colab usage / colab stop</div>
              <div class="cmd-desc">Monitors CU/hr burn rate and releases the VM instantly.</div>
            </div>
          </div>
        </div>
        """,
        progress_pct=58,
        extra_css="""
        .cli-grid {
          display: grid;
          grid-template-columns: 1.25fr 0.75fr;
          gap: 36px;
          margin-top: 38px;
          flex: 1;
        }
        .ubuntu-term {
          border-radius: 6px;
          overflow: hidden;
          border: 1px solid #4A4A4A;
          box-shadow: 0 24px 60px rgba(0,0,0,0.55);
          display: flex;
          flex-direction: column;
        }
        .term-bar {
          height: 44px;
          background: #333333;
          padding: 0 18px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          font-size: 15px;
          color: #D4D4D4;
        }
        .term-dots {
          display: flex;
          gap: 8px;
        }
        .dot {
          width: 16px;
          height: 16px;
          border-radius: 50%;
          background: #555555;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          font-size: 12px;
          color: #FFFFFF;
        }
        .dot.close {
          background: #E95420;
        }
        .term-body {
          background: #300A24;
          padding: 32px 34px;
          font-size: 21px;
          line-height: 1.6;
          color: #FFFFFF;
          flex: 1;
        }
        .t-comment { color: #AEA79F; }
        .t-prompt { color: #8AE234; font-weight: 700; margin-right: 10px; }
        .t-muted { color: #D3D7CF; }
        .t-ok { color: #FFB08E; }
        .cli-side {
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          gap: 18px;
        }
        .cmd-card {
          background: #1D1D1D;
          border: 1px solid #363636;
          border-left: 3px solid #E95420;
          padding: 22px 24px;
        }
        .cmd-key {
          font-size: 20px;
          font-weight: 700;
          color: #FFFFFF;
          margin-bottom: 8px;
        }
        .cmd-desc {
          font-size: 17px;
          font-weight: 300;
          color: #D4D4D4;
          line-height: 1.4;
        }
        """,
    )

    # 07 ARCHITECTURE DIAGRAM (Colab L4 + llama.cpp + Tailscale + OpenCode)
    slides[SLIDES_DIR / "07_architecture_diagram.png"] = wrap_page(
        """
        <div class="eyebrow">5 · HOW IT WORKS · FULL STACK ARCHITECTURE</div>
        <h2 class="title">Private, uncensored <span class="accent">Qwen4-35B</span> over encrypted mesh</h2>
        <p class="subtitle">Zero exposed public ports. Your local OpenCode client talks to Colab's L4 GPU over Tailscale HTTPS.</p>
        <div class="arch-flow">
          <div class="arch-node">
            <div class="node-idx">01 · LOCAL MACHINE</div>
            <h3>Terminal + OpenCode</h3>
            <p>Runs <span class="mono">colab-cli</span> to manage the VM and connects OpenCode to your private OpenAI-compatible URL.</p>
            <div class="node-pills">
              <span class="pill pill-dark mono">opencode.json</span>
              <span class="pill pill-dark mono">PowerShell / Bash</span>
            </div>
          </div>
          <div class="arch-arrow">
            <div class="arrow-label mono">HTTPS / MagicDNS</div>
            <div class="arrow-line">━━━━━━━▶</div>
            <div class="arrow-sub">Tailscale Mesh Tunnel</div>
          </div>
          <div class="arch-node featured-node">
            <div class="node-idx" style="color:#E95420;">02 · GOOGLE COLAB L4 (24 GB)</div>
            <h3>llama-server (CUDA sm_89)</h3>
            <p>Compiles <span class="mono">llama.cpp</span> natively for Ada Lovelace with Flash Attention &amp; Q8_0 KV cache.</p>
            <div class="node-pills">
              <span class="pill pill-orange mono">44.9 tok/s</span>
              <span class="pill pill-warm mono">16K Context</span>
              <span class="pill pill-warm mono">-ngl 99 -fa on</span>
            </div>
          </div>
          <div class="arch-arrow">
            <div class="arrow-label mono">/content/drive</div>
            <div class="arrow-line">◀━━━━━━━</div>
            <div class="arrow-sub">Persistent GGUF Cache</div>
          </div>
          <div class="arch-node">
            <div class="node-idx">03 · GOOGLE DRIVE</div>
            <h3>Qwen4-35B-A3B Abliterated</h3>
            <p>Uncensored Mixture-of-Experts model (35B total / 3B active) quantized in <span class="mono">UD-IQ4_XS</span>.</p>
            <div class="node-pills">
              <span class="pill pill-dark mono">Uncensored</span>
              <span class="pill pill-dark mono">Zero Re-download</span>
            </div>
          </div>
        </div>
        <div class="arch-footer">
          <span class="pill pill-orange">PRIVACY FIRST</span>
          <span>Tailscale auth keys stay ephemeral; stop the VM anytime with <span class="mono" style="color:#FFFFFF;">colab stop</span> to halt Compute Unit billing.</span>
        </div>
        """,
        progress_pct=68,
        extra_css="""
        .arch-flow {
          display: grid;
          grid-template-columns: 1fr 200px 1.15fr 200px 1fr;
          align-items: center;
          gap: 12px;
          margin-top: 56px;
          flex: 1;
        }
        .arch-node {
          background: #1D1D1D;
          border: 1px solid #3D3D3D;
          border-top: 2px solid #666666;
          padding: 32px 28px;
          min-height: 360px;
          display: flex;
          flex-direction: column;
        }
        .arch-node.featured-node {
          background: #251914;
          border: 1px solid #E95420;
          border-top: 4px solid #E95420;
        }
        .node-idx {
          font-size: 13px;
          font-weight: 500;
          letter-spacing: 0.14em;
          color: #9E9E9E;
          margin-bottom: 16px;
        }
        .arch-node h3 {
          font-size: 28px;
          font-weight: 500;
          color: #FFFFFF;
          margin-bottom: 16px;
        }
        .arch-node p {
          font-size: 19px;
          font-weight: 300;
          line-height: 1.5;
          color: #D4D4D4;
          flex: 1;
        }
        .node-pills {
          display: flex;
          flex-wrap: wrap;
          gap: 10px;
          margin-top: 24px;
        }
        .arch-arrow {
          text-align: center;
        }
        .arrow-label {
          font-size: 14px;
          color: #FFFFFF;
          margin-bottom: 8px;
        }
        .arrow-line {
          font-size: 26px;
          color: #E95420;
          letter-spacing: -2px;
        }
        .arrow-sub {
          font-size: 13px;
          color: #9E9E9E;
          margin-top: 8px;
        }
        .arch-footer {
          margin-top: auto;
          display: flex;
          align-items: center;
          gap: 18px;
          font-size: 19px;
          color: #D4D4D4;
        }
        """,
    )

    # 08 OUTRO SUMMARY & REFERENCES
    slides[SLIDES_DIR / "08_outro_summary.png"] = wrap_page(
        """
        <div class="eyebrow">SUMMARY &amp; RESOURCES</div>
        <h2 class="title">Cloud-grade AI, <span class="accent">zero hardware lock-in</span></h2>
        <div class="outro-grid">
          <div class="card-sharp">
            <div class="outro-k">BENCHMARK OBSERVED</div>
            <div class="outro-big accent">44.9 tok/s</div>
            <p class="outro-p">Qwen4-35B-A3B Abliterated (UD-IQ4_XS) running on a single Colab NVIDIA L4 (24 GB) with 16K context.</p>
          </div>
          <div class="card-sharp">
            <div class="outro-k">COMPUTE COST</div>
            <div class="outro-big">2.73 <span style="font-size:26px;color:#AEA79F;">CU/hr</span></div>
            <p class="outro-p">Over 70 hours of L4 GPU runtime per month on Google AI Pro (200 CUs) — or start free on T4.</p>
          </div>
          <div class="card-sharp">
            <div class="outro-k">OFFICIAL REFERENCES</div>
            <ul class="ref-list mono">
              <li><span>→</span> colab.research.google.com</li>
              <li><span>→</span> developers.googleblog.com (Colab CLI)</li>
              <li><span>→</span> one.google.com/about/google-ai-plans</li>
              <li><span>→</span> tailscale.com · opencode.ai</li>
            </ul>
          </div>
        </div>
        <div class="outro-cta">
          <span class="pill pill-orange" style="font-size:17px;padding:10px 24px;">SCRIPT &amp; CONFIG IN DESCRIPTION</span>
          <span style="font-size:24px;font-weight:300;color:#FFFFFF;">Run <span class="mono accent">colab stop</span> when done to save your compute units.</span>
        </div>
        """,
        progress_pct=100,
        extra_css="""
        .outro-grid {
          display: grid;
          grid-template-columns: 1fr 1fr 1.25fr;
          gap: 32px;
          margin-top: 48px;
          flex: 1;
        }
        .outro-k {
          font-size: 14px;
          letter-spacing: 0.14em;
          color: #9E9E9E;
          margin-bottom: 18px;
        }
        .outro-big {
          font-size: 62px;
          font-weight: 300;
          color: #FFFFFF;
          margin-bottom: 18px;
        }
        .outro-p {
          font-size: 20px;
          font-weight: 300;
          line-height: 1.5;
          color: #D4D4D4;
        }
        .ref-list {
          list-style: none;
          display: flex;
          flex-direction: column;
          gap: 18px;
          font-size: 19px;
          color: #D4D4D4;
          margin-top: 8px;
        }
        .ref-list span {
          color: #E95420;
          margin-right: 10px;
        }
        .outro-cta {
          margin-top: 44px;
          padding-top: 32px;
          border-top: 1px solid #3D3D3D;
          display: flex;
          align-items: center;
          gap: 28px;
        }
        """,
    )

    # 09 TERMINAL FRAME OVERLAY (TRANSPARENT CENTER FOR COMPOSITING OVER VIDEO1-VIDEO7)
    # Plus two realistic preview composites showing video5 (Ubuntu CLI) & video7 (OpenCode native identity)!
    logo_uri = img_to_data_uri(LOGO_PATH)

    def make_terminal_overlay(
        lab_num: str,
        lab_title: str,
        callout_pill: str,
        callout_note: str,
        progress: float,
        bg_img_uri: str | None = None,
        transparent_center: bool = False,
        theme: str = "ubuntu",
    ):
        center_content = (
            f'<img src="{bg_img_uri}" style="width:100%;height:100%;object-fit:cover;display:block;">'
            if bg_img_uri
            else ""
        )
        is_oc = theme == "opencode"
        bar_bg = "#141414" if is_oc else "#333333"
        border_col = "#2E2E2E" if is_oc else "#4A4A4A"
        bar_left = (
            f'<div style="display:inline-flex;align-items:center;gap:10px;" class="mono">{OPENCODE_SVG}<span><span style="color:#8C8C8C;">open</span><span style="color:#FFFFFF;font-weight:700;">code</span></span></div>'
            if is_oc
            else '<div><span style="color:#E95420;">■</span> colab-lab</div>'
        )
        bar_center = (
            '<div class="mono" style="color:#9E9E9E;">OC | <span style="color:#FFFFFF;">Qwen4-35B-A3B Abliterated (Colab L4)</span></div>'
            if is_oc
            else '<div class="mono">qwen4@colab-l4: ~</div>'
        )
        bar_right = (
            '<div style="display:inline-flex;align-items:center;gap:10px;font-size:13px;" class="mono"><span style="color:#7AA2F7;">● Build</span><span style="color:#666;">|</span><span style="color:#D4D4D4;">Colab L4 (Tailscale)</span></div>'
            if is_oc
            else '<div class="dots"><span class="dot"></span><span class="dot"></span><span class="dot close">×</span></div>'
        )
        pill_style = (
            'background:#1A1F2E;color:#7AA2F7;border:1px solid #3B4C73;'
            if is_oc
            else ''
        )
        pill_cls = "pill mono" if is_oc else "pill pill-orange mono"

        if transparent_center:
            return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><style>
{BASE_CSS}
body {{ background: transparent !important; }}
.frame-top {{ position:absolute; top:0; left:0; width:1920px; height:228px; background:#262626; }}
.frame-left {{ position:absolute; top:228px; left:0; width:96px; height:748px; background:#262626; }}
.frame-right {{ position:absolute; top:228px; right:0; width:96px; height:748px; background:#262626; }}
.frame-bottom {{ position:absolute; bottom:0; left:0; width:1920px; height:104px; background:#262626; }}
.term-chrome-top {{
  position:absolute; top:184px; left:96px; width:1728px; height:44px;
  background:{bar_bg}; border-radius:6px 6px 0 0; border:1px solid {border_col}; border-bottom:1px solid #262626;
  padding:0 18px; display:flex; align-items:center; justify-content:space-between; font-size:15px; color:#D4D4D4;
}}
.term-viewport-border {{
  position:absolute; top:228px; left:96px; width:1728px; height:748px;
  border:1px solid {border_col}; border-top:none; pointer-events:none;
}}
.dots {{ display:flex; gap:8px; }}
.dot {{ width:15px; height:15px; border-radius:50%; background:#555555; display:inline-flex; align-items:center; justify-content:center; font-size:11px; color:#FFF; }}
.dot.close {{ background:#E95420; }}
.lab-bar {{
  position:absolute; top:76px; left:96px; right:96px; height:108px;
  display:flex; align-items:center; justify-content:space-between;
}}
.callout-bar {{
  position:absolute; bottom:24px; left:96px; right:96px;
  display:flex; align-items:center; justify-content:space-between;
}}
</style></head>
<body>
  <div class="frame-top"></div>
  <div class="frame-left"></div>
  <div class="frame-right"></div>
  <div class="frame-bottom"></div>
  <header class="chrome-header" style="position:absolute;top:0;left:0;width:1920px;">
    <div class="chrome-handle"><img class="chrome-logo" src="{logo_uri}" alt="Google Colab"></div>
    <div class="chrome-topic">{TOPIC_TAG}</div>
  </header>
  <div class="lab-bar">
    <div class="eyebrow" style="margin:0;">IN THE TERMINAL · {lab_num}</div>
    <div style="font-size:28px;font-weight:300;color:#FFFFFF;">{lab_title}</div>
  </div>
  <div class="term-chrome-top">
    {bar_left}
    {bar_center}
    {bar_right}
  </div>
  <div class="term-viewport-border"></div>
  <div class="callout-bar">
    <span class="{pill_cls}" style="{pill_style}">{callout_pill}</span>
    <span style="font-size:18px;color:#D4D4D4;">{callout_note}</span>
  </div>
  <div class="progress-track"><div class="progress-fill" style="width:{progress}%;"></div></div>
</body></html>"""

        return wrap_page(
            f"""
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:22px;">
              <div class="eyebrow" style="margin:0;">IN THE TERMINAL · {lab_num}</div>
              <div style="font-size:28px;font-weight:300;color:#FFFFFF;">{lab_title}</div>
            </div>
            <div class="ubuntu-wrap" style="border-color:{border_col};">
              <div class="term-bar" style="background:{bar_bg};border-bottom:1px solid #262626;">
                {bar_left}
                {bar_center}
                {bar_right}
              </div>
              <div class="term-screen">{center_content}</div>
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-top:22px;">
              <span class="{pill_cls}" style="{pill_style}">{callout_pill}</span>
              <span style="font-size:18px;color:#D4D4D4;">{callout_note}</span>
            </div>
            """,
            progress_pct=progress,
            extra_css="""
            .main-stage { padding-top: 32px; padding-bottom: 26px; }
            .ubuntu-wrap {
              border-radius: 6px;
              overflow: hidden;
              border: 1px solid #4A4A4A;
              box-shadow: 0 24px 60px rgba(0,0,0,0.55);
              display: flex;
              flex-direction: column;
              flex: 1;
            }
            .term-bar {
              height: 44px;
              background: #333333;
              padding: 0 18px;
              display: flex;
              align-items: center;
              justify-content: space-between;
              font-size: 15px;
              color: #D4D4D4;
            }
            .dots { display:flex; gap:8px; }
            .dot { width:15px; height:15px; border-radius:50%; background:#555555; display:inline-flex; align-items:center; justify-content:center; font-size:11px; color:#FFF; }
            .dot.close { background:#E95420; }
            .term-screen { flex:1; background:#0C0C0C; overflow:hidden; }
            """,
        )

    slides[OVERLAYS_DIR / "terminal_frame_transparent.png"] = make_terminal_overlay(
        "01",
        "Provision L4 GPU &amp; Mount Google Drive",
        "colab new -s qwen4 --gpu L4",
        "Smooth zoom follows command typing &amp; output",
        74,
        transparent_center=True,
        theme="ubuntu",
    )

    slides[OVERLAYS_DIR / "terminal_frame_opencode_transparent.png"] = make_terminal_overlay(
        "05",
        "Chatting with Qwen4-35B Abliterated in OpenCode",
        "opencode · 44.9 tok/s · Colab L4 via Tailscale",
        "Zero censorship · Private MagicDNS endpoint · 16K context",
        92,
        transparent_center=True,
        theme="opencode",
    )

    # Previews using actual extracted frames from video5 and video7
    v5_frame = PREVIEWS_SCRATCH / "v5_770s.jpg"
    v7_frame = PREVIEWS_SCRATCH / "v7_150s.jpg"
    if v5_frame.exists():
        slides[OVERLAYS_DIR / "preview_terminal_llama_build.png"] = make_terminal_overlay(
            "03",
            "Compile llama.cpp (CUDA sm_89) &amp; Launch Server",
            "llama-server · -ngl 99 -fa on -c 16384",
            "Build phase accelerated 15× · Tailscale tunnel opens automatically",
            82,
            bg_img_uri=img_to_data_uri(v5_frame),
            theme="ubuntu",
        )
    if v7_frame.exists():
        slides[OVERLAYS_DIR / "preview_terminal_opencode_live.png"] = make_terminal_overlay(
            "05",
            "Chatting with Qwen4-35B Abliterated in OpenCode",
            "opencode · 44.9 tok/s · Colab L4 via Tailscale",
            "Zero censorship · Private MagicDNS endpoint · 16K context",
            92,
            bg_img_uri=img_to_data_uri(v7_frame),
            theme="opencode",
        )

    return slides


def main():
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    OVERLAYS_DIR.mkdir(parents=True, exist_ok=True)
    slides = build_slides()

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        for out_path, html in slides.items():
            page.set_content(html, wait_until="networkidle")
            omit_bg = "transparent" in out_path.name
            page.screenshot(path=str(out_path), omit_background=omit_bg)
            print(f"Rendered: {out_path}")
        browser.close()


if __name__ == "__main__":
    main()
