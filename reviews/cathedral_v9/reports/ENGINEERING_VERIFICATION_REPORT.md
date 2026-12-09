# Cathedral HD-2D V9 & Gate M1 — Engineering Verification Report (`ENGINEERING_VERIFICATION_REPORT.md`)

> Verified on `D:\GameDev\game_dev`, branch `feat/cathedral-v9-art-overhaul` (branched cleanly from `f4d6e82be1c872ce3157e59c5a3c9828acf71347`).

---

## 1. Environment & Locked Stack Compliance

| Component | Locked Requirement (`AGENTS.md`) | Verified Actual | Status |
|---|---|---|---|
| **Godot Engine** | `4.7.2-stable` (Standard, GDScript, `Forward+`) | `Godot Engine v4.7.2.stable.official.ed1daf0bf` | **PASS** |
| **Blender Pipeline** | `Blender 4.5.10 LTS` (`Blender -> GLB -> Godot`, zero direct GLB edits) | `Blender 4.5.10 LTS (hash 6dc0b208d1b5)` | **PASS** |
| **GPU Hardware** | Genuine real-window Vulkan Forward+ GPU verification | `NVIDIA GeForce RTX 4060 Ti` (`1600×900` window) | **PASS** |
| **MCP / Local Services** | Strictly `127.0.0.1` only | `Godot MCP: bridge listening on 127.0.0.1:6520` | **PASS** |
| **Image Generation Provenance** | Verified AI image generators, ZERO Python procedural art faking | 19 masters via WSL Codex CLI (`gpt-5.6-sol` + `image_gen`); 25 remaining masters via user-authorized APIYI (`gpt-image-2.6-sunburst`) after Codex account hit weekly usage cap (`Dec 12, 2026 8:22 PM`). Zero credentials stored or logged. | **PASS** |
| **Protected Baselines** | Zero edits to character sprites, combat system, `project.godot`, formal `test_chamber.tscn`, V7.1, V8 E1/E1.1 | Verified via `git status --short`: only `docs/art/pixel_art_spec_v8_candidate.yaml` modified (explicit V9 Section 02 stale-path fix); all V9/M1 code & assets strictly isolated. | **PASS** |

---

## 2. Automated Verification Commands & Exact Outputs

### 2.1 Blender 4.5.10 LTS Headless Vertical Slice Build
```powershell
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --python "D:\GameDev\game_dev\assets\blender\scripts\build_cathedral_v9_vertical_slice.py"
```
- **Result**: Exit `0` (`0.108s` glTF 2.0 export).
- **Outputs**:
  - Source `.blend`: [cathedral_v9_vertical_slice.blend](file:///D:/GameDev/game_dev/assets/blender/scenes/cathedral_v9_vertical_slice.blend)
  - Exported `.glb`: [cathedral_v9_vertical_slice.glb](file:///D:/GameDev/game_dev/game/assets/models/cathedral_v9/cathedral_v9_vertical_slice.glb) (`703,696 bytes`, 40 sculpted architectural primitives across 14 cleanly separated UV material slots).

### 2.2 Godot 4.7.2 Headless Import, Parse & Combat Domain Tests
```powershell
powershell -ExecutionPolicy Bypass -File "D:\GameDev\game_dev\tools\verify_godot.ps1" -Scene "res://scenes/cathedral_v9_vertical_slice.tscn"
```
- **Result**: Exit `0`, **`[verify_godot] ALL CHECKS PASSED`**
  - Imported `cathedral_v9_vertical_slice.glb`, all 80 V9-P texture variants (`native`, `24pxm`, `32pxm`, `48pxm`), and all 21 Gate M1 transparent RGBA moss textures cleanly with zero errors/warnings.
  - Combat domain unit test suite: **`passed=24 failed=0`**.

### 2.3 Gate M1 Procedural Moss Domain TDD Suite
```powershell
godot --headless --path "D:\GameDev\game_dev\game" --script "res://scripts/v9/test_moss_m1_domain.gd"
```
- **Result**: Exit `0`, **`[GATE-M1 DOMAIN TESTS] passed=24 failed=0`**
  - Verified exact Section 8.2 `GrowthSuitability` & `GrowthWeight` equations and `[0, 1]` clamping.
  - Verified all 11 mandatory architectural semantic anchor tags (`wall_base`..`combat_lane`).
  - Verified deterministic fixed-seed reproducibility across Candidates A, B, and C.
  - Verified strict `<= 2.00m` single-colony hard cap (`1.13m`, `1.78m`, `1.92m`).
  - Verified strict P3 protection (`combat_center = 0.00%`, `altar_ornament = 0.00%`).
  - Verified genuine left/right architectural asymmetry (`L=4.84 m² vs R=0.68 m²` on Priority Candidate B).
  - Caught & fixed a real GDScript lambda-capture bug (`col_idx` captured by value inside `spawn_entry`), then verified 112/112 strictly unique colony IDs plus `set_colony_locked`, `delete_colony`, `regenerate_single_colony`, and JSON serialization roundtrip.

### 2.4 Live RTX 4060 Ti Vulkan Forward+ GPU Capture Suites
- **V9-S Suite (`--batch-capture-v9`)**: Exit `0`, 18 `1600×900` PNGs + [v9_s_gpu_metrics.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9/runtime/v9_s_final/v9_s_gpu_metrics.json).
  - **Luminance Calibration**: Mode A `83.34` | Mode B `50.08` | Mode C `73.00 (p10=27, p90=125)` | Mode D `78.92 (p10=34, p90=130)` (Dir B `68.97`, Dir C `69.38` vs Target Reference `68.42`).
  - **Sampler Comparison (0.18m pan shimmer check on oblique combat floor)**:
    - `NEAREST`: Sharpness `9.599`, Pan Shimmer MAE `4.172`
    - `NEAREST_MIPMAP`: Sharpness `6.399`, Pan Shimmer MAE `2.781`
    - **`NEAREST_MIPMAP_ANISO` (Recommended)**: Sharpness `6.939` (`+8.4%` vs isotropic), Pan Shimmer MAE `3.134` (`-24.9%` shimmer vs `NEAREST`).
- **Gate M1 Suite (`--batch-capture-m1`)**: Exit `0`, 11 `1600×900` PNGs + 3 serialized layout JSONs (`A`, `B`, `C`) + [m1_capture_telemetry.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9/moss_m1/runtime_final/m1_capture_telemetry.json).
  - **Generation Performance**: `1.18ms` (Cand A, 26 colonies), `1.88ms` (Cand B, 112 colonies), `2.29ms` (Cand C, 163 colonies) — runs strictly on explicit `generate_layout()`, zero per-frame or camera-move regeneration.
  - **Live GPU Frame Time (`1600×900` RTX 4060 Ti)**: `3.99ms` (Cand A), `4.29ms` (Cand B), `10.24ms` (Cand C).

---

## 3. Clean Architecture & Code Organization Summary

| Layer | Files | Responsibility |
|---|---|---|
| **Domain** | [moss_domain_model.gd](file:///D:/GameDev/game_dev/game/scripts/v9/moss_domain_model.gd) | Pure GDScript equations (`GrowthSuitability`, `GrowthWeight`), 11 anchor constants, 4-tier bounds, 3 asymmetric presets, JSON serialization (zero `Node3D` coupling). |
| **Application / Adapter** | [moss_procedural_generator.gd](file:///D:/GameDev/game_dev/game/scripts/v9/moss_procedural_generator.gd) | Binds semantic anchors to cathedral geometry, deterministic 4-tier hierarchical colony spawning, artist override APIs, exact opaque-area coverage calculation, 3D debug heatmap/anchor overlays. |
| **Rendering Shaders** | [v9_surface_hd2d.gdshader](file:///D:/GameDev/game_dev/game/shaders/cathedral_v9/v9_surface_hd2d.gdshader), [v9_stained_glass.gdshader](file:///D:/GameDev/game_dev/game/shaders/cathedral_v9/v9_stained_glass.gdshader), [v9_sunbeam.gdshader](file:///D:/GameDev/game_dev/game/shaders/cathedral_v9/v9_sunbeam.gdshader), [v9_moss_decal.gdshader](file:///D:/GameDev/game_dev/game/shaders/cathedral_v9/v9_moss_decal.gdshader), [v9_contact_shadow.gdshader](file:///D:/GameDev/game_dev/game/shaders/cathedral_v9/v9_contact_shadow.gdshader) | 4-mode HD-2D lighting, non-emissive leaded stained glass cames, matte zero-emission moss decals, soft grounded contact shadow. |
| **Composition Root** | [cathedral_v9_vertical_slice.tscn](file:///D:/GameDev/game_dev/game/scenes/cathedral_v9_vertical_slice.tscn), [cathedral_v9_vertical_slice.gd](file:///D:/GameDev/game_dev/game/scripts/v9/cathedral_v9_vertical_slice.gd) | Isolated experimental vertical slice & CLI-driven RTX 4060 Ti verification harness. |
| **Asset & QA Tooling** | [process_v9_p_and_m1_assets.py](file:///D:/GameDev/game_dev/tools/v9/process_v9_p_and_m1_assets.py), [build_v9_p_and_m1_review_boards.py](file:///D:/GameDev/game_dev/tools/v9/build_v9_p_and_m1_review_boards.py), [build_final_v9_s_and_m1_deliverables.py](file:///D:/GameDev/game_dev/tools/v9/build_final_v9_s_and_m1_deliverables.py) | Lossless native grid recovery, Category 5 artistic native pixel refinement, full-canvas RGB bleed fill, provenance manifest, and acceptance boards. |
