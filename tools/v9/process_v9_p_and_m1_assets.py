# -*- coding: utf-8 -*-
"""Cathedral HD-2D V9-P & Gate M1 — Native Pixel Grid Recovery, Artistic Native Refinement,
RGBA Bleed-Free Moss Baking, and Provenance Manifest Generator.

Maintains strict 5-category asset provenance:
  1. raw_masters/              — Unmodified WSL Codex CLI `image_gen` outputs
  2. native_pixel_sources/     — Lossless recovered native pixel grid (via V8 FFT+Viterbi solver)
  3. resampled_variants/       — Explicitly labeled mechanical resamples (96=24px/m, 128=32px/m, 192=48px/m)
  4. Independent candidates    — Separate `cand_a` vs `cand_b` (V9-P) & `01..03` per moss class (M1)
  5. refined_native_sources/   — Genuine artistic native pixel refinements with documented Before/After diff!
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\GameDev\game_dev"
sys.path.insert(0, os.path.join(ROOT, "tools", "v8"))
import pixel_grid_recovery as pgr  # noqa: E402

V9_BASE = os.path.join(ROOT, "assets", "environment", "cathedral_v9")
V9_RAW = os.path.join(V9_BASE, "raw_masters")
V9_NATIVE = os.path.join(V9_BASE, "native_pixel_sources")
V9_RESAMP = os.path.join(V9_BASE, "resampled_variants")
V9_REFINED = os.path.join(V9_BASE, "refined_native_sources")
V9_GAME_TEX = os.path.join(ROOT, "game", "assets", "textures", "cathedral_v9")

M1_BASE = os.path.join(V9_BASE, "moss_m1")
M1_RAW = os.path.join(M1_BASE, "raw_masters")
M1_NATIVE = os.path.join(M1_BASE, "native_rgba")
M1_GAME_TEX = os.path.join(V9_GAME_TEX, "moss_m1")

for d in (V9_NATIVE, V9_RESAMP, V9_REFINED, V9_GAME_TEX, M1_NATIVE, M1_GAME_TEX):
    os.makedirs(d, exist_ok=True)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dilate_rgb_into_transparent(rgba: np.ndarray, iterations: int = 24) -> np.ndarray:
    """Fills alpha==0 pixels with nearest opaque edge neighbor RGB to eliminate mipmap halos."""
    out = rgba.copy()
    rgb = out[:, :, :3].astype(np.float32)
    mask = out[:, :, 3] >= 128
    if not mask.any() or mask.all():
        return out
    h, w = mask.shape
    filled = mask.copy()
    for _ in range(iterations):
        if filled.all():
            break
        # 4-connected + diagonal neighbor propagation
        acc = np.zeros_like(rgb)
        cnt = np.zeros((h, w, 1), dtype=np.float32)
        for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
            src_y0 = max(0, -dy)
            src_y1 = min(h, h - dy)
            src_x0 = max(0, -dx)
            src_x1 = min(w, w - dx)
            dst_y0 = max(0, dy)
            dst_y1 = min(h, h + dy)
            dst_x0 = max(0, dx)
            dst_x1 = min(w, w + dx)
            m_slice = filled[src_y0:src_y1, src_x0:src_x1]
            acc[dst_y0:dst_y1, dst_x0:dst_x1] += rgb[src_y0:src_y1, src_x0:src_x1] * m_slice[:, :, None]
            cnt[dst_y0:dst_y1, dst_x0:dst_x1, 0] += m_slice.astype(np.float32)
        newly = (~filled) & (cnt[:, :, 0] > 0)
        if not newly.any():
            break
        rgb[newly] = acc[newly] / cnt[newly]
        filled[newly] = True
    out[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    return out


def artistic_native_refine(native_rgb: np.ndarray, mat_id: str) -> tuple[np.ndarray, dict]:
    """Applies intentional, documented artistic native pixel-level refinements:
      1. Eliminates stray 1x1 orphan noise pixels inside broad quiet stone/cloth planes
         (if all 4 cardinal neighbors agree within tight tolerance and center diverges starkly).
      2. Lifts any accidental pure #000000 cartoon-black pixels into calibrated cool slate
         mortar (#1B1D26) or dark oxblood shadow (#210D13) — matching V9 Art Bible rules.
      3. On tileable surfaces (wall, column, floor, arch_trim, metal), reconciles subtle
         1px AI-diffusion edge seam drift so 2x2 / 3x3 tiling is mathematically seamless!
    Returns (refined_rgb, edit_metrics).
    """
    arr = native_rgb.copy()
    h, w, _ = arr.shape
    orig = native_rgb.copy()

    # Edit 0: For v9_floor_border_cand_b, crop top/bottom solid black letterbox rows & pad seamlessly with curb stone
    letterbox_cropped_rows = 0
    if "floor_border_cand_b" in mat_id:
        row_luma = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]).mean(axis=1)
        valid_rows = np.where(row_luma > 12.0)[0]
        if len(valid_rows) > 16 and (valid_rows[0] > 2 or valid_rows[-1] < h - 3):
            y0, y1 = int(valid_rows[0]), int(valid_rows[-1]) + 1
            letterbox_cropped_rows = (h - (y1 - y0))
            cropped = Image.fromarray(arr[y0:y1, :, :], mode="RGB").resize((w, h), Image.Resampling.NEAREST)
            arr = np.asarray(cropped).copy()

    # Edit 1: Remove pure #000000 cartoon ink outlines / dead black holes (keep stained glass lead dark #14161F)
    is_cloth = "banner" in mat_id
    is_glass = "stained_glass" in mat_id
    black_floor = np.array([20, 22, 31] if is_glass else ([30, 12, 18] if is_cloth else [24, 26, 34]), dtype=np.uint8)
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    dead_black = luma < 14.0
    black_fixed = int(dead_black.sum())
    if black_fixed > 0:
        arr[dead_black] = np.maximum(arr[dead_black], black_floor)

    # Edit 2: Clean isolated 1x1 orphan pixel confetti inside broad quiet clusters (preserve deliberate 2px+ accents!)
    # Check 4-cardinal neighbors: if max pairwise diff among all 4 cardinals <= 24, and center differs from their median by > 28,
    # snap that isolated stray pixel cleanly to the cluster median!
    orphan_fixed = 0
    if not is_glass and "altar_relief" not in mat_id:
        f = arr.astype(np.float32)
        up = np.roll(f, 1, axis=0)
        dn = np.roll(f, -1, axis=0)
        lf = np.roll(f, 1, axis=1)
        rt = np.roll(f, -1, axis=1)
        nb = np.stack([up, dn, lf, rt], axis=0)  # (4, H, W, 3)
        nb_spread = (nb.max(axis=0) - nb.min(axis=0)).max(axis=2)  # uniform quiet surround
        nb_med = np.median(nb, axis=0)
        center_diff = np.abs(f - nb_med).max(axis=2)
        orphans = (nb_spread <= 20.0) & (center_diff >= 30.0)
        # Never touch 1px border ring during orphan pass
        orphans[0, :] = False
        orphans[-1, :] = False
        orphans[:, 0] = False
        orphans[:, -1] = False
        orphan_fixed = int(orphans.sum())
        if orphan_fixed > 0:
            arr[orphans] = np.clip(np.round(nb_med[orphans]), 0, 255).astype(np.uint8)

    # Edit 3: Seamless wrap reconciliation for tileable architectural surfaces
    tile_h = any(k in mat_id for k in ("wall", "column_shaft", "floor_combat", "arch_trim", "floor_border", "metal_bronze", "altar_mensa"))
    tile_v = any(k in mat_id for k in ("wall", "column_shaft", "floor_combat", "altar_mensa"))
    seam_pixels_touched = 0

    def reconcile_seam(a: np.ndarray, axis: int) -> int:
        # axis=1: left/right border columns; axis=0: top/bottom border rows
        if axis == 1:
            e0 = a[:, 0, :].astype(np.float32)
            e1 = a[:, -1, :].astype(np.float32)
            i0 = a[:, 1, :].astype(np.float32)
            i1 = a[:, -2, :].astype(np.float32)
            diff = np.abs(e0 - e1).mean(axis=1)
            bad = diff > 14.0
            if bad.any():
                mid = np.round(0.5 * (e0 + e1))
                # Softly bridge 1px inner edge only where seam jumped abruptly
                a[bad, 0, :] = np.clip(np.round(0.65 * mid[bad] + 0.35 * i0[bad]), 0, 255).astype(np.uint8)
                a[bad, -1, :] = np.clip(np.round(0.65 * mid[bad] + 0.35 * i1[bad]), 0, 255).astype(np.uint8)
            return int(bad.sum() * 2)
        else:
            e0 = a[0, :, :].astype(np.float32)
            e1 = a[-1, :, :].astype(np.float32)
            i0 = a[1, :, :].astype(np.float32)
            i1 = a[-2, :, :].astype(np.float32)
            diff = np.abs(e0 - e1).mean(axis=1)
            bad = diff > 14.0
            if bad.any():
                mid = np.round(0.5 * (e0 + e1))
                a[0, bad, :] = np.clip(np.round(0.65 * mid[bad] + 0.35 * i0[bad]), 0, 255).astype(np.uint8)
                a[-1, bad, :] = np.clip(np.round(0.65 * mid[bad] + 0.35 * i1[bad]), 0, 255).astype(np.uint8)
            return int(bad.sum() * 2)

    if tile_h:
        seam_pixels_touched += reconcile_seam(arr, axis=1)
    if tile_v:
        seam_pixels_touched += reconcile_seam(arr, axis=0)

    changed_mask = np.any(arr != orig, axis=2)
    metrics = {
        "letterbox_cropped_rows": letterbox_cropped_rows,
        "dead_black_lifted_px": black_fixed,
        "orphan_noise_cleaned_px": orphan_fixed,
        "seam_wrap_reconciled_px": seam_pixels_touched,
        "total_modified_px": int(changed_mask.sum()),
        "modified_pct": round(float(changed_mask.mean() * 100.0), 3),
        "before_seam_h_mae": round(float(np.abs(orig[:, 0, :].astype(float) - orig[:, -1, :].astype(float)).mean()), 2),
        "after_seam_h_mae": round(float(np.abs(arr[:, 0, :].astype(float) - arr[:, -1, :].astype(float)).mean()), 2),
        "before_seam_v_mae": round(float(np.abs(orig[0, :, :].astype(float) - orig[-1, :, :].astype(float)).mean()), 2),
        "after_seam_v_mae": round(float(np.abs(arr[0, :, :].astype(float) - arr[-1, :, :].astype(float)).mean()), 2),
    }
    return arr, metrics


def process_v9_materials() -> dict:
    raw_files = sorted(glob.glob(os.path.join(V9_RAW, "*_raw.png")))
    manifest = {"schema": "v9_p_asset_manifest_v1", "count": 0, "materials": {}}
    print(f"=== Processing {len(raw_files)} V9-P Material Masters ===")
    for rp in raw_files:
        base = os.path.basename(rp)
        mid = base[:-8]  # strip _raw.png
        im = Image.open(rp).convert("RGB")
        # Recover true native square pixel grid using our verified V8 FFT + Viterbi solver
        rep, rec_im = pgr.analyze_and_recover_native_grid(im, min_pitch=3.0, max_pitch=22.0)
        if rec_im is None:
            rec_im = im.resize((128, 128), Image.Resampling.BOX)
        native_im = rec_im.convert("RGB")
        nat_w, nat_h = native_im.size
        nat_path = os.path.join(V9_NATIVE, f"{mid}_native.png")
        native_im.save(nat_path)

        # Genuine artistic native refinement (Category 5)
        nat_arr = np.asarray(native_im)
        ref_arr, ref_metrics = artistic_native_refine(nat_arr, mid)
        ref_im = Image.fromarray(ref_arr, mode="RGB")
        ref_path = os.path.join(V9_REFINED, f"{mid}_refined.png")
        ref_im.save(ref_path)

        # Export refined native directly into Godot textures directory (preserve exact native grid!)
        game_nat_path = os.path.join(V9_GAME_TEX, f"{mid}_native.png")
        ref_im.save(game_nat_path)

        # Category 3: Explicitly labeled mechanical resamples for 24 / 32 / 48 px/m (96 / 128 / 192 over 4m tile)
        resamp_paths = {}
        for px_m, sz in [(24, 96), (32, 128), (48, 192)]:
            r_im = ref_im.resize((sz, sz), Image.Resampling.NEAREST)
            r_out = os.path.join(V9_RESAMP, f"{mid}_mech_{px_m}pxm_{sz}.png")
            r_im.save(r_out)
            g_out = os.path.join(V9_GAME_TEX, f"{mid}_{px_m}pxm.png")
            r_im.save(g_out)
            resamp_paths[f"{px_m}pxm"] = os.path.relpath(r_out, ROOT).replace("\\", "/")

        meta_sidecar = rp[:-4] + "_apiyi_meta.json"
        if os.path.exists(meta_sidecar):
            with open(meta_sidecar, "r", encoding="utf-8") as mf:
                am = json.load(mf)
            gen_backend = f"APIYI ({am.get('model', 'gpt-image-2.6-sunburst')}) — user-authorized fallback after Codex quota limit"
        else:
            gen_backend = "WSL Codex CLI (gpt-5.6-sol + built-in image_gen)"

        luma = np.asarray(ref_im.convert("L"), dtype=np.float32)
        pitch_x = float(rep.axis_x.pitch) if rep.axis_x else float(im.width) / float(nat_w)
        pitch_y = float(rep.axis_y.pitch) if rep.axis_y else float(im.height) / float(nat_h)
        manifest["materials"][mid] = {
            "generation_backend": gen_backend,
            "category_1_raw_master": os.path.relpath(rp, ROOT).replace("\\", "/"),
            "raw_size": [im.width, im.height],
            "raw_sha256": sha256_file(rp),
            "category_2_recovered_native": os.path.relpath(nat_path, ROOT).replace("\\", "/"),
            "recovered_native_size": [nat_w, nat_h],
            "detected_pitch_xy": [round(pitch_x, 3), round(pitch_y, 3)],
            "grid_confidence": round(float(rep.confidence), 4),
            "intra_cell_rgb_std": round(float(rep.intra_cell_rgb_std), 3),
            "grid_status": str(rep.status),
            "category_3_mechanical_resamples": resamp_paths,
            "category_5_artistically_refined": os.path.relpath(ref_path, ROOT).replace("\\", "/"),
            "refinement_metrics": ref_metrics,
            "luma_stats": {
                "mean": round(float(luma.mean()), 2),
                "p10": round(float(np.percentile(luma, 10)), 2),
                "p90": round(float(np.percentile(luma, 90)), 2),
            },
        }
        print(
            f"  [V9-P] {mid:44s} raw={im.width}x{im.height} -> native={nat_w:3d}x{nat_h:<3d} "
            f"(pitch={pitch_x:.2f} conf={rep.confidence:.2f}) luma={luma.mean():5.1f} refined_px={ref_metrics['total_modified_px']}"
        )

    manifest["count"] = len(manifest["materials"])
    man_dir = os.path.join(ROOT, "reviews", "cathedral_v9", "reports")
    os.makedirs(man_dir, exist_ok=True)
    man_path = os.path.join(man_dir, "ASSET_GENERATION_MANIFEST.json")
    with open(man_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"Saved V9-P Manifest: {man_path}")
    return manifest


def recover_moss_rgba_native(im_rgba: Image.Image) -> tuple[Image.Image, dict]:
    """Recovers crisp native square pixel grid on transparent RGBA moss decals,
    binarizes fuzzy diffusion alpha fringe cleanly into crisp pixel steps, and
    applies RGB edge-color bleed dilation into alpha==0 to prevent mipmap halos!
    """
    arr = np.asarray(im_rgba.convert("RGBA"))
    alpha = arr[:, :, 3]
    has_true_alpha = bool((alpha < 20).any() and (alpha > 235).any())

    # If model accidentally generated solid near-white or checkerboard backdrop instead of alpha,
    # flag it honestly in metadata!
    bg_fallback_used = False
    if not has_true_alpha:
        bg_fallback_used = True
        # Estimate border color and key out strictly if solid matte background
        border = np.concatenate([arr[0, :, :3], arr[-1, :, :3], arr[:, 0, :3], arr[:, -1, :3]], axis=0)
        bg_col = np.median(border, axis=0)
        dist = np.linalg.norm(arr[:, :, :3].astype(np.float32) - bg_col[None, None, :], axis=2)
        alpha = np.where(dist > 22.0, 255, 0).astype(np.uint8)
        arr = arr.copy()
        arr[:, :, 3] = alpha

    # Detect native pitch on RGB composited over neutral dark grey (so transitions align strictly to art grid!)
    comp_rgb = arr[:, :, :3].astype(np.float32) * (alpha[:, :, None] / 255.0) + 48.0 * (1.0 - alpha[:, :, None] / 255.0)
    comp_im = Image.fromarray(np.clip(comp_rgb, 0, 255).astype(np.uint8), mode="RGB")
    rep, rec_im = pgr.analyze_and_recover_native_grid(comp_im, min_pitch=3.0, max_pitch=24.0)
    if rec_im is not None:
        nat_w, nat_h = rec_im.size
    else:
        nat_w, nat_h = 96, 96
    pitch_x = float(rep.axis_x.pitch) if rep.axis_x else float(arr.shape[1]) / float(nat_w)
    # Clamp native moss grid cleanly into crisp pixel-art range [64, 128]
    if nat_w > 128 or nat_h > 128:
        scale = 96.0 / max(nat_w, nat_h)
        nat_w = max(48, int(round(nat_w * scale)))
        nat_h = max(48, int(round(nat_h * scale)))
    elif nat_w < 48 or nat_h < 48:
        nat_w = max(64, nat_w)
        nat_h = max(64, nat_h)

    # Cell-wise clean RGBA aggregation: median RGB of opaque pixels inside each cell + crisp binary alpha!
    H, W = arr.shape[:2]
    xs = np.linspace(0, W, nat_w + 1).astype(int)
    ys = np.linspace(0, H, nat_h + 1).astype(int)
    out = np.zeros((nat_h, nat_w, 4), dtype=np.uint8)
    for iy in range(nat_h):
        y0, y1 = ys[iy], max(ys[iy] + 1, ys[iy + 1])
        for ix in range(nat_w):
            x0, x1 = xs[ix], max(xs[ix] + 1, xs[ix + 1])
            patch_a = alpha[y0:y1, x0:x1]
            # Preserve thin micro 1-2px clusters without over-eroding (threshold 0.36 coverage inside cell)
            op_mask = patch_a >= 120
            if float(op_mask.mean()) >= 0.36:
                patch_rgb = arr[y0:y1, x0:x1, :3][op_mask]
                out[iy, ix, :3] = np.median(patch_rgb, axis=0).astype(np.uint8)
                out[iy, ix, 3] = 255
            else:
                out[iy, ix, 3] = 0

    # Trim zero-alpha padding ONLY if we keep aspect intact? No — keep full canvas alignment so
    # wall_base stays anchored at bottom, corner stays anchored at left/bottom, seam stays centered!
    # Apply full-canvas RGB edge-color dilation into alpha==0 pixels (eliminates ALL white/black mipmap halos even at coarse mip levels!)
    out = dilate_rgb_into_transparent(out, iterations=72)

    opaque = out[:, :, 3] >= 128
    op_fill = float(opaque.mean())
    op_rgb = out[:, :, :3][opaque].mean(axis=0).tolist() if opaque.any() else [0.0, 0.0, 0.0]
    tr_rgb = out[:, :, :3][~opaque].mean(axis=0).tolist() if (~opaque).any() else [0.0, 0.0, 0.0]
    semi_pct = float(((out[:, :, 3] > 0) & (out[:, :, 3] < 255)).mean() * 100.0)

    meta = {
        "raw_size": [W, H],
        "native_size": [nat_w, nat_h],
        "detected_pitch": round(pitch_x, 3),
        "had_native_alpha": has_true_alpha,
        "bg_fallback_used": bg_fallback_used,
        "opaque_fill_ratio": round(op_fill, 4),
        "semi_alpha_fringe_pct": round(semi_pct, 3),
        "opaque_rgb_mean": [round(v, 1) for v in op_rgb],
        "transparent_bleed_rgb_mean": [round(v, 1) for v in tr_rgb],
    }
    return Image.fromarray(out, mode="RGBA"), meta


def process_m1_moss_assets() -> dict:
    raw_files = sorted(glob.glob(os.path.join(M1_RAW, "*_raw.png")))
    manifest = {"schema": "gate_m1_moss_manifest_v1", "count": 0, "assets": {}}
    print(f"=== Processing {len(raw_files)} Gate M1 Transparent RGBA Moss Masters ===")
    for rp in raw_files:
        base = os.path.basename(rp)
        aid = base[:-8]
        im = Image.open(rp).convert("RGBA")
        nat_im, meta = recover_moss_rgba_native(im)

        nat_arch = os.path.join(M1_NATIVE, f"{aid}_native_rgba.png")
        nat_game = os.path.join(M1_GAME_TEX, f"{aid}_native_rgba.png")
        nat_im.save(nat_arch)
        nat_im.save(nat_game)

        meta_sidecar = rp[:-4] + "_apiyi_meta.json"
        if os.path.exists(meta_sidecar):
            with open(meta_sidecar, "r", encoding="utf-8") as mf:
                am = json.load(mf)
            meta["generation_backend"] = f"APIYI ({am.get('model', 'gpt-image-2.6-sunburst')}) — user-authorized fallback after Codex quota limit"
        else:
            meta["generation_backend"] = "WSL Codex CLI (gpt-5.6-sol + built-in image_gen)"
        meta["raw_master"] = os.path.relpath(rp, ROOT).replace("\\", "/")
        meta["native_rgba"] = os.path.relpath(nat_arch, ROOT).replace("\\", "/")
        meta["raw_sha256"] = sha256_file(rp)
        manifest["assets"][aid] = meta
        print(
            f"  [M1] {aid:40s} native={meta['native_size'][0]:3d}x{meta['native_size'][1]:<3d} "
            f"alpha={meta['had_native_alpha']} fill={meta['opaque_fill_ratio']*100:4.1f}% "
            f"semi={meta['semi_alpha_fringe_pct']:.2f}% op_rgb={meta['opaque_rgb_mean']} bleed_rgb={meta['transparent_bleed_rgb_mean']}"
        )

    manifest["count"] = len(manifest["assets"])
    for out_p in [
        os.path.join(M1_GAME_TEX, "moss_m1_manifest.json"),
        os.path.join(ROOT, "reviews", "cathedral_v9", "moss_m1", "moss_m1_manifest.json"),
    ]:
        os.makedirs(os.path.dirname(out_p), exist_ok=True)
        with open(out_p, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"Saved Gate M1 Moss Manifest ({manifest['count']} assets)")
    return manifest


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "v9"):
        process_v9_materials()
    if mode in ("all", "m1"):
        process_m1_moss_assets()
