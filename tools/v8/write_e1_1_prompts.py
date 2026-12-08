"""Generate Gate E1.1 Character-Driven Pixel-Art prompts & WSL Codex CLI queues (Rev 2 — Knight-Grade Craft).

Rev 2 art-direction improvements learned from Pilot Wall A rejection:
  - Eliminated simplistic 16-bit flat brick feel and repetitive identical top-left `///` highlight clichés.
  - Enforces mature, sophisticated dark-fantasy pixel-cluster modeling directly matching the attached
    Knight sprites (`knight_body_128px_4x.png`, `knight_combat_body_128px_4x.png`): nuanced cool-to-warm
    hue shifting across 5-7 discrete limestone tones, organic hand-dressed stone contours, irregular
    selective 1-2px chiseled accents, broad quiet negative-space planes, and sharp orthogonal square pixels.
  - Produces 2 genuinely independent artistic candidates (Cand A: bold explicit pixel clusters ~104-128px
    authored grid; Cand B: high-fidelity refined pixel craftsmanship ~128-160px authored grid) across:
    Wall, Floor Flagstones, Floor Ceremonial Trim Sheet, Column Limestone, Altar Honed Tabletop, and
    Altar Carved Structural Limestone.
  - 100% genuine local WSL Codex CLI (`gpt-5.6-sol` + built-in `image_gen`).
"""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(r"D:\GameDev\game_dev")
PDIR = ROOT / "assets/environment/cathedral_v8/prompts/e1_1"
OUT_RAW_REL_DIR = "assets/environment/cathedral_v8/art_masters/e1_1"
LOG_REL_DIR = "assets/environment/cathedral_v8/generation_logs/e1_1"
TOOLS_V8 = ROOT / "tools/v8"

PDIR.mkdir(parents=True, exist_ok=True)
(ROOT / OUT_RAW_REL_DIR).mkdir(parents=True, exist_ok=True)
(ROOT / LOG_REL_DIR).mkdir(parents=True, exist_ok=True)

KNIGHT_REF_1 = "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png"
KNIGHT_REF_2 = "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png"

GLOBAL_HEADER = """Use the built-in `image_gen` tool (`imagegen` skill) to generate ONE brand-new square raster PNG pixel-art environment texture master for Cathedral HD-2D V8 Gate E1.1.

REFERENCE IMAGE ROLES (4 attached images in exact order):
- Attached Image 1 (`knight_body_128px_4x.png`) & Attached Image 2 (`knight_combat_body_128px_4x.png`):
  PRIMARY INTERNAL PIXEL-ART CRAFTSMANSHIP BENCHMARK. This environment surface MUST belong to the EXACT SAME high-craft dark-fantasy pixel-art game as this knight!
  Study the knight's pixel-art mastery: mature grounded proportions, sophisticated cool-to-warm hue shifting across discrete tonal steps, deliberately constructed interlocking multi-pixel clusters, crisp staircase-shaped silhouettes and planes, selective 1-pixel and 2-pixel structural accents, high artistic detail WITHOUT photorealistic surface rendering, and razor-sharp square pixel edges with ZERO anti-aliasing or airbrush blur!
  CRITICAL: Transfer ONLY the knight's dark-fantasy pixel-art craftsmanship, cluster intelligence, and crisp pixel-grid authorship — do NOT copy the knight's figure, black-steel/crimson palette, metallic specular glares, or baked character lighting into stone albedo! Environment surfaces must remain calmer and lower-contrast than the knight so combat readability stays clean.
- Attached Image 3 (Octopath Traveler II screenshot):
  External reference for HD-2D Gothic architectural dignity, weathered stone palette restraint, and environmental storytelling (do NOT copy its layout, UI, characters, bloom, or directional lighting).
- Attached Image 4 (Prior V8 E1 candidate):
  Structural/subject reference ONLY — IT FAILED P0 REVIEW because it looked like smooth downsampled realistic stone painting. Completely RE-AUTHOR this subject from scratch in the Knight's authentic handcrafted dark-fantasy pixel-art medium!

HARD PIPELINE RULES:
1. You MUST invoke the built-in `image_gen` tool to create ONE square 1:1 raster PNG (`1024x1024` or similar native square output).
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, post-process, resize, or fake the image using Python, Pillow, SVG, HTML, Canvas, or procedural scripts.
3. After `image_gen` generates the PNG under `$CODEX_HOME/generated_images/`, copy the EXACT unmodified raw PNG (byte-for-byte, ZERO re-encoding or edits) to:
   `{out_rel}`
4. Verify with `file` and `sha256sum` that source and destination match byte-for-byte, and report original path, workspace path, dimensions, and SHA-256.

MANDATORY PIXEL-ART VISUAL LANGUAGE (P0 ACCEPTANCE CRITERION):
- Authored as TRUE HANDCRAFTED HIGH-FIDELITY DARK-FANTASY PIXEL ART from the very first pixel — NEVER a realistic or painted stone texture pixelated afterward!
- Every authored pixel MUST sit on a clean, crisp, orthogonal square pixel grid (displayed zoomed cleanly so every square pixel cell is unmistakable, with hard 90-degree pixel boundaries, ZERO anti-aliasing, ZERO smooth painterly gradients, ZERO airbrushed blur, ZERO subpixel scanned-stone noise).
- High-craft dark-fantasy pixel sophistication (NOT simplistic 8-bit/16-bit clip-art, NOT Minecraft noise blocks, NOT flat uniform rectangles!): use 5 to 7 carefully hue-shifted discrete limestone tones (deep cool slate-charcoal crevices -> cool blue-grey weathered stone shadows -> dignified neutral dove-grey limestone body -> subtle warm ash-ivory weathered planes -> rare selective 1-2px pale chiseled bevel accents).
- NEVER place identical repetitive diagonal highlight slashes (`///`) in the top-left corner of every stone! All highlights, chips, strata, and edge wear must be varied, organic, asymmetric, and selective!
- NEVER draw uniform thick black outlines around every stone block! Mortar seams must be narrow, recessed, tonally modulated dark slate-grey joints with subtle natural breaks.
- Strictly flat orthographic ALBEDO: NO camera perspective, NO cast shadows, NO baked directional spotlights, NO text, borders, frames, UI, or characters.
"""

SPECS = [
    # ------------------------------------------------------------------
    # 1. WALL (2 independent high-craft dark-fantasy pixel-art candidates)
    # ------------------------------------------------------------------
    (
        "e1_1_wall_cand_a_bold_clusters",
        f"{OUT_RAW_REL_DIR}/e1_1_wall_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_05_undercroft_masonry_flagstones.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_wall_cand_b_quiet_dressed_raw.png",
        """ASSET PROMPT — GOTHIC LIMESTONE WALL — CANDIDATE A (BOLD EXPLICIT DARK-FANTASY PIXEL CLUSTERS):
Author a museum-grade handcrafted dark-fantasy pixel-art seamless wall texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: BOLD ~104x104 to 120x120 native pixel-art tile displayed zoomed cleanly with unmistakable sharp square pixel cells, hard orthogonal edges, and ZERO blur or smooth shading.
Subject: Strictly orthographic front-facing flat albedo tile (square 1:1, seamlessly tileable on all 4 edges) of ancient monumental Gothic cathedral limestone ashlar masonry (5 substantial irregular courses of heavy dressed stone blocks — varied lengths and subtle course-height variation conveying centuries-old cathedral weight).
Dark-fantasy pixel craftsmanship:
- Construct each limestone block from broad, quiet, interlocking flat pixel-cluster masses with sophisticated cool-slate shadow undercuts and muted warm-ash limestone centers (restrained lower contrast than the Knight, rich dark-fantasy dignity — NEVER flat single-color rectangles!).
- Author geological sedimentary strata selectively on ~40% of stones as crisp horizontal and stepped multi-pixel clusters (never smooth continuous gradients), keeping ~60% of stone faces calmer negative-space planes with subtle hand-tooled tonal patches.
- Express age and masonry craft through asymmetric, varied geometric pixel notches, subtle corner spalling, irregular broken recessed mortar seams (1-2 art-pixels wide, cool charcoal-slate with subtle dust pockets — NEVER uniform ruler-straight black outlines!), and selective irregular 1-pixel to 2-pixel weathered edge catches on ONLY a few chipped arrises (NEVER identical diagonal corner stripes `///` on every block!).
- Must stand proudly next to the attached Knight as AAA dark-fantasy pixel art (think Blasphemous / Octopath II / Knight-grade precision) with unmistakable square pixel clusters even at distant gameplay scale!"""
    ),
    (
        "e1_1_wall_cand_b_refined_craft",
        f"{OUT_RAW_REL_DIR}/e1_1_wall_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_wall_cand_c_monumental_2x_strata_raw.png",
        """ASSET PROMPT — GOTHIC LIMESTONE WALL — CANDIDATE B (HIGH-FIDELITY PIXEL CRAFTSMANSHIP WITH FINER SELECTIVE DETAILS):
Author a high-craft dark-fantasy pixel-art seamless wall texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: REFINED ~136x136 to 156x156 native pixel-art tile displayed zoomed cleanly with crisp sharp square pixel blocks, razor-clean staircase edges, and ZERO smooth painting or airbrushed blur.
Subject: Strictly orthographic front-facing flat albedo tile (square 1:1, seamlessly tileable on all 4 edges) of finely dressed Gothic sanctuary ashlar limestone (6 staggered courses of varied medieval stone blocks — completely distinct masonry layout and block rhythm from Candidate A).
High-fidelity pixel craftsmanship:
- Rich, restrained dark-fantasy limestone palette (6 discrete cool-ash, slate-shadow, neutral dove-grey, and weathered bone-grey tones with subtle hue shifting — zero orange/sandstone saturation, lower contrast than the Knight).
- Broad, quiet dressed stone surfaces composed of controlled connected pixel clusters, elevated by finer selective pixel-art details: delicate 1-pixel and 2-pixel diagonal chisel marks, subtle stepped horizontal mineral veins on select stones, crisp tiny geometric spall chips near aged joints, and weathered mortar recesses with natural irregular depth breaks.
- STRICTLY NO uniform black brick outlines, NO repetitive identical top-left white corner flashes, NO photorealistic scanned rock grain, NO smooth painterly gradients! Every single transition MUST be a crisp handcrafted pixel staircase!"""
    ),

    # ------------------------------------------------------------------
    # 2. FLOOR FLAGSTONES (2 independent pixel-art candidates, ZERO ornament!)
    # ------------------------------------------------------------------
    (
        "e1_1_floor_cand_a_bold_clusters",
        f"{OUT_RAW_REL_DIR}/e1_1_floor_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png",
        """ASSET PROMPT — CATHEDRAL FLOOR FLAGSTONES — CANDIDATE A (BOLD EXPLICIT DARK-FANTASY PIXEL CLUSTERS):
Author a museum-grade handcrafted dark-fantasy pixel-art seamless floor texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: BOLD ~96x96 to 116x116 native pixel-art tile displayed zoomed cleanly with unmistakable sharp square pixel cells, hard orthogonal edges, and ZERO anti-aliasing or smooth gradients.
Subject: Strict orthographic top-down flat albedo tile (square 1:1, seamlessly tileable on all 4 edges) of worn Gothic cathedral combat-arena limestone and muted dark-slate flagstones (4x4 varied large offset horizontal floor slabs — unmistakably flat FLOOR paving, NEVER vertical brick wall, and ZERO ornamental borders because ornament belongs in a separate Trim Sheet).
Dark-fantasy pixel craftsmanship:
- Broad, flattened, visually quiet foot-trodden flagstone faces built from large connected flat pixel-cluster masses (muted cool slate-grey, weathered neutral cathedral grey, subtle warm-limestone worn patches — calm low-to-medium contrast so foreground combat pops cleanly!).
- Discrete flat mineral color clusters and gentle stepped foot-wear plateaus authored strictly with clean staircase boundaries — ZERO continuous airbrushed shading!
- Selective stepped edge wear and occasional tiny asymmetric 1-2px corner bevel chips along worn slab rims; narrow recessed dusty-charcoal paving seams with subtle organic tonal variation (NEVER thick uniform black borders, NEVER identical corner highlight slashes, NEVER deep wall-like erosion, NEVER jagged photographic cracks).
- Engineered so the bold flattened pixel clusters remain unmistakably authentic handcrafted pixel art even under a shallow oblique 3D gameplay camera!"""
    ),
    (
        "e1_1_floor_cand_b_refined_craft",
        f"{OUT_RAW_REL_DIR}/e1_1_floor_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png",
        """ASSET PROMPT — CATHEDRAL FLOOR FLAGSTONES — CANDIDATE B (HIGH-FIDELITY PIXEL CRAFTSMANSHIP WITH FINER SELECTIVE DETAILS):
Author a high-craft dark-fantasy pixel-art seamless floor texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: REFINED ~128x128 to 152x152 native pixel-art tile displayed zoomed cleanly with sharp square pixel blocks, crisp staircase boundaries, and ZERO smooth painterly gradients.
Subject: Strict orthographic top-down flat albedo tile (square 1:1, seamlessly tileable on all 4 edges) of dignified weathered Gothic sanctuary paving flagstones (4x5 varied rectangular & large square slabs with staggered joints — completely distinct slab layout from Candidate A, ZERO ornamental borders).
High-fidelity pixel craftsmanship:
- Large serene foot-polished limestone and cool ash-slate faces constructed from disciplined flat multi-pixel clusters (subtle cool-to-neutral stone hue shifts across neighboring slabs without checkerboard alternation).
- Finer selective pixel craftsmanship: delicate 1-pixel and 2-pixel worn arris highlights on irregular select edges, discrete stepped calcite mineral flecks, subtle recessed dust-pocket pixels inside narrow fitted seams, and rare tiny 1-pixel stepped wear notches — keeping large slab centers visually calm and quiet!
- ZERO photographic stone noise, ZERO smooth digital brushwork, ZERO baked spotlights or reflections, ZERO repetitive identical corner flashes!"""
    ),

    # ------------------------------------------------------------------
    # 3. FLOOR CEREMONIAL ORNAMENT TRIM SHEET (2 independent pixel-art candidates!)
    # ------------------------------------------------------------------
    (
        "e1_1_floor_trim_cand_a_bold_clusters",
        f"{OUT_RAW_REL_DIR}/e1_1_floor_trim_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png",
        """ASSET PROMPT — CEREMONIAL FLOOR ORNAMENT TRIM SHEET — CANDIDATE A (BOLD EXPLICIT DARK-FANTASY PIXEL CLUSTERS):
Author a museum-grade handcrafted dark-fantasy pixel-art architectural stone TRIM SHEET belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: BOLD ~112x112 to 128x128 native pixel-art trim sheet displayed zoomed cleanly with razor-sharp square pixel blocks, hard 90-degree edges, and ZERO anti-aliasing or smooth gradients.
Subject: Strictly orthographic flat albedo TRIM SHEET (square 1:1, seamlessly tileable HORIZONTALLY left-to-right), cleanly organized into 4 stacked horizontal ecclesiastical stone ornament bands (each 25% of image height):
- Band 1 (top): Fitted dark-slate & dove-limestone stepped diamond-inlay nave processional border strip.
- Band 2: Carved recessed Gothic geometric curb molding & double-chamfered dais step-edge trim.
- Band 3: Ecclesiastical inlaid stone lozenge-and-rosette ceremonial floor border band (muted slate & pale ash-limestone carved stone — NO gaudy bright gold!).
- Band 4 (bottom): Heavy dressed limestone perimeter framing blocks with subtle asymmetric stepped wear and narrow fitted stone joints.
Dark-fantasy pixel craftsmanship:
- Every carved bevel, stone diamond inlay, and recess built strictly from crisp staircase-shaped pixel clusters, 5 to 6 hue-shifted cool-slate/limestone tones, and selective 1-pixel / 2-pixel chiseled accents matching the Knight's pixel artistry.
- Strictly flat orthographic albedo: NO baked directional lighting, NO smooth painted bevels, NO text, NO borders/frames around the whole sheet."""
    ),
    (
        "e1_1_floor_trim_cand_b_refined_craft",
        f"{OUT_RAW_REL_DIR}/e1_1_floor_trim_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png",
        """ASSET PROMPT — CEREMONIAL FLOOR ORNAMENT TRIM SHEET — CANDIDATE B (HIGH-FIDELITY PIXEL CRAFTSMANSHIP WITH FINER SELECTIVE DETAILS):
Author a high-craft dark-fantasy pixel-art architectural stone TRIM SHEET belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: REFINED ~136x136 to 160x160 native pixel-art trim sheet displayed zoomed cleanly with crisp sharp square pixel cells, hard orthogonal boundaries, and ZERO airbrushed blur.
Subject: Strictly orthographic flat albedo TRIM SHEET (square 1:1, seamlessly tileable HORIZONTALLY left-to-right), organized cleanly into 4 distinct stacked horizontal Gothic sanctuary stone ornament bands:
- Band 1 (top): Refined Gothic quatrefoil-and-tracery carved stone inlay frieze in muted cool slate and weathered dove-limestone.
- Band 2: Double-beveled ceremonial floor border strip with alternating elongated ashlar slate framing stones and subtle carved recesses.
- Band 3: Crisp stepped cathedral dais step-nosing and carved architectural molding strip with selective localized edge wear.
- Band 4 (bottom): Quiet dressed limestone perimeter curb stones with delicate 1-pixel inlaid dark-slate framing lines and natural subtle aging.
High-fidelity pixel craftsmanship:
- Crisp 1-pixel and 2-pixel carved edge accents, discrete stepped tonal clusters, dignified muted ecclesiastical limestone & slate palette (ZERO bright yellow gold, ZERO smooth realistic shading, ZERO text or outer frames)."""
    ),

    # ------------------------------------------------------------------
    # 4. COLUMN LIMESTONE ALBEDO (2 independent pixel-art candidates, ZERO painted flutes!)
    # ------------------------------------------------------------------
    (
        "e1_1_column_cand_a_bold_clusters",
        f"{OUT_RAW_REL_DIR}/e1_1_column_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_06_columns_bronze_cobble_foliage.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_column_cand_b_bold_sedimentary_pier_raw.png",
        """ASSET PROMPT — GOTHIC COLUMN LIMESTONE ALBEDO — CANDIDATE A (BOLD EXPLICIT DARK-FANTASY PIXEL CLUSTERS):
Author a museum-grade handcrafted dark-fantasy pixel-art seamless monolithic column stone texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: BOLD ~104x104 to 120x120 native pixel-art tile displayed zoomed cleanly with unmistakable sharp square pixel blocks, hard orthogonal pixel edges, and ZERO smooth shading or blur.
Subject: Strictly orthographic flat albedo swatch (square 1:1, seamlessly tileable on all 4 edges) of monolithic dressed Gothic limestone intended to wrap REAL 3D carved fluted/clustered pier geometry.
Dark-fantasy pixel craftsmanship:
- Construct broad, dignified, restrained connected limestone pixel-cluster masses (cool ash-slate shadows, neutral weathered limestone body, subtle warm-ivory worn stone facets — 5 to 6 discrete hue-shifted tones) across only 2 or 3 subtle widely-spaced horizontal limestone drum seams (ZERO brick masonry grid!).
- Add deliberate readable pixel-art stone character: localized crisp geometric chisel marks (2-3 art-pixels), stepped horizontal sedimentary mineral clusters, and occasional tiny weathered stone pock clusters so the column reads unmistakably as handcrafted dark-fantasy pixel art even in flat Pure Albedo mode!
- STRICTLY FORBIDDEN:
  * NO painted vertical highlights, metallic bands, or cylindrical gradient shading!
  * NO painted dark vertical fluting grooves or baked column-fluting shadows! (3D geometry already provides real carved fluting/shafts!)
  * NO smooth cloudy gradients, NO scanned rock micro-noise, NO rectangular brick wall grid!"""
    ),
    (
        "e1_1_column_cand_b_refined_craft",
        f"{OUT_RAW_REL_DIR}/e1_1_column_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_column_cand_a_chiseled_monolith_raw.png",
        """ASSET PROMPT — GOTHIC COLUMN LIMESTONE ALBEDO — CANDIDATE B (HIGH-FIDELITY PIXEL CRAFTSMANSHIP WITH FINER SELECTIVE DETAILS):
Author a high-craft dark-fantasy pixel-art seamless monolithic limestone texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: REFINED ~136x136 to 156x156 native pixel-art tile displayed zoomed cleanly with crisp sharp square pixel cells, clean staircase cluster edges, and ZERO painterly smoothing.
Subject: Strictly orthographic flat albedo swatch (square 1:1, seamlessly tileable on all 4 edges) of finely hand-dressed monolithic Gothic pier limestone for genuinely sculpted 3D carved columns.
High-fidelity pixel craftsmanship:
- Serene, broad matte limestone planes built from tightly disciplined flat multi-pixel clusters (subtle cool-slate to pale dove-limestone discrete tonal ramp, antique Gothic cathedral authority).
- Finer selective pixel craftsmanship: localized crisp 1-pixel and 2-pixel diagonal claw-chisel tooling ticks, discrete stepped mineral patches, one or two delicate hairline horizontal stone-drum joints with subtle weathered chips, and localized small geometric stone pits — zero noisy clutter!
- STRICTLY FORBIDDEN:
  * NO painted vertical fluting grooves, NO vertical shadow stripes, NO baked cylindrical highlight gradients!
  * NO brick wall masonry layout!
  * NO smooth airbrushed streaks or photographic rock grain!"""
    ),

    # ------------------------------------------------------------------
    # 5. ALTAR HONED TABLETOP STONE (2 independent pixel-art candidates)
    # ------------------------------------------------------------------
    (
        "e1_1_altar_honed_cand_a_bold_clusters",
        f"{OUT_RAW_REL_DIR}/e1_1_altar_honed_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png",
        """ASSET PROMPT — HERO ALTAR HONED TABLETOP STONE — CANDIDATE A (BOLD EXPLICIT DARK-FANTASY PIXEL CLUSTERS):
Author a museum-grade handcrafted dark-fantasy pixel-art seamless Hero Altar honed tabletop stone texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: BOLD ~104x104 to 120x120 native pixel-art tile displayed zoomed cleanly with unmistakable sharp square pixel blocks, hard orthogonal edges, and ZERO smooth marble gradients.
Subject: Strictly orthographic flat albedo swatch (square 1:1, seamlessly tileable on all 4 edges) representing the HONED SACRED LIMESTONE MENSA (TABLETOP SLAB) of a monumental Gothic Hero Altar — distinctly paler, cleaner, and more finely honed than rough wall ashlar, yet 100% authentic handcrafted dark-fantasy pixel art!
Dark-fantasy pixel craftsmanship:
- Broad, serene honed pale dove-grey and muted warm-parchment limestone planes constructed from deliberate connected flat pixel-cluster masses (5 to 6 discrete cool-ash to pale-bone sacred limestone values — ZERO orange rust or muddy terracotta patina!).
- Intentional stepped staircase transitions and selectively placed pale-calcite / muted cool-slate mineral clusters flowing sparingly across the honed slab.
- Subtle selective 1-pixel and 2-pixel dressed hairline tooling accents and faint venerable altar wear conveying sacred heirloom dignity without visual noise.
- STRICTLY FORBIDDEN: NO smooth painterly marble gradients, NO cloudy airbrush veining, NO excessive orange-brown patina, NO glossy modern bathroom marble, NO brick grid, NO baked spotlights."""
    ),
    (
        "e1_1_altar_honed_cand_b_refined_craft",
        f"{OUT_RAW_REL_DIR}/e1_1_altar_honed_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png",
        """ASSET PROMPT — HERO ALTAR HONED TABLETOP STONE — CANDIDATE B (HIGH-FIDELITY PIXEL CRAFTSMANSHIP WITH FINER SELECTIVE DETAILS):
Author a high-craft dark-fantasy pixel-art seamless Hero Altar honed tabletop stone texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: REFINED ~136x136 to 156x156 native pixel-art tile displayed zoomed cleanly with razor-sharp square pixel blocks, crisp staircase cluster boundaries, and ZERO smooth blending.
Subject: Strictly orthographic flat albedo swatch (square 1:1, seamlessly tileable on all 4 edges) representing a finely honed sacred cathedral altar tabletop (mensa) slab with restrained antique liturgical refinement.
High-fidelity pixel craftsmanship:
- Controlled broad pale silver-ash and muted ivory-limestone flat pixel clusters (cool-grey subtle recesses, calm neutral dove midtones, restrained pale parchment highlights — ZERO orange/brown patina wash!).
- Finer selective pixel craftsmanship: delicate 1-pixel and 2-pixel stepped calcite mineral flecks, crisp discrete stepped veining ribbons, subtle incised tabletop arris tooling marks, and broad visually serene slab surfaces.
- Every single color boundary MUST be a clean pixel-art staircase edge matching the Knight's pixel artistry — ZERO airbrush gradients, ZERO photographic marble grain, ZERO baked directional shadows."""
    ),

    # ------------------------------------------------------------------
    # 6. ALTAR CARVED STRUCTURAL LIMESTONE (2 independent pixel-art candidates)
    # ------------------------------------------------------------------
    (
        "e1_1_altar_carved_cand_a_bold_clusters",
        f"{OUT_RAW_REL_DIR}/e1_1_altar_carved_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png",
        """ASSET PROMPT — HERO ALTAR CARVED STRUCTURAL LIMESTONE — CANDIDATE A (BOLD EXPLICIT DARK-FANTASY PIXEL CLUSTERS):
Author a museum-grade handcrafted dark-fantasy pixel-art seamless carved architectural limestone texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: BOLD ~104x104 to 120x120 native pixel-art tile displayed zoomed cleanly with unmistakable sharp square pixel blocks, hard orthogonal edges, and ZERO smooth gradients.
Subject: Strictly orthographic front-facing flat albedo swatch (square 1:1, seamlessly tileable on all 4 edges) representing the CARVED STRUCTURAL LIMESTONE BASE & ARCHITECTURAL DADO of the Gothic Hero Altar (clearly distinct from the paler honed tabletop stone AND more refined than rough sanctuary walls!).
Dark-fantasy pixel craftsmanship:
- Finely fitted carved ecclesiastical stone blocks & restrained recessed architectural paneling constructed from bold, crisp interlocking multi-pixel clusters (deep cool slate-charcoal recesses, dignified cool-grey carved limestone planes, selective pale dove-ivory bevel ticks — ZERO orange/rust patina!).
- Restrained carved Gothic stonework: clean stepped chamfered stone moldings, subtle recessed flat-carved architectural panel framing, localized 2-pixel chisel wear, and quiet broad structural faces.
- STRICTLY FORBIDDEN: NO photorealistic 3D sculpted relief, NO smooth painterly shading, NO excessive orange-brown clay patina, NO baked dramatic lighting, NO uniform thick black cartoon outlines, NO identical corner highlight slashes."""
    ),
    (
        "e1_1_altar_carved_cand_b_refined_craft",
        f"{OUT_RAW_REL_DIR}/e1_1_altar_carved_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png",
        """ASSET PROMPT — HERO ALTAR CARVED STRUCTURAL LIMESTONE — CANDIDATE B (HIGH-FIDELITY PIXEL CRAFTSMANSHIP WITH FINER SELECTIVE DETAILS):
Author a high-craft dark-fantasy pixel-art seamless carved architectural limestone texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: REFINED ~136x136 to 156x156 native pixel-art tile displayed zoomed cleanly with crisp sharp square pixel blocks, clean staircase boundaries, and ZERO airbrushing or smooth gradients.
Subject: Strictly orthographic front-facing flat albedo swatch (square 1:1, seamlessly tileable on all 4 edges) representing carved structural Gothic cathedral altar and liturgical trim limestone.
High-fidelity pixel craftsmanship:
- Dignified weathered ash-grey and muted pale-limestone structural courses with restrained carved architectural moldings, delicate stepped Gothic bevel recesses, subtle localized geometric stone wear, and crisp selective 1-pixel / 2-pixel artisan chisel accents.
- Coherent quiet connected pixel masses with discrete 6-step cool-to-warm tonal discipline matching the Knight's dark-fantasy pixel craftsmanship (clearly distinct from smooth honed tabletop stone AND clearly distinct from rough wall ashlar!).
- STRICTLY FORBIDDEN: NO photorealistic relief shading, NO orange/rust patina wash, NO smooth digital gradients, NO subpixel photographic noise, NO baked shadows or spotlights."""
    ),
]


def write_all() -> None:
    rows = []
    for name, out_rel, ot2_ref, v8_ref, body in SPECS:
        p = PDIR / f"{name}.md"
        p.write_text(GLOBAL_HEADER.format(out_rel=out_rel) + "\n" + body + "\n", encoding="utf-8")
        rows.append((name, str(p.relative_to(ROOT)).replace("\\", "/"), out_rel, ot2_ref, v8_ref))

    def write_queue(script_path: pathlib.Path, qrows: list[tuple[str, str, str, str, str]]) -> None:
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
            'echo "[V8-E1.1] CODEX=$(which codex) VER=$(codex --version) PROXY=${https_proxy:-none}"',
            "",
        ]
        for name, prompt_rel, out_rel, ot2_ref, v8_ref in qrows:
            lines += [
                f'if [ -f "{out_rel}" ] && [ "${{FORCE_REGEN:-0}}" != "1" ]; then',
                f'  echo "[V8-E1.1] SKIP existing {out_rel}"',
                "else",
                f'  echo "[V8-E1.1] >>> Generating {name} via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."',
                f'  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \\',
                f'    -i "{KNIGHT_REF_1}" \\',
                f'    -i "{KNIGHT_REF_2}" \\',
                f'    -i "{ot2_ref}" \\',
                f'    -i "{v8_ref}" \\',
                f'    --json \\',
                f'    -o "{LOG_REL_DIR}/{name}_last_msg.txt" \\',
                f'    - < "{prompt_rel}" \\',
                f'    > "{LOG_REL_DIR}/{name}.jsonl" \\',
                f'    2> "{LOG_REL_DIR}/{name}_stderr.log"',
                '  EC=$?',
                f'  echo "[V8-E1.1] <<< {name} exit=$EC file=$(ls -lh "{out_rel}" 2>&1 || echo MISSING)"',
                "fi",
                "",
            ]
        with open(script_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")

    write_queue(TOOLS_V8 / "run_e1_1_pilot_wall_a.sh", rows[:1])
    write_queue(TOOLS_V8 / "run_e1_1_queue1_wall_floor_trim.sh", rows[:6])
    write_queue(TOOLS_V8 / "run_e1_1_queue2_col_altar.sh", rows[6:])
    print(f"Wrote {len(rows)} Rev2 Gate E1.1 prompts + pilot + 2 parallel WSL Codex queue scripts OK")


if __name__ == "__main__":
    write_all()
