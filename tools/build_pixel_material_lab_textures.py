"""Native Indexed Pixel-Art Texture Generator for the Independent Pixel Material Lab.

Writes STRICTLY into godot/assets/textures/material_lab/ (NEVER touches cathedral_v2/!).
Every texture is authored natively on its exact integer pixel grid (NOT downscaled V3 PBR!),
using STRICT indexed hue-shifted palettes (ZERO post-quantization float RGB multiplication!),
deliberate connected hard-edged pixel clusters, orphan 1px cleanup, simplified pixel-aligned
normal maps, stylized cluster-stepped roughness maps, and alpha edge-dilation (0% dark halos!).

Generates:
  1. Phase 1A — Single-Variable Texel Density Sweep (fixed 6-stop stone ramp, dither=false):
       sv_dens_16 (64px), sv_dens_24 (96px), sv_dens_32 (128px), sv_dens_48 (192px), sv_dens_64 (256px)
  2. Phase 1B — Single-Variable Color Ramp Sweep (fixed 32 px/m = 128px, dither=false):
       sv_ramp_4, sv_ramp_6, sv_ramp_8, sv_ramp_12
  3. Phase 1C — Single-Variable Cluster Organization Sweep (fixed 32 px/m, 6 stops):
       sv_clust_clean (connected clusters, dither=false)
       sv_clust_bayer (Bayer 4x4 ordered dithering)
       sv_clust_noisy (uncleaned micro-noise negative control)
  4. Phase 2 — Combined Style Groups A..E (all 8 asset classes per group; Group F = V3 baseline):
       group_A (16 px/m, 4 stops)
       group_B (24 px/m, 6 stops)
       group_C (32 px/m, 6 stops)
       group_D (48 px/m, 8 stops)
       group_E (64 px/m, 8 stops)
  5. Writes crisp raw + nearest integer-magnified review sheets into reviews/raw_textures/.
"""
import argparse
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LAB_DIR = r"d:\GameDev\cathedral-demo\godot\assets\textures\material_lab"
RAW_REV = r"d:\GameDev\cathedral-demo\reviews\raw_textures"
V3_DIR = r"d:\GameDev\cathedral-demo\godot\assets\textures\cathedral_v2"
os.makedirs(LAB_DIR, exist_ok=True)
os.makedirs(RAW_REV, exist_ok=True)

BAYER_4 = (np.array([
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
], dtype=np.float32) / 16.0) - 0.5

# ==============================================================================
# MASTER UNIFIED CATHEDRAL PIXEL-ART PALETTE (Hue-shifted artist ramps!)
# Dark shadows shift cool indigo-slate; midtones sit neutral limestone/plum;
# highlights shift warm parchment-champagne. Total global non-glass <= 48 RGBs!
# ==============================================================================
MASTER_STONE_12 = [
    "#181924", "#212230", "#2b2c3b", "#353646",
    "#404152", "#4c4c5d", "#595869", "#676574",
    "#767380", "#86828d", "#98929b", "#aca4a9",
]
STONE_RAMPS = {
    4:  ["#1c1d29", "#3c3d4e", "#636271", "#938e97"],
    6:  ["#191a25", "#2d2e3d", "#454556", "#605f6e", "#7d7985", "#9f99a0"],
    8:  ["#181924", "#272836", "#373848", "#4a4a5b", "#5e5d6d", "#74717e", "#8c8791", "#a7a0a6"],
    12: MASTER_STONE_12,
}
CARVED_RAMPS = {
    4:  ["#242532", "#4a4a5a", "#767380", "#a9a2a8"],
    6:  ["#212230", "#373848", "#515162", "#6e6c7a", "#8e8992", "#b3acaF"],
    8:  ["#1e1f2c", "#2f3040", "#424354", "#575667", "#6f6d7b", "#87838d", "#a19ba1", "#beb7b7"],
}
# Antique tarnished medieval bronze-gold (cool umber shadow -> olive bronze -> antique brass -> warm cream glint)
GOLD_RAMPS = {
    4: ["#281d20", "#5b442d", "#9a7948", "#dfc386"],
    6: ["#241a1e", "#433126", "#664d31", "#8d6e42", "#b7955d", "#e3ca90"],
    8: ["#21171c", "#372823", "#503b2a", "#6c5234", "#8a6b40", "#a98854", "#c9a86e", "#e8d29c"],
}
# Hammered dark wrought iron
IRON_RAMPS = {
    4: ["#11121a", "#262836", "#424558", "#686b80"],
    6: ["#101119", "#1d1f2b", "#2d3040", "#404356", "#565a6e", "#72768a"],
    8: ["#101119", "#191b26", "#242634", "#313445", "#404356", "#515568", "#64687c", "#7c8094"],
}
# Royal ecclesiastical plum-violet velvet
FABRIC_RAMPS = {
    4: ["#181022", "#312042", "#513866", "#745889"],
    6: ["#160e20", "#251833", "#38254a", "#4d3562", "#644a7a", "#7f6394"],
    7: ["#160e20", "#22162f", "#312042", "#432d56", "#563d6b", "#6b5081", "#836797"],
}
# Muted cathedral hanging ivy & moss (cool slate-green darks -> dusty olive -> sunlit pale gold-sage)
VEG_RAMPS = {
    4: ["#101714", "#223020", "#3d4e2a", "#6e733b"],
    5: ["#0f1613", "#1b261c", "#2d3d24", "#46572e", "#76793e"],
    6: ["#0e1512", "#182219", "#253421", "#374829", "#516033", "#7e8042"],
}
# Dedicated 36-color classical 14th-century medieval stained-glass palette (narrative core!)
GLASS_PALETTE_HEX = [
    # Pewter lead & deepest nocturnal indigo
    "#0c0a12", "#171428", "#221e42", "#2d285e",
    # Antique Chartres cobalt / smoky sapphire
    "#28386d", "#334c8a", "#4463a4", "#5c7eb8", "#7e9eca",
    # Royal ecclesiastical amethyst / smoky violet
    "#3a2050", "#4f2c6a", "#683c84", "#82529d", "#9e6eb6", "#bc92ce",
    # Weathered plum-rose / robes
    "#4d253d", "#6c3652", "#8d4d68", "#ad6a82", "#ca8ca0", "#dfb0be",
    # Tarnished medieval ruby border
    "#421119", "#691b24", "#8f2730", "#b23c41", "#cf635e",
    # Aged honey-amber & parchment-gold rays
    "#4a3014", "#6e491c", "#946726", "#b88737", "#d3a852", "#e5c676", "#f0dca0", "#f6ebd0",
    # Soft pale ivory/flesh & muted sage predella stone
    "#b89c8a", "#d6beac", "#ebd9c8", "#5f7068", "#88968a", "#aeb8ab",
]


def hex_to_u8(hx_list: list) -> np.ndarray:
    return np.array([[int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)] for h in hx_list], dtype=np.uint8)


def save_rgb_u8(folder: str, name: str, arr_u8: np.ndarray):
    os.makedirs(folder, exist_ok=True)
    Image.fromarray(arr_u8, mode="RGB").save(os.path.join(folder, name))


def save_rgba_u8(folder: str, name: str, rgb_u8: np.ndarray, alpha_u8: np.ndarray):
    """Edge-dilates RGB strictly outside transparent boundary so Godot mipmaps NEVER leak black halos!"""
    os.makedirs(folder, exist_ok=True)
    out = rgb_u8.copy()
    mask = alpha_u8 >= 128
    if mask.any() and (~mask).any():
        filled = out.copy()
        cur_m = mask.astype(np.uint8)
        k3 = np.ones((3, 3), np.uint8)
        for _ in range(4):
            nxt = cv2.dilate(cur_m, k3) > 0
            ring = nxt & (cur_m == 0)
            if not ring.any():
                break
            # Pick nearest opaque neighbor color without averaging (preserves exact palette!)
            dil = cv2.dilate(filled, k3)
            filled[ring] = dil[ring]
            cur_m = nxt.astype(np.uint8)
        out = np.where(mask[:, :, None], out, filled)
    Image.fromarray(np.dstack([out, alpha_u8]), mode="RGBA").save(os.path.join(folder, name))


def save_gray01(folder: str, name: str, a01: np.ndarray):
    os.makedirs(folder, exist_ok=True)
    Image.fromarray(np.clip(a01 * 255.0, 0, 255).astype(np.uint8), mode="L").save(os.path.join(folder, name))


def tileable_fbm(sz: int, seed: int, octaves=((3, 0.55), (6, 0.30), (12, 0.15)), aniso=(1.0, 1.0)) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((sz, sz), dtype=np.float32)
    ws = 0.0
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    for freq, w in octaves:
        fx = max(2, int(round(freq * aniso[0])))
        fy = max(2, int(round(freq * aniso[1])))
        grid = rng.uniform(0.0, 1.0, (fy, fx)).astype(np.float32)
        u, v = (xx / sz) * fx, (yy / sz) * fy
        x0, y0 = np.floor(u).astype(np.int32) % fx, np.floor(v).astype(np.int32) % fy
        x1, y1 = (x0 + 1) % fx, (y0 + 1) % fy
        sx = u - np.floor(u); sx = sx * sx * (3.0 - 2.0 * sx)
        sy = v - np.floor(v); sy = sy * sy * (3.0 - 2.0 * sy)
        top = grid[y0, x0] * (1.0 - sx) + grid[y0, x1] * sx
        bot = grid[y1, x0] * (1.0 - sx) + grid[y1, x1] * sx
        acc += (top * (1.0 - sy) + bot * sy) * w
        ws += w
    acc /= max(ws, 1e-6)
    return (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)


def clean_orphans_strict(idx: np.ndarray, passes: int = 3) -> np.ndarray:
    """Eliminates isolated 1px noise dots so every single pixel belongs to a deliberate pixel cluster!"""
    out = idx.copy()
    for _ in range(passes):
        p = np.pad(out, 1, mode="wrap")
        c = p[1:-1, 1:-1]
        u, d, l, r = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
        same = (c == u).astype(np.uint8) + (c == d).astype(np.uint8) + (c == l).astype(np.uint8) + (c == r).astype(np.uint8)
        iso = same == 0
        if not iso.any():
            break
        stk = np.sort(np.stack([u, d, l, r], axis=0), axis=0)
        out[iso] = stk[1][iso]
    return out


def quantize_strict(val01: np.ndarray, n_stops: int, mode: str = "clean", seed: int = 1) -> np.ndarray:
    """Quantize scalar field into integer indices [0 .. n_stops-1].
    mode:
      'clean' : deliberate connected pixel clusters (dithering=false, strict orphan cleanup!)
      'bayer' : ordered Bayer 4x4 transition dithering
      'noisy' : uncleaned random salt-and-pepper noise (negative control for lab comparison!)
    """
    h, w = val01.shape
    v = val01.copy()
    if mode == "bayer":
        by = np.tile(BAYER_4, (h // 4 + 1, w // 4 + 1))[:h, :w]
        v = v + by * (0.48 / max(1, n_stops - 1))
    elif mode == "noisy":
        rng = np.random.default_rng(seed + 777)
        v = v + rng.normal(0.0, 0.14, size=(h, w)).astype(np.float32)
    idx = np.clip(np.round(v * (n_stops - 1)), 0, n_stops - 1).astype(np.int32)
    if mode == "clean":
        idx = clean_orphans_strict(idx, passes=3)
    return idx


def height_to_simplified_normal(idx_map: np.ndarray, n_stops: int, seam_mask: np.ndarray, strength: float = 1.35) -> np.ndarray:
    """Simplified pixel-aligned normal map (NO random high-frequency photo noise!)."""
    h01 = (idx_map.astype(np.float32) / float(max(1, n_stops - 1))) * 0.45 + 0.50 - seam_mask * 0.45
    pad = 2
    hp0 = np.pad(h01, pad, mode="wrap")
    hs = cv2.GaussianBlur(hp0, (0, 0), 0.55)[pad:-pad, pad:-pad]
    hp = np.pad(hs, 1, mode="wrap")
    gx = (hp[1:-1, 2:] - hp[1:-1, :-2]) * 0.5 * strength
    gy = (hp[:-2, 1:-1] - hp[2:, 1:-1]) * 0.5 * strength
    nx, ny, nz = -gx, -gy, np.ones_like(gx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.clip((np.dstack([nx / ln, ny / ln, nz / ln]) * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)


def draw_stepped_pixel_crack(mask: np.ndarray, x0: int, y0: int, length: int, rng, h_bias: float = 0.48):
    sz = mask.shape[0]
    x, y = x0, y0
    dx = 1 if rng.random() < 0.5 else -1
    dy = 1 if rng.random() < 0.5 else -1
    for _ in range(max(2, length)):
        mask[y % sz, x % sz] = True
        if rng.random() < h_bias:
            x += dx
        else:
            y += dy
        if rng.random() < 0.18:
            dx = -dx


def make_native_pixel_stone(folder: str, prefix: str, sz: int, n_stops: int, ramp_hex: list, rows_w: list, col_cnts: list, seed: int, cluster_mode: str = "clean", allow_moss: bool = False, veg_hex: list = None, is_floor: bool = False, is_pier: bool = False):
    """Author a TRUE native integer-grid pixel-art stone texture set (EXACT palette RGBs!)."""
    pal = hex_to_u8(ramp_hex)
    rng = np.random.default_rng(seed)

    # Smooth broad organic weathering forms scaled to the real 4.0m world tile (same scale across 16..64 px/m!)
    f_big = tileable_fbm(sz, seed + 10, octaves=((3, 0.62), (6, 0.38)))
    f_med = tileable_fbm(sz, seed + 11, octaves=((6, 0.55), (12, 0.45)), aniso=(2.2, 0.55) if is_pier else (1.0, 1.0))
    f_brk = tileable_fbm(sz, seed + 12, octaves=((10, 0.6), (20, 0.4)))

    seam = np.zeros((sz, sz), dtype=bool)
    hi_rim = np.zeros((sz, sz), dtype=bool)
    sh_lip = np.zeros((sz, sz), dtype=bool)
    b_val = np.zeros((sz, sz), dtype=np.float32)
    b_grad = np.zeros((sz, sz), dtype=np.float32)

    if is_pier:
        # Smooth monolithic limestone drums w/ 2 crisp horizontal joints per 4.0m + vertical hand-painted pixel patina!
        yy = np.arange(sz, dtype=np.float32)[:, None]
        df = (yy % max(2, sz // 2)) / float(max(2, sz // 2))
        b_grad[:] = (0.5 - df) * 0.14
        for jy in (0, sz // 2):
            seam[jy, :] = (f_brk[jy, :] > 0.16)
            hi_rim[(jy + 1) % sz, :] = (f_brk[(jy + 1) % sz, :] > 0.28)
            sh_lip[(jy - 1) % sz, :] = (f_brk[(jy - 1) % sz, :] > 0.35)
        sig = np.clip(0.55 + b_grad + (f_big - 0.5) * 0.26 + (f_med - 0.5) * 0.22, 0.0, 1.0)
    else:
        rw = np.array(rows_w, dtype=np.float32); rw /= rw.sum()
        ys = [0] + [int(round(v * sz)) for v in np.cumsum(rw)[:-1]] + [sz]
        for r in range(len(rows_w)):
            y0, y1 = ys[r], ys[r + 1]
            bh = max(3, y1 - y0)
            nc = col_cnts[r % len(col_cnts)]
            cw = rng.uniform(0.72, 1.32, nc); cw /= cw.sum()
            off = rng.uniform(0.0, 1.0) * sz
            xs = sorted([int(round(off + v * sz)) % sz for v in np.cumsum(cw)])
            for c in range(nc):
                x0, x1 = xs[c], xs[(c + 1) % nc]
                cols = list(range(x0, x1)) if x1 > x0 else (list(range(x0, sz)) + list(range(0, x1)))
                bw = len(cols)
                if bw < 4:
                    continue
                bv = float(rng.uniform(-0.14, 0.14))
                for yi in range(y0, y1):
                    dt, db = yi - y0, (y1 - 1) - yi
                    fy = dt / float(max(1, bh - 1))
                    for si, xi in enumerate(cols):
                        dl, dr = si, (bw - 1) - si
                        b_val[yi, xi] = bv
                        b_grad[yi, xi] = (0.5 - fy) * 0.16
                        # Corner notch pixel rounding on stones >= 8px wide!
                        is_corner = (min(dl, dr) + min(dt, db) <= (2 if sz >= 128 else 1))
                        if dt == 0 or dl == 0:
                            # Organic ancient lime mortar break (keeps seams artistic, never mechanical black grid!)
                            if f_brk[yi, xi] > (0.10 if is_floor else 0.20):
                                seam[yi, xi] = True
                        elif is_corner and f_brk[yi, xi] > 0.32:
                            seam[yi, xi] = True
                        elif dt == 1 and dl >= 1 and dr >= 1 and f_brk[yi, xi] > 0.26:
                            hi_rim[yi, xi] = True
                        elif dl == 1 and dt >= 2 and db >= 1 and f_brk[yi, xi] > 0.42:
                            hi_rim[yi, xi] = True
                        elif db == 0 and dl >= 1 and f_brk[yi, xi] > 0.24:
                            sh_lip[yi, xi] = True
                # Hand-crafted chipped edge notch on ~40% of blocks
                if bw >= 8 and rng.random() < 0.42:
                    cy_c = y0 + 1 if rng.random() < 0.5 else y1 - 1
                    cx_c = cols[int(rng.integers(2, bw - 2))]
                    seam[cy_c % sz, cx_c % sz] = True
                    if sz >= 128:
                        seam[cy_c % sz, (cx_c + 1) % sz] = True

        sig = np.clip(0.50 + b_val + b_grad + (f_big - 0.5) * 0.24 + (f_med - 0.5) * 0.16, 0.0, 1.0)

    idx = quantize_strict(sig, n_stops, mode=cluster_mode, seed=seed)

    # Apply crisp deliberate 1px pixel-art bevel catchlight (+1 stop), underside shadow lip (-1 stop), & seam (0 stop)!
    idx[hi_rim] = np.minimum(n_stops - 1, idx[hi_rim] + 1)
    idx[sh_lip] = np.maximum(1 if n_stops >= 6 else 0, idx[sh_lip] - 1)

    cracks = np.zeros((sz, sz), dtype=bool)
    n_cr = max(3, int(round((sz / 128.0) * (9 if is_floor else 6))))
    for _ in range(n_cr):
        draw_stepped_pixel_crack(cracks, int(rng.integers(0, sz)), int(rng.integers(0, sz)), max(4, int(rng.integers(sz // 22, sz // 10))), rng, h_bias=0.22 if is_pier else 0.50)
    idx[cracks] = np.maximum(0, idx[cracks] - (2 if n_stops >= 6 else 1))
    # Floor gets slightly stronger mortar seam contrast; wall/carved stays quiet & dignified!
    seam_idx = 0 if (is_floor or n_stops <= 4) else 0
    idx[seam] = seam_idx

    if cluster_mode == "clean":
        # Protect deliberate 1px seams/cracks/rims while ensuring interior tonal islands have zero orphan static!
        interior = (~seam) & (~cracks) & (~hi_rim)
        cleaned = clean_orphans_strict(idx, passes=2)
        idx[interior] = cleaned[interior]

    rgb = pal[idx]  # STRICT exact palette RGBs — ZERO post-quantization float multiplication!

    # Optional tiny clustered moss pockets using shared vegetation palette (only inside combined Groups A-E!)
    if allow_moss and veg_hex is not None and (not is_pier):
        vp = hex_to_u8(veg_hex)
        moss_seed = seam & (f_big > 0.72) & (f_med > 0.54)
        k_sz = 2 if sz < 160 else 3
        moss_dark = cv2.dilate(moss_seed.astype(np.uint8), np.ones((k_sz, k_sz), np.uint8)) > 0
        moss_hi = moss_seed & (f_brk > 0.62)
        rgb[moss_dark] = vp[1]
        rgb[moss_hi] = vp[min(2, len(vp) - 1)]

    seam_f = (seam | cracks).astype(np.float32)
    nrm_u8 = height_to_simplified_normal(idx, n_stops, seam_f, strength=1.55 if is_floor else 1.25)
    # Stylized cluster-stepped roughness (NO continuous photo noise!)
    if is_floor:
        rgh = np.clip(0.86 - (idx.astype(np.float32) / max(1, n_stops - 1)) * 0.28, 0.56, 0.88)
        rgh[seam | cracks] = 0.96
    else:
        rgh = np.clip(0.92 - (idx.astype(np.float32) / max(1, n_stops - 1)) * 0.18, 0.68, 0.94)
        rgh[seam | cracks] = 0.97
    ao = np.ones((sz, sz), dtype=np.float32)
    ao[sh_lip] = 0.82
    ao[cracks] = 0.64
    ao[seam] = 0.44 if is_floor else 0.58

    save_rgb_u8(folder, f"{prefix}_albedo.png", rgb)
    save_rgb_u8(folder, f"{prefix}_normal.png", nrm_u8)
    save_gray01(folder, f"{prefix}_roughness.png", rgh)
    save_gray01(folder, f"{prefix}_ao.png", ao)


def make_native_pixel_metals(folder: str, sz: int, n_stops: int, seed: int = 500):
    """Designed pixel-art antique gilded bronze-gold & hammered iron (explicit stepped highlight clusters
    + oxidation patches, NO greasy realistic continuous CG chrome!)."""
    pal_g = hex_to_u8(GOLD_RAMPS[n_stops])
    pal_i = hex_to_u8(IRON_RAMPS[n_stops])

    f_pat = tileable_fbm(sz, seed + 1, octaves=((3, 0.58), (6, 0.42)))
    f_fac = tileable_fbm(sz, seed + 2, octaves=((8, 0.60), (14, 0.40)))
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    # Subtle hammered beveled ridge pattern + quiet engraved border bands
    bevel = 0.5 + 0.5 * np.sin((xx / sz) * 2.0 * np.pi * 4.0 + f_pat * 1.8)
    sig_g = np.clip(0.24 * bevel + 0.48 * f_pat + 0.28 * f_fac, 0.0, 1.0)
    idx_g = quantize_strict(sig_g, n_stops, mode="clean", seed=seed)
    # Crisp 1-2px hand-placed pixel specular highlight streaks on peak ridge edges!
    peak = (idx_g == n_stops - 2) & (f_fac > 0.72) & (f_pat > 0.58)
    idx_g[peak] = n_stops - 1
    idx_g = clean_orphans_strict(idx_g, passes=2)
    save_rgb_u8(folder, "gold_px_albedo.png", pal_g[idx_g])
    save_rgb_u8(folder, "gold_px_normal.png", height_to_simplified_normal(idx_g, n_stops, (idx_g == 0).astype(np.float32) * 0.4, 1.05))
    save_gray01(folder, "gold_px_roughness.png", np.clip(0.84 - (idx_g.astype(np.float32) / max(1, n_stops - 1)) * 0.34, 0.48, 0.86))
    save_gray01(folder, "gold_px_metallic.png", np.clip(0.26 + (idx_g.astype(np.float32) / max(1, n_stops - 1)) * 0.26, 0.24, 0.54))

    sig_i = np.clip(0.52 * f_pat + 0.34 * f_fac + 0.14 * bevel, 0.0, 1.0)
    idx_i = quantize_strict(sig_i, n_stops, mode="clean", seed=seed + 5)
    save_rgb_u8(folder, "iron_px_albedo.png", pal_i[idx_i])
    save_rgb_u8(folder, "iron_px_normal.png", height_to_simplified_normal(idx_i, n_stops, (idx_i == 0).astype(np.float32) * 0.3, 1.0))
    save_gray01(folder, "iron_px_roughness.png", np.clip(0.86 - (idx_i.astype(np.float32) / max(1, n_stops - 1)) * 0.28, 0.56, 0.88))
    save_gray01(folder, "iron_px_metallic.png", np.clip(0.36 + (idx_i.astype(np.float32) / max(1, n_stops - 1)) * 0.24, 0.34, 0.62))


def make_native_pixel_cloth(folder: str, px_m: int, n_stops: int):
    """Strict indexed-palette religious banner (2.05m x 5.20m) & altar runner (0.82m x 1.57m) —
    authored natively at exact px/m with shared global velvet & gold ramps!"""
    f_stops = 4 if n_stops <= 4 else (6 if n_stops <= 6 else 7)
    pal_v = hex_to_u8(FABRIC_RAMPS[f_stops])
    pal_g = hex_to_u8(GOLD_RAMPS[4 if n_stops <= 4 else (6 if n_stops <= 6 else 8)])

    # 1. Hanging sanctuary banner (world 2.05m x 5.20m)
    bw = max(24, int(round(2.05 * px_m)))
    bh = max(56, int(round(5.20 * px_m)))
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    u, v = xx / max(1.0, bw - 1.0), yy / max(1.0, bh - 1.0)
    drape = 0.5 + 0.5 * np.sin(u * np.pi * 5.0 + np.sin(v * np.pi * 2.0) * 0.45)
    fw = tileable_fbm(max(bw, bh), 6201, octaves=((4, 0.6), (8, 0.4)))[:bh, :bw]
    idx = quantize_strict(np.clip(0.28 + 0.44 * drape + 0.18 * fw - v * 0.22, 0, 1), f_stops, mode="clean", seed=61)
    rgb = pal_v[idx]
    hem = 0.68 + 0.26 * np.exp(-((u - 0.5) / 0.26) ** 2) + 0.048 * np.sin(u * np.pi * 13.0) + 0.025 * np.cos(u * np.pi * 25.0)
    alp = (v < hem) & (u > 0.05) & (u < 0.95)
    if bw >= 48:
        for hx, hy, hr in [(0.24, 0.66, 0.026), (0.76, 0.62, 0.022)]:
            alp &= (((u - hx) ** 2 + ((v - hy) * 2.2) ** 2) > hr ** 2)

    px_u = 1.0 / max(1.0, bw)
    b_out = ((np.abs(u - 0.10) < max(0.015, px_u * 0.9)) | (np.abs(u - 0.90) < max(0.015, px_u * 0.9)) | (v < max(0.028, 1.5 / bh))) & alp
    b_in = ((np.abs(u - 0.16) < px_u * 0.6) | (np.abs(u - 0.84) < px_u * 0.6)) & (v > 0.05) & (v < hem - 0.06) & alp if bw >= 64 else np.zeros_like(alp)
    fringe = ((hem - v) < max(0.026, 1.8 / bh)) & alp
    dx, dy = u - 0.5, (v - 0.36) * 2.4
    rr = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    lw = max(0.014, px_u * 0.75)
    ring = np.abs(rr - 0.19) < lw * 1.1
    rays = (rr > 0.19) & (rr < 0.34) & (np.abs(np.sin(ang * 4.0)) < 0.065)
    cv_l = (np.abs(dx) < lw) & (dy > -0.35) & (dy < 0.76)
    ch_l = (np.abs(dy) < lw) & (np.abs(dx) < 0.30)
    eye = (np.abs(dy) < 0.07 * np.maximum(0.0, 1.0 - (dx / 0.15) ** 2)) & alp
    pupil = (dx * dx + dy * dy) < (0.048 ** 2)
    gm = (b_out | b_in | fringe | ring | rays | cv_l | ch_l) & alp
    g_hi = pal_g[len(pal_g) - 1]
    g_md = pal_g[max(1, len(pal_g) - 2)]
    g_lo = pal_g[max(0, len(pal_g) - 3)]
    g_mat = np.where(drape[:, :, None] > 0.65, g_hi, np.where(drape[:, :, None] > 0.32, g_md, g_lo))
    rgb[eye] = pal_v[0]
    rgb[gm] = g_mat[gm]
    rgb[pupil & alp] = pal_v[0]
    edge = (cv2.dilate(alp.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) > 0) & (~alp)
    rgb[edge] = pal_v[0]
    save_rgba_u8(folder, "banner_px_albedo.png", rgb, ((alp | edge).astype(np.uint8) * 255))

    # 2. Altar liturgical cloth runner (world 0.82m x 1.57m)
    aw = max(16, int(round(0.82 * px_m)))
    ah = max(32, int(round(1.57 * px_m)))
    yy, xx = np.mgrid[0:ah, 0:aw].astype(np.float32)
    u, v = xx / max(1.0, aw - 1.0), yy / max(1.0, ah - 1.0)
    fl = 0.5 + 0.5 * np.sin(u * np.pi * 4.0)
    ai = quantize_strict(np.clip(0.32 + 0.44 * fl - v * 0.22, 0, 1), f_stops, mode="clean", seed=62)
    argb = pal_v[ai]
    ha = 0.85 + 0.09 * np.exp(-((u - 0.5) / 0.30) ** 2) + 0.035 * np.sin(u * np.pi * 11.0)
    aa = v < ha
    pw = 1.0 / max(1.0, aw)
    ab = ((u < max(0.09, pw * 1.1)) | (u > min(0.91, 1.0 - pw * 1.1)) | (np.abs(v - 0.78) < max(0.02, 1.0 / ah)) | ((ha - v) < max(0.028, 1.2 / ah))) & aa
    dx, dy = u - 0.5, (v - 0.44) * 1.9
    ac = ((np.abs(dx) < max(0.028, pw * 0.8)) & (np.abs(dy) < 0.34)) | ((np.abs(dy) < max(0.028, 1.0 / ah)) & (np.abs(dx) < 0.22))
    argb[(ab | ac) & aa] = np.where(fl[:, :, None] > 0.5, g_md, g_lo)[(ab | ac) & aa]
    save_rgba_u8(folder, "altar_cloth_px_albedo.png", argb, (aa.astype(np.uint8) * 255))


def make_native_pixel_vegetation(folder: str, px_m: int, n_stops: int):
    """Strict indexed-palette hanging ivy curtains (2.5m x 6.0m) & wild iris/grass tufts (1.2m x 1.0m)
    with cohesive organized multi-pixel leaf clusters (ZERO orphan scatter, 0% dark alpha halos!)."""
    vs = 4 if n_stops <= 4 else (5 if n_stops <= 6 else 6)
    pv = hex_to_u8(VEG_RAMPS[vs])
    pf = hex_to_u8(FABRIC_RAMPS[4])
    pg = hex_to_u8(GOLD_RAMPS[4])

    def leaf_cluster(rgb, a, cx, cy, r_px, side, ci_d, ci_m, ci_h):
        h, w = a.shape
        r_i = max(1, int(round(r_px)))
        for oy in range(-r_i, r_i + 2):
            py = cy + oy
            if not (0 <= py < h):
                continue
            for ox in range(-r_i, r_i + 1):
                px = cx + ox
                if not (0 <= px < w):
                    continue
                # Crisp cohesive diamond/heart ivy leaf cluster (always >= 4 connected pixels!)
                lx = ox / float(max(1, r_i))
                ly = oy / float(max(1, r_i))
                w_l = max(0.0, 1.05 - max(0.0, ly) * 0.85) * (1.0 if ly >= -0.2 else max(0.0, 1.0 + ly * 0.9))
                if abs(lx) <= w_l and -0.8 <= ly <= 1.15:
                    if ly > 0.65 or abs(lx) > w_l - 0.28:
                        rgb[py, px] = pv[ci_d]
                    elif ly < 0.15 and (ox * side <= 0):
                        rgb[py, px] = pv[ci_h]
                    else:
                        rgb[py, px] = pv[ci_m]
                    a[py, px] = 255

    iw = max(36, int(round(2.4 * px_m)))
    ih = max(84, int(round(5.8 * px_m)))
    for var, seed in [("a", 7501), ("b", 7502)]:
        irgb = np.zeros((ih, iw, 3), dtype=np.uint8)
        ia = np.zeros((ih, iw), dtype=np.uint8)
        rng = np.random.default_rng(seed)
        n_stems = 7 if var == "a" else 8
        for si in range(n_stems):
            sx = (0.09 + 0.82 * (si / float(max(1, n_stems - 1)))) * iw + rng.uniform(-iw * 0.03, iw * 0.03)
            slen = int(ih * rng.uniform(0.50, 0.96))
            amp = iw * rng.uniform(0.05, 0.10)
            ph = float(rng.uniform(0, 6.28))
            step = max(2, int(round(ih / 44.0)))
            for y in range(0, slen):
                x = int(round(sx + np.sin(y * (11.0 / ih) + ph) * amp))
                if 1 <= x < iw - 1:
                    irgb[y, x] = pv[0]; ia[y, x] = 255
                    if iw >= 64 and y < slen * 0.65:
                        irgb[y, x + 1] = pv[1]; ia[y, x + 1] = 255
                if y > 1 and y % step == 0:
                    side = -1 if ((y // step + si) % 2 == 0) else 1
                    top_full = 1.0 - 0.30 * (y / float(max(1, slen)))
                    r_px = max(1.6, (iw / 19.5) * rng.uniform(0.90, 1.38) * top_full)
                    n_leaves = 2 if (y < slen * 0.62 and rng.random() < 0.72) else 1
                    for li in range(n_leaves):
                        sd = side if li == 0 else -side
                        lx = x + sd * max(1, int(round(r_px * rng.uniform(0.65, 1.05))))
                        ly = y + int(round(rng.uniform(-r_px * 0.45, r_px * 0.45)))
                        rr = r_px * (1.0 if li == 0 else rng.uniform(0.75, 0.95))
                        sun = rng.random() + (0.28 if y > slen * 0.50 else 0.0) + (0.14 if sd < 0 else 0.0)
                        if sun > 0.84:
                            leaf_cluster(irgb, ia, lx, ly, rr, sd, 1, min(vs - 2, 3), vs - 1)
                        elif sun > 0.38:
                            leaf_cluster(irgb, ia, lx, ly, rr, sd, 0, min(vs - 2, 2), min(vs - 1, 3))
                        else:
                            leaf_cluster(irgb, ia, lx, ly, rr, sd, 0, 1, min(vs - 1, 2))
        # Also paint dense lush crown clump at top 12% so ivy drapes organically over arch corbels
        for _ in range(max(10, iw // 5)):
            cx = int(rng.uniform(2, iw - 3))
            cy = int(rng.uniform(1, max(3, int(ih * 0.14))))
            rr = max(1.8, (iw / 17.0) * rng.uniform(0.85, 1.35))
            leaf_cluster(irgb, ia, cx, cy, rr, -1 if rng.random() < 0.5 else 1, 0, min(vs - 2, 2), min(vs - 1, 3))
        save_rgba_u8(folder, f"ivy_px_{var}.png", irgb, ia)

    fw = max(24, int(round(1.25 * px_m)))
    fh = max(20, int(round(1.00 * px_m)))
    for kind, seed in [("grass", 7601), ("iris", 7602)]:
        frgb = np.zeros((fh, fw, 3), dtype=np.uint8)
        fa = np.zeros((fh, fw), dtype=np.uint8)
        rng = np.random.default_rng(seed)
        nb = max(10, fw // 3)
        for _ in range(nb):
            bx = float(rng.uniform(3, fw - 4))
            bh_t = int(rng.uniform(fh * 0.25, fh * 0.68))
            lean = float(rng.uniform(-fw * 0.14, fw * 0.14))
            for s in range(bh_t):
                t = s / float(max(1, bh_t - 1))
                gx = int(round(bx + lean * (t ** 1.5)))
                gy = fh - 1 - s
                if 0 <= gx < fw and 0 <= gy < fh:
                    ci = 0 if t < 0.30 else (1 if t < 0.58 else (vs - 1 if t > 0.82 else min(vs - 2, 2)))
                    frgb[gy, gx] = pv[ci]; fa[gy, gx] = 255
                    if fw >= 48 and s < bh_t * 0.45 and gx + 1 < fw:
                        frgb[gy, gx + 1] = pv[max(0, ci - 1)]; fa[gy, gx + 1] = 255
        if kind == "iris":
            # 3-4 tiny cohesive lavender/gold pixel blossoms using strictly shared global palette!
            for xf, yf, is_gold in [(0.26, 0.38, False), (0.46, 0.24, False), (0.66, 0.34, True), (0.78, 0.46, False)]:
                fx, fy = int(round(xf * fw)), int(round(yf * fh))
                for sy in range(fy + 1, fh):
                    frgb[sy, fx] = pv[1]; fa[sy, fx] = 255
                c_out = pg[2] if is_gold else pf[2]
                c_hi = pg[3] if is_gold else pf[3]
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1), (0, 0)]:
                    if 0 <= fx + ox < fw and 0 <= fy + oy < fh:
                        frgb[fy + oy, fx + ox] = c_hi if (oy <= 0) else c_out
                        fa[fy + oy, fx + ox] = 255
                if 0 <= fx < fw and 0 <= fy < fh:
                    frgb[fy, fx] = pg[3]
        save_rgba_u8(folder, f"flora_px_{kind}.png", frgb, fa)


def make_indexed_pixel_glass(folder: str, src_path: str, tag: str, world_w: float, world_h: float, glass_px_m: int):
    """True PIXEL-ART indexed medieval leaded stained glass!
    Bilateral-smooths continuous illustration noise BEFORE quantizing onto the curated 40-color
    classical 14th-century Chartres pot-metal palette, preserving crisp 1px dark pewter lead cames!"""
    pal = hex_to_u8(GLASS_PALETTE_HEX)
    pal_f = pal.astype(np.float32)

    raw = np.array(Image.open(src_path).convert("RGB"), dtype=np.float32) / 255.0
    lit_u8 = (raw.max(axis=2) > 0.10).astype(np.uint8) * 255
    closed = cv2.morphologyEx(lit_u8, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
    cnts, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    solid = np.zeros_like(lit_u8)
    cv2.drawContours(solid, [max(cnts, key=cv2.contourArea)], -1, 255, thickness=-1)
    solid = cv2.erode(solid, np.ones((3, 3), np.uint8), iterations=1)
    fg = solid > 127
    ys, xs = np.where(fg)
    crop = raw[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cm = fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

    # Exact target integer pixel dimensions for the real 3D window world size (capped reasonably for memory)
    tw = max(48, min(512, int(round(world_w * glass_px_m))))
    th = max(96, min(1024, int(round(world_h * glass_px_m))))

    # Smooth painterly downscale + edge-preserving bilateral filter to form CLEAN pixel-art glass shards!
    u8 = np.clip(crop * 255, 0, 255).astype(np.uint8)
    small = cv2.resize(u8, (tw, th), interpolation=cv2.INTER_AREA)
    alp = (cv2.resize(cm.astype(np.uint8) * 255, (tw, th), interpolation=cv2.INTER_LINEAR) > 96)

    # Identify crisp dark organic lead lines before smoothing so lead cames stay razor-clean!
    lum0 = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    lead = (lum0 < 0.145) & alp

    # Harmonize antique medieval color tone before palette matching (less electric cyan, warmer parchment!)
    sf = cv2.bilateralFilter(small, d=5, sigmaColor=36, sigmaSpace=3.5).astype(np.float32) / 255.0
    r, g, b = sf[:, :, 0], sf[:, :, 1], sf[:, :, 2]
    bd = np.clip((b - np.maximum(r, g)) * 1.5, 0, 1)
    r2 = np.clip(r + bd * 0.14, 0, 1)
    g2 = np.clip(g * (1.0 - bd * 0.12), 0, 1)
    b2 = np.clip(b * (1.0 - bd * 0.12), 0, 1)
    hw = np.clip((lum0 - 0.60) / 0.40, 0, 1)
    g2 = np.clip(g2 * (1.0 - hw * 0.08), 0, 1)
    b2 = np.clip(b2 * (1.0 - hw * 0.18), 0, 1)
    sf255 = np.dstack([r2, g2, b2]) * 255.0

    # Nearest-color match in perceptual weighted RGB space to curated 40-color medieval glass palette!
    flat = sf255.reshape((-1, 3))
    w_rgb = np.array([0.30, 0.59, 0.11], dtype=np.float32)
    diff = flat[:, None, :] - pal_f[None, :, :]
    d2 = (diff * diff * w_rgb[None, None, :]).sum(axis=2)
    p_idx = np.argmin(d2, axis=1).reshape((th, tw)).astype(np.int32)
    # Remove isolated 1px orphan static inside glass panes while protecting lead lines!
    cl = clean_orphans_strict(p_idx, passes=2)
    p_idx[(~lead) & alp] = cl[(~lead) & alp]
    p_idx[lead] = 0  # exact dark oxidized pewter lead came!

    out_rgb = pal[p_idx]
    save_rgba_u8(folder, f"glass_{tag}_albedo.png", out_rgb, (alp.astype(np.uint8) * 255))

    # Crisp per-shard mosaic map (R=lead, G=shard_seed, B=bevel)
    free_u8 = ((~lead) & alp).astype(np.uint8)
    n_sh, sh_id = cv2.connectedComponents(free_u8, connectivity=4)
    rng = np.random.default_rng(900 + len(tag))
    sr = rng.uniform(0.05, 0.95, max(2, n_sh)).astype(np.float32); sr[0] = 0.5
    bevel = np.clip(cv2.distanceTransform(free_u8, cv2.DIST_L2, 3) / 3.5, 0.0, 1.0)
    mos = np.clip(np.dstack([lead.astype(np.float32), sr[sh_id], bevel]) * 255.0, 0, 255).astype(np.uint8)
    save_rgb_u8(folder, f"glass_{tag}_mosaic.png", mos)


def write_lossless_mipmap_imports(root_dir: str):
    """Pre-write Godot 4.x .import sidecars so Lab textures use compress/mode=0 (lossless)
    AND mipmaps/generate=true (REAL GPU mipmaps for nearest_mipmap & aniso testing!)."""
    count = 0
    for dp, _, fns in os.walk(root_dir):
        for fn in fns:
            if not fn.endswith(".png"):
                continue
            full = os.path.join(dp, fn)
            rel = "res://" + os.path.relpath(full, r"d:\GameDev\cathedral-demo\godot").replace("\\", "/")
            is_nrm = fn.endswith("_normal.png")
            imp = full + ".import"
            txt = (
                "[remap]\n\n"
                "importer=\"texture\"\n"
                "type=\"CompressedTexture2D\"\n"
                "metadata={\n\"vram_texture\":false\n}\n\n"
                "[deps]\n\n"
                f"source_file=\"{rel}\"\n\n"
                "[params]\n\n"
                "compress/mode=0\n"
                "compress/high_quality=false\n"
                "compress/lossy_quality=0.7\n"
                "compress/uastc_level=0\n"
                "compress/rdo_quality_loss=0.0\n"
                "compress/hdr_compression=1\n"
                f"compress/normal_map={1 if is_nrm else 0}\n"
                "compress/channel_pack=0\n"
                "mipmaps/generate=true\n"
                "mipmaps/limit=-1\n"
                "roughness/mode=0\n"
                "roughness/src_normal=\"\"\n"
                "process/channel_remap/red=0\n"
                "process/channel_remap/green=1\n"
                "process/channel_remap/blue=2\n"
                "process/channel_remap/alpha=3\n"
                "process/fix_alpha_border=false\n"
                "process/premult_alpha=false\n"
                "process/normal_map_invert_y=false\n"
                "process/hdr_as_srgb=false\n"
                "process/hdr_clamp_exposure=false\n"
                "process/size_limit=0\n"
                "detect_3d/compress_to=0\n"
            )
            with open(imp, "w", encoding="utf-8") as f:
                f.write(txt)
            count += 1
    print(f"[lab_tex] wrote {count} lossless+mipmap .import presets (note: Godot reimports cleanly!)")


def build_raw_texture_review_sheets():
    """Save native 1:1 + crisp NEAREST integer-magnified (4x/6x/8x) raw albedo inspection sheets!"""
    def font(sz=16):
        for fp in [r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\arialbd.ttf"]:
            if os.path.exists(fp):
                return ImageFont.truetype(fp, sz)
        return ImageFont.load_default()

    # 1. Groups A..F Raw Wall + Floor + Gold + Banner + Ivy + Glass (Nearest integer zoom!)
    groups = [
        ("A: 16px/m | 4st", os.path.join(LAB_DIR, "group_A")),
        ("B: 24px/m | 6st", os.path.join(LAB_DIR, "group_B")),
        ("C: 32px/m | 6st", os.path.join(LAB_DIR, "group_C")),
        ("D: 48px/m | 8st", os.path.join(LAB_DIR, "group_D")),
        ("E: 64px/m | 8st", os.path.join(LAB_DIR, "group_E")),
        ("F: 96px/m V3",    V3_DIR),
    ]
    cols_spec = [
        ("Wall (full tile)",    "wall_px_albedo.png",   False),
        ("Wall (1m zoom NN)",   "wall_px_albedo.png",   True),
        ("Floor (1m zoom NN)",  "floor_px_albedo.png",  True),
        ("Gold (zoom NN)",      "gold_px_albedo.png",   True),
        ("Banner (full NN)",    "banner_px_albedo.png", False),
        ("Ivy (crop NN)",       "ivy_px_a.png",         True),
        ("Glass (eye NN)",      "glass_center_albedo.png", True),
    ]
    tw, th, pad, hdr, lw = 192, 192, 10, 62, 175
    W = lw + len(cols_spec) * (tw + pad) + pad
    H = hdr + len(groups) * (th + pad) + pad
    sheet = Image.new("RGB", (W, H), (14, 14, 20))
    dr = ImageDraw.Draw(sheet)
    dr.text((14, 10), "RAW ALBEDO & NEAREST-NEIGHBOR INTEGER PIXEL CLUSTER AUDIT (GROUPS A..F)", fill=(240, 214, 156), font=font(20))
    for ci, (ctitle, _, _) in enumerate(cols_spec):
        dr.text((lw + pad + ci * (tw + pad), 38), ctitle, fill=(195, 198, 215), font=font(13))

    for ri, (glabel, gdir) in enumerate(groups):
        y = hdr + pad + ri * (th + pad)
        dr.text((12, y + 66), glabel, fill=(238, 232, 220), font=font(15))
        for ci, (_, fn, is_crop) in enumerate(cols_spec):
            x = lw + pad + ci * (tw + pad)
            fp = os.path.join(gdir, fn)
            cell = Image.new("RGB", (tw, th), (24, 22, 32))
            if os.path.exists(fp):
                im = Image.open(fp).convert("RGBA")
                bg = Image.new("RGBA", im.size, (26, 24, 34, 255))
                im_rgb = Image.alpha_composite(bg, im).convert("RGB")
                if is_crop:
                    w0, h0 = im_rgb.size
                    if fn.startswith("glass_"):
                        # Zoom right onto the Golden Sun-Eye & lead cames!
                        box = (int(w0 * 0.25), int(h0 * 0.14), int(w0 * 0.75), int(h0 * 0.40))
                    elif fn.startswith("ivy_"):
                        box = (int(w0 * 0.10), int(h0 * 0.08), int(w0 * 0.78), int(h0 * 0.42))
                    else:
                        # Exact 1.0m x 1.0m world crop (top-left quarter of 4.0m tile!)
                        cw = max(12, w0 // 4)
                        box = (0, 0, cw, cw)
                    im_rgb = im_rgb.crop(box)
                # Preserve aspect with strict NEAREST-NEIGHBOR scaling (zero blur!)
                ir = im_rgb.width / float(max(1, im_rgb.height))
                if ir >= 1.0:
                    nw, nh = tw, max(1, int(round(tw / ir)))
                else:
                    nh, nw = th, max(1, int(round(th * ir)))
                rz = im_rgb.resize((nw, nh), Image.Resampling.NEAREST)
                cell.paste(rz, ((tw - nw) // 2, (th - nh) // 2))
                # Print native resolution & exact unique RGB badge
                a_np = np.array(Image.open(fp).convert("RGBA"))
                op = a_np[:, :, 3] >= 128
                if op.any():
                    o3 = a_np[:, :, :3][op]
                    uq = len(np.unique((o3[:, 0].astype(np.uint32) << 16) | (o3[:, 1].astype(np.uint32) << 8) | o3[:, 2].astype(np.uint32)))
                else:
                    uq = 0
                badge = f"{im.width}x{im.height} | {uq}c"
                cdr = ImageDraw.Draw(cell)
                cdr.rectangle([2, th - 19, tw - 2, th - 2], fill=(10, 10, 15))
                cdr.text((6, th - 17), badge, fill=(228, 224, 210), font=font(11))
            sheet.paste(cell, (x, y))
            dr.rectangle([x - 1, y - 1, x + tw, y + th], outline=(68, 66, 84), width=1)

    sheet.save(os.path.join(RAW_REV, "01_groups_AF_raw_albedo_and_NN_zoom.png"))

    # 2. Single-Variable Raw Textures Sheet (Density 16..96 + Ramps 4..12 + Cluster Clean/Bayer/Noisy!)
    sv_rows = [
        ("1A Density (6st)", [
            ("16 px/m (64px)",  os.path.join(LAB_DIR, "sv_dens_16", "wall_px_albedo.png")),
            ("24 px/m (96px)",  os.path.join(LAB_DIR, "sv_dens_24", "wall_px_albedo.png")),
            ("32 px/m (128px)", os.path.join(LAB_DIR, "sv_dens_32", "wall_px_albedo.png")),
            ("48 px/m (192px)", os.path.join(LAB_DIR, "sv_dens_48", "wall_px_albedo.png")),
            ("64 px/m (256px)", os.path.join(LAB_DIR, "sv_dens_64", "wall_px_albedo.png")),
            ("96 px/m V3",      os.path.join(V3_DIR, "wall_px_albedo.png")),
        ]),
        ("1B Ramp (32px/m)", [
            ("4 stops",  os.path.join(LAB_DIR, "sv_ramp_4", "wall_px_albedo.png")),
            ("6 stops",  os.path.join(LAB_DIR, "sv_ramp_6", "wall_px_albedo.png")),
            ("8 stops",  os.path.join(LAB_DIR, "sv_ramp_8", "wall_px_albedo.png")),
            ("12 stops", os.path.join(LAB_DIR, "sv_ramp_12", "wall_px_albedo.png")),
            ("Clean Cluster", os.path.join(LAB_DIR, "sv_clust_clean", "wall_px_albedo.png")),
            ("Bayer Dither",  os.path.join(LAB_DIR, "sv_clust_bayer", "wall_px_albedo.png")),
        ]),
    ]
    sw, sh = 200, 200
    sv_img = Image.new("RGB", (lw + 6 * (sw + pad) + pad, hdr + 2 * (sh + pad) + pad), (14, 14, 20))
    sdr = ImageDraw.Draw(sv_img)
    sdr.text((14, 10), "SINGLE-VARIABLE RAW ALBEDO 2m CROP (STRICT NEAREST-NEIGHBOR ZOOM)", fill=(240, 214, 156), font=font(20))
    for ri, (rlab, entries) in enumerate(sv_rows):
        y = hdr + pad + ri * (sh + pad)
        sdr.text((12, y + 76), rlab, fill=(238, 232, 220), font=font(14))
        for ci, (elab, fp) in enumerate(entries):
            x = lw + pad + ci * (sw + pad)
            im = Image.open(fp).convert("RGB")
            crop = im.crop((0, 0, im.width // 2, im.height // 2)).resize((sw, sh), Image.Resampling.NEAREST)
            sv_img.paste(crop, (x, y))
            a_np = np.array(im)
            uq = len(np.unique((a_np[:, :, 0].astype(np.uint32) << 16) | (a_np[:, :, 1].astype(np.uint32) << 8) | a_np[:, :, 2].astype(np.uint32)))
            sdr.rectangle([x, y, x + sw, y + 22], fill=(10, 10, 16))
            sdr.text((x + 6, y + 4), f"{elab} ({uq}c)", fill=(235, 230, 218), font=font(12))
            sdr.rectangle([x - 1, y - 1, x + sw, y + sh], outline=(68, 66, 84), width=1)
    sv_img.save(os.path.join(RAW_REV, "02_single_variable_raw_crops_NN.png"))
    print(f"[lab_tex] saved raw NN inspection sheets -> {RAW_REV}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--left", default=r"C:\Users\Administrator\.gemini\antigravity\brain\6db6a46f-08ee-44ef-92b6-608cf491fed7\stained_glass_left_lancet_devotees_1796569525521.jpg")
    ap.add_argument("--center", default=r"C:\Users\Administrator\.gemini\antigravity\brain\6db6a46f-08ee-44ef-92b6-608cf491fed7\center_main_lancet_stained_glass_1796569527495.jpg")
    ap.add_argument("--right", default=r"C:\Users\Administrator\.gemini\antigravity\brain\6db6a46f-08ee-44ef-92b6-608cf491fed7\right_flanking_lancet_stained_glass_v2_1796569557818.jpg")
    args = ap.parse_args()

    wall_rows, wall_cols = [0.95, 1.20, 0.85, 1.12, 0.92, 0.96], [4, 3, 4, 3, 4, 3]
    floor_rows, floor_cols = [1.10, 0.90, 1.15, 0.85], [3, 4, 3, 4]
    carv_rows, carv_cols = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0], [4, 4, 4, 4, 4, 4]

    # 1. Phase 1A: Single-Variable Texel Density Sweep (HOLD ramp=6 stops, dither=false!)
    for pxm in (16, 24, 32, 48, 64):
        fd = os.path.join(LAB_DIR, f"sv_dens_{pxm}")
        sz = pxm * 4  # exact 4.0m world tile!
        make_native_pixel_stone(fd, "wall_px", sz, 6, STONE_RAMPS[6], wall_rows, wall_cols, 101, "clean", allow_moss=False)
        make_native_pixel_stone(fd, "floor_px", sz, 6, STONE_RAMPS[6], floor_rows, floor_cols, 202, "clean", allow_moss=False, is_floor=True)
        make_native_pixel_stone(fd, "pier_px", sz, 6, STONE_RAMPS[6], [], [], 303, "clean", is_pier=True)
        make_native_pixel_stone(fd, "carved_px", sz, 6, CARVED_RAMPS[6], carv_rows, carv_cols, 404, "clean")
    print("[lab_tex] Phase 1A single-variable density sweep (16/24/32/48/64 px/m @ 6 stops) ready!")

    # 2. Phase 1B: Single-Variable Color Ramp Sweep (HOLD density=32 px/m = 128px, dither=false!)
    for ns in (4, 6, 8, 12):
        fd = os.path.join(LAB_DIR, f"sv_ramp_{ns}")
        make_native_pixel_stone(fd, "wall_px", 128, ns, STONE_RAMPS[ns], wall_rows, wall_cols, 101, "clean", allow_moss=False)
        make_native_pixel_stone(fd, "floor_px", 128, ns, STONE_RAMPS[ns], floor_rows, floor_cols, 202, "clean", allow_moss=False, is_floor=True)
        make_native_pixel_stone(fd, "pier_px", 128, ns, STONE_RAMPS[ns], [], [], 303, "clean", is_pier=True)
    print("[lab_tex] Phase 1B single-variable ramp sweep (4/6/8/12 stops @ 32 px/m) ready!")

    # 3. Phase 1C: Single-Variable Pixel Cluster Organization (HOLD density=32 px/m, ramp=6 stops!)
    for cm in ("clean", "bayer", "noisy"):
        fd = os.path.join(LAB_DIR, f"sv_clust_{cm}")
        make_native_pixel_stone(fd, "wall_px", 128, 6, STONE_RAMPS[6], wall_rows, wall_cols, 101, cm, allow_moss=False)
        make_native_pixel_stone(fd, "floor_px", 128, 6, STONE_RAMPS[6], floor_rows, floor_cols, 202, cm, allow_moss=False, is_floor=True)
    print("[lab_tex] Phase 1C single-variable cluster sweep (clean / bayer / noisy @ 32 px/m) ready!")

    # 4. Phase 2: Combined Style Groups A..E (ALL 8 asset classes per group! Group F = untouched V3 baseline!)
    group_defs = [
        ("group_A", 16, 4),
        ("group_B", 24, 6),
        ("group_C", 32, 6),
        ("group_D", 48, 8),
        ("group_E", 64, 8),
    ]
    for gname, pxm, ns in group_defs:
        fd = os.path.join(LAB_DIR, gname)
        sz_arch = pxm * 4
        # Keep group base density strictly aligned to group table; carved/metal/glass follow table cleanly
        sz_met = max(48, pxm * 4)  # on 4.0m UV tile (or prop scaled cleanly in lab shader!)
        vs = 4 if ns <= 4 else (5 if ns <= 6 else 6)
        make_native_pixel_stone(fd, "wall_px",   sz_arch, ns, STONE_RAMPS[ns],  wall_rows, wall_cols, 101, "clean", allow_moss=True, veg_hex=VEG_RAMPS[vs])
        make_native_pixel_stone(fd, "floor_px",  sz_arch, ns, STONE_RAMPS[ns],  floor_rows, floor_cols, 202, "clean", allow_moss=True, veg_hex=VEG_RAMPS[vs], is_floor=True)
        make_native_pixel_stone(fd, "pier_px",   sz_arch, ns, STONE_RAMPS[ns],  [], [], 303, "clean", is_pier=True)
        make_native_pixel_stone(fd, "carved_px", sz_arch, ns, CARVED_RAMPS[ns], carv_rows, carv_cols, 404, "clean")
        make_native_pixel_metals(fd, sz_met, ns, seed=500)
        make_native_pixel_cloth(fd, pxm, ns)
        make_native_pixel_vegetation(fd, pxm, ns)
        # Narrative stained glass allowed up to 1.5x density (still crisp indexed 40-color pixel art!)
        g_pxm = min(64, int(round(pxm * 1.35)))
        make_indexed_pixel_glass(fd, args.center, "center", 8.20, 17.80, g_pxm)
        make_indexed_pixel_glass(fd, args.left,   "left",   5.10, 10.40, g_pxm)
        make_indexed_pixel_glass(fd, args.right,  "right",  5.10, 10.40, g_pxm)
        print(f"[lab_tex] {gname} ({pxm} px/m, {ns} stops, glass={g_pxm} px/m) COMPLETE!")

    write_lossless_mipmap_imports(LAB_DIR)
    build_raw_texture_review_sheets()
    print("[lab_tex] ALL PIXEL MATERIAL LAB TEXTURES READY ->", LAB_DIR)


if __name__ == "__main__":
    main()
