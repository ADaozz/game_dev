# Combat Art Benchmark 01 — Gate A3 Targeted Correction Report

**Gate Status**: **SUBMITTED FOR HUMAN ART REVIEW (STOPPED BEFORE STAGE B FULL ANIMATION)**  
**Interactive Visual Portal**: [Gate_A3_Visual_Portal.html](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/Gate_A3_Visual_Portal.html)  
**Baseline Preservation**: All Gate A1 (`stage_a/`), Gate R (`research/`), and Gate A2 (`art/godot/reviews/.../gate_a2/`) assets remain 100% preserved untouched for side-by-side comparison.

---

## 1. Point-by-Point Resolution of Gate A2 Rejection Findings

| Gate A2 Rejection Finding | Gate A3 Corrective Engineering & Art Fix | Verification Board |
|---|---|---|
| **Weapon morphology drift** between frozen orthographic masters & generated sprites | Digitized exact silhouettes from frozen masters (`master_weapon_contours.json`) and built **two authoritative Blender 5.3 static 3D digital masters** (`sword_a_master.blend` & `sword_b_master.blend`, plus `.glb`). All views (Broadside, Edge/Spine, 3/4, Combat-Ready) render from the SAME authoritative model. | [Board A](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_A_weapon_morphology_fidelity.png) |
| **Sword A narrow metallic rod** & **Sword B crooked hook tip / weak bow** | Sword A preserves straight double-edged blade taper, faceted Gothic crossguard + bronze langet, ribbed dark-espresso grip & beveled bronze-cross pommel. Sword B preserves **smooth continuous upward curvature** (zero hook!), clipped false-edge point, and a **substantial channeled asymmetrical knuckle-bow with 3 bronze rivets**. | [Board A](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_A_weapon_morphology_fidelity.png) |
| **Algorithmic scanline dark-stripe fuller** (`apply_handcrafted_pixel_polish_weapon`) | **Completely removed.** Both fullers are now **real sculpted 3D concave blade surfaces** shaded by Cycles PBR + separated via Blender 3D Structural Region-ID maps (`blade_body`, `cutting_bevel`, `blade_spine`, `fuller_recess`, `guard`, `bronze_trim`, `grip`, `pommel`). | [Board A](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_A_weapon_morphology_fidelity.png), [Board B](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_B_weapon_pixel_density.png) |
| **Insufficient native blade pixel width (4–6px)** | Decoupled weapon sampling density from the locked `128px` knight. Evaluated **Sword A (`84 / 168 / 336px`)** & **Sword B (`96 / 192 / 384px`)** at **identical world dimensions** (`1.04m` / `1.18m`). Selected **`2×` Double-Density (`168px` / `192px`, ~9–11px blade width, `Sprite2D.scale = 0.5`)** as the optimal clarity-to-harmony sweet spot. | [Board B](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_B_weapon_pixel_density.png) |
| **Rigid upright character-display pose** | Abandoned Gate A2 upright stance completely. Designed **3 research-driven active combat-ready candidates** (Low Guard, Mid-Forward Ready, Diagonal Duelist Guard). Selected **Candidate 1 (Low Combat-Ready Guard)**: wide flexed athletic base, coiled torso, unobstructed chest/helmet/bronze clasp, active raised off-hand, clear rear cloak drape, and open forward blade corridor. | [Board C](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_C_combat_stance_selection.png) |
| **Arbitrary `124°` fixed angle & single-point socket** | Authored complete integrated holding-pose references FIRST (`stance_01_low_combat_guard.png` & `stance_01_low_combat_guard_sword_b.png`), measured the true biomechanical wrist-to-grip axes (**`+16.5°` Sword A**, **`+13.2°` Sword B**, `6°` oblique yaw), rendered Blender 3D weapons directly at those pose-derived orientations, and recorded all 11 anatomical/grip fields in `CHARACTER_WEAPON_ATTACHMENT_A3.json`. | [Board D](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_D_hand_and_weapon_attachment.png) |
| **Rectangular hand-box & color-based occlusion hack** | **Completely replaced** by an **anatomically authored curved finger-contour polygon** explicitly separating wrist, inner palm (behind grip), thumb seat, and the four curled armored fingers (in front of grip), terminating cleanly ABOVE Sword B's lower knuckle-bow so the bow stays 100% unclipped with open gauntlet clearance. | [Board D](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_D_hand_and_weapon_attachment.png) |
| **Character pixel polish** | Refined the `128px` combat knight with broader, less-fragmented blackened-steel armor planes, preserved solid scalloped twin helmet wings with open negative-space gap, distinct upper-arm/forearm/wrist/hand articulation, and grounded burgundy cloak weight. | [Board D](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_D_hand_and_weapon_attachment.png), [Board E](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_E_actual_gameplay_readability.png) |

---

## 2. Targeted 5-Board Acceptance Package (Section 12)

1. **Board A — Weapon Morphology Fidelity**: [board_A_weapon_morphology_fidelity.png](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_A_weapon_morphology_fidelity.png)
2. **Board B — Weapon Pixel Density**: [board_B_weapon_pixel_density.png](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_B_weapon_pixel_density.png)
3. **Board C — Combat Stance Selection**: [board_C_combat_stance_selection.png](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_C_combat_stance_selection.png)
4. **Board D — Hand and Weapon Attachment**: [board_D_hand_and_weapon_attachment.png](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_D_hand_and_weapon_attachment.png)
5. **Board E — Actual Gameplay Readability *(Offline Mock-Up)***: [board_E_actual_gameplay_readability.png](file:///D:/combat_art_benchmark_01/reviews/combat_benchmark_01/gate_a3/acceptance_boards/board_E_actual_gameplay_readability.png)

---

## 3. Core Deliverable Files Index

- **Authoritative Blender 3D Weapon Masters**:
  - Sword A: [sword_a_master.blend](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a3/weapon_3d_masters/sword_a/sword_a_master.blend) · [sword_a_master.glb](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a3/weapon_3d_masters/sword_a/sword_a_master.glb)
  - Sword B: [sword_b_master.blend](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a3/weapon_3d_masters/sword_b/sword_b_master.blend) · [sword_b_master.glb](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a3/weapon_3d_masters/sword_b/sword_b_master.glb)
- **Selected Combat-Stance 128px Weapon-Free Body & Anatomical Occlusion Layers**:
  - Body Sprite: [knight_combat_body_128px_1x.png](file:///D:/combat_art_benchmark_01/godot/assets/combat_benchmark_01/gate_a3/characters/knight_combat_body_128px_1x.png) (`SHA-256: ec59d4f785d10de7d7f70c8d0f9d1693f7a89f6905d91f44266fb917678bf965`)
  - Anatomical Foreground Fingers: [knight_combat_hand_fg_128px_1x.png](file:///D:/combat_art_benchmark_01/godot/assets/combat_benchmark_01/gate_a3/characters/knight_combat_hand_fg_128px_1x.png) · [knight_combat_hand_fg_2x_space.png](file:///D:/combat_art_benchmark_01/godot/assets/combat_benchmark_01/gate_a3/characters/knight_combat_hand_fg_2x_space.png)
- **Decoupled Weapon Sprites (`1× / 2× PRIORITY / 4×`) & 5 Blender-Derived Clean Future Shader Masks**:
  - `godot/assets/combat_benchmark_01/gate_a3/weapons/` (`12` PNGs across Broadside & Combat-Ready)
  - `godot/assets/combat_benchmark_01/gate_a3/masks/` (`20` decoupled PNGs: `fuller_region_mask`, `cutting_edge_mask`, `blade_material_mask`, `blood_capacity_mask`, `forging_emissive_mask` — base sprites contain zero blood or glow!)
- **Updated Contracts & Profiles**:
  - [CHARACTER_WEAPON_ATTACHMENT_A3.json](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a3/attachment/CHARACTER_WEAPON_ATTACHMENT_A3.json)
  - [WEAPON_PROFILE_A_A3.yaml](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a3/specs/WEAPON_PROFILE_A_A3.yaml)
  - [WEAPON_PROFILE_B_A3.yaml](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a3/specs/WEAPON_PROFILE_B_A3.yaml)
- **Editable Sources & Scripts**: `art/combat_benchmark_01/gate_a3/editable_sources/` (`extract_master_weapon_profiles.py`, `build_blender_weapon_masters.py`, `build_gate_a3_sprites_and_attachment.py`, `build_gate_a3_boards.py`)

---

## 4. Honest Remaining Caveats & Pending Live Validations

1. **Cathedral V7 Live Runtime Unmounted**: Board E is an explicitly labeled **offline composition** at `1600×900` (`~135px` CAM B height). Actual Godot viewport filtering (pixel-snapped `2×` weapon texture scale `0.5` on `128px` knight), Mode C normal/ambient lighting, and camera panning shimmer must still be validated live once the Cathedral V7 Godot project is mounted.
2. **Static vs. Dynamic Compatibility**: Board D verifies **Level A static compatibility** (Sword A & Sword B share the exact same `128px` weapon-free combat stance Body Sprite and anatomical finger occlusion layer cleanly with a natural `3.3°` pitch difference inside the wrist comfort envelope). Dynamic 12-frame attack wrist pronation (especially keeping Sword B's single convex cutting edge leading during overhead windup) remains a **Stage B** verification task.
3. **Blender Art-Master Solid Mesh Mass Proxy**: Because game-art weapon blades and guards are modeled slightly thicker than historical blades for crisp `2×` pixel-art specular legibility, raw solid-steel mesh volume yields `2.64 kg` (Sword A) / `3.59 kg` (Sword B). These are reported transparently as static 3D art-master mesh proxies — gameplay swing timing/inertia stays strictly in Stage B.

---

## 5. Gate A3 Human Art Review Sign-Off (Awaiting Reviewer Decision)

| Review Criterion | Evidence | Decision |
|---|---|---|
| 1. Sword A & Sword B preserve frozen orthographic morphology via authoritative Blender 3D masters (no needle collapse, no hooked tip, real 3D recessed fuller) | Board A | `[ ] PASS  [ ] REVISE` |
| 2. Decoupled `2×` Double-Density (`168px` / `192px`) approved as weapon sampling standard alongside `128px` knight | Board B | `[ ] 2x (Recommended)  [ ] 1x  [ ] 4x` |
| 3. Candidate 1 (Low Combat-Ready Guard) approved as combat idle stance | Board C | `[ ] PASS  [ ] REVISE` |
| 4. Pose-derived grip-axis attachment & anatomically authored finger occlusion (with Sword B knuckle-bow clearance) approved | Board D | `[ ] PASS  [ ] REVISE` |
| 5. Offline CAM B gameplay readability approved (live Cathedral V7 engine validation acknowledged pending) & authorize Stage B | Board E | `[ ] APPROVE STAGE B  [ ] HOLD` |
