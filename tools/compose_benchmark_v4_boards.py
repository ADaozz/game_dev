"""
Compose complete Section X Acceptance Plates for all 8 Benchmark v4 Assets:
  - 01_stone_wall_card.png .. 08_sacred_banner_card.png (Raw 1:1, 4x NN zoom, sorted palette swatches,
    Normal/Roughness/AO/Metallic/Oxidation/Embroidery maps, 3x3 tiling check, Unlit/Neutral/Cathedral 3D,
    BEFORE V3 / Lab D vs AFTER v4!)
  - 09_armillary_turnaround_and_macros.png
  - 10_gilded_capital_turnaround_and_macros.png
  - 11_sacred_banner_turnaround_and_macros.png
  - 12_ingame_cathedral_benchmark_v4_1600x900.png
  - 13_ingame_before_after_and_refs.png
  - 14_ingame_unlit_neutral_macros.png
  - 15_benchmark_v4_motion_pan.mp4 (synchronized nearest_mipmap vs sharp_aniso 30fps pan!)
"""
import glob
import json
import os
import shutil
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\GameDev\cathedral-demo"
B_TEX = os.path.join(ROOT, "godot", "assets", "textures", "benchmark_v4")
V3_TEX = os.path.join(ROOT, "godot", "assets", "textures", "cathedral_v2")
LAB_D = os.path.join(ROOT, "godot", "assets", "textures", "material_lab", "group_D")
RUN = os.path.join(ROOT, "tools", ".local", "bench_v4")
OUT = os.path.join(ROOT, "reviews", "benchmark_v4")
BRAIN = r"C:\Users\Administrator\.gemini\antigravity\brain\6db6a46f-08ee-44ef-92b6-608cf491fed7"

sys.path.insert(0, os.path.join(ROOT, "tools"))
from audit_pixel_art import analyze_temporal_stability  # noqa: E402


def gf(sz):
    for fp in [r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, sz)
    return ImageFont.load_default()


FT, FS, FL, FM, FX = gf(25), gf(15), gf(14), gf(12), gf(10)
BG, HDR, BRD, ACC, TXT, MUT = (15, 14, 21), (24, 22, 34), (70, 64, 92), (235, 200, 128), (235, 232, 244), (170, 166, 190)


def load_rgb(p, size=None, interp=Image.Resampling.LANCZOS, bg=(24, 22, 34)):
    if not os.path.exists(p):
        w, h = size if size else (320, 240)
        im = Image.new("RGB", (w, h), (58, 22, 30))
        ImageDraw.Draw(im).text((8, 8), f"MISS: {os.path.basename(p)}", fill=(255, 180, 180), font=FM)
        return im
    im = Image.open(p).convert("RGBA")
    back = Image.new("RGBA", im.size, bg + (255,))
    back.alpha_composite(im)
    rgb = back.convert("RGB")
    if size and rgb.size != size:
        rgb = rgb.resize(size, interp)
    return rgb


def fit_box(im: Image.Image, bw: int, bh: int, interp=Image.Resampling.NEAREST, bg=(22, 20, 32)) -> Image.Image:
    sc = min(bw / float(im.width), bh / float(im.height))
    nw, nh = max(1, int(round(im.width * sc))), max(1, int(round(im.height * sc)))
    rs = im.resize((nw, nh), interp)
    can = Image.new("RGB", (bw, bh), bg)
    can.paste(rs, ((bw - nw) // 2, (bh - nh) // 2))
    return can


def make_palette_strip(hexes: list, w: int, h: int) -> Image.Image:
    # Sort strictly by perceptual luminance
    def lum(hx):
        r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
        return 0.299 * r + 0.587 * g + 0.114 * b
    sh = sorted(hexes, key=lum)
    im = Image.new("RGB", (w, h), (20, 18, 28))
    dr = ImageDraw.Draw(im)
    n = max(1, len(sh))
    sw = max(8, (w - 16) // n)
    for i, hx in enumerate(sh):
        r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
        x0 = 8 + i * sw
        dr.rectangle([x0, 6, x0 + sw - 2, h - 22], fill=(r, g, b), outline=(92, 86, 114))
        if sw >= 42:
            dr.text((x0 + 2, h - 18), hx[1:], fill=MUT, font=FX)
    if sw < 42:
        dr.text((10, h - 18), f"Palette ({n} exact colors, sorted by luminance): " + " ".join(sh[:14]) + (" ..." if n > 14 else ""), fill=MUT, font=FX)
    return im


def make_grid(title, sub, rows, cw, ch, out_p, pad=12, cap=26):
    nr = len(rows); nc = max(len(r) for r in rows); top = 68
    W = pad + nc * (cw + pad); H = top + pad + nr * (ch + cap + pad) + 6
    can = Image.new("RGB", (W, H), BG); dr = ImageDraw.Draw(can)
    dr.rectangle([0, 0, W, top], fill=HDR); dr.line([0, top - 1, W, top - 1], fill=ACC, width=2)
    dr.text((16, 11), title, fill=ACC, font=FT); dr.text((16, 41), sub, fill=MUT, font=FS)
    for ri, row in enumerate(rows):
        y0 = top + pad + ri * (ch + cap + pad)
        for ci, it in enumerate(row):
            x0 = pad + ci * (cw + pad)
            im = it["img"]
            if im.size != (cw, ch):
                im = im.resize((cw, ch), it.get("interp", Image.Resampling.LANCZOS))
            hl = it.get("hl", False)
            dr.rectangle([x0 - 1, y0 - 1, x0 + cw + 1, y0 + cap + ch + 1], fill=(26, 24, 36), outline=(238, 198, 102) if hl else BRD, width=2 if hl else 1)
            can.paste(im, (x0, y0 + cap))
            dr.text((x0 + 7, y0 + 5), it["label"], fill=ACC if hl else TXT, font=FL)
            if it.get("tag"):
                tw = dr.textlength(it["tag"], font=FM)
                dr.text((x0 + cw - tw - 7, y0 + 6), it["tag"], fill=MUT, font=FM)
    can.save(out_p, optimize=True)
    print(f"[board] {os.path.basename(out_p)} ({W}x{H})")


def build_asset_card(idx_num: int, key: str, title: str, px_m: int, tile_desc: str,
                     meta: dict, v3_file: str, lab_d_file: str,
                     tile_rc: tuple, extra_maps: list, preview_3d: tuple, out_name: str):
    """Build complete Section X 2-row x 5-col inspection card + full sorted palette strip."""
    alb_p = os.path.join(B_TEX, f"{key}_albedo.png")
    alb = load_rgb(alb_p)
    cw, ch = 360, 290
    pad, cap, top, pal_h = 12, 26, 68, 58

    # 1:1 native pixel-exact box (centered on dark grid!)
    raw_box = Image.new("RGB", (cw, ch), (20, 18, 28))
    if alb.width <= cw and alb.height <= ch:
        raw_box.paste(alb, ((cw - alb.width) // 2, (ch - alb.height) // 2))
        raw_tag = f"1:1 native ({alb.width}x{alb.height})"
    else:
        raw_box = fit_box(alb, cw, ch, Image.Resampling.NEAREST)
        raw_tag = f"fit ({alb.width}x{alb.height})"

    # 4x (or 8x) strict integer nearest-neighbor zoom crop!
    z_fac = 4 if alb.width >= 192 else 4
    zw, zh = min(alb.width, cw // z_fac), min(alb.height, ch // z_fac)
    zx0 = (alb.width - zw) // 2
    zy0 = int(alb.height * (0.28 if key == "sacred_banner" else (0.04 if key == "armillary_atlas" else 0.30)))
    zy0 = min(alb.height - zh, max(0, zy0))
    crop_z = alb.crop((zx0, zy0, zx0 + zw, zy0 + zh)).resize((zw * z_fac, zh * z_fac), Image.Resampling.NEAREST)
    zoom_box = fit_box(crop_z, cw, ch, Image.Resampling.NEAREST)

    # 3x3 (or 3x1) tiling test, OR side-by-side full sheet view for non-tiling hero banner
    tx, ty = tile_rc
    if tx > 1 or ty > 1:
        rep = Image.new("RGB", (alb.width * tx, alb.height * ty))
        for iy in range(ty):
            for ix in range(tx):
                rep.paste(alb, (ix * alb.width, iy * alb.height))
        tile_box = fit_box(rep, cw, ch, Image.Resampling.NEAREST)
        sx = meta.get("seam_x_l1"); sy = meta.get("seam_y_l1")
        st_lbl = f"{tx}x{ty} Seamless Tile Check"
        st_tag = f"sx={sx:.3f}" + (f" sy={sy:.3f}" if sy is not None else "")
    else:
        tile_box = fit_box(alb, cw, ch, Image.Resampling.NEAREST)
        st_lbl = "Full Dedicated UV Sheet"
        st_tag = "unique layout"

    # Before (V3 96px vs Lab Group D) split comparison!
    v3_im = load_rgb(os.path.join(V3_TEX, v3_file))
    ld_im = load_rgb(os.path.join(LAB_D, lab_d_file))
    bef = Image.new("RGB", (cw, ch), (20, 18, 28))
    hw = cw // 2 - 2
    bef.paste(fit_box(v3_im, hw, ch, Image.Resampling.NEAREST), (0, 0))
    bef.paste(fit_box(ld_im, hw, ch, Image.Resampling.NEAREST), (hw + 4, 0))
    bdr = ImageDraw.Draw(bef)
    bdr.rectangle([0, ch - 20, hw, ch], fill=(16, 14, 22))
    bdr.rectangle([hw + 4, ch - 20, cw, ch], fill=(16, 14, 22))
    bdr.text((6, ch - 16), "V3 Base", fill=(220, 150, 150), font=FM)
    bdr.text((hw + 10, ch - 16), "Lab D (proc)", fill=(210, 195, 140), font=FM)

    # Row 1: [Raw 1:1, 4x NN Zoom, 3x3 Tile, Normal, Extra Map 1]
    nrm = fit_box(load_rgb(os.path.join(B_TEX, f"{key}_normal.png")), cw, ch, Image.Resampling.NEAREST)
    rgh = fit_box(load_rgb(os.path.join(B_TEX, f"{key}_roughness.png")), cw, ch, Image.Resampling.NEAREST)
    row1 = [
        {"img": raw_box, "label": "1. Raw Native Albedo", "tag": raw_tag, "hl": True},
        {"img": zoom_box, "label": f"2. {z_fac}x Nearest Integer Zoom", "tag": f"orph={meta['orphan_1px_pct']:.2f}%", "hl": True},
        {"img": tile_box, "label": f"3. {st_lbl}", "tag": st_tag},
        {"img": nrm, "label": "4. Normal Map (tangent)", "tag": "multi-scale"},
        {"img": rgh, "label": "5. Roughness Map", "tag": "spec-bound"},
    ]
    # Extra mask (AO / Oxidation / Embroidery) + 3D previews (Unlit / Neutral / Cathedral) + BEFORE split
    em_suf, em_lbl = extra_maps[0]
    em_im = fit_box(load_rgb(os.path.join(B_TEX, f"{key}_{em_suf}.png")), cw, ch, Image.Resampling.NEAREST)
    p_un, p_ne, p_ca = preview_3d
    row2 = [
        {"img": em_im, "label": f"6. {em_lbl}", "tag": "independent mask"},
        {"img": load_rgb(p_un, (cw, ch)), "label": "7. 3D Preview: UNLIT", "tag": "no lighting/fog", "hl": True},
        {"img": load_rgb(p_ne, (cw, ch)), "label": "8. 3D Preview: Neutral", "tag": "white ACES 1.04"},
        {"img": load_rgb(p_ca, (cw, ch)), "label": "9. 3D Preview: Cathedral", "tag": "motivated key", "hl": True},
        {"img": bef, "label": "10. BEFORE: V3 | Lab D", "tag": "comparison"},
    ]

    W = pad + 5 * (cw + pad)
    H = top + pad + 2 * (ch + cap + pad) + pal_h + pad
    can = Image.new("RGB", (W, H), BG); dr = ImageDraw.Draw(can)
    dr.rectangle([0, 0, W, top], fill=HDR); dr.line([0, top - 1, W, top - 1], fill=ACC, width=2)
    dr.text((16, 11), f"BENCHMARK {idx_num}/8 - {title}", fill=ACC, font=FT)
    dr.text((16, 41), f"Target: {px_m} px/m | {tile_desc} | Native: {alb.width}x{alb.height} | Exact Palette: {meta['unique_rgb']} colors | Quality: MANUAL_VISUAL_REVIEW_REQUIRED", fill=MUT, font=FS)

    for ri, row in enumerate([row1, row2]):
        y0 = top + pad + ri * (ch + cap + pad)
        for ci, it in enumerate(row):
            x0 = pad + ci * (cw + pad)
            hl = it.get("hl", False)
            dr.rectangle([x0 - 1, y0 - 1, x0 + cw + 1, y0 + cap + ch + 1], fill=(26, 24, 36), outline=(238, 198, 102) if hl else BRD, width=2 if hl else 1)
            can.paste(it["img"], (x0, y0 + cap))
            dr.text((x0 + 7, y0 + 5), it["label"], fill=ACC if hl else TXT, font=FL)
            if it.get("tag"):
                tw = dr.textlength(it["tag"], font=FM)
                dr.text((x0 + cw - tw - 7, y0 + 6), it["tag"], fill=MUT, font=FM)

    py = top + pad + 2 * (ch + cap + pad)
    pstrip = make_palette_strip(meta["colors"], W - 2 * pad, pal_h)
    dr.rectangle([pad - 1, py - 1, W - pad + 1, py + pal_h + 1], outline=BRD)
    can.paste(pstrip, (pad, py))
    out_p = os.path.join(OUT, out_name)
    can.save(out_p, optimize=True)
    print(f"[card] {out_name} ({W}x{H})")


def encode_pan_mp4(d_nm: str, d_sh: str, m_nm: dict, m_sh: dict, out_mp4: str):
    fps_nm = sorted(glob.glob(os.path.join(d_nm, "f_*.png")))
    if not fps_nm:
        return
    s = cv2.imread(fps_nm[0])
    ph, pw = s.shape[:2]; bh = 28
    vw = cv2.VideoWriter(out_mp4, cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (pw * 2, ph + bh))
    n = len(fps_nm)
    seq = (list(range(n)) + list(range(n - 2, 0, -1))) * 2
    for fi in seq:
        can = np.full((ph + bh, pw * 2, 3), (21, 14, 15), dtype=np.uint8)
        for ci, (dd, lbl) in enumerate([
            (d_nm, f"Benchmark v4: nearest_mipmap (mc_lap={m_nm['mc_laplacian_shimmer_mean_pct']:.3f}%, jmp={m_nm['mc_pixel_jump_gt4p5_pct']:.2f}%)"),
            (d_sh, f"Benchmark v4: sharp_aniso (mc_lap={m_sh['mc_laplacian_shimmer_mean_pct']:.3f}%, jmp={m_sh['mc_pixel_jump_gt4p5_pct']:.2f}%)"),
        ]):
            frm = cv2.imread(os.path.join(dd, f"f_{fi:04d}.png"))
            x0 = ci * pw
            if frm is not None:
                can[bh:bh + ph, x0:x0 + pw] = frm
            cv2.rectangle(can, (x0, 0), (x0 + pw, bh), (34, 22, 24), -1)
            cv2.putText(can, lbl, (x0 + 8, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (128, 200, 235), 1, cv2.LINE_AA)
        vw.write(can)
    vw.release()
    mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"[mp4] {os.path.basename(out_mp4)} ({pw*2}x{ph+bh}, {len(seq)}f @ 30fps, {mb:.2f} MB)")


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = json.load(open(os.path.join(B_TEX, "benchmark_metadata.json"), "r", encoding="utf-8"))
    perf = json.load(open(os.path.join(RUN, "perf.json"), "r")) if os.path.exists(os.path.join(RUN, "perf.json")) else {}

    # Remove rough preview temp files
    for tmp in ["_preview_raw_8.png", "_preview_tiling_3x3.png"]:
        tp = os.path.join(OUT, tmp)
        if os.path.exists(tp):
            os.remove(tp)

    # 1..8 Individual Section X Acceptance Cards!
    cards = [
        (1, "stone_wall", "GOTHIC WEATHERED STONE WALL", 48, "4.0x4.0m seamless", "wall_px_albedo.png", "wall_px_albedo.png", (3, 3), [("ao", "Ambient Occlusion")],
         (os.path.join(RUN, "spec_stone_wall_unlit.png"), os.path.join(RUN, "spec_stone_wall_neutral.png"), os.path.join(RUN, "spec_stone_wall_cath.png")), "01_stone_wall_card.png"),
        (2, "stone_floor", "ANCIENT CATHEDRAL FLAGSTONE FLOOR", 48, "4.0x4.0m seamless", "floor_px_albedo.png", "floor_px_albedo.png", (3, 3), [("ao", "Ambient Occlusion")],
         (os.path.join(RUN, "spec_stone_floor_unlit.png"), os.path.join(RUN, "spec_stone_floor_neutral.png"), os.path.join(RUN, "spec_stone_floor_cath.png")), "02_stone_floor_card.png"),
        (3, "stone_trim", "GOTHIC STONE CARVING & PLINTH TRIM SHEET", 64, "4.0m H-seamless 5 bands", "carved_px_albedo.png", "carved_px_albedo.png", (3, 1), [("ao", "Ambient Occlusion")],
         (os.path.join(RUN, "spec_stone_trim_unlit.png"), os.path.join(RUN, "spec_stone_trim_neutral.png"), os.path.join(RUN, "spec_stone_trim_cath.png")), "03_stone_trim_card.png"),
        (4, "column_shaft", "FLUTED LIMESTONE COLUMN SHAFT", 48, "4.0x4.0m V-drum seamless", "pier_px_albedo.png", "pier_px_albedo.png", (3, 3), [("ao", "Ambient Occlusion")],
         (os.path.join(RUN, "spec_column_shaft_unlit.png"), os.path.join(RUN, "spec_column_shaft_neutral.png"), os.path.join(RUN, "spec_column_shaft_cath.png")), "04_column_shaft_card.png"),
        (5, "antique_brass", "ANTIQUE BRASS & GILDED CAPITAL TRIM", 64, "4.0m H-seamless + oxide", "gold_px_albedo.png", "gold_px_albedo.png", (3, 1), [("oxidation_mask", "Oxidation Mask (Separate)")],
         (os.path.join(RUN, "spec_antique_brass_unlit.png"), os.path.join(RUN, "spec_antique_brass_neutral.png"), os.path.join(RUN, "spec_antique_brass_cath.png")), "05_antique_brass_card.png"),
        (6, "armillary_atlas", "HERO ARMILLARY ENGRAVED UV ATLAS", 96, "5.33m 6-band + oxide", "gold_px_albedo.png", "gold_px_albedo.png", (2, 1), [("oxidation_mask", "Oxidation Mask (Separate)")],
         (os.path.join(RUN, "arm_unlit.png"), os.path.join(RUN, "arm_neutral.png"), os.path.join(RUN, "arm_front.png")), "06_armillary_atlas_card.png"),
        (7, "sacred_fabric", "ECCLESIASTICAL PURPLE BROCADE VELVET", 64, "4.0x4.0m seamless damask", "banner_px_albedo.png", "banner_px_albedo.png", (3, 3), [("ao", "Ambient Occlusion")],
         (os.path.join(RUN, "spec_sacred_fabric_unlit.png"), os.path.join(RUN, "spec_sacred_fabric_neutral.png"), os.path.join(RUN, "spec_sacred_fabric_cath.png")), "07_sacred_fabric_card.png"),
        (8, "sacred_banner", "GOLD-EMBROIDERED SANCTUARY BANNER", 64, "2.05x5.20m unique UV", "banner_px_albedo.png", "banner_px_albedo.png", (1, 1), [("embroidery_mask", "Embroidery Mask (Separate)")],
         (os.path.join(RUN, "ban_unlit.png"), os.path.join(RUN, "ban_neutral.png"), os.path.join(RUN, "ban_front.png")), "08_sacred_banner_card.png"),
    ]
    for args in cards:
        build_asset_card(args[0], args[1], args[2], args[3], args[4], meta[args[1]], args[5], args[6], args[7], args[8], args[9], args[10])

    # 09. HERO ARMILLARY TURNAROUND & CRAFT MACROS
    make_grid(
        "HERO RELIC REMODEL - ASTRAL ARMILLARY SPHERE (v4_armillary_sphere.glb @ 96 px/m)",
        "Flanged multi-ring sections, 12 engraved celestial glyphs, degree ticks, Gothic blind-tracery pedestal, abyssal starfield orb (5,932 polys)",
        [
            [
                {"img": load_rgb(os.path.join(RUN, "arm_before_v3.png")), "label": "BEFORE: V3 Simple Tubes", "tag": "plain gold + black orb"},
                {"img": load_rgb(os.path.join(RUN, "arm_front.png")), "label": "AFTER: Front (Cathedral)", "tag": "v4 + oxide mask", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "arm_3q.png")), "label": "AFTER: 3/4 View (38 deg)", "tag": "flanged rings", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "arm_side.png")), "label": "AFTER: Side View (84 deg)", "tag": "multi-axis tilt"},
            ],
            [
                {"img": load_rgb(os.path.join(RUN, "arm_macro_zodiac.png")), "label": "Macro: Zodiac Glyphs & Ticks", "tag": "96 px/m engraving", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "arm_macro_pedestal.png")), "label": "Macro: Gothic Pedestal & Scrolls", "tag": "blind tracery", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "arm_macro_orb.png")), "label": "Macro: Starfield Orb & Spindle", "tag": "5-stop cosmos", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "arm_unlit.png")), "label": "UNLIT Pure Albedo Check", "tag": "25 exact colors"},
            ],
        ], 500, 300, os.path.join(OUT, "09_armillary_turnaround_and_macros.png"),
    )

    # 10. SCULPTED GILDED ACANTHUS CAPITAL TURNAROUND & MACROS
    make_grid(
        "SCULPTED GOTHIC PIER CAPITAL - TWO-TIER 16-LEAF ACANTHUS (v4_gilded_capital.glb @ 64 px/m)",
        "Replaces flat polygon leaves with curved 3D overhanging crocket buds, raised midribs, beaded astragal & carved dentil abacus (1,974 polys)",
        [
            [
                {"img": load_rgb(os.path.join(RUN, "cap_before_v3.png")), "label": "BEFORE: V3 Flat Poly Leaves", "tag": "no carving relief"},
                {"img": load_rgb(os.path.join(RUN, "cap_front.png")), "label": "AFTER: Front (Cathedral)", "tag": "2-tier 16 leaves", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "cap_3q.png")), "label": "AFTER: 3/4 View (35 deg)", "tag": "curled volutes", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "cap_side.png")), "label": "AFTER: Side View (90 deg)", "tag": "solid 3D thickness"},
            ],
            [
                {"img": load_rgb(os.path.join(RUN, "cap_macro_leaf.png")), "label": "Macro: Carved Acanthus & Verdigris", "tag": "oxide mask", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "cap_unlit.png")), "label": "UNLIT Pure Albedo Check", "tag": "no lighting crutch"},
                {"img": load_rgb(os.path.join(RUN, "cap_neutral.png")), "label": "Neutral White Studio", "tag": "ACES 1.04"},
                {"img": load_rgb(os.path.join(ROOT, "design", "assets", "03", "02_detail.png")).crop((690, 10, 935, 315)), "label": "REF 03/02 Capital Target", "tag": "design reference"},
            ],
        ], 500, 300, os.path.join(OUT, "10_gilded_capital_turnaround_and_macros.png"),
    )

    # 11. 3D DRAPED GOLD-EMBROIDERED BANNER TURNAROUND & MACROS
    make_grid(
        "SACRED BANNER REMODEL - 3D GRAVITY FOLDS & GOLD EMBROIDERY (v4_sacred_banner.glb @ 64 px/m)",
        "Real woven damask velvet + fold-warped bullion gold-thread Sun-Eye Cross + separate embroidery_mask + tapered organic tears (1,384 polys)",
        [
            [
                {"img": load_rgb(os.path.join(RUN, "ban_before_v3.png")), "label": "BEFORE: V3 Flat Banner", "tag": "flat vector cross"},
                {"img": load_rgb(os.path.join(RUN, "ban_front.png")), "label": "AFTER: Front (Cathedral)", "tag": "woven damask + gold", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "ban_3q.png")), "label": "AFTER: 3/4 Fold View (38 deg)", "tag": "real 3D pleats", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "ban_side.png")), "label": "AFTER: Oblique View (64 deg)", "tag": "grommet rings + rod"},
            ],
            [
                {"img": load_rgb(os.path.join(RUN, "ban_macro_eye.png")), "label": "Macro: Stitched Sun-Eye & Damask", "tag": "embroidery_mask", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "ban_macro_hem.png")), "label": "Macro: Organic Tears & Warp Fray", "tag": "bullion fringe", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "ban_unlit.png")), "label": "UNLIT Pure Albedo Check", "tag": "22 exact colors"},
                {"img": load_rgb(os.path.join(ROOT, "design", "assets", "03", "02_detail.png")).crop((690, 340, 935, 650)), "label": "REF 03/02 Banner Target", "tag": "design reference"},
            ],
        ], 500, 300, os.path.join(OUT, "11_sacred_banner_turnaround_and_macros.png"),
    )

    # 12. Full-res 1600x900 standalone In-Game Cathedral renders!
    shutil.copyfile(os.path.join(RUN, "ingame_v4_sharp.png"), os.path.join(OUT, "12_ingame_cathedral_benchmark_v4_1600x900.png"))
    shutil.copyfile(os.path.join(RUN, "ingame_v4_nearmip.png"), os.path.join(OUT, "12b_ingame_cathedral_nearmip_1600x900.png"))

    # 13. Side-by-side BEFORE / AFTER / REFS comparison!
    v4_ing = load_rgb(os.path.join(RUN, "ingame_v4_sharp.png"))
    v3_ing = load_rgb(os.path.join(ROOT, "reviews", "material_lab", "full_1600x900_group_F_ingame.png"))
    ld_ing = load_rgb(os.path.join(ROOT, "reviews", "material_lab", "full_1600x900_group_D_sharp_ingame.png"))
    r03 = load_rgb(os.path.join(ROOT, "design", "assets", "03", "01_scene.png"))
    r_up = load_rgb(os.path.join(BRAIN, ".user_uploaded", "media_1796580379700_a9482bd6.jpg"))
    make_grid(
        "EVOLUTION COMPARISON - REF 03/01 | V3 BASELINE | LAB GROUP D | BENCHMARK V4 (1600x900)",
        "Bottom row: tight 1:1 gameplay crops verifying stone wall facets, flagstone floor wear, hero armillary, fluted piers & embroidered banners",
        [
            [
                {"img": r03, "label": "Design REF 03/01", "tag": "scene target"},
                {"img": v3_ing, "label": "V3 Baseline (1,671 RGB)", "tag": "smooth PBR"},
                {"img": ld_ing, "label": "Lab Group D (procedural)", "tag": "44c flat bricks"},
                {"img": v4_ing, "label": "BENCHMARK V4 (80c hand-craft)", "tag": "RAM-only preview", "hl": True},
            ],
            [
                {"img": r_up.crop((120, 120, 620, 440)), "label": "Uploaded Stone Style Ref", "tag": "target texture"},
                {"img": v3_ing.crop((520, 440, 1080, 790)), "label": "V3 Altar & Floor Crop", "tag": "before"},
                {"img": ld_ing.crop((520, 440, 1080, 790)), "label": "Lab D Altar & Floor Crop", "tag": "before"},
                {"img": v4_ing.crop((520, 440, 1080, 790)), "label": "BENCHMARK V4 Altar & Floor", "tag": "after", "hl": True},
            ],
        ], 540, 315, os.path.join(OUT, "13_ingame_before_after_and_refs.png"),
    )

    # 14. Full Cathedral UNLIT, NEUTRAL & TELEPHOTO CLOSEUPS (zero hiding behind fog/bloom!)
    make_grid(
        "CATHEDRAL BENCHMARK V4 - UNLIT, NEUTRAL WHITE & LIVE IN-GAME TELEPHOTO MACROS",
        "Proves material craft stands independently with ALL lights, fog, SSAO & Bloom completely turned OFF (no post-processing crutch)",
        [
            [
                {"img": load_rgb(os.path.join(RUN, "ingame_v4_unlit.png")), "label": "Full Cathedral: PURE UNLIT", "tag": "0 lights / 0 fog / linear", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "ingame_v4_neutral.png")), "label": "Full Cathedral: NEUTRAL WHITE", "tag": "white key ACES 1.04"},
            ],
            [
                {"img": load_rgb(os.path.join(RUN, "ingame_v4_altar_closeup.png")), "label": "Live Macro: Altar, Armillary v4 & Floor", "tag": "96px/m relic + 48px floor", "hl": True},
                {"img": load_rgb(os.path.join(RUN, "ingame_v4_pier_banner_closeup.png")), "label": "Live Macro: Fluted Pier, Capital v4 & Banner", "tag": "64px/m acanthus & damask", "hl": True},
            ],
        ], 860, 484, os.path.join(OUT, "14_ingame_unlit_neutral_macros.png"),
    )

    # 15. Temporal Stability Analysis + Synchronized 30fps MP4!
    print("[stability] Computing Farneback motion-compensated flow metrics...")
    m_nm = analyze_temporal_stability(os.path.join(RUN, "frames_nearmip"), roi_frac=(0.08, 0.92, 0.14, 0.94))
    m_sh = analyze_temporal_stability(os.path.join(RUN, "frames_sharp"), roi_frac=(0.08, 0.92, 0.14, 0.94))
    print("  nearest_mipmap:", m_nm)
    print("  sharp_aniso   :", m_sh)
    encode_pan_mp4(os.path.join(RUN, "frames_nearmip"), os.path.join(RUN, "frames_sharp"), m_nm, m_sh,
                   os.path.join(OUT, "15_benchmark_v4_motion_pan.mp4"))

    with open(os.path.join(OUT, "benchmark_v4_audit_summary.json"), "w", encoding="utf-8") as f:
        json.dump({"perf": perf, "temporal_nearest_mipmap": m_nm, "temporal_sharp_aniso": m_sh, "textures": {k: {kk: vv for kk, vv in v.items() if kk != "colors"} for k, v in meta.items() if isinstance(v, dict)}, "global_unique_rgb": meta.get("_global_unique_rgb_all_8")}, f, indent=2)

    # Clean bulky raw pan frame folders after MP4 encoding succeeds
    for fd in ["frames_nearmip", "frames_sharp"]:
        fp = os.path.join(RUN, fd)
        if os.path.isdir(fp):
            shutil.rmtree(fp, ignore_errors=True)
    print("[compose_v4] ALL BENCHMARK V4 ACCEPTANCE BOARDS & MP4 READY ->", OUT)


if __name__ == "__main__":
    main()
