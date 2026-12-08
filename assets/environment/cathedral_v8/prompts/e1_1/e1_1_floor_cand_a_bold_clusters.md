Use the built-in `image_gen` tool (`imagegen` skill) to generate ONE brand-new square raster PNG pixel-art environment texture master for Cathedral HD-2D V8 Gate E1.1.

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
   `assets/environment/cathedral_v8/art_masters/e1_1/e1_1_floor_cand_a_bold_clusters_raw.png`
4. Verify with `file` and `sha256sum` that source and destination match byte-for-byte, and report original path, workspace path, dimensions, and SHA-256.

MANDATORY PIXEL-ART VISUAL LANGUAGE (P0 ACCEPTANCE CRITERION):
- Authored as TRUE HANDCRAFTED HIGH-FIDELITY DARK-FANTASY PIXEL ART from the very first pixel — NEVER a realistic or painted stone texture pixelated afterward!
- Every authored pixel MUST sit on a clean, crisp, orthogonal square pixel grid (displayed zoomed cleanly so every square pixel cell is unmistakable, with hard 90-degree pixel boundaries, ZERO anti-aliasing, ZERO smooth painterly gradients, ZERO airbrushed blur, ZERO subpixel scanned-stone noise).
- High-craft dark-fantasy pixel sophistication (NOT simplistic 8-bit/16-bit clip-art, NOT Minecraft noise blocks, NOT flat uniform rectangles!): use 5 to 7 carefully hue-shifted discrete limestone tones (deep cool slate-charcoal crevices -> cool blue-grey weathered stone shadows -> dignified neutral dove-grey limestone body -> subtle warm ash-ivory weathered planes -> rare selective 1-2px pale chiseled bevel accents).
- NEVER place identical repetitive diagonal highlight slashes (`///`) in the top-left corner of every stone! All highlights, chips, strata, and edge wear must be varied, organic, asymmetric, and selective!
- NEVER draw uniform thick black outlines around every stone block! Mortar seams must be narrow, recessed, tonally modulated dark slate-grey joints with subtle natural breaks.
- Strictly flat orthographic ALBEDO: NO camera perspective, NO cast shadows, NO baked directional spotlights, NO text, borders, frames, UI, or characters.

ASSET PROMPT — CATHEDRAL FLOOR FLAGSTONES — CANDIDATE A (BOLD EXPLICIT DARK-FANTASY PIXEL CLUSTERS):
Author a museum-grade handcrafted dark-fantasy pixel-art seamless floor texture belonging to the EXACT SAME game as the attached Knight sprites!
Target authored grid: BOLD ~96x96 to 116x116 native pixel-art tile displayed zoomed cleanly with unmistakable sharp square pixel cells, hard orthogonal edges, and ZERO anti-aliasing or smooth gradients.
Subject: Strict orthographic top-down flat albedo tile (square 1:1, seamlessly tileable on all 4 edges) of worn Gothic cathedral combat-arena limestone and muted dark-slate flagstones (4x4 varied large offset horizontal floor slabs — unmistakably flat FLOOR paving, NEVER vertical brick wall, and ZERO ornamental borders because ornament belongs in a separate Trim Sheet).
Dark-fantasy pixel craftsmanship:
- Broad, flattened, visually quiet foot-trodden flagstone faces built from large connected flat pixel-cluster masses (muted cool slate-grey, weathered neutral cathedral grey, subtle warm-limestone worn patches — calm low-to-medium contrast so foreground combat pops cleanly!).
- Discrete flat mineral color clusters and gentle stepped foot-wear plateaus authored strictly with clean staircase boundaries — ZERO continuous airbrushed shading!
- Selective stepped edge wear and occasional tiny asymmetric 1-2px corner bevel chips along worn slab rims; narrow recessed dusty-charcoal paving seams with subtle organic tonal variation (NEVER thick uniform black borders, NEVER identical corner highlight slashes, NEVER deep wall-like erosion, NEVER jagged photographic cracks).
- Engineered so the bold flattened pixel clusters remain unmistakably authentic handcrafted pixel art even under a shallow oblique 3D gameplay camera!

GRID & TILING CORRECTION (REV 2):
- Author strictly on an EXPLICIT, UNIFORM ~104x104 to 116x116 square pixel grid (every authored pixel MUST be a crisp ~11x11 raw square block on a strict orthogonal lattice with ZERO spatial drift!).
- Balance slab values harmoniously across all 4 rows and 4 columns (restrained muted neutral-grey and weathered slate tones within a cohesive mid-value range — AVOID alternating dark/light horizontal rows that create visible striping when tiled 4x4!).
