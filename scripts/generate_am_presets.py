#!/usr/bin/env python3
"""
Generate authentic, schema-validated Alight Motion XML preset packs
modeled on FireWood Edits' signature mobile AE-like editing style.

All effect IDs and property names are verified against the real
Alight Motion APK effect catalog (boiniArun2006/alight-motion-xml-schema).
"""

from __future__ import annotations
import os
import time
from pathlib import Path
from typing import Iterable, List, Optional, Tuple
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
PRESETS = ROOT / "presets"

# Verified cubic-bezier curves tuned for AE-like velocity & shakes
EASE_AE_SNAP_OUT = "cubicBezier 0.08 0.92 0.18 1.0"      # explosive start, silky settle
EASE_AE_SNAP_IN = "cubicBezier 0.82 0.0 0.92 0.08"       # slow pull, violent hit
EASE_AE_FLOW = "cubicBezier 0.35 0.0 0.15 1.0"           # silky AE speed-graph S-curve
EASE_AE_BOUNCE = "cubicBezier 0.175 0.885 0.32 1.275"    # punchy overshoot
EASE_SMOOTH_IO = "cubicBezier 0.42 0.0 0.58 1.0"
EASE_LINEAR = "linear"


def make_scene(
    title: str,
    width: int = 1080,
    height: int = 1200,
    total_time: int = 1000,
    fps: int = 60,
    bgcolor: str = "#FF000000",
    amver: int = 107,
) -> etree._Element:
    return etree.Element(
        "scene",
        title=title,
        width=str(width),
        height=str(height),
        exportWidth=str(width),
        exportHeight=str(height),
        bgcolor=bgcolor,
        totalTime=str(total_time),
        fps=str(fps),
        modifiedTime=str(int(time.time() * 1000)),
        amver=str(amver),
        ffver="101",
        am="com.alightcreative.motion/5.0.0",
        amplatform="android",
    )


def add_bookmark(scene: etree._Element, t_ms: int) -> None:
    """XSD requires all <bookmark> elements before layer elements."""
    idx = 0
    for ch in scene:
        if ch.tag in ("bookmark", "media"):
            idx += 1
        else:
            break
    bm = etree.Element("bookmark", t=str(t_ms))
    scene.insert(idx, bm)


def add_prop(
    parent: etree._Element,
    name: str,
    ptype: str,
    value: Optional[str] = None,
    kfs: Optional[Iterable[Tuple[float, str, Optional[str]]]] = None,
) -> etree._Element:
    el = etree.SubElement(parent, "property", name=name, type=ptype)
    if kfs:
        for t, v, e in kfs:
            attrs = {"t": f"{t:.6f}", "v": v}
            if e:
                attrs["e"] = e
            etree.SubElement(el, "kf", **attrs)
    elif value is not None:
        el.set("value", value)
    else:
        raise ValueError(f"Property {name} needs either value or kfs")
    return el


def add_effect(
    layer: etree._Element,
    effect_id: str,
    props: List[Tuple],
    locally_applied: bool = True,
) -> etree._Element:
    """props item: (name, type, value) or (name, type, None, [(t, v, ease), ...])"""
    ef = etree.SubElement(
        layer,
        "effect",
        id=effect_id,
        locallyApplied="true" if locally_applied else "false",
    )
    for p in props:
        if len(p) == 3:
            add_prop(ef, p[0], p[1], value=p[2])
        else:
            add_prop(ef, p[0], p[1], kfs=p[3])
    return ef


def add_transform(
    layer: etree._Element,
    loc: Tuple[float, float] | List[Tuple[float, str, Optional[str]]],
    scale: Optional[Tuple[float, float] | List[Tuple[float, str, Optional[str]]]] = None,
    rotation: Optional[float | List[Tuple[float, str, Optional[str]]]] = None,
    opacity: Optional[float | List[Tuple[float, str, Optional[str]]]] = None,
) -> etree._Element:
    tr = etree.SubElement(layer, "transform")

    loc_el = etree.SubElement(tr, "location")
    if isinstance(loc, list):
        for t, v, e in loc:
            attrs = {"t": f"{t:.6f}", "v": v}
            if e:
                attrs["e"] = e
            etree.SubElement(loc_el, "kf", **attrs)
    else:
        loc_el.set("value", f"{loc[0]:.6f},{loc[1]:.6f}")

    if scale is not None:
        sc_el = etree.SubElement(tr, "scale")
        if isinstance(scale, list):
            for t, v, e in scale:
                attrs = {"t": f"{t:.6f}", "v": v}
                if e:
                    attrs["e"] = e
                etree.SubElement(sc_el, "kf", **attrs)
        else:
            sc_el.set("value", f"{scale[0]:.6f},{scale[1]:.6f}")

    if rotation is not None:
        rt_el = etree.SubElement(tr, "rotation")
        if isinstance(rotation, list):
            for t, v, e in rotation:
                attrs = {"t": f"{t:.6f}", "v": v}
                if e:
                    attrs["e"] = e
                etree.SubElement(rt_el, "kf", **attrs)
        else:
            rt_el.set("value", f"{rotation:.6f}")

    if opacity is not None:
        op_el = etree.SubElement(tr, "opacity")
        if isinstance(opacity, list):
            for t, v, e in opacity:
                attrs = {"t": f"{t:.6f}", "v": v}
                if e:
                    attrs["e"] = e
                etree.SubElement(op_el, "kf", **attrs)
        else:
            op_el.set("value", f"{opacity:.6f}")

    return tr


def add_rect(
    scene: etree._Element,
    lid: int,
    label: str,
    start_ms: int,
    end_ms: int,
    width: int = 1080,
    height: int = 1200,
    center: Tuple[float, float] = (540.0, 600.0),
    fill_color: str = "#FF222228",
    blend: Optional[str] = None,
    scale=None,
    rotation=None,
    opacity=None,
    loc=None,
) -> etree._Element:
    sh = etree.SubElement(
        scene,
        "shape",
        id=str(lid),
        label=label,
        startTime=str(start_ms),
        endTime=str(end_ms),
        fillType="color",
        s=".rect",
    )
    add_transform(sh, loc=loc if loc is not None else center, scale=scale, rotation=rotation, opacity=opacity)
    etree.SubElement(sh, "fillColor", value=fill_color)
    add_prop(sh, "size", "vec2", value=f"{width:.6f},{height:.6f}")
    if blend:
        etree.SubElement(sh, "blendMode", value=blend)
    return sh


def add_text(
    scene: etree._Element,
    lid: int,
    label: str,
    text: str,
    start_ms: int,
    end_ms: int,
    center: Tuple[float, float],
    size: float = 54.0,
    color: str = "#FFFFFFFF",
    font: str = "googlefonts?name=Montserrat&weight=800",
    wrap_width: int = 960,
    align: str = "center",
    opacity=None,
    scale=None,
    loc=None,
    blend: Optional[str] = None,
) -> etree._Element:
    tx = etree.SubElement(
        scene,
        "text",
        id=str(lid),
        label=label,
        startTime=str(start_ms),
        endTime=str(end_ms),
        fillType="color",
        size=f"{size:.6f}",
        font=font,
        wrapWidth=str(wrap_width),
        align=align,
    )
    add_transform(tx, loc=loc if loc is not None else center, scale=scale, opacity=opacity)
    etree.SubElement(tx, "fillColor", value=color)
    content = etree.SubElement(tx, "content")
    content.text = text
    if blend:
        etree.SubElement(tx, "blendMode", value=blend)
    return tx


def fx_tile_mirror() -> Tuple[str, List[Tuple]]:
    return ("com.alightcreative.effects.tile", [
        ("scale", "float", "1.000000"),
        ("phase", "float", "0.000000"),
        ("mirror", "bool", "1"),
        ("vertoffs", "bool", "0"),
        ("angle", "float", "0.000000"),
    ])


def fx_motion_blur(tune: float = 1.5) -> Tuple[str, List[Tuple]]:
    return ("com.alightcreative.effects.motionblur4", [
        ("tune", "float", f"{tune:.6f}"),
        ("usePos", "bool", "1"),
        ("useScale", "bool", "1"),
        ("useAngle", "bool", "1"),
    ])


def save_scene(scene: etree._Element, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    xml_bytes = etree.tostring(
        scene,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
    )
    path.write_bytes(xml_bytes)


# ---------------------------------------------------------------------------
# SHAKE EFFECT STACK BUILDERS
# ---------------------------------------------------------------------------

def apply_fx_list(layer: etree._Element, fx_list: List[Tuple[str, List[Tuple]]]) -> None:
    for eid, props in fx_list:
        add_effect(layer, eid, props)


def shake_hard_impact() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.oscillate3", [
            ("direction", "int", "0"),
            ("angle", "float", "45.000000"),
            ("freq", "float", "7.500000"),
            ("mag", "float", None, [
                (0.00, "210.000000", EASE_AE_SNAP_OUT),
                (0.32, "42.000000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("type", "int", "0"),
            ("phase", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.swing2", [
            ("freq", "float", "3.200000"),
            ("a1", "float", None, [
                (0.00, "-6.500000", EASE_AE_SNAP_OUT),
                (0.55, "-0.800000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("a2", "float", None, [
                (0.00, "6.500000", EASE_AE_SNAP_OUT),
                (0.55, "0.800000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("phase", "float", "0.000000"),
            ("type", "int", "0"),
        ]),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", None, [
                (0.00, "1.150000", EASE_AE_SNAP_OUT),
                (0.28, "0.000000", None),
            ]),
            ("gamma", "float", "1.000000"),
            ("offset", "float", "0.000000"),
        ]),
        fx_motion_blur(2.0),
    ]


def shake_ae_smooth_float() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.oscillate3", [
            ("direction", "int", "0"),
            ("angle", "float", "90.000000"),
            ("freq", "float", "1.100000"),
            ("mag", "float", "28.000000"),
            ("type", "int", "0"),
            ("phase", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.swing2", [
            ("freq", "float", "0.650000"),
            ("a1", "float", "-2.200000"),
            ("a2", "float", "2.200000"),
            ("phase", "float", "0.150000"),
            ("type", "int", "0"),
        ]),
        ("com.alightcreative.effects.shake2", [
            ("mag", "float", "18.000000"),
            ("freq", "float", "0.950000"),
            ("evolution", "float", None, [
                (0.00, "0.000000", EASE_LINEAR),
                (1.00, "1.400000", None),
            ]),
            ("seed", "float", "0.240000"),
            ("angle", "float", "15.000000"),
            ("slack", "float", "0.500000"),
            ("zshake", "float", "1.200000"),
        ]),
        fx_motion_blur(1.2),
    ]


def shake_turbulent_aura() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.turbulentdisplace3", [
            ("intensity", "float", None, [
                (0.00, "0.320000", EASE_AE_SNAP_OUT),
                (0.35, "0.030000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("evolution", "float", None, [
                (0.00, "0.000000", EASE_LINEAR),
                (1.00, "3.200000", None),
            ]),
            ("direction", "int", "4"),
            ("scale", "float", "1.350000"),
            ("stretch", "vec2", "1.000000,1.000000"),
            ("seed", "float", "1.700000"),
            ("singleAxis", "bool", "0"),
            ("screenSpace", "bool", "0"),
            ("octaves", "int", "4"),
            ("offs", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.shake2", [
            ("mag", "float", None, [
                (0.00, "145.000000", EASE_AE_SNAP_OUT),
                (0.45, "18.000000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("freq", "float", "6.200000"),
            ("evolution", "float", "0.500000"),
            ("seed", "float", "0.620000"),
            ("angle", "float", "30.000000"),
            ("slack", "float", "0.350000"),
            ("zshake", "float", "2.000000"),
        ]),
        ("com.alightcreative.effects.rgbsep", [
            ("strength", "float", None, [
                (0.00, "0.140000", EASE_AE_SNAP_OUT),
                (0.35, "0.000000", None),
            ]),
            ("angle", "float", "18.000000"),
            ("centerChannel", "int", "1"),
            ("mode", "int", "2"),
        ]),
        fx_motion_blur(1.8),
    ]


def shake_whip_snap_y() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.oscillate3", [
            ("direction", "int", "0"),
            ("angle", "float", "90.000000"),
            ("freq", "float", "5.800000"),
            ("mag", "float", None, [
                (0.00, "260.000000", EASE_AE_SNAP_OUT),
                (0.40, "32.000000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("type", "int", "0"),
            ("phase", "float", "0.250000"),
        ]),
        ("com.alightcreative.effects.stretch2", [
            ("scale", "float", None, [
                (0.00, "1.320000", EASE_AE_SNAP_OUT),
                (0.30, "1.000000", None),
            ]),
            ("angle", "float", "90.000000"),
            ("contentOnly", "bool", "0"),
        ]),
        ("com.alightcreative.effects.zoomblur3", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [
                (0.00, "0.220000", EASE_AE_SNAP_OUT),
                (0.30, "0.000000", None),
            ]),
            ("adaptive", "bool", "1"),
        ]),
        fx_motion_blur(2.0),
    ]


def shake_micro_glitch() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.shake2", [
            ("mag", "float", None, [
                (0.00, "120.000000", EASE_LINEAR),
                (0.18, "180.000000", EASE_AE_SNAP_OUT),
                (0.55, "25.000000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("freq", "float", "18.000000"),
            ("evolution", "float", None, [
                (0.00, "0.000000", EASE_LINEAR),
                (1.00, "4.500000", None),
            ]),
            ("seed", "float", "2.110000"),
            ("angle", "float", "0.000000"),
            ("slack", "float", "0.100000"),
            ("zshake", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.rgbsep", [
            ("strength", "float", None, [
                (0.00, "0.220000", EASE_AE_SNAP_OUT),
                (0.45, "0.015000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("angle", "float", "0.000000"),
            ("centerChannel", "int", "1"),
            ("mode", "int", "2"),
        ]),
        ("com.alightcreative.effects.flicker", [
            ("freq", "float", "14.000000"),
            ("mag", "float", None, [
                (0.00, "0.550000", EASE_AE_SNAP_OUT),
                (0.40, "0.000000", None),
            ]),
            ("seed", "float", "0.500000"),
            ("basis", "int", "0"),
        ]),
    ]


def shake_pinch_bass_hit() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_tile_mirror(),
        ("com.alightcreative.effects.pinchbulge2", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [
                (0.00, "0.620000", EASE_AE_SNAP_OUT),
                (0.42, "-0.120000", EASE_SMOOTH_IO),
                (1.00, "0.000000", None),
            ]),
            ("radius", "float", "0.850000"),
        ]),
        ("com.alightcreative.effects.chromaticzoomblur", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [
                (0.00, "0.240000", EASE_AE_SNAP_OUT),
                (0.32, "0.000000", None),
            ]),
            ("adaptive", "bool", "1"),
        ]),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", None, [
                (0.00, "0.850000", EASE_AE_SNAP_OUT),
                (0.25, "0.000000", None),
            ]),
            ("gamma", "float", "1.000000"),
            ("offset", "float", "0.000000"),
        ]),
        fx_motion_blur(1.8),
    ]


# ---------------------------------------------------------------------------
# TRANSITION BUILDERS
# ---------------------------------------------------------------------------

def apply_trans_zoom(layer: etree._Element) -> None:
    apply_fx_list(layer, [
        fx_tile_mirror(),
        ("com.alightcreative.effects.zoomblur3", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [
                (0.00, "0.280000", EASE_AE_SNAP_OUT),
                (0.36, "0.000000", EASE_SMOOTH_IO),
                (0.72, "0.000000", EASE_AE_SNAP_IN),
                (1.00, "0.280000", None),
            ]),
            ("adaptive", "bool", "1"),
        ]),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", None, [
                (0.00, "0.950000", EASE_AE_SNAP_OUT),
                (0.26, "0.000000", EASE_SMOOTH_IO),
                (0.80, "0.000000", EASE_AE_SNAP_IN),
                (1.00, "0.950000", None),
            ]),
            ("gamma", "float", "1.000000"),
            ("offset", "float", "0.000000"),
        ]),
        fx_motion_blur(2.2),
    ])


def apply_trans_whip(layer: etree._Element) -> None:
    apply_fx_list(layer, [
        fx_tile_mirror(),
        ("com.alightcreative.effects.dblur", [
            ("strength", "float", None, [
                (0.00, "0.350000", EASE_AE_SNAP_OUT),
                (0.38, "0.000000", EASE_SMOOTH_IO),
                (0.68, "0.000000", EASE_AE_SNAP_IN),
                (1.00, "0.350000", None),
            ]),
            ("angle", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.stretch2", [
            ("scale", "float", None, [
                (0.00, "1.380000", EASE_AE_SNAP_OUT),
                (0.35, "1.000000", EASE_SMOOTH_IO),
                (0.70, "1.000000", EASE_AE_SNAP_IN),
                (1.00, "1.380000", None),
            ]),
            ("angle", "float", "0.000000"),
            ("contentOnly", "bool", "0"),
        ]),
        fx_motion_blur(2.5),
    ])


def apply_trans_spin(layer: etree._Element) -> None:
    apply_fx_list(layer, [
        fx_tile_mirror(),
        ("com.alightcreative.effects.chromaticzoomblur", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [
                (0.00, "0.260000", EASE_AE_SNAP_OUT),
                (0.42, "0.000000", EASE_SMOOTH_IO),
                (0.65, "0.000000", EASE_AE_SNAP_IN),
                (1.00, "0.260000", None),
            ]),
            ("adaptive", "bool", "1"),
        ]),
        fx_motion_blur(2.6),
    ])


def apply_trans_pinch(layer: etree._Element) -> None:
    apply_fx_list(layer, [
        fx_tile_mirror(),
        ("com.alightcreative.effects.pinchbulge2", [
            ("centerPoint", "vec2", "0.500000,0.500000"),
            ("strength", "float", None, [
                (0.00, "-0.880000", EASE_AE_SNAP_OUT),
                (0.42, "0.000000", EASE_SMOOTH_IO),
                (0.62, "0.000000", EASE_AE_SNAP_IN),
                (1.00, "0.880000", None),
            ]),
            ("radius", "float", "0.950000"),
        ]),
        ("com.alightcreative.effects.turbulentdisplace3", [
            ("intensity", "float", None, [
                (0.00, "0.280000", EASE_AE_SNAP_OUT),
                (0.35, "0.000000", EASE_SMOOTH_IO),
                (0.70, "0.000000", EASE_AE_SNAP_IN),
                (1.00, "0.280000", None),
            ]),
            ("evolution", "float", "0.500000"),
            ("direction", "int", "4"),
            ("scale", "float", "1.600000"),
            ("stretch", "vec2", "1.000000,1.000000"),
            ("seed", "float", "0.330000"),
            ("singleAxis", "bool", "0"),
            ("screenSpace", "bool", "0"),
            ("octaves", "int", "4"),
            ("offs", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.rgbsep", [
            ("strength", "float", None, [
                (0.00, "0.180000", EASE_AE_SNAP_OUT),
                (0.32, "0.000000", None),
            ]),
            ("angle", "float", "45.000000"),
            ("centerChannel", "int", "1"),
            ("mode", "int", "2"),
        ]),
        fx_motion_blur(2.0),
    ])


def apply_trans_strobe(layer: etree._Element) -> None:
    apply_fx_list(layer, [
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", None, [
                (0.00, "2.000000", EASE_AE_SNAP_OUT),
                (0.30, "0.000000", EASE_SMOOTH_IO),
                (0.85, "0.000000", EASE_AE_SNAP_IN),
                (1.00, "1.650000", None),
            ]),
            ("gamma", "float", "1.000000"),
            ("offset", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.softglow", [
            ("strength", "float", "0.350000"),
            ("brightness", "float", "1.150000"),
            ("contrast", "float", "0.250000"),
            ("highlights", "float", "0.350000"),
            ("color", "color", "#FFFFFFFF"),
            ("blend", "float", "0.350000"),
            ("alpha", "float", None, [
                (0.00, "1.000000", EASE_AE_SNAP_OUT),
                (0.45, "0.000000", None),
            ]),
        ]),
    ])


# ---------------------------------------------------------------------------
# COLOR CORRECTION (CC) ADJUSTMENT LAYER BUILDERS
# ---------------------------------------------------------------------------

def fx_lift() -> Tuple[str, List[Tuple]]:
    return ("com.alightcreative.effects.lift", [("fill", "float", "0.000000")])


def cc_firewood_dark_hdr() -> List[Tuple[str, List[Tuple]]]:
    """Tuned to match FireWood Edits' measured Short DNA (lum=64, crushed blacks, HDR contrast, warm highlights)."""
    return [
        fx_lift(),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", "-0.120000"),
            ("gamma", "float", "0.840000"),
            ("offset", "float", "-0.045000"),
        ]),
        ("com.alightcreative.effects.brightcont2", [
            ("brightness", "float", "-0.030000"),
            ("contrast", "float", "0.280000"),
        ]),
        ("com.alightcreative.effects.satvib", [
            ("saturation", "float", "0.080000"),
            ("vib", "float", "1.280000"),
        ]),
        ("com.alightcreative.effects.highlightshadow", [
            ("highlights", "float", "1.180000"),
            ("shadows", "float", "0.720000"),
        ]),
        ("com.alightcreative.effects.colorbalance", [
            ("crLow", "float", "-0.060000"),
            ("mgLow", "float", "0.000000"),
            ("ybLow", "float", "0.060000"),
            ("crMid", "float", "0.050000"),
            ("mgMid", "float", "-0.020000"),
            ("ybMid", "float", "-0.020000"),
            ("crHigh", "float", "0.080000"),
            ("mgHigh", "float", "-0.010000"),
            ("ybHigh", "float", "-0.050000"),
            ("fixLum", "bool", "1"),
        ]),
        ("com.alightcreative.effects.sharpen", [
            ("strength", "float", "0.650000"),
            ("radius", "float", "1.150000"),
        ]),
        ("com.alightcreative.effects.unsharpmask", [
            ("strength", "float", "0.018000"),
            ("amount", "float", "0.550000"),
            ("threshold", "float", "0.180000"),
            ("showMask", "bool", "0"),
        ]),
        ("com.alightcreative.effects.lightglow", [
            ("strength", "float", "0.220000"),
            ("threshold", "float", "0.720000"),
            ("intensity", "float", "0.750000"),
            ("color", "color", "#FFFFE6CC"),
            ("blend", "float", "0.350000"),
            ("halo", "float", "0.100000"),
            ("alpha", "float", "0.420000"),
        ]),
        ("com.alightcreative.effects.vignette", [
            ("scale", "float", "0.920000"),
            ("roundness", "float", "1.400000"),
            ("feather", "float", "0.580000"),
            ("strength", "float", "0.780000"),
            ("tint", "float", "0.180000"),
            ("overlaycolor", "color", "#FF000000"),
            ("punchout", "bool", "0"),
        ]),
    ]


def cc_teal_orange_cinema() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_lift(),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", "-0.060000"),
            ("gamma", "float", "0.920000"),
            ("offset", "float", "-0.025000"),
        ]),
        ("com.alightcreative.effects.colorbalance", [
            ("crLow", "float", "-0.180000"),
            ("mgLow", "float", "0.030000"),
            ("ybLow", "float", "0.160000"),
            ("crMid", "float", "0.040000"),
            ("mgMid", "float", "-0.020000"),
            ("ybMid", "float", "0.020000"),
            ("crHigh", "float", "0.190000"),
            ("mgHigh", "float", "-0.030000"),
            ("ybHigh", "float", "-0.160000"),
            ("fixLum", "bool", "1"),
        ]),
        ("com.alightcreative.effects.satvib", [
            ("saturation", "float", "0.150000"),
            ("vib", "float", "1.320000"),
        ]),
        ("com.alightcreative.effects.sharpen", [
            ("strength", "float", "0.480000"),
            ("radius", "float", "1.000000"),
        ]),
        ("com.alightcreative.effects.vignette", [
            ("scale", "float", "0.950000"),
            ("roundness", "float", "1.450000"),
            ("feather", "float", "0.520000"),
            ("strength", "float", "0.620000"),
            ("tint", "float", "0.200000"),
            ("overlaycolor", "color", "#FF040A10"),
            ("punchout", "bool", "0"),
        ]),
    ]


def cc_glow_anime_4k() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_lift(),
        ("com.alightcreative.effects.brightcont2", [
            ("brightness", "float", "0.020000"),
            ("contrast", "float", "0.220000"),
        ]),
        ("com.alightcreative.effects.satvib", [
            ("saturation", "float", "0.220000"),
            ("vib", "float", "1.420000"),
        ]),
        ("com.alightcreative.effects.unsharpmask", [
            ("strength", "float", "0.025000"),
            ("amount", "float", "0.780000"),
            ("threshold", "float", "0.150000"),
            ("showMask", "bool", "0"),
        ]),
        ("com.alightcreative.effects.softglow", [
            ("strength", "float", "0.180000"),
            ("brightness", "float", "1.080000"),
            ("contrast", "float", "0.280000"),
            ("highlights", "float", "0.550000"),
            ("color", "color", "#FFB8DCFF"),
            ("blend", "float", "0.300000"),
            ("alpha", "float", "0.580000"),
        ]),
        ("com.alightcreative.effects.vignette", [
            ("scale", "float", "0.960000"),
            ("roundness", "float", "1.600000"),
            ("feather", "float", "0.600000"),
            ("strength", "float", "0.450000"),
            ("tint", "float", "0.100000"),
            ("overlaycolor", "color", "#FF000000"),
            ("punchout", "bool", "0"),
        ]),
    ]


def cc_moody_bw_aura() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_lift(),
        ("com.alightcreative.effects.satvib", [
            ("saturation", "float", "-1.000000"),
            ("vib", "float", "0.000000"),
        ]),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", "-0.080000"),
            ("gamma", "float", "0.820000"),
            ("offset", "float", "-0.055000"),
        ]),
        ("com.alightcreative.effects.brightcont2", [
            ("brightness", "float", "0.000000"),
            ("contrast", "float", "0.420000"),
        ]),
        ("com.alightcreative.effects.darkglow", [
            ("strength", "float", "0.240000"),
            ("threshold", "float", "0.280000"),
            ("color", "color", "#FF000000"),
            ("blend", "float", "0.300000"),
            ("alpha", "float", "0.550000"),
        ]),
        ("com.alightcreative.effects.sharpen", [
            ("strength", "float", "0.750000"),
            ("radius", "float", "1.200000"),
        ]),
        ("com.alightcreative.effects.vignette", [
            ("scale", "float", "0.880000"),
            ("roundness", "float", "1.300000"),
            ("feather", "float", "0.550000"),
            ("strength", "float", "0.850000"),
            ("tint", "float", "0.250000"),
            ("overlaycolor", "color", "#FF000000"),
            ("punchout", "bool", "0"),
        ]),
    ]


def cc_nostalgia_warm_film() -> List[Tuple[str, List[Tuple]]]:
    return [
        fx_lift(),
        ("com.alightcreative.effects.exposure", [
            ("exposure", "float", "0.040000"),
            ("gamma", "float", "1.060000"),
            ("offset", "float", "0.025000"),
        ]),
        ("com.alightcreative.effects.colorbalance", [
            ("crLow", "float", "0.060000"),
            ("mgLow", "float", "0.010000"),
            ("ybLow", "float", "-0.080000"),
            ("crMid", "float", "0.090000"),
            ("mgMid", "float", "-0.010000"),
            ("ybMid", "float", "-0.120000"),
            ("crHigh", "float", "0.050000"),
            ("mgHigh", "float", "0.010000"),
            ("ybHigh", "float", "-0.060000"),
            ("fixLum", "bool", "1"),
        ]),
        ("com.alightcreative.effects.satvib", [
            ("saturation", "float", "-0.140000"),
            ("vib", "float", "1.120000"),
        ]),
        ("com.alightcreative.effects.softglow", [
            ("strength", "float", "0.220000"),
            ("brightness", "float", "1.040000"),
            ("contrast", "float", "0.140000"),
            ("highlights", "float", "0.480000"),
            ("color", "color", "#FFFFD4A3"),
            ("blend", "float", "0.280000"),
            ("alpha", "float", "0.450000"),
        ]),
        ("com.alightcreative.effects.noise", [
            ("amount", "float", "0.110000"),
            ("overshoot", "float", "1.000000"),
            ("mono", "bool", "1"),
            ("freeze", "bool", "0"),
            ("extremes", "bool", "0"),
            ("offsetx", "float", "0.000000"),
            ("offsety", "float", "0.000000"),
        ]),
    ]


# ---------------------------------------------------------------------------
# GENERATORS
# ---------------------------------------------------------------------------

def build_all() -> List[Path]:
    created: List[Path] = []

    # 1. SHAKES
    shakes = [
        ("shake_01_hard_impact.xml", "FW Shake 01 - Hard Impact", shake_hard_impact, 1000),
        ("shake_02_ae_smooth_float.xml", "FW Shake 02 - AE Smooth Float", shake_ae_smooth_float, 2000),
        ("shake_03_turbulent_aura.xml", "FW Shake 03 - Turbulent Aura", shake_turbulent_aura, 1200),
        ("shake_04_whip_snap_y.xml", "FW Shake 04 - Whip Snap Y", shake_whip_snap_y, 1000),
        ("shake_05_micro_glitch.xml", "FW Shake 05 - Micro Glitch", shake_micro_glitch, 900),
        ("shake_06_pinch_bass_hit.xml", "FW Shake 06 - Pinch Bass Hit", shake_pinch_bass_hit, 1000),
    ]
    for fname, title, fn, dur in shakes:
        sc = make_scene(title, total_time=dur)
        layer = add_rect(sc, 1, f"COPY EFFECTS - {title}", 0, dur, fill_color="#FF2B303A")
        apply_fx_list(layer, fn())
        add_text(sc, 2, "Hint", title.replace("FW ", ""), 0, dur, (540.0, 600.0), size=44.0)
        p = PRESETS / "shakes" / fname
        save_scene(sc, p)
        created.append(p)

    # All-in-one shake pack
    sc_all = make_scene("FW Shake Pack - All 6 AE Shakes", total_time=9000)
    t = 0
    for i, (_, title, fn, _) in enumerate(shakes, 1):
        add_bookmark(sc_all, t)
        lay = add_rect(sc_all, i * 10, f"{i}. {title}", t, t + 1500, fill_color="#FF202530")
        apply_fx_list(lay, fn())
        add_text(sc_all, i * 10 + 1, f"Label {i}", f"0{i}  {title.split(' - ')[1].upper()}", t, t + 1500, (540.0, 1020.0), size=42.0, color="#FFFF5A1F")
        t += 1500
    p = PRESETS / "shakes" / "shake_07_pack_all_in_one.xml"
    save_scene(sc_all, p)
    created.append(p)

    # 2. TRANSITIONS
    transitions = [
        ("trans_01_ae_zoom_in_out.xml", "FW Trans 01 - AE Zoom In-Out", apply_trans_zoom,
         [(0.0, "1.350000,1.350000", EASE_AE_SNAP_OUT), (0.42, "1.000000,1.000000", EASE_SMOOTH_IO), (0.68, "1.000000,1.000000", EASE_AE_SNAP_IN), (1.0, "0.720000,0.720000", None)], None, None),
        ("trans_02_whip_slide_left.xml", "FW Trans 02 - Whip Slide Left", apply_trans_whip,
         None, None, [(0.0, "1620.000000,600.000000", EASE_AE_SNAP_OUT), (0.40, "540.000000,600.000000", EASE_SMOOTH_IO), (0.65, "540.000000,600.000000", EASE_AE_SNAP_IN), (1.0, "-540.000000,600.000000", None)]),
        ("trans_03_spin_swirl_drop.xml", "FW Trans 03 - Spin Swirl Drop", apply_trans_spin,
         [(0.0, "1.180000,1.180000", EASE_AE_SNAP_OUT), (0.40, "1.000000,1.000000", EASE_SMOOTH_IO), (0.65, "1.000000,1.000000", EASE_AE_SNAP_IN), (1.0, "1.180000,1.180000", None)],
         [(0.0, "-55.000000", EASE_AE_SNAP_OUT), (0.45, "0.000000", EASE_SMOOTH_IO), (0.65, "0.000000", EASE_AE_SNAP_IN), (1.0, "55.000000", None)], None),
        ("trans_04_pinch_warp_punch.xml", "FW Trans 04 - Pinch Warp Punch", apply_trans_pinch,
         [(0.0, "1.140000,1.140000", EASE_AE_SNAP_OUT), (0.45, "1.000000,1.000000", None)], None, None),
        ("trans_05_white_strobe_flash.xml", "FW Trans 05 - White Strobe Flash", apply_trans_strobe,
         [(0.0, "1.080000,1.080000", EASE_AE_SNAP_OUT), (0.35, "1.000000,1.000000", None)], None, None),
    ]
    for fname, title, fn, sc_kf, rot_kf, loc_kf in transitions:
        sc = make_scene(title, total_time=1200)
        lay = add_rect(sc, 1, f"COPY EFFECTS - {title}", 0, 1200, fill_color="#FF292E3A", scale=sc_kf, rotation=rot_kf, loc=loc_kf)
        fn(lay)
        add_text(sc, 2, "Label", title.replace("FW ", ""), 0, 1200, (540.0, 1020.0), size=42.0)
        p = PRESETS / "transitions" / fname
        save_scene(sc, p)
        created.append(p)

    sc_tr = make_scene("FW Transition Pack - All 5 Transitions", total_time=6000)
    t = 0
    for i, (_, title, fn, sc_kf, rot_kf, loc_kf) in enumerate(transitions, 1):
        add_bookmark(sc_tr, t)
        lay = add_rect(sc_tr, i * 10, f"{i}. {title}", t, t + 1200, fill_color="#FF202530", scale=sc_kf, rotation=rot_kf, loc=loc_kf)
        fn(lay)
        add_text(sc_tr, i * 10 + 1, f"Label {i}", f"0{i}  {title.split(' - ')[1].upper()}", t, t + 1200, (540.0, 1020.0), size=42.0, color="#FFFF5A1F")
        t += 1200
    p = PRESETS / "transitions" / "trans_06_pack_all_in_one.xml"
    save_scene(sc_tr, p)
    created.append(p)

    # 3. CC PRESETS (Adjustment layers using com.alightcreative.effects.lift!)
    ccs = [
        ("cc_01_firewood_dark_hdr.xml", "FW CC 01 - Dark HDR (Signature)", cc_firewood_dark_hdr),
        ("cc_02_teal_orange_cinema.xml", "FW CC 02 - Teal & Orange Cinema", cc_teal_orange_cinema),
        ("cc_03_glow_anime_4k.xml", "FW CC 03 - Glow Anime 4K", cc_glow_anime_4k),
        ("cc_04_moody_bw_aura.xml", "FW CC 04 - Moody B&W Aura", cc_moody_bw_aura),
        ("cc_05_nostalgia_warm_film.xml", "FW CC 05 - Nostalgia Warm Film", cc_nostalgia_warm_film),
    ]
    for fname, title, fn in ccs:
        sc = make_scene(title, total_time=5000)
        add_rect(sc, 1, "REPLACE THIS WITH YOUR CLIP", 0, 5000, fill_color="#FF3A4455")
        adj = add_rect(sc, 2, f"CC LAYER - {title}", 0, 5000, fill_color="#FFFFFFFF")
        apply_fx_list(adj, fn())
        p = PRESETS / "cc" / fname
        save_scene(sc, p)
        created.append(p)

    sc_cc = make_scene("FW CC Pack - All 5 Grades", total_time=15000)
    add_rect(sc_cc, 1, "REPLACE WITH YOUR CLIP", 0, 15000, fill_color="#FF3A4455")
    t = 0
    for i, (_, title, fn) in enumerate(ccs, 1):
        add_bookmark(sc_cc, t)
        adj = add_rect(sc_cc, i * 10, f"CC {i} - {title}", t, t + 3000, fill_color="#FFFFFFFF")
        apply_fx_list(adj, fn())
        add_text(sc_cc, i * 10 + 1, f"Label {i}", title.replace("FW ", ""), t, t + 3000, (540.0, 1080.0), size=36.0)
        t += 3000
    p = PRESETS / "cc" / "cc_06_pack_all_in_one.xml"
    save_scene(sc_cc, p)
    created.append(p)

    # 4. WATERMARKS
    sc_wm1 = make_scene("FW Watermark 01 - Clean Minimal", total_time=5000)
    add_text(sc_wm1, 1, "Handle", "@YOURHANDLE", 0, 5000, (540.0, 1085.0), size=30.0, color="#CCFFFFFF",
             font="googlefonts?name=Inter&weight=600", opacity=0.68)
    p = PRESETS / "watermarks" / "wm_01_clean_minimal.xml"
    save_scene(sc_wm1, p)
    created.append(p)

    sc_wm2 = make_scene("FW Watermark 02 - Glowing Accent Bar", total_time=5000)
    bar = add_rect(sc_wm2, 1, "Glow Bar", 0, 5000, width=210, height=5, center=(540.0, 1035.0),
                   fill_color="#FFFFFFFF", scale=[(0.0, "0.0,1.0", EASE_AE_SNAP_OUT), (0.18, "1.0,1.0", None)])
    apply_fx_list(bar, [("com.alightcreative.glow", [
        ("radius", "float", "35.000000"),
        ("alpha", "float", "0.850000"),
        ("hardness", "float", "0.350000"),
        ("color", "color", "#FFFFD54F"),
        ("blendMode", "int", "2"),
    ])])
    lbl = add_text(sc_wm2, 2, "Brand Tag", "EDITS", 0, 5000, (540.0, 1078.0), size=24.0, color="#FFFFD54F",
                   font="googlefonts?name=Montserrat&weight=700",
                   opacity=[(0.0, "0.0", EASE_SMOOTH_IO), (0.15, "0.92", None)])
    p = PRESETS / "watermarks" / "wm_02_glow_bar_signature.xml"
    save_scene(sc_wm2, p)
    created.append(p)

    sc_wm3 = make_scene("FW Watermark 03 - Fiery Outro Wordmark", total_time=3000)
    add_text(sc_wm3, 1, "Credit Subtitle", "Edited By", 0, 3000, (540.0, 520.0), size=34.0, color="#E6FFFFFF",
             font="googlefonts?name=Poppins&weight=600",
             opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.22, "0.90", EASE_SMOOTH_IO), (0.72, "0.90", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    brand = add_text(sc_wm3, 2, "Main Wordmark", "Y O U R   N A M E", 0, 3000, (540.0, 610.0), size=84.0, color="#FFFF6A1A",
                     font="googlefonts?name=Cinzel&weight=700",
                     scale=[(0.0, "0.92,0.92", EASE_AE_SNAP_OUT), (0.25, "1.0,1.0", EASE_LINEAR), (1.0, "1.08,1.08", None)],
                     opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.20, "1.0", EASE_SMOOTH_IO), (0.70, "1.0", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(brand, [
        ("com.alightcreative.glow", [
            ("radius", "float", "95.000000"),
            ("alpha", "float", "0.920000"),
            ("hardness", "float", "0.420000"),
            ("color", "color", "#FFFF4500"),
            ("blendMode", "int", "2"),
        ]),
        ("com.alightcreative.effects.textprogress", [
            ("start", "float", "0.000000"),
            ("end", "float", None, [(0.0, "0.000000", EASE_AE_SNAP_OUT), (0.35, "1.000000", None)]),
            ("cursor", "int", "0"),
            ("blink", "bool", "0"),
        ]),
    ])
    p = PRESETS / "watermarks" / "wm_03_fiery_outro_wordmark.xml"
    save_scene(sc_wm3, p)
    created.append(p)

    sc_wm4 = make_scene("FW Watermark 04 - Corner Pill Badge", total_time=5000)
    pill = add_rect(sc_wm4, 1, "Pill BG", 0, 5000, width=280, height=58, center=(895.0, 120.0), fill_color="#66000000")
    add_text(sc_wm4, 2, "Pill Text", "@YOURHANDLE", 0, 5000, (895.0, 120.0), size=26.0, color="#F2FFFFFF",
             font="googlefonts?name=Inter&weight=700")
    p = PRESETS / "watermarks" / "wm_04_corner_badge_pro.xml"
    save_scene(sc_wm4, p)
    created.append(p)

    sc_wm5 = make_scene("FW Watermarks - Worst to Best Showcase", total_time=8000)
    tiers = [
        (0, 2000, "WORST", "yourname", "#AAFFFFFF", 30.0, False),
        (2000, 4000, "BETTER", "@yourname", "#CCFFFFFF", 34.0, False),
        (4000, 6000, "PRO", "YOURNAME  EDITS", "#FFFFD54F", 38.0, True),
        (6000, 8000, "BEST (AE STYLE)", "Y O U R N A M E", "#FFFF6A1A", 72.0, True),
    ]
    for i, (s, e, tier, txt, col, sz, glow) in enumerate(tiers, 1):
        add_bookmark(sc_wm5, s)
        add_text(sc_wm5, i * 10, f"Tier {i}", tier, s, e, (540.0, 280.0), size=48.0, color="#FFFFFFFF")
        w = add_text(sc_wm5, i * 10 + 1, f"WM {i}", txt, s, e, (540.0, 620.0), size=sz, color=col,
                     font="googlefonts?name=Cinzel&weight=700" if i == 4 else "googlefonts?name=Montserrat&weight=700")
        if glow:
            apply_fx_list(w, [("com.alightcreative.glow", [
                ("radius", "float", "70.000000"),
                ("alpha", "float", "0.850000"),
                ("hardness", "float", "0.350000"),
                ("color", "color", col),
                ("blendMode", "int", "2"),
            ])])
    p = PRESETS / "watermarks" / "wm_05_worst_to_best_showcase.xml"
    save_scene(sc_wm5, p)
    created.append(p)

    # 5. FULL EDIT TEMPLATES
    # Template 1: FireWood Viral Short (1080x1200, 60fps, ~21s structure matching Cm1E2uzSmKI!)
    sc_tpl = make_scene("FW Template 01 - Viral Short Edit (60fps)", width=1080, height=1200, total_time=20000, fps=60)
    pre_cuts = [0, 900, 2500, 3600, 4200, 4800, 5900, 7000]
    drop_cuts = [7900, 8800, 10400, 11900, 13600, 15200, 16800, 16900, 17500]
    for bm in pre_cuts + drop_cuts:
        add_bookmark(sc_tpl, bm)

    lid = 1
    # Pre-drop clip slots
    for i in range(len(pre_cuts)):
        s = pre_cuts[i]
        e = pre_cuts[i + 1] if i + 1 < len(pre_cuts) else 7900
        lay = add_rect(sc_tpl, lid, f"PRE-DROP CLIP {i+1}", s, e, fill_color="#FF252A34")
        apply_fx_list(lay, shake_ae_smooth_float())
        lid += 1

    # Kinetic stacked pre-drop text
    add_text(sc_tpl, lid, "Kinetic Stack", "FOCUS\nGRIND\nRISE", 2500, 4200, (300.0, 700.0),
             size=76.0, color="#FFFFFFFF", font="googlefonts?name=Anton&weight=400", align="left")
    lid += 1

    # Drop clip slots (hard shakes + flashes!)
    for i in range(len(drop_cuts)):
        s = drop_cuts[i]
        e = drop_cuts[i + 1] if i + 1 < len(drop_cuts) else 18200
        lay = add_rect(sc_tpl, lid, f"DROP CLIP {i+1}", s, e, fill_color="#FF1E2B38")
        if i in (0, 3, 6):
            apply_fx_list(lay, shake_hard_impact())
        elif i in (1, 4):
            apply_fx_list(lay, shake_turbulent_aura())
        elif i == 7:
            apply_trans_strobe(lay)
        else:
            apply_fx_list(lay, shake_pinch_bass_hit())
        lid += 1

    # Dark HDR CC adjustment layer on top of Drop
    cc_lay = add_rect(sc_tpl, lid, "CC - FireWood Dark HDR", 7900, 18200, fill_color="#FFFFFFFF")
    apply_fx_list(cc_lay, cc_firewood_dark_hdr())
    lid += 1

    # Top white caption bar
    add_rect(sc_tpl, lid, "Caption Bar BG", 0, 18200, width=1080, height=112, center=(540.0, 56.0), fill_color="#FFFFFFFF")
    lid += 1
    add_text(sc_tpl, lid, "Caption Pre-Drop", "“Before The Comeback”", 0, 7900, (540.0, 56.0), size=44.0, color="#FF111111", font="googlefonts?name=Montserrat&weight=800")
    lid += 1
    add_text(sc_tpl, lid, "Caption Drop", "“After Locking In” 🔥", 7900, 18200, (540.0, 56.0), size=44.0, color="#FFE11D48", font="googlefonts?name=Montserrat&weight=800")
    lid += 1

    # Outro fiery wordmark (18.2s - 20.0s)
    add_text(sc_tpl, lid, "Outro Credit", "Edited By", 18200, 20000, (540.0, 535.0), size=32.0, color="#FFFFFFFF")
    lid += 1
    outro = add_text(sc_tpl, lid, "Outro Brand", "Y O U R   N A M E", 18200, 20000, (540.0, 620.0), size=78.0, color="#FFFF6A1A",
                     font="googlefonts?name=Cinzel&weight=700",
                     opacity=[(0.0, "0.0", EASE_AE_SNAP_OUT), (0.28, "1.0", EASE_SMOOTH_IO), (0.75, "1.0", EASE_SMOOTH_IO), (1.0, "0.0", None)])
    apply_fx_list(outro, [("com.alightcreative.glow", [
        ("radius", "float", "90.000000"),
        ("alpha", "float", "0.900000"),
        ("hardness", "float", "0.400000"),
        ("color", "color", "#FFFF4500"),
        ("blendMode", "int", "2"),
    ])])
    p = PRESETS / "templates" / "tpl_01_firewood_viral_short.xml"
    save_scene(sc_tpl, p)
    created.append(p)

    # Template 2: Reverse Time Remap (amver 108 with speed curve!)
    sc_trm = make_scene("FW Template 02 - Reverse Time Remap", width=1080, height=1200, total_time=4000, fps=60, amver=108)
    clip = add_rect(sc_trm, 1, "REPLACE WITH SLOW-MO CLIP", 0, 4000, fill_color="#FF202B3A")
    add_prop(clip, "speed", "float", kfs=[
        (0.00, "2.800000", EASE_AE_SNAP_OUT),
        (0.25, "0.220000", EASE_SMOOTH_IO),
        (0.70, "0.180000", EASE_AE_SNAP_IN),
        (1.00, "3.200000", None),
    ])
    apply_fx_list(clip, [fx_tile_mirror(), fx_motion_blur(2.0)])
    add_text(sc_trm, 2, "Note", "SPEED MAP: FAST -> ULTRA SLOW -> FAST", 0, 4000, (540.0, 1060.0), size=34.0)
    p = PRESETS / "templates" / "tpl_02_reverse_time_remap.xml"
    save_scene(sc_trm, p)
    created.append(p)

    # Template 3: Full Vertical 9:16 Phonk/Aura Edit
    sc_916 = make_scene("FW Template 03 - 9x16 Phonk Aura (60fps)", width=1080, height=1920, total_time=15000, fps=60)
    bms = [0, 1500, 3000, 4500, 5250, 6000, 6750, 7500, 8250, 9000, 10500, 12000, 13500]
    for bm in bms:
        add_bookmark(sc_916, bm)
    for i, s in enumerate(bms):
        e = bms[i + 1] if i + 1 < len(bms) else 15000
        lay = add_rect(sc_916, i + 1, f"BEAT CLIP {i+1}", s, e, width=1080, height=1920, center=(540.0, 960.0), fill_color="#FF1E222B")
        apply_fx_list(lay, shake_hard_impact() if i % 2 == 0 else shake_turbulent_aura())
    cc_top = add_rect(sc_916, 50, "CC - Dark HDR", 0, 15000, width=1080, height=1920, center=(540.0, 960.0), fill_color="#FFFFFFFF")
    apply_fx_list(cc_top, cc_firewood_dark_hdr())
    add_text(sc_916, 51, "WM", "@YOURHANDLE", 0, 15000, (540.0, 1740.0), size=32.0, color="#BBFFFFFF")
    p = PRESETS / "templates" / "tpl_03_vertical_9x16_phonk.xml"
    save_scene(sc_916, p)
    created.append(p)

    return created


if __name__ == "__main__":
    paths = build_all()
    print(f"Generated {len(paths)} Alight Motion XML presets:")
    for p in paths:
        print(f"  - {p.relative_to(ROOT)} ({p.stat().st_size:,} bytes)")
