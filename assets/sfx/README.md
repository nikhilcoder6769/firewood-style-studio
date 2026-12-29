# SFX Library

Drop your own `.wav`/`.mp3` SFX (whooshes, bass hits, camera shutters, risers, sword slashes, glitch zaps) here.

Starter copyright-free SFX can be synthesized right on your phone (using FFmpeg + NumPy, zero downloads) via:

```bash
python3 scripts/organize_assets.py --generate-starter-pack
```

Generates:
- `sfx_sub_drop.wav` — Deep cinematic sub-bass drop (110Hz -> 32Hz)
- `sfx_impact_hit.wav` — Punchy drop hit / kick-slap for beat transitions
- `sfx_whoosh_fast.wav` — Filtered noise whip-pan transition whoosh
- `sfx_riser_2s.wav` — 2-second pre-drop tension riser
- `sfx_shutter_flash.wav` — Crisp camera-flash click for strobe frames
- `sfx_glitch_zap.wav` — Micro digital glitch burst
