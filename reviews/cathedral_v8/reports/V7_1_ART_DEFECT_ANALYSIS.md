# Cathedral V7.1 Environment Art Defect Analysis (Root-Cause Diagnosis for V8 Overhaul)

**Baseline Audited**: `godot/scenes/test_chamber_v7_1_integration.tscn` (`1600×900`, `CAM_B_V7_1_FINAL`, Mode C & Mode B)  
**Direct 4× Visual Proof**: [OT2_vs_V7_1_4x_pixel_dissection_board.png](file:///d:/GameDev/cathedral-demo/art/environment/cathedral_v8/references/OT2_vs_V7_1_4x_pixel_dissection_board.png)  

---

## 1. Executive Verdict: Why V7.1 Still Reads as Low-Poly 3D PBR Rather Than True HD-2D

V7.1 successfully established monumental Gothic architectural proportions, fixed-camera combat readability, non-repeating material slots, and strong RTX 4060 Ti performance (`3.22 ms` / `310.9 FPS`). **However, side-by-side 1× and 4× nearest-neighbor inspection against official *Octopath Traveler II* screenshots exposes a fundamental stylistic gap:**

> In V7.1, the 2D sprites, embroidered purple banners, and Armillary texture read as deliberate pixel art, **while the surrounding walls, floor, columns, steps, altar, and arches read as smooth, softly filtered traditional low-poly 3D PBR surfaces.**

---

## 2. Ten Root-Cause Environment Art Defects in V7.1

| # | Defect Area | Observable Symptom in V7.1 (`01b_v7_1_cam_b_lifted_mode_c.png` & 4× Crops) | Root Engineering / Art Cause | V8 Corrective Direction |
|---|---|---|---|---|
| **1** | **Vanishing Pixel Clusters at CAM B Distance** | At 4× zoom on V7.1 apse walls, floor, and columns, surfaces appear smooth/interpolated rather than crisp pixel-art clusters (unlike the adjacent purple banner). | `384px / 4m = 96 px/m` causes `fwidth(p) > 1.0` at 22–35m distance; `sharp_uv` fades pixel snapping to `0`, falling back to smooth bilinear mipmaps; textures also carry micro-scale detail too fine for CAM B. | Run controlled `48 / 64 / 96 px/m` texel-density experiments at exact CAM B distance (Section 7) and author bold **Meso-scale** pixel clusters in Gate E1. |
| **2** | **Wall Stone Relies Mainly on Mortar Grid** | Apse wall blocks read as flat grey rectangles separated by mortar lines; geological strata, chipped bevels, and stone-plane sculpting disappear at gameplay scale. | V5 `Wall A v2` was refined to quiet low-contrast limestone; intra-block 3–4 value pixel planes and 1.5×–2× readable sedimentary bands were too subtle. | Gate E1 pilot wall masters test 1× / 1.5× / 2× medium-scale sedimentary strata & deliberate pixel-cluster bevels via WSL Codex CLI. |
| **3** | **Oblique Combat Floor Lacks Pixel Flagstone Identity** | Under CAM B's shallow angle (`~15°`), combat floor tiles blur into soft grey-brown stone gradients; the central medallion looks like a flat surface print rather than inlaid architectural stonework. | Oblique foreshortening + smooth low-contrast albedo + high texel density (`96 px/m`). | Gate E1 dedicated oblique-readability floor masters + Gate E2 true multi-tone stone inlay architecture for the Sun-Eye floor. |
| **4** | **Columns & Plinths Look Like Stacked Low-Poly Primitives** | Pier shafts look clean geometrically but texture planes read like smooth concrete; octagonal plinth tiers look like stacked geometric frustums with overly uniform sharp edges. | Smooth concrete-like column texture contrast + unweathered geometric plinth primitives lacking chipped stone bevels and carved relief depth. | Gate E1 chiseled pixel-cluster column master + Gate E2 sculpted pier plinths, capitals & carved stone Trim Sheet. |
| **5** | **Hero Altar Reads Like a Box with Applied Trim** | Altar silhouette is serviceable from afar, but close-up stonework lacks deep hand-carved pixel relief, substantial mensa slab weight, and cohesive stone-to-emblem craftsmanship (emblem reads as a bolted metallic wheel). | Generic flat mensa/dado stone surfaces + mechanical circular wheel emblem + flat box-cloth runners. | Gate E1 dedicated Hero Altar stone master + Gate E3 full Hero Asset architectural/carving/drapery overhaul. |
| **6** | **Oak Furniture (Prie-Dieu & Lectern) Lacks Craft Detail** | Cushion clipping was fixed in V7.1, but the velvet cushion is still a plain flat purple `StandardMaterial3D` box (`albedo_color` only, zero weave/stitching/indent!), and oak wood grain still relies on stretched box-projected UV. | Flat solid-color velvet material + uniform box-UV projection without independent end-grain or crafted joinery UVs. | Gate E3 bespoke Codex CLI oak + tufted velvet/book pixel masters + dedicated per-plank furniture UVs & mortise/tenon geometry. |
| **7** | **Armillary Celestial Core Looks Like a Glossy Marble** | Brass rings improved in V7, but the central celestial sphere still reads slightly glassy/glossy rather than a deep, layered starfield nebula core. | High glossy rim/specular response on simple sphere shader. | Gate E3 retuned antique bronze graduations + deep matte-rimmed multi-layered nebula starfield core. |
| **8** | **Moss & Ivy Still Feel Decal-Pasted / Repetitive** | V7.1 separated hierarchy cleanly, but moss decals remain flat quads derived from a single V5 moss sheet, lacking distinct lichen, crack weeds, dried leaves, and organic branching ivy silhouettes. | Reused 8 V5 cutout quads on flat planes + repeating V4 ivy curtains. | Gate E4 dedicated Codex CLI moss/lichen/crevice/branching-ivy pixel atlas with natural architectural distribution. |
| **9** | **Side Windows Use Procedural Grid Shader** | V7.1 replaced flat lavender placeholders with a shader diamond grid (`hd2d_v7_1_side_glass.gdshader`), which solves the placeholder eyesore but reads as a uniform mathematical diamond pattern. | Pure procedural SDF lozenge grid rather than handcrafted leaded glass panes with organic aging, mullions & uneven tint variation. | Gate E4 handcrafted pixel-art leaded side-window glass texture with organic soot/aging & true mullion architecture. |
| **10** | **Lighting Lacks OT2 Chiaroscuro Focus** | Even with Mode C grading, upper wall bays and side aisles remain slightly too uniformly lit compared to `ot2_ref_01` / `ot2_ref_02`, diluting miniature-diorama depth and focal drama. | Elevated cool ambient/sky fill + broad overhead readability fill flattening mid-distance value hierarchy. | Gate E6 4-mode review rig (`A Pure Albedo` → `B Neutral` → `C Artistic HD-2D` → `D Final Atmosphere`) building authentic chiaroscuro ONLY after pixel assets stand alone in Modes A & B. |

---

## 3. Summary Priority Map

1. **Immediate Lever (Gate E1 — Stop for Approval)**: Prove genuine *Octopath Traveler II*-grade deliberate pixel-cluster painting language on the **4 foundational stone masters** (Wall, Floor, Column, Hero Altar) generated via **local WSL Codex CLI**, verified at 1×, 4×, 5×5 tile, Pure Albedo, and CAM B gameplay scale.
2. **Do Not Over-Reach Before E1 Approval**: No batch PBR channel generation, no full-hall Blender rebuild, no combat/character modifications.
