"""Generate the complete HD-2D pixel-art PBR texture library for The Heretical Sanctuary.

Run with system Python (has numpy + Pillow):
    D:/python/python.exe tools/generate_textures.py
"""
import math
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = r"D:/GameDev/cathedral-demo"
TEX_DIR = os.path.join(ROOT, "godot", "assets", "textures")
REF_DIR = os.path.join(ROOT, "references", "concept-art")
BRAIN_DIR = r"C:/Users/Administrator/.gemini/antigravity/brain/6db6a46f-08ee-44ef-92b6-608cf491fed7"

RAW_GLASS_SOURCES = {
    "center": os.path.join(BRAIN_DIR, "stained_glass_center_raw_1796550850143.jpg"),
    "left": os.path.join(BRAIN_DIR, "stained_glass_left_raw_v2_1796550875010.jpg"),
    "right": os.path.join(BRAIN_DIR, "stained_glass_right_raw_1796550857533.jpg"),
}

os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(REF_DIR, exist_ok=True)


def save_rgb(arr, name):
    arr8 = np.clip(arr, 0, 255).astype(np.uint8)
    path = os.path.join(TEX_DIR, name)
    Image.fromarray(arr8, mode="RGB").save(path)
    print(f"[tex] wrote {name} ({arr8.shape[1]}x{arr8.shape[0]})")


def save_rgba(arr, name):
    arr8 = np.clip(arr, 0, 255).astype(np.uint8)
    path = os.path.join(TEX_DIR, name)
    Image.fromarray(arr8, mode="RGBA").save(path)
    print(f"[tex] wrote {name} ({arr8.shape[1]}x{arr8.shape[0]} RGBA)")


def save_gray(arr, name):
    arr8 = np.clip(arr, 0, 255).astype(np.uint8)
    path = os.path.join(TEX_DIR, name)
    Image.fromarray(arr8, mode="L").save(path)
    print(f"[tex] wrote {name} ({arr8.shape[1]}x{arr8.shape[0]} L)")


def height_to_normal(h, strength=2.6):
    """Compute tileable tangent-space normal map from float heightfield [0..1]."""
    gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    nx = -gx
    ny = -gy  # Godot OpenGL-style normal map (+Y up -> -gy or +gy; OpenGL standard is +Y up, image Y down so +gy raises top)
    ny = gy
    nz = np.ones_like(h)
    length = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    nx /= length
    ny /= length
    nz /= length
    out = np.zeros((h.shape[0], h.shape[1], 3), dtype=np.float32)
    out[..., 0] = (nx * 0.5 + 0.5) * 255.0
    out[..., 1] = (ny * 0.5 + 0.5) * 255.0
    out[..., 2] = (nz * 0.5 + 0.5) * 255.0
    return out


def value_noise_2d(h, w, cell, seed=0):
    """Tileable bilinear value noise for subtle stone grain."""
    rng = np.random.default_rng(seed)
    gh = max(1, h // cell)
    gw = max(1, w // cell)
    grid = rng.random((gh, gw), dtype=np.float32)
    ys = np.arange(h, dtype=np.float32) / cell
    xs = np.arange(w, dtype=np.float32) / cell
    y0 = np.floor(ys).astype(int) % gh
    x0 = np.floor(xs).astype(int) % gw
    y1 = (y0 + 1) % gh
    x1 = (x0 + 1) % gw
    fy = (ys - np.floor(ys))[:, None]
    fx = (xs - np.floor(xs))[None, :]
    fy = fy * fy * (3.0 - 2.0 * fy)
    fx = fx * fx * (3.0 - 2.0 * fx)
    v00 = grid[y0[:, None], x0[None, :]]
    v10 = grid[y0[:, None], x1[None, :]]
    v01 = grid[y1[:, None], x0[None, :]]
    v11 = grid[y1[:, None], x1[None, :]]
    return (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy


def fbm_tile(h, w, seed=1):
    n = np.zeros((h, w), dtype=np.float32)
    amp = 0.5
    for idx, cell in enumerate([32, 16, 8, 4, 2]):
        if cell <= min(h, w):
            n += value_noise_2d(h, w, cell, seed + idx * 17) * amp
            amp *= 0.5
    return (n - n.min()) / (n.max() - n.min() + 1e-8)


def quantize_palette_shift(img_rgb, levels=10):
    """Subtle pixel-art luminance quantization while keeping cool-shadow / warm-highlight harmony."""
    return np.round(img_rgb / (255.0 / levels)) * (255.0 / levels)


def build_ashlar_wall():
    """256x256 non-repetitive medieval Gothic ashlar limestone masonry (8m x 8m @ 32px/m)."""
    H = W = 256
    rng = np.random.default_rng(109)
    # Varied medieval Gothic ashlar course heights (sums strictly to 256)
    course_heights = [20, 14, 18, 16, 22, 14, 18, 16, 20, 14, 18, 16, 18, 16, 16]
    albedo = np.zeros((H, W, 3), dtype=np.float32)
    height = np.ones((H, W), dtype=np.float32) * 0.74
    rough = np.ones((H, W), dtype=np.float32) * 0.86

    grain = fbm_tile(H, W, seed=11)
    micro = value_noise_2d(H, W, 2, seed=29)
    damp = fbm_tile(H, W, seed=77)
    vein = fbm_tile(H, W, seed=151)

    # Subtle finely-dressed cathedral limestone mortar (NOT harsh black dungeon bricks!)
    mortar_col = np.array([48.0, 44.0, 58.0], dtype=np.float32)

    y = 0
    for row_idx, ch in enumerate(course_heights):
        # Generate varied dressed limestone block lengths summing strictly to 256
        widths = []
        rem = W
        while rem > 52:
            bw = int(rng.integers(26, 52))
            widths.append(bw)
            rem -= bw
        widths.append(rem)
        x = int((row_idx * 37 + rng.integers(0, 19)) % W)
        for bw in widths:
            tone = rng.uniform(-0.10, 0.10)
            warmth = rng.uniform(-0.05, 0.05)
            base_r = 92.0 + tone * 38.0 + warmth * 24.0
            base_g = 87.0 + tone * 36.0 + warmth * 12.0
            base_b = 108.0 + tone * 40.0 - warmth * 14.0
            for dy in range(ch):
                py = (y + dy) % H
                for dx in range(bw):
                    px = (x + dx) % W
                    is_mortar = (dy == 0 or dx == 0)
                    if is_mortar:
                        albedo[py, px] = mortar_col + grain[py, px] * 12.0
                        height[py, px] = 0.34 + micro[py, px] * 0.06
                        rough[py, px] = 0.94
                        continue

                    bevel = 0.0
                    h_val = 0.74 + (grain[py, px] - 0.5) * 0.16 + (micro[py, px] - 0.5) * 0.07
                    if dy == 1:
                        bevel += 7.0
                        h_val -= 0.04
                    elif dy == ch - 1:
                        bevel -= 8.0
                        h_val -= 0.07
                    if dx == 1:
                        bevel += 4.5
                        h_val -= 0.03
                    elif dx == bw - 1:
                        bevel -= 5.5
                        h_val -= 0.06

                    sed = (vein[py, (px // 2) % W] - 0.5) * 14.0
                    g_shift = (grain[py, px] - 0.5) * 16.0 + (micro[py, px] - 0.5) * 6.0 + sed
                    r = base_r + bevel * 1.05 + g_shift
                    g = base_g + bevel * 1.0 + g_shift * 0.96
                    b = base_b + bevel * 0.94 + g_shift * 1.05

                    if damp[py, px] > 0.68:
                        d_amt = (damp[py, px] - 0.68) / 0.32
                        r = r * (1 - d_amt * 0.20) + 46 * (d_amt * 0.20)
                        g = g * (1 - d_amt * 0.16) + 54 * (d_amt * 0.16)
                        b = b * (1 - d_amt * 0.20) + 60 * (d_amt * 0.20)
                        rough[py, px] = 0.80 - d_amt * 0.12
                    else:
                        rough[py, px] = 0.84 + (grain[py, px] - 0.5) * 0.10

                    albedo[py, px] = (r, g, b)
                    height[py, px] = h_val
            x = (x + bw) % W
        y += ch

    # Delicate fine limestone weathering fissures
    for _ in range(7):
        cx, cy = int(rng.integers(0, W)), int(rng.integers(0, H))
        dx_dir = rng.choice([-1, 1])
        for _ in range(int(rng.integers(9, 22))):
            albedo[cy % H, cx % W] *= 0.64
            height[cy % H, cx % W] = 0.36
            rough[cy % H, cx % W] = 0.95
            cy += 1
            if rng.random() < 0.48:
                cx += dx_dir

    albedo = quantize_palette_shift(albedo, levels=28)
    save_rgb(albedo, "stone_wall_albedo.png")
    save_rgb(height_to_normal(height, 2.1), "stone_wall_normal.png")
    save_gray(rough * 255.0, "stone_wall_roughness.png")


def build_flagstone_floor():
    """256x256 aged Gothic cathedral limestone flagstones (8m x 8m @ 32px/m) with rich wear."""
    H = W = 256
    rng = np.random.default_rng(209)
    albedo = np.zeros((H, W, 3), dtype=np.float32)
    height = np.ones((H, W), dtype=np.float32) * 0.76
    rough = np.ones((H, W), dtype=np.float32) * 0.64

    grain = fbm_tile(H, W, seed=41)
    micro = value_noise_2d(H, W, 2, seed=53)
    wear = fbm_tile(H, W, seed=88)

    # 8 rows of large staggered Gothic cathedral flagstones (varied slab widths!)
    row_h = 32
    for gy in range(8):
        widths = [32, 40, 28, 36, 32, 28, 36, 24]
        rng.shuffle(widths)
        x = (gy % 2) * 16 + int(rng.integers(0, 12))
        for gx_i, bw in enumerate(widths):
            tone = rng.uniform(-0.12, 0.12)
            warm = rng.uniform(-0.05, 0.05)
            is_slate_inlay = ((gx_i + gy) % 5 == 0)
            dark_s = -11.0 if is_slate_inlay else 0.0
            base = np.array([
                88.0 + tone * 42.0 + warm * 24.0 + dark_s,
                84.0 + tone * 38.0 + warm * 12.0 + dark_s,
                104.0 + tone * 44.0 - warm * 14.0 + dark_s * 0.8,
            ], dtype=np.float32)
            base_rough = rng.uniform(0.42, 0.64)
            for dy in range(row_h):
                py = (gy * row_h + dy) % H
                for dx in range(bw):
                    px = (x + dx) % W
                    grout = (dy == 0 or dx == 0 or (dy == row_h - 1 and grain[py, px] > 0.72))
                    if grout:
                        moss_f = 1.0 if wear[py, px] > 0.72 else 0.0
                        albedo[py, px] = np.array([24, 23, 33]) * (1 - moss_f * 0.42) + np.array([48, 60, 44]) * (moss_f * 0.42)
                        height[py, px] = 0.08
                        rough[py, px] = 0.96
                        continue

                    edge_d = min(dy, row_h - 1 - dy, dx, bw - 1 - dx)
                    bevel = 0.0
                    h_val = 0.78 + (grain[py, px] - 0.5) * 0.15 + (micro[py, px] - 0.5) * 0.06
                    if dy == 1 or dx == 1:
                        bevel = 11.0
                        h_val -= 0.06
                    elif dy == row_h - 1 or dx == bw - 1:
                        bevel = -12.0
                        h_val -= 0.09

                    g_shift = (grain[py, px] - 0.5) * 18.0 + (micro[py, px] - 0.5) * 7.0
                    col = base + bevel + g_shift
                    center_smooth = np.clip((edge_d - 3.0) / 10.0, 0.0, 1.0)
                    r_val = base_rough - center_smooth * 0.15 + (grain[py, px] - 0.5) * 0.15
                    if wear[py, px] > 0.66:
                        r_val -= 0.10
                        col *= 0.94

                    albedo[py, px] = col
                    height[py, px] = h_val
                    rough[py, px] = np.clip(r_val, 0.30, 0.94)
            x = (x + bw) % W

    for _ in range(12):
        cx, cy = int(rng.integers(0, W)), int(rng.integers(0, H))
        vx = rng.choice([-1, 0, 1])
        vy = 1 if vx == 0 else rng.choice([-1, 1])
        for _ in range(int(rng.integers(9, 22))):
            albedo[cy % H, cx % W] *= 0.44
            height[cy % H, cx % W] = 0.14
            rough[cy % H, cx % W] = 0.95
            cx += vx if rng.random() < 0.7 else 0
            cy += vy if rng.random() < 0.7 else 0

    albedo = quantize_palette_shift(albedo, levels=26)
    save_rgb(albedo, "stone_floor_albedo.png")
    save_rgb(height_to_normal(height, 3.0), "stone_floor_normal.png")
    save_gray(rough * 255.0, "stone_floor_roughness.png")


def build_pillar_stone():
    """256x256 dressed architectural Gothic pier limestone with fine drum joints and subtle chiseling."""
    H = W = 256
    rng = np.random.default_rng(309)
    albedo = np.zeros((H, W, 3), dtype=np.float32)
    height = np.ones((H, W), dtype=np.float32) * 0.76
    rough = np.ones((H, W), dtype=np.float32) * 0.78
    grain = fbm_tile(H, W, seed=61)
    micro = value_noise_2d(H, W, 2, seed=67)

    drum_heights = [40, 32, 44, 36, 40, 32, 32]
    y = 0
    for ch in drum_heights:
        tone = rng.uniform(-0.09, 0.10)
        base = np.array([86.0 + tone * 38.0, 81.0 + tone * 36.0, 102.0 + tone * 42.0], dtype=np.float32)
        for dy in range(ch):
            py = (y + dy) % H
            for px in range(W):
                flute = math.cos((px % 32) / 32.0 * math.pi * 2.0) * 0.06
                if dy == 0:
                    albedo[py, px] = np.array([28, 24, 36])
                    height[py, px] = 0.14
                    rough[py, px] = 0.95
                    continue
                bevel = 10.0 if dy == 1 else (-11.0 if dy == ch - 1 else 0.0)
                col = base + bevel + flute * 30.0 + (grain[py, px] - 0.5) * 18.0 + (micro[py, px] - 0.5) * 7.0
                albedo[py, px] = col
                height[py, px] = 0.76 + flute + (grain[py, px] - 0.5) * 0.12
                rough[py, px] = np.clip(0.76 + (grain[py, px] - 0.5) * 0.16, 0.56, 0.94)
        y += ch

    albedo = quantize_palette_shift(albedo, levels=24)
    save_rgb(albedo, "stone_pillar_albedo.png")
    save_rgb(height_to_normal(height, 2.8), "stone_pillar_normal.png")
    save_gray(rough * 255.0, "stone_pillar_roughness.png")


def build_altar_carved_stone():
    """128x128 carved Gothic altar stone with pointed trefoil arcading & antique gold accents."""
    H = W = 128
    grain = fbm_tile(H, W, seed=91)
    albedo = np.zeros((H, W, 3), dtype=np.float32)
    height = np.ones((H, W), dtype=np.float32) * 0.62
    rough = np.ones((H, W), dtype=np.float32) * 0.78

    for py in range(H):
        for px in range(W):
            base = np.array([92.0, 86.0, 106.0]) + (grain[py, px] - 0.5) * 18.0
            h_v = 0.62 + (grain[py, px] - 0.5) * 0.08
            r_v = 0.78
            # Top & bottom cornice bands with gold inlay strip
            if py < 14 or py >= H - 14:
                h_v = 0.88
                base += 14.0
                if py in (5, 6, H - 6, H - 7):
                    base = np.array([186.0, 150.0, 78.0]) + (grain[py, px] - 0.5) * 20.0
                    h_v = 0.94
                    r_v = 0.38
                elif py in (13, H - 14):
                    base *= 0.45
                    h_v = 0.25
            else:
                # Repeating 32px Gothic pointed-arch blind niches
                lx = (px % 32) - 16.0
                ly = (py - 14.0) / (H - 28.0)  # 0 top .. 1 bottom
                # Pointed arch curve
                arch_r = math.sqrt((abs(lx) + 6.0) ** 2 + ((ly - 0.40) * 38.0) ** 2)
                in_recess = (abs(lx) < 10.5 and ly > 0.38 and ly < 0.92) or (ly <= 0.38 and arch_r < 16.5)
                on_rib = (abs(abs(lx) - 11.5) < 2.2 and ly >= 0.36) or (ly <= 0.38 and abs(arch_r - 17.5) < 2.2)
                if on_rib:
                    base += 18.0
                    h_v = 0.86
                elif in_recess:
                    base *= 0.62
                    h_v = 0.28
                    # Subtle golden eye/star sigil inside center of niche
                    dx = lx
                    dy = (ly - 0.56) * 60.0
                    dist_sig = math.sqrt(dx * dx + dy * dy)
                    if abs(dist_sig - 5.2) < 1.1 or (abs(dx) < 1.0 and abs(dy) < 9.5) or (abs(dy) < 1.0 and abs(dx) < 7.5):
                        base = np.array([194.0, 158.0, 84.0])
                        h_v = 0.68
                        r_v = 0.36
            albedo[py, px] = base
            height[py, px] = h_v
            rough[py, px] = r_v

    albedo = quantize_palette_shift(albedo, levels=22)
    save_rgb(albedo, "altar_stone_albedo.png")
    save_rgb(height_to_normal(height, 3.4), "altar_stone_normal.png")
    save_gray(rough * 255.0, "altar_stone_roughness.png")


def build_antique_gold():
    """64x64 hammered antique bronze/gold with engraved filigree bands."""
    H = W = 64
    grain = fbm_tile(H, W, seed=131)
    micro = value_noise_2d(H, W, 2, seed=137)
    albedo = np.zeros((H, W, 3), dtype=np.float32)
    height = np.ones((H, W), dtype=np.float32) * 0.6
    rough = np.ones((H, W), dtype=np.float32) * 0.36

    for py in range(H):
        for px in range(W):
            ridge = 0.14 * math.sin(py / 64.0 * math.pi * 8.0) + 0.08 * math.cos(px / 64.0 * math.pi * 8.0)
            g = (grain[py, px] - 0.5) * 0.25 + (micro[py, px] - 0.5) * 0.12
            v = np.clip(0.55 + ridge + g, 0.18, 0.95)
            # Antique tarnished gold ramp
            r = 88.0 + v * 145.0
            gg = 68.0 + v * 116.0
            b = 34.0 + v * 58.0
            albedo[py, px] = (r, gg, b)
            height[py, px] = 0.5 + ridge + g * 0.5
            rough[py, px] = np.clip(0.46 - v * 0.22 + (grain[py, px] - 0.5) * 0.14, 0.22, 0.62)

    albedo = quantize_palette_shift(albedo, levels=18)
    save_rgb(albedo, "antique_gold_albedo.png")
    save_rgb(height_to_normal(height, 2.2), "antique_gold_normal.png")
    save_gray(rough * 255.0, "antique_gold_roughness.png")


def build_banner():
    """64x192 RGBA tattered royal-violet cathedral banner with golden radiant-eye emblem."""
    W, H = 64, 192
    grain = fbm_tile(H, W, seed=173)
    rgba = np.zeros((H, W, 4), dtype=np.float32)
    height = np.ones((H, W), dtype=np.float32) * 0.5
    rough = np.ones((H, W), dtype=np.float32) * 0.86

    # Tattered V-notch swallowtail bottom edge
    rng = np.random.default_rng(404)
    fray_noise = [int(rng.integers(-5, 6)) for _ in range(W)]

    cx, cy = W * 0.5, H * 0.40
    for py in range(H):
        for px in range(W):
            # Bottom swallowtail / pointed Gothic banner shape with weathered tatters
            dx_n = abs(px - cx) / (W * 0.5)
            bottom_limit = H - 26 + (1.0 - dx_n) * 22 + fray_noise[px]
            if py > bottom_limit:
                continue
            # Side weave margin
            if px < 2 or px >= W - 2:
                continue

            # Subtle vertical drapery folds + woven cloth texture
            fold = math.sin(px * 0.34) * 11.0 + math.cos(px * 0.16 + py * 0.03) * 6.0
            weave = ((px + py) % 2) * 4.0 - 2.0
            # Royal violet ecclesiastical cloth
            r = 72.0 + fold + weave + (grain[py, px] - 0.5) * 18.0
            g = 38.0 + fold * 0.6 + weave + (grain[py, px] - 0.5) * 12.0
            b = 98.0 + fold * 1.15 + weave + (grain[py, px] - 0.5) * 20.0
            h_v = 0.52 + fold * 0.015 + weave * 0.01

            # Golden embroidered border
            on_border = (px in (5, 6, W - 6, W - 7)) or (py in (6, 7)) or (abs(py - (bottom_limit - 5)) < 1.8)
            # Heretical Eye + Sunburst Cross Emblem
            ex = px - cx
            ey = py - cy
            er = math.sqrt(ex * ex + ey * ey)
            in_ring = abs(er - 13.0) < 1.5
            in_eye_outer = (abs(ey) < 5.5 * math.cos(min(1.5, abs(ex) / 9.5))) and abs(ex) < 9.5
            in_eye_rim = in_eye_outer and (abs(abs(ey) - 5.2 * math.cos(min(1.5, abs(ex) / 9.5))) < 1.4)
            in_pupil = (ex * ex / 7.5 + ey * ey / 14.0) < 1.0
            # Vertical & horizontal cross + diagonal rays
            on_cross = (abs(ex) < 1.3 and -28 < ey < 48) or (abs(ey) < 1.3 and abs(ex) < 22)
            on_diag = (abs(abs(ex) - abs(ey)) < 1.2 and 12 < er < 20)

            if on_border or in_ring or in_eye_rim or on_cross or on_diag:
                r, g, b = 204.0 + fold * 0.8, 164.0 + fold * 0.6, 82.0 + fold * 0.3
                h_v = 0.78
                rough[py, px] = 0.45
            if in_eye_outer and not in_eye_rim:
                if in_pupil:
                    r, g, b = 18.0, 12.0, 26.0
                else:
                    r, g, b = 166.0, 118.0, 62.0

            # Weathering darken near frayed hem
            hem_d = bottom_limit - py
            if hem_d < 10:
                fade = hem_d / 10.0
                r *= (0.55 + 0.45 * fade)
                g *= (0.55 + 0.45 * fade)
                b *= (0.55 + 0.45 * fade)

            rgba[py, px] = (r, g, b, 255.0)
            height[py, px] = h_v

    rgba[..., :3] = quantize_palette_shift(rgba[..., :3], levels=18)
    save_rgba(rgba, "banner_heretical_albedo.png")
    save_rgb(height_to_normal(height, 2.0), "banner_heretical_normal.png")
    save_gray(rough * 255.0, "banner_heretical_roughness.png")


def build_altar_cloth():
    """64x64 woven deep purple-crimson liturgical altar cloth with gold trim."""
    H = W = 64
    grain = fbm_tile(H, W, seed=211)
    albedo = np.zeros((H, W, 3), dtype=np.float32)
    height = np.ones((H, W), dtype=np.float32) * 0.5
    for py in range(H):
        for px in range(W):
            weave = ((px + py) % 2) * 5.0 - 2.5
            fold = math.sin(px * 0.4) * 9.0
            col = np.array([78.0, 34.0, 88.0]) + fold + weave + (grain[py, px] - 0.5) * 14.0
            h_v = 0.5 + fold * 0.02 + weave * 0.01
            if py > H - 10 and py < H - 4:
                col = np.array([196.0, 158.0, 78.0]) + fold * 0.6
                h_v = 0.78
            albedo[py, px] = col
            height[py, px] = h_v
    albedo = quantize_palette_shift(albedo, levels=16)
    save_rgb(albedo, "altar_cloth_albedo.png")
    save_rgb(height_to_normal(height, 2.0), "altar_cloth_normal.png")


def build_grass_tuft():
    """64x64 RGBA subtle desaturated Gothic moss & cathedral floor weeds."""
    W, H = 64, 64
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(505)

    blades = [
        (32, 63, 18, 28, -5),
        (30, 63, 12, 36, -3),
        (34, 63, 46, 26, 5),
        (36, 63, 52, 38, 4),
        (28, 63, 24, 18, -2),
        (35, 63, 39, 15, 2),
        (26, 63, 15, 44, -4),
        (39, 63, 49, 46, 3),
        (31, 63, 31, 22, 0),
        (24, 63, 9, 50, -3),
        (41, 63, 56, 51, 3),
        (29, 63, 20, 32, -2),
        (37, 63, 43, 31, 2),
    ]
    for x0, y0, x1, y1, curve in blades:
        steps = 28
        for i in range(steps):
            t = i / float(steps - 1)
            bx = x0 * (1 - t) + x1 * t + math.sin(t * math.pi) * curve
            by = y0 * (1 - t) + y1 * t
            # Muted olive/sage -> warm pale withered tip
            r = int(52 + t * 76)
            g = int(62 + t * 74)
            b = int(44 + t * 40)
            rad = 1 if t < 0.55 else 0
            draw.rectangle([int(bx) - rad, int(by), int(bx) + rad, int(by) + 1], fill=(r, g, b, 255))

    # Tiny desaturated pale stone-flower buds (2-3 subtle warm specks)
    for fx, fy in [(24, 18), (39, 15), (46, 26)]:
        draw.rectangle([fx - 1, fy - 1, fx + 1, fy], fill=(182, 168, 126, 255))

    path = os.path.join(TEX_DIR, "foliage_grass_albedo.png")
    img.save(path)
    print(f"[tex] wrote foliage_grass_albedo.png ({W}x{H} RGBA)")


def build_candle_flame_sheet():
    """128x32 RGBA 8-frame pixel-art flickering candle flame flipbook."""
    frames = 8
    fw, fh = 16, 32
    sheet = np.zeros((fh, fw * frames, 4), dtype=np.float32)
    for f in range(frames):
        phase = f / float(frames) * math.pi * 2.0
        sway = math.sin(phase) * 1.4
        stretch = 1.0 + 0.14 * math.cos(phase * 2.0)
        for y in range(fh):
            for x in range(fw):
                # Bottom-center of flame around (8, 28)
                ny = (27.0 - y) / (19.0 * stretch)  # 0 at wick .. 1 at tip
                if ny < -0.15 or ny > 1.05:
                    continue
                center_x = 7.5 + sway * (max(0.0, ny) ** 1.3)
                # Teardrop width profile
                width = 4.6 * math.sin(max(0.0, min(1.0, ny)) * math.pi) ** 0.72 * (1.0 - ny * 0.35)
                dx = abs(x - center_x)
                d = dx / (width + 0.01)
                if d < 1.0 and ny >= 0.0:
                    core = max(0.0, 1.0 - math.sqrt((dx / 2.2) ** 2 + ((ny - 0.28) / 0.34) ** 2))
                    if core > 0.35:
                        col = np.array([255, 248, 215, 255], dtype=np.float32)
                    elif d < 0.62:
                        col = np.array([255, 198, 86, 245], dtype=np.float32)
                    else:
                        col = np.array([235, 118, 42, 210], dtype=np.float32)
                    sheet[y, f * fw + x] = col
    save_rgba(sheet, "candle_flame_sheet.png")


def lancet_arch_mask(h, w, spring_ratio=0.58):
    """Exact mathematical Gothic equilateral pointed-arch mask matching our Blender lancet geometry.
    spring_ratio: fraction of height from bottom where the pointed arch springs (0.58 = bottom 58% straight).
    """
    ys = np.linspace(1.0, 0.0, h)[:, None]  # 1 at top, 0 at bottom
    xs = np.linspace(-1.0, 1.0, w)[None, :]  # -1 left .. +1 right
    # Above spring_ratio (i.e. y > spring_ratio): pointed arch formed by two circular arcs
    # Arc radius R chosen so arcs pass through (±1, spring_ratio) and (0, 1.0)
    arch_h = 1.0 - spring_ratio
    # Circle center at (cx, spring_ratio) for right side (x >= 0): (x - cx)^2 + (y - s)^2 = R^2
    # Passing through (1, s) => R = 1 - cx; passing through (0, 1) => cx^2 + arch_h^2 = (1 - cx)^2
    # => arch_h^2 = 1 - 2*cx => cx = (1 - arch_h^2) / 2
    cx = (1.0 - arch_h * arch_h) * 0.5
    R = 1.0 - cx
    # Wait: normalize in UV space directly! For any y >= spring_ratio:
    # max_x(y) = cx + sqrt(R^2 - (y - s)^2)  (for x >= 0, wait: center for right half is on the LEFT at -cx!)
    # Let's verify: circle centered at (-cx, s) with radius R = 1 + cx:
    # At (1, s): (1 - (-cx))^2 + 0 = (1+cx)^2 = R^2!
    # At (0, 1): (cx)^2 + arch_h^2 = (1+cx)^2 => arch_h^2 = 1 + 2*cx => cx = (arch_h^2 - 1)/2
    # Actually simpler parametric curve matching Blender's equilateral Gothic arch cleanly:
    t = np.clip((ys - spring_ratio) / max(arch_h, 1e-5), 0.0, 1.0)
    # Two-arc pointed Gothic arch profile in normalized half-width [0..1]:
    # Circular arc in aspect-aware coords: R_u = 1.35 -> smooth gothic point
    # Using exact circle passing through (1, 0) and (0, 1) in (u, t) with center at (-c, 0):
    # (1+c)^2 = c^2 + 1^2 -> c = 0 is semicircle; for pointed gothic arch, scale t by 1.35:
    # Even cleaner: exact same formula used in build_cathedral.py!
    # half_w(t) = (sqrt(max(0, 4.0 - (t * sqrt(3.0))^2)) - 1.0)  (exact equilateral Gothic arch! At t=0 -> 1.0, at t=1 -> 0.0!)
    rad = np.maximum(0.0, 4.0 - (t * math.sqrt(3.0)) ** 2)
    half_w = np.where(ys <= spring_ratio, 1.0, np.sqrt(rad) - 1.0)
    mask = np.abs(xs) <= (half_w * 0.992)
    return mask


def process_stained_glass():
    """Crop, fit, pixelize, and generate projector cookies + central fracture map."""
    specs = {
        "center": (192, 416, 0.57),
        "left": (128, 320, 0.60),
        "right": (128, 320, 0.60),
    }

    for key, src_path in RAW_GLASS_SOURCES.items():
        if not os.path.exists(src_path):
            raise FileNotFoundError(f"Missing generated stained glass: {src_path}")
        # Archive raw source in references/concept-art
        dst_ref = os.path.join(REF_DIR, f"stained_glass_{key}_raw.jpg")
        shutil.copy2(src_path, dst_ref)

        img = Image.open(src_path).convert("RGB")
        arr = np.asarray(img, dtype=np.float32)
        # Tightly crop non-black bounding box of the stained glass panel
        lum = arr.mean(axis=2)
        ys_nz, xs_nz = np.where(lum > 14.0)
        y0, y1 = int(ys_nz.min()), int(ys_nz.max()) + 1
        x0, x1 = int(xs_nz.min()), int(xs_nz.max()) + 1
        cropped = img.crop((x0, y0, x1, y1))

        tw, th, spring_r = specs[key]
        # Crisp pixel-art resize: Lanczos downscale + slight sharpen + subtle color quantization + lead-came crispness
        pix = cropped.resize((tw, th), Image.Resampling.LANCZOS)
        pix = ImageEnhance.Contrast(pix).enhance(1.12)
        pix = ImageEnhance.Color(pix).enhance(1.16)
        pix = ImageEnhance.Sharpness(pix).enhance(1.35)

        p_arr = np.asarray(pix, dtype=np.float32)
        # Preserve crisp dark lead cames while quantizing glass colors subtly for authentic pixel craft
        p_lum = p_arr.mean(axis=2)
        lead = p_lum < 26.0
        q_arr = np.round(p_arr / 12.0) * 12.0
        q_arr[lead] = np.minimum(p_arr[lead], 14.0)

        # Apply exact pointed Gothic arch mask + dark stone-edge border (2px)
        mask = lancet_arch_mask(th, tw, spring_ratio=spring_r)
        # Inner glow fill for any tiny black corners inside the arch (from slight arch curvature difference)
        # Sample nearest bright glass color along row if inside mask and near-black at upper arch corners
        for r_idx in range(th):
            row_m = mask[r_idx]
            if not row_m.any():
                continue
            valid_xs = np.where(row_m & (p_lum[r_idx] > 18.0))[0]
            if len(valid_xs) < 4:
                continue
            left_v, right_v = valid_xs[0], valid_xs[-1]
            for x_idx in np.where(row_m)[0]:
                if p_lum[r_idx, x_idx] < 12.0 and (x_idx < left_v or x_idx > right_v):
                    # Deep cobalt stained-glass border fill
                    q_arr[r_idx, x_idx] = np.array([28.0, 42.0, 96.0])

        rgba = np.zeros((th, tw, 4), dtype=np.float32)
        rgba[..., :3] = q_arr
        rgba[..., 3] = np.where(mask, 255.0, 0.0)
        save_rgba(rgba, f"stained_glass_{key}.png")

        # Projector cookie: 256x512 RGB, richly saturated & gently diffused like real transmitted light through glass!
        cookie_img = Image.fromarray(np.clip(rgba[..., :3] * mask[..., None], 0, 255).astype(np.uint8), mode="RGB")
        cookie_img = cookie_img.resize((256, 512), Image.Resampling.BILINEAR)
        cookie_img = cookie_img.filter(ImageFilter.GaussianBlur(radius=1.8))
        cookie_img = ImageEnhance.Color(cookie_img).enhance(1.38)
        cookie_img = ImageEnhance.Brightness(cookie_img).enhance(1.22)
        # Ensure outside arch is pure black so SpotLight projector has crisp Gothic lancet silhouette!
        c_mask = lancet_arch_mask(512, 256, spring_ratio=spring_r)
        c_arr = np.asarray(cookie_img, dtype=np.float32)
        # Soft feather on outer arch silhouette
        c_mask_img = Image.fromarray((c_mask * 255).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(radius=2.0))
        c_mask_f = np.asarray(c_mask_img, dtype=np.float32)[..., None] / 255.0
        c_arr *= c_mask_f
        # Godot SpotLight projector is square 1:1 — pad horizontally with black so lancet aspect ratio stays true!
        sq = np.zeros((512, 512, 3), dtype=np.float32)
        x_pad = (512 - 256) // 2
        sq[:, x_pad:x_pad + 256, :] = c_arr
        save_rgb(sq, f"stained_glass_{key}_cookie.png")

    # Build Central Stained Glass Voronoi Fracture / Shatter Map (192x416 RGB)
    W, H = 192, 416
    rng = np.random.default_rng(777)
    num_cells = 72
    # Seed points distributed across window, weighted around upper-center impact zone
    pts_x = rng.uniform(0.04, 0.96, num_cells)
    pts_y = rng.uniform(0.05, 0.96, num_cells)
    # Shatter order: shards nearer center/middle break first as Boss HP drops, outer arch rim breaks near 0%
    dist_center = np.sqrt(((pts_x - 0.5) * 1.15) ** 2 + ((pts_y - 0.42) * 1.1) ** 2)
    cell_order = np.clip(dist_center * 0.78 + rng.uniform(0.0, 0.34, num_cells), 0.02, 0.99)
    # Normalize order cleanly across [0.04 .. 0.98]
    cell_order = (cell_order - cell_order.min()) / (cell_order.max() - cell_order.min() + 1e-6) * 0.94 + 0.04
    cell_seed = rng.uniform(0.0, 1.0, num_cells)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    yn = yy / H
    xn = xx / W
    # Compute Voronoi 1st & 2nd nearest distances for crisp crack boundaries
    d1 = np.full((H, W), 1e9, dtype=np.float32)
    d2 = np.full((H, W), 1e9, dtype=np.float32)
    idx1 = np.zeros((H, W), dtype=np.int32)
    aspect = H / float(W)
    for i in range(num_cells):
        dx = (xn - pts_x[i])
        dy = (yn - pts_y[i]) * aspect
        dist = np.sqrt(dx * dx + dy * dy)
        closer1 = dist < d1
        d2 = np.where(closer1, d1, np.minimum(d2, dist))
        idx1 = np.where(closer1, i, idx1)
        d1 = np.where(closer1, dist, d1)

    edge_dist = np.clip((d2 - d1) * 18.0, 0.0, 1.0)
    fracture = np.zeros((H, W, 3), dtype=np.float32)
    fracture[..., 0] = cell_order[idx1] * 255.0   # R: shatter order threshold
    fracture[..., 1] = edge_dist * 255.0          # G: crack distance (0 at crack line)
    fracture[..., 2] = cell_seed[idx1] * 255.0    # B: shard tilt / sparkle seed
    save_rgb(fracture, "stained_glass_fracture.png")


def main():
    build_ashlar_wall()
    build_flagstone_floor()
    build_pillar_stone()
    build_altar_carved_stone()
    build_antique_gold()
    build_banner()
    build_altar_cloth()
    build_grass_tuft()
    build_candle_flame_sheet()
    process_stained_glass()
    print("[tex] ALL TEXTURES GENERATED SUCCESSFULLY")


if __name__ == "__main__":
    main()
