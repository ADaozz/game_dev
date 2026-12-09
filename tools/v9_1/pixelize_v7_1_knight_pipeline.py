# -*- coding: utf-8 -*-
"""V7.1 Cathedral Complete Texture Pixelization via the Exact Knight Gate A2 Pipeline.

Applies the exact four-stage methodology from:
  `assets/characters_and_weapons/combat_benchmark_01/gate_a2/editable_sources/gate_a2_pixel_pipeline.py`
to EVERY visible environment texture in `CathedralV71Sanctuary`:
  1. Source from untouched high-res raw masters (1024x1024 sunburst_raw when available,
     preserving V6/V7 tonal calibration so V7.1 Mode C lighting harmony stays 100% intact!).
  2. Feature-Preserving Cell Resample (`feature_preserving_resample`):
       - High-contrast edge cells (L_max - L_min >= thresh): protect 80th-pct selective bevel/gold/ray
         highlights OR 20th-pct recessed mortar/crevice/lead-came shadows!
       - Coherent smooth planes: take authentic 50th-pct MEDIAN luminance pixel (zero muddy BOX blur!).
       - Transparent RGBA assets (moss/ivy/banners): crisp binary alpha threshold (zero fuzzy fringe!).
  3. Per-Material Independent Palette Cohesion (`per_material_palette_cohesion`):
       - Classifies pixels into material-specific tonal/chroma families (stone, oak, brass/bronze,
         stained glass jewel families, royal purple velvet + gold embroidery, olive moss/ivy, parchment/sky)
       - Independently quantizes each family via MEDIANCUT so ZERO cross-material color bleed occurs!
  4. Cluster Hygiene & Non-Black Perimeter/Interior Rule:
       - Removes strictly isolated interior 1px stray noise while protecting selective 1px highlight glints
         & structural joints.
       - Lifts pure #000000 pixels to dark iron-slate (#14151A), matching Gate A2 Knight's non-black rule.
       - Regenerates crisp pixel-aligned Normal / Roughness / AO maps (zero inverted-albedo artifacts).

STRICT ISOLATION:
  - Outputs ONLY to `game/assets/textures/cathedral_v7_1_px/{tier1_knight_match,tier2_bold_px}/`
    and diagnostic review boards in `reviews/cathedral_v7_1_knight_px/`.
  - NEVER touches frozen `cathedral_v7/`, `cathedral_v6/`, `benchmark_v4/`, `cathedral_v2/`, or Knight sprites!
"""
from __future__ import annotations

import json
import math
import pathlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(r"D:\GameDev\game_dev")
RAW_V5 = ROOT / "assets" / "environment" / "cathedral_v5_sources" / "references" / "ai_art_masters"
TEX_V7 = ROOT / "game" / "assets" / "textures" / "cathedral_v7"
TEX_V6 = ROOT / "game" / "assets" / "textures" / "cathedral_v6"
TEX_V4 = ROOT / "game" / "assets" / "textures" / "benchmark_v4"
TEX_V2 = ROOT / "game" / "assets" / "textures" / "cathedral_v2"

OUT_TEX_ROOT = ROOT / "game" / "assets" / "textures" / "cathedral_v7_1_px"
REV_DIR = ROOT / "reviews" / "cathedral_v7_1_knight_px"

# ==============================================================================
# Pure-NumPy periodic image helpers (zero external scipy/cv2 failure risk)
# ==============================================================================
def np_gaussian_wrap(img2d: np.ndarray, sigma: float, wrap_x: bool = True, wrap_y: bool = True) -> np.ndarray:
    if sigma <= 0.1:
        return img2d.astype(np.float32).copy()
    r = max(1, int(math.ceil(sigma * 3.0)))
    xs = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-0.5 * (xs / sigma) ** 2)
    k /= k.sum()
    pad_x = np.pad(img2d.astype(np.float32), ((0, 0), (r, r)), mode="wrap" if wrap_x else "edge")
    tmp = np.zeros_like(img2d, dtype=np.float32)
    w = img2d.shape[1]
    for i in range(len(k)):
        tmp += k[i] * pad_x[:, i:i + w]
    pad_y = np.pad(tmp, ((r, r), (0, 0)), mode="wrap" if wrap_y else "edge")
    out = np.zeros_like(img2d, dtype=np.float32)
    h = img2d.shape[0]
    for i in range(len(k)):
        out += k[i] * pad_y[i:i + h, :]
    return out


def np_blackhat_wrap(img2d: np.ndarray, ksize: int, wrap_x: bool = True, wrap_y: bool = True) -> np.ndarray:
    r = ksize // 2
    p = np.pad(img2d, ((r, r), (r, r)), mode="wrap" if (wrap_x and wrap_y) else "edge")
    h, w = img2d.shape
    # Separable dilation -> erosion = morphological closing
    dil_x = np.maximum.reduce([p[:, i:i + w + 2 * r] for i in range(2 * r + 1)]) if False else None
    # Clean exact separable 1D max/min
    px = np.pad(img2d, ((0, 0), (r, r)), mode="wrap" if wrap_x else "edge")
    dx = np.maximum.reduce([px[:, i:i + w] for i in range(2 * r + 1)])
    py = np.pad(dx, ((r, r), (0, 0)), mode="wrap" if wrap_y else "edge")
    dil = np.maximum.reduce([py[i:i + h, :] for i in range(2 * r + 1)])
    ex_p = np.pad(dil, ((0, 0), (r, r)), mode="wrap" if wrap_x else "edge")
    ex = np.minimum.reduce([ex_p[:, i:i + w] for i in range(2 * r + 1)])
    ey_p = np.pad(ex, ((r, r), (0, 0)), mode="wrap" if wrap_y else "edge")
    closed = np.minimum.reduce([ey_p[i:i + h, :] for i in range(2 * r + 1)])
    return np.maximum(0.0, closed - img2d)


def np_sobel(img2d: np.ndarray, wrap_x: bool = True, wrap_y: bool = True) -> tuple[np.ndarray, np.ndarray]:
    p = np.pad(img2d.astype(np.float32), ((1, 1), (1, 1)), mode="wrap" if (wrap_x and wrap_y) else "edge")
    gx = (p[:-2, 2:] + 2.0 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2.0 * p[1:-1, :-2] + p[2:, :-2])
    gy = (p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2.0 * p[:-2, 1:-1] + p[:-2, 2:])
    return gx, gy


def make_seamless_highres_np(arr: np.ndarray, ov_frac: float = 0.08, skip_thresh: float = 15.0) -> np.ndarray:
    """Toroidal high-res edge blend BEFORE pixelization so pixel clusters cross tile seams cleanly."""
    f = arr.astype(np.float32)
    h, w, _ = f.shape
    ex = float(np.mean(np.abs(f[:, 0] - f[:, -1])))
    ey = float(np.mean(np.abs(f[0, :] - f[-1, :])))
    out = f.copy()
    if ex > skip_thresh:
        bw = max(8, int(round(w * ov_frac)))
        for x in range(bw):
            t = 0.5 * (1.0 - x / float(bw))
            out[:, x] = f[:, x] * (1.0 - t) + f[:, w - 1 - x] * t
            out[:, w - 1 - x] = f[:, w - 1 - x] * (1.0 - t) + f[:, x] * t
    if ey > skip_thresh:
        tmp = out.copy()
        bh = max(8, int(round(h * ov_frac)))
        for y in range(bh):
            t = 0.5 * (1.0 - y / float(bh))
            out[y, :] = tmp[y, :] * (1.0 - t) + tmp[h - 1 - y, :] * t
            out[h - 1 - y, :] = tmp[h - 1 - y, :] * (1.0 - t) + tmp[y, :] * t
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def calibrate_v7_1_albedo(
    rgb: np.ndarray,
    target_p50: float,
    sat_scale: float = 1.0,
    highlight_cap: float = 212.0,
    purple_suppress: float = 0.0,
) -> np.ndarray:
    """Exact V6/V7 tonal calibration so V7.1 Mode C lighting balance remains 100% faithful."""
    f = rgb.astype(np.float32)
    lum = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]
    cur_p50 = float(np.median(lum))
    gain = target_p50 / max(cur_p50, 1.0)
    f = 16.0 + (f - 16.0) * gain
    if sat_scale != 1.0:
        l2 = (0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2])[:, :, None]
        f = l2 + (f - l2) * sat_scale
    if purple_suppress > 0.0:
        excess_rb = np.maximum(0.0, np.minimum(f[:, :, 0], f[:, :, 2]) - f[:, :, 1])
        f[:, :, 0] -= excess_rb * purple_suppress * 0.6
        f[:, :, 2] -= excess_rb * purple_suppress
    l3 = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]
    over = np.maximum(0.0, l3 - highlight_cap)
    if over.max() > 0.1:
        scale_hi = (highlight_cap + over * 0.35) / np.maximum(l3, 1.0)
        f *= np.where(l3 > highlight_cap, scale_hi, 1.0)[:, :, None]
    return np.clip(np.round(f), 16, 234).astype(np.uint8)


# ==============================================================================
# STAGE 2: EXACT GATE A2 KNIGHT FEATURE-PRESERVING CELL RESAMPLE
# (Adapted directly from gate_a2_pixel_pipeline.py lines 130-224)
# ==============================================================================
def feature_preserving_resample_env(
    src_im: Image.Image,
    target_w: int,
    target_h: int,
    has_alpha: bool = False,
    coverage_thresh: float = 0.44,
    contrast_thresh: float = 46.0,
    hi_lum: float = 152.0,
    dark_lum: float = 46.0,
) -> Image.Image:
    """Reconstructs target native pixel grid using Gate A2 Knight cell-luminance ranking:
      - High-contrast cells (L_max - L_min >= contrast_thresh): protects 80th-pct selective bevel/gold/ray
        highlights or 20th-pct dark mortar/crevice/lead-came trenches!
      - Broad smooth planes: picks authentic 50th-pct median luminance pixel (zero blurry BOX wash!).
      - RGBA cutouts: crisp binary alpha threshold eliminating soft anti-aliased fringes!
    """
    rgba = src_im.convert("RGBA") if has_alpha else src_im.convert("RGB")
    arr = np.asarray(rgba)
    sh, sw = arr.shape[:2]
    if sw == target_w and sh == target_h:
        return rgba.copy()

    out = np.zeros((target_h, target_w, 4 if has_alpha else 3), dtype=np.uint8)
    scale_x = sw / float(target_w)
    scale_y = sh / float(target_h)

    # Precompute BT.709 luminance exactly as Gate A2 Knight pipeline!
    lum_full = 0.2126 * arr[:, :, 0].astype(np.float32) + 0.7152 * arr[:, :, 1].astype(np.float32) + 0.0722 * arr[:, :, 2].astype(np.float32)

    for ty in range(target_h):
        sy0 = int(math.floor(ty * scale_y))
        sy1 = min(sh, max(sy0 + 1, int(math.ceil((ty + 1) * scale_y))))
        for tx in range(target_w):
            sx0 = int(math.floor(tx * scale_x))
            sx1 = min(sw, max(sx0 + 1, int(math.ceil((tx + 1) * scale_x))))

            cell = arr[sy0:sy1, sx0:sx1]
            clum = lum_full[sy0:sy1, sx0:sx1]

            if has_alpha:
                mask = cell[:, :, 3] >= 128
                total = cell.shape[0] * cell.shape[1]
                n = int(mask.sum())
                if n / max(1, total) < coverage_thresh:
                    continue
                rgb_pts = cell[:, :, :3][mask]
                l_pts = clum[mask]
            else:
                rgb_pts = cell.reshape(-1, 3)
                l_pts = clum.reshape(-1)
                n = len(l_pts)

            order = np.argsort(l_pts)
            l_min = float(l_pts[order[0]])
            l_max = float(l_pts[order[-1]])
            l_med = float(l_pts[order[n // 2]])

            if (l_max - l_min) >= contrast_thresh:
                bright_cnt = int((l_pts >= hi_lum).sum())
                dark_cnt = int((l_pts <= dark_lum).sum())
                if bright_cnt >= max(1, int(n * 0.24)) and l_med >= 70.0:
                    chosen_i = order[min(n - 1, int(n * 0.80))]
                elif dark_cnt >= max(1, int(n * 0.28)) and l_med <= 84.0:
                    chosen_i = order[max(0, int(n * 0.20))]
                else:
                    chosen_i = order[n // 2]
            else:
                chosen_i = order[n // 2]

            r, g, b = rgb_pts[chosen_i]
            if has_alpha:
                out[ty, tx] = (r, g, b, 255)
            else:
                out[ty, tx] = (r, g, b)

    return Image.fromarray(out, "RGBA" if has_alpha else "RGB")


# ==============================================================================
# STAGE 3: EXACT GATE A2 PER-MATERIAL INDEPENDENT PALETTE COHESION
# (Adapted directly from gate_a2_pixel_pipeline.py lines 226-335)
# ==============================================================================
def classify_env_pixel(r: int, g: int, b: int, family_mode: str) -> str:
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if family_mode == "stone":
        if lum <= 52:
            return "deep_crevice"
        if lum >= 164:
            return "bevel_highlight"
        if b > r + 7:
            return "cool_slate"
        if r > b + 9:
            return "warm_limestone"
        return "neutral_stone"
    elif family_mode == "oak":
        if lum <= 36:
            return "deep_grain"
        if lum >= 104:
            return "worn_edge"
        if r > b + 16:
            return "warm_oak"
        return "aged_walnut"
    elif family_mode == "metal":
        if lum <= 48:
            return "bronze_shadow"
        if g > r * 0.92 and g > b + 8 and lum < 130:
            return "verdigris_patina"
        if lum >= 162:
            return "glint_peak"
        return "antique_brass"
    elif family_mode == "glass":
        if lum <= 34:
            return "lead_came"
        if r > b + 28 and g > b + 16 and lum >= 100:
            return "amber_gold"
        if b > r + 24 and b > g + 10:
            return "sapphire_blue"
        if r > g + 22 and b > g + 16:
            return "violet_magenta"
        if lum >= 188:
            return "sun_highlight"
        return "ivory_figure"
    elif family_mode == "fabric":
        if r > b + 22 and g > b + 12 and lum >= 78:
            return "gold_embroidery"
        if lum <= 36:
            return "velvet_shadow"
        if lum >= 108:
            return "violet_lit"
        return "royal_purple"
    elif family_mode == "moss":
        if lum <= 44:
            return "wet_core"
        if r > g + 4 and lum >= 68:
            return "dry_ochre"
        if lum >= 108:
            return "sprout_tip"
        return "mature_olive"
    elif family_mode == "parchment":
        if lum <= 85:
            return "ink_line"
        if r > g + 25 and r > b + 25:
            return "crimson_rubric"
        if r > b + 35 and g > b + 22:
            return "gold_initial"
        return "vellum_page"
    else:  # sky
        if lum <= 40:
            return "night_zenith"
        if lum >= 115:
            return "horizon_glow"
        return "dusk_cloud"


FAMILY_BUDGETS = {
    "stone":     {"deep_crevice": 5, "cool_slate": 6, "neutral_stone": 9, "warm_limestone": 6, "bevel_highlight": 5},
    "oak":       {"deep_grain": 5, "aged_walnut": 7, "warm_oak": 7, "worn_edge": 5},
    "metal":     {"bronze_shadow": 5, "verdigris_patina": 5, "antique_brass": 9, "glint_peak": 5},
    "glass":     {"lead_came": 4, "sapphire_blue": 8, "violet_magenta": 9, "amber_gold": 8, "ivory_figure": 6, "sun_highlight": 4},
    "fabric":    {"velvet_shadow": 5, "royal_purple": 8, "violet_lit": 5, "gold_embroidery": 7},
    "moss":      {"wet_core": 4, "mature_olive": 7, "sprout_tip": 4, "dry_ochre": 4},
    "parchment": {"ink_line": 4, "crimson_rubric": 4, "gold_initial": 4, "vellum_page": 6},
    "sky":       {"night_zenith": 6, "dusk_cloud": 8, "horizon_glow": 6},
}


def per_material_palette_cohesion_env(im: Image.Image, family_mode: str, has_alpha: bool = False) -> Image.Image:
    """Independent per-family MEDIANCUT quantization matching Gate A2 Knight's palette discipline."""
    out = im.copy()
    w, h = out.size
    px = out.load()
    buckets: dict[str, list[tuple[int, int, int, int, int]]] = {}

    for y in range(h):
        for x in range(w):
            if has_alpha:
                r, g, b, a = px[x, y]
                if a < 128:
                    continue
            else:
                r, g, b = px[x, y]
            fam = classify_env_pixel(r, g, b, family_mode)
            buckets.setdefault(fam, []).append((x, y, r, g, b))

    budgets = FAMILY_BUDGETS[family_mode]
    for fam, pts in buckets.items():
        k = budgets.get(fam, 6)
        if len(pts) <= k:
            continue
        strip = Image.new("RGB", (len(pts), 1))
        strip.putdata([(r, g, b) for (_, _, r, g, b) in pts])
        q = strip.quantize(colors=k, method=Image.Quantize.MEDIANCUT).convert("RGB")
        qdata = list(q.getdata())
        for (x, y, _, _, _), (qr, qg, qb) in zip(pts, qdata):
            if has_alpha:
                px[x, y] = (qr, qg, qb, 255)
            else:
                px[x, y] = (qr, qg, qb)
    return out


# ==============================================================================
# STAGE 4: EXACT GATE A2 CLUSTER HYGIENE & NON-BLACK RULE
# ==============================================================================
def clean_clusters_and_lift_blacks(
    im: Image.Image,
    has_alpha: bool = False,
    wrap_x: bool = True,
    wrap_y: bool = True,
    passes: int = 1,
    protect_luma_hi: float = 172.0,
    protect_luma_lo: float = 42.0,
) -> Image.Image:
    """Removes strictly isolated 1px stray speckles while protecting deliberate 1px bevel highlights
    and recessed mortar/lead trenches, plus lifts pure #000000 to Gate A2 dark iron (#14151A).
    """
    cur = im.copy()
    w, h = cur.size
    for _ in range(passes):
        snap = cur.copy().load()
        dst = cur.load()
        for y in range(h):
            for x in range(w):
                if has_alpha and snap[x, y][3] == 0:
                    continue
                n4 = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if wrap_x:
                        nx %= w
                    if wrap_y:
                        ny %= h
                    if 0 <= nx < w and 0 <= ny < h:
                        c = snap[nx, ny]
                        if (not has_alpha) or c[3] > 0:
                            n4.append(c[:3])
                if has_alpha and len(n4) == 0:
                    dst[x, y] = (0, 0, 0, 0)
                    continue
                if len(n4) >= 3:
                    me = snap[x, y][:3]
                    lum = 0.2126 * me[0] + 0.7152 * me[1] + 0.0722 * me[2]
                    # Protect intentional highlights & deep lead/mortar lines (just like Knight's silver glints!)
                    if lum >= protect_luma_hi or lum <= protect_luma_lo:
                        continue
                    if me not in n4:
                        most_c, cnt = Counter(n4).most_common(1)[0]
                        if cnt >= 2:
                            dst[x, y] = (*most_c, 255) if has_alpha else most_c

    # Gate A2 non-black rule: lift pure #000000..#0A0A0A to rich dark slate-iron (#14151A)
    dst = cur.load()
    for y in range(h):
        for x in range(w):
            c = dst[x, y]
            if has_alpha:
                if c[3] == 0:
                    continue
                if c[0] <= 10 and c[1] <= 10 and c[2] <= 10:
                    dst[x, y] = (20, 21, 26, 255)
            else:
                if c[0] <= 10 and c[1] <= 10 and c[2] <= 10:
                    dst[x, y] = (20, 21, 26)
    return cur


def derive_pixel_aligned_pbr(
    alb_rgb: np.ndarray,
    wrap_x: bool = True,
    wrap_y: bool = True,
    normal_relief: float = 1.45,
    rough_lo: float = 0.74,
    rough_hi: float = 0.92,
    rough_mortar: float = 0.96,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Derives physically-motivated pixel-aligned Normal, Roughness, AO (zero noisy inverted-albedo height)."""
    lum = (0.299 * alb_rgb[:, :, 0] + 0.587 * alb_rgb[:, :, 1] + 0.114 * alb_rgb[:, :, 2]).astype(np.float32) / 255.0
    k_w = max(5, int(round(alb_rgb.shape[1] / 26.0)) | 1)
    k_f = max(3, int(round(alb_rgb.shape[1] / 52.0)) | 1)
    bh_w = np_blackhat_wrap(lum, k_w, wrap_x, wrap_y)
    bh_f = np_blackhat_wrap(lum, k_f, wrap_x, wrap_y)
    joint_mask = np.clip((bh_w * 0.65 + bh_f * 0.45 - 0.04) / 0.16, 0.0, 1.0)
    joint_soft = np_gaussian_wrap(joint_mask, 0.9, wrap_x, wrap_y)
    meso = np_gaussian_wrap(lum, 1.2, wrap_x, wrap_y)
    height = np.clip(0.78 - joint_soft * 0.62 + (meso - float(meso.mean())) * 0.22, 0.0, 1.0)

    gx, gy = np_sobel(height, wrap_x, wrap_y)
    nx = -gx * normal_relief * 0.35
    ny = gy * normal_relief * 0.35
    nz = np.ones_like(height)
    nl = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nrm = np.stack([(nx / nl) * 0.5 + 0.5, (ny / nl) * 0.5 + 0.5, (nz / nl) * 0.5 + 0.5], axis=2)

    ao = np.clip(1.0 - joint_soft * 0.52, 0.48, 1.0)
    rgh = np.clip(rough_lo + (rough_hi - rough_lo) * (1.0 - meso * 0.55) + joint_soft * (rough_mortar - rough_hi), rough_lo, rough_mortar)

    u8 = lambda a: np.clip(np.round(a * 255.0), 0, 255).astype(np.uint8)
    return u8(nrm), u8(rgh), u8(ao)


def retune_brass_np(arr: np.ndarray) -> np.ndarray:
    f = arr.astype(np.float32)
    r, g, b = f[:, :, 0], f[:, :, 1], f[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    dark_w = np.clip((110.0 - lum) / 85.0, 0.0, 1.0)
    return np.clip(np.round(np.stack([r * 0.93 - dark_w * 6.0, g * 1.02 + dark_w * 2.0, b * 0.86 + dark_w * 5.0], axis=2)), 8, 238).astype(np.uint8)


def build_tier(tier_name: str, stone_px: int, med_px: int, glass_c_wh: tuple[int, int], glass_s_wh: tuple[int, int],
               brass_px: int, arm_px: int, banner_wh: tuple[int, int], altar_c_wh: tuple[int, int],
               moss_scale: float, ivy_wh: tuple[int, int], sky_wh: tuple[int, int], parch_px: int) -> dict:
    out_dir = OUT_TEX_ROOT / tier_name
    out_dir.mkdir(parents=True, exist_ok=True)
    stats = {"tier": tier_name, "stone_px": stone_px, "textures": {}}

    # 1. ALL 11 STONE / FLOOR / OAK / MEDALLION MASTERS (directly from 1024x1024 raw sunburst masters!)
    stone_jobs = [
        # (out_prefix, raw_file, family, res, wrap, p50, sat, hcap, psup, nrel, rlo, rhi, rmor)
        ("v6_wall_main",         RAW_V5 / "v5_wall_A_v2_sedimentary_sunburst_raw.png",    "stone", stone_px, True,  114.0, 0.90, 196.0, 0.50, 1.55, 0.80, 0.92, 0.96),
        ("v6_wall_weathered",    RAW_V5 / "v5_wall_cand_B_abbey_chiseled_sunburst_raw.png","stone", stone_px, True, 106.0, 0.92, 190.0, 0.50, 1.65, 0.82, 0.94, 0.97),
        ("v7_column_limestone",  RAW_V5 / "v7_column_limestone_sunburst_raw.png",         "stone", stone_px, True,  114.0, 0.90, 194.0, 0.55, 1.40, 0.84, 0.94, 0.97),
        ("v7_carved_limestone",  RAW_V5 / "v7_carved_limestone_sunburst_raw.png",         "stone", stone_px, True,  124.0, 0.88, 206.0, 0.55, 1.48, 0.80, 0.92, 0.96),
        ("v7_worn_stair_stone",  RAW_V5 / "v7_worn_stair_stone_sunburst_raw.png",         "stone", stone_px, True,  110.0, 0.90, 188.0, 0.55, 1.35, 0.72, 0.88, 0.96),
        ("v7_hero_altar_stone",  RAW_V5 / "v7_hero_altar_stone_sunburst_raw.png",         "stone", stone_px, True,  126.0, 0.86, 208.0, 0.55, 1.38, 0.74, 0.88, 0.95),
        ("v7_antique_oak",       RAW_V5 / "v7_antique_oak_sunburst_raw.png",              "oak",   stone_px, True,   66.0, 0.95, 138.0, 0.00, 1.45, 0.70, 0.86, 0.94),
        ("v6_floor_ceremonial",  RAW_V5 / "v5_floor_B_v2_ceremonial_sunburst_raw.png",    "stone", stone_px, True,  112.0, 0.88, 186.0, 0.40, 1.45, 0.72, 0.86, 0.96),
        ("v6_floor_slate",       RAW_V5 / "v5_floor_C_v2_slate_sunburst_raw.png",         "stone", stone_px, True,   86.0, 0.90, 164.0, 0.50, 1.40, 0.74, 0.88, 0.96),
        ("v6_floor_combat_calm", RAW_V5 / "v5_floor_C_v2_slate_sunburst_raw.png",         "stone", stone_px, True,  104.0, 0.80, 174.0, 0.50, 1.25, 0.75, 0.87, 0.96),
        ("v6_floor_medallion",   RAW_V5 / "v6_sun_eye_floor_medallion_sunburst_raw.png",  "stone", med_px,   False, 108.0, 0.86, 184.0, 0.40, 1.40, 0.72, 0.86, 0.96),
    ]

    for pref, raw_p, fam, res, is_tile, p50, sat, hcap, psup, nrel, rlo, rhi, rmor in stone_jobs:
        raw_np = np.asarray(Image.open(raw_p).convert("RGB"))
        if is_tile:
            raw_np = make_seamless_highres_np(raw_np, ov_frac=0.09, skip_thresh=15.0)
        # Apply V7.1 tonal harmonization BEFORE pixel quantization so discrete palette hits exact V7.1 brightness!
        cal_np = calibrate_v7_1_albedo(raw_np, p50, sat, hcap, psup)
        px_im = feature_preserving_resample_env(Image.fromarray(cal_np, "RGB"), res, res, has_alpha=False)
        px_im = per_material_palette_cohesion_env(px_im, fam, has_alpha=False)
        px_im = clean_clusters_and_lift_blacks(px_im, has_alpha=False, wrap_x=is_tile, wrap_y=is_tile, passes=1)
        alb_arr = np.asarray(px_im)
        nrm, rgh, ao = derive_pixel_aligned_pbr(alb_arr, is_tile, is_tile, nrel, rlo, rhi, rmor)

        px_im.save(out_dir / f"{pref}_albedo.png", optimize=True)
        Image.fromarray(nrm, "RGB").save(out_dir / f"{pref}_normal.png", optimize=True)
        Image.fromarray(rgh, "L").save(out_dir / f"{pref}_roughness.png", optimize=True)
        Image.fromarray(ao, "L").save(out_dir / f"{pref}_ao.png", optimize=True)
        u_cols = len(np.unique(alb_arr.reshape(-1, 3), axis=0))
        stats["textures"][pref] = {"size": [res, res], "colors": int(u_cols), "source": raw_p.name}
        print(f"[{tier_name}] {pref:24s} -> {res:3d}x{res:<3d} | {u_cols:2d} colors")

    # 2. METALS (Antique Brass & Armillary Atlas)
    for pref, src_p, res in [
        ("v7_antique_brass",   TEX_V7 / "v7_antique_brass_albedo.png",   brass_px),
        ("v7_armillary_atlas", TEX_V7 / "v7_armillary_atlas_albedo.png", arm_px),
    ]:
        src_im = Image.open(src_p).convert("RGB")
        px_im = feature_preserving_resample_env(src_im, res, res, has_alpha=False, contrast_thresh=40.0)
        px_im = per_material_palette_cohesion_env(px_im, "metal", has_alpha=False)
        px_im = clean_clusters_and_lift_blacks(px_im, has_alpha=False, wrap_x=True, wrap_y=True, passes=1)
        px_im.save(out_dir / f"{pref}_albedo.png", optimize=True)
        u_cols = len(np.unique(np.asarray(px_im).reshape(-1, 3), axis=0))
        stats["textures"][pref] = {"size": [res, res], "colors": int(u_cols), "source": src_p.name}
        print(f"[{tier_name}] {pref:24s} -> {res:3d}x{res:<3d} | {u_cols:2d} colors")

    # 3. STAINED GLASS TRIPTYCH (Center, Left, Right + aligned Mosaic!)
    for tag, (gw, gh) in [("center", glass_c_wh), ("left", glass_s_wh), ("right", glass_s_wh)]:
        src_alb = Image.open(TEX_V4 / f"glass_{tag}_albedo.png").convert("RGBA")
        # Stained glass is full-frame opaque rectangle with arch inside; treat as RGB for clean lead-came preservation
        px_alb = feature_preserving_resample_env(src_alb.convert("RGB"), gw, gh, has_alpha=False, contrast_thresh=38.0, dark_lum=40.0, hi_lum=165.0)
        px_alb = per_material_palette_cohesion_env(px_alb, "glass", has_alpha=False)
        px_alb = clean_clusters_and_lift_blacks(px_alb, has_alpha=False, wrap_x=False, wrap_y=False, passes=1, protect_luma_lo=45.0, protect_luma_hi=170.0)
        # Re-attach original alpha mask snapped to binary
        a_src = src_alb.getchannel("A").resize((gw, gh), Image.Resampling.NEAREST)
        rgba_out = px_alb.convert("RGBA")
        rgba_out.putalpha(a_src)
        rgba_out.save(out_dir / f"glass_{tag}_albedo.png", optimize=True)
        # Snap mosaic mask to matching native pixel grid!
        mos = Image.open(TEX_V4 / f"glass_{tag}_mosaic.png").resize((gw, gh), Image.Resampling.BOX)
        mos.save(out_dir / f"glass_{tag}_mosaic.png", optimize=True)
        u_cols = len(np.unique(np.asarray(px_alb).reshape(-1, 3), axis=0))
        stats["textures"][f"glass_{tag}"] = {"size": [gw, gh], "colors": int(u_cols), "source": f"glass_{tag}_albedo.png"}
        print(f"[{tier_name}] {'glass_' + tag:24s} -> {gw:3d}x{gh:<3d} | {u_cols:2d} colors")

    # 4. ROYAL VELVET BANNERS & ALTAR CLOTH (with binary alpha & snapped embroidery mask!)
    for pref, (fw, fh) in [("sacred_banner", banner_wh), ("altar_cloth", altar_c_wh)]:
        src_im = Image.open(TEX_V4 / f"{pref}_albedo.png").convert("RGBA")
        px_im = feature_preserving_resample_env(src_im, fw, fh, has_alpha=True, coverage_thresh=0.42, contrast_thresh=36.0)
        px_im = per_material_palette_cohesion_env(px_im, "fabric", has_alpha=True)
        px_im = clean_clusters_and_lift_blacks(px_im, has_alpha=True, wrap_x=False, wrap_y=False, passes=1)
        px_im.save(out_dir / f"{pref}_albedo.png", optimize=True)
        emb_p = TEX_V4 / f"{pref}_embroidery_mask.png"
        if emb_p.is_file():
            Image.open(emb_p).resize((fw, fh), Image.Resampling.NEAREST).save(out_dir / f"{pref}_embroidery_mask.png", optimize=True)
        arr = np.asarray(px_im)
        u_cols = len(np.unique(arr[:, :, :3][arr[:, :, 3] >= 128], axis=0))
        stats["textures"][pref] = {"size": [fw, fh], "colors": int(u_cols), "source": f"{pref}_albedo.png"}
        print(f"[{tier_name}] {pref:24s} -> {fw:3d}x{fh:<3d} | {u_cols:2d} colors")

    # 5. ALL 8 MOSS COLONIES & BOTH HANGING IVY VINES (Crisp binary-alpha Gate A2 pixel clusters!)
    moss_ids = [
        "moss_01_clump_large", "moss_02_clump_medium", "moss_03_wall_base", "moss_04_pier_plinth",
        "moss_05_seam_horiz", "moss_06_seam_corner", "moss_07_vertical_sill", "moss_08_vertical_corner",
    ]
    for mid in moss_ids:
        src_im = Image.open(TEX_V6 / f"v6_{mid}_rgba.png").convert("RGBA")
        mw = max(24, int(round(src_im.width * moss_scale)))
        mh = max(20, int(round(src_im.height * moss_scale)))
        px_im = feature_preserving_resample_env(src_im, mw, mh, has_alpha=True, coverage_thresh=0.40, contrast_thresh=34.0)
        px_im = per_material_palette_cohesion_env(px_im, "moss", has_alpha=True)
        px_im = clean_clusters_and_lift_blacks(px_im, has_alpha=True, wrap_x=False, wrap_y=False, passes=1)
        px_im.save(out_dir / f"v6_{mid}_rgba.png", optimize=True)
        arr = np.asarray(px_im)
        u_cols = len(np.unique(arr[:, :, :3][arr[:, :, 3] >= 128], axis=0))
        stats["textures"][f"v6_{mid}"] = {"size": [mw, mh], "colors": int(u_cols), "source": f"v6_{mid}_rgba.png"}

    for iv_name in ("ivy_px_a.png", "ivy_px_b.png"):
        src_im = Image.open(TEX_V4 / iv_name).convert("RGBA")
        px_im = feature_preserving_resample_env(src_im, ivy_wh[0], ivy_wh[1], has_alpha=True, coverage_thresh=0.38, contrast_thresh=36.0)
        px_im = per_material_palette_cohesion_env(px_im, "moss", has_alpha=True)
        px_im = clean_clusters_and_lift_blacks(px_im, has_alpha=True, wrap_x=False, wrap_y=False, passes=1)
        px_im.save(out_dir / iv_name, optimize=True)
        arr = np.asarray(px_im)
        u_cols = len(np.unique(arr[:, :, :3][arr[:, :, 3] >= 128], axis=0))
        stats["textures"][iv_name[:-4]] = {"size": list(ivy_wh), "colors": int(u_cols), "source": iv_name}

    # 6. ILLUMINATED PARCHMENT & EXTERIOR TWILIGHT SKY
    parch_src = Image.open(TEX_V6 / "v6_parchment_albedo.png").convert("RGB")
    parch_px_im = feature_preserving_resample_env(parch_src, parch_px, parch_px, has_alpha=False, contrast_thresh=35.0)
    parch_px_im = per_material_palette_cohesion_env(parch_px_im, "parchment", has_alpha=False)
    parch_px_im.save(out_dir / "v6_parchment_albedo.png", optimize=True)

    sky_src = Image.open(TEX_V2 / "exterior_sky_px.png").convert("RGB")
    sky_px_im = feature_preserving_resample_env(sky_src, sky_wh[0], sky_wh[1], has_alpha=False, contrast_thresh=40.0)
    sky_px_im = per_material_palette_cohesion_env(sky_px_im, "sky", has_alpha=False)
    sky_px_im = clean_clusters_and_lift_blacks(sky_px_im, has_alpha=False, wrap_x=True, wrap_y=False, passes=1)
    sky_px_im.save(out_dir / "exterior_sky_px.png", optimize=True)

    print(f"[{tier_name}] DONE — All V7.1 textures stylized with Gate A2 Knight pipeline -> {out_dir}")
    return stats


def build_texture_audit_board():
    """Side-by-side 4x NEAREST inspection of V7.1 Original vs Tier 1 (Knight-Match) vs Tier 2 (Bold Pixel)."""
    samples = [
        ("Wall Main",        TEX_V6 / "v6_wall_main_albedo.png",         "v6_wall_main_albedo.png"),
        ("Column Limestone", TEX_V7 / "v7_column_limestone_albedo.png",  "v7_column_limestone_albedo.png"),
        ("Floor Combat",     TEX_V6 / "v6_floor_combat_calm_albedo.png", "v6_floor_combat_calm_albedo.png"),
        ("Floor Medallion",  TEX_V6 / "v6_floor_medallion_albedo.png",   "v6_floor_medallion_albedo.png"),
        ("Hero Altar Stone", TEX_V7 / "v7_hero_altar_stone_albedo.png",  "v7_hero_altar_stone_albedo.png"),
        ("Center Glass",     TEX_V4 / "glass_center_albedo.png",         "glass_center_albedo.png"),
        ("Sacred Banner",    TEX_V4 / "sacred_banner_albedo.png",        "sacred_banner_albedo.png"),
        ("Antique Brass",    TEX_V7 / "v7_antique_brass_albedo.png",     "v7_antique_brass_albedo.png"),
    ]
    cw, ch = 220, 220
    pad, hdr = 14, 62
    W = pad + 170 + 3 * (cw + pad) + pad
    H = hdr + len(samples) * (ch + pad) + pad
    b = Image.new("RGB", (W, H), (16, 18, 22))
    d = ImageDraw.Draw(b)
    d.text((pad, 14), "V7.1 TEXTURES THROUGH KNIGHT GATE A2 PIXEL PIPELINE - CENTER CROP PIXEL-CLUSTER AUDIT", fill=(242, 236, 220))
    d.text((pad, 36), "Col 1: Original V7.1 (384-1024px) | Col 2: Tier 1 Knight-Match (160px stone, ~40-48px/m) | Col 3: Tier 2 Bold Pixel (112px stone, ~28-32px/m)", fill=(170, 182, 198))

    for ri, (name, orig_p, fn) in enumerate(samples):
        y = hdr + ri * (ch + pad)
        d.text((pad, y + 95), name, fill=(235, 225, 200))
        paths = [
            orig_p,
            OUT_TEX_ROOT / "tier1_knight_match" / fn,
            OUT_TEX_ROOT / "tier2_bold_px" / fn,
        ]
        for ci, p in enumerate(paths):
            x = pad + 170 + ci * (cw + pad)
            im = Image.open(p).convert("RGB")
            # Crop center 35% of each texture and enlarge NEAREST so identical world area is compared!
            w, h = im.size
            s = min(w, h)
            crop_s = max(16, int(round(s * 0.38)))
            cx, cy = w // 2, h // 2
            crop = im.crop((cx - crop_s // 2, cy - crop_s // 2, cx + crop_s // 2, cy + crop_s // 2))
            zoom = crop.resize((cw, ch), Image.Resampling.NEAREST)
            b.paste(zoom, (x, y))
            u_cols = len(np.unique(np.asarray(im).reshape(-1, 3), axis=0))
            d.rectangle([x, y, x + cw - 1, y + ch - 1], outline=(70, 80, 96))
            d.rectangle([x + 2, y + 2, x + cw - 3, y + 20], fill=(14, 16, 22))
            d.text((x + 6, y + 4), f"{w}x{h} | {u_cols}c", fill=(220, 230, 245))

    REV_DIR.mkdir(parents=True, exist_ok=True)
    out_p = REV_DIR / "00_v7_1_knight_pipeline_texture_audit.png"
    b.save(out_p, optimize=True)
    print(f"[AUDIT BOARD] Saved -> {out_p}")


def main():
    REV_DIR.mkdir(parents=True, exist_ok=True)
    s1 = build_tier(
        "tier1_knight_match",
        stone_px=160, med_px=256,
        glass_c_wh=(224, 448), glass_s_wh=(144, 294),
        brass_px=128, arm_px=256,
        banner_wh=(84, 212), altar_c_wh=(52, 98),
        moss_scale=0.58, ivy_wh=(72, 174), sky_wh=(256, 160), parch_px=64,
    )
    s2 = build_tier(
        "tier2_bold_px",
        stone_px=112, med_px=192,
        glass_c_wh=(160, 320), glass_s_wh=(104, 212),
        brass_px=96, arm_px=192,
        banner_wh=(64, 160), altar_c_wh=(42, 78),
        moss_scale=0.42, ivy_wh=(54, 130), sky_wh=(192, 120), parch_px=48,
    )
    (REV_DIR / "v7_1_knight_px_manifest.json").write_text(json.dumps({"tiers": [s1, s2]}, indent=2), encoding="utf-8")
    build_texture_audit_board()


if __name__ == "__main__":
    main()
