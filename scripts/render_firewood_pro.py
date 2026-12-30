#!/usr/bin/env python3
"""
FireWood Pro Renderer v3 — Authentic After Effects-style Short Edit Engine.
Built for 1-to-1 FireWood Edits visual/audio craft using FFmpeg + Pillow + NumPy.

Upgrades in v3:
  - High-energy speed-ramped footage locked to phonk tempo (1.5x pre-drop, 2.15x drop!)
  - Double-time rapid climax cut bursts (~0.30s) + snappy beat-slam cuts (~0.45-0.60s)
  - Exact FireWood animated mid-video watermark (expanding glow bar -> NIKHIL electric blue
    -> EDITS neon lime -> magenta flash -> smooth retract loop)
  - Exact FireWood fiery outro (giant 3.2x -> 1.0x blurred zoom-slam snapping into focus over
    darkened moving final clip, ember pulse, left-to-right erase wipe to black)
"""

from __future__ import annotations
import argparse
import math
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
LUT_DIR = ROOT / "presets" / "luts"
SFX_DIR = ROOT / "assets" / "sfx"


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        FONTS / name,
        FONTS / "Poppins-ExtraBoldItalic.ttf",
        FONTS / "Anton-Regular.ttf",
        FONTS / "Cinzel-VF.ttf",
        Path("/system/fonts/DroidSans-Bold.ttf"),
    ]
    for p in candidates:
        if p.exists():
            try:
                f = ImageFont.truetype(str(p), size)
                if "VF" in p.name:
                    try:
                        f.set_variation_by_name("Bold")
                    except Exception:
                        try:
                            f.set_variation_by_axes([700])
                        except Exception:
                            pass
                return f
            except Exception:
                continue
    return ImageFont.load_default()


def ease_out_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 if x >= 1.0 else 1.0 - pow(2.0, -10.0 * x)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - pow(1.0 - x, 3.0)


def ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def detect_bass_slams(audio_path: Path, start_s: float, dur_s: float) -> Tuple[float, List[float]]:
    sr = 16000
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-ss", f"{start_s:.3f}", "-t", f"{dur_s:.3f}",
        "-i", str(audio_path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"
    ])
    aud = np.frombuffer(raw, dtype=np.float32)
    hop = 256  # 16ms
    n_f = len(aud) // hop
    frames = aud[: n_f * hop].reshape(n_f, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-10)

    # Locate loudest abrupt energy jump (main drop) between 28% and 55% of clip
    w = int(0.42 * sr / hop)
    lo = int(0.28 * n_f)
    hi = int(0.55 * n_f)
    best_i, best_score = lo, -1.0
    for i in range(lo, hi):
        pre = float(np.mean(rms[max(0, i - w): i]))
        post = float(np.mean(rms[i: min(n_f, i + w // 2)]))
        peak = float(np.max(rms[i: min(n_f, i + 10)]))
        score = (post - pre) * 1.4 + peak * 0.6
        if score > best_score:
            best_score = score
            best_i = i
    drop_t = round(best_i * hop / sr, 3)

    flux = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    slam_times = [drop_t]
    min_gap = int(0.44 * sr / hop)
    last = best_i
    for i in range(best_i + min_gap, int(0.95 * n_f)):
        if i - last < min_gap:
            continue
        if rms[i] > 0.72 and flux[i] > 0.06 and rms[i] >= rms[i - 1] and rms[i] >= rms[i + 1]:
            slam_times.append(round(i * hop / sr, 3))
            last = i
    if len(slam_times) < 10:
        t = drop_t + 0.56
        slam_times = [drop_t]
        while t < dur_s - 0.35:
            slam_times.append(round(t, 3))
            t += 0.56
    return drop_t, slam_times


def make_caption_png(out: Path, w: int, h: int, before: str, accent: str, after: str, bar_h: int) -> Path:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([(0, 0), (w, bar_h)], fill=(252, 252, 254, 255))
    d.line([(0, bar_h), (w, bar_h)], fill=(210, 212, 218, 255), width=2)

    font = load_font("Poppins-ExtraBoldItalic.ttf", int(bar_h * 0.48))
    parts = [(before, (16, 16, 20, 255)), (accent, (225, 29, 72, 255)), (after, (16, 16, 20, 255))]
    widths = [d.textbbox((0, 0), txt, font=font)[2] - d.textbbox((0, 0), txt, font=font)[0] for txt, _ in parts]
    x = (w - sum(widths)) / 2
    bb_ref = d.textbbox((0, 0), "Ag", font=font)
    y = (bar_h - (bb_ref[3] - bb_ref[1])) / 2 - bb_ref[1] * 0.55
    for (txt, col), tw in zip(parts, widths):
        d.text((x, y), txt, fill=col, font=font)
        x += tw
    img.save(out)
    return out


def make_kinetic_png(out: Path, w: int, h: int, lines: List[str]) -> Path:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    d = ImageDraw.Draw(img)
    font = load_font("Anton-Regular.ttf", int(w * 0.112))
    x = int(w * 0.06)
    y = int(h * 0.55)
    lh = int(w * 0.112)
    for ln in lines:
        gd.text((x + 3, y + 4), ln, fill=(0, 0, 0, 235), font=font)
        d.text((x, y), ln, fill=(255, 255, 255, 250), font=font)
        y += lh
    glow = glow.filter(ImageFilter.GaussianBlur(radius=6))
    Image.alpha_composite(glow, img).save(out)
    return out


def render_animated_wm_overlay(out_mov: Path, w: int, total_dur: float, brand: str, fps: int = 30) -> Path:
    """
    Replicates FireWood Edits' EXACT animated mid-video watermark (studied from wm_anim.jpg):
      - Thin glowing white horizontal bar expands outward from center
      - BRAND ('NIKHIL') glitches in with electric cyan-blue neon glow
      - Morphs to 'EDITS' with electric lime-yellow glow
      - Flashes vibrant magenta/violet glow
      - Smoothly fades & bar retracts back to center on a crisp 2.6s loop
    Rendered to a small transparent strip (w x 116) for blazing speed!
    """
    sh = 116
    cycle_dur = 2.60
    n_frames = int(total_dur * fps)
    f_main = load_font("Anton-Regular.ttf", int(w * 0.044))
    bar_max_w = int(w * 0.24)
    bar_y = 26

    # Encode lossless-ish transparent PNG-in-MOV (qtrle supports RGBA natively & fast!)
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{sh}", "-r", str(fps), "-i", "-",
        "-c:v", "qtrle", "-pix_fmt", "argb", str(out_mov),
    ], stdin=subprocess.PIPE)
    assert proc.stdin is not None

    def draw_glow_word(canvas: Image.Image, text: str, rgb: Tuple[int, int, int], alpha: float, y_off: int, x_jitter: int = 0) -> Image.Image:
        if alpha <= 0.02:
            return canvas
        spaced = " ".join(text.upper())
        g = Image.new("RGBA", (w, sh), (0, 0, 0, 0))
        fg = Image.new("RGBA", (w, sh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        fd = ImageDraw.Draw(fg)
        bb = fd.textbbox((0, 0), spaced, font=f_main)
        tw = bb[2] - bb[0]
        tx = (w - tw) / 2 + x_jitter
        ty = bar_y + 12 + y_off

        a_glow = int(min(1.0, alpha) * 235)
        a_core = int(min(1.0, alpha) * 255)
        # Wide neon colored aura + crisp bright core
        gd.text((tx, ty), spaced, fill=(rgb[0], rgb[1], rgb[2], a_glow), font=f_main)
        g = g.filter(ImageFilter.GaussianBlur(radius=6))
        fd.text((tx + 1, ty + 2), spaced, fill=(0, 0, 0, int(alpha * 190)), font=f_main)
        # Tinted white-hot center
        core = (min(255, rgb[0] + 155), min(255, rgb[1] + 155), min(255, rgb[2] + 155), a_core)
        fd.text((tx, ty), spaced, fill=core, font=f_main)
        out = Image.alpha_composite(canvas, g)
        return Image.alpha_composite(out, fg)

    for fi in range(n_frames):
        t = (fi / fps) % cycle_dur
        frame = Image.new("RGBA", (w, sh), (0, 0, 0, 0))

        # 1. Expanding / retracting glowing white bar
        if t < 0.35:
            bp = ease_out_cubic(t / 0.35)
        elif t > 2.22:
            bp = 1.0 - ease_in_out((t - 2.22) / 0.38)
        else:
            bp = 1.0
        cur_bw = int(bar_max_w * bp)
        if cur_bw > 4:
            bx0 = (w - cur_bw) // 2
            bglow = Image.new("RGBA", (w, sh), (0, 0, 0, 0))
            ImageDraw.Draw(bglow).rectangle([(bx0, bar_y - 2), (bx0 + cur_bw, bar_y + 3)], fill=(255, 255, 255, int(210 * bp)))
            bglow = bglow.filter(ImageFilter.GaussianBlur(radius=4))
            frame = Image.alpha_composite(frame, bglow)
            ImageDraw.Draw(frame).rectangle([(bx0, bar_y), (bx0 + cur_bw, bar_y + 2)], fill=(255, 255, 255, int(245 * bp)))

        # 2. Brand word ('NIKHIL') electric blue-white glow + micro glitch snap
        if 0.25 <= t < 1.32:
            if t < 0.48:
                p = ease_out_cubic((t - 0.25) / 0.23)
                jit = int(5 * math.sin(fi * 3.7) * (1.0 - p))
                frame = draw_glow_word(frame, brand, (56, 152, 255), p, int((1.0 - p) * 14), jit)
            elif t < 1.12:
                pulse = 0.88 + 0.12 * math.sin(t * 20.0)
                col = (70, 165, 255) if (fi // 3) % 4 != 0 else (245, 250, 255)
                frame = draw_glow_word(frame, brand, col, pulse, 0, 0)
            else:
                p = 1.0 - ease_in_out((t - 1.12) / 0.20)
                frame = draw_glow_word(frame, brand, (165, 95, 255), p, int((1.0 - p) * -8), int(4 * (1 - p)))

        # 3. 'EDITS' neon lime-yellow -> vibrant magenta flash -> fade
        elif 1.32 <= t < 2.38:
            if t < 1.54:
                p = ease_out_cubic((t - 1.32) / 0.22)
                frame = draw_glow_word(frame, "EDITS", (215, 250, 45), p, int((1.0 - p) * 12), 0)
            elif t < 1.92:
                # Lime yellow -> sharp electric magenta flash (exact FireWood look!)
                mix = ease_in_out((t - 1.54) / 0.38)
                col = (int(215 + 15 * mix), int(250 - 185 * mix), int(45 + 195 * mix))
                frame = draw_glow_word(frame, "EDITS", col, 1.0, 0, 0)
            else:
                p = 1.0 - ease_in_out((t - 1.92) / 0.46)
                frame = draw_glow_word(frame, "EDITS", (225, 65, 240), p, int((1.0 - p) * 6), 0)

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("Animated watermark render failed")
    return out_mov


def make_outro_mp4(out: Path, bg_src: Path, bg_start: float, w: int, h: int, fps: int, brand: str, dur: float = 2.60) -> Path:
    """
    Exact FireWood Edits fiery outro (studied from outro_anim.jpg):
      - Darkened moving action clip plays BEHIND the wordmark
      - Giant 3.2x -> 1.0x blurred zoom-slam snapping razor-sharp into focus ('Edited By' / BRAND)
      - Warm orange-gold ember glow pulse
      - Smooth left-to-right erase wipe + fade to pure black
    """
    # Step 1: Render darkened, slightly defocused moving background clip fading to pure black
    bg_mp4 = out.with_suffix(".bg.mp4")
    fade_bg_st = max(0.3, dur - 0.95)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{bg_start:.3f}", "-t", f"{dur:.3f}", "-i", str(bg_src),
        "-vf", (
            f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"eq=brightness=-0.18:contrast=1.18:saturation=0.72,gblur=sigma=2.2,"
            f"fade=t=out:st={fade_bg_st:.2f}:d=0.95,fps={fps},format=yuv420p"
        ),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an",
        str(bg_mp4),
    ], check=True)

    # Step 2: Pre-render crisp fiery base wordmark PNG (oversized canvas so zoom-slam stays razor sharp!)
    cw, ch = w * 2, h * 2
    base_glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    base_near = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    base_fg = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    spaced = " ".join(brand.upper())
    f_big = load_font("Cinzel-VF.ttf", int(w * 0.21))
    f_sm = load_font("Poppins-ExtraBoldItalic.ttf", int(w * 0.068))

    dtmp = ImageDraw.Draw(base_fg)
    bb = dtmp.textbbox((0, 0), spaced, font=f_big)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    bx = (cw - bw) / 2
    by = (ch - bh) / 2 + int(h * 0.02)

    ImageDraw.Draw(base_glow).text((bx, by), spaced, fill=(255, 62, 8, 250), font=f_big)
    ImageDraw.Draw(base_near).text((bx, by), spaced, fill=(255, 145, 32, 240), font=f_big)
    base_glow = base_glow.filter(ImageFilter.GaussianBlur(radius=46))
    base_near = base_near.filter(ImageFilter.GaussianBlur(radius=14))

    dfg = ImageDraw.Draw(base_fg)
    credit = "Edited By"
    bbc = dfg.textbbox((0, 0), credit, font=f_sm)
    dfg.text(((cw - (bbc[2] - bbc[0])) / 2, by - int(h * 0.095)), credit, fill=(246, 246, 250, 240), font=f_sm)
    dfg.text((bx, by), spaced, fill=(255, 185, 92, 255), font=f_big)

    wordmark_full = Image.alpha_composite(base_glow, base_near)
    wordmark_full = Image.alpha_composite(wordmark_full, base_fg)

    # Step 3: Stream 30fps animated zoom-slam + blur-to-sharp + directional wipe over bg_mp4
    fg_fps = 30
    n_f = int(dur * fg_fps)
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(bg_mp4),
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fg_fps), "-i", "-",
        "-filter_complex", f"[0:v][1:v]overlay=0:0:shortest=1,fps={fps},format=yuv420p[vout]",
        "-map", "[vout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an",
        str(out),
    ], stdin=subprocess.PIPE)
    assert proc.stdin is not None

    for fi in range(n_f):
        t = fi / fg_fps
        # Zoom-slam scale: 3.1x -> 1.0x (snaps hard in 0.48s), then gentle push 1.0 -> 1.06
        if t < 0.48:
            p = ease_out_expo(t / 0.48)
            scale = 3.10 - 2.10 * p
            blur_r = 16.0 * (1.0 - p)
            alpha = min(1.0, t / 0.14)
        else:
            p2 = (t - 0.48) / max(0.01, dur - 0.48)
            scale = 1.0 + 0.06 * p2
            blur_r = 0.0
            alpha = 1.0

        tw = max(2, int(w * scale))
        th = max(2, int(h * scale))
        scaled = wordmark_full.resize((tw, th), Image.Resampling.BILINEAR)
        if blur_r > 0.6:
            scaled = scaled.filter(ImageFilter.GaussianBlur(radius=blur_r))

        frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        frame.paste(scaled, ((w - tw) // 2, (h - th) // 2), scaled)

        # Apply alpha fade-in + subtle ember flicker + left-to-right erase wipe exit (1.42s -> 2.38s)
        arr = np.array(frame, dtype=np.float32)
        if t < 0.48:
            arr[..., 3] *= alpha
        elif t < 1.42:
            flick = 0.92 + 0.08 * math.sin(t * 28.0)
            arr[..., 3] *= flick
        else:
            wp = ease_in_out((t - 1.42) / 0.92)
            # Soft directional wipe from right edge toward left (matches FIREW... wipe!)
            xs = np.linspace(0.0, 1.0, w, dtype=np.float32)
            edge = 1.08 - wp * 1.25
            mask = np.clip((edge - xs) / 0.24, 0.0, 1.0)
            fade = max(0.0, 1.0 - wp * 1.08)
            arr[..., 3] *= (mask[None, :] * fade)

        proc.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())

    proc.stdin.close()
    proc.wait()
    bg_mp4.unlink(missing_ok=True)
    if proc.returncode != 0:
        raise RuntimeError("Outro slam render failed")
    return out


def render_shot(
    src: Path,
    out: Path,
    start_s: float,
    dur_s: float,
    w: int,
    h: int,
    fps: int,
    lut: Path,
    is_drop: bool,
    speed: float = 1.5,
    shake_amp: float = 0.0,
    rgb_px: int = 0,
    flash: bool = False,
    strobe: bool = False,
    bias_x: float = 0.5,
    zoom_punch: bool = True,
) -> None:
    """Speed-ramped cut synced to phonk energy with overscaled punch zoom, shake, RGB split & HDR CC."""
    src_dur = max(0.35, dur_s * speed + 0.25)
    pad = 1.28 if is_drop else 1.14
    pw, ph = int(w * pad) // 2 * 2, int(h * pad) // 2 * 2
    vf = [
        f"setpts=PTS/{speed:.3f}",
        f"scale={pw}:{ph}:force_original_aspect_ratio=increase",
        f"crop={pw}:{ph}:x='(in_w-{pw})*{bias_x:.2f}':y='(in_h-{ph})*0.5'",
    ]

    if is_drop and zoom_punch:
        # Aggressive AE snap-in zoom punch + faster damped shake matched to phonk slams!
        amp_x = shake_amp * (w * 0.048)
        amp_y = shake_amp * (h * 0.034)
        zexpr = "1.0+0.20*exp(-t*12.5)"
        cx = f"(in_w-out_w)/2+({amp_x:.1f}*exp(-t*7.2)*sin(t*72))"
        cy = f"(in_h-out_h)/2+({amp_y:.1f}*exp(-t*7.2)*cos(t*61))"
        vf.append(
            f"scale=w='trunc({pw}*({zexpr})/2)*2':h='trunc({ph}*({zexpr})/2)*2':eval=frame,"
            f"crop={w}:{h}:x='{cx}':y='{cy}'"
        )
    else:
        # Energetic subtle push-in during pre-drop (never stagnant!)
        zexpr = f"1.0+0.07*(t/{max(0.2, dur_s):.2f})"
        drift_x = w * 0.020
        drift_y = h * 0.012
        vf.append(
            f"scale=w='trunc({pw}*({zexpr})/2)*2':h='trunc({ph}*({zexpr})/2)*2':eval=frame,"
            f"crop={w}:{h}:x='(in_w-{w})/2+({drift_x:.1f}*sin(t*4.2))':y='(in_h-{h})/2+({drift_y:.1f}*cos(t*3.1))'"
        )

    lp = str(lut).replace("\\", "/").replace(":", "\\:")
    if is_drop:
        vf.append("eq=gamma=1.34:contrast=1.10:saturation=1.24")
        vf.append(f"lut3d='{lp}'")
        vf.append("eq=gamma=1.16:contrast=1.08:saturation=1.14")
        vf.append("unsharp=5:5:1.20:5:5:0.0")
    else:
        vf.append("eq=gamma=1.20:contrast=1.14:saturation=0.58")
        vf.append("unsharp=3:3:0.70:3:3:0.0")
    vf.append("vignette=PI/4.6")

    if rgb_px > 0:
        vf.append(f"rgbashift=rh={rgb_px}:bh=-{rgb_px}:rv={max(1, rgb_px // 3)}:bv=-{max(1, rgb_px // 3)}:edge=smear")

    if strobe:
        vf.append("eq=gamma='if(lt(mod(t,0.14),0.05),2.35,1.0)':contrast='if(lt(mod(t,0.14),0.05),1.40,1.0)'")
    elif flash:
        vf.append("eq=gamma='1.0+1.25*exp(-t*20)':contrast='1.0+0.28*exp(-t*20)'")

    vf.append(f"fps={fps},format=yuv420p")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{max(0.0, start_s):.3f}", "-t", f"{src_dur:.3f}",
        "-i", str(src),
        "-vf", ",".join(vf),
        "-t", f"{max(0.18, dur_s):.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an",
        str(out),
    ], check=True)


def build_sfx_audio(out_wav: Path, music_src: Path, music_start: float, total_dur: float, drop_t: float, slam_times: List[float]) -> Path:
    riser = SFX_DIR / "sfx_riser_2s.wav"
    subdrop = SFX_DIR / "sfx_sub_drop.wav"
    hit = SFX_DIR / "sfx_impact_hit.wav"
    shutter = SFX_DIR / "sfx_shutter_flash.wav"

    inputs = ["-ss", f"{music_start:.3f}", "-t", f"{total_dur:.3f}", "-i", str(music_src)]
    fc = [f"[0:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.08,bass=g=3.6:f=85:w=0.6,afade=t=in:st=0:d=0.20,afade=t=out:st={total_dur-1.2:.2f}:d=1.2[m]"]
    mix_labels = ["[m]"]
    idx = 1

    def add_sfx(path: Path, at_s: float, vol: float) -> None:
        nonlocal idx
        if not path.exists() or at_s < 0 or at_s >= total_dur:
            return
        inputs.extend(["-i", str(path)])
        ms = int(at_s * 1000)
        lbl = f"s{idx}"
        fc.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,volume={vol:.2f},adelay={ms}|{ms}[{lbl}]")
        mix_labels.append(f"[{lbl}]")
        idx += 1

    add_sfx(riser, max(0.0, drop_t - 1.95), 0.58)
    add_sfx(subdrop, drop_t, 0.95)
    add_sfx(shutter, drop_t, 0.50)
    for k, st in enumerate(slam_times[1:10]):
        if k % 2 == 0:
            add_sfx(hit, st, 0.42)

    n = len(mix_labels)
    fc.append(f"{''.join(mix_labels)}amix=inputs={n}:normalize=0:duration=first,alimiter=limit=0.96:attack=3:release=35[aout]")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", *inputs,
        "-filter_complex", ";".join(fc), "-map", "[aout]",
        "-ar", "44100", "-ac", "2", str(out_wav)
    ], check=True)
    return out_wav


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, required=True)
    ap.add_argument("--audio", type=Path, required=True)
    ap.add_argument("--audio-start", type=float, default=18.8)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=800)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--brand", default="NIKHIL")
    ap.add_argument("--lut", default="cc_01_firewood_dark_hdr.cube")
    args = ap.parse_args()

    w, h, fps = args.width, args.height, args.fps
    lut = LUT_DIR / args.lut
    main_dur = 17.10
    outro_dur = 2.60
    total_dur = main_dur + outro_dur

    drop_t, slams = detect_bass_slams(args.audio, args.audio_start, main_dur)
    print(f"Detected DROP @ {drop_t:.3f}s | {len(slams)} slam peaks: {slams[:16]}")

    # Top motion-scored CHARGE shots from automated optical-diff scan!
    pre_shots = [
        (18.5, 0.50),   # motion 45.2, candlelight man
        (22.5, 0.45),   # motion 45.8, foggy monolith
        (34.5, 0.48),   # motion 53.8, mechanical tension
        (39.0, 0.52),   # motion 75.0, kinetic burst!
        (41.5, 0.50),   # motion 42.0, fast reach
        (44.0, 0.50),   # motion 39.4, metal hand
        (48.5, 0.50),   # motion 30.8, corridor dash
        (55.0, 0.52),   # motion 29.0, fight prep
        (58.0, 0.52),   # motion 25.2, energy vial
        (67.0, 0.55),   # motion 33.9, impact hit
        (175.5, 0.54),  # motion 23.8, fire-lit silhouette
        (178.5, 0.56),  # motion 24.3, scarred face grit
    ]
    drop_shots = [
        (80.5, 0.50),   # motion 54.4, lum 86.6 — HUGE explosion (DROP!)
        (86.0, 0.50),   # motion 54.7, lum 58.6 — laser plasma blast!
        (90.0, 0.50),   # motion 35.3 — charging mech in sparks
        (94.5, 0.50),   # motion 35.9 — fierce combat strike
        (99.0, 0.62),   # motion 23.9 — magenta cyborg close-up
        (123.5, 0.52),  # motion 33.9 — neon cyborg whip motion
        (77.5, 0.48),   # motion 26.9, lum 52.4 — spark ignition!
        (102.5, 0.45),  # motion 24.0 — red-eyed droid lunge
        (182.0, 0.56),  # motion 46.8, lum 71.4 — blazing fire embers!
        (107.0, 0.50),  # motion 23.3 — violent robot grapple
        (80.5, 0.44),   # fast explosion reprise
        (86.0, 0.56),   # laser reprise
        (94.5, 0.45),   # combat reprise
        (123.5, 0.56),  # cyborg climax
    ]

    # Snappy pre-drop cuts (~0.62s avg, NOT slow 1.3s!)
    pre_edges = []
    t = 0.0
    while t < drop_t - 0.35:
        pre_edges.append(round(t, 3))
        t += 0.64
    pre_edges.append(drop_t)

    cuts = []
    for i in range(len(pre_edges) - 1):
        ts, bx = pre_shots[i % len(pre_shots)]
        cuts.append(("pre", ts, bx, pre_edges[i], pre_edges[i + 1], i))

    # Drop cuts locked to bass slams + rapid double-time climax hits!
    drop_edges = [s for s in slams if drop_t <= s < main_dur - 0.90]
    if not drop_edges:
        drop_edges = [drop_t]
    # Add snappy double-time climax burst (~0.30s cuts!) in the final second before outro
    cur = drop_edges[-1]
    while cur < main_dur - 1.15:
        cur = round(cur + 0.52, 3)
        drop_edges.append(cur)
    for dt_step in (0.32, 0.30, 0.28):
        if drop_edges[-1] + dt_step < main_dur - 0.16:
            drop_edges.append(round(drop_edges[-1] + dt_step, 3))
    drop_edges.append(main_dur)

    for i in range(len(drop_edges) - 1):
        ts, bx = drop_shots[i % len(drop_shots)]
        cuts.append(("drop", ts, bx, drop_edges[i], drop_edges[i + 1], i))

    print(f"Rendering {len(cuts)} fast beat-locked cuts (1.5x pre / 2.15x drop!) + animated WM + outro slam @ {w}x{h} {fps}fps...")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        seg_paths = []
        for idx, (phase, ts, bx, st, en, local_i) in enumerate(cuts):
            dur = en - st
            seg = tdir / f"seg_{idx:03d}.mp4"
            is_drop = phase == "drop"
            is_climax = is_drop and idx >= len(cuts) - 2
            render_shot(
                args.src, seg, ts, dur, w, h, fps, lut,
                is_drop=is_drop,
                speed=2.15 if is_drop else 1.50,
                shake_amp=1.40 if (is_drop and local_i == 0) else (1.10 if is_drop else 0.0),
                rgb_px=13 if (is_drop and local_i == 0) else (8 if is_drop and local_i % 2 == 0 else (5 if is_drop else 0)),
                flash=is_drop and (local_i == 0 or local_i % 3 == 0),
                strobe=is_climax,
                bias_x=bx,
                zoom_punch=is_drop,
            )
            seg_paths.append(seg)

        # Fiery zoom-slam outro OVER moving darkened final neon cyborg clip!
        outro = make_outro_mp4(tdir / "outro.mp4", args.src, 99.0, w, h, fps, brand=args.brand, dur=outro_dur)
        seg_paths.append(outro)

        ct = tdir / "concat.txt"
        ct.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")
        joined = tdir / "joined.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
            "-i", str(ct), "-c", "copy", str(joined)
        ], check=True)

        bar_h = int(h * 0.095)
        cap_pre = make_caption_png(tdir / "cap_pre.png", w, h, "“Before ", "Locking In", "”", bar_h)
        cap_drop = make_caption_png(tdir / "cap_drop.png", w, h, "“After ", "Locking In", "”", bar_h)
        kinetic = make_kinetic_png(tdir / "kinetic.png", w, h, ["DOUBT", "PRESSURE", "SILENCE"])
        wm_anim = render_animated_wm_overlay(tdir / "wm_anim.mov", w, main_dur, args.brand, fps=30)

        mixed_wav = build_sfx_audio(tdir / "audio_mix.wav", args.audio, args.audio_start, total_dur, drop_t, drop_edges[:-1])

        wm_y = h - 116 - int(h * 0.025)
        fc = (
            f"[0:v][1:v]overlay=0:0:enable='between(t,0,{drop_t:.3f})'[v1];"
            f"[v1][2:v]overlay=0:0:enable='between(t,{drop_t:.3f},{main_dur:.3f})'[v2];"
            f"[v2][3:v]overlay=0:0:enable='between(t,1.2,{min(drop_t-1.0,3.6):.3f})'[v3];"
            f"[v3][4:v]overlay=0:{wm_y}:enable='between(t,0.1,{main_dur:.3f})'[vout]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(joined),
            "-i", str(cap_pre),
            "-i", str(cap_drop),
            "-i", str(kinetic),
            "-i", str(wm_anim),
            "-i", str(mixed_wav),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "5:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            "-shortest", str(args.out),
        ], check=True)
        print(f"DONE -> {args.out} ({args.out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
