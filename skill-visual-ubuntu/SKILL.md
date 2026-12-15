---
name: skill-visual-ubuntu
description: Visual identity "Ubuntu dark" for generating slides, video overlays, thumbnails and tech-tutorial graphics (1920x1080 HTML→PNG via Playwright, video via ffmpeg). Use when the user asks to create slides/images/overlays/video in the same style as the Colab CLI tutorial (Ubuntu fonts, Ubuntu orange #E95420, aubergine terminal, sharp dark cards).
---

# skill-visual-ubuntu

Design system extracted from the Colab CLI + Qwen4 tutorial video. Dark, technical, Ubuntu-branded.

## Files
- `base.css` — all tokens + components (copy-paste ready, CSS variables).
- `template.py` — `wrap_page(body_html, progress_pct)` + `render(html, out.png)`; run it for a demo `example.png`.
- `fonts/` — Ubuntu Light/Regular/Bold, Ubuntu Mono Regular/Bold (TTF).
- `reference/` — original generators (`generate_assets.py`, `generate_extended_slides.py`, `smooth_engine.py`) and 3 sample PNGs showing the final look.

## Canvas & layout
- 1920×1080, no scroll. Header 76px (logo left, topic tag right, 1px `#3D3D3D` bottom border). Main padding `58px 96px 56px`. Progress bar 4px at the bottom (orange fill on `#333`).
- Faceted low-poly SVG in the bottom 360px (greys `#1F1F1F`–`#2C2C2C`) at 0.9 opacity, behind content.
- Structure per slide: eyebrow → title (h1/h2) → subtitle → content grid (cards/table/terminal) → footer/CTA.

## Colors
| Role | Hex |
|---|---|
| Accent (Ubuntu orange) | `#E95420` |
| Background | `#262626` |
| Card / surface | `#1D1D1D`, `#1B1B1B`, media well `#111111` |
| Highlight card | `#231915` / `#241914` (border `#7A3B1E`) |
| Terminal aubergine | `#300A24` (border `#5A284A`), screen `#0C0C0C` |
| Borders | `#3D3D3D`, `#333333`, `#363636` |
| Text | `#FFFFFF`, body `#D4D4D4`, muted `#9E9E9E`, warm grey `#AEA79F` |
| Terminal prompt green | `#8AE234`; ok/peach `#FFB08E`; term text `#D3D7CF` |
| Warm pill | bg `#4A2615`, text `#FFB08E`, border `#7A3B1E` |

Orange is used sparingly: one accent phrase in the title, bullets, top borders of cards, key numbers, progress bar. Never gradients on text.

## Typography (Ubuntu family; Google Fonts import or local TTF)
- Display h1: Ubuntu **Light 300**, 76px, line-height 1.1, letter-spacing −0.015em.
- Title h2: Light 300, 54–56px, lh 1.15, ls −0.01em.
- Subtitle: Light 300, 24–26px, lh 1.45, `#D4D4D4`.
- Card h3: Medium 500, 28px. Card body: Light 300, 19px, lh 1.5.
- Eyebrow / labels: Medium 500, 13–16px, UPPERCASE, letter-spacing 0.12–0.14em, `#AEA79F` or `#9E9E9E`. Eyebrow has a 9px orange **square** bullet.
- Numbers/stats: Bold 700, 36–76px. Code/commands/values: **Ubuntu Mono**.

## Components & shape rules
- **Sharp corners** on cards, boxes, tables (no radius). Cards: 2px orange top border, 1px grey other sides, padding 32px. Featured: 4px orange top + orange border + soft orange shadow.
- **Pills** are the only fully-rounded element: `pill-orange`, `pill-warm`, `pill-dark`, `pill-green`.
- **Terminal window**: radius 6px, title bar `#333` 44px with 3 dots (close dot orange), body aubergine, Ubuntu Mono 21px lh 1.6, prompt `$` green bold, comments warm grey, success peach.
- **Tables**: uppercase muted headers, 2px header rule, recommended column tinted `#3D2214`/`#321C11` with orange top rule.
- **Bars**: 6px track `#2F2F2F`, orange fill. **Arrows** in architecture flows: `━━━▶` orange mono.
- Shadows: `0 24px 60px rgba(0,0,0,.55)` for windows/images; images sit in `#111` wells with orange top border.
- Overlays on video: transparent body (`transparent=True`), frame bars `#262626`, lab bar with step number + title at top, callout bar at bottom.

## Motion / video (ffmpeg)
- 30 fps; libx264 `-profile:v high -preset medium -crf 18` for final, `veryfast crf 19–21` for intermediate clips; yuv420p.
- Clips joined with `xfade=transition=fade:duration=0.45`; internal fades ≈0.55s. Step-by-step reveals: non-active items `opacity .10` / hidden `0`.
- Resolutions: 1080p (1920×1080) and QHD 1440p (2560×1440, scale factor = width/1920).
- Subtitles/audio: audio re-encoded AAC 192k, video stream copied.

## Workflow
1. `from template import wrap_page, render`; set `LOGO_PATH`, `TOPIC_TAG`.
2. Build `body_html` using the classes above; pass extra layout CSS via `extra_css`.
3. `render(html, Path("slide.png"))`; verify visually; compose video with ffmpeg.
4. Content tone: concise English headlines, orange on the key phrase, numbers as proof points.
