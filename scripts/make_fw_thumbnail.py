#!/usr/bin/env python3
"""
FireWood x FicTic Thumbnail Compositor v4 — Realistic Lighting & Filmic Polish.
Keeps the exact winning v3 FireWood layout (dual-eye mascot + 2 tilted real CHARGE
polaroids + glowing emerald/cyan swirl orbs + [E]DITING [P]ACK headline) while
adding true cinema-grade lighting, light wrap, glass sheen, depth shadows,
optical highlight bloom, edge chromatic aberration, and unified 35mm film grain.
"""

from __future__ import annotations
import math
import os
import random
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1280, 720
TMP = Path(os.environ["TMPDIR"]) / "fw_thumb_v3"
MASCOT_PATH = Path("/data/user/0/ai.antigem/files/home/.gemini/antigravity-cli/brain/95a4043c-658d-4fd7-97e3-42a6a771af2a/editor_mascot_avatar_1798606867997.jpg")
OUT_HOME = Path("/data/user/0/ai.antigem/files/home/firewood_x_fictic_thumbnail.jpg")
OUT_REPO = Path("output/firewood_x_fictic_thumbnail_1280x720.jpg")


def screen_blend(base: np.ndarray, top: np.ndarray, strength: float = 1.0) -> np.ndarray:
    b = np.clip(base, 0, 1)
    t = np.clip(top * strength, 0, 1)
    return 1.0 - (1.0 - b) * (1.0 - t)


def overlay_blend(base: np.ndarray, top: np.ndarray, strength: float = 1.0) -> np.ndarray:
    b = np.clip(base, 0, 1)
    t = np.clip(top, 0, 1)
    ov = np.where(b < 0.5, 2.0 * b * t, 1.0 - 2.0 * (1.0 - b) * (1.0 - t))
    return b * (1.0 - strength) + ov * strength


def make_backdrop(rng: random.Random) -> Image.Image:
    """Rich dark cinematic backdrop with real CHARGE fire/laser depth, god rays & lens bokeh."""
    f_laser = Image.open(TMP / "card2_laser.png").convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    f_fire = Image.open(TMP / "card2_fire.png").convert("RGB").resize((W, H), Image.Resampling.LANCZOS)

    # Mix both real cinema frames, heavily defocused for shallow depth of field
    bl = np.array(f_laser.filter(ImageFilter.GaussianBlur(radius=16)), dtype=np.float32) / 255.0
    bf = np.array(f_fire.filter(ImageFilter.GaussianBlur(radius=22)), dtype=np.float32) / 255.0

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xn, yn = xx / W, yy / H

    # Deep cinema base (NOT pastel wash!) — rich shadows make glows EXPLODE!
    base = np.clip(bl * 0.42 + bf * 0.34, 0, 1)
    # Filmic crush on mid-lows for high dynamic range
    base = np.power(base, 1.38) * 0.85

    # Directional volumetric light pools (amber-fire bottom-left/center, emerald-teal top-right)
    amb_mask = np.exp(-(((xn - 0.14) / 0.34) ** 2 + ((yn - 0.72) / 0.44) ** 2))[..., None]
    fire_mid = np.exp(-(((xn - 0.62) / 0.30) ** 2 + ((yn - 0.24) / 0.32) ** 2))[..., None]
    cyn_top = np.exp(-(((xn - 0.34) / 0.34) ** 2 + ((yn - 0.14) / 0.34) ** 2))[..., None]
    emr_rt = np.exp(-(((xn - 0.90) / 0.34) ** 2 + ((yn - 0.28) / 0.42) ** 2))[..., None]
    base = screen_blend(base, amb_mask * np.array([1.0, 0.44, 0.08]), 0.58)
    base = screen_blend(base, fire_mid * np.array([1.0, 0.62, 0.14]), 0.42)
    base = screen_blend(base, cyn_top * np.array([0.08, 0.66, 1.0]), 0.48)
    base = screen_blend(base, emr_rt * np.array([0.06, 0.82, 0.52]), 0.46)

    # Volumetric diagonal god-rays sweeping from top-center-right
    rays = Image.new("RGB", (W, H), (0, 0, 0))
    rd = ImageDraw.Draw(rays)
    for i in range(14):
        ox = rng.randint(520, 1180)
        w_top = rng.randint(26, 72)
        w_bot = w_top + rng.randint(80, 180)
        col = rng.choice([(45, 165, 220), (245, 165, 45), (32, 195, 125)])
        alpha_f = rng.uniform(0.14, 0.32)
        c = tuple(int(v * alpha_f) for v in col)
        rd.polygon([(ox, -40), (ox + w_top, -40), (ox - 260 + w_bot, H + 40), (ox - 260, H + 40)], fill=c)
    rays = rays.filter(ImageFilter.GaussianBlur(radius=28))
    base = screen_blend(base, np.array(rays, dtype=np.float32) / 255.0, 0.72)

    # Subtle realistic shattered-glass / fine light scratches in upper corners
    cracks = Image.new("RGB", (W, H), (0, 0, 0))
    cd = ImageDraw.Draw(cracks)
    for origin in [(20, 20), (1260, 120)]:
        for _ in range(9):
            ang = rng.uniform(0, 2 * math.pi)
            ln = rng.randint(120, 340)
            p1 = (origin[0] + math.cos(ang) * ln, origin[1] + math.sin(ang) * ln)
            cd.line([origin, p1], fill=(180, 210, 235), width=rng.randint(1, 2))
            if rng.random() > 0.45:
                ang2 = ang + rng.uniform(-0.6, 0.6)
                p2 = (p1[0] + math.cos(ang2) * ln * 0.45, p1[1] + math.sin(ang2) * ln * 0.45)
                cd.line([p1, p2], fill=(160, 200, 225), width=1)
    cracks = cracks.filter(ImageFilter.GaussianBlur(radius=1.0))
    base = screen_blend(base, np.array(cracks, dtype=np.float32) / 255.0, 0.22)

    # Realistic multi-depth circular bokeh lights & warm embers
    bokeh = Image.new("RGB", (W, H), (0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    for _ in range(28):
        bx = rng.randint(0, W)
        by = rng.randint(0, H)
        br = rng.randint(10, 42)
        c = rng.choice([(255, 165, 45), (45, 195, 255), (40, 215, 130), (255, 225, 165)])
        f = rng.uniform(0.12, 0.30)
        bd.ellipse([(bx - br, by - br), (bx + br, by + br)], fill=tuple(int(v * f) for v in c))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(radius=9))
    base = screen_blend(base, np.array(bokeh, dtype=np.float32) / 255.0, 0.90)

    return Image.fromarray(np.clip(base * 255, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def make_glass_vortex_orb(size: int, c_deep: tuple, c_mid: tuple, c_hi: tuple) -> Image.Image:
    """Photorealistic 3D glossy glass swirl orb with inner neon vortex & specular crescent."""
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    cx, cy = s / 2, s / 2
    r = s * 0.35

    # Outer colored ambient bloom
    outer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(outer).ellipse([(cx - r * 1.15, cy - r * 1.15), (cx + r * 1.15, cy + r * 1.15)], fill=(*c_mid, 190))
    outer = outer.filter(ImageFilter.GaussianBlur(radius=22))
    im = Image.alpha_composite(im, outer)

    # Shaded 3D glass sphere body
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    dx, dy = (xx - cx) / r, (yy - cy) / r
    dist = np.sqrt(dx * dx + dy * dy)
    sphere_mask = np.clip((1.0 - dist) * 18.0, 0, 1)
    # 3D Lambertian directional highlight from top-left (-0.45, -0.55)
    nz = np.sqrt(np.clip(1.0 - dist * dist, 0, 1))
    light = np.clip(-0.45 * dx - 0.55 * dy + 0.70 * nz, 0, 1) ** 1.35
    sph = np.zeros((s, s, 4), dtype=np.float32)
    for ch in range(3):
        sph[..., ch] = c_deep[ch] * (0.55 + 0.45 * nz) + (c_mid[ch] - c_deep[ch] * 0.5) * light
    # Crisp fresnel rim highlight around outer edge
    fresnel = np.clip((dist - 0.78) / 0.22, 0, 1) * sphere_mask
    sph[..., :3] += fresnel[..., None] * np.array(c_hi, dtype=np.float32) * 0.75
    sph[..., 3] = sphere_mask * 245.0
    im = Image.alpha_composite(im, Image.fromarray(np.clip(sph, 0, 255).astype(np.uint8), "RGBA"))

    # Glowing 3-arm inner vortex swirl
    swirl = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sd = ImageDraw.Draw(swirl)
    for k in range(3):
        a0 = k * (2 * math.pi / 3)
        pts = []
        for st in range(32):
            t = st / 31.0
            ang = a0 + t * 2.25
            rr = r * (0.08 + 0.72 * (t ** 0.88))
            pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
        for i in range(len(pts) - 1):
            w_px = int(5 + 21 * math.sin(math.pi * i / 30.0))
            sd.line([pts[i], pts[i + 1]], fill=(*c_hi, 255), width=max(3, w_px))
    swirl_glow = swirl.filter(ImageFilter.GaussianBlur(radius=7))
    im = Image.alpha_composite(im, swirl_glow)
    im = Image.alpha_composite(im, swirl)

    # Crisp glass specular highlight arc on upper-left
    spec = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    spd = ImageDraw.Draw(spec)
    spd.arc([(cx - r * 0.82, cy - r * 0.82), (cx + r * 0.82, cy + r * 0.82)], start=205, end=275, fill=(255, 255, 255, 195), width=11)
    spd.ellipse([(cx - r * 0.42, cy - r * 0.62), (cx - r * 0.14, cy - r * 0.36)], fill=(255, 255, 255, 180))
    spec = spec.filter(ImageFilter.GaussianBlur(radius=2.5))
    im = Image.alpha_composite(im, spec)

    return im.resize((size, size), Image.Resampling.LANCZOS)


def make_realistic_polaroid(
    img_path: Path, card_w: int, card_h: int, angle: float,
    tag: str, tag_col: tuple, rim_col: tuple, border: int = 10, bias_x: float = 0.5, is_hero: bool = False
) -> Image.Image:
    im = Image.open(img_path).convert("RGB")
    sc = max(card_w / im.width, card_h / im.height) * 1.08
    nw, nh = int(im.width * sc), int(im.height * sc)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = max(0, min(nw - card_w, int((nw - card_w) * bias_x)))
    y0 = max(0, min(nh - card_h, int((nh - card_h) * 0.40)))
    im = im.crop((x0, y0, x0 + card_w, y0 + card_h))

    if is_hero:
        # Subtle punch & rich dark-HDR glow on the hero preview frame
        im = ImageEnhance.Contrast(im).enhance(1.16)
        im = ImageEnhance.Color(im).enhance(1.22)
        im = ImageEnhance.Sharpness(im).enhance(1.42)
        arr = np.array(im, dtype=np.float32) / 255.0
        # Soft internal bloom around glowing red-orange cyborg visor
        hi = np.clip((arr - 0.58) / 0.42, 0, 1)
        hi_blur = np.array(Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=11)), dtype=np.float32) / 255.0
        arr = screen_blend(arr, hi_blur, 0.52)
        im = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8), "RGB")
    else:
        # Slightly cool muted raw look for authentic BEFORE contrast
        im = ImageEnhance.Color(im).enhance(0.68)
        im = ImageEnhance.Contrast(im).enhance(0.95)
        im = ImageEnhance.Brightness(im).enhance(0.90)

    # Diagonal glossy photo-paper specular sheen across the card image
    yy, xx = np.mgrid[0:card_h, 0:card_w].astype(np.float32)
    diag = (xx / card_w) * 0.72 + (yy / card_h) * 0.28
    sheen = np.exp(-((diag - 0.26) / 0.14) ** 2) * (0.14 if is_hero else 0.08)
    iarr = np.array(im, dtype=np.float32) / 255.0
    iarr = screen_blend(iarr, sheen[..., None] * np.ones((1, 1, 3)), 1.0)
    im = Image.fromarray(np.clip(iarr * 255, 0, 255).astype(np.uint8), "RGB")

    # Build layered polaroid: colored ambient glow + deep contact shadow + lit off-white border
    pad = 64
    fw, fh = card_w + border * 2, card_h + border * 2
    canvas = Image.new("RGBA", (fw + pad * 2, fh + pad * 2), (0, 0, 0, 0))

    # Colored rim light spill behind hero card
    c_glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(c_glow).rectangle([(pad - 4, pad - 4), (pad + fw + 4, pad + fh + 4)], fill=(*rim_col, 150 if is_hero else 90))
    c_glow = c_glow.filter(ImageFilter.GaussianBlur(radius=24))
    canvas = Image.alpha_composite(canvas, c_glow)

    # Deep multi-stage contact + ambient occlusion shadow
    sh_wide = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_wide).rectangle([(pad + 14, pad + 22), (pad + fw + 14, pad + fh + 22)], fill=(0, 0, 0, 215))
    sh_wide = sh_wide.filter(ImageFilter.GaussianBlur(radius=22))
    canvas = Image.alpha_composite(canvas, sh_wide)

    sh_tight = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_tight).rectangle([(pad + 4, pad + 6), (pad + fw + 4, pad + fh + 6)], fill=(0, 0, 0, 235))
    sh_tight = sh_tight.filter(ImageFilter.GaussianBlur(radius=5))
    canvas = Image.alpha_composite(canvas, sh_tight)

    # Realistic lightly-lit photo border (top warmer/brighter, bottom cooler/dimmer)
    b_arr = np.zeros((fh, fw, 4), dtype=np.float32)
    by = np.linspace(0, 1, fh)[:, None]
    bx = np.linspace(0, 1, fw)[None, :]
    b_arr[..., 0] = 248 - by * 34 + (1 - bx) * 6
    b_arr[..., 1] = 246 - by * 30
    b_arr[..., 2] = 244 - by * 24 + bx * 8
    b_arr[..., 3] = 255
    border_im = Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8), "RGBA")
    canvas.paste(border_im, (pad, pad))
    canvas.paste(im, (pad + border, pad + border))

    # Subtle dark inner bevel separating photo from white paper border
    ImageDraw.Draw(canvas).rectangle(
        [(pad + border, pad + border), (pad + border + card_w - 1, pad + border + card_h - 1)],
        outline=(0, 0, 0, 120), width=2
    )

    if tag:
        ft = ImageFont.truetype(str(TMP / "PermanentMarker-Regular.ttf"), 30)
        dr = ImageDraw.Draw(canvas)
        bb = dr.textbbox((0, 0), tag, font=ft)
        tx = pad + (fw - (bb[2] - bb[0])) // 2
        ty = pad - 44
        # Glow behind label
        tg = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(tg).text((tx, ty), tag, fill=(*tag_col, 210), font=ft)
        tg = tg.filter(ImageFilter.GaussianBlur(radius=8))
        canvas = Image.alpha_composite(canvas, tg)
        dr = ImageDraw.Draw(canvas)
        for ox, oy in ((-2, -2), (2, -2), (-2, 2), (3, 4)):
            dr.text((tx + ox, ty + oy), tag, fill=(0, 0, 0, 250), font=ft)
        dr.text((tx, ty), tag, fill=tag_col, font=ft)

    return canvas.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)


def prepare_relit_mascot(ms: int) -> tuple[Image.Image, Image.Image]:
    """Flood-fill cutout of the mascot + realistic directional bounce/rim lighting & eye bloom."""
    m_rgb = np.array(Image.open(MASCOT_PATH).convert("RGB"))
    mh, mw = m_rgb.shape[:2]
    lum = m_rgb.max(axis=-1)
    is_bg = np.zeros((mh, mw), dtype=bool)
    q = deque()
    for x in range(mw):
        for y in (0, mh - 1):
            if lum[y, x] < 24 and not is_bg[y, x]:
                is_bg[y, x] = True; q.append((y, x))
    for y in range(mh):
        for x in (0, mw - 1):
            if lum[y, x] < 24 and not is_bg[y, x]:
                is_bg[y, x] = True; q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < mh and 0 <= nx < mw and not is_bg[ny, nx] and lum[ny, nx] < 22:
                is_bg[ny, nx] = True; q.append((ny, nx))

    alpha_arr = (~is_bg).astype(np.float32) * 255.0
    alpha_im = Image.fromarray(alpha_arr.astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(radius=1.1))
    m_rgba = Image.fromarray(m_rgb, "RGB").convert("RGBA")
    m_rgba.putalpha(alpha_im)
    m_rgba = m_rgba.resize((ms, ms), Image.Resampling.LANCZOS)

    # Relight mascot to sit INSIDE the scene (strong contrast + warm amber bounce bottom-left, cyan rim right!)
    arr = np.array(m_rgba, dtype=np.float32) / 255.0
    rgb = arr[..., :3]
    a = arr[..., 3]
    yy, xx = np.mgrid[0:ms, 0:ms].astype(np.float32)
    xn, yn = xx / ms, yy / ms

    # Punch micro-contrast slightly (removes flat cartoon look!)
    rgb = np.clip((rgb - 0.5) * 1.12 + 0.49, 0, 1)
    # Warm golden bounce light wrapping lower torso & hoodie from the glowing [E] box
    warm_bounce = np.exp(-(((xn - 0.45) / 0.48) ** 2 + ((yn - 0.88) / 0.34) ** 2))[..., None]
    rgb = screen_blend(rgb, warm_bounce * np.array([1.0, 0.52, 0.10]), 0.36)
    # Subtle cool cyan edge wrap on upper-right hair/rim
    cool_rim = np.exp(-(((xn - 0.72) / 0.34) ** 2 + ((yn - 0.30) / 0.38) ** 2))[..., None]
    edge_band = np.clip(np.array(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES), dtype=np.float32) / 255.0, 0, 1)
    edge_soft = np.array(Image.fromarray((edge_band * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=6)), dtype=np.float32) / 255.0
    rgb = screen_blend(rgb, edge_soft[..., None] * cool_rim * np.array([0.22, 0.86, 1.0]), 0.72)
    rgb = screen_blend(rgb, edge_soft[..., None] * warm_bounce * np.array([1.0, 0.60, 0.12]), 0.65)

    # Real optical bloom on the glowing cyan & fiery orange eyes!
    hi_mask = np.clip((rgb.max(axis=-1, keepdims=True) - 0.72) / 0.28, 0, 1) * (a[..., None] > 0.5)
    eye_bloom = np.array(
        Image.fromarray(np.clip(rgb * hi_mask * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=14)),
        dtype=np.float32
    ) / 255.0
    rgb = screen_blend(rgb, eye_bloom, 0.55)

    relit = np.dstack([np.clip(rgb * 255, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8)
    mascot_out = Image.fromarray(relit, "RGBA")

    # Ambient drop shadow + dual-tone aura behind mascot
    aura_m = mascot_out.split()[-1].filter(ImageFilter.GaussianBlur(radius=22))
    aura_arr = np.zeros((ms, ms, 4), dtype=np.float32)
    am = np.array(aura_m, dtype=np.float32) / 255.0
    aura_arr[..., 0] = (1 - xn) * 255 + xn * 45
    aura_arr[..., 1] = (1 - xn) * 145 + xn * 215
    aura_arr[..., 2] = (1 - xn) * 35 + xn * 255
    aura_arr[..., 3] = np.clip(am * 0.72 * 255, 0, 255)
    return mascot_out, Image.fromarray(aura_arr.astype(np.uint8), "RGBA")


def build_textured_stamp_letter(ch: str, c_top: tuple, c_bot: tuple, txt_col: tuple, rot_deg: float, f_box, rng_np: np.random.Generator) -> tuple[Image.Image, Image.Image]:
    """Tactile gradient + brushed grit stamp tile with bevel rim, deep shadow & color glow."""
    bs = 156
    pad = 14
    w_in, h_in = bs - pad * 2, bs - pad * 2
    yy, xx = np.mgrid[0:h_in, 0:w_in].astype(np.float32)
    t = yy / h_in
    # Rich vertical metallic gradient + subtle grunge noise
    grit = rng_np.normal(0.0, 0.045, (h_in, w_in, 1)).astype(np.float32)
    box_rgb = np.zeros((h_in, w_in, 3), dtype=np.float32)
    for k in range(3):
        box_rgb[..., k] = (c_top[k] * (1 - t) + c_bot[k] * t) / 255.0
    # Radial hot spotlight near top center
    spot = np.exp(-(((xx / w_in - 0.5) / 0.55) ** 2 + ((yy / h_in - 0.22) / 0.42) ** 2))[..., None]
    box_rgb = np.clip(box_rgb + spot * 0.20 + grit, 0, 1)

    tile_mask = Image.new("L", (w_in, h_in), 0)
    ImageDraw.Draw(tile_mask).rounded_rectangle([(0, 0), (w_in - 1, h_in - 1)], radius=16, fill=255)
    box_im = Image.fromarray((box_rgb * 255).astype(np.uint8), "RGB").convert("RGBA")
    box_im.putalpha(tile_mask)

    tile = Image.new("RGBA", (bs, bs), (0, 0, 0, 0))
    tile.paste(box_im, (pad, pad), box_im)
    td = ImageDraw.Draw(tile)
    # Glossy top highlight lip + outer crisp white rim
    td.rounded_rectangle([(pad, pad), (bs - pad - 1, bs - pad - 1)], radius=16, outline=(255, 255, 255, 240), width=5)
    td.line([(pad + 18, pad + 7), (bs - pad - 18, pad + 7)], fill=(255, 255, 255, 210), width=4)
    td.rounded_rectangle([(pad + 5, pad + 5), (bs - pad - 6, bs - pad - 6)], radius=12, outline=(0, 0, 0, 130), width=3)

    bb = td.textbbox((0, 0), ch, font=f_box)
    cx = (bs - (bb[2] - bb[0])) / 2 - bb[0]
    cy = (bs - (bb[3] - bb[1])) / 2 - bb[1] - 3
    td.text((cx + 5, cy + 7), ch, fill=(0, 0, 0, 235), font=f_box)
    td.text((cx, cy), ch, fill=txt_col, font=f_box)

    rot = tile.rotate(rot_deg, resample=Image.Resampling.BICUBIC, expand=True)
    glow_m = rot.split()[-1].filter(ImageFilter.GaussianBlur(radius=16))
    glow = Image.new("RGBA", rot.size, (*c_top, 0))
    glow.putalpha(Image.fromarray(np.clip(np.array(glow_m, dtype=np.float32) * 0.85, 0, 255).astype(np.uint8), "L"))
    return rot, glow


def main() -> None:
    rng = random.Random(77)
    rng_np = np.random.default_rng(77)

    comp = make_backdrop(rng)

    # 3D Glass vortex orbs peeking cleanly behind top of preview cards
    orb_g = make_glass_vortex_orb(116, (6, 78, 59), (16, 185, 129), (155, 255, 215))
    orb_c = make_glass_vortex_orb(106, (12, 74, 110), (14, 165, 233), (185, 245, 255))
    comp.paste(orb_g, (860, 6), orb_g)
    comp.paste(orb_c, (1122, 34), orb_c)

    # Realistic glossy tilted polaroid cards
    c1 = make_realistic_polaroid(TMP / "card1_raw.png", 332, 362, angle=7.5, tag="NO CC",
                                 tag_col=(245, 248, 255), rim_col=(56, 189, 248), border=8, bias_x=0.45, is_hero=False)
    c2 = make_realistic_polaroid(TMP / "card2_cyborg.png", 358, 396, angle=-5.8, tag="4K HDR",
                                 tag_col=(255, 226, 92), rim_col=(255, 70, 50), border=10, bias_x=0.58, is_hero=True)
    comp.paste(c1, (434, 42), c1)
    comp.paste(c2, (756, 26), c2)

    # Realistic dark-metal stamp badge ("44 XMLS + 9 LUTS")
    stamp = Image.new("RGBA", (254, 76), (0, 0, 0, 0))
    std = ImageDraw.Draw(stamp)
    std.rounded_rectangle([(6, 6), (248, 70)], radius=10, fill=(14, 14, 18, 246), outline=(255, 198, 58, 255), width=4)
    std.line([(20, 12), (234, 12)], fill=(255, 240, 180, 130), width=2)
    fs_t = ImageFont.truetype(str(TMP / "Bangers-Regular.ttf"), 32)
    txt_st = "44 XMLS + 9 LUTS"
    bb_st = std.textbbox((0, 0), txt_st, font=fs_t)
    std.text(((254 - (bb_st[2] - bb_st[0])) / 2, 20), txt_st, fill=(255, 224, 86, 255), font=fs_t)
    st_sh = stamp.split()[-1].filter(ImageFilter.GaussianBlur(radius=10))
    st_glow = Image.new("RGBA", stamp.size, (0, 0, 0, 200))
    st_glow.putalpha(st_sh)
    st_rot_sh = st_glow.rotate(-6, resample=Image.Resampling.BICUBIC, expand=True)
    st_rot = stamp.rotate(-6, resample=Image.Resampling.BICUBIC, expand=True)
    comp.paste(st_rot_sh, (992, 398), st_rot_sh)
    comp.paste(st_rot, (986, 390), st_rot)

    # Relit glowing editor mascot
    mascot_im, mascot_aura = prepare_relit_mascot(690)
    # Dark contact shadow separating mascot from card behind
    m_sh = Image.new("RGBA", mascot_im.size, (0, 0, 0, 200))
    m_sh.putalpha(mascot_im.split()[-1].filter(ImageFilter.GaussianBlur(radius=16)))
    comp.paste(m_sh, (-46, 48), m_sh)
    comp.paste(mascot_aura, (-58, 38), mascot_aura)
    comp.paste(mascot_im, (-58, 38), mascot_im)

    # Rich dark lower third lighting anchor so headline leaps off the frame
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    yn = yy / H
    bot_sh = np.zeros((H, W, 4), dtype=np.uint8)
    bot_sh[..., 3] = (np.clip((yn - 0.62) / 0.38, 0, 1) ** 1.35 * 210).astype(np.uint8)
    comp = Image.alpha_composite(comp, Image.fromarray(bot_sh, "RGBA"))

    # Tactile FireWood headline: [E]DITING [P]ACK + beveled eyebrow ribbon
    f_main = ImageFont.truetype(str(TMP / "PermanentMarker-Regular.ttf"), 118)
    f_box = ImageFont.truetype(str(TMP / "Bangers-Regular.ttf"), 126)
    f_ey = ImageFont.truetype(str(TMP / "Bangers-Regular.ttf"), 40)

    txt_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(txt_layer)
    gd = ImageDraw.Draw(glow_layer)

    def draw_lit_brush(x: int, y: int, word: str, top_tint: tuple, glow_col: tuple) -> int:
        gd.text((x, y), word, fill=(*glow_col, 240), font=f_main)
        for ox, oy in ((-5, -3), (5, -3), (-5, 5), (7, 9), (10, 13)):
            dd.text((x + ox, y + oy), word, fill=(0, 0, 0, 245), font=f_main)
        # Render metallic top-white -> bottom-tinted brush word
        bb = dd.textbbox((0, 0), word, font=f_main)
        wm, hm = bb[2] - bb[0] + 24, bb[3] - bb[1] + 24
        mask = Image.new("L", (wm, hm), 0)
        ImageDraw.Draw(mask).text((12 - bb[0], 12 - bb[1]), word, fill=255, font=f_main)
        grad = np.zeros((hm, wm, 4), dtype=np.float32)
        gt = np.linspace(0, 1, hm)[:, None]
        for ch in range(3):
            grad[..., ch] = 255 * (1 - gt * 0.45) + top_tint[ch] * (gt * 0.45)
        grad[..., 3] = np.array(mask, dtype=np.float32)
        txt_layer.paste(Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8), "RGBA"), (x + bb[0] - 12, y + bb[1] - 12), mask)
        return bb[2] - bb[0]

    base_y = 528
    cx = 86
    t1, g1 = build_textured_stamp_letter("E", (255, 196, 42), (217, 70, 12), (255, 250, 212, 255), 5.0, f_box, rng_np)
    glow_layer.paste(g1, (cx, base_y - 18), g1)
    txt_layer.paste(t1, (cx, base_y - 18), t1)
    cx += t1.width - 22
    cx += draw_lit_brush(cx, base_y - 6, "DITING", (255, 208, 128), (255, 145, 20)) + 44

    t2, g2 = build_textured_stamp_letter("P", (34, 211, 238), (2, 92, 185), (255, 255, 255, 255), -5.0, f_box, rng_np)
    glow_layer.paste(g2, (cx, base_y - 18), g2)
    txt_layer.paste(t2, (cx, base_y - 18), t2)
    cx += t2.width - 20
    draw_lit_brush(cx, base_y - 6, "ACK", (145, 235, 255), (34, 185, 255))

    ey_txt = "FIREWOOD × FICTIC STYLE"
    bbe = dd.textbbox((0, 0), ey_txt, font=f_ey)
    ebw, ebh = bbe[2] - bbe[0] + 46, bbe[3] - bbe[1] + 24
    ey_im = Image.new("RGBA", (ebw + 20, ebh + 20), (0, 0, 0, 0))
    ed = ImageDraw.Draw(ey_im)
    ed.rounded_rectangle([(10, 10), (10 + ebw, 10 + ebh)], radius=9, fill=(14, 16, 22, 248), outline=(255, 245, 220, 235), width=3)
    ed.line([(24, 14), (ebw - 4, 14)], fill=(255, 255, 255, 160), width=2)
    ed.text((10 + 23 - bbe[0], 10 + 12 - bbe[1]), ey_txt, fill=(255, 224, 86, 255), font=f_ey)
    ey_rot = ey_im.rotate(2.2, resample=Image.Resampling.BICUBIC, expand=True)
    txt_layer.paste(ey_rot, (382, 466), ey_rot)

    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=18))
    comp = Image.alpha_composite(comp, glow_layer)
    comp = Image.alpha_composite(comp, txt_layer)

    # -----------------------------------------------------------------------
    # MASTER PHOTOGRAPHIC FINISH PASS (unified grain + highlight bloom + edge CA!)
    # -----------------------------------------------------------------------
    final_arr = np.array(comp.convert("RGB"), dtype=np.float32) / 255.0

    # 1. Optical highlight halation bloom across the ENTIRE scene (glues layers together!)
    hi = np.clip((final_arr - 0.72) / 0.28, 0, 1)
    bloom = np.array(Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=18)), dtype=np.float32) / 255.0
    final_arr = screen_blend(final_arr, bloom, 0.34)

    # 2. Gentle warm/cool cinema S-curve contrast
    final_arr = np.where(final_arr < 0.5, 0.5 * np.power(2 * final_arr, 1.07), 1.0 - 0.5 * np.power(2 * (1 - final_arr), 1.07))

    # 3. Subtle edge-only chromatic aberration (1.5px R/B shift masked to outer rim)
    r_sh = np.roll(final_arr[..., 0], 2, axis=1)
    b_sh = np.roll(final_arr[..., 2], -2, axis=1)
    xn = np.linspace(-1, 1, W)[None, :]
    yn_c = np.linspace(-1, 1, H)[:, None]
    edge_ca = np.clip((np.sqrt(xn * xn + yn_c * yn_c) - 0.55) / 0.65, 0, 1) * 0.55
    final_arr[..., 0] = final_arr[..., 0] * (1 - edge_ca) + r_sh * edge_ca
    final_arr[..., 2] = final_arr[..., 2] * (1 - edge_ca) + b_sh * edge_ca

    # 4. Unified fine 35mm film grain (kills flat digital sticker look instantly!)
    grain = rng_np.normal(0.0, 0.017, (H, W, 1)).astype(np.float32)
    final_arr = np.clip(final_arr + grain, 0, 1)

    # Crisp subtle frame border
    final_im = Image.fromarray((final_arr * 255).astype(np.uint8), "RGB")
    ImageDraw.Draw(final_im).rectangle([(3, 3), (W - 4, H - 4)], outline=(245, 248, 255), width=3)

    final_im.save(OUT_HOME, quality=95, optimize=True)
    final_im.save(OUT_REPO, quality=95, optimize=True)
    print(f"OK v4 cinematic thumbnail -> {OUT_HOME} ({OUT_HOME.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
