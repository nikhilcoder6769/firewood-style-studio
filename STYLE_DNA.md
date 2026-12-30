# FireWood Edits × FicTic Editz — Reverse-Engineered Style DNA

Measured directly from public videos on **`@firewoodedits`** and **`@fictic_editz`** using FFmpeg scene-cut detection, EBU R128 loudness profiling, RGB/luminance statistics, and frame-by-frame visual inspection.

---

## 1. Side-by-Side Comparison: FireWood vs FicTic

| Metric | FireWood Edits (`Cm1E2uzSmKI`) | FicTic Editz (`88IAPKTMJAM` / `zicWOE9dorY`) |
|---|---|---|
| **Aspect Ratio** | `9:10` / `4:5` (`1080×1200@60fps`) | `9:10` / `4:5` (`1080×1200@60fps`) |
| **Luminance (`lum_mean`)** | `64.2` (deep, moody dark) | `81.1 – 88.8` (brighter glossy clarity) |
| **Contrast (`lum_std`)** | `64.9` | **`73.7 – 75.4`** (harder punchy contrast) |
| **Black Crush (`<15`)** | **`26.9%`** | `17.4 – 20.1%` |
| **Specular Pop (`>240`)** | `2.9%` | **`6.1%`** (glossy white bloom) |
| **Color Bias (`RGB`)** | Warm `(71.7, 61.0, 60.4)`, `sat=0.37` | Cool neutral `(79.5, 81.4, 84.4)` or chrome silver (`sat=0.14`) |
| **Signature Shakes** | Hard Impact (`oscillate3` + `swing2`), Turbulent Aura, AE Smooth Float | **Twitch Shake** (16.5Hz jitter + RGB split), **Microwave Rotation Zoom** (swirl + chromatic zoom blur) |
| **Signature Visual FX** | Exposure flash, dark HDR CC, velocity ramps | **Black Bars CC Jaws**, **Comic Book Halftone Pop**, **3D Space Particles (`starfield3`)** |
| **Mid-Video Watermark** | Expanding white glow bar → blue `BRAND` → lime/magenta `EDITS` loop | Chrome/metallic **letter-reveal** `BRAND` (`textprogress` + cool halo) |
| **Typography** | White top bar + red keyword + stacked `Anton` pre-drop words | White top bar + **gold italic dialogue subtitles** + giant bold masked punch words |
| **Outro Signature** | Fiery orange `Cinzel` **`3.1× → 1.0×` zoom-slam** + wipe over moving clip | **`MADE BY` + giant silver-white metallic `Anton`** over subtle drifting particles |

---

## 2. Preset Mapping to Verified Alight Motion Effect IDs

All 42 XML presets use **100% APK-verified IDs** validated against `schemas/scene.xsd`:
- **Motion safety:** Always starts with `com.alightcreative.effects.tile` (`mirror=1`)
- **Smooth AE velocity:** `cubicBezier 0.08 0.92 0.18 1.0` (snap-out), `0.82 0.0 0.92 0.08` (snap-in), `0.35 0.0 0.15 1.0` (AE speed-graph flow), `0.175 0.885 0.32 1.275` (bounce overshoot)
- **FicTic exclusives:** `com.alightcreative.effects.swirl4`, `com.alightcreative.effects.halftonedots`, `com.alightcreative.effects.edgeglow`, `com.alightcreative.effects.starfield3`, `com.alightcreative.effects.wavewarp2`, `com.alightcreative.effects.wipe2`
- **Adjustment layers:** `com.alightcreative.effects.lift` (`fill=0.0`) on full-canvas `.rect` layers above clips
