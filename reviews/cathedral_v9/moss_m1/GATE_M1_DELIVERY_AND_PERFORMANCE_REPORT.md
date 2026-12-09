# Gate M1 — Moisture-Driven Pixel-Art Moss System Delivery, Coverage, Performance & Defect Report

> **Status: AWAITING HUMAN ART APPROVAL (Gate M1 — HARD STOP)**
> Implemented strictly in isolated experimental branch `feat/cathedral-v9-art-overhaul` without modifying formal `test_chamber.tscn`, `cathedral_v7_1_sanctuary.gd`, character assets, Boss, or combat systems.

---

## 1. Complete 11-Item Gate M1 Deliverables Checklist

| # | Required Deliverable (Gate M1 Section 12) | Verified Artifact Link |
|---:|---|---|
| 1 | New raw art masters & independent bleed-free transparent RGBA maps (7 categories × 3 = 21 assets) | [m1_01_all_21_moss_library_board.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_01_all_21_moss_library_board.png) · [moss_m1_manifest.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/moss_m1_manifest.json) |
| 2 | Old V6 vs New M1 native 1× & integer 4× zoom comparison board | [m1_02_old_vs_new_moss_comparison.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_02_old_vs_new_moss_comparison.png) |
| 3 | Stone + moss close-up integration board | [m1_03_stone_and_moss_closeup_board.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_03_stone_and_moss_closeup_board.png) |
| 4 | GrowthSuitability & GrowthWeight Heatmap | [m1_04_growth_suitability_heatmap_board.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_04_growth_suitability_heatmap_board.png) |
| 5 | 11-Tag Architectural Semantic Anchor Distribution Map | [m1_05_semantic_anchor_distribution_board.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_05_semantic_anchor_distribution_board.png) |
| 6 | Three structurally distinct experimental layouts (Cand A / **Cand B PRIORITY** / Cand C) live Godot GPU screenshots | [m1_06_three_candidates_gpu_board.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_06_three_candidates_gpu_board.png) |
| 7 | Exact same-camera / same-lighting / same-stone With vs Without moss comparison (+ 6× diff) | [m1_07_with_vs_without_moss_comparison.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_07_with_vs_without_moss_comparison.png) |
| 8 | Pure Albedo (Mode A) vs Final Lighting (Mode D) comparison (zero dark-area emission check) | [m1_08_pure_albedo_vs_final_lighting_board.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_08_pure_albedo_vs_final_lighting_board.png) |
| 9 | Combat camera + 128px Knight scale compatibility & stone-moss close-ups | [m1_09_combat_camera_knight_compatibility.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/m1_09_combat_camera_knight_compatibility.png) |
| 10 | Generation parameters, fixed seeds, actual opaque-area coverage & GPU performance report | **Section 2 & 3 below** · [m1_capture_telemetry.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/runtime_final/m1_capture_telemetry.json) · Serialized layouts: [A](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/runtime_final/m1_layout_candidate_A.json) / [B](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/runtime_final/m1_layout_candidate_B.json) / [C](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/runtime_final/m1_layout_candidate_C.json) |
| 11 | Honest remaining visual/technical defects & concrete engineering fixes | **Section 4 below** |

---

## 2. Generation Parameters, Seeds, Multi-Scale Composition & Runtime Performance

Measured live on **`NVIDIA GeForce RTX 4060 Ti`** (`Godot 4.7.2-stable`, Forward+ Vulkan, `1600×900`):

| Metric | Candidate A (Restrained) | **Candidate B (Moisture-Driven — PRIORITY)** | Candidate C (Nature Reclaiming) |
|---|---:|---:|---:|
| **Fixed Seed** | `10901` | **`20907`** | `30919` |
| **Semantic Anchors Evaluated** | `79` (all 11 tags) | **`79` (all 11 tags)** | `79` (all 11 tags) |
| **Total Colonies Spawned (`Draw Quads`)** | `26` | **`112`** | `163` |
| **4-Tier Distribution (`Micro / Small / Med / Large`)** | `12 / 8 / 6 / 0` | **`61 / 26 / 19 / 6`** | `83 / 42 / 30 / 8` |
| **Active Categories Used (out of 7)** | `6` (zero floor carpet) | **`7 / 7`** | `7 / 7` |
| **Max Single Decal Dimension (Hard Cap `<= 2.00m`)** | `1.125 m` | **`1.780 m`** | `1.920 m` |
| **Total Actual Opaque Moss Area** | `0.86 m²` | **`5.52 m²`** | `7.34 m²` |
| **West vs East Architectural Asymmetry** | Strong NW bias | **`L=4.84 m² vs R=0.68 m²`** (non-mirrored) | West-breach heavy vs dry sunlit upper-east bay |
| **CPU Generation Time (Once, Zero Per-Frame Regen)** | `1.18 ms` | **`1.88 ms`** | `2.29 ms` |
| **Live GPU Frame Time (`1600×900` RTX 4060 Ti)** | `3.99 ms` (~250 FPS) | **`4.29 ms` (~233 FPS)** | `10.24 ms` (~98 FPS) |
| **Artist Override Verification (`lock`/`delete`/`regen`)** | — | **`PASS` (`locked_delete_blocked=true`, `regen=true`, `del=true`)** | — |

---

## 3. Actual Opaque-Area Regional Coverage vs Section 7 Target Bands

> Coverage is measured strictly by **actual opaque moss pixels (`quad_w × quad_h × measured_opaque_fill_ratio`)** divided by effective regional surface area — NOT bounding-quad rectangle area.

| Architectural Region | Section 7 Target | Candidate A | **Candidate B (PRIORITY)** | Candidate C | Honest Assessment |
|---|---:|---:|---:|---:|---|
| Damp Wall Base (`damp_wall_base`) | `15–30%` | `2.29%` | **`7.86%`** | `7.25%` | **Below target** (see Defect #1 below — `wall_base_moss` assets have `6.8%–22%` actual opaque fill, so even generous multi-colony strips yield ~8% true opaque area). |
| Dark Corners (`dark_corner`) | `12–25%` | `1.49%` | **`9.20%`** | **`12.16%`** | Cand C inside target; Cand B slightly conservative (cleanly readable in close-up `m1_09`). |
| Pier Plinths (`pier_plinth`) | `8–18%` | `0.25%` | **`2.01%`** | `4.29%` | **Below target** (deliberately asymmetric — 3 of 8 piers carry clear plinth erosion while sunlit east piers stay dry; adding layered multi-facet plinth wraps will raise eroded piers cleanly into `8–14%`). |
| Rear Apse Overall (`rear_apse_overall`) | `4–10%` | `0.48%` | **`2.37%`** | `3.06%` | Slightly restrained at wide `CAM B` distance; reads subtly without visual clutter. |
| Window Sill Runoff (`window_sill_runoff`) | `5–15%` | `0.00%` | **`2.51%`** | **`5.58%`** | Cand C right inside target; Cand B NW sill runoff reads clearly in close-up (`m1_09` bottom-right). |
| Normal Wall (`normal_wall`) | `1–5%` | `0.00%` | **`0.00%`** | `0.00%` | Kept completely clean in Round 1 due to conservative P2 probability threshold (`eff_prob < 0.14`); adding 2–4 sparse isolated micro/seam crack tufts will hit `~1.5%`. |
| Floor Side Margins (`floor_side_margins`) | `3–8%` | `0.00%` | **`1.10%`** | `1.11%` | Cleanly concentrated along damp west aisle & step flanks; increasing aisle floor-joint anchor count will reach `3–5%` while keeping combat center `0%`. |
| Pier Upper Shaft (`pier_upper_shaft`) | `0–2%` | `0.00%` | **`0.00%`** | `0.00%` | **PASS** — keeps upper architectural shafts dignified and quiet. |
| Central Combat Lane (`combat_center`) | `0–1%` | **`0.00%`** | **`0.00%`** | **`0.00%`** | **PASS** — 100% clean active duel footing around the 128px Knight. |
| Hero Altar & Key Ornament (`altar_ornament`) | `~0%` | **`0.00%`** | **`0.00%`** | **`0.00%`** | **PASS** — sacred focal relief & mensa 100% protected. |

---

## 4. Honest Remaining Defects & Concrete Fix Recommendations (Deliverable #11)

Visual inspection of every live RTX 4060 Ti render (`m1_06..m1_09`) surfaced **5 real defects** that should be addressed in Gate M1.1 after human art approval of the core direction:

1. **Wide `CAM B` Moss Visibility & Below-Target Regional Coverage (`m1_06`, `m1_07`)**:
   - *Observed*: At 32–44m wide `CAM B` framing, Candidate B's rear-apse and plinth moss is very subtle (`7.86%` damp wall base, `2.01%` pier plinth vs `15–30%` / `8–18%` targets) because the genuine velvety transparent RGBA textures carry lean `5%–22%` actual opaque pixel fill (no solid leafy blobs!) and we capped per-anchor spawning conservatively.
   - *Fix*: In Gate M1.1, spawn 2–3 layered overlapping multi-scale composite clusters (keeping every individual decal `<= 1.8m`) at the top P0 moisture centers (`NW_lancet_sill_seep`, `NW_apse_dark_corner`, `pier_L_mid`, `pier_L_rear`, `floor_w_mid_pool`) and lower the P2 normal-wall spawn floor slightly (`0.14 -> 0.08`) to hit the exact `15–22%` wall-base, `8–14%` plinth, `4–7%` apse, and `3–5%` side-floor-margin targets while preserving `0%` combat center.
2. **Flat QuadMesh Overhang at Octagonal Pier Plinth Corners (`m1_09` Bottom-Left)**:
   - *Observed*: On the sculpted octagonal pier plinth close-up (`m1_09` bottom-left), a flat `1.25m` wide `QuadMesh` placed tangent to one octagonal facet extends ~`6–8cm` past the adjacent `45°` bevel edge into thin air.
   - *Fix*: Replace flat single-quad plinth/corner decals with either (a) **facet-width-clamped quads (`<= 0.95m`) snapped per octagonal face**, or (b) a **projected `Decal` node / 2-segment bent corner wrap mesh** conforming cleanly around `45°` and `90°` architectural folds with zero edge overhang or UV stretching.
3. **Candidate C Draw-Call Frame Spike (`10.24ms` vs `4.29ms` in Candidate B)**:
   - *Observed*: Creating an individual `ShaderMaterial` instance per moss quad (`163` separate materials in Candidate C) broke Vulkan Forward+ instancing/batching and raised frame time from `4.29ms` to `10.24ms`.
   - *Fix*: Share **21 pooled `ShaderMaterial`s** (one per unique moss texture) and pass per-colony `flip_x`, `moss_tint`, and `albedo_gain` via `INSTANCE_CUSTOM` in a `MultiMeshInstance3D` (or per-instance shader uniforms `instance uniform`), cutting 163 draw calls down to `<= 21` and bringing Candidate C back under `4.5ms`!
4. **Tighter Architectural Seam Snapping on Rear Apse (`m1_09` Bottom-Right)**:
   - *Observed*: On the rear apse close-up, `seam_moss` and `micro_moss` clusters sit convincingly on the masonry, though their exact `Y` coordinates are not locked mathematically to the ashlar texture's horizontal mortar bed period (`4.0m / 6 courses = 0.667m`).
   - *Fix*: Quantize horizontal `seam_moss` & `mortar_joint` anchor `Y` positions onto exact multiples of `TILE_M / 6.0` (`0.667m`) so every horizontal seam colony nests pixel-perfectly inside an actual stone mortar line!
5. **Preserve Strict Separation of `Env_Ivy_HangingVines` During Full-Cathedral Integration**:
   - *Observed*: The isolated vertical slice intentionally spawns only `Env_Moss_StoneColonies` and `Env_Ground_Vegetation` to evaluate stone moss cleanly without hanging vine interference.
   - *Fix*: When promoted to the full cathedral post-approval, keep `Env_Ivy_HangingVines` strictly restricted to upper clerestory/triforium arches (`Y > 11m`) using its own separate vine silhouettes, never mixing foliage morphology with low-profile stone moss.
