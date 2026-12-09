Use the built-in `image_gen` tool (following `/home/neo/.codex/skills/.system/imagegen/SKILL.md`: built-in `image_gen` default mode with genuine transparent background preserving generated alpha) to create ONE brand-new 1:1 square transparent RGBA handcrafted pixel-art moss decal master PNG.

HARD PIPELINE RULES:
1. You MUST invoke the built-in `image_gen` tool requesting a **genuine transparent background** (`background: transparent` / transparent RGBA PNG) and preserve the generated alpha channel intact.
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, post-process, or fake with Python/Pillow/SVG/Canvas.
3. Copy the EXACT unmodified raw transparent RGBA PNG byte-for-byte from `$CODEX_HOME/generated_images/` to:
   `assets/environment/cathedral_v9/moss_m1/raw_masters/seam_moss_01_broken_horizontal_raw.png`
4. Verify with `file` and `sha256sum` that source and destination match byte-for-byte, confirm RGBA transparency, and report original path, workspace path, dimensions, and SHA-256.

REFERENCE IMAGE ROLES (4 attached images in exact order):
- Attached Image 1 (`knight_body_128px_4x.png`): PRIMARY INTERNAL PIXEL-ART CRAFT BENCHMARK. Match its crisp handcrafted square pixel clusters, stepped silhouettes, discrete tonal steps, and mature dark-fantasy polish.
- Attached Image 2 (`v9_wall_cand_a_warm_ash_ashlar_raw.png`): CATHEDRAL LIMESTONE MATERIAL SCALE & VALUE BENCHMARK. Match the stone's pixel-cluster scale and restrained dark-fantasy luminance so the moss integrates seamlessly onto this exact masonry (do NOT draw the stone in the output!).
- Attached Image 3 (`v9_a_dir_b_decayed_liturgical_beauty_raw.png`): OCTOPATH TRAVELER II-INSPIRED HD-2D ATMOSPHERE & MOSS RESTRAINT BENCHMARK (subtle dark olive-sage velvety moss tucked into damp stone seams and plinths).
- Attached Image 4 (existing V6 moss texture): EXPLICIT ANTI-EXAMPLE TO REJECT! Our previous V6 moss FAILED because it drew leafy bushes, maple/fern fronds, dripping hanging vines, soft painterly gradients, baked internal cast shadows, and blurry anti-aliased edges! Your new asset MUST have ZERO leaves, ZERO fern fronds, ZERO woody vines, ZERO dripping tendrils, ZERO airbrushed blur!

MANDATORY IMAGE GENERATION MASTER PROMPT:
Create a premium handcrafted pixel-art moss decal asset for a dark fantasy Gothic cathedral in an Octopath Traveler II-inspired HD-2D game.

The subject is a low-profile, compact, velvety moss colony growing directly against ancient weathered limestone.

It must read as a thin organic carpet of densely clustered moss rather than leaves, bushes, ferns, miniature trees, ivy, or hanging vegetation.

Construct the moss using deliberately authored pixel clusters with crisp stepped contours, controlled color ramps, irregular organic islands, dense mature cores, sparse peripheral growth, subtle dead brown-green areas, and occasional restrained yellow-olive highlights.

Match the pixel craftsmanship of the supplied 128px knight sprite and existing cathedral stone material references. Preserve a consistent native pixel grid (target ~72x72 to 96x96 crisp uniform square art-pixels on the 1:1 canvas so every pixel cell is clean and unblurred) and coherent pixel-cluster scale.

The colony should have a naturally irregular asymmetric silhouette, with small detached satellite colonies and occasional gaps exposing the underlying surface.

Use a restrained dark olive, muted sage, moss green and earthy brown palette calibrated to dark limestone:
- Damp dark core: `#30392B`
- Shadow moss: `#424C32`
- Mature moss body: `#56623C`
- Fresh moss: `#69754A`
- Sparse local sprout accent: `#828957` (use sparingly, <= 8% of pixels!)
- Dried / weathered moss: `#6D6744`

The texture must be suitable for a transparent RGBA surface decal applied directly onto real 3D architectural geometry.

Use neutral diffuse material coloration without directional lighting, cast shadows, ambient occlusion painted around the silhouette, artificial glow, or photographic texture.

Genuine transparent background. No stone backdrop, no text, no labels, no presentation board, no decorative frame.

Avoid smooth gradients, blurred alpha edges, realistic foliage rendering, leafy branches, fern fronds, hanging vines, glossy leaves, neon green, black outlines, checkerboard transparency painted into the image, repetitive circular clumps and mechanically generated noise.

Produce an authentic game-ready pixel-art material master with the visual sophistication of a professionally authored commercial HD-2D environment.

CATEGORY 2 — SEAM MOSS (Candidate 1 of 3: Discontinuous Horizontal Ashlar Bed-Joint Ribbon).
Morphology & Placement: Long, narrow, broken horizontal velvety moss band stretching from left to right across the horizontal centerline of the canvas (occupying ~22-30% of canvas height, ~88% width) — specifically built to sit inside a horizontal stone mortar joint!
Structure & Lifecycle: Three connected-yet-interrupted velvety cushion segments separated by clean narrow bare-stone gaps, thickest along the center seam (`#30392B` / `#424C32`) with crisp stepped uneven top/bottom cushion edges (`#56623C` / `#69754A`) and tiny detached 2-3px satellite dots. ZERO hanging dripping strands or vines!
