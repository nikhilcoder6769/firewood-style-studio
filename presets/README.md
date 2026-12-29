# Presets Import Guide (Alight Motion & Other Apps)

## Alight Motion (`.xml` files)
1. Copy the desired `.xml` file from `shakes/`, `transitions/`, `cc/`, `watermarks/`, or `templates/` to your phone.
2. Open **Alight Motion** → tap **+** → **Import Project** (or share the `.xml` file directly into Alight Motion).
3. To apply a **Shake** or **Transition** preset to your own clip:
   - Open the imported preset project → select the placeholder layer → **Effects** → **⋮** → **Copy Effects**.
   - Open your edit project → select your clip → **Effects** → **⋮** → **Paste Effects**.
4. To apply a **CC (Color Correction)** preset:
   - Copy the **CC Adjustment Layer** (`fillType="color"`, `lift` effect) from the imported CC project and paste it **above** all your video clips, stretching it across the edit duration.
5. Note on **Tiles**: Every shake/transition preset automatically includes `Tile (Mirror = ON)` at the top of the effect stack so edges never clip black!

## Node Video / CapCut / DaVinci Resolve / After Effects (`.cube` LUTs)
- All 6 color grades also ship as standard 33×33×33 3D LUTs inside `presets/luts/`.
- Import the `.cube` file directly into Node Video (**Color → LUT**), CapCut (**Adjust → LUT**), DaVinci Resolve, Premiere Pro, or After Effects (Lumetri Color).
