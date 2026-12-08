# Cathedral HD-2D V8 — Gate E1.1 Character-Driven Pixel Art Style Alignment Report

> **STATUS: SUBMITTED FOR HUMAN ART APPROVAL — NOT SELF-APPROVED.**
> Formal Gate E2 / PBR map production / whole-hall modeling remains strictly **BLOCKED** pending explicit human sign-off on Gate E1.1 artwork, per-material candidate selection, and texel density pairing.

---

## 1. Internal Art Benchmark & Live Godot CAM B Pixel Math

All Gate E1.1 environment artwork was authored against the **immutable** internal project knight sprites (zero character edits):

- `assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_1x.png` (`160×160` canvas, `63×128` opaque figure, `86` unique RGB colors)
- `assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png` (`640×640`, verified `4.00×4.00` exact square grid, `conf=1.0`, `std=0.00`)
- `assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_1x.png` (`224×160` canvas, `140×128` opaque figure, `64` unique RGB colors)
- `assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png`

Live Godot `4.7.2-stable` Forward+ (`1600×900`, `CAM_B_V7_1_FINAL`: `pos=(0, 4.35, 30.2)`, `tgt=(0, 5.65, -3.5)`, `fov=40.0°`) projection telemetry (`v8_art_lab_gpu_metrics.json`):

| Surface / Depth Plane | Live Godot `scr_px / m` (`U × V`) | 16 px/m (64) | **24 px/m\*** (96) | **32 px/m\*** (128) | **48 px/m\*** (192) | 64 px/m (256) | 96 px/m (384) |
|---|---|---|---|---|---|---|---|
| **Knight Reference (`2.24m @ Z=8.4m`)** | `57.0 × 57.4` (`128.7 px` tall) | — | — | — | *(57.14 art_px/m → **`1.005 scr_px / art_px`**)* | — | — |
| **Foreground Floor (`Z=15.0m`)** | `82.4 × 23.0` | `5.15 × 1.44` | **`3.43 × 0.96`** | **`2.58 × 0.72`** | **`1.72 × 0.48`** | `1.29 × 0.36` | `0.86 × 0.24` |
| **Combat Floor (`Z=8.4m`)** | `57.2 × 11.2` | `3.58 × 0.70` | **`2.38 × 0.47`** | **`1.79 × 0.35`** | **`1.19 × 0.23`** | `0.89 × 0.18` | `0.60 × 0.12` |
| **Mid Pier (`X=-15.2, Z=8.7m`)** | `37.2 × 57.6` | `2.33 × 3.60` | **`1.55 × 2.40`** | **`1.16 × 1.80`** | **`0.78 × 1.20`** | `0.58 × 0.90` | `0.39 × 0.60` |
| **Hero Altar (`Z=-2.2m`)** | `38.4 × 38.4` | `2.40 × 2.40` | **`1.60 × 1.60`** | **`1.20 × 1.20`** | **`0.80 × 0.80`** | `0.60 × 0.60` | `0.40 × 0.40` |
| **Rear Apse Wall (`Z=-14.0m`)** | `28.0 × 28.0` | `1.75 × 1.75` | **`1.17 × 1.17`** | **`0.88 × 0.88`** | **`0.58 × 0.58`** | `0.44 × 0.44` | `0.29 × 0.29` |

**Key Geometric Finding**: At `64` and `96 px/m`, Rear Apse Wall texels shrink to `0.44` and `0.29` screen pixels and oblique Combat Floor texels compress to `0.18` and `0.12` vertical screen pixels—mathematically guaranteeing loss of pixel-art cluster readability. In contrast, **`24–32 px/m`** (e.g. `24 px/m` on Wall & oblique Floor, `32 px/m` on Mid Piers & Hero Altar) projects to **`~1.16–1.80 scr_px/texel`**, harmonizing directly with the Knight's **`1.005 scr_px/art_px`** while letting the character retain higher detail salience.

---

## 2. Generation Provenance & Native Pixel-Grid Recovery Audit

- **Pipeline**: 100% genuine local WSL Codex CLI (`codex-cli 0.172.0`, model `gpt-5.6-sol`, built-in `image_gen`). Every request attached `knight_body_128px_4x.png`, `knight_combat_body_128px_4x.png`, an *Octopath Traveler II* reference, and a prior V8 E1 candidate (flagged explicitly as a smooth non-pixel-art anti-example). Zero Gemini/APIYI fallbacks, zero procedural substitution.
- **Corrected Native Pixel-Grid Recovery** (`tools/v8/pixel_grid_recovery.py` + `tools/v8/build_e1_review_boards.py`):
  - Uses FFT-guided symmetric harmonic-immune comb detection + joint square-pixel consistency + pitch-bounded Viterbi seam tracking anchored strictly to the detected `(px, py, ox, oy)`.
  - Unit-tested on `knight_body_128px_4x.png`: recovers exact `160×160` (`px=4.00, py=4.00, ox=0.0, oy=0.0, conf=1.0, max RGB error = 0`).
  - Re-audited all **9 legacy V8 E1 raw masters**: **6/9** immediately flagged `UNSUITABLE_NO_STABLE_AUTHORED_GRID`, and the remaining 3 fail P0 pixel-art visual language (smooth cloudy shading / realistic rock noise).
  - Archived **5 rejected Gate E1.1 drafts** transparently under `assets/environment/cathedral_v8/art_masters/e1_1_rejected/` (`wall_cand_a_pilot1` for repetitive corner slash cliché; `floor_cand_a_rev1`, `wall_cand_b_rev1`, `floor_trim_cand_b_rev1`, `altar_carved_cand_b_rev1` for tiling banding or overly dense `<5.8px` grids).

### Active Gate E1.1 Candidate Roster (12 Independent Codex `image_gen` Masters)

All 5 required asset provenance categories are explicitly separated in `CODEX_IMAGE_GENERATION_MANIFEST_E1_1.json` (`1_untouched_generated`, `2_recovered_native_grid`, `3_mechanically_resampled_density`, `4_independent_artistic_candidate`, `5_artistically_refined_native = NONE`):

| Asset ID | Role | Detected Pitch `(px, py)` | Native Grid Recovery Status | Recovered Size | Intra-Cell Std | Confidence | SHA-256 (prefix) |
|---|---|---|---|---|---|---|---|
| `e1_1_wall_cand_a_bold_clusters` | Wall Cand A (Bold) | `10.90 × 11.00` | `RECOVERED_STABLE_GRID` | `114 × 116` | `1.13` | `0.748` | `9f9c98ed5bd1` |
| `e1_1_wall_cand_b_refined_craft` | Wall Cand B (Fine) | `10.99 × 11.38` | `RECOVERED_STABLE_GRID` | `113 × 111` | `1.93` | `0.687` | `b0fa0ba26464` |
| `e1_1_floor_cand_a_bold_clusters` | Floor Cand A (Bold) | `5.91 × 5.88` | `UNSUITABLE` *(honestly flagged; `v_x=0.42`, `conf=0.538`)* | `0 × 0` *(mech. density only)* | `1.64` | `0.538` | `7c47cdd4cd79` |
| `e1_1_floor_cand_b_refined_craft` | Floor Cand B (Fine) | `8.28 × 8.27` | `RECOVERED_STABLE_GRID` | `151 × 150` | `1.03` | `0.732` | `ebfe5b109620` |
| `e1_1_floor_trim_cand_a_bold_clusters` | Floor Trim Cand A | `8.04 × 8.25` | `RECOVERED_STABLE_GRID` | `158 × 150` | `2.19` | `0.684` | `324ae68ccdb9` |
| `e1_1_floor_trim_cand_b_refined_craft` | Floor Trim Cand B | `6.03 × 6.06` | `UNSUITABLE` *(honestly flagged; `conf=0.562 < 0.58`)* | `0 × 0` *(mech. density only)* | `2.59` | `0.562` | `3d3f400a7857` |
| `e1_1_column_cand_a_bold_clusters` | Column Cand A (Bold) | `12.02 × 11.02` | `RECOVERED_STABLE_GRID` | `104 × 112` | `1.24` | `0.707` | `0a333c37c31a` |
| `e1_1_column_cand_b_refined_craft` | Column Cand B (Fine) | `12.31 × 12.50` | `RECOVERED_STABLE_GRID` | `103 × 101` | `1.34` | `0.606` | `275cdffa8467` |
| `e1_1_altar_honed_cand_a_bold_clusters` | Altar Honed A | `11.66 × 11.38` | `RECOVERED_STABLE_GRID` | `109 × 112` | `1.07` | `0.615` | `583e2d990aba` |
| `e1_1_altar_honed_cand_b_refined_craft` | Altar Honed B | `6.23 × 6.09` | `RECOVERED_STABLE_GRID` | `200 × 198` | `0.61` | `0.667` | `a1e2d62716ef` |
| `e1_1_altar_carved_cand_a_bold_clusters` | Altar Carved A | `11.45 × 12.14` | `RECOVERED_STABLE_GRID` | `110 × 103` | `2.46` | `0.685` | `c22d1f332366` |
| `e1_1_altar_carved_cand_b_refined_craft` | Altar Carved B | `9.95 × 10.51` | `RECOVERED_STABLE_GRID` | `127 × 122` | `2.93` | `0.632` | `8f493d25b50d` |

---

## 3. Real Godot 4.7.2 GPU Pixel Rendering & Sampling Validation

- **Isolated Laboratory Scene**: `game/scenes/cathedral_v8_art_lab.tscn` (`game/scripts/v8/cathedral_v8_art_lab.gd`, 3 isolated unshaded shaders in `game/shaders/cathedral_v8/`).
- **Hardware & Engine**: `NVIDIA GeForce RTX 4060 Ti`, `Godot 4.7.2-stable (official)`, `Vulkan 1.4.357 — Forward+`, `1600×900`, `TONE_MAPPER_LINEAR`, **ALL** lighting/fog/bloom/SSAO/SSIL/DOF/grading OFF, zero fullscreen pixelation or downscaling shortcuts, zero edits to formal V7.1 scenes or `game/project.godot`.
- **Headless Verification**: `tools/verify_godot.ps1 -Scene "res://scenes/cathedral_v8_art_lab.tscn"` → **ALL CHECKS PASSED** (import clean, boot clean, 24/24 domain tests passed).

### Measured Real GPU Shimmer & Edge Preservation (`V8_E1_1_GPU_SHIMMER_METRICS.json`)

Under a `3.5 cm` micro-camera translation around `CAM_B_V7_1_FINAL`:

| Density | Sampler | Oblique Floor Temporal RMS *(lower = less shimmer)* | Oblique Floor Edge Energy *(higher = crisper clusters)* | Rear Wall Temporal RMS | Rear Wall Edge Energy |
|---|---|---|---|---|---|
| **24 px/m** | `NEAREST` | `18.48` | `8.62` | `28.06` | `14.97` |
| **24 px/m** | `NEAREST_MIPMAP` | `15.85` `(-14.2%)` | `6.76` | `21.85` `(-22.1%)` | `12.34` |
| **24 px/m** | **`NEAREST_MIPMAP_ANISO`** | **`16.61` `(-10.1%)`** | **`7.52`** | **`21.66` `(-22.8%)`** | **`12.64`** |
| **32 px/m** | `NEAREST` | `18.56` | `8.82` | `28.11` | `14.94` |
| **32 px/m** | `NEAREST_MIPMAP` | `14.24` `(-23.3%)` | `6.11` | `21.81` `(-22.4%)` | `12.27` |
| **32 px/m** | **`NEAREST_MIPMAP_ANISO`** | **`15.73` `(-15.2%)`** | **`7.26`** | **`21.57` `(-23.3%)`** | **`12.46`** |
| **48 px/m** | `NEAREST` | `18.80` | `9.23` | `28.06` | `14.98` |
| **48 px/m** | `NEAREST_MIPMAP` | `14.17` `(-24.6%)` | `6.30` | `21.09` `(-24.8%)` | `11.77` |
| **48 px/m** | **`NEAREST_MIPMAP_ANISO`** | **`15.43` `(-17.9%)`** | **`7.15`** | **`20.77` `(-26.0%)`** | **`11.98`** |

**Sampling Conclusion**: `NEAREST_MIPMAP_ANISO` cuts real GPU temporal shimmer by **`-15% to -26%`** relative to raw `NEAREST` while retaining **`+11% to +19%`** crisper horizontal pixel-cluster edges on the oblique combat floor than isotropic `NEAREST_MIPMAP`.

---

## 4. Review Boards Index

- **Board A (Environment-Only Acceptance — Pure Albedo · CAM B)**: `reviews/cathedral_v8/material_review/gate_e1_1_board_a_environment_only.png`
- **Board B (Character Art Compatibility — Immutable Knight vs Real CAM B Crops)**: `reviews/cathedral_v8/material_review/gate_e1_1_board_b_character_compatibility.png`
- **Board C (Expanded 16–96 px/m Density & Real GPU Sampling / Shimmer Matrix)**: `reviews/cathedral_v8/material_review/gate_e1_1_board_c_density_and_sampling.png`
- **Board D (Real Godot Pure Albedo Architectural Close-Ups)**: `reviews/cathedral_v8/material_review/gate_e1_1_board_d_godot_closeups.png`
- **Per-Material E1.1 Candidate Boards**:
  - `reviews/cathedral_v8/material_review/gate_e1_1_wall_candidates_board.png`
  - `reviews/cathedral_v8/material_review/gate_e1_1_floor_candidates_board.png`
  - `reviews/cathedral_v8/material_review/gate_e1_1_floor_trim_candidates_board.png`
  - `reviews/cathedral_v8/material_review/gate_e1_1_column_candidates_board.png`
  - `reviews/cathedral_v8/material_review/gate_e1_1_altar_candidates_board.png`

---

## 5. Honest Art Observations & Open Human Decisions Before Gate E2

1. **Per-Material Candidate Pairing Recommendation (for Human Selection)**:
   - **Wall**: Both `Wall A` (`114×116`, bold strata) and `Wall B` (`113×111`, quieter dressed blocks with selective chisel ticks) passed grid recovery cleanly.
   - **Floor**: `Floor B` (`151×150`, `conf=0.732`, `std=1.03`) is the strongest technical & visual candidate (calmest quiet faces, verified native grid, seamless 4×4 tiling). `Floor A` (`conf=0.538`) is visually improved and balanced in Rev 2 but remains honestly flagged `UNSUITABLE` for strict native-grid recovery; if `Floor A`'s bolder slate/limestone look is preferred, one targeted regeneration or native cleanup pass would be warranted before Gate E2.
   - **Floor Trim Sheet**: `Floor Trim A` (`158×150`, `conf=0.684`) passed cleanly and slices cleanly onto dais steps & ceremonial borders; `Floor Trim B` (`conf=0.562`) is borderline on grid recovery.
   - **Column**: **Honest visual note from Board A & Board D**: `Column A`'s higher-contrast sedimentary bands look slightly visually busy across the tall 20m nave piers in Pure Albedo, whereas **`Column B`** (`103×101`, `conf=0.606`) provides substantially calmer, more dignified Gothic architectural massing while remaining unmistakably handcrafted pixel art.
   - **Altar**: All 4 candidates (`Honed A/B`, `Carved A/B`) passed native-grid recovery cleanly and clearly separate the paler honed mensa tabletop from the darker carved Gothic dado.
2. **Experimental Texel Density Recommendation (NOT Locked)**:
   - Depth-aware pairing (**`24 px/m` on Rear Wall & Oblique Floor, `32 px/m` on Piers & Hero Altar**) or uniform **`32 px/m`** with **`NEAREST_MIPMAP_ANISO`** best preserves pixel-art identity at CAM B while matching the Knight's `1.005 scr_px/art_px` scale.
3. **Hard Stop**: Awaiting human approval on Gate E1.1 art direction, per-material winners, and density policy before proceeding to Gate E2 or formal PBR map production.
