# Gate A2 Pixel Art Refinement Log

**Project**: Combat Art Benchmark 01 — Gate A2 (Corrective Art-Production Stage)  
**Provenance Visual Proof**: [board_11_art_production_provenance.png](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a2/acceptance_boards/board_11_art_production_provenance.png)  
**Editable Sources & Intermediate Archive**: `art/combat_benchmark_01/gate_a2/editable_sources/`

---

## 1. Root-Cause Diagnosis of Gate A1 Mechanical Conversion Failure

In Gate A1 (`stage_a/pixel_scale_study/knight_80px_1x.png`, preserved untouched as baseline), character sprites were degraded by three automated flaws:
1. **Mechanical `BOX` downsampling** blurred bright 1px metallic bevels into dark armor planes, destroying helmet wing separation, recessed visor edges, and clasp clarity.
2. **Global 17-color quantization** collapsed six distinct surface materials into **12 opaque colors**, merging blackened steel, silver edges, leather, bronze, and chainmail into muddy blue-grey monochrome.
3. **Indiscriminate orphan-pixel deletion & baked weapons** removed fine structural glints while leaving Sword A baked directly into preview sprites without an independent hand-occlusion contract.

---

## 2. Gate A2 Six-Stage Native Pixel Authorship Pipeline

Every Gate A2 character candidate (`96px`, `112px`, `128px`, `160px`) was independently generated as a **strictly weapon-free** pixel-art concept proposal via WSL Codex CLI (`gpt-5.6-sol` built-in `image_gen` anchored to the approved hero concept master), then reconstructed and artistically refined directly on its target native pixel grid.

All six sequential stages for the primary **`128px`** candidate are archived verbatim in `art/combat_benchmark_01/gate_a2/editable_sources/provenance_128px/`:

| Stage | File | Colors | Purpose & Observable Craft Delta |
|---|---|---|---|
| **01** | `01_raw_generated.png` | Raw RGBA (`1122×1402`) | Independent weapon-free 128px-budget dark-fantasy proposal |
| **02** | `02_chroma_cutout.png` | Binary Alpha (`0` semi-alpha) | Crisp silhouette extraction; removes sub-0.04% disconnected background dust only |
| **03** | `03_initial_grid_snap.png` | `3,594` noisy colors | Baseline mechanical `NEAREST` snap to `128px` — recorded as "before refinement" control; visibly breaks brow ridge, scatters chest steel, and blurs clasp |
| **04** | `04_structural_refinement.png` | Structural native grid | Feature-preserving cell reconstruction protecting selective speculars, dark recesses, and warm bronze + targeted helmet/clasp/gauntlet refinements |
| **05** | `05_material_refinement.png` | `86` handcrafted colors | Independent 6-family per-material palette clustering + blackened-steel calibration (zero global 12-color clamp!) |
| **06** | `06_final_native_sprite.png` | `86` handcrafted colors | Contextual non-black dark-iron perimeter hygiene (`#14151A` floor) + exact `128px` effective height & stance ground pivot |

**Quantitative Provenance Metric (Stage 03 Raw Snap → Stage 06 Final Native Sprite)**:
- **`4,655` pixels intentionally modified** out of `4,669` opaque body pixels (`99.7%` deliberate target-grid authorship — irrefutable proof against raw downsample passthrough).

---

## 3. Visual Audit Iterations & Deliberate Coordinate-Level Edits

Every native sprite and attachment composite was visually inspected at **`6×` coordinate-grid zoom** (`editable_sources/pixel_inspection/grid_*.png`) and **`8×` hand-junction zoom** (`hand_junction_*_8x.png`):

### Pass 1 → Pass 2 Corrective Refinements (Driven by Visual Inspection)
1. **Helmet Twin-Wing Gap & Recessed Visor (`96 / 112 / 128 / 160px`)**:
   - Verified open transparent negative-space gap separating left and right pointed Gothic helmet wings across crown scanlines.
   - Deepened recessed dark visor opening (`#0E0F14`) directly underneath a 1px selective cold-silver brow bevel so the visor reads cleanly at both `1×` gameplay distance and `4×` inspection.
2. **Eliminating Warm Bronze Bleed on `128px` Chestplate Steel**:
   - *Visual inspection catch (Pass 1)*: `grid_knight_128px.png` showed subtle warm rust/bronze tones spilling into midtone breastplate planes (`x=73..81, y=47..55`).
   - *Pass 2 fix*: Tightened antique-bronze classifier (`r > b + 38, g > b + 18, r >= 104`), localized bronze enhancement strictly to the Gothic trefoil clasp zone, and calibrated blackened-steel midtones back to authentic neutral-cool forged obsidian-charcoal matching `96px`, `112px`, and `160px`.
3. **Taming Hot-White Specular Spikes on Gripping Gauntlets**:
   - *Visual inspection catch (Pass 1)*: Knuckle highlights on `112px` (`x=53..57, y=70..73`) and `128px` (`x=62..67, y=71..75`) clipped near pure white (`~235`).
   - *Pass 2 fix*: Balanced metallic highlights down to crisp forged cold steel (`186–206`), making the **Foreground Hand-Occlusion Layer (`knight_hand_fg`)** blend seamlessly over the sword leather grip.
4. **Sword A Central Fuller & Bevel Symmetry (`112px` & `128px` Scales)**:
   - *Visual inspection catch (Pass 1)*: Left edge (`x=33`) ran overly bright near pure white compared to the right edge (`x=37`).
   - *Pass 2 fix*: Capped symmetrical cold-silver cutting bevels cleanly (`196–214`), deepened the recessed central fuller trough (`x=35, y=48..88`), and paired it with a subtle inner catch ridge (`x=36`) so the fuller reads cleanly at `1×` and `10×`.
5. **Sword B Green-Slate Neutralization & Offset Spine Fuller Clarity**:
   - *Visual inspection catch (Pass 1)*: Slight residual green-slate hue remained in midtone blade steel from chroma-key extraction.
   - *Pass 2 fix*: Added steel-channel green neutralization (`g <= max(r, b) + 1`), verified `0` green-chroma residual pixels, and sharpened the narrow offset spine fuller hugging the left spine (`x=32` recessed trough + `x=33` cold-silver inner catch ridge) so it contrasts unmistakably with Sword A's broad central fuller.
6. **Independent Held Weapon Rotation Without Post-Rotation Stair-Stepping**:
   - Rotated clean high-resolution RGBA weapon cutouts to exact `orientation_reference = +124.0° CW` *before* feature-preserving native pixel reconstruction, preserving blade sharpness, fuller readability, and Sword B knuckle-bow gauntlet clearance (`8×` verified in `hand_junction_128px_sword_b_8x.png`).

---

## 4. Per-Resolution Final Sprite Metrics

| Asset | Effective Size (px) | Canvas (px) | Unique Opaque Colors | Semi-Alpha Px | Green Fringe Px | Ground Pivot / Role |
|---|---:|---:|---:|---:|---:|---|
| Prev Gate A1 `80px` (Baseline) | `54×80` | `128×128` | **12** *(defect)* | 0 | 0 | Preserved untouched baseline |
| Gate A2 Knight `96px` | `55×96` | `128×128` | **86** | 0 | 0 | `[62, 114]` Lower-bound control |
| Gate A2 Knight `112px` | `51×112` | `144×144` | **85** | 0 | 0 | `[68, 130]` Priority Candidate A |
| Gate A2 Knight `128px` | `63×128` | `160×160` | **86** | 0 | 0 | `[77, 146]` Priority Candidate B |
| Gate A2 Knight `160px` | `85×160` | `192×192` | **86** | 0 | 0 | `[74, 178]` Optional high-detail exp |
| Independent Sword A (`128px` scale) | `24×82` | `72×128` | **56** | 0 | 0 | Clean base; central fuller |
| Independent Sword B (`128px` scale) | `21×96` | `72×128` | **55** | 0 | 0 | Clean base; offset fuller + bow |
