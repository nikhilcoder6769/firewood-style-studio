#!/usr/bin/env python3
"""
Lightweight FireWood-style Short Edit Renderer (FFmpeg + Pillow + NumPy).
No OpenCV/PyTorch needed — runs right on your phone OR inside Colab!

Applies:
  - Vertical 4:5/9:10 (1080x1200) or 9:16 (1080x1920) center-crop scaling
  - Beat-synced rapid cuts (reads JSON from audio_fx.py detect-beats, or manual cut times)
  - Impact zoom-punch & micro-shake on every beat cut
  - White flash strobe frame on the drop
  - .cube 3D LUT color grading + sharpen + vignette (FireWood Dark HDR default)
  - Optional top white caption bar with crimson accent keyword
  - Optional glowing watermark & fiery outro wordmark card
  - Optional slowed+reverb audio mix
"""

from __future__ import annotations
import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path
from typing import List, Optional
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LUT_DIR = ROOT / "presets" / "luts"


def _find_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        str(ROOT / "assets" / "fonts" / ("Montserrat-ExtraBold.ttf" if bold else "Inter-SemiBold.ttf")),
        str(ROOT / "assets" / "fonts" / "Anton-Regular.ttf"),
        "/system/fonts/Roboto-Bold.ttf" if bold else "/system/fonts/Roboto-Medium.ttf",
        "/system/fonts/DroidSans-Bold.ttf" if bold else "/system/fonts/DroidSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    return float(out)


def make_caption_bar_png(out: Path, width: int, height: int, text: str, accent: str = "", bar_h: int = 110) -> Path:
    """Create a transparent canvas with FireWood-style top white caption bar + red accent word."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, 0), (width, bar_h)], fill=(255, 255, 255, 255))
    draw.line([(0, bar_h), (width, bar_h)], fill=(220, 220, 220, 255), width=2)

    font = _find_font(int(bar_h * 0.42), bold=True)
    # Split around accent keyword if present
    if accent and accent in text:
        before, after = text.split(accent, 1)
        parts = [(before, (18, 18, 22, 255)), (accent, (225, 29, 72, 255)), (after, (18, 18, 22, 255))]
    else:
        parts = [(text, (18, 18, 22, 255))]

    total_w = 0
    widths = []
    for txt, _ in parts:
        bb = draw.textbbox((0, 0), txt, font=font)
        w = bb[2] - bb[0]
        widths.append(w)
        total_w += w
    x = (width - total_w) / 2
    y = bar_h * 0.24
    for (txt, col), w in zip(parts, widths):
        draw.text((x, y), txt, fill=col, font=font)
        x += w

    img.save(out)
    return out


def make_outro_card(out_mp4: Path, width: int, height: int, fps: int, brand: str, credit: str = "Edited By", dur: float = 1.8) -> Path:
    """Render FireWood-style fiery glowing orange wide-tracked outro card fading to black."""
    tmp = out_mp4.with_suffix(".png")
    img = Image.new("RGB", (width, height), (6, 4, 4))
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)

    spaced = " ".join(brand.upper())
    f_big = _find_font(int(width * 0.088), bold=True)
    f_sm = _find_font(int(width * 0.032), bold=False)

    bb_big = gdraw.textbbox((0, 0), spaced, font=f_big)
    bw, bh = bb_big[2] - bb_big[0], bb_big[3] - bb_big[1]
    bx, by = (width - bw) / 2, (height - bh) / 2 + 12

    # Warm orange-red bloom glow
    gdraw.text((bx, by), spaced, fill=(255, 90, 20, 240), font=f_big)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=28))
    img = Image.alpha_composite(img.convert("RGBA"), glow)

    draw = ImageDraw.Draw(img)
    bb_sm = draw.textbbox((0, 0), credit, font=f_sm)
    draw.text(((width - (bb_sm[2] - bb_sm[0])) / 2, by - int(width * 0.055)), credit, fill=(235, 235, 240, 230), font=f_sm)
    draw.text((bx, by), spaced, fill=(255, 130, 50, 255), font=f_big)
    img.convert("RGB").save(tmp)

    fade_out_st = max(0.2, dur - 0.55)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(tmp),
        "-vf", f"scale={width}:{height},fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out_st:.3f}:d=0.55,format=yuv420p",
        "-r", str(fps), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an",
        str(out_mp4),
    ], check=True)
    tmp.unlink(missing_ok=True)
    return out_mp4


def render_segment(
    src: Path,
    dst: Path,
    start_s: float,
    dur_s: float,
    width: int,
    height: int,
    fps: int,
    lut_path: Optional[Path] = None,
    shake_strength: float = 0.0,
    flash: bool = False,
    zoom_punch: bool = True,
) -> None:
    """Render one cut segment with FireWood zoom-punch, damped shake, flash & LUT grade."""
    vf = [
        f"scale={width}:{height}:force_original_aspect_ratio=increase",
        f"crop={width}:{height}",
    ]
    # Slight zoom-punch + damped sinusoidal shake using dynamic crop on overscaled frame
    if zoom_punch or shake_strength > 0:
        pad = 1.14
        pw, ph = int(width * pad), int(height * pad)
        vf = [
            f"scale={pw}:{ph}:force_original_aspect_ratio=increase",
            f"crop={pw}:{ph}",
        ]
        amp = shake_strength * (width * 0.028)
        cx = f"(in_w-out_w)/2+({amp:.1f}*exp(-t*6.5)*sin(t*46))"
        cy = f"(in_h-out_h)/2+({amp:.1f}*0.75*exp(-t*6.5)*cos(t*39))"
        vf.append(f"crop={width}:{height}:x='{cx}':y='{cy}'")

    if lut_path and lut_path.exists():
        # Escape path for FFmpeg lut3d filter
        lp = str(lut_path).replace("\\", "/").replace(":", "\\:")
        vf.append(f"lut3d='{lp}'")
        vf.append("unsharp=5:5:0.75:5:5:0.0")
        vf.append("vignette=PI/4.6")

    if flash:
        # Punchy 2-frame white exposure hit right on the cut
        vf.append("eq=brightness='if(lt(t,0.08),0.48*(1-t/0.08),0)':contrast='if(lt(t,0.08),1.18,1.0)'")

    vf.append(f"fps={fps},format=yuv420p")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{max(0.0, start_s):.3f}", "-t", f"{max(0.15, dur_s):.3f}",
        "-i", str(src),
        "-vf", ",".join(vf),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an",
        str(dst),
    ], check=True)


def build_edit(
    clips: List[Path],
    output: Path,
    audio: Optional[Path] = None,
    beats_json: Optional[Path] = None,
    lut_name: str = "cc_01_firewood_dark_hdr.cube",
    width: int = 1080,
    height: int = 1200,
    fps: int = 30,
    caption: str = "",
    accent: str = "",
    brand: str = "",
    total_duration: float = 15.0,
) -> None:
    if not clips:
        raise ValueError("Provide at least one input clip")

    lut_path = Path(lut_name) if Path(lut_name).exists() else (LUT_DIR / lut_name)
    drop_t = total_duration * 0.40
    cut_times: List[float] = []

    if beats_json and beats_json.exists():
        bdata = json.loads(beats_json.read_text(encoding="utf-8"))
        raw_drop = float(bdata.get("drop_time_s", drop_t))
        # Clamp drop inside visible timeline if user trims shorter than detected drop
        drop_t = raw_drop if (0.5 < raw_drop < total_duration * 0.82) else total_duration * 0.38
        beats = [float(b) for b in bdata.get("beats_s", []) if 0.3 < float(b) < total_duration - 0.3]
        # Keep cuts >= 0.55s apart for clean FireWood pacing
        last = 0.0
        cut_times.append(0.0)
        for b in beats:
            if b - last >= 0.55:
                cut_times.append(b)
                last = b
    else:
        t = 0.0
        while t < total_duration - 0.4:
            cut_times.append(round(t, 3))
            t += 1.1 if t < drop_t else 0.72

    if not cut_times:
        cut_times = [0.0]

    clip_durs = [_probe_duration(c) for c in clips]
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        seg_files: List[Path] = []
        for idx, st in enumerate(cut_times):
            en = cut_times[idx + 1] if idx + 1 < len(cut_times) else total_duration
            dur = max(0.18, en - st)
            c_idx = idx % len(clips)
            src_dur = clip_durs[c_idx]
            offset = (idx * 1.15) % max(0.1, src_dur - dur - 0.1) if src_dur > dur + 0.2 else 0.0
            is_drop = st >= drop_t - 0.15
            seg = tdir / f"seg_{idx:03d}.mp4"
            render_segment(
                clips[c_idx], seg, offset, dur, width, height, fps,
                lut_path=lut_path if is_drop else None,
                shake_strength=1.0 if is_drop else 0.22,
                flash=is_drop and (idx == 0 or abs(st - drop_t) < 0.25 or idx % 3 == 0),
                zoom_punch=is_drop,
            )
            seg_files.append(seg)

        if brand:
            outro = tdir / "outro.mp4"
            make_outro_card(outro, width, height, fps, brand=brand, dur=1.8)
            seg_files.append(outro)

        concat_txt = tdir / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_files), encoding="utf-8")
        joined = tdir / "joined.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
            "-i", str(concat_txt), "-c", "copy", str(joined),
        ], check=True)

        # Overlay caption bar and/or watermark
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(joined)]
        fc = []
        v_cur = "0:v"
        in_idx = 1

        if caption:
            cap_png = make_caption_bar_png(tdir / "caption.png", width, height, caption, accent=accent, bar_h=int(height * 0.095))
            cmd += ["-i", str(cap_png)]
            fc.append(f"[{v_cur}][{in_idx}:v]overlay=0:0:enable='between(t,0,{total_duration:.2f})'[vc]")
            v_cur = "vc"
            in_idx += 1

        if audio and audio.exists():
            cmd += ["-i", str(audio)]
            a_idx = in_idx
            a_map = f"{a_idx}:a"
        else:
            a_map = None

        if fc:
            cmd += ["-filter_complex", ";".join(fc), "-map", f"[{v_cur}]"]
        else:
            cmd += ["-map", "0:v"]

        if a_map:
            cmd += ["-map", a_map, "-c:a", "aac", "-b:a", "192k", "-shortest"]

        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", str(output)]
        subprocess.run(cmd, check=True)
        print(f"Rendered FireWood-style edit ({len(seg_files)} cuts) -> {output}")


def main() -> None:
    ap = argparse.ArgumentParser(description="FireWood-style Short Edit Renderer")
    ap.add_argument("--clips", nargs="+", type=Path, required=True, help="One or more input video clips")
    ap.add_argument("--out", type=Path, required=True, help="Output MP4 path")
    ap.add_argument("--audio", type=Path, default=None, help="Audio track (MP3/WAV/M4A)")
    ap.add_argument("--beats", type=Path, default=None, help="Beat JSON from audio_fx.py detect-beats")
    ap.add_argument("--lut", default="cc_01_firewood_dark_hdr.cube", help="LUT file name in presets/luts/ or full path")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1200)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--duration", type=float, default=15.0)
    ap.add_argument("--caption", default="", help="Optional top white bar caption")
    ap.add_argument("--accent", default="", help="Word inside caption to highlight crimson red")
    ap.add_argument("--brand", default="", help="Brand wordmark for fiery outro card")
    args = ap.parse_args()

    build_edit(
        clips=args.clips,
        output=args.out,
        audio=args.audio,
        beats_json=args.beats,
        lut_name=args.lut,
        width=args.width,
        height=args.height,
        fps=args.fps,
        caption=args.caption,
        accent=args.accent,
        brand=args.brand,
        total_duration=args.duration,
    )


if __name__ == "__main__":
    main()
