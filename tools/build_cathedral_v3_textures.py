"""Cathedral HD-2D v3 Deep Art Polish — High-Craft Handcrafted Pixel-Art Texture Bank.

Addresses EVERY single low-poly 3D / flat vector texture critique directly at the native pixel level
(ZERO full-screen pixelation filters!):
  1. Stone Ashlar / Pier / Flagstones / Carved Stone (384x384 per 4.0m = crisp 96 px/m fine HD-2D grain!):
     - Eliminates giant flat blocky Voronoi polygons & ruler-straight continuous black CAD brick borders!
     - Irregular medieval dressed stone courses w/ BROKEN, fading mortar seams, weathered plaster wear,
       micro-stippled mineral grain (subtle ordered Bayer 4x4 dithering at tonal cluster edges!),
       water-drip patina streaks, rounded worn corners, subtle recessed bevel chips & natural crevices.
     - Quiet refined antique limestone value ramp (lets 3D lighting & stained glass own the mood!).
  2. Restrained Antique Forged Gold-Brass & Wrought Iron (192x192):
     - Eliminates greasy realistic shiny CG chrome highlights!
     - Hand-crafted tarnished medieval bronze-gold ramp (deep plum-umber patina -> olive-bronze ->
       antique brass -> muted champagne gold -> tiny sparse highlight pixels), matte-satin roughness.
  3. Embroidered Medieval Velvet Banners & Altar Runners (128x288 / 96x192):
     - Eliminates flat vector rectangles & chunky yellow stripes!
     - Rich woven damask micro-pattern, subtle Bayer-dithered drape folds, delicate thin antique-gold
       filigree Gothic embroidery & radiant Astral Eye, aged dusty hem fade, natural frayed tassels!
  4. Painterly Delicate Organic Hanging Ivy Curtains & Wildflower Flora (128x288 / 80x64):
     - Eliminates chunky blocky square leaves!
     - Slender curving woody vine stems, layered delicate pointed 3-lobed & heart-shaped ivy leaves
       in 5-stop muted atmospheric olive/sage/slate-shadow + warm pale-gold rim tips.
     - Graceful arched wild cathedral grass blades + tiny luminous lavender irises & pale amber buds.
  5. Hand-Painted HD-2D Twilight-Dawn Exterior Sky & Distant Gothic City Panorama (512x320):
     - Eliminates glaring blank near-white side-aisle windows!
     - Rich dusty dusk-dawn sky (muted steel-indigo zenith -> layered painterly pixel stratus/cumulus
       clouds w/ warm rose-champagne undersides -> soft mauve-slate mist -> delicate distant silhouetted
       cathedral spires, flying buttresses, cloister arches, cypress crowns & faint distant amber lights!).
  6. Authentically Aged 14th-Century Classical Religious Leaded Stained Glass:
     - Lowers harsh modern electric-blue/neon-magenta digital illustration look!
     - Harmonizes into classical antique Chartres indigo-amethyst, smoky royal violet, aged honey-amber,
       parchment-gold & tarnished ruby pot-metal glass!
     - Adds kiln-fired glass streak variation, subtle medieval grisaille dust patina tucked along lead cames,
       deliberate HD-2D painterly color harmony (so glass belongs seamlessly inside the pixel-art world!),
       AND soft optical color-only projector maps (with crisp-to-diffuse multi-scale energy!).

Writes in-place to godot/assets/textures/cathedral_v2/ (plus new exterior_sky_px.png & glass_*_proj_soft.png).
"""
import argparse
import os
import cv2
import numpy as np
from PIL import Image

OUT_DIR = r"d:\GameDev\cathedral-demo\godot\assets\textures\cathedral_v2"
os.makedirs(OUT_DIR, exist_ok=True)

BAYER_4 = (np.array([
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
], dtype=np.float32) / 16.0) - 0.5


def save_rgb(name: str, a01: np.ndarray):
    Image.fromarray(np.clip(a01 * 255.0, 0, 255).astype(np.uint8), mode="RGB").save(os.path.join(OUT_DIR, name))


def save_gray(name: str, a01: np.ndarray):
    Image.fromarray(np.clip(a01 * 255.0, 0, 255).astype(np.uint8), mode="L").save(os.path.join(OUT_DIR, name))


def save_rgba(name: str, rgb01: np.ndarray, a01: np.ndarray):
    arr = np.dstack([np.clip(rgb01 * 255.0, 0, 255).astype(np.uint8), np.clip(a01 * 255.0, 0, 255).astype(np.uint8)])
    Image.fromarray(arr, mode="RGBA").save(os.path.join(OUT_DIR, name))


def tileable_fbm(sz: int, seed: int, octaves=((4, 0.48), (8, 0.27), (16, 0.15), (32, 0.10)), aniso=(1.0, 1.0)) -> np.ndarray:
    """100% seamless periodic multi-octave scalar field on a torus (no OpenCV BORDER_WRAP bugs!)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((sz, sz), dtype=np.float32)
    w_sum = 0.0
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    for freq, w in octaves:
        fx = max(2, int(round(freq * aniso[0])))
        fy = max(2, int(round(freq * aniso[1])))
        grid = rng.uniform(0.0, 1.0, (fy, fx)).astype(np.float32)
        u = (xx / sz) * fx
        v = (yy / sz) * fy
        x0 = np.floor(u).astype(np.int32) % fx
        y0 = np.floor(v).astype(np.int32) % fy
        x1 = (x0 + 1) % fx
        y1 = (y0 + 1) % fy
        sx = u - np.floor(u); sx = sx * sx * (3.0 - 2.0 * sx)
        sy = v - np.floor(v); sy = sy * sy * (3.0 - 2.0 * sy)
        top = grid[y0, x0] * (1.0 - sx) + grid[y0, x1] * sx
        bot = grid[y1, x0] * (1.0 - sx) + grid[y1, x1] * sx
        acc += (top * (1.0 - sy) + bot * sy) * w
        w_sum += w
    acc /= max(w_sum, 1e-6)
    return (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)


def periodic_voronoi_soft(sz: int, seed: int, n_cells: int = 12, warp: float = 4.0) -> tuple:
    """Periodic organic pixel cluster field for fine hand-painted masonry texture."""
    rng = np.random.default_rng(seed)
    gx, gy = np.meshgrid(np.arange(n_cells), np.arange(n_cells))
    sx = (gx.ravel() + rng.uniform(0.15, 0.85, n_cells * n_cells)) * (sz / float(n_cells))
    sy = (gy.ravel() + rng.uniform(0.15, 0.85, n_cells * n_cells)) * (sz / float(n_cells))
    vals = rng.uniform(0.0, 1.0, n_cells * n_cells).astype(np.float32)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    ax, ay = xx / sz * 2.0 * np.pi, yy / sz * 2.0 * np.pi
    wx = (xx + np.sin(ay * 2.0 + seed) * warp + np.cos(ax * 5.0 - seed) * warp * 0.45) % sz
    wy = (yy + np.cos(ax * 2.0 + seed * 1.4) * warp + np.sin(ay * 5.0 + seed) * warp * 0.45) % sz
    best_d = np.full((sz, sz), 1e12, dtype=np.float32)
    best_i = np.zeros((sz, sz), dtype=np.int32)
    for k in range(len(sx)):
        dx = np.abs(wx - sx[k]); dx = np.minimum(dx, sz - dx)
        dy = np.abs(wy - sy[k]); dy = np.minimum(dy, sz - dy)
        d2 = dx * dx + dy * dy
        upd = d2 < best_d
        best_d[upd] = d2[upd]
        best_i[upd] = k
    ip = np.pad(best_i, 1, mode="wrap")
    edge = ((ip[1:-1, 1:-1] != ip[1:-1, 2:]) | (ip[1:-1, 1:-1] != ip[2:, 1:-1])).astype(np.float32)
    return vals[best_i], edge


def clean_orphans(idx: np.ndarray, passes: int = 1) -> np.ndarray:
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


def map_palette_octopath(val01: np.ndarray, palette_hex: list, dither: float = 0.038, clean: int = 1) -> tuple:
    """Octopath Traveler II painterly pixel-art quantization: curated 10-12 stop hue-shifted ramp
    with gentle ordered Bayer 4x4 transition dithering (NOT flat huge posterized camo chunks!)."""
    h, w = val01.shape
    pal = np.array([[int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)] for hx in palette_hex], dtype=np.float32) / 255.0
    n = len(pal)
    by = np.tile(BAYER_4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    v = np.clip(val01 + by * dither, 0.0, 1.0)
    idx = np.clip(np.round(v * (n - 1)), 0, n - 1).astype(np.int32)
    if clean > 0:
        idx = clean_orphans(idx, passes=clean)
    return pal[idx], idx


def height_to_normal_wrap(h01: np.ndarray, strength: float = 1.9, soft_sigma: float = 0.55) -> np.ndarray:
    pad = 3
    hp0 = np.pad(h01.astype(np.float32), pad, mode="wrap")
    hs = cv2.GaussianBlur(hp0, (0, 0), soft_sigma)[pad:-pad, pad:-pad] if soft_sigma > 0.05 else h01.astype(np.float32)
    hp = np.pad(hs, 1, mode="wrap")
    gx = (hp[1:-1, 2:] - hp[1:-1, :-2]) * 0.5 * strength
    gy = (hp[:-2, 1:-1] - hp[2:, 1:-1]) * 0.5 * strength
    nx, ny, nz = -gx, -gy, np.ones_like(gx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.clip(np.dstack([nx / ln, ny / ln, nz / ln]) * 0.5 + 0.5, 0.0, 1.0)


def draw_organic_crack(mask: np.ndarray, x0: int, y0: int, length: int, rng, h_bias: float = 0.45, weight: float = 0.72):
    sz = mask.shape[0]
    x, y = x0, y0
    dx = 1 if rng.random() < 0.5 else -1
    dy = 1 if rng.random() < 0.5 else -1
    for i in range(length):
        taper = 1.0 - 0.55 * (i / float(max(1, length - 1)))
        mask[y % sz, x % sz] = max(mask[y % sz, x % sz], weight * taper)
        if rng.random() < h_bias:
            x += dx
        else:
            y += dy
        if rng.random() < 0.16:
            dx = -dx
        if rng.random() < 0.10 and i > 4 and length > 10:
            draw_organic_crack(mask, x, y, length // 3, rng, h_bias=1.0 - h_bias, weight=weight * 0.6)


def make_organic_ashlar(sz: int, row_weights: list, col_counts: list, seed: int, seam_w: int = 1, mortar_break: float = 0.38):
    """Build irregular, hand-dressed medieval Gothic ashlar/flagstone courses with:
      - Varied course heights & varied stone lengths (NO uniform mechanical CAD grid!)
      - Slightly hand-wobbled mortar edges & weathered mortar fade-outs (so seams feel ancient, NOT cartoon outlines!)
      - Soft beveled per-stone rounding + chipped edge pockets + per-stone subtle tilt/value/temp."""
    rng = np.random.default_rng(seed)
    rw = np.array(row_weights, dtype=np.float32)
    rw = rw / rw.sum()
    ys = [0] + [int(round(v * sz)) for v in np.cumsum(rw)[:-1]] + [sz]

    seam = np.zeros((sz, sz), dtype=np.float32)
    top_hi = np.zeros((sz, sz), dtype=np.float32)
    left_hi = np.zeros((sz, sz), dtype=np.float32)
    bot_sh = np.zeros((sz, sz), dtype=np.float32)
    b_val = np.zeros((sz, sz), dtype=np.float32)
    b_temp = np.zeros((sz, sz), dtype=np.float32)
    b_grad_y = np.zeros((sz, sz), dtype=np.float32)
    b_tilt = np.zeros((sz, sz), dtype=np.float32)

    wob_x = tileable_fbm(sz, seed + 50, octaves=((6, 0.5), (18, 0.5))) - 0.5
    wob_y = tileable_fbm(sz, seed + 51, octaves=((6, 0.5), (18, 0.5))) - 0.5
    wear_m = tileable_fbm(sz, seed + 52, octaves=((5, 0.45), (12, 0.35), (28, 0.20)))

    for r in range(len(row_weights)):
        y0, y1 = ys[r], ys[r + 1]
        bh = max(4, y1 - y0)
        nc = col_counts[r % len(col_counts)]
        cw_r = rng.uniform(0.68, 1.38, nc)
        cw_r = cw_r / cw_r.sum()
        off = rng.uniform(0.0, 1.0) * sz
        xs = sorted([int(round((off + v * sz))) % sz for v in np.cumsum(cw_r)])
        for c in range(nc):
            x0, x1 = xs[c], xs[(c + 1) % nc]
            cols = list(range(x0, x1)) if x1 > x0 else (list(range(x0, sz)) + list(range(0, x1)))
            bw = len(cols)
            if bw < 6:
                continue
            bv = float(rng.uniform(-0.11, 0.11))
            bt = float(rng.uniform(-1.0, 1.0))
            tlx = float(rng.uniform(-0.07, 0.07))
            tly = float(rng.uniform(-0.05, 0.09))
            for yi in range(y0, y1):
                dy_t = yi - y0
                dy_b = (y1 - 1) - yi
                fy = dy_t / float(max(1, bh - 1))
                for sx_i, xi in enumerate(cols):
                    dx_l = sx_i
                    dx_r = (bw - 1) - sx_i
                    fx = sx_i / float(max(1, bw - 1))
                    # Organic edge wobble (+/- 1px hand-hewn chisel waviness!)
                    wy = int(round(wob_y[yi, xi] * 1.4))
                    wx = int(round(wob_x[yi, xi] * 1.4))
                    et = dy_t + wy
                    el = dx_l + wx
                    eb = dy_b - wy
                    b_val[yi, xi] = bv
                    b_temp[yi, xi] = bt
                    b_grad_y[yi, xi] = (0.5 - fy) * (1.0 + tly * 4.0)
                    b_tilt[yi, xi] = (fx - 0.5) * tlx + (fy - 0.5) * tly

                    # Soft corner rounding (breaks sharp 90-degree synthetic CG squares!)
                    corner_d = min(dx_l, dx_r) + min(dy_t, dy_b)
                    if et <= seam_w - 1 or el <= seam_w - 1:
                        seam[yi, xi] = max(seam[yi, xi], 1.0)
                    elif corner_d <= seam_w + 1:
                        seam[yi, xi] = max(seam[yi, xi], 0.65)
                    elif et == seam_w and dx_l >= seam_w and dx_r >= 1:
                        top_hi[yi, xi] = 1.0
                    elif et == seam_w + 1 and dx_l >= seam_w + 1 and dx_r >= 2:
                        top_hi[yi, xi] = 0.45
                    elif el == seam_w and dy_t >= seam_w + 1 and dy_b >= 1:
                        left_hi[yi, xi] = 0.72
                    if eb == 0 and dx_l >= seam_w:
                        bot_sh[yi, xi] = 0.85
                    elif eb == 1 and dx_l >= seam_w + 1:
                        bot_sh[yi, xi] = 0.38

            # Hand-chipped weathered edge pockets on ~50% of stones
            if rng.random() < 0.52:
                cy_c = y0 + rng.integers(0, 2) if rng.random() < 0.5 else y1 - 1
                cx_c = cols[int(rng.integers(2, max(3, bw - 2)))]
                cr = int(rng.integers(2, 4))
                for oy in range(-cr, cr + 1):
                    for ox in range(-cr, cr + 1):
                        if ox * ox + oy * oy <= cr * cr - 1 and rng.random() < 0.58:
                            seam[(cy_c + oy) % sz, (cx_c + ox) % sz] = max(seam[(cy_c + oy) % sz, (cx_c + ox) % sz], 0.72)

    # Organic mortar fade-out (ancient lime mortar partly flushed with plaster/dust — breaks harsh black CAD grid!)
    m_mod = np.clip(0.32 + 0.88 * np.power(wear_m, 0.85) - mortar_break * np.maximum(0.0, 0.48 - wear_m) * 1.4, 0.16, 1.0)
    seam_soft = seam * m_mod
    return seam_soft, seam, top_hi, left_hi, bot_sh, b_val, b_temp, b_grad_y, b_tilt


def build_all_stone_textures(sz: int = 384):
    """Build 384x384 (= 96 px/m per 4.0m world tile) ultra-refined Octopath II painterly pixel-art stone!"""
    # 12-stop refined antique cathedral limestone ramp (cool smoky indigo-slate shadows -> muted limestone -> warm parchment highlight)
    pal_wall = [
        "#1f202a", "#272834", "#30313e", "#393a48", "#434452", "#4d4e5c",
        "#585866", "#646370", "#716f7b", "#7f7c86", "#8e8a92", "#9f999f",
    ]
    pal_floor = [
        "#1c1d27", "#242531", "#2d2e3b", "#373846", "#424251", "#4d4d5c",
        "#595866", "#666471", "#74717d", "#837f89", "#938e96", "#a59fa4",
    ]
    pal_pier = [
        "#242530", "#2d2e3a", "#373846", "#424351", "#4e4e5c", "#5a5967",
        "#676673", "#75737f", "#84808b", "#948f98", "#a59fa5", "#b7b0b4",
    ]
    pal_carved = [
        "#292a35", "#333440", "#3e3f4c", "#4a4a57", "#565663", "#63626e",
        "#716f7a", "#807d86", "#908c93", "#a19ca1", "#b3adb0", "#c6bfbe",
    ]

    # --- 1. WALL ASHLAR (irregular stately courses, worn plaster patches, vertical rain patina, QUIET fading seams!) ---
    rng = np.random.default_rng(1001)
    seam, seam_raw, top_hi, left_hi, bot_sh, b_val, b_temp, b_grad, b_tilt = make_organic_ashlar(
        sz,
        row_weights=[0.92, 1.24, 0.78, 1.15, 0.96, 1.05],
        col_counts=[4, 3, 5, 4, 3, 4],
        seed=1001, seam_w=1, mortar_break=0.48,
    )
    f_macro = tileable_fbm(sz, 1101, octaves=((3, 0.55), (6, 0.30), (14, 0.15)))
    f_drip = tileable_fbm(sz, 1102, octaves=((6, 0.45), (14, 0.35), (28, 0.20)), aniso=(2.4, 0.45))  # vertical rain/soot patina!
    f_grain = tileable_fbm(sz, 1103, octaves=((18, 0.45), (42, 0.35), (84, 0.20)))  # fine mineral limestone pitting!
    f_plaster = np.clip((tileable_fbm(sz, 1104, octaves=((4, 0.6), (10, 0.4))) - 0.58) * 3.0, 0.0, 1.0)
    v_fine, _ = periodic_voronoi_soft(sz, 1105, n_cells=28, warp=3.2)

    eb = (f_grain > 0.34).astype(np.float32)
    rim = (top_hi * 0.14 + left_hi * 0.06) * eb - bot_sh * 0.09 * (f_grain > 0.24).astype(np.float32)
    # Soft ancient lime plaster partially smooths over selected wall mortar seams!
    seam_eff = seam * (1.0 - f_plaster * 0.52)

    cracks = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(14):
        draw_organic_crack(cracks, int(rng.integers(0, sz)), int(rng.integers(0, sz)), int(rng.integers(12, 34)), rng, h_bias=0.42, weight=0.62)

    # Fine hand-dressed horizontal stone chisel ticks
    chisel = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(95):
        tx, ty = int(rng.integers(0, sz)), int(rng.integers(0, sz))
        tl = int(rng.integers(3, 11))
        tv = float(rng.choice([-0.055, 0.055]))
        for ox in range(tl):
            chisel[ty, (tx + ox) % sz] += tv

    sig = np.clip(
        0.51 + b_val * 0.56 + b_grad * 0.09 + b_tilt * 0.35
        + (f_macro - 0.5) * 0.18 + (f_drip - 0.5) * 0.14
        + (f_grain - 0.5) * 0.13 + (v_fine - 0.5) * 0.06
        + f_plaster * 0.055 + chisel + rim
        - seam_eff * 0.21 - cracks * 0.15,
        0.0, 1.0,
    )
    alb, idx = map_palette_octopath(sig, pal_wall, dither=0.042, clean=1)
    # Subtle warm-limestone vs cool-slate mineral drift + dusty ochre plaster traces
    t_shift = 1.0 + b_temp[:, :, None] * np.array([0.028, 0.006, -0.028], dtype=np.float32)
    d_shift = 1.0 + (f_macro[:, :, None] - 0.5) * np.array([0.045, 0.015, -0.045], dtype=np.float32)
    alb = np.clip(alb * t_shift * d_shift, 0.0, 1.0)
    # Soft dark-slate-plum lime mortar (NEVER harsh dead black CAD border!)
    m_col = np.array([0.135, 0.135, 0.175], dtype=np.float32)
    alb = alb * (1.0 - seam_eff[:, :, None] * 0.42) + m_col * (seam_eff[:, :, None] * 0.42)
    alb = alb * (1.0 - cracks[:, :, None] * 0.36) + m_col * (cracks[:, :, None] * 0.36)
    # Delicate desaturated lichen/moss specks nestled strictly in damp joints
    moss = (seam_raw > 0.6) & (f_macro > 0.68) & (f_grain > 0.56)
    moss_d = cv2.dilate(moss.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0
    alb[moss_d] = alb[moss_d] * 0.38 + np.array([0.21, 0.25, 0.18], dtype=np.float32) * 0.62

    h_map = np.clip(0.66 + (idx / 11.0 - 0.5) * 0.22 + (f_grain - 0.5) * 0.14 + rim * 0.55 - seam_eff * 0.40 - cracks * 0.28, 0.0, 1.0)
    save_rgb("wall_px_albedo.png", alb)
    save_rgb("wall_px_normal.png", height_to_normal_wrap(h_map, strength=2.1, soft_sigma=0.55))
    save_gray("wall_px_roughness.png", np.clip(0.80 + (1.0 - f_grain) * 0.10 + seam_eff * 0.11, 0.72, 0.97))
    save_gray("wall_px_ao.png", np.clip(1.0 - seam_eff * 0.36 - bot_sh * 0.12 - cracks * 0.24 - f_plaster * 0.04, 0.46, 1.0))

    # --- 2. PIER MONOLITHIC LIMESTONE (sleek fine-grained cut column drums, vertical weather streaks, delicate drum seams!) ---
    rng = np.random.default_rng(2002)
    p_macro = tileable_fbm(sz, 2101, octaves=((3, 0.5), (7, 0.3), (16, 0.2)), aniso=(1.8, 0.55))
    p_vert = tileable_fbm(sz, 2102, octaves=((10, 0.45), (24, 0.35), (48, 0.20)), aniso=(3.2, 0.35))
    p_grain = tileable_fbm(sz, 2103, octaves=((22, 0.45), (54, 0.35), (96, 0.20)))
    yy = np.arange(sz, dtype=np.float32)[:, None]
    drum_f = (yy % (sz // 2)) / float(sz // 2)
    drum_g = (0.5 - drum_f) * 0.08

    pseam = np.zeros((sz, sz), dtype=np.float32)
    plip = np.zeros((sz, sz), dtype=np.float32)
    for jy in (0, sz // 2):
        fade_j = np.clip(0.35 + 0.65 * p_grain[jy, :], 0.25, 1.0)
        pseam[jy, :] = fade_j
        plip[(jy + 1) % sz, :] = (p_grain[(jy + 1) % sz, :] > 0.28).astype(np.float32) * 0.9
        plip[(jy + 2) % sz, :] = (p_grain[(jy + 2) % sz, :] > 0.56).astype(np.float32) * 0.45
    pcracks = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(8):
        draw_organic_crack(pcracks, int(rng.integers(0, sz)), int(rng.integers(0, sz)), int(rng.integers(14, 34)), rng, h_bias=0.18, weight=0.55)

    psig = np.clip(
        0.54 + drum_g + (p_macro - 0.5) * 0.16 + (p_vert - 0.5) * 0.14 + (p_grain - 0.5) * 0.11
        + plip * 0.16 - pseam * 0.22 - pcracks * 0.14,
        0.0, 1.0,
    )
    palb, pidx = map_palette_octopath(psig, pal_pier, dither=0.040, clean=1)
    palb = np.clip(palb * (1.0 + (p_macro[:, :, None] - 0.5) * np.array([0.04, 0.015, -0.04], dtype=np.float32)), 0.0, 1.0)
    palb = palb * (1.0 - pseam[:, :, None] * 0.42) + m_col * (pseam[:, :, None] * 0.42)
    palb = palb * (1.0 - pcracks[:, :, None] * 0.34) + m_col * (pcracks[:, :, None] * 0.34)
    ph = np.clip(0.68 + (pidx / 11.0 - 0.5) * 0.16 + (p_grain - 0.5) * 0.10 + plip * 0.20 - pseam * 0.38 - pcracks * 0.24, 0.0, 1.0)
    save_rgb("pier_px_albedo.png", palb)
    save_rgb("pier_px_normal.png", height_to_normal_wrap(ph, strength=1.65, soft_sigma=0.55))
    save_gray("pier_px_roughness.png", np.clip(0.68 + (1.0 - p_grain) * 0.14 + pseam * 0.16, 0.58, 0.94))
    save_gray("pier_px_ao.png", np.clip(1.0 - pseam * 0.40 - pcracks * 0.22, 0.50, 1.0))

    # --- 3. FLOOR ANCIENT FLAGSTONES (irregular worn gothic slabs w/ micro-tilt normals & dusty matte-satin roughness!) ---
    rng = np.random.default_rng(3003)
    fseam, fseam_raw, ftop, fleft, fbot, fbv, fbt, fbg, fbtilt = make_organic_ashlar(
        sz,
        row_weights=[1.12, 0.86, 1.22, 0.92],
        col_counts=[3, 4, 3, 4],
        seed=3003, seam_w=2, mortar_break=0.30,
    )
    fl_m = tileable_fbm(sz, 3101, octaves=((3, 0.5), (8, 0.3), (18, 0.2)))
    fl_g = tileable_fbm(sz, 3102, octaves=((16, 0.45), (38, 0.35), (76, 0.20)))
    fl_dust = np.clip((tileable_fbm(sz, 3103, octaves=((4, 0.55), (12, 0.45))) - 0.54) * 2.4, 0.0, 1.0)
    fcracks = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(18):
        draw_organic_crack(fcracks, int(rng.integers(0, sz)), int(rng.integers(0, sz)), int(rng.integers(14, 42)), rng, h_bias=0.50, weight=0.68)
    fcracks *= (1.0 - np.clip(fseam_raw, 0, 1))

    feb = (fl_g > 0.30).astype(np.float32)
    frim = (ftop * 0.17 + fleft * 0.08) * feb - fbot * 0.11 * (fl_g > 0.22).astype(np.float32)
    worn = np.clip((fl_m - 0.38) * 1.45, 0.0, 1.0) * (1.0 - fseam) * (1.0 - fl_dust * 0.55)

    fsig = np.clip(
        0.50 + fbv * 0.72 + fbg * 0.08 + fbtilt * 0.55
        + (fl_m - 0.5) * 0.17 + (fl_g - 0.5) * 0.14
        + worn * 0.055 + frim - fseam * 0.30 - fcracks * 0.19,
        0.0, 1.0,
    )
    falb, fidx = map_palette_octopath(fsig, pal_floor, dither=0.044, clean=1)
    falb = np.clip(falb * (1.0 + fbt[:, :, None] * np.array([0.036, 0.010, -0.034], dtype=np.float32)), 0.0, 1.0)
    fm_col = np.array([0.105, 0.105, 0.145], dtype=np.float32)
    falb = falb * (1.0 - fseam[:, :, None] * 0.58) + fm_col * (fseam[:, :, None] * 0.58)
    falb = falb * (1.0 - fcracks[:, :, None] * 0.44) + fm_col * (fcracks[:, :, None] * 0.44)
    # Subtle dusty sage-moss creeping inside worn flagstone intersections
    fmoss = (fseam_raw > 0.55) & (fl_m > 0.64) & (fl_g > 0.50)
    fmoss_d = cv2.dilate(fmoss.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    falb[fmoss_d] = falb[fmoss_d] * 0.32 + np.array([0.22, 0.27, 0.18], dtype=np.float32) * 0.68

    # Height map includes subtle per-slab settled tilt -> real micro-refraction break on projected stained glass!
    fh = np.clip(0.68 + fbtilt * 1.15 + (fidx / 11.0 - 0.5) * 0.18 + (fl_g - 0.5) * 0.14 + frim * 0.52 - fseam * 0.54 - fcracks * 0.34, 0.0, 1.0)
    save_rgb("floor_px_albedo.png", falb)
    save_rgb("floor_px_normal.png", height_to_normal_wrap(fh, strength=2.45, soft_sigma=0.58))
    # Authentic matte-to-satin weathered ancient limestone (0.56 foot-worn centers .. 0.96 dusty mortar joints!)
    frgh = np.clip(0.76 + (1.0 - fl_g) * 0.12 + fl_dust * 0.10 - worn * 0.18, 0.56, 0.92)
    frgh = np.clip(frgh * (1.0 - fseam) + 0.96 * fseam + fcracks * 0.10, 0.56, 0.98)
    save_gray("floor_px_roughness.png", frgh)
    save_gray("floor_px_ao.png", np.clip(1.0 - fseam * 0.56 - fcracks * 0.30 - fbot * 0.14, 0.30, 1.0))

    # --- 4. CARVED DRESSING STONE (ribs, archivolts, tracery, stairs & altar — subtle quiet seams!) ---
    cseam, _, ctop, cleft, cbot, cbv, cbt, cbg, _ = make_organic_ashlar(
        sz,
        row_weights=[0.95, 1.08, 0.92, 1.10, 0.95, 1.02, 0.98],
        col_counts=[5, 4, 5, 4, 5, 4, 5],
        seed=4004, seam_w=1, mortar_break=0.56,
    )
    cm = tileable_fbm(sz, 4101, octaves=((4, 0.5), (12, 0.3), (28, 0.2)))
    cg = tileable_fbm(sz, 4102, octaves=((20, 0.5), (50, 0.3), (90, 0.2)))
    crim = (ctop * 0.15 + cleft * 0.06) * (cg > 0.30) - cbot * 0.09 * (cg > 0.24)
    csig = np.clip(0.54 + cbv * 0.45 + cbg * 0.08 + (cm - 0.5) * 0.14 + (cg - 0.5) * 0.11 + crim - cseam * 0.17, 0.0, 1.0)
    calb, cidx = map_palette_octopath(csig, pal_carved, dither=0.038, clean=1)
    calb = np.clip(calb * (1.0 + cbt[:, :, None] * np.array([0.025, 0.008, -0.022], dtype=np.float32)), 0.0, 1.0)
    calb = calb * (1.0 - cseam[:, :, None] * 0.32) + np.array([0.16, 0.16, 0.20], dtype=np.float32) * (cseam[:, :, None] * 0.32)
    ch = np.clip(0.68 + (cidx / 11.0 - 0.5) * 0.18 + (cg - 0.5) * 0.11 + crim * 0.45 - cseam * 0.34, 0.0, 1.0)
    save_rgb("carved_px_albedo.png", calb)
    save_rgb("carved_px_normal.png", height_to_normal_wrap(ch, strength=1.85, soft_sigma=0.55))
    save_gray("carved_px_roughness.png", np.clip(0.72 + (1.0 - cg) * 0.14 + cseam * 0.14, 0.62, 0.95))
    save_gray("carved_px_ao.png", np.clip(1.0 - cseam * 0.32 - cbot * 0.10, 0.54, 1.0))
    print(f"[v3_tex] refined {sz}x{sz} (96 px/m) painterly pixel-art stone PBR saved!")


def build_antique_pixel_metals(sz: int = 192):
    """Restrained, tarnished medieval pixel-art bronze-gold & hammered iron (NO greasy shiny CG chrome!)."""
    f_pat = tileable_fbm(sz, 5101, octaves=((4, 0.45), (10, 0.35), (24, 0.20)))
    f_ham = tileable_fbm(sz, 5102, octaves=((18, 0.5), (42, 0.5)))
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    # Calm hammered antique bronze-gold patina w/ whisper-soft engraving (NO tiger stripes on curved torus rings!)
    veins = 0.5 + 0.5 * np.cos(xx / sz * 2.0 * np.pi * 6.0 + np.sin(yy / sz * 2.0 * np.pi * 2.0) * 0.5)
    sig_g = np.clip(0.14 * veins + 0.52 * f_pat + 0.34 * f_ham, 0.0, 1.0)
    # Remap gently to rich cohesive mid-to-warm antique church brass range (avoid harsh dark stripes)
    sig_g = np.clip(0.28 + sig_g * 0.64, 0.0, 1.0)
    # Curated 8-stop muted antique tarnished church bronze-gold (ref: 03/02_detail & 04/02_detail!)
    pal_gold = ["#2f2321", "#443326", "#5c452e", "#765a38", "#927245", "#af8d57", "#cba970", "#e3ca94"]
    alb_g, idx_g = map_palette_octopath(sig_g, pal_gold, dither=0.048, clean=1)
    pat_m = (idx_g <= 1) & (f_pat < 0.32)
    alb_g[pat_m] = alb_g[pat_m] * 0.72 + np.array([0.19, 0.22, 0.19], dtype=np.float32) * 0.28
    save_rgb("gold_px_albedo.png", alb_g)
    save_rgb("gold_px_normal.png", height_to_normal_wrap(sig_g, strength=1.25, soft_sigma=0.65))
    # Restrained matte-satin antique brass roughness (0.50..0.82 -> crisp painterly glow, NO shiny plastic blobs!)
    save_gray("gold_px_roughness.png", np.clip(0.78 - (idx_g / 7.0) * 0.28, 0.48, 0.82))
    save_gray("gold_px_metallic.png", np.clip(0.30 + (idx_g / 7.0) * 0.26, 0.28, 0.56))

    sig_i = np.clip(0.48 * f_pat + 0.38 * f_ham + 0.14 * veins, 0.0, 1.0)
    pal_iron = ["#12131c", "#1b1c27", "#262835", "#343646", "#454759", "#5a5c70"]
    alb_i, idx_i = map_palette_octopath(sig_i, pal_iron, dither=0.04, clean=1)
    save_rgb("iron_px_albedo.png", alb_i)
    save_rgb("iron_px_normal.png", height_to_normal_wrap(sig_i, strength=1.45, soft_sigma=0.55))
    save_gray("iron_px_roughness.png", np.clip(0.82 - (idx_i / 5.0) * 0.26, 0.54, 0.86))
    save_gray("iron_px_metallic.png", np.clip(0.42 + (idx_i / 5.0) * 0.26, 0.40, 0.68))
    print("[v3_tex] restrained tarnished antique pixel-art gold & iron saved!")


def build_embroidered_cloth_and_delicate_flora():
    """1. Woven damask royal-plum banners (128x288) & embroidered altar runners (96x192)
       2. Delicate painterly hanging ivy vines (128x288) — ZERO chunky square leaves!
       3. Graceful sunlit cathedral grass & lavender iris tufts (80x64)."""
    # --- 1. Tattered Royal-Plum Damask Sanctuary Banner (128 x 288) ---
    bw, bh = 128, 288
    f_w = tileable_fbm(288, 6101, octaves=((5, 0.5), (14, 0.3), (36, 0.2)))[:bh, :bw]
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    u, v = xx / (bw - 1.0), yy / (bh - 1.0)
    # Soft vertical gravity fold pleats + subtle medieval diamond damask weave
    drape = 0.5 + 0.5 * np.sin(u * np.pi * 5.0 + np.sin(v * np.pi * 2.2) * 0.45)
    damask = ((np.abs(((xx + yy) % 12) - 6) + np.abs(((xx - yy) % 12) - 6)) < 3).astype(np.float32) * 0.055
    dust_hem = np.clip((v - 0.52) * 1.4, 0.0, 1.0)
    sig = np.clip(0.30 + 0.38 * drape + 0.22 * f_w + damask - v * 0.22, 0.0, 1.0)
    pal_velvet = ["#181022", "#231730", "#2f1f40", "#3d2951", "#4c3562", "#5d4473", "#705684"]
    rgb, _ = map_palette_octopath(sig, pal_velvet, dither=0.052, clean=0)
    # Aged dusty edge fade near frayed bottom hem
    rgb = rgb * (1.0 - dust_hem[:, :, None] * 0.18) + np.array([0.22, 0.19, 0.25]) * (dust_hem[:, :, None] * 0.18)

    # Organic swallowtail + jagged ancient frayed strands
    hem = 0.67 + 0.27 * np.exp(-((u - 0.5) / 0.25) ** 2)
    hem += 0.048 * np.sin(u * np.pi * 15.0) + 0.032 * np.cos(u * np.pi * 27.0) + 0.018 * np.sin(u * np.pi * 49.0)
    alpha = (v < hem) & (u > 0.06) & (u < 0.94)
    # Subtle small moth wear tears
    for hx, hy, hr in [(0.23, 0.65, 0.022), (0.77, 0.61, 0.019), (0.61, 0.78, 0.017), (0.36, 0.72, 0.014)]:
        alpha &= (((u - hx) ** 2 + ((v - hy) * 2.2) ** 2) > hr ** 2)
    # Delicate thin antique-gold double-line Gothic embroidery border (NOT clunky thick yellow bars!)
    b_outer = ((np.abs(u - 0.095) < 0.016) | (np.abs(u - 0.905) < 0.016) | (v < 0.026)) & alpha
    b_inner = ((np.abs(u - 0.145) < 0.009) | (np.abs(u - 0.855) < 0.009)) & (v > 0.045) & (v < hem - 0.055) & alpha
    b_dots = ((np.abs(u - 0.120) < 0.008) | (np.abs(u - 0.880) < 0.008)) & (((yy % 10) < 2)) & (v > 0.05) & (v < hem - 0.06) & alpha
    b_fringe = ((hem - v) < 0.028) & ((xx % 3) != 0) & alpha

    # Delicate Gothic radiant Astral Eye & elongated liturgical needle-cross (ref: 03/02_detail & 04/02_detail!)
    dx, dy = (u - 0.5), (v - 0.36) * 2.25
    rr = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    ring1 = np.abs(rr - 0.18) < 0.016
    ring2 = np.abs(rr - 0.225) < 0.007
    rays_maj = (rr > 0.18) & (rr < 0.35) & (np.abs(np.sin(ang * 4.0)) < 0.055)
    rays_min = (rr > 0.18) & (rr < 0.27) & (np.abs(np.sin(ang * 4.0 + np.pi * 0.5)) < 0.042)
    cross_v = (np.abs(dx) < 0.013) & (dy > -0.36) & (dy < 0.78)
    cross_h = (np.abs(dy) < 0.013) & (np.abs(dx) < 0.31)
    # Tiny diamond fleur finial at cross ends
    fin_b = (np.abs(dx) + np.abs(dy - 0.78) < 0.036)
    fin_t = (np.abs(dx) + np.abs(dy + 0.36) < 0.030)
    eye_almond = (np.abs(dy) < 0.072 * np.maximum(0.0, 1.0 - (dx / 0.145) ** 2))
    eye_rim = (np.abs(np.abs(dy) - 0.072 * np.maximum(0.0, 1.0 - (dx / 0.145) ** 2)) < 0.012) & (np.abs(dx) < 0.15)
    pupil = (dx * dx + dy * dy) < (0.044 ** 2)

    g_sh = np.array([0.44, 0.34, 0.20], dtype=np.float32)
    g_md = np.array([0.66, 0.53, 0.32], dtype=np.float32)
    g_hi = np.array([0.84, 0.71, 0.45], dtype=np.float32)
    g_col = np.where(drape[:, :, None] > 0.68, g_hi, np.where(drape[:, :, None] > 0.32, g_md, g_sh))
    # Subtle worn thread break
    thread_ok = (f_w > 0.20)
    gm = (b_outer | b_inner | b_dots | b_fringe | ring1 | ring2 | rays_maj | rays_min | cross_v | cross_h | fin_b | fin_t | eye_rim) & alpha & thread_ok
    rgb[eye_almond & alpha] = np.array([0.12, 0.08, 0.18], dtype=np.float32)
    rgb[gm] = g_col[gm]
    rgb[pupil & alpha] = np.array([0.05, 0.03, 0.09], dtype=np.float32)

    a_u8 = alpha.astype(np.uint8)
    edge = (cv2.dilate(a_u8, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) > 0) & (~alpha)
    rgb[edge] = np.array([0.08, 0.06, 0.12], dtype=np.float32)
    save_rgba("banner_px_albedo.png", rgb, (alpha | edge).astype(np.float32))

    # --- 2. Embroidered Altar Liturgical Cloth Runner (96 x 192) ---
    aw, ah = 96, 192
    fw_a = tileable_fbm(192, 6102, octaves=((6, 0.5), (16, 0.5)))[:ah, :aw]
    yy, xx = np.mgrid[0:ah, 0:aw].astype(np.float32)
    u, v = xx / (aw - 1.0), yy / (ah - 1.0)
    fl = 0.5 + 0.5 * np.sin(u * np.pi * 4.5 + np.sin(v * np.pi * 2.0) * 0.25)
    ac_rgb, _ = map_palette_octopath(np.clip(0.32 + 0.40 * fl + 0.18 * fw_a - v * 0.20, 0, 1), pal_velvet, dither=0.05, clean=0)
    hem_a = 0.85 + 0.09 * np.exp(-((u - 0.5) / 0.28) ** 2) + 0.035 * np.sin(u * np.pi * 13.0)
    ac_a = v < hem_a
    # Fine antique gold double border + delicate Gothic fleur cross + hem lace!
    ab = ((np.abs(u - 0.08) < 0.025) | (np.abs(u - 0.92) < 0.025) | (np.abs(u - 0.15) < 0.012) | (np.abs(u - 0.85) < 0.012) | (np.abs(v - 0.78) < 0.014) | ((hem_a - v) < 0.024)) & ac_a
    dx, dy = u - 0.5, (v - 0.44) * 2.0
    rr = np.sqrt(dx * dx + dy * dy)
    ac_cross = ((np.abs(dx) < 0.024) & (np.abs(dy) < 0.34)) | ((np.abs(dy) < 0.024) & (np.abs(dx) < 0.22)) | (np.abs(rr - 0.10) < 0.015)
    ac_fin = (np.abs(dx) + np.abs(dy + 0.34) < 0.048) | (np.abs(dx) + np.abs(dy - 0.34) < 0.048) | (np.abs(dx - 0.22) + np.abs(dy) < 0.042) | (np.abs(dx + 0.22) + np.abs(dy) < 0.042)
    ag_c = np.where(fl[:, :, None] > 0.52, np.array([0.78, 0.64, 0.38]), np.array([0.52, 0.40, 0.23]))
    ac_rgb[(ab | ac_cross | ac_fin) & ac_a] = ag_c[(ab | ac_cross | ac_fin) & ac_a]
    save_rgba("altar_cloth_px_albedo.png", ac_rgb, ac_a.astype(np.float32))

    # --- 3. Delicate Painterly Pixel-Art Hanging Ivy Curtains (128 x 288 — ZERO chunky square leaves!) ---
    def draw_pointed_ivy_leaf(rgb_arr, a_arr, cx, cy, size, angle_deg, c_dark, c_mid, c_hi):
        h, w = a_arr.shape
        rad = np.deg2rad(angle_deg)
        ca, sa = np.cos(rad), np.sin(rad)
        r_i = int(np.ceil(size * 1.45)) + 1
        for oy in range(-r_i, r_i + 1):
            py = cy + oy
            if py < 0 or py >= h:
                continue
            for ox in range(-r_i, r_i + 1):
                px = cx + ox
                if px < 0 or px >= w:
                    continue
                # Rotate into leaf-local frame (+ly = pointed tip downward)
                lx = (ox * ca - oy * sa) / float(size)
                ly = (ox * sa + oy * ca) / float(size)
                # Elegant 3-lobed medieval Hedera helix pointed ivy silhouette!
                if -0.58 <= ly <= 1.25:
                    # Main pointed central lobe + two delicate side shoulder lobes
                    w_main = max(0.0, 0.68 * (1.0 - max(0.0, ly) / 1.22) * (1.0 + 0.45 * np.exp(-((ly + 0.05) / 0.35) ** 2)))
                    if ly < -0.18:
                        w_main *= max(0.0, 1.0 - ((-0.18 - ly) / 0.42) ** 1.6)
                    if abs(lx) <= w_main:
                        if abs(lx) > w_main - 0.18 or ly > 1.02:
                            col = c_dark
                        elif ly < 0.22 and lx < 0.15:
                            col = c_hi
                        else:
                            col = c_mid
                        # Crisp tiny pale central vein pixel
                        if abs(lx) < 0.11 and -0.1 < ly < 0.65:
                            col = c_hi
                        rgb_arr[py, px] = col
                        a_arr[py, px] = 255

    pal_ivy = [
        np.array([0.085, 0.115, 0.095], dtype=np.float32),  # deep cool shadow moss
        np.array([0.135, 0.175, 0.125], dtype=np.float32),  # dark slate-olive
        np.array([0.195, 0.245, 0.150], dtype=np.float32),  # muted cathedral olive
        np.array([0.285, 0.335, 0.185], dtype=np.float32),  # dusty sage leaf
        np.array([0.460, 0.455, 0.245], dtype=np.float32),  # sparse warm sunlit golden-olive tip
    ]
    for variant, seed in [("a", 7101), ("b", 7102)]:
        iw, ih = 128, 288
        irgb = np.zeros((ih, iw, 3), dtype=np.float32)
        ia = np.zeros((ih, iw), dtype=np.uint8)
        rng = np.random.default_rng(seed)
        if variant == "a":
            stems = [(18, 250, 7.5, 0.042), (38, 212, 9.0, 0.036), (56, 276, 8.2, 0.045),
                     (74, 185, 7.0, 0.050), (92, 240, 8.5, 0.038), (110, 155, 6.2, 0.048)]
        else:
            stems = [(16, 178, 7.2, 0.044), (35, 268, 8.4, 0.040), (54, 224, 9.2, 0.035),
                     (76, 274, 7.8, 0.043), (96, 206, 8.0, 0.047), (112, 140, 6.0, 0.052)]
        for sx, slen, amp, freq in stems:
            ph = float(rng.uniform(0, 6.28))
            for y in range(0, slen):
                x = int(round(sx + np.sin(y * freq + ph) * amp + np.cos(y * freq * 0.45) * (amp * 0.35)))
                if 1 <= x < iw - 1:
                    irgb[y, x] = [0.11, 0.13, 0.095]; ia[y, x] = 255
                    if y < slen * 0.45:
                        irgb[y, x + 1] = [0.15, 0.17, 0.115]; ia[y, x + 1] = 255
                # Short delicate branching tendrils
                if y > 18 and y % 44 == 0 and y < slen - 34:
                    bs = -1 if rng.random() < 0.5 else 1
                    bl = int(rng.integers(22, 42))
                    for by_i in range(bl):
                        bx = int(round(x + bs * (by_i * 0.36 + np.sin(by_i * 0.14) * 2.5)))
                        byy = y + by_i
                        if 2 <= bx < iw - 2 and byy < ih - 2:
                            irgb[byy, bx] = [0.12, 0.14, 0.10]; ia[byy, bx] = 255
                            if by_i % 9 == 4:
                                draw_pointed_ivy_leaf(irgb, ia, bx + bs * 2, byy, float(rng.uniform(2.6, 3.8)), bs * float(rng.uniform(18, 55)), pal_ivy[0], pal_ivy[2], pal_ivy[3])
                # Lush varied-scale pointed leaves clustered organically along vine (denser near upper stone arch!)
                step_y = 6 if y < slen * 0.42 else (8 if y < slen * 0.78 else 11)
                if y > 4 and y % step_y == 0:
                    side = -1 if ((y // step_y) % 2 == 0) else 1
                    lx = x + side * int(rng.integers(2, 7))
                    ly = y + int(rng.integers(-2, 3))
                    l_sz = float(rng.uniform(3.2, 5.4)) * (1.0 - 0.30 * (y / float(slen)))
                    ang = side * float(rng.uniform(14, 62))
                    sw = float(rng.random()) + (0.20 if y > slen * 0.55 else 0.0)
                    if sw > 0.90:
                        cd, cm, ch = pal_ivy[1], pal_ivy[3], pal_ivy[4]
                    elif sw > 0.45:
                        cd, cm, ch = pal_ivy[0], pal_ivy[2], pal_ivy[3]
                    else:
                        cd, cm, ch = pal_ivy[0], pal_ivy[1], pal_ivy[2]
                    draw_pointed_ivy_leaf(irgb, ia, lx, ly, l_sz, ang, cd, cm, ch)
        save_rgba(f"ivy_px_{variant}.png", irgb, ia.astype(np.float32) / 255.0)

    # --- 4. Graceful Sunlit Cathedral Grass & Tiny Lavender/Amber Wildflowers (80 x 64) ---
    for kind, seed in [("grass", 7201), ("iris", 7202)]:
        fw, fh = 80, 64
        frgb = np.zeros((fh, fw, 3), dtype=np.float32)
        fa = np.zeros((fh, fw), dtype=np.uint8)
        rng = np.random.default_rng(seed)
        for _ in range(30):
            bx = float(rng.uniform(8, fw - 9))
            bh_t = int(rng.integers(12, 38))
            lean = float(rng.uniform(-12.0, 12.0))
            warm_tip = rng.random() < 0.45
            for s in range(bh_t):
                t = s / float(max(1, bh_t - 1))
                gx = int(round(bx + lean * (t ** 1.55)))
                gy = fh - 1 - s
                if 0 <= gx < fw and 0 <= gy < fh:
                    if t < 0.32:
                        col = np.array([0.10, 0.13, 0.09])
                    elif t < 0.68:
                        col = np.array([0.21, 0.27, 0.15])
                    else:
                        col = np.array([0.58, 0.53, 0.27]) if warm_tip else np.array([0.33, 0.39, 0.20])
                    frgb[gy, gx] = col; fa[gy, gx] = 255
                    if s < bh_t * 0.35 and gx + 1 < fw:
                        frgb[gy, gx + 1] = col * 0.82; fa[gy, gx + 1] = 255
        if kind == "iris":
            # 5 delicate layered lavender iris & pale champagne-gold blossoms (ref: 01/02_detail & 03/01!)
            blooms = [
                (19, 25, [0.68, 0.52, 0.84], -3.0),
                (34, 15, [0.76, 0.60, 0.90],  1.5),
                (47, 21, [0.88, 0.76, 0.44],  2.5),
                (59, 29, [0.72, 0.56, 0.86],  4.0),
                (27, 32, [0.86, 0.74, 0.46], -2.0),
            ]
            for fx, fy, fc, lean in blooms:
                sh_l = fh - fy
                for s in range(sh_l - 2):
                    t = s / float(max(1, sh_l))
                    sx = int(round(fx - lean * (1.0 - t)))
                    sy = fh - 1 - s
                    if 0 <= sx < fw and 0 <= sy < fh:
                        frgb[sy, sx] = [0.16, 0.22, 0.13]; fa[sy, sx] = 255
                fc_a = np.array(fc, dtype=np.float32)
                petals = [
                    (0, -3, 1.05), (-1, -2, 1.02), (1, -2, 1.02), (0, -1, 1.12),
                    (-3, 0, 0.78), (-2, -1, 0.92), (-2, 0, 0.88), (-1, 0, 0.98),
                    ( 3, 0, 0.78), ( 2, -1, 0.92), ( 2, 0, 0.88), ( 1, 0, 0.98),
                    (-1, 1, 0.70), (0, 1, 0.76), (1, 1, 0.70), (0, 2, 0.62),
                ]
                for ox, oy, mult in petals:
                    if 0 <= fx + ox < fw and 0 <= fy + oy < fh:
                        frgb[fy + oy, fx + ox] = np.clip(fc_a * mult, 0, 1); fa[fy + oy, fx + ox] = 255
                frgb[fy, fx] = [0.96, 0.86, 0.50]
        save_rgba(f"flora_px_{kind}.png", frgb, fa.astype(np.float32) / 255.0)
    print("[v3_tex] embroidered damask banners, altar runner, delicate pointed ivy & iris flora saved!")


def build_exterior_twilight_sky_panorama(w: int = 512, h: int = 320):
    """Hand-painted HD-2D twilight-dawn exterior sky, layered pixel clouds & multi-plane distant
    Gothic cathedral city silhouettes — completely eliminates glaring blank white side-aisle windows!"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / float(w)
    v = yy / float(h)  # 0 = zenith top, 1 = low cloister horizon bottom

    # Restrained poetic dusk-dawn luminance gradient (NEVER flat blown-out white — lets 3 apse lancets stay #1 brightest!)
    stops_v = np.array([0.00, 0.28, 0.52, 0.72, 0.88, 1.00], dtype=np.float32)
    stops_c = np.array([
        [0.18, 0.21, 0.34],  # deep misty twilight indigo zenith
        [0.27, 0.31, 0.45],  # cool slate-periwinkle upper sky
        [0.40, 0.41, 0.55],  # dusty lavender-blue mid sky
        [0.56, 0.51, 0.60],  # muted mauve-rose cloud horizon
        [0.64, 0.55, 0.57],  # warm antique rose-amber low dawn band (restrained!)
        [0.42, 0.39, 0.48],  # misty low valley veil
    ], dtype=np.float32)
    sky = np.zeros((h, w, 3), dtype=np.float32)
    for ch in range(3):
        sky[:, :, ch] = np.interp(v, stops_v, stops_c[:, ch])

    # Painterly horizontal stratus & distant cumulus pixel cloud banks (tileable horizontally!)
    c_big = tileable_fbm(512, 8101, octaves=((3, 0.50), (7, 0.30), (15, 0.20)), aniso=(0.8, 2.2))[:h, :w]
    c_lit = tileable_fbm(512, 8102, octaves=((4, 0.45), (10, 0.35), (22, 0.20)), aniso=(0.9, 2.4))[:h, :w]
    cloud_band = np.exp(-((v - 0.44) / 0.28) ** 2)
    c_mask = np.clip((c_big - 0.44) * 2.4 * cloud_band, 0.0, 1.0)
    # Soft stepped pixel-art cloud volume: cool slate-blue cloud belly + warm pale champagne-rose rim!
    c_rim = np.clip((c_lit - 0.48) * 2.8, 0.0, 1.0) * c_mask * np.clip(v * 1.4, 0.2, 1.0)
    c_col_sh = np.array([0.29, 0.31, 0.44], dtype=np.float32)
    c_col_hi = np.array([0.74, 0.65, 0.66], dtype=np.float32)
    by = np.tile(BAYER_4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    cm_q = np.clip(np.round((c_mask + by * 0.14) * 4.0) / 4.0, 0.0, 1.0)[:, :, None]
    cr_q = np.clip(np.round((c_rim + by * 0.16) * 3.0) / 3.0, 0.0, 1.0)[:, :, None]
    sky = sky * (1.0 - cm_q * 0.62) + c_col_sh * (cm_q * 0.62)
    sky = sky * (1.0 - cr_q * 0.58) + c_col_hi * (cr_q * 0.58)

    # Subtle gentle Bayer quantization across the sky gradient so it matches handcrafted HD-2D art!
    sky = np.clip(np.round((sky + by[:, :, None] * 0.024) * 24.0) / 24.0, 0.0, 1.0)

    # 3 layered depth planes of distant silhouetted Gothic cathedral spires, flying buttresses,
    # mountain ridge & outer abbey cloisters (so lower side-aisle arches NEVER show empty void!)
    rng = np.random.default_rng(8202)

    def paint_horizon_layer(base_y_f: float, col_top: list, col_bot: list, n_spires: int, h_scale: float, add_lights: bool = False):
        mask = np.zeros((h, w), dtype=bool)
        # Rolling distant roofline / ridge
        ridge = np.zeros(w, dtype=np.float32)
        for x in range(w):
            a = x / float(w) * 2.0 * np.pi
            ridge[x] = base_y_f + 0.025 * np.sin(a * 3.0 + n_spires) + 0.015 * np.cos(a * 7.0 - h_scale * 5.0)
        mask |= (v >= ridge[None, :])
        # Gothic cathedral roofs, towers, needle spires & corner pinnacles
        for _ in range(n_spires):
            cx = int(rng.integers(0, w))
            tw = int(rng.integers(10, 26) * h_scale)
            bh = int(rng.integers(26, 66) * h_scale)
            sh = int(rng.integers(24, 72) * h_scale)
            yb = int(base_y_f * h) + 6
            yt = max(12, yb - bh)
            xs_b = np.arange(cx - tw // 2, cx + tw // 2 + 1) % w
            mask[yt:min(h, yb + 12), xs_b] = True
            # Steep pointed Gothic spire
            for sy in range(sh):
                py = yt - sy
                if py < 4:
                    break
                hw = max(0, int(round((tw * 0.52) * (1.0 - sy / float(sh)) ** 1.15)))
                mask[py, (np.arange(cx - hw, cx + hw + 1)) % w] = True
            # Finial cross
            for sy in range(6):
                if yt - sh - sy >= 2:
                    mask[yt - sh - sy, cx % w] = True
            # Flanking twin mini-pinnacles
            for sgn in (-1, 1):
                px = (cx + sgn * (tw // 2)) % w
                ph = int(sh * 0.36)
                for sy in range(ph):
                    py = yt - sy
                    if py >= 4:
                        hw_p = max(0, int(round(2.5 * (1.0 - sy / float(ph)))))
                        mask[py, (np.arange(px - hw_p, px + hw_p + 1)) % w] = True
            # Subtle gabled nave roof bridge beside tower
            rw_len = int(rng.integers(18, 44) * h_scale)
            rh_b = int(bh * 0.58)
            dir_r = 1 if rng.random() < 0.5 else -1
            for rx in range(rw_len):
                px = (cx + dir_r * (tw // 2 + rx)) % w
                ryt = max(20, yb - rh_b)
                mask[ryt:min(h, yb + 10), px] = True

        ct = np.array(col_top, dtype=np.float32)
        cb = np.array(col_bot, dtype=np.float32)
        # Vertical valley mist fade: bases dissolve softly into luminous horizon mist, tips read crisp!
        grad_f = np.clip((v - (base_y_f - 0.36 * h_scale)) / max(0.45 * h_scale, 0.1), 0.0, 1.0)[:, :, None]
        lcol = ct * (1.0 - grad_f) + cb * grad_f
        sky[mask] = lcol[mask]

        if add_lights:
            # A few minuscule warm amber lantern windows far across the sleeping abbey city!
            for _ in range(28):
                lx = int(rng.integers(0, w))
                ly = int(rng.integers(int((base_y_f - 0.08) * h), min(h - 4, int((base_y_f + 0.10) * h))))
                if mask[ly, lx] and mask[max(0, ly - 4), lx]:
                    sky[ly, lx] = [0.84, 0.68, 0.42]
                    if ly + 1 < h:
                        sky[ly + 1, lx] = [0.68, 0.52, 0.34]

    # Far misty mountain/spire skyline (pale mauve-slate haze)
    paint_horizon_layer(0.74, [0.43, 0.42, 0.54], [0.58, 0.52, 0.58], n_spires=14, h_scale=0.68)
    # Mid distant Gothic abbey spires & buttresses (dusty slate-indigo)
    paint_horizon_layer(0.81, [0.31, 0.32, 0.45], [0.47, 0.44, 0.54], n_spires=11, h_scale=0.92, add_lights=True)
    # Near lower cloister wall & cypress/monastery tree tops visible behind lower side-aisle arches!
    paint_horizon_layer(0.89, [0.22, 0.23, 0.34], [0.32, 0.30, 0.41], n_spires=8, h_scale=0.72)

    save_rgb("exterior_sky_px.png", sky)
    print(f"[v3_tex] painted {w}x{h} HD-2D twilight sky + distant Gothic city panorama saved!")


def build_antique_leaded_glass(left_src: str, center_src: str, right_src: str):
    """Transform the 3 crossbar-free lancet artworks into authentic 14th-century CLASSICAL RELIGIOUS
    pot-metal leaded stained glass (harmonized antique Chartres indigo-amethyst + aged amber-gold +
    tarnished ruby; NO neon electric modern digital illustration feel; kiln streaks + grisaille corner patina!)."""
    def one(src: str, tag: str, tw: int, th: int, seed: int, subdivide_huge: bool = False):
        raw = np.array(Image.open(src).convert("RGB"), dtype=np.float32) / 255.0
        # Exact solid external lancet contour (zero alpha leak through black lead cames!)
        lum0 = raw.max(axis=2)
        lit_u8 = (lum0 > 0.10).astype(np.uint8) * 255
        closed = cv2.morphologyEx(lit_u8, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        big_cnt = max(contours, key=cv2.contourArea)
        solid = np.zeros_like(lit_u8)
        cv2.drawContours(solid, [big_cnt], -1, 255, thickness=-1)
        solid = cv2.erode(solid, np.ones((3, 3), np.uint8), iterations=1)
        fg = solid > 127

        ys, xs = np.where(fg)
        crop = raw[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        cm = fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

        u8 = np.clip(crop * 255, 0, 255).astype(np.uint8)
        small = cv2.resize(u8, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        alp = (cv2.resize(cm.astype(np.uint8) * 255, (tw, th), interpolation=cv2.INTER_LINEAR) > 96).astype(np.float32)

        # --- CLASSICAL MEDIEVAL POT-METAL COLOR HARMONIZATION (ref: 03/01 & 04/01!) ---
        # Convert to HSV-like selective rebalance:
        #   * Calm electric cyan-cobalt blue -> rich antique Chartres indigo-violet/amethyst!
        #   * Warm harsh pure paper-white -> aged translucent honey-parchment / antique champagne!
        #   * Lower harsh modern cartoon saturation by ~24% while keeping noble stained-glass jewel clarity!
        r, g, b = small[:, :, 0], small[:, :, 1], small[:, :, 2]
        lum = 0.299 * r + 0.587 * g + 0.114 * b

        # Detect electric blue panes (b strongly dominates r & g) -> gently bend toward smoky amethyst-indigo!
        blue_dom = np.clip((b - np.maximum(r, g)) * 1.65, 0.0, 1.0)
        r_h = r + blue_dom * 0.165
        g_h = g * (1.0 - blue_dom * 0.16) + r * blue_dom * 0.04
        b_h = b * (1.0 - blue_dom * 0.14)

        # Warm sterile white/bright yellow highlights into antique amber-parchment glass (03/01 mood!)
        hi_w = np.clip((lum - 0.62) / 0.38, 0.0, 1.0)
        r_h = r_h * (1.0 + hi_w * 0.04)
        g_h = g_h * (1.0 - hi_w * 0.085)
        b_h = b_h * (1.0 - hi_w * 0.19)

        # Calm hot neon magenta/pink robes into dignified antique ecclesiastical plum-rose
        mag_dom = np.clip((np.minimum(r_h, b_h) - g_h) * 1.5, 0.0, 1.0)
        r_h = r_h * (1.0 - mag_dom * 0.10)
        b_h = b_h * (1.0 - mag_dom * 0.06)
        g_h = g_h + mag_dom * 0.045

        harm = np.clip(np.dstack([r_h, g_h, b_h]), 0.0, 1.0)
        hl = (0.299 * harm[:, :, 0] + 0.587 * harm[:, :, 1] + 0.114 * harm[:, :, 2])[:, :, None]
        # Restrain saturation (0.76x) + gentle global antique warm-violet cathedral glass tint!
        harm = np.clip(hl + (harm - hl) * 0.78, 0.0, 1.0)
        harm = np.clip(harm * np.array([0.99, 0.90, 0.96], dtype=np.float32), 0.0, 1.0)
        # Lift very deep shadows gently so blue glass stays translucent instead of opaque pitch black
        harm = np.clip(np.power(np.maximum(harm, 1e-4), 0.90) * 0.96 + 0.015, 0.0, 1.0)

        # Identify authentic dark organic lead cames (100% preserved!)
        art_lead = (lum < 0.125) & (alp > 0.5)
        free_u8 = ((~art_lead) & (alp > 0.5)).astype(np.uint8)
        n_sh, sh_id, stats, _ = cv2.connectedComponentsWithStats(free_u8, connectivity=4)
        rng = np.random.default_rng(seed)

        # On Right window (and any oversized plain pane), add clean continuous curved organic lead cames
        # so ALL THREE windows share identical rich 14th-century pieced-glass density!
        if subdivide_huge:
            big_m = np.zeros((th, tw), dtype=bool)
            for cid in range(1, n_sh):
                if stats[cid, cv2.CC_STAT_AREA] > int(tw * th * 0.0060):
                    m_c = (sh_id == cid)
                    mr, mg, mb = float(r[m_c].mean()), float(g[m_c].mean()), float(b[m_c].mean())
                    if (mb > mr * 1.10) or (mr > 0.60 and mg > 0.44 and mb < 0.48):
                        big_m |= m_c
            if big_m.any():
                _, ve = periodic_voronoi_soft(max(tw, th), seed + 41, n_cells=22, warp=3.8)
                art_lead |= ((ve[:th, :tw] > 0.5) & big_m)
                free_u8 = ((~art_lead) & (alp > 0.5)).astype(np.uint8)
                n_sh, sh_id = cv2.connectedComponents(free_u8, connectivity=4)

        # Per-shard kiln-fired pot-metal hue, thickness & bubbly glass texture variation!
        sh_rand = rng.uniform(0.04, 0.96, size=max(2, n_sh)).astype(np.float32)
        sh_rand[0] = 0.5
        seed_map = sh_rand[sh_id]
        dist = cv2.distanceTransform(free_u8, cv2.DIST_L2, 3)
        bevel = np.clip(dist / 4.2, 0.0, 1.0)

        # Subtle centuries-old kiln-blown mouth-glass ripple & grisaille edge patina right next to lead cames!
        kiln = tileable_fbm(max(tw, th), seed + 99, octaves=((12, 0.45), (28, 0.35), (60, 0.20)))[:th, :tw]
        grisaille_patina = 0.74 + 0.26 * np.power(bevel, 0.65)  # authentic antique dirt accumulation hugging lead lines!
        wc = (seed_map - 0.5) * 0.22
        tvar = np.dstack([1.0 + wc * 0.85, 1.0 + (kiln - 0.5) * 0.08, 1.0 - wc * 0.78])
        bvar = (0.87 + 0.24 * ((seed_map * 5.17) % 1.0)) * (0.91 + 0.18 * kiln) * grisaille_patina
        aged = np.clip(harm * tvar * bvar[:, :, None], 0.0, 1.0)

        # Gentle HD-2D painterly pixel-art color stepping (harmonizes glass w/ pixel-art stone & 2D Hero!)
        by = np.tile(BAYER_4, (th // 4 + 1, tw // 4 + 1))[:th, :tw][:, :, None]
        aged_q = np.clip(np.round((aged + by * 0.022) * 20.0) / 20.0, 0.0, 1.0)
        aged = aged * 0.45 + aged_q * 0.55

        # Rich antique oxidized lead-pewter cames (crisp 1-2px hand-soldered feel, warm charcoal-plum)
        lead_f = art_lead.astype(np.float32)
        lead_soft = np.clip(lead_f + cv2.GaussianBlur(lead_f, (0, 0), 0.55) * 0.35, 0.0, 1.0)
        pewter = np.array([0.055, 0.048, 0.072], dtype=np.float32)
        final_rgb = aged * (1.0 - lead_soft[:, :, None] * 0.88) + pewter * (lead_soft[:, :, None] * 0.88)

        # Edge-pad RGB outside alpha to prevent black border bleed under mipmap/aniso filtering
        fu8 = np.clip(final_rgb * 255.0, 0, 255).astype(np.uint8)
        dil = cv2.dilate(fu8, np.ones((7, 7), np.uint8)).astype(np.float32) / 255.0
        out_rgb = np.where(alp[:, :, None] > 0.5, final_rgb, dil)

        save_rgba(f"glass_{tag}_albedo.png", out_rgb, alp)
        save_rgb(f"glass_{tag}_mosaic.png", np.dstack([lead_f, seed_map, bevel]))

        # Two optical projection mip-tiers:
        #   * glass_<tag>_proj.png      : mid-soft leaded optical transmission (near dais steps)
        #   * glass_<tag>_proj_soft.png : diffused painterly color-bloom transmission (distant foreground arena!)
        pl = (0.299 * aged[:, :, 0] + 0.587 * aged[:, :, 1] + 0.114 * aged[:, :, 2])[:, :, None]
        # Warm amber + antique amethyst + smoky rose-ruby optical palette (matching 03/01 & 04/02 floor light!)
        p_raw = np.clip(pl + (aged - pl) * 1.38, 0.0, 1.0) * np.array([1.14, 0.96, 1.08], dtype=np.float32)
        p_raw = np.clip(p_raw * (1.0 - lead_f[:, :, None] * 0.52), 0.0, 1.0) * alp[:, :, None]
        proj_near = cv2.GaussianBlur(p_raw, (0, 0), 4.2)
        proj_far = cv2.GaussianBlur(p_raw, (0, 0), 11.5)
        save_rgb(f"glass_{tag}_proj.png", proj_near)
        save_rgb(f"glass_{tag}_proj_soft.png", proj_far)
        print(f"[v3_glass] glass_{tag:6s} {tw}x{th} | shards={n_sh:,d} | antique aged + dual-penumbra proj saved!")
        return p_raw, alp

    gl, al = one(left_src,   "left",   240, 512, 701, subdivide_huge=False)
    gc, ac = one(center_src, "center", 320, 624, 702, subdivide_huge=False)
    gr, ar = one(right_src,  "right",  240, 512, 703, subdivide_huge=True)

    # Combined SpotLight3D cookie (for subtle colored atmospheric volumetric interaction)
    sq = np.zeros((512, 512, 3), dtype=np.float32)
    for arr, alp, cx, wf, hf in [(gl, al, 0.20, 0.22, 0.58), (gc, ac, 0.50, 0.34, 0.78), (gr, ar, 0.80, 0.22, 0.58)]:
        ww, hh = int(512 * wf), int(512 * hf)
        ox, oy = int(512 * cx - ww * 0.5), int(460 - hh)
        sq[oy:oy + hh, ox:ox + ww] = cv2.resize(arr, (ww, hh), interpolation=cv2.INTER_AREA) * cv2.resize(alp, (ww, hh), interpolation=cv2.INTER_AREA)[:, :, None]
    save_rgb("glass_triptych_cookie.png", cv2.GaussianBlur(sq, (0, 0), 8.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--left", default="")
    ap.add_argument("--center", default="")
    ap.add_argument("--right", default="")
    args = ap.parse_args()
    build_all_stone_textures(384)
    build_antique_pixel_metals(192)
    build_embroidered_cloth_and_delicate_flora()
    build_exterior_twilight_sky_panorama(512, 320)
    if args.left and args.center and args.right:
        build_antique_leaded_glass(args.left, args.center, args.right)
    print("[v3_tex] ALL DEEP-POLISH HD-2D TEXTURES COMPLETE!")


if __name__ == "__main__":
    main()
