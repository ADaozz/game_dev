"""Cathedral HD-2D V8 Gate E1 & E1.1 — Corrected Native Pixel-Grid Recovery, Provenance Manifest & Review Boards.

Strict adherence to Gate E1.1 Sections 5, 7, 8 & 11:
  - Uses `pixel_grid_recovery.py` so detected continuous subpixel pitch (px, py) and
    grid origin (ox, oy) ACTUALLY participate in native pixel-grid reconstruction!
  - NEVER silently substitutes an arbitrary fixed-resolution grid (like 256x256) and
    claims it is a recovered native pixel grid!
  - Explicitly flags sources without a stable authored grid as
    `UNSUITABLE_NO_STABLE_AUTHORED_GRID` (proven across legacy V8 E1 candidates).
  - Explicitly distinguishes all 5 required asset categories:
      1. untouched_generated
      2. recovered_native_grid
      3. mechanically_resampled_density (16/24/32/48/64/96 px/m -> 64/96/128/192/256/384 px per 4m tile)
      4. independent_artistic_candidate (Cand A bold clusters vs Cand B refined craft)
      5. artistically_refined_native (none unless explicitly refined & diff-audited)
  - Preserves untouched raw Codex `image_gen` PNGs byte-for-byte with SHA-256 + JSONL provenance.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys
from datetime import datetime, timezone
import numpy as np
from PIL import Image, ImageDraw, ImageFont

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import pixel_grid_recovery as pgr  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW_E1_DIR = ROOT / "assets/environment/cathedral_v8/art_masters"
RAW_E1_1_DIR = ROOT / "assets/environment/cathedral_v8/art_masters/e1_1"
NATIVE_E1_1_DIR = ROOT / "assets/environment/cathedral_v8/native_pixel_sources/e1_1"
LOG_E1_DIR = ROOT / "assets/environment/cathedral_v8/generation_logs"
LOG_E1_1_DIR = ROOT / "assets/environment/cathedral_v8/generation_logs/e1_1"
REF_DIR = ROOT / "assets/environment/cathedral_v8/references"
REV_MAT = ROOT / "reviews/cathedral_v8/material_review"
REV_REP = ROOT / "reviews/cathedral_v8/reports"

KNIGHT_4X_IDLE = ROOT / "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png"
KNIGHT_4X_COMBAT = ROOT / "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png"

NATIVE_E1_1_DIR.mkdir(parents=True, exist_ok=True)
REV_MAT.mkdir(parents=True, exist_ok=True)
REV_REP.mkdir(parents=True, exist_ok=True)

# 4.0m architectural tile densities: 16, 24, 32, 48, 64, 96 px/m
DENSITY_SPECS = [
    (16, 64),
    (24, 96),
    (32, 128),
    (48, 192),
    (64, 256),
    (96, 384),
]

BG = (14, 16, 22)
PANEL = (22, 26, 36)
BORDER = (74, 82, 104)
GOLD = (234, 208, 144)
TEXT = (234, 238, 246)
SUB = (168, 178, 198)
MINT = (138, 224, 168)
RED = (236, 104, 104)
CYAN = (126, 206, 238)

E1_1_ASSETS = [
    # (asset_id, board_group, role_label, raw_filename, prompt_rel, ot2_ref_rel, v8_e1_ref_rel, log_prefix, short_title)
    (
        "e1_1_wall_cand_a_bold_clusters",
        "wall",
        "Candidate A — Bold Explicit Pixel Clusters",
        "e1_1_wall_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_wall_cand_a_bold_clusters.md",
        "assets/environment/cathedral_v8/references/ot2_ref_05_undercroft_masonry_flagstones.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_wall_cand_b_quiet_dressed_raw.png",
        "e1_1_wall_cand_a_bold_clusters",
        "WALL CAND A: Bold Explicit Dark-Fantasy Pixel Clusters",
    ),
    (
        "e1_1_wall_cand_b_refined_craft",
        "wall",
        "Candidate B — High-Fidelity Fine Pixel Craft",
        "e1_1_wall_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_wall_cand_b_refined_craft.md",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_wall_cand_c_monumental_2x_strata_raw.png",
        "e1_1_wall_cand_b_refined_craft",
        "WALL CAND B: High-Fidelity Refined Gothic Pixel Craft",
    ),
    (
        "e1_1_floor_cand_a_bold_clusters",
        "floor",
        "Candidate A — Bold Explicit Pixel Clusters",
        "e1_1_floor_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_floor_cand_a_bold_clusters.md",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png",
        "e1_1_floor_cand_a_bold_clusters",
        "FLOOR CAND A: Broad Flattened Combat Flagstones (Quiet Centers)",
    ),
    (
        "e1_1_floor_cand_b_refined_craft",
        "floor",
        "Candidate B — High-Fidelity Fine Pixel Craft",
        "e1_1_floor_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_floor_cand_b_refined_craft.md",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png",
        "e1_1_floor_cand_b_refined_craft",
        "FLOOR CAND B: Refined Sanctuary Paving Flagstones (Discrete Wear)",
    ),
    (
        "e1_1_floor_trim_cand_a_bold_clusters",
        "floor_trim",
        "Candidate A — Bold Explicit Pixel Clusters (Independent Trim Sheet)",
        "e1_1_floor_trim_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_floor_trim_cand_a_bold_clusters.md",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png",
        "e1_1_floor_trim_cand_a_bold_clusters",
        "FLOOR TRIM SHEET CAND A: Bold Ceremonial Carved Stone Borders",
    ),
    (
        "e1_1_floor_trim_cand_b_refined_craft",
        "floor_trim",
        "Candidate B — High-Fidelity Fine Pixel Craft (Independent Trim Sheet)",
        "e1_1_floor_trim_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_floor_trim_cand_b_refined_craft.md",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png",
        "e1_1_floor_trim_cand_b_refined_craft",
        "FLOOR TRIM SHEET CAND B: Refined Gothic Inlay & Step Trim Bands",
    ),
    (
        "e1_1_column_cand_a_bold_clusters",
        "column",
        "Candidate A — Bold Explicit Pixel Clusters (0 Painted Flutes)",
        "e1_1_column_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_column_cand_a_bold_clusters.md",
        "assets/environment/cathedral_v8/references/ot2_ref_06_columns_bronze_cobble_foliage.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_column_cand_b_bold_sedimentary_pier_raw.png",
        "e1_1_column_cand_a_bold_clusters",
        "COLUMN CAND A: Bold Monolithic Limestone (Real 3D Fluting Geometry)",
    ),
    (
        "e1_1_column_cand_b_refined_craft",
        "column",
        "Candidate B — High-Fidelity Fine Pixel Craft (0 Painted Flutes)",
        "e1_1_column_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_column_cand_b_refined_craft.md",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_column_cand_a_chiseled_monolith_raw.png",
        "e1_1_column_cand_b_refined_craft",
        "COLUMN CAND B: Refined Chiseled Monolithic Pier Limestone",
    ),
    (
        "e1_1_altar_honed_cand_a_bold_clusters",
        "altar",
        "Candidate A — Altar Honed Tabletop (Bold Pixel Clusters)",
        "e1_1_altar_honed_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_altar_honed_cand_a_bold_clusters.md",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png",
        "e1_1_altar_honed_cand_a_bold_clusters",
        "ALTAR HONED TABLETOP A: Bold Sacred Honed Limestone Mensa",
    ),
    (
        "e1_1_altar_honed_cand_b_refined_craft",
        "altar",
        "Candidate B — Altar Honed Tabletop (Fine Pixel Craft)",
        "e1_1_altar_honed_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_altar_honed_cand_b_refined_craft.md",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png",
        "e1_1_altar_honed_cand_b_refined_craft",
        "ALTAR HONED TABLETOP B: Refined Honed Mensa + Calcite Clusters",
    ),
    (
        "e1_1_altar_carved_cand_a_bold_clusters",
        "altar",
        "Candidate A — Altar Carved Structural Limestone (Bold Clusters)",
        "e1_1_altar_carved_cand_a_bold_clusters_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_altar_carved_cand_a_bold_clusters.md",
        "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png",
        "e1_1_altar_carved_cand_a_bold_clusters",
        "ALTAR CARVED BASE A: Bold Carved Structural Sanctuary Limestone",
    ),
    (
        "e1_1_altar_carved_cand_b_refined_craft",
        "altar",
        "Candidate B — Altar Carved Structural Limestone (Fine Craft)",
        "e1_1_altar_carved_cand_b_refined_craft_raw.png",
        "assets/environment/cathedral_v8/prompts/e1_1/e1_1_altar_carved_cand_b_refined_craft.md",
        "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg",
        "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png",
        "e1_1_altar_carved_cand_b_refined_craft",
        "ALTAR CARVED BASE B: Refined Carved Structural Gothic Limestone",
    ),
]


def fnt(sz: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for c in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if pathlib.Path(c).exists():
            return ImageFont.truetype(c, sz)
    return ImageFont.load_default()


def parse_codex_provenance(log_dir: pathlib.Path, log_prefix: str) -> dict:
    jsonl_p = log_dir / f"{log_prefix}.jsonl"
    orig_path = None
    thread_id = None
    if jsonl_p.exists():
        txt = jsonl_p.read_text("utf-8", "ignore")
        m_th = re.search(r'"thread_id":"([^"]+)"', txt)
        if m_th:
            thread_id = m_th.group(1)
        m_img = re.search(r'(/home/[^"\'\s\\]+/\.codex/generated_images/[^"\'\s\\]+\.png)', txt)
        if m_img:
            orig_path = m_img.group(1)
    return {
        "thread_id": thread_id,
        "original_codex_path": orig_path,
        "jsonl_log": str(jsonl_p.relative_to(ROOT)).replace("\\", "/") if jsonl_p.exists() else None,
    }


def make_tile_grid(im: Image.Image, out_size: int, reps_x: int = 4, reps_y: int = 4) -> Image.Image:
    cw = max(16, out_size // reps_x)
    ch = max(16, out_size // reps_y)
    tile = im.resize((cw, ch), Image.Resampling.NEAREST)
    canvas = Image.new("RGB", (cw * reps_x, ch * reps_y))
    for r in range(reps_y):
        for c in range(reps_x):
            canvas.paste(tile, (c * cw, r * ch))
    return canvas.resize((out_size, out_size), Image.Resampling.NEAREST)


def make_knight_craft_panel(size: int, use_combat: bool = False) -> Image.Image:
    """Create a 1:1 crop of the immutable 4x Knight sprite on dark neutral studio ground."""
    kp = KNIGHT_4X_COMBAT if use_combat else KNIGHT_4X_IDLE
    im = Image.open(kp).convert("RGBA")
    # Crop rich armor/cape detail region directly at exact native 4x pixel scale (no scaling distortion!)
    cx, cy = (420, 290) if use_combat else (315, 295)
    half = size // 2
    box = (max(0, cx - half), max(0, cy - half), min(im.width, cx - half + size), min(im.height, cy - half + size))
    crop = im.crop(box)
    bg = Image.new("RGB", (size, size), (28, 31, 40))
    bg.paste(crop.convert("RGB"), (0, 0), crop.split()[3])
    return bg


def audit_legacy_e1_raws() -> list[dict]:
    """Honestly audit prior V8 E1 raw images with the corrected pitch+origin recovery detector."""
    rows = []
    for raw_p in sorted(RAW_E1_DIR.glob("*.png")):
        im = Image.open(raw_p).convert("RGB")
        rep, _ = pgr.analyze_and_recover_native_grid(im)
        rows.append({
            "raw_path": str(raw_p.relative_to(ROOT)).replace("\\", "/"),
            "sha256": hashlib.sha256(raw_p.read_bytes()).hexdigest(),
            "dimensions": [im.width, im.height],
            "grid_recovery": rep.to_dict(),
        })
    return rows


def compute_cross_material_correlations(assets: list[dict]) -> dict:
    vecs = {}
    cat_by_id = {}
    for rec in assets:
        p = rec["mechanically_resampled_densities"].get("32_px_m")
        if not p:
            continue
        im = Image.open(ROOT / p).convert("L")
        vecs[rec["asset_id"]] = np.asarray(im, dtype=np.float32).ravel()
        cat_by_id[rec["asset_id"]] = rec["board_group"]
    ids = list(vecs.keys())
    matrix = {}
    cross_max = 0.0
    cross_pair = None
    same_max = 0.0
    same_pair = None
    for i, a in enumerate(ids):
        matrix[a] = {}
        for j, b in enumerate(ids):
            r = float(np.corrcoef(vecs[a], vecs[b])[0, 1])
            matrix[a][b] = round(r, 4)
            if i < j:
                if cat_by_id[a] != cat_by_id[b] and abs(r) > cross_max:
                    cross_max = abs(r)
                    cross_pair = f"{a} vs {b} (r={r:.4f})"
                if cat_by_id[a] == cat_by_id[b] and abs(r) > same_max:
                    same_max = abs(r)
                    same_pair = f"{a} vs {b} (r={r:.4f})"
    return {
        "max_abs_cross_category_r": round(cross_max, 4),
        "max_cross_pair": cross_pair,
        "max_abs_within_category_r": round(same_max, 4),
        "max_within_pair": same_pair,
        "matrix": matrix,
    }


def build_e1_1_category_board(
    group: str,
    rows: list[dict],
    ot2_crop_path: pathlib.Path,
    ot2_box: tuple[int, int, int, int],
    ot2_label: str,
) -> pathlib.Path:
    n = len(rows)
    col_w = 276
    gap = 12
    W = 24 + 7 * col_w + 6 * gap + 24
    row_h = 338
    H = 110 + n * (row_h + 18) + 24
    canvas = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(canvas)
    d.text(
        (24, 14),
        f"CATHEDRAL V8 GATE E1.1 — {group.upper()} PIXEL-ART CANDIDATES (CHARACTER-ALIGNED · PURE ALBEDO)",
        fill=GOLD,
        font=fnt(22),
    )
    d.text(
        (24, 46),
        "Explicit 5-Category Provenance: [1] Untouched Generated -> [2] Recovered Native Grid (detected pitch+origin) -> [3] Mechanically Resampled Densities (16..96 px/m) -> [4] 4x Nearest Detail -> [5] Tile -> [6] Knight 4x Ref -> [7] OT2 4x Ref",
        fill=SUB,
        font=fnt(13),
    )
    d.text(
        (24, 68),
        "Source: Local WSL Codex CLI (gpt-5.6-sol + built-in image_gen) with immutable Knight 4x sprites attached | Artistically Refined Native: NONE (unmodified recovered native grid)",
        fill=CYAN,
        font=fnt(13),
    )

    ot2_im = Image.open(ot2_crop_path).convert("RGB").crop(ot2_box).resize((col_w, col_w), Image.Resampling.NEAREST)
    knight_idle = make_knight_craft_panel(col_w, use_combat=False)
    knight_combat = make_knight_craft_panel(col_w, use_combat=True)

    for ri, rec in enumerate(rows):
        y = 104 + ri * (row_h + 18)
        d.rectangle([16, y - 4, W - 16, y + row_h + 4], fill=PANEL, outline=BORDER, width=1)
        gr = rec["grid_recovery"]
        ok = gr["suitable"]
        status_col = MINT if ok else RED
        hdr1 = (
            f"{rec['short_title']}  |  [{rec['asset_taxonomy']['4_independent_artistic_candidate']}]"
            f"  |  SHA256: {rec['sha256'][:12]}  |  Thread: {(rec['codex_thread_id'] or 'N/A')[:14]}"
        )
        hdr2 = (
            f"Grid Recovery: {gr['status']}  |  Detected Pitch: ({gr['axis_x']['pitch']:.2f}, {gr['axis_y']['pitch']:.2f})px"
            f"  Origin: ({gr['axis_x']['origin']:.2f}, {gr['axis_y']['origin']:.2f})  |  Recovered: {gr['recovered_width']}x{gr['recovered_height']}"
            f"  |  Conf: {gr['confidence']:.3f}  Std: {gr['intra_cell_rgb_std']:.2f}  Flat: {gr['flat_interior_fraction']:.3f}"
        )
        d.text((26, y + 4), hdr1, fill=GOLD, font=fnt(14))
        d.text((26, y + 23), hdr2, fill=status_col, font=fnt(13))
        py = y + 44

        raw_im = Image.open(ROOT / rec["untouched_generated_path"]).convert("RGB")
        p1 = raw_im.resize((col_w, col_w), Image.Resampling.LANCZOS)

        if ok and rec["recovered_native_grid_path"]:
            nat_im = Image.open(ROOT / rec["recovered_native_grid_path"]).convert("RGB")
            p2 = nat_im.resize((col_w, col_w), Image.Resampling.NEAREST)
            p2_lbl = f"2. Recovered Grid ({nat_im.width}x{nat_im.height})"
            src_for_zoom = nat_im
        else:
            p2 = Image.new("RGB", (col_w, col_w), (42, 16, 18))
            d2 = ImageDraw.Draw(p2)
            d2.text((16, 110), "UNSUITABLE FOR", fill=RED, font=fnt(20))
            d2.text((16, 138), "NATIVE GRID RECOVERY", fill=RED, font=fnt(18))
            d2.text((16, 174), gr["reason"][:32], fill=TEXT, font=fnt(12))
            p2_lbl = "2. UNSUITABLE (NOT RECOVERED)"
            src_for_zoom = Image.open(ROOT / rec["mechanically_resampled_densities"]["32_px_m"]).convert("RGB")

        # Col 3: Mechanically Resampled Density Comparison Strip (ALL 6 densities: 16/24/32/48/64/96 px/m at 1:1!)
        p3 = Image.new("RGB", (col_w, col_w), (12, 14, 18))
        d3 = ImageDraw.Draw(p3)
        d_cells = [
            (16, 64,  (4, 18),   (64, 64)),
            (24, 96,  (74, 18),  (96, 64)),
            (32, 128, (176, 18), (96, 64)),
            (48, 192, (4, 102),  (128, 74)),
            (64, 256, (138, 102),(134, 74)),
            (96, 384, (4, 196),  (268, 72)),
        ]
        for dens, px, (ox, oy), (cw, ch) in d_cells:
            dp = ROOT / rec["mechanically_resampled_densities"][f"{dens}_px_m"]
            dim = Image.open(dp).convert("RGB").crop((0, 0, min(cw, px), min(ch, px)))
            p3.paste(dim, (ox, oy))
            lbl_col = MINT if dens in (24, 32, 48) else SUB
            d3.text((ox, oy - 14), f"{dens}px/m({px})", fill=lbl_col, font=fnt(11))

        # Col 4: True 4x Nearest-Neighbor Crop from Recovered Native Grid (69x69 * 4 = 276px)
        cw4 = min(69, src_for_zoom.width, src_for_zoom.height)
        x0 = max(0, (src_for_zoom.width - cw4) // 3)
        y0 = max(0, (src_for_zoom.height - cw4) // 3)
        p4 = src_for_zoom.crop((x0, y0, x0 + cw4, y0 + cw4)).resize((col_w, col_w), Image.Resampling.NEAREST)

        # Col 5: Tiling Check (4x1 horizontal strip repeat for Trim Sheet, 4x4 full tile for others)
        if group == "floor_trim":
            p5 = make_tile_grid(src_for_zoom, col_w, reps_x=3, reps_y=1)
            p5_lbl = "5. 3x1 Horizontal Trim Tile"
        else:
            p5 = make_tile_grid(src_for_zoom, col_w, reps_x=4, reps_y=4)
            p5_lbl = "5. 4x4 Seamless Tile Check"

        # Col 6: Immutable Knight 4x Reference directly alongside stone 4x clusters
        p6 = knight_idle if (ri % 2 == 0) else knight_combat

        panels = [
            (p1, "1. Untouched Generated (Raw)"),
            (p2, p2_lbl),
            (p3, "3. Mech. Resampled (16..96)"),
            (p4, "4. 4x Nearest Pixel Clusters"),
            (p5, p5_lbl),
            (p6, "6. Knight 4x Pixel Benchmark"),
            (ot2_im, f"7. {ot2_label}"),
        ]
        for ci, (pim, plbl) in enumerate(panels):
            px = 24 + ci * (col_w + gap)
            canvas.paste(pim, (px, py))
            d.rectangle([px, py, px + col_w - 1, py + col_w - 1], outline=BORDER, width=1)
            d.rectangle([px + 3, py + col_w - 21, px + col_w - 3, py + col_w - 3], fill=(10, 12, 18))
            d.text((px + 7, py + col_w - 19), plbl[:34], fill=TEXT, font=fnt(12))

    out = REV_MAT / f"gate_e1_1_{group}_candidates_board.png"
    canvas.save(out)
    print(f"[V8-E1.1 BOARD] {out}")
    return out


def main() -> None:
    legacy_audit = audit_legacy_e1_raws()
    legacy_unsuitable = sum(1 for x in legacy_audit if not x["grid_recovery"]["suitable"])
    print(f"[V8-E1.1 LEGACY AUDIT] Audited {len(legacy_audit)} old V8 E1 raw assets: {legacy_unsuitable}/{len(legacy_audit)} UNSUITABLE for native-grid recovery.")

    manifest_assets = []
    by_group: dict[str, list[dict]] = {"wall": [], "floor": [], "floor_trim": [], "column": [], "altar": []}

    for asset_id, group, role_lbl, raw_fn, prompt_rel, ot2_rel, v8_rel, log_pref, short_title in E1_1_ASSETS:
        raw_p = RAW_E1_1_DIR / raw_fn
        if not raw_p.exists():
            print(f"[V8-E1.1 WARN] Missing raw file: {raw_p}")
            continue

        raw_bytes = raw_p.read_bytes()
        sha = hashlib.sha256(raw_bytes).hexdigest()
        im = Image.open(raw_p).convert("RGB")
        rep, recovered_im = pgr.analyze_and_recover_native_grid(im)

        rec_rel = None
        if rep.suitable and recovered_im is not None:
            rec_out = NATIVE_E1_1_DIR / f"{asset_id}_recovered_native.png"
            recovered_im.save(rec_out)
            rec_rel = str(rec_out.relative_to(ROOT)).replace("\\", "/")
            base_for_density = recovered_im
        else:
            # Do NOT claim native recovery! Still generate clearly labeled mechanical density probes from raw
            base_for_density = im

        dens_paths = {}
        for dens, target_px in DENSITY_SPECS:
            d_out = NATIVE_E1_1_DIR / f"{asset_id}_dens_{dens}pxm_{target_px}.png"
            pgr.mechanically_resample_density(base_for_density, target_px).save(d_out)
            dens_paths[f"{dens}_px_m"] = str(d_out.relative_to(ROOT)).replace("\\", "/")

        prov = parse_codex_provenance(LOG_E1_1_DIR, log_pref)
        rec = {
            "asset_id": asset_id,
            "board_group": group,
            "short_title": short_title,
            "prompt_path": prompt_rel,
            "reference_images": [
                "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png",
                "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png",
                ot2_rel,
                v8_rel,
            ],
            "codex_version": "codex-cli 0.172.0",
            "codex_model": "gpt-5.6-sol",
            "image_generation_backend": "codex built-in image_gen (imagegen system skill)",
            "codex_thread_id": prov["thread_id"],
            "generation_jsonl_log": prov["jsonl_log"],
            "generation_timestamp": datetime.fromtimestamp(raw_p.stat().st_mtime, tz=timezone.utc).isoformat(),
            "original_output_path": prov["original_codex_path"],
            "untouched_generated_path": str(raw_p.relative_to(ROOT)).replace("\\", "/"),
            "original_dimensions": [im.width, im.height],
            "sha256": sha,
            "grid_recovery": rep.to_dict(),
            "recovered_native_grid_path": rec_rel,
            "mechanically_resampled_densities": dens_paths,
            "artistically_refined_native_path": None,
            "asset_taxonomy": {
                "1_untouched_generated": str(raw_p.relative_to(ROOT)).replace("\\", "/"),
                "2_recovered_native_grid": rec_rel if rec_rel else "UNSUITABLE_NOT_RECOVERED",
                "3_mechanically_resampled_density": dens_paths,
                "4_independent_artistic_candidate": role_lbl,
                "5_artistically_refined_native": "NONE (using unmodified recovered_native_grid)",
            },
            "art_status": "candidate_pending_human_approval" if rep.suitable else "rejected_unsuitable_grid",
        }
        print(
            f"[V8-E1.1 GRID] {asset_id:42s} | {rep.status:34s} | rec={rep.recovered_width}x{rep.recovered_height} "
            f"| px={rep.axis_x.pitch:.2f}(r={rep.axis_x.rigid_contrast:+.2f},v={rep.axis_x.viterbi_contrast:+.2f}) "
            f"py={rep.axis_y.pitch:.2f}(r={rep.axis_y.rigid_contrast:+.2f},v={rep.axis_y.viterbi_contrast:+.2f}) "
            f"| nflat={rep.pitch_normalized_flatness:.3f} std={rep.intra_cell_rgb_std:.2f} conf={rep.confidence:.3f}"
        )
        manifest_assets.append(rec)
        by_group[group].append(rec)

    corr_summary = compute_cross_material_correlations(manifest_assets) if len(manifest_assets) >= 2 else {}
    suitable_count = sum(1 for a in manifest_assets if a["grid_recovery"]["suitable"])
    manifest = {
        "gate": "Cathedral HD-2D V8 — Gate E1.1 (P0 Character-Driven Pixel Art Style Alignment)",
        "policy": "100% genuine local WSL Codex CLI (`gpt-5.6-sol` + built-in `image_gen`) with immutable Knight 4x sprites attached. Zero Gemini/APIYI fallback, zero procedural drawing substitute.",
        "total_e1_1_assets": len(manifest_assets),
        "stable_native_grid_recovered_count": suitable_count,
        "legacy_e1_grid_audit_summary": {
            "total_legacy_e1_raws": len(legacy_audit),
            "unsuitable_count": legacy_unsuitable,
            "details": legacy_audit,
        },
        "cross_material_independence_check": corr_summary,
        "assets": manifest_assets,
    }
    for out_j in (
        LOG_E1_1_DIR / "CODEX_IMAGE_GENERATION_MANIFEST_E1_1.json",
        REV_REP / "CODEX_IMAGE_GENERATION_MANIFEST_E1_1.json",
    ):
        out_j.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[V8-E1.1 MANIFEST] {out_j}")

    cat_ot2 = {
        "wall":       (REF_DIR / "ot2_ref_05_undercroft_masonry_flagstones.jpg", (300, 810, 440, 950),  "OT2 Stone Wall 4x"),
        "floor":      (REF_DIR / "ot2_ref_02_flamechurch_sanctuary_altar.jpg",    (870, 680, 1010, 820), "OT2 Sanctum Floor 4x"),
        "floor_trim": (REF_DIR / "ot2_ref_02_flamechurch_sanctuary_altar.jpg",    (600, 15, 740, 155),   "OT2 Carved Trim 4x"),
        "column":     (REF_DIR / "ot2_ref_06_columns_bronze_cobble_foliage.jpg",  (715, 220, 855, 360),  "OT2 Column Stone 4x"),
        "altar":      (REF_DIR / "ot2_ref_02_flamechurch_sanctuary_altar.jpg",    (600, 15, 740, 155),   "OT2 Carved Stone 4x"),
    }
    for grp, (ref_p, box, lbl) in cat_ot2.items():
        if by_group[grp]:
            build_e1_1_category_board(grp, by_group[grp], ref_p, box, lbl)


if __name__ == "__main__":
    main()
