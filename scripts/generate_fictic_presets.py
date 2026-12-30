#!/usr/bin/env python3
"""
Generate authentic, schema-validated Alight Motion XML presets modeled on
FicTic Editz (@fictic_editz) AND FicTic x FireWood hybrid edit workflows.

Grounded in measured DNA from real @fictic_editz Shorts (88IAPKTMJAM, zicWOE9dorY)
and official FicTic tutorial patterns:
  - Twitch Shake (high-freq jitter + RGB split + exposure punch + motion blur)
  - Microwave Rotation Zoom (tilted spin-zoom + chromatic radial blur)
  - Black Bars CC Jaws (cinematic letterbox bars slamming shut + crisp CC)
  - Crisp Metallic B&W CC (sat=0.14, std=73.7) & Glossy Cool 4K CC (white>240=6.1%)
  - Comic Book Halftone Pop & 3D Space Particles (verified APK effect IDs)
  - Dialogue Gold Caption, Chrome Letter-Reveal Watermark & 'MADE BY' Metallic Outro
  - Full Hybrid FicTic x FireWood 1080x1200@60fps Edit Template + All-in-One Packs
"""

from __future__ import annotations
from pathlib import Path
from typing import List
from lxml import etree

# Reuse verified XML helpers & easing curves from the FireWood generator
from generate_am_presets import (
    ROOT,
    PRESETS,
    EASE_AE_SNAP_OUT,
    EASE_AE_SNAP_IN,
    EASE_AE_BOUNCE,
    EASE_AE_FLOW,
    EASE_SMOOTH_IO,
    EASE_LINEAR,
    make_scene,
    add_bookmark,
    add_prop,
    add_effect,
    add_rect,
    add_text,
    apply_fx_list,
    fx_tile_mirror,
    fx_motion_blur,
    fx_lift,
    save_scene,
)

# ---------------------------------------------------------------------------
# FICTIC EFFECT STACKS (100% APK-verified IDs & property names)
# ---------------------------------------------------------------------------

def ft_twitch_shake() -> List[tuple]:
    """Signature FicTic Twitch Shake: violent micro-jitter + RGB flash + exposure kick."""
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.shake2", [
            ("mag", "float", None, [
                (0.00, "240.000000", EASE_AE_SNAP_OUT),
                (0.18, "95.000000", EASE_AE_SNAP_OUT),
                (0.45, "28.000000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("freq", "float", "16.500000"),
            ("evolution", "float", None, [
                (0.00, "0.000000", EASE_LINEAR),
                (1.00, "5.200000", None),
            ]),
            ("seed", "float", "1.370000"),
            ("angle", "float", "22.000000"),
            ("slack", "float", "0.180000"),
            ("zshake", "float", "2.600000"),
        ]),
        ("com.alightcreative.effects.rgbsep", [
            ("strength", "float", None, [
                (0.00, "0.260000", EASE_AE_SNAP_OUT),
                (0.24, "0.040000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("angle", "float", "8.000000"),
            ("centerChannel", "int", "1"),
            ("mode", "int", "2"),
        ]),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", None, [
                (0.00, "1.350000", EASE_AE_SNAP_OUT),
                (0.22, "0.000000", None),
            ]),
            ("gamma", "float", "1.000000"),
            ("offset", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.flicker", [
            ("freq", "float", "12.000000"),
            ("mag", "float", None, [
                (0.00, "0.450000", EASE_AE_SNAP_OUT),
                (0.30, "0.000000", None),
            ]),
            ("seed", "float", "0.730000"),
            ("basis", "int", "0"),
        ]),
        fx_motion_blur(2.4),
    ]


def ft_microwave_rotation_zoom() -> List[tuple]:
    """Signature FicTic 'Rotation Microwave Zooms' stack (tilted swirl + radial chromatic blur)."""
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.swing2", [
            ("freq", "float", "1.650000"),
            ("a1", "float", None, [
                (0.00, "-14.000000", EASE_AE_FLOW),
                (0.50, "-3.500000", EASE_AE_FLOW),
                (1.00, "-14.000000", None),
            ]),
            ("a2", "float", None, [
                (0.00, "14.000000", EASE_AE_FLOW),
                (0.50, "3.500000", EASE_AE_FLOW),
                (1.00, "14.000000", None),
            ]),
            ("phase", "float", "0.000000"),
            ("type", "int", "0"),
        ]),
        ("com.alightcreative.effects.chromaticzoomblur", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [
                (0.00, "0.300000", EASE_AE_SNAP_OUT),
                (0.45, "0.020000", EASE_SMOOTH_IO),
                (0.75, "0.020000", EASE_AE_SNAP_IN),
                (1.00, "0.280000", None),
            ]),
            ("adaptive", "bool", "1"),
        ]),
        ("com.alightcreative.effects.swirl4", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [
                (0.00, "0.180000", EASE_AE_SNAP_OUT),
                (0.45, "0.000000", EASE_SMOOTH_IO),
                (0.72, "0.000000", EASE_AE_SNAP_IN),
                (1.00, "-0.180000", None),
            ]),
            ("radius", "float", "0.850000"),
        ]),
        fx_motion_blur(2.8),
    ]


def ft_comic_halftone_pop() -> List[tuple]:
    """FicTic Comic Book pop aesthetic with verified halftone dots + crisp edgeglow."""
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.halftonedots", [
            ("amount", "float", "130.000000"),
            ("strength", "float", None, [
                (0.00, "0.420000", EASE_AE_SNAP_OUT),
                (0.50, "0.140000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("angle", "float", "45.000000"),
            ("phase", "float", "0.500000"),
        ]),
        ("com.alightcreative.effects.edgeglow", [
            ("smoothing", "float", "3.000000"),
            ("threshold", "float", "0.620000"),
            ("invert", "bool", "0"),
            ("strength", "float", "0.140000"),
            ("spread", "float", "1.450000"),
            ("fillColor", "color", "#FFFFFFFF"),
            ("blend", "float", "0.220000"),
        ]),
        ("com.alightcreative.effects.wavewarp2", [
            ("phase", "float", None, [
                (0.00, "0.000000", EASE_LINEAR),
                (1.00, "2.500000", None),
            ]),
            ("a1d", "float", "0.000000"),
            ("m1", "float", "24.000000"),
            ("m2", "float", None, [
                (0.00, "14.000000", EASE_AE_SNAP_OUT),
                (0.45, "0.000000", None),
            ]),
            ("a2d", "float", "90.000000"),
            ("damping", "float", "0.000000"),
            ("dampingSpace", "float", "0.000000"),
            ("dampingOrigin", "float", "0.500000"),
            ("screenSpace", "bool", "0"),
        ]),
        fx_motion_blur(1.8),
    ]


def ft_cc_glossy_cool_4k() -> List[tuple]:
    """Measured from FicTic zicWOE9dorY (lum=81.1, std=75.4, white>240=6.1%, cool neutral)."""
    return [
        fx_lift(),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", "0.060000"),
            ("gamma", "float", "0.900000"),
            ("offset", "float", "-0.025000"),
        ]),
        ("com.alightcreative.effects.brightcont2", [
            ("brightness", "float", "0.010000"),
            ("contrast", "float", "0.260000"),
        ]),
        ("com.alightcreative.effects.satvib", [
            ("saturation", "float", "0.140000"),
            ("vib", "float", "1.300000"),
        ]),
        ("com.alightcreative.effects.colorbalance", [
            ("crLow", "float", "-0.060000"),
            ("mgLow", "float", "0.010000"),
            ("ybLow", "float", "0.080000"),
            ("crMid", "float", "-0.020000"),
            ("mgMid", "float", "0.000000"),
            ("ybMid", "float", "0.040000"),
            ("crHigh", "float", "0.010000"),
            ("mgHigh", "float", "0.010000"),
            ("ybHigh", "float", "0.050000"),
            ("fixLum", "bool", "1"),
        ]),
        ("com.alightcreative.effects.unsharpmask", [
            ("strength", "float", "0.022000"),
            ("amount", "float", "0.820000"),
            ("threshold", "float", "0.140000"),
            ("showMask", "bool", "0"),
        ]),
        ("com.alightcreative.effects.sharpen", [
            ("strength", "float", "0.580000"),
            ("radius", "float", "1.050000"),
        ]),
        ("com.alightcreative.effects.lightglow", [
            ("strength", "float", "0.240000"),
            ("threshold", "float", "0.660000"),
            ("intensity", "float", "0.950000"),
            ("color", "color", "#FFEBF4FF"),
            ("blend", "float", "0.380000"),
            ("halo", "float", "0.120000"),
            ("alpha", "float", "0.480000"),
        ]),
        ("com.alightcreative.effects.vignette", [
            ("scale", "float", "0.960000"),
            ("roundness", "float", "1.500000"),
            ("feather", "float", "0.550000"),
            ("strength", "float", "0.580000"),
            ("tint", "float", "0.140000"),
            ("overlaycolor", "color", "#FF04060A"),
            ("punchout", "bool", "0"),
        ]),
    ]


def ft_cc_metallic_silver() -> List[tuple]:
    """Measured from FicTic 88IAPKTMJAM (sat=0.14, lum=88.8, std=73.7 — crisp chrome vibe)."""
    return [
        fx_lift(),
        ("com.alightcreative.effects.satvib", [
            ("saturation", "float", "-0.780000"),
            ("vib", "float", "0.650000"),
        ]),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", "0.080000"),
            ("gamma", "float", "0.860000"),
            ("offset", "float", "-0.032000"),
        ]),
        ("com.alightcreative.effects.brightcont2", [
            ("brightness", "float", "0.020000"),
            ("contrast", "float", "0.340000"),
        ]),
        ("com.alightcreative.effects.sharpen", [
            ("strength", "float", "0.780000"),
            ("radius", "float", "1.150000"),
        ]),
        ("com.alightcreative.effects.softglow", [
            ("strength", "float", "0.200000"),
            ("brightness", "float", "1.100000"),
            ("contrast", "float", "0.250000"),
            ("highlights", "float", "0.520000"),
            ("color", "color", "#FFE8EEF5"),
            ("blend", "float", "0.320000"),
            ("alpha", "float", "0.500000"),
        ]),
        ("com.alightcreative.effects.vignette", [
            ("scale", "float", "0.940000"),
            ("roundness", "float", "1.400000"),
            ("feather", "float", "0.580000"),
            ("strength", "float", "0.680000"),
            ("tint", "float", "0.180000"),
            ("overlaycolor", "color", "#FF000000"),
            ("punchout", "bool", "0"),
        ]),
    ]


def ft_cc_hybrid_firewood_fictic() -> List[tuple]:
    """Hybrid signature CC: FireWood crushed dark blacks + FicTic razor sharpness & white specular pop."""
    return [
        fx_lift(),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", "-0.060000"),
            ("gamma", "float", "0.860000"),
            ("offset", "float", "-0.040000"),
        ]),
        ("com.alightcreative.effects.brightcont2", [
            ("brightness", "float", "0.000000"),
            ("contrast", "float", "0.320000"),
        ]),
        ("com.alightcreative.effects.satvib", [
            ("saturation", "float", "0.120000"),
            ("vib", "float", "1.340000"),
        ]),
        ("com.alightcreative.effects.highlightshadow", [
            ("highlights", "float", "1.240000"),
            ("shadows", "float", "0.680000"),
        ]),
        ("com.alightcreative.effects.unsharpmask", [
            ("strength", "float", "0.024000"),
            ("amount", "float", "0.880000"),
            ("threshold", "float", "0.120000"),
            ("showMask", "bool", "0"),
        ]),
        ("com.alightcreative.effects.lightglow", [
            ("strength", "float", "0.240000"),
            ("threshold", "float", "0.680000"),
            ("intensity", "float", "0.880000"),
            ("color", "color", "#FFFFF2E6"),
            ("blend", "float", "0.360000"),
            ("halo", "float", "0.120000"),
            ("alpha", "float", "0.460000"),
        ]),
        ("com.alightcreative.effects.vignette", [
            ("scale", "float", "0.920000"),
            ("roundness", "float", "1.380000"),
            ("feather", "float", "0.550000"),
            ("strength", "float", "0.740000"),
            ("tint", "float", "0.180000"),
            ("overlaycolor", "color", "#FF000000"),
            ("punchout", "bool", "0"),
        ]),
    ]


def build_fictic_and_hybrid() -> List[Path]:
    created: List[Path] = []

    # ------------------------------------------------------------------
    # 1. SHAKES (FicTic Twitch + Hybrid)
    # ------------------------------------------------------------------
    sc = make_scene("FT Shake 01 - Twitch Shake (AE)", total_time=1000)
    lay = add_rect(sc, 1, "COPY EFFECTS - FicTic Twitch Shake", 0, 1000, fill_color="#FF242830")
    apply_fx_list(lay, ft_twitch_shake())
    add_text(sc, 2, "Label", "FICTIC TWITCH SHAKE", 0, 1000, (540.0, 1020.0), size=42.0, color="#FF38BDF8")
    p = PRESETS / "shakes" / "shake_08_fictic_twitch.xml"
    save_scene(sc, p); created.append(p)

    sc = make_scene("FTxFW Shake 02 - Hybrid Slam Twitch", total_time=1000)
    lay = add_rect(sc, 1, "COPY EFFECTS - Hybrid Slam Twitch", 0, 1000, fill_color="#FF242830",
                   scale=[(0.0, "1.22,1.22", EASE_AE_SNAP_OUT), (0.38, "1.0,1.0", None)])
    apply_fx_list(lay, ft_twitch_shake() + [
        ("com.alightcreative.effects.pinchbulge2", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [(0.0, "0.480000", EASE_AE_SNAP_OUT), (0.35, "0.000000", None)]),
            ("radius", "float", "0.850000"),
        ]),
    ])
    add_text(sc, 2, "Label", "HYBRID SLAM TWITCH", 0, 1000, (540.0, 1020.0), size=42.0, color="#FFFF6A1A")
    p = PRESETS / "shakes" / "shake_09_hybrid_slam_twitch.xml"
    save_scene(sc, p); created.append(p)

    # ------------------------------------------------------------------
    # 2. TRANSITIONS (Microwave Rotation Zoom + Black Bars Jaws + Comic Pop)
    # ------------------------------------------------------------------
    sc = make_scene("FT Trans 01 - Microwave Rotation Zoom", total_time=1400)
    # Exact FicTic S_BlurMoCurves graph: flat hold snapping violently at the cut!
    EASE_MICROWAVE_IN = "cubicBezier 0.88 0.0 0.96 0.12"
    EASE_MICROWAVE_OUT = "cubicBezier 0.04 0.88 0.12 1.0"
    lay = add_rect(sc, 1, "COPY EFFECTS - Microwave Zoom (S_BlurMoCurves)", 0, 1400, fill_color="#FF1E222A",
                   scale=[(0.0, "1.52,1.52", EASE_MICROWAVE_OUT), (0.42, "1.0,1.0", EASE_SMOOTH_IO),
                          (0.62, "1.0,1.0", EASE_MICROWAVE_IN), (1.0, "1.58,1.58", None)],
                   rotation=[(0.0, "-32.0", EASE_MICROWAVE_OUT), (0.42, "0.0", EASE_SMOOTH_IO),
                             (0.62, "0.0", EASE_MICROWAVE_IN), (1.0, "32.0", None)])
    apply_fx_list(lay, ft_microwave_rotation_zoom())
    add_text(sc, 2, "Label", "MICROWAVE ROTATION ZOOM", 0, 1400, (540.0, 1020.0), size=38.0, color="#FF38BDF8")
    p = PRESETS / "transitions" / "trans_07_fictic_microwave_zoom.xml"
    save_scene(sc, p); created.append(p)

    sc = make_scene("FT Trans 02 - Black Bars CC Jaws (Torn)", total_time=2400)
    add_rect(sc, 1, "REPLACE WITH YOUR CLIP", 0, 2400, fill_color="#FF343B48")
    cc_j = add_rect(sc, 2, "CC - Glossy Cool 4K", 0, 2400, fill_color="#FFFFFFFF")
    apply_fx_list(cc_j, ft_cc_glossy_cool_4k())
    # Real FicTic CC Jaws workflow: black bars + turbulent displace torn organic edges + U-curve!
    torn_edges = [
        ("com.alightcreative.effects.turbulentdisplace3", [
            ("intensity", "float", "0.240000"),
            ("evolution", "float", None, [(0.0, "0.0", EASE_LINEAR), (1.0, "3.8", None)]),
            ("direction", "int", "4"),
            ("scale", "float", "0.680000"),
            ("stretch", "vec2", "2.600000,0.650000"),
            ("seed", "float", "2.150000"),
            ("singleAxis", "bool", "0"),
            ("screenSpace", "bool", "0"),
            ("octaves", "int", "5"),
            ("offs", "float", "0.000000"),
        ]),
    ]
    EASE_JAWS_U = "cubicBezier 0.16 0.92 0.22 1.0"
    top_bar = add_rect(sc, 3, "CC Jaws TOP (Torn Edge)", 0, 2400, width=1160, height=260, fill_color="#FF000000",
                       loc=[(0.0, "540.000000,-160.000000", EASE_JAWS_U),
                            (0.28, "540.000000,82.000000", EASE_SMOOTH_IO),
                            (0.76, "540.000000,82.000000", EASE_AE_SNAP_IN),
                            (1.0, "540.000000,-160.000000", None)])
    apply_fx_list(top_bar, torn_edges)
    bot_bar = add_rect(sc, 4, "CC Jaws BOTTOM (Torn Edge)", 0, 2400, width=1160, height=260, fill_color="#FF000000",
                       loc=[(0.0, "540.000000,1360.000000", EASE_JAWS_U),
                            (0.28, "540.000000,1118.000000", EASE_SMOOTH_IO),
                            (0.76, "540.000000,1118.000000", EASE_AE_SNAP_IN),
                            (1.0, "540.000000,1360.000000", None)])
    apply_fx_list(bot_bar, torn_edges)
    add_text(sc, 5, "Label", "BLACK BARS CC JAWS (TORN)", 0, 2400, (540.0, 600.0), size=42.0,
             opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.25, "0.95", EASE_SMOOTH_IO), (0.75, "0.95", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    p = PRESETS / "transitions" / "trans_08_fictic_black_bars_jaws.xml"
    save_scene(sc, p); created.append(p)

    # NEW from hDrw2ufKsi0: Mask Freeze-Frame + Ghost Pop + Twitch + 1-Frame White Flash!
    sc = make_scene("FT Trans 05 - Mask Freeze-Frame & Twitch", total_time=1500)
    add_rect(sc, 1, "BG CLIP (FULL)", 0, 1500, fill_color="#FF202530")
    ghost = add_rect(sc, 2, "MASKED SUBJECT CUTOUT (POP GHOST)", 0, 1500, width=760, height=960, center=(540.0, 620.0), fill_color="#FF3A4458",
                     scale=[(0.0, "0.92,0.92", EASE_AE_SNAP_OUT), (0.30, "1.18,1.18", EASE_SMOOTH_IO), (1.0, "1.0,1.0", None)],
                     opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.14, "0.95", EASE_SMOOTH_IO), (0.65, "0.78", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(ghost, ft_twitch_shake())
    add_rect(sc, 3, "1-FRAME WHITE FLASH", 0, 120, fill_color="#FFFFFFFF",
             opacity=[(0.0, "1.0", EASE_AE_SNAP_OUT), (1.0, "0.0", None)])
    add_text(sc, 4, "Label", "MASK FREEZE + TWITCH", 0, 1500, (540.0, 1060.0), size=40.0, color="#FF38BDF8")
    p = PRESETS / "transitions" / "trans_11_fictic_mask_freeze_twitch.xml"
    save_scene(sc, p); created.append(p)

    sc = make_scene("FT Trans 03 - Comic Halftone Pop", total_time=1200)
    lay = add_rect(sc, 1, "COPY EFFECTS - Comic Halftone Pop", 0, 1200, fill_color="#FF252A36",
                   scale=[(0.0, "0.88,0.88", EASE_AE_BOUNCE), (0.40, "1.0,1.0", None)])
    apply_fx_list(lay, ft_comic_halftone_pop())
    add_text(sc, 2, "Label", "COMIC HALFTONE POP", 0, 1200, (540.0, 1020.0), size=42.0, color="#FFFACC15")
    p = PRESETS / "transitions" / "trans_09_fictic_comic_halftone.xml"
    save_scene(sc, p); created.append(p)

    sc = make_scene("FT Trans 04 - 3D Space Starfield Wipe", total_time=1800)
    stars = add_rect(sc, 1, "3D SPACE PARTICLES (SCREEN BLEND)", 0, 1800, fill_color="#FF000000", blend="screen")
    apply_fx_list(stars, [
        ("com.alightcreative.effects.starfield3", [
            ("offset", "vec2", None, [
                (0.0, "0.000000,0.000000", EASE_LINEAR),
                (1.0, "0.000000,1.800000", None),
            ]),
            ("zoom", "float", None, [
                (0.0, "0.220000", EASE_AE_SNAP_OUT),
                (1.0, "0.880000", None),
            ]),
            ("brightness", "float", "0.003800"),
            ("darkmatter", "float", "0.280000"),
        ]),
        ("com.alightcreative.effects.wipe2", [
            ("start", "float", "0.000000"),
            ("end", "float", None, [(0.0, "0.0", EASE_AE_SNAP_OUT), (0.45, "1.0", EASE_SMOOTH_IO), (0.75, "1.0", EASE_AE_SNAP_IN), (1.0, "0.0", None)]),
            ("angle", "float", "90.000000"),
            ("feather", "float", "0.180000"),
        ]),
    ])
    add_text(sc, 2, "Label", "3D SPACE PARTICLES", 0, 1800, (540.0, 1020.0), size=42.0)
    p = PRESETS / "transitions" / "trans_10_fictic_3d_particles.xml"
    save_scene(sc, p); created.append(p)

    # ------------------------------------------------------------------
    # 3. CC PRESETS (Glossy Cool 4K + Metallic Silver B&W + Hybrid FWxFT)
    # ------------------------------------------------------------------
    for fname, title, fn in [
        ("cc_07_fictic_glossy_cool_4k.xml", "FT CC 01 - Glossy Cool 4K", ft_cc_glossy_cool_4k),
        ("cc_08_fictic_metallic_silver.xml", "FT CC 02 - Metallic Silver B&W", ft_cc_metallic_silver),
        ("cc_09_hybrid_firewood_x_fictic.xml", "FTxFW CC 03 - Hybrid Dark Gloss HDR", ft_cc_hybrid_firewood_fictic),
    ]:
        sc = make_scene(title, total_time=5000)
        add_rect(sc, 1, "REPLACE THIS WITH YOUR CLIP", 0, 5000, fill_color="#FF3A4455")
        adj = add_rect(sc, 2, f"CC LAYER - {title}", 0, 5000, fill_color="#FFFFFFFF")
        apply_fx_list(adj, fn())
        p = PRESETS / "cc" / fname
        save_scene(sc, p); created.append(p)

    # ------------------------------------------------------------------
    # 4. WATERMARKS & TYPOGRAPHY (FicTic Chrome Reveal + Made By Outro + Gold Dialogue + FireWood Neon Bar)
    # ------------------------------------------------------------------
    # WM 06: FicTic-style Metallic Letter-Reveal Watermark
    sc = make_scene("FT Watermark 01 - Chrome Letter Reveal", total_time=3500)
    wm = add_text(sc, 1, "Chrome Handle", "YOURNAME", 0, 3500, (540.0, 1065.0),
                  size=46.0, color="#FFE8ECF2", font="googlefonts?name=Cinzel&weight=700",
                  opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.18, "0.95", EASE_SMOOTH_IO), (0.85, "0.95", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(wm, [
        ("com.alightcreative.effects.textprogress", [
            ("start", "float", "0.000000"),
            ("end", "float", None, [(0.0, "0.000000", EASE_AE_SNAP_OUT), (0.38, "1.000000", None)]),
            ("cursor", "int", "0"),
            ("blink", "bool", "0"),
        ]),
        ("com.alightcreative.glow", [
            ("radius", "float", "42.000000"),
            ("alpha", "float", "0.780000"),
            ("hardness", "float", "0.350000"),
            ("color", "color", "#FFC8D8F0"),
            ("blendMode", "int", "2"),
        ]),
    ])
    p = PRESETS / "watermarks" / "wm_06_fictic_chrome_reveal.xml"
    save_scene(sc, p); created.append(p)

    # WM 07: FicTic 'MADE BY' Metallic Outro
    sc = make_scene("FT Watermark 02 - MADE BY Metallic Outro", total_time=3000)
    stars = add_rect(sc, 1, "Particle Atmosphere", 0, 3000, fill_color="#FF000000", blend="screen", opacity=0.65)
    apply_fx_list(stars, [("com.alightcreative.effects.starfield3", [
        ("offset", "vec2", "0.0,0.0"),
        ("zoom", "float", None, [(0.0, "0.35", EASE_LINEAR), (1.0, "0.55", None)]),
        ("brightness", "float", "0.002400"),
        ("darkmatter", "float", "0.350000"),
    ])])
    add_text(sc, 2, "Credit", "MADE BY", 0, 3000, (540.0, 520.0), size=34.0, color="#DDE5EDF8",
             font="googlefonts?name=Montserrat&weight=700",
             opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.20, "0.95", EASE_SMOOTH_IO), (0.76, "0.95", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    big = add_text(sc, 3, "Brand Wordmark", "Y O U R N A M E", 0, 3000, (540.0, 610.0), size=92.0, color="#FFF2F6FF",
                   font="googlefonts?name=Anton&weight=400",
                   scale=[(0.0, "1.85,1.85", EASE_AE_SNAP_OUT), (0.24, "1.0,1.0", EASE_LINEAR), (1.0, "1.06,1.06", None)],
                   opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.18, "1.0", EASE_SMOOTH_IO), (0.74, "1.0", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(big, [
        ("com.alightcreative.glow", [
            ("radius", "float", "85.000000"),
            ("alpha", "float", "0.900000"),
            ("hardness", "float", "0.380000"),
            ("color", "color", "#FFC4D4EC"),
            ("blendMode", "int", "2"),
        ]),
        fx_motion_blur(2.0),
    ])
    p = PRESETS / "watermarks" / "wm_07_fictic_made_by_outro.xml"
    save_scene(sc, p); created.append(p)

    # WM 08: FireWood Animated Neon Bar Loop (Blue -> Lime -> Magenta exact XML preset!)
    sc = make_scene("FW Watermark 03 - Animated Neon Bar Loop", total_time=2600)
    bar = add_rect(sc, 1, "Expanding Glow Bar", 0, 2600, width=260, height=5, center=(540.0, 1020.0), fill_color="#FFFFFFFF",
                   scale=[(0.0, "0.0,1.0", EASE_AE_SNAP_OUT), (0.16, "1.0,1.0", EASE_SMOOTH_IO),
                          (0.84, "1.0,1.0", EASE_AE_SNAP_IN), (1.0, "0.0,1.0", None)])
    apply_fx_list(bar, [("com.alightcreative.glow", [
        ("radius", "float", "36.0"), ("alpha", "float", "0.90"), ("hardness", "float", "0.38"),
        ("color", "color", "#FFFFFFFF"), ("blendMode", "int", "2"),
    ])])
    t1 = add_text(sc, 2, "Brand Blue Flash", "NIKHIL", 200, 1320, (540.0, 1068.0), size=38.0, color="#FF68B5FF",
                  font="googlefonts?name=Anton&weight=400",
                  opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.20, "1.0", EASE_SMOOTH_IO), (0.82, "1.0", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(t1, [("com.alightcreative.glow", [
        ("radius", "float", "48.0"), ("alpha", "float", "0.92"), ("hardness", "float", "0.40"),
        ("color", "color", "#FF3898FF"), ("blendMode", "int", "2"),
    ])])
    t2 = add_text(sc, 3, "EDITS Lime-Magenta Flash", "EDITS", 1280, 2380, (540.0, 1068.0), size=38.0, color="#FFD7FA2D",
                  font="googlefonts?name=Anton&weight=400",
                  opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.20, "1.0", EASE_SMOOTH_IO), (0.80, "1.0", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(t2, [
        ("com.alightcreative.glow", [
            ("radius", "float", "48.0"), ("alpha", "float", "0.92"), ("hardness", "float", "0.40"),
            ("color", "color", "#FFE641F0"), ("blendMode", "int", "2"),
        ]),
    ])
    p = PRESETS / "watermarks" / "wm_08_firewood_neon_bar_loop.xml"
    save_scene(sc, p); created.append(p)

    # WM 09: FicTic Gold Dialogue Subtitle + Giant Punch Word Pack
    sc = make_scene("FT Text 01 - Dialogue + Punch Word", total_time=4000)
    dlg = add_text(sc, 1, "Gold Dialogue Subtitle", "“that was the moment”", 0, 2000, (540.0, 960.0),
                   size=38.0, color="#FFFCE26A", font="googlefonts?name=Poppins&weight=700",
                   opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.18, "1.0", EASE_SMOOTH_IO), (0.85, "1.0", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(dlg, [
        ("com.alightcreative.effects.textprogress", [
            ("start", "float", "0.0"), ("end", "float", None, [(0.0, "0.0", EASE_AE_SNAP_OUT), (0.35, "1.0", None)]),
            ("cursor", "int", "0"), ("blink", "bool", "0"),
        ]),
        ("com.alightcreative.glow", [
            ("radius", "float", "28.0"), ("alpha", "float", "0.65"), ("hardness", "float", "0.35"),
            ("color", "color", "#FFFFD54F"), ("blendMode", "int", "2"),
        ]),
    ])
    punch = add_text(sc, 2, "Comic Punch Word", "LEGEND", 2000, 4000, (540.0, 620.0),
                     size=128.0, color="#FFFFFFFF", font="googlefonts?name=Anton&weight=400",
                     scale=[(0.0, "1.65,1.65", EASE_AE_BOUNCE), (0.28, "1.0,1.0", EASE_SMOOTH_IO), (1.0, "1.06,1.06", None)])
    apply_fx_list(punch, [
        ("com.alightcreative.effects.edgeglow", [
            ("smoothing", "float", "2.0"), ("threshold", "float", "0.50"), ("invert", "bool", "0"),
            ("strength", "float", "0.14"), ("spread", "float", "1.4"),
            ("fillColor", "color", "#FF38BDF8"), ("blend", "float", "0.35"),
        ]),
        fx_motion_blur(2.0),
    ])
    p = PRESETS / "watermarks" / "wm_09_fictic_dialogue_and_punch_text.xml"
    save_scene(sc, p); created.append(p)

    # ------------------------------------------------------------------
    # 5. FULL HYBRID TEMPLATE (FicTic x FireWood 1080x1200@60fps!)
    # ------------------------------------------------------------------
    sc = make_scene("FTxFW Template 04 - Hybrid Viral Short (60fps)", width=1080, height=1200, total_time=20000, fps=60)
    bms = [0, 640, 1280, 1920, 2560, 3840, 5120, 6400, 7520, 8120, 8720, 9320, 10020, 10680, 11340, 12000, 12720, 13440, 14160, 14900, 15600, 16300, 17000, 17400]
    for bm in bms:
        add_bookmark(sc, bm)

    lid = 1
    drop_start = 7520
    clip_starts = bms[:-1]  # last bookmark (17400) marks the outro start
    for i, s in enumerate(clip_starts):
        e = bms[i + 1]
        lay = add_rect(sc, lid, f"{'PRE' if s < drop_start else 'DROP'} CLIP {i+1}", s, e, fill_color="#FF222630")
        if s < drop_start:
            apply_fx_list(lay, [fx_tile_mirror(), fx_motion_blur(1.4)])
        elif i % 3 == 0:
            apply_fx_list(lay, ft_twitch_shake())
        elif i % 3 == 1:
            apply_fx_list(lay, ft_microwave_rotation_zoom())
        else:
            apply_fx_list(lay, ft_comic_halftone_pop())
        lid += 1

    # Hybrid CC adjustment layer over Drop section
    cc = add_rect(sc, lid, "CC - Hybrid FireWood x FicTic HDR", drop_start, 17400, fill_color="#FFFFFFFF")
    apply_fx_list(cc, ft_cc_hybrid_firewood_fictic())
    lid += 1

    # Black Bars CC Jaws closing sharply right at the drop!
    add_rect(sc, lid, "Jaw Bar TOP", drop_start, 17400, width=1080, height=130, fill_color="#FF000000",
             loc=[(0.0, "540.0,-80.0", EASE_AE_SNAP_OUT), (0.08, "540.0,65.0", EASE_SMOOTH_IO),
                  (0.92, "540.0,65.0", EASE_AE_SNAP_IN), (1.0, "540.0,-80.0", None)])
    lid += 1
    add_rect(sc, lid, "Jaw Bar BOTTOM", drop_start, 17400, width=1080, height=130, fill_color="#FF000000",
             loc=[(0.0, "540.0,1280.0", EASE_AE_SNAP_OUT), (0.08, "540.0,1135.0", EASE_SMOOTH_IO),
                  (0.92, "540.0,1135.0", EASE_AE_SNAP_IN), (1.0, "540.0,1280.0", None)])
    lid += 1

    # White top caption bar
    add_rect(sc, lid, "Caption Bar BG", 0, 17400, width=1080, height=112, center=(540.0, 56.0), fill_color="#FFFFFFFF")
    lid += 1
    add_text(sc, lid, "Caption Pre-Drop", "“The Untold Comeback”", 0, drop_start, (540.0, 56.0), size=44.0, color="#FF111111", font="googlefonts?name=Poppins&weight=800")
    lid += 1
    add_text(sc, lid, "Caption Drop", "“Pure Aura Unlocked” 💀🔥", drop_start, 17400, (540.0, 56.0), size=44.0, color="#FFE11D48", font="googlefonts?name=Poppins&weight=800")
    lid += 1

    # Metallic Gold dialogue cue before drop
    add_text(sc, lid, "Dialogue Cue", "“nobody saw it coming”", 2560, 5120, (540.0, 960.0), size=36.0, color="#FFFCE26A", font="googlefonts?name=Poppins&weight=700")
    lid += 1

    # Outro: 17.4s -> 20.0s (FicTic 'MADE BY' metallic slam!)
    add_text(sc, lid, "Outro Credit", "MADE BY", 17400, 20000, (540.0, 520.0), size=34.0, color="#DDE5EDF8")
    lid += 1
    outro = add_text(sc, lid, "Outro Brand", "Y O U R N A M E", 17400, 20000, (540.0, 610.0), size=88.0, color="#FFF2F6FF",
                     font="googlefonts?name=Anton&weight=400",
                     scale=[(0.0, "2.2,2.2", EASE_AE_SNAP_OUT), (0.26, "1.0,1.0", EASE_LINEAR), (1.0, "1.06,1.06", None)],
                     opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.18, "1.0", EASE_SMOOTH_IO), (0.76, "1.0", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(outro, [("com.alightcreative.glow", [
        ("radius", "float", "90.0"), ("alpha", "float", "0.90"), ("hardness", "float", "0.40"),
        ("color", "color", "#FFC4D4EC"), ("blendMode", "int", "2"),
    ]), fx_motion_blur(2.0)])
    p = PRESETS / "templates" / "tpl_04_fictic_x_firewood_hybrid.xml"
    save_scene(sc, p); created.append(p)

    # ------------------------------------------------------------------
    # 6. ALL-IN-ONE FICTIC x FIREWOOD MASTER PACK
    # ------------------------------------------------------------------
    sc_m = make_scene("FTxFW MASTER PACK - Shakes + Transitions + CC", total_time=14000)
    slots = [
        (0, 2000, "01  TWITCH SHAKE", ft_twitch_shake(), "#FF38BDF8"),
        (2000, 4000, "02  MICROWAVE ROTATION ZOOM", ft_microwave_rotation_zoom(), "#FF38BDF8"),
        (4000, 6000, "03  COMIC HALFTONE POP", ft_comic_halftone_pop(), "#FFFACC15"),
        (6000, 8000, "04  GLOSSY COOL 4K CC", ft_cc_glossy_cool_4k(), "#FFFFFFFF"),
        (8000, 10000, "05  METALLIC SILVER B&W CC", ft_cc_metallic_silver(), "#FFC8D8F0"),
        (10000, 12000, "06  HYBRID DARK GLOSS HDR CC", ft_cc_hybrid_firewood_fictic(), "#FFFF6A1A"),
        (12000, 14000, "07  3D SPACE PARTICLES", [
            ("com.alightcreative.effects.starfield3", [
                ("offset", "vec2", "0.0,0.0"), ("zoom", "float", "0.45"),
                ("brightness", "float", "0.0032"), ("darkmatter", "float", "0.30"),
            ])
        ], "#FF38BDF8"),
    ]
    for s, _, _, _, _ in slots:
        add_bookmark(sc_m, s)
    for i, (s, e, lbl, fxl, col) in enumerate(slots, 1):
        lay = add_rect(sc_m, i * 10, lbl, s, e, fill_color="#FF242A36" if i <= 3 else "#FFFFFFFF")
        apply_fx_list(lay, fxl)
        add_text(sc_m, i * 10 + 1, f"Tag {i}", lbl, s, e, (540.0, 1060.0), size=36.0, color=col)
    p = PRESETS / "templates" / "tpl_05_fictic_firewood_master_pack.xml"
    save_scene(sc_m, p); created.append(p)

    # NEW from A8tMJ4Lotmg + bJ8hkBO4Sq4: Exact Twixtor 150->35->150 & 200->30->200 + 5-Step Reverse Staircase!
    sc_v = make_scene("FTxFW Template 06 - Velocity Twixtor Pack", width=1080, height=1200, total_time=9000, fps=60, amver=108)
    add_bookmark(sc_v, 0)
    add_bookmark(sc_v, 3000)
    add_bookmark(sc_v, 6000)
    c1 = add_rect(sc_v, 1, "SPEED 1 - FICTIC 150 -> 35 -> 150", 0, 3000, fill_color="#FF242E3B")
    add_prop(c1, "speed", "float", kfs=[
        (0.00, "1.500000", EASE_AE_SNAP_OUT),
        (0.45, "0.350000", EASE_AE_FLOW),
        (1.00, "1.500000", None),
    ])
    apply_fx_list(c1, [fx_tile_mirror(), fx_motion_blur(2.0)])
    add_text(sc_v, 2, "Label 1", "TWIXTOR 150 -> 35 -> 150", 0, 3000, (540.0, 1060.0), size=38.0, color="#FF38BDF8")

    c2 = add_rect(sc_v, 3, "SPEED 2 - FICTIC 200 -> 30 -> 200", 3000, 6000, fill_color="#FF242E3B")
    add_prop(c2, "speed", "float", kfs=[
        (0.00, "2.000000", EASE_AE_SNAP_OUT),
        (0.42, "0.300000", EASE_AE_FLOW),
        (1.00, "2.000000", None),
    ])
    apply_fx_list(c2, [fx_tile_mirror(), fx_motion_blur(2.4)])
    add_text(sc_v, 4, "Label 2", "TWIXTOR 200 -> 30 -> 200", 3000, 6000, (540.0, 1060.0), size=38.0, color="#FF38BDF8")

    c3 = add_rect(sc_v, 5, "SPEED 3 - FIREWOOD 5-STEP REVERSE STAIRCASE", 6000, 9000, fill_color="#FF2B2430")
    add_prop(c3, "speed", "float", kfs=[
        (0.00, "0.280000", EASE_AE_SNAP_IN),
        (0.22, "0.620000", EASE_AE_SNAP_IN),
        (0.44, "1.150000", EASE_AE_SNAP_IN),
        (0.68, "1.850000", EASE_AE_SNAP_IN),
        (0.86, "2.650000", EASE_AE_SNAP_IN),
        (1.00, "3.200000", None),
    ])
    apply_fx_list(c3, [fx_tile_mirror(), fx_motion_blur(2.2)])
    add_text(sc_v, 6, "Label 3", "5-STEP REVERSE STAIRCASE", 6000, 9000, (540.0, 1060.0), size=38.0, color="#FFFF6A1A")
    p = PRESETS / "templates" / "tpl_06_twixtor_velocity_pack.xml"
    save_scene(sc_v, p); created.append(p)

    return created


if __name__ == "__main__":
    paths = build_fictic_and_hybrid()
    print(f"Generated {len(paths)} FicTic & Hybrid Alight Motion XML presets:")
    for p in paths:
        print(f"  - {p.relative_to(ROOT)} ({p.stat().st_size:,} bytes)")
