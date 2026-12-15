---
name: skill-visual-net
description: Visual identity "Microsoft.com / Fluent 2" for generating slides, video overlays, thumbnails and tech-tutorial graphics (1920x1080 HTML→PNG via Playwright, video via ffmpeg). Use when the user asks to create slides/images/overlays/video in the Microsoft.com / .NET / Fluent 2 style (Segoe UI, Microsoft Blue #0067B8, Fluent Light & Dark themes, Windows Terminal, rounded Fluent cards).
---

# skill-visual-net

Design system modeled after `www.microsoft.com` and Microsoft's **Fluent 2** design language. Clean, high-contrast editorial Light theme by default, with a full Fluent 2 Dark theme (`theme="dark"`) for developer / .NET / Azure slides.

## Files
- `base.css` — all Fluent 2 tokens (Light + `[data-theme="dark"]`) and components (CSS variables).
- `template.py` — `wrap_page(body_html, progress_pct, theme="light")` + `render(html, out.png)`; run it to generate `example.png` (Light) and `example_dark.png` (Dark).
- `fonts/` — local Microsoft TTFs: `SegUIVar.ttf`, `segoeuil.ttf`, `segoeui.ttf`, `seguisb.ttf`, `segoeuib.ttf`, `consola.ttf`, `consolab.ttf`.

## Canvas & layout
- 1920×1080, no scroll. Header 76px (Microsoft 4-square logo left, topic tag right, 1px `var(--border)` bottom border). Main padding `56px 96px 52px`. Progress bar 4px at the bottom (`var(--brand)` fill on `var(--border)`).
- Subtle Fluent 2 ambient radial glow SVG (`BG_FLUENT_LIGHT_SVG` / `BG_FLUENT_DARK_SVG`) behind content.
- Structure per slide: eyebrow → title (h1/h2) → subtitle → content grid (cards/table/terminal) → footer/CTA.

## Colors (`www.microsoft.com` & Fluent 2)
### Light Theme (default — `www.microsoft.com` editorial)
| Role | Hex |
|---|---|
| Brand Blue (Microsoft.com CTA & accent) | `#0067B8` (Fluent `#0078D4`) |
| Brand Tint / Highlight Surface | `#EBF3FC` (border `#B4D6FA`) |
| .NET Purple (optional badge/accent) | `#512BD4` (tint `#F3F0FC`) |
| Background | `#FFFFFF` (subtle `#F2F2F2`) |
| Card / Surface | `#FFFFFF`, alt `#F5F5F5` |
| Borders | `#E6E6E6`, strong `#D1D1D1` |
| Text | `#000000`, body `#262626`, muted `#616161` |

### Dark Theme (`theme="dark"` — Fluent 2 Dark)
| Role | Hex |
|---|---|
| Brand Blue (accessible dark-mode tint) | `#4DA6FF` (fill `#2899F5`) |
| Brand Tint / Highlight Surface | `#172536` (border `#2B4C73`) |
| .NET Purple (dark mode) | `#9B7DF2` (tint `#251C42`) |
| Background | `#1F1F1F` (subtle `#141414`) |
| Card / Surface | `#292929`, alt `#242424` |
| Borders | `#3D3D3D`, strong `#525252` |
| Text | `#FFFFFF`, body `#D6D6D6`, muted `#ADADAD` |

## Typography (Segoe UI Variable / Segoe UI + Consolas)
- Display h1: Segoe UI **Semibold 600**, 72px, line-height 1.08, letter-spacing −0.025em.
- Title h2: Semibold 600, 52px, lh 1.14, ls −0.02em.
- Subtitle: Regular 400, 24px, lh 1.45, `var(--text-muted)`.
- Eyebrow: Semibold 600, 14px, UPPERCASE, ls 0.08em, `var(--brand)` with a 10px rounded-square bullet.
- Numbers/stats: Bold 700, 54px. Code/commands: **Cascadia Code / Consolas**.

## Components & shape rules
- **Fluent 2 Cards** (`.card-fluent`): `border-radius: 8px`, 1px `var(--border)`, 3px `var(--brand)` top accent, soft elevation shadow (`var(--shadow-card)`).
- **Pills** (`.pill-brand`, `.pill-tint`, `.pill-dotnet`, `.pill-green`, `.pill-subtle`): `999px` radius.
- **Windows Terminal** (`.win-term`): 8px radius, `#1F1F1F` tab bar, `#0C0C0C` Campbell body, Consolas 20px, cyan prompt `#61D6D6`, green ok `#16C60C`, accent `#3B78FF`.
- **Tables** (`.ms-table`): 8px rounded container, 1px hairline borders, uppercase muted headers, `rec-col` tinted with `var(--brand-tint)`.
- **Bars** (`.vram-bar-bg` / `.vram-bar-fill`): 6px rounded track.
- Compatibility aliases from `skill-visual-ubuntu` (`.card-sharp`, `.u-table`, `.ubuntu-term`, `.pill-orange`, `.pill-warm`, `.pill-dark`) are preserved so slides port cleanly.

## Motion / video (ffmpeg)
- 30 fps; libx264 `-profile:v high -preset medium -crf 18` for final, `veryfast crf 19–21` for intermediate clips; yuv420p.
- Clips joined with `xfade=transition=fade:duration=0.45`; internal fades ≈0.55s. Step-by-step reveals: `.dim` (`opacity .10`) / `.hidden-step` (`opacity 0`).

## Workflow
1. `from template import wrap_page, render`; set `LOGO_PATH`, `TOPIC_TAG`.
2. Build `body_html` using the classes above; pass `theme="light"` (default) or `theme="dark"`.
3. `render(html, Path("slide.png"))`; verify visually; compose video with ffmpeg.
