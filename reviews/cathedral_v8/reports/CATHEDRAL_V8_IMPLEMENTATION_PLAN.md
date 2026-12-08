# Cathedral HD-2D V8 — Environment Art Overhaul Implementation Plan

## 1. Repository Audit & Active Workspace Record (Step 0 Verified)

| Field | Verified Value |
|---|---|
| **GitHub Reference Repo** | `https://github.com/ADaozz/game_dev` → cloned locally at `D:\GameDev\game_dev` (branch `main`, commit `cdf8391`) — confirmed to contain **Combat Art Benchmark 01 (Gate R/A/A2/A3)** ONLY, NOT the Cathedral Godot project. |
| **Active Cathedral Workspace** | `D:\GameDev\cathedral-demo` (WSL: `/mnt/d/GameDev/cathedral-demo`) — independent local repo (`no public remote`, will NOT be pushed without explicit authorization). |
| **V8 Isolated Branch** | `feat/cathedral-v8-environment-art` (branched from `master` @ `62063f2e8eee887886af03be4e0d72847cdf5982`, preserving all V4/V6/V7/V7.1 working-tree baselines untouched). |
| **Godot / Blender Roots** | Godot: `godot/` (`4.7.2-stable Standard`, `Forward+`, GDScript) · Blender: `blender/` (`4.5.10 LTS`) · GPU: `NVIDIA GeForce RTX 4060 Ti`. |
| **V7.1 Baseline Entry** | `godot/scenes/test_chamber_v7_1_integration.tscn` (`CAM_B_V7_1_FINAL`: `pos=(0, 4.35, 30.2)`, `tgt=(0, 5.65, -3.5)`, `fov=40.0`, Hero `14.3%`, foot `17.0%` from bottom). |
| **Protected Untouched Baselines** | `v3-visual-baseline`, V4 (`cathedral_hd2d_v2.tscn`, `benchmark_v4/`), V6 (`cathedral_v6_sanctuary.tscn`), V7 (`cathedral_v7_sanctuary.tscn`), V7.1 (`test_chamber_v7_1_integration.tscn`), formal `test_chamber.tscn`, and all Combat Art Benchmark 01 character/weapon assets. |
| **WSL Codex CLI Image Pipeline** | `/home/neo/.nvm/versions/node/v26.13.1/bin/codex` (`codex-cli 0.172.0`), authenticated via ChatGPT Login, `image_generation=stable/true`, system skill `imagegen` (built-in `image_gen` tool). |

---

## 2. Isolated V8 Asset & Review Layout

- `art/environment/cathedral_v8/` — `references/`, `prompts/`, `art_masters/`, `native_pixel_sources/`, `material_maps/`, `editable_sources/`, `generation_logs/`, `specs/`
- `docs/art/pixel_art_spec_v8_candidate.yaml` — unlocked draft specification (`version: v8_candidate, status: draft, locked: false`)
- `blender/scenes/heretical_sanctuary_v8.blend` & `blender/scripts/build_cathedral_v8.py` *(Gate E2+)*
- `godot/assets/models/cathedral_v8/`, `godot/assets/textures/cathedral_v8/`, `godot/shaders/cathedral_v8/`, `godot/scenes/cathedral_v8_art_lab.tscn`, `godot/scenes/cathedral_v8_sanctuary.tscn` *(Gate E2+)*
- `reviews/cathedral_v8/` — `baseline/`, `material_review/`, `geometry_review/`, `runtime/`, `reports/`

---

## 3. Gated Execution Roadmap (Strict Human-Approval Stop-Gates)

| Phase | Scope | Mandatory Deliverables | Stop-Gate |
|---|---|---|---|
| **Phase 0** | Repo audit, V7.1 freeze, Octopath II visual dissection, WSL Codex CLI verification & 1-image Smoke Test | `CATHEDRAL_V8_IMPLEMENTATION_PLAN.md`, `HD2D_ENVIRONMENT_REFERENCE_STUDY.md`, `REFERENCE_ASSET_MANIFEST.json`, `V7_1_ART_DEFECT_ANALYSIS.md`, `pixel_art_spec_v8_candidate.yaml`, Smoke Test PNG + generation log | Verify real Codex `image_gen` output before Gate E1 |
| **Phase 1 — Gate E1** | **4 Pilot Art Masters ONLY** (Wall, Floor, Column, Hero Altar) × 2–3 genuinely distinct painting candidates via WSL Codex CLI | Raw Codex PNGs, native pixel refinements, 1× / 4× nearest / 5×5 tile / CAM B scale preview / Pure Albedo / OT2 comparison boards + `CODEX_IMAGE_GENERATION_MANIFEST.json` | **HARD STOP — Await Human Art Approval** (NO PBR maps, NO whole-hall modeling) |
| **Phase 2 — Gate E2** | Texel density lab (`48/64/96 px/m`), semantic PBR channels, wall variants, floor zones + stone-inlaid Sun-Eye medallion, sculpted piers/plinths/arches + carved Trim Sheet, `cathedral_v8_art_lab.tscn` | `MATERIAL_MAP_MANIFEST.json`, Godot GPU Art Lab & normal-camera stone/geometry review | Human review before Gate E3/E4 |
| **Phase 3 — Gate E3/E4** | Hero Altar, Armillary (deep nebula core), bespoke oak Prie-Dieu/Lectern/books/velvet cushion, patinated metals, Codex moss/lichen/branching-ivy atlas, banners, handcrafted leaded side glass | `ENVIRONMENT_ASSET_MANIFEST.json`, prop & vegetation close-ups + CAM B review | Human review before Gate E5/E6 |
| **Phase 4 — Gate E5/E6** | Full `cathedral_v8_sanctuary.tscn` composition at exact V7.1 lifted CAM B, 4 review modes (`A Pure Albedo` / `B Neutral` / `C Artistic HD-2D` / `D Final Atmosphere`), fresh RTX 4060 Ti GPU performance benchmark | 13 required Godot GPU renders (character/VFX/UI hidden), V7.1 vs V8 same-camera comparison, fresh perf report | Submit to Phase 5 |
| **Phase 5** | Final Human Art Acceptance | `V8_ENVIRONMENT_ACCEPTANCE_REPORT.md` + honest defect/risk list | Never self-approve or lock spec without human sign-off |
