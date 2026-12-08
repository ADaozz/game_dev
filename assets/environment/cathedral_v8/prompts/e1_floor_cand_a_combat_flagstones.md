Use the built-in `image_gen` tool (`imagegen` skill) to generate ONE brand-new raster PNG art master for Cathedral HD-2D V8, using the attached official *Octopath Traveler II* screenshot strictly as a pixel-art style and cluster-craftsmanship reference (do NOT copy its layout, UI, or characters).

HARD RULES:
1. You MUST invoke the built-in `image_gen` tool to create the image.
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, or fake the image using Python, Pillow, SVG, HTML, Canvas, or procedural scripts.
3. After `image_gen` creates the PNG under `$CODEX_HOME/generated_images/`, copy the exact unmodified raw PNG (byte-for-byte, NO re-encoding) to:
   `art/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png`
4. Verify with `file` and `sha256sum` that source and workspace destination match byte-for-byte, and report the original `$CODEX_HOME/generated_images/...` path, workspace destination path, image dimensions, and SHA-256.

GLOBAL ART DIRECTION:
Premium Japanese HD-2D environment art, inspired by the sophisticated environmental craftsmanship of Octopath Traveler II.
Handcrafted pixel-art material interpretation for three-dimensional Gothic architecture.
Deliberately authored pixel clusters, coherent material planes, sophisticated hue shifting, carefully controlled value relationships, selective highlights, readable medium-scale surface craftsmanship and meaningful environmental storytelling.
The environment must retain a recognizable pixel-art identity at actual gameplay camera distance, not only during enlarged texture inspection.
Artistic authorship over automatic image quantization. Material craftsmanship over procedural noise. Readable mid-scale artistic forms over microscopic visual noise.
No photorealistic textures mechanically downsampled into pixels. No generic low-poly PBR. No plastic stone, wood or metal. No random high-frequency noise. No uniform black outlines. No forced limited palette. No text, borders, frames, UI, or characters.

ASSET PROMPT — CATHEDRAL FLOOR CANDIDATE A (OBLIQUE-READABLE COMBAT ARENA WORN FLAGSTONES):
Handcrafted premium HD-2D pixel-art floor texture for an ancient Gothic cathedral sanctuary combat floor.
Strict orthographic top-down seamless flat albedo material, square 1:1 composition, tileable on all four edges.
Large naturally fitted foot-worn limestone and muted slate flagstones arranged in a calm, dignified cathedral paving grid (4x4 to 5x5 varied large slabs with offset seams — clearly horizontal FLOOR paving, NEVER vertical brick masonry).
Broad smoothly foot-trodden calm stone interiors with readable medium-scale slab wear, subtle sedimentary mineral bands, selectively rounded and gently chipped slab bevels, restrained recessed dusty mortar joints, and muted neutral warm-grey and cool slate-grey stone variation.
Must feature bold, deliberate pixel clusters and clearly organized flat material planes so the floor remains unmistakably recognizable as handcrafted HD-2D pixel art even under a shallow low oblique gameplay camera angle.
Avoid overly smooth continuous gradients, random color-block mosaic checkerboard, heavy black outlines, prominent jagged cartoon cracks, polished plastic glare, photographic downsampling, excessive dithering, baked reflections, and baked directional shadows.
