#!/usr/bin/env python3
"""Wave-2 Targeted Refinements, Independent Moss Atlas Alpha Extraction & 3-Distance Architectural Assembly Preview.

Strict Art Master Gate Discipline:
  - Pure Albedo + Clean Geometric Assembly ONLY (ZERO PBR, ZERO Bloom, ZERO Fog, ZERO DOF, ZERO Formal Scene edits!).
  - Extracts 8 reusable RGBA moss decals + standalone crisp Alpha Masks across all 5 architectural moss archetypes.
  - Renders an exact 3D elevated three-quarter HD-2D Gothic sanctuary bay at 3 mandatory distances:
      1. Close-Up (~4 m)
      2. Normal HD-2D Gameplay Camera (~11 m)
      3. Far Distance (~20 m)
    integrating Wall A v2 (main), Wall B (localized weathered side-aisle), Floor B v2 (ceremonial nave/dais),
    Floor C v2 (side aisle), and independent architectural Moss Overlay decals (NEVER baked into 4x4m tiles!).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_art_master_gate_board import build_gate_package, load_verified_provenance  # noqa: E402

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
RAW = ROOT / "art_sources/benchmark_v5/references/ai_art_masters"
EDIT = ROOT / "art_sources/benchmark_v5/editable_masters"
MASKS_MOSS = ROOT / "art_sources/benchmark_v5/masks/moss_colonies"
REV = ROOT / "reviews/benchmark_v5/art_master_gate"


def load_font(size: int):
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font, bg=(18, 16, 26, 232), fg=(244, 234, 210)):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.rectangle([x, y, x + tw + 16, y + th + 8], fill=bg)
    draw.text((x + 8, y + 3), text, fill=fg, font=font)


def checkerboard_bg(w: int, h: int, cell: int = 16) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w]
    chk = ((xx // cell) + (yy // cell)) % 2
    bg = np.where(chk[:, :, None] == 0, 38, 52).astype(np.uint8)
    return np.repeat(bg, 3, axis=2)


def dilate_rgba_rgb(
    rgba: np.ndarray,
    alpha_low: int = 88,
    alpha_thresh: int = 156,
    iters: int = 6,
) -> tuple[np.ndarray, np.ndarray]:
    """Produce crisp stepped pixel-art alpha mask (zero translucent background haze) & color-dilated RGB."""
    rgb = rgba[:, :, :3].copy()
    a_raw = rgba[:, :, 3]
    # Clean haze <= alpha_low to exact 0, keep 1px soft AA transition at 160, solid pixel clusters at 255
    alpha = np.where(a_raw < alpha_low, 0, np.where(a_raw >= alpha_thresh, 255, 160)).astype(np.uint8)
    filled = alpha > 0
    k = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)
    out_rgb = rgb.copy()
    for _ in range(iters):
        if filled.all():
            break
        ring = (cv2.dilate(filled.astype(np.uint8), k) > 0) & (~filled)
        if not ring.any():
            break
        ys, xs = np.where(ring)
        h, w = filled.shape
        for y, x in zip(ys, xs):
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and filled[ny, nx]:
                    out_rgb[y, x] = out_rgb[ny, nx]
                    break
        filled |= ring
    return np.dstack([out_rgb, alpha]), alpha


def _segment_four_colonies(arr: np.ndarray, alpha_cut: int = 88) -> list[dict]:
    """Segment the 4 disjoint moss colonies by connected components (NEVER clips across x=512/y=512!)."""
    a = arr[:, :, 3]
    fg = (a > alpha_cut).astype(np.uint8)
    closed = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((19, 19), np.uint8))
    n, labels, stats, centroids = cv2.connectedComponentsWithStats(closed)
    comps = []
    for i in range(1, n):
        area = int(stats[i, cv2.CC_STAT_AREA])
        if area < 4000:
            continue
        x, y, w, h = int(stats[i, 0]), int(stats[i, 1]), int(stats[i, 2]), int(stats[i, 3])
        cx, cy = float(centroids[i][0]), float(centroids[i][1])
        comps.append({"label_id": i, "area": area, "bbox": (x, y, x + w, y + h), "cx": cx, "cy": cy})
    if len(comps) != 4:
        raise RuntimeError(f"Expected 4 disjoint moss colonies, got {len(comps)}: {comps}")
    # Order stably: top row (2 smallest cy) sorted left->right, then bottom row (2 largest cy) sorted left->right
    comps_by_y = sorted(comps, key=lambda c: c["cy"])
    top_row = sorted(comps_by_y[:2], key=lambda c: c["cx"])
    bot_row = sorted(comps_by_y[2:], key=lambda c: c["cx"])
    ordered = top_row + bot_row
    for c in ordered:
        # Dilate component mask slightly (6px) so soft boundary edge pixels stay intact without pulling neighbors
        cmask = cv2.dilate((labels == c["label_id"]).astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
        c["mask"] = cmask
    return ordered


def extract_moss_atlases() -> dict:
    """Segment 2 native transparent RGBA moss atlases into 8 unclipped reusable moss decals + Alpha Masks."""
    MASKS_MOSS.mkdir(parents=True, exist_ok=True)
    specs = [
        (
            RAW / "v5_moss_atlas_1_colonies_base_plinth_sunburst_raw.png",
            [
                ("moss_01_clump_large", "Clump Colony (1-2m)", 192),
                ("moss_02_clump_medium", "Medium Branch (40-80cm)", 160),
                ("moss_03_wall_base", "Wall-Base Mound (1-2m)", 192),
                ("moss_04_pier_plinth", "Pier-Plinth (0.6-1.2m)", 160),
            ],
        ),
        (
            RAW / "v5_moss_atlas_2_seams_vertical_sunburst_raw.png",
            [
                ("moss_05_seam_horiz", "Horiz. Seam (30-80cm)", 160),
                ("moss_06_seam_corner", "L-Corner Seam (20-60cm)", 160),
                ("moss_07_vertical_sill", "Vert. Moisture A (2-3m)", 224),
                ("moss_08_vertical_corner", "Vert. Corner B (2-3m)", 224),
            ],
        ),
    ]

    extracted = {}
    provs = []
    for raw_p, slot_defs in specs:
        provs.append(load_verified_provenance(raw_p))
        im = Image.open(raw_p).convert("RGBA")
        arr = np.asarray(im)
        colonies = _segment_four_colonies(arr, alpha_cut=88)
        for (mid, label, target_sz), comp in zip(slot_defs, colonies):
            x0, y0, x1, y1 = comp["bbox"]
            pad = 10
            cy0, cy1 = max(0, y0 - pad), min(arr.shape[0], y1 + pad)
            cx0, cx1 = max(0, x0 - pad), min(arr.shape[1], x1 + pad)
            sub_crop = arr[cy0:cy1, cx0:cx1].copy()
            # Zero out any alpha outside this specific connected component (prevents neighbor bleed!)
            local_mask = comp["mask"][cy0:cy1, cx0:cx1]
            sub_crop[~local_mask, 3] = 0

            # Preserve exact aspect ratio inside target_sz native pixel grid!
            ch, cw = sub_crop.shape[:2]
            scale = float(target_sz) / float(max(ch, cw))
            nw = max(16, int(round(cw * scale)))
            nh = max(16, int(round(ch * scale)))
            # Edge-preserving pixel downsample for RGB + sharp area downsample for Alpha
            rgb_sm = cv2.resize(sub_crop[:, :, :3], (nw, nh), interpolation=cv2.INTER_AREA)
            a_sm = cv2.resize(sub_crop[:, :, 3], (nw, nh), interpolation=cv2.INTER_AREA)
            # Gentle bilateral coherence on opaque moss pixels to keep clean painterly pixel clusters
            rgb_b = cv2.cvtColor(cv2.bilateralFilter(cv2.cvtColor(rgb_sm, cv2.COLOR_RGB2BGR), 3, 18.0, 1.2), cv2.COLOR_BGR2RGB)
            rgba_clean, alpha_mask = dilate_rgba_rgb(np.dstack([rgb_b, a_sm]), alpha_low=88, alpha_thresh=156)

            p_rgba = MASKS_MOSS / f"{mid}_rgba.png"
            p_mask = MASKS_MOSS / f"{mid}_alpha_mask.png"
            Image.fromarray(rgba_clean, "RGBA").save(p_rgba, optimize=True)
            Image.fromarray(alpha_mask, "L").save(p_mask, optimize=True)
            extracted[mid] = {
                "id": mid,
                "label": label,
                "rgba_path": str(p_rgba).replace("\\", "/"),
                "alpha_mask_path": str(p_mask).replace("\\", "/"),
                "source_bbox": [x0, y0, x1, y1],
                "res": [nw, nh],
                "opaque_coverage_pct": round(float((alpha_mask > 0).mean() * 100.0), 1),
                "rgba": rgba_clean,
                "alpha": alpha_mask,
            }

    # Build comprehensive Moss Atlas & Alpha Mask Review Board
    f_title = load_font(21)
    f_sub = load_font(13)
    f_badge = load_font(12)
    gap = 14
    cell = 260
    hdr = 74
    W = cell * 4 + gap * 5
    H = hdr + cell * 4 + gap * 5
    board = Image.new("RGB", (W, H), (14, 13, 20))
    draw = ImageDraw.Draw(board, "RGBA")
    draw.text((gap, 12), "INDEPENDENT MULTI-SCALE MOSS COLONY ATLAS & ALPHA MASKS (5 ARCHETYPES — ZERO BAKED STONE)", fill=(246, 232, 196), font=f_title)
    draw.text(
        (gap, 42),
        f"Verified Source: APIYI / gpt-image-2.6-sunburst (transparent RGBA) | sha256: {provs[0]['saved_png_sha256'][:8]} & {provs[1]['saved_png_sha256'][:8]} | "
        f"Rows 1-2: Sheet 1 (RGBA + Mask) | Rows 3-4: Sheet 2 (RGBA + Mask)",
        fill=(182, 178, 202),
        font=f_sub,
    )

    order = [
        "moss_01_clump_large", "moss_02_clump_medium", "moss_03_wall_base", "moss_04_pier_plinth",
        "moss_05_seam_horiz", "moss_06_seam_corner", "moss_07_vertical_sill", "moss_08_vertical_corner",
    ]
    chk = checkerboard_bg(cell, cell, 16)
    for idx, mid in enumerate(order):
        grp, col = divmod(idx, 4)
        info = extracted[mid]
        rgba = info["rgba"]
        alpha = info["alpha"]
        rh, rw = rgba.shape[:2]
        sc = min((cell - 28) / max(1, rw), (cell - 46) / max(1, rh))
        dw, dh = max(1, int(round(rw * sc))), max(1, int(round(rh * sc)))
        rgba_r = np.asarray(Image.fromarray(rgba, "RGBA").resize((dw, dh), Image.Resampling.NEAREST))
        a_r = np.asarray(Image.fromarray(alpha, "L").resize((dw, dh), Image.Resampling.NEAREST))

        x = gap + col * (cell + gap)
        y_rgba = hdr + (grp * 2) * (cell + gap)
        y_mask = hdr + (grp * 2 + 1) * (cell + gap)

        # RGBA over neutral checkerboard
        panel = chk.copy()
        ox = (cell - dw) // 2
        oy = 30 + (cell - 30 - dh) // 2
        af = rgba_r[:, :, 3:4].astype(np.float32) / 255.0
        panel[oy:oy + dh, ox:ox + dw] = np.clip(
            rgba_r[:, :, :3].astype(np.float32) * af + panel[oy:oy + dh, ox:ox + dw].astype(np.float32) * (1.0 - af),
            0, 255
        ).astype(np.uint8)
        board.paste(Image.fromarray(panel, "RGB"), (x, y_rgba))
        draw.rectangle([x, y_rgba, x + cell - 1, y_rgba + cell - 1], outline=(88, 96, 82, 255), width=2)
        draw_badge(draw, x + 6, y_rgba + 6, f"{info['label']} ({rw}x{rh})", f_badge)

        # Pure Alpha Mask on pure black
        mpanel = np.zeros((cell, cell, 3), dtype=np.uint8)
        mpanel[oy:oy + dh, ox:ox + dw] = np.repeat(a_r[:, :, None], 3, axis=2)
        board.paste(Image.fromarray(mpanel, "RGB"), (x, y_mask))
        draw.rectangle([x, y_mask, x + cell - 1, y_mask + cell - 1], outline=(88, 82, 108, 255), width=2)
        draw_badge(draw, x + 6, y_mask + 6, f"ALPHA MASK | {mid}", f_badge)

    board_p = REV / "v5_moss_atlas_and_alpha_masks_board.png"
    board.save(board_p, optimize=True)
    return {"board": str(board_p).replace("\\", "/"), "items": extracted}


def compose_v1_vs_v2_refinement_board(pairs: list[tuple[str, pathlib.Path, pathlib.Path]], out_png: pathlib.Path) -> pathlib.Path:
    f_title = load_font(21)
    f_sub = load_font(13)
    f_badge = load_font(13)
    gap = 14
    cell = 360
    hdr = 72
    W = cell * 4 + gap * 5
    H = hdr + len(pairs) * (cell + gap) + gap
    canvas = Image.new("RGB", (W, H), (14, 13, 20))
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.text((gap, 12), "WAVE-2 TARGETED REFINEMENT COMPARISON (PURE ALBEDO 4m x 4m @ 96 px/m)", fill=(246, 232, 196), font=f_title)
    draw.text((gap, 42), "Before (Wave-1) vs After (Wave-2 Targeted Refinement) — 1:1 Native 384x384 + 5x5 Tiling (20m) | ZERO PBR / ZERO POST", fill=(182, 178, 202), font=f_sub)

    for r_i, (label, p_v1, p_v2) in enumerate(pairs):
        y = hdr + r_i * (cell + gap)
        im1 = Image.open(p_v1).convert("RGB")
        im2 = Image.open(p_v2).convert("RGB")
        t1 = Image.fromarray(np.tile(np.asarray(im1), (5, 5, 1)), "RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        t2 = Image.fromarray(np.tile(np.asarray(im2), (5, 5, 1)), "RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        tiles = [
            (im1.resize((cell, cell), Image.Resampling.NEAREST), f"{label} v1 (BEFORE) | 4x4m"),
            (im2.resize((cell, cell), Image.Resampling.NEAREST), f"{label} v2 (REFINED) | 4x4m"),
            (t1, f"{label} v1 | 5x5 (20m)"),
            (t2, f"{label} v2 | 5x5 (20m)"),
        ]
        for c_i, (tim, btxt) in enumerate(tiles):
            x = gap + c_i * (cell + gap)
            canvas.paste(tim, (x, y))
            draw.rectangle([x, y, x + cell - 1, y + cell - 1], outline=(90, 84, 114, 255), width=2)
            draw_badge(draw, x + 8, y + 8, btxt, f_badge)
    canvas.save(out_png, optimize=True)
    return out_png


def _blend_decal(dst_rgb: np.ndarray, hit_mask: np.ndarray, u: np.ndarray, v: np.ndarray, decal_rgba: np.ndarray, tint: float = 1.0) -> None:
    """Alpha-blend a single RGBA moss decal onto hit pixels where u,v in [0,1]."""
    in_b = hit_mask & (u >= 0.0) & (u < 1.0) & (v >= 0.0) & (v < 1.0)
    if not in_b.any():
        return
    dh, dw = decal_rgba.shape[:2]
    px = np.clip((u[in_b] * dw).astype(np.int32), 0, dw - 1)
    py = np.clip((v[in_b] * dh).astype(np.int32), 0, dh - 1)
    samp = decal_rgba[py, px]
    af = samp[:, 3:4].astype(np.float32) / 255.0
    if af.max() < 0.01:
        return
    src_c = samp[:, :3].astype(np.float32) * tint
    dst_c = dst_rgb[in_b].astype(np.float32)
    dst_rgb[in_b] = np.clip(src_c * af + dst_c * (1.0 - af), 0, 255).astype(np.uint8)


def render_sanctuary_bay_assembly(
    wall_a: np.ndarray,
    wall_b: np.ndarray,
    floor_b: np.ndarray,
    floor_c: np.ndarray,
    moss_map: dict,
    cam_pos: tuple[float, float, float],
    target: tuple[float, float, float],
    fov_deg: float,
    out_w: int = 840,
    out_h: int = 500,
    enable_moss: bool = True,
) -> Image.Image:
    """Mid-scale pure-albedo architectural sanctuary bay raycaster (ZERO PBR, ZERO Fog/Bloom/DOF!).

    Architectural layout (exact metric meters, Y up, Z forward toward camera):
      - Floor (Y = 0, |X| <= 9.0, Z in [0, 26]):
          * Central Ceremonial Nave (|X| <= 4.0 m) -> Floor B v2 (Ceremonial Pavement, 4m tile!)
          * Side Aisles (|X| > 4.0 m)             -> Floor C v2 (Restrained Iron-Slate, 4m tile!)
      - Stepped Sanctuary Dais (Z in [0, 2.8], Y = 0.36 m, |X| <= 4.2 m) -> Floor B v2 top + dressed trim riser
      - Back Sanctuary Main Wall (Z = 0, |X| <= 9.0, Y >= 0):
          * Central Sanctuary Bay (|X| <= 5.2 m)  -> Wall A v2 (Main Sedimentary Limestone)
          * Outer Side-Aisle Bays (|X| > 5.2 m)   -> Wall B (Localized Ancient Weathered Masonry!)
          * Recessed Gothic Window Niche (|X| <= 1.4, Y in [3.4, 7.6]) -> dark twilight mullion void + stone sill at Y=3.4m
      - Left Side-Aisle Wall (X = -8.0 m, Z >= 0, Y >= 0) -> Wall B (Weathered Ancient Side Wall!)
      - Right Side-Aisle Wall (X = +8.0 m, Z >= 0, Y >= 0) -> Wall B (Weathered Ancient Side Wall!)
      - 4 Free-Standing Architectural Piers (X = +/-4.2 m, Z = 4.5 m & 12.5 m) with chamfered stone plinths
        (Y in [0, 0.9 m], width 1.15 m) + shafts (Wall A v2) + antique brass plinth band + 1 restrained deep-purple
        sanctuary banner accent on pier (to verify the 4-pillar color tetrad: Cold Stone + Olive Moss + Deep Purple + Brass!)
      - Independent Moss Colony Overlays placed strictly by architectural moisture logic (NEVER tiled every 4m!).
    """
    cam = np.array(cam_pos, dtype=np.float32)
    tgt = np.array(target, dtype=np.float32)
    up_w = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    fwd = tgt - cam
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up_w)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)

    tan_h = float(np.tan(np.deg2rad(fov_deg) * 0.5))
    aspect = float(out_w) / float(out_h)
    xs = ((np.arange(out_w, dtype=np.float32) + 0.5) / out_w * 2.0 - 1.0) * aspect * tan_h
    ys = (1.0 - (np.arange(out_h, dtype=np.float32) + 0.5) / out_h * 2.0) * tan_h
    gx, gy = np.meshgrid(xs, ys)

    dx = fwd[0] + gx * right[0] + gy * up[0]
    dy = fwd[1] + gx * right[1] + gy * up[1]
    dz = fwd[2] + gx * right[2] + gy * up[2]
    inv = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz)
    dx *= inv
    dy *= inv
    dz *= inv

    ox, oy, oz = cam
    inf = np.float32(1e9)
    t_best = np.full((out_h, out_w), inf, dtype=np.float32)
    surf_id = np.full((out_h, out_w), -1, dtype=np.int32)
    out = np.full((out_h, out_w, 3), 24, dtype=np.uint8)

    # Helper to sample tileable texture cleanly at metric UV
    def sample_tile(tex: np.ndarray, u_m: np.ndarray, v_m: np.ndarray, tile_m: float = 4.0) -> np.ndarray:
        th, tw = tex.shape[:2]
        iu = np.floor(((u_m / tile_m) % 1.0) * tw).astype(np.int32) % tw
        iv = np.floor(((v_m / tile_m) % 1.0) * th).astype(np.int32) % th
        return tex[iv, iu]

    # 1. Floor Y = 0
    t_f = np.where(dy < -1e-5, -oy / np.where(dy < -1e-5, dy, -1.0), inf)
    fx, fz = ox + t_f * dx, oz + t_f * dz
    mf = (t_f > 0.05) & (t_f < t_best) & (np.abs(fx) <= 8.05) & (fz >= -0.05) & (fz <= 30.0)
    if mf.any():
        t_best[mf] = t_f[mf]
        surf_id[mf] = 0
        # Center a broad 2m ceremonial flagstone runner down X in [-1, +1] flanked symmetrically by quatrefoil rails at X = +/-1, +/-3!
        c_cer = sample_tile(floor_b, fx[mf] + 1.0, fz[mf], 4.0)
        c_ais = sample_tile(floor_c, fx[mf], fz[mf], 4.0)
        is_nave = np.abs(fx[mf]) <= 4.0
        out[mf] = np.where(is_nave[:, None], c_cer, c_ais)

    # 2. Back Wall Z = 0
    t_bw = np.where(dz < -1e-5, -oz / np.where(dz < -1e-5, dz, -1.0), inf)
    bx, by = ox + t_bw * dx, oy + t_bw * dy
    mb = (t_bw > 0.05) & (t_bw < t_best) & (np.abs(bx) <= 8.05) & (by >= -0.05) & (by <= 14.0)
    if mb.any():
        t_best[mb] = t_bw[mb]
        surf_id[mb] = 1
        c_wa = sample_tile(wall_a, bx[mb] + 4.0, -by[mb], 4.0)
        c_wb = sample_tile(wall_b, bx[mb] + 4.0, -by[mb], 4.0)
        is_main = np.abs(bx[mb]) <= 5.2
        col = np.where(is_main[:, None], c_wa, c_wb)
        # Molded dado stone string-course band at Y in [0.95, 1.15] & window sill at Y in [3.30, 3.55]
        dado = (by[mb] >= 0.92) & (by[mb] <= 1.14)
        col[dado] = (col[dado].astype(np.float32) * 0.88).astype(np.uint8)
        # Gothic recessed lancet window opening on back wall (|x| <= 1.35, y in [3.55, 8.2] pointed top!)
        wx = np.abs(bx[mb])
        wy = by[mb]
        arch_w = np.where(wy < 6.4, 1.35, np.maximum(0.0, 1.35 * (1.0 - np.maximum(0.0, (wy - 6.4) / 2.2) ** 1.6)))
        in_win = (wy >= 3.55) & (wy <= 8.6) & (wx <= arch_w)
        win_frame = (wy >= 3.32) & (wy <= 8.85) & (wx <= arch_w + 0.24) & (~in_win)
        col[win_frame] = (col[win_frame].astype(np.float32) * 0.82).astype(np.uint8)
        # Deep quiet twilight stained-glass hint inside lancet (clean flat architectural anchor)
        col[in_win] = np.array([46, 36, 62], dtype=np.uint8)
        out[mb] = col

    # 3. Left & Right Side Walls (X = -8.0 & X = +8.0) -> Localized Weathered Wall B!
    for sid, wx_pos, sign_d in ((2, -8.0, -1.0), (3, 8.0, 1.0)):
        cond = (dx < -1e-5) if sign_d < 0 else (dx > 1e-5)
        t_sw = np.where(cond, (wx_pos - ox) / np.where(cond, dx, 1.0), inf)
        sy, sz = oy + t_sw * dy, oz + t_sw * dz
        ms = (t_sw > 0.05) & (t_sw < t_best) & (sy >= -0.05) & (sy <= 14.0) & (sz >= -0.05) & (sz <= 30.0)
        if ms.any():
            t_best[ms] = t_sw[ms]
            surf_id[ms] = sid
            out[ms] = sample_tile(wall_b, sz[ms], -sy[ms], 4.0)

    # 4. Ray-AABB helper for Dais steps, Pier Plinths, Pier Shafts, & Restrained Banners (Pure Unlit!)
    def intersect_box(bmin: tuple, bmax: tuple, bid: int, tex_fn):
        mn = np.array(bmin, dtype=np.float32)
        mx = np.array(bmax, dtype=np.float32)
        inv_dx = np.where(np.abs(dx) > 1e-6, 1.0 / np.where(np.abs(dx) > 1e-6, dx, 1.0), 1e9)
        inv_dy = np.where(np.abs(dy) > 1e-6, 1.0 / np.where(np.abs(dy) > 1e-6, dy, 1.0), 1e9)
        inv_dz = np.where(np.abs(dz) > 1e-6, 1.0 / np.where(np.abs(dz) > 1e-6, dz, 1.0), 1e9)
        t1x, t2x = (mn[0] - ox) * inv_dx, (mx[0] - ox) * inv_dx
        t1y, t2y = (mn[1] - oy) * inv_dy, (mx[1] - oy) * inv_dy
        t1z, t2z = (mn[2] - oz) * inv_dz, (mx[2] - oz) * inv_dz
        tmin = np.maximum(np.maximum(np.minimum(t1x, t2x), np.minimum(t1y, t2y)), np.minimum(t1z, t2z))
        tmax = np.minimum(np.minimum(np.maximum(t1x, t2x), np.maximum(t1y, t2y)), np.maximum(t1z, t2z))
        hit = (tmax >= np.maximum(tmin, 0.05)) & (tmin < t_best) & (tmin > 0.05)
        if not hit.any():
            return
        t_best[hit] = tmin[hit]
        surf_id[hit] = bid
        hx = ox + tmin[hit] * dx[hit]
        hy = oy + tmin[hit] * dy[hit]
        hz = oz + tmin[hit] * dz[hit]
        # Determine face orientation (0=X, 1=Y top, 2=Z)
        ex = np.minimum(np.abs(hx - mn[0]), np.abs(hx - mx[0]))
        ey = np.minimum(np.abs(hy - mn[1]), np.abs(hy - mx[1]))
        ez = np.minimum(np.abs(hz - mn[2]), np.abs(hz - mx[2]))
        face = np.argmin(np.stack([ex, ey, ez], axis=0), axis=0)
        out[hit] = tex_fn(hx, hy, hz, face)

    # Stepped Ceremonial Dais (2 broad steps at back sanctuary Z=0..2.8m)
    def dais_tex(hx, hy, hz, face):
        top = sample_tile(floor_b, hx + 1.0, hz, 4.0)
        side = (sample_tile(wall_a, hx + 4.0, -hy, 4.0).astype(np.float32) * 0.88).astype(np.uint8)
        return np.where((face == 1)[:, None], top, side)

    intersect_box((-4.4, 0.0, 0.0), (4.4, 0.22, 3.0), 10, dais_tex)
    intersect_box((-3.8, 0.22, 0.0), (3.8, 0.44, 2.35), 11, dais_tex)

    # 4 Gothic Nave Piers (Plinth + Shaft + Antique Brass Necking Collar + Deep-Purple Sanctuary Banner Anchor)
    pier_coords = [(-4.2, 4.5), (4.2, 4.5), (-4.2, 12.2), (4.2, 12.2)]
    for idx_p, (px_c, pz_c) in enumerate(pier_coords):
        def plinth_tex(hx, hy, hz, face, px0=px_c, pz0=pz_c):
            u = np.where(face == 0, hz - pz0, hx - px0)
            v = np.where(face == 1, hz - pz0, -hy)
            base = sample_tile(wall_a, u + 1.0, v, 4.0)
            # Subtle antique tarnished brass trim ring at top of plinth (4-pillar palette anchor!)
            brass_ring = (hy >= 0.78) & (hy <= 0.86)
            base[brass_ring] = np.array([138, 108, 62], dtype=np.uint8)
            return base

        def shaft_tex(hx, hy, hz, face, px0=px_c, pz0=pz_c):
            u = np.where(face == 0, hz - pz0, hx - px0)
            return sample_tile(wall_a, u + 2.0, -hy, 4.0)

        intersect_box((px_c - 0.62, 0.0, pz_c - 0.62), (px_c + 0.62, 0.88, pz_c + 0.62), 20 + idx_p * 3, plinth_tex)
        intersect_box((px_c - 0.44, 0.88, pz_c - 0.44), (px_c + 0.44, 12.0, pz_c + 0.44), 21 + idx_p * 3, shaft_tex)

        # Restrained deep royal-purple banner anchor on inner-facing pier sides (verifies 4-pillar color tetrad!)
        if pz_c < 8.0:
            def banner_tex(hx, hy, hz, face, px0=px_c):
                col = np.full((len(hx), 3), [74, 42, 92], dtype=np.uint8)  # solemn deep ecclesiastical purple
                # Restrained antique brass gold vertical border + cross motif
                lx = np.abs(hx - px0)
                gold = (lx > 0.28) | ((lx < 0.045) & (hy > 2.65) & (hy < 4.55)) | ((np.abs(hy - 3.95) < 0.045) & (lx < 0.20))
                col[gold] = np.array([154, 122, 68], dtype=np.uint8)
                return col
            intersect_box((px_c - 0.34, 2.35, pz_c + 0.45), (px_c + 0.34, 4.85, pz_c + 0.50), 22 + idx_p * 3, banner_tex)

    # 5. INDEPENDENT ARCHITECTURAL MOSS OVERLAY LAYER (Zero baked stone repetition — strict architectural moisture logic!)
    if enable_moss:
        hx_all = ox + t_best * dx
        hy_all = oy + t_best * dy
        hz_all = oz + t_best * dz

        # (A) Back Wall Z=0 (surf_id == 1): anchor EVERY colony to real moisture sources (sill, base, dado seam, damp corners!)
        m_bw = surf_id == 1
        #   - Subtle vertical damp moisture staining on stone directly beneath window sill & corner moss drips
        damp_sill = m_bw & (hx_all >= -1.55) & (hx_all <= -0.45) & (hy_all >= 0.45) & (hy_all <= 3.35)
        if damp_sill.any():
            # Soft stepped vertical water-runoff stain (8-16% stone darkening, zero harsh box)
            u_d = (hx_all[damp_sill] - (-1.00)) / 0.55
            v_d = (hy_all[damp_sill] - 0.45) / 2.90
            stain = np.clip(1.0 - u_d * u_d, 0.0, 1.0) * np.clip(v_d ** 0.7, 0.0, 1.0) * 0.16
            out[damp_sill] = np.clip(out[damp_sill].astype(np.float32) * (1.0 - stain[:, None]), 0, 255).astype(np.uint8)
        damp_corner = m_bw & (hx_all >= -7.90) & (hx_all <= -5.70) & (hy_all >= 0.0) & (hy_all <= 3.90)
        if damp_corner.any():
            u_c = (hx_all[damp_corner] - (-6.80)) / 1.10
            stain_c = np.clip(1.0 - u_c * u_c, 0.0, 1.0) * 0.14
            out[damp_corner] = np.clip(out[damp_corner].astype(np.float32) * (1.0 - stain_c[:, None]), 0, 255).astype(np.uint8)

        #   - Dramatic 2-3m vertical moisture-trail moss band descending directly from left corner of window sill!
        _blend_decal(out, m_bw, (hx_all - (-1.75)) / 1.50, 1.0 - (hy_all - 0.85) / 2.72, moss_map["moss_07_vertical_sill"]["rgba"])
        #   - Secondary vertical damp corner moss band in left weathered alcove (Wall B zone)
        _blend_decal(out, m_bw, (hx_all - (-7.75)) / 1.70, 1.0 - (hy_all - 0.35) / 3.25, moss_map["moss_08_vertical_corner"]["rgba"])
        #   - Medium branching colony anchored directly along right window sill corner & mortar edge (NEVER floating!)
        _blend_decal(out, m_bw, (hx_all - (0.85)) / 1.25, 1.0 - (hy_all - 2.65) / 1.05, moss_map["moss_02_clump_medium"]["rgba"])
        #   - Large wall-base moss mounds hugging floor/dais junction (1-2m)
        _blend_decal(out, m_bw, (hx_all - (-6.00)) / 2.30, 1.0 - (hy_all - 0.00) / 1.30, moss_map["moss_03_wall_base"]["rgba"])
        _blend_decal(out, m_bw, (hx_all - (4.50)) / 2.20, 1.0 - (hy_all - 0.00) / 1.25, moss_map["moss_03_wall_base"]["rgba"])
        #   - Large clump colony climbing organically out of the right wall-base / weathered Wall-B junction!
        _blend_decal(out, m_bw, (hx_all - (4.55)) / 1.65, 1.0 - (hy_all - 0.72) / 1.55, moss_map["moss_01_clump_large"]["rgba"])
        #   - Horizontal mortar-seam creeping moss runners anchored directly on dado ledge (Y=0.92-1.14) & dais seam (Y=0.44)!
        _blend_decal(out, m_bw, (hx_all - (-3.35)) / 1.65, 1.0 - (hy_all - 0.82) / 0.56, moss_map["moss_05_seam_horiz"]["rgba"])
        _blend_decal(out, m_bw, (hx_all - (1.85)) / 1.55, 1.0 - (hy_all - 0.36) / 0.52, moss_map["moss_05_seam_horiz"]["rgba"])
        _blend_decal(out, m_bw, (hx_all - (5.15)) / 1.15, 1.0 - (hy_all - 2.55) / 0.85, moss_map["moss_06_seam_corner"]["rgba"])

        # (B) Left Side Wall X=-8.0 (surf_id == 2): damp weathered side-aisle moss colonies!
        m_lw = surf_id == 2
        _blend_decal(out, m_lw, (hz_all - 1.50) / 2.30, 1.0 - (hy_all - 0.00) / 1.30, moss_map["moss_03_wall_base"]["rgba"])
        _blend_decal(out, m_lw, (hz_all - 5.20) / 1.75, 1.0 - (hy_all - 0.85) / 1.45, moss_map["moss_01_clump_large"]["rgba"])
        _blend_decal(out, m_lw, (hz_all - 9.40) / 1.60, 1.0 - (hy_all - 0.60) / 2.95, moss_map["moss_08_vertical_corner"]["rgba"])

        # (C) Pier Plinths (surf_id == 20, 23, 26, 29): strictly face-aligned plinth cushions (zero wrap smearing!)
        for idx_p, (px_c, pz_c) in enumerate(pier_coords):
            mp = surf_id == (20 + idx_p * 3)
            mp_front = mp & (np.abs(hz_all - (pz_c + 0.62)) < 0.02)
            mp_side = mp & (np.abs(np.abs(hx_all - px_c) - 0.62) < 0.02)
            _blend_decal(out, mp_front, (hx_all - (px_c - 0.62)) / 1.24, 1.0 - (hy_all - 0.00) / 0.82, moss_map["moss_04_pier_plinth"]["rgba"])
            _blend_decal(out, mp_side, (hz_all - (pz_c - 0.62)) / 1.24, 1.0 - (hy_all - 0.00) / 0.82, moss_map["moss_04_pier_plinth"]["rgba"])

        # (D) Horizontal Floor ONLY (surf_id == 0, NEVER vertical dais risers!): corner moss creeping at pier & wall bases!
        m_fl = surf_id == 0
        _blend_decal(out, m_fl, (hx_all - (-4.90)) / 1.25, (hz_all - 4.05) / 1.15, moss_map["moss_02_clump_medium"]["rgba"])
        _blend_decal(out, m_fl, (hx_all - (3.65)) / 1.15, (hz_all - 4.35) / 1.05, moss_map["moss_06_seam_corner"]["rgba"])
        _blend_decal(out, m_fl, (hx_all - (-7.95)) / 1.35, (hz_all - 2.00) / 1.85, moss_map["moss_05_seam_horiz"]["rgba"])
        # Creeping seam moss tucked right along the floor-to-step base corner (Z=3.02..3.52 on flat floor!)
        _blend_decal(out, m_fl, (hx_all - (-4.25)) / 1.25, (hz_all - 3.00) / 0.50, moss_map["moss_05_seam_horiz"]["rgba"])

    # Clean 1px hairline geometric plane-edge read ONLY (ZERO fake lighting or SSAO!)
    edge = np.zeros((out_h, out_w), dtype=bool)
    edge[:-1, :] |= surf_id[:-1, :] != surf_id[1:, :]
    edge[:, :-1] |= surf_id[:, :-1] != surf_id[:, 1:]
    out[edge] = (out[edge].astype(np.float32) * 0.58).astype(np.uint8)

    return Image.fromarray(out, "RGB")


def main() -> int:
    # 1. Build verified 5-part Gate Boards for the 3 targeted stone/floor refinements
    refined_specs = [
        ("v5_floor_B_v2_ceremonial", "FLOOR B v2 — REFINED MONUMENTAL CEREMONIAL PAVEMENT (4x4m @ 96 px/m)"),
        ("v5_wall_A_v2_sedimentary", "WALL A v2 — CALMED COOL-SLATE SEDIMENTARY MASONRY (4x4m @ 96 px/m)"),
        ("v5_floor_C_v2_slate", "FLOOR C v2 — RESTRAINED COOL IRON-SLATE BROAD FLAGSTONES (4x4m @ 96 px/m)"),
    ]
    for tid, title in refined_specs:
        res = build_gate_package(
            raw_png=RAW / f"{tid}_sunburst_raw.png",
            task_id=f"{tid}_sunburst",
            title=title,
            out_editable_dir=EDIT,
            out_review_dir=REV,
            target_px=384,
            palette_colors=32,
            flatten_strength=0.0,
            skip_seamless_thresh=16.0,
        )
        print(f"[REFINED GATE OK] {tid}: {res['gate_board_png']}")

    # 2. Build Before (v1) vs After (v2) Targeted Refinement Comparison Board
    comp_p = compose_v1_vs_v2_refinement_board(
        [
            ("FLOOR B", EDIT / "v5_floor_cand_B_ceremonial_sunburst_384_native_refined.png", EDIT / "v5_floor_B_v2_ceremonial_sunburst_384_native_refined.png"),
            ("WALL A", EDIT / "v5_wall_cand_A_sedimentary_sunburst_384_native_refined.png", EDIT / "v5_wall_A_v2_sedimentary_sunburst_384_native_refined.png"),
            ("FLOOR C", EDIT / "v5_floor_cand_C_blue_slate_sunburst_384_native_refined.png", EDIT / "v5_floor_C_v2_slate_sunburst_384_native_refined.png"),
        ],
        REV / "v5_wave2_refinements_v1_vs_v2_board.png",
    )
    print(f"[V1 VS V2 BOARD] {comp_p}")

    # 3. Extract 8 Moss Colonies + Clean Alpha Masks & Compose Moss Atlas Board
    moss_pkg = extract_moss_atlases()
    print(f"[MOSS ATLAS BOARD] {moss_pkg['board']}")

    # 4. Render Mid-Scale Architectural Sanctuary Assembly at 3 Mandatory Distances (ZERO PBR / ZERO POST!)
    wall_a_np = np.asarray(Image.open(EDIT / "v5_wall_A_v2_sedimentary_sunburst_384_native_refined.png").convert("RGB"))
    wall_b_np = np.asarray(Image.open(EDIT / "v5_wall_cand_B_abbey_chiseled_sunburst_384_native_refined.png").convert("RGB"))
    floor_b_np = np.asarray(Image.open(EDIT / "v5_floor_B_v2_ceremonial_sunburst_384_native_refined.png").convert("RGB"))
    floor_c_np = np.asarray(Image.open(EDIT / "v5_floor_C_v2_slate_sunburst_384_native_refined.png").convert("RGB"))

    shots = [
        ("close_4m", "1. CLOSE-UP (~4m): Pier Plinth, Floor B v2 Inlay, Wall A v2 & Moss Clusters", (-1.8, 2.0, 6.2), (-3.0, 1.15, 2.2), 40.0),
        ("gameplay_11m", "2. NORMAL HD-2D GAMEPLAY CAMERA (~11m): Wall A/B + Floor B/C + Moss + 4-Color Tetrad", (-0.8, 4.6, 12.2), (-0.6, 1.9, 1.0), 40.0),
        ("far_20m", "3. 20m FAR DISTANCE (~20m): Readability of Ceremonial Motifs, Moss Colonies & Zoning", (0.0, 5.6, 20.4), (0.0, 2.3, 0.5), 40.0),
    ]
    rendered = {}
    for sid, label, cpos, tgt, fov in shots:
        im_m = render_sanctuary_bay_assembly(wall_a_np, wall_b_np, floor_b_np, floor_c_np, moss_pkg["items"], cpos, tgt, fov, 900, 520, True)
        p_out = REV / f"v5_assembly_{sid}_pure_albedo.png"
        im_m.save(p_out, optimize=True)
        rendered[sid] = (im_m, label)

    # Also render a NO-MOSS version at Normal Gameplay (~11m) to prove moss environmental storytelling value!
    im_nomoss = render_sanctuary_bay_assembly(
        wall_a_np, wall_b_np, floor_b_np, floor_c_np, moss_pkg["items"], (-0.8, 4.6, 12.2), (-0.6, 1.9, 1.0), 40.0, 900, 520, False
    )
    im_nomoss.save(REV / "v5_assembly_gameplay_11m_no_moss.png", optimize=True)

    # Compose 2x2 Master 3-Distance Architectural Assembly Board
    f_title = load_font(21)
    f_sub = load_font(13)
    f_badge = load_font(13)
    gap = 14
    pw, ph = 900, 520
    hdr = 74
    W = pw * 2 + gap * 3
    H = hdr + ph * 2 + gap * 3
    aboard = Image.new("RGB", (W, H), (14, 13, 20))
    draw = ImageDraw.Draw(aboard, "RGBA")
    draw.text((gap, 12), "MID-SCALE ARCHITECTURAL ASSEMBLY — 3 DISTANCES (CLOSE / GAMEPLAY / 20m FAR) + MOSS OVERLAY LAYER", fill=(246, 232, 196), font=f_title)
    draw.text((gap, 42), "Wall A v2 (Main) + Wall B (Weathered Side Aisle) + Floor B v2 (Ceremonial Nave/Dais) + Floor C v2 (Side Aisle) + Independent Moss Decals | PURE ALBEDO — ZERO PBR / ZERO POST", fill=(182, 178, 202), font=f_sub)

    quads = [
        (rendered["close_4m"][0], rendered["close_4m"][1]),
        (rendered["gameplay_11m"][0], rendered["gameplay_11m"][1]),
        (im_nomoss, "2B. CONTROL (~11m WITHOUT MOSS OVERLAY) — Compare Color Architecture & Storytelling"),
        (rendered["far_20m"][0], rendered["far_20m"][1]),
    ]
    for idx, (qim, qlabel) in enumerate(quads):
        r, c = divmod(idx, 2)
        x = gap + c * (pw + gap)
        y = hdr + r * (ph + gap)
        aboard.paste(qim, (x, y))
        draw.rectangle([x, y, x + pw - 1, y + ph - 1], outline=(94, 88, 120, 255), width=2)
        draw_badge(draw, x + 10, y + 10, qlabel, f_badge)

    ab_path = REV / "v5_architectural_assembly_3_distances.png"
    aboard.save(ab_path, optimize=True)
    print(f"[3-DISTANCE ASSEMBLY BOARD] {ab_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
