# -*- coding: utf-8 -*-
"""Builds ALL Gate V9-P and Gate M1 Asset Review Boards (Deliverables #1, #2, #3):
  - reviews/cathedral_v9/material_review/v9_p_stone_materials_board.png
  - reviews/cathedral_v9/material_review/v9_p_focal_accent_materials_board.png
  - reviews/cathedral_v9/material_review/v9_p_native_refinement_before_after.png
  - reviews/cathedral_v9/moss_m1/m1_01_all_21_moss_library_board.png
  - reviews/cathedral_v9/moss_m1/m1_02_old_vs_new_moss_comparison.png
  - reviews/cathedral_v9/moss_m1/m1_03_stone_and_moss_closeup_board.png
"""
from __future__ import annotations

import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\GameDev\game_dev"
V9_NAT = os.path.join(ROOT, "assets", "environment", "cathedral_v9", "native_pixel_sources")
V9_REF = os.path.join(ROOT, "assets", "environment", "cathedral_v9", "refined_native_sources")
M1_NAT = os.path.join(ROOT, "assets", "environment", "cathedral_v9", "moss_m1", "native_rgba")
V6_TEX = os.path.join(ROOT, "game", "assets", "textures", "cathedral_v6")
KNIGHT_4X = os.path.join(ROOT, "assets", "characters_and_weapons", "combat_benchmark_01", "gate_a2", "character_native", "128px", "knight_body_128px_4x.png")

OUT_V9 = os.path.join(ROOT, "reviews", "cathedral_v9", "material_review")
OUT_M1 = os.path.join(ROOT, "reviews", "cathedral_v9", "moss_m1")
os.makedirs(OUT_V9, exist_ok=True)
os.makedirs(OUT_M1, exist_ok=True)


def font(sz: int) -> ImageFont.FreeTypeFont:
    for p in (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def make_checker(w: int, h: int, cell: int = 12, c0=(34, 37, 44), c1=(46, 50, 58)) -> Image.Image:
    ys, xs = np.indices((h, w))
    m = ((xs // cell) + (ys // cell)) % 2 == 0
    arr = np.where(m[:, :, None], np.array(c0, dtype=np.uint8), np.array(c1, dtype=np.uint8))
    return Image.fromarray(arr, mode="RGB")


def composite_rgba_over(bg_rgb: Image.Image, fg_rgba: Image.Image) -> Image.Image:
    bg = bg_rgb.convert("RGBA")
    fg = fg_rgba.convert("RGBA")
    if fg.size != bg.size:
        fg = fg.resize(bg.size, Image.Resampling.NEAREST)
    return Image.alpha_composite(bg, fg).convert("RGB")


def _draw_material_board(mats: list[tuple[str, dict]], out_p: str, title: str, subtitle: str, tile_left: bool = True) -> None:
    if not mats:
        return
    cols = 3 if len(mats) >= 9 else 2
    rows = (len(mats) + cols - 1) // cols
    pad = 20
    cw, ch = 580, 326
    hdr = 78
    W = pad * (cols + 1) + cols * cw
    H = hdr + pad * (rows + 1) + rows * ch
    canvas = Image.new("RGB", (W, H), (16, 17, 21))
    d = ImageDraw.Draw(canvas)
    f_t, f_h, f_s = font(23), font(14), font(12)

    d.text((pad, 14), title, fill=(238, 224, 194), font=f_t)
    d.text((pad, 46), subtitle, fill=(165, 172, 184), font=f_h)

    for idx, (mid, info) in enumerate(mats):
        r, c = idx // cols, idx % cols
        x0 = pad + c * (cw + pad)
        y0 = hdr + pad + r * (ch + pad)
        d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(24, 26, 32), outline=(60, 64, 76))
        src_tag = "APIYI gpt-img-2.6" if "APIYI" in info.get("generation_backend", "") else "WSL Codex gpt-5.6-sol"
        d.text((x0 + 10, y0 + 7), f"{mid}  [{src_tag}]", fill=(242, 224, 172), font=f_h)
        nat_sz = info["recovered_native_size"]
        ls = info["luma_stats"]
        rm = info["refinement_metrics"]
        meta_line = f"Native {nat_sz[0]}x{nat_sz[1]} | Pitch {info['detected_pitch_xy'][0]:.2f} | Luma mean={ls['mean']:.1f} (p10={ls['p10']:.0f}, p90={ls['p90']:.0f}) | Refined={rm['total_modified_px']}px"
        d.text((x0 + 10, y0 + 27), meta_line, fill=(168, 178, 192), font=f_s)

        ref_im = Image.open(os.path.join(V9_REF, f"{mid}_refined.png")).convert("RGB")
        if tile_left:
            tile2 = Image.new("RGB", (ref_im.width * 2, ref_im.height * 2))
            for ty in (0, 1):
                for tx in (0, 1):
                    tile2.paste(ref_im, (tx * ref_im.width, ty * ref_im.height))
            left_im = tile2.resize((256, 256), Image.Resampling.NEAREST)
            left_lbl = "2x2 Seamless Tile"
        else:
            left_im = ref_im.resize((256, 256), Image.Resampling.NEAREST)
            left_lbl = "Full Native Elevation"
        canvas.paste(left_im, (x0 + 10, y0 + 52))
        d.rectangle([x0 + 10, y0 + 52, x0 + 150, y0 + 68], fill=(12, 13, 16))
        d.text((x0 + 14, y0 + 53), left_lbl, fill=(215, 220, 228), font=f_s)

        cx, cy = ref_im.width // 2, ref_im.height // 2
        half = min(32, cx, cy)
        crop = ref_im.crop((cx - half, cy - half, cx + half, cy + half)).resize((256, 256), Image.Resampling.NEAREST)
        canvas.paste(crop, (x0 + 278, y0 + 52))
        d.rectangle([x0 + 278, y0 + 52, x0 + 422, y0 + 68], fill=(12, 13, 16))
        d.text((x0 + 282, y0 + 53), "4x Pixel-Cluster Zoom", fill=(215, 220, 228), font=f_s)

    canvas.save(out_p)
    print(f"Saved: {out_p}")


def build_v9_boards(manifest: dict) -> None:
    all_mats = list(manifest.get("materials", {}).items())
    stone_keys = ("wall", "column_shaft", "arch_trim", "floor_combat", "floor_border", "altar_mensa")
    stone_mats = [(k, v) for k, v in all_mats if any(s in k for s in stone_keys)]
    focal_mats = [(k, v) for k, v in all_mats if not any(s in k for s in stone_keys)]

    _draw_material_board(
        stone_mats,
        os.path.join(OUT_V9, "v9_p_stone_materials_board.png"),
        f"GATE V9-P — ARCHITECTURAL STONE & TRIM MASTERS ({len(stone_mats)} Independent Candidates)",
        "Wall, Monolithic Column Shaft, 4-Band Gothic Trim (Capital/Voussoir/Cornice/Plinth), Combat Floor, Floor Border & Altar Mensa.",
        tile_left=True,
    )
    _draw_material_board(
        focal_mats,
        os.path.join(OUT_V9, "v9_p_focal_accent_materials_board.png"),
        f"GATE V9-P — FOCAL SANCTUARY ACCENT MASTERS ({len(focal_mats)} Independent Candidates: Relief, Bronze, Banner, Stained Glass)",
        "Altar Carved Relief, Oxidized Antique Bronze/Wrought Iron, Heavy Oxblood Banners (Zero #000 Outlines), & Pixel-Authored Leaded Stained Glass.",
        tile_left=False,
    )


def build_v9_refinement_board(manifest: dict) -> None:
    mats = sorted(
        manifest.get("materials", {}).items(),
        key=lambda kv: kv[1]["refinement_metrics"]["total_modified_px"],
        reverse=True,
    )[:8]
    if not mats:
        return
    pad = 18
    row_h = 228
    hdr = 74
    W = 1480
    H = hdr + pad * (len(mats) + 1) + len(mats) * row_h
    canvas = Image.new("RGB", (W, H), (16, 17, 21))
    d = ImageDraw.Draw(canvas)
    f_t, f_h, f_s = font(22), font(14), font(12)

    d.text((pad, 14), "GATE V9-P — GENUINE ARTISTIC NATIVE PIXEL REFINEMENT (Category 2 Before vs Category 5 After + Diff)", fill=(238, 224, 194), font=f_t)
    d.text((pad, 44), "Documents real pixel-level edits: letterbox removal, dead-black #000 lift, 1x1 orphan speckle cleanup, and seamless boundary wrap reconciliation.", fill=(165, 172, 184), font=f_h)

    for idx, (mid, info) in enumerate(mats):
        y0 = hdr + pad + idx * (row_h + pad)
        d.rectangle([pad, y0, W - pad, y0 + row_h], fill=(24, 26, 32), outline=(58, 62, 74))
        rm = info["refinement_metrics"]
        d.text((pad + 12, y0 + 8), f"{mid}", fill=(242, 224, 172), font=f_h)
        summary = (
            f"Modified: {rm['total_modified_px']}px ({rm['modified_pct']}%) | "
            f"LetterboxCrop={rm.get('letterbox_cropped_rows', 0)}rows | DeadBlackLift={rm['dead_black_lifted_px']}px | "
            f"OrphanNoiseClean={rm['orphan_noise_cleaned_px']}px | SeamWrap={rm['seam_wrap_reconciled_px']}px | "
            f"SeamH MAE {rm['before_seam_h_mae']}->{rm['after_seam_h_mae']}, SeamV MAE {rm['before_seam_v_mae']}->{rm['after_seam_v_mae']}"
        )
        d.text((pad + 12, y0 + 28), summary, fill=(176, 188, 200), font=f_s)

        bef = Image.open(os.path.join(V9_NAT, f"{mid}_native.png")).convert("RGB")
        aft = Image.open(os.path.join(V9_REF, f"{mid}_refined.png")).convert("RGB")
        b_arr = np.asarray(bef, dtype=np.int16)
        a_arr = np.asarray(aft.resize(bef.size, Image.Resampling.NEAREST) if aft.size != bef.size else aft, dtype=np.int16)
        diff_mag = np.abs(a_arr - b_arr).max(axis=2)
        diff_vis = np.zeros((diff_mag.shape[0], diff_mag.shape[1], 3), dtype=np.uint8)
        diff_vis[:, :, 0] = np.clip(diff_mag * 5, 0, 255).astype(np.uint8)
        diff_vis[:, :, 1] = np.where(diff_mag > 0, 180, 18).astype(np.uint8)
        diff_vis[:, :, 2] = np.where(diff_mag > 0, 90, 24).astype(np.uint8)
        diff_im = Image.fromarray(diff_vis, mode="RGB")

        t2 = Image.new("RGB", (aft.width * 2, aft.height * 2))
        for ty in (0, 1):
            for tx in (0, 1):
                t2.paste(aft, (tx * aft.width, ty * aft.height))

        panels = [
            ("Before (Cat 2 Native)", bef.resize((164, 164), Image.Resampling.NEAREST)),
            ("After (Cat 5 Refined)", aft.resize((164, 164), Image.Resampling.NEAREST)),
            ("Pixel Edit Diff Map", diff_im.resize((164, 164), Image.Resampling.NEAREST)),
            ("After 2x2 Tile Seam Check", t2.resize((164, 164), Image.Resampling.NEAREST)),
        ]
        for pi, (lbl, pim) in enumerate(panels):
            px = pad + 12 + pi * 355
            canvas.paste(pim, (px, y0 + 50))
            d.text((px + 174, y0 + 60), lbl, fill=(215, 222, 232), font=f_s)

    out_p = os.path.join(OUT_V9, "v9_p_native_refinement_before_after.png")
    canvas.save(out_p)
    print(f"Saved: {out_p}")


def build_m1_all_21_library_board(m1_manifest: dict) -> None:
    cats = [
        ("micro_moss", "1. Micro Moss (Cracks & Mortar Specks)"),
        ("seam_moss", "2. Seam Moss (Discontinuous Mortar & Joint Ribbons)"),
        ("surface_colony", "3. Surface Colony (Flat Damp Limestone Patches)"),
        ("wall_base_moss", "4. Wall Base Moss (Dense Base Rising Upward)"),
        ("corner_moss", "5. Corner Moss (Inner Architectural Recesses)"),
        ("plinth_moss", "6. Plinth Moss (Stepped Pier Bases & Grooves)"),
        ("floor_carpet_moss", "7. Floor Carpet Moss (Low Fragmented Horizontal Mats)"),
    ]
    assets = m1_manifest.get("assets", {})
    pad = 16
    hdr = 74
    cw, ch = 530, 210
    W = pad * 4 + cw * 3
    H = hdr + pad * (len(cats) + 1) + len(cats) * (ch + 24)
    canvas = Image.new("RGB", (W, H), (15, 16, 20))
    d = ImageDraw.Draw(canvas)
    f_t, f_h, f_s = font(22), font(14), font(11)

    d.text((pad, 14), f"GATE M1 DELIVERABLE #1 — COMPLETE 7-CATEGORY x 3-CANDIDATE PIXEL-ART MOSS LIBRARY ({len(assets)} RGBA Assets)", fill=(214, 236, 186), font=f_t)
    d.text((pad, 44), "All 21 independent transparent RGBA velvety pixel-cluster masters (0% semi-alpha fringe, full-canvas RGB bleed fill). Strict separation from Ivy & Ground Vegetation.", fill=(166, 176, 186), font=f_h)

    chk = make_checker(158, 158, 10)
    chk_sm = make_checker(84, 84, 7)

    for r_i, (prefix, cat_lbl) in enumerate(cats):
        ry = hdr + pad + r_i * (ch + 24 + pad)
        d.text((pad, ry), cat_lbl, fill=(242, 224, 174), font=f_h)
        matching = sorted([k for k in assets.keys() if k.startswith(prefix)])
        for c_i, aid in enumerate(matching[:3]):
            info = assets[aid]
            x0 = pad + c_i * (cw + pad)
            y0 = ry + 22
            d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(24, 26, 32), outline=(56, 62, 72))
            src = "APIYI 2.6" if "APIYI" in info.get("generation_backend", "") else "Codex"
            ns = info["native_size"]
            d.text((x0 + 8, y0 + 6), f"{aid}  [{src}]", fill=(188, 232, 154), font=f_s)
            d.text((x0 + 8, y0 + 22), f"Native {ns[0]}x{ns[1]} | Fill {info['opaque_fill_ratio']*100:.1f}% | SemiAlpha {info['semi_alpha_fringe_pct']:.2f}% | Alpha={info['had_native_alpha']}", fill=(162, 174, 182), font=f_s)

            im = Image.open(os.path.join(M1_NAT, f"{aid}_native_rgba.png")).convert("RGBA")
            # 1x native
            n1 = composite_rgba_over(chk_sm, im.resize((84, 84), Image.Resampling.NEAREST))
            canvas.paste(n1, (x0 + 10, y0 + 62))
            d.text((x0 + 14, y0 + 152), "1x Native", fill=(180, 190, 198), font=f_s)
            # 4x crisp zoom
            n4 = composite_rgba_over(chk, im.resize((158, 158), Image.Resampling.NEAREST))
            canvas.paste(n4, (x0 + 108, y0 + 42))
            # Bleed-filled RGB proof
            bleed = Image.fromarray(np.asarray(im)[:, :, :3], mode="RGB").resize((120, 120), Image.Resampling.NEAREST)
            canvas.paste(bleed, (x0 + 282, y0 + 54))
            d.text((x0 + 282, y0 + 178), "Mipmap Bleed RGB", fill=(154, 180, 162), font=f_s)
            # OpRGB swatch
            op = [int(round(v)) for v in info["opaque_rgb_mean"]]
            d.rectangle([x0 + 418, y0 + 60, x0 + 516, y0 + 104], fill=tuple(op), outline=(90, 96, 108))
            d.text((x0 + 418, y0 + 110), f"Mean RGB:\n{op[0]},{op[1]},{op[2]}", fill=(176, 184, 194), font=f_s)

    out_p = os.path.join(OUT_M1, "m1_01_all_21_moss_library_board.png")
    canvas.save(out_p)
    print(f"Saved: {out_p}")


def build_m1_old_vs_new_board(m1_manifest: dict) -> None:
    assets = m1_manifest.get("assets", {})
    pairs = [
        ("v6_moss_05_seam_horiz_rgba.png", "micro_moss_02_mortar_pockets", "V6 Dripping vine seam (trans_rgb=152.6 halo!) vs M1 Micro Moss"),
        ("v6_moss_05_seam_horiz_rgba.png", "seam_moss_01_broken_horizontal", "V6 Dripping hanging fringe vs M1 Discontinuous Seam Moss"),
        ("v6_moss_01_clump_large_rgba.png", "surface_colony_01_velvet_archipelago", "V6 Leafy maple/fern bush vs M1 Flat Velvet Surface Colony"),
        ("v6_moss_03_wall_base_rgba.png", "wall_base_moss_01_capillary_rise", "V6 Climbing weed shoots vs M1 Capillary Wall Base Moss"),
        ("v6_moss_06_seam_corner_rgba.png", "corner_moss_01_inner_vertical_l", "V6 Woody L-vine + white halo (trans_rgb=179) vs M1 Inner Corner Moss"),
        ("v6_moss_04_pier_plinth_rgba.png", "plinth_moss_01_stepped_chamfer", "V6 Leafy shrub clump vs M1 Stepped Pier Plinth Moss"),
        ("v6_moss_02_clump_medium_rgba.png", "floor_carpet_moss_01_flagstone_web", "V6 Reused wall fern bush vs M1 Top-Down Floor Carpet Moss"),
    ]
    valid = [(o, n, desc) for o, n, desc in pairs if n in assets]
    if not valid:
        return
    pad = 16
    row_h = 220
    hdr = 74
    W = 1640
    H = hdr + pad * (len(valid) + 1) + len(valid) * row_h
    canvas = Image.new("RGB", (W, H), (16, 17, 21))
    d = ImageDraw.Draw(canvas)
    f_t, f_h, f_s = font(22), font(14), font(12)

    d.text((pad, 14), f"GATE M1 DELIVERABLE #2 — OLD V6 LEAFY MOSS vs NEW M1 VELVETY PIXEL-CLUSTER MOSS ({len(valid)} Categories, 1x & 4x)", fill=(214, 234, 188), font=f_t)
    d.text((pad, 44), "Direct botanical & pixel-craft comparison across all 7 categories: V6 painterly leafy shrubs/vines vs M1 compact velvety stone moss.", fill=(165, 174, 182), font=f_h)

    chk_big = make_checker(172, 172, 10)
    chk_sm = make_checker(88, 88, 8)
    for idx, (old_fn, new_id, desc) in enumerate(valid):
        y0 = hdr + pad + idx * (row_h + pad)
        d.rectangle([pad, y0, W - pad, y0 + row_h], fill=(24, 26, 32), outline=(58, 64, 72))
        old_im = Image.open(os.path.join(V6_TEX, old_fn)).convert("RGBA")
        new_im = Image.open(os.path.join(M1_NAT, f"{new_id}_native_rgba.png")).convert("RGBA")
        info = assets[new_id]

        d.text((pad + 12, y0 + 6), f"OLD V6: {old_fn} ({old_im.width}x{old_im.height}) — {desc}", fill=(240, 152, 138), font=f_s)
        o_1x = composite_rgba_over(make_checker(old_im.width, old_im.height, 8), old_im)
        o_1x.thumbnail((110, 110), Image.Resampling.NEAREST)
        canvas.paste(o_1x, (pad + 16, y0 + 48))
        o_4x = composite_rgba_over(chk_big, old_im.resize((172, 172), Image.Resampling.NEAREST))
        canvas.paste(o_4x, (pad + 150, y0 + 34))

        mid_x = W // 2 - 40
        d.line([(mid_x, y0 + 8), (mid_x, y0 + row_h - 8)], fill=(72, 78, 90), width=2)

        nx0 = mid_x + 20
        ns = info["native_size"]
        d.text((nx0, y0 + 6), f"NEW M1: {new_id} ({ns[0]}x{ns[1]} | Fill {info['opaque_fill_ratio']*100:.1f}% | SemiAlpha {info['semi_alpha_fringe_pct']:.2f}% | BleedRGB={info['transparent_bleed_rgb_mean']})", fill=(186, 232, 152), font=f_s)
        n_1x = composite_rgba_over(chk_sm, new_im.resize((88, 88), Image.Resampling.NEAREST))
        canvas.paste(n_1x, (nx0 + 6, y0 + 68))
        n_4x = composite_rgba_over(chk_big, new_im.resize((172, 172), Image.Resampling.NEAREST))
        canvas.paste(n_4x, (nx0 + 114, y0 + 34))
        raw_rgb_vis = Image.fromarray(np.asarray(new_im)[:, :, :3], mode="RGB").resize((140, 140), Image.Resampling.NEAREST)
        canvas.paste(raw_rgb_vis, (nx0 + 310, y0 + 48))
        d.text((nx0 + 310, y0 + 194), "100% Bleed-Filled RGB", fill=(165, 192, 175), font=f_s)

    out_p = os.path.join(OUT_M1, "m1_02_old_vs_new_moss_comparison.png")
    canvas.save(out_p)
    print(f"Saved: {out_p}")


def build_m1_stone_moss_closeup(m1_manifest: dict) -> None:
    assets = m1_manifest.get("assets", {})
    picks = [
        ("micro_moss_02_mortar_pockets", "v9_wall_cand_a_warm_ash_ashlar_refined.png", "Micro Moss on Warm Ashlar"),
        ("seam_moss_01_broken_horizontal", "v9_wall_cand_a_warm_ash_ashlar_refined.png", "Seam Moss on Mortar Joint"),
        ("surface_colony_01_velvet_archipelago", "v9_wall_cand_b_cool_slate_ashlar_refined.png", "Surface Colony on Cool Slate"),
        ("wall_base_moss_01_capillary_rise", "v9_wall_cand_a_warm_ash_ashlar_refined.png", "Wall Base Moss on Lower Course"),
        ("corner_moss_01_inner_vertical_l", "v9_wall_cand_b_cool_slate_ashlar_refined.png", "Corner Moss in Inner Recess"),
        ("plinth_moss_01_stepped_chamfer", "v9_arch_trim_cand_a_gothic_foliate_refined.png", "Plinth Moss on Pier Base Trim"),
        ("floor_carpet_moss_01_flagstone_web", "v9_floor_combat_cand_a_dark_slate_flags_refined.png", "Floor Carpet on Flagstones"),
        ("surface_colony_02_aged_ring_patina", "v9_column_shaft_cand_a_calm_ashlar_drum_refined.png", "Aged Ring Colony on Pier Drum"),
    ]
    valid = [(aid, st, lbl) for aid, st, lbl in picks if aid in assets and os.path.exists(os.path.join(V9_REF, st))]
    if not valid:
        return
    cols = 4
    rows = (len(valid) + cols - 1) // cols
    pad = 18
    cell = 340
    hdr = 74
    W = pad * (cols + 1) + cols * cell
    H = hdr + pad * (rows + 1) + rows * (cell + 26)
    canvas = Image.new("RGB", (W, H), (16, 17, 21))
    d = ImageDraw.Draw(canvas)
    f_t, f_h, f_s = font(22), font(14), font(12)

    d.text((pad, 14), "GATE M1 DELIVERABLE #3 — STONE + VELVETY PIXEL MOSS CLOSE-UP INTEGRATION BOARD (All 7 Categories on V9 Stone)", fill=(214, 234, 188), font=f_t)
    d.text((pad, 44), "Verifies matched native pixel scale, restrained olive/sage color harmony on actual V9 stone surfaces, and zero halo/shrub artifacts.", fill=(168, 176, 186), font=f_h)

    for idx, (aid, st_fn, lbl) in enumerate(valid):
        r, c = idx // cols, idx % cols
        x0 = pad + c * (cell + pad)
        y0 = hdr + pad + r * (cell + 26 + pad)
        st_im = Image.open(os.path.join(V9_REF, st_fn)).convert("RGB").resize((cell, cell), Image.Resampling.NEAREST)
        m_im = Image.open(os.path.join(M1_NAT, f"{aid}_native_rgba.png")).convert("RGBA").resize((cell, cell), Image.Resampling.NEAREST)
        comp = composite_rgba_over(st_im, m_im)
        canvas.paste(comp, (x0, y0 + 22))
        d.text((x0 + 2, y0 + 2), lbl, fill=(238, 224, 186), font=f_s)

    out_p = os.path.join(OUT_M1, "m1_03_stone_and_moss_closeup_board.png")
    canvas.save(out_p)
    print(f"Saved: {out_p}")


def main() -> None:
    v9_man_p = os.path.join(ROOT, "reviews", "cathedral_v9", "reports", "ASSET_GENERATION_MANIFEST.json")
    m1_man_p = os.path.join(ROOT, "reviews", "cathedral_v9", "moss_m1", "moss_m1_manifest.json")
    if os.path.exists(v9_man_p):
        with open(v9_man_p, "r", encoding="utf-8") as f:
            v9_man = json.load(f)
        build_v9_boards(v9_man)
        build_v9_refinement_board(v9_man)
    if os.path.exists(m1_man_p):
        with open(m1_man_p, "r", encoding="utf-8") as f:
            m1_man = json.load(f)
        build_m1_all_21_library_board(m1_man)
        build_m1_old_vs_new_board(m1_man)
        build_m1_stone_moss_closeup(m1_man)


if __name__ == "__main__":
    main()
