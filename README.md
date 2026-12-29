# FireWood-Style Preset & Edit Studio

A complete, lightweight **mobile + GitHub + Google Colab GPU** studio for creating **Alight Motion XML presets**, **3D `.cube` LUTs**, **automated beat-synced edits**, and **16:9 YouTube preset showcase videos** modeled on [FireWood Edits](https://www.youtube.com/@firewoodedits) style DNA.

> Every single Alight Motion `.xml` preset uses **100% APK-verified effect IDs & property names** (sourced from `boiniArun2006/alight-motion-xml-schema`) and is **strictly validated against `schemas/scene.xsd`** in CI.

---

## What's Inside

| Category | Count | Files |
|---|---|---|
| **Alight Motion Shakes** | 7 XMLs | Hard Impact, AE Smooth Float, Turbulent Aura, Whip Snap Y, Micro Glitch, Pinch Bass Hit, **All-in-One Pack** |
| **Alight Motion Transitions** | 6 XMLs | AE Zoom In-Out, Whip Slide Left, Spin Swirl Drop, Pinch Warp Punch, White Strobe Flash, **All-in-One Pack** |
| **Alight Motion CC Grades** | 6 XMLs | Dark HDR (Signature), Teal & Orange Cinema, Glow Anime 4K, Moody B&W Aura, Nostalgia Warm Film, **All-in-One Pack** |
| **Alight Motion Watermarks** | 5 XMLs | Clean Minimal, Glowing Accent Bar, Fiery Outro Wordmark, Corner Pill Badge, **Worst-to-Best Showcase** |
| **Full Edit Templates** | 3 XMLs | Viral Short (`1080×1200@60fps`), Reverse Time Remap (`amver="108"` speed curve), 9×16 Phonk Aura |
| **Universal 3D LUTs** | 6 `.cube` | Matching 33×33×33 LUTs for **Node Video, CapCut, DaVinci Resolve, AE, Premiere & FFmpeg** |
| **Starter SFX & Overlays** | 10 files | Copyright-safe synthesized sub drop, impact hit, whoosh, riser, shutter, glitch + vignettes, flare & scanlines |

---

## Architecture (Phone vs GitHub vs Colab)

- **Phone (ultra-light, zero extra system installs):** Only uses `python3`, `numpy`, `Pillow`, `lxml`, and `ffmpeg`. Run preset generators, validators, audio slowed+reverb, beat detection, and quick 720p/1080p renders directly on Android/Termux.
- **GitHub + Actions:** Stores all scripts & presets cleanly. Every push regenerates & validates all 27 XMLs against `schemas/scene.xsd` and builds a downloadable `firewood-style-preset-pack.zip` artifact.
- **Google Colab (T4/L4 GPU):** Run [`colab/FireWood_Studio_Colab_GPU.ipynb`](colab/FireWood_Studio_Colab_GPU.ipynb) for heavy processing — optional Real-ESRGAN ("Topaz-style" upscaling), RIFE optical-flow slow-mo (Twixtor), Librosa beat tracking, and fast `1080p60` rendering.

---

## Quickstart (Phone / Local)

```bash
# 1. Regenerate & strictly validate all 27 Alight Motion XML presets
python3 scripts/generate_am_presets.py
python3 scripts/validate_presets.py

# 2. Generate all 6 universal .cube 3D LUTs
python3 scripts/generate_luts.py

# 3. Synthesize copyright-free starter SFX & overlays
python3 scripts/organize_assets.py --generate-starter-pack

# 4. Make slowed + reverb audio & detect BPM / beats / main drop
python3 scripts/audio_fx.py slowed-reverb song.mp3 out_master.wav --speed 0.85 --bass 4.5
python3 scripts/audio_fx.py detect-beats out_master.wav --out beats.json

# 5. Render a FireWood-style Short edit
python3 scripts/render_edit.py \
  --clips clip1.mp4 clip2.mp4 \
  --audio out_master.wav \
  --beats beats.json \
  --lut cc_01_firewood_dark_hdr.cube \
  --caption "Before vs After Locking In" --accent "Locking In" \
  --brand "YOURNAME" \
  --out output/my_edit.mp4

# 6. Render a 16:9 YouTube CC Pack Showcase video
python3 scripts/render_showcase.py \
  --clip clip1.mp4 \
  --audio out_master.wav \
  --out output/cc_showcase.mp4
```

## Importing into Alight Motion
See [`presets/README.md`](presets/README.md) for step-by-step instructions on importing XMLs, copying effect stacks onto clips, and using CC adjustment layers.

## Style Reference
See [`STYLE_DNA.md`](STYLE_DNA.md) for the exact reverse-engineered pacing, color, audio, typography, and showcase metrics.
