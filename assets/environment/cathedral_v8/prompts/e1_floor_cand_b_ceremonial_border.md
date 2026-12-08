Use the built-in `image_gen` tool (`imagegen` skill) to generate ONE brand-new raster PNG art master for Cathedral HD-2D V8, using the attached official *Octopath Traveler II* screenshot strictly as a pixel-art style and cluster-craftsmanship reference (do NOT copy its layout, UI, or characters).

HARD RULES:
1. You MUST invoke the built-in `image_gen` tool to create the image.
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, or fake the image using Python, Pillow, SVG, HTML, Canvas, or procedural scripts.
3. After `image_gen` creates the PNG under `$CODEX_HOME/generated_images/`, copy the exact unmodified raw PNG (byte-for-byte, NO re-encoding) to:
   `art/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png`
4. Verify with `file` and `sha256sum` that source and workspace destination match byte-for-byte, and report the original `$CODEX_HOME/generated_images/...` path, workspace destination path, image dimensions, and SHA-256.

GLOBAL ART DIRECTION:
Premium Japanese HD-2D environment art, inspired by the sophisticated environmental craftsmanship of Octopath Traveler II.
Handcrafted pixel-art material interpretation for three-dimensional Gothic architecture.
Deliberately authored pixel clusters, coherent material planes, sophisticated hue shifting, carefully controlled value relationships, selective highlights, readable medium-scale surface craftsmanship and meaningful environmental storytelling.
The environment must retain a recognizable pixel-art identity at actual gameplay camera distance, not only during enlarged texture inspection.
Artistic authorship over automatic image quantization. Material craftsmanship over procedural noise. Readable mid-scale artistic forms over microscopic visual noise.
No photorealistic textures mechanically downsampled into pixels. No generic low-poly PBR. No plastic stone, wood or metal. No random high-frequency noise. No uniform black outlines. No forced limited palette. No text, borders, frames, UI, or characters.

ASSET PROMPT — CATHEDRAL FLOOR CANDIDATE B (CEREMONIAL FLAGSTONES WITH CARVED INLAID STONE BORDER):
Handcrafted premium HD-2D pixel-art ecclesiastical floor paving texture for a Gothic cathedral nave aisle and sanctuary perimeter.
Strict orthographic top-down seamless flat albedo material, square 1:1 composition, tileable seamlessly left-to-right and top-to-bottom.
Combines large broad foot-worn pale-grey limestone ceremonial flagstones with a restrained, authentic architectural inlaid stone border framing band (composed of real fitted darker slate-grey framing stone strips and subtle geometric stone diamond inlays carved into stone — NOT a printed floor sticker or gaudy bright gold rug).
Deliberate pixel-cluster stone craftsmanship (~160x160 to 192x192 pixel-art density), soft worn bevels, muted recessed mortar seams, quiet negative space across the central slab surfaces, subtle dust accumulation in carved border recesses.
Designed to read crisply as handcrafted pixel art at a low oblique fixed gameplay camera angle without distracting from foreground combat readability.
No gaudy bright yellow gold, no heavy black outlines, no plastic polish, no photographic noise, no baked directional shadows or reflections.
