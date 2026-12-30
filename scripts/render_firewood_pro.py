#!/usr/bin/env python3
"""
FireWood Pro Renderer — Authentic After Effects-style Short Edit Engine.
Built for 1-to-1 FireWood Edits visual/audio craft using FFmpeg + Pillow + NumPy.

Features:
  - Dynamic subject-centered cropping from widescreen cinema to 9:10 (e.g. 720x800 or 1080x1200)
  - Automatic sub-bass slam peak detection for millisecond-locked drop cuts
  - Cubic ease-out zoom punch + damped multi-axis AE shake (zero black borders)
  - Decaying RGB chromatic aberration split (rgbashift) on beat hits
  - 2-frame white exposure flash on drop + power beats + climax micro-strobe
  - FireWood Dark HDR .cube 3D LUT + unsharp + vignette
  - Dynamic white top caption bar (Poppins ExtraBold Italic + crimson keyword)
  - Stacked kinetic Anton pre-drop impact typography
  - Glowing accent bar + handle watermark
  - Fiery orange wide-tracked Cinzel glowing outro wordmark
  - Layered SFX audio mix (riser into drop, sub-bass slam, impact hits, shutter flash)
"""

from __future__ import annotations
import argparse
import json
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
                # Set heavy weight on variable fonts when supported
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


def detect_bass_slams(audio_path: Path, start_s: float, dur_s: float) -> Tuple[float, List[float]]:
    """Find the exact sub-bass drop timestamp and hard slam beats inside [start_s, start_s+dur_s]."""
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

    # Locate loudest abrupt energy jump (main drop) between 30% and 55% of clip
    w = int(0.45 * sr / hop)
    lo = int(0.28 * n_f)
    hi = int(0.55 * n_f)
    best_i = lo
    best_score = -1.0
    for i in range(lo, hi):
        pre = float(np.mean(rms[max(0, i - w): i]))
        post = float(np.mean(rms[i: min(n_f, i + w // 2)]))
        peak = float(np.max(rms[i: min(n_f, i + 10)]))
        score = (post - pre) * 1.4 + peak * 0.6
        if score > best_score:
            best_score = score
            best_i = i
    drop_t = round(best_i * hop / sr, 3)

    # Find strong kick/slam peaks after drop
    flux = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    slam_times = [drop_t]
    min_gap = int(0.52 * sr / hop)
    last = best_i
    for i in range(best_i + min_gap, int(0.92 * n_f)):
        if i - last < min_gap:
            continue
        if rms[i] > 0.78 and flux[i] > 0.08 and rms[i] >= rms[i - 1] and rms[i] >= rms[i + 1]:
            slam_times.append(round(i * hop / sr, 3))
            last = i
    # Fallback regular grid if audio is quieter than threshold
    if len(slam_times) < 8:
        t = drop_t + 0.62
        slam_times = [drop_t]
        while t < dur_s - 0.5:
            slam_times.append(round(t, 3))
            t += 0.62
    return drop_t, slam_times


def make_caption_png(out: Path, w: int, h: int, before: str, accent: str, after: str, bar_h: int) -> Path:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([(0, 0), (w, bar_h)], fill=(252, 252, 254, 255))
    d.line([(0, bar_h), (w, bar_h)], fill=(210, 212, 218, 255), width=2)

    font = load_font("Poppins-ExtraBoldItalic.ttf", int(bar_h * 0.48))
    parts = [(before, (16, 16, 20, 255)), (accent, (225, 29, 72, 255)), (after, (16, 16, 20, 255))]
    widths = [d.textbbox((0, 0), txt, font=font)[2] - d.textbbox((0, 0), txt, font=font)[0] for txt, _ in parts]
    total_w = sum(widths)
    x = (w - total_w) / 2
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
    font = load_font("Anton-Regular.ttf", int(w * 0.115))
    x = int(w * 0.065)
    y = int(h * 0.56)
    lh = int(w * 0.114)
    for ln in lines:
        gd.text((x + 3, y + 4), ln, fill=(0, 0, 0, 230), font=font)
        d.text((x, y), ln, fill=(255, 255, 255, 248), font=font)
        y += lh
    glow = glow.filter(ImageFilter.GaussianBlur(radius=6))
    Image.alpha_composite(glow, img).save(out)
    return out


def make_watermark_png(out: Path, w: int, h: int, handle: str) -> Path:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    d = ImageDraw.Draw(img)

    bw = int(w * 0.22)
    by = int(h * 0.905)
    bx0 = (w - bw) // 2
    gd.rectangle([(bx0, by - 2), (bx0 + bw, by + 3)], fill=(255, 195, 70, 220))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=7))
    d.rectangle([(bx0, by), (bx0 + bw, by + 2)], fill=(255, 255, 255, 235))

    f = load_font("Montserrat-Italic-VF.ttf", int(w * 0.027))
    txt = "  ".join(handle.upper())
    bb = d.textbbox((0, 0), txt, font=f)
    tx = (w - (bb[2] - bb[0])) / 2
    d.text((tx + 1, by + 11), txt, fill=(0, 0, 0, 180), font=f)
    d.text((tx, by + 10), txt, fill=(255, 215, 95, 235), font=f)
    Image.alpha_composite(glow, img).save(out)
    return out


def make_outro_mp4(out: Path, w: int, h: int, fps: int, brand: str, dur: float = 2.6) -> Path:
    tmp_png = out.with_suffix(".png")
    bg = Image.new("RGBA", (w, h), (5, 3, 3, 255))
    glow_far = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow_near = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    spaced = " ".join(brand.upper())
    f_big = load_font("Cinzel-VF.ttf", int(w * 0.115))
    f_sm = load_font("Poppins-ExtraBoldItalic.ttf", int(w * 0.036))

    d_tmp = ImageDraw.Draw(fg)
    bb = d_tmp.textbbox((0, 0), spaced, font=f_big)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    bx = (w - bw) / 2
    by = (h - bh) / 2 + int(h * 0.01)

    ImageDraw.Draw(glow_far).text((bx, by), spaced, fill=(255, 65, 10, 245), font=f_big)
    ImageDraw.Draw(glow_near).text((bx, by), spaced, fill=(255, 155, 45, 235), font=f_big)
    glow_far = glow_far.filter(ImageFilter.GaussianBlur(radius=30))
    glow_near = glow_near.filter(ImageFilter.GaussianBlur(radius=9))

    d_fg = ImageDraw.Draw(fg)
    credit = "Edited By"
    bbc = d_fg.textbbox((0, 0), credit, font=f_sm)
    d_fg.text(((w - (bbc[2] - bbc[0])) / 2, by - int(h * 0.052)), credit, fill=(242, 242, 246, 230), font=f_sm)
    d_fg.text((bx, by), spaced, fill=(255, 178, 92, 255), font=f_big)

    comp = Image.alpha_composite(bg, glow_far)
    comp = Image.alpha_composite(comp, glow_near)
    comp = Image.alpha_composite(comp, fg)
    comp.convert("RGB").save(tmp_png)

    fade_out_st = max(0.3, dur - 0.75)
    # Slow eerie push-in zoom + smooth glow fade-in and fade-to-black
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(tmp_png),
        "-vf", (
            f"scale={int(w*1.08)}:{int(h*1.08)},"
            f"crop={w}:{h}:x='(in_w-out_w)/2':y='(in_h-out_h)/2',"
            f"fade=t=in:st=0:d=0.40,fade=t=out:st={fade_out_st:.3f}:d=0.75,"
            f"fps={fps},format=yuv420p"
        ),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an",
        str(out),
    ], check=True)
    tmp_png.unlink(missing_ok=True)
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
    shake_amp: float = 0.0,
    rgb_px: int = 0,
    flash: bool = False,
    strobe: bool = False,
    bias_x: float = 0.5,
    zoom_punch: bool = True,
) -> None:
    """Render one FireWood-styled cut with overscaled damped shake, RGB split, HDR LUT & flash."""
    # Overscale so zoom-punch & multi-axis shake NEVER show black border edges
    pad = 1.24 if is_drop else 1.10
    pw, ph = int(w * pad) // 2 * 2, int(h * pad) // 2 * 2
    vf = [
        f"scale={pw}:{ph}:force_original_aspect_ratio=increase",
        # Bias horizontal framing toward main subject (0.0=left, 0.5=center, 1.0=right)
        f"crop={pw}:{ph}:x='(in_w-{pw})*{bias_x:.2f}':y='(in_h-{ph})*0.5'",
    ]

    if is_drop and zoom_punch:
        # Dynamic punch zoom + damped sinusoidal shake (simulates AE oscillate3 + swing2 + ease-out scale)
        amp_x = shake_amp * (w * 0.042)
        amp_y = shake_amp * (h * 0.030)
        zexpr = "1.0+0.15*exp(-t*10.5)"
        cx = f"(in_w-out_w)/2+({amp_x:.1f}*exp(-t*6.8)*sin(t*58))"
        cy = f"(in_h-out_h)/2+({amp_y:.1f}*exp(-t*6.8)*cos(t*49))"
        vf.append(
            f"scale=w='trunc({pw}*({zexpr})/2)*2':h='trunc({ph}*({zexpr})/2)*2':eval=frame,"
            f"crop={w}:{h}:x='{cx}':y='{cy}'"
        )
    else:
        # Subtle slow floating drift during pre-drop (AE Smooth Float)
        drift_x = w * 0.015
        drift_y = h * 0.010
        vf.append(
            f"crop={w}:{h}:x='(in_w-{w})/2+({drift_x:.1f}*sin(t*2.1))':y='(in_h-{h})/2+({drift_y:.1f}*cos(t*1.6))'"
        )

    # FireWood signature CC — lift movie shadows cleanly before HDR contrast so details POP!
    lp = str(lut).replace("\\", "/").replace(":", "\\:")
    if is_drop:
        vf.append("eq=gamma=1.32:contrast=1.10:saturation=1.22")
        vf.append(f"lut3d='{lp}'")
        vf.append("eq=gamma=1.16:contrast=1.08:saturation=1.14")
        vf.append("unsharp=5:5:1.15:5:5:0.0")
    else:
        # Moody cool-desaturated pre-drop build-up look (still crisp & visible!)
        vf.append("eq=gamma=1.18:contrast=1.12:saturation=0.55")
        vf.append("unsharp=3:3:0.65:3:3:0.0")
    vf.append("vignette=PI/4.6")

    # Chromatic aberration RGB split right on beat impact!
    if rgb_px > 0:
        vf.append(f"rgbashift=rh={rgb_px}:bh=-{rgb_px}:rv={max(1, rgb_px // 3)}:bv=-{max(1, rgb_px // 3)}:edge=smear")

    # Authentic AE Exposure flash (keeps blacks inky while blowing out highlights — NO milky grey!)
    if strobe:
        vf.append("eq=gamma='if(lt(mod(t,0.16),0.055),2.25,1.0)':contrast='if(lt(mod(t,0.16),0.055),1.38,1.0)'")
    elif flash:
        vf.append("eq=gamma='1.0+1.18*exp(-t*18)':contrast='1.0+0.26*exp(-t*18)'")

    vf.append(f"fps={fps},format=yuv420p")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{max(0.0, start_s):.3f}", "-t", f"{max(0.18, dur_s):.3f}",
        "-i", str(src),
        "-vf", ",".join(vf),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an",
        str(out),
    ], check=True)


def build_sfx_audio(out_wav: Path, music_src: Path, music_start: float, total_dur: float, drop_t: float, slam_times: List[float]) -> Path:
    """Layer phonk music + riser into drop + sub-bass drop + impact hits + shutter flash + soft fade-out."""
    riser = SFX_DIR / "sfx_riser_2s.wav"
    subdrop = SFX_DIR / "sfx_sub_drop.wav"
    hit = SFX_DIR / "sfx_impact_hit.wav"
    shutter = SFX_DIR / "sfx_shutter_flash.wav"

    inputs = ["-ss", f"{music_start:.3f}", "-t", f"{total_dur:.3f}", "-i", str(music_src)]
    fc = [f"[0:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.05,bass=g=3.2:f=85:w=0.6,afade=t=in:st=0:d=0.25,afade=t=out:st={total_dur-1.4:.2f}:d=1.4[m]"]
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

    add_sfx(riser, max(0.0, drop_t - 1.95), 0.55)
    add_sfx(subdrop, drop_t, 0.92)
    add_sfx(shutter, drop_t, 0.48)
    for k, st in enumerate(slam_times[1:8]):
        if k % 2 == 0:
            add_sfx(hit, st, 0.45)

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
    ap.add_argument("--src", type=Path, required=True, help="Source movie MP4")
    ap.add_argument("--audio", type=Path, required=True, help="Phonk/music track")
    ap.add_argument("--audio-start", type=float, default=17.0)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=800)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--brand", default="NIKHIL")
    ap.add_argument("--lut", default="cc_01_firewood_dark_hdr.cube")
    args = ap.parse_args()

    w, h, fps = args.width, args.height, args.fps
    lut = LUT_DIR / args.lut
    main_dur = 18.60
    outro_dur = 2.60
    total_dur = main_dur + outro_dur

    drop_t, slams = detect_bass_slams(args.audio, args.audio_start, main_dur)
    print(f"Detected DROP @ {drop_t:.3f}s | {len(slams)} slam peaks: {slams[:16]}")

    # Cherry-picked bright, high-impact CHARGE shots: (timestamp_s, subject_bias_x)
    pre_shots = [
        (18.5, 0.52),   # man surrounded by dark candles (lum 43.8)
        (22.0, 0.45),   # dark foggy monolith silhouette (lum 41.9)
        (50.0, 0.46),   # clutching green energy core (lum 47.6)
        (67.5, 0.55),   # exhausted in shadows (lum 34.4)
        (177.5, 0.56),  # gritty orange-lit scarred face (lum 40.9)
        (181.0, 0.56),  # glowing embers rising around hands
        (184.5, 0.56),  # pure flame close-up right before drop! (lum 52.9)
    ]
    drop_shots = [
        (78.0, 0.48),   # spark explosion (DROP! lum 71.3)
        (81.5, 0.50),   # glowing plasma blast (lum 74.1)
        (85.0, 0.52),   # robot laser beam (lum 71.1)
        (99.0, 0.62),   # magenta cyborg close-up (lum 37.9, max 250)
        (92.0, 0.50),   # charging straight at mech (lum 42.0)
        (95.5, 0.52),   # battle sparks burst (lum 44.7)
        (102.5, 0.45),  # red-eyed droid lunge (lum 41.3)
        (116.5, 0.48),  # towering red-eyed droid (max 255)
        (125.0, 0.52),  # cracked magenta cyborg face (max 255)
        (139.0, 0.48),  # silhouette walking away from exploding citadel (max 244)
        (177.5, 0.56),  # gritty scarred hero in fiery glow (max 255)
        (184.5, 0.56),  # pure flame climax (lum 52.9)
        (78.0, 0.52),   # explosion reprise
        (85.0, 0.48),   # laser reprise
        (99.0, 0.62),   # cyborg climax
    ]

    # Build pre-drop cut schedule (0..drop_t)
    pre_times = np.linspace(0.0, drop_t, len(pre_shots) + 1).tolist()
    cuts = []
    for i, (ts, bx) in enumerate(pre_shots):
        cuts.append(("pre", ts, bx, pre_times[i], pre_times[i + 1], i))

    # Build drop cut schedule strictly locked to slam peaks + fast finale cuts (never drag last shot!)
    raw_edges = [t for t in slams if drop_t <= t < main_dur - 0.35]
    drop_edges = list(raw_edges)
    last_e = drop_edges[-1]
    while main_dur - last_e > 0.85:
        last_e = round(last_e + 0.62, 3)
        if last_e < main_dur - 0.30:
            drop_edges.append(last_e)
    drop_edges.append(main_dur)
    for i in range(len(drop_edges) - 1):
        ts, bx = drop_shots[i % len(drop_shots)]
        cuts.append(("drop", ts, bx, drop_edges[i], drop_edges[i + 1], i))

    print(f"Rendering {len(cuts)} beat-locked cuts + fiery outro @ {w}x{h} {fps}fps...")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        seg_paths = []
        for idx, (phase, ts, bx, st, en, local_i) in enumerate(cuts):
            dur = en - st
            seg = tdir / f"seg_{idx:03d}.mp4"
            is_drop = phase == "drop"
            is_climax = is_drop and idx == len(cuts) - 1
            render_shot(
                args.src, seg, ts, dur, w, h, fps, lut,
                is_drop=is_drop,
                shake_amp=1.35 if (is_drop and local_i == 0) else (1.0 if is_drop else 0.0),
                rgb_px=12 if (is_drop and local_i == 0) else (7 if is_drop and local_i % 2 == 0 else (4 if is_drop else 0)),
                flash=is_drop and (local_i == 0 or local_i % 3 == 0),
                strobe=is_climax,
                bias_x=bx,
                zoom_punch=is_drop,
            )
            seg_paths.append(seg)

        outro = make_outro_mp4(tdir / "outro.mp4", w, h, fps, brand=args.brand, dur=outro_dur)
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
        wm = make_watermark_png(tdir / "wm.png", w, h, f"{args.brand} EDITS")

        mixed_wav = build_sfx_audio(tdir / "audio_mix.wav", args.audio, args.audio_start, total_dur, drop_t, drop_edges[:-1])

        fc = (
            f"[0:v][1:v]overlay=0:0:enable='between(t,0,{drop_t:.3f})'[v1];"
            f"[v1][2:v]overlay=0:0:enable='between(t,{drop_t:.3f},{main_dur:.3f})'[v2];"
            f"[v2][3:v]overlay=0:0:enable='between(t,1.5,{min(drop_t-1.2,4.4):.3f})'[v3];"
            f"[v3][4:v]overlay=0:0:enable='between(t,0,{main_dur:.3f})'[vout]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(joined),
            "-i", str(cap_pre),
            "-i", str(cap_drop),
            "-i", str(kinetic),
            "-i", str(wm),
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
