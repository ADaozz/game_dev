"""Generate the 8 Gate E1 prompt markdown files (for WSL Codex CLI `image_gen`)
covering 4 pilot materials x 2-3 genuinely distinct painting candidates (including verified smoke test as Wall Cand A).
"""
from __future__ import annotations
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PDIR = ROOT / "assets/environment/cathedral_v8/prompts"
PDIR.mkdir(parents=True, exist_ok=True)

GLOBAL_HEADER = """Use the built-in `image_gen` tool (`imagegen` skill) to generate ONE brand-new raster PNG art master for Cathedral HD-2D V8, using the attached official *Octopath Traveler II* screenshot strictly as a pixel-art style and cluster-craftsmanship reference (do NOT copy its layout, UI, or characters).

HARD RULES:
1. You MUST invoke the built-in `image_gen` tool to create the image.
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, or fake the image using Python, Pillow, SVG, HTML, Canvas, or procedural scripts.
3. After `image_gen` creates the PNG under `$CODEX_HOME/generated_images/`, copy the exact unmodified raw PNG (byte-for-byte, NO re-encoding) to:
   `{out_rel}`
4. Verify with `file` and `sha256sum` that source and workspace destination match byte-for-byte, and report the original `$CODEX_HOME/generated_images/...` path, workspace destination path, image dimensions, and SHA-256.

GLOBAL ART DIRECTION:
Premium Japanese HD-2D environment art, inspired by the sophisticated environmental craftsmanship of Octopath Traveler II.
Handcrafted pixel-art material interpretation for three-dimensional Gothic architecture.
Deliberately authored pixel clusters, coherent material planes, sophisticated hue shifting, carefully controlled value relationships, selective highlights, readable medium-scale surface craftsmanship and meaningful environmental storytelling.
The environment must retain a recognizable pixel-art identity at actual gameplay camera distance, not only during enlarged texture inspection.
Artistic authorship over automatic image quantization. Material craftsmanship over procedural noise. Readable mid-scale artistic forms over microscopic visual noise.
No photorealistic textures mechanically downsampled into pixels. No generic low-poly PBR. No plastic stone, wood or metal. No random high-frequency noise. No uniform black outlines. No forced limited palette. No text, borders, frames, UI, or characters.
"""

SPECS = [
    (
        "e1_wall_cand_b_quiet_dressed",
        "assets/environment/cathedral_v8/art_masters/e1_wall_cand_b_quiet_dressed_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_05_undercroft_masonry_flagstones.jpg",
        """ASSET PROMPT — GOTHIC LIMESTONE WALL CANDIDATE B (QUIET DRESSED ASHLAR + SELECTIVE 1.0x STRATA):
A premium handcrafted HD-2D pixel-art game texture for an ancient Gothic cathedral limestone ashlar wall.
Perfectly orthographic front-facing flat albedo material swatch, square 1:1 composition, seamless and tileable on all four edges.
Traditional staggered ashlar masonry with varied rectangular stone block widths (6-7 courses tall), solemn finely dressed medieval limestone construction, natural neutral cool-grey and warm-grey mineral variation.
KEY DIFFERENTIATION FROM BOLD STRATA VARIANT: Prioritize large, calm, purposeful negative-space dressed stone planes (about 60% of blocks remain relatively calm, broad, hand-chiseled flat stone surfaces), while concentrating deliberate medium-scale sedimentary strata lines, localized shallow pitting, and chipped corner bevels selectively on about 35-40% of blocks.
Restrained narrow muted grey-brown mortar joints (never thick dark black outlines around every brick). Subtle, restrained top-edge highlight pixels only where light catches chipped bevels — NOT bright white borders on every single stone.
Intentional bold pixel clusters clearly readable at mid-distance gameplay rendering (~192x192 pixel-art cluster scale).
No checkerboard warm-cool alternation. No uniform black outlines. No excessive purple coloration. No directional cast shadows. No baked ambient lighting. No random fine noise. No moss speckles. No camera perspective."""
    ),
    (
        "e1_wall_cand_c_monumental_2x_strata",
        "assets/environment/cathedral_v8/art_masters/e1_wall_cand_c_monumental_2x_strata_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        """ASSET PROMPT — GOTHIC LIMESTONE WALL CANDIDATE C (MONUMENTAL LARGE-BLOCK 2.0x GEOLOGICAL STRATA):
A premium handcrafted HD-2D pixel-art game texture for a monumental ancient Gothic cathedral limestone masonry wall.
Perfectly orthographic front-facing flat albedo material swatch, square 1:1 composition, seamless and tileable on all four edges.
Larger, heavier monumental dressed ashlar stone blocks (only 4-5 substantial courses tall across the swatch, varied horizontal lengths) conveying colossal cathedral weight and centuries of age.
Deliberately authored BOLD ~2x medium-scale geological sedimentary bands, broad layered spalling ledges, hand-chiseled flat stone planes, subtle warm-limestone to cool-slate mineral shifts, and selective weathered stone corners that read unmistakably as deliberate pixel-art craftsmanship from 30 meters away at fixed gameplay camera distance.
Coherent pixel clusters (~160x160 to 192x192 native pixel-art density), clean 3-to-4-value stone planes, recessed narrow aged mortar joints.
No checkerboard alternation. No uniform heavy black outlines. No purple tint. No directional cast shadows or baked spotlights. No random high-frequency photographic noise. No moss speckles. No camera perspective."""
    ),
    (
        "e1_floor_cand_a_combat_flagstones",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        """ASSET PROMPT — CATHEDRAL FLOOR CANDIDATE A (OBLIQUE-READABLE COMBAT ARENA WORN FLAGSTONES):
Handcrafted premium HD-2D pixel-art floor texture for an ancient Gothic cathedral sanctuary combat floor.
Strict orthographic top-down seamless flat albedo material, square 1:1 composition, tileable on all four edges.
Large naturally fitted foot-worn limestone and muted slate flagstones arranged in a calm, dignified cathedral paving grid (4x4 to 5x5 varied large slabs with offset seams — clearly horizontal FLOOR paving, NEVER vertical brick masonry).
Broad smoothly foot-trodden calm stone interiors with readable medium-scale slab wear, subtle sedimentary mineral bands, selectively rounded and gently chipped slab bevels, restrained recessed dusty mortar joints, and muted neutral warm-grey and cool slate-grey stone variation.
Must feature bold, deliberate pixel clusters and clearly organized flat material planes so the floor remains unmistakably recognizable as handcrafted HD-2D pixel art even under a shallow low oblique gameplay camera angle.
Avoid overly smooth continuous gradients, random color-block mosaic checkerboard, heavy black outlines, prominent jagged cartoon cracks, polished plastic glare, photographic downsampling, excessive dithering, baked reflections, and baked directional shadows."""
    ),
    (
        "e1_floor_cand_b_ceremonial_border",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        """ASSET PROMPT — CATHEDRAL FLOOR CANDIDATE B (CEREMONIAL FLAGSTONES WITH CARVED INLAID STONE BORDER):
Handcrafted premium HD-2D pixel-art ecclesiastical floor paving texture for a Gothic cathedral nave aisle and sanctuary perimeter.
Strict orthographic top-down seamless flat albedo material, square 1:1 composition, tileable seamlessly left-to-right and top-to-bottom.
Combines large broad foot-worn pale-grey limestone ceremonial flagstones with a restrained, authentic architectural inlaid stone border framing band (composed of real fitted darker slate-grey framing stone strips and subtle geometric stone diamond inlays carved into stone — NOT a printed floor sticker or gaudy bright gold rug).
Deliberate pixel-cluster stone craftsmanship (~160x160 to 192x192 pixel-art density), soft worn bevels, muted recessed mortar seams, quiet negative space across the central slab surfaces, subtle dust accumulation in carved border recesses.
Designed to read crisply as handcrafted pixel art at a low oblique fixed gameplay camera angle without distracting from foreground combat readability.
No gaudy bright yellow gold, no heavy black outlines, no plastic polish, no photographic noise, no baked directional shadows or reflections."""
    ),
    (
        "e1_column_cand_a_chiseled_monolith",
        "assets/environment/cathedral_v8/art_masters/e1_column_cand_a_chiseled_monolith_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_06_columns_bronze_cobble_foliage.jpg",
        """ASSET PROMPT — GOTHIC COLUMN STONE CANDIDATE A (MONOLITHIC HAND-CHISELED LIMESTONE SHAFT):
Premium handcrafted Gothic limestone column material for a Japanese HD-2D environment.
Perfectly orthographic flat diffuse stone texture swatch (square 1:1, seamless and tileable) intended to wrap a genuinely sculpted 3D compound clustered pier and column shaft.
Ancient compact monolithic limestone with broad weathered hand-chiseled stone planes, subtle diagonal claw-chisel tooling marks, fine but readable medium-scale sedimentary grain, localized shallow mineral pits, faint vertical rainwater streaking, and subtle warm-grey to cool-slate limestone color variation.
Sophisticated deliberate pixel clusters (~160x160 to 192x192 pixel-art density) that preserve believable matte stone craftsmanship without imitating polished metal.
CRITICAL CONSTRAINTS:
- NO repeated stone-brick or wall-ashlar grid.
- NO painted vertical black fluting grooves or baked column-fluting shadows (geometry provides real 3D shafts!).
- NO painted vertical silver/white metallic highlight stripes.
- NO smooth plastic gradients, generic concrete noise, perspective distortion, or directional cast shadows."""
    ),
    (
        "e1_column_cand_b_bold_sedimentary_pier",
        "assets/environment/cathedral_v8/art_masters/e1_column_cand_b_bold_sedimentary_pier_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        """ASSET PROMPT — GOTHIC COLUMN STONE CANDIDATE B (BOLD PIXEL-CLUSTER STRATIFIED PIER LIMESTONE):
Premium handcrafted Gothic cathedral pier limestone texture for a Japanese HD-2D RPG environment.
Perfectly orthographic flat diffuse stone swatch (square 1:1, seamless and tileable) designed for sculpted 3D Gothic piers and engaged stone shafts.
Bolder, slightly chunkier Octopath-style deliberate pixel clusters expressing ancient stacked limestone drum stone: very subtle widely spaced horizontal dressed drum seams (2-3 faint hairline stone drum joints only — NEVER brick masonry!), readable medium-scale sedimentary mineral bands, localized weathered edge spalling, cool grey-slate shadows and warm ivory-grey weathered stone planes.
Matte hand-carved limestone character with high readability from 25-35m gameplay camera distance.
NO rectangular brick wall layout. NO baked vertical cylinder shading or painted metallic stripes. NO baked fluting shadows. NO random fine noise or concrete speckle. NO perspective or cast shadows."""
    ),
    (
        "e1_altar_cand_a_honed_calcite",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        """ASSET PROMPT — GOTHIC HERO ALTAR STONE CANDIDATE A (HONED SACRED LIMESTONE WITH CALCITE VEINS):
Premium handcrafted HD-2D pixel-art material for a monumental ancient Gothic ecclesiastical Hero Altar.
Perfectly orthographic flat albedo material swatch, square 1:1 composition, seamless and tileable.
Refined honed pale dove-grey and muted warm-ivory sacred cathedral limestone, delicate restrained pale calcite mineral veins flowing organically across broad calm stone planes, meaningful medium-scale artisan chisel marks, subtle historical surface wear, and faint age discoloration.
Solemn heirloom stone craftsmanship built from deliberate, coherent pixel clusters (~192x192 pixel-art density), carefully organized matte stone planes, and subtle selective worn edges designed for BOTH close-up Hero Asset inspection and normal fixed-camera gameplay readability.
Do NOT use wall-brick textures or masonry grids. Do NOT imitate polished plastic or glossy modern marble tiles. No artificial shiny gradients, no baked dramatic lighting, no random high-frequency noise, no heavy cracks, no golden ornaments painted into albedo."""
    ),
    (
        "e1_altar_cand_b_aged_carved_patina",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        """ASSET PROMPT — GOTHIC HERO ALTAR STONE CANDIDATE B (VENERABLE AGED CARVED SANCTUARY STONE):
Premium handcrafted HD-2D pixel-art material for an ancient sacred Gothic cathedral altar slab and carved liturgical dado.
Perfectly orthographic flat albedo material swatch, square 1:1 composition, seamless and tileable.
Slightly warmer, deeper weathered antique sanctuary limestone (muted warm stone-grey, cool-ash shadow pockets, restrained pale cream worn highlights) featuring tactile hand-tooled chisel planes, subtle recessed dust patina, delicate ancient wear marks, and restrained sedimentary veining.
Chunky, authoritative Octopath-style pixel-cluster craftsmanship designed to harmonize with antique bronze fittings and deep violet altar vestments without losing readability at fixed gameplay distance.
NO brick wall grid. NO glossy marble sheen. NO painted 3D arches, reliefs, or perspective. NO uniform black outlines. NO baked directional shadows or spotlights. NO random microscopic noise."""
    ),
]

manifest_rows = []
for name, out_rel, ref_rel, body in SPECS:
    p = PDIR / f"{name}.md"
    p.write_text(GLOBAL_HEADER.format(out_rel=out_rel) + "\n" + body + "\n", encoding="utf-8")
    manifest_rows.append((name, str(p.relative_to(ROOT)).replace("\\", "/"), out_rel, ref_rel))

def write_queue(script_path: pathlib.Path, rows: list[tuple[str, str, str, str]]) -> None:
    lines = [
        "#!/usr/bin/env bash",
        "set -u",
        'export PATH="/home/neo/.nvm/versions/node/v26.13.1/bin:$PATH"',
        'mkdir -p "$HOME/.codex/generated_images"',
        'cd /mnt/d/GameDev/cathedral-demo',
        'echo "[V8-E1] CODEX=$(which codex) VER=$(codex --version) PROXY=${https_proxy:-none}"',
        "",
    ]
    for name, prompt_rel, out_rel, ref_rel in rows:
        lines += [
            f'if [ -f "{out_rel}" ]; then',
            f'  echo "[V8-E1] SKIP existing {out_rel}"',
            "else",
            f'  echo "[V8-E1] >>> Generating {name} via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."',
            f'  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \\',
            f'    -i "{ref_rel}" --json \\',
            f'    -o "assets/environment/cathedral_v8/generation_logs/{name}_last_msg.txt" \\',
            f'    - < "{prompt_rel}" \\',
            f'    > "assets/environment/cathedral_v8/generation_logs/{name}.jsonl" \\',
            f'    2> "assets/environment/cathedral_v8/generation_logs/{name}_stderr.log"',
            '  EC=$?',
            f'  echo "[V8-E1] <<< {name} exit=$EC file=$(ls -lh "{out_rel}" 2>&1 || echo MISSING)"',
            "fi",
            "",
        ]
    script_path.parent.mkdir(parents=True, exist_ok=True)
    with open(script_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

write_queue(ROOT / "tools/v8/run_e1_queue1_wall_floor.sh", manifest_rows[:4])
write_queue(ROOT / "tools/v8/run_e1_queue2_col_altar.sh", manifest_rows[4:])
print(f"Wrote {len(SPECS)} Gate E1 prompts and 2 clean sequential WSL Codex runners OK")
