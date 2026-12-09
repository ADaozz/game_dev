# Cathedral HD-2D V9 — Material Design Language (`MATERIAL_DESIGN_LANGUAGE.md`)

> Every V9 surface obeys **Shape First, Texture Second** and is explicitly partitioned by **architectural role**, **detail budget**, **value range**, and **pixel-cluster vocabulary** so no two structural elements collapse into uniform camouflage.

---

## 1. Gothic Limestone Masonry Walls (`V9_Wall`)
- **Architectural Logic**: Staggered load-bearing ashlar courses of varied monumental block lengths (5–6 courses per 4m tile), real horizontal bed-joint alignment, subtle recessed cool-slate mortar seams (`1–2` art pixels wide, never uniform `#000` ink lines).
- **Surface Behavior**: Quiet, broad flat dressed interiors covering `>= 65%` of each stone face (`L ≈ 45–88`); restrained horizontal sedimentary stratification strictly aligned to stone bedding direction on selective blocks; small asymmetric corner chips only where masonry joins.
- **Forbidden**: Identical diagonal `///` corner highlights, grey/beige camo mottling, uniform block erosion, sinusoidal waves, high-frequency granite noise.

## 2. Columns, Capitals, Bases & Gothic Arch Mouldings (`V9_Column_Shaft` + `V9_Arch_Trim`)
- **Mandatory Structural Separation (Fixes E1.1's #1 Architectural Defect)**:
  - **Column Shaft (`V9_Column_Shaft`)**: Calm, solemn, monolithic dressed ashlar drum limestone with subtle horizontal bed seams and restrained vertical stability—ZERO diagonal camo blotches, ZERO painted cylinder highlights or dark fluting shadows (actual sculpted 3D geometry provides cylindrical & keeled form!).
  - **Architectural Moulding & Carved Trim Sheet (`V9_Arch_Trim`)**: Dedicated 4-band horizontal pixel-art architectural trim atlas mapped via explicit Blender UV islands strictly onto:
    1. **Band 1 (Capital Foliage & Abacus)**: Sculpted stepped Gothic capital leaves & crisp horizontal abacus molding.
    2. **Band 2 (Arch Voussoir & Stepped Moulding)**: Crisp recessed Gothic arch rib profiles & voussoir bevels.
    3. **Band 3 (Pier Necking & Cornice Course)**: Molded stringcourses, chamfered drip ledges, and ring collars.
    4. **Band 4 (Stepped Plinth Base)**: Heavy beveled dark-weathered base masonry anchoring piers to the floor.

## 3. Combat Arena Floor & Ceremonial Trim (`V9_Floor_Combat` + `V9_Floor_Border`)
- **Combat-First Value Budget**: Calm dark weathered-slate flagstones (`L ≈ 36–72`) with wide, quiet foot-worn interiors so the 128px Knight's dark boots, crimson cape, weapon swings, arterial blood trails, and golden parry sparks separate instantly.
- **Surface Articulation**: Large offset rectangular slabs (4×4 per 4m tile), gentle matte-to-satin roughness variation in Modes C/D (catching soft golden lantern & clerestory grazing sheen as seen in the target reference), subtle stepped edge wear, zero deep wall-like cracks or noisy mosaic patterns.
- **Ceremonial Border (`V9_Floor_Border`)**: Independent pixel-art carved stone & inlaid slate border trim strictly framing the combat perimeter and dais steps—never intruding into the active duel footing.

## 4. Hero Altar — Honed Mensa & Sculpted Religious Relief (`V9_Altar_Mensa` + `V9_Altar_Relief`)
- **Focal Hierarchy**: Brighter, more refined limestone family (`L ≈ 62–134`) than surrounding walls so the Hero Altar anchors Level 2 visual focus cleanly even in Mode A (Pure Albedo) and Mode B (Neutral Lighting).
- **Honed Mensa Tabletop (`V9_Altar_Mensa`)**: Calm, broad pale sacred limestone with minimal discrete calcite pixel clusters and crisp chamfered arris tooling—zero glossy bathroom marble, zero orange rust wash.
- **Sculpted Altar Front Relief (`V9_Altar_Relief`)**: Bold, readable Gothic blind-arcade & original Solar-Astrolabe sacred relief carved at mid-scale pixel clarity (3–6px architectural ribs, clear deep-shadowed recessed niches)—zero microscopic pattern soup that turns to noise at 32m CAM B.

## 5. Oxidized Antique Bronze & Wrought Iron (`V9_Metal_Bronze`)
- **Material Articulation (Not Yellow-Painted Stone!)**: Broad dark-to-mid metallic value planes (`#1F1A14 → #6B5434 → #9E7F4B`) with crisp, narrow **1–2px selective specular edge glints (`#D4B46E`)** placed strictly along curved rims, rivets, and structural ridges, balanced by distinct dark matte oxidized recesses (`#2E332B` subtle verdigris/soot).
- **Clean Structural Geometry**: Paired with bold sculpted Armillary rings and wrought-iron hanging chandeliers whose silhouettes read effortlessly at 160×90 thumbnail scale.

## 6. Ceremonial Crimson / Burgundy Fabric (`V9_Banner_Cloth`)
- **Weight & Drapery**: Heavy ecclesiastical oxblood-crimson velvet (`#221016 → #66222B → #86313A`) constructed from **3–4 broad vertical pixel fold masses** (ZERO speckled fabric noise, ZERO harsh `#000000` cartoon outlines!).
- **Original Sanctuary Iconography**: Bold, unmistakable Sun-Eye Astrolabe emblem woven in restrained muted antique-gold (`#9E7F4B / #C4A25D`)—readable at 1:1 CAM B gameplay scale.

## 7. Pixel-Authored Leaded Stained Glass (`V9_Stained_Glass`)
- **Medium Unity**: Authored natively as crisp dark-fantasy pixel art (NOT a downsampled high-res digital painting!), with clean orthogonal/staircase dark lead cames (`#181A24`), broad luminous jewel-toned color panels (midnight sapphire, warm liturgical amber, restrained ruby & violet), and an iconic central Sun-Eye + veiled figure composition whose silhouette reads cleanly even in 160×90 thumbnails.
