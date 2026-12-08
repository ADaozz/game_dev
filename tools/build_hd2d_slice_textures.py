"""Synthesize quiet, monumental, reference-matched HD-2D Pixel-Art PBR Textures
strictly calibrated to design/assets/03/01_scene.png & 03/02_detail.png!

Major fix vs Pass 1:
  - NO busy small dark-grouted castle bricks!
  - Uses 1.0 UV = 4.00 world meters (2x larger repeat period -> zero visible tiling across a 28m nave!):
      d32  : 128 x 128 px / 4.0 m  (32 px/m)
      d64  : 256 x 256 px / 4.0 m  (64 px/m — Octopath Traveler II sweet spot)
      d128 : 512 x 512 px / 4.0 m  (128 px/m — Hi-Bit dense detail)
  - Four distinct architectural material languages:
      1. wall_d{N}  : Monumental quiet dressed limestone / plaster-ashlar (large 1.3x2.0m blocks,
                      soft whisper-low-contrast mortar, smoky dusky-slate-taupe matching 03/01_scene!)
      2. pier_d{N}  : SMOOTH MONOLITHIC cut limestone column drums (matching 03/02_detail top-mid!
                      silky vertical mineral streaks, subtle wear & sparse horizontal drum joints — ZERO bricks!)
      3. floor_d{N} : Broad 1.3m worn sanctuary flagstones (matching 03/02_detail bottom-right!
                      smooth foot-polished dark slate w/ generous damp gloss reflections for glass projection!)
      4. gold_d{N}  : Muted antique champagne-gold & tarnished plum-bronze (NO garish bright yellow!)
  - All 3 canonical leaded stained-glass lancets (left worshipers, center Astral Eye God, right acolytes)
    + soft triptych light projector cookie + pixel-art tattered violet-gold banner + hanging ivy sprig!
"""
import os
import cv2
import numpy as np
from PIL import Image

CC0_STONE = r"d:\GameDev\cathedral-demo\tools\.local\cc0_pbr\castle_wall_varriation"
CC0_METAL = r"d:\GameDev\cathedral-demo\tools\.local\cc0_pbr\rusty_metal_02"
CC0_LINEN = r"d:\GameDev\cathedral-demo\tools\.local\cc0_pbr\rough_linen"
ART_DIR = r"C:\Users\Administrator\.gemini\antigravity\brain\6db6a46f-08ee-44ef-92b6-608cf491fed7"
GLASS_LEFT = os.path.join(ART_DIR, "stained_glass_left_raw_v2_1796550875010.jpg")
GLASS_CENTER = os.path.join(ART_DIR, "stained_glass_center_raw_1796550850143.jpg")
GLASS_RIGHT = os.path.join(ART_DIR, "stained_glass_right_raw_1796550857533.jpg")

OUT_DIR = r"d:\GameDev\cathedral-demo\godot\assets\textures\hd2d_slice"
os.makedirs(OUT_DIR, exist_ok=True)

BAYER_4 = (np.array([
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
], dtype=np.float32) / 16.0) - 0.5


def save_u8(name: str, a01: np.ndarray):
    Image.fromarray(np.clip(a01 * 255.0, 0, 255).astype(np.uint8)).save(os.path.join(OUT_DIR, name))


def load_gray(folder: str, fname: str, sz: int) -> np.ndarray:
    im = Image.open(os.path.join(folder, fname)).convert("L").resize((sz, sz), Image.LANCZOS)
    return np.array(im, dtype=np.float32) / 255.0


def wrap_blur(arr: np.ndarray, sigma: float) -> np.ndarray:
    pad = max(2, int(np.ceil(sigma * 3.0)))
    p = np.pad(arr.astype(np.float32), pad, mode="wrap")
    b = cv2.GaussianBlur(p, (0, 0), sigma)
    return b[pad:-pad, pad:-pad]


def periodic_fbm(sz: int, seed: int, octaves=((2, 0.45), (4, 0.30), (8, 0.16), (16, 0.09))) -> np.ndarray:
    """Clean seamless tileable multi-octave value noise (zero hard box seams!)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((sz, sz), dtype=np.float32)
    for freq, w in octaves:
        f = max(2, min(sz // 2, freq))
        grid = rng.random((f, f), dtype=np.float32)
        gp = np.pad(grid, 1, mode="wrap")
        up = cv2.resize(gp, (sz + 2 * max(1, sz // f), sz + 2 * max(1, sz // f)), interpolation=cv2.INTER_CUBIC)
        m = max(1, sz // f)
        acc += up[m:m + sz, m:m + sz] * w
    acc = (acc - acc.min()) / max(acc.max() - acc.min(), 1e-5)
    return acc


def height_to_normal_seamless(h01: np.ndarray, strength: float = 2.4) -> np.ndarray:
    hp = np.pad(h01.astype(np.float32), 1, mode="wrap")
    gx = (hp[1:-1, 2:] - hp[1:-1, :-2]) * 0.5 * strength
    gy = (hp[:-2, 1:-1] - hp[2:, 1:-1]) * 0.5 * strength
    nx, ny, nz = -gx, -gy, np.ones_like(gx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.clip(np.dstack([nx / ln, ny / ln, nz / ln]) * 0.5 + 0.5, 0.0, 1.0)


def palette_quantize(val01: np.ndarray, ramp_rgb: list, hue_mod=None, levels: int = 12, dither: float = 0.018) -> np.ndarray:
    h, w = val01.shape
    bayer = np.tile(BAYER_4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    vq = np.clip(val01 + bayer * dither, 0.0, 1.0)
    vq = np.round(vq * (levels - 1)) / float(levels - 1)
    pts = np.linspace(0.0, 1.0, len(ramp_rgb), dtype=np.float32)
    ra = np.array(ramp_rgb, dtype=np.float32)
    out = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        out[:, :, c] = np.interp(vq, pts, ra[:, c])
    if hue_mod is not None:
        out = np.clip(out * hue_mod, 0.0, 1.0)
    return out


def make_subtle_masonry(sz: int, rows: int, cols: int, seed: int, seam_px: float, val_var: float = 0.065):
    """Build large, dignified, low-contrast dressed cathedral ashlar / flagstone seams."""
    rng = np.random.default_rng(seed)
    h_map = np.full((sz, sz), 0.78, dtype=np.float32)
    seam = np.zeros((sz, sz), dtype=np.float32)
    b_val = np.zeros((sz, sz), dtype=np.float32)
    b_warm = np.zeros((sz, sz), dtype=np.float32)
    bevel_lip = np.zeros((sz, sz), dtype=np.float32)

    row_h = sz / float(rows)
    y_edges = [0.0] + [r * row_h + rng.uniform(-0.08, 0.08) * row_h for r in range(1, rows)] + [float(sz)]
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) + 0.5
    ax = xx / sz * 2.0 * np.pi
    ay = yy / sz * 2.0 * np.pi
    wy = (np.sin(ax * 3.0 + seed) * 0.32 + np.cos(ax * 7.0 + seed) * 0.16) * (sz / 256.0)
    wx = (np.sin(ay * 3.0 + seed * 2) * 0.32 + np.cos(ay * 6.0 + seed) * 0.16) * (sz / 256.0)
    yr = (yy + wy) % sz
    xr = (xx + wx) % sz

    for r in range(rows):
        y0, y1 = y_edges[r], y_edges[r + 1]
        in_r = (yr >= y0) & (yr < y1)
        col_w = sz / float(cols)
        off = ((r % 2) * 0.5 + (r % 3) * 0.14) * col_w
        xs = sorted([(off + c * col_w + rng.uniform(-0.14, 0.14) * col_w) % sz for c in range(cols)])
        for c in range(cols):
            x0, x1 = xs[c], xs[(c + 1) % cols]
            if x1 > x0:
                in_c = (xr >= x0) & (xr < x1)
                dx0, dx1 = xr - x0, x1 - xr
            else:
                in_c = (xr >= x0) | (xr < x1)
                dx0 = np.where(xr >= x0, xr - x0, xr + (sz - x0))
                dx1 = np.where(xr < x1, x1 - xr, (sz - xr) + x1)
            m = in_r & in_c
            if not m.any():
                continue
            dy0, dy1 = yr - y0, y1 - yr
            de = np.minimum(np.minimum(dx0, dx1), np.minimum(dy0, dy1))
            bv = float(rng.uniform(-val_var, val_var))
            bw = float(rng.uniform(-1.0, 1.0))
            bev = np.clip((de - seam_px * 0.38) / max(seam_px * 1.4, 0.7), 0.0, 1.0)
            bev = bev * bev * (3.0 - 2.0 * bev)
            sm_m = 1.0 - np.clip(de / max(seam_px * 0.72, 0.55), 0.0, 1.0)
            lip = ((dy0 > seam_px * 0.5) & (dy0 < seam_px * 2.1)).astype(np.float32) * 0.045
            lip -= ((dy1 > seam_px * 0.4) & (dy1 < seam_px * 1.6)).astype(np.float32) * 0.040
            h_map[m] = 0.28 + 0.58 * bev[m] + bv * 0.25
            seam[m] = sm_m[m]
            b_val[m] = bv
            b_warm[m] = bw
            bevel_lip[m] = lip[m]
    return h_map, seam, b_val, b_warm, bevel_lip


def build_quiet_wall_set(sz: int, tag: str, scan_g: np.ndarray, scan_r: np.ndarray):
    """Monumental QUIET dressed cathedral limestone wall matching 03/01_scene.png!
    NO noisy small brick grid — large 1.0x1.3m calm dusky-slate-mauve weathered ashlar slabs."""
    seam_px = max(0.75, sz / 170.0)
    h_blk, seam, b_val, b_warm, lip = make_subtle_masonry(sz, rows=4, cols=3, seed=101, seam_px=seam_px, val_var=0.055)
    # Soft atmospheric vertical water/age staining (matches painterly Gothic stone plaster!)
    fbm_m = periodic_fbm(sz, 11, ((2, 0.50), (4, 0.32), (8, 0.18)))
    streaks = wrap_blur(periodic_fbm(sz, 19, ((8, 0.6), (16, 0.4))), max(1.0, sz / 128.0))
    # Elongate streaks vertically
    st_v = cv2.resize(streaks[::4, :], (sz, sz), interpolation=cv2.INTER_CUBIC)
    # Gentle CC0 surface limestone tooth (heavily smoothed so it NEVER looks noisy/gritty!)
    g_lo = wrap_blur(scan_g, max(1.2, sz / 56.0))
    micro = np.clip((scan_g - g_lo) * 0.85, -0.09, 0.09)

    # Whisper-soft seam attenuation (0.14 instead of 0.46 -> quiet cathedral masonry!)
    lum = np.clip(0.54 + b_val + (fbm_m - 0.5) * 0.28 + (st_v - 0.5) * 0.12 + micro + lip - seam * 0.16, 0.0, 1.0)

    # Directly calibrated to 03/01_scene.png neutral-smoky limestone base (slightly warm-slate so lighting shapes purple/gold!)
    wall_ramp = [
        [0.18, 0.165, 0.21],
        [0.24, 0.220, 0.27],
        [0.31, 0.282, 0.34],
        [0.39, 0.355, 0.41],
        [0.48, 0.440, 0.49],
    ]
    tw = (b_warm * 0.5 + 0.5)[:, :, None]
    hmod = np.array([0.96, 0.96, 1.03]) * (1.0 - tw) + np.array([1.04, 1.01, 0.96]) * tw
    alb = palette_quantize(lum, wall_ramp, hmod, levels=14, dither=0.015)
    alb *= (1.0 - seam[:, :, None] * 0.24)  # gentle mortar line, ZERO heavy black brick grid!

    h_tot = np.clip(h_blk * 0.65 + fbm_m * 0.22 + micro * 0.45 + 0.12, 0.0, 1.0)
    nrm = height_to_normal_seamless(h_tot, strength=1.55)
    rgh = np.clip(0.78 + (1.0 - lum) * 0.14 + (scan_r - 0.5) * 0.08 + seam * 0.08, 0.72, 0.96)
    save_u8(f"wall_{tag}_albedo.png", alb)
    save_u8(f"wall_{tag}_normal.png", nrm)
    save_u8(f"wall_{tag}_roughness.png", rgh)


def build_smooth_pier_set(sz: int, tag: str, scan_g: np.ndarray, scan_r: np.ndarray):
    """MONOLITHIC SMOOTH CUT LIMESTONE COLUMN DRUMS matching 03/02_detail.png top-middle!
    Silky velvety cylindrical stone with vertical aging patina, tiny chips & ONLY 2 fine horizontal drum seams!"""
    fbm_m = periodic_fbm(sz, 31, ((2, 0.50), (4, 0.30), (8, 0.20)))
    rng = np.random.default_rng(37)
    # Soft vertical mineral patina bands along the shaft
    v_band = rng.random((4, max(8, sz // 8))).astype(np.float32)
    v_band = cv2.resize(np.pad(v_band, 1, mode="wrap"), (sz + 16, sz + 16), interpolation=cv2.INTER_CUBIC)[8:8 + sz, 8:8 + sz]
    g_lo = wrap_blur(scan_g, max(1.2, sz / 64.0))
    micro = np.clip((scan_g - g_lo) * 0.72, -0.08, 0.08)

    # Just 2 whisper-fine horizontal stone drum joints across 4.0m (1 joint every 2.0m — authentic Gothic drums!)
    yy = np.arange(sz, dtype=np.float32)[:, None]
    d_joint = np.minimum(np.abs((yy % (sz * 0.5))), (sz * 0.5) - np.abs((yy % (sz * 0.5))))
    j_w = max(0.7, sz / 210.0)
    joint = (1.0 - np.clip(d_joint / j_w, 0.0, 1.0)) * np.ones((1, sz), dtype=np.float32)

    # Sparse subtle pale weathered limestone flecks/chips (matching 03/02_detail column closeup!)
    chips = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(max(12, sz // 10)):
        cx, cy = int(rng.integers(0, sz)), int(rng.integers(0, sz))
        rw, rh = int(rng.integers(1, max(2, sz // 90))), int(rng.integers(1, max(3, sz // 70)))
        cv2.ellipse(chips, (cx, cy), (rw, rh), float(rng.uniform(0, 180)), 0, 360, float(rng.uniform(-0.18, 0.22)), -1)
    chips = wrap_blur(chips, 0.5)

    lum = np.clip(0.56 + (fbm_m - 0.5) * 0.22 + (v_band - 0.5) * 0.14 + micro + chips - joint * 0.18, 0.0, 1.0)
    pier_ramp = [
        [0.22, 0.20, 0.25],
        [0.30, 0.275, 0.33],
        [0.40, 0.365, 0.425],
        [0.51, 0.470, 0.525],
        [0.63, 0.585, 0.625],
    ]
    alb = palette_quantize(lum, pier_ramp, levels=15, dither=0.014)
    alb *= (1.0 - joint[:, :, None] * 0.28)
    h_tot = np.clip(0.68 + (fbm_m - 0.5) * 0.16 + micro * 0.40 + chips * 0.35 - joint * 0.32, 0.0, 1.0)
    nrm = height_to_normal_seamless(h_tot, strength=1.35)
    # Slightly smoother honed satin limestone (0.58..0.82) so warm champagne sun glides softly down the shafts!
    rgh = np.clip(0.62 + (1.0 - lum) * 0.18 + (scan_r - 0.5) * 0.08 + joint * 0.22, 0.50, 0.90)
    save_u8(f"trim_{tag}_albedo.png", alb)
    save_u8(f"trim_{tag}_normal.png", nrm)
    save_u8(f"trim_{tag}_roughness.png", rgh)


def build_broad_flagstone_floor_set(sz: int, tag: str, scan_g: np.ndarray, scan_r: np.ndarray):
    """BROAD WORN DAMP SANCTUARY FLAGSTONES (1.33m slabs) matching 03/02_detail.png bottom-right!
    Smooth foot-polished slate with damp mirror-like reflection patches catching jewel stained glass!"""
    seam_px = max(0.95, sz / 128.0)
    h_blk, seam, b_val, b_warm, lip = make_subtle_masonry(sz, rows=3, cols=3, seed=303, seam_px=seam_px, val_var=0.075)
    fbm_m = periodic_fbm(sz, 53, ((2, 0.52), (4, 0.30), (8, 0.18)))
    puddle = periodic_fbm(sz, 71, ((2, 0.65), (4, 0.35)))
    wet = np.clip((puddle - 0.34) * 2.2, 0.0, 1.0) * (1.0 - seam)
    g_lo = wrap_blur(scan_g, max(1.2, sz / 60.0))
    micro = np.clip((scan_g - g_lo) * 0.78, -0.09, 0.09)

    lum = np.clip(0.52 + b_val + (fbm_m - 0.5) * 0.24 + micro + lip * 1.1 - seam * 0.26 - wet * 0.08, 0.0, 1.0)
    floor_ramp = [
        [0.17, 0.155, 0.205],
        [0.24, 0.220, 0.280],
        [0.32, 0.295, 0.360],
        [0.42, 0.388, 0.450],
        [0.52, 0.485, 0.540],
    ]
    tw = (b_warm * 0.5 + 0.5)[:, :, None]
    hmod = np.array([0.95, 0.96, 1.05]) * (1.0 - tw) + np.array([1.05, 1.01, 0.96]) * tw
    alb = palette_quantize(lum, floor_ramp, hmod, levels=14, dither=0.016)
    alb *= (1.0 - seam[:, :, None] * 0.42)

    h_tot = np.clip(h_blk * 0.72 + micro * (1.0 - wet * 0.65) * 0.35 + fbm_m * 0.12, 0.0, 1.0)
    nrm = height_to_normal_seamless(h_tot, strength=2.0)
    # Foot-worn satin stone (0.42..0.72) dropping smoothly to damp glossy stone (0.16..0.28) in puddle patches!
    rgh = np.clip(0.46 + (1.0 - lum) * 0.24 + (scan_r - 0.5) * 0.08, 0.36, 0.76)
    rgh = rgh * (1.0 - wet * 0.68) + 0.16 * (wet * 0.68)
    rgh = np.clip(rgh * (1.0 - seam) + 0.94 * seam, 0.14, 0.96)
    save_u8(f"floor_{tag}_albedo.png", alb)
    save_u8(f"floor_{tag}_normal.png", nrm)
    save_u8(f"floor_{tag}_roughness.png", rgh)


def build_antique_gold_set(sz: int, tag: str):
    """Muted antique champagne-gold & dark tarnished plum-bronze matching 03/02_detail.png capital!"""
    mg = load_gray(CC0_METAL, "rusty_metal_02_Diffuse.jpg", sz)
    mg = (mg - mg.min()) / max(mg.max() - mg.min(), 1e-4)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) / float(sz)
    veins = 0.5 + 0.5 * np.sin(xx * 2.0 * np.pi * 6.0 + np.sin(yy * 2.0 * np.pi * 2.0) * 0.4)
    sig = np.clip(0.55 * mg + 0.45 * veins, 0.0, 1.0)
    # Muted desaturated aged gothic gold-bronze (NO bright cartoony yellow!)
    gold_ramp = [
        [0.14, 0.11, 0.11],
        [0.27, 0.21, 0.16],
        [0.44, 0.35, 0.23],
        [0.63, 0.51, 0.33],
        [0.80, 0.68, 0.46],
    ]
    alb = palette_quantize(sig, gold_ramp, levels=10, dither=0.020)
    nrm = height_to_normal_seamless(sig, strength=1.9)
    rgh = np.clip(0.66 - sig * 0.36, 0.26, 0.74)
    met = np.clip(0.45 + sig * 0.46, 0.38, 0.91)
    save_u8(f"gold_{tag}_albedo.png", alb)
    save_u8(f"gold_{tag}_normal.png", nrm)
    save_u8(f"gold_{tag}_roughness.png", rgh)
    save_u8(f"gold_{tag}_metallic.png", met)


def build_leaded_glass_mosaic_map(rgb01: np.ndarray, mask01: np.ndarray, seed: int, n_cells: int = 520) -> np.ndarray:
    """Synthesize authentic irregular hand-cut medieval stained-glass tesserae mosaic map:
      - Respects painted dark lead lines & figure contours via luminance/color-weighted Voronoi seeds!
      - R : organic dark hand-soldered lead came (铅条) seam mask [0=glass, 1=lead]
      - G : per-shard independent random seed [0..1] (for subtle per-piece hue & thickness shift!)
      - B : distance from lead came edge [0=edge bevel, 1=shard center] (thick edge pigment depth!)
    """
    h, w = rgb01.shape[:2]
    rng = np.random.default_rng(seed)

    # Detect existing dark lead lines painted in the artwork
    lum = 0.299 * rgb01[:, :, 0] + 0.587 * rgb01[:, :, 1] + 0.114 * rgb01[:, :, 2]
    art_lead = (lum < 0.14) & (mask01 > 0.5)

    # Connected-component label existing enclosed glass panes FIRST!
    free_u8 = ((~art_lead) & (mask01 > 0.5)).astype(np.uint8)
    num_cc, cc_labels, stats, _ = cv2.connectedComponentsWithStats(free_u8, connectivity=4)

    # Subdivide ONLY overly large flat panes using organic jittered Voronoi glass shards
    # (so small face/hand/eye/halo shards keep 100% of their religious painting integrity!)
    grid_n = int(np.sqrt(n_cells))
    sx = np.linspace(0, w, max(6, int(grid_n * (w / float(h)) ** 0.5)) + 1)
    sy = np.linspace(0, h, max(10, int(grid_n * (h / float(w)) ** 0.5)) + 1)
    pts_x, pts_y = [], []
    for iy in range(len(sy) - 1):
        for ix in range(len(sx) - 1):
            pts_x.append(rng.uniform(sx[ix] + 1, sx[ix + 1] - 1))
            pts_y.append(rng.uniform(sy[iy] + 1, sy[iy + 1] - 1))
    pts_x = np.array(pts_x, dtype=np.float32)
    pts_y = np.array(pts_y, dtype=np.float32)

    # Gentle organic domain warp so shard splits curve like hand-scored cathedral glass (NOT rigid straight polygons!)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wx = xx + np.sin(yy * 0.11 + seed) * 2.2 + np.cos(xx * 0.08) * 1.4
    wy = yy + np.cos(xx * 0.11 + seed * 1.7) * 2.2 + np.sin(yy * 0.07) * 1.4

    # Nearest-seed Voronoi via fast chunked evaluation
    best_d = np.full((h, w), 1e12, dtype=np.float32)
    best_id = np.zeros((h, w), dtype=np.int32)
    for k in range(len(pts_x)):
        d2 = (wx - pts_x[k]) ** 2 + (wy - pts_y[k]) ** 2
        upd = d2 < best_d
        best_d[upd] = d2[upd]
        best_id[upd] = k + 1

    # Detect thin 1px Voronoi split boundaries ONLY inside huge connected panes (area > 0.18% of window)
    big_pane = np.zeros((h, w), dtype=bool)
    area_thresh = max(42, int(h * w * 0.0016))
    for cid in range(1, num_cc):
        if stats[cid, cv2.CC_STAT_AREA] > area_thresh:
            big_pane |= (cc_labels == cid)
    # Protect delicate faces / golden eye highlight slightly (higher local gradient -> already fine pieces!)
    gx = cv2.Sobel(lum, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(lum, cv2.CV_32F, 0, 1, ksize=3)
    grad = np.sqrt(gx * gx + gy * gy)
    low_detail_big = big_pane & (cv2.GaussianBlur(grad, (5, 5), 1.2) < 0.24)

    vor_edge = np.zeros((h, w), dtype=bool)
    vor_edge[:-1, :] |= (best_id[:-1, :] != best_id[1:, :])
    vor_edge[:, :-1] |= (best_id[:, :-1] != best_id[:, 1:])
    extra_lead = vor_edge & low_detail_big

    # Final combined glass shard IDs & organic lead-came map!
    all_lead = (art_lead | extra_lead) & (mask01 > 0.5)
    shard_free = ((~all_lead) & (mask01 > 0.5)).astype(np.uint8)
    n_sh, sh_id = cv2.connectedComponents(shard_free, connectivity=4)

    # Assign independent deterministic random seed [0..1] to EVERY hand-cut irregular glass shard!
    sh_rand = rng.uniform(0.05, 0.95, size=max(2, n_sh)).astype(np.float32)
    sh_rand[0] = 0.5
    seed_map = sh_rand[sh_id]

    # Distance from nearest dark lead came (creates authentic thicker edge glass shading & bevel!)
    dist = cv2.distanceTransform(shard_free, cv2.DIST_L2, 3)
    edge_bevel = np.clip(dist / 4.2, 0.0, 1.0)

    lead_f = cv2.GaussianBlur(all_lead.astype(np.float32), (3, 3), 0.35)
    lead_f = np.clip(np.maximum(all_lead.astype(np.float32) * 0.95, lead_f * 0.65), 0.0, 1.0)
    return np.dstack([lead_f, seed_map, edge_bevel])


def remove_straight_industrial_bars(rgb01: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Detect & cleanly inpaint rigid full-width straight black modern steel crossbars
    while preserving 100% of curved/irregular traditional lead cames and dark outlines!"""
    h, w = rgb01.shape[:2]
    lum = 0.299 * rgb01[:, :, 0] + 0.587 * rgb01[:, :, 1] + 0.114 * rgb01[:, :, 2]
    dark = (lum < 0.135) & mask
    bar_mask = np.zeros((h, w), dtype=np.uint8)
    # Full-width horizontal straight dark bars (> 52% of interior row width is dark)
    for y in range(int(h * 0.08), int(h * 0.94)):
        rw = int(mask[y].sum())
        if rw > 40 and (dark[y].sum() / float(rw)) > 0.52:
            bar_mask[max(0, y - 5):min(h, y + 6), :] = 255
    # Long straight vertical dark center bar in lower 68% of window (> 48% dark)
    for x in range(int(w * 0.44), int(w * 0.56)):
        col_dark = dark[int(h * 0.34):int(h * 0.95), x]
        if len(col_dark) > 40 and (col_dark.mean() > 0.48):
            bar_mask[int(h * 0.34):int(h * 0.95), max(0, x - 5):min(w, x + 6)] = 255
    bar_mask &= (mask.astype(np.uint8) * 255)
    if bar_mask.any():
        k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        bar_mask = cv2.dilate(bar_mask, k3, iterations=1) & (mask.astype(np.uint8) * 255)
        u8 = np.clip(rgb01 * 255, 0, 255).astype(np.uint8)
        return cv2.inpaint(u8, bar_mask, 8, cv2.INPAINT_TELEA).astype(np.float32) / 255.0
    return rgb01


def process_one_lancet(src_path: str, out_name: str, mosaic_name: str, tw: int, th: int, seed: int):
    raw = np.array(Image.open(src_path).convert("RGB"), dtype=np.float32) / 255.0
    mask = raw.mean(axis=2) > 14.0 / 255.0
    ys, xs = np.where(mask)
    crop = raw[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cm = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    ratio = crop.shape[1] / float(crop.shape[0])

    # Remove rigid straight industrial metal crossbars so ONLY organic leaded glass pieces remain!
    crop = remove_straight_industrial_bars(crop, cm)

    u8 = np.clip(crop * 255, 0, 255).astype(np.uint8)
    paint = cv2.bilateralFilter(u8, 5, 22, 5)
    small = cv2.resize(paint, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    sb = cv2.GaussianBlur(small, (0, 0), 0.85)
    small = np.clip(small + (small - sb) * 0.32, 0.0, 1.0)

    # Shift blue toward luminous royal amethyst-violet & warm glowing amber-gold halos (ref: 03/01_scene!)
    r, g, b = small[:, :, 0], small[:, :, 1], small[:, :, 2]
    is_blue = np.clip((b - r) * 1.4, 0.0, 1.0)
    r = np.clip(r + is_blue * 0.24, 0.0, 1.0)
    g = np.clip(g + is_blue * 0.05, 0.0, 1.0)
    is_gold = np.clip((r - b) * 1.15, 0.0, 1.0) * np.clip((g - b) * 1.15, 0.0, 1.0)
    r = np.clip(r + is_gold * 0.18, 0.0, 1.0)
    g = np.clip(g + is_gold * 0.11, 0.0, 1.0)
    warmed = np.clip(np.power(np.maximum(np.dstack([r, g, b]), 1e-4), 0.90), 0.0, 1.0)

    alpha_f = (cv2.resize(cm.astype(np.uint8) * 255, (tw, th), interpolation=cv2.INTER_LINEAR) > 96).astype(np.float32)
    mosaic = build_leaded_glass_mosaic_map(warmed, alpha_f, seed=seed, n_cells=580)
    lead_m = mosaic[:, :, 0]
    sh_seed = mosaic[:, :, 1]
    bevel = mosaic[:, :, 2]

    # Bake genuine per-shard subtle independent hue/temperature & glass-thickness variation!
    warm_cool = (sh_seed - 0.5) * 0.26
    tint_var = np.dstack([
        1.0 + warm_cool * 0.95,
        1.0 + np.sin(sh_seed * 12.5) * 0.08,
        1.0 - warm_cool * 0.88,
    ])
    thick_var = (0.88 + 0.30 * ((sh_seed * 3.71) % 1.0)) * (0.84 + 0.22 * bevel)
    glass_var = np.clip(warmed * tint_var * thick_var[:, :, None], 0.0, 1.0)

    bayer = np.tile(BAYER_4, (th // 4 + 1, tw // 4 + 1))[:th, :tw, None]
    q = np.round(np.clip(glass_var + bayer * 0.012, 0.0, 1.0) * 32.0) / 32.0
    # Crisp dark hand-soldered lead cames (铅条) between every irregular glass piece without darkening jewel glow!
    rgb_out = q * (1.0 - lead_m[:, :, None] * 0.78)

    Image.fromarray(np.dstack([np.clip(rgb_out * 255, 0, 255).astype(np.uint8), (alpha_f * 255).astype(np.uint8)]), mode="RGBA").save(
        os.path.join(OUT_DIR, out_name)
    )
    save_u8(mosaic_name, mosaic)
    print(f"[tex] {out_name:26s} {tw}x{th} + organic leaded glass mosaic ({mosaic_name}, ratio={ratio:.3f})")
    return rgb_out, alpha_f


def build_banner_and_foliage():
    """Crisp pixel-art tattered dusty-violet Astral Eye sanctuary banner (03/02_detail bottom-mid!)
    + delicate dark olive-gold hanging ivy sprig + sparse floor grass tuft."""
    # 1. Tattered Violet-Gold Banner (96 x 192 RGBA)
    bw, bh = 96, 192
    lin = periodic_fbm(192, 91, ((4, 0.5), (12, 0.3), (24, 0.2)))[:bh, :bw]
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    u = xx / float(bw - 1)
    v = yy / float(bh - 1)
    # Vertical drape folds
    folds = 0.5 + 0.5 * np.sin(u * np.pi * 5.0 + 0.6 * np.sin(v * np.pi * 2.0))
    sig = np.clip(0.32 + 0.42 * folds + 0.26 * lin - v * 0.18, 0.0, 1.0)
    b_ramp = [
        [0.14, 0.08, 0.16],
        [0.24, 0.14, 0.26],
        [0.34, 0.21, 0.36],
        [0.44, 0.28, 0.45],
    ]
    rgb = palette_quantize(sig, b_ramp, levels=8, dither=0.025)

    # Pointed tattered Gothic bottom hem alpha (matching 03/02_detail.png!)
    hem = 0.72 + 0.24 * np.exp(-((u - 0.5) / 0.28) ** 2)
    hem += 0.055 * np.sin(u * np.pi * 11.0) + 0.035 * np.cos(u * np.pi * 19.0)
    alpha = (v < hem) & (u > 0.05) & (u < 0.95)
    # Gold ornate border & fringe trim
    in_border = ((u < 0.11) | (u > 0.89) | (v < 0.045) | ((hem - v) < 0.035)) & alpha
    # Iconic golden Radiant Eye / Cross emblem centered at (0.5, 0.38)
    dx, dy = (u - 0.5) * 1.0, (v - 0.38) * 2.0
    rr = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    is_ring = (np.abs(rr - 0.19) < 0.026)
    is_rays = (rr > 0.19) & (rr < 0.34) & (np.abs(np.sin(ang * 4.0)) < 0.12)
    is_cross_v = (np.abs(dx) < 0.024) & (dy > -0.28) & (dy < 0.58)
    is_cross_h = (np.abs(dy) < 0.024) & (np.abs(dx) < 0.30)
    is_pupil = (dx * dx / (0.095 ** 2) + dy * dy / (0.065 ** 2)) < 1.0
    gold_col = np.array([0.78, 0.62, 0.32], dtype=np.float32) * (0.80 + 0.25 * folds[:, :, None])
    gold_m = (in_border | is_ring | is_rays | is_cross_v | is_cross_h) & alpha
    rgb[gold_m] = gold_col[gold_m]
    rgb[is_pupil & alpha] = np.array([0.09, 0.05, 0.12], dtype=np.float32)
    Image.fromarray(np.dstack([np.clip(rgb * 255, 0, 255).astype(np.uint8), (alpha.astype(np.uint8) * 255)]), mode="RGBA").save(
        os.path.join(OUT_DIR, "banner_heretical_albedo.png")
    )

    # 2. Delicate pixel-art hanging ivy vine sprig (64 x 128 RGBA)
    iw, ih = 64, 128
    iv_rgb = np.zeros((ih, iw, 3), dtype=np.float32)
    iv_a = np.zeros((ih, iw), dtype=np.uint8)
    rng = np.random.default_rng(404)
    for stem_x, length, amp in [(18, 118, 5.0), (34, 102, 6.0), (48, 86, 4.5)]:
        for y in range(2, length):
            x = int(round(stem_x + np.sin(y * 0.09 + stem_x) * amp))
            if 0 <= x < iw:
                iv_rgb[y, x] = [0.22, 0.24, 0.14]
                iv_a[y, x] = 255
            if y % 6 == 0:
                side = -1 if ((y // 6) % 2 == 0) else 1
                lx = x + side * int(rng.integers(2, 6))
                ly = y + int(rng.integers(-1, 3))
                rad = int(rng.integers(2, 4))
                c_leaf = [0.34, 0.35, 0.18] if rng.random() < 0.35 else [0.18, 0.22, 0.12] # subtle warm sunlit tips!
                cv2.ellipse(iv_rgb, (lx, ly), (rad, max(1, rad - 1)), float(side * 28), 0, 360, c_leaf, -1)
                cv2.ellipse(iv_a, (lx, ly), (rad, max(1, rad - 1)), float(side * 28), 0, 360, 255, -1)
    Image.fromarray(np.dstack([np.clip(iv_rgb * 255, 0, 255).astype(np.uint8), iv_a]), mode="RGBA").save(
        os.path.join(OUT_DIR, "ivy_vine_albedo.png")
    )

    # 3. Sparse golden sunlit stone-crack grass tuft (48 x 32 RGBA)
    gw, gh = 48, 32
    gr_rgb = np.zeros((gh, gw, 3), dtype=np.float32)
    gr_a = np.zeros((gh, gw), dtype=np.uint8)
    for bx in range(5, 43, 3):
        bh_t = int(rng.integers(7, 22))
        lean = float(rng.uniform(-6.0, 6.0))
        for s in range(bh_t):
            t = s / float(max(1, bh_t - 1))
            gx = int(round(bx + lean * (t ** 1.4)))
            gy = gh - 1 - s
            if 0 <= gx < gw and 0 <= gy < gh:
                col = np.array([0.16, 0.19, 0.11]) * (1.0 - t) + np.array([0.62, 0.56, 0.28]) * t
                gr_rgb[gy, gx] = col
                gr_a[gy, gx] = 255
    Image.fromarray(np.dstack([np.clip(gr_rgb * 255, 0, 255).astype(np.uint8), gr_a]), mode="RGBA").save(
        os.path.join(OUT_DIR, "grass_tuft_albedo.png")
    )
    print("[tex] banner_heretical_albedo + ivy_vine_albedo + grass_tuft_albedo saved!")


def main():
    # 1.0 UV = 4.00 m -> 128px=32px/m, 256px=64px/m, 512px=128px/m (zero repeat tiling!)
    for ppm, sz in [(32, 128), (64, 256), (128, 512)]:
        tag = f"d{ppm}"
        sg = load_gray(CC0_STONE, "castle_wall_varriation_Diffuse.jpg", sz)
        sr = load_gray(CC0_STONE, "castle_wall_varriation_Rough.jpg", sz)
        build_quiet_wall_set(sz, tag, sg, sr)
        build_smooth_pier_set(sz, tag, sg, sr)
        build_broad_flagstone_floor_set(sz, tag, sg, sr)
        build_antique_gold_set(sz, tag)
        print(f"[tex] Built reference-matched {ppm} px/m pack ({sz}x{sz} per 4.0m world tile)")

    gl, al = process_one_lancet(GLASS_LEFT, "glass_left_albedo.png", "glass_left_mosaic.png", 224, 480, seed=701)
    gc, ac = process_one_lancet(GLASS_CENTER, "glass_center_albedo.png", "glass_center_mosaic.png", 320, 600, seed=702)
    gr, ar = process_one_lancet(GLASS_RIGHT, "glass_right_albedo.png", "glass_right_mosaic.png", 224, 480, seed=703)

    # Combined triptych optical floor/projector cookie (768 x 512, matching exact X spacing of the 3 lancets!)
    pw, ph = 768, 512
    trip = np.zeros((ph, pw, 3), dtype=np.float32)
    def place(arr, alp, cx_f, w_f, h_f, y_bot_f):
        w = int(pw * w_f); h = int(ph * h_f)
        ox = int(pw * cx_f - w * 0.5); oy = int(ph * y_bot_f - h)
        ra = cv2.resize(arr, (w, h), interpolation=cv2.INTER_AREA)
        rm = cv2.resize(alp, (w, h), interpolation=cv2.INTER_AREA)[:, :, None]
        # Rich luminous jewel balance (warm amber-gold eye + royal amethyst violet + cobalt)
        l = (0.3 * ra[:, :, 0] + 0.59 * ra[:, :, 1] + 0.11 * ra[:, :, 2])[:, :, None]
        sat = np.clip(l + (ra - l) * 1.42, 0.0, 1.0) * np.array([1.18, 0.98, 1.06], dtype=np.float32)
        trip[oy:oy + h, ox:ox + w] = np.clip(sat, 0.0, 1.0) * rm

    place(gl, al, 0.18, 0.21, 0.66, 0.94)
    place(gc, ac, 0.50, 0.34, 0.88, 0.94)
    place(gr, ar, 0.82, 0.21, 0.66, 0.94)
    # Soft natural atmospheric glass diffusion
    t_sharp = cv2.GaussianBlur(trip, (0, 0), 2.5)
    t_soft = cv2.GaussianBlur(trip, (0, 0), 11.0)
    t_out = np.clip(t_sharp * 0.72 + t_soft * 0.44, 0.0, 1.0)
    save_u8("stained_glass_triptych_proj.png", t_out)
    # Also save 512x512 square SpotLight cookie version
    sq = np.zeros((512, 512, 3), dtype=np.float32)
    sq_r = cv2.resize(t_out, (460, 320), interpolation=cv2.INTER_AREA)
    sq[96:416, 26:486] = sq_r
    save_u8("stained_glass_projector.png", sq)

    build_banner_and_foliage()
    print(f"[tex] ALL GRAND SANCTUARY PBR MAPS READY -> {OUT_DIR}")


if __name__ == "__main__":
    main()
