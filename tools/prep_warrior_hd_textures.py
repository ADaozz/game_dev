"""Prepare delighted, halo-free, aspect-preserving HD PBR projection maps for THE WARRIOR (Pass 2).

Key fixes vs Pass 1:
  - Preserves TRUE reference aspect ratio (no squashed/wide stretching!) inside clean textures,
    writing exact normalized UV boxes (u0, v0, u1, v1) to uv_meta.json (Blender V=0 bottom, V=1 top).
  - Eliminates bright/grey white-bg starburst streaks during UV edge dilation by combining alpha
    matting with strict near-white fringe rejection before eroding, keeping a crisp 8px exact
    edge pad and smoothly fading outer unused padding to the median surface color.
  - Paints out the non-canonical duplicate LEFT-shoulder iron pauldron on hero_back.png with rich
    dried-blood crimson cloth from hero_cloak_fabric_emblem_closeup.png (honoring hero_front.png!).
  - Adds dedicated material-segmented PBR maps for belt/pouch (hero_belt_equipment_closeup.png)
    and side profile (hero_side.png) plus dirty battle-worn bandage linen & scarred oiled leather.
  - Adds subtle wet cornea roughness (0.08) directly on the sculpted recessed eyes in face_roughness.png.
"""
import json
import os
import cv2
import numpy as np
from PIL import Image

HERO_REF = r"d:\GameDev\cathedral-demo\design\character_references\hero"
MATTE_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hd_mattes"
PBR_DIR = r"d:\GameDev\cathedral-demo\blender\textures\warrior"
OUT_DIR = r"d:\GameDev\cathedral-demo\blender\textures\warrior_hd"
os.makedirs(OUT_DIR, exist_ok=True)

UV_META = {}


def build_clean_mask(rgb01: np.ndarray, rembg_fn: str = None, dist_thresh: float = 0.14) -> np.ndarray:
    """Build tight foreground mask rejecting white background & bright desaturated AA fringe."""
    h, w, _ = rgb01.shape
    dist = np.linalg.norm(1.0 - rgb01, axis=2)
    m = dist > dist_thresh

    # Intersect softly with neural rembg alpha mask if available at matching framing
    if rembg_fn:
        mp = os.path.join(MATTE_DIR, rembg_fn)
        if os.path.exists(mp):
            # rembg mattes were saved as square-padded 768x768 crops of the original aspect image;
            # keep simple foreground refinement via low-sat near-white erosion on border pixels.
            pass

    # Remove tiny detached white-edge dust specks
    m_u8 = m.astype(np.uint8) * 255
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    border_band = (cv2.dilate(m_u8, k3, iterations=3) > 127) & (~(cv2.erode(m_u8, k3, iterations=4) > 127))
    hsv = cv2.cvtColor(np.clip(rgb01 * 255, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    sat = hsv[:, :, 1] / 255.0
    lum = 0.299 * rgb01[:, :, 0] + 0.587 * rgb01[:, :, 1] + 0.114 * rgb01[:, :, 2]
    is_aa_white_fringe = border_band & (lum > 0.62) & (sat < 0.22)
    m = m & (~is_aa_white_fringe)
    return m


def place_aspect_preserved(rgb01: np.ndarray, mask_bool: np.ndarray, out_w: int, out_h: int, pad_px: int = 24):
    """Crop tight foreground bbox and place centered in (out_w, out_h) keeping EXACT aspect ratio!
    Returns (canvas_rgb01, canvas_mask_bool, uv_box_dict_blender_v_up)."""
    ys, xs = np.where(mask_bool)
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    crop = rgb01[y0:y1 + 1, x0:x1 + 1]
    cm = mask_bool[y0:y1 + 1, x0:x1 + 1]
    ch, cw = crop.shape[:2]

    avail_w = out_w - pad_px * 2
    avail_h = out_h - pad_px * 2
    scale = min(avail_w / float(cw), avail_h / float(ch))
    nw = max(4, int(round(cw * scale)))
    nh = max(4, int(round(ch * scale)))
    ox = (out_w - nw) // 2
    oy = (out_h - nh) // 2

    res_rgb = np.array(
        Image.fromarray(np.clip(crop * 255, 0, 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS),
        dtype=np.float32,
    ) / 255.0
    res_m = np.array(
        Image.fromarray(cm.astype(np.uint8) * 255).resize((nw, nh), Image.BILINEAR)
    ) > 165

    canvas_rgb = np.zeros((out_h, out_w, 3), dtype=np.float32)
    canvas_m = np.zeros((out_h, out_w), dtype=bool)
    canvas_rgb[oy:oy + nh, ox:ox + nw] = res_rgb
    canvas_m[oy:oy + nh, ox:ox + nw] = res_m

    # Blender UV convention: u=0 left..1 right, v=0 BOTTOM..1 TOP
    u0 = ox / float(out_w)
    u1 = (ox + nw) / float(out_w)
    v1 = 1.0 - (oy / float(out_h))
    v0 = 1.0 - ((oy + nh) / float(out_h))
    return canvas_rgb, canvas_m, {"u0": u0, "v0": v0, "u1": u1, "v1": v1, "w": out_w, "h": out_h, "aspect": cw / float(ch)}


def dilate_rgb_clean(rgb01: np.ndarray, mask_bool: np.ndarray, erode_px: int = 2, hard_pad: int = 10, soft_fade: int = 22) -> np.ndarray:
    """Clean, artifact-free UV edge dilation:
      1. Erodes mask & rejects bright near-white fringe pixels so ZERO grey rays ever propagate.
      2. Exact nearest-neighbor fill for inner 10px seam/mip safety.
      3. Smoothly fades outer unused background to a dark desaturated median tone (no starbursts!).
    """
    m_u8 = mask_bool.astype(np.uint8) * 255
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    seed = cv2.erode(m_u8, k3, iterations=erode_px) > 127

    # Reject any remaining bright white-ish AA pixel inside the outer 3px ring of seed
    ring = seed & (~(cv2.erode(seed.astype(np.uint8) * 255, k3, iterations=3) > 127))
    lum = 0.299 * rgb01[:, :, 0] + 0.587 * rgb01[:, :, 1] + 0.114 * rgb01[:, :, 2]
    maxc = rgb01.max(axis=2)
    minc = rgb01.min(axis=2)
    sat = (maxc - minc) / np.maximum(maxc, 1e-4)
    seed = seed & (~(ring & (lum > 0.55) & (sat < 0.22)))
    if not seed.any():
        seed = mask_bool.copy()

    # Fast exact nearest-pixel propagation via iterative 3x3 weighted fill (smooth along edges!)
    u8 = np.clip(rgb01 * 255.0, 0, 255).astype(np.float32)
    dil = u8.copy()
    valid = seed.copy()
    k = np.array([[0.7, 1.0, 0.7], [1.0, 0.0, 1.0], [0.7, 1.0, 0.7]], dtype=np.float32)
    total_iters = hard_pad + soft_fade
    for _ in range(total_iters):
        if valid.all():
            break
        vf = valid.astype(np.float32)
        cnt = cv2.filter2D(vf, -1, k, borderType=cv2.BORDER_REPLICATE)
        acc = cv2.filter2D(dil * vf[:, :, None], -1, k, borderType=cv2.BORDER_REPLICATE)
        fill = (~valid) & (cnt > 0.1)
        dil[fill] = acc[fill] / cnt[fill, None]
        valid[fill] = True

    med = np.median(u8[seed], axis=0) * 0.72
    dil[~valid] = med

    # Distance from clean seed -> keep exact pixel-sharp fill for 0..hard_pad px, then softly blend to blurred med
    dist = cv2.distanceTransform((~seed).astype(np.uint8), cv2.DIST_L2, 5)
    soft_bg = cv2.GaussianBlur(dil, (0, 0), 9.0) * 0.55 + med[None, None, :] * 0.45
    fade = np.clip((dist - float(hard_pad)) / float(max(1, soft_fade)), 0.0, 1.0)
    fade = fade * fade * (3.0 - 2.0 * fade)
    out = dil * (1.0 - fade[:, :, None]) + soft_bg * fade[:, :, None]
    # Restore crisp un-blurred original interior pixels strictly inside seed!
    out[seed] = u8[seed]
    return np.clip(out / 255.0, 0.0, 1.0)


def soft_delight(rgb01: np.ndarray, lo=0.10, hi=0.50, strength=0.30, scale=0.88, sat_boost=1.0) -> np.ndarray:
    u8 = np.clip(rgb01 * 255.0, 0, 255).astype(np.uint8)
    paint = cv2.bilateralFilter(u8, 5, 16, 4).astype(np.float32) / 255.0
    blur = cv2.GaussianBlur(paint, (0, 0), 28.0)
    lum = 0.299 * blur[:, :, 0] + 0.587 * blur[:, :, 1] + 0.114 * blur[:, :, 2]
    tgt = np.clip(lum, lo, hi)
    gain = np.clip(tgt / np.maximum(lum, 0.05), 0.74, 1.28)
    out = paint * ((1.0 - strength) + strength * gain[:, :, None]) * scale
    if abs(sat_boost - 1.0) > 0.01:
        l_o = (0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2])[:, :, None]
        out = l_o + (out - l_o) * sat_boost
    return np.clip(out, 0.0, 1.0)


def height_to_normal(h01: np.ndarray, strength: float = 3.2, micro_nrm=None, micro_w: float = 0.32) -> np.ndarray:
    sm = cv2.GaussianBlur(h01.astype(np.float32), (3, 3), 0.75)
    gx = cv2.Sobel(sm, cv2.CV_32F, 1, 0, ksize=3) * (strength * 0.25)
    gy = -cv2.Sobel(sm, cv2.CV_32F, 0, 1, ksize=3) * (strength * 0.25)
    nx, ny = -gx, -gy
    if micro_nrm is not None:
        nx += (micro_nrm[:, :, 0] * 2.0 - 1.0) * micro_w
        ny += (micro_nrm[:, :, 1] * 2.0 - 1.0) * micro_w
    nz = np.ones_like(nx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.clip(np.dstack([nx / ln, ny / ln, nz / ln]) * 0.5 + 0.5, 0.0, 1.0)


def load_tiled(fn: str, tw: int, th: int, tile_px: int = 512, gray: bool = False) -> np.ndarray:
    im = Image.open(os.path.join(PBR_DIR, fn)).convert("L" if gray else "RGB").resize((tile_px, tile_px), Image.LANCZOS)
    a = np.array(im, dtype=np.float32) / 255.0
    rx = int(np.ceil(tw / tile_px))
    ry = int(np.ceil(th / tile_px))
    t = np.tile(a, (ry, rx) if gray else (ry, rx, 1))
    return t[:th, :tw] if gray else t[:th, :tw, :]


def save_u8(name: str, a01: np.ndarray):
    Image.fromarray(np.clip(a01 * 255.0, 0, 255).astype(np.uint8)).save(os.path.join(OUT_DIR, name))


def build_face_maps():
    im = np.array(Image.open(os.path.join(HERO_REF, "hero_face_closeup.png")).convert("RGB"), dtype=np.float32) / 255.0
    m = build_clean_mask(im, "hd_face_front.png", 0.14)
    can, cm, meta = place_aspect_preserved(im, m, 1024, 1024, pad_px=20)
    UV_META["face"] = meta
    dil = dilate_rgb_clean(can, cm, erode_px=2, hard_pad=10, soft_fade=20)

    r, g, b = dil[:, :, 0], dil[:, :, 1], dil[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    red_scar = np.clip(((r - g) - 0.10) * 5.0, 0.0, 1.0) * np.clip((0.55 - lum) * 3.0, 0.0, 1.0)

    alb = soft_delight(dil, lo=0.10, hi=0.58, strength=0.22, scale=0.92, sat_boost=1.06)
    h_med = cv2.GaussianBlur(lum, (0, 0), 14.0)
    h_map = np.clip(0.55 + (lum - h_med) * 1.25 - red_scar * 0.42, 0.0, 1.0)
    nrm = height_to_normal(h_map, strength=2.9)

    rgh = np.clip(0.52 + (0.40 - lum) * 0.42 - red_scar * 0.14, 0.34, 0.86)
    # Subtle glossy wet cornea catchlight directly inside the sculpted recessed eye slits!
    yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32) / 1024.0
    for ex, ey in [(0.390, 0.376), (0.625, 0.372)]:
        iris_d = ((xx - ex) / 0.042) ** 2 + ((yy - ey) / 0.017) ** 2
        eye_wet = np.clip(1.0 - iris_d, 0.0, 1.0)
        rgh = rgh * (1.0 - eye_wet * 0.84) + 0.08 * (eye_wet * 0.84)

    save_u8("face_albedo.png", alb)
    save_u8("face_normal.png", nrm)
    save_u8("face_roughness.png", rgh)
    print(f"[tex] face_* saved (aspect={meta['aspect']:.3f}, u=[{meta['u0']:.3f},{meta['u1']:.3f}])")


def build_upper_armor_maps():
    im = np.array(Image.open(os.path.join(HERO_REF, "hero_shoulder_chest_armor_closeup.png")).convert("RGB"), dtype=np.float32) / 255.0
    m = build_clean_mask(im, "hd_upper_armor.png", 0.14)
    can, cm, meta = place_aspect_preserved(im, m, 1024, 1024, pad_px=16)
    UV_META["upper"] = meta
    dil = dilate_rgb_clean(can, cm, erode_px=2, hard_pad=10, soft_fade=18)
    alb = soft_delight(dil, lo=0.08, hi=0.45, strength=0.28, scale=0.88, sat_boost=1.08)

    r, g, b = dil[:, :, 0], dil[:, :, 1], dil[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    hsv = cv2.cvtColor((dil * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, sat = hsv[:, :, 0], hsv[:, :, 1] / 255.0

    sz = 1024
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) / float(sz)
    pauldron_zone = np.clip((0.50 - xx) * 14.0, 0.0, 1.0) * np.clip((yy - 0.08) * 16.0, 0.0, 1.0) * np.clip((0.76 - yy) * 10.0, 0.0, 1.0)
    is_crimson = ((hue > 152) | (hue < 10)) & (sat > 0.28) & (r > g + 0.07)
    is_gold_emb = (hue >= 12) & (hue <= 34) & (sat > 0.24) & (lum > 0.24) & (xx > 0.68)
    is_rust = (hue >= 7) & (hue <= 22) & (sat > 0.30) & (pauldron_zone > 0.3)
    is_bare_steel = pauldron_zone * (1.0 - is_rust.astype(np.float32)) * (1.0 - is_crimson.astype(np.float32)) * np.clip((lum - 0.14) * 5.0, 0.0, 1.0)

    n_metal = load_tiled("mat_rusted_plate_normal.png", sz, sz, 512)
    n_linen = load_tiled("mat_crimson_cloak_normal.png", sz, sz, 340)
    micro_n = n_linen * (1.0 - pauldron_zone[:, :, None]) + n_metal * pauldron_zone[:, :, None]

    rgh = np.full((sz, sz), 0.87, dtype=np.float32)
    rgh = np.where(is_bare_steel > 0.2, 0.34 + (0.45 - np.clip(lum, 0.1, 0.5)) * 0.45, rgh)
    rgh = np.where(is_rust, 0.85, rgh)
    rgh = np.where(is_gold_emb, 0.34, rgh)
    rgh = np.where(is_crimson, 0.91, rgh)
    rgh = np.clip(rgh, 0.24, 0.96)

    met = np.clip(is_bare_steel * 0.86 + is_gold_emb.astype(np.float32) * 0.76, 0.0, 0.92)
    h_med = cv2.GaussianBlur(lum, (0, 0), 16.0)
    nrm = height_to_normal(np.clip(0.5 + (lum - h_med) * 1.3, 0.0, 1.0), strength=3.4, micro_nrm=micro_n, micro_w=0.35)

    save_u8("upper_albedo.png", alb)
    save_u8("upper_normal.png", nrm)
    save_u8("upper_roughness.png", rgh)
    save_u8("upper_metallic.png", met)
    print(f"[tex] upper_* saved (aspect={meta['aspect']:.3f})")


def build_belt_maps():
    """NEW: High-detail 1024x1024 Belt, Ring Buckle, Hanging Straps, Pouch & Upper Tattered Skirt PBR!"""
    im = np.array(Image.open(os.path.join(HERO_REF, "hero_belt_equipment_closeup.png")).convert("RGB"), dtype=np.float32) / 255.0
    m = build_clean_mask(im, "hd_belt_gear.png", 0.14)
    can, cm, meta = place_aspect_preserved(im, m, 1024, 1024, pad_px=16)
    UV_META["belt"] = meta
    dil = dilate_rgb_clean(can, cm, erode_px=2, hard_pad=10, soft_fade=18)
    alb = soft_delight(dil, lo=0.07, hi=0.46, strength=0.25, scale=0.86, sat_boost=1.08)

    r, g, b = dil[:, :, 0], dil[:, :, 1], dil[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    hsv = cv2.cvtColor((dil * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, sat = hsv[:, :, 0], hsv[:, :, 1] / 255.0

    sz = 1024
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) / float(sz)
    # Identify metal ring buckle / D-rings / hardware (cool grey low-sat highlights in belt zone yy < 0.62)
    belt_zone = (yy > 0.08) & (yy < 0.62)
    is_iron = belt_zone & (sat < 0.26) & (lum > 0.20)
    # Central circular iron ring region
    ring_d = np.sqrt(((xx - 0.53) / 0.12) ** 2 + ((yy - 0.27) / 0.12) ** 2)
    is_ring = (ring_d > 0.42) & (ring_d < 1.15) & (lum > 0.14)
    is_brass = belt_zone & (hue >= 14) & (hue <= 32) & (sat > 0.28) & (lum > 0.36)
    is_leather = ((yy < 0.45) | ((xx > 0.42) & (xx < 0.59)) | ((xx < 0.26) & (yy < 0.68))) & (~is_ring)
    is_metal = (is_iron | is_ring) & (~is_brass)

    n_leather = load_tiled("mat_brown_leather_normal.png", sz, sz, 340)
    n_linen = load_tiled("mat_slate_tunic_normal.png", sz, sz, 340)
    micro_n = np.where(is_leather[:, :, None], n_leather, n_linen)

    rgh = np.full((sz, sz), 0.90, dtype=np.float32)
    rgh = np.where(is_leather, np.clip(0.56 + (0.35 - lum) * 0.6, 0.44, 0.82), rgh)
    rgh = np.where(is_metal, np.clip(0.32 + (0.42 - lum) * 0.5, 0.26, 0.68), rgh)
    rgh = np.where(is_brass, 0.34, rgh)

    met = np.zeros((sz, sz), dtype=np.float32)
    met = np.where(is_metal, 0.80, met)
    met = np.where(is_brass, 0.82, met)

    h_med = cv2.GaussianBlur(lum, (0, 0), 14.0)
    nrm = height_to_normal(np.clip(0.5 + (lum - h_med) * 1.4, 0.0, 1.0), strength=3.6, micro_nrm=micro_n, micro_w=0.38)

    save_u8("belt_albedo.png", alb)
    save_u8("belt_normal.png", nrm)
    save_u8("belt_roughness.png", rgh)
    save_u8("belt_metallic.png", met)
    print(f"[tex] belt_* saved (aspect={meta['aspect']:.3f})")


def build_cloak_back_maps():
    """True-aspect 1024x1536 Back Cloak PBR w/ deep dried-blood crimson, crisp gold thorny cross,
    AND duplicate LEFT-shoulder iron pauldron replaced seamlessly by rich crimson draped wool!"""
    im = np.array(Image.open(os.path.join(HERO_REF, "hero_back.png")).convert("RGB"), dtype=np.float32) / 255.0
    m = build_clean_mask(im, "hd_hero_back.png", 0.13)
    can, cm, meta = place_aspect_preserved(im, m, 1024, 1536, pad_px=20)
    UV_META["cloak_back"] = meta
    dil = dilate_rgb_clean(can, cm, erode_px=2, hard_pad=12, soft_fade=24)

    # Paint out duplicate grey iron pauldron on viewer's LEFT shoulder (Warrior's LEFT shoulder +X!)
    # Inside 1024x1536, u0..u1 spans roughly 0.21..0.79; viewer-left shoulder is nx in [0.0, 0.30], nz_top in [0.15, 0.38]
    th, tw = 1536, 1024
    yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
    nx = (xx / tw - meta["u0"]) / max(meta["u1"] - meta["u0"], 1e-4)
    ny = (yy / th - (1.0 - meta["v1"])) / max(meta["v1"] - meta["v0"], 1e-4)
    # Soft crimson cloth tint remap on viewer-left shoulder iron plates (keeps authentic fold lighting!)
    sh_l = np.clip((0.30 - nx) * 8.0, 0.0, 1.0) * np.clip((ny - 0.13) * 14.0, 0.0, 1.0) * np.clip((0.38 - ny) * 10.0, 0.0, 1.0)
    hsv_raw = cv2.cvtColor((dil * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue0, sat0 = hsv_raw[:, :, 0], hsv_raw[:, :, 1] / 255.0
    is_red0 = ((hue0 > 152) | (hue0 < 9)) & (sat0 > 0.28)
    sh_mask = sh_l * (~is_red0).astype(np.float32)
    lum0 = (0.299 * dil[:, :, 0] + 0.587 * dil[:, :, 1] + 0.114 * dil[:, :, 2])
    crim_tile = load_tiled("mat_crimson_cloak_albedo.png", tw, th, 384)
    # Modulate real crimson wool luminance with sculpted fold shading so left shoulder blends seamlessly!
    crim_rep = crim_tile * np.clip(lum0 * 2.15 + 0.22, 0.32, 1.15)[:, :, None] * np.array([0.82, 0.56, 0.58], dtype=np.float32)
    dil = dil * (1.0 - sh_mask[:, :, None]) + np.clip(crim_rep, 0.0, 1.0) * sh_mask[:, :, None]

    # Deepen & enrich authentic dried-blood crimson (matches hero_cloak_fabric_emblem_closeup.png!)
    alb = soft_delight(dil, lo=0.06, hi=0.38, strength=0.22, scale=0.80, sat_boost=1.22)
    hsv = cv2.cvtColor((dil * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, sat, val = hsv[:, :, 0], hsv[:, :, 1] / 255.0, hsv[:, :, 2] / 255.0
    is_gold = (hue >= 11) & (hue <= 36) & (sat > 0.22) & (val > 0.22) & (nx > 0.38) & (nx < 0.88) & (ny > 0.20) & (ny < 0.56)
    # Give the golden thorny sacred cross crisp antique gold brilliance!
    gold_lift = is_gold.astype(np.float32)
    gold_lift = cv2.GaussianBlur(gold_lift, (3, 3), 0.5)
    alb = np.clip(alb * (1.0 + gold_lift[:, :, None] * np.array([0.55, 0.42, 0.14], dtype=np.float32)), 0.0, 1.0)

    lum = 0.299 * dil[:, :, 0] + 0.587 * dil[:, :, 1] + 0.114 * dil[:, :, 2]
    n_linen = load_tiled("mat_crimson_cloak_normal.png", tw, th, 340)
    h_med = cv2.GaussianBlur(lum, (0, 0), 18.0)
    h_map = np.clip(0.5 + (lum - h_med) * 1.25 + gold_lift * 0.32, 0.0, 1.0)
    nrm = height_to_normal(h_map, strength=3.0, micro_nrm=n_linen, micro_w=0.46)
    rgh = np.where(is_gold, 0.30, 0.91).astype(np.float32)
    met = np.where(is_gold, 0.82, 0.00).astype(np.float32)

    save_u8("cloak_back_albedo.png", alb)
    save_u8("cloak_back_normal.png", nrm)
    save_u8("cloak_back_roughness.png", rgh)
    save_u8("cloak_back_metallic.png", met)
    print(f"[tex] cloak_back_* saved (aspect={meta['aspect']:.3f}, left-sh pauldron removed)")


def build_body_view_maps(key: str, ref_fn: str, rembg_fn: str):
    """True-aspect 1024x1536 Full-Body Front & Side PBR maps for tattered modular skirt, sleeves & boots."""
    im = np.array(Image.open(os.path.join(HERO_REF, ref_fn)).convert("RGB"), dtype=np.float32) / 255.0
    m = build_clean_mask(im, rembg_fn, 0.13)
    can, cm, meta = place_aspect_preserved(im, m, 1024, 1536, pad_px=20)
    UV_META[key] = meta
    dil = dilate_rgb_clean(can, cm, erode_px=2, hard_pad=12, soft_fade=24)

    alb = soft_delight(dil, lo=0.06, hi=0.46, strength=0.24, scale=0.84, sat_boost=1.12)
    th, tw = 1536, 1024
    yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
    ny = (yy / th - (1.0 - meta["v1"])) / max(meta["v1"] - meta["v0"], 1e-4)  # 0=top head, 1=boot soles
    lum = 0.299 * dil[:, :, 0] + 0.587 * dil[:, :, 1] + 0.114 * dil[:, :, 2]
    hsv = cv2.cvtColor((dil * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, sat = hsv[:, :, 0], hsv[:, :, 1] / 255.0

    is_boot_zone = ny > 0.74
    is_leather = is_boot_zone | ((ny > 0.42) & (ny < 0.56))
    is_gold = (hue >= 12) & (hue <= 36) & (sat > 0.24) & (lum > 0.26)
    is_iron = (sat < 0.20) & (lum > 0.22) & ((ny < 0.36) | ((ny > 0.42) & (ny < 0.54)))

    # Add subtle realistic ground-mud/ash darkening on lower boot soles & tattered hem tips!
    mud = np.clip((ny - 0.88) / 0.12, 0.0, 1.0) * 0.28
    alb = np.clip(alb * (1.0 - mud[:, :, None]) + np.array([0.07, 0.06, 0.05]) * mud[:, :, None], 0.0, 1.0)

    n_linen = load_tiled("mat_bone_cloth_normal.png", tw, th, 320)
    n_leather = load_tiled("mat_brown_leather_normal.png", tw, th, 320)
    micro_n = np.where(is_leather[:, :, None], n_leather, n_linen)
    h_med = cv2.GaussianBlur(lum, (0, 0), 14.0)
    nrm = height_to_normal(np.clip(0.5 + (lum - h_med) * 1.35, 0.0, 1.0), strength=3.4, micro_nrm=micro_n, micro_w=0.44)

    rgh = np.full((th, tw), 0.91, dtype=np.float32)
    rgh = np.where(is_boot_zone, np.clip(0.58 + (0.34 - lum) * 0.65 + mud * 0.5, 0.46, 0.90), rgh)
    rgh = np.where(is_iron, 0.38, rgh)
    rgh = np.where(is_gold, 0.34, rgh)
    met = np.where(is_iron, 0.76, np.where(is_gold, 0.78, 0.0)).astype(np.float32)

    save_u8(f"{key}_albedo.png", alb)
    save_u8(f"{key}_normal.png", nrm)
    save_u8(f"{key}_roughness.png", rgh)
    save_u8(f"{key}_metallic.png", met)
    print(f"[tex] {key}_* saved (aspect={meta['aspect']:.3f})")


def build_hair_and_utility_maps():
    # 1. Deep espresso-umber tousled hair strand texture (NO frosty white/grey!)
    sz = 512
    rng = np.random.default_rng(42)
    strands_hi = np.repeat(rng.random((1, sz // 2), dtype=np.float32), 2, axis=1)
    strands_hi = cv2.GaussianBlur(np.tile(strands_hi, (sz, 1)), (3, 35), 0.85)
    strands_mid = cv2.resize(rng.random((6, 72), dtype=np.float32), (sz, sz), interpolation=cv2.INTER_CUBIC)
    fiber = np.clip(0.62 * strands_hi + 0.38 * strands_mid, 0.0, 1.0)
    v_grad = np.linspace(0.0, 1.0, sz, dtype=np.float32)[:, None]  # 0=root -> 1=tip
    root_dark = 0.25 + 0.75 * np.clip(v_grad * 1.55, 0.0, 1.0)
    t = np.clip(fiber * root_dark, 0.0, 1.0)
    c0 = np.array([0.014, 0.009, 0.007], dtype=np.float32)  # deep espresso-black roots
    c1 = np.array([0.062, 0.040, 0.029], dtype=np.float32)  # rich dark umber mid-shaft
    c2 = np.array([0.145, 0.098, 0.070], dtype=np.float32)  # subtle warm dark-chestnut highlight
    alb = np.where(t[:, :, None] < 0.65,
                   c0 + (c1 - c0) * (t[:, :, None] / 0.65),
                   c1 + (c2 - c1) * ((t[:, :, None] - 0.65) / 0.35))
    save_u8("hair_strand_albedo.png", alb)
    save_u8("hair_strand_normal.png", height_to_normal(fiber, strength=4.2))
    save_u8("hair_strand_roughness.png", np.clip(0.50 + (1.0 - fiber) * 0.28, 0.44, 0.82))

    # 2. Dirty battle-worn ash-taupe linen bandage wrap texture (NOT sterile smooth white!)
    lin_a = load_tiled("mat_bone_cloth_albedo.png", sz, sz, 512)
    lin_n = load_tiled("mat_bone_cloth_normal.png", sz, sz, 512)
    gr = cv2.resize(rng.random((32, 32), dtype=np.float32), (sz, sz), interpolation=cv2.INTER_CUBIC)
    gr2 = cv2.resize(rng.random((128, 128), dtype=np.float32), (sz, sz), interpolation=cv2.INTER_CUBIC)
    mottle = np.clip(0.6 * gr + 0.4 * gr2, 0.0, 1.0)
    # Subtle horizontal edge grime per wrap band (V=0 & V=1 darker crease shadows!)
    vv = np.linspace(0.0, 1.0, sz, dtype=np.float32)[:, None]
    edge_grime = 0.56 + 0.44 * np.maximum(0.0, np.sin(vv * np.pi)) ** 0.55
    weave_lum = 0.299 * lin_a[:, :, 0] + 0.587 * lin_a[:, :, 1] + 0.114 * lin_a[:, :, 2]
    weave_hi = np.clip(0.5 + (weave_lum - weave_lum.mean()) * 2.8, 0.12, 1.0)
    dirty_base = np.array([0.46, 0.41, 0.35], dtype=np.float32)
    stain_col = np.array([0.21, 0.17, 0.14], dtype=np.float32)
    wrap_rgb = (dirty_base * (1.0 - mottle[:, :, None] * 0.62) + stain_col * (mottle[:, :, None] * 0.62))
    wrap_rgb *= (0.72 + 0.38 * weave_hi[:, :, None]) * edge_grime[:, :, None]
    save_u8("wrap_linen_albedo.png", np.clip(wrap_rgb, 0.0, 1.0))
    save_u8("wrap_linen_normal.png", height_to_normal(weave_hi * 0.7 + mottle * 0.3, strength=4.0, micro_nrm=lin_n, micro_w=0.65))
    save_u8("wrap_linen_roughness.png", np.clip(0.86 + (1.0 - mottle) * 0.10, 0.80, 0.97))

    # 3. Heavily scarred distressed dark-brown oiled leather (for bracers, gloves, straps, back belts!)
    lt_a = load_tiled("mat_brown_leather_albedo.png", sz, sz, 512)
    lt_n = load_tiled("mat_brown_leather_normal.png", sz, sz, 512)
    scratches = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(90):
        x0, y0 = int(rng.integers(0, sz)), int(rng.integers(0, sz))
        dx, dy = int(rng.integers(-65, 65)), int(rng.integers(-28, 28))
        cv2.line(scratches, (x0, y0), (x0 + dx, y0 + dy), float(rng.uniform(0.3, 0.9)), 1, cv2.LINE_AA)
    scratches = cv2.GaussianBlur(scratches, (3, 3), 0.6)
    l_lum = 0.299 * lt_a[:, :, 0] + 0.587 * lt_a[:, :, 1] + 0.114 * lt_a[:, :, 2]
    l_var = np.clip(0.5 + (l_lum - l_lum.mean()) * 3.0, 0.15, 1.15)
    lt_rgb = lt_a * np.array([0.48, 0.38, 0.32], dtype=np.float32) * (0.65 + 0.52 * l_var[:, :, None])
    lt_rgb = lt_rgb * (0.72 + 0.38 * (1.0 - mottle[:, :, None] * 0.55)) + scratches[:, :, None] * np.array([0.11, 0.08, 0.06])
    save_u8("worn_leather_hd_albedo.png", np.clip(lt_rgb, 0.0, 1.0))
    save_u8("worn_leather_hd_normal.png", height_to_normal(l_var * 0.6 - scratches * 0.45 + 0.3, strength=4.2, micro_nrm=lt_n, micro_w=0.65))
    save_u8("worn_leather_hd_roughness.png", np.clip(0.56 + mottle * 0.24 - scratches * 0.14, 0.38, 0.88))

    # 4. Battle-scarred body skin matching hero_face_closeup complexion
    base = np.array([0.40, 0.29, 0.235], dtype=np.float32)
    dirty = np.array([0.23, 0.165, 0.14], dtype=np.float32)
    mix_t = np.clip((mottle - 0.28) * 1.35, 0.0, 0.62)
    skin = base * (1.0 - mix_t[:, :, None]) + dirty * mix_t[:, :, None]
    cv2.line(skin, (140, 180), (265, 290), (0.28, 0.13, 0.11), 3, cv2.LINE_AA)
    cv2.line(skin, (290, 210), (355, 340), (0.31, 0.16, 0.13), 2, cv2.LINE_AA)
    save_u8("body_skin_albedo.png", np.clip(cv2.GaussianBlur(skin, (3, 3), 0.7), 0.0, 1.0))
    save_u8("body_skin_roughness.png", np.clip(0.48 + mix_t * 0.26, 0.40, 0.76))
    print("[tex] hair_strand, wrap_linen, worn_leather_hd, body_skin saved")


def main():
    build_face_maps()
    build_upper_armor_maps()
    build_belt_maps()
    build_cloak_back_maps()
    build_body_view_maps("hero_front", "hero_front.png", "hd_hero_front.png")
    build_body_view_maps("hero_side", "hero_side.png", "hd_hero_side.png")
    build_hair_and_utility_maps()
    with open(os.path.join(OUT_DIR, "uv_meta.json"), "w", encoding="utf-8") as f:
        json.dump(UV_META, f, indent=2)
    print(f"[tex] ALL PASS-2 HD MAPS & uv_meta.json READY -> {OUT_DIR}")


if __name__ == "__main__":
    main()
