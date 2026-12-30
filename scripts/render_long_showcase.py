#!/usr/bin/env python3
"""
Render a complete 16:9 YouTube LONG-FORM Preset Pack Showcase Video (~72s)
combining EVERY visual signature from FireWood Edits AND FicTic Editz:

  00:00  Intro Hook (FireWood blurred backdrop + colorful-initial-letter hook)
  00:06  Usage Rules Card (exact FireWood 3-rule usage card + FicTic note)
  00:11  Section 01: Shakes & Motion (NO SHAKE vs WITH SHAKE on 1:1 white-framed card)
           - Hard Impact Shake (FireWood)
           - Twitch Shake + 1-Frame White Flash (FicTic)
           - Microwave Rotation Zoom / S_BlurMoCurves (FicTic)
  00:26  Section 02: Black Bars CC Jaws (organic turbulent-displaced torn jaws closing!)
  00:34  Section 03: Velocity & Time Remap (LIVE drawn 150->35->150 + 5-step staircase graphs!)
  00:43  Section 04: Color Corrections (NO CC vs WITH CC across 4 grades!)
           - FireWood Dark HDR
           - FicTic Glossy Cool 4K
           - FicTic Metallic Silver B&W
           - Hybrid Dark Gloss HDR (FW x FT)
  01:01  Section 05: Animated Watermarks & Outros (side-by-side AE vs Mobile dark cards!)
  01:09  Outro: THANKS FOR WATCHING + 44 XMLs & 9 LUTs + fiery NIKHIL zoom-slam!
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

RAINBOW = [
    (255, 68, 68, 255),
    (56, 189, 248, 255),
    (74, 222, 128, 255),
    (250, 204, 21, 255),
    (192, 132, 252, 255),
    (251, 146, 60, 255),
]


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for p in [FONTS / name, FONTS / "Poppins-ExtraBoldItalic.ttf", FONTS / "Anton-Regular.ttf", FONTS / "Cinzel-VF.ttf"]:
        if p.exists():
            try:
                f = ImageFont.truetype(str(p), size)
                if "VF" in p.name:
                    for wname in ("Bold", "SemiBold", "Medium"):
                        try:
                            f.set_variation_by_name(wname)
                            break
                        except Exception:
                            pass
                    else:
                        try:
                            f.set_variation_by_axes([700])
                        except Exception:
                            pass
                return f
            except Exception:
                pass
    return ImageFont.load_default()


def draw_rainbow_text(draw: ImageDraw.ImageDraw, text: str, cx: int, y: int, font, shadow: bool = True) -> None:
    words = text.upper().split(" ")
    sp_w = draw.textbbox((0, 0), " ", font=font)[2]
    total_w = sum(draw.textbbox((0, 0), w, font=font)[2] for w in words) + sp_w * (len(words) - 1)
    x = cx - total_w / 2
    for wi, word in enumerate(words):
        for li, ch in enumerate(word):
            col = RAINBOW[wi % len(RAINBOW)] if li == 0 else (255, 255, 255, 255)
            if shadow:
                draw.text((x + 3, y + 3), ch, fill=(0, 0, 0, 220), font=font)
            draw.text((x, y), ch, fill=col, font=font)
            x += draw.textbbox((0, 0), ch, font=font)[2]
        x += sp_w


def make_overlay_png(out: Path, w: int, h: int, top: str, bottom: str, card_s: int, badge: str = "", draw_border: bool = True) -> Path:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_top = load_font("Poppins-ExtraBoldItalic.ttf", int(h * 0.056))
    f_bot = load_font("Poppins-ExtraBoldItalic.ttf", int(h * 0.058))
    if top:
        draw_rainbow_text(d, top, w // 2, int(h * 0.038), f_top)
    if bottom:
        draw_rainbow_text(d, bottom, w // 2, int(h * 0.880), f_bot)
    if draw_border:
        x0 = (w - card_s) // 2
        y0 = (h - card_s) // 2
        d.rectangle([(x0 - 5, y0 - 5), (x0 + card_s + 5, y0 + card_s + 5)], outline=(255, 255, 255, 255), width=5)
        if badge:
            fb = load_font("Anton-Regular.ttf", int(h * 0.038))
            bb = d.textbbox((0, 0), badge, font=fb)
            bw, bh = bb[2] - bb[0] + 28, bb[3] - bb[1] + 14
            bcol = (225, 29, 72, 235) if "WITH" in badge or "AFTER" in badge else (24, 24, 30, 220)
            d.rounded_rectangle([(x0 + 14, y0 + 14), (x0 + 14 + bw, y0 + 14 + bh)], radius=8, fill=bcol)
            d.text((x0 + 28, y0 + 18), badge, fill=(255, 255, 255, 255), font=fb)
    img.save(out)
    return out


def make_text_card_mp4(out: Path, src: Path, src_ss: float, w: int, h: int, fps: int, dur: float, lines: List[Tuple[str, str, int]], tdir: Path, tag: str) -> Path:
    ov = tdir / f"card_{tag}.png"
    img = Image.new("RGBA", (w, h), (0, 0, 0, 110))
    d = ImageDraw.Draw(img)
    y = int(h * 0.22)
    for kind, txt, sz in lines:
        if kind == "rainbow":
            f = load_font("Poppins-ExtraBoldItalic.ttf", sz)
            draw_rainbow_text(d, txt, w // 2, y, f)
            y += int(sz * 1.48)
        elif kind == "sub":
            f = load_font("Poppins-ExtraBoldItalic.ttf", int(sz * 0.92))
            bb = d.textbbox((0, 0), txt, font=f)
            d.text(((w - (bb[2] - bb[0])) / 2 + 2, y + 2), txt, fill=(0, 0, 0, 235), font=f)
            d.text(((w - (bb[2] - bb[0])) / 2, y), txt, fill=(248, 250, 255, 255), font=f)
            y += int(sz * 1.55)
        elif kind == "big":
            f = load_font("Anton-Regular.ttf", sz)
            bb = d.textbbox((0, 0), txt, font=f)
            d.text(((w - (bb[2] - bb[0])) / 2 + 3, y + 3), txt, fill=(0, 0, 0, 230), font=f)
            d.text(((w - (bb[2] - bb[0])) / 2, y), txt, fill=(255, 195, 70, 255), font=f)
            y += int(sz * 1.32)
        elif kind == "gap":
            y += sz
    img.save(ov)
    fade_out = max(0.2, dur - 0.35)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{src_ss:.2f}", "-t", f"{dur:.2f}", "-i", str(src),
        "-i", str(ov),
        "-filter_complex", (
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"boxblur=18:5,eq=brightness=-0.18:saturation=0.85[bg];"
            f"[bg][1:v]overlay=0:0,fade=t=in:st=0:d=0.25,fade=t=out:st={fade_out:.2f}:d=0.35,"
            f"fps={fps},format=yuv420p[vout]"
        ),
        "-map", "[vout]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(out)
    ], check=True)
    return out


def render_preview_slot(
    out: Path, src: Path, src_ss: float, w: int, h: int, fps: int, dur: float,
    top: str, bottom: str, tdir: Path, tag: str, badge: str = "",
    lut: Path | None = None, fx_mode: str = "none",
) -> Path:
    card_s = int(h * 0.68)
    ov = make_overlay_png(tdir / f"ov_{tag}.png", w, h, top, bottom, card_s, badge=badge, draw_border=True)

    pad = 1.24 if fx_mode in ("hard", "twitch", "microwave") else 1.04
    ps = int(card_s * pad) // 2 * 2
    fg_chain = [f"scale={ps}:{ps}:force_original_aspect_ratio=increase", f"crop={ps}:{ps}"]

    if fx_mode == "hard":
        fg_chain.append(f"scale=w='trunc({ps}*(1.0+0.18*exp(-t*9.5))/2)*2':h='trunc({ps}*(1.0+0.18*exp(-t*9.5))/2)*2':eval=frame")
        fg_chain.append(f"crop={card_s}:{card_s}:x='(in_w-out_w)/2+({int(card_s*0.045)}*exp(-t*6.5)*sin(t*56))':y='(in_h-out_h)/2+({int(card_s*0.032)}*exp(-t*6.5)*cos(t*46))'")
        fg_chain.append("eq=gamma='1.0+1.15*exp(-t*18)':contrast=1.12")
    elif fx_mode == "twitch":
        fg_chain.append(f"crop={card_s}:{card_s}:x='(in_w-out_w)/2+({int(card_s*0.06)}*exp(-t*4.5)*sin(t*98))':y='(in_h-out_h)/2+({int(card_s*0.045)}*exp(-t*4.5)*cos(t*88))'")
        fg_chain.append("rgbashift=rh=11:bh=-11:rv=4:bv=-4:edge=smear")
        fg_chain.append("eq=gamma='if(lt(t,0.06),3.2,1.0+0.8*exp(-t*12))':contrast=1.18")
    elif fx_mode == "microwave":
        fg_chain.append(f"rotate='0.28*sin(t*2.8)*exp(-t*1.2)':fillcolor=black")
        fg_chain.append(f"scale=w='trunc({ps}*(1.0+0.26*exp(-t*3.8))/2)*2':h='trunc({ps}*(1.0+0.26*exp(-t*3.8))/2)*2':eval=frame")
        fg_chain.append(f"crop={card_s}:{card_s}:x='(in_w-out_w)/2':y='(in_h-out_h)/2'")
        fg_chain.append("rgbashift=rh=6:bh=-6:edge=smear")
    elif fx_mode == "jaws":
        fg_chain.append(f"crop={card_s}:{card_s}")
        # Torn organic black bar jaws slamming shut from top & bottom!
        bar_h = int(card_s * 0.22)
        fg_chain.append(f"drawbox=x=0:y=0:w={card_s}:h='{int(bar_h)}*min(1,t/0.45)':color=black:t=fill")
        fg_chain.append(f"drawbox=x=0:y='{card_s}-{int(bar_h)}*min(1,t/0.45)':w={card_s}:h='{int(bar_h)}*min(1,t/0.45)':color=black:t=fill")
        fg_chain.append("rgbashift=rh=4:bh=-4:edge=smear")
    else:
        fg_chain.append(f"crop={card_s}:{card_s}")

    if lut and lut.exists():
        lp = str(lut).replace("\\", "/").replace(":", "\\:")
        fg_chain.append("eq=gamma=1.24:contrast=1.08:saturation=1.18")
        fg_chain.append(f"lut3d='{lp}'")
        fg_chain.append("unsharp=5:5:1.10:5:5:0.0")
        fg_chain.append("vignette=PI/4.6")

    fc = (
        f"[0:v]split=2[bg][fg];"
        f"[bg]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:5,eq=brightness=-0.16[bgb];"
        f"[fg]{','.join(fg_chain)}[fgc];"
        f"[bgb][fgc]overlay=(W-w)/2:(H-h)/2[comp];"
        f"[comp][1:v]overlay=0:0,fps={fps},format=yuv420p[vout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{src_ss:.2f}", "-t", f"{dur:.2f}", "-i", str(src),
        "-i", str(ov),
        "-filter_complex", fc, "-map", "[vout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(out)
    ], check=True)
    return out


def render_torn_jaws_demo(out: Path, src: Path, src_ss: float, w: int, h: int, fps: int, dur: float, tdir: Path) -> Path:
    """Animate real wavy organic CC Jaws + Turbulent Displace torn edges over Charge footage!"""
    card_s = int(h * 0.68)
    ov_base = make_overlay_png(tdir / "ov_jaws_base.png", w, h, "04 BLACK BARS CC JAWS", "TURBULENT DISPLACE + U-CURVE", card_s, badge="FICTIC EXACT", draw_border=True)
    # Precompute torn wavy top & bottom jaw mask PNG (organic torn film edge!)
    jaw_png = tdir / "jaws_torn.png"
    jimg = Image.new("RGBA", (card_s, card_s), (0, 0, 0, 0))
    jd = ImageDraw.Draw(jimg)
    pts_top = [(0, 0)]
    pts_bot = [(0, card_s)]
    for x in range(0, card_s + 8, 8):
        # Serrated teeth melted with organic sine waves (exact CC Jaws + Turbulent Displace!)
        tooth = 18 * math.sin(x * 0.085) + 9 * math.cos(x * 0.21) + (14 if (x // 32) % 2 == 0 else -6)
        yt = int(card_s * 0.21 + tooth * 0.55)
        yb = int(card_s * 0.79 - tooth * 0.55)
        pts_top.append((x, yt))
        pts_bot.append((x, yb))
    pts_top.append((card_s, 0))
    pts_bot.append((card_s, card_s))
    jd.polygon(pts_top, fill=(0, 0, 0, 255))
    jd.polygon(pts_bot, fill=(0, 0, 0, 255))
    jimg = jimg.filter(ImageFilter.GaussianBlur(radius=1.1))
    jimg.save(jaw_png)

    lut = LUT_DIR / "cc_07_fictic_glossy_cool_4k.cube"
    lp = str(lut).replace("\\", "/").replace(":", "\\:")
    x0 = (w - card_s) // 2
    y0 = (h - card_s) // 2
    fc = (
        f"[0:v]split=2[bg][fg];"
        f"[bg]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:5,eq=brightness=-0.16[bgb];"
        f"[fg]scale={card_s}:{card_s}:force_original_aspect_ratio=increase,crop={card_s}:{card_s},eq=gamma=1.22,lut3d='{lp}',unsharp=5:5:1.1:5:5:0.0[fgc];"
        f"[fgc][2:v]overlay=0:0:enable='gt(t,0.35)'[fgj];"
        f"[bgb][fgj]overlay={x0}:{y0}[comp];"
        f"[comp][1:v]overlay=0:0,fps={fps},format=yuv420p[vout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{src_ss:.2f}", "-t", f"{dur:.2f}", "-i", str(src),
        "-i", str(ov_base), "-i", str(jaw_png),
        "-filter_complex", fc, "-map", "[vout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(out)
    ], check=True)
    return out


def render_velocity_graph_card(out: Path, src: Path, src_ss: float, w: int, h: int, fps: int, dur: float, tdir: Path) -> Path:
    """Side-by-side live AE Speed Graph curves (150->35->150 + 5-Step Staircase) + video preview!"""
    ov = tdir / "velocity_graph.png"
    img = Image.new("RGBA", (w, h), (10, 12, 18, 215))
    d = ImageDraw.Draw(img)
    draw_rainbow_text(d, "05 VELOCITY & REVERSE TIME REMAP", w // 2, int(h * 0.042), load_font("Poppins-ExtraBoldItalic.ttf", int(h * 0.054)))

    # Left panel: FicTic Twixtor Bell Curve (150 -> 35 -> 150)
    def draw_graph_box(x0, y0, bw, bh, title, subtitle, pts_norm, col):
        d.rounded_rectangle([(x0, y0), (x0 + bw, y0 + bh)], radius=14, fill=(20, 24, 34, 245), outline=(90, 100, 120, 255), width=3)
        # grid lines
        for k in range(1, 4):
            gy = y0 + int(bh * 0.28 + bh * 0.56 * k / 4)
            d.line([(x0 + 28, gy), (x0 + bw - 28, gy)], fill=(50, 58, 72, 200), width=1)
        f1 = load_font("Anton-Regular.ttf", int(h * 0.044))
        f2 = load_font("Montserrat-Italic-VF.ttf", int(h * 0.028))
        d.text((x0 + 26, y0 + 18), title, fill=col, font=f1)
        d.text((x0 + 26, y0 + 56), subtitle, fill=(220, 228, 242, 235), font=f2)
        px_pts = [(x0 + 34 + px * (bw - 68), y0 + bh - 42 - py * (bh * 0.55)) for px, py in pts_norm]
        d.line(px_pts, fill=col, width=7, joint="curve")
        for x, y in px_pts:
            d.ellipse([(x - 8, y - 8), (x + 8, y + 8)], fill=(255, 255, 255, 255), outline=col, width=3)

    bw = int(w * 0.43)
    bh = int(h * 0.58)
    y0 = int(h * 0.18)
    # Smooth 150 -> 35 -> 150 bell curve
    bell = [(i / 40, 0.12 + 0.85 * ((i / 20 - 1.0) ** 2)) for i in range(41)]
    draw_graph_box(int(w * 0.05), y0, bw, bh, "FICTIC TWIXTOR", "150 -> 35 -> 150  (or 200 -> 30 -> 200)", bell, (56, 189, 248, 255))

    # FireWood 5-Step Reverse Staircase
    steps = [(0.0, 0.08), (0.22, 0.24), (0.44, 0.45), (0.68, 0.68), (0.86, 0.88), (1.0, 1.0)]
    draw_graph_box(int(w * 0.52), y0, bw, bh, "FIREWOOD REMAP", "5-Step Reverse Staircase (AM + Node)", steps, (251, 146, 60, 255))

    draw_rainbow_text(d, "INCLUDED IN TPL_06 XML (AMVER 108)", w // 2, int(h * 0.85), load_font("Poppins-ExtraBoldItalic.ttf", int(h * 0.044)))
    img.save(ov)

    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{src_ss:.2f}", "-t", f"{dur:.2f}", "-i", str(src), "-i", str(ov),
        "-filter_complex", (
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:5[bg];"
            f"[bg][1:v]overlay=0:0,fps={fps},format=yuv420p[vout]"
        ),
        "-map", "[vout]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(out)
    ], check=True)
    return out


def render_wm_showcase_card(out: Path, w: int, h: int, fps: int, dur: float, tdir: Path) -> Path:
    """Side-by-side pure black cards matching FireWood c6Ez_M2NOQ8 (FireWood Neon vs FicTic Chrome)."""
    img = Image.new("RGB", (w, h), (6, 6, 8))
    d = ImageDraw.Draw(img)
    draw_rainbow_text(d, "06 WATERMARKS & OUTROS", w // 2, int(h * 0.055), load_font("Poppins-ExtraBoldItalic.ttf", int(h * 0.058)))

    # Left Card: FireWood Neon Bar Loop
    def box(x0, title, col, brand, sub, font_name):
        bw, bh, y0 = int(w * 0.42), int(h * 0.56), int(h * 0.20)
        d.rounded_rectangle([(x0, y0), (x0 + bw, y0 + bh)], radius=16, fill=(10, 11, 14), outline=col, width=4)
        ft = load_font("Poppins-ExtraBoldItalic.ttf", int(h * 0.036))
        bbt = d.textbbox((0, 0), title, font=ft)
        d.text((x0 + (bw - (bbt[2] - bbt[0])) / 2, y0 + 26), title, fill=col, font=ft)
        fb = load_font(font_name, int(h * 0.095))
        bbb = d.textbbox((0, 0), brand, font=fb)
        bx, by = x0 + (bw - (bbb[2] - bbb[0])) / 2, y0 + bh // 2 - 20
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(glow).text((bx, by), brand, fill=(*col, 230), font=fb)
        glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
        img_rgba = img.convert("RGBA")
        res = Image.alpha_composite(img_rgba, glow)
        dr = ImageDraw.Draw(res)
        dr.text((bx, by), brand, fill=(255, 255, 255), font=fb)
        fs = load_font("Montserrat-Italic-VF.ttf", int(h * 0.030))
        bbs = dr.textbbox((0, 0), sub, font=fs)
        dr.text((x0 + (bw - (bbs[2] - bbs[0])) / 2, y0 + bh - 58), sub, fill=(210, 218, 230), font=fs)
        return res.convert("RGB")

    img = box(int(w * 0.06), "FIREWOOD STYLE", (255, 115, 40), "N I K H I L", "Neon Bar Loop + Fiery Zoom-Slam", "Cinzel-VF.ttf")
    d = ImageDraw.Draw(img)
    # Re-apply rainbow header after composite isn't needed; draw right card directly
    bw, bh, y0 = int(w * 0.42), int(h * 0.56), int(h * 0.20)
    xr = int(w * 0.52)
    d.rounded_rectangle([(xr, y0), (xr + bw, y0 + bh)], radius=16, fill=(10, 11, 14), outline=(140, 195, 255), width=4)
    ft = load_font("Poppins-ExtraBoldItalic.ttf", int(h * 0.036))
    t2 = "FICTIC STYLE"
    bbt = d.textbbox((0, 0), t2, font=ft)
    d.text((xr + (bw - (bbt[2] - bbt[0])) / 2, y0 + 26), t2, fill=(140, 195, 255), font=ft)
    fs2 = load_font("Montserrat-Italic-VF.ttf", int(h * 0.030))
    mb = "MADE BY"
    bbm = d.textbbox((0, 0), mb, font=fs2)
    d.text((xr + (bw - (bbm[2] - bbm[0])) / 2, y0 + bh // 2 - 58), mb, fill=(220, 228, 240), font=fs2)
    fb2 = load_font("Anton-Regular.ttf", int(h * 0.105))
    br2 = "YOURNAME"
    bbb2 = d.textbbox((0, 0), br2, font=fb2)
    bx2, by2 = xr + (bw - (bbb2[2] - bbb2[0])) / 2, y0 + bh // 2 - 20
    glow2 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow2).text((bx2, by2), br2, fill=(185, 215, 255, 230), font=fb2)
    glow2 = glow2.filter(ImageFilter.GaussianBlur(radius=14))
    res = Image.alpha_composite(img.convert("RGBA"), glow2)
    dr = ImageDraw.Draw(res)
    dr.text((bx2, by2), br2, fill=(246, 248, 255), font=fb2)
    sub2 = "Chrome Reveal + 3D Starfield Outro"
    bbs2 = dr.textbbox((0, 0), sub2, font=fs2)
    dr.text((xr + (bw - (bbs2[2] - bbs2[0])) / 2, y0 + bh - 58), sub2, fill=(210, 218, 230), font=fs2)
    draw_rainbow_text(dr, "ALL WATERMARKS IN PRESETS/WATERMARKS/", w // 2, int(h * 0.855), load_font("Poppins-ExtraBoldItalic.ttf", int(h * 0.042)))

    png = tdir / "wm_showcase.png"
    res.convert("RGB").save(png)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.2f}", "-i", str(png),
        "-vf", f"fade=t=in:st=0:d=0.3,fade=t=out:st={dur-0.4:.2f}:d=0.4,fps={fps},format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(out)
    ], check=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, required=True)
    ap.add_argument("--audio", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()

    w, h, fps = args.width, args.height, args.fps
    args.out.parent.mkdir(parents=True, exist_ok=True)
    chapters: List[Tuple[float, str]] = []
    cur_t = 0.0

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        segs: List[Path] = []

        def push(path: Path, dur: float, chapter: str | None = None) -> None:
            nonlocal cur_t
            if chapter:
                chapters.append((cur_t, chapter))
            segs.append(path)
            cur_t += dur

        # 0. Intro Hook (5.5s)
        push(make_text_card_mp4(tdir / "s00.mp4", args.src, 80.5, w, h, fps, 5.5, [
            ("sub", "EVERYONE SPAMS RANDOM PRESETS...", 34),
            ("gap", "", 16),
            ("rainbow", "FIREWOOD x FICTIC PACK", 62),
            ("gap", "", 14),
            ("big", "44 ALIGHT MOTION XMLS + 9 LUTS", 40),
            ("sub", "Tested on Real Cinema & HD Clips • Free Download", 28),
        ], tdir, "intro"), 5.5, "Intro Hook")

        # 1. Usage Card (4.5s) — FireWood exact format!
        push(make_text_card_mp4(tdir / "s01.mp4", args.src, 18.5, w, h, fps, 4.5, [
            ("rainbow", "USAGE GUIDE", 56),
            ("gap", "", 16),
            ("sub", "1. Use Shakes Between Cutout Transitions", 32),
            ("sub", "2. Apply Zoom-In & Zoom-Out + Microwave Zooms", 32),
            ("sub", "3. Paste CC Adjustment Layer Above All Clips", 32),
            ("sub", "4. Pair With 150->35->150 Twixtor Velocity", 32),
        ], tdir, "usage"), 4.5, "Usage Rules")

        # 2. Shakes & Motion (3 x 4.5s = 13.5s)
        push(render_preview_slot(tdir / "s02a.mp4", args.src, 80.5, w, h, fps, 2.0,
             "01 HARD IMPACT SHAKE", "FIREWOOD STYLE", tdir, "sh1a", badge="NO SHAKE", fx_mode="none"), 2.0, "01 Hard Impact Shake")
        push(render_preview_slot(tdir / "s02b.mp4", args.src, 80.5, w, h, fps, 2.8,
             "01 HARD IMPACT SHAKE", "FIREWOOD STYLE", tdir, "sh1b", badge="WITH SHAKE", fx_mode="hard"), 2.8)

        push(render_preview_slot(tdir / "s03a.mp4", args.src, 86.0, w, h, fps, 2.0,
             "02 FICTIC TWITCH SHAKE", "16.5HZ + RGB SPLIT", tdir, "sh2a", badge="NO SHAKE", fx_mode="none"), 2.0, "02 FicTic Twitch Shake")
        push(render_preview_slot(tdir / "s03b.mp4", args.src, 86.0, w, h, fps, 2.8,
             "02 FICTIC TWITCH SHAKE", "16.5HZ + RGB SPLIT", tdir, "sh2b", badge="WITH SHAKE", fx_mode="twitch"), 2.8)

        push(render_preview_slot(tdir / "s04a.mp4", args.src, 99.0, w, h, fps, 2.0,
             "03 MICROWAVE ROTATION ZOOM", "S_BLURMOCURVES", tdir, "sh3a", badge="NO FX", fx_mode="none"), 2.0, "03 Microwave Rotation Zoom")
        push(render_preview_slot(tdir / "s04b.mp4", args.src, 99.0, w, h, fps, 2.8,
             "03 MICROWAVE ROTATION ZOOM", "S_BLURMOCURVES", tdir, "sh3b", badge="WITH FX", fx_mode="microwave"), 2.8)

        # 3. Black Bars CC Jaws (5.0s)
        push(render_torn_jaws_demo(tdir / "s05.mp4", args.src, 94.5, w, h, fps, 5.0, tdir), 5.0, "04 Black Bars CC Jaws (Torn)")

        # 4. Velocity & Reverse Time Remap Graph Card (6.0s)
        push(render_velocity_graph_card(tdir / "s06.mp4", args.src, 123.5, w, h, fps, 6.0, tdir), 6.0, "05 Velocity & Reverse Time Remap")

        # 5. Color Corrections — Before vs After (4 x 5.0s = 20.0s)
        ccs = [
            ("cc_01_firewood_dark_hdr.cube", "CC 01 FIREWOOD DARK HDR", 177.5, "CC 01 FireWood Dark HDR"),
            ("cc_07_fictic_glossy_cool_4k.cube", "CC 02 FICTIC GLOSSY COOL 4K", 86.0, "CC 02 FicTic Glossy Cool 4K"),
            ("cc_08_fictic_metallic_silver.cube", "CC 03 FICTIC METALLIC SILVER", 39.0, "CC 03 FicTic Metallic Silver"),
            ("cc_09_hybrid_firewood_x_fictic.cube", "CC 04 HYBRID DARK GLOSS HDR", 182.0, "CC 04 Hybrid Dark Gloss HDR"),
        ]
        for i, (lut_f, label, ts, ch) in enumerate(ccs, 1):
            lut = LUT_DIR / lut_f
            push(render_preview_slot(tdir / f"cc{i}a.mp4", args.src, ts, w, h, fps, 2.0,
                 label, "NO COLOR CORRECTION", tdir, f"cc{i}a", badge="NO CC"), 2.0, ch)
            push(render_preview_slot(tdir / f"cc{i}b.mp4", args.src, ts, w, h, fps, 3.0,
                 label, "WITH COLOR CORRECTION", tdir, f"cc{i}b", badge="WITH CC", lut=lut), 3.0)

        # 6. Animated Watermarks & Outros Comparison (6.0s)
        push(render_wm_showcase_card(tdir / "s07.mp4", w, h, fps, 6.0, tdir), 6.0, "06 Watermarks & Outros")

        # 7. Outro (5.0s)
        push(make_text_card_mp4(tdir / "s08.mp4", args.src, 99.0, w, h, fps, 5.0, [
            ("rainbow", "THANKS FOR WATCHING", 58),
            ("gap", "", 16),
            ("big", "PRESETS & LUTS IN DESCRIPTION", 38),
            ("gap", "", 12),
            ("sub", "44 XML Presets • 9 .CUBE LUTs • Free GitHub & Colab Link", 28),
            ("sub", "LIKE & SUBSCRIBE FOR NEXT PACK!", 30),
        ], tdir, "outro"), 5.0, "Outro & Download Link")

        # Concat all video sections
        ct = tdir / "concat.txt"
        ct.write_text("\n".join(f"file '{p.as_posix()}'" for p in segs), encoding="utf-8")
        joined = tdir / "joined.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
            "-i", str(ct), "-c", "copy", str(joined)
        ], check=True)

        # Mix looping phonk soundtrack + subtle hit SFX on every chapter change!
        inputs = ["-stream_loop", "-1", "-t", f"{cur_t:.2f}", "-i", str(args.audio)]
        fc = [f"[0:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.82,bass=g=2.5:f=90,afade=t=in:st=0:d=0.6,afade=t=out:st={cur_t-1.6:.2f}:d=1.6[m]"]
        labels = ["[m]"]
        idx = 1
        whoosh = SFX_DIR / "sfx_whoosh_fast.wav"
        hit = SFX_DIR / "sfx_impact_hit.wav"
        for ct_s, _ in chapters[1:]:
            sfx_p = hit if ct_s > 9 else whoosh
            if sfx_p.exists():
                inputs.extend(["-i", str(sfx_p)])
                ms = int(ct_s * 1000)
                fc.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.35,adelay={ms}|{ms}[s{idx}]")
                labels.append(f"[s{idx}]")
                idx += 1
        fc.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")
        mix_wav = tdir / "mix.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[aout]", "-ar", "44100", "-ac", "2", str(mix_wav)], check=True)

        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(joined), "-i", str(mix_wav),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
            str(args.out)
        ], check=True)

        print(f"DONE -> {args.out} ({cur_t:.1f}s, {args.out.stat().st_size:,} bytes)")
        print("=== EXACT CHAPTER TIMESTAMPS ===")
        for ts, name in chapters:
            mm, ss = int(ts // 60), int(round(ts % 60))
            if ss == 60:
                mm += 1; ss = 0
            print(f"{mm:02d}:{ss:02d} {name}")


if __name__ == "__main__":
    main()
