# -*- coding: utf-8 -*-
"""Cathedral HD-2D V9.1 — Strictly Capped 13-Call APIyi Reference-Guided Art Production Pipeline.

HARD CONSTRAINTS (V9.1 Section 13):
  - Backend: APIyi ONLY (ZERO Codex CLI image_gen!)
  - Primary model attempted: gemini-3-pro-image (Call #1 returned HTTP 429 upstream_rate_limit; logged honestly!)
  - Verified project fallback (explicitly authorized by Section 13): gpt-image-2.6-sunburst on APIyi!
    * Supports multi-image reference guidance via OpenAI Images /v1/images/edits multipart (image[])
    * And text-to-image via tools/v5/apiyi_image_adapter.py (/v1/images/generations)
  - Hard Cap: MAXIMUM 13 TOTAL REQUESTS INCLUDING ALL RETRIES & ERRORS!
  - Security: APIYI_API_KEY read ONLY from runtime environment; NEVER saved to files, prompts, logs, or manifest.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import pathlib
import sys
import time
from datetime import datetime, timezone
import requests
from PIL import Image

ROOT = pathlib.Path(r"D:\GameDev\game_dev")
sys.path.insert(0, str(ROOT / "tools" / "v5"))
import apiyi_image_adapter as adapter_mod  # noqa: E402

RAW_OUT_DIR = ROOT / "assets" / "environment" / "cathedral_v9_1" / "raw_masters"
CONCEPT_OUT_DIR = ROOT / "reviews" / "cathedral_v9_1" / "concepts"
CROP_DIR = ROOT / "reviews" / "cathedral_v9_1" / "ref_crops"
MANIFEST_PATH = ROOT / "reviews" / "cathedral_v9_1" / "APIYI_GENERATION_MANIFEST.json"
REG_PATH = ROOT / "reviews" / "cathedral_v9_1" / "approved_registry_v9_1.json"

ARCH_DIR = ROOT / "reviews" / "cathedral_v9_1" / "architecture_research"
KNIGHT_REF = ROOT / "assets" / "characters_and_weapons" / "combat_benchmark_01" / "gate_a2" / "character_native" / "128px" / "knight_body_128px_4x.png"
V71_LOCKED_SHOT = ROOT / "reviews" / "cathedral_v8" / "runtime" / "e1_1_art_lab" / "01_cam_b_v7_1_original_pure_albedo.png"

HARD_BUDGET_CAP = 13
OPENAI_EDITS_ENDPOINT = "https://api.apiyi.com/v1/images/edits"


def prepare_v9_negative_crops() -> dict[str, pathlib.Path]:
    """Prepares BOTH negative V9 defect crops AND flat-plane real-limestone reference swatches
    (stripping 3D perspective, column fluting, and carved depth so /v1/images/edits never bakes 3D geometry into 2D albedo!).
    """
    CROP_DIR.mkdir(parents=True, exist_ok=True)
    v9_pier = ROOT / "reviews" / "cathedral_v9" / "runtime" / "v9_s_final" / "v9_s_03_close_pier_mode_D.png"
    v9_floor = ROOT / "reviews" / "cathedral_v9" / "runtime" / "v9_s_final" / "v9_s_03_close_floor_knight_mode_D.png"
    v9_altar = ROOT / "reviews" / "cathedral_v9" / "runtime" / "v9_s_final" / "v9_s_03_close_altar_mode_D.png"

    specs = {
        "neg_tiled_pier": (v9_pier, (620, 220, 1020, 740)),
        "neg_gilded_cap": (v9_pier, (1120, 0, 1580, 380)),
        "neg_modern_floor": (v9_floor, (220, 520, 1360, 890)),
        "neg_white_steps": (v9_altar, (320, 560, 1280, 895)),
        "neg_blue_wall": (v9_altar, (920, 100, 1560, 520)),
        # Flat orthographic real-limestone material swatches cropped cleanly (ZERO arches/fluting/labyrinths!):
        "flat_notredame_shaft": (ARCH_DIR / "02_column_shafts" / "02_column_shafts_01_notre_dame_de_paris.jpg", (180, 260, 380, 560)),
        "flat_salisbury_floor": (ARCH_DIR / "06_arches_ribs_tracery" / "06_arches_ribs_tracery_06_salisbury_cathedral.jpg", (210, 990, 760, 1265)),
        "flat_portsmouth_floor": (ARCH_DIR / "05_floor_flagstones" / "05_floor_flagstones_08_chartres_cathedral.jpg", (680, 80, 950, 900)),
        "flat_purbeck_slab": (ARCH_DIR / "05_floor_flagstones" / "05_floor_flagstones_01_salisbury_cathedral.jpg", (40, 40, 220, 320)),
        "flat_carved_swatch": (ARCH_DIR / "03_capitals_bases" / "03_capitals_bases_06_notre_dame_de_paris.jpg", (760, 40, 955, 360)),
        "flat_chartres_ashlar": (ARCH_DIR / "04_wall_ashlar" / "04_wall_ashlar_05_chartres_cathedral.jpg", (440, 10, 540, 130)),
    }
    out = {}
    for k, (src, box) in specs.items():
        dst = CROP_DIR / f"{k}.png"
        with Image.open(src) as im:
            w, h = im.size
            x0, y0, x1, y1 = min(box[0], w - 16), min(box[1], h - 16), min(box[2], w), min(box[3], h)
            im.convert("RGB").crop((x0, y0, x1, y1)).save(dst, format="PNG")
        out[k] = dst
    return out


def build_task_specs(neg_crops: dict[str, pathlib.Path]) -> list[dict]:
    return [
        # --- 01-02: COLUMN SHAFT LIMESTONE (2) ---
        {
            "slot": 1,
            "id": "v9_1_col_shaft_a_dressed_limestone",
            "category": "column_shaft",
            "material_type": "Dressed Medieval Limestone (Continuous Load-Bearing Pier Shaft)",
            "construction_method": "Monolithic / tall drum-cut Lutetian & Bercheres dressed limestone; fine tooth-chisel dressing; ZERO vertical brick joints",
            "scale_m": "4.0m x 4.0m seamless surface wrap for cylindrical/clustered pier core & engaged shafts",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_col_shaft_a_dressed_limestone_raw.png",
            "refs": [
                ARCH_DIR / "02_column_shafts" / "02_column_shafts_04_chartres_cathedral.jpg",
                neg_crops["neg_tiled_pier"],
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Chartres Cathedral real compound pier): POSITIVE architectural & geological material reference. Study the continuous massive dressed limestone surface with NO brick grid.\n"
                "- Image 2 (Previous V9 pier closeup): NEGATIVE ERROR EXAMPLE TO FIX. Notice how Image 2 failed by wrapping rectangular wall-bricks/ceramic tiles with dark vertical joints onto a pillar. NEVER repeat that tiled grid!\n"
                "- Image 3 (128px dark fantasy Knight sprite): Internal pixel-art craftsmanship benchmark ONLY (transfer deliberate pixel-cluster intelligence and crisp stepped tonal control; do NOT copy the knight's black steel or crimson colors).\n\n"
                "TASK — Candidate A: Dressed Medieval Limestone Pier Shaft Albedo (4.0m x 4.0m seamless flat texture).\n"
                "A production-grade pixel-art albedo material for a massive medieval High Gothic cathedral pier, inspired by the dressed limestone surfaces of Chartres Cathedral and Notre-Dame de Paris. "
                "Continuous large-scale carved natural limestone, subtle sedimentary mineral variation, broad quiet stone surfaces (~80% calm low-frequency limestone planes), extremely restrained weathering, sparse historical fine chisel tooling traces, gentle cool-to-warm neutral grey and pale ash-buff hues (#8D8981 to #ABA59A). "
                "The material belongs to a massive load-bearing sculpted stone pier, NOT a masonry wall. "
                "Flat unlit orthographic diffuse albedo presentation, no baked directional illumination, no painted cylindrical shading, no perspective, no objects, seamless tileable surface sampling. "
                "Deliberate handcrafted pixel clusters and controlled mid-frequency stone details suitable for a premium Octopath Traveler II-grade HD-2D dark fantasy game.\n"
                "STRICTLY FORBIDDEN: Absolutely no ceramic tiles, no brick pattern, no rectangular grid, no vertical mortar joints, no horizontal tile grid, no bathroom marble, no polished modern granite, no repetitive outlined stone blocks, no photographic noise, no pixelated camouflage, no text or borders."
            ),
        },
        {
            "slot": 2,
            "id": "v9_1_col_shaft_b_weathered_shaft",
            "category": "column_shaft",
            "material_type": "Weathered Medieval Stone Shaft (Aged Continuous Carved Limestone)",
            "construction_method": "Centuries-aged continuous carved monolithic limestone pier shaft with faint sedimentary strata and localized historic mineral staining",
            "scale_m": "4.0m x 4.0m seamless cylindrical surface",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
            "refs": [
                neg_crops["flat_notredame_shaft"],
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Flat dressed limestone surface sample cropped from Notre-Dame de Paris): Use ONLY its calm natural limestone mineral color and quiet dressed surface grain.\n"
                "- Image 2 (128px dark fantasy Knight sprite): Internal pixel-art craftsmanship benchmark ONLY (transfer deliberate pixel-cluster intelligence; NEVER draw the knight or copy its black/crimson colors).\n\n"
                "CRITICAL COMPOSITION RULE: Generate a 100% FLAT, UNIFORM, EDGE-TO-EDGE 2D SEAMLESS ALBEDO TEXTURE FILLING THE ENTIRE SQUARE CANVAS! "
                "ZERO vertical column fluting, ZERO vertical grooves, ZERO cylindrical roll-off shading, ZERO 3D objects, ZERO shadows, ZERO brick/tile mortar grid!\n\n"
                "TASK — Candidate B: Continuous Dressed & Lightly Weathered Medieval Cathedral Limestone Albedo (4.0m x 4.0m seamless flat 2D texture for load-bearing pier shafts).\n"
                "Continuous massive carved natural Lutetian/Bercheres limestone surface with subtle horizontal sedimentary mineral variation, faint historical stone-chisel drag traces, sparse tiny natural calcareous pores, gentle warm-grey to neutral ash-grey tonal shifts (#848078 to #A6A096), and ~82% broad quiet low-frequency stone planes. "
                "Authored as authentic handcrafted HD-2D dark fantasy pixel art (Octopath Traveler II quality) with deliberate coherent multi-pixel clusters, crisp stepped transitions, and zero photographic noise. "
                "Completely flat unlit orthographic 2D diffuse albedo — evenly lit across the entire 1024x1024 square.\n"
                "STRICTLY FORBIDDEN: ZERO vertical fluting/pillars/grooves, ZERO vertical dark strips, ZERO painted cylindrical shading, ZERO brick or ceramic tile lines, ZERO rectangular grid, ZERO cracks everywhere, ZERO mosaic, ZERO text or frames."
            ),
        },
        # --- 03-04: HISTORICAL LIMESTONE FLAGSTONE FLOOR (Main Nave + Weathered Aisle/Ledger) ---
        {
            "slot": 3,
            "id": "v9_1_floor_a_nave_worn_flagstones",
            "category": "floor_flagstone",
            "material_type": "Weathered Medieval Limestone Flagstones (Main Nave / Combat Arena)",
            "construction_method": "Large individually cut rectangular medieval limestone slabs (~0.60m x 0.90m varied staggered courses), centuries of pilgrim foot traffic wear, gently rounded arrises, shallow lime joints",
            "scale_m": "4.8m x 4.8m seamless top-down paving patch",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_floor_a_nave_worn_flagstones_raw.png",
            "refs": [
                neg_crops["flat_salisbury_floor"],
                RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Real Salisbury Cathedral limestone flagstones): POSITIVE paving proportions & wear reference (transform into 100% pure 90-degree flat orthographic top-down!).\n"
                "- Image 2 (Our approved V9.1 limestone pixel-art master): EXACT target pixel-art grid scale, handcrafted cluster grammar, and unified regional limestone quarry family!\n"
                "- Image 3 (128px dark fantasy Knight sprite): Internal handcrafted pixel-art benchmark ONLY (NEVER draw any character or copy red/black colors; keep the floor calmer than the Knight).\n\n"
                "CRITICAL COMPOSITION RULE: Generate a 100% FLAT, 90-DEGREE ORTHOGRAPHIC TOP-DOWN SEAMLESS 2D GAME TEXTURE filling the entire square edge-to-edge! ZERO perspective, ZERO labyrinth stripes, ZERO people, ZERO directional cast shadows!\n\n"
                "TASK — Candidate A: Main Nave Centuries-Worn Medieval Limestone Flagstone Paving (4.8m x 4.8m seamless top-down albedo).\n"
                "Authentic centuries-old medieval limestone flagstone paving inside a European Gothic cathedral (Chartres, Salisbury, Canterbury). "
                "Large individually cut rectangular natural limestone slabs (roughly 5 to 6 horizontal staggered courses across the square, varied slab widths from 0.65m to 1.25m — NEVER small uniform square tiles!) arranged in a solemn staggered historic ashlar-flagstone layout. "
                "Muted neutral grey-brown and weathered ash-grey limestone tones (#6C6962 to #8A857C) with occasional cooler grey historical replacement slabs (#62666B), broad calm foot-worn slab centers, gently rounded historical edges, very sparse tiny shallow chips, and narrow restrained pale-grey/dusty lime joints (NOT thick black outlines!). "
                "Premium handcrafted Octopath Traveler II-grade HD-2D pixel-art color clusters, crisp readable pixel structure, evenly lit flat unlit diffuse albedo.\n"
                "STRICTLY FORBIDDEN: No modern ceramic tiles, no uniform square grid, no black grout grid, no bright specular gloss, no labyrinth pattern, no perspective distortion, no cobblestone, no excessive cracks, no photographic noise."
            ),
        },
        {
            "slot": 4,
            "id": "v9_1_floor_b_aisle_weathered_flags",
            "category": "floor_flagstone",
            "material_type": "Weathered Side-Aisle & Historic Ledger Limestone Flagstones",
            "construction_method": "Larger irregular aged limestone paving slabs with dusty shallow crevices and muted grey Purbeck replacement slabs",
            "scale_m": "5.2m x 5.2m seamless top-down paving patch",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_floor_b_aisle_weathered_flags_raw.png",
            "refs": [
                neg_crops["flat_salisbury_floor"],
                neg_crops["flat_purbeck_slab"],
                RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Salisbury Cathedral cloister limestone flagstone sample): Use its large rectangular staggered limestone slab proportions and restrained weathered ash-grey color family.\n"
                "- Image 2 (128px Knight sprite): Internal pixel-art cluster craftsmanship benchmark ONLY (never draw characters).\n\n"
                "CRITICAL COMPOSITION RULE: 100% FLAT 90-DEGREE ORTHOGRAPHIC TOP-DOWN SEAMLESS 2D ALBEDO TEXTURE filling the entire square edge-to-edge! ZERO perspective, ZERO walls/arches, ZERO cast shadows!\n\n"
                "TASK — Candidate B: Side-Aisle Weathered & Historic Ledger Limestone Flagstone Paving (5.2m x 5.2m seamless top-down albedo).\n"
                "Large staggered rectangular natural limestone slabs (5-6 varied rows, wide varied slab lengths 0.70m-1.30m) in slightly darker, cooler weathered ash-grey and dusty slate-limestone tones (#585753 to #76736C) from the exact same regional limestone quarry as the main nave. "
                "Include 1-2 darker grey-slate Purbeck-limestone historic ledger/replacement slabs inlaid flush within the courses, subtle dusty crevices along narrow restrained joints, broad calm aged stone faces, sparse weathered pitting. "
                "Handcrafted HD-2D pixel-art clusters, evenly lit flat unlit diffuse albedo.\n"
                "STRICTLY FORBIDDEN: No uniform square grid, no modern bathroom tiles, no heavy black outlines, no perspective, no heavy painted moss, no high-frequency speckling."
            ),
        },
        # --- 05-06: ASHLAR LIMESTONE WALL (2) ---
        {
            "slot": 5,
            "id": "v9_1_wall_a_dressed_ashlar",
            "category": "wall_ashlar",
            "material_type": "Monumental Dressed Ashlar Limestone Wall (Main Sanctuary & Apse)",
            "construction_method": "Large carefully dressed rectangular Lutetian/Caen ashlar limestone courses, subtly varied block lengths, shallow narrow pale lime-mortar joints, coplanar wall face",
            "scale_m": "4.0m x 4.0m seamless front-facing orthographic wall masonry",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_wall_a_dressed_ashlar_raw.png",
            "refs": [
                RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
                neg_crops["flat_notredame_shaft"],
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Notre-Dame de Paris dressed ashlar limestone sample): Use its pale neutral-warm limestone hue family and refined ashlar precision.\n"
                "- Image 2 (128px Knight sprite): Internal pixel-art cluster craftsmanship benchmark ONLY (never draw characters or red/black colors).\n\n"
                "CRITICAL COMPOSITION RULE: 100% FLAT FRONT-FACING ORTHOGRAPHIC SEAMLESS 2D WALL ALBEDO TEXTURE filling the entire square edge-to-edge! ZERO perspective, ZERO windows, ZERO arches, ZERO shadows!\n\n"
                "TASK — Candidate A: Monumental Gothic Cathedral Dressed Ashlar Limestone Masonry (4.0m x 4.0m seamless orthographic albedo).\n"
                "Authentic monumental medieval European Gothic cathedral dressed ashlar limestone (Notre-Dame & Chartres). "
                "Large carefully dressed rectangular limestone blocks arranged in 6 to 7 horizontal staggered structural courses across the square, subtly varied block lengths, shallow narrow pale-grey lime mortar joints (NOT deep black grooves!), broad calm coplanar stone faces, muted mineral variations in pale warm-grey and neutral weathered ash-grey (#7D7A74 to #9E9990 — ZERO blue wall paint! Cool dusk blue will come from 3D lighting). "
                "Handcrafted Octopath Traveler II-grade HD-2D pixel-art clusters, sparse localized tiny edge chips, subtle horizontal sedimentary bedding. "
                "Evenly lit flat unlit diffuse albedo.\n"
                "STRICTLY FORBIDDEN: No small modern bricks, no dark blue albedo, no deep black mortar grid, no convex protruding pillow blocks, no repeating diagonal highlight lines, no perspective, no photographic noise."
            ),
        },
        {
            "slot": 6,
            "id": "v9_1_wall_b_weathered_ashlar",
            "category": "wall_ashlar",
            "material_type": "Aged Weathered Lower-Course & Outer-Aisle Ashlar Limestone",
            "construction_method": "Same regional dressed ashlar limestone quarry with deeper centuries-old humidity patina, faint horizontal sedimentary bedding, and subtle ash-grey weathering",
            "scale_m": "4.0m x 4.0m seamless front-facing orthographic wall masonry",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_wall_b_weathered_ashlar_raw.png",
            "refs": [
                RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
                neg_crops["flat_chartres_ashlar"],
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Chartres Cathedral aged ashlar limestone sample): Use its centuries-aged neutral ash-grey and mineral taupe-grey weathered limestone tone.\n"
                "- Image 2 (128px Knight sprite): Internal pixel-art cluster craftsmanship benchmark ONLY.\n\n"
                "CRITICAL COMPOSITION RULE: 100% FLAT FRONT-FACING ORTHOGRAPHIC SEAMLESS 2D WALL ALBEDO TEXTURE filling the entire square edge-to-edge! ZERO perspective, ZERO arches, ZERO columns!\n\n"
                "TASK — Candidate B: Weathered Aged Cathedral Ashlar Limestone (4.0m x 4.0m seamless orthographic albedo).\n"
                "Same regional limestone quarry as Candidate A, weathered for centuries in damp lower walls and outer side aisles. "
                "6 to 7 horizontal staggered courses of large rectangular dressed limestone blocks in deeper neutral ash-grey and mineral weathered grey (#63615C to #827E77), subtle vertical mineral aging, shallow narrow aged lime joints, broad quiet stone faces, sparse weathered pitting. "
                "Handcrafted HD-2D pixel-art clusters, flat unlit orthographic diffuse albedo.\n"
                "STRICTLY FORBIDDEN: No blue wall paint, no deep black grid outlines, no small bricks, no heavy painted moss, no perspective, no chaotic pixel speckles."
            ),
        },
        # --- 07-08: CARVED STONE CAPITAL & PURBECK DARK LIMESTONE (2) ---
        {
            "slot": 7,
            "id": "v9_1_carved_a_monochrome_sculpture_stone",
            "category": "carved_stone",
            "material_type": "Fine-Grained Monochrome Carved Limestone (Capitals, Archivolts, Tracery, Ribs)",
            "construction_method": "Finest-grain bed of regional limestone reserved for 3D Gothic sculpture; pure carved stone letting 3D Mesh geometry & lighting carry sculptural form",
            "scale_m": "4.0m x 4.0m seamless fine carved limestone surface",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_carved_a_monochrome_sculpture_stone_raw.png",
            "refs": [
                RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
                neg_crops["flat_carved_swatch"],
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Flat fine-grained pale carved limestone swatch from Notre-Dame de Paris): Use ONLY its pure pale monochrome neutral limestone color and fine calcareous stone texture.\n"
                "- Image 2 (128px Knight sprite): Internal pixel-art cluster craftsmanship benchmark ONLY.\n\n"
                "CRITICAL COMPOSITION RULE: 100% FLAT UNIFORM EDGE-TO-EDGE 2D STONE SURFACE SWATCH! ZERO 3D leaves, ZERO carved relief objects, ZERO arches, ZERO borders, ZERO gold paint, ZERO brick joints!\n\n"
                "TASK — Candidate A: Pure Monochrome Fine-Grained Carved Limestone Albedo (4.0m x 4.0m seamless flat 2D surface for 3D sculpted capitals, Gothic arch ribs & mullions).\n"
                "Because the Gothic capitals, foliate crockets, archivolts, and vault ribs are already sculpted in real 3D Mesh geometry, this texture must be a refined, continuous fine-grained carved natural limestone material — NOT painted 2D ornament! "
                "Pale neutral-warm regional limestone (#928D84 to #B2ABA0), ~85% quiet continuous fine-grained stone planes, extremely subtle hand-chisel drag marks and natural calcareous mineral variation crafted in deliberate handcrafted HD-2D pixel clusters. "
                "Evenly lit flat unlit orthographic diffuse albedo.\n"
                "STRICTLY FORBIDDEN: ZERO gold/brass/brown paint, ZERO painted foliage or scrollwork, ZERO wood grain, ZERO brick/tile joints, ZERO dark grooves, ZERO glossy marble."
            ),
        },
        {
            "slot": 8,
            "id": "v9_1_carved_b_weathered_plinth_purbeck",
            "category": "carved_stone",
            "material_type": "Dark Fossiliferous Decorative Limestone (Salisbury Purbeck-Style Engaged Shafts & Borders)",
            "construction_method": "Dense fine-honed dark grey-blue fossiliferous limestone (Purbeck Marble tradition) with subtle shelly calcareous veining and matte centuries-aged finish",
            "scale_m": "4.0m x 4.0m seamless continuous dressed dark limestone",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_carved_b_weathered_plinth_purbeck_raw.png",
            "refs": [
                RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
                neg_crops["flat_purbeck_slab"],
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Salisbury Cathedral dark Purbeck fossiliferous limestone swatch): Use ONLY its deep muted dark slate-grey / olive-charcoal limestone color and subtle matte shelly mineral character.\n"
                "- Image 2 (128px Knight sprite): Internal pixel-art cluster craftsmanship benchmark ONLY.\n\n"
                "CRITICAL COMPOSITION RULE: 100% FLAT UNIFORM EDGE-TO-EDGE 2D SEAMLESS STONE SWATCH! ZERO cylindrical shading, ZERO vertical tubes/grooves, ZERO specular highlight streaks, ZERO brick/tile grid!\n\n"
                "TASK — Candidate B: Dark Decorative Purbeck-Style Medieval Limestone Albedo (4.0m x 4.0m seamless flat 2D albedo for slender diagonal engaged pier colonnettes & floor border strips).\n"
                "Continuous massive dressed dark fossiliferous medieval limestone inspired by Salisbury Cathedral Purbeck shafts. "
                "Restrained charcoal-slate grey and deep muted grey-taupe tones (#474A4E to #64676A), subtle organic calcareous fossil streaks and gentle sedimentary clusters, ~80% calm low-frequency dressed stone planes, matte historic finish. "
                "Handcrafted HD-2D pixel-art clusters, completely flat evenly lit unlit diffuse albedo.\n"
                "STRICTLY FORBIDDEN: ZERO vertical cylinder highlights or grooves, ZERO glossy modern marble, ZERO bright white veins, ZERO brick/tile seams, ZERO metallic reflection."
            ),
        },
        # --- 09-10: ALTAR & HISTORIC WORN CHOIR STEPS LIMESTONE (2) ---
        {
            "slot": 9,
            "id": "v9_1_altar_a_fine_honed_aged_limestone",
            "category": "altar_and_steps",
            "material_type": "Fine Honed Aged Sacred Limestone (Hero Altar Stonework)",
            "construction_method": "Finest-bed medieval limestone hand-honed for the high sanctuary altar, bearing centuries of warm liturgical patina (NOT new white marble)",
            "scale_m": "4.0m x 4.0m seamless fine honed sacred stone",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_altar_a_fine_honed_aged_limestone_raw.png",
            "refs": [
                RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
                neg_crops["flat_carved_swatch"],
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Fine-grained aged medieval limestone swatch): Use its authentic historic pale neutral limestone family, toned slightly older and more honed.\n"
                "- Image 2 (128px Knight sprite): Internal pixel-art cluster craftsmanship benchmark ONLY.\n\n"
                "CRITICAL COMPOSITION RULE: 100% FLAT UNIFORM EDGE-TO-EDGE 2D SEAMLESS STONE ALBEDO! ZERO 3D altar objects, ZERO painted 2D arches, ZERO bright new cream ceramic tiles!\n\n"
                "TASK — Candidate A: Fine Honed Aged Sacred Limestone Albedo for 3D Sculpted Hero Altar (4.0m x 4.0m seamless flat diffuse albedo).\n"
                "Noble centuries-old hand-honed natural medieval limestone belonging to the exact same quarry as the cathedral walls and piers. "
                "Muted aged ivory-grey and weathered stone-buff (#868076 to #A29B8F) with gentle centuries-old liturgical patina, whisper-fine pale sedimentary streaks, very sparse subtle wear, broad serene stone faces crafted in deliberate handcrafted HD-2D pixel clusters. "
                "Evenly lit flat unlit orthographic diffuse albedo.\n"
                "STRICTLY FORBIDDEN: No bright new white marble, no cream bathroom tile grid, no orange/gold patina wash, no painted fake relief arches, no dark grid lines."
            ),
        },
        {
            "slot": 10,
            "id": "v9_1_steps_b_worn_choir_limestone",
            "category": "altar_and_steps",
            "material_type": "Centuries-Worn Historic Choir Dais Step Limestone",
            "construction_method": "Heavy cut medieval limestone step blocks showing centuries of ceremonial foot wear, darkened dust near edges, softly burnished neutral stone centers",
            "scale_m": "4.0m x 4.0m seamless heavy dressed step stone",
            "aspect_ratio": "1:1",
            "openai_size": "1024x1024",
            "output_path": RAW_OUT_DIR / "v9_1_steps_b_worn_choir_limestone_raw.png",
            "refs": [
                RAW_OUT_DIR / "v9_1_col_shaft_b_weathered_shaft_raw.png",
                neg_crops["flat_salisbury_floor"],
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (Centuries-worn cathedral limestone swatch): Use its aged neutral-warm stone patina and soft foot-worn character.\n"
                "- Image 2 (128px Knight sprite): Internal pixel-art cluster craftsmanship benchmark ONLY.\n\n"
                "CRITICAL COMPOSITION RULE: 100% FLAT ORTHOGRAPHIC 2D SEAMLESS STONE ALBEDO! ZERO perspective stairs, ZERO bright clean cream porcelain tiles, ZERO small square tile grid!\n\n"
                "TASK — Candidate B: Centuries-Worn Historic Choir Dais Step Limestone Albedo (4.0m x 4.0m seamless flat diffuse albedo).\n"
                "Heavy dressed medieval limestone for the 5-step sanctuary dais bridging our worn nave flagstones and fine-honed altar within ONE coherent geological limestone family. "
                "Large solemn wide cut-stone slabs in weathered warm-ash grey and aged stone-taupe (#726E66 to #8E887D), gentle foot-burnished smooth centers, faint mineral dust aging, sparse tiny edge chips, very restrained shallow joints between wide horizontal blocks (2-3 wide courses across 4m, NOT small bathroom tiles!). "
                "Handcrafted HD-2D pixel-art clusters, completely flat evenly lit unlit diffuse albedo.\n"
                "STRICTLY FORBIDDEN: No bright new white/cream ceramic steps, no small square tile grid, no glossy marble, no heavy black outlines, no perspective."
            ),
        },
        # --- 11-12: FIXED-LAYOUT CONCEPT ART CORRECTIONS (2, 1536x1024 landscape!) ---
        {
            "slot": 11,
            "id": "v9_1_concept_a_sacred_limestone_monumentality",
            "category": "concept_correction",
            "material_type": "Fixed-Layout HD-2D Concept Correction A — Sacred Limestone Monumentality",
            "construction_method": "100% locked historical V7.1 CAM_B architectural layout upgraded with authentic European High Gothic limestone piers, worn flagstones, monochrome sculpted capitals, and real stained-glass light",
            "scale_m": "Full widescreen gameplay camera CAM_B_V7_1_FINAL composition",
            "aspect_ratio": "16:9",
            "openai_size": "1536x1024",
            "output_path": CONCEPT_OUT_DIR / "v9_1_concept_a_sacred_limestone_monumentality.png",
            "refs": [
                V71_LOCKED_SHOT,
                ARCH_DIR / "01_interiors" / "01_interiors_02_chartres_cathedral.jpg",
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (EXACT LOCKED CATHEDRAL GAMEPLAY LAYOUT): IMMUTABLE ARCHITECTURAL STRUCTURE ANCHOR! Preserve the EXACT camera perspective, exact massive central Sun-Eye stained-glass window size/position, exact left & right narrative stained-glass lancets, exact open vaulted double side-aisle traceried lancets on left and right, exact clustered pillar positions, exact 5-step altar dais, exact Hero Altar & bronze Armillary Sphere position, and exact open combat arena with flush Sun-Eye floor medallion.\n"
                "- Image 2 (Chartres Cathedral real interior): Authentic High Gothic pale-to-warm dressed limestone materiality, compound clustered piers, pure monochrome carved stone capitals, and monumental depth.\n"
                "- Image 3 (128px dark fantasy Knight sprite): Internal handcrafted pixel-art visual benchmark.\n\n"
                "CONCEPT A — SACRED LIMESTONE MONUMENTALITY:\n"
                "Transform the supplied fixed-layout cathedral gameplay screenshot (Image 1) into a masterfully art-directed premium HD-2D dark fantasy environment, inspired by historic European Gothic cathedrals (Chartres, Notre-Dame, Salisbury) and the handcrafted pixel-art craftsmanship of Octopath Traveler II.\n"
                "Preserve the exact architectural layout, camera perspective, window locations, window dimensions, altar position, armillary sphere position, pillar positions, open side-aisle lancet openings and combat arena boundaries.\n"
                "Upgrade the pillars into continuous dressed medieval limestone compound Gothic piers with monochrome sculpted stone foliate capitals, slender engaged shafts, and authentic horizontal drum joints (ZERO brick tiles, ZERO gold paint on stone capitals!).\n"
                "Upgrade the floor into authentic centuries-old weathered limestone flagstone paving with large varied stone slabs, restrained joints, subtle worn central sheen, aged honed limestone dais steps, and a calm weathered carved stone Sun-Eye medallion.\n"
                "Upgrade the walls into monumental pale-to-warm neutral grey dressed ashlar limestone bathed in solemn cool cathedral twilight, rich patterned stained-glass light projected accurately across the floor from the three apse lancets, restrained diagonal golden clerestory sun shafts, and warm localized altar candlelight.\n"
                "Maintain a clean unobstructed combat arena. Deliberate handcrafted HD-2D pixel clusters, crisp architectural silhouettes, sophisticated restrained color script.\n"
                "STRICTLY FORBIDDEN: No ceramic-covered columns, no modern tiles, no hotel lobby aesthetics, no golden furniture-like capitals, no redesigned or shrunk windows, no closed-off side aisles, no camera changes, no excessive fog, no wooden pews blocking the combat arena."
            ),
        },
        {
            "slot": 12,
            "id": "v9_1_concept_b_decayed_liturgical_beauty",
            "category": "concept_correction",
            "material_type": "Fixed-Layout HD-2D Concept Correction B — Decayed Liturgical Beauty",
            "construction_method": "100% locked historical V7.1 CAM_B architectural layout with centuries-abandoned weathering, moisture-driven restrained moss along plinths/wall bases, cool dusk vs warm candle chiaroscuro",
            "scale_m": "Full widescreen gameplay camera CAM_B_V7_1_FINAL composition",
            "aspect_ratio": "16:9",
            "openai_size": "1536x1024",
            "output_path": CONCEPT_OUT_DIR / "v9_1_concept_b_decayed_liturgical_beauty.png",
            "refs": [
                V71_LOCKED_SHOT,
                ARCH_DIR / "01_interiors" / "01_interiors_06_salisbury_cathedral.jpg",
                KNIGHT_REF,
            ],
            "prompt": (
                "REFERENCE INSTRUCTIONS:\n"
                "- Image 1 (EXACT LOCKED CATHEDRAL GAMEPLAY LAYOUT): IMMUTABLE ARCHITECTURAL STRUCTURE ANCHOR! Preserve 100% of the exact camera perspective, towering central Sun-Eye stained-glass window, flanking narrative lancets, open side-aisle traceried lancets on both sides, compound pillar positions, 5-step dais, Hero Altar, bronze Armillary Sphere, and open combat arena.\n"
                "- Image 2 (Salisbury Cathedral real interior): Authentic pale dressed limestone paired with dark Purbeck-limestone slender engaged shafts, soaring Gothic verticality, and centuries-old atmospheric gravitas.\n"
                "- Image 3 (128px dark fantasy Knight sprite): Internal handcrafted pixel-art benchmark.\n\n"
                "CONCEPT B — DECAYED LITURGICAL BEAUTY:\n"
                "Transform the supplied fixed-layout cathedral gameplay screenshot (Image 1) into a masterfully art-directed premium HD-2D dark fantasy Boss sanctuary abandoned for centuries, combining real historical medieval cathedral stone decay with Octopath Traveler II-grade pixel craftsmanship.\n"
                "Preserve 100% of the exact architectural layout, window dimensions, open side aisles, altar/armillary coordinates, pillar locations, and camera framing.\n"
                "Render the compound piers in centuries-weathered continuous dressed limestone paired with slender dark Purbeck-limestone engaged shafts, pure monochrome carved stone capitals (NO gold paint), and localized moisture darkening plus subtle velvety olive-green moss strictly hugging damp plinth bases and lower apse corners (leaving the central combat arena and altar 100% clean!).\n"
                "Render the floor in authentic centuries-worn medieval limestone flagstones with subtle mineral deposits, rounded worn edges, aged weathered dais steps, and crisp colorful stained-glass pattern light cast onto the worn flagstones.\n"
                "Create deeply poetic sacred decay: cool twilight ambient blue-slate in the vaulted upper heights and outer side aisles contrasted with restrained warm candlepools near the aged altar and a crisp golden shaft piercing through the upper right clerestory.\n"
                "Maintain a crystal-clear unobstructed Boss combat arena with intentional pixel clusters and zero murky fog washout.\n"
                "STRICTLY FORBIDDEN: No ceramic-tiled columns, no modern floor tiles, no gilded capitals, no shrunk windows, no deleted side aisles, no camera shifts, no cheesy horror skulls or blood splatter, no heavy fog hiding architecture, no pews."
            ),
        },
    ]


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def call_sunburst_edits_with_refs(
    api_key: str,
    model: str,
    prompt: str,
    ref_paths: list[pathlib.Path],
    size: str,
    out_png: pathlib.Path,
    timeout_sec: int = 300,
) -> tuple[list[int], int, float, str]:
    """Calls APIyi OpenAI Images /v1/images/edits multipart passing verified local reference images!"""
    t0 = time.time()
    files = []
    opened = []
    try:
        for rp in ref_paths:
            # Convert/resize safely to <= 1024px PNG in memory so multipart upload is fast & reliable
            with Image.open(rp) as im:
                im = im.convert("RGB")
                if max(im.size) > 1024:
                    im.thumbnail((1024, 1024), Image.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, format="PNG")
                buf.seek(0)
                opened.append(buf)
                files.append(("image[]", (rp.stem + ".png", buf, "image/png")))

        data = {
            "model": model,
            "prompt": prompt,
            "size": size,
            "quality": "high",
            "output_format": "png",
            "background": "opaque",
        }
        headers = {"Authorization": f"Bearer {api_key}"}
        r = requests.post(OPENAI_EDITS_ENDPOINT, headers=headers, data=data, files=files, timeout=(25, timeout_sec))
        elapsed = time.time() - t0
        if r.status_code != 200:
            snippet = r.text[:600].replace(api_key, "[REDACTED]")
            raise RuntimeError(f"APIyi /v1/images/edits HTTP {r.status_code}: {snippet}")

        payload = r.json()
        parts = adapter_mod.extract_openai_image_parts(payload, timeout_sec=120)
        if not parts:
            raise RuntimeError("No image returned in /v1/images/edits response.")
        raw_bytes, mime, _ = parts[-1]
        orig_fmt, dims = adapter_mod.decode_and_save_verified_png(raw_bytes, out_png)
        return dims, r.status_code, elapsed, orig_fmt
    finally:
        for b in opened:
            b.close()


def main():
    parser = argparse.ArgumentParser(description="Cathedral V9.1 Strictly Capped 13-Call APIyi Pipeline")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--model", type=str, default="gpt-image-2.6-sunburst")
    parser.add_argument("--mode", type=str, default="edits", choices=["edits", "generations", "gemini"])
    parser.add_argument("--slots", type=str, default="")
    parser.add_argument("--delay", type=float, default=1.5)
    args = parser.parse_args()

    RAW_OUT_DIR.mkdir(parents=True, exist_ok=True)
    CONCEPT_OUT_DIR.mkdir(parents=True, exist_ok=True)
    neg_crops = prepare_v9_negative_crops()
    tasks = build_task_specs(neg_crops)

    if args.dry_run:
        print(f"[DRY-RUN PASS] {len(tasks)} active tasks | HARD CAP={HARD_BUDGET_CAP} | model={args.model} ({args.mode})")
        return 0

    api_key = (os.environ.get("APIYI_API_KEY") or "").strip()
    if not api_key:
        print("[ERROR] APIYI_API_KEY missing in runtime environment.", file=sys.stderr)
        return 2

    if MANIFEST_PATH.is_file():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    else:
        manifest = {
            "schema_version": "cathedral_v9_1_apiyi_generation_manifest_v1",
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "hard_budget_cap_requests": HARD_BUDGET_CAP,
            "total_requests_made": 0,
            "total_estimated_cost_usd": 0.0,
            "assets": {},
        }

    manifest["active_model"] = args.model
    manifest["active_mode"] = args.mode
    manifest["model_selection_rationale"] = (
        "Attempt #1 tested gemini-3-pro-image which returned APIyi HTTP 429 upstream_rate_limit "
        "('当前分组上游负载已饱和'). Per V9.1 Section 13 authorization, switched to project-verified "
        "APIyi gpt-image-2.6-sunburst with reference-guided /v1/images/edits multipart (passing real "
        "Gothic cathedral photos + V9 negative crops + 128px Knight + V7.1 fixed layout), staying "
        "strictly within the 13-request total cap including the 1 logged 429 attempt."
    )
    manifest.setdefault("call_history", [])

    selected_slots = None
    if args.slots.strip():
        selected_slots = {int(x.strip()) for x in args.slots.split(",") if x.strip()}

    adapter_gen = adapter_mod.ApiyiImageAdapter(
        model=args.model,
        protocol="openai_images" if args.mode == "generations" else "gemini",
        approved_registry_path=REG_PATH,
        max_retries_429_503=0,
    )

    for t in tasks:
        if selected_slots is not None and t["slot"] not in selected_slots:
            continue
        out_p: pathlib.Path = t["output_path"]
        if out_p.is_file() and t["id"] in manifest["assets"] and manifest["assets"][t["id"]].get("status") == "OK":
            print(f"  [SKIP DONE] Slot {t['slot']:02d}: {t['id']}", flush=True)
            continue

        if manifest["total_requests_made"] >= HARD_BUDGET_CAP:
            print(f"[BUDGET STOP] Reached hard budget cap ({HARD_BUDGET_CAP} requests). Stopping cleanly.", flush=True)
            break

        call_no = manifest["total_requests_made"] + 1
        print(f"\n[CALL {call_no:02d}/{HARD_BUDGET_CAP}] Slot {t['slot']:02d}: {t['id']} ({args.model} / {args.mode} / {t['openai_size']})...", flush=True)
        manifest["total_requests_made"] = call_no
        t_start = time.time()
        try:
            if args.mode == "edits":
                dims, http_code, elapsed, orig_fmt = call_sunburst_edits_with_refs(
                    api_key=api_key,
                    model=args.model,
                    prompt=t["prompt"],
                    ref_paths=t["refs"],
                    size=t["openai_size"],
                    out_png=out_p,
                )
                est_cost = 0.08 if t["openai_size"] == "1024x1024" else 0.12
                endpoint_used = OPENAI_EDITS_ENDPOINT
            else:
                req = adapter_mod.ImageGenRequest(
                    task_id=t["id"],
                    prompt=t["prompt"],
                    output_path=out_p,
                    reference_images=tuple(t["refs"]) if args.mode == "gemini" else (),
                    aspect_ratio=t["aspect_ratio"],
                    image_size="2K",
                    openai_size=t["openai_size"],
                    openai_quality="high",
                    openai_background="opaque",
                    read_timeout_sec=300,
                    overwrite_unapproved=True,
                )
                res = adapter_gen.generate(req)
                dims, http_code, elapsed = res.actual_resolution, res.http_status, res.elapsed_sec
                orig_fmt = "PNG"
                est_cost = float(res.estimated_cost_usd)
                endpoint_used = adapter_gen.endpoint

            sha = sha256_file(out_p)
            manifest["total_estimated_cost_usd"] = round(manifest["total_estimated_cost_usd"] + est_cost, 4)
            rec = {
                "slot": t["slot"],
                "call_number": call_no,
                "category": t["category"],
                "status": "OK",
                "model": args.model,
                "mode": args.mode,
                "endpoint": endpoint_used,
                "material_type": t["material_type"],
                "construction_method": t["construction_method"],
                "scale_m": t["scale_m"],
                "aspect_ratio": t["aspect_ratio"],
                "requested_size": t["openai_size"],
                "actual_resolution": dims,
                "orig_format": orig_fmt,
                "http_status": http_code,
                "elapsed_sec": round(elapsed, 2),
                "estimated_cost_usd": est_cost,
                "generated_utc": datetime.now(timezone.utc).isoformat(),
                "raw_output_path": os.path.relpath(str(out_p), str(ROOT)).replace("\\", "/"),
                "sha256": sha,
                "reference_images": [os.path.relpath(str(rp), str(ROOT)).replace("\\", "/") for rp in t["refs"]],
                "prompt": t["prompt"],
                "rejection_reason": None,
            }
            manifest["assets"][t["id"]] = rec
            manifest["call_history"].append({"call_no": call_no, "id": t["id"], "model": args.model, "mode": args.mode, "status": "OK", "http": http_code, "elapsed_sec": round(elapsed, 2)})
            print(f"  [OK] {t['id']} -> {dims} | {elapsed:.1f}s | sha256={sha[:12]}", flush=True)
        except Exception as exc:
            err_msg = str(exc).replace(api_key, "[REDACTED]")
            manifest["call_history"].append({"call_no": call_no, "id": t["id"], "model": args.model, "mode": args.mode, "status": "ERROR", "error": err_msg[:240]})
            manifest["assets"][t["id"]] = {
                "slot": t["slot"],
                "call_number": call_no,
                "category": t["category"],
                "status": "ERROR",
                "model": args.model,
                "mode": args.mode,
                "error": err_msg[:500],
                "elapsed_sec": round(time.time() - t_start, 2),
                "generated_utc": datetime.now(timezone.utc).isoformat(),
                "reference_images": [os.path.relpath(str(rp), str(ROOT)).replace("\\", "/") for rp in t["refs"]],
                "prompt": t["prompt"],
            }
            print(f"  [ERROR] {t['id']}: {err_msg[:300]}", flush=True)

        manifest["updated_utc"] = datetime.now(timezone.utc).isoformat()
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        if args.delay > 0:
            time.sleep(args.delay)

    ok_n = sum(1 for v in manifest["assets"].values() if v.get("status") == "OK")
    print(f"\n[BATCH COMPLETE] OK={ok_n}/{len(tasks)} | Total APIyi Requests Used={manifest['total_requests_made']}/{HARD_BUDGET_CAP} | Est Cost=${manifest['total_estimated_cost_usd']:.2f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
