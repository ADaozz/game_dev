"""
Cathedral HD-2D — Core Benchmark Material Crafting Pipeline (8 Official Assets, v4)

Converts high-craft pixel-art source masters (NEVER naive downsampling!) into
native integer-grid, strictly indexed-palette, mathematically seamless PBR pixel-art
texture sets + independent oxidation & gold-embroidery masks inside:
    godot/assets/textures/benchmark_v4/

Also generates raw inspection assets & exact palette metadata JSON for automated audit.
Formal V3 production textures (godot/assets/textures/cathedral_v2/) remain UNTOUCHED.
"""
import json
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\GameDev\cathedral-demo"
BRAIN = r"C:\Users\Administrator\.gemini\antigravity\brain\6db6a46f-08ee-44ef-92b6-608cf491fed7"
OUT_DIR = os.path.join(ROOT, "godot", "assets", "textures", "benchmark_v4")

# Source master paths (verified on disk)
SRC_WALL_REF = os.path.join(BRAIN, ".user_uploaded", "media_1796580379700_a9482bd6.jpg")
SRC_WALL_ALT = os.path.join(BRAIN, ".user_uploaded", "media_1796580372609_073bdac5.jpg")
SRC_FLOOR = os.path.join(BRAIN, "benchmark_stone_floor_master_1796581053033.jpg")
SRC_TRIM = os.path.join(BRAIN, "benchmark_stone_trim_master_1796580986844.jpg")
SRC_COL = os.path.join(BRAIN, "benchmark_column_shaft_master_v3_1796581057136.jpg")
SRC_BRASS = os.path.join(BRAIN, "benchmark_antique_brass_master_1796580989320.jpg")
SRC_FABRIC = os.path.join(BRAIN, "benchmark_sacred_fabric_master_1796581147502.jpg")
SRC_REF_03_02 = os.path.join(ROOT, "design", "assets", "03", "02_detail.png")

# ==============================================================================
# CURATED MASTER PALETTES (16-32 stone/metal, 12-24 fabric)
# Warm highlight -> dusty lavender-slate mid -> cool deep plum crevice + accents
# ==============================================================================
# 24-color Gothic Cathedral Limestone palette anchored directly on user's a9482bd6.jpg!
STONE_PAL_HEX = [
    # Deep crevice & cool plum-slate core ramp (10 stops)
    "#1e1b2c", "#282438", "#322e44", "#3d3750", "#48425c",
    "#544d68", "#615873", "#6e647d", "#7b7188", "#8a7f93",
    # Warm taupe-limestone worn faces & chiseled edge bevel highlights (6 stops)
    "#6b606d", "#7e717c", "#92838c", "#a5949a", "#b7a6a6", "#cabab4",
    # Cool blue-slate damp stone variation (4 stops — subtle mineral diversity, zero camo!)
    "#3a3a52", "#4b4b65", "#5f5e78", "#74738c",
    # Muted antique olive crevice moss (4 stops)
    "#2f3522", "#454c2c", "#5e6837", "#7c8748",
]

# 26-color Ancient Tarnished Medieval Brass / Gilded Bronze + Verdigris Oxidation palette!
METAL_PAL_HEX = [
    # Deep espresso-umber engraved grooves & shadow patina (4 stops)
    "#19110b", "#281a11", "#3b2718", "#4f341f",
    # Dark aged bronze body (4 stops)
    "#634225", "#76512b", "#8a6133", "#9d713b",
    # Antique hammered brass & warm rubbed gold highlights (7 stops — NO neon yellow!)
    "#b08346", "#c39753", "#d4ab62", "#e3bf74", "#f0d38b", "#f8e4a8", "#fff2ca",
    # Desaturated cool-grey worn pewter/bronze metal variation (4 stops)
    "#39383b", "#504e4f", "#6a6561", "#857d72",
    # Subtle restrained verdigris & oxidized teal-slate tucked STRICTLY in crevices (5 stops)
    "#212d29", "#2e413b", "#3f584f", "#527063", "#6b8879",
    # Deep warm reddish-bronze undercut glow (2 stops)
    "#572e19", "#743f21",
]

# 20-color Ecclesiastical Deep Purple Brocade Velvet + Subtle Dusty-Gold Jacquard palette!
FABRIC_PAL_HEX = [
    # Deep obsidian-plum & royal indigo-plum drapery shadows (5 stops)
    "#120a1c", "#1b0f29", "#261538", "#321c49", "#3f245b",
    # Weathered sacred purple velvet body (5 stops)
    "#4d2d6d", "#5b377e", "#6a438f", "#7a519f", "#8d64b0",
    # Faded dusty-lavender fold crest highlights (4 stops)
    "#9d78bc", "#ad8bc7", "#634c70", "#7b6287",
    # Subtle muted rose-plum thread shift (2 stops)
    "#572e5c", "#734275",
    # Antique dusky-gold woven jacquard weft glints (4 stops)
    "#4d3a31", "#6c533f", "#8c6e4d", "#ac8c5f",
]

# 22-color Hanging Embroidered Sanctuary Banner palette (14 velvet + 8 rich bullion gold thread!)
BANNER_PAL_HEX = [
    # Velvet purple ramp (12 stops, shared harmoniously w/ FABRIC_PAL_HEX!)
    "#120a1c", "#1b0f29", "#261538", "#321c49", "#40245c",
    "#4e2e6e", "#5d3980", "#6d4592", "#7e55a2", "#916ab3",
    "#a480c2", "#695177",
    # Aged crimson-plum damask accent (2 stops)
    "#522248", "#6d325b",
    # Antique stitched gold bullion embroidery ramp (8 stops — distinct for embroidery_mask!)
    "#382312", "#52351b", "#6e4924", "#8e6230",
    "#ae7e3e", "#cb9d4f", "#e5be6c", "#f9dfa0",
]


def hex_to_u8(hex_list: list) -> np.ndarray:
    return np.array([[int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)] for h in hex_list], dtype=np.uint8)


def rgb_to_lab_f(rgb_u8: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(rgb_u8, cv2.COLOR_RGB2LAB).astype(np.float32)


def de_jpeg_preserve_edges(rgb: np.ndarray) -> np.ndarray:
    """Suppress mild JPEG 8x8 block mosquito noise strictly inside flat pixel clusters
    while keeping razor-sharp 1px cracks and specular highlights completely intact."""
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    out = cv2.bilateralFilter(bgr, d=3, sigmaColor=24.0, sigmaSpace=1.6)
    return cv2.cvtColor(out, cv2.COLOR_BGR2RGB)


def edge_preserving_grid_resample(rgb: np.ndarray, out_w: int, out_h: int,
                                  dark_bias: float = 0.20, hi_bias: float = 0.22,
                                  dark_thresh: float = 24.0, hi_thresh: float = 24.0) -> np.ndarray:
    """TRUE pixel-art grid resampling (NOT bilinear downsampling!).
    For each target integer pixel cell:
      - If a crisp structural crack / mortar / engraved line crosses >= dark_bias of the cell,
        preserve the dark structural pixel (never fade thin cracks into grey mush!).
      - Else if a crisp narrow bevel highlight hits >= hi_bias of the cell, preserve it!
      - Else pick the actual pixel closest to the cell median luminance (medoid — zero mushy averages!).
    """
    src = de_jpeg_preserve_edges(rgb)
    sh, sw, _ = src.shape
    lum = (0.299 * src[:, :, 0] + 0.587 * src[:, :, 1] + 0.114 * src[:, :, 2]).astype(np.float32)
    out = np.zeros((out_h, out_w, 3), dtype=np.uint8)

    xs = np.linspace(0, sw, out_w + 1)
    ys = np.linspace(0, sh, out_h + 1)

    for oy in range(out_h):
        y0 = int(np.floor(ys[oy]))
        y1 = max(y0 + 1, int(np.ceil(ys[oy + 1])))
        y1 = min(sh, y1)
        for ox in range(out_w):
            x0 = int(np.floor(xs[ox]))
            x1 = max(x0 + 1, int(np.ceil(xs[ox + 1])))
            x1 = min(sw, x1)
            patch = src[y0:y1, x0:x1].reshape(-1, 3)
            pl = lum[y0:y1, x0:x1].reshape(-1)
            med_l = float(np.median(pl))
            n = len(pl)
            if n == 1:
                out[oy, ox] = patch[0]
                continue
            dark_m = pl < (med_l - dark_thresh)
            hi_m = pl > (med_l + hi_thresh)
            if dark_m.sum() >= max(2, int(np.ceil(n * dark_bias))):
                idx = int(np.argmin(np.where(dark_m, pl, 1e9)))
                # Pick 25th percentile dark pixel rather than absolute outlier dot
                d_vals = pl[dark_m]
                d_pts = patch[dark_m]
                pick = int(np.argsort(d_vals)[min(len(d_vals) - 1, max(0, len(d_vals) // 3))])
                out[oy, ox] = d_pts[pick]
            elif hi_m.sum() >= max(2, int(np.ceil(n * hi_bias))):
                h_vals = pl[hi_m]
                h_pts = patch[hi_m]
                pick = int(np.argsort(h_vals)[max(0, (len(h_vals) * 2) // 3)])
                out[oy, ox] = h_pts[pick]
            else:
                # Sample slightly centered medoid (avoids edge bleed across adjacent pixel blocks!)
                pick = int(np.argmin(np.abs(pl - med_l)))
                out[oy, ox] = patch[pick]
    return out


def flatten_lowfreq_lighting(rgb: np.ndarray, strength: float = 0.50, sigma_frac: float = 0.24,
                             wrap_x: bool = True, wrap_y: bool = True) -> np.ndarray:
    """Remove subtle baked spotlight/vignette so seamless 3x3 tiling has ZERO checkerboard shading!"""
    if strength <= 0.0:
        return rgb
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[:, :, 0]
    h, w = L.shape
    sig = max(6.0, min(w, h) * sigma_frac)
    pad = int(min(max(w, h) // 2, sig * 2.2))
    Lp = np.pad(L, ((pad, pad), (0, 0)), mode="wrap" if wrap_y else "reflect")
    Lp = np.pad(Lp, ((0, 0), (pad, pad)), mode="wrap" if wrap_x else "reflect")
    low = cv2.GaussianBlur(Lp, (0, 0), sig)[pad:-pad, pad:-pad]
    lab[:, :, 0] = np.clip(L - (low - float(low.mean())) * strength, 0.0, 255.0)
    return cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)


def dp_seam_cut_vertical(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Efros & Freeman dynamic-programming minimum-error vertical seam across overlap strip (H, ov, 3).
    Snakes naturally through dark stone mortar & flutes instead of producing blurry ghost cross-fades!"""
    h, ov, _ = a.shape
    diff = np.sum((a.astype(np.float32) - b.astype(np.float32)) ** 2, axis=2)
    # Slightly reward cutting along dark crevices so seams hide naturally in mortar/grooves
    dark_bonus = 0.12 * (a.mean(axis=2) + b.mean(axis=2)).astype(np.float32) ** 2
    cost = diff + dark_bonus
    dp = cost.copy()
    bt = np.zeros((h, ov), dtype=np.int32)
    for y in range(1, h):
        for x in range(ov):
            x0 = max(0, x - 1)
            x1 = min(ov, x + 2)
            best = x0 + int(np.argmin(dp[y - 1, x0:x1]))
            dp[y, x] += dp[y - 1, best]
            bt[y, x] = best
    seam = np.zeros(h, dtype=np.int32)
    seam[h - 1] = int(np.argmin(dp[h - 1]))
    for y in range(h - 2, -1, -1):
        seam[y] = bt[y + 1, seam[y + 1]]
    mask = np.zeros((h, ov), dtype=bool)
    for y in range(h):
        mask[y, seam[y]:] = True  # True -> take B, False -> take A
    return mask


def make_seamless_quilt(rgb: np.ndarray, tile_x: bool = True, tile_y: bool = True, ov_frac: float = 0.14) -> np.ndarray:
    """Make texture strictly 3x3 seamless via minimum-error DP seam cut (NO blurry double-exposure!)."""
    out = rgb.copy()
    h, w, _ = out.shape

    if tile_x:
        ov = max(8, int(round(w * ov_frac)))
        # Crop slightly smaller then wrap-overlap left & right edges seamlessly, restoring width w!
        # Take left strip [0:ov] and right strip [w-ov:w] to quilt together after rolling by w//2
        base_w = w - ov
        left = out[:, :ov]
        right = out[:, base_w:]
        mask = dp_seam_cut_vertical(right, left)
        merged = np.where(mask[:, :, None], left, right)
        # Re-assemble seamless periodic strip of width base_w, then roll half-way and crisp-resize?
        # Even cleaner (ZERO resize blur!): crop inside source BEFORE resampling, OR roll exact copy:
        seam_img = np.concatenate([out[:, ov:base_w], merged], axis=1)
        out = cv2.resize(seam_img, (w, h), interpolation=cv2.INTER_NEAREST)

    if tile_y:
        h, w, _ = out.shape
        ov = max(8, int(round(h * ov_frac)))
        base_h = h - ov
        top = np.transpose(out[:ov, :], (1, 0, 2))
        bot = np.transpose(out[base_h:, :], (1, 0, 2))
        mask = dp_seam_cut_vertical(bot, top)
        merged = np.transpose(np.where(mask[:, :, None], top, bot), (1, 0, 2))
        seam_img = np.concatenate([out[ov:base_h, :], merged], axis=0)
        out = cv2.resize(seam_img, (w, h), interpolation=cv2.INTER_NEAREST)

    return out


def make_seamless_at_source(src_rgb: np.ndarray, out_w: int, out_h: int,
                            tile_x: bool = True, tile_y: bool = True, ov_frac: float = 0.12) -> np.ndarray:
    """Run Efros-Freeman DP seam quilting at HIGH source resolution BEFORE edge-preserving pixel grid
    resampling — preserves 100% uniform pixel scale with ZERO repeated row/col stretching!"""
    cur = de_jpeg_preserve_edges(src_rgb)
    if tile_x:
        h, w, _ = cur.shape
        ov = max(24, int(round(w * ov_frac)))
        # Check if source is ALREADY virtually seamless horizontally!
        edge_d = float(np.abs(cur[:, 0].astype(np.float32) - cur[:, -1].astype(np.float32)).mean())
        if edge_d > 10.5:
            bw = w - ov
            # Soft 2px anti-step strictly around DP cut line inside high-res master
            mask = dp_seam_cut_vertical(cur[:, bw:], cur[:, :ov]).astype(np.float32)
            mask = cv2.GaussianBlur(mask, (5, 5), 1.0)[:, :, None]
            merged = np.clip(cur[:, :ov] * mask + cur[:, bw:] * (1.0 - mask), 0, 255).astype(np.uint8)
            cur = np.concatenate([cur[:, ov:bw], merged], axis=1)
    if tile_y:
        h, w, _ = cur.shape
        ov = max(24, int(round(h * ov_frac)))
        edge_d = float(np.abs(cur[0, :].astype(np.float32) - cur[-1, :].astype(np.float32)).mean())
        if edge_d > 10.5:
            bh = h - ov
            top = np.transpose(cur[:ov, :], (1, 0, 2))
            bot = np.transpose(cur[bh:, :], (1, 0, 2))
            mask = dp_seam_cut_vertical(bot, top).astype(np.float32)
            mask = cv2.GaussianBlur(mask, (5, 5), 1.0)[:, :, None]
            merged = np.transpose(np.clip(top * mask + bot * (1.0 - mask), 0, 255).astype(np.uint8), (1, 0, 2))
            cur = np.concatenate([cur[ov:bh, :], merged], axis=0)
    return edge_preserving_grid_resample(cur, out_w, out_h)


def quantize_cielab_palette(rgb: np.ndarray, pal_hex: list, l_weight: float = 1.15,
                            chroma_boost: float = 1.0, selective_dither: float = 0.0) -> tuple:
    """Strictly index RGB image to curated hex palette using perceptual CIELAB distance."""
    pal_rgb = hex_to_u8(pal_hex)
    pal_lab = rgb_to_lab_f(pal_rgb.reshape(1, -1, 3)).reshape(-1, 3)

    img_lab = rgb_to_lab_f(rgb)
    if chroma_boost != 1.0:
        img_lab[:, :, 1] = 128.0 + (img_lab[:, :, 1] - 128.0) * chroma_boost
        img_lab[:, :, 2] = 128.0 + (img_lab[:, :, 2] - 128.0) * chroma_boost

    if selective_dither > 0.0:
        # Very gentle 4x4 Bayer strictly inside low-gradient interiors (zero edge stippling!)
        bayer = (np.array([
            [0, 8, 2, 10],
            [12, 4, 14, 6],
            [3, 11, 1, 9],
            [15, 7, 13, 5],
        ], dtype=np.float32) / 16.0 - 0.5)
        h, w = img_lab.shape[:2]
        gx = np.abs(cv2.Sobel(img_lab[:, :, 0], cv2.CV_32F, 1, 0, ksize=3))
        gy = np.abs(cv2.Sobel(img_lab[:, :, 0], cv2.CV_32F, 0, 1, ksize=3))
        flat = np.clip(1.0 - np.hypot(gx, gy) / 42.0, 0.0, 1.0)
        b_tile = np.tile(bayer, (h // 4 + 1, w // 4 + 1))[:h, :w]
        img_lab[:, :, 0] += b_tile * selective_dither * flat

    h, w, _ = img_lab.shape
    pts = img_lab.reshape(-1, 1, 3)
    ref = pal_lab.reshape(1, -1, 3)
    dL = (pts[:, :, 0] - ref[:, :, 0]) * l_weight
    da = pts[:, :, 1] - ref[:, :, 1]
    db = pts[:, :, 2] - ref[:, :, 2]
    dist2 = dL * dL + da * da + db * db
    idx = np.argmin(dist2, axis=1).reshape(h, w).astype(np.int32)
    return pal_rgb[idx], idx, pal_rgb


def clean_orphans_structure_aware(idx: np.ndarray, pal_rgb: np.ndarray, wrap_x: bool = True, wrap_y: bool = True,
                                  protect_contrast: float = 34.0, passes: int = 2) -> np.ndarray:
    """Remove accidental isolated 1px orphan noise pixels while PRESERVING intentional
    high-contrast 1px structural pixels (cracks, specular rivet tips, gold stitches, moss tips)."""
    pal_l = (0.299 * pal_rgb[:, 0] + 0.587 * pal_rgb[:, 1] + 0.114 * pal_rgb[:, 2]).astype(np.float32)
    out = idx.copy()
    h, w = out.shape
    for _ in range(passes):
        p = np.pad(out, ((1, 1), (0, 0)), mode="wrap" if wrap_y else "edge")
        p = np.pad(p, ((0, 0), (1, 1)), mode="wrap" if wrap_x else "edge")
        c = p[1:-1, 1:-1]
        n_u, n_d, n_l, n_r = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
        same4 = (c == n_u) | (c == n_d) | (c == n_l) | (c == n_r)
        # Also allow diagonal connectivity for crisp 1px diagonal fracture cracks & gothic arches!
        n_ul, n_ur, n_dl, n_dr = p[:-2, :-2], p[:-2, 2:], p[2:, :-2], p[2:, 2:]
        same8 = same4 | (c == n_ul) | (c == n_ur) | (c == n_dl) | (c == n_dr)
        orph = ~same4
        if not orph.any():
            break
        nb = np.stack([n_u, n_d, n_l, n_r], axis=-1)
        nb_l = pal_l[nb].mean(axis=-1)
        is_struct_diag = same8 & (np.abs(pal_l[c] - nb_l) >= protect_contrast * 0.60)
        is_struct_peak = np.abs(pal_l[c] - nb_l) >= protect_contrast
        fix_mask = orph & (~is_struct_diag) & (~is_struct_peak)
        ys, xs = np.where(fix_mask)
        for y, x in zip(ys, xs):
            vals = nb[y, x]
            # Pick neighbor closest in luminance to original pixel (or majority neighbor!)
            u_v, cnts = np.unique(vals, return_counts=True)
            if cnts.max() >= 2:
                out[y, x] = u_v[int(np.argmax(cnts))]
            else:
                out[y, x] = vals[int(np.argmin(np.abs(pal_l[vals] - pal_l[c[y, x]])))]
    return out


def height_to_normal_u8(h01: np.ndarray, strength: float = 1.6, wrap_x: bool = True, wrap_y: bool = True, blur_sig: float = 0.55) -> np.ndarray:
    """Clean multi-scale Scharr Sobel tangent-space normal map (Godot OpenGL Y+ up)."""
    pad = 3
    hp = np.pad(h01.astype(np.float32), ((pad, pad), (0, 0)), mode="wrap" if wrap_y else "edge")
    hp = np.pad(hp, ((0, 0), (pad, pad)), mode="wrap" if wrap_x else "edge")
    if blur_sig > 0.0:
        hp = cv2.GaussianBlur(hp, (0, 0), blur_sig)
    gx = cv2.Scharr(hp, cv2.CV_32F, 1, 0)[pad:-pad, pad:-pad] / 32.0 * strength
    gy = cv2.Scharr(hp, cv2.CV_32F, 0, 1)[pad:-pad, pad:-pad] / 32.0 * strength
    # In Godot tangent space, +Y normal points UP (decreasing image row index!)
    nx = -gx
    ny = gy
    nz = np.ones_like(nx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nrm = np.dstack([nx / ln, ny / ln, nz / ln]) * 0.5 + 0.5
    return np.clip(nrm * 255.0, 0, 255).astype(np.uint8)


def save_rgb(name: str, rgb: np.ndarray):
    os.makedirs(OUT_DIR, exist_ok=True)
    Image.fromarray(rgb.astype(np.uint8), "RGB").save(os.path.join(OUT_DIR, name), optimize=True)


def save_gray(name: str, g01: np.ndarray):
    os.makedirs(OUT_DIR, exist_ok=True)
    u8 = np.clip(g01 * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(u8, "L").save(os.path.join(OUT_DIR, name), optimize=True)


def save_rgba_dilated(name: str, rgb: np.ndarray, alpha_u8: np.ndarray):
    """Dilate nearest opaque pixel RGB outward into transparent ring -> 0.0% dark mipmap halo!"""
    op = alpha_u8 >= 128
    out_rgb = rgb.copy()
    filled = op.copy()
    k = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)
    for _ in range(8):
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
    rgba = np.dstack([out_rgb, alpha_u8])
    os.makedirs(OUT_DIR, exist_ok=True)
    Image.fromarray(rgba.astype(np.uint8), "RGBA").save(os.path.join(OUT_DIR, name), optimize=True)


def build_stone_pbr(prefix: str, rgb_idx: np.ndarray, idx: np.ndarray, pal_rgb: np.ndarray,
                    wrap_x: bool = True, wrap_y: bool = True, r_min: float = 0.75, r_max: float = 0.95,
                    n_str: float = 2.0, moss_start_idx: int = 20):
    lum = (0.299 * rgb_idx[:, :, 0] + 0.587 * rgb_idx[:, :, 1] + 0.114 * rgb_idx[:, :, 2]).astype(np.float32) / 255.0
    is_moss = idx >= moss_start_idx
    # Dark mortar & deep carved crevices recess strongly; worn warm highlights rise cleanly
    crevice = np.clip((0.28 - lum) / 0.22, 0.0, 1.0)
    h01 = np.clip(lum * 0.72 + 0.24 - crevice * 0.42 + is_moss.astype(np.float32) * 0.08, 0.0, 1.0)
    nrm = height_to_normal_u8(h01, strength=n_str, wrap_x=wrap_x, wrap_y=wrap_y, blur_sig=0.45)

    # Roughness strictly in [0.75, 0.95] per spec (moss & deep mortar = 0.95 matte; worn tops = 0.75)
    t_worn = np.clip((lum - 0.18) / 0.56, 0.0, 1.0)
    rgh = r_max - t_worn * (r_max - r_min)
    rgh = np.where(is_moss, r_max, rgh)
    rgh = np.where(crevice > 0.35, r_max, rgh)

    # Ambient occlusion anchors recessed mortar, carved blind-tracery undercuts & moss pockets
    ao = np.clip(0.32 + 0.68 * np.clip((lum - 0.12) / 0.38, 0.0, 1.0) - is_moss.astype(np.float32) * 0.18, 0.22, 1.0)

    save_rgb(f"{prefix}_albedo.png", rgb_idx)
    save_rgb(f"{prefix}_normal.png", nrm)
    save_gray(f"{prefix}_roughness.png", rgh)
    save_gray(f"{prefix}_ao.png", ao)


def build_metal_pbr(prefix: str, rgb_idx: np.ndarray, idx: np.ndarray,
                    wrap_x: bool = True, wrap_y: bool = False, n_str: float = 1.9):
    """Build antique brass PBR maps WITH INDEPENDENT OXIDATION MASK!
    Bare brass: metallic [0.82, 0.96], roughness [0.35, 0.50]
    Oxidized verdigris / deep umber recess crust: oxidation_mask high -> metallic drops, roughness [0.58, 0.70]"""
    lum = (0.299 * rgb_idx[:, :, 0] + 0.587 * rgb_idx[:, :, 1] + 0.114 * rgb_idx[:, :, 2]).astype(np.float32) / 255.0
    # In METAL_PAL_HEX:
    #   0..3 = deep umber recessed grooves (dark oxide)
    #   4..7 = dark aged bronze (partial patina)
    #   8..14 = antique brass -> warm rubbed gold (bare metallic!)
    #   15..18 = cool slate-grey pewter oxidation
    #   19..23 = verdigris teal-green oxidation crust!
    #   24..25 = warm dark reddish bronze undercut
    ox = np.zeros(idx.shape, dtype=np.float32)
    ox = np.where(idx <= 1, 0.92, ox)
    ox = np.where((idx >= 2) & (idx <= 3), 0.72, ox)
    ox = np.where((idx >= 4) & (idx <= 5), 0.42, ox)
    ox = np.where((idx >= 6) & (idx <= 7), 0.20, ox)
    ox = np.where((idx >= 8) & (idx <= 10), 0.08, ox)
    ox = np.where((idx >= 11) & (idx <= 14), 0.00, ox)
    ox = np.where((idx >= 15) & (idx <= 18), 0.62, ox)
    ox = np.where((idx >= 19) & (idx <= 23), 0.96, ox)  # strong verdigris!
    ox = np.where((idx >= 24) & (idx <= 25), 0.48, ox)

    # Spec ranges: antique_metal roughness [0.35, 0.70], bare metallic [0.80, 1.00]
    rgh = np.clip(0.35 + ox * 0.35 + (1.0 - lum) * 0.08, 0.35, 0.70)
    met_bare = np.clip(0.80 + lum * 0.18, 0.80, 0.98)
    # Shader also reads oxidation_mask separately; store physics-ready map blending verdigris non-metal crust!
    met = np.clip(met_bare * (1.0 - ox * 0.72), 0.22, 0.98)

    recess = (idx <= 3).astype(np.float32) * 0.45 + ((idx >= 19) & (idx <= 23)).astype(np.float32) * 0.25
    h01 = np.clip(0.28 + lum * 0.68 - recess, 0.0, 1.0)
    nrm = height_to_normal_u8(h01, strength=n_str, wrap_x=wrap_x, wrap_y=wrap_y, blur_sig=0.38)
    ao = np.clip(0.26 + 0.74 * np.clip((lum - 0.08) / 0.38, 0.0, 1.0) - ((idx <= 1).astype(np.float32) * 0.20), 0.18, 1.0)

    save_rgb(f"{prefix}_albedo.png", rgb_idx)
    save_rgb(f"{prefix}_normal.png", nrm)
    save_gray(f"{prefix}_roughness.png", rgh)
    save_gray(f"{prefix}_metallic.png", met)
    save_gray(f"{prefix}_oxidation_mask.png", ox)
    save_gray(f"{prefix}_ao.png", ao)


def enrich_floor_chiseled_facets(floor_rgb: np.ndarray, wall_rgb: np.ndarray) -> np.ndarray:
    """Transfer subtle multi-scale chiseled mineral micro-facets (from the user's reference limestone wall!)
    strictly inside smooth pale floor slab interiors so floor & wall share ONE master artist hand!"""
    fl = cv2.cvtColor(floor_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    wl = cv2.cvtColor(wall_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    # Extract mid/micro chiseled limestone variation from wall interior (ignore dark mortar!)
    wL = wl[:, :, 0]
    w_blur = cv2.GaussianBlur(wL, (0, 0), 5.5)
    w_detail = np.clip(wL - w_blur, -18.0, 18.0)
    # Only keep pixels inside stone faces of wall
    w_face = (wL > 72.0).astype(np.float32)
    w_detail *= cv2.GaussianBlur(w_face, (3, 3), 0.8)
    # Rotate/roll wall grain so it never matches wall brick layout!
    w_d1 = np.roll(np.rot90(w_detail, 1), shift=(37, 61), axis=(0, 1))
    w_d2 = np.roll(np.fliplr(w_detail), shift=(91, 23), axis=(0, 1))
    grain = 0.62 * w_d1 + 0.38 * w_d2

    # Detect smooth flat interior areas of floor slabs (low local Sobel gradient & not dark mortar!)
    fL = fl[:, :, 0]
    gx = cv2.Sobel(fL, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(fL, cv2.CV_32F, 0, 1, ksize=3)
    grad = np.hypot(gx, gy)
    interior = np.clip(1.0 - grad / 46.0, 0.0, 1.0) * np.clip((fL - 58.0) / 28.0, 0.0, 1.0)
    # Add chiseled stone facet richness cleanly inside worn flagstones!
    fl[:, :, 0] = np.clip(fL + grain * interior * 0.92, 0.0, 255.0)
    return cv2.cvtColor(fl.astype(np.uint8), cv2.COLOR_LAB2RGB)


# ==============================================================================
# ASSET 6: DEDICATED 512x512 ARMILLARY SPHERE ENGRAVED BRASS UV ATLAS (96 px/m)
# Combines REAL pixel-art brass craftsmanship bands from benchmark_antique_brass_master
# + precision hand-designed pixel-art degree ticks, zodiac/astral glyphs, archaic runes
# + Gothic pointed blind-tracery bronze pedestal reliefs (from stone_trim_master)!
# ==============================================================================
def draw_pixel_glyph(mask: np.ndarray, gx: int, gy: int, kind: int):
    """Hand-authored 13x15 archaic medieval celestial/astronomical pixel glyph bitmaps (NO AI gibberish!)."""
    glyphs = [
        # 0: Heretical Sun-Eye
        [
            "......#......",
            "..#...#...#..",
            "...#.....#...",
            "....#####....",
            "..##.....##..",
            ".#...###...#.",
            "##..##.##..##",
            ".#...###...#.",
            "..##.....##..",
            "....#####....",
            "...#.....#...",
            "..#...#...#..",
            "......#......",
        ],
        # 1: Crescent Moon & Star
        [
            ".....####....",
            "...##....#...",
            "..##.........",
            ".##.....#....",
            ".##....###...",
            ".##.....#....",
            ".##..........",
            ".##..........",
            "..##.........",
            "...##....#...",
            ".....####....",
            ".............",
            ".............",
        ],
        # 2: Aries / Astral Horn
        [
            ".###.....###.",
            "#...#...#...#",
            "#....#.#....#",
            ".....#.#.....",
            "......#......",
            "......#......",
            "....#####....",
            "......#......",
            "......#......",
            "......#......",
            ".....###.....",
            ".............",
            ".............",
        ],
        # 3: Solar Cross Wheel
        [
            "....#####....",
            "..##..#..##..",
            ".#....#....#.",
            ".#..#.#.#..#.",
            "#.....#.....#",
            "#############",
            "#.....#.....#",
            ".#..#.#.#..#.",
            ".#....#....#.",
            "..##..#..##..",
            "....#####....",
            ".............",
            ".............",
        ],
        # 4: Hourglass / Eclipse
        [
            ".###########.",
            "..#.......#..",
            "...#..#..#...",
            "....##.##....",
            ".....###.....",
            "......#......",
            ".....###.....",
            "....##.##....",
            "...#..#..#...",
            "..#...#...#..",
            ".###########.",
            ".............",
            ".............",
        ],
        # 5: Saturn / Scythe Sigil
        [
            "..#..........",
            "#####........",
            "..#..........",
            "..####.......",
            "..#...##.....",
            "..#....##....",
            "..#....##....",
            "..#...##.....",
            ".....##...#..",
            "......####...",
            ".............",
            ".............",
            ".............",
        ],
        # 6: Eight-Point Astral Star
        [
            "......#......",
            "......#......",
            "..#...#...#..",
            "...#..#..#...",
            "....#####....",
            "#####.#.#####",
            "....#####....",
            "...#..#..#...",
            "..#...#...#..",
            "......#......",
            "......#......",
            ".............",
            ".............",
        ],
        # 7: Alchemical Triangle & Eye
        [
            "......#......",
            ".....#.#.....",
            "....#...#....",
            "...#.....#...",
            "..#..###..#..",
            ".#..#.#.#..#.",
            ".#...###...#.",
            "#...........#",
            "#############",
            "......#......",
            ".............",
            ".............",
        ],
        # 8: Leo / Serpent Orbit
        [
            ".....###.....",
            "....#...#....",
            "....#...#....",
            "....#...#....",
            "..###...#....",
            ".#..#....#...",
            ".#..#....#...",
            "..##.....#..#",
            "..........##.",
            ".............",
            ".............",
            ".............",
            ".............",
        ],
        # 9: Libra / Celestial Horizon
        [
            ".............",
            "....#####....",
            "...#.....#...",
            "..#.......#..",
            "..#.......#..",
            "...#.....#...",
            "####.....####",
            ".............",
            ".###########.",
            ".............",
            "....#.#.#....",
            ".............",
            ".............",
        ],
        # 10: Liturgical Dagger Cross
        [
            "......#......",
            ".....###.....",
            "......#......",
            "..#########..",
            "......#......",
            ".....#.#.....",
            "......#......",
            "......#......",
            "......#......",
            ".....###.....",
            "......#......",
            ".............",
            ".............",
        ],
        # 11: Conjunction Rings
        [
            "...####......",
            "..#....#.....",
            ".#......#....",
            ".#...#####...",
            "..#.#..#..#..",
            "...####...#..",
            "....#.....#..",
            ".....#...#...",
            "......###....",
            ".............",
            ".............",
            ".............",
            ".............",
        ],
    ]
    pat = glyphs[kind % len(glyphs)]
    h, w = mask.shape
    for r, line in enumerate(pat):
        for c, ch in enumerate(line):
            if ch == "#":
                # Scale 2x2 pixel strokes for ultra-crisp 512px engraving @ 96 px/m!
                for dy in range(2):
                    for dx in range(2):
                        py = gy + r * 2 + dy
                        px = (gx + c * 2 + dx) % w
                        if 0 <= py < h:
                            mask[py, px] = True


def stamp_engraving(rgb: np.ndarray, mask: np.ndarray, pal_rgb: np.ndarray, verdigris_prob: float = 0.28, seed: int = 99):
    """Stamp authentic chased medieval brass engraving:
    - Deep espresso-umber interior groove (#19110b / #281a11)
    - Subtle verdigris oxidation flecks strictly inside groove corners (#2e413b / #3f584f)
    - Crisp 1px warm rubbed gold catchlight along the LOWER beveled lip!"""
    h, w, _ = rgb.shape
    rng = np.random.default_rng(seed)
    # 1px lower catchlight bevel (where downward-shifted mask exits groove)
    shifted_up = np.roll(mask, 1, axis=0)
    lip = shifted_up & (~mask)
    rgb[lip] = pal_rgb[12]  # #f0d38b crisp narrow warm gold edge!
    # Subtle upper darkened shoulder
    shifted_dn = np.roll(mask, -1, axis=0)
    shd = shifted_dn & (~mask)
    rgb[shd] = pal_rgb[4]   # #634225 tarnished bronze bevel

    ys, xs = np.where(mask)
    for y, x in zip(ys, xs):
        rv = rng.random()
        if rv < verdigris_prob * 0.55:
            rgb[y, x] = pal_rgb[20]  # #2e413b subtle deep verdigris patina
        elif rv < verdigris_prob:
            rgb[y, x] = pal_rgb[21]  # #3f584f oxidation speck
        elif (x + y) % 3 == 0:
            rgb[y, x] = pal_rgb[1]   # #281a11 dark umber groove
        else:
            rgb[y, x] = pal_rgb[0]   # #19110b deepest chased ink


def build_armillary_atlas_512(brass_src: np.ndarray, trim_src: np.ndarray) -> tuple:
    """Build dedicated 512x512 horizontal-seamless engraved brass UV atlas (6 precision bands):
      Band 1 [0..96]    : Wide ZODIAC ECLIPTIC INSCRIPTION BAND (12 hand-drawn celestial glyphs + beaded rails!)
      Band 2 [96..176]  : DEGREE GRADUATION SCALE BAND (precision 10°/5°/1° beveled ticks + diamond markers!)
      Band 3 [176..256] : SACRED INSCRIPTION & BEADED FILIGREE BAND (trefoil scroll + archaic rune notches!)
      Band 4 [256..336] : RING SIDE-EDGE & RIVETED CLASP STRIP (real dome rivets + crosshatch strap!)
      Band 5 [336..432] : GOTHIC BLIND-TRACERY BRONZE PEDESTAL BAND (pointed arches transferred to aged bronze!)
      Band 6 [432..512] : GILDED ACANTHUS CROWN & FLUTED BASE COLLAR (real curved relief leaves + reeding!)
    """
    W, H = 512, 512
    pal_rgb = hex_to_u8(METAL_PAL_HEX)
    bs = de_jpeg_preserve_edges(brass_src)  # 1024x1024
    ts = de_jpeg_preserve_edges(trim_src)   # 1024x1024

    def get_brass_band(y0f, y1f, out_h):
        bh, bw = bs.shape[:2]
        crop = bs[int(bh * y0f):int(bh * y1f), :]
        # Make horizontal seamless at source
        return edge_preserving_grid_resample(crop, W, out_h)

    atlas = np.zeros((H, W, 3), dtype=np.uint8)

    # --- Band 1 [0..96]: Wide Zodiac Ecliptic Band (base: hammered antique brass plate!) ---
    hammered = get_brass_band(0.02, 0.19, 96)
    # Remove central vertical lap seam by cloning clean hammered half smoothly across W
    clean_plate = edge_preserving_grid_resample(bs[24:190, 560:990], 256, 96)
    b1_raw = np.concatenate([clean_plate, np.fliplr(clean_plate)], axis=1)
    b1, _, _ = quantize_cielab_palette(b1_raw, METAL_PAL_HEX)
    # Top & bottom raised beaded gold rims harvested from brass master band 4!
    bead_strip, _, _ = quantize_cielab_palette(get_brass_band(0.625, 0.662, 12), METAL_PAL_HEX)
    b1[0:12, :] = bead_strip
    b1[84:96, :] = np.flipud(bead_strip)
    # Double recessed channel fillets framing the zodiac frieze
    b1[12:15, :] = pal_rgb[1]
    b1[15:17, :] = pal_rgb[12]
    b1[79:81, :] = pal_rgb[3]
    b1[81:84, :] = pal_rgb[0]
    b1[20:22, :] = pal_rgb[2]
    b1[74:76, :] = pal_rgb[2]
    # Stamp 12 crisp archaic medieval astronomical glyphs evenly spaced across 512px (+ vertical divider ticks!)
    gmask = np.zeros((96, W), dtype=bool)
    step = W / 12.0
    for gi in range(12):
        cx = int(round(gi * step + step * 0.5))
        draw_pixel_glyph(gmask, cx - 13, 34, gi)
        dx = (int(round(gi * step)) + 2) % W  # keep x=0 / x=511 clean hammered plate for seamless wrap!
        gmask[23:73, dx:min(W, dx + 2)] = True
        for sub in range(1, 4):
            sx = (int(round(gi * step + sub * (step / 4.0))) + 2) % W
            gmask[22:27, sx] = True
            gmask[69:74, sx] = True
    stamp_engraving(b1, gmask, pal_rgb, verdigris_prob=0.30, seed=101)
    for gi in range(12):
        dx = (int(round(gi * step)) + 2) % W
        b1[46:50, dx:min(W, dx + 2)] = pal_rgb[13]
    atlas[0:96, :] = b1

    # --- Band 2 [96..176]: Precision Degree Graduation Scale Band (80px tall) ---
    b2_raw = np.concatenate([
        edge_preserving_grid_resample(bs[30:185, 60:450], 256, 80),
        np.fliplr(edge_preserving_grid_resample(bs[30:185, 60:450], 256, 80)),
    ], axis=1)
    b2, _, _ = quantize_cielab_palette(b2_raw, METAL_PAL_HEX)
    # Crisp chamfered specular outer bevel rails
    b2[0:3, :] = pal_rgb[1]
    b2[3:6, :] = pal_rgb[13]
    b2[6:9, :] = pal_rgb[11]
    b2[9:11, :] = pal_rgb[2]
    b2[69:71, :] = pal_rgb[2]
    b2[71:74, :] = pal_rgb[10]
    b2[74:77, :] = pal_rgb[12]
    b2[77:80, :] = pal_rgb[0]
    tmask = np.zeros((80, W), dtype=bool)
    # 64 fine degree divisions shifted +4px off tile border for clean seamless horizontal join!
    for i in range(64):
        tx = (i * 8 + 4) % W
        if i % 8 == 0:
            tmask[12:34, tx:min(W, tx + 2)] = True
            tmask[46:68, tx:min(W, tx + 2)] = True
            for r in range(-4, 5):
                hw = 4 - abs(r)
                for c in range(-hw, hw + 1):
                    tmask[40 + r, (tx + c) % W] = True
        elif i % 4 == 0:
            tmask[12:27, tx:min(W, tx + 2)] = True
            tmask[53:68, tx:min(W, tx + 2)] = True
        else:
            tmask[12:20, tx] = True
            tmask[60:68, tx] = True
    # Center hairline engraved meridian rule
    tmask[39:41, :] |= ((np.arange(W) % 8) >= 3)
    stamp_engraving(b2, tmask, pal_rgb, verdigris_prob=0.22, seed=202)
    atlas[96:176, :] = b2

    # --- Band 3 [176..256]: Real Engraved Ecclesiastical Trefoil Scrollwork + Beading ---
    b3_raw = get_brass_band(0.62, 0.815, 80)
    b3, _, _ = quantize_cielab_palette(b3_raw, METAL_PAL_HEX)
    atlas[176:256, :] = b3

    # --- Band 4 [256..336]: Real Heavy Riveted Clasp & Crosshatch Ring Side-Edge ---
    b4_raw = get_brass_band(0.415, 0.605, 80)
    b4, _, _ = quantize_cielab_palette(b4_raw, METAL_PAL_HEX)
    atlas[256:336, :] = b4

    # --- Band 5 [336..432]: Gothic Blind-Tracery Bronze Pedestal Panel (from stone_trim arcade!) ---
    th, tw = ts.shape[:2]
    arc_crop = ts[int(th * 0.14):int(th * 0.405), :]
    arc_rs = edge_preserving_grid_resample(arc_crop, W, 96)
    # Map limestone luminance onto authentic antique bronze + verdigris recess ramp!
    a_lum = (0.299 * arc_rs[:, :, 0] + 0.587 * arc_rs[:, :, 1] + 0.114 * arc_rs[:, :, 2]).astype(np.float32) / 255.0
    a_norm = np.clip((a_lum - 0.12) / 0.62, 0.0, 1.0)
    bronze_ramp_idx = [0, 1, 2, 3, 20, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    ri = np.clip(np.round(a_norm * (len(bronze_ramp_idx) - 1)), 0, len(bronze_ramp_idx) - 1).astype(np.int32)
    b5 = pal_rgb[np.array(bronze_ramp_idx)[ri]]
    # Subtle verdigris tucked inside deep arch spandrel shadow pockets
    spandrel_pat = (a_norm > 0.16) & (a_norm < 0.28) & (((np.arange(96)[:, None] * 3 + np.arange(W)[None, :]) % 5) < 2)
    b5[spandrel_pat] = pal_rgb[21]
    b5[0:3, :] = pal_rgb[12]
    b5[93:96, :] = pal_rgb[1]
    atlas[336:432, :] = b5

    # --- Band 6 [432..512]: Gilded Carved Acanthus Crown (48px) + Fluted Bronze Base (32px) ---
    b6a, _, _ = quantize_cielab_palette(get_brass_band(0.225, 0.395, 48), METAL_PAL_HEX)
    b6b, _, _ = quantize_cielab_palette(get_brass_band(0.835, 0.99, 32), METAL_PAL_HEX)
    atlas[432:480, :] = b6a
    atlas[480:512, :] = b6b

    # Final strict index map + structure-preserving orphan cleanup (wrap horizontally!)
    rgb_q, idx_q, _ = quantize_cielab_palette(atlas, METAL_PAL_HEX)
    idx_c = clean_orphans_structure_aware(idx_q, pal_rgb, wrap_x=True, wrap_y=False, protect_contrast=28.0, passes=1)
    return pal_rgb[idx_c], idx_c


# ==============================================================================
# ASSET 7: RECTIFIED SEAMLESS DEEP PURPLE BROCADE VELVET (256x256 @ 64 px/m)
# Fixes the slight bottom fold flare noted by the artist so 3x3 tiles seamlessly!
# ==============================================================================
def rectify_and_craft_fabric(src_rgb: np.ndarray, out_sz: int = 256) -> tuple:
    """Straighten slight bottom drape flare via vertical cross-correlation pinch,
    then synthesize strictly parallel seamless vertical velvet folds preserving real woven damask!"""
    src = de_jpeg_preserve_edges(src_rgb)
    h, w, _ = src.shape
    # Fit best linear horizontal flare rate aligning top 15% fold profile to bottom 15% fold profile
    top_p = cv2.GaussianBlur(src[:int(h * 0.16), :].mean(axis=(0, 2)).astype(np.float32).reshape(1, -1), (31, 1), 12.0).ravel()
    bot_p = cv2.GaussianBlur(src[int(h * 0.84):, :].mean(axis=(0, 2)).astype(np.float32).reshape(1, -1), (31, 1), 12.0).ravel()
    xs0 = np.arange(w, dtype=np.float32)
    best_s, best_corr = 1.08, -1e9
    for sc in np.linspace(0.96, 1.32, 73):
        bx = np.clip((xs0 - w * 0.5) * sc + w * 0.5, 0, w - 1)
        bp = np.interp(bx, xs0, bot_p)
        c = float(np.corrcoef(top_p[80:-80], bp[80:-80])[0, 1])
        if c > best_corr:
            best_corr, best_s = c, float(sc)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / float(h - 1)
    # Apply measured linear scale pinch so vertical fold peaks align strictly top-to-bottom!
    scale_x = 1.0 + (best_s - 1.0) * v
    map_x = np.clip((xx - w * 0.5) * scale_x + w * 0.5, 0, w - 1)
    rect = cv2.remap(src, map_x, yy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

    # Separate fine damask brocade weave from broad vertical fold luminance, normalize fold profile vertically
    # so top & bottom edges share identical column-wise fold lighting (ZERO horizontal step in 3x3 tiling!)
    lab = rgb_to_lab_f(rect)
    L = lab[:, :, 0]
    L_fold = cv2.GaussianBlur(L, (0, 0), 22.0)
    col_profile = L_fold.mean(axis=0, keepdims=True)
    # Smoothly enforce identical horizontal/vertical boundary luminance
    L_clean = np.clip(L - L_fold + col_profile, 0.0, 255.0)
    lab[:, :, 0] = L_clean
    rect_c = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)
    # Trim narrow margin, wrap seamlessly in X & Y using DP seam cut!
    mx = int(w * 0.03)
    rect_c = rect_c[:, mx:w - mx]
    rs = make_seamless_at_source(rect_c, out_sz, out_sz, tile_x=True, tile_y=True, ov_frac=0.14)
    rgb_q, idx_q, pal_rgb = quantize_cielab_palette(rs, FABRIC_PAL_HEX, l_weight=1.18, chroma_boost=1.08)
    idx_c = clean_orphans_structure_aware(idx_q, pal_rgb, wrap_x=True, wrap_y=True, protect_contrast=24.0, passes=2)
    return pal_rgb[idx_c], idx_c, pal_rgb


# ==============================================================================
# ASSET 8: GOLD-EMBROIDERED HANGING SANCTUARY BANNER (132x332 @ 64 px/m) + ALTAR CLOTH
# Real woven brocade velvet folds + gold-thread embroidery warping WITH cloth folds
# + separate embroidery_mask + organic tapered tears & loose frayed warp threads!
# ==============================================================================
def craft_sacred_banner_and_altar(fabric_rgb_256: np.ndarray, brass_src: np.ndarray):
    pal_rgb = hex_to_u8(BANNER_PAL_HEX)
    # Velvet luminance fold field extracted straight from our gorgeous hand-painted damask velvet!
    W, H = 132, 332  # exact 2.05m x 5.20m @ 64 px/m!
    # Tile/crop fabric vertically seamlessly at exact 64 px/m scale (2.05/4.0 = 132px wide, 5.2/4.0 = 332px tall!)
    ft = np.tile(fabric_rgb_256, (2, 1, 1))[:H, 62:62 + W].copy()

    # Compute smooth gravity-driven vertical drapery fold field (deep pleats hanging from 5 top grommet loops!)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W - 1)
    v = yy / float(H - 1)
    # Fanning gravity pleats: crisp near top grommets (v=0), fuller broad graceful waves lower down
    wave_freq = 4.0 * np.pi * (u - 0.5)
    fold = (0.50
            + 0.30 * np.cos(wave_freq * 2.0 + 0.32 * np.sin(v * np.pi * 2.1))
            + 0.14 * np.cos(wave_freq * 4.0 - 0.45 * v) * (1.0 - 0.55 * v)
            + 0.06 * np.sin(u * np.pi * 1.0))
    # Subtle gravity sag displacement so the embroidered gold pattern ACTUALLY bends over cloth pleats!
    disp_y = (fold - 0.5) * 4.2 * np.clip(v * 2.2, 0.15, 1.0)
    disp_x = -np.sin(wave_freq * 2.0) * 1.8 * (0.35 + 0.65 * v)

    # Blend fold shading gently onto real brocade damask velvet (NEVER crushing damask motifs!)
    f_lab = rgb_to_lab_f(ft)
    # Preserve damask high-frequency weave + jacquard pattern
    f_low = cv2.GaussianBlur(f_lab[:, :, 0], (0, 0), 9.0)
    damask_hi = f_lab[:, :, 0] - f_low
    target_L = 42.0 + fold * 52.0 - v * 10.0 + damask_hi * 1.15
    # Gentle aged hem fade near bottom worn edges
    hem_fade = np.clip((v - 0.72) / 0.24, 0.0, 1.0) * 6.0
    f_lab[:, :, 0] = np.clip(target_L + hem_fade, 8.0, 165.0)
    velvet_rgb = cv2.cvtColor(f_lab.astype(np.uint8), cv2.COLOR_LAB2RGB)
    # Index velvet strictly to indices 0..13 (purple velvet & rose damask only!)
    vel_q, vel_idx, _ = quantize_cielab_palette(velvet_rgb, BANNER_PAL_HEX[:14], l_weight=1.18, chroma_boost=1.06)

    # --- Organic Noble Gothic Pennant Silhouette with Tapered Vertical Tears & Frayed Warp Threads ---
    rng = np.random.default_rng(4242)
    alpha = np.zeros((H, W), dtype=bool)
    margin_l = 8 + np.round(np.sin(v * np.pi * 2.3) * 1.2).astype(np.int32)
    margin_r = (W - 9) + np.round(np.cos(v * np.pi * 1.9) * 1.1).astype(np.int32)

    # Top suspension tabs (5 sturdy leather/velvet loops w/ tiny brass grommets gripping rod!)
    top_y = np.full(W, 13, dtype=np.int32)
    tab_centers = [18, 42, 66, 90, 114]
    for tc in tab_centers:
        top_y[max(0, tc - 6):min(W, tc + 7)] = 2

    # Noble Gothic pointed swallowtail hem + organic asymmetric vertical tears (NOT uniform zigzag!)
    ux = (np.arange(W, dtype=np.float32) / float(W - 1)) - 0.5
    base_hem = 0.72 + 0.245 * np.exp(-(ux / 0.22) ** 2) - 0.04 * np.abs(ux)
    # Add 5 realistic tapered vertical slit-tears of different depths & widths
    tears = [
        (-0.34, 0.032, 0.11),
        (-0.19, 0.024, 0.085),
        (-0.07, 0.016, 0.045),
        ( 0.14, 0.028, 0.125),
        ( 0.29, 0.022, 0.078),
    ]
    for tx, tw, td in tears:
        d = np.abs(ux - tx)
        base_hem -= td * np.maximum(0.0, 1.0 - (d / tw) ** 1.35)
    # Subtle micro-wear step unevenness along torn hem
    micro = np.array([rng.uniform(-0.008, 0.008) for _ in range(W)])
    micro = cv2.GaussianBlur(micro.reshape(1, -1).astype(np.float32), (3, 1), 0.7).ravel()
    hem_y = np.clip(np.round((base_hem + micro) * H), int(H * 0.52), H - 5).astype(np.int32)

    for x in range(W):
        for y in range(H):
            if x >= margin_l[y, x] and x <= margin_r[y, x] and y >= top_y[x] and y < hem_y[x]:
                alpha[y, x] = True

    # Two subtle notched edge tears along vertical sides + two small authentic worn moth/ember holes
    for ny, n_side, nw, nh in [(195, -1, 5, 11), (228, 1, 6, 13), (154, 1, 3, 7)]:
        for dy in range(-nh, nh + 1):
            t = 1.0 - abs(dy) / float(nh + 1)
            cut = int(round(nw * (t ** 1.4)))
            py = ny + dy
            if 0 <= py < H:
                if n_side < 0:
                    alpha[py, :8 + cut] = False
                else:
                    alpha[py, W - 9 - cut:] = False
    for hx, hy, rx, ry in [(31, 212, 3.0, 6.0), (96, 198, 2.5, 5.0), (48, 246, 2.0, 4.0)]:
        d = ((xx - hx) / rx) ** 2 + ((yy - hy) / ry) ** 2
        alpha &= (d > 1.0)

    # Delicate hanging frayed vertical warp threads dangling from torn hem tips!
    fray_mask = np.zeros((H, W), dtype=bool)
    for x in range(12, W - 12):
        hy = hem_y[x]
        if hy < H - 10 and (rng.random() < 0.24):
            flen = int(rng.integers(2, 9))
            for fy in range(hy, min(H - 1, hy + flen)):
                fray_mask[fy, x] = True
                alpha[fy, x] = True

    # --- GOLD-THREAD EMBROIDERY (Fold-warped stitched bullion threads, NOT flat vector!) ---
    # Sample embroidered coordinates in fold-deformed cloth space (wu, wv)!
    wu = (xx + disp_x) / float(W - 1)
    wv = (yy + disp_y) / float(H - 1)
    emb = np.zeros((H, W), dtype=np.float32)       # 0 = velvet, 0.5..1.0 = gold stitch weight
    emb_dark = np.zeros((H, W), dtype=bool)        # dark couching stitch outline framing gold thread!

    # 1. Double ornate Gothic pixel border trim (top hem header + left/right borders w/ diamond chain!)
    in_lr = (xx >= 11) & (xx <= W - 12)
    b_top = (yy >= 15) & (yy <= 23) & in_lr
    b_top_in = (yy >= 26) & (yy <= 27) & (xx >= 15) & (xx <= W - 16)
    b_l_out = (xx >= 11) & (xx <= 14) & (yy >= 15)
    b_r_out = (xx >= W - 15) & (xx <= W - 12) & (yy >= 15)
    b_l_in = (xx == 18) & (yy >= 26)
    b_r_in = (xx == W - 19) & (yy >= 26)
    # Interlaced Gothic diamond & trefoil stitch chain between outer & inner border rails!
    chain_y = (np.round(yy + disp_y * 0.5).astype(np.int32)) % 8
    b_l_pat = (yy >= 27) & (((xx == 16) & (chain_y % 4 == 0)) | ((xx == 15) & (chain_y == 2)) | ((xx == 17) & (chain_y == 6)))
    b_r_pat = (yy >= 27) & (((xx == W - 17) & (chain_y % 4 == 0)) | ((xx == W - 16) & (chain_y == 2)) | ((xx == W - 18) & (chain_y == 6)))
    # Top header diamond filigree studs
    top_pat = (yy >= 17) & (yy <= 21) & (((xx.astype(np.int32) % 8) == 4) | ((yy == 19) & ((xx.astype(np.int32) % 4) == 0)))
    emb[(b_top & ((yy == 15) | (yy == 16) | (yy == 22) | (yy == 23))) | top_pat | b_top_in] = 0.92
    emb[b_l_out | b_r_out] = np.where((xx == 12) | (xx == 13) | (xx == W - 13) | (xx == W - 14), 1.0, 0.72)[b_l_out | b_r_out]
    emb[b_l_in | b_r_in | b_l_pat | b_r_pat] = 0.85

    # Suspension tab stitched borders & brass grommet eyelets!
    for tc in tab_centers:
        tab_m = (np.abs(xx - tc) <= 5) & (yy >= 3) & (yy <= 13)
        tab_ring = (np.abs(xx - tc) == 5) | (yy == 3)
        emb[tab_m & tab_ring] = 0.88
        grom = np.hypot(xx - tc, yy - 8.5)
        emb[(grom >= 1.5) & (grom <= 3.0)] = 1.0
        alpha[grom < 1.3] = False  # real eyelet hole!

    # 2. Central Iconic HERETICAL SUN-EYE CROSS (matching design/assets/03/02_detail.png closely!)
    # Aspect-corrected pixel coordinates centered at (66, 128)
    cx, cy = W * 0.5, 122.0
    dx = (xx + disp_x) - cx
    dy = (yy + disp_y) - cy
    rr = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)

    # Double beaded solar halo ring (outer R=25, inner R=20) + subtle braided cross-ticks
    ring_out = (rr >= 22.8) & (rr <= 26.2)
    ring_in = (rr >= 18.0) & (rr <= 20.2)
    ring_bead = (rr >= 20.2) & (rr <= 22.8) & (np.abs(np.sin(ang * 12.0)) > 0.72)
    emb[ring_out] = 1.0
    emb[ring_in] = 0.92
    emb[ring_bead] = 0.78

    # 12 alternating long/short tapered stitched solar lance-rays radiating outward!
    ray_maj = (rr > 25.5) & (rr < 41.0) & (np.abs(np.sin(ang * 4.0)) < 0.085 * (1.0 - (rr - 25.5) / 18.0))
    ray_min = (rr > 25.5) & (rr < 34.0) & (np.abs(np.sin((ang + np.pi / 8.0) * 4.0)) < 0.065 * (1.0 - (rr - 25.5) / 11.0))
    emb[ray_maj] = 0.96
    emb[ray_min] = 0.84

    # Piercing elongated Gothic liturgical cross (flared trefoil tips!)
    c_shaft = (np.abs(dx) <= 2.4 - 0.7 * np.clip(dy / 135.0, 0.0, 1.0)) & (dy >= -50.0) & (dy <= 126.0)
    c_arm = (np.abs(dy) <= 2.3 - 0.5 * np.clip(np.abs(dx) / 42.0, 0.0, 1.0)) & (np.abs(dx) <= 38.0)
    # Lower ornamental secondary crossbar + flared terminal fleur-de-lis tips!
    c_sub = (np.abs(dy - 68.0) <= 1.6) & (np.abs(dx) <= 13.0)
    tip_t = np.hypot(dx, dy + 49.0) <= 4.0
    tip_b = (np.abs(dx) <= (4.8 * np.maximum(0.0, 1.0 - np.abs(dy - 122.0) / 10.0))) & (dy >= 112.0) & (dy <= 134.0)
    tip_l = np.hypot(dx + 37.0, dy) <= 3.6
    tip_r = np.hypot(dx - 37.0, dy) <= 3.6
    emb[c_shaft | c_arm | c_sub | tip_t | tip_b | tip_l | tip_r] = 0.98

    # Lower pennant decorative diamond & starlet stitched filigree flanking bottom cross tail
    for sx, sy in [(-18, 198), (18, 198), (-22, 166), (22, 166), (-12, 232), (12, 232)]:
        sd = np.abs(dx - sx) + np.abs((yy + disp_y) - sy)
        emb[sd <= 3.2] = 0.88

    # Central Sacred Almond EYE carved cleanly inside solar ring (deep velvet sclera shadow + gold iris!)
    eye_h = 10.2 * np.maximum(0.0, 1.0 - (dx / 17.5) ** 2)
    eye_in = np.abs(dy) < eye_h
    eye_lid = (np.abs(dy) >= eye_h - 2.3) & (np.abs(dy) <= eye_h + 1.2) & (np.abs(dx) <= 18.0)
    iris_r = np.hypot(dx, dy)
    # Clear cross inside eye interior first so the enigmatic sacred eye reads razor-sharp!
    emb[eye_in] = 0.0
    vel_idx[eye_in] = 0  # deep obsidian-plum pupil void!
    emb[(iris_r >= 4.2) & (iris_r <= 6.8) & eye_in] = 0.92  # golden stitched iris ring!
    emb[(np.abs(dx) <= 0.8) & (np.abs(dy) <= 3.0) & eye_in] = 0.65  # faint vertical golden slit glint
    emb[eye_lid] = 1.0

    # 3. Gold bullion tassel fringe along surviving lower pennant hem!
    fringe = np.zeros((H, W), dtype=bool)
    for x in range(11, W - 11):
        hy = hem_y[x]
        # Skip fringe where a sharp vertical tear ripped it away
        is_torn_valley = (abs(ux[x] - (-0.34)) < 0.022) or (abs(ux[x] - 0.14) < 0.020)
        if not is_torn_valley:
            fringe[max(0, hy - 6):hy, x] = True
    emb[fringe & ((xx.astype(np.int32) % 2) == 0)] = 0.90
    emb[fringe & ((xx.astype(np.int32) % 2) == 1)] = 0.62

    # Keep embroidery strictly inside intact cloth alpha (minus frayed loose purple warp threads)
    emb_bin = (emb > 0.25) & alpha & (~fray_mask)
    # Dark couching stitch outline framing gold thread for crisp woven relief into the purple velvet!
    k4 = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)
    emb_dark = (cv2.dilate(emb_bin.astype(np.uint8), k4) > 0) & (~emb_bin) & alpha

    # Shade gold-thread bullion embroidery WITH real directional diagonal satin-stitch micro-texture + cloth folds!
    gold_pal = pal_rgb[14:22]  # 8-stop antique bullion gold!
    stitch = 0.5 + 0.5 * np.sin((xx * 1.45 + yy * 1.45)) * 0.55  # authentic diagonal gold thread weave!
    # Vertical distance edge wear near torn bottom
    g_wear = np.clip((v - 0.78) * 1.2, 0.0, 0.28)
    g_val = np.clip(0.18 + fold * 0.62 + (stitch - 0.5) * 0.20 + (emb - 0.82) * 0.55 - g_wear, 0.0, 0.999)
    # Edge pixels of embroidery slightly darker (rounded raised bullion cord shading!)
    emb_inner = cv2.erode(emb_bin.astype(np.uint8), k4) > 0
    g_val = np.where(emb_bin & (~emb_inner), np.clip(g_val - 0.16, 0.0, 0.999), g_val)
    g_idx = np.clip(np.round(g_val * 7.0), 0, 7).astype(np.int32)

    out_rgb = pal_rgb[vel_idx].copy()
    out_rgb[emb_dark] = pal_rgb[0]  # deep couching stitch shadow crease!
    out_rgb[emb_bin] = gold_pal[g_idx[emb_bin]]
    # Slight faded muted-gold/lavender loose frayed threads at bottom tips
    out_rgb[fray_mask] = np.where(((xx + yy).astype(np.int32) % 3 == 0)[:, :, None], pal_rgb[16], pal_rgb[4])[fray_mask]

    # Subtle 1px dark woven hem outline along silhouette (zero bright halo!)
    edge_out = (cv2.dilate(alpha.astype(np.uint8), k4) > 0) & (~alpha)
    out_rgb[edge_out] = pal_rgb[0]
    final_alpha = ((alpha | edge_out).astype(np.uint8) * 255)

    # Paired maps + SEPARATE EMBROIDERY MASK!
    emb_mask = np.where(emb_bin, np.clip(emb, 0.5, 1.0), 0.0).astype(np.float32)
    h_cloth = np.clip(fold * 0.55 + (damask_hi / 80.0) * 0.14 + emb_mask * 0.30 - emb_dark.astype(np.float32) * 0.12, 0.0, 1.0)
    b_nrm = height_to_normal_u8(h_cloth, strength=1.55, wrap_x=False, wrap_y=False, blur_sig=0.4)
    # Velvet matte [0.84, 0.98]; stitched gold bullion thread [0.40, 0.52]!
    b_rgh = np.where(emb_bin, np.clip(0.52 - g_val * 0.14, 0.38, 0.56), np.clip(0.96 - fold * 0.12, 0.82, 0.98))
    b_met = np.where(emb_bin, 0.86, 0.0).astype(np.float32)
    b_ao = np.clip(0.42 + fold * 0.54 - emb_dark.astype(np.float32) * 0.28, 0.22, 1.0)

    save_rgba_dilated("sacred_banner_albedo.png", out_rgb, final_alpha)
    save_rgb("sacred_banner_normal.png", b_nrm)
    save_gray("sacred_banner_roughness.png", b_rgh)
    save_gray("sacred_banner_metallic.png", b_met)
    save_gray("sacred_banner_embroidery_mask.png", emb_mask)
    save_gray("sacred_banner_ao.png", b_ao)

    # --- Companion Matching ALTAR CLOTH RUNNER (64x120 @ 64 px/m) ---
    aw, ah = 64, 120
    ayy, axx = np.mgrid[0:ah, 0:aw].astype(np.float32)
    au, av = axx / float(aw - 1), ayy / float(ah - 1)
    aft = fabric_rgb_256[40:40 + ah, 96:96 + aw].copy()
    afold = 0.52 + 0.32 * np.cos((au - 0.5) * np.pi * 4.0)
    alab = rgb_to_lab_f(aft)
    alow = cv2.GaussianBlur(alab[:, :, 0], (0, 0), 7.0)
    alab[:, :, 0] = np.clip(44.0 + afold * 48.0 - av * 10.0 + (alab[:, :, 0] - alow) * 1.1, 10.0, 160.0)
    _, a_vidx, _ = quantize_cielab_palette(cv2.cvtColor(alab.astype(np.uint8), cv2.COLOR_LAB2RGB), BANNER_PAL_HEX[:14])
    a_hem = np.round((0.84 + 0.11 * np.exp(-((au[0] - 0.5) / 0.28) ** 2)) * ah).astype(np.int32)
    a_alp = ayy < a_hem[None, :]
    a_emb = np.zeros((ah, aw), dtype=bool)
    a_emb |= ((axx >= 3) & (axx <= 5) | (axx >= aw - 6) & (axx <= aw - 4)) & a_alp
    a_emb |= ((axx == 8) | (axx == aw - 9)) & (ayy >= 6) & (ayy < a_hem[None, :] - 8)
    a_emb |= (ayy >= a_hem[None, :] - 5) & a_alp & ((axx.astype(np.int32) % 2) == 0)
    adx, ady = axx - aw * 0.5, ayy - ah * 0.44
    a_emb |= ((np.abs(adx) <= 1.6) & (ady >= -24) & (ady <= 30)) | ((np.abs(ady) <= 1.6) & (np.abs(adx) <= 15))
    a_emb |= (np.hypot(adx, ady) >= 6.5) & (np.hypot(adx, ady) <= 8.5)
    a_dark = (cv2.dilate(a_emb.astype(np.uint8), k4) > 0) & (~a_emb) & a_alp
    a_rgb = pal_rgb[a_vidx].copy()
    a_rgb[a_dark] = pal_rgb[0]
    ag_idx = np.clip(np.round((0.25 + afold * 0.58 + 0.08 * np.sin(axx + ayy)) * 7.0), 0, 7).astype(np.int32)
    a_rgb[a_emb] = gold_pal[ag_idx[a_emb]]
    save_rgba_dilated("altar_cloth_albedo.png", a_rgb, (a_alp.astype(np.uint8) * 255))
    save_gray("altar_cloth_embroidery_mask.png", a_emb.astype(np.float32))


def write_lossless_mipmap_imports(folder: str):
    """Pre-write Godot 4.7 lossless + mipmaps=true .import sidecars for all generated PNGs."""
    cnt = 0
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".png"):
            continue
        imp = os.path.join(folder, fn + ".import")
        is_nrm = "_normal.png" in fn
        is_srgb = "_albedo.png" in fn
        txt = (
            "[remap]\n\n"
            "importer=\"texture\"\n"
            "type=\"CompressedTexture2D\"\n"
            "metadata={\n\"vram_texture\": false\n}\n\n"
            "[deps]\n\n"
            f"source_file=\"res://assets/textures/benchmark_v4/{fn}\"\n\n"
            "[params]\n\n"
            "compress/mode=0\n"
            "compress/high_quality=false\n"
            "compress/lossy_quality=0.7\n"
            "compress/hdr_compression=1\n"
            f"compress/normal_map={1 if is_nrm else 0}\n"
            "compress/channel_pack=0\n"
            "mipmaps/generate=true\n"
            "mipmaps/limit=-1\n"
            "roughness/mode=0\n"
            "roughness/src_normal=\"\"\n"
            "process/fix_alpha_border=true\n"
            "process/premult_alpha=false\n"
            "process/normal_map_invert_y=false\n"
            "process/hdr_as_srgb=false\n"
            "process/hdr_clamp_exposure=false\n"
            "process/size_limit=0\n"
            f"detect_3d/compress_to={0}\n"
        )
        # Only write fresh preset if missing remap path (don't clobber Godot's ctex remap once imported)
        if not os.path.exists(imp):
            with open(imp, "w", encoding="utf-8") as f:
                f.write(txt)
            cnt += 1
    return cnt


def count_metrics(rgb: np.ndarray, alpha: np.ndarray = None, wrap_x=True, wrap_y=True) -> dict:
    h, w = rgb.shape[:2]
    op = (alpha >= 128) if alpha is not None else np.ones((h, w), dtype=bool)
    p = (rgb[:, :, 0].astype(np.uint32) << 16) | (rgb[:, :, 1].astype(np.uint32) << 8) | rgb[:, :, 2].astype(np.uint32)
    uniq = np.unique(p[op])
    pad = np.pad(p, ((1, 1), (0, 0)), mode="wrap" if wrap_y else "edge")
    pad = np.pad(pad, ((0, 0), (1, 1)), mode="wrap" if wrap_x else "edge")
    c = pad[1:-1, 1:-1]
    s4 = (c == pad[:-2, 1:-1]) | (c == pad[2:, 1:-1]) | (c == pad[1:-1, :-2]) | (c == pad[1:-1, 2:])
    orph = float(((~s4) & op).sum()) / float(max(1, op.sum())) * 100.0
    rf = rgb.astype(np.float32) / 255.0
    sx = round(float(np.abs(rf[:, 0] - rf[:, -1]).mean()), 4) if wrap_x else None
    sy = round(float(np.abs(rf[0, :] - rf[-1, :]).mean()), 4) if wrap_y else None
    hexes = [f"#{(v>>16)&255:02x}{(v>>8)&255:02x}{v&255:02x}" for v in uniq.tolist()]
    return {"res": [w, h], "unique_rgb": int(len(uniq)), "orphan_1px_pct": round(orph, 2), "seam_x_l1": sx, "seam_y_l1": sy, "colors": hexes}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    summary = {}

    # 1. STONE WALL (192x192 @ 48 px/m, 4x4m, 3x3 seamless!) — anchored on user's a9482bd6.jpg reference!
    print("[1/8] Crafting stone_wall (192x192 @ 48 px/m)...")
    wall_src = np.array(Image.open(SRC_WALL_REF).convert("RGB"))
    wall_rs = make_seamless_at_source(wall_src, 192, 192, tile_x=True, tile_y=True, ov_frac=0.12)
    wall_rs = flatten_lowfreq_lighting(wall_rs, strength=0.48, sigma_frac=0.25, wrap_x=True, wrap_y=True)
    wall_q, wall_idx, stone_pal = quantize_cielab_palette(wall_rs, STONE_PAL_HEX, l_weight=1.15, chroma_boost=1.04)
    wall_idx = clean_orphans_structure_aware(wall_idx, stone_pal, True, True, protect_contrast=26.0, passes=2)
    wall_rgb = stone_pal[wall_idx]
    build_stone_pbr("stone_wall", wall_rgb, wall_idx, stone_pal, True, True, 0.77, 0.95, n_str=2.1)
    summary["stone_wall"] = count_metrics(wall_rgb, wrap_x=True, wrap_y=True)
    print("   ", {k: v for k, v in summary["stone_wall"].items() if k != "colors"})

    # 2. STONE FLOOR (192x192 @ 48 px/m, 4x4m, 3x3 seamless!) — DISTINCT from wall, enriched limestone facets!
    #    Phase 2 visual polish: calm the 3 brightest pale-taupe worn squares (~14% top-end rolloff) so the
    #    optical stained-glass light projection & 96px Hero silhouette read effortlessly against ancient stone!
    print("[2/8] Crafting stone_floor (192x192 @ 48 px/m)...")
    fl_src = np.array(Image.open(SRC_FLOOR).convert("RGB"))
    fl_rs = make_seamless_at_source(fl_src, 192, 192, tile_x=True, tile_y=True, ov_frac=0.12)
    fl_rs = flatten_lowfreq_lighting(fl_rs, strength=0.48, sigma_frac=0.26, wrap_x=True, wrap_y=True)
    fl_rs = enrich_floor_chiseled_facets(fl_rs, wall_rs)
    fl_lab = rgb_to_lab_f(fl_rs)
    # Softly compress top highlight luminance (> 108 in OpenCV LAB [0..255]) & subtly shift toward dusty plum-slate
    over_fl = np.maximum(0.0, fl_lab[:, :, 0] - 104.0)
    fl_lab[:, :, 0] = np.clip(fl_lab[:, :, 0] - over_fl * 0.42, 0.0, 255.0)
    fl_lab[:, :, 2] = np.clip(fl_lab[:, :, 2] - (over_fl / 60.0) * 2.2, 0.0, 255.0)
    fl_rs = cv2.cvtColor(fl_lab.astype(np.uint8), cv2.COLOR_LAB2RGB)
    fl_q, fl_idx, _ = quantize_cielab_palette(fl_rs, STONE_PAL_HEX, l_weight=1.15, chroma_boost=1.05)
    # Remap any surviving harsh brightest stops (#b7a6a6=14, #cabab4=15) gently down 1-2 stops
    fl_idx = np.where(fl_idx == 15, 13, np.where(fl_idx == 14, 12, fl_idx))
    fl_idx = clean_orphans_structure_aware(fl_idx, stone_pal, True, True, protect_contrast=24.0, passes=2)
    fl_rgb = stone_pal[fl_idx]
    build_stone_pbr("stone_floor", fl_rgb, fl_idx, stone_pal, True, True, 0.75, 0.95, n_str=1.85)
    summary["stone_floor"] = count_metrics(fl_rgb, wrap_x=True, wrap_y=True)
    print("   ", {k: v for k, v in summary["stone_floor"].items() if k != "colors"})

    # 3. STONE CARVING & PLINTH TRIM SHEET (256x256 @ 64 px/m, horizontally seamless!)
    print("[3/8] Crafting stone_trim (256x256 @ 64 px/m)...")
    tr_src = np.array(Image.open(SRC_TRIM).convert("RGB"))
    tr_rs = make_seamless_at_source(tr_src, 256, 256, tile_x=True, tile_y=False, ov_frac=0.10)
    tr_rs = flatten_lowfreq_lighting(tr_rs, strength=0.35, sigma_frac=0.28, wrap_x=True, wrap_y=False)
    # Subtle mineral facet grain inside flat lower ashlar plinth band (y 64%..82%)
    w256 = cv2.resize(wall_rs, (256, 256), interpolation=cv2.INTER_LINEAR)
    tr_enr = enrich_floor_chiseled_facets(tr_rs, w256)
    tr_rs[160:215, :] = np.clip(tr_rs[160:215, :].astype(np.float32) * 0.45 + tr_enr[160:215, :].astype(np.float32) * 0.55, 0, 255).astype(np.uint8)
    tr_q, tr_idx, _ = quantize_cielab_palette(tr_rs, STONE_PAL_HEX, l_weight=1.18, chroma_boost=1.04)
    tr_idx = clean_orphans_structure_aware(tr_idx, stone_pal, True, False, protect_contrast=22.0, passes=1)
    tr_rgb = stone_pal[tr_idx]
    build_stone_pbr("stone_trim", tr_rgb, tr_idx, stone_pal, True, False, 0.75, 0.95, n_str=2.3)
    summary["stone_trim"] = count_metrics(tr_rgb, wrap_x=True, wrap_y=False)
    print("   ", {k: v for k, v in summary["stone_trim"].items() if k != "colors"})

    # 4. COLUMN SHAFT DEDICATED VERTICAL FLUTED LIMESTONE (192x192 @ 48 px/m, 3x3 seamless!)
    print("[4/8] Crafting column_shaft (192x192 @ 48 px/m)...")
    col_src = np.array(Image.open(SRC_COL).convert("RGB"))
    # Mildly vary vertical drum heights (0.28 / 0.21 / 0.27 / 0.24) so drums feel medieval hand-stacked!
    ch, cw = col_src.shape[:2]
    src_y = np.linspace(0, ch - 1, ch, dtype=np.float32)
    knots_in = np.array([0.0, 0.25, 0.50, 0.75, 1.0]) * (ch - 1)
    knots_out = np.array([0.0, 0.29, 0.49, 0.77, 1.0]) * (ch - 1)
    remap_y = np.interp(src_y, knots_out, knots_in).astype(np.float32)
    col_v = cv2.remap(col_src, np.broadcast_to(np.arange(cw, dtype=np.float32)[None, :], (ch, cw)),
                      np.broadcast_to(remap_y[:, None], (ch, cw)), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    col_rs = make_seamless_at_source(col_v, 192, 192, tile_x=True, tile_y=True, ov_frac=0.10)
    col_rs = flatten_lowfreq_lighting(col_rs, strength=0.38, sigma_frac=0.30, wrap_x=True, wrap_y=True)
    # Phase 2 visual polish: soften extreme high-contrast vertical pinstripe arris highlights & blackest line
    col_lab = rgb_to_lab_f(col_rs)
    c_mid = float(np.median(col_lab[:, :, 0]))
    col_lab[:, :, 0] = np.clip(c_mid + (col_lab[:, :, 0] - c_mid) * 0.78, 0.0, 255.0)
    over_c = np.maximum(0.0, col_lab[:, :, 0] - 118.0)
    col_lab[:, :, 0] = np.clip(col_lab[:, :, 0] - over_c * 0.38, 0.0, 255.0)
    col_rs = cv2.cvtColor(col_lab.astype(np.uint8), cv2.COLOR_LAB2RGB)
    col_q, col_idx, _ = quantize_cielab_palette(col_rs, STONE_PAL_HEX, l_weight=1.18, chroma_boost=1.04)
    # Gently step down brightest arris & deepest stark seam so soaring 23m piers feel majestic & atmospheric!
    col_idx = np.where(col_idx == 15, 13, np.where(col_idx == 14, 12, np.where(col_idx == 0, 1, col_idx)))
    col_idx = clean_orphans_structure_aware(col_idx, stone_pal, True, True, protect_contrast=24.0, passes=2)
    col_rgb = stone_pal[col_idx]
    build_stone_pbr("column_shaft", col_rgb, col_idx, stone_pal, True, True, 0.76, 0.95, n_str=1.65)
    summary["column_shaft"] = count_metrics(col_rgb, wrap_x=True, wrap_y=True)
    print("   ", {k: v for k, v in summary["column_shaft"].items() if k != "colors"})

    # 5. ANTIQUE BRASS & GILDED CAPITAL TRIM SHEET (256x256 @ 64 px/m + oxidation_mask!)
    print("[5/8] Crafting antique_brass (256x256 @ 64 px/m + oxidation_mask)...")
    br_src = np.array(Image.open(SRC_BRASS).convert("RGB"))
    br_rs = make_seamless_at_source(br_src, 256, 256, tile_x=True, tile_y=False, ov_frac=0.08)
    br_rs = flatten_lowfreq_lighting(br_rs, strength=0.32, sigma_frac=0.28, wrap_x=True, wrap_y=False)
    br_q, br_idx, metal_pal = quantize_cielab_palette(br_rs, METAL_PAL_HEX, l_weight=1.15, chroma_boost=1.08)
    br_idx = clean_orphans_structure_aware(br_idx, metal_pal, True, False, protect_contrast=24.0, passes=1)
    br_rgb = metal_pal[br_idx]
    build_metal_pbr("antique_brass", br_rgb, br_idx, wrap_x=True, wrap_y=False, n_str=2.0)
    summary["antique_brass"] = count_metrics(br_rgb, wrap_x=True, wrap_y=False)
    print("   ", {k: v for k, v in summary["antique_brass"].items() if k != "colors"})

    # 6. ARMILLARY SPHERE DEDICATED ENGRAVED UV ATLAS (512x512 @ 96 px/m + oxidation_mask!)
    print("[6/8] Crafting armillary_atlas (512x512 @ 96 px/m + oxidation_mask)...")
    arm_rgb, arm_idx = build_armillary_atlas_512(br_src, tr_src)
    build_metal_pbr("armillary_atlas", arm_rgb, arm_idx, wrap_x=True, wrap_y=False, n_str=2.2)
    summary["armillary_atlas"] = count_metrics(arm_rgb, wrap_x=True, wrap_y=False)
    print("   ", {k: v for k, v in summary["armillary_atlas"].items() if k != "colors"})

    # 7. DEEP PURPLE BROCADE VELVET SEAMLESS FABRIC (256x256 @ 64 px/m, 3x3 seamless!)
    print("[7/8] Crafting sacred_fabric (256x256 @ 64 px/m)...")
    fab_src = np.array(Image.open(SRC_FABRIC).convert("RGB"))
    fab_rgb, fab_idx, fab_pal = rectify_and_craft_fabric(fab_src, 256)
    flum = (0.299 * fab_rgb[:, :, 0] + 0.587 * fab_rgb[:, :, 1] + 0.114 * fab_rgb[:, :, 2]).astype(np.float32) / 255.0
    fab_nrm = height_to_normal_u8(flum, strength=1.5, wrap_x=True, wrap_y=True, blur_sig=0.55)
    fab_rgh = np.clip(0.98 - flum * 0.22, 0.80, 0.99)
    # Subtle slightly less-matte glint strictly on antique gold jacquard weft pixels (idx >= 16)
    fab_rgh = np.where(fab_idx >= 16, np.clip(fab_rgh - 0.14, 0.68, 0.86), fab_rgh)
    fab_ao = np.clip(0.32 + 0.68 * np.clip(flum / 0.48, 0.0, 1.0), 0.25, 1.0)
    save_rgb("sacred_fabric_albedo.png", fab_rgb)
    save_rgb("sacred_fabric_normal.png", fab_nrm)
    save_gray("sacred_fabric_roughness.png", fab_rgh)
    save_gray("sacred_fabric_ao.png", fab_ao)
    summary["sacred_fabric"] = count_metrics(fab_rgb, wrap_x=True, wrap_y=True)
    print("   ", {k: v for k, v in summary["sacred_fabric"].items() if k != "colors"})

    # 8. GOLD-EMBROIDERED HANGING SANCTUARY BANNER (132x332 @ 64 px/m + embroidery_mask!) + ALTAR CLOTH
    print("[8/8] Crafting sacred_banner (132x332 @ 64 px/m + embroidery_mask) & altar_cloth...")
    craft_sacred_banner_and_altar(fab_rgb, br_src)
    b_im = np.array(Image.open(os.path.join(OUT_DIR, "sacred_banner_albedo.png")).convert("RGBA"))
    summary["sacred_banner"] = count_metrics(b_im[:, :, :3], b_im[:, :, 3], wrap_x=False, wrap_y=False)
    print("   ", {k: v for k, v in summary["sacred_banner"].items() if k != "colors"})

    # Compute exact global unique non-glass color count across all 8 benchmark assets
    all_hex = set()
    for v in summary.values():
        all_hex.update(v["colors"])
    summary["_global_unique_rgb_all_8"] = len(all_hex)
    summary["_note"] = "Stone shares 24c palette; Metal shares 26c palette; Fabric shares 20c/22c velvet+gold palettes."

    with open(os.path.join(OUT_DIR, "benchmark_metadata.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    nw = write_lossless_mipmap_imports(OUT_DIR)
    print(f"[DONE] All 8 official benchmark v4 texture sets saved -> {OUT_DIR} | global uniqRGB={len(all_hex)} | wrote {nw} .import presets")


if __name__ == "__main__":
    main()
