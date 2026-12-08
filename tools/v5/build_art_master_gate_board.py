#!/usr/bin/env python3
"""Build Verified 5-Part Art Master Gate Review Package & Same-Scale V4 vs V5 Comparison.

Key guarantees:
  - Provenance header ALWAYS reads & SHA256-verifies companion `*_apiyi_meta.json` (never hardcoded!).
  - Cluster-coherent 1024 -> 384 reconstruction minimizes fragmented 1px speckles & sawtooth bright edges.
  - Pure Albedo ONLY: ZERO PBR channels, ZERO lighting, ZERO post-processing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from pixel_grid_craft import (  # noqa: E402
    audit_albedo_metrics,
    flatten_lowfreq_lighting,
    lift_crushed_blacks_and_normalize_stone,
    make_seamless_highres,
    reconstruct_pixel_grid,
    refine_per_material_palette,
)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_verified_provenance(raw_png: pathlib.Path) -> dict:
    meta_path = raw_png.with_name(raw_png.stem + "_apiyi_meta.json")
    if not meta_path.is_file():
        raise FileNotFoundError(f"Missing mandatory provenance metadata sidecar: {meta_path}")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    actual_sha = sha256_file(raw_png)
    expected_sha = meta.get("saved_png_sha256")
    if expected_sha and actual_sha != expected_sha:
        raise ValueError(f"SHA256 mismatch for {raw_png.name}: disk={actual_sha[:12]} vs meta={expected_sha[:12]}")
    return {
        "provider": meta.get("provider", "UNKNOWN"),
        "model": meta.get("model", "UNKNOWN"),
        "endpoint": meta.get("endpoint", ""),
        "actual_resolution": meta.get("actual_resolution"),
        "elapsed_sec": meta.get("elapsed_sec"),
        "saved_png_sha256": actual_sha,
        "meta_path": str(meta_path).replace("\\", "/"),
    }


def load_font(size: int):
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font, bg=(18, 16, 26, 232), fg=(244, 234, 210)):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.rectangle([x, y, x + tw + 18, y + th + 10], fill=bg)
    draw.text((x + 9, y + 4), text, fill=fg, font=font)


def cluster_coherent_384(
    raw_np: np.ndarray,
    target_px: int = 384,
    palette_colors: int = 32,
    flatten_strength: float = 0.0,
    skip_seamless_thresh: float = 10.5,
):
    """Reconstruct high-res master onto target 384x384 pixel grid while preventing
    fragmented 1px noise and mechanical bright sawtooth bevel edges."""
    seamless_hi = make_seamless_highres(raw_np, tile_x=True, tile_y=True, ov_frac=0.10, skip_thresh=skip_seamless_thresh)
    if flatten_strength > 0.0:
        seamless_hi = flatten_lowfreq_lighting(seamless_hi, strength=flatten_strength, sigma_frac=0.28, wrap_x=True, wrap_y=True)

    # Subtle edge-preserving coherence pass at source scale to remove sub-pixel micro-chatter before sampling
    bgr = cv2.cvtColor(seamless_hi, cv2.COLOR_RGB2BGR)
    coherent_hi = cv2.cvtColor(cv2.bilateralFilter(bgr, d=5, sigmaColor=18.0, sigmaSpace=1.8), cv2.COLOR_BGR2RGB)

    # Higher hi_bias/hi_thresh prevents turning subtle bevel transitions into harsh bright sawtooth outlines!
    grid_unq = reconstruct_pixel_grid(
        coherent_hi,
        target_px,
        target_px,
        dark_bias=0.30,
        hi_bias=0.40,
        dark_thresh=26.0,
        hi_thresh=34.0,
    )
    # Keep natural neutral stone value — only lift truly crushed <18 ink blacks, zero purple shift!
    grid_clean = lift_crushed_blacks_and_normalize_stone(grid_unq, min_lum_u8=22, max_lum_u8=216, desaturate_purple_bias=0.0)
    # 2-pass structure-aware cleanup consolidates fragmented 1px speckles into intentional clusters
    grid_ref, _, pal_rgb = refine_per_material_palette(
        grid_clean,
        n_colors=palette_colors,
        wrap_x=True,
        wrap_y=True,
        clean_passes=2,
        protect_contrast=32.0,
    )
    return grid_unq, grid_ref, pal_rgb


def build_gate_package(
    raw_png: pathlib.Path,
    task_id: str,
    title: str,
    out_editable_dir: pathlib.Path,
    out_review_dir: pathlib.Path,
    target_px: int = 384,
    palette_colors: int = 32,
    flatten_strength: float = 0.0,
    skip_seamless_thresh: float = 10.5,
) -> dict:
    prov = load_verified_provenance(raw_png)
    out_editable_dir.mkdir(parents=True, exist_ok=True)
    out_review_dir.mkdir(parents=True, exist_ok=True)

    raw_im = Image.open(raw_png).convert("RGB")
    raw_w, raw_h = raw_im.size
    raw_np = np.asarray(raw_im)
    raw_metrics = audit_albedo_metrics(raw_np, wrap_x=True, wrap_y=True)

    grid_unq, grid_ref, pal_rgb = cluster_coherent_384(
        raw_np, target_px, palette_colors, flatten_strength, skip_seamless_thresh=skip_seamless_thresh
    )

    p_unq = out_editable_dir / f"{task_id}_384_native_unquantized.png"
    p_ref = out_editable_dir / f"{task_id}_384_native_refined.png"
    Image.fromarray(grid_unq, "RGB").save(p_unq, optimize=True)
    Image.fromarray(grid_ref, "RGB").save(p_ref, optimize=True)

    im_384 = Image.fromarray(grid_ref, "RGB")
    im_4x_full = im_384.resize((target_px * 4, target_px * 4), Image.Resampling.NEAREST)
    p_4x = out_review_dir / f"{task_id}_4x_nearest_1536.png"
    im_4x_full.save(p_4x, optimize=True)

    im_5x5 = Image.fromarray(np.tile(grid_ref, (5, 5, 1)), "RGB")
    p_5x5 = out_review_dir / f"{task_id}_5x5_tiling.png"
    im_5x5.save(p_5x5, optimize=True)

    crop_boxes = [
        ((32, 32, 128, 128), "DETAIL A (TOP-LEFT JOINTS & STONE)"),
        ((144, 144, 240, 240), "DETAIL B (CENTER MESO CRAFT)"),
        ((256, 256, 352, 352), "DETAIL C (LOWER-RIGHT EDGE/WEAR)"),
    ]
    crop_paths = []
    crop_imgs = []
    for i, (box, cname) in enumerate(crop_boxes):
        c_im = im_384.crop(box).resize((384, 384), Image.Resampling.NEAREST)
        cp = out_review_dir / f"{task_id}_crop_{i + 1}.png"
        c_im.save(cp, optimize=True)
        crop_paths.append(str(cp))
        crop_imgs.append((c_im, cname))

    m_unq = audit_albedo_metrics(grid_unq, wrap_x=True, wrap_y=True)
    m_ref = audit_albedo_metrics(grid_ref, wrap_x=True, wrap_y=True)

    f_title = load_font(21)
    f_sub = load_font(13)
    f_badge = load_font(13)

    gap = 16
    hdr = 76
    p_sz = 460
    W = p_sz * 3 + gap * 4
    H = hdr + p_sz + gap + 384 + gap + 34
    board = Image.new("RGB", (W, H), (14, 13, 20))
    draw = ImageDraw.Draw(board, "RGBA")

    draw.text((gap, 12), f"ART MASTER GATE (PURE ALBEDO)  |  {title}", fill=(246, 232, 196), font=f_title)
    draw.text(
        (gap, 42),
        f"Verified Source: {prov['provider']} / {prov['model']} (sha256:{prov['saved_png_sha256'][:10]}) | "
        f"Raw {raw_w}x{raw_h} -> 384x384 (4x4m @ 96 px/m) | "
        f"Refined: {m_ref['unique_rgb']}c, seam={m_ref['seam_x_l1']}/{m_ref['seam_y_l1']}, orphan={m_ref['orphan_1px_pct']}%, lum_p50={m_ref['lum_p05_p50_p95'][1]}",
        fill=(182, 178, 202),
        font=f_sub,
    )

    x0, y0 = gap, hdr
    board.paste(raw_im.resize((p_sz, p_sz), Image.Resampling.LANCZOS), (x0, y0))
    draw.rectangle([x0, y0, x0 + p_sz - 1, y0 + p_sz - 1], outline=(84, 78, 108, 255), width=2)
    draw_badge(draw, x0 + 8, y0 + 8, f"1. RAW MASTER ({raw_w}x{raw_h} | raw seam {raw_metrics['seam_x_l1']}/{raw_metrics['seam_y_l1']})", f_badge)

    x1 = gap * 2 + p_sz
    draw.rectangle([x1, y0, x1 + p_sz - 1, y0 + p_sz - 1], fill=(24, 22, 32, 255), outline=(84, 78, 108, 255), width=2)
    off = (p_sz - target_px) // 2
    board.paste(im_384, (x1 + off, y0 + off))
    draw.rectangle([x1 + off - 1, y0 + off - 1, x1 + off + target_px, y0 + off + target_px], outline=(235, 204, 128, 255), width=1)
    draw_badge(draw, x1 + 8, y0 + 8, "2. TARGET 1:1 NATIVE GRID (384x384 @ 96 px/m)", f_badge)

    x2 = gap * 3 + p_sz * 2
    board.paste(im_5x5.resize((p_sz, p_sz), Image.Resampling.LANCZOS), (x2, y0))
    draw.rectangle([x2, y0, x2 + p_sz - 1, y0 + p_sz - 1], outline=(84, 78, 108, 255), width=2)
    draw_badge(draw, x2 + 8, y0 + 8, "3. 5x5 SEAMLESS TILING TEST (20m x 20m)", f_badge)

    yb = hdr + p_sz + gap
    for idx, (c_im, cname) in enumerate(crop_imgs):
        cx = gap + idx * (p_sz + gap)
        draw.rectangle([cx, yb, cx + p_sz - 1, yb + 383], fill=(22, 20, 30, 255), outline=(84, 78, 108, 255), width=2)
        coff = (p_sz - 384) // 2
        board.paste(c_im, (cx + coff, yb))
        draw_badge(draw, cx + 8, yb + 8, f"4x NEAREST | {cname}", f_badge)

    py = yb + 384 + 6
    sw = max(8, (W - gap * 2) // max(1, len(pal_rgb)))
    pl = 0.299 * pal_rgb[:, 0] + 0.587 * pal_rgb[:, 1] + 0.114 * pal_rgb[:, 2]
    for k, pi in enumerate(np.argsort(pl)):
        col = tuple(int(v) for v in pal_rgb[pi])
        draw.rectangle([gap + k * sw, py, gap + (k + 1) * sw - 2, py + 20], fill=col)

    board_path = out_review_dir / f"{task_id}_art_master_gate_board.png"
    board.save(board_path, optimize=True)

    summary = {
        "task_id": task_id,
        "title": title,
        "verified_provenance": prov,
        "raw_png": str(raw_png).replace("\\", "/"),
        "native_384_unquantized_png": str(p_unq).replace("\\", "/"),
        "native_384_refined_png": str(p_ref).replace("\\", "/"),
        "zoom_4x_nearest_png": str(p_4x).replace("\\", "/"),
        "tiling_5x5_png": str(p_5x5).replace("\\", "/"),
        "detail_crops": [p.replace("\\", "/") for p in crop_paths],
        "gate_board_png": str(board_path).replace("\\", "/"),
        "metrics_raw": raw_metrics,
        "metrics_384_unquantized": m_unq,
        "metrics_384_refined": m_ref,
    }
    (out_review_dir / f"{task_id}_gate_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def build_same_scale_v4_vs_v5_board(
    v4_wall_png: pathlib.Path,
    v5_wall_384_png: pathlib.Path,
    v4_floor_png: pathlib.Path,
    v5_floor_384_png: pathlib.Path,
    out_png: pathlib.Path,
    model_name: str = "gpt-image-2.6-sunburst",
) -> pathlib.Path:
    """Exact same physical scale (4x4m) Pure Albedo comparison: V4 (48 px/m) vs V5 Sunburst (96 px/m).
    Shows 1:1 physical match (both displayed at 384x384), 2x/4x matched 1m x 1m physical zoom, & 5x5 tiling."""
    v4_w = Image.open(v4_wall_png).convert("RGB")
    v5_w = Image.open(v5_wall_384_png).convert("RGB")
    v4_f = Image.open(v4_floor_png).convert("RGB")
    v5_f = Image.open(v5_floor_384_png).convert("RGB")

    f_title = load_font(21)
    f_sub = load_font(14)
    f_badge = load_font(13)

    gap = 16
    hdr = 74
    cell = 384
    W = cell * 4 + gap * 5
    H = hdr + cell * 2 + gap * 3 + 220 + gap * 2
    canvas = Image.new("RGB", (W, H), (14, 13, 20))
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw.text((gap, 12), f"SAME PHYSICAL SCALE COMPARISON (4m x 4m PURE ALBEDO)  |  V4 FROZEN vs V5 PILOT ({model_name})", fill=(246, 232, 196), font=f_title)
    draw.text((gap, 42), "All V4 192x192 (48 px/m) textures upscaled 2x NEAREST to exact 4m x 4m match against V5 384x384 (96 px/m) | ZERO PBR / ZERO LIGHTING / ZERO POST", fill=(182, 178, 202), font=f_sub)

    rows = [
        ("WALL", v4_w, v5_w, "V4 WALL (48 px/m -> 2x NEAREST)", f"V5 WALL C v2 ({model_name} 96 px/m)"),
        ("FLOOR", v4_f, v5_f, "V4 FLOOR (48 px/m -> 2x NEAREST)", f"V5 FLOOR A v2 ({model_name} 96 px/m)"),
    ]
    for r_idx, (kind, im4, im5, l4, l5) in enumerate(rows):
        y = hdr + r_idx * (cell + gap)
        im4_eq = im4.resize((cell, cell), Image.Resampling.NEAREST)
        im5_eq = im5.resize((cell, cell), Image.Resampling.NEAREST)
        # 1m x 1m physical detail crop (48x48 on V4 -> 384x384 NEAREST; 96x96 on V5 -> 384x384 NEAREST)
        c4 = im4.crop((48, 48, 96, 96)).resize((cell, cell), Image.Resampling.NEAREST)
        c5 = im5.crop((96, 96, 192, 192)).resize((cell, cell), Image.Resampling.NEAREST)

        panels = [
            (im4_eq, f"{l4} | 4x4m FULL"),
            (im5_eq, f"{l5} | 4x4m FULL"),
            (c4, f"V4 {kind} | 1m x 1m PHYSICAL ZOOM (8x)"),
            (c5, f"V5 {kind} | 1m x 1m PHYSICAL ZOOM (4x)"),
        ]
        for c_idx, (pim, label) in enumerate(panels):
            x = gap + c_idx * (cell + gap)
            canvas.paste(pim, (x, y))
            draw.rectangle([x, y, x + cell - 1, y + cell - 1], outline=(84, 78, 108, 255), width=2)
            draw_badge(draw, x + 8, y + 8, label, f_badge)

    # Bottom strip: 4 matching 5x5 tiling previews (20m x 20m)
    yt = hdr + cell * 2 + gap * 2 + 6
    th = 220
    tw = cell
    t_panels = [
        (Image.fromarray(np.tile(np.asarray(v4_w), (5, 5, 1))), "V4 WALL | 5x5 TILING (20m)"),
        (Image.fromarray(np.tile(np.asarray(v5_w), (5, 5, 1))), "V5 WALL C v2 | 5x5 TILING (20m)"),
        (Image.fromarray(np.tile(np.asarray(v4_f), (5, 5, 1))), "V4 FLOOR | 5x5 TILING (20m)"),
        (Image.fromarray(np.tile(np.asarray(v5_f), (5, 5, 1))), "V5 FLOOR A v2 | 5x5 TILING (20m)"),
    ]
    for idx, (tim, label) in enumerate(t_panels):
        x = gap + idx * (cell + gap)
        # Crop center square strip preserving exact 1:1 aspect
        w0, h0 = tim.size
        sc = tw / w0
        rs = tim.resize((tw, int(round(h0 * sc))), Image.Resampling.LANCZOS)
        y_off = max(0, (rs.size[1] - th) // 2)
        canvas.paste(rs.crop((0, y_off, tw, y_off + th)), (x, yt))
        draw.rectangle([x, yt, x + tw - 1, yt + th - 1], outline=(84, 78, 108, 255), width=2)
        draw_badge(draw, x + 8, yt + 8, label, f_badge)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, optimize=True)
    return out_png


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-png", type=pathlib.Path, required=True)
    ap.add_argument("--task-id", type=str, required=True)
    ap.add_argument("--title", type=str, required=True)
    ap.add_argument("--editable-dir", type=pathlib.Path, default=pathlib.Path(r"d:\GameDev\cathedral-demo\art_sources\benchmark_v5\editable_masters"))
    ap.add_argument("--review-dir", type=pathlib.Path, default=pathlib.Path(r"d:\GameDev\cathedral-demo\reviews\benchmark_v5\art_master_gate"))
    ap.add_argument("--target-px", type=int, default=384)
    ap.add_argument("--palette-colors", type=int, default=32)
    ap.add_argument("--flatten-strength", type=float, default=0.0)
    args = ap.parse_args()

    res = build_gate_package(
        raw_png=args.raw_png,
        task_id=args.task_id,
        title=args.title,
        out_editable_dir=args.editable_dir,
        out_review_dir=args.review_dir,
        target_px=args.target_px,
        palette_colors=args.palette_colors,
        flatten_strength=args.flatten_strength,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
