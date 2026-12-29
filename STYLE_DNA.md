# FireWood Edits — Reverse-Engineered Style DNA

Measured directly from `@firewoodedits` public videos using FFmpeg scene-cut detection, EBU R128 loudness profiling, RGB histogram analysis, and frame-by-frame visual inspection.

---

## 1. Viral Short Edit DNA (`Cm1E2uzSmKI` — Iron Man × Spider-Man)

| Metric | Measured Value | How Our Presets Replicate It |
|---|---|---|
| **Aspect Ratio** | ~`9:10` / `4:5` (`360×400` in 480p → `1080×1200` master) | Default canvas `1080×1200` @ `60fps` |
| **Duration** | `21.66s` | `tpl_01_firewood_viral_short.xml` (`20s`) |
| **Cut Count & Pacing** | **20 cuts** · avg `0.94s` · median `0.85s` · micro-strobe hits `0.03s` | Rapid pre-drop (~1.0s) → drop (`0.55–0.90s`) + strobe micro-cuts |
| **Structure** | **Pre-drop** (`0–7.9s`) → **Silhouette Flash Drop** (`7.9s`) → **Outro Brand Card** (`18.2–21.6s`) | Bookmark-mapped timeline + separate pre-drop/drop stacks |
| **Luminance & Contrast** | `lum_mean = 64.2`, `lum_std = 64.9`, **26.9% crushed black (`<15`)**, `2.9%` specular white (`>240`) | `cc_01_firewood_dark_hdr.xml` & `.cube` LUT |
| **Color Bias** | `sat_mean = 0.37`, warm mid-highs `RGB = (71.7, 61.0, 60.4)` | Controlled saturation + warm highlight balance + cool deep shadows |
| **Audio Master** | Peak `+1.0 dBFS`, `LRA = 7.3 LU` (loud slowed + reverb phonk) | `scripts/audio_fx.py slowed-reverb` (bass boost + reverb + limiter) |
| **Header Bar** | Clean white top bar (~9% height), bold italic black text + **red accent keyword** | Built into both `tpl_01` XML and `scripts/render_edit.py` |
| **Pre-Drop Text** | Condensed white stacked kinetic words (left-offset, dark drop shadow) | `Anton` stacked kinetic layer |
| **Signature Watermark** | Glowing horizontal bar + spaced uppercase label during clips; fiery orange wide-tracked glowing wordmark fading to black on outro | `wm_02_glow_bar_signature.xml` & `wm_03_fiery_outro_wordmark.xml` |

---

## 2. Preset / CC Pack Showcase DNA (`ywLZ1lT0p0E` — Special CC Pack)

| Metric | Measured Value | How `scripts/render_showcase.py` Replicates It |
|---|---|---|
| **Aspect Ratio** | `16:9` widescreen (`1920×1080` or `1280×720`) | Configurable (`--width`/`--height`) |
| **Showcase Slot Length** | **~5.0 seconds per preset** (`29.93 → 34.87 → 40.07 → 45.23 → 50.4s`) | `2.0s NO COLOR CORRECTION` → `3.0s WITH COLOR CORRECTION` |
| **Layout** | Blurred ambient video backdrop + crisp white-bordered centered clip card(s) | Automated FFmpeg `split` + `boxblur` + centered card border |
| **Typography** | Bold white all-caps with **colorful rainbow first letters** + hard drop shadow | `_draw_firewood_text()` in `render_showcase.py` |
| **Flow** | Intro (`PREVIEW`) → Before/After pairs → Outro (`THANKS FOR WATCHING`) | Built-in intro + auto-titled LUT slots + outro |

---

## 3. Core Alight Motion Effect Stack Patterns (Verified APK IDs)

- **Always start motion stacks with** `com.alightcreative.effects.tile` (`mirror = 1`) so shakes/zooms never show black borders.
- **AE-style smooth velocity:** `cubicBezier 0.08 0.92 0.18 1.0` (snap-out) and `cubicBezier 0.82 0.0 0.92 0.08` (snap-in).
- **Motion blur finish:** `com.alightcreative.effects.motionblur4` (`tune = 1.5–2.5`).
- **Adjustment layer CC:** `com.alightcreative.effects.lift` (`fill = 0.0`) on a full-canvas `.rect` layer above all clips.
