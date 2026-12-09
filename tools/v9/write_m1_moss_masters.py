# -*- coding: utf-8 -*-
"""Cathedral HD-2D Gate M1 — 7 Categories x 3 Independent Pixel-Art Moss Masters (21 RGBA Assets).

Generates 21 genuinely independent transparent RGBA pixel-art moss decal masters via local
WSL Codex CLI (`gpt-5.6-sol` + built-in `image_gen` per `/home/neo/.codex/skills/.system/imagegen/SKILL.md`).
Every prompt embeds the exact Gate M1 Section 5 Master Prompt, category-specific morphology,
128px Knight pixel craft benchmark, V9 dressed stone reference, HD-2D cathedral reference,
and V6 leafy moss as an explicit anti-example.
"""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(r"D:\GameDev\game_dev")
PDIR = ROOT / "assets/environment/cathedral_v9/moss_m1/prompts"
RAW_REL = "assets/environment/cathedral_v9/moss_m1/raw_masters"
LOG_REL = "assets/environment/cathedral_v9/moss_m1/generation_logs"
TOOLS_M1 = ROOT / "tools/v9/moss_m1"

for d in (PDIR, ROOT / RAW_REL, ROOT / LOG_REL, TOOLS_M1):
    d.mkdir(parents=True, exist_ok=True)

KNIGHT_REF = "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png"
STONE_REF = "assets/environment/cathedral_v9/raw_masters/v9_wall_cand_a_warm_ash_ashlar_raw.png"
OT2_REF = "assets/environment/cathedral_v9/concepts/v9_a_dir_b_decayed_liturgical_beauty_raw.png"

V6_ANTI_CLUMP = "game/assets/textures/cathedral_v6/v6_moss_01_clump_large_rgba.png"
V6_ANTI_BASE = "game/assets/textures/cathedral_v6/v6_moss_03_wall_base_rgba.png"
V6_ANTI_PLINTH = "game/assets/textures/cathedral_v6/v6_moss_04_pier_plinth_rgba.png"
V6_ANTI_SEAM = "game/assets/textures/cathedral_v6/v6_moss_05_seam_horiz_rgba.png"
V6_ANTI_CORNER = "game/assets/textures/cathedral_v6/v6_moss_06_seam_corner_rgba.png"
V6_ANTI_VERT = "game/assets/textures/cathedral_v6/v6_moss_08_vertical_corner_rgba.png"

MASTER_PROMPT_CORE = """Use the built-in `image_gen` tool (following `/home/neo/.codex/skills/.system/imagegen/SKILL.md`: built-in `image_gen` default mode with genuine transparent background preserving generated alpha) to create ONE brand-new 1:1 square transparent RGBA handcrafted pixel-art moss decal master PNG.

HARD PIPELINE RULES:
1. You MUST invoke the built-in `image_gen` tool requesting a **genuine transparent background** (`background: transparent` / transparent RGBA PNG) and preserve the generated alpha channel intact.
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, post-process, or fake with Python/Pillow/SVG/Canvas.
3. Copy the EXACT unmodified raw transparent RGBA PNG byte-for-byte from `$CODEX_HOME/generated_images/` to:
   `{out_rel}`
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
"""

# 7 categories x 3 genuinely distinct candidates = 21 independent transparent RGBA masters
MOSS_SPECS = [
    # 1. MICRO MOSS (cracks & mortar fissures)
    (
        "micro_moss_01_fissure_specks", V6_ANTI_SEAM,
        """CATEGORY 1 — MICRO MOSS (Candidate 1 of 3: Diagonal Stone-Crack Micro Clusters).
Morphology & Placement: Tiny sparse constellation of 5-7 compact velvety pixel-moss tufts tracing an unseen narrow diagonal stone fracture across the middle of the transparent canvas.
Structure & Lifecycle: Very thin, early-colonization lichen-and-velvet-moss clusters (each main cluster 4-10 art-pixels wide) with crisp stepped boundaries, dark damp `#30392B` fissure cores, mature olive `#56623C` bodies, and 3-4 tiny 2x2 detached satellite pixel specks. Large generous transparent space around clusters so underlying stone shows clearly!"""
    ),
    (
        "micro_moss_02_mortar_pockets", V6_ANTI_SEAM,
        """CATEGORY 1 — MICRO MOSS (Candidate 2 of 3: Horizontal Mortar-Intersection Micro Pockets).
Morphology & Placement: Asymmetrical T-junction constellation of compact, dense micro velvety moss tufts nestled where a horizontal mortar bed meets a vertical stone joint.
Structure & Lifecycle: Three small uneven dense olive-green pockets (`#30392B` core, `#424C32` mid, `#69754A` fresh lip) paired with weathered dry `#6D6744` specks tapering off horizontally. Completely flat compact moss texture — ZERO stems, ZERO leaves!"""
    ),
    (
        "micro_moss_03_weathered_spores", V6_ANTI_CLUMP,
        """CATEGORY 1 — MICRO MOSS (Candidate 3 of 3: Aged Scattered Pore-Pitting Micro Colonies).
Morphology & Placement: Scattered asymmetric archipelago of 8-10 tiny low-profile velvety moss islands colonizing pitted porous weathered limestone cavities.
Structure & Lifecycle: Older partially dried colony mix — strong earthy olive-brown `#6D6744` and dark moss `#424C32` with only tiny selective `#828957` fresh buds at 2 cluster centers. Crisp pixel clusters, generous empty transparent gaps between islands."""
    ),

    # 2. SEAM MOSS (horizontal brick & floor joints)
    (
        "seam_moss_01_broken_horizontal", V6_ANTI_SEAM,
        """CATEGORY 2 — SEAM MOSS (Candidate 1 of 3: Discontinuous Horizontal Ashlar Bed-Joint Ribbon).
Morphology & Placement: Long, narrow, broken horizontal velvety moss band stretching from left to right across the horizontal centerline of the canvas (occupying ~22-30% of canvas height, ~88% width) — specifically built to sit inside a horizontal stone mortar joint!
Structure & Lifecycle: Three connected-yet-interrupted velvety cushion segments separated by clean narrow bare-stone gaps, thickest along the center seam (`#30392B` / `#424C32`) with crisp stepped uneven top/bottom cushion edges (`#56623C` / `#69754A`) and tiny detached 2-3px satellite dots. ZERO hanging dripping strands or vines!"""
    ),
    (
        "seam_moss_02_stepped_mortar_l", V6_ANTI_SEAM,
        """CATEGORY 2 — SEAM MOSS (Candidate 2 of 3: Stepped Ashlar Joint-Step Ribbon).
Morphology & Placement: Narrow velvety moss ribbon tracing a horizontal mortar seam that makes a crisp orthogonal 90-degree vertical jog upward around an unseen stone block corner, then continues horizontally.
Structure & Lifecycle: Dense velvety dark-olive build-up strictly inside the orthogonal step corner (`#30392B` / `#56623C`), thinning into broken mossy pixel crumbs (`#6D6744` dried edge) along the outer seam ends. Crisp square pixel steps, ZERO foliage leaves!"""
    ),
    (
        "seam_moss_03_vertical_crack_seam", V6_ANTI_VERT,
        """CATEGORY 2 — SEAM MOSS (Candidate 3 of 3: Narrow Vertical Stone-Joint & Runoff Crack Strip).
Morphology & Placement: Tall, slender, discontinuous vertical velvety moss strip oriented vertically along the center axis (~22-30% canvas width, ~86% height) for vertical masonry joints and narrow water-seepage cracks!
Structure & Lifecycle: Compact flat stone-hugging pixel cushions clustered tighter near the lower-middle damp pocket and breaking into scattered micro tufts toward the upper dry tip. Must read as pressed-flat velvet cushion moss — ZERO weeping vine curtains or hanging leaves!"""
    ),

    # 3. SURFACE COLONY (flat damp limestone face patches)
    (
        "surface_colony_01_velvet_archipelago", V6_ANTI_CLUMP,
        """CATEGORY 3 — SURFACE COLONY (Candidate 1 of 3: Flat Asymmetric Velvety Cushion Archipelago).
Morphology & Placement: Irregular, low-profile, flat velvety moss colony adhering directly onto a damp dressed stone block face.
Structure & Lifecycle: One larger asymmetrical crescent-shaped mature velvet island (`#30392B` inner core, `#424C32` & `#56623C` dense tufted body, selective `#69754A` fresh edge clusters) with two internal bare-stone pinholes exposing stone underneath, surrounded by 5-6 irregular smaller satellite colonies of varying sizes. Crisp stair-step pixel silhouette — ZERO branching shrub limbs, ZERO leaves!"""
    ),
    (
        "surface_colony_02_aged_ring_patina", V6_ANTI_CLUMP,
        """CATEGORY 3 — SURFACE COLONY (Candidate 2 of 3: Aged Weathering Ring & Dried-Core Colony).
Morphology & Placement: Mature centuries-old flat velvety limestone moss patch whose oldest center has partially weathered and dried into muted ochre-olive `#6D6744` & bare stone gaps while the damper outer perimeter continues growing in fresh muted sage `#56623C` / `#69754A`.
Structure & Lifecycle: Very low, tightly pressed organic pixel-cluster texture with jagged asymmetric stepped boundaries and sparse satellite flecks. Reads immediately as botanical lichen/velvet stone moss rather than foliage."""
    ),
    (
        "surface_colony_03_seepage_fan", V6_ANTI_CLUMP,
        """CATEGORY 3 — SURFACE COLONY (Candidate 3 of 3: Asymmetric Damp-Seepage Colony).
Morphology & Placement: Flat stone-hugging velvety moss colony formed along a slow downward moisture seep on an ashlar face — slightly denser and darker-olive (`#30392B` / `#424C32`) near the upper-left moisture point, spreading downward and rightward into broken, scalloped velvety pixel islands with dry muted edges (`#6D6744`).
Structure & Lifecycle: Completely flush flat velvety surface mat with discrete pixel clusters — ZERO dripping vine icicles, ZERO protruding fern tips!"""
    ),

    # 4. WALL BASE MOSS (dense bottom floor-wall junction fading upward)
    (
        "wall_base_moss_01_capillary_rise", V6_ANTI_BASE,
        """CATEGORY 4 — WALL BASE MOSS (Candidate 1 of 3: Dense Ground-Junction Base Rising Unevenly Upward).
Morphology & Placement: Anchored tightly along the flat horizontal BOTTOM edge of the canvas (the wall-floor junction), thickest and darkest along the lower 25% (`#30392B` / `#424C32`), rising unevenly on the left side up to ~65% height via capillary dampness while staying low (~25%) on the right, breaking cleanly into scattered micro velvet islands near the top!
Structure & Lifecycle: Compact flat cushion pixel clusters that hug the stone wall flush — ZERO upright shrub shoots, ZERO leaf clusters, ZERO grass blades!"""
    ),
    (
        "wall_base_moss_02_mortar_climb", V6_ANTI_BASE,
        """CATEGORY 4 — WALL BASE MOSS (Candidate 2 of 3: Stepped Lower-Course Base Colony).
Morphology & Placement: Continuous velvety dark-olive moss band hugging the bottom floor-wall seam, stepping upward along two asymmetric vertical mortar channels into horizontal blocky cushion tongues, then dissolving into crisp detached 2-4px pixel satellites above.
Structure & Lifecycle: Rich mature olive body (`#56623C`) with dry `#6D6744` upper margins and sparse `#828957` fresh pixel buds near the damp base shadow. Flat compact velvet texture ONLY!"""
    ),
    (
        "wall_base_moss_03_sparse_damp_apron", V6_ANTI_BASE,
        """CATEGORY 4 — WALL BASE MOSS (Candidate 3 of 3: Restrained Broken Wall-Foot Apron).
Morphology & Placement: More restrained, interrupted horizontal wall-base velvety moss strip hugging the bottom edge with two bare-stone breaks where dry airflow prevented full spread, and subtle low velvety mounds (20-40% canvas height) tapering gently into tiny pixel crumbs.
Structure & Lifecycle: Ideal for restrained ancient masonry — sober muted olive & dark moss tones, zero lush bush tufts!"""
    ),

    # 5. CORNER MOSS (inner architectural corners & recessed wall junctions)
    (
        "corner_moss_01_inner_vertical_l", V6_ANTI_CORNER,
        """CATEGORY 5 — CORNER MOSS (Candidate 1 of 3: Inner Wall-Corner Asymmetric L-Junction).
Morphology & Placement: Velvety moss colony nestled along the LEFT vertical edge and BOTTOM horizontal edge (forming an organic asymmetric L-shaped architectural inner-corner accumulation), densest and darkest deep inside the bottom-left inner corner pocket (`#30392B` / `#424C32`) and thinning unevenly outward along both corner seams into broken satellite pixel clusters.
Structure & Lifecycle: Tightly adhering flat velvet stone-corner moss — ZERO woody vine branches, ZERO fern leaves!"""
    ),
    (
        "corner_moss_02_recess_vertical_spine", V6_ANTI_VERT,
        """CATEGORY 5 — CORNER MOSS (Candidate 2 of 3: Deep Recessed Inner-Corner Vertical Accumulation).
Morphology & Placement: Asymmetric vertical velvety cushion column anchored tightly along an architectural inner corner seam down the center-left, wider near the damp bottom (~45% width) and stepping irregularly inward along horizontal stone-course recesses up to ~85% height with detached micro flecks flanking the crease.
Structure & Lifecycle: Dense dark damp core `#30392B`, mature olive velvet `#56623C`, subtle weathered `#6D6744` outer transition. ZERO hanging vines or leaves!"""
    ),
    (
        "corner_moss_03_upper_sill_angle", V6_ANTI_CORNER,
        """CATEGORY 5 — CORNER MOSS (Candidate 3 of 3: Window-Sill & Corner Runoff Pocket).
Morphology & Placement: Asymmetric top-left architectural corner & sill-runoff velvety moss colony — concentrated densely in the upper-left water-catch recess (`#30392B` / `#424C32` / `#56623C`), spreading narrowly rightward along the horizontal sill lip and trailing downward along the left vertical corner seam into delicate fragmented micro velvet clusters.
Structure & Lifecycle: Compact flat mineral-hugging velvet pixel texture, zero dripping icicle vines or leafy tendrils!"""
    ),

    # 6. PLINTH MOSS (stepped pier bases, chamfer ledges & base grooves)
    (
        "plinth_moss_01_stepped_chamfer", V6_ANTI_PLINTH,
        """CATEGORY 6 — PLINTH MOSS (Candidate 1 of 3: Two-Tier Stepped Pier-Plinth Ledge Colony).
Morphology & Placement: Velvety moss built specifically to hug a stepped Gothic column plinth — two staggered horizontal accumulation bands (a denser lower footing cushion along the bottom edge and a narrower upper-mid chamfer-groove ribbon) loosely bridged on one side by a damp velvety patch, leaving crisp bare-stone bevels exposed!
Structure & Lifecycle: Restrained ancient olive-sage & dark moss core with tiny dried `#6D6744` outer flecks. Strictly flat stone-clinging velvet moss, ZERO hanging bush fronds!"""
    ),
    (
        "plinth_moss_02_base_groove_pocket", V6_ANTI_PLINTH,
        """CATEGORY 6 — PLINTH MOSS (Candidate 2 of 3: Recessed Pier-Plinth Side Groove).
Morphology & Placement: Compact asymmetric velvety moss pocket concentrated along the lower-right recessed bevel and base joint of an octagonal stone pier plinth, hugging the horizontal stepped shelf and breaking leftward into scattered pixel-cluster islands.
Structure & Lifecycle: Mature dark olive `#424C32` & `#56623C` cushion texture with selective pale `#828957` fresh velvet rim clusters along the damp shelf lip. ZERO leaves, ZERO shrub outline!"""
    ),
    (
        "plinth_moss_03_aged_collar_ring", V6_ANTI_PLINTH,
        """CATEGORY 6 — PLINTH MOSS (Candidate 3 of 3: Weathered Pier-Base Collar & Moisture Rim).
Morphology & Placement: Restrained weathered velvety moss strip clinging along the lower sculpted plinth groove with an aged, patchy distribution — thicker dark-olive cushion pockets in two recessed notches separated by worn bare limestone gaps and subtle dried brown-olive `#6D6744` fringe clusters.
Structure & Lifecycle: Crisp square pixel grid matching 128px Knight craft, completely flush to carved stone."""
    ),

    # 7. FLOOR CARPET MOSS (low fragmented horizontal floor-edge & damp-margin mats)
    (
        "floor_carpet_moss_01_flagstone_web", V6_ANTI_CLUMP,
        """CATEGORY 7 — FLOOR CARPET MOSS (Candidate 1 of 3: Top-Down Orthogonal Flagstone-Joint Moss Carpet).
Morphology & Placement: Strict orthographic TOP-DOWN view of a low-profile, fragmented horizontal velvety moss mat creeping along damp cathedral floor-slab seams near a side aisle — denser velvety olive cushions tracing perpendicular flagstone joints (`#30392B` / `#424C32` / `#56623C`) and spilling asymmetrically across one slab corner while leaving generous clean stone patches exposed!
Structure & Lifecycle: Ultra-low flat velvety ground moss carpet — ZERO upright grass blades, ZERO fern rosettes, ZERO leaves, ZERO drop shadow!"""
    ),
    (
        "floor_carpet_moss_02_damp_margin_mat", V6_ANTI_CLUMP,
        """CATEGORY 7 — FLOOR CARPET MOSS (Candidate 2 of 3: Top-Down Damp Floor-Edge Broken Velvet Patch).
Morphology & Placement: Strict orthographic TOP-DOWN view of a horizontal weathered velvet moss carpet spreading from one damp wall-edge margin (left edge dense `#30392B` / `#424C32`) outward rightward into broken, stepped archipelago islands (`#56623C` / `#69754A` / `#6D6744` foot-worn outer specks) so it transitions naturally toward the clean combat floor!
Structure & Lifecycle: Flat compact velvety pixel clusters, crisp irregular stepped contour, completely neutral top-down diffuse albedo."""
    ),
    (
        "floor_carpet_moss_03_pooled_corner_carpet", V6_ANTI_CLUMP,
        """CATEGORY 7 — FLOOR CARPET MOSS (Candidate 3 of 3: Top-Down Shaded Floor-Corner Moisture Carpet).
Morphology & Placement: Strict orthographic TOP-DOWN view of a shaded damp floor-corner velvety moss carpet — dense dark damp olive-moss cushion (`#30392B` / `#424C32`) concentrated toward the upper-left corner with organic internal bare-stone voids, subtle mature olive `#56623C` lobes, sparse `#828957` fresh velvet pinpoint buds, and delicate detached micro islands trailing outward.
Structure & Lifecycle: Ultra-flat floor-hugging velvet moss pixel art, zero bushes/ferns/clovers, genuine transparent RGBA."""
    ),
]


def main() -> None:
    batch_size = 4
    batches = [MOSS_SPECS[i:i + batch_size] for i in range(0, len(MOSS_SPECS), batch_size)]

    for mid, anti_ref, body in MOSS_SPECS:
        out_rel = f"{RAW_REL}/{mid}_raw.png"
        p = PDIR / f"{mid}.md"
        p.write_text(
            MASTER_PROMPT_CORE.format(out_rel=out_rel) + "\n" + body + "\n",
            encoding="utf-8",
        )
        sh = TOOLS_M1 / f"run_m1_{mid}.sh"
        refs = [KNIGHT_REF, STONE_REF, OT2_REF, anti_ref]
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
            f'if [ -s "{out_rel}" ]; then echo "[M1] SKIP existing {mid}"; exit 0; fi',
            f'echo "[M1] >>> Generating {mid} via local WSL Codex CLI (gpt-5.6-sol + image_gen transparent RGBA)..."',
            'codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \\',
            f'{ref_flags} \\',
            '  --json \\',
            f'  -o "{LOG_REL}/{mid}_last_msg.txt" \\',
            f'  - < "assets/environment/cathedral_v9/moss_m1/prompts/{mid}.md" \\',
            f'  > "{LOG_REL}/{mid}.jsonl" \\',
            f'  2> "{LOG_REL}/{mid}_stderr.log"',
            'EC=$?',
            f'echo "[M1] <<< {mid} exit=$EC file=$(ls -lh "{out_rel}" 2>&1 || echo MISSING)"',
            'exit $EC',
        ]
        with open(sh, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")

    for bi, b in enumerate(batches, start=1):
        bsh = TOOLS_M1 / f"run_m1_batch_{bi}.sh"
        blines = ["#!/usr/bin/env bash", "set -u", f'echo "=== GATE M1 MOSS BATCH {bi} ({len(b)} parallel) ==="', "PIDS=()"]
        for mid, _, _ in b:
            blines.append(f'bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_{mid}.sh &')
            blines.append('PIDS+=($!)')
        blines.append('FAIL=0')
        blines.append('for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done')
        blines.append(f'echo "=== GATE M1 MOSS BATCH {bi} DONE (failures=$FAIL) ==="')
        blines.append('exit $FAIL')
        with open(bsh, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(blines) + "\n")

    print(f"Wrote {len(MOSS_SPECS)} Gate M1 moss prompts + {len(batches)} parallel batch runners OK")


if __name__ == "__main__":
    main()
