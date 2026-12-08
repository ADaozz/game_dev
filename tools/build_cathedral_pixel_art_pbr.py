"""True Hand-Crafted HD-2D Pixel-Art PBR Texture Bank (64 px/m unified texel density!).

NOT downscaled photos, NOT blurry continuous fbm noise, NOT random salt-and-pepper static!
Every texture is authored directly on its exact integer pixel grid using classic commercial
pixel-art craft principles (Octopath Traveler II / REPLACED / Blasphemous / The Last Faith):
  1. Cohesive hard-edged PIXEL CLUSTERS (connected tonal islands, anti-orphan 4-neighbor cleanup).
  2. Hue-shifted artist value ramps (cool indigo-slate shadows -> muted stone midtones -> warm cream highlights).
  3. Crisp broken 1px top/left light-catching stone bevel rims + 1px shadowed lower crevice lips.
  4. Orthogonal pixel-perfect hairline cracks, chipped corners & clustered crevice moss tufts.
  5. Unified world-metric density: 1.0 UV = 4.00 m -> 256 x 256 px = EXACT 64 px/m across all architecture!
  6. Matte-to-satin ancient cathedral flagstones (roughness 0.56..0.93 — NO mirror-wet plastic puddles!).

Outputs to godot/assets/textures/cathedral_v2/:
  - wall_px_{albedo,normal,roughness,ao}.png    : Quiet monumental dressed ashlar w/ subtle plaster wear
  - pier_px_{albedo,normal,roughness,ao}.png    : Slender smooth monolithic limestone column drums
  - floor_px_{albedo,normal,roughness,ao}.png   : Broad ancient matte-satin worn sanctuary flagstones
  - carved_px_{albedo,normal,roughness,ao}.png  : Pale-ash dressed stone for ribs, tracery, stairs & altar
  - gold_px_{albedo,normal,roughness,metallic}.png : Antique forged bronze-gold w/ acanthus/zodiac clusters
  - iron_px_{albedo,normal,roughness,metallic}.png : Hammered dark blue-black wrought iron
  - banner_px_albedo.png                        : 96x224 tattered royal-violet & gold Astral Eye banner
  - altar_cloth_px_albedo.png                   : 64x128 embroidered violet-gold fringed altar runner
  - ivy_px_a.png, ivy_px_b.png                  : 64x160 shaded pixel-art hanging cathedral ivy curtains
  - flora_px_iris.png, flora_px_grass.png       : 48x40 sunlit grass & tiny violet iris stone-crack tufts
  - glass_{left,center,right}_{albedo,mosaic}.png + glass_triptych_proj.png (built when glass paths exist)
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


def periodic_cluster_field(sz: int, seed: int, cell_px: int = 12, warp_px: float = 2.5) -> tuple:
    """Generate cohesive periodic pixel-art tonal cluster regions (hand-painted painterly feel,
    ZERO salt-and-pepper noise!). Returns (cluster_val01, cluster_edge01)."""
    rng = np.random.default_rng(seed)
    n = max(4, sz // cell_px)
    # Jittered periodic Voronoi seeds wrapped across 3x3 torus tiles
    gx, gy = np.meshgrid(np.arange(n), np.arange(n))
    sx = (gx.ravel() + rng.uniform(0.18, 0.82, n * n)) * (sz / float(n))
    sy = (gy.ravel() + rng.uniform(0.18, 0.82, n * n)) * (sz / float(n))
    vals = rng.uniform(0.0, 1.0, n * n).astype(np.float32)

    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    ax, ay = xx / sz * 2.0 * np.pi, yy / sz * 2.0 * np.pi
    wx = (xx + np.sin(ay * 3.0 + seed) * warp_px + np.cos(ax * 5.0 - seed) * (warp_px * 0.5)) % sz
    wy = (yy + np.cos(ax * 3.0 + seed * 1.7) * warp_px + np.sin(ay * 5.0 + seed) * (warp_px * 0.5)) % sz

    best_d = np.full((sz, sz), 1e12, dtype=np.float32)
    best_i = np.zeros((sz, sz), dtype=np.int32)
    for k in range(len(sx)):
        dx = np.abs(wx - sx[k]); dx = np.minimum(dx, sz - dx)
        dy = np.abs(wy - sy[k]); dy = np.minimum(dy, sz - dy)
        d2 = dx * dx + dy * dy
        upd = d2 < best_d
        best_d[upd] = d2[upd]
        best_i[upd] = k

    cval = vals[best_i]
    # Periodic 4-neighbor edge mask
    ip = np.pad(best_i, 1, mode="wrap")
    edge = ((ip[1:-1, 1:-1] != ip[1:-1, 2:]) | (ip[1:-1, 1:-1] != ip[2:, 1:-1])).astype(np.float32)
    return cval, edge


def clean_orphan_indices(idx: np.ndarray, passes: int = 2) -> np.ndarray:
    """Pixel-art anti-noise polish: removes isolated 1px orphan index dots by snapping
    any pixel sharing 0 orthogonal neighbors to its most common neighbor index!"""
    out = idx.copy()
    for _ in range(passes):
        p = np.pad(out, 1, mode="wrap")
        c = p[1:-1, 1:-1]
        u, d, l, r = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
        same = (c == u).astype(np.uint8) + (c == d).astype(np.uint8) + (c == l).astype(np.uint8) + (c == r).astype(np.uint8)
        iso = same == 0
        if not iso.any():
            break
        # Replace isolated pixel with median of 4 orthogonal neighbors (clean cohesive pixel cluster!)
        stk = np.sort(np.stack([u, d, l, r], axis=0), axis=0)
        out[iso] = stk[1][iso]
    return out


def map_indexed_palette(val01: np.ndarray, palette_hex: list, dither_amp: float = 0.0, clean_passes: int = 2) -> tuple:
    """Quantize scalar signal onto an explicit hand-picked hue-shifted pixel-art palette with
    strict orphan-pixel cleanup -> authentic crisp pixel-art clusters!"""
    h, w = val01.shape
    pal = np.array([[int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)] for hx in palette_hex], dtype=np.float32) / 255.0
    n = len(pal)
    v = val01.copy()
    if dither_amp > 0.0:
        by = np.tile(BAYER_4, (h // 4 + 1, w // 4 + 1))[:h, :w]
        v = v + by * dither_amp
    idx = np.clip(np.round(v * (n - 1)), 0, n - 1).astype(np.int32)
    if clean_passes > 0:
        idx = clean_orphan_indices(idx, passes=clean_passes)
    return pal[idx], idx


def draw_pixel_crack(mask: np.ndarray, x0: int, y0: int, length: int, rng, horiz_bias: float = 0.45):
    """Draw a crisp 1px orthogonal/stepped hand-crafted pixel-art crack (NO blurry anti-aliasing!)."""
    sz = mask.shape[0]
    x, y = x0, y0
    dx_dir = 1 if rng.random() < 0.5 else -1
    dy_dir = 1 if rng.random() < 0.5 else -1
    for _ in range(length):
        mask[y % sz, x % sz] = 1.0
        if rng.random() < horiz_bias:
            x += dx_dir
        else:
            y += dy_dir
        if rng.random() < 0.14:
            dx_dir = -dx_dir


def height_to_normal_wrap(h01: np.ndarray, strength: float = 2.0, soft_sigma: float = 0.45) -> np.ndarray:
    """Seamless OpenGL normal map (+X right, +Y up) with gentle sub-texel filter to avoid harsh aliasing."""
    if soft_sigma > 0.05:
        pad = 2
        hp0 = np.pad(h01.astype(np.float32), pad, mode="wrap")
        hs = cv2.GaussianBlur(hp0, (0, 0), soft_sigma)[pad:-pad, pad:-pad]
    else:
        hs = h01.astype(np.float32)
    hp = np.pad(hs, 1, mode="wrap")
    gx = (hp[1:-1, 2:] - hp[1:-1, :-2]) * 0.5 * strength
    gy = (hp[:-2, 1:-1] - hp[2:, 1:-1]) * 0.5 * strength
    nx, ny, nz = -gx, -gy, np.ones_like(gx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.clip(np.dstack([nx / ln, ny / ln, nz / ln]) * 0.5 + 0.5, 0.0, 1.0)


def make_block_layout(sz: int, rows: int, cols: int, seed: int, row_jitter=0.06, col_jitter=0.14):
    """Exact integer-pixel-aligned medieval dressed stone block layout (100% seamless torus!)."""
    rng = np.random.default_rng(seed)
    bid = np.zeros((sz, sz), dtype=np.int32)
    seam = np.zeros((sz, sz), dtype=np.float32)
    top_hi = np.zeros((sz, sz), dtype=np.float32)
    left_hi = np.zeros((sz, sz), dtype=np.float32)
    bot_sh = np.zeros((sz, sz), dtype=np.float32)
    right_sh = np.zeros((sz, sz), dtype=np.float32)
    b_val = np.zeros((sz, sz), dtype=np.float32)
    b_temp = np.zeros((sz, sz), dtype=np.float32)
    b_grad_y = np.zeros((sz, sz), dtype=np.float32)

    rh = sz / float(rows)
    ys = [0] + [int(round(r * rh + rng.uniform(-row_jitter, row_jitter) * rh)) for r in range(1, rows)] + [sz]
    cur_id = 1
    for r in range(rows):
        y0, y1 = ys[r], ys[r + 1]
        if y1 <= y0 + 2:
            continue
        cw = sz / float(cols)
        off = ((r % 2) * 0.5 + (r % 3) * 0.16) * cw
        xs = sorted([int(round((off + c * cw + rng.uniform(-col_jitter, col_jitter) * cw))) % sz for c in range(cols)])
        block_h = max(1, y1 - y0 - 1)
        for c in range(cols):
            x0, x1 = xs[c], xs[(c + 1) % cols]
            col_idxs = list(range(x0, x1)) if x1 > x0 else (list(range(x0, sz)) + list(range(0, x1)))
            if len(col_idxs) < 3:
                continue
            bv = float(rng.uniform(-0.10, 0.10))
            bt = float(rng.uniform(-1.0, 1.0))
            for yi in range(y0, y1):
                dy_t = yi - y0
                dy_b = (y1 - 1) - yi
                gy = 0.5 - (dy_t / float(block_h))  # +0.5 at top edge, -0.5 at bottom edge
                for step_x, xi in enumerate(col_idxs):
                    dx_l = step_x
                    dx_r = (len(col_idxs) - 1) - step_x
                    bid[yi, xi] = cur_id
                    b_val[yi, xi] = bv
                    b_temp[yi, xi] = bt
                    b_grad_y[yi, xi] = gy
                    # Crisp 1px integer mortar seam along top/left perimeter of each stone
                    if dy_t == 0 or dx_l == 0:
                        seam[yi, xi] = 1.0
                    elif dy_t == 1 and dx_l >= 1 and dx_r >= 1:
                        top_hi[yi, xi] = 1.0
                    elif dy_t == 2 and dx_l >= 2 and dx_r >= 2:
                        top_hi[yi, xi] = 0.45
                    elif dx_l == 1 and dy_t >= 2 and dy_b >= 1:
                        left_hi[yi, xi] = 1.0
                    if dy_b == 0 and dx_l >= 1:
                        bot_sh[yi, xi] = 1.0
                    elif dy_b == 1 and dx_l >= 2 and dx_r >= 2:
                        bot_sh[yi, xi] = 0.45
                    elif dx_r == 0 and dy_t >= 1:
                        right_sh[yi, xi] = 1.0
            # Hand-carved chipped corner notch pixels on ~38% of blocks (breaks sterile CAD grid!)
            if rng.random() < 0.38:
                cy_c = y0 + 1 if rng.random() < 0.5 else y1 - 1
                cx_c = col_idxs[1] if rng.random() < 0.5 else col_idxs[-1]
                for oy in range(-1, 2):
                    for ox in range(-1, 2):
                        if abs(ox) + abs(oy) <= 1 and rng.random() < 0.62:
                            seam[(cy_c + oy) % sz, (cx_c + ox) % sz] = 0.85
            cur_id += 1
    return bid, seam, top_hi, left_hi, bot_sh, right_sh, b_val, b_temp, b_grad_y


def build_wall_ashlar(sz: int = 256):
    """Quiet monumental Gothic cathedral wall ashlar (1.0 UV = 4.0m -> 1.0x1.33m stately blocks!).
    Refined neutral-cool antique limestone ramp (NO heavy baked purple wash!), broad calm masonry
    shading, crisp broken 1px sunlit catchlight rims, horizontal hand-dressed chisel bands."""
    rng = np.random.default_rng(101)
    _, seam, top_hi, left_hi, bot_sh, right_sh, b_val, b_temp, b_grad = make_block_layout(sz, rows=4, cols=3, seed=101)
    # Elongated horizontal dressed-stone weathering bands (reads like hand-chiseled ashlar, NOT camo!)
    c_raw_h, _ = periodic_cluster_field(sz, 12, cell_px=24, warp_px=3.2)
    c_band = np.repeat(c_raw_h[:, ::2], 2, axis=1)[:sz, :sz]
    c_med, _ = periodic_cluster_field(sz, 17, cell_px=18, warp_px=2.2)
    c_brk, _ = periodic_cluster_field(sz, 23, cell_px=7, warp_px=1.0)

    # Break straight 1px top/left highlight lines organically so rims read as ancient weathered pixel stone!
    edge_break = (c_brk > 0.28).astype(np.float32)
    rim_hi = (top_hi * 0.22 + left_hi * 0.09) * edge_break
    rim_sh = (bot_sh * 0.14 + right_sh * 0.07) * (c_brk > 0.22).astype(np.float32)

    # Subtle hand-placed horizontal chisel pits/ticks
    ticks = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(36):
        tx, ty = int(rng.integers(0, sz)), int(rng.integers(0, sz))
        tl = int(rng.integers(3, 9))
        tv = float(rng.choice([-0.09, 0.09, 0.11]))
        for ox in range(tl):
            ticks[ty, (tx + ox) % sz] = tv

    cracks = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(7):
        draw_pixel_crack(cracks, int(rng.integers(0, sz)), int(rng.integers(0, sz)), int(rng.integers(9, 24)), rng)

    # Keep walls CALM, SOLID & DIGNIFIED (per-block bevel gradient + broad limestone patina!)
    sig = np.clip(
        0.52 + b_val * 0.85 + b_grad * 0.16 + (c_band - 0.5) * 0.15 + (c_med - 0.5) * 0.09
        + ticks * 0.65 + rim_hi - rim_sh - seam * 0.28 - cracks * 0.20,
        0.0, 1.0,
    )

    # 8-stop curated hue-shifted Gothic limestone ramp (cool deep slate shadow -> neutral limestone -> warm pale ash)
    pal_wall = [
        "#23242f", "#2e2f3c", "#3a3b48", "#484856",
        "#575664", "#686673", "#7b7883", "#918c94",
    ]
    alb, idx = map_indexed_palette(sig, pal_wall, dither_amp=0.0, clean_passes=2)
    warm_tint = np.where(b_temp[:, :, None] > 0.28, np.array([1.035, 1.01, 0.965]), np.where(b_temp[:, :, None] < -0.28, np.array([0.965, 0.98, 1.035]), 1.0))
    alb = np.clip(alb * warm_tint, 0.0, 1.0)
    m_col = np.array([0.115, 0.115, 0.155], dtype=np.float32)
    alb = alb * (1.0 - seam[:, :, None] * 0.60) + m_col * (seam[:, :, None] * 0.60)
    alb = alb * (1.0 - cracks[:, :, None] * 0.48) + m_col * (cracks[:, :, None] * 0.48)

    # Subtle clustered moss flecks tucked strictly inside a few horizontal mortar joints
    moss = (seam > 0.5) & (c_med > 0.74) & (c_brk > 0.56)
    moss_d = cv2.dilate(moss.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0
    alb[moss_d] = np.array([0.22, 0.26, 0.19], dtype=np.float32)

    h_map = np.clip(0.68 + (idx / 7.0 - 0.5) * 0.22 + rim_hi * 0.50 - seam * 0.46 - cracks * 0.32, 0.0, 1.0)
    nrm = height_to_normal_wrap(h_map, strength=2.25, soft_sigma=0.42)
    rgh = np.clip(0.79 + (1.0 - idx / 7.0) * 0.13 + seam * 0.11, 0.72, 0.96)
    ao = np.clip(1.0 - seam * 0.46 - bot_sh * 0.16 - cracks * 0.30, 0.42, 1.0)
    save_rgb("wall_px_albedo.png", alb)
    save_rgb("wall_px_normal.png", nrm)
    save_gray("wall_px_roughness.png", rgh)
    save_gray("wall_px_ao.png", ao)


def build_pier_monolithic(sz: int = 256):
    """Slender SMOOTH monolithic cut-limestone column drums matching 03/02_detail.png & 04/01_scene.png!
    Calm vertical pixel-art patina bands + 2 crisp horizontal drum seams with sunlit top lip — ZERO bricks!"""
    rng = np.random.default_rng(202)
    c_big, _ = periodic_cluster_field(sz, 31, cell_px=38, warp_px=3.5)
    c_raw, _ = periodic_cluster_field(sz, 37, cell_px=14, warp_px=1.2)
    c_vert = np.repeat(c_raw[::4, :], 4, axis=0)[:sz, :sz]
    c_fine, _ = periodic_cluster_field(sz, 41, cell_px=8, warp_px=0.9)

    yy = np.arange(sz, dtype=np.float32)[:, None]
    drum_y = (yy % (sz // 2)) / float(sz // 2)
    drum_grad = (0.5 - drum_y) * 0.10

    seam = np.zeros((sz, sz), dtype=np.float32)
    lip = np.zeros((sz, sz), dtype=np.float32)
    for jy in (0, sz // 2):
        seam[jy, :] = 1.0
        lip[(jy + 1) % sz, :] = (c_fine[(jy + 1) % sz, :] > 0.24).astype(np.float32)
        lip[(jy + 2) % sz, :] = (c_fine[(jy + 2) % sz, :] > 0.56).astype(np.float32) * 0.55
        seam[(jy - 1) % sz, :] = (c_fine[(jy - 1) % sz, :] > 0.72).astype(np.float32) * 0.55

    flecks = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(26):
        fx, fy = int(rng.integers(0, sz)), int(rng.integers(0, sz))
        fw, fh = int(rng.integers(1, 3)), int(rng.integers(3, 8))
        v_f = float(rng.choice([-0.10, 0.11, 0.14]))
        for oy in range(fh):
            for ox in range(fw):
                flecks[(fy + oy) % sz, (fx + ox) % sz] = v_f
    cracks = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(4):
        draw_pixel_crack(cracks, int(rng.integers(0, sz)), int(rng.integers(0, sz)), int(rng.integers(10, 24)), rng, horiz_bias=0.18)

    sig = np.clip(0.54 + drum_grad + (c_big - 0.5) * 0.14 + (c_vert - 0.5) * 0.13 + flecks * 0.75 + lip * 0.22 - seam * 0.30 - cracks * 0.18, 0.0, 1.0)
    pal_pier = [
        "#2a2c38", "#363846", "#444554", "#545463",
        "#656473", "#787683", "#8e8b95", "#a8a3aa",
    ]
    alb, idx = map_indexed_palette(sig, pal_pier, dither_amp=0.0, clean_passes=2)
    j_col = np.array([0.13, 0.13, 0.175], dtype=np.float32)
    alb = alb * (1.0 - seam[:, :, None] * 0.62) + j_col * (seam[:, :, None] * 0.62)
    alb = alb * (1.0 - cracks[:, :, None] * 0.44) + j_col * (cracks[:, :, None] * 0.44)

    h_map = np.clip(0.70 + (idx / 7.0 - 0.5) * 0.15 + lip * 0.22 - seam * 0.44 - cracks * 0.28, 0.0, 1.0)
    nrm = height_to_normal_wrap(h_map, strength=1.80, soft_sigma=0.42)
    rgh = np.clip(0.65 + (1.0 - idx / 7.0) * 0.18 + seam * 0.16, 0.56, 0.92)
    ao = np.clip(1.0 - seam * 0.48 - cracks * 0.26, 0.46, 1.0)
    save_rgb("pier_px_albedo.png", alb)
    save_rgb("pier_px_normal.png", nrm)
    save_gray("pier_px_roughness.png", rgh)
    save_gray("pier_px_ao.png", ao)


def build_floor_flagstones(sz: int = 256):
    """Broad weathered Gothic sanctuary flagstones (1.33m slabs) — MATTE-TO-SATIN ancient limestone
    (roughness 0.56..0.94, NO wet mirror plastic puddles!) designed to receive crisp recognizable
    colored diffuse stained-glass light projection broken naturally across beveled mortar grooves!"""
    rng = np.random.default_rng(303)
    _, seam, top_hi, left_hi, bot_sh, right_sh, b_val, b_temp, b_grad = make_block_layout(sz, rows=3, cols=3, seed=303, row_jitter=0.05, col_jitter=0.12)
    seam2 = np.clip(seam + cv2.dilate((seam > 0.9).astype(np.uint8), np.array([[0, 1, 0], [0, 1, 1], [0, 0, 0]], np.uint8)).astype(np.float32) * 0.72, 0.0, 1.0)
    c_raw_h, _ = periodic_cluster_field(sz, 53, cell_px=28, warp_px=3.0)
    c_big = np.repeat(c_raw_h[:, ::2], 2, axis=1)[:sz, :sz]
    c_med, _ = periodic_cluster_field(sz, 59, cell_px=16, warp_px=2.0)
    c_brk, _ = periodic_cluster_field(sz, 61, cell_px=6, warp_px=0.8)

    rim_hi = (top_hi * 0.24 + left_hi * 0.11) * (c_brk > 0.26).astype(np.float32)
    rim_sh = (bot_sh * 0.16 + right_sh * 0.10) * (c_brk > 0.22).astype(np.float32)

    cracks = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(10):
        draw_pixel_crack(cracks, int(rng.integers(0, sz)), int(rng.integers(0, sz)), int(rng.integers(10, 28)), rng, horiz_bias=0.52)
    cracks *= (1.0 - seam2)

    worn = np.clip((c_big - 0.40) * 1.5, 0.0, 1.0) * (1.0 - seam2)
    sig = np.clip(
        0.52 + b_val * 0.95 + b_grad * 0.14 + (c_big - 0.5) * 0.14 + (c_med - 0.5) * 0.09
        + rim_hi - rim_sh + worn * 0.06 - seam2 * 0.36 - cracks * 0.24,
        0.0, 1.0,
    )

    pal_floor = [
        "#22232f", "#2d2e3b", "#393a48", "#474756",
        "#565564", "#676573", "#7a7783", "#908b94",
    ]
    alb, idx = map_indexed_palette(sig, pal_floor, dither_amp=0.0, clean_passes=2)
    wt = np.where(b_temp[:, :, None] > 0.25, np.array([1.045, 1.015, 0.96]), np.where(b_temp[:, :, None] < -0.25, np.array([0.955, 0.975, 1.04]), 1.0))
    alb = np.clip(alb * wt, 0.0, 1.0)
    m_col = np.array([0.105, 0.105, 0.145], dtype=np.float32)
    alb = alb * (1.0 - seam2[:, :, None] * 0.72) + m_col * (seam2[:, :, None] * 0.72)
    alb = alb * (1.0 - cracks[:, :, None] * 0.54) + m_col * (cracks[:, :, None] * 0.54)

    moss = (seam2 > 0.6) & (c_med > 0.72) & (c_brk > 0.52)
    moss_d = cv2.dilate(moss.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0
    alb[moss_d] = np.array([0.23, 0.27, 0.19], dtype=np.float32)

    h_map = np.clip(0.72 + (idx / 7.0 - 0.5) * 0.19 + rim_hi * 0.58 - seam2 * 0.55 - cracks * 0.36, 0.0, 1.0)
    nrm = height_to_normal_wrap(h_map, strength=2.65, soft_sigma=0.42)
    # STRICTLY realistic weathered stone roughness (0.56 worn centers .. 0.95 dusty mortar — ZERO plastic puddles!)
    rgh = np.clip(0.76 + (1.0 - idx / 7.0) * 0.14 - worn * 0.18, 0.56, 0.91)
    rgh = np.clip(rgh * (1.0 - seam2) + 0.95 * seam2 + cracks * 0.10, 0.56, 0.97)
    ao = np.clip(1.0 - seam2 * 0.58 - cracks * 0.34 - bot_sh * 0.16, 0.34, 1.0)
    save_rgb("floor_px_albedo.png", alb)
    save_rgb("floor_px_normal.png", nrm)
    save_gray("floor_px_roughness.png", rgh)
    save_gray("floor_px_ao.png", ao)


def build_carved_dressing_stone(sz: int = 256):
    """Slightly warmer pale-ash carved Gothic limestone for archivolts, ribs, tracery, stairs & altar."""
    _, seam, top_hi, left_hi, bot_sh, right_sh, b_val, b_temp, b_grad = make_block_layout(sz, rows=6, cols=4, seed=404, row_jitter=0.02, col_jitter=0.08)
    c_big, _ = periodic_cluster_field(sz, 71, cell_px=26, warp_px=2.5)
    c_med, _ = periodic_cluster_field(sz, 73, cell_px=12, warp_px=1.3)
    edge_b = (c_med > 0.25).astype(np.float32)
    rim = (top_hi * 0.22 + left_hi * 0.09) * edge_b - (bot_sh * 0.14 + right_sh * 0.07) * edge_b
    sig = np.clip(0.56 + b_val * 0.65 + b_grad * 0.16 + (c_big - 0.5) * 0.13 + (c_med - 0.5) * 0.08 + rim - seam * 0.24, 0.0, 1.0)
    pal_carved = [
        "#30313d", "#3e3e4b", "#4e4d5a", "#5f5d6a",
        "#726f7b", "#86828b", "#9d979d", "#b7b0b2",
    ]
    alb, idx = map_indexed_palette(sig, pal_carved, dither_amp=0.0, clean_passes=2)
    wt = np.where(b_temp[:, :, None] > 0.30, np.array([1.03, 1.01, 0.97]), 1.0)
    alb = np.clip(alb * wt, 0.0, 1.0)
    m_col = np.array([0.14, 0.14, 0.185], dtype=np.float32)
    alb = alb * (1.0 - seam[:, :, None] * 0.48) + m_col * (seam[:, :, None] * 0.48)
    h_map = np.clip(0.70 + (idx / 7.0 - 0.5) * 0.19 + rim * 0.52 - seam * 0.40, 0.0, 1.0)
    save_rgb("carved_px_albedo.png", alb)
    save_rgb("carved_px_normal.png", height_to_normal_wrap(h_map, 2.05, 0.42))
    save_gray("carved_px_roughness.png", np.clip(0.68 + (1.0 - idx / 7.0) * 0.18 + seam * 0.14, 0.58, 0.93))
    save_gray("carved_px_ao.png", np.clip(1.0 - seam * 0.40 - bot_sh * 0.14, 0.50, 1.0))


def build_pixel_metals(sz: int = 128):
    """Antique forged church bronze-gold (capitals, armillary, trims) + hammered wrought iron (candelabras)."""
    c_pat, _ = periodic_cluster_field(sz, 83, cell_px=12, warp_px=1.6)
    c_ham, _ = periodic_cluster_field(sz, 89, cell_px=6, warp_px=0.8)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    # Clean vertical acanthus/fluted metal ribs + subtle hammered bronze-gold tarnish patina (no dashed dot rows!)
    flutes = 0.5 + 0.5 * np.cos(xx / float(sz) * 2.0 * np.pi * 6.0)
    sig_g = np.clip(0.46 * flutes + 0.34 * c_pat + 0.20 * c_ham, 0.0, 1.0)
    # Hue-shifted 6-stop antique tarnished champagne bronze-gold ramp (NO garish plastic yellow!)
    pal_gold = ["#231a1d", "#423225", "#6d5333", "#9b7a46", "#c8a360", "#ecd18f"]
    alb_g, idx_g = map_indexed_palette(sig_g, pal_gold, dither_amp=0.0, clean_passes=2)
    save_rgb("gold_px_albedo.png", alb_g)
    save_rgb("gold_px_normal.png", height_to_normal_wrap(sig_g, 2.1, 0.38))
    save_gray("gold_px_roughness.png", np.clip(0.64 - (idx_g / 5.0) * 0.34, 0.28, 0.68))
    save_gray("gold_px_metallic.png", np.clip(0.52 + (idx_g / 5.0) * 0.40, 0.48, 0.92))

    # Hammered dark blue-slate wrought iron
    sig_i = np.clip(0.50 * c_pat + 0.35 * c_ham + 0.15 * flutes, 0.0, 1.0)
    pal_iron = ["#13131c", "#1e1f2c", "#2d2e3e", "#414255", "#5c5d72"]
    alb_i, idx_i = map_indexed_palette(sig_i, pal_iron, dither_amp=0.0, clean_passes=2)
    save_rgb("iron_px_albedo.png", alb_i)
    save_rgb("iron_px_normal.png", height_to_normal_wrap(sig_i, 1.7, 0.38))
    save_gray("iron_px_roughness.png", np.clip(0.66 - (idx_i / 4.0) * 0.28, 0.34, 0.74))
    save_gray("iron_px_metallic.png", np.clip(0.66 + (idx_i / 4.0) * 0.24, 0.62, 0.90))


def build_banners_cloth_and_flora():
    """Hand-crafted crisp pixel-art sanctuary banner (03/02_detail), altar runner, 2 ivy curtains & violet iris flora!"""
    # 1. Tattered Royal-Violet Sanctuary Banner (96 x 224)
    bw, bh = 96, 224
    c_w, _ = periodic_cluster_field(224, 97, cell_px=12, warp_px=2.0)
    c_w = c_w[:bh, :bw]
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    u = xx / float(bw - 1)
    v = yy / float(bh - 1)
    drape = 0.5 + 0.5 * np.sin(u * np.pi * 5.0 + np.sin(v * np.pi * 2.0) * 0.55)
    sig = np.clip(0.32 + 0.44 * drape + 0.24 * c_w - v * 0.22, 0.0, 1.0)
    pal_ban = ["#1a1024", "#291837", "#3b234d", "#4f3063", "#67417a"]
    rgb, _ = map_indexed_palette(sig, pal_ban, dither_amp=0.03, clean_passes=1)
    # Tattered jagged Gothic swallowtail/pointed hem + small moth tear holes!
    hem = 0.69 + 0.26 * np.exp(-((u - 0.5) / 0.27) ** 2)
    hem += 0.055 * np.sin(u * np.pi * 13.0) + 0.035 * np.cos(u * np.pi * 23.0)
    alpha = (v < hem) & (u > 0.05) & (u < 0.95)
    for hx, hy, hr in [(0.24, 0.66, 0.032), (0.76, 0.62, 0.028), (0.62, 0.78, 0.025)]:
        alpha &= (((u - hx) ** 2 + ((v - hy) * 2.1) ** 2) > hr ** 2)
    # Antique gold pixel border, fringe & crisp Radiant Astral Eye emblem!
    in_b = ((u < 0.115) | (u > 0.885) | (v < 0.038) | ((hem - v) < 0.032)) & alpha
    inner_b = ((np.abs(u - 0.15) < 0.015) | (np.abs(u - 0.85) < 0.015)) & (v > 0.06) & (v < hem - 0.06) & alpha
    dx, dy = (u - 0.5), (v - 0.36) * 2.33
    rr = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    ring = np.abs(rr - 0.19) < 0.028
    rays = (rr > 0.19) & (rr < 0.36) & (np.abs(np.sin(ang * 4.0)) < 0.11)
    rays2 = (rr > 0.19) & (rr < 0.27) & (np.abs(np.sin(ang * 4.0 + np.pi * 0.5)) < 0.08)
    cross_v = (np.abs(dx) < 0.022) & (dy > -0.34) & (dy < 0.72)
    cross_h = (np.abs(dy) < 0.022) & (np.abs(dx) < 0.32)
    pupil = (dx * dx / (0.095 ** 2) + dy * dy / (0.062 ** 2)) < 1.0
    g_lo = np.array([0.56, 0.43, 0.23], dtype=np.float32)
    g_hi = np.array([0.86, 0.71, 0.40], dtype=np.float32)
    g_col = np.where(drape[:, :, None] > 0.52, g_hi, g_lo)
    gm = (in_b | inner_b | ring | rays | rays2 | cross_v | cross_h) & alpha
    rgb[gm] = g_col[gm]
    rgb[pupil & alpha] = np.array([0.09, 0.05, 0.14], dtype=np.float32)
    # 1px dark plum outline on tattered silhouette
    a_u8 = alpha.astype(np.uint8)
    edge = (cv2.dilate(a_u8, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) > 0) & (~alpha)
    rgb[edge] = np.array([0.07, 0.04, 0.10], dtype=np.float32)
    save_rgba("banner_px_albedo.png", rgb, (alpha | edge).astype(np.float32))

    # 2. Altar Draped Liturgical Runner (64 x 128)
    aw, ah = 64, 128
    yy, xx = np.mgrid[0:ah, 0:aw].astype(np.float32)
    u, v = xx / (aw - 1), yy / (ah - 1)
    fl = 0.5 + 0.5 * np.sin(u * np.pi * 4.0)
    ac_rgb, _ = map_indexed_palette(np.clip(0.35 + 0.45 * fl - v * 0.2, 0, 1), pal_ban, dither_amp=0.025, clean_passes=1)
    ac_a = v < (0.86 + 0.08 * np.exp(-((u - 0.5) / 0.3) ** 2) + 0.04 * np.sin(u * np.pi * 11.0))
    border = (u < 0.13) | (u > 0.87) | ((v > 0.77) & (v < 0.82))
    dx, dy = u - 0.5, (v - 0.48) * 2.0
    ac_cross = ((np.abs(dx) < 0.045) & (np.abs(dy) < 0.30)) | ((np.abs(dy) < 0.045) & (np.abs(dx) < 0.20))
    ac_rgb[(border | ac_cross) & ac_a] = np.array([0.78, 0.62, 0.34], dtype=np.float32)
    save_rgba("altar_cloth_px_albedo.png", ac_rgb, ac_a.astype(np.float32))

    # 3. Two Richly Shaded Pixel-Art Hanging Ivy Curtains (64 x 160)
    for variant, seed in [("a", 501), ("b", 502)]:
        iw, ih = 64, 160
        irgb = np.zeros((ih, iw, 3), dtype=np.float32)
        ia = np.zeros((ih, iw), dtype=np.uint8)
        rng = np.random.default_rng(seed)
        stems = [(14, 148, 4.8), (29, 126, 5.5), (43, 152, 4.4), (54, 96, 3.8)] if variant == "a" else [(11, 118, 5.0), (26, 154, 4.6), (40, 134, 5.2), (52, 112, 4.2)]
        pal_leaf = [
            np.array([0.11, 0.15, 0.10]),  # deep shadow olive
            np.array([0.18, 0.24, 0.14]),  # mid moss green
            np.array([0.29, 0.34, 0.18]),  # warm sage leaf
            np.array([0.48, 0.48, 0.24]),  # sunlit golden-olive tip!
        ]
        for sx, slen, amp in stems:
            for y in range(0, slen):
                x = int(round(sx + np.sin(y * 0.075 + sx * 0.4) * amp))
                if 0 <= x < iw:
                    irgb[y, x] = [0.14, 0.17, 0.11]; ia[y, x] = 255
                if y % 5 == 0 and y > 2:
                    side = -1 if ((y // 5) % 2 == 0) else 1
                    lx = x + side * int(rng.integers(2, 6))
                    ly = y + int(rng.integers(-1, 3))
                    sun_w = float(rng.random()) + (0.28 if (y > slen * 0.55) else 0.0)
                    ci = 3 if sun_w > 0.92 else (2 if sun_w > 0.55 else (1 if sun_w > 0.25 else 0))
                    rw, rh = int(rng.integers(2, 4)), int(rng.integers(2, 3))
                    # Dark shadow base + crisp top highlight pixel per ivy leaf cluster!
                    cv2.ellipse(irgb, (lx, ly + 1), (rw, rh), side * 24, 0, 360, pal_leaf[0].tolist(), -1)
                    cv2.ellipse(irgb, (lx, ly), (rw, rh), side * 24, 0, 360, pal_leaf[ci].tolist(), -1)
                    cv2.ellipse(ia, (lx, ly), (rw, rh), side * 24, 0, 360, 255, -1)
                    cv2.ellipse(ia, (lx, ly + 1), (rw, rh), side * 24, 0, 360, 255, -1)
        save_rgba(f"ivy_px_{variant}.png", irgb, ia.astype(np.float32) / 255.0)

    # 4. Sunlit Cathedral Grass & Tiny Violet Iris Wildflower Tufts (ref: 01/02_detail bottom-right!)
    for kind, seed in [("grass", 601), ("iris", 602)]:
        fw, fh = 48, 40
        frgb = np.zeros((fh, fw, 3), dtype=np.float32)
        fa = np.zeros((fh, fw), dtype=np.uint8)
        rng = np.random.default_rng(seed)
        for bx in range(5, 43, 3):
            bh_t = int(rng.integers(9, 25))
            lean = float(rng.uniform(-5.5, 5.5))
            for s in range(bh_t):
                t = s / float(max(1, bh_t - 1))
                gx = int(round(bx + lean * (t ** 1.35)))
                gy = fh - 1 - s
                if 0 <= gx < fw and 0 <= gy < fh:
                    col = np.array([0.13, 0.17, 0.11]) if t < 0.35 else (np.array([0.28, 0.34, 0.17]) if t < 0.72 else np.array([0.62, 0.56, 0.27]))
                    frgb[gy, gx] = col; fa[gy, gx] = 255
        if kind == "iris":
            # 3 delicate tiny pixel-art lavender/amber cathedral blossoms!
            for fx, fy, fc in [(14, 13, [0.72, 0.52, 0.86]), (25, 9, [0.80, 0.62, 0.92]), (35, 16, [0.90, 0.78, 0.44])]:
                for sy in range(fy + 2, fh):
                    frgb[sy, fx] = [0.20, 0.27, 0.15]; fa[sy, fx] = 255
                for ox, oy, mult in [(-2, 0, 0.8), (2, 0, 0.8), (0, -2, 1.05), (0, 1, 0.72), (-1, -1, 1.0), (1, -1, 1.0), (0, 0, 1.15)]:
                    frgb[fy + oy, fx + ox] = np.clip(np.array(fc) * mult, 0, 1); fa[fy + oy, fx + ox] = 255
                frgb[fy, fx] = [0.98, 0.86, 0.48] # tiny golden stamen pixel!
        save_rgba(f"flora_px_{kind}.png", frgb, fa.astype(np.float32) / 255.0)
    print("[px_pbr] banners, altar runner, ivy curtains & iris flora saved!")


def build_leaded_glass_set(left_src: str, center_src: str, right_src: str):
    """Process 3 newly generated crossbar-free medieval stained-glass lancets into crisp HD-2D
    leaded glass textures + organic per-shard mosaic maps + combined crisp triptych floor projector!
    Uses morphological closing + RETR_EXTERNAL filled contour so internal dark lead cames NEVER leak alpha!"""
    def one(src: str, out_alb: str, out_mos: str, tw: int, th: int, seed: int, subdivide_huge: bool = False):
        raw = np.array(Image.open(src).convert("RGB"), dtype=np.float32) / 255.0
        # Robust solid external lancet silhouette: bridge thin dark border lead lines with closing,
        # extract ONLY the single largest external contour, and fill it 100% solid!
        lum0 = raw.max(axis=2)
        lit_u8 = (lum0 > 0.10).astype(np.uint8) * 255
        k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))
        closed = cv2.morphologyEx(lit_u8, cv2.MORPH_CLOSE, k_close)
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        big_cnt = max(contours, key=cv2.contourArea)
        solid = np.zeros_like(lit_u8)
        cv2.drawContours(solid, [big_cnt], -1, 255, thickness=-1)
        # Tiny 2px erosion to shave any black JPEG outer halo cleanly off the stone frame edge
        solid = cv2.erode(solid, np.ones((3, 3), np.uint8), iterations=1)
        fg = solid > 127

        ys, xs = np.where(fg)
        y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
        crop = raw[y0:y1, x0:x1]
        cm = fg[y0:y1, x0:x1]

        # Measure exact pointed lancet half-width curve (0=sill bottom, 1=apex top) for Blender stone arch fitting!
        ch, cw = cm.shape
        curve_str = []
        for hf in (0.10, 0.40, 0.55, 0.62, 0.70, 0.78, 0.85, 0.91, 0.96, 0.99):
            ry = max(0, min(ch - 1, int(round((1.0 - hf) * (ch - 1)))))
            rx = np.where(cm[ry])[0]
            hw = ((rx.max() - rx.min()) / float(max(1, cw - 1))) if len(rx) > 0 else 0.0
            curve_str.append(f"{hf:.2f}:{hw:.2f}")

        # Crisp painterly pixel-art downscale via AREA + subtle crispness boost
        u8 = np.clip(crop * 255, 0, 255).astype(np.uint8)
        small = cv2.resize(u8, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        sb = cv2.GaussianBlur(small, (0, 0), 0.70)
        small = np.clip(small + (small - sb) * 0.25, 0.0, 1.0)
        alp = (cv2.resize(cm.astype(np.uint8) * 255, (tw, th), interpolation=cv2.INTER_LINEAR) > 96).astype(np.float32)

        # Harmonize luminous translucent pot-metal stained glass (lift dark blues slightly so never heavy black!)
        lum = 0.299 * small[:, :, 0] + 0.587 * small[:, :, 1] + 0.114 * small[:, :, 2]
        art_lead = (lum < 0.105) & (alp > 0.5)
        lifted = np.clip(np.power(np.maximum(small, 1e-4), 0.86) * 1.07, 0.0, 1.0)

        # Gentle artistic hue cohesion: preserve sapphire, amethyst-violet, golden amber & ruby distinctly!
        free_u8 = ((~art_lead) & (alp > 0.5)).astype(np.uint8)
        n_sh, sh_id, stats, _ = cv2.connectedComponentsWithStats(free_u8, connectivity=4)
        rng = np.random.default_rng(seed)

        # On Right window (which has larger open sky/ray panes), add CLEAN CONTINUOUS curved lead lines ONLY
        # across oversized plain background panes (> 0.9% of window area) — NO dashed hairlines!
        if subdivide_huge:
            big_m = np.zeros((th, tw), dtype=bool)
            for cid in range(1, n_sh):
                area = stats[cid, cv2.CC_STAT_AREA]
                if area > int(tw * th * 0.0085):
                    # Skip faces/skin/hoods by checking low chroma / mid-lower-right robe zone safely via hue/pos
                    m_c = (sh_id == cid)
                    mean_r = float(small[:, :, 0][m_c].mean())
                    mean_b = float(small[:, :, 2][m_c].mean())
                    mean_g = float(small[:, :, 1][m_c].mean())
                    is_blue_sky = (mean_b > mean_r * 1.15)
                    is_gold_ray = (mean_r > 0.62 and mean_g > 0.45 and mean_b < 0.45)
                    if is_blue_sky or is_gold_ray:
                        big_m |= m_c
            if big_m.any():
                _, v_edge = periodic_cluster_field(max(tw, th), seed + 41, cell_px=22, warp_px=3.2)
                v_edge = v_edge[:th, :tw] > 0.5
                # Keep full continuous curves cleanly clipped to the pane boundary!
                art_lead |= (v_edge & big_m)
                free_u8 = ((~art_lead) & (alp > 0.5)).astype(np.uint8)
                n_sh, sh_id = cv2.connectedComponents(free_u8, connectivity=4)

        sh_rand = rng.uniform(0.05, 0.95, size=max(2, n_sh)).astype(np.float32)
        sh_rand[0] = 0.5
        seed_map = sh_rand[sh_id]
        dist = cv2.distanceTransform(free_u8, cv2.DIST_L2, 3)
        bevel = np.clip(dist / 3.6, 0.0, 1.0)

        # Subtle authentic per-shard pot-metal hue & thickness variation (every glass piece feels hand-cut!)
        wc = (seed_map - 0.5) * 0.16
        tvar = np.dstack([1.0 + wc * 0.78, 1.0 + np.sin(seed_map * 11.0) * 0.045, 1.0 - wc * 0.74])
        bvar = (0.93 + 0.15 * ((seed_map * 4.13) % 1.0)) * (0.90 + 0.12 * bevel)
        final_rgb = np.clip(lifted * tvar * bvar[:, :, None], 0.0, 1.0)

        # Delicate thin dark pewter-lead cames (preserves luminous lightness — never harsh thick black!)
        lead_f = art_lead.astype(np.float32)
        pewter = np.array([0.045, 0.040, 0.065], dtype=np.float32)
        final_rgb = final_rgb * (1.0 - lead_f[:, :, None] * 0.84) + pewter * (lead_f[:, :, None] * 0.84)
        # Edge-pad color outside alpha mask so anisotropic/bilinear sampling never pulls black halo at arch rim!
        final_u8 = np.clip(final_rgb * 255.0, 0, 255).astype(np.uint8)
        dil = cv2.dilate(final_u8, np.ones((7, 7), np.uint8))
        out_rgb = np.where(alp[:, :, None] > 0.5, final_rgb, dil.astype(np.float32) / 255.0)

        save_rgba(out_alb, out_rgb, alp)
        save_rgb(out_mos, np.dstack([lead_f, seed_map, bevel]))
        print(f"[glass] {out_alb:24s} {tw}x{th} | shards={n_sh:,d} | fill={alp.mean():.3f} | src_ratio={cw/ch:.3f}")
        print(f"        arch: {' '.join(curve_str)}")
        return final_rgb, alp

    gl, al = one(left_src, "glass_left_albedo.png", "glass_left_mosaic.png", 256, 544, 701, subdivide_huge=False)
    gc, ac = one(center_src, "glass_center_albedo.png", "glass_center_mosaic.png", 360, 680, 702, subdivide_huge=False)
    gr, ar = one(right_src, "glass_right_albedo.png", "glass_right_mosaic.png", 256, 544, 703, subdivide_huge=True)

    # Crisp high-recognizability optical projection maps (un-blurred rich jewel colors; shader applies distance penumbra!)
    for tag, arr, alp in [("left", gl, al), ("center", gc, ac), ("right", gr, ar)]:
        l = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])[:, :, None]
        sat = np.clip(l + (arr - l) * 1.45, 0.0, 1.0) * np.array([1.12, 1.02, 1.10], dtype=np.float32)
        sat = np.clip(np.power(np.maximum(sat, 1e-4), 0.82), 0.0, 1.0) * alp[:, :, None]
        proj = cv2.GaussianBlur(sat, (0, 0), 1.35)
        save_rgb(f"glass_{tag}_proj.png", proj)

    # Combined 512x512 SpotLight3D cookie (for subtle volumetric air coloration & real shadow-casting light)
    sq = np.zeros((512, 512, 3), dtype=np.float32)
    for arr, alp, cx, wf, hf in [(gl, al, 0.20, 0.22, 0.58), (gc, ac, 0.50, 0.34, 0.78), (gr, ar, 0.80, 0.22, 0.58)]:
        w, h = int(512 * wf), int(512 * hf)
        ox, oy = int(512 * cx - w * 0.5), int(460 - h)
        ra = cv2.resize(arr, (w, h), interpolation=cv2.INTER_AREA)
        rm = cv2.resize(alp, (w, h), interpolation=cv2.INTER_AREA)[:, :, None]
        sq[oy:oy + h, ox:ox + w] = ra * rm
    sq = cv2.GaussianBlur(sq, (0, 0), 6.0)
    save_rgb("glass_triptych_cookie.png", sq)
    print("[glass] ALL 3 MEDIEVAL LEADED STAINED-GLASS MAPS & PROJECTORS READY!")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--left", default="")
    ap.add_argument("--center", default="")
    ap.add_argument("--right", default="")
    ap.add_argument("--glass-only", action="store_true")
    args = ap.parse_args()

    if not args.glass_only:
        build_wall_ashlar(256)
        build_pier_monolithic(256)
        build_floor_flagstones(256)
        build_carved_dressing_stone(256)
        build_pixel_metals(128)
        build_banners_cloth_and_flora()
        print(f"[px_pbr] TRUE PIXEL-ART ARCHITECTURAL PBR BANK READY (64 px/m) -> {OUT_DIR}")

    if args.left and args.center and args.right:
        build_leaded_glass_set(args.left, args.center, args.right)


if __name__ == "__main__":
    main()
