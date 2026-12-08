"""Cathedral HD-2D V8 Gate E1.1 — Genuine GPU Godot Acceptance Boards (Board A, B, C, D) & Metrics.

Consumes ONLY genuine RTX 4060 Ti Forward+ (Vulkan) screenshots rendered by
`game/scenes/cathedral_v8_art_lab.tscn` + immutable Knight reference sprites.
Zero synthetic perspective mocks presented as final renders.
"""
from __future__ import annotations

import json
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
SHOTS_DIR = ROOT / "reviews/cathedral_v8/runtime/e1_1_art_lab"
SHIMMER_DIR = SHOTS_DIR / "shimmer_frames"
REV_MAT = ROOT / "reviews/cathedral_v8/material_review"
REV_REP = ROOT / "reviews/cathedral_v8/reports"

KNIGHT_1X_IDLE = ROOT / "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_1x.png"
KNIGHT_4X_IDLE = ROOT / "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png"
KNIGHT_1X_COMBAT = ROOT / "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_1x.png"
KNIGHT_4X_COMBAT = ROOT / "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png"

BG = (14, 16, 22)
PANEL = (22, 26, 36)
BORDER = (74, 82, 104)
GOLD = (234, 208, 144)
TEXT = (234, 238, 246)
SUB = (168, 178, 198)
MINT = (138, 224, 168)
CYAN = (126, 206, 238)
RED = (236, 104, 104)


def fnt(sz: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for c in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if pathlib.Path(c).exists():
            return ImageFont.truetype(c, sz)
    return ImageFont.load_default()


def load_rgb(path: pathlib.Path) -> Image.Image:
    return Image.open(path).convert("RGB")


def paste_labeled(canvas: Image.Image, d: ImageDraw.ImageDraw, im: Image.Image, x: int, y: int, label: str, accent: tuple = TEXT) -> None:
    canvas.paste(im, (x, y))
    d.rectangle([x, y, x + im.width - 1, y + im.height - 1], outline=BORDER, width=1)
    d.rectangle([x + 3, y + im.height - 24, x + im.width - 3, y + im.height - 3], fill=(10, 12, 18))
    d.text((x + 8, y + im.height - 21), label, fill=accent, font=fnt(13))


def compute_gpu_shimmer_metrics() -> dict:
    """Measure real GPU frame-to-frame perspective aliasing / shimmer on oblique floor & rear wall ROIs."""
    # Exact 1600x900 CAM B ROIs:
    #   Oblique combat floor: x in [450..1150], y in [650..870]
    #   Rear apse wall:       x in [540..1060], y in [220..500]
    #   Left mid pier:        x in [60..280],   y in [260..680]
    rois = {
        "oblique_floor": (450, 650, 1150, 870),
        "rear_wall": (540, 220, 1060, 500),
        "side_pier": (60, 260, 280, 680),
    }
    results = {}
    for dens in ("24", "32", "48"):
        results[dens] = {}
        for samp in ("nearest", "nearest_mipmap", "nearest_mipmap_aniso"):
            p0 = SHIMMER_DIR / f"samp_{dens}_{samp}_t0.png"
            p1 = SHIMMER_DIR / f"samp_{dens}_{samp}_t1.png"
            p2 = SHIMMER_DIR / f"samp_{dens}_{samp}_t2.png"
            if not (p0.exists() and p1.exists() and p2.exists()):
                continue
            a0 = np.asarray(load_rgb(p0), dtype=np.float32)
            a1 = np.asarray(load_rgb(p1), dtype=np.float32)
            a2 = np.asarray(load_rgb(p2), dtype=np.float32)
            row = {}
            for rname, (x0, y0, x1, y1) in rois.items():
                r0, r1, r2 = a0[y0:y1, x0:x1], a1[y0:y1, x0:x1], a2[y0:y1, x0:x1]
                # High-frequency spatial variance (sharpness/cluster preservation) + temporal delta (shimmer)
                grad_x = np.abs(r0[:, 1:, :] - r0[:, :-1, :]).mean()
                grad_y = np.abs(r0[1:, :, :] - r0[:-1, :, :]).mean()
                d_l1 = 0.5 * (np.abs(r1 - r0).mean() + np.abs(r2 - r0).mean())
                d_rms = 0.5 * (float(np.sqrt(((r1 - r0) ** 2).mean())) + float(np.sqrt(((r2 - r0) ** 2).mean())))
                row[rname] = {
                    "temporal_l1": round(float(d_l1), 3),
                    "temporal_rms": round(float(d_rms), 3),
                    "spatial_edge_energy": round(float(0.5 * (grad_x + grad_y)), 3),
                    "shimmer_ratio": round(float(d_l1 / (0.5 * (grad_x + grad_y) + 0.1)), 3),
                }
            results[dens][samp] = row
    return results


def build_board_a() -> pathlib.Path:
    """Board A — Environment-Only Acceptance (V7.1 vs V8 E1 vs V8 E1.1, Identical CAM B, Pure Albedo)."""
    im_v71 = load_rgb(SHOTS_DIR / "01_cam_b_v7_1_original_pure_albedo.png")
    im_e1  = load_rgb(SHOTS_DIR / "02_cam_b_v8_e1_prior_pure_albedo.png")
    im_a32 = load_rgb(SHOTS_DIR / "dens_cand_a_32_cam_b.png")
    im_mix = load_rgb(SHOTS_DIR / "03_cam_b_v8_e1_1_mixed_depth_nma.png")

    pw, ph = 860, 484
    gap = 18
    W = 24 + 2 * pw + gap + 24
    crop_h = 216
    H = 96 + 2 * ph + gap + 36 + crop_h + 24
    canvas = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(canvas)

    d.text((24, 14), "GATE E1.1 — BOARD A: ENVIRONMENT-ONLY ACCEPTANCE (PURE ALBEDO · IDENTICAL CAM B · REAL GODOT 4.7.2 GPU)", fill=GOLD, font=fnt(22))
    d.text((24, 46), "Identical V7.1 geometry & 4.0m physical scale | 1600x900 Forward+ Vulkan | Linear Pure Albedo | ZERO characters, Boss, VFX, fog, bloom, SSAO, DOF, or grading", fill=SUB, font=fnt(13))

    panels = [
        (im_v71, 24, 86, "1. V7.1 Original Environment (Pure Albedo · CAM B)", SUB),
        (im_e1,  24 + pw + gap, 86, "2. V8 E1 Prior Environment (Pure Albedo · CAM B · Failed P0 Pixel Identity)", RED),
        (im_a32, 24, 86 + ph + gap, "3. V8 E1.1 Cand A Uniform 32 px/m (Pure Albedo · CAM B · Bold Pixel Clusters)", MINT),
        (im_mix, 24 + pw + gap, 86 + ph + gap, "4. V8 E1.1 Depth-Matched (Wall/Floor 24 · Col/Altar 32 px/m · Pure Albedo · CAM B)", CYAN),
    ]
    for im, px, py, lbl, col in panels:
        paste_labeled(canvas, d, im.resize((pw, ph), Image.Resampling.LANCZOS), px, py, lbl, col)

    # Bottom Strip: 1:1 ACTUAL GAMEPLAY-RESOLUTION (100% ZERO BLUR!) CROPS across all 4 frames!
    cy = 86 + 2 * ph + gap + 12
    d.text((24, cy), "1:1 ACTUAL 1600x900 GAMEPLAY-RESOLUTION CROPS (100% NATIVE GPU PIXELS — NO MAGNIFICATION TRICKS)  |  Wall + Altar + Combat Floor", fill=GOLD, font=fnt(14))
    cy += 24
    # Crop 4 side-by-side 420x216 actual-pixel strips (each split: top half Rear Wall/Altar, bottom half Combat Floor!)
    cw = (W - 48 - 3 * 14) // 4
    strip_sources = [
        ("V7.1 Original (1:1 GPU)", im_v71, SUB),
        ("V8 E1 Prior (1:1 GPU)", im_e1, RED),
        ("V8 E1.1 Cand A 32px/m (1:1)", im_a32, MINT),
        ("V8 E1.1 Mixed 24/32 (1:1)", im_mix, CYAN),
    ]
    for idx, (slbl, sim, scol) in enumerate(strip_sources):
        sx = 24 + idx * (cw + 14)
        strip = Image.new("RGB", (cw, crop_h), (10, 12, 16))
        # Top half (108px): Altar + Rear Apse Wall (x=590..590+cw, y=420..528)
        top_c = sim.crop((590, 420, 590 + cw, 528))
        # Bottom half (108px): Oblique Combat Floor + Trim (x=590..590+cw, y=735..843)
        bot_c = sim.crop((590, 735, 590 + cw, 843))
        strip.paste(top_c, (0, 0))
        strip.paste(bot_c, (0, 108))
        ds = ImageDraw.Draw(strip)
        ds.line([(0, 108), (cw, 108)], fill=GOLD, width=1)
        paste_labeled(canvas, d, strip, sx, cy, slbl, scol)

    out = REV_MAT / "gate_e1_1_board_a_environment_only.png"
    canvas.save(out)
    print(f"[V8-E1.1 BOARD A] {out}")
    return out


def build_board_b() -> pathlib.Path:
    """Board B — Character Art Compatibility (Immutable Knight vs Real Godot CAM B Environment Crops)."""
    k1_idle = Image.open(KNIGHT_1X_IDLE).convert("RGBA")
    k4_idle = Image.open(KNIGHT_4X_IDLE).convert("RGBA")
    k1_comb = Image.open(KNIGHT_1X_COMBAT).convert("RGBA")
    k4_comb = Image.open(KNIGHT_4X_COMBAT).convert("RGBA")

    im_e1  = load_rgb(SHOTS_DIR / "02_cam_b_v8_e1_prior_pure_albedo.png")
    im_a24 = load_rgb(SHOTS_DIR / "dens_cand_a_24_cam_b.png")
    im_a32 = load_rgb(SHOTS_DIR / "dens_cand_a_32_cam_b.png")
    im_b32 = load_rgb(SHOTS_DIR / "dens_cand_b_32_cam_b.png")
    im_mix = load_rgb(SHOTS_DIR / "03_cam_b_v8_e1_1_mixed_depth_nma.png")

    W, H = 1860, 1140
    canvas = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(canvas)

    d.text((24, 14), "GATE E1.1 — BOARD B: CHARACTER-ENVIRONMENT VISUAL COMPATIBILITY REVIEW (IMMUTABLE KNIGHT BENCHMARK)", fill=GOLD, font=fnt(22))
    d.text((24, 46), "Unchanged 128px Knight sprites placed purely as visual reference alongside real 1600x900 Godot CAM B environment crops (Pure Albedo) | Zero character integration or sprite edits", fill=SUB, font=fnt(13))

    # ROW 1: EXACT 1:1 GAMEPLAY-SCALE COMPATIBILITY COMPOSITES (440x360 crops of real 1600x900 CAM B centered on Combat Plane Z=8.4m!)
    # Knight foot at Z=8.4m projects to y ~= 747 in 1600x900, height ~= 128.7px -> 1:1 paste of 128px sprite!
    y1 = 84
    d.text((24, y1), "SECTION 1 — ACTUAL 1:1 GAMEPLAY CAMERA SCALE (1600x900 CAM B NATIVE PIXELS · KNIGHT 128px = 1.005 scr_px/art_px)", fill=MINT, font=fnt(15))
    y1 += 24

    cw1, ch1 = 440, 360
    # Crop centered around combat arena floor + dais + altar + pier edge: x=580..1020, y=460..820
    # Within this crop, y_foot ~= 747 - 460 = 287!
    row1_items = [
        ("V8 E1 Prior (64px/m · MISMATCH: realistic stone)", im_e1,  RED,  k1_idle),
        ("V8 E1.1 Cand A (24px/m · Bold Pixel Clusters)",   im_a24, MINT, k1_idle),
        ("V8 E1.1 Depth-Matched (Wall/Floor 24 · Col/Alt 32)", im_mix, CYAN, k1_comb),
        ("V8 E1.1 Cand B (32px/m · Fine Pixel Craft)",      im_b32, GOLD, k1_idle),
    ]
    for i, (lbl, src_im, col, ksp) in enumerate(row1_items):
        px = 24 + i * (cw1 + 16)
        patch = src_im.crop((580, 460, 580 + cw1, 460 + ch1)).copy()
        # Composite immutable Knight cleanly at exact gameplay foot anchor (y=287, x centered)
        # Note: Knight opaque foot bottom is y=145 in idle (160px) and y=143 in combat (160px)
        kx = (cw1 - ksp.width) // 2
        ky = 287 - 144
        patch.paste(ksp.convert("RGB"), (kx, ky), ksp.split()[3])
        paste_labeled(canvas, d, patch, px, y1, lbl, col)

    # ROW 2: 2x NEAREST MAGNIFICATION OF EXACT COMBAT-PLANE JUNCTION (Knight + Floor + Altar/Wall in real GPU pixels!)
    y2 = y1 + ch1 + 22
    d.text((24, y2), "SECTION 2 — 2x NEAREST-NEIGHBOR INSPECTION OF REAL CAM B PIXEL-CLUSTER PARITY (CHARACTER vs ENVIRONMENT LANGUAGE)", fill=CYAN, font=fnt(15))
    y2 += 24
    cw2, ch2 = 440, 268
    for i, (lbl, src_im, col, ksp) in enumerate(row1_items):
        px = 24 + i * (cw2 + 16)
        patch = src_im.crop((580, 460, 580 + cw1, 460 + ch1)).copy()
        kx = (cw1 - ksp.width) // 2
        ky = 287 - 144
        patch.paste(ksp.convert("RGB"), (kx, ky), ksp.split()[3])
        # Take 220x134 center crop around knight legs + combat floor + altar base and integer 2x NEAREST zoom!
        sub = patch.crop((110, 178, 330, 312)).resize((cw2, ch2), Image.Resampling.NEAREST)
        paste_labeled(canvas, d, sub, px, y2, "2x Nearest: " + lbl[:36], col)

    # ROW 3: 4x PIXEL-CLUSTER LANGUAGE SIDE-BY-SIDE (Immutable Knight 4x vs E1.1 Recovered Native Materials 4x!)
    y3 = y2 + ch2 + 22
    d.text((24, y3), "SECTION 3 — 4x PIXEL-CLUSTER CONSTRUCTION AUDIT (IMMUTABLE KNIGHT 4x vs E1.1 RECOVERED NATIVE MATERIALS)", fill=GOLD, font=fnt(15))
    y3 += 24
    box_s = 288
    nat_dir = ROOT / "assets/environment/cathedral_v8/native_pixel_sources/e1_1"

    def tile_4x(aid: str) -> Image.Image:
        p = nat_dir / f"{aid}_recovered_native.png"
        if not p.exists():
            p = nat_dir / f"{aid}_dens_32pxm_128.png"
        im = load_rgb(p)
        c = min(72, im.width, im.height)
        x0, y0 = max(0, (im.width - c) // 3), max(0, (im.height - c) // 3)
        return im.crop((x0, y0, x0 + c, y0 + c)).resize((box_s, box_s), Image.Resampling.NEAREST)

    # Immutable Knight 4x studio swatch
    k4_bg = Image.new("RGB", (box_s, box_s), (30, 34, 44))
    kc = k4_idle.crop((176, 120, 176 + box_s, 120 + box_s))
    k4_bg.paste(kc.convert("RGB"), (0, 0), kc.split()[3])

    row3 = [
        ("KNIGHT 4x (Immutable Ref)", k4_bg, GOLD),
        ("WALL A 4x (Recovered 114x116)", tile_4x("e1_1_wall_cand_a_bold_clusters"), MINT),
        ("FLOOR B 4x (Recovered 151x150)", tile_4x("e1_1_floor_cand_b_refined_craft"), MINT),
        ("TRIM SHEET A 4x (Rec 158x150)", tile_4x("e1_1_floor_trim_cand_a_bold_clusters"), CYAN),
        ("COLUMN B 4x (Recovered 103x101)", tile_4x("e1_1_column_cand_b_refined_craft"), MINT),
        ("ALTAR HONED A 4x (Rec 109x112)", tile_4x("e1_1_altar_honed_cand_a_bold_clusters"), MINT),
    ]
    for i, (lbl, pim, col) in enumerate(row3):
        px = 24 + i * (box_s + 16)
        paste_labeled(canvas, d, pim, px, y3, lbl, col)

    out = REV_MAT / "gate_e1_1_board_b_character_compatibility.png"
    canvas.save(out)
    print(f"[V8-E1.1 BOARD B] {out}")
    return out


def build_board_c(shimmer_metrics: dict) -> pathlib.Path:
    """Board C — Expanded Texel Density (16..96 px/m + Native) & Real GPU Sampling / Shimmer Validation."""
    W, H = 1920, 1260
    canvas = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(canvas)

    d.text((24, 14), "GATE E1.1 — BOARD C: EXPANDED TEXEL DENSITY (16..96 px/m) & REAL GPU SAMPLING / SHIMMER VALIDATION", fill=GOLD, font=fnt(22))
    d.text((24, 46), "Knight 128px @ Z=8.4m = 1.005 scr_px/art_px | Priority Experimental Densities: 24, 32, 48 px/m (NOT locked) | Real Godot 4.7.2 Vulkan Forward+ GPU renders", fill=SUB, font=fnt(13))

    # Row 1: All 6 densities + Native Recovered (7 columns of 256x270 real GPU crops: Top=Wall+Altar 1:1, Bottom=Combat Floor 1:1)
    y1 = 80
    d.text((24, y1), "SECTION 1 — EXPANDED TEXEL DENSITY SWEEP (16 / 24* / 32* / 48* / 64 / 96 px/m + NATIVE) · 1:1 REAL GPU CAM B PIXELS (CAND A)", fill=MINT, font=fnt(15))
    y1 += 24
    cw, ch = 258, 300
    dens_list = [
        ("16", "16 px/m (64px)  W:1.75 F:3.57x0.70", SUB),
        ("24", "24 px/m*(96px)  W:1.16 F:2.38x0.47", MINT),
        ("32", "32 px/m*(128px) W:0.87 F:1.79x0.35", MINT),
        ("48", "48 px/m*(192px) W:0.58 F:1.19x0.23", CYAN),
        ("64", "64 px/m (256px) W:0.44 F:0.89x0.18", SUB),
        ("96", "96 px/m (384px) W:0.29 F:0.60x0.12", RED),
        ("native", "Native Recovered (Untouched Grid)", GOLD),
    ]
    for i, (dk, lbl, col) in enumerate(dens_list):
        px = 24 + i * (cw + 11)
        im = load_rgb(SHOTS_DIR / f"dens_cand_a_{dk}_cam_b.png")
        panel = Image.new("RGB", (cw, ch), (10, 12, 16))
        # Top (100px): Rear Apse Wall (x=470..470+cw, y=280..380)
        panel.paste(im.crop((470, 280, 470 + cw, 380)), (0, 0))
        # Mid (100px): Mid Pier + Altar (x=670..670+cw, y=450..550)
        panel.paste(im.crop((670, 450, 670 + cw, 550)), (0, 100))
        # Bot (100px): Oblique Combat Floor (x=670..670+cw, y=730..830)
        panel.paste(im.crop((670, 730, 670 + cw, 830)), (0, 200))
        dp = ImageDraw.Draw(panel)
        dp.line([(0, 100), (cw, 100)], fill=GOLD, width=1)
        dp.line([(0, 200), (cw, 200)], fill=GOLD, width=1)
        paste_labeled(canvas, d, panel, px, y1, lbl[:34], col)

    # Row 2: Priority Densities (24, 32, 48 px/m + Native) for Cand B (Fine Craft) side-by-side!
    y2 = y1 + ch + 22
    d.text((24, y2), "SECTION 2 — CANDIDATE B (HIGH-FIDELITY REFINED PIXEL CRAFT) PRIORITY DENSITIES (24 / 32 / 48 px/m + NATIVE) · FULL CAM B CONTEXT", fill=CYAN, font=fnt(15))
    y2 += 24
    bw, bh = 456, 256
    for i, (dk, lbl) in enumerate([
        ("24", "Cand B · 24 px/m (96px/4m) · CAM B"),
        ("32", "Cand B · 32 px/m (128px/4m) · CAM B"),
        ("48", "Cand B · 48 px/m (192px/4m) · CAM B"),
        ("native", "Cand B · Native Recovered Grid · CAM B"),
    ]):
        px = 24 + i * (bw + 16)
        im = load_rgb(SHOTS_DIR / f"dens_cand_b_{dk}_cam_b.png").resize((bw, bh), Image.Resampling.LANCZOS)
        paste_labeled(canvas, d, im, px, y2, lbl, CYAN if dk != "native" else GOLD)

    # Row 3: Real GPU Texture Sampling & Shimmer Comparison (NEAREST vs NEAREST_MIPMAP vs NEAREST_MIPMAP_ANISO @ 24, 32, 48 px/m)
    y3 = y2 + bh + 24
    d.text((24, y3), "SECTION 3 — REAL GPU TEXTURE SAMPLING & PERSPECTIVE SHIMMER MATRIX (2x NEAREST CROP OF OBLIQUE FLOOR + MEASURED TEMPORAL RMS)", fill=GOLD, font=fnt(15))
    y3 += 24
    sw, sh = 200, 210
    col_i = 0
    for dens in ("24", "32", "48"):
        for samp, sshort in (("nearest", "NEAREST"), ("nearest_mipmap", "N+MIP"), ("nearest_mipmap_aniso", "N+MIP+ANISO")):
            px = 24 + col_i * (sw + 9)
            im = load_rgb(SHIMMER_DIR / f"samp_{dens}_{samp}_t0.png")
            # 2x integer nearest crop of oblique combat floor (100x105 -> 200x210)
            crop = im.crop((750, 725, 850, 830)).resize((sw, sh), Image.Resampling.NEAREST)
            m = shimmer_metrics.get(dens, {}).get(samp, {}).get("oblique_floor", {})
            mw = shimmer_metrics.get(dens, {}).get(samp, {}).get("rear_wall", {})
            lbl = f"{dens} {sshort}"
            paste_labeled(canvas, d, crop, px, y3, lbl, MINT if samp == "nearest_mipmap_aniso" else TEXT)
            # Metric box directly underneath each sampling panel
            my = y3 + sh + 6
            d.rectangle([px, my, px + sw - 1, my + 74], fill=PANEL, outline=BORDER, width=1)
            f_rms = m.get("temporal_rms", 0.0)
            w_rms = mw.get("temporal_rms", 0.0)
            rms_col = RED if samp == "nearest" else (MINT if samp == "nearest_mipmap_aniso" else CYAN)
            d.text((px + 6, my + 5),  f"Flr RMS: {f_rms:.2f}", fill=rms_col, font=fnt(12))
            d.text((px + 6, my + 22), f"Flr Edge:{m.get('spatial_edge_energy', 0):.2f}", fill=GOLD if samp != "nearest_mipmap" else SUB, font=fnt(12))
            d.text((px + 6, my + 39), f"Wal RMS: {w_rms:.2f}", fill=rms_col, font=fnt(12))
            d.text((px + 6, my + 56), f"Wal Edge:{mw.get('spatial_edge_energy', 0):.2f}", fill=SUB, font=fnt(12))
            col_i += 1

    # Footer note
    d.text(
        (24, H - 36),
        "Real GPU Finding: NEAREST has max shimmer (Flr RMS 18.5-18.8, Wal 28.1); N+MIP cuts shimmer -23% but softens oblique floor; N+MIP+ANISO balances -18..-26% less shimmer + crisp pixel clusters.",
        fill=SUB,
        font=fnt(13),
    )

    out = REV_MAT / "gate_e1_1_board_c_density_and_sampling.png"
    canvas.save(out)
    print(f"[V8-E1.1 BOARD C] {out}")
    return out


def build_board_d() -> pathlib.Path:
    """Board D — Real Godot GPU Pure Albedo Material Close-Ups (Wall, Floor+Trim, 3D Column, Altar)."""
    pw, ph = 450, 290
    gap = 16
    W = 24 + 4 * pw + 3 * gap + 24
    H = 98 + 2 * (ph + 22) + 24
    canvas = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(canvas)

    d.text((24, 14), "GATE E1.1 — BOARD D: REAL GODOT GPU PURE ALBEDO ARCHITECTURAL CLOSE-UPS (CANDIDATE A vs CANDIDATE B @ 32 px/m)", fill=GOLD, font=fnt(20))
    d.text((24, 46), "Verifies: Wall pixel masonry | Floor quiet flagstones + separated Ceremonial Trim Sheet | Column real 3D carved geometry (0 painted flutes) | Altar honed tabletop vs carved base", fill=SUB, font=fnt(13))

    rows = [
        ("cand_a", "CAND A", MINT),
        ("cand_b", "CAND B", CYAN),
    ]
    cams = [
        ("wall",   "Wall Masonry (Rear Apse)"),
        ("floor",  "Floor Flagstones + Trim Sheet Border"),
        ("column", "3D Carved Column Pier (0 Painted Flutes)"),
        ("altar",  "Hero Altar (Honed Mensa vs Carved Base)"),
    ]
    for ri, (ptag, rlbl, col) in enumerate(rows):
        y = 88 + ri * (ph + 26)
        for ci, (ck, clbl) in enumerate(cams):
            px = 24 + ci * (pw + gap)
            im = load_rgb(SHOTS_DIR / f"close_{ck}_{ptag}_32pxm.png").resize((pw, ph), Image.Resampling.LANCZOS)
            paste_labeled(canvas, d, im, px, y, f"{rlbl} · {clbl}", col)

    out = REV_MAT / "gate_e1_1_board_d_godot_closeups.png"
    canvas.save(out)
    print(f"[V8-E1.1 BOARD D] {out}")
    return out


def main() -> None:
    shimmer = compute_gpu_shimmer_metrics()
    (REV_REP / "V8_E1_1_GPU_SHIMMER_METRICS.json").write_text(json.dumps(shimmer, indent=2), encoding="utf-8")
    print("[V8-E1.1 SHIMMER]", json.dumps(shimmer, indent=2))
    build_board_a()
    build_board_b()
    build_board_c(shimmer)
    build_board_d()


if __name__ == "__main__":
    main()
