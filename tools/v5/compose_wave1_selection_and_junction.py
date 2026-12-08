#!/usr/bin/env python3
"""Compose Benchmark V5 Wave-1 Pure Albedo 6-Candidate Selection Board & Unlit L-Junction Matrix.

Strictly Pure Albedo Art Master Gate:
  - ZERO PBR channels (no normal/roughness/AO)
  - ZERO lighting, shadows, specular, fog, bloom, or DOF
  - Exact 4.0m x 4.0m physical scale @ 96 px/m (384x384 native grid) across all 6 candidates
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_art_master_gate_board import build_gate_package  # noqa: E402

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
RAW = ROOT / "art_sources/benchmark_v5/references/ai_art_masters"
EDIT = ROOT / "art_sources/benchmark_v5/editable_masters"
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


def render_unlit_L_junction(
    wall_rgb: np.ndarray,
    floor_rgb: np.ndarray,
    out_w: int = 560,
    out_h: int = 380,
    tile_m: float = 4.0,
) -> Image.Image:
    """Exact 3D elevated three-quarter-view HD-2D camera raycast onto an L-shaped interior corner.

    Geometry:
      - Horizontal Floor plane: Y = 0 (X >= 0, Z >= 0)
      - Back Vertical Wall:     Z = 0 (X >= 0, Y >= 0)
      - Left Return Wall:       X = 0 (Z >= 0, Y >= 0)
    Lighting:
      - STRICTLY 100% PURE UNLIT ALBEDO (zero lights, zero normal/roughness/AO, zero post-processing!).
      - Crisp 1px architectural crease line strictly along the exact plane intersections (Y=0/Z=0, X=0/Y=0, X=0/Z=0)
        so spatial boundaries stay legible without adding any artificial shading gradient.
    """
    # Elevated 3/4 HD-2D gameplay camera looking diagonally into the L-corner
    cam_pos = np.array([5.8, 4.4, 7.6], dtype=np.float32)
    target = np.array([2.2, 1.35, 1.6], dtype=np.float32)
    up_w = np.array([0.0, 1.0, 0.0], dtype=np.float32)

    fwd = target - cam_pos
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up_w)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)

    fov_y = np.deg2rad(38.0)
    tan_half_y = float(np.tan(fov_y * 0.5))
    aspect = float(out_w) / float(out_h)

    # Pixel-center NDC rays (nearest texel lookup -> preserves true pixel art!)
    xs = ((np.arange(out_w, dtype=np.float32) + 0.5) / out_w * 2.0 - 1.0) * aspect * tan_half_y
    ys = (1.0 - (np.arange(out_h, dtype=np.float32) + 0.5) / out_h * 2.0) * tan_half_y
    gx, gy = np.meshgrid(xs, ys)

    dx = fwd[0] + gx * right[0] + gy * up[0]
    dy = fwd[1] + gx * right[1] + gy * up[1]
    dz = fwd[2] + gx * right[2] + gy * up[2]
    inv_l = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz)
    dx *= inv_l
    dy *= inv_l
    dz *= inv_l

    ox, oy, oz = cam_pos

    # Intersect rays with the 3 infinite half-planes (Y=0 floor, Z=0 back wall, X=0 left wall)
    inf = np.float32(1e9)
    t_floor = np.where(dy < -1e-5, -oy / np.where(dy < -1e-5, dy, -1.0), inf)
    t_back = np.where(dz < -1e-5, -oz / np.where(dz < -1e-5, dz, -1.0), inf)
    t_left = np.where(dx < -1e-5, -ox / np.where(dx < -1e-5, dx, -1.0), inf)

    # Valid interior octant: x>=0, y>=0, z>=0
    fx, fz = ox + t_floor * dx, oz + t_floor * dz
    t_floor = np.where((t_floor > 0.01) & (fx >= -1e-4) & (fz >= -1e-4), t_floor, inf)

    bx, by = ox + t_back * dx, oy + t_back * dy
    t_back = np.where((t_back > 0.01) & (bx >= -1e-4) & (by >= -1e-4), t_back, inf)

    lz, ly = oz + t_left * dz, oy + t_left * dy
    t_left = np.where((t_left > 0.01) & (lz >= -1e-4) & (ly >= -1e-4), t_left, inf)

    # Nearest plane hit (0=floor, 1=back wall, 2=left wall)
    t_all = np.stack([t_floor, t_back, t_left], axis=0)
    plane_id = np.argmin(t_all, axis=0)
    t_hit = np.min(t_all, axis=0)

    hx = ox + t_hit * dx
    hy = oy + t_hit * dy
    hz = oz + t_hit * dz

    wh, ww, _ = wall_rgb.shape
    fh, fw, _ = floor_rgb.shape

    out = np.full((out_h, out_w, 3), 18, dtype=np.uint8)

    # 1. Floor UV: (hx / tile_m, hz / tile_m) — pure nearest lookup
    m_f = (plane_id == 0) & (t_hit < 1e6)
    if m_f.any():
        fu = np.floor((hx[m_f] / tile_m % 1.0) * fw).astype(np.int32) % fw
        fv = np.floor((hz[m_f] / tile_m % 1.0) * fh).astype(np.int32) % fh
        out[m_f] = floor_rgb[fv, fu]

    # 2. Back wall UV: (hx / tile_m, 1 - hy / tile_m)
    m_b = (plane_id == 1) & (t_hit < 1e6)
    if m_b.any():
        bu = np.floor((hx[m_b] / tile_m % 1.0) * ww).astype(np.int32) % ww
        bv = np.floor(((1.0 - (hy[m_b] / tile_m % 1.0)) % 1.0) * wh).astype(np.int32) % wh
        out[m_b] = wall_rgb[bv, bu]

    # 3. Left return wall UV: (hz / tile_m, 1 - hy / tile_m)
    m_l = (plane_id == 2) & (t_hit < 1e6)
    if m_l.any():
        lu = np.floor((hz[m_l] / tile_m % 1.0) * ww).astype(np.int32) % ww
        lv = np.floor(((1.0 - (hy[m_l] / tile_m % 1.0)) % 1.0) * wh).astype(np.int32) % wh
        out[m_l] = wall_rgb[lv, lu]

    # Hairline 1px geometric boundary mark ONLY where distinct orthogonal planes meet (NO shading!)
    edge = np.zeros((out_h, out_w), dtype=bool)
    edge[:-1, :] |= plane_id[:-1, :] != plane_id[1:, :]
    edge[:, :-1] |= plane_id[:, :-1] != plane_id[:, 1:]
    out[edge] = (out[edge].astype(np.float32) * 0.55).astype(np.uint8)

    return Image.fromarray(out, "RGB")


def compose_6_candidate_selection_board(walls: list[tuple[str, pathlib.Path]], floors: list[tuple[str, pathlib.Path]], out_png: pathlib.Path) -> pathlib.Path:
    f_title = load_font(22)
    f_sub = load_font(14)
    f_sec = load_font(16)
    f_badge = load_font(13)

    gap = 14
    cell = 384
    hdr = 74
    sec_h = 30
    pair_h = 260
    W = cell * 3 + gap * 4
    # Walls: 3 rows (1:1 native, 1m detail 4x, 5x5 tiling) + Floors: 3 rows + Flat Pairings: 2 rows of 3
    H = hdr + (sec_h + cell * 3 + gap * 4) * 2 + (sec_h + pair_h * 2 + gap * 3) + 12

    canvas = Image.new("RGB", (W, H), (14, 13, 20))
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw.text((gap, 12), "BENCHMARK V5 — ALL 6 CANDIDATES PURE ALBEDO SELECTION BOARD (4m x 4m @ 96 px/m)", fill=(246, 232, 196), font=f_title)
    draw.text((gap, 42), "Model: APIYI / gpt-image-2.6-sunburst (un-locked candidate) | Native 384x384, 1m Physical Zoom (4x NEAREST), 5x5 Tiling (20m), Direct Wall+Floor Pairings | ZERO PBR / ZERO POST", fill=(182, 178, 202), font=f_sub)

    y = hdr

    def paste_group(sec_label: str, items: list[tuple[str, pathlib.Path]], y_start: int) -> int:
        draw.text((gap, y_start + 4), sec_label, fill=(228, 210, 172), font=f_sec)
        yc = y_start + sec_h
        for col_i, (label, path_384) in enumerate(items):
            im = Image.open(path_384).convert("RGB")
            x = gap + col_i * (cell + gap)
            # Row 1: 1:1 Native 384x384
            canvas.paste(im, (x, yc))
            draw.rectangle([x, yc, x + cell - 1, yc + cell - 1], outline=(86, 80, 110, 255), width=2)
            draw_badge(draw, x + 8, yc + 8, f"{label} | 1:1 (4x4m)", f_badge)

            # Row 2: 1m x 1m Physical Detail Crop (96x96 -> 384x384 4x NEAREST)
            y2 = yc + cell + gap
            crop = im.crop((112, 112, 208, 208)).resize((cell, cell), Image.Resampling.NEAREST)
            canvas.paste(crop, (x, y2))
            draw.rectangle([x, y2, x + cell - 1, y2 + cell - 1], outline=(86, 80, 110, 255), width=2)
            draw_badge(draw, x + 8, y2 + 8, f"{label} | 1m DETAIL (4x NEAREST)", f_badge)

            # Row 3: 5x5 Seamless Tiling (20m x 20m)
            y3 = y2 + cell + gap
            t5 = Image.fromarray(np.tile(np.asarray(im), (5, 5, 1)), "RGB").resize((cell, cell), Image.Resampling.LANCZOS)
            canvas.paste(t5, (x, y3))
            draw.rectangle([x, y3, x + cell - 1, y3 + cell - 1], outline=(86, 80, 110, 255), width=2)
            draw_badge(draw, x + 8, y3 + 8, f"{label} | 5x5 TILING (20m)", f_badge)
        return yc + cell * 3 + gap * 3 + 8

    y = paste_group("A. VERTICAL STONE WALL CANDIDATES (WALL A / WALL B / WALL C v2 FROZEN BASELINE)", walls, y)
    y = paste_group("B. HORIZONTAL CATHEDRAL FLOOR CANDIDATES (FLOOR A v2 / FLOOR B PRIORITY / FLOOR C BLUE SLATE)", floors, y)

    # Section C: Direct Flat Side-by-Side Wall (top half) + Floor (bottom half) Pairings at 1:1 scale
    draw.text((gap, y + 4), "C. DIRECT 1:1 PHYSICAL SCALE WALL (TOP) + FLOOR (BOTTOM) FLAT COMBINATION SWATCHES", fill=(228, 210, 172), font=f_sec)
    yp = y + sec_h
    w_map = {k: Image.open(p).convert("RGB") for k, p in walls}
    f_map = {k: Image.open(p).convert("RGB") for k, p in floors}
    w_keys = [k for k, _ in walls]
    f_keys = [k for k, _ in floors]
    pairings = [
        (w_keys[2], f_keys[1]),  # Wall C v2 + Floor B
        (w_keys[0], f_keys[1]),  # Wall A + Floor B
        (w_keys[1], f_keys[1]),  # Wall B + Floor B
        (w_keys[2], f_keys[2]),  # Wall C v2 + Floor C
        (w_keys[0], f_keys[2]),  # Wall A + Floor C
        (w_keys[2], f_keys[0]),  # Wall C v2 + Floor A v2
    ]
    half_h = pair_h // 2
    for idx, (wk, fk) in enumerate(pairings):
        r, c = divmod(idx, 3)
        x = gap + c * (cell + gap)
        yy = yp + r * (pair_h + gap)
        # Take clean 384 x half_h band from bottom of wall & top of floor (exact 1:1 native pixels!)
        w_band = w_map[wk].crop((0, 384 - half_h, 384, 384))
        f_band = f_map[fk].crop((0, 0, 384, half_h))
        canvas.paste(w_band, (x, yy))
        canvas.paste(f_band, (x, yy + half_h))
        draw.line([(x, yy + half_h), (x + cell - 1, yy + half_h)], fill=(24, 22, 30, 255), width=2)
        draw.rectangle([x, yy, x + cell - 1, yy + pair_h - 1], outline=(104, 96, 130, 255), width=2)
        draw_badge(draw, x + 8, yy + 8, f"TOP: {wk}  /  BOT: {fk}", f_badge)

    canvas.save(out_png, optimize=True)
    return out_png


def compose_unlit_L_junction_matrix(walls: list[tuple[str, pathlib.Path]], floors: list[tuple[str, pathlib.Path]], out_png: pathlib.Path) -> pathlib.Path:
    f_title = load_font(22)
    f_sub = load_font(14)
    f_badge = load_font(13)

    gap = 14
    pw, ph = 520, 340
    hdr = 74
    W = pw * 3 + gap * 4
    H = hdr + ph * 3 + gap * 4
    canvas = Image.new("RGB", (W, H), (14, 13, 20))
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw.text((gap, 12), "PURE UNLIT L-SHAPED WALL-FLOOR JUNCTION MATRIX (3x3 ALL PAIRINGS) — ZERO PBR / ZERO LIGHTS / ZERO POST", fill=(246, 232, 196), font=f_title)
    draw.text((gap, 42), "Elevated 3/4 HD-2D Gameplay Camera (FOV 38 deg, exact 4m tile UV on Back Wall + Left Wall + Floor) | Evaluates Wall-vs-Floor Separation, Scale, Color Harmony & Readability", fill=(182, 178, 202), font=f_sub)

    w_arrs = [(k, np.asarray(Image.open(p).convert("RGB"))) for k, p in walls]
    f_arrs = [(k, np.asarray(Image.open(p).convert("RGB"))) for k, p in floors]

    for r_i, (wk, w_np) in enumerate(w_arrs):
        for c_i, (fk, f_np) in enumerate(f_arrs):
            x = gap + c_i * (pw + gap)
            y = hdr + r_i * (ph + gap)
            tile = render_unlit_L_junction(w_np, f_np, out_w=pw, out_h=ph, tile_m=4.0)
            canvas.paste(tile, (x, y))
            draw.rectangle([x, y, x + pw - 1, y + ph - 1], outline=(94, 88, 120, 255), width=2)
            draw_badge(draw, x + 8, y + 8, f"{wk}  +  {fk}  (PURE UNLIT)", f_badge)

    canvas.save(out_png, optimize=True)
    return out_png


def main() -> int:
    new_specs = [
        ("v5_floor_cand_B_ceremonial", "FLOOR B — CEREMONIAL CATHEDRAL PAVEMENT & GEOMETRIC FRAMING (4x4m @ 96 px/m)"),
        ("v5_wall_cand_A_sedimentary", "WALL A — FLAT HEAVY SEDIMENTARY LIMESTONE ASHLAR (4x4m @ 96 px/m)"),
        ("v5_wall_cand_B_abbey_chiseled", "WALL B — ANCIENT ABBEY HAND-CHISELED MASONRY (4x4m @ 96 px/m)"),
        ("v5_floor_cand_C_blue_slate", "FLOOR C — COOL BLUE-GREY METAMORPHIC SLATE (4x4m @ 96 px/m)"),
    ]
    built = {}
    for tid, title in new_specs:
        raw_p = RAW / f"{tid}_sunburst_raw.png"
        res = build_gate_package(
            raw_png=raw_p,
            task_id=f"{tid}_sunburst",
            title=title,
            out_editable_dir=EDIT,
            out_review_dir=REV,
            target_px=384,
            palette_colors=32,
            flatten_strength=0.0,
        )
        built[tid] = res
        print(f"[GATE OK] {tid}: board={res['gate_board_png']}")

    walls = [
        ("WALL A (Sedimentary)", EDIT / "v5_wall_cand_A_sedimentary_sunburst_384_native_refined.png"),
        ("WALL B (Abbey Chiseled)", EDIT / "v5_wall_cand_B_abbey_chiseled_sunburst_384_native_refined.png"),
        ("WALL C v2 (Baseline)", EDIT / "v5_wall_cand_C_v2_sunburst_384_native_refined.png"),
    ]
    floors = [
        ("FLOOR A v2 (Broad Flags)", EDIT / "v5_floor_cand_A_v2_sunburst_384_native_refined.png"),
        ("FLOOR B (Ceremonial)", EDIT / "v5_floor_cand_B_ceremonial_sunburst_384_native_refined.png"),
        ("FLOOR C (Blue Slate)", EDIT / "v5_floor_cand_C_blue_slate_sunburst_384_native_refined.png"),
    ]

    sel_p = compose_6_candidate_selection_board(walls, floors, REV / "v5_all_6_candidates_selection_board.png")
    junc_p = compose_unlit_L_junction_matrix(walls, floors, REV / "v5_unlit_L_junction_wall_floor_matrix.png")
    print(f"[SELECTION BOARD] {sel_p}")
    print(f"[L-JUNCTION MATRIX] {junc_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
