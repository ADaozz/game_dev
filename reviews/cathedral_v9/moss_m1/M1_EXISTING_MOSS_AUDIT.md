# Gate M1 — Existing Cathedral Moss Assets, Shader & Placement Audit

> Baseline audited: `feat/cathedral-v9-art-overhaul` branched from `f4d6e82be1c872ce3157e59c5a3c9828acf71347`.
> Local WSL Codex `imagegen` skill verified at `/home/neo/.codex/skills/.system/imagegen/SKILL.md` (built-in `image_gen` default mode with native alpha preservation).

---

## 1. Existing V6 Moss Texture Asset Audit (`game/assets/textures/cathedral_v6/v6_moss_*_rgba.png`)

Visual inspection (all 8 RGBA sprites read directly) + quantitative RGBA analysis:

| Asset | Resolution | Opaque Coverage | Semi-Alpha Fringe (`0<a<255`) | Transparent-Pixel RGB Mean | Visual & Craft Diagnosis |
|---|---:|---:|---:|---:|---|
| `v6_moss_01_clump_large_rgba.png` | `190×192` | `46.6%` | `1.26%` | `54.5` | **REJECT**: Looks like a downsampled painterly bush with palmate/maple/fern leaves, soft gradients & baked internal shadows. |
| `v6_moss_02_clump_medium_rgba.png` | `160×136` | `32.5%` | `1.93%` | `66.0` | **REJECT**: Branching vine arms with leafy tips, soft airbrushed depth shading, zero deliberate pixel clusters. |
| `v6_moss_03_wall_base_rgba.png` | `192×106` | `39.4%` | `1.56%` | `61.5` | **REJECT**: Shrub/weed silhouette with climbing vine shoots and painted foliage clumps. |
| `v6_moss_04_pier_plinth_rgba.png` | `160×154` | `38.8%` | `1.08%` | `52.7` | **REJECT**: Hanging leafy shrub cluster with baked overhead highlights and soft shadow cavity. |
| `v6_moss_05_seam_horiz_rgba.png` | `160×53` | `34.6%` | `2.37%` | **`152.6` (BRIGHT HALO RISK)** | **REJECT**: Dripping stalactite vine fringe; bright grey RGB in transparent pixels creates pale halos under mipmapping! |
| `v6_moss_06_seam_corner_rgba.png` | `160×154` | `20.9%` | `1.31%` | **`179.2` (BRIGHT HALO RISK)** | **REJECT**: Woody vine L-branch with hanging foliage tendrils + severe light-grey transparent RGB bleed. |
| `v6_moss_07_vertical_sill_rgba.png` | `128×224` | `31.4%` | `1.60%` | **`173.6` (BRIGHT HALO RISK)** | **REJECT**: Weeping hanging ivy curtain with distinct maple-like leaves at top + light transparent RGB bleed. |
| `v6_moss_08_vertical_corner_rgba.png` | `89×224` | `35.1%` | `2.39%` | **`154.5` (BRIGHT HALO RISK)** | **REJECT**: Vertical branching vine with hanging leaves + fuzzy alpha + light transparent RGB bleed. |

### Root Artistic & Technical Failure Modes in V6 Moss Assets
1. **Wrong Botanical Silhouette**: Every asset depicts branching leafy shrubs, fern fronds, or weeping vines rather than tight, low-profile, velvety limestone moss clusters.
2. **Medium Clash with 128px Knight**: Smooth painterly gradients, soft anti-aliased edges (`1.1%–2.4%` semi-alpha), and baked directional/AO shading clash directly with the Knight's crisp handcrafted pixel clusters.
3. **Mipmap Alpha-Bleed Contamination**: Four assets (`05..08`) store RGB `152–179` inside `alpha=0` pixels, causing bright halos around cutouts when sampled with `NEAREST_MIPMAP_ANISO`.
4. **Inconsistent Native Pixel Density**: Textures vary wildly (`89px` to `192px`) and are arbitrarily stretched onto `1.1m–4.4m` quads (`~20 px/m` to `~75 px/m`), destroying world-space pixel consistency.

---

## 2. Existing Shader Audit (`game/shaders/hd2d_v6_moss_decal.gdshader`)

| Line | Current Code | Defect | Gate M1 Fix |
|---:|---|---|---|
| 46 | `vec3 emis = alb * 0.04;` | **Unnatural dark-area self-glow**: Moss emits 4% unlit albedo even inside pitch-dark shadow pockets! | Set `EMISSION = vec3(0.0)` in lit mode (only optional subtle aerial depth attenuation at far apse if enabled, never unlit albedo glow). |
| 13 / 31 | `alpha_scissor = 0.42` + un-dilated RGB | Erode/devours thin 1–2px micro pixel clusters at mid/far mip levels and bleeds background color into silhouettes. | Perform **RGB edge-color dilation (bleed fill)** into `alpha=0` pixels during asset bake + use calibrated `alpha_scissor = 0.35` with mipmap alpha-coverage preservation (`alpha_boost` per mip or crisp native texels). |
| 14 / 21 | `surface_offset_m = 0.025` | `2.5 cm` physical offset causes visible floating shadows / detachment on oblique pier plinths and floor seams. | Reduce to calibrated `0.006m–0.010m` (surface-type dependent) + subtle depth bias / clean flush projection with zero Z-fighting. |
| 53 / 55 | `ROUGHNESS = 0.90; SPECULAR = 0.08;` | Slightly too glossy against matte limestone under strong directional beams. | Matte organic velvet response: `ROUGHNESS = 0.95`, `METALLIC = 0.0`, `SPECULAR = 0.03`. |

---

## 3. Existing Placement Logic Audit (`game/scripts/adapters/cathedral_v7_1_sanctuary.gd`)

Inspected `_build_three_class_vegetation()` (lines 555–655) and `_spawn_moss_patch()` (lines 520–533):
1. **Oversized 3m–4.4m Isolated Blobs**: Rear apse walls place `Vector2(3.15, 2.75)`, `Vector2(3.45, 3.20)`, `Vector2(3.05, 4.35)`, and `Vector2(4.40, 2.25)` single stretched quads directly onto clean intact masonry — violating the `2.0m` max single-colony limit and creating giant pasted-on green splotches.
2. **Mechanical Left–Right Mirroring**: Almost every patch is mirrored across `X=0` with `flip_x = true`:
   - `(-7.45, 5.15)` ↔ `(+7.25, 4.95)`
   - `(-13.65, 5.85)` ↔ `(+13.30, 5.65)`
   - `(-13.10, 1.05)` ↔ `(+12.60, 1.02)`
   - Pier plinths at `(-14.24, Z)` ↔ `(+14.24, Z)` with mirrored `±45°/±90°` angles.
3. **Reuse of Wall Textures on Floors & Plinths**: `moss_01_clump_large`, `moss_02_clump_medium`, `moss_03_wall_base`, and `moss_05_seam_horiz` are reused identically across rear apse walls, pier plinths, and flat floor decals (`Vector3(-90, angle, 0)`), ignoring surface-specific growth morphology.
4. **No Moisture / Semantic Causality**: Positions are hardcoded coordinate lists without moisture zones, runoff traces, architectural cavities, traffic penalties, or configurable seeds / artist overrides.

---

## 4. Gate M1 Replacement Architecture Summary

1. **7 Dedicated Asset Categories × 3 Independent RGBA Masters (= 21 handcrafted pixel-art assets)** via WSL Codex CLI (`gpt-5.6-sol` + built-in `image_gen`): `micro_moss`, `seam_moss`, `surface_colony`, `wall_base_moss`, `corner_moss`, `plinth_moss`, `floor_carpet_moss`.
2. **Strict 3-Class Separation Preserved**: `Env_Moss_StoneColonies`, `Env_Ivy_HangingVines`, `Env_Ground_Vegetation`.
3. **Deterministic Procedural Architecture (`game/scripts/v9/`)**:
   - `MossDomainModel` (11 semantic anchors, exact normalized `GrowthSuitability` & `GrowthWeight` equations, P0–P3 zoning, asymmetric moisture profiles, JSON serialization, manual add/exclude/lock/delete/regen).
   - `MossProceduralGenerator` (4-tier multi-scale colony spawning `0.08–0.25m`, `0.25–0.60m`, `0.60–1.20m`, `1.20–2.00m`, surface-constrained orientation, zero left–right mirroring, debug heatmap & semantic anchor overlay).
   - `v9_moss_decal.gdshader` (matte non-metallic, zero dark-area emission, bleed-free mipmap alpha, clean surface adherence).
4. **Three Structurally Distinct Experimental Layouts** in isolated lab scene: Candidate A (Restrained), **Candidate B (Moisture-Driven Abandoned — PRIORITY)**, Candidate C (Nature Reclaiming).
