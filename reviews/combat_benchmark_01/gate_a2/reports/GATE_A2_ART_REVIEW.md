# Gate A2 Art Direction & Craftsmanship Critique (`GATE_A2_ART_REVIEW.md`)

**Project**: Combat Art Benchmark 01 — Gate A2 Corrective Art-Production Stage  
**Visual Evidence**: Acceptance Boards [board_01](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a2/acceptance_boards/board_01_character_evolution.png) – [board_11](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a2/acceptance_boards/board_11_art_production_provenance.png) & [REFERENCE_PIXEL_CRAFT_BOARD.png](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a2/references/REFERENCE_PIXEL_CRAFT_BOARD.png)  
**Review Posture**: Candid Senior Art Director assessment — highlights both breakthrough gains over Gate A1 and honest remaining trade-offs/weaknesses for Human Art Gate decision-making.

---

## 1. Resolution Candidate Evaluation (`96px` vs. `112px` vs. `128px` vs. `160px`)

Evaluated directly against Cathedral V7 CAM B reference gameplay height (`~134.5px @ 1600×900` = `14.9%` viewport height, closely matching *The Last Faith*'s observed `~15.3%` cathedral scale):

### `96px` (Lower-Bound Control — Scale Ratio `1.40×` at CAM B)
- **Strengths**: Dramatic leap over Gate A1's `80px` (`86` colors vs. `12`, unmistakable twin-wing gap, clean dark steel, clear open right gripping hand).
- **Weaknesses**: At `1.40×` nearest upscale to `134.5px`, mild uneven pixel scaling occurs; chainmail gussets, waist buckles, and antique bronze trefoil filigree tighten toward 1–2px abstractions.
- **Verdict**: Viable compact fallback, but under-utilizes Cathedral V7's HD-2D viewport budget.

### `112px` (Priority Candidate A — Scale Ratio `1.20×` at CAM B)
- **Strengths**:
  - Exceptionally clean silhouette with the **right gripping fist positioned clearly outside the torso contour**, simplifying modular weapon layering across idle/guard frames.
  - Bold, punchy pixel clusters reminiscent of *Blasphemous II* and *Castlevania: Order of Ecclesia*.
  - Roughly `~23%` fewer body pixels to hand-clean per animation frame than `128px` (`~3,600` vs. `~4,669` opaque pixels) — meaningful Stage B animation cost savings!
- **Weaknesses**: Slightly softer facial/visor nuance and tighter sword fuller pixel width (`73px / 83px` weapon scale) compared to `128px`.
- **Verdict**: **Strong Runner-Up / Best Production-Efficiency Choice** if Stage B frame-authoring speed is prioritized.

### `128px` (Priority Candidate B — Scale Ratio `1.05×` at CAM B) — **RECOMMENDED PRIMARY CANDIDATE**
- **Strengths**:
  - **Near `1:1` pixel-to-viewport alignment (`1.05×`)** at Cathedral V7 CAM B (`~134.5px @ 1600×900`), completely eliminating chunky upscaling AND sub-pixel shimmer!
  - Preserves every micro-craft signature of the approved hero master: wide open twin-wing negative space, razor-crisp dark recessed visor slit + cold-silver brow bevel, coherent blackened-steel breastplate, recognizable antique-bronze trefoil chest clasp, crisp chainmail thigh gussets, warm brown leather calf/waist straps, and heavy draped burgundy cloak folds.
  - Gives **Sword A (`82px`)** and **Sword B (`96px`)** enough horizontal pixel width to display distinct recessed functional fullers, cutting bevels, and Sword B's open knuckle-bow gauntlet clearance even at true `1×` gameplay distance (see Boards 04, 05, 06, 08, 10).
- **Weaknesses**: Slightly higher per-frame hand-cleanup cost in Stage B than `112px`, and its idle right gauntlet sits slightly closer to the front hip contour (which worked seamlessly via our `knight_hand_fg` layer, though dynamic swing frames in Stage B will naturally extend the arm away from the torso).
- **Verdict**: **Recommended Primary Production Candidate** for highest HD-2D visual prestige matching *The Last Faith* and *Octopath Traveler II*.

### `160px` (Optional High-Detail Experiment — Scale Ratio `0.84×` at CAM B)
- **Strengths**: Museum-grade pixel art up close (`4×`); astonishing armor filigree and leather straps.
- **Weaknesses**: At Cathedral V7 CAM B (`134.5px`), a `160px` sprite must **downscale (`0.84×`)**, risking nearest-neighbor shimmer on 1px silver helmet/blade highlights during camera movement, while multiplying Stage B frame-by-frame animation cost by `~1.6×` over `128px`.
- **Verdict**: **Not recommended for standard gameplay**; valuable proof of upper visual ceiling only.

---

## 2. Weapon Craftsmanship & Fuller Evaluation

- **Sword A (Penitential Cross Arming Sword)** (`board_04`): Massive artistic upgrade over Gate A1's thin schematic silhouette. The wide central functional fuller, authentic distal taper, Gothic crossguard with antique bronze collar, warm ribbed 1H leather grip, and faceted octagonal cross pommel read immediately as a bespoke dark-ecclesiastical relic without any fantasy bloat.
- **Sword B (Church War Blade)** (`board_05`): Complete visual parity in craftsmanship while achieving unmistakable silhouette differentiation — elongated subtly swept single-edged blade (`+14.3%–17.1%` total scale candidate), narrow spine-offset functional fuller, clipped false-edge point, bronze-riveted asymmetrical knuckle-bow guard with genuine gauntleted hand clearance, and rear quillon spur.
- **Fuller Semantics & Future Mask Architecture** (`board_06`): Strictly avoids "bloodletting channel / 放血槽" mythology and false stiffness claims. Clean base sprites carry zero baked blood or glow, while `fuller_region_mask` and `blood_capacity_mask` are verified as logically independent, distinct mask files ready for Stage B/C Godot shaders.

---

## 3. Honest Remaining Weaknesses & Open Stage B Risks

In strict compliance with Gate A2 transparency requirements, the following limitations remain unresolved at Gate A2 and MUST be noted by the human reviewer:

1. **Live Cathedral V7 Engine Validation Blocked**: Because the Cathedral V7 Godot project is not mounted on local drives, Board 10's `1600×900` CAM B integration and 5-lighting evaluation are **simulated offline compositions**. Real Godot `Mode C` shaders, shadow casters, bloom/post-processing, and 3D depth-of-field interaction must still be verified once the engine workspace is mounted.
2. **Concept Orthographic Cross-Section Detail Note**: On the painted orthographic masters (`sword_a_hero_orthographic_master.png` & `sword_b_hero_orthographic_master.png`), the small cross-section insets emphasize one recessed fuller face clearly; when constructing the Stage B 3D Blender proxy meshes, modelers must explicitly follow `WEAPON_FULLER_DESIGN.md` (symmetrical dual-face fuller for Sword A; matched outer/inner spine-offset fuller for Sword B).
3. **Sword B Windup Edge-Orientation Catch (Board 09)**: In the carried-over Stage A Pose 2 Windup study, Sword B's knuckle-bow flipped onto the upper/rear side relative to the downward slash vector. Pose 5 (newly authored in Gate A2) demonstrates the corrected orientation; Stage B full 12-frame attack rigging must strictly enforce convex cutting-edge leading alignment throughout anticipation and execution.
4. **Dynamic Compatibility (`Level A` vs. `Level B`) Unproven**: Static attachment (`Board 08`) proves that Sword A and Sword B share the exact same weapon-free Body Sprite cleanly in idle stance, including genuine finger-over-grip occlusion and Sword B knuckle-bow clearance. However, full 12-frame high-to-low swing inertia, wrist pronation for Sword B's single cutting edge, and exact `mass / CoM / moment_of_inertia` remain `null` until Blender Stage B verification.
5. **Small Pixel-Rotation Micro-Tuning at Runtime**: In runtime Godot gameplay, rotating a single upright `128px`-scale weapon sprite by arbitrary angles via standard `Sprite2D` rotation can introduce nearest-neighbor stair-stepping on 1px blade fullers. Gate A2 demonstrated clean pre-rotated native reconstruction for held stance; Stage B should plan either crisp frame-matched weapon sprites per key animation frame OR a high-resolution sprite-shader / pixel-snapped 3D-rendered weapon pass.
