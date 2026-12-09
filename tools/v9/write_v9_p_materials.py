# -*- coding: utf-8 -*-
"""Cathedral HD-2D V9 — Gate V9-P Pixel Craftsmanship Material Prompts & WSL Runners.

Generates 20 genuinely independent pixel-art material masters across 10 cathedral surface families
(2 distinct artistic candidates per family) via local WSL Codex CLI (`gpt-5.6-sol` + `image_gen`).
Every candidate obeys:
  - Shape First, Texture Second; deliberate multi-pixel clusters matching the 128px Knight.
  - Recoverable crisp native square pixel grid (~104x104 to 144x144 on 1024-1254px canvas).
  - Flat orthographic neutral albedo (zero baked directional lighting, zero perspective skew).
  - Exact value budget anchored to the V9 Art Bible & User Target HD-2D Cathedral Reference.
"""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(r"D:\GameDev\game_dev")
PDIR = ROOT / "assets/environment/cathedral_v9/prompts/materials"
RAW_REL = "assets/environment/cathedral_v9/raw_masters"
LOG_REL = "assets/environment/cathedral_v9/generation_logs/materials"
TOOLS_V9 = ROOT / "tools/v9"

for d in (PDIR, ROOT / RAW_REL, ROOT / LOG_REL, TOOLS_V9):
    d.mkdir(parents=True, exist_ok=True)

KNIGHT_1 = "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png"
KNIGHT_2 = "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png"
USER_REF = "assets/environment/cathedral_v9/references/user_target_hd2d_cathedral_ref.jpg"
CONCEPT_A = "assets/environment/cathedral_v9/concepts/v9_a_dir_a_sacred_monumentality_raw.png"
CONCEPT_B = "assets/environment/cathedral_v9/concepts/v9_a_dir_b_decayed_liturgical_beauty_raw.png"
CONCEPT_C = "assets/environment/cathedral_v9/concepts/v9_a_dir_c_occult_architectural_elegance_raw.png"
BAD_V8_COL = "assets/environment/cathedral_v8/raw_masters/e1_column_cand_a_chiseled_monolith_raw.png"
BAD_BANNER = "game/assets/textures/cathedral_v4/sacred_banner_albedo.png"
BAD_GLASS = "game/assets/textures/cathedral_v4/glass_center_albedo.png"

UNIVERSAL_V9_DIRECTION = """UNIVERSAL V9 ARTISTIC DIRECTION (NON-NEGOTIABLE):
Create an authentic, handcrafted, commercial-quality dark-fantasy pixel-art material master for an Octopath Traveler II-inspired HD-2D Gothic cathedral game.
Shape First, Texture Second. Establish clear architectural form, strong material identity, disciplined tonal grouping, and generous visual breathing room before adding fine details.
Construct every surface from intentional, readable pixel clusters and coherent connected color masses with crisp staircase boundaries, restrained discrete color ramps (10-16 purposeful tones), and selective 1-2px structural accents.
Match the pixel-art craftsmanship and cluster discipline of the attached 128px dark-fantasy Knight sprite — do NOT copy the knight's steel colors or character lighting into stone/fabric.
Target authored pixel grid: roughly 112x112 to 136x136 crisp uniform square pixel cells filling the entire square 1:1 canvas edge-to-edge (each pixel cell clearly ~8-10 screen pixels wide so native pixel grid recovery is lossless!).
CRITICAL TECHNICAL RULES:
- Flat 100% orthographic head-on surface texture (zero perspective foreshortening, zero 3D bevel preview frame, zero border margin, zero text, zero watermarks).
- Neutral base-albedo shading suitable for real-time 3D Forward+ lighting (zero dramatic baked spotlighting, zero harsh drop shadows).
- STRICTLY FORBIDDEN: photorealistic or downsampled painted stone, noisy camouflage mottling, repetitive identical diagonal top-left '///' corner highlight slashes, pure #000000 cartoon outlines, soft airbrushed gradients, blurred anti-aliased pixels, or noisy pixel confetti!
"""

HEADER = """Use the built-in `image_gen` tool (`imagegen` skill) to generate ONE brand-new 1:1 square handcrafted pixel-art game material master PNG.

HARD PIPELINE RULES:
1. You MUST invoke the built-in `image_gen` tool to create ONE crisp 1:1 square raster PNG.
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, post-process, or fake with Python/Pillow/SVG/Canvas.
3. Copy the EXACT unmodified raw PNG byte-for-byte from `$CODEX_HOME/generated_images/` to:
   `{out_rel}`
4. Verify with `file` and `sha256sum` that source and destination match byte-for-byte, and report original path, workspace path, dimensions, and SHA-256.

{universal}
"""

# Format: (id, refs_list, prompt_body)
MATERIALS = [
    # --- 1. GOTHIC LIMESTONE WALLS ---
    (
        "v9_wall_cand_a_warm_ash_ashlar",
        [KNIGHT_1, USER_REF, CONCEPT_A, BAD_V8_COL],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (match its crisp pixel-cluster discipline and mature dark-fantasy craft).
- Image 2 & Image 3: Target HD-2D Gothic cathedral stone aesthetic (sculpted rectangular warm-ash dressed ashlar blocks, solemn mid-dark tone).
- Image 4: EXPLICIT ANTI-EXAMPLE (reject its blotchy grey/beige camouflage mottling and busy mottled noise!).

SUBJECT: Seamless tileable 1:1 orthographic pixel-art albedo of **Monumental Warm-Ash Gothic Dressed Ashlar Limestone Wall** (representing 4m x 4m).
- Structure: 6 staggered horizontal courses of varied-length load-bearing rectangular ashlar stone blocks wrapping seamlessly across all 4 edges (top-bottom and left-right).
- Quiet Discipline: >= 65% of each stone block face MUST remain calm, broad, flat-dressed warm ash-taupe limestone (`#4B4640`, `#5C564E`, `#6D665C`, `#7D7569`, recessed mortar `#262426` and `#343235`). Keep luminance controlled in the solemn mid-dark range so warm lantern light and golden sunbeams sing against it!
- Craftsmanship: Crisp 1-2 art-pixel recessed cool-slate mortar lines (never pure black `#000`), subtle horizontal sedimentary bedding accents on ONLY select blocks, small varied asymmetric edge chips strictly along selective mortar corners—NEVER repeat the same diagonal highlight slash on every block!
- Zero camo splotches, zero smooth gradients, zero moss baked in (moss is a separate decal layer)."""
    ),
    (
        "v9_wall_cand_b_cool_slate_ashlar",
        [KNIGHT_1, USER_REF, CONCEPT_B, BAD_V8_COL],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (pixel-cluster craft benchmark).
- Image 2 & Image 3: Cool weathered Gothic cathedral ashlar sanctuary walls.
- Image 4: EXPLICIT ANTI-EXAMPLE (reject camo stone mottling!).

SUBJECT: Seamless tileable 1:1 orthographic pixel-art albedo of **Weathered Cool Ash-Slate Gothic Cathedral Wall** (4m x 4m) — substantially distinct from warm taupe walls!
- Structure: 5 staggered courses of monumental heavy ashlar blocks with subtle coursed thickness variation (alternating tall dressed courses and slightly narrower bonding course), seamless across all 4 borders.
- Palette & Value Budget: Deep solemn cool weathered slate-limestone (`#2C2F38`, `#3B3E47`, `#4C505A`, `#5E626B`, selective pale warm-ash mineral edge `#75777D`, recessed mortar `#1E2028`).
- Craftsmanship: Broad calm monolithic stone interiors (`>=70%` quiet flat cluster masses), delicate horizontal weathering bands near lower block edges, crisp stepped pixel edges on selective chiseled arrises. Zero noise confetti, zero diagonal highlight stamps, zero moss."""
    ),

    # --- 2. COLUMN SHAFTS (MONOLITHIC, ZERO CAMO, ZERO BAKED FLUTES) ---
    (
        "v9_column_shaft_cand_a_calm_ashlar_drum",
        [KNIGHT_1, USER_REF, CONCEPT_A, BAD_V8_COL],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (pixel-cluster craft benchmark).
- Image 2 & Image 3: Tall carved Gothic cathedral pier shafts (calm dressed stone drums).
- Image 4: EXPLICIT ANTI-EXAMPLE — our previous V8 Column A FAILED because it had busy beige-and-grey camouflage blobs that looked like marbleized camo when wrapped onto 3D pillars!

SUBJECT: Seamless tileable 1:1 orthographic pixel-art albedo of **Calm Monolithic Dressed Limestone Column Drum Shaft** (wraps horizontally around sculpted 3D Gothic piers).
- Structure: 5 clean horizontal stacked cylindrical masonry drum courses separated by crisp thin 1-2px horizontal bed joints, with subtle vertical staggered masonry joints (only 2-3 per course).
- Surface Discipline: Extremely calm, dignified, structurally quiet dressed warm-ash stone (`#3F3B37`, `#514C46`, `#625C54`, `#736C62`, mortar `#252326`). Broad uninterrupted vertical load-bearing stone planes (`>=75%` clean quiet clusters!) with restrained fine vertical chisel-tooling pixel strokes.
- CRITICAL: ZERO camouflage patches, ZERO painted cylinder highlights/shading (3D geometry & Forward+ lights provide cylindrical shading!), ZERO painted vertical flutes, ZERO diagonal corner highlight stamps!"""
    ),
    (
        "v9_column_shaft_cand_b_weathered_monolith",
        [KNIGHT_1, USER_REF, CONCEPT_C, BAD_V8_COL],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (pixel craft benchmark).
- Image 2 & Image 3: Sculpted pale-ash & cool-slate cathedral pier masonry.
- Image 4: EXPLICIT ANTI-EXAMPLE (reject camo blobs completely!).

SUBJECT: Seamless tileable 1:1 orthographic pixel-art albedo of **Weathered Silver-Slate Monolithic Pier Shaft Stone** — cooler, slightly brighter sculptural contrast against dark charcoal-slate aisles (Direction B/C).
- Structure: 4 tall monolithic dressed limestone pier drums with crisp horizontal bedding seams and subtle recessed stone collar lines, seamless horizontally and vertically.
- Palette: Controlled aged cool bone-slate limestone (`#363840`, `#484B54`, `#5C6069`, `#71747B`, selective pale arris `#84868B`, seam `#20222A`).
- Craftsmanship: Broad calm vertical dressed faces with quiet tonal clustering, minimal fine weathered micro-pitting only near horizontal seams. Zero camo mottling, zero painted lighting gradients, zero cartoon black outlines."""
    ),

    # --- 3. ARCHITECTURAL MOULDING / CAPITAL / ARCH / PLINTH TRIM SHEET ---
    (
        "v9_arch_trim_cand_a_gothic_foliate",
        [KNIGHT_1, USER_REF, CONCEPT_A],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (pixel-cluster craft benchmark).
- Image 2 & Image 3: Carved Gothic column capitals, stepped pointed arch voussoirs, horizontal pier collar cornices, and heavy stepped pier plinth bases!

SUBJECT: Seamless horizontally-tileable 1:1 orthographic pixel-art **4-Band Gothic Architectural Trim Atlas** (used strictly on separated UV islands of capitals, arches, cornices, and bases!).
Divide the square canvas cleanly into **4 EQUAL HORIZONTAL STRIPS (each exactly 25% of canvas height, tiling seamlessly left-to-right)**:
1. **TOP STRIP (0%–25% height) — Carved Gothic Capital & Abacus**: Bold stepped rectangular top abacus molding above sculpted stylized medieval stone acanthus-leaf capital brackets (readable mid-scale pixel shapes, warm ash limestone `#423D38` to `#8C8272`).
2. **SECOND STRIP (25%–50% height) — Stepped Gothic Arch Voussoirs**: Crisp wedge-block dressed stone voussoirs bounded by recessed chamfered molding channels and fine bead fillet along top & bottom edges.
3. **THIRD STRIP (50%–75% height) — Pier Necking Collar & Cornice**: Clean horizontal projecting stone stringcourse with crisp stepped bevel planes, subtle dentil blocks, and shadow groove below.
4. **BOTTOM STRIP (75%–100% height) — Heavy Stepped Plinth Base**: Massive grounded dark-weathered beveled plinth ashlar blocks (`#2A282B` to `#5B554D`) with heavy bottom footing ledge.
- Crisp horizontal separation between the 4 strips, consistent square pixel grid across all 4 strips, ZERO text labels, ZERO border frame, ZERO perspective!"""
    ),
    (
        "v9_arch_trim_cand_b_occult_chamfer",
        [KNIGHT_1, USER_REF, CONCEPT_C],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (pixel craft benchmark).
- Image 2 & Image 3: Two-tone sculpted dark-basalt arch mouldings, geometric chamfered capitals, and celestial-sanctuary stonework.

SUBJECT: Seamless horizontally-tileable 1:1 orthographic pixel-art **4-Band Sculpted Dark-Slate & Ash Architectural Trim Atlas** (substantially distinct from Band A — darker basalt-slate sculptural moldings with subtle antique-bronze fillet accents!).
Divide the square canvas cleanly into **4 EQUAL HORIZONTAL STRIPS (each exactly 25% height, seamless left-to-right)**:
1. **TOP STRIP (0%–25%) — Faceted Gothic Capital & Astragal**: Sculpted geometric pointed-trefoil stone capital reliefs topped by crisp beveled abacus cornice (`#343740` to `#7C7F86`).
2. **SECOND STRIP (25%–50%) — Dark Basalt Arch Rib & Voussoir**: Deep charcoal-slate stepped arch rib blocks (`#23262E` to `#565A64`) with crisp beveled rib edges and recessed shadow flute.
3. **THIRD STRIP (50%–75%) — Molded Cornice & Bronze Fillet**: Dark weathered stone stringcourse with a restrained 2-pixel inlaid tarnished antique-bronze trim groove (`#6B5434` / `#9E7F4B`).
4. **BOTTOM STRIP (75%–100%) — Heavy Chamfered Basalt Plinth**: Massive dark-slate stepped pier footing stone (`#1D2027` to `#484C56`) with crisp stepped drip-bevel.
- Uniform square pixel grid, flat orthographic albedo, ZERO text, ZERO frame, ZERO gradients."""
    ),

    # --- 4. COMBAT ARENA FLOOR ---
    (
        "v9_floor_combat_cand_a_dark_slate_flags",
        [KNIGHT_1, KNIGHT_2, USER_REF, CONCEPT_A],
        """REFERENCE IMAGES:
- Image 1 & Image 2: Immutable 128px Knight (this floor sits DIRECTLY beneath his dark-steel boots and crimson cloak during active boss combat!).
- Image 3 & Image 4: Calm dark weathered-slate cathedral nave flagstones.

SUBJECT: Seamless tileable 1:1 orthographic top-down pixel-art albedo of **Calm Dark Weathered-Slate Combat Arena Flagstones** (4m x 4m).
- Layout: Large staggered rectangular cathedral flagstones (4x4 slabs per tile) with clean, understated 1-2px recessed mortar joints (`#181A21`) wrapping seamlessly across all 4 edges.
- Combat-First Quiet Budget: Luminance strictly dark-to-low-mid (`#23262F`, `#2D313B`, `#383C46`, `#454952`, rare subtle worn pale-ash slab edge `#565A62`)! >= 80% of every slab interior MUST be calm, broad, foot-worn matte-to-satin stone color masses so the Knight's silhouette, crimson cape, silver weapon arcs, and golden combat VFX read instantly!
- Craftsmanship: Restrained stepped edge wear and gentle warm-vs-cool subtle slab hue variation (slate charcoal vs muted ash-brown stone). ZERO busy mosaic tile patterns, ZERO deep jagged wall cracks, ZERO bright white sparkles, ZERO moss."""
    ),
    (
        "v9_floor_combat_cand_b_ash_basalt_slabs",
        [KNIGHT_1, KNIGHT_2, USER_REF, CONCEPT_B],
        """REFERENCE IMAGES:
- Image 1 & Image 2: 128px Knight benchmark (combat footing clarity!).
- Image 3 & Image 4: Worn ancient cathedral sanctuary paving stones (Direction B).

SUBJECT: Seamless tileable 1:1 orthographic top-down pixel-art albedo of **Ancient Worn Basalt-Ash Sanctuary Flagstones** (4m x 4m) — warmer muted ash-charcoal stone tone than Candidate A!
- Layout: Monumental offset ashlar paving slabs (3-4 broad courses) with slightly irregular foot-worn joint corners, seamless on all 4 edges.
- Palette: Controlled dark ash-umber & weathered charcoal stone (`#212126`, `#2D2C30`, `#3A383C`, `#484547`, rare subtle dusty worn slab center `#575350`, joints `#16161B`).
- Craftsmanship: Deliberate quiet multi-pixel tonal islands evoking centuries of footsteps, crisp pixel-staircase bevel hints along selective edges, ZERO busy noise, ZERO painted puddle glare (water/sheen comes from real-time Forward+ roughness!)."""
    ),

    # --- 5. CEREMONIAL FLOOR BORDER TRIM ---
    (
        "v9_floor_border_cand_a_carved_stone_trim",
        [KNIGHT_1, USER_REF, CONCEPT_A],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite.
- Image 2 & Image 3: Perimeter inlaid cathedral floor border framing the open combat flagstones.

SUBJECT: Seamless horizontally-tileable 1:1 orthographic top-down pixel-art **Ceremonial Stone & Slate Floor Border Trim** (tiles seamlessly left-to-right; stacked cleanly as a wide framing band).
- Composition: Symmetrical top-to-bottom ceremonial paving strip composed of:
  - Outer dark dressed slate curb stones (`#252830` / `#343842`)
  - Crisp recessed mortar channels
  - Central broad carved warm-ash limestone runner strip (`#4E4942` / `#625C52`) inlaid with restrained repeating dark-slate & muted antique-bronze geometric lozenge/cross motifs (`#7D633A` / `#9E7F4B`) that remain subtle and low-contrast so they NEVER fight gameplay readability!
- Crisp square pixel grid, flat top-down albedo, zero neon gold, zero harsh black outlines, zero gradients."""
    ),
    (
        "v9_floor_border_cand_b_astrolabe_inlay",
        [KNIGHT_1, USER_REF, CONCEPT_C],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite.
- Image 2 & Image 3: Heretical astronomical sanctuary floor border inlay (Direction C).

SUBJECT: Seamless horizontally-tileable 1:1 orthographic top-down pixel-art **Basalt & Oxidized-Bronze Celestial Floor Border Trim** (tiles seamlessly left-to-right).
- Composition: Deep dark basalt curb slabs (`#1E2129` / `#2E323C`) framing two parallel thin inlaid tarnished-bronze tracks (`#6E5532` / `#9A7B48`) with periodic subtle compass-star and crescent stone inlays carved cleanly at bold 4-8px readable pixel scale!
- Restrained dark value budget matching the combat floor, crisp handcrafted pixel clusters, flat top-down albedo, zero glow, zero perspective."""
    ),

    # --- 6. HERO ALTAR HONED MENSA ---
    (
        "v9_altar_mensa_cand_a_honed_sacred_limestone",
        [KNIGHT_1, USER_REF, CONCEPT_A],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite.
- Image 2 & Image 3: Monumental pale dressed-limestone Hero Altar tabletop (Level 2 Focal Hierarchy — brighter & finer-dressed than nave walls!).

SUBJECT: Seamless tileable 1:1 orthographic pixel-art albedo of **Honed Sacred Pale Limestone Altar Mensa Stone** (2m x 2m fine dressed sanctuary stone).
- Value & Palette: Noticeably more refined and luminous than nave walls (`#635D54`, `#787065`, `#8E8577`, `#A39989`, subtle fine pale edge highlight `#B5AB99`, recessed fine hairline joint `#3E3A36`) so the Hero Altar anchors visual focus naturally even in Pure Albedo Mode A!
- Craftsmanship: Broad, quiet, velvety honed monumental limestone slabs (2x2 large seamless blocks) with refined beveled chamfer border tooling, very sparse discrete pale calcite pixel clusters, and subtle aged ceremonial patina along joints. ZERO bathroom marble veins, ZERO bright orange rust stains, ZERO noisy granite speckles."""
    ),
    (
        "v9_altar_mensa_cand_b_ivory_ash_slab",
        [KNIGHT_1, USER_REF, CONCEPT_B],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite.
- Image 2 & Image 3: Venerable aged bone-ash cathedral altar stone (Direction B/C).

SUBJECT: Seamless tileable 1:1 orthographic pixel-art albedo of **Aged Bone-Ash Honed Sanctuary Altar Limestone** (2m x 2m) — cooler antique-ivory ash tone with solemn candle-aged edge character.
- Palette: Controlled dignified pale weathered limestone (`#575658`, `#6E6C6C`, `#85827E`, `#9C978E`, rare crisp arris `#AEA89C`, fine carved joint `#35353B`).
- Craftsmanship: Large monolithic dressed altar slabs with crisp double-stepped incised perimeter tooling groove, calm broad quiet stone interiors (`>=75%` clean cluster masses), restrained hairline weathering. Zero marble swirl, zero cartoon black outline."""
    ),

    # --- 7. SCULPTED ALTAR FRONT RELIEF ---
    (
        "v9_altar_relief_cand_a_gothic_arcade_sun",
        [KNIGHT_1, USER_REF, CONCEPT_A],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (pixel cluster scale benchmark).
- Image 2 & Image 3: Carved stone Hero Altar front face with Gothic arcade niches and central celestial medallion!

SUBJECT: Orthographic front-elevation 1:1 square pixel-art albedo of **Sculpted Gothic Limestone Hero Altar Front Relief Panel** (maps cleanly across the vertical front of our Hero Altar!).
- Shape-First Composition (MUST read cleanly from 32m gameplay camera!):
  - Heavy horizontal stepped top cornice molding & stepped bottom base plinth.
  - Bold central recessed square sanctuary frame housing an iconic, clean **carved Solar-Astrolabe Sunburst Medallion** (`>=4px` bold pixel stone ribs, deep recessed dark-ash background `#2B2828` making the pale carved stone relief `#8E8577 / #ABA08E` pop!).
  - Flanking left & right twin pointed Gothic blind-arcade niches with crisp stepped columns and trefoil cusps.
- CRITICAL: Bold mid-scale carved pixel masonry shapes ONLY — ZERO microscopic ornamental pattern soup that dissolves into grey mud at camera distance! Flat neutral lighting, zero baked cast shadows from external lights."""
    ),
    (
        "v9_altar_relief_cand_b_eclipse_sanctuary",
        [KNIGHT_1, USER_REF, CONCEPT_C],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite.
- Image 2 & Image 3: High-contrast dark-basalt recessed altar panel with pale stone & antique-bronze Solar Eclipse relief (Direction C)!

SUBJECT: Orthographic front-elevation 1:1 square pixel-art albedo of **Two-Tone Carved Limestone & Basalt Eclipse Altar Relief Panel**.
- Shape-First Composition:
  - Pale dressed limestone outer pilasters, stepped cornice, and heavy base (`#6E6B68` to `#A59E92`).
  - Deep charcoal-basalt recessed central & side panels (`#1E2129` / `#2B2F3A`) framing a bold, unmistakable inlaid **antique-bronze & pale-stone Solar Eclipse ring with flanking lunar crescents** (`#8F7040` / `#C4A25D`).
- High focal readability at 160x90 thumbnail scale, bold pixel clusters, zero tiny cluttered filigree, zero `#000` cartoon outlines."""
    ),

    # --- 8. OXIDIZED ANTIQUE BRONZE & WROUGHT IRON ---
    (
        "v9_metal_bronze_cand_a_antique_armillary",
        [KNIGHT_1, USER_REF, CONCEPT_A],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (STUDY how his dark-steel armor uses broad dark-to-mid metallic value planes + crisp narrow 1-2px specular rim glints — apply that exact metallic pixel-art discipline to antique bronze!).
- Image 2 & Image 3: Antique bronze Armillary Sphere rings and wrought-iron cathedral chandeliers.

SUBJECT: Seamless horizontally-tileable 1:1 orthographic pixel-art **Oxidized Antique Bronze & Engraved Astrolabe Trim Sheet** (4 clean horizontal metallic strips for Armillary rings, chandelier hoops, rivets, and brazier bowls).
- Material Articulation (MUST read unmistakably as aged metal, NOT yellow-painted stone!):
  - Strip 1 (0–25%): Engraved antique bronze celestial astrolabe ring band with crisp notched degree ticks & recessed oxidized dark grooves (`#211B15`, `#473723`, `#755B37`, `#A3824B`, selective 1-2px glint `#D8BA74`).
  - Strip 2 (25–50%): Hammered antique dark bronze sheet with subtle recessed verdigris-patina crevices (`#2E3832`) and crisp beveled metallic ridges.
  - Strip 3 (50–75%): Heavy dark wrought-iron cathedral chandelier hoop & riveted iron strapwork (`#191B20`, `#2E323A`, `#484E59`, crisp steel-iron rivet glint `#7E8591`).
  - Strip 4 (75–100%): Fluted bronze candlestick / relic pedestal collar with bold metallic value jumps.
- Crisp uniform square pixel grid, flat orthographic sheet, zero text, zero frame."""
    ),
    (
        "v9_metal_bronze_cand_b_patinated_brass_iron",
        [KNIGHT_1, USER_REF, CONCEPT_B],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (metallic pixel-cluster craft benchmark).
- Image 2 & Image 3: Patinated ancient cathedral bronze censers, tarnished brass rings, and weathered ironwork (Direction B).

SUBJECT: Seamless horizontally-tileable 1:1 orthographic pixel-art **Tarnished Verdigris-Bronze & Aged Wrought-Iron Trim Sheet** (4 clean horizontal strips — more heavily oxidized & ancient than Candidate A!).
- Strip 1 (0–25%): Tarnished celestial brass ring with recessed dark soot/verdigris calibration marks (`#2D3934` patina, `#5B492E` bronze, `#8E7447` lit ridge, narrow `#C8AD6E` glint).
- Strip 2 (25–50%): Ancient patinated bronze plate with broad dark-bronze planes and selective oxidized turquoise-olive crevices along riveted seams.
- Strip 3 (50–75%): Forged black-iron Gothic chain-link & banded iron collar texture (`#16181E` to `#565C68`).
- Strip 4 (75–100%): Cast dark bronze filigree band with bold readable 3-4px geometric arches.
- Crisp uniform square pixel grid, zero smooth airbrush, zero text."""
    ),

    # --- 9. CEREMONIAL CRIMSON / BURGUNDY BANNER CLOTH ---
    (
        "v9_banner_cloth_cand_a_oxblood_suneye",
        [KNIGHT_1, USER_REF, CONCEPT_A, BAD_BANNER],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (STUDY how his dark-crimson cloak uses rich heavy oxblood folds with ZERO black cartoon outlines!).
- Image 2 & Image 3: Tall crimson-and-gold liturgical banners hanging cleanly between Gothic piers.
- Image 4: EXPLICIT ANTI-EXAMPLE — our old `sacred_banner_albedo.png` FAILED because of harsh `#000000` black cartoon outlines, pillow-shaded bright yellow, and busy speckled brocade noise!

SUBJECT: Orthographic flat front-view 1:1 pixel-art albedo of **Heavy Oxblood-Crimson Ceremonial Sanctuary Banner Fabric** (fills canvas edge-to-edge as a vertical ecclesiastical banner textile).
- Drapery & Weight: Rich heavy ecclesiastical oxblood velvet (`#240E14`, `#3D161F`, `#5C2029`, `#7A2C34`, selective muted highlight `#943B41`) organized into **3-4 broad, solemn vertical cloth fold masses** — ZERO speckled noise, ZERO busy floral wallpaper pattern, ZERO `#000000` outlines!
- Iconography: Clean vertical muted antique-gold woven border trim (`#6B532F` / `#9E7F4B` / `#C4A460`) framing a bold, unmistakable original **Sun-Eye Celestial Compass emblem** in the upper-center and smaller diamond star near the bottom — clean crisp pixel shapes readable at 32m gameplay distance!"""
    ),
    (
        "v9_banner_cloth_cand_b_burgundy_eclipse",
        [KNIGHT_1, USER_REF, CONCEPT_B, BAD_BANNER],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (crimson cloak drapery craft).
- Image 2 & Image 3: Weathered dark burgundy liturgical banners (Direction B/C).
- Image 4: EXPLICIT ANTI-EXAMPLE (reject `#000` outlines, pillow-shaded yellow, and noisy speckles!).

SUBJECT: Orthographic flat front-view 1:1 pixel-art albedo of **Weathered Deep Burgundy-Wine Ecclesiastical Banner Cloth** — darker, more solemn and time-aged than Candidate A!
- Drapery: Deep plum-oxblood heavy woven wool/velvet (`#1E0D14`, `#33141E`, `#4E1E2A`, `#682834`, restrained weathered thread `#7E3843`) shaped with 3 broad vertical drapery folds and subtle worn fabric edge texture near the bottom hem.
- Iconography: Restrained tarnished antique-gold border frame and stark original **Heretical Solar Eclipse & Vertical Astrolabe Axis sigil** woven in bold 3-5px crisp pixel embroidery (`#665031`, `#8E7245`, `#B6975E`). Zero `#000` outlines, zero cartoon gloss."""
    ),

    # --- 10. PIXEL-AUTHORED LEADED STAINED GLASS ---
    (
        "v9_stained_glass_cand_a_suneye_oracle",
        [KNIGHT_1, USER_REF, CONCEPT_A, BAD_GLASS],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (PRIMARY pixel-art medium & cluster craft benchmark!).
- Image 2 & Image 3: Luminous cathedral stained glass focal centerpiece.
- Image 4: EXPLICIT ANTI-EXAMPLE — our old `glass_center_albedo.png` FAILED because it was a smooth painterly digital illustration downsampled into pixels, clashing horribly with pixel art!

SUBJECT: Orthographic flat front-view 1:1 pixel-art **Gothic Lancet Leaded Stained Glass Window Master** — authored 100% natively as crisp handcrafted dark-fantasy pixel art!
- Medium Unity: Every pane is built from clean, deliberate square pixel clusters separated by crisp orthogonal and staircase-stepped **dark charcoal lead cames (`#14161F` / `#222533`)** — ZERO soft painterly brush gradients, ZERO smooth anime shading!
- Composition (fills 1:1 panel cleanly inside a pointed Gothic lancet arch frame):
  - Upper crowning sunburst & unmistakable **All-Seeing Sun-Eye** in luminous warm amber-gold (`#D99B38`, `#F2C96B`, `#FFF0B8`) radiating stepped golden shafts across deep midnight-sapphire sky panes (`#1B2D5C`, `#2A4888`, `#4670B8`).
  - Central solemn **veiled robed oracle silhouette** in restrained liturgical violet & muted ruby-crimson glass panes (`#4A2558`, `#784086`, `#8C2838`) holding raised arms in solemn blessing.
  - Geometric diamond-quarry sapphire & amber border panes along outer margins.
- Must read effortlessly at 160x90 thumbnail scale while showing crisp handcrafted pixel cames and glass facets up close!"""
    ),
    (
        "v9_stained_glass_cand_b_celestial_lancet",
        [KNIGHT_1, USER_REF, CONCEPT_C, BAD_GLASS],
        """REFERENCE IMAGES:
- Image 1: 128px Knight sprite (pixel-art craft benchmark).
- Image 2 & Image 3: Flanking Gothic stained glass lancets & celestial astronomical stained glass (Direction C).
- Image 4: EXPLICIT ANTI-EXAMPLE (reject blurry painterly illustration!).

SUBJECT: Orthographic flat front-view 1:1 pixel-art **Astronomical Sanctuary Flanking Lancet Stained Glass Master** — natively handcrafted crisp dark-fantasy pixel art for flanking windows & rose tracery!
- Construction: Crisp stepped dark lead cames (`#14161F`) dividing broad organized jewel-like pixel glass panes (NO tiny muddy noise, NO smooth airbrushing).
- Composition: Tall pointed Gothic lancet design featuring an upper **radiant astrolabe star & crescent celestial wheel** in warm liturgical gold (`#C98C2E`, `#EFC260`) pouring diagonal stepped gold light bands through rich midnight-cobalt & twilight-indigo glass (`#16244A`, `#243F7A`, `#3C63A8`), framed by subtle antique-ruby & desaturated plum border lozenges (`#6E2232`, `#583366`).
- Clean silhouette, bold pixel color-blocking, zero gaudy neon magenta/cyan."""
    ),
]


def main() -> None:
    batch_size = 4
    batches = [MATERIALS[i:i + batch_size] for i in range(0, len(MATERIALS), batch_size)]

    for mid, refs, body in MATERIALS:
        out_rel = f"{RAW_REL}/{mid}_raw.png"
        p = PDIR / f"{mid}.md"
        p.write_text(
            HEADER.format(out_rel=out_rel, universal=UNIVERSAL_V9_DIRECTION) + "\n" + body + "\n",
            encoding="utf-8",
        )
        sh = TOOLS_V9 / f"run_v9_p_{mid}.sh"
        ref_flags = " \\\n".join([f'  -i "{r}"' for r in refs])
        lines = [
            "#!/usr/bin/env bash",
            "set -u",
            'export PATH="/home/neo/.nvm/versions/node/v26.13.1/bin:$PATH"',
            'if [ -z "${https_proxy:-}" ]; then',
            '  _wsl_host_ip="$(ip route show 2>/dev/null | awk \'/default/ {print $3; exit}\')"',
            '  if [ -n "$_wsl_host_ip" ]; then',
            '    export http_proxy="http://${_wsl_host_ip}:12450"',
            '    export https_proxy="http://${_wsl_host_ip}:12450"',
            '    export all_proxy="http://${_wsl_host_ip}:12450"',
            '    export HTTP_PROXY="$http_proxy"',
            '    export HTTPS_PROXY="$https_proxy"',
            '    export ALL_PROXY="$all_proxy"',
            '    export no_proxy="localhost,127.0.0.1,::1"',
            '    export NO_PROXY="$no_proxy"',
            '  fi',
            'fi',
            'mkdir -p "$HOME/.codex/generated_images"',
            'cd /mnt/d/GameDev/game_dev',
            f'if [ -s "{out_rel}" ]; then echo "[V9-P] SKIP existing {mid}"; exit 0; fi',
            f'echo "[V9-P] >>> Generating {mid} via local WSL Codex CLI (gpt-5.6-sol + image_gen)..."',
            'codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \\',
            f'{ref_flags} \\',
            '  --json \\',
            f'  -o "{LOG_REL}/{mid}_last_msg.txt" \\',
            f'  - < "assets/environment/cathedral_v9/prompts/materials/{mid}.md" \\',
            f'  > "{LOG_REL}/{mid}.jsonl" \\',
            f'  2> "{LOG_REL}/{mid}_stderr.log"',
            'EC=$?',
            f'echo "[V9-P] <<< {mid} exit=$EC file=$(ls -lh "{out_rel}" 2>&1 || echo MISSING)"',
            'exit $EC',
        ]
        with open(sh, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")

    for bi, b in enumerate(batches, start=1):
        bsh = TOOLS_V9 / f"run_v9_p_batch_{bi}.sh"
        blines = ["#!/usr/bin/env bash", "set -u", f'echo "=== V9-P BATCH {bi} ({len(b)} parallel) ==="', "PIDS=()"]
        for mid, _, _ in b:
            blines.append(f'bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_{mid}.sh &')
            blines.append('PIDS+=($!)')
        blines.append('FAIL=0')
        blines.append('for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done')
        blines.append(f'echo "=== V9-P BATCH {bi} DONE (failures=$FAIL) ==="')
        blines.append('exit $FAIL')
        with open(bsh, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(blines) + "\n")

    print(f"Wrote {len(MATERIALS)} V9-P prompts + {len(batches)} parallel batch runners OK")


if __name__ == "__main__":
    main()
