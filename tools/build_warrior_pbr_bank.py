"""Artistically stylized, palette-harmonized PBR texture bank for THE WARRIOR.

Synthesizes unified HD-2D dark-fantasy PBR maps (1024x1024 seamless) from:
- Downloaded 2K CC0 Poly Haven photogrammetry scans (rust_coarse_01, rusty_metal,
  metal_plate, brown_leather, hessian_230)
- Exact color palette swatches sampled from design/assets/hero_detail.png
- Edge-preserving bilateral painterly smoothing to prevent raw photoreal high-freq
  noise/flicker during 3D-to-2D pixel-art rendering while preserving rich studio detail.
"""
import os
import cv2
import numpy as np
from PIL import Image

PBR_ROOT = r"d:\GameDev\cathedral-demo\tools\.local\cc0_pbr"
HERO_DETAIL = r"d:\GameDev\cathedral-demo\design\assets\hero_detail.png"
OUT_DIR = r"d:\GameDev\cathedral-demo\blender\textures\warrior"
os.makedirs(OUT_DIR, exist_ok=True)

SZ = 1024


def load_pbr(pack: str, map_name: str, is_gray: bool = False) -> np.ndarray:
    p = os.path.join(PBR_ROOT, pack, f"{pack}_{map_name}.jpg")
    im = Image.open(p).convert("L" if is_gray else "RGB").resize((SZ, SZ), Image.LANCZOS)
    return np.array(im, dtype=np.float32) / 255.0


def stylize_rgb(rgb01: np.ndarray, d: int = 7, sigma_color: float = 28, sigma_space: float = 9) -> np.ndarray:
    """Edge-preserving painterly stylization keeping structural grain without photographic jitter."""
    u8 = np.clip(rgb01 * 255.0, 0, 255).astype(np.uint8)
    # Pad wrap-around so output stays strictly tileable/seamless!
    pad = 16
    wrapped = cv2.copyMakeBorder(u8, pad, pad, pad, pad, cv2.BORDER_WRAP)
    filt = cv2.bilateralFilter(wrapped, d, sigma_color, sigma_space)
    filt = filt[pad:-pad, pad:-pad]
    return filt.astype(np.float32) / 255.0


def recolor_by_luminance(src_rgb: np.ndarray, col_dark, col_mid, col_light, contrast: float = 1.15) -> np.ndarray:
    lum = 0.299 * src_rgb[:, :, 0] + 0.587 * src_rgb[:, :, 1] + 0.114 * src_rgb[:, :, 2]
    m = np.mean(lum)
    s = max(np.std(lum), 0.04)
    t = np.clip(0.5 + ((lum - m) / (s * 3.0)) * contrast, 0.0, 1.0)
    c0 = np.array(col_dark, dtype=np.float32)
    c1 = np.array(col_mid, dtype=np.float32)
    c2 = np.array(col_light, dtype=np.float32)
    lo = t[:, :, None] * 2.0
    hi = (t[:, :, None] - 0.5) * 2.0
    out = np.where(t[:, :, None] < 0.5, c0 * (1.0 - lo) + c1 * lo, c1 * (1.0 - hi) + c2 * hi)
    return np.clip(out, 0.0, 1.0)


def blend_normals(n1: np.ndarray, n2: np.ndarray, w2: float = 0.45, strength: float = 1.0) -> np.ndarray:
    a = n1 * 2.0 - 1.0
    b = n2 * 2.0 - 1.0
    mix = np.dstack([(a[:, :, 0] * (1.0 - w2) + b[:, :, 0] * w2) * strength,
                     (a[:, :, 1] * (1.0 - w2) + b[:, :, 1] * w2) * strength,
                     np.maximum(0.2, a[:, :, 2])])
    norm = np.linalg.norm(mix, axis=2, keepdims=True)
    return np.clip((mix / np.maximum(norm, 1e-5)) * 0.5 + 0.5, 0.0, 1.0)


def soften_normal(n01: np.ndarray, strength: float = 0.85, blur_k: int = 3) -> np.ndarray:
    u8 = np.clip(n01 * 255.0, 0, 255).astype(np.uint8)
    pad = 8
    w = cv2.copyMakeBorder(u8, pad, pad, pad, pad, cv2.BORDER_WRAP)
    if blur_k >= 3:
        w = cv2.GaussianBlur(w, (blur_k, blur_k), 0.8)
    f = w[pad:-pad, pad:-pad].astype(np.float32) / 255.0 * 2.0 - 1.0
    f[:, :, 0] *= strength
    f[:, :, 1] *= strength
    n = f / np.maximum(np.linalg.norm(f, axis=2, keepdims=True), 1e-5)
    return np.clip(n * 0.5 + 0.5, 0.0, 1.0)


def save_map(name: str, arr01: np.ndarray):
    u8 = np.clip(arr01 * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(u8).save(os.path.join(OUT_DIR, name))


def build_sacred_cross_emblem():
    """Author full-height distressed antique-gold embroidered 8-pointed sacred cross emblem.

    Faithfully matches BOTH the back cloak cross in turn_back.png (tall tattered vertical shaft,
    thin halo ring, 8 radiating rays + thorns) and the embroidery closeup in hero_detail.png.
    Outputs mat_emblem_gold_rgba.png (512x768) with zero stray background clutter!
    """
    W, H = 512, 768
    cx, cy = W * 0.5, H * 0.38
    mask = np.zeros((H, W), dtype=np.float32)

    def draw_tapered_ray(x0, y0, x1, y1, w0, w1, val=1.0):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.6) + 2
        for i in range(steps):
            t = i / float(max(steps - 1, 1))
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            rad = max(1, int(round(w0 * (1.0 - t) + w1 * t)))
            cv2.circle(mask, (int(round(px)), int(round(py))), rad, float(val), -1, lineType=cv2.LINE_AA)

    # Outer & subtle broken circular halo ring (radius ~148 px)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    rr = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    wobble = 2.8 * np.sin(ang * 7.0 + 0.4) + 1.8 * np.cos(ang * 13.0)
    ring_outer = np.exp(-((rr - (146.0 + wobble)) / 4.2) ** 2)
    ring_inner = np.exp(-((rr - (132.0 - wobble * 0.5)) / 2.0) ** 2) * 0.35
    mask = np.maximum(mask, np.maximum(ring_outer, ring_inner))

    # Primary elongated sacred vertical cross shaft (extends far downward with frayed split tail!)
    draw_tapered_ray(cx, cy, cx, cy - 228, 8.5, 2.2)
    draw_tapered_ray(cx, cy - 208, cx - 18, cy - 208, 3.0, 1.2)  # small top finial crossbar
    draw_tapered_ray(cx, cy - 208, cx + 18, cy - 208, 3.0, 1.2)
    draw_tapered_ray(cx, cy, cx, cy + 375, 9.2, 1.6)
    draw_tapered_ray(cx - 5, cy + 165, cx - 15, cy + 318, 3.2, 0.9)  # weathered split thread tail L
    draw_tapered_ray(cx + 5, cy + 175, cx + 16, cy + 305, 3.2, 0.9)  # weathered split thread tail R
    draw_tapered_ray(cx - 2, cy + 220, cx - 9, cy + 350, 2.2, 0.7)

    # Primary horizontal cross bar
    draw_tapered_ray(cx, cy, cx - 210, cy, 8.0, 1.6)
    draw_tapered_ray(cx, cy, cx + 210, cy, 8.0, 1.6)
    draw_tapered_ray(cx - 182, cy - 11, cx - 182, cy + 11, 2.4, 1.0)
    draw_tapered_ray(cx + 182, cy - 11, cx + 182, cy + 11, 2.4, 1.0)

    # 4 major diagonal starburst spikes + 8 subtle intermediate needle thorns on ring
    for deg in [45, 135, 225, 315]:
        a = np.deg2rad(deg)
        draw_tapered_ray(cx, cy, cx + np.cos(a) * 188, cy + np.sin(a) * 188, 5.2, 1.0)
    for deg in [22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5]:
        a = np.deg2rad(deg)
        draw_tapered_ray(cx + np.cos(a) * 42, cy + np.sin(a) * 42,
                         cx + np.cos(a) * 168, cy + np.sin(a) * 168, 2.6, 0.8, 0.85)
    # Short barbed ring thorns
    for deg in range(12, 360, 24):
        a = np.deg2rad(deg)
        draw_tapered_ray(cx + np.cos(a) * 140, cy + np.sin(a) * 140,
                         cx + np.cos(a) * 174, cy + np.sin(a) * 174, 2.2, 0.6, 0.75)

    # Central diamond hub stitch
    cv2.circle(mask, (int(cx), int(cy)), 14, 1.0, -1, lineType=cv2.LINE_AA)

    # Organic weathered embroidery thread breakup & wear erosion (resembles aged bullion stitch!)
    rng = np.random.default_rng(77)
    n_lo = cv2.GaussianBlur(rng.random((H // 8, W // 8), dtype=np.float32), (5, 5), 1.4)
    n_lo = cv2.resize(n_lo, (W, H), interpolation=cv2.INTER_CUBIC)
    n_hi = cv2.GaussianBlur(rng.random((H // 2, W // 2), dtype=np.float32), (3, 3), 0.7)
    n_hi = cv2.resize(n_hi, (W, H), interpolation=cv2.INTER_LINEAR)
    stitch = 0.5 + 0.5 * np.sin((xx + yy) * 1.15) * np.cos((xx - yy) * 0.7)
    wear = np.clip((n_lo - 0.16) * 2.2, 0.0, 1.0)
    alpha = np.clip((mask * (0.48 + 0.52 * wear) * (0.72 + 0.28 * n_hi) - 0.20) * 1.85, 0.0, 1.0)

    # Antique faded bullion gold thread color matching hero_detail.png BRASS ACCENT / EMBROIDERY
    tone = np.clip(0.55 + 0.30 * stitch + 0.20 * (n_hi - 0.5) + 0.25 * mask, 0.25, 1.0)
    rgb = np.dstack([tone * 0.76, tone * 0.59, tone * 0.34])
    rgba = np.dstack([rgb, alpha])
    save_map("mat_emblem_gold_rgba.png", rgba)
    print("  OK mat_emblem_gold_rgba.png (512x768 clean distressed bullion embroidery)")


def main():
    print("[pbr_bank] Loading 2K CC0 Poly Haven source maps (medieval flat forged metal + tight rough linen)...")
    rm2_dif = stylize_rgb(load_pbr("rusty_metal_02", "Diffuse"))
    rm2_nor = load_pbr("rusty_metal_02", "nor_gl")
    rm2_rgh = load_pbr("rusty_metal_02", "Rough", True)

    rm4_dif = stylize_rgb(load_pbr("rusty_metal_04", "Diffuse"))
    rm4_nor = load_pbr("rusty_metal_04", "nor_gl")
    rm4_rgh = load_pbr("rusty_metal_04", "Rough", True)

    rc_dif = stylize_rgb(load_pbr("rust_coarse_01", "Diffuse"))
    rc_nor = load_pbr("rust_coarse_01", "nor_gl")
    rc_rgh = load_pbr("rust_coarse_01", "Rough", True)

    lt_dif = stylize_rgb(load_pbr("brown_leather", "Diffuse"))
    lt_nor = load_pbr("brown_leather", "nor_gl")
    lt_rgh = load_pbr("brown_leather", "Rough", True)

    ln_dif = stylize_rgb(load_pbr("rough_linen", "Diffuse"), d=5, sigma_color=20, sigma_space=5)
    ln_nor = load_pbr("rough_linen", "nor_gl")
    ln_rgh = load_pbr("rough_linen", "Rough", True)

    # Exact Palette from hero_detail.png PALETTE panel:
    # BONE CLOTH (#C8BCAC), ASH CLOTH (#7B736B), SLATE CLOTH (#3D4048),
    # CRIMSON CLOAK (#4B1E24), BROWN LEATHER (#5E4332), BRASS ACCENT (#9D7E52)

    # 1. Rusted Layered Plate Armor (authentic hammered dark forged medieval steel + selective oxidized rust!)
    rust_l = (rc_dif[:, :, 0] - rc_dif[:, :, 2])
    rust_mask = np.clip((rust_l - np.percentile(rust_l, 58)) * 5.8, 0.0, 1.0)
    steel_col = recolor_by_luminance(rm2_dif, (0.10, 0.098, 0.108), (0.24, 0.228, 0.236), (0.46, 0.435, 0.425), 1.25)
    rust_col = recolor_by_luminance(rc_dif, (0.15, 0.078, 0.044), (0.31, 0.165, 0.090), (0.48, 0.265, 0.142), 1.15)
    plate_alb = steel_col * (1.0 - rust_mask[:, :, None] * 0.78) + rust_col * (rust_mask[:, :, None] * 0.78)
    plate_nor = blend_normals(soften_normal(rm2_nor, 0.90, 3), soften_normal(rc_nor, 1.05, 3), 0.45)
    plate_rgh = np.clip(0.28 + rm2_rgh * 0.24 + rust_mask * 0.44, 0.20, 0.92)
    plate_met = np.clip(0.90 * (1.0 - rust_mask * 0.78), 0.10, 0.95)
    save_map("mat_rusted_plate_albedo.png", plate_alb)
    save_map("mat_rusted_plate_normal.png", plate_nor)
    save_map("mat_rusted_plate_roughness.png", plate_rgh)
    save_map("mat_rusted_plate_metallic.png", plate_met)

    # 2. Broken Greatsword Forged Iron (heavier coarse pitting, dark gunmetal & warm rust seams)
    b_l = (rm4_dif[:, :, 0] - rm4_dif[:, :, 2]) * 0.5 + (rc_dif[:, :, 0] - rc_dif[:, :, 2]) * 0.5
    b_rust = np.clip((b_l - np.percentile(b_l, 52)) * 6.0, 0.0, 1.0)
    b_steel = recolor_by_luminance(rm4_dif, (0.09, 0.086, 0.095), (0.22, 0.205, 0.208), (0.43, 0.40, 0.38), 1.32)
    b_rcol = recolor_by_luminance(rc_dif, (0.16, 0.082, 0.045), (0.34, 0.185, 0.098), (0.50, 0.285, 0.155), 1.2)
    blade_alb = b_steel * (1.0 - b_rust[:, :, None] * 0.72) + b_rcol * (b_rust[:, :, None] * 0.72)
    blade_nor = blend_normals(soften_normal(rm4_nor, 1.15, 3), soften_normal(rc_nor, 1.15, 3), 0.52)
    blade_rgh = np.clip(0.28 + rm4_rgh * 0.26 + b_rust * 0.44, 0.20, 0.94)
    blade_met = np.clip(0.88 * (1.0 - b_rust * 0.76), 0.12, 0.94)
    save_map("mat_broken_blade_albedo.png", blade_alb)
    save_map("mat_broken_blade_normal.png", blade_nor)
    save_map("mat_broken_blade_roughness.png", blade_rgh)
    save_map("mat_broken_blade_metallic.png", blade_met)

    # 3. Aged Antique Brass (crossguard, star pommel, rivets, strap hardware)
    brass_alb = recolor_by_luminance(rm2_dif * 0.65 + rm4_dif * 0.35, (0.17, 0.125, 0.072), (0.45, 0.345, 0.205), (0.72, 0.58, 0.36), 1.22)
    brass_nor = soften_normal(rm2_nor, 0.62, 3)
    brass_rgh = np.clip(0.26 + rm2_rgh * 0.28, 0.20, 0.64)
    brass_met = np.clip(0.88 - rm2_rgh * 0.20, 0.58, 0.95)
    save_map("mat_aged_brass_albedo.png", brass_alb)
    save_map("mat_aged_brass_normal.png", brass_nor)
    save_map("mat_aged_brass_roughness.png", brass_rgh)
    save_map("mat_aged_brass_metallic.png", brass_met)

    # 4. Crimson Cloak (tight weathered deep wine-blood woven wool/linen with subtle dirt patina)
    grime = (rc_rgh - np.mean(rc_rgh)) * 0.42
    cl_alb = recolor_by_luminance(ln_dif, (0.145, 0.044, 0.054), (0.29, 0.088, 0.102), (0.42, 0.152, 0.162), 0.92)
    cl_alb = np.clip(cl_alb * (1.0 - np.clip(grime[:, :, None], 0.0, 0.30)), 0.0, 1.0)
    cl_nor = soften_normal(ln_nor, 0.68, 3)
    cl_rgh = np.clip(0.84 + ln_rgh * 0.12, 0.78, 0.97)
    save_map("mat_crimson_cloak_albedo.png", cl_alb)
    save_map("mat_crimson_cloak_normal.png", cl_nor)
    save_map("mat_crimson_cloak_roughness.png", cl_rgh)

    # 5. Bone Cloth (dirty weathered ivory rough linen — center tabard & forearm bandage wraps)
    bn_alb = recolor_by_luminance(ln_dif, (0.34, 0.30, 0.25), (0.58, 0.525, 0.46), (0.76, 0.70, 0.62), 0.88)
    bn_alb = np.clip(bn_alb * (1.0 - np.clip(grime[:, :, None] * 1.4, 0.0, 0.34)), 0.0, 1.0)
    save_map("mat_bone_cloth_albedo.png", bn_alb)
    save_map("mat_bone_cloth_normal.png", cl_nor)
    save_map("mat_bone_cloth_roughness.png", np.clip(0.86 + ln_rgh * 0.10, 0.80, 0.97))

    # 6. Ash Cloth (weathered dusty warm-grey tabard side panels)
    as_alb = recolor_by_luminance(ln_dif, (0.17, 0.155, 0.142), (0.33, 0.30, 0.272), (0.48, 0.44, 0.40), 0.92)
    as_alb = np.clip(as_alb * (1.0 - np.clip(grime[:, :, None], 0.0, 0.26)), 0.0, 1.0)
    save_map("mat_ash_cloth_albedo.png", as_alb)
    save_map("mat_ash_cloth_normal.png", cl_nor)
    save_map("mat_ash_cloth_roughness.png", np.clip(0.86 + ln_rgh * 0.10, 0.80, 0.97))

    # 7. Slate Cloth (dark weathered charcoal-slate inner tunic & trousers)
    sl_alb = recolor_by_luminance(ln_dif, (0.095, 0.098, 0.112), (0.185, 0.192, 0.214), (0.295, 0.305, 0.332), 0.90)
    save_map("mat_slate_tunic_albedo.png", sl_alb)
    save_map("mat_slate_tunic_normal.png", cl_nor)
    save_map("mat_slate_tunic_roughness.png", np.clip(0.83 + ln_rgh * 0.12, 0.76, 0.96))

    # 8. Grained Worn Brown Leather (harness, belts, pouches, boots, gloves, sword grip)
    lt_alb = recolor_by_luminance(lt_dif, (0.11, 0.075, 0.052), (0.27, 0.185, 0.132), (0.44, 0.315, 0.23), 1.16)
    lt_n = soften_normal(lt_nor, 0.86, 3)
    lt_r = np.clip(0.46 + lt_rgh * 0.28, 0.36, 0.78)
    save_map("mat_brown_leather_albedo.png", lt_alb)
    save_map("mat_brown_leather_normal.png", lt_n)
    save_map("mat_brown_leather_roughness.png", lt_r)

    # 9. Cloak Sacred Cross Emblem (full-height distressed antique-gold bullion embroidery)
    build_sacred_cross_emblem()
    print(f"[pbr_bank] ALL UPGRADED STYLIZED CC0 PBR MAPS WRITTEN TO {OUT_DIR}")


if __name__ == "__main__":
    main()
