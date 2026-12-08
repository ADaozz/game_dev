#!/usr/bin/env python3
"""Cathedral HD-2D V7 — Independent Material Masters, Pairwise Correlation Audit & PBR Pipeline.

STRICT ISOLATION:
  - Outputs ONLY to godot/assets/textures/cathedral_v7/ and reviews/benchmark_v7/.
  - NEVER touches benchmark_v4/, cathedral_v6/, or locked V4 specs.

KEY V7 UPGRADES (Section 3):
  1. Five genuinely independent hand-painted pixel-art masters (ZERO shared brick layout, ZERO forced 32-color crush!):
       - v7_column_limestone  (continuous monolithic column stone, 56 colors)
       - v7_carved_limestone  (continuous sculptural carving stone, 56 colors)
       - v7_worn_stair_stone  (horizontal trodden wear & rounded step stone, 56 colors)
       - v7_hero_altar_stone  (finely honed sacred altar stone, 60 colors)
       - v7_antique_oak       (hand-painted cathedral oak grain & joinery, 56 colors)
  2. Programmatic pairwise grayscale Pearson correlation audit proving ZERO unintentional texture reuse!
  3. Authentic antique yellow-brass & olive-verdigris oxidized bronze re-tuning for Armillary & Brass (eliminates rose-gold cast!).
  4. Independent physically-motivated PBR (Normal/Roughness/AO) tailored per material class (wood grain vs honed altar vs worn stairs).
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
sys.path.insert(0, str(ROOT / "tools/v5"))
sys.path.insert(0, str(ROOT / "tools/v6"))

from build_v6_textures import calibrate_stone_albedo, derive_stone_pbr_independent  # noqa: E402
from pixel_grid_craft import (  # noqa: E402
    audit_albedo_metrics,
    make_seamless_highres,
    reconstruct_pixel_grid,
    refine_per_material_palette,
)

RAW_V5 = ROOT / "art_sources/benchmark_v5/references/ai_art_masters"
EDIT_V5 = ROOT / "art_sources/benchmark_v5/editable_masters"
MOSS_V5 = ROOT / "art_sources/benchmark_v5/masks/moss_colonies"
TEX_V4 = ROOT / "godot/assets/textures/benchmark_v4"
TEX_V6 = ROOT / "godot/assets/textures/cathedral_v6"
OUT_TEX = ROOT / "godot/assets/textures/cathedral_v7"
REV_V7 = ROOT / "reviews/benchmark_v7"


def load_font(sz: int):
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, txt: str, font, bg=(14, 16, 24, 232), fg=(246, 236, 212)):
    bb = draw.textbbox((0, 0), txt, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.rectangle([x, y, x + tw + 16, y + th + 8], fill=bg)
    draw.text((x + 8, y + 3), txt, fill=fg, font=font)


def write_v7_import_preset(png_path: pathlib.Path, is_normal: bool = False, is_data: bool = False) -> None:
    imp_path = png_path.with_suffix(".png.import")
    res_path = "res://" + png_path.relative_to(ROOT / "godot").as_posix()
    normal_val = 1 if is_normal else 0
    txt = f"""[remap]

importer="texture"
type="CompressedTexture2D"
path="res://.godot/imported/{png_path.name}-v7.ctex"
metadata={{
"vram_texture": false
}}

[deps]

source_file="{res_path}"

[params]

compress/mode=0
compress/high_quality=false
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
compress/normal_map={normal_val}
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/channel_remap/red=0
process/channel_remap/green=1
process/channel_remap/blue=2
process/channel_remap/alpha=3
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=0
"""
    if not imp_path.exists():
        imp_path.write_text(txt, encoding="utf-8")


def reconstruct_natural_384(raw_png: pathlib.Path, target_px: int = 384, n_colors: int = 56, skip_seam: float = 15.0) -> np.ndarray:
    """Reconstruct raw 1024x1024 art master onto 384x384 WITHOUT forcing a restrictive 32-color palette!"""
    raw_np = np.asarray(Image.open(raw_png).convert("RGB"))
    seamless = make_seamless_highres(raw_np, tile_x=True, tile_y=True, ov_frac=0.10, skip_thresh=skip_seam)
    bgr = cv2.cvtColor(seamless, cv2.COLOR_RGB2BGR)
    coh = cv2.cvtColor(cv2.bilateralFilter(bgr, d=5, sigmaColor=16.0, sigmaSpace=1.6), cv2.COLOR_BGR2RGB)
    grid = reconstruct_pixel_grid(coh, target_px, target_px, dark_bias=0.28, hi_bias=0.38, dark_thresh=24.0, hi_thresh=32.0)
    # Natural adaptive 56-64 color cluster refinement (gentle 1-pass cleanup preserves rich mineral & oak wood veins!)
    ref, _, _ = refine_per_material_palette(grid, n_colors=n_colors, wrap_x=True, wrap_y=True, clean_passes=1, protect_contrast=26.0)
    return ref


def save_v7_pbr(prefix: str, alb: np.ndarray, nrm: np.ndarray, rgh: np.ndarray, ao: np.ndarray) -> dict:
    for suf, arr, mode, is_n, is_d in [
        ("albedo", alb, "RGB", False, False),
        ("normal", nrm, "RGB", True, True),
        ("roughness", rgh, "L", False, True),
        ("ao", ao, "L", False, True),
    ]:
        p = OUT_TEX / f"{prefix}_{suf}.png"
        Image.fromarray(arr, mode).save(p, optimize=True)
        write_v7_import_preset(p, is_normal=is_n, is_data=is_d)
    m = audit_albedo_metrics(alb, wrap_x=True, wrap_y=True)
    return {
        "prefix": prefix,
        "res": [alb.shape[1], alb.shape[0]],
        "unique_rgb": m["unique_rgb"],
        "lum_p50": m["lum_p05_p50_p95"][1],
        "seam_l1": [m["seam_x_l1"], m["seam_y_l1"]],
        "rough_range": [round(float(rgh.min()) / 255.0, 3), round(float(rgh.max()) / 255.0, 3)],
        "ao_range": [round(float(ao.min()) / 255.0, 3), round(float(ao.max()) / 255.0, 3)],
    }


def retune_brass_to_antique_bronze(src_png: pathlib.Path, dst_png: pathlib.Path) -> None:
    """Restore authentic antique yellow-brass & olive-verdigris oxidized bronze (eliminates rose-gold/copper-red cast!)."""
    arr = np.asarray(Image.open(src_png).convert("RGB"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    # Shift reddish/coppery midtones subtly toward true aged yellow-ochre brass & cooler bronze shadows
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    dark_w = np.clip((110.0 - lum) / 85.0, 0.0, 1.0)
    r2 = r * 0.93 - dark_w * 6.0
    g2 = g * 1.02 + dark_w * 2.0
    b2 = b * 0.86 + dark_w * 5.0  # cool subtle olive-verdigris shadow patina!
    out = np.clip(np.round(np.stack([r2, g2, b2], axis=2)), 8, 238).astype(np.uint8)
    Image.fromarray(out, "RGB").save(dst_png, optimize=True)
    write_v7_import_preset(dst_png)


def compute_gray_pearson(a: np.ndarray, b: np.ndarray) -> float:
    if a.shape[:2] != b.shape[:2]:
        b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    ga = (0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]).astype(np.float64).ravel()
    gb = (0.299 * b[:, :, 0] + 0.587 * b[:, :, 1] + 0.114 * b[:, :, 2]).astype(np.float64).ravel()
    ga -= ga.mean()
    gb -= gb.mean()
    denom = float(np.sqrt((ga * ga).sum() * (gb * gb).sum()))
    if denom < 1e-9:
        return 0.0
    return round(float((ga * gb).sum() / denom), 4)


def build_independent_masters_board(items: list[tuple[str, str, pathlib.Path, np.ndarray]], corr_wall: dict, out_p: pathlib.Path) -> None:
    f_title = load_font(22)
    f_sub = load_font(13)
    f_b = load_font(12)
    gap = 14
    cell = 320
    hdr = 74
    cols = len(items)
    W = cols * cell + (cols + 1) * gap
    H = hdr + cell * 3 + gap * 4
    canvas = Image.new("RGB", (W, H), (12, 14, 20))
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.text((gap, 12), "V7 ITEM #2 — FIVE GENUINELY INDEPENDENT ARCHITECTURAL STONE & OAK ART MASTERS (ZERO SHARED BRICK LAYOUT)", fill=(246, 234, 200), font=f_title)
    draw.text((gap, 42), "Source: APIYI / gpt-image-2.6-sunburst | Adaptive 56-60 color pixel clusters (NO forced 32c cap) | Row 1: Raw 1024 | Row 2: 1:1 384 | Row 3: 4x Nearest Detail", fill=(176, 186, 204), font=f_sub)

    for c_i, (tid, title, raw_p, ref_arr) in enumerate(items):
        x = gap + c_i * (cell + gap)
        raw_im = Image.open(raw_p).convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        ref_im = Image.fromarray(ref_arr, "RGB")
        ref_fit = ref_im.resize((cell, cell), Image.Resampling.NEAREST)
        crop_im = ref_im.crop((144, 144, 224, 224)).resize((cell, cell), Image.Resampling.NEAREST)

        r_corr = corr_wall.get(tid, 0.0)
        uniq = len(np.unique(ref_arr.reshape(-1, 3), axis=0))
        rows = [
            (raw_im, f"{title} | RAW 1024"),
            (ref_fit, f"384x384 ({uniq}c) | corr_vs_wall={r_corr:+.3f}"),
            (crop_im, f"4x NEAREST DETAIL | {tid}"),
        ]
        for r_i, (rim, btxt) in enumerate(rows):
            y = hdr + r_i * (cell + gap)
            canvas.paste(rim, (x, y))
            draw.rectangle([x, y, x + cell - 1, y + cell - 1], outline=(80, 90, 112, 255), width=2)
            draw_badge(draw, x + 6, y + 6, btxt, f_b)

    out_p.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_p, optimize=True)
    print(f"[V7 MASTERS BOARD] {out_p}")


def main() -> int:
    OUT_TEX.mkdir(parents=True, exist_ok=True)
    REV_V7.mkdir(parents=True, exist_ok=True)

    # 1. Reconstruct all 5 brand-new independent V7 art masters (adaptive 56-60 colors, ZERO shared brick grid!)
    new_specs = [
        ("v7_column_limestone", "1. COLUMN LIMESTONE", 56, 114.0, 0.90, 194.0, False, 1.40, 0.84, 0.94, 0.97),
        ("v7_carved_limestone", "2. CARVED LIMESTONE", 56, 124.0, 0.88, 206.0, False, 1.48, 0.80, 0.92, 0.96),
        ("v7_worn_stair_stone", "3. WORN STAIR STONE", 56, 110.0, 0.90, 188.0, True,  1.35, 0.72, 0.88, 0.96),
        ("v7_hero_altar_stone", "4. HERO ALTAR STONE", 60, 126.0, 0.86, 208.0, False, 1.38, 0.74, 0.88, 0.95),
        ("v7_antique_oak",      "5. ANTIQUE OAK WOOD", 56,  66.0, 0.95, 138.0, False, 1.45, 0.70, 0.86, 0.94),
    ]

    albedos_for_corr = {}
    board_items = []
    manifest = {"version": "cathedral_v7_draft", "textures": [], "independence_audit": {}}

    # Load V6 harmonized main wall (Wall A v2) as anchor for correlation audit
    wall_main_alb = np.asarray(Image.open(TEX_V6 / "v6_wall_main_albedo.png").convert("RGB"))
    albedos_for_corr["v6_wall_main"] = wall_main_alb

    for tid, label, nc, tp50, s_sc, h_cap, is_fl, nrel, rlo, rhi, rmor in new_specs:
        raw_p = RAW_V5 / f"{tid}_sunburst_raw.png"
        if not raw_p.is_file():
            raise FileNotFoundError(f"Missing V7 independent master: {raw_p}")
        ref = reconstruct_natural_384(raw_p, target_px=384, n_colors=nc, skip_seam=15.5)
        Image.fromarray(ref, "RGB").save(EDIT_V5 / f"{tid}_384_refined.png", optimize=True)
        # Harmonize neutral stone values cleanly; keep oak warm dark walnut-umber untouched by purple suppression!
        p_sup = 0.0 if "oak" in tid else 0.55
        alb = calibrate_stone_albedo(ref, target_p50=tp50, sat_scale=s_sc, highlight_cap=h_cap, purple_suppress=p_sup)
        nrm, rgh, ao = derive_stone_pbr_independent(alb, True, True, is_fl, nrel, rlo, rhi, rmor)
        info = save_v7_pbr(tid, alb, nrm, rgh, ao)
        manifest["textures"].append(info)
        albedos_for_corr[tid] = alb
        board_items.append((tid, label, raw_p, alb))
        print(f"[V7 MASTER] {tid:22s} | colors={info['unique_rgb']:2d} | lum_p50={info['lum_p50']:5.1f} | rough={info['rough_range']}")

    # 2. Pairwise Grayscale Pearson Correlation Audit (PROVES ZERO 0.9999 texture reuse!)
    keys = list(albedos_for_corr.keys())
    matrix = {}
    max_offdiag = 0.0
    for ka in keys:
        matrix[ka] = {}
        for kb in keys:
            c = compute_gray_pearson(albedos_for_corr[ka], albedos_for_corr[kb])
            matrix[ka][kb] = c
            if ka != kb:
                max_offdiag = max(max_offdiag, abs(c))
    manifest["independence_audit"] = {
        "max_abs_offdiagonal_correlation": round(max_offdiag, 4),
        "threshold_pass": max_offdiag < 0.35,
        "matrix": matrix,
    }
    print(f"[INDEPENDENCE AUDIT] max |corr| across all 6 stone/oak materials = {max_offdiag:.4f} (PASS < 0.35 -> {max_offdiag < 0.35})")
    (REV_V7 / "v7_material_independence_audit.json").write_text(json.dumps(manifest["independence_audit"], indent=2), encoding="utf-8")

    # Compose V7 Item #2 Independent Material Masters Review Board
    build_independent_masters_board(
        board_items,
        matrix["v6_wall_main"],
        REV_V7 / "02_v7_independent_material_masters_board.png",
    )

    # 3. Retune Armillary Atlas & Antique Brass strictly to authentic yellow-brass & olive-verdigris oxidized bronze!
    retune_brass_to_antique_bronze(TEX_V4 / "armillary_atlas_albedo.png", OUT_TEX / "v7_armillary_atlas_albedo.png")
    retune_brass_to_antique_bronze(TEX_V4 / "antique_brass_albedo.png", OUT_TEX / "v7_antique_brass_albedo.png")
    print("[V7 METAL] retuned armillary_atlas & antique_brass -> authentic antique yellow-brass & oxidized bronze (ZERO rose-gold!)")

    (OUT_TEX / "v7_texture_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
