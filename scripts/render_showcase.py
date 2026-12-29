#!/usr/bin/env python3
"""
Render a 16:9 YouTube CC / Preset Pack Showcase Video matching FireWood Edits'
exact showcase layout (studied from ywLZ1lT0p0E):
  - Blurred ambient backdrop filling 1920x1080 (or 1280x720)
  - Crisp white-bordered centered preview card
  - 5-second slot per LUT: 2s "NO COLOUR CORRECTION" -> flash -> 3s "WITH COLOUR CORRECTION"
  - Colorful initial-letter header/footer text with dark drop shadow
  - Outro card: "THANKS FOR WATCHING"
"""

from __future__ import annotations
import argparse
import subprocess
import tempfile
from pathlib import Path
from typing import List
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LUT_DIR = ROOT / "presets" / "luts"

ACCENT_COLORS = [
    (255, 68, 68, 255),
    (59, 130, 246, 255),
    (34, 197, 94, 255),
    (250, 204, 21, 255),
    (192, 132, 252, 255),
]


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in [
        str(ROOT / "assets" / "fonts" / "Montserrat-ExtraBold.ttf"),
        "/system/fonts/Roboto-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _draw_firewood_text(draw: ImageDraw.ImageDraw, text: str, cx: int, y: int, font) -> None:
    """Draw bold white text with colored first letter of each word (FireWood showcase signature)."""
    words = text.upper().split(" ")
    full_w = sum(draw.textbbox((0, 0), w + " ", font=font)[2] for w in words) - draw.textbbox((0, 0), " ", font=font)[2]
    x = cx - full_w / 2
    ci = 0
    for wi, word in enumerate(words):
        for li, ch in enumerate(word):
            col = ACCENT_COLORS[ci % len(ACCENT_COLORS)] if li == 0 else (255, 255, 255, 255)
            # drop shadow
            draw.text((x + 3, y + 3), ch, fill=(0, 0, 0, 210), font=font)
            draw.text((x, y), ch, fill=col, font=font)
            cw = draw.textbbox((0, 0), ch, font=font)[2]
            x += cw
        if wi < len(words) - 1:
            x += draw.textbbox((0, 0), " ", font=font)[2]
        ci += 1


def make_label_overlay(out: Path, width: int, height: int, top_text: str, bottom_text: str) -> Path:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    f_top = _font(int(height * 0.052))
    f_bot = _font(int(height * 0.060))
    _draw_firewood_text(draw, top_text, width // 2, int(height * 0.036), f_top)
    _draw_firewood_text(draw, bottom_text, width // 2, int(height * 0.885), f_bot)
    # White border frame around centered square-ish card
    card_s = int(height * 0.68)
    x0 = (width - card_s) // 2
    y0 = (height - card_s) // 2
    draw.rectangle([(x0 - 4, y0 - 4), (x0 + card_s + 4, y0 + card_s + 4)], outline=(255, 255, 255, 255), width=5)
    img.save(out)
    return out


def render_slot(
    clip: Path,
    out: Path,
    width: int,
    height: int,
    fps: int,
    dur_s: float,
    title: str,
    bottom_label: str,
    lut_path: Path | None,
    tdir: Path,
    tag: str,
) -> None:
    card_s = int(height * 0.68)
    ov = make_label_overlay(tdir / f"ov_{tag}.png", width, height, title, bottom_label)
    lut_f = ""
    if lut_path and lut_path.exists():
        lp = str(lut_path).replace("\\", "/").replace(":", "\\:")
        lut_f = f",lut3d='{lp}',unsharp=5:5:0.7:5:5:0.0,vignette=PI/5"

    fc = (
        f"[0:v]split=2[bg][fg];"
        f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},boxblur=24:6,eq=brightness=-0.12[bgb];"
        f"[fg]scale={card_s}:{card_s}:force_original_aspect_ratio=increase,crop={card_s}:{card_s}{lut_f}[fgc];"
        f"[bgb][fgc]overlay=(W-w)/2:(H-h)/2[comp];"
        f"[comp][1:v]overlay=0:0,fps={fps},format=yuv420p[vout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-stream_loop", "-1", "-t", f"{dur_s:.3f}", "-i", str(clip),
        "-i", str(ov),
        "-filter_complex", fc, "-map", "[vout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an",
        str(out),
    ], check=True)


def build_showcase(
    clip: Path,
    output: Path,
    luts: List[Path],
    audio: Path | None = None,
    width: int = 1280,
    height: int = 720,
    fps: int = 30,
) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        parts: List[Path] = []

        # Intro card (2.5s)
        intro = tdir / "intro.mp4"
        render_slot(clip, intro, width, height, fps, 2.5, "COLOR CORRECTION PACK", "PREVIEW", None, tdir, "intro")
        parts.append(intro)

        for i, lut in enumerate(luts, 1):
            pretty = lut.stem.replace("cc_", "").replace("_", " ").upper()
            before = tdir / f"b_{i}.mp4"
            after = tdir / f"a_{i}.mp4"
            render_slot(clip, before, width, height, fps, 2.0, pretty, "NO COLOR CORRECTION", None, tdir, f"b{i}")
            render_slot(clip, after, width, height, fps, 3.0, pretty, "WITH COLOR CORRECTION", lut, tdir, f"a{i}")
            parts.extend([before, after])

        outro = tdir / "outro.mp4"
        render_slot(clip, outro, width, height, fps, 2.5, "THANKS FOR WATCHING", "PRESETS IN DESCRIPTION", luts[0] if luts else None, tdir, "outro")
        parts.append(outro)

        ct = tdir / "concat.txt"
        ct.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts), encoding="utf-8")
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(ct)]
        if audio and audio.exists():
            cmd += ["-i", str(audio), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest"]
        else:
            cmd += ["-c", "copy"]
        cmd.append(str(output))
        subprocess.run(cmd, check=True)
        print(f"Rendered 16:9 FireWood-style CC Showcase ({len(luts)} LUTs) -> {output}")


def main() -> None:
    ap = argparse.ArgumentParser(description="FireWood-style 16:9 CC Pack Showcase Renderer")
    ap.add_argument("--clip", type=Path, required=True, help="Sample clip to demonstrate all LUTs")
    ap.add_argument("--out", type=Path, required=True, help="Output MP4 path")
    ap.add_argument("--audio", type=Path, default=None)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--luts", nargs="*", type=Path, default=None, help="Optional subset of .cube LUTs")
    args = ap.parse_args()

    luts = args.luts if args.luts else sorted(LUT_DIR.glob("*.cube"))
    if not luts:
        raise SystemExit("No .cube LUTs found! Run scripts/generate_luts.py first.")
    build_showcase(args.clip, args.out, luts, audio=args.audio, width=args.width, height=args.height, fps=args.fps)


if __name__ == "__main__":
    main()
