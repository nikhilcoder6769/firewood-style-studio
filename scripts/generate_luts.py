#!/usr/bin/env python3
"""
Generate standard 33x33x33 .cube 3D LUTs matching every FireWood CC preset.
Compatible with Node Video, CapCut, DaVinci Resolve, After Effects,
Premiere Pro, and FFmpeg (lut3d filter).
"""

from __future__ import annotations
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LUT_DIR = ROOT / "presets" / "luts"


def _apply_s_curve(x: np.ndarray, contrast: float) -> np.ndarray:
    """Smooth filmic S-curve centered at 0.5."""
    k = 1.0 + contrast
    # blend linear with sigmoid-like smoothstep power curve
    c = np.clip(x, 0.0, 1.0)
    sc = np.where(c < 0.5, 0.5 * np.power(2.0 * c, k), 1.0 - 0.5 * np.power(2.0 * (1.0 - c), k))
    return np.clip(sc, 0.0, 1.0)


def _exposure_gamma_offset(rgb: np.ndarray, exposure: float, gamma: float, offset: float) -> np.ndarray:
    x = rgb * (2.0 ** exposure) + offset
    x = np.clip(x, 0.0, 1.0)
    return np.power(x, 1.0 / max(gamma, 0.1))


def _saturation(rgb: np.ndarray, sat: float, vib: float = 1.0) -> np.ndarray:
    lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])[..., None]
    out = lum + (rgb - lum) * (1.0 + sat)
    # Vibrance boosts less-saturated colors more gently
    mx = np.max(out, axis=-1, keepdims=True)
    mn = np.min(out, axis=-1, keepdims=True)
    cur_sat = mx - mn
    boost = (vib - 1.0) * (1.0 - cur_sat)
    out = lum + (out - lum) * (1.0 + boost)
    return np.clip(out, 0.0, 1.0)


def _balance(rgb: np.ndarray, low: tuple, mid: tuple, high: tuple) -> np.ndarray:
    lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])[..., None]
    w_low = np.clip(1.0 - lum * 2.0, 0.0, 1.0) ** 1.3
    w_high = np.clip((lum - 0.5) * 2.0, 0.0, 1.0) ** 1.3
    w_mid = np.clip(1.0 - w_low - w_high, 0.0, 1.0)
    out = rgb + w_low * np.array(low) + w_mid * np.array(mid) + w_high * np.array(high)
    return np.clip(out, 0.0, 1.0)


def grade_dark_hdr(rgb: np.ndarray) -> np.ndarray:
    x = _exposure_gamma_offset(rgb, exposure=-0.10, gamma=0.84, offset=-0.042)
    x = _apply_s_curve(x, contrast=0.45)
    x = _balance(x, low=(-0.03, 0.00, 0.035), mid=(0.025, -0.008, -0.01), high=(0.045, 0.00, -0.03))
    x = _saturation(x, sat=0.06, vib=1.28)
    return x


def grade_teal_orange(rgb: np.ndarray) -> np.ndarray:
    x = _exposure_gamma_offset(rgb, exposure=-0.05, gamma=0.92, offset=-0.02)
    x = _apply_s_curve(x, contrast=0.30)
    x = _balance(x, low=(-0.09, 0.015, 0.09), mid=(0.02, -0.01, 0.005), high=(0.10, 0.015, -0.085))
    x = _saturation(x, sat=0.14, vib=1.30)
    return x


def grade_glow_anime(rgb: np.ndarray) -> np.ndarray:
    x = _exposure_gamma_offset(rgb, exposure=0.04, gamma=0.98, offset=0.0)
    x = _apply_s_curve(x, contrast=0.28)
    x = _balance(x, low=(-0.02, -0.005, 0.03), mid=(0.01, 0.00, 0.015), high=(0.02, 0.02, 0.04))
    x = _saturation(x, sat=0.22, vib=1.42)
    return x


def grade_moody_bw(rgb: np.ndarray) -> np.ndarray:
    x = _exposure_gamma_offset(rgb, exposure=-0.08, gamma=0.82, offset=-0.05)
    x = _saturation(x, sat=-1.0, vib=1.0)
    x = _apply_s_curve(x, contrast=0.68)
    return x


def grade_nostalgia_warm(rgb: np.ndarray) -> np.ndarray:
    x = _exposure_gamma_offset(rgb, exposure=0.04, gamma=1.06, offset=0.028)
    x = _apply_s_curve(x, contrast=0.12)
    x = _balance(x, low=(0.03, 0.008, -0.045), mid=(0.045, 0.005, -0.055), high=(0.03, 0.01, -0.035))
    x = _saturation(x, sat=-0.12, vib=1.14)
    return np.clip(x * 0.94 + 0.03, 0.0, 1.0)  # lifted film blacks


def grade_cold_cyber(rgb: np.ndarray) -> np.ndarray:
    x = _exposure_gamma_offset(rgb, exposure=-0.06, gamma=0.88, offset=-0.03)
    x = _apply_s_curve(x, contrast=0.40)
    x = _balance(x, low=(-0.05, 0.005, 0.085), mid=(-0.02, 0.01, 0.05), high=(-0.01, 0.025, 0.06))
    x = _saturation(x, sat=0.10, vib=1.35)
    return x


def grade_fictic_glossy_cool(rgb: np.ndarray) -> np.ndarray:
    """Matched to FicTic Editz zicWOE9dorY (lum=81.1, std=75.4, crisp white speculars)."""
    x = _exposure_gamma_offset(rgb, exposure=0.06, gamma=0.90, offset=-0.025)
    x = _apply_s_curve(x, contrast=0.52)
    x = _balance(x, low=(-0.03, 0.005, 0.045), mid=(-0.01, 0.0, 0.02), high=(0.005, 0.01, 0.025))
    x = _saturation(x, sat=0.14, vib=1.30)
    return x


def grade_fictic_metallic_silver(rgb: np.ndarray) -> np.ndarray:
    """Matched to FicTic Editz 88IAPKTMJAM (sat=0.14, std=73.7 — crisp chrome silver)."""
    x = _exposure_gamma_offset(rgb, exposure=0.08, gamma=0.86, offset=-0.032)
    x = _saturation(x, sat=-0.78, vib=0.75)
    x = _apply_s_curve(x, contrast=0.58)
    x = _balance(x, low=(-0.01, 0.0, 0.02), mid=(0.0, 0.005, 0.015), high=(0.01, 0.015, 0.025))
    return x


def grade_hybrid_fw_ft(rgb: np.ndarray) -> np.ndarray:
    """Hybrid FireWood crushed blacks + FicTic glossy crisp highlights."""
    x = _exposure_gamma_offset(rgb, exposure=-0.04, gamma=0.86, offset=-0.040)
    x = _apply_s_curve(x, contrast=0.56)
    x = _balance(x, low=(-0.025, 0.0, 0.035), mid=(0.01, 0.0, 0.01), high=(0.025, 0.012, 0.005))
    x = _saturation(x, sat=0.12, vib=1.34)
    return x


def write_cube(path: Path, title: str, fn, size: int = 33) -> None:
    vals = np.linspace(0.0, 1.0, size, dtype=np.float32)
    # Standard .cube order: R varies fastest, then G, then B
    b, g, r = np.meshgrid(vals, vals, vals, indexing="ij")
    grid = np.stack([r, g, b], axis=-1).reshape(-1, 3)
    out = fn(grid)

    lines = [
        f'TITLE "{title}"',
        f"LUT_3D_SIZE {size}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
        "",
    ]
    lines.extend(f"{row[0]:.6f} {row[1]:.6f} {row[2]:.6f}" for row in out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    luts = [
        ("cc_01_firewood_dark_hdr.cube", "FireWood Dark HDR", grade_dark_hdr),
        ("cc_02_teal_orange_cinema.cube", "Teal and Orange Cinema", grade_teal_orange),
        ("cc_03_glow_anime_4k.cube", "Glow Anime 4K", grade_glow_anime),
        ("cc_04_moody_bw_aura.cube", "Moody BW Aura", grade_moody_bw),
        ("cc_05_nostalgia_warm_film.cube", "Nostalgia Warm Film", grade_nostalgia_warm),
        ("cc_06_cold_cyber_night.cube", "Cold Cyber Night", grade_cold_cyber),
        ("cc_07_fictic_glossy_cool_4k.cube", "FicTic Glossy Cool 4K", grade_fictic_glossy_cool),
        ("cc_08_fictic_metallic_silver.cube", "FicTic Metallic Silver", grade_fictic_metallic_silver),
        ("cc_09_hybrid_firewood_x_fictic.cube", "Hybrid FireWood x FicTic HDR", grade_hybrid_fw_ft),
    ]
    for fname, title, fn in luts:
        out = LUT_DIR / fname
        write_cube(out, title, fn)
        print(f"Generated {out.relative_to(ROOT)} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
