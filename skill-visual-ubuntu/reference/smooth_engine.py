import math
import subprocess
import sys
from pathlib import Path
from typing import Callable

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS_DIR = Path(r"c:\Projetos\colab2\assets\fonts")


def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    if u < 0.5:
        return 4.0 * u * u * u
    return 1.0 - pow(-2.0 * u + 2.0, 3) / 2.0


def eval_keyframes(t: float, keyframes: list[tuple[float, float, float, float]]) -> tuple[float, float, float]:
    """
    keyframes: sorted list of (time_sec, zoom, focus_x_frac, focus_y_frac)
    Returns smoothly interpolated (zoom, fx, fy).
    """
    if not keyframes:
        return (1.0, 0.5, 0.5)
    if t <= keyframes[0][0]:
        return keyframes[0][1], keyframes[0][2], keyframes[0][3]
    if t >= keyframes[-1][0]:
        return keyframes[-1][1], keyframes[-1][2], keyframes[-1][3]
    for i in range(len(keyframes) - 1):
        t0, z0, x0, y0 = keyframes[i]
        t1, z1, x1, y1 = keyframes[i + 1]
        if t0 <= t <= t1:
            u = ease_in_out_cubic((t - t0) / max(t1 - t0, 1e-6))
            return (
                z0 + (z1 - z0) * u,
                x0 + (x1 - x0) * u,
                y0 + (y1 - y0) * u,
            )
    return keyframes[-1][1], keyframes[-1][2], keyframes[-1][3]


def apply_subpixel_zoom(
    img: np.ndarray,
    zoom: float,
    fx: float,
    fy: float,
    out_w: int,
    out_h: int,
    border_bgr: tuple[int, int, int] = (12, 12, 12),
    cover: bool = False,
) -> np.ndarray:
    """
    Sub-pixel accurate smooth zoom & pan using float32 affine warp.
    Completely eliminates integer crop jitter!
    """
    h, w = img.shape[:2]
    base_scale = max(out_w / w, out_h / h) if cover else min(out_w / w, out_h / h)
    scale = base_scale * zoom

    # Focal point in source coordinates
    src_cx = fx * w
    src_cy = fy * h

    # Clamp focal point so we don't expose empty borders beyond what base fit has
    # Target center in output canvas:
    # When zoom == 1.0, center of image maps to center of output
    # Blend focus smoothly from center (0.5, 0.5) at zoom=1 toward (fx, fy) as zoom increases
    blend = min(1.0, max(0.0, (zoom - 1.0) / 0.25)) if zoom > 1.0 else 0.0
    eff_cx = (0.5 * (1.0 - blend) + fx * blend) * w
    eff_cy = (0.5 * (1.0 - blend) + fy * blend) * h

    # Keep view inside image bounds when zoomed in
    half_vis_w = (out_w / 2.0) / scale
    half_vis_h = (out_h / 2.0) / scale
    if half_vis_w * 2.0 <= w:
        eff_cx = max(half_vis_w, min(w - half_vis_w, eff_cx))
    else:
        eff_cx = w / 2.0
    if half_vis_h * 2.0 <= h:
        eff_cy = max(half_vis_h, min(h - half_vis_h, eff_cy))
    else:
        eff_cy = h / 2.0

    tx = out_w / 2.0 - eff_cx * scale
    ty = out_h / 2.0 - eff_cy * scale

    M = np.array([[scale, 0.0, tx], [0.0, scale, ty]], dtype=np.float32)
    interp = cv2.INTER_CUBIC if scale > 1.0 else cv2.INTER_AREA
    return cv2.warpAffine(
        img, M, (out_w, out_h),
        flags=interp,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=border_bgr,
    )


def apply_frosted_glass(
    img: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    accent: bool = False,
    light: bool = False,
) -> None:
    """
    In-place tight frosted-glass / blur redaction box.
    """
    H, W = img.shape[:2]
    x1 = max(0, min(W - 1, int(x)))
    y1 = max(0, min(H - 1, int(y)))
    x2 = max(x1 + 2, min(W, int(x + w)))
    y2 = max(y1 + 2, min(H, int(y + h)))
    roi = img[y1:y2, x1:x2]
    if roi.size == 0:
        return
    k = max(15, ((min(x2 - x1, y2 - y1) // 2) | 1))
    k = min(k, 45)
    blurred = cv2.GaussianBlur(roi, (k, k), 14)
    if light:
        tint_col = (238, 238, 238)
        border_col = (205, 205, 205)
    elif accent:
        tint_col = (30, 38, 52)
        border_col = (32, 84, 233)
    else:
        tint_col = (44, 32, 42)
        border_col = (135, 130, 140)
    tint = np.full_like(blurred, tint_col)
    frosted = cv2.addWeighted(blurred, 0.68, tint, 0.32, 0)
    img[y1:y2, x1:x2] = frosted
    cv2.rectangle(img, (x1, y1), (x2 - 1, y2 - 1), border_col, 2 if accent else 1)


def alpha_blend_overlay(bg_bgr: np.ndarray, ov_bgra: np.ndarray) -> np.ndarray:
    alpha = ov_bgra[:, :, 3:4].astype(np.float32) / 255.0
    fg = ov_bgra[:, :, :3].astype(np.float32)
    bg = bg_bgr.astype(np.float32)
    out = fg * alpha + bg * (1.0 - alpha)
    return out.astype(np.uint8)


class FFmpegPipeWriter:
    def __init__(self, out_path: Path, width: int, height: int, fps: int = 30, crf: int = 21):
        self.out_path = out_path
        self.cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "bgr24",
            "-s", f"{width}x{height}", "-r", str(fps),
            "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-an", str(out_path),
        ]
        self.proc = subprocess.Popen(self.cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    def write(self, frame_bgr: np.ndarray):
        self.proc.stdin.write(frame_bgr.tobytes())

    def close(self):
        self.proc.stdin.close()
        err = self.proc.stderr.read().decode("utf-8", errors="ignore")
        rc = self.proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpegPipeWriter failed for {self.out_path}:\n{err}")


def render_smooth_slide(
    img_path: Path,
    out_path: Path,
    duration: float,
    width: int,
    height: int,
    fps: int = 30,
    zoom_start: float = 1.0,
    zoom_end: float = 1.0,
    fx: float = 0.5,
    fy: float = 0.5,
):
    img = cv2.imread(str(img_path), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(img_path)
    total_frames = int(round(duration * fps))
    writer = FFmpegPipeWriter(out_path, width, height, fps)
    static_mode = abs(zoom_start - 1.0) < 1e-4 and abs(zoom_end - 1.0) < 1e-4
    if static_mode:
        interp = cv2.INTER_AREA if width <= img.shape[1] else cv2.INTER_CUBIC
        frame = cv2.resize(img, (width, height), interpolation=interp)
        for _ in range(total_frames):
            writer.write(frame)
    else:
        for f in range(total_frames):
            u = ease_in_out_cubic(f / max(total_frames - 1, 1))
            z = zoom_start + (zoom_end - zoom_start) * u
            frame = apply_subpixel_zoom(img, z, fx, fy, width, height)
            writer.write(frame)
    writer.close()
    print(f"[SLIDE] {out_path.name} ({duration:.1f}s)")


def render_staged_reveal_clip(
    stage_paths: list[Path],
    stage_durations: list[float],
    out_path: Path,
    width: int,
    height: int,
    fps: int = 30,
    fade_s: float = 0.55,
):
    """
    Renders a smooth, jitter-free animated slide by crossfading progressively through
    staged HTML/PNG frames (zero page zoom, crisp motion-graphics element reveals).
    """
    imgs = []
    for p in stage_paths:
        im = cv2.imread(str(p), cv2.IMREAD_COLOR)
        if im is None:
            raise FileNotFoundError(p)
        interp = cv2.INTER_AREA if width <= im.shape[1] else cv2.INTER_CUBIC
        imgs.append(cv2.resize(im, (width, height), interpolation=interp))

    writer = FFmpegPipeWriter(out_path, width, height, fps)
    fade_frames = max(1, int(round(fade_s * fps)))
    total_dur = sum(stage_durations)

    for idx, (im, dur) in enumerate(zip(imgs, stage_durations)):
        n_frames = int(round(dur * fps))
        for f in range(n_frames):
            if idx > 0 and f < fade_frames:
                a = ease_in_out_cubic(f / fade_frames)
                blended = cv2.addWeighted(im, a, imgs[idx - 1], 1.0 - a, 0)
                writer.write(blended)
            else:
                writer.write(im)

    writer.close()
    print(f"[ANIM-SLIDE] {out_path.name} ({total_dur:.1f}s, {len(imgs)} stages)")


def render_smooth_video_lab(
    video_path: Path,
    overlay_path: Path,
    out_path: Path,
    width: int,
    height: int,
    ss: float,
    to: float,
    speed: float = 1.0,
    fps: int = 30,
    crop_top_px: int = 0,
    crop_bottom_px: int = 0,
    crop_left_px: int = 0,
    crop_right_px: int = 0,
    viewport_rect_1080p: tuple[int, int, int, int] = (96, 228, 1728, 748),
    border_bgr: tuple[int, int, int] = (12, 12, 12),
    redactions: list[dict] | None = None,
    keyframes: list[tuple[float, float, float, float]] | None = None,
):
    """
    Reads frames from video_path [ss, to] at target speed, applies tight frosted-glass redactions
    at exact source timestamps, performs sub-pixel smooth zoom/pan, and composites inside overlay_path.
    """
    scale_f = width / 1920.0
    rx0, ry0, rw0, rh0 = viewport_rect_1080p
    vx = int(round(rx0 * scale_f))
    vy = int(round(ry0 * scale_f))
    vw = int(round(rw0 * scale_f))
    vh = int(round(rh0 * scale_f))

    ov_raw = cv2.imread(str(overlay_path), cv2.IMREAD_UNCHANGED)
    ov_bgra = cv2.resize(ov_raw, (width, height), interpolation=cv2.INTER_AREA if width <= ov_raw.shape[1] else cv2.INTER_CUBIC)

    cap = cv2.VideoCapture(str(video_path))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    out_dur = (to - ss) / speed
    total_out_frames = int(round(out_dur * fps))

    writer = FFmpegPipeWriter(out_path, width, height, fps, crf=19)
    base_bg = np.full((height, width, 3), (32, 32, 32), dtype=np.uint8)

    last_idx = -1
    cached_frame = None
    for f in range(total_out_frames):
        t_out = f / fps
        t_src = ss + t_out * speed
        frame_idx = int(round(t_src * src_fps))
        if frame_idx != last_idx:
            if frame_idx != last_idx + 1:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ok, frm = cap.read()
            if ok and frm is not None:
                cached_frame = frm
                last_idx = frame_idx
        if cached_frame is None:
            continue

        work = cached_frame.copy()
        if redactions:
            for r in redactions:
                t_min = r.get("t_min", -1e9)
                t_max = r.get("t_max", 1e9)
                if t_min <= t_src <= t_max:
                    apply_frosted_glass(
                        work, r["x"], r["y"], r["w"], r["h"], accent=r.get("accent", False)
                    )

        h0, w0 = work.shape[:2]
        y1 = crop_top_px
        y2 = h0 - crop_bottom_px if crop_bottom_px > 0 else h0
        x1 = crop_left_px
        x2 = w0 - crop_right_px if crop_right_px > 0 else w0
        if y1 > 0 or y2 < h0 or x1 > 0 or x2 < w0:
            work = work[y1:y2, x1:x2, :]

        z, fx, fy = eval_keyframes(t_out, keyframes or [(0.0, 1.0, 0.5, 0.5)])
        zoomed = apply_subpixel_zoom(work, z, fx, fy, vw, vh, border_bgr=border_bgr)

        canvas = base_bg.copy()
        canvas[vy:vy + vh, vx:vx + vw] = zoomed
        final_frame = alpha_blend_overlay(canvas, ov_bgra)
        writer.write(final_frame)

    cap.release()
    writer.close()
    print(f"[VIDEO-LAB] {out_path.name} ({out_dur:.1f}s)")


# Canonical / Ubuntu Aubergine terminal palette matching oX5vOXQhJuk (2:33)
DEFAULT_TERM_PALETTE = {
    "bg": (48, 10, 36),             # #300A24 Ubuntu Aubergine
    "prompt_user": (138, 226, 52),  # #8AE234 Ubuntu/Tango green
    "prompt_path": (114, 159, 207), # #729FCF Tango sky blue
    "prompt_sym": (211, 215, 207),  # #D3D7CF off-white
    "exe": (255, 255, 255),         # #FFFFFF bold primary executable
    "subcmd": (204, 204, 204),      # #CCCCCC subcommand
    "flag": (194, 160, 107),        # #C2A06B muted warm tan/ochre flags
    "pipe": (233, 123, 53),         # #E97B35 warm orange-amber operator
    "arg": (233, 196, 76),          # #E9C44C bright warm yellow-gold args
    "cmd": (255, 255, 255),
    "out": (184, 184, 184),         # #B8B8B8 standard output
    "muted": (154, 154, 154),       # #9A9A9A
    "ok": (138, 226, 52),           # #8AE234 green match/success highlight
    "accent": (233, 84, 32),        # #E95420 Ubuntu Orange
    "warn": (252, 233, 79),         # #FCE94F amber
    "cursor": (255, 255, 255),
}


def tokenize_shell_cmd(text: str, redact: tuple[str, bool] | None = None) -> list[tuple[str, str, bool]]:
    """
    Live syntax highlighter matching oX5vOXQhJuk (2:33) with INSTANT redaction:
    as soon as any prefix of redact[0] begins appearing during typing, it is immediately
    masked under frosted-glass so zero characters of an API key or email ever leak.
    """
    import re
    # Match quoted strings (complete or partially typed at end of string), non-spaces, or spaces
    tokens = re.findall(r'"[^"]*"?|\S+|\s+', text)
    out: list[tuple[str, str, bool]] = []
    word_idx = 0
    secret = redact[0] if redact else None
    is_accent = redact[1] if redact else False

    for tok in tokens:
        if tok.isspace():
            out.append((tok, "cmd", False))
            continue

        # Check for full or partial in-progress typing of the secret inside this token
        if secret:
            # Find if secret or a growing prefix of secret (len >= 2) appears inside tok
            matched_sub = None
            if secret in tok:
                matched_sub = secret
            else:
                # Check if tok ends with a prefix of secret (e.g. typing `TAILSCALE_AUTH_KEY="tskey-a...`)
                # Check longest possible prefix first
                max_k = min(len(secret), len(tok))
                for k in range(max_k, 1, -1):
                    if tok.endswith(secret[:k]):
                        matched_sub = secret[:k]
                        break
            if matched_sub:
                idx = tok.find(matched_sub)
                pre = tok[:idx]
                post = tok[idx + len(matched_sub):]
                if pre:
                    out.append((pre, "flag" if "=" in pre else "arg", False))
                out.append((matched_sub, "REDACT_ACCENT" if is_accent else "REDACT", False))
                if post:
                    out.append((post, "arg", False))
                word_idx += 1
                continue

        if word_idx == 0:
            out.append((tok, "exe", True))
        elif tok in ("|", "&&", ">", ">>"):
            out.append((tok, "pipe", True))
        elif tok.startswith("-"):
            out.append((tok, "flag", False))
        elif word_idx == 1 and not tok.startswith('"'):
            out.append((tok, "subcmd", False))
        else:
            out.append((tok, "arg", False))
        word_idx += 1
    return out


def wrap_visual_lines(
    raw_lines: list[tuple[list[tuple[str, str, bool]], bool]],
    max_cols: int,
) -> list[tuple[list[tuple[str, str, bool]], bool]]:
    """
    Wraps long terminal lines cleanly at max_cols characters (monospace) so long commands
    like `colab exec ... -f "h:\\Meu Drive\\..."` never get clipped off the right edge.
    """
    wrapped: list[tuple[list[tuple[str, str, bool]], bool]] = []
    for segs, has_cursor in raw_lines:
        cur_segs: list[tuple[str, str, bool]] = []
        col = 0
        for txt, col_key, is_bold in segs:
            rem = txt
            while rem:
                space = max_cols - col
                if len(rem) <= space:
                    cur_segs.append((rem, col_key, is_bold))
                    col += len(rem)
                    rem = ""
                else:
                    if space > 0:
                        cur_segs.append((rem[:space], col_key, is_bold))
                        rem = rem[space:]
                    wrapped.append((cur_segs, False))
                    cur_segs = []
                    col = 0
        wrapped.append((cur_segs, has_cursor))
    return wrapped


def render_animated_terminal_lab(
    events: list[dict],
    overlay_path: Path,
    out_path: Path,
    duration: float,
    width: int,
    height: int,
    fps: int = 30,
    keyframes: list[tuple[float, float, float, float]] | None = None,
    palette: dict | None = None,
    chip: dict | None = None,
):
    """
    Renders a crisp, native, character-by-character typing Ubuntu terminal animation
    (zero double-terminal, zero jitter, sub-pixel smooth zoom on key commands).

    events: list of dicts:
      - {"t": float, "type": "cmd", "prompt": "dev@colab:~$ ", "text": "...", "cps": 24,
         "redact": ("substring_to_blur", True/False)}
      - {"t": float, "type": "line", "segments": [("text", "color_key"), ...], "redact": ("sub", False)}
      - {"t": float, "type": "clear"}
    chip: optional {"t_start": float, "t_end": float, "text": "⏱ Process takes ~20 minutes · Accelerated"}
    """
    pal = {**DEFAULT_TERM_PALETTE, **(palette or {})}
    scale_f = width / 1920.0
    vx = int(round(96 * scale_f))
    vy = int(round(228 * scale_f))
    vw = int(round(1728 * scale_f))
    vh = int(round(748 * scale_f))

    # Render terminal at native QHD viewport resolution when outputting >1080p for razor-sharp text!
    term_scale = max(1.0, width / 1920.0)
    TW = int(round(1728 * term_scale))
    TH = int(round(748 * term_scale))
    font_sz = int(round(27 * term_scale))
    chip_sz = int(round(22 * term_scale))
    font_reg = ImageFont.truetype(str(FONTS_DIR / "UbuntuMono-Regular.ttf"), font_sz)
    font_bold = ImageFont.truetype(str(FONTS_DIR / "UbuntuMono-Bold.ttf"), font_sz)
    font_chip = ImageFont.truetype(str(FONTS_DIR / "Ubuntu-Bold.ttf"), chip_sz)

    ov_raw = cv2.imread(str(overlay_path), cv2.IMREAD_UNCHANGED)
    ov_bgra = cv2.resize(ov_raw, (width, height), interpolation=cv2.INTER_AREA if width <= ov_raw.shape[1] else cv2.INTER_CUBIC)

    total_frames = int(round(duration * fps))
    writer = FFmpegPipeWriter(out_path, width, height, fps, crf=19)
    base_bg = np.full((height, width, 3), (32, 32, 32), dtype=np.uint8)

    pad_x = int(round(40 * term_scale))
    pad_y = int(round(32 * term_scale))
    line_h = int(round(37 * term_scale))
    max_lines = (TH - pad_y * 2) // line_h
    # Measure single monospace char width for exact wrapping (leave 2-col safety margin on right)
    char_w = max(1, font_reg.getbbox("M")[2] - font_reg.getbbox("M")[0])
    max_cols = max(56, ((TW - pad_x * 2) // char_w) - 2)

    for f in range(total_frames):
        t = f / fps
        # Build visible lines at time t
        lines: list[tuple[list[tuple[str, str, bool]], bool]] = []  # (segments[(txt, col_key, bold)], show_cursor)
        active_typing = False

        for ev in events:
            if t < ev["t"]:
                continue
            etype = ev["type"]
            if etype == "clear":
                lines.clear()
                continue
            if etype == "cmd":
                prompt = ev.get("prompt", "daniel@workstation:~$ ")
                full_text = ev["text"]
                cps = ev.get("cps", 24.0)
                elapsed = t - ev["t"]
                n_chars = int(elapsed * cps)
                done = n_chars >= len(full_text)
                shown = full_text if done else full_text[:n_chars]
                # Split prompt user/path nicely
                segs = []
                if "@" in prompt and ":" in prompt:
                    u_part, rest = prompt.split(":", 1)
                    p_part, sym = rest.split("$", 1) if "$" in rest else (rest, "")
                    segs.append((u_part, "prompt_user", True))
                    segs.append((":", "prompt_sym", False))
                    segs.append((p_part, "prompt_path", True))
                    segs.append(("$" + sym, "prompt_sym", False))
                else:
                    segs.append((prompt, "prompt_user", True))

                # Live syntax highlighting as characters are typed
                segs.extend(tokenize_shell_cmd(shown, redact=ev.get("redact")))

                lines.append((segs, not done))
                if not done:
                    active_typing = True
            elif etype == "line":
                segs = []
                for seg_txt, col_key in ev["segments"]:
                    segs.append((seg_txt, col_key, col_key in ("ok", "accent", "warn")))
                lines.append((segs, False))

        # Wrap long lines cleanly so nothing clips off the right edge, then keep last max_lines
        wrapped_lines = wrap_visual_lines(lines, max_cols)
        visible = wrapped_lines[-max_lines:]

        # Draw terminal onto PIL RGB image
        pil_img = Image.new("RGB", (TW, TH), pal["bg"])
        draw = ImageDraw.Draw(pil_img)
        redact_boxes: list[tuple[int, int, int, int, bool]] = []

        y = pad_y
        for idx, (segs, has_cursor) in enumerate(visible):
            x = pad_x
            for txt, col_key, is_bold in segs:
                fnt = font_bold if is_bold else font_reg
                bbox = draw.textbbox((x, y), txt, font=fnt)
                tw = bbox[2] - bbox[0]
                if col_key in ("REDACT", "REDACT_ACCENT"):
                    # Draw placeholder chars then blur/glass over them cleanly!
                    draw.text((x, y), txt, font=fnt, fill=pal["muted"])
                    redact_boxes.append((x - 4, y - 2, tw + 8, line_h - 4, col_key == "REDACT_ACCENT"))
                else:
                    draw.text((x, y), txt, font=fnt, fill=pal.get(col_key, pal["cmd"]))
                x += tw

            # Blinking block cursor on active typing line or last line if idle
            is_last = idx == len(visible) - 1
            if has_cursor or (is_last and not active_typing and int(t * 2) % 2 == 0):
                cw_cur = int(round(13 * term_scale))
                draw.rectangle([x + 2, y + int(round(3 * term_scale)), x + 2 + cw_cur, y + line_h - int(round(8 * term_scale))], fill=pal["cursor"])
            y += line_h

        # Convert RGB -> BGR for OpenCV and apply frosted-glass redactions BEFORE any chip or zoom!
        term_bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        for rx, ry, rw, rh, acc in redact_boxes:
            apply_frosted_glass(term_bgr, rx, ry, rw, rh, accent=acc)

        z, fx, fy = eval_keyframes(t, keyframes or [(0.0, 1.0, 0.5, 0.5)])
        zoomed = apply_subpixel_zoom(term_bgr, z, fx, fy, vw, vh)

        # Draw floating callout chip AFTER blur and AFTER zoom in bottom-right of viewport
        # so it is NEVER blurred, NEVER overlaps top commands, and NEVER clips off-screen!
        if chip and chip["t_start"] <= t <= chip["t_end"]:
            chip_pil = Image.fromarray(cv2.cvtColor(zoomed, cv2.COLOR_BGR2RGB))
            cdraw = ImageDraw.Draw(chip_pil)
            c_scale = width / 1920.0
            f_chip_vp = ImageFont.truetype(str(FONTS_DIR / "UbuntuMono-Bold.ttf"), max(12, int(round(21 * c_scale))))
            ctext = chip["text"]
            cb = cdraw.textbbox((0, 0), ctext, font=f_chip_vp)
            tw_c = cb[2] - cb[0]
            th_c = cb[3] - cb[1]
            pad_cx = int(round(22 * c_scale))
            pad_cy = int(round(12 * c_scale))
            cw = tw_c + pad_cx * 2
            ch = th_c + pad_cy * 2
            cx1 = vw - cw - int(round(28 * c_scale))
            cy1 = vh - ch - int(round(26 * c_scale))
            # Dark Ubuntu surface with crisp #E95420 border so it stands out cleanly
            cdraw.rounded_rectangle(
                [cx1, cy1, cx1 + cw, cy1 + ch],
                radius=ch // 2,
                fill=(30, 20, 26),
                outline=(233, 84, 32),
                width=max(2, int(round(2 * c_scale))),
            )
            cdraw.text((cx1 + pad_cx, cy1 + pad_cy - int(round(2 * c_scale))), ctext, font=f_chip_vp, fill=(255, 255, 255))
            zoomed = cv2.cvtColor(np.array(chip_pil), cv2.COLOR_RGB2BGR)

        canvas = base_bg.copy()
        canvas[vy:vy + vh, vx:vx + vw] = zoomed
        final_frame = alpha_blend_overlay(canvas, ov_bgra)
        writer.write(final_frame)

    writer.close()
    print(f"[TERM-LAB] {out_path.name} ({duration:.1f}s)")
