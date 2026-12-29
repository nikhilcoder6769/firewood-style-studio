#!/usr/bin/env python3
"""
Synthesize a lightweight, copyright-free starter pack of SFX & Overlays
and index everything under assets/ into assets/manifest.json.
Uses only NumPy + Pillow + FFmpeg (no downloads needed).
"""

from __future__ import annotations
import argparse
import json
import subprocess
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SFX = ASSETS / "sfx"
OV = ASSETS / "overlays"
SR = 44100


def _write_wav(path: Path, samples: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    s = np.clip(samples, -1.0, 1.0)
    pcm = (s * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def generate_sfx() -> list[Path]:
    out = []
    # 1. Deep cinematic sub drop (110Hz -> 30Hz)
    t = np.linspace(0, 1.4, int(SR * 1.4), endpoint=False)
    freq = 110.0 * np.exp(-2.8 * t) + 28.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-2.2 * t) * 0.92
    p = SFX / "sfx_sub_drop.wav"
    _write_wav(p, np.tanh(sub * 1.35))
    out.append(p)

    # 2. Punchy beat impact hit
    t = np.linspace(0, 0.55, int(SR * 0.55), endpoint=False)
    f = 165.0 * np.exp(-16.0 * t) + 42.0
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-7.5 * t)
    rng = np.random.default_rng(7)
    snap = rng.normal(0, 1, len(t)) * np.exp(-42.0 * t) * 0.55
    p = SFX / "sfx_impact_hit.wav"
    _write_wav(p, np.tanh((body + snap) * 1.5))
    out.append(p)

    # 3. Fast whip whoosh
    t = np.linspace(0, 0.45, int(SR * 0.45), endpoint=False)
    noise = rng.normal(0, 1, len(t))
    # Simple moving-average smoothing modulated for airy sweep
    env = np.sin(np.pi * t / 0.45) ** 2.2
    smooth = np.convolve(noise, np.ones(14) / 14, mode="same")
    p = SFX / "sfx_whoosh_fast.wav"
    _write_wav(p, smooth * env * 1.9)
    out.append(p)

    # 4. 2-second tension riser
    t = np.linspace(0, 2.0, int(SR * 2.0), endpoint=False)
    fr = 90.0 + 420.0 * (t / 2.0) ** 2.4
    tone = np.sin(2 * np.pi * np.cumsum(fr) / SR) * 0.45
    hiss = np.convolve(rng.normal(0, 1, len(t)), np.ones(6) / 6, mode="same") * 0.35
    env = (t / 2.0) ** 2.0
    p = SFX / "sfx_riser_2s.wav"
    _write_wav(p, (tone + hiss) * env)
    out.append(p)

    # 5. Crisp camera flash shutter
    t = np.linspace(0, 0.14, int(SR * 0.14), endpoint=False)
    click1 = rng.normal(0, 1, len(t)) * np.exp(-90.0 * t)
    click2 = rng.normal(0, 1, len(t)) * np.exp(-110.0 * np.maximum(0.0, t - 0.045)) * (t > 0.045)
    p = SFX / "sfx_shutter_flash.wav"
    _write_wav(p, (click1 + 0.7 * click2) * 0.9)
    out.append(p)

    # 6. Micro glitch zap
    t = np.linspace(0, 0.22, int(SR * 0.22), endpoint=False)
    sq = np.sign(np.sin(2 * np.pi * (420 + 900 * np.sin(2 * np.pi * 24 * t)) * t))
    p = SFX / "sfx_glitch_zap.wav"
    _write_wav(p, sq * np.exp(-12.0 * t) * 0.5)
    out.append(p)

    return out


def generate_overlays() -> list[Path]:
    OV.mkdir(parents=True, exist_ok=True)
    out = []
    w, h = 1080, 1200

    # Soft & Hard Vignette PNGs
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (xx - w / 2) / (w / 2)
    dy = (yy - h / 2) / (h / 2)
    r = np.sqrt(dx * dx + dy * dy)
    for name, inner, outer, max_a in [
        ("vignette_soft.png", 0.55, 1.38, 175),
        ("vignette_hard.png", 0.42, 1.18, 228),
    ]:
        alpha = np.clip((r - inner) / (outer - inner), 0.0, 1.0) ** 1.6 * max_a
        rgba = np.zeros((h, w, 4), dtype=np.uint8)
        rgba[..., 3] = alpha.astype(np.uint8)
        p = OV / name
        Image.fromarray(rgba, "RGBA").save(p)
        out.append(p)

    # Warm orange-white lens flare glow PNG
    flare = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(flare)
    d.ellipse([(w // 2 - 220, h // 2 - 220), (w // 2 + 220, h // 2 + 220)], fill=(255, 160, 75, 140))
    d.rectangle([(0, h // 2 - 14), (w, h // 2 + 14)], fill=(255, 225, 180, 110))
    flare = flare.filter(ImageFilter.GaussianBlur(radius=48))
    p = OV / "glow_flare_screen.png"
    flare.save(p)
    out.append(p)

    # Subtle CRT scanlines PNG
    sc = np.zeros((h, w, 4), dtype=np.uint8)
    sc[::4, :, 3] = 48
    p = OV / "scanlines.png"
    Image.fromarray(sc, "RGBA").save(p)
    out.append(p)

    return out


def build_manifest() -> Path:
    manifest = {}
    for folder in ("sfx", "overlays", "fonts"):
        d = ASSETS / folder
        files = sorted(
            str(p.relative_to(ROOT))
            for p in d.rglob("*")
            if p.is_file() and p.name != "README.md"
        )
        manifest[folder] = files
    out = ASSETS / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--generate-starter-pack", action="store_true")
    args = ap.parse_args()
    if args.generate_starter_pack:
        sfx = generate_sfx()
        ov = generate_overlays()
        print(f"Generated {len(sfx)} SFX + {len(ov)} overlays.")
    m = build_manifest()
    print(f"Indexed assets -> {m.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
