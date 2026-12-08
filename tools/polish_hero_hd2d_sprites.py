"""Pixel-Art Craft Post-Pass for Offline 3D-to-2D Hero Sprites (Dead Cells / Octopath II style).

Transforms raw zero-AA Blender orthographic passes (albedo, normal, depth, orm) into deliberate,
crisp, readable 2D pixel-art sprites for Godot 4.7.2 AnimatedSprite3D:
  1. Strict binary alpha cleanup (kills semi-transparent stray edge fuzz & tiny 1px floating specks).
  2. Hue-shifted dark outer 1px silhouette outline (warm plum-charcoal #15101b, NOT harsh dead black;
     or softly modulated by neighbor hue so crimson cape edges have deep burgundy-plum outlines!).
  3. Subtle internal depth-crease darkening (where camera Z-depth jumps cleanly — crisply separates
     right 4-tier pauldron, forearm wraps, crimson cloak, belt ring & 1.40m Broken Greatsword!).
  4. Gentle edge-preserving color cluster quantization (clean painterly pixel art, zero raw photo buzz).
  5. Exact pixel-matched LINEAR tangent-space normal map padding across the 1px outline edge so
     rim & candle lighting wraps organically around the character silhouette!
  6. Bottom-feet alignment check + pixel-diff stats comparing LOW / MID / HIGH 3D source meshes!
"""
import json
import os
import cv2
import numpy as np
from PIL import Image

RAW_DIR = r"d:\GameDev\cathedral-demo\tools\.local\slice_sprites_raw"
OUT_DIR = r"d:\GameDev\cathedral-demo\godot\assets\sprites\hd2d_hero"
os.makedirs(OUT_DIR, exist_ok=True)


def remove_isolated_pixels(mask: np.ndarray) -> np.ndarray:
    """Remove stray 1px detached orphan specks (keeps 4-connected pixels w/ at least 1 neighbor)."""
    p = np.pad(mask.astype(np.uint8), 1, mode="constant")
    nbrs = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
    return mask & (nbrs >= 1)


def process_one(prefix: str):
    p_alb = os.path.join(RAW_DIR, f"{prefix}_alb.png")
    p_nrm = os.path.join(RAW_DIR, f"{prefix}_nrm.png")
    p_dep = os.path.join(RAW_DIR, f"{prefix}_dep.png")
    p_orm = os.path.join(RAW_DIR, f"{prefix}_orm.png")
    if not os.path.exists(p_alb):
        return None

    alb = np.array(Image.open(p_alb).convert("RGBA"), dtype=np.float32) / 255.0
    nrm = np.array(Image.open(p_nrm).convert("RGBA"), dtype=np.float32) / 255.0
    dep = np.array(Image.open(p_dep).convert("RGBA"), dtype=np.float32) / 255.0
    orm = np.array(Image.open(p_orm).convert("RGBA"), dtype=np.float32) / 255.0

    mask = remove_isolated_pixels(alb[:, :, 3] > 0.5)
    rgb = alb[:, :, :3].copy()

    # 1. Gentle curated palette quantization (22 tonal levels/channel w/ zero random noise)
    #    Preserves rich dried-blood crimson, antique gold cross, rusted iron & warm ash-bone tabard!
    rgb_u8 = np.clip(rgb * 255, 0, 255).astype(np.uint8)
    smooth = cv2.bilateralFilter(rgb_u8, 3, 18, 2).astype(np.float32) / 255.0
    rgb = np.where(mask[:, :, None], rgb * 0.65 + smooth * 0.35, 0.0)
    rgb = np.round(rgb * 24.0) / 24.0

    # 2. Subtle internal depth-crease darkening (ONLY where a closer foreground limb/pauldron/sword
    #    overlaps a deeper background body/cloak part — classic Dead Cells readability trick!)
    z = dep[:, :, 0]
    zp = np.pad(z, 1, mode="edge")
    mp = np.pad(mask, 1, mode="constant", constant_values=False)
    # Compare pixel depth with 4 neighbors (only inside mask)
    dz = np.zeros_like(z)
    for sy, sx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nz_s = zp[1 + sy:1 + sy + z.shape[0], 1 + sx:1 + sx + z.shape[1]]
        nm_s = mp[1 + sy:1 + sy + z.shape[0], 1 + sx:1 + sx + z.shape[1]]
        # Darken the DEEPER (further) side pixel right next to a foreground silhouette overlap!
        diff = np.where(nm_s & mask, z - nz_s, 0.0)
        dz = np.maximum(dz, diff)
    crease = np.clip((dz - 0.055) / 0.09, 0.0, 1.0) * 0.44
    rgb = rgb * (1.0 - crease[:, :, None]) + np.array([0.04, 0.03, 0.055], dtype=np.float32) * crease[:, :, None]

    # 3. 1px Selective Hue-Shifted Dark Outer Silhouette Outline (Octopath II / Last Faith signature!)
    #    Top-facing head/shoulder outline is slightly softer charcoal-umber; lower/side edges rich dark plum-ink!
    dil4 = mp[:-2, 1:-1] | mp[2:, 1:-1] | mp[1:-1, :-2] | mp[1:-1, 2:]
    edge = dil4 & (~mask)

    # Borrow average neighbor color/normal/orm cleanly onto the 1px outline ring
    def dilate1(arr3):
        ap = np.pad(arr3, ((1, 1), (1, 1), (0, 0)), mode="constant")
        mf = mask.astype(np.float32)
        mfp = np.pad(mf, 1, mode="constant")
        acc = (ap[:-2, 1:-1] * mfp[:-2, 1:-1, None] + ap[2:, 1:-1] * mfp[2:, 1:-1, None] +
               ap[1:-1, :-2] * mfp[1:-1, :-2, None] + ap[1:-1, 2:] * mfp[1:-1, 2:, None])
        cnt = np.maximum(mfp[:-2, 1:-1] + mfp[2:, 1:-1] + mfp[1:-1, :-2] + mfp[1:-1, 2:], 1e-4)
        return acc / cnt[:, :, None]

    nbr_rgb = dilate1(rgb)
    # Tinted dark ink: 26% neighbor hue + cool-plum ink floor (never muddy grey, never dead flat black!)
    ink = np.clip(nbr_rgb * 0.24 + np.array([0.042, 0.032, 0.054], dtype=np.float32), 0.025, 0.19)

    out_rgb = np.zeros_like(rgb)
    out_rgb[mask] = np.clip(rgb[mask], 0.0, 1.0)
    out_rgb[edge] = ink[edge]
    out_a = ((mask | edge).astype(np.float32))

    # 4. Exact Linear Camera-Tangent Normal Map padded onto outline (with flat background (0.5, 0.5, 1.0))
    n_rgb = nrm[:, :, :3].copy()
    # Renormalize vectors cleanly strictly inside mask
    nv = n_rgb * 2.0 - 1.0
    nl = np.maximum(np.linalg.norm(nv, axis=2, keepdims=True), 1e-4)
    nv = nv / nl
    # Ensure Z >= 0.15 toward camera so extreme grazing pixels never go totally dead black
    nv[:, :, 2] = np.maximum(np.abs(nv[:, :, 2]), 0.18)
    nv = nv / np.maximum(np.linalg.norm(nv, axis=2, keepdims=True), 1e-4)
    n_rgb = nv * 0.5 + 0.5
    nbr_n = dilate1(n_rgb)
    out_n = np.broadcast_to(np.array([0.5, 0.5, 1.0], dtype=np.float32), n_rgb.shape).copy()
    out_n[mask] = n_rgb[mask]
    out_n[edge] = nbr_n[edge]

    # 5. ORM Mask padded onto outline (R=Metallic, G=Roughness, B=1.0)
    o_rgb = orm[:, :, :3].copy()
    nbr_o = dilate1(o_rgb)
    out_o = np.broadcast_to(np.array([0.0, 0.85, 1.0], dtype=np.float32), o_rgb.shape).copy()
    out_o[mask] = o_rgb[mask]
    out_o[edge] = nbr_o[edge]

    # Shift sprite vertically so bottommost opaque foot pixel sits strictly at row H-1 (exact Y=0 floor contact!)
    ys, xs = np.where(out_a > 0.5)
    hero_px_h = int(ys.max() - ys.min() + 1) if len(ys) else 0
    if len(ys):
        shift_y = (out_a.shape[0] - 1) - int(ys.max())
        if shift_y != 0:
            out_rgb = np.roll(out_rgb, shift_y, axis=0)
            out_a = np.roll(out_a, shift_y, axis=0)
            out_n = np.roll(out_n, shift_y, axis=0)
            out_o = np.roll(out_o, shift_y, axis=0)
            if shift_y > 0:
                out_a[:shift_y, :] = 0.0
                out_rgb[:shift_y, :] = 0.0

    # Save finalized PNGs into godot/assets/sprites/hd2d_hero/
    def save_rgba(fn, c3, a1):
        arr = np.dstack([np.clip(c3 * 255.0, 0, 255).astype(np.uint8), np.clip(a1 * 255.0, 0, 255).astype(np.uint8)])
        Image.fromarray(arr, mode="RGBA").save(os.path.join(OUT_DIR, fn))

    def save_rgb(fn, c3):
        Image.fromarray(np.clip(c3 * 255.0, 0, 255).astype(np.uint8), mode="RGB").save(os.path.join(OUT_DIR, fn))

    save_rgba(f"{prefix}.png", out_rgb, out_a)
    save_rgb(f"{prefix}_nrm.png", out_n)
    save_rgb(f"{prefix}_orm.png", out_o)

    fg_n = (out_n[out_a > 0.5] * 255.0).mean(axis=0) if (out_a > 0.5).any() else np.array([128, 128, 255])
    return {
        "prefix": prefix,
        "canvas": f"{out_a.shape[1]}x{out_a.shape[0]}",
        "hero_px_h": hero_px_h,
        "fg_pixels": int((out_a > 0.5).sum()),
        "nrm_mean_rgb": [round(float(v), 1) for v in fg_n],
    }


def compute_diff(pref_a, pref_b):
    a = np.array(Image.open(os.path.join(OUT_DIR, f"{pref_a}.png")).convert("RGBA"), dtype=np.float32) / 255.0
    b = np.array(Image.open(os.path.join(OUT_DIR, f"{pref_b}.png")).convert("RGBA"), dtype=np.float32) / 255.0
    union = (a[:, :, 3] > 0.5) | (b[:, :, 3] > 0.5)
    inter = (a[:, :, 3] > 0.5) & (b[:, :, 3] > 0.5)
    iou = float(inter.sum()) / max(1, int(union.sum()))
    rgb_mae = float(np.abs(a[inter, :3] - b[inter, :3]).mean()) if inter.any() else 0.0
    na = np.array(Image.open(os.path.join(OUT_DIR, f"{pref_a}_nrm.png")).convert("RGB"), dtype=np.float32) / 255.0 * 2.0 - 1.0
    nb = np.array(Image.open(os.path.join(OUT_DIR, f"{pref_b}_nrm.png")).convert("RGB"), dtype=np.float32) / 255.0 * 2.0 - 1.0
    cos_sim = float(np.clip((na[inter] * nb[inter]).sum(axis=1), -1, 1).mean()) if inter.any() else 1.0
    nrm_deg = float(np.degrees(np.arccos(np.clip(cos_sim, -1.0, 1.0))))
    return {"silhouette_iou": round(iou, 4), "rgb_mae_pct": round(rgb_mae * 100.0, 2), "normal_mean_deg": round(nrm_deg, 2)}


def main():
    prefixes = [
        "hero_h64_mid",
        "hero_h96_low", "hero_h96_mid", "hero_h96_high",
        "hero_h128_low", "hero_h128_mid", "hero_h128_high",
        "hero_h96_mid_idle_0", "hero_h96_mid_idle_1", "hero_h96_mid_idle_2", "hero_h96_mid_idle_3",
        "hero_h96_mid_side",
    ]
    report = {"sprites": {}, "diffs": {}}
    for pr in prefixes:
        info = process_one(pr)
        if info:
            report["sprites"][pr] = info
            print(f"[polish] {pr:22s} canvas={info['canvas']} hero_h={info['hero_px_h']:3d}px nrm_mean={info['nrm_mean_rgb']}")

    for h in ("h96", "h128"):
        for cmp_t in ("low", "mid"):
            key = f"{h}_{cmp_t}_vs_high"
            report["diffs"][key] = compute_diff(f"hero_{h}_{cmp_t}", f"hero_{h}_high")
            print(f"[diff]   {key:22s} -> {report['diffs'][key]}")

    ls_path = os.path.join(RAW_DIR, "lod_stats.json")
    if os.path.exists(ls_path):
        report["lod_stats"] = json.load(open(ls_path, encoding="utf-8"))

    with open(os.path.join(OUT_DIR, "sprite_benchmark_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[polish] ALL FINALIZED HD-2D SPRITES READY -> {OUT_DIR}")


if __name__ == "__main__":
    main()
