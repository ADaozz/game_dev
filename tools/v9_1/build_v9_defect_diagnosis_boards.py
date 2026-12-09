# -*- coding: utf-8 -*-
"""Generate annotated V9 architectural defect diagnosis boards comparing real Gothic references vs V9 renders."""
from __future__ import annotations

import json
import os
from PIL import Image, ImageDraw

ROOT = r"D:\GameDev\game_dev"
OUT_DIR = os.path.join(ROOT, "reviews", "cathedral_v9_1", "boards")
os.makedirs(OUT_DIR, exist_ok=True)


def fit_box(im: Image.Image, tw: int, th: int) -> Image.Image:
    im = im.convert("RGB")
    scale = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    r = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", (tw, th), (18, 20, 24))
    canvas.paste(r, ((tw - nw) // 2, (th - nh) // 2))
    return canvas


def build_board_01_layout_regression():
    with open(os.path.join(ROOT, "reviews", "cathedral_v9_1", "architecture_layout_lock.json"), "r", encoding="utf-8") as f:
        lock = json.load(f)

    v71_img = Image.open(os.path.join(ROOT, "reviews", "cathedral_v8", "runtime", "e1_1_art_lab", "01_cam_b_v7_1_original_pure_albedo.png")).convert("RGB")
    v9_img = Image.open(os.path.join(ROOT, "reviews", "cathedral_v9", "moss_m1", "runtime_final", "m1_03_camb_candidate_B_mode_D.png")).convert("RGB")

    # Create overlay image: 50/50 blend + exact projected window bounding boxes (GREEN = Historical Lock, RED = Rejected V9)
    overlay = Image.blend(v71_img, v9_img, 0.50)
    od = ImageDraw.Draw(overlay)

    for k, w in lock["stained_glass_triptych_lock"].items():
        b = w["screen_bbox_px_1600x900"]
        od.rectangle([b["x_min"], b["y_min"], b["x_max"], b["y_max"]], outline=(50, 245, 110), width=4)
        od.text((b["x_min"] + 6, max(4, b["y_min"] - 18)), f"LOCKED {k}: {w['world_width_m']}x{w['world_height_m']}m ({b['screen_area_pct']}%)", fill=(80, 255, 130))

    for k, w in lock["v9_unauthorized_window_regression"].items():
        b = w["screen_bbox_px_1600x900"]
        od.rectangle([b["x_min"], b["y_min"], b["x_max"], b["y_max"]], outline=(255, 65, 65), width=4)
        od.text((b["x_min"] + 6, b["y_max"] + 6), f"V9 REJECTED: {w['world_width_m']}x{w['world_height_m']}m ({b['screen_area_pct']}%)", fill=(255, 110, 110))

    # Highlight lost side-aisle traceried openings on left & right
    od.rectangle([8, 90, 345, 620], outline=(255, 200, 50), width=3)
    od.text((16, 626), "DELETED IN V9: Left Open Vaulted Double Aisle & Traceried Lancets", fill=(255, 215, 80))
    od.rectangle([1255, 90, 1592, 620], outline=(255, 200, 50), width=3)
    od.text((1255, 626), "DELETED IN V9: Right Open Vaulted Double Aisle", fill=(255, 215, 80))

    W, H = 1920, 1080
    board = Image.new("RGB", (W, H), (16, 18, 22))
    d = ImageDraw.Draw(board)
    d.text((24, 16), "V9.1 P0 DEFECT DIAGNOSIS #1 — UNAUTHORIZED LAYOUT & STAINED-GLASS REGRESSION (EXACT CAM_B_V7_1_FINAL)", fill=(242, 236, 220))
    d.text((24, 38), "Center Window Area: 145.96 m2 (7.045% screen) -> V9 Shrunk to 61.56 m2 (3.332%, -52.7%) | 20 Side-Aisle Lancets & 2.5m Deep Embrasures Deleted", fill=(255, 130, 110))

    p1 = fit_box(v71_img, 920, 480)
    p2 = fit_box(v9_img, 920, 480)
    p3 = fit_box(overlay, 1140, 495)

    board.paste(p1, (24, 68))
    board.paste(p2, (976, 68))
    board.paste(p3, (24, 574))

    d.text((28, 72), "HISTORICAL BASELINE (V7.1 / V8 SHARED GEOMETRY LOCK)", fill=(120, 255, 150))
    d.text((980, 72), "REJECTED V9 VERTICAL SLICE (UNAUTHORIZED SIMPLIFICATION)", fill=(255, 110, 110))
    d.text((28, 578), "EXACT PIXEL-REGISTERED CONTOUR OVERLAY (GREEN = LOCKED V7.1/V8 | RED = REJECTED V9 | YELLOW = LOST AISLES)", fill=(255, 230, 120))

    # Quantitative delta table box on bottom right
    tx, ty = 1190, 584
    d.rectangle([tx - 10, ty - 10, 1896, 1060], fill=(24, 27, 33), outline=(70, 78, 92), width=2)
    lines = [
        "EXACT GLB GEOMETRY REGRESSION METRICS",
        "----------------------------------------",
        "Camera Lock: CAM_B_V7_1_FINAL",
        "  Pos=(0, 4.35, 30.2), Tgt=(0, 5.65, -3.5)",
        "  FOV=40.0 deg (ZERO change permitted)",
        "",
        "Center Stained Glass (Boss-HP Shatter):",
        "  Locked V7.1/V8: 8.20 x 17.80 m (Z=-16.44)",
        "  Screen Footprint: 217.6 x 466.1 px (7.05%)",
        "  V9 Rejected:    5.40 x 11.40 m (Z=-13.92)",
        "  Screen Footprint: 151.4 x 316.8 px (3.33%)",
        "  REGRESSION DELTA: -52.7% screen area!",
        "",
        "Left & Right Flanking Lancets:",
        "  Locked: 5.10 x 10.40 m at X=+-10.50 m",
        "  V9 Rej: 3.60 x  8.40 m at X=+-10.20 m",
        "",
        "Lost Architectural Hierarchy in V9:",
        "  - 2.50m deep splayed 4-order embrasures",
        "  - Blind-arcade dado & spandrel oculi",
        "  - 14 outer aisle + 6 ambulatory lancets",
        "  - Altar pushed -5.6m back (-2.2 -> -7.8)",
        "  - 8.8m Sun-Eye floor medallion removed",
        "  - Optical stained-glass pattern projection",
    ]
    for i, ln in enumerate(lines):
        col = (255, 195, 110) if i == 0 else ((255, 110, 110) if "REGRESSION" in ln else (218, 222, 230))
        d.text((tx, ty + i * 19), ln, fill=col)

    out_p = os.path.join(OUT_DIR, "diag_01_layout_window_regression_overlay.png")
    board.save(out_p)
    print("[v9_1] Saved", out_p)


def build_board_02_real_vs_v9_defects():
    arch = os.path.join(ROOT, "reviews", "cathedral_v9_1", "architecture_research")
    v9_pier = Image.open(os.path.join(ROOT, "reviews", "cathedral_v9", "runtime", "v9_s_final", "v9_s_03_close_pier_mode_D.png")).convert("RGB")
    v9_floor = Image.open(os.path.join(ROOT, "reviews", "cathedral_v9", "runtime", "v9_s_final", "v9_s_03_close_floor_knight_mode_D.png")).convert("RGB")
    v9_altar = Image.open(os.path.join(ROOT, "reviews", "cathedral_v9", "runtime", "v9_s_final", "v9_s_03_close_altar_mode_D.png")).convert("RGB")

    # Specific real Gothic reference photos curated in Phase 02
    ref_pier = Image.open(os.path.join(arch, "02_column_shafts", "02_column_shafts_04_chartres_cathedral.jpg"))
    ref_cap = Image.open(os.path.join(arch, "03_capitals_bases", "03_capitals_bases_06_notre_dame_de_paris.jpg"))
    ref_floor = Image.open(os.path.join(arch, "05_floor_flagstones", "05_floor_flagstones_10_chartres_cathedral.jpg"))
    ref_wall = Image.open(os.path.join(arch, "04_wall_ashlar", "04_wall_ashlar_07_notre_dame_de_paris.jpg"))

    # Targeted zoomed crops of V9 errors
    crop_pier_tiles = v9_pier.crop((620, 220, 1020, 760))
    crop_cap_gold = v9_pier.crop((1080, 0, 1600, 380))
    crop_floor_grid = v9_floor.crop((120, 470, 1480, 900))
    crop_wall_brick = v9_altar.crop((920, 120, 1580, 540))

    rows = [
        (
            "P0 #2 — TILED COLUMN SHAFT",
            ref_pier,
            "Chartres Cathedral (Real Pilier Cantonne): Monolithic continuous dressed limestone drums, ZERO vertical brick grid",
            crop_pier_tiles,
            "V9 REJECTED: 8-sided prism + Box World UV + brick texture = modern hotel-lobby ceramic-tiled pillar",
            "FIX (Gate P1): 24-seg cylindrical core + 4+4 engaged shafts + TRUE cylindrical circumference UV + dressed monolithic stone (~80% quiet)",
        ),
        (
            "P1 #1 — GILDED CAPITAL & WOOD BEAM",
            ref_cap,
            "Notre-Dame de Paris (Real Capital): Pure monochrome sculpted limestone crockets shaded by real 3D light, ZERO gold paint",
            crop_cap_gold,
            "V9 REJECTED: Flat cone painted with dense gold-brown furniture trim + corrugated wooden-looking horizontal beam",
            "FIX (Gate T1): True 3D sculpted monochrome limestone foliage + moulded abacus + 3-order pointed stone nave arches (ZERO gilded tips)",
        ),
        (
            "P0 #3 — MODERN FLOOR & WHITE STEPS",
            ref_floor,
            "Chartres / Salisbury / Canterbury (Real Floor): Large centuries-worn limestone flagstones, rounded arrises, varied natural slabs",
            crop_floor_grid,
            "V9 REJECTED: Regular modern patio tiles + synthetic floor hotspot + spotless brand-new cream kitchen-tile stairs",
            "FIX (Gate F1): Weathered medieval limestone flagstones (0.45-1.20m) + plinth junction slabs + aged worn honed-limestone dais steps",
        ),
        (
            "P1 #2 — DISCONNECTED GEOLOGY & BLUE WALL",
            ref_wall,
            "Notre-Dame de Paris (Real Ashlar): Large dressed pale-warm/neutral limestone courses, shallow narrow lime mortar",
            crop_wall_brick,
            "V9 REJECTED: Small dark-grouted bricks + clashing blue wall / brown pier / gold capital / cream stair palettes",
            "FIX (Gate W1/M2): Single unified regional limestone family; cool dusk blue comes from real lighting & stained glass, NOT blue albedo",
        ),
    ]

    W, H = 1920, 1360
    board = Image.new("RGB", (W, H), (16, 18, 22))
    d = ImageDraw.Draw(board)
    d.text((24, 16), "V9.1 REAL GOTHIC ARCHITECTURE vs REJECTED V9 DEFECT DIAGNOSIS (SIDE-BY-SIDE CROPS & CORRECTION PLAN)", fill=(242, 236, 220))

    y = 56
    row_h = 318
    for title, im_real, cap_real, im_v9, cap_v9, fix_txt in rows:
        d.rectangle([18, y, W - 18, y + row_h - 10], fill=(24, 27, 33), outline=(60, 68, 82), width=1)
        d.text((28, y + 8), title, fill=(255, 196, 108))
        p_real = fit_box(im_real, 540, 238)
        p_v9 = fit_box(im_v9, 540, 238)
        board.paste(p_real, (28, y + 32))
        board.paste(p_v9, (592, y + 32))
        d.text((28, y + 276), cap_real[:84], fill=(135, 235, 160))
        d.text((592, y + 276), cap_v9[:84], fill=(255, 130, 120))

        # Fix column on right
        fx = 1156
        d.text((fx, y + 38), "MANDATORY V9.1 CORRECTION:", fill=(120, 200, 255))
        words = fix_txt.split()
        cur = ""
        ly = y + 66
        for w in words:
            if len(cur) + len(w) + 1 > 58:
                d.text((fx, ly), cur, fill=(224, 228, 236))
                cur = w
                ly += 22
            else:
                cur = (cur + " " + w).strip()
        if cur:
            d.text((fx, ly), cur, fill=(224, 228, 236))
        y += row_h

    out_p = os.path.join(OUT_DIR, "diag_02_real_gothic_vs_v9_materials_and_piers.png")
    board.save(out_p)
    print("[v9_1] Saved", out_p)


if __name__ == "__main__":
    build_board_01_layout_regression()
    build_board_02_real_vs_v9_defects()
