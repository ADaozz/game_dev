Use the built-in `image_gen` tool (`imagegen` skill) to generate ONE brand-new raster PNG art master for Cathedral HD-2D V8, using the attached official *Octopath Traveler II* screenshot strictly as a pixel-art style and cluster-craftsmanship reference (do NOT copy its layout, UI, or characters).

HARD RULES:
1. You MUST invoke the built-in `image_gen` tool to create the image.
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, or fake the image using Python, Pillow, SVG, HTML, Canvas, or procedural scripts.
3. After `image_gen` creates the PNG under `$CODEX_HOME/generated_images/`, copy the exact unmodified raw PNG (byte-for-byte, NO re-encoding) to:
   `art/environment/cathedral_v8/art_masters/e1_column_cand_a_chiseled_monolith_raw.png`
4. Verify with `file` and `sha256sum` that source and workspace destination match byte-for-byte, and report the original `$CODEX_HOME/generated_images/...` path, workspace destination path, image dimensions, and SHA-256.

GLOBAL ART DIRECTION:
Premium Japanese HD-2D environment art, inspired by the sophisticated environmental craftsmanship of Octopath Traveler II.
Handcrafted pixel-art material interpretation for three-dimensional Gothic architecture.
Deliberately authored pixel clusters, coherent material planes, sophisticated hue shifting, carefully controlled value relationships, selective highlights, readable medium-scale surface craftsmanship and meaningful environmental storytelling.
The environment must retain a recognizable pixel-art identity at actual gameplay camera distance, not only during enlarged texture inspection.
Artistic authorship over automatic image quantization. Material craftsmanship over procedural noise. Readable mid-scale artistic forms over microscopic visual noise.
No photorealistic textures mechanically downsampled into pixels. No generic low-poly PBR. No plastic stone, wood or metal. No random high-frequency noise. No uniform black outlines. No forced limited palette. No text, borders, frames, UI, or characters.

ASSET PROMPT — GOTHIC COLUMN STONE CANDIDATE A (MONOLITHIC HAND-CHISELED LIMESTONE SHAFT):
Premium handcrafted Gothic limestone column material for a Japanese HD-2D environment.
Perfectly orthographic flat diffuse stone texture swatch (square 1:1, seamless and tileable) intended to wrap a genuinely sculpted 3D compound clustered pier and column shaft.
Ancient compact monolithic limestone with broad weathered hand-chiseled stone planes, subtle diagonal claw-chisel tooling marks, fine but readable medium-scale sedimentary grain, localized shallow mineral pits, faint vertical rainwater streaking, and subtle warm-grey to cool-slate limestone color variation.
Sophisticated deliberate pixel clusters (~160x160 to 192x192 pixel-art density) that preserve believable matte stone craftsmanship without imitating polished metal.
CRITICAL CONSTRAINTS:
- NO repeated stone-brick or wall-ashlar grid.
- NO painted vertical black fluting grooves or baked column-fluting shadows (geometry provides real 3D shafts!).
- NO painted vertical silver/white metallic highlight stripes.
- NO smooth plastic gradients, generic concrete noise, perspective distortion, or directional cast shadows.
