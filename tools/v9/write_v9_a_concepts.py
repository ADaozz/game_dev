# -*- coding: utf-8 -*-
"""Cathedral HD-2D V9 — Gate V9-A Three Distinct Art Direction Concept Prompts & Runners.

Generates 3 genuinely distinct scene-level HD-2D dark-fantasy pixel-art concepts via
local WSL Codex CLI (`gpt-5.6-sol` + built-in `image_gen`), constrained strictly by:
  - Fixed CAM_B_V7_1_FINAL wide Gothic cathedral framing (16:9).
  - Immutable 128px Dark-Fantasy Knight scale (~14.3% frame height on open combat plane).
  - Open unobstructed horizontal combat arena (NO pews blocking the combat plane!).
  - Architectural & lighting quality bar anchored by the user's target HD-2D cathedral reference.
"""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(r"D:\GameDev\game_dev")
PDIR = ROOT / "assets/environment/cathedral_v9/prompts/concepts"
OUT_REL_DIR = "assets/environment/cathedral_v9/concepts"
LOG_REL_DIR = "assets/environment/cathedral_v9/generation_logs/concepts"
TOOLS_V9 = ROOT / "tools/v9"

for d in (PDIR, ROOT / OUT_REL_DIR, ROOT / LOG_REL_DIR, TOOLS_V9):
    d.mkdir(parents=True, exist_ok=True)

KNIGHT_1 = "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png"
KNIGHT_2 = "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png"
USER_REF = "assets/environment/cathedral_v9/references/user_target_hd2d_cathedral_ref.jpg"
CAMB_REF = "reviews/cathedral_v8/runtime/e1_1_art_lab/01_cam_b_v7_1_original_pure_albedo.png"

HEADER = """Use the built-in `image_gen` tool (`imagegen` skill) to generate ONE brand-new 16:9 landscape raster PNG scene concept artwork for Cathedral HD-2D V9 (Gate V9-A).

REFERENCE IMAGE ROLES (4 attached images in exact order):
- Attached Image 1 (`knight_body_128px_4x.png`) & Attached Image 2 (`knight_combat_body_128px_4x.png`):
  PRIMARY INTERNAL CHARACTER & PIXEL-CRAFT BENCHMARK. Place a mature dark-fantasy pixel knight matching this exact dark-steel armor, crimson cloak, and grounded ~14-15% vertical screen height on the open foreground combat arena floor (strictly as a scale & visual-unity anchor; NEVER redesign him into a chibi/SD sprite!).
- Attached Image 3 (`user_target_hd2d_cathedral_ref.jpg`):
  TARGET HD-2D QUALITY & LIGHTING BENCHMARK. Study its sculptural ashlar masonry blocks, distinct carved column capitals/plinths/arch voussoirs, deep shadowed side aisles & vaults, quiet reflective dark-slate flagstone floor, localized warm wrought-iron chandeliers/lanterns, and crisp upper-left golden clerestory sunbeams!
  CRITICAL ADAPTATION: Do NOT copy its wooden church pews or chibi RPG characters! Keep our wide open horizontal combat arena completely clear of pews, and translate its sculptural HD-2D cathedral quality into our original dark-fantasy Heretical Sanctuary world!
- Attached Image 4 (`01_cam_b_v7_1_original_pure_albedo.png`):
  FIXED CAMERA & SPATIAL LAYOUT CONSTRAINT ONLY (symmetrical wide Gothic nave, flanking tall colonnades, open central combat floor, raised dais steps, monumental central altar + astrolabe/armillary relic, tall triple rear stained glass windows).

HARD PIPELINE RULES:
1. You MUST invoke the built-in `image_gen` tool to create ONE crisp 16:9 widescreen raster PNG.
2. STRICTLY FORBIDDEN: Do NOT draw, synthesize, post-process, or fake with Python/Pillow/SVG/Canvas.
3. Copy the EXACT unmodified raw PNG byte-for-byte from `$CODEX_HOME/generated_images/` to:
   `{out_rel}`
4. Verify with `file` and `sha256sum` that source and destination match byte-for-byte, and report original path, workspace path, dimensions, and SHA-256.

SHARED V9 ART DIRECTION:
High-Craft Dark Fantasy Pixel Art x Cinematic HD-2D. Shape First, Texture Second. Commercial indie game promotional-screenshot quality. Deliberate sculptural pixel clusters across architecture, floor, metal, cloth, and stained glass—zero photorealistic textures, zero camo blotchy stone, zero text/UI/HUD, zero cheap horror skulls or neon purple wash.
"""

CONCEPTS = [
    (
        "v9_a_dir_a_sacred_monumentality",
        f"{OUT_REL_DIR}/v9_a_dir_a_sacred_monumentality_raw.png",
        """CONCEPT DIRECTION A — SACRED MONUMENTALITY (Solemn Warm-Ash Gothic Grandeur):
Compose a breathtaking 16:9 HD-2D dark-fantasy pixel-art cathedral interior concept emphasizing monumental architectural stability, sculpted masonry order, and sacred focal gravity.
- Architecture & Shape-First Craft: Massive rectangular-block dressed ashlar piers with crisp multi-tier octagonal bases, clearly sculpted acanthus/moulded stone capitals, bold stepped pointed arch voussoirs, and deep recessed vault ribs—clean broad quiet stone planes with zero camo stone noise!
- Color & Value Script: Deep charcoal-umber shadowed side aisles and high vault pockets framing warm weathered ash-taupe limestone piers, calm dark-slate combat flagstones with subtle grazing golden sheen (100% open unobstructed boss combat arena), deep ceremonial oxblood-crimson altar runner and tall crimson-gold embroidered banners hanging between upper arches.
- Focal Hierarchy & Lighting: Radiant diagonal golden sunbeams pouring from upper-left clerestory lancets across the shadowed nave; luminous pixel-authored central Sun-Eye & robed-figure leaded stained glass triptych (sapphire, amber, muted ruby) crowning a monumental stepped limestone Hero Altar with a central antique-bronze Armillary Sphere & flanking golden candelabra pools. Suspended dark wrought-iron ring chandeliers and warm wall sconces create rhythmic warm light pools along both colonnades.
- Character Compatibility: Our mature 128px-proportioned dark-steel Knight with flowing dark-crimson cloak stands cleanly at ~14.5% frame height on the open combat floor (off-center left facing the altar), casting a grounded directional shadow—proving effortless silhouette readability and unified handcrafted pixel-art language!"""
    ),
    (
        "v9_a_dir_b_decayed_liturgical_beauty",
        f"{OUT_REL_DIR}/v9_a_dir_b_decayed_liturgical_beauty_raw.png",
        """CONCEPT DIRECTION B — DECAYED LITURGICAL BEAUTY (Venerable Ruin, Patina & Silent Reverence):
Compose a breathtaking 16:9 HD-2D dark-fantasy pixel-art cathedral interior concept that is SUBSTANTIALLY DIFFERENT from Direction A in architectural wear, atmosphere, color script, and storytelling (NOT a color filter swap!).
- Architectural Identity & Decay Storytelling: An ancient, long-abandoned ecclesiastical sanctuary preserving solemn sculptural beauty amid centuries of quiet decay—partially weathered and subtly fractured ashlar cornices, stepped plinth stones darkened by floor damp, selective deep velvet-olive moss colonies nestled organically inside damp base seams and window sills, weathered carved stone balustrades flanking the raised choir steps, and worn hollowed flagstone paving across the wide open combat arena.
- Distinct Color & Value Script: Cooler weathered ash-slate and pale aged bone-grey limestone shadows paired with muted antique parchment lit stone planes, tarnished verdigris-patinated bronze censers and hanging chain lamps, faded burgundy-wine frayed ceremonial banners, and cool silver-indigo twilight streaming from tall broken-edge clerestory openings—contrasted strictly by a warm flickering central altar brazier and cluster of wax tapers illuminating the venerable carved stone altar and patinated Armillary Sphere.
- Atmospheric Depth: Subtle sunken incense mist clinging low strictly behind the altar dais and deep outer aisles (keeping the foreground combat plane razor-clear), pale silver-gold angled light rays piercing upper vaults, muted jewel sapphire and desaturated amber leaded pixel stained glass.
- Character Compatibility: Our mature dark-steel & crimson-cloak Knight stands at ~14.5% height on the weathered open combat flagstones in a combat-ready stance, reading crisply against the calm cool-slate floor and quiet atmospheric depth—mature Blasphemous x Octopath II pixel-art reverence, zero cheap horror gore or skulls!"""
    ),
    (
        "v9_a_dir_c_occult_architectural_elegance",
        f"{OUT_REL_DIR}/v9_a_dir_c_occult_architectural_elegance_raw.png",
        """CONCEPT DIRECTION C — OCCULT ARCHITECTURAL ELEGANCE (Heretical Astronomical Sanctuary & Sculpted Contrast):
Compose a breathtaking 16:9 HD-2D dark-fantasy pixel-art cathedral interior concept that is SUBSTANTIALLY DIFFERENT from both Directions A and B in architectural material contrast, bespoke religious-astronomical iconography, and sculptural drama!
- Architectural & World-Building Identity: A monumental esoteric astronomical cathedral dedicated to a heretical solar-celestial order—striking two-tone structural stonework contrasting dark charcoal-basalt Gothic arch ribs, structural pilasters, and stepped plinth frames against carved pale silver-limestone pier shafts and sculpted astrolabe-relief spandrels! Towering wrought-iron and antique-bronze celestial ring chandeliers suspended on heavy chains, bespoke inlaid bronze-and-slate geometric floor border framing a dark, serene basalt-limestone combat arena.
- Focal Sanctuary & Iconography: Monumental tiered dark-and-ivory sculpted Hero Altar bearing bold carved solar-eclipse relief panels, flanked by tall black-iron ritual braziers and deep crimson-black gold-threaded banners bearing a stark Sun-Eye astrolabe sigil. A grand, finely articulated oxidized antique-bronze Armillary Sphere hovers/mounts dramatically before towering pixel-authored astronomical stained glass (deep midnight sapphire, antique gold celestial arcs, restrained liturgical violet & crimson—NEVER gaudy neon purple!).
- Lighting & Chiaroscuro: Dramatic cool moonlight-sapphire grazing high vaulted stone ribs balanced against sharp golden amber directional rays and intimate warm firelight from flanking wrought-iron braziers and altar candles—high-contrast sculptural drama with generous quiet dark resting zones.
- Character Compatibility: Our mature dark-steel & crimson-cloak Knight stands at ~14.5% height on the serene dark combat floor, framed seamlessly by the bespoke architectural rhythm and sculptural HD-2D pixel craftsmanship!"""
    ),
]


def main() -> None:
    for cid, out_rel, body in CONCEPTS:
        p = PDIR / f"{cid}.md"
        p.write_text(HEADER.format(out_rel=out_rel) + "\n" + body + "\n", encoding="utf-8")
        sh = TOOLS_V9 / f"run_{cid}.sh"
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
            f'echo "[V9-A] >>> Generating {cid} via local WSL Codex CLI (gpt-5.6-sol + image_gen)..."',
            f'codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \\',
            f'  -i "{KNIGHT_1}" \\',
            f'  -i "{KNIGHT_2}" \\',
            f'  -i "{USER_REF}" \\',
            f'  -i "{CAMB_REF}" \\',
            f'  --json \\',
            f'  -o "{LOG_REL_DIR}/{cid}_last_msg.txt" \\',
            f'  - < "assets/environment/cathedral_v9/prompts/concepts/{cid}.md" \\',
            f'  > "{LOG_REL_DIR}/{cid}.jsonl" \\',
            f'  2> "{LOG_REL_DIR}/{cid}_stderr.log"',
            'EC=$?',
            f'echo "[V9-A] <<< {cid} exit=$EC file=$(ls -lh "{out_rel}" 2>&1 || echo MISSING)"',
        ]
        with open(sh, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    print("Wrote 3 V9-A concept prompts and parallel WSL Codex runners OK")


if __name__ == "__main__":
    main()
