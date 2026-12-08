#!/usr/bin/env python3
"""Build Isolated Cathedral HD-2D V6 Native Pixel-Art & Physically-Motivated PBR Texture Suite.

Strict Isolation:
  - Outputs ONLY to godot/assets/textures/cathedral_v6/ and art_sources/benchmark_v6/.
  - NEVER touches godot/assets/textures/benchmark_v4/, cathedral_v2/, or V4 locked specs.

PBR Discipline (V5 Amendment 3 — NO noisy Sobel grain across smooth dressed stone!):
  - Structural mortar joints & carved bevels are isolated via multi-scale morphological dark-valley detection
    and edge-aware bilateral luminance relief, while flat dressed stone interiors stay calm & flat in Normal map.
  - Roughness differentiates foot-worn stone faces (0.72-0.82) vs rough fractured edges (0.86-0.94) vs dusty mortar (0.95-0.98).
  - AO isolates deep joint crevices cleanly without adding cartoon black outlines to flat faces.
  - Strictly neutral weathered limestone Albedo — ZERO baked purple ambient wash!
"""
from __future__ import annotations

import json
import pathlib
import shutil
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
sys.path.insert(0, str(ROOT / "tools/v5"))

from build_art_master_gate_board import build_gate_package, cluster_coherent_384  # noqa: E402
from pixel_grid_craft import audit_albedo_metrics, reconstruct_pixel_grid, refine_per_material_palette  # noqa: E402

RAW_V5 = ROOT / "art_sources/benchmark_v5/references/ai_art_masters"
EDIT_V5 = ROOT / "art_sources/benchmark_v5/editable_masters"
MOSS_V5 = ROOT / "art_sources/benchmark_v5/masks/moss_colonies"
REV_V6 = ROOT / "reviews/benchmark_v6"
OUT_TEX = ROOT / "godot/assets/textures/cathedral_v6"


def calibrate_stone_albedo(
    rgb: np.ndarray,
    target_p50: float,
    sat_scale: float = 1.0,
    highlight_cap: float = 212.0,
    purple_suppress: float = 0.0,
) -> np.ndarray:
    """Gently harmonize stone master value & chroma while preserving crisp pixel clusters."""
    f = rgb.astype(np.float32)
    lum = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]
    cur_p50 = float(np.median(lum))
    gain = target_p50 / max(cur_p50, 1.0)
    # Apply value gain around neutral black floor (16) so mortar doesn't crush
    f = 16.0 + (f - 16.0) * gain
    if sat_scale != 1.0:
        l2 = (0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2])[:, :, None]
        f = l2 + (f - l2) * sat_scale
    if purple_suppress > 0.0:
        # Neutralize accidental lavender tint if B & R both exceed G
        excess_rb = np.maximum(0.0, np.minimum(f[:, :, 0], f[:, :, 2]) - f[:, :, 1])
        f[:, :, 0] -= excess_rb * purple_suppress * 0.6
        f[:, :, 2] -= excess_rb * purple_suppress
    # Soft knee compression above highlight_cap to prevent harsh bright glare under direct lighting
    l3 = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]
    over = np.maximum(0.0, l3 - highlight_cap)
    if over.max() > 0.1:
        scale_hi = (highlight_cap + over * 0.35) / np.maximum(l3, 1.0)
        f *= np.where(l3 > highlight_cap, scale_hi, 1.0)[:, :, None]
    return np.clip(np.round(f), 14, 232).astype(np.uint8)


def derive_stone_pbr_independent(
    albedo: np.ndarray,
    wrap_x: bool = True,
    wrap_y: bool = True,
    is_floor: bool = False,
    normal_relief: float = 1.65,
    rough_face_lo: float = 0.78,
    rough_face_hi: float = 0.90,
    rough_mortar: float = 0.96,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Derive physically-motivated Normal, Roughness & AO maps respecting V5 Amendment 3:
    - Smooth dressed stone faces remain calm/flat in Normal map (zero noisy sand-grain!)
    - Structural joints, recessed seams & chipped stone bevels carry deliberate crisp relief!
    """
    h, w, _ = albedo.shape
    lum = (0.299 * albedo[:, :, 0] + 0.587 * albedo[:, :, 1] + 0.114 * albedo[:, :, 2]).astype(np.float32) / 255.0

    # 1. Isolate true structural mortar joints & deep pits via Black-Hat morphological valley extraction
    lum_u8 = np.clip(lum * 255.0, 0, 255).astype(np.uint8)
    pad = 12
    bmode_x = cv2.BORDER_WRAP if wrap_x else cv2.BORDER_REPLICATE
    bmode_y = cv2.BORDER_WRAP if wrap_y else cv2.BORDER_REPLICATE
    lp = cv2.copyMakeBorder(lum_u8, pad, pad, 0, 0, bmode_y)
    lp = cv2.copyMakeBorder(lp, 0, 0, pad, pad, bmode_x)

    # Structural valley at stone-joint scale (k=11) + fine bevel crevice (k=5)
    bh_wide = cv2.morphologyEx(lp, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    bh_fine = cv2.morphologyEx(lp, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    bh_w = bh_wide[pad:-pad, pad:-pad].astype(np.float32) / 255.0
    bh_f = bh_fine[pad:-pad, pad:-pad].astype(np.float32) / 255.0

    # Joint mask: strong ONLY where dark mortar valleys or deep carved crevices actually exist!
    joint_mask = np.clip((bh_w * 0.65 + bh_f * 0.45 - 0.045) / 0.16, 0.0, 1.0)
    # Smooth slightly for clean bevel shoulders at block edges
    jp = cv2.copyMakeBorder(joint_mask, 4, 4, 0, 0, bmode_y)
    jp = cv2.copyMakeBorder(jp, 0, 0, 4, 4, bmode_x)
    joint_soft = cv2.GaussianBlur(jp, (0, 0), 1.15)[4:-4, 4:-4]

    # 2. Gentle meso surface height: bilateral-smoothed stone face relief (flat faces stay flat!)
    lp_f = cv2.copyMakeBorder(lum, 8, 8, 0, 0, bmode_y)
    lp_f = cv2.copyMakeBorder(lp_f, 0, 0, 8, 8, bmode_x)
    meso = cv2.bilateralFilter(lp_f.astype(np.float32), d=7, sigmaColor=0.09, sigmaSpace=2.2)[8:-8, 8:-8]
    # Remove tiny 1px chatter inside flat zones by thresholding local variation
    meso_blur = cv2.GaussianBlur(cv2.copyMakeBorder(meso, 4, 4, 4, 4, cv2.BORDER_REPLICATE), (0, 0), 1.5)[4:-4, 4:-4]
    micro_delta = meso - meso_blur
    # Gate micro relief so flat interior faces stay 85% flat while real chisel/sediment ledges read crisply
    micro_gated = np.sign(micro_delta) * np.maximum(0.0, np.abs(micro_delta) - 0.018) * 1.4

    # Composite physical height field: recessed mortar joints (-0.75) + gentle meso stone crown (+0.25)
    height = 0.78 - joint_soft * 0.68 + (meso_blur - float(meso_blur.mean())) * 0.24 + micro_gated * 0.40
    hp = cv2.copyMakeBorder(height.astype(np.float32), 2, 2, 0, 0, bmode_y)
    hp = cv2.copyMakeBorder(hp, 0, 0, 2, 2, bmode_x)
    gx = cv2.Sobel(hp, cv2.CV_32F, 1, 0, ksize=3)[2:-2, 2:-2] * normal_relief
    gy = cv2.Sobel(hp, cv2.CV_32F, 0, 1, ksize=3)[2:-2, 2:-2] * normal_relief

    # OpenGL tangent-space normal convention for Godot (+X right, +Y down in texture UV -> -gy for Y-up!)
    nx = -gx
    ny = -gy
    nz = np.ones_like(nx)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    nrm_rgb = np.stack([
        (nx * inv_len * 0.5 + 0.5) * 255.0,
        (ny * inv_len * 0.5 + 0.5) * 255.0,
        (nz * inv_len * 0.5 + 0.5) * 255.0,
    ], axis=2)
    normal_u8 = np.clip(np.round(nrm_rgb), 0, 255).astype(np.uint8)

    # 3. Physically-motivated Roughness Map
    #    - Floors: worn smooth stone centers slightly sleeker (rough_face_lo) to catch subtle grazing candlelight/stained glass!
    #    - Mortar & fractured edges: matte dusty roughness (rough_mortar)
    edge_mag = np.clip(np.sqrt(gx * gx + gy * gy) * 1.2, 0.0, 1.0)
    # Foot-traffic / smooth dressed wear correlates with calmer bright flat faces away from joints
    smooth_wear = np.clip((lum - 0.30) / 0.35, 0.0, 1.0) * (1.0 - joint_soft) * (1.0 - edge_mag * 0.6)
    if is_floor:
        rgh = rough_face_hi - smooth_wear * (rough_face_hi - rough_face_lo)
    else:
        rgh = rough_face_hi - smooth_wear * ((rough_face_hi - rough_face_lo) * 0.65)
    rgh = rgh * (1.0 - joint_soft) + rough_mortar * joint_soft + edge_mag * 0.04
    rough_u8 = np.clip(np.round(rgh * 255.0), 160, 252).astype(np.uint8)

    # 4. Clean Ambient Occlusion Map (crevices dark 0.56-0.78, open stone faces bright 0.94-1.00)
    ao = 1.0 - joint_soft * 0.42 - np.clip(bh_w * 0.45, 0.0, 0.16)
    ao_u8 = np.clip(np.round(ao * 255.0), 120, 255).astype(np.uint8)
    return normal_u8, rough_u8, ao_u8


def write_import_preset(png_path: pathlib.Path, is_normal: bool = False, is_data: bool = False) -> None:
    """Write lossless mipmapped Godot 4.7 .import sidecar so pixel-art clusters NEVER suffer muddy BC compression."""
    imp_path = png_path.with_suffix(".png.import")
    res_path = "res://" + png_path.relative_to(ROOT / "godot").as_posix()
    normal_val = 1 if is_normal else 0
    srgb_val = 2 if (is_normal or is_data) else 0  # 0=Detect(sRGB), 2=Linear
    txt = f"""[remap]

importer="texture"
type="CompressedTexture2D"
path="res://.godot/imported/{png_path.name}-v6.ctex"
metadata={{
"vram_texture": false
}}

[deps]

source_file="{res_path}"

[params]

compress/mode=0
compress/high_quality=false
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
compress/normal_map={normal_val}
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/channel_remap/red=0
process/channel_remap/green=1
process/channel_remap/blue=2
process/channel_remap/alpha=3
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=0
"""
    # Only write if missing or stale (Godot --import regenerates uid/ctex cleanly while honoring params!)
    if not imp_path.exists():
        imp_path.write_text(txt, encoding="utf-8")


def save_pbr_set(
    prefix: str,
    albedo: np.ndarray,
    normal: np.ndarray,
    rough: np.ndarray,
    ao: np.ndarray,
) -> dict:
    p_alb = OUT_TEX / f"{prefix}_albedo.png"
    p_nrm = OUT_TEX / f"{prefix}_normal.png"
    p_rgh = OUT_TEX / f"{prefix}_roughness.png"
    p_ao = OUT_TEX / f"{prefix}_ao.png"
    Image.fromarray(albedo, "RGB").save(p_alb, optimize=True)
    Image.fromarray(normal, "RGB").save(p_nrm, optimize=True)
    Image.fromarray(rough, "L").save(p_rgh, optimize=True)
    Image.fromarray(ao, "L").save(p_ao, optimize=True)
    write_import_preset(p_alb, is_normal=False, is_data=False)
    write_import_preset(p_nrm, is_normal=True, is_data=True)
    write_import_preset(p_rgh, is_normal=False, is_data=True)
    write_import_preset(p_ao, is_normal=False, is_data=True)
    m = audit_albedo_metrics(albedo, wrap_x=True, wrap_y=True)
    return {
        "prefix": prefix,
        "res": [albedo.shape[1], albedo.shape[0]],
        "albedo_metrics": m,
        "rough_range": [round(float(rough.min()) / 255.0, 3), round(float(rough.max()) / 255.0, 3)],
        "ao_range": [round(float(ao.min()) / 255.0, 3), round(float(ao.max()) / 255.0, 3)],
    }


def make_aged_cathedral_oak(sz: int = 256) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Handcrafted stepped pixel-art dark aged cathedral oak planks for lecterns & prie-dieu kneelers."""
    rng = np.random.default_rng(606)
    y, x = np.mgrid[0:sz, 0:sz].astype(np.float32)
    # 4 vertical hand-hewn oak planks with subtle stepped grain clusters
    plank_w = sz // 4
    plank_id = (x // plank_w).astype(np.int32)
    px_local = x % plank_w
    plank_bias = np.array([-4.0, 3.0, -2.0, 4.0])[plank_id]
    # Coherent wavy grain bands quantized into crisp pixel steps
    wave = np.sin(y * 0.065 + plank_id * 1.9 + np.sin(x * 0.14 + plank_id) * 1.4) * 0.5
    grain = np.sin((px_local * 0.42 + wave * 3.2)) * 0.5 + 0.5
    grain_q = np.floor(grain * 4.0) / 4.0
    seam = ((px_local == 0) | (px_local == plank_w - 1)).astype(np.float32)

    base_r = 66.0 + grain_q * 20.0 + plank_bias - seam * 34.0
    base_g = 48.0 + grain_q * 15.0 + plank_bias * 0.8 - seam * 26.0
    base_b = 35.0 + grain_q * 10.0 + plank_bias * 0.6 - seam * 18.0
    # Subtle stepped horizontal age checks
    for _ in range(18):
        cy = int(rng.integers(4, sz - 4))
        cx0 = int(rng.integers(2, sz - 18))
        clen = int(rng.integers(6, 16))
        base_r[cy, cx0:cx0 + clen] -= 10
        base_g[cy, cx0:cx0 + clen] -= 8
        base_b[cy, cx0:cx0 + clen] -= 6
    alb = np.clip(np.stack([base_r, base_g, base_b], axis=2), 18, 128).astype(np.uint8)
    nrm, rgh, ao = derive_stone_pbr_independent(alb, True, True, False, 1.35, 0.72, 0.86, 0.94)
    return alb, nrm, rgh, ao


def make_illuminated_parchment(sz: int = 128) -> np.ndarray:
    """Crisp pixel-art open liturgical manuscript pages (aged vellum, dark ink lines, crimson/gold rubric initials)."""
    arr = np.full((sz, sz, 3), [204, 188, 152], dtype=np.uint8)
    # Aged margin shading & center spine gutter
    for x in range(sz):
        d_edge = min(x, sz - 1 - x)
        d_mid = abs(x - sz // 2)
        if d_edge < 6:
            arr[:, x] = np.clip(arr[:, x].astype(np.int32) - (6 - d_edge) * 7, 40, 220)
        if d_mid < 5:
            arr[:, x] = np.clip(arr[:, x].astype(np.int32) - (5 - d_mid) * 18, 30, 220)
    # Two-page medieval rubricated text blocks
    for x0, x1 in ((10, sz // 2 - 7), (sz // 2 + 7, sz - 10)):
        # Illuminated crimson + gold drop cap on left page top
        if x0 < 30:
            arr[14:30, x0:x0 + 14] = [128, 38, 44]
            arr[16:28, x0 + 2:x0 + 12] = [194, 158, 72]
            arr[19:25, x0 + 4:x0 + 10] = [108, 32, 38]
        for row in range(14, sz - 14, 6):
            rx0 = x0 + (17 if (x0 < 30 and row < 32) else 0)
            arr[row:row + 2, rx0:x1] = [62, 52, 46]
            if row % 18 == 2:
                arr[row:row + 2, rx0:min(rx0 + 10, x1)] = [138, 42, 46]
    return arr


def main() -> int:
    OUT_TEX.mkdir(parents=True, exist_ok=True)
    REV_V6.mkdir(parents=True, exist_ok=True)
    manifest = {"version": "cathedral_v6_draft", "textures": [], "moss_atlas": []}

    # 1. Reconstruct newly generated V6 Monumental Sun-Eye Floor Medallion (512x512 centered architectural inlay!)
    #    Note: v6_column_carved_limestone_sunburst_raw.png rendered as a 2D elevation reference (great architectural
    #    study for blind-arcade stonework & stone capitals, NOT a seamless 3D cylinder wrap!). For seamless 3D
    #    compound piers, carved archivolts, capitals, altar & steps we use our verified seamless dressed limestone
    #    master (Wall C v2 cool-neutralized to match Wall A v2) -> ZERO painted mini-arches, ZERO pipe stripes!
    med_raw = RAW_V5 / "v6_sun_eye_floor_medallion_sunburst_raw.png"
    if not med_raw.is_file():
        raise FileNotFoundError(f"Missing V6 medallion raw master: {med_raw}")

    # Reconstruct centered 512x512 Sun-Eye Floor Medallion (NO tile seam shifting — centered architectural inlay!)
    med_hi = np.asarray(Image.open(med_raw).convert("RGB"))
    med_bgr = cv2.cvtColor(med_hi, cv2.COLOR_RGB2BGR)
    med_coh = cv2.cvtColor(cv2.bilateralFilter(med_bgr, d=5, sigmaColor=18.0, sigmaSpace=1.8), cv2.COLOR_BGR2RGB)
    med_512 = reconstruct_pixel_grid(med_coh, 512, 512, dark_bias=0.30, hi_bias=0.40, dark_thresh=26.0, hi_thresh=34.0)
    med_ref, _, _ = refine_per_material_palette(med_512, n_colors=36, wrap_x=False, wrap_y=False, clean_passes=2, protect_contrast=30.0)
    Image.fromarray(med_ref, "RGB").save(EDIT_V5 / "v6_sun_eye_floor_medallion_512_refined.png", optimize=True)

    # 2. Load Approved V5 Seamless Stone & Floor Masters
    wall_a_v2 = np.asarray(Image.open(EDIT_V5 / "v5_wall_A_v2_sedimentary_sunburst_384_native_refined.png").convert("RGB"))
    wall_b = np.asarray(Image.open(EDIT_V5 / "v5_wall_cand_B_abbey_chiseled_sunburst_384_native_refined.png").convert("RGB"))
    wall_c_v2 = np.asarray(Image.open(EDIT_V5 / "v5_wall_cand_C_v2_sunburst_384_native_refined.png").convert("RGB"))
    floor_b_v2 = np.asarray(Image.open(EDIT_V5 / "v5_floor_B_v2_ceremonial_sunburst_384_native_refined.png").convert("RGB"))
    floor_c_v2 = np.asarray(Image.open(EDIT_V5 / "v5_floor_C_v2_slate_sunburst_384_native_refined.png").convert("RGB"))

    # Neutralize Wall C v2 warm ochre cast gently into cool cathedral dressed limestone for piers/archivolts/altar
    def cool_neutralize(rgb: np.ndarray, r_mul: float = 0.94, g_mul: float = 0.99, b_mul: float = 1.07) -> np.ndarray:
        f = rgb.astype(np.float32)
        f[:, :, 0] *= r_mul
        f[:, :, 1] *= g_mul
        f[:, :, 2] *= b_mul
        return np.clip(np.round(f), 0, 255).astype(np.uint8)

    col_stone = cool_neutralize(wall_c_v2, 0.93, 0.99, 1.08)

    # 3. Harmonize Neutral Limestone Albedo Values (ZERO baked purple tint, cohesive architectural hierarchy!)
    #    - Main Sanctuary Wall (Wall A v2): calm cool-slate midtone (p50=114)
    alb_wall_main = calibrate_stone_albedo(wall_a_v2, target_p50=114.0, sat_scale=0.90, highlight_cap=196.0, purple_suppress=0.5)
    #    - Weathered Side-Aisle Wall (Wall B): ancient chiseled abbey limestone (p50=106)
    alb_wall_weath = calibrate_stone_albedo(wall_b, target_p50=106.0, sat_scale=0.92, highlight_cap=190.0, purple_suppress=0.5)
    #    - Column & Compound Pier Limestone: matte cool dressed ashlar (p50=116, ZERO glossy pipe stripes!)
    alb_col = calibrate_stone_albedo(col_stone, target_p50=116.0, sat_scale=0.68, highlight_cap=194.0, purple_suppress=0.6)
    #    - Carved Archivolts / Capitals / Altar Stone: crisp finely-dressed pale limestone trim (p50=128)
    alb_trim = calibrate_stone_albedo(col_stone, target_p50=128.0, sat_scale=0.62, highlight_cap=206.0, purple_suppress=0.6)
    #    - Ceremonial Floor B v2 (Nave runner & Dais): calm solemn limestone + restrained sandstone quatrefoil (p50=112)
    alb_fl_cer = calibrate_stone_albedo(floor_b_v2, target_p50=112.0, sat_scale=0.88, highlight_cap=186.0, purple_suppress=0.4)
    #    - Side-Aisle Floor C v2 (Iron-Slate): solemn dark iron-slate broad flagstones (p50=86)
    alb_fl_slate = calibrate_stone_albedo(floor_c_v2, target_p50=86.0, sat_scale=0.90, highlight_cap=164.0, purple_suppress=0.5)
    #    - Central Combat Plaza (Calm readable dressed limestone derived cleanly from Floor C v2 geometry!): p50=104
    alb_fl_combat = calibrate_stone_albedo(floor_c_v2, target_p50=104.0, sat_scale=0.80, highlight_cap=174.0, purple_suppress=0.5)
    #    - Monumental Sun-Eye Combat Medallion (8.4m x 8.4m centerpiece): harmonized to Floor Combat (p50=108)
    alb_fl_med = calibrate_stone_albedo(med_ref, target_p50=108.0, sat_scale=0.86, highlight_cap=184.0, purple_suppress=0.4)
    #    - Dais Step Treads & Risers: worn cool dressed stone (p50=110)
    alb_steps = calibrate_stone_albedo(col_stone, target_p50=110.0, sat_scale=0.65, highlight_cap=188.0, purple_suppress=0.5)

    # 4. Derive Independent Physically-Motivated PBR Maps & Export
    stone_jobs = [
        ("v6_wall_main",            alb_wall_main,  True,  True,  False, 1.55, 0.80, 0.92, 0.96),
        ("v6_wall_weathered",       alb_wall_weath, True,  True,  False, 1.75, 0.82, 0.94, 0.97),
        ("v6_column_stone",         alb_col,        True,  True,  False, 1.45, 0.82, 0.93, 0.96),
        ("v6_carved_trim",          alb_trim,       True,  True,  False, 1.50, 0.78, 0.90, 0.95),
        ("v6_floor_ceremonial",     alb_fl_cer,     True,  True,  True,  1.45, 0.72, 0.86, 0.96),
        ("v6_floor_slate",          alb_fl_slate,   True,  True,  True,  1.40, 0.74, 0.88, 0.96),
        ("v6_floor_combat_calm",    alb_fl_combat,  True,  True,  True,  1.25, 0.75, 0.87, 0.96),
        ("v6_floor_medallion",      alb_fl_med,     False, False, True,  1.40, 0.72, 0.86, 0.96),
        ("v6_step_stone",           alb_steps,      True,  True,  True,  1.50, 0.76, 0.88, 0.96),
    ]
    for pref, alb, wx, wy, is_fl, nrel, rlo, rhi, rmor in stone_jobs:
        nrm, rgh, ao = derive_stone_pbr_independent(alb, wx, wy, is_fl, nrel, rlo, rhi, rmor)
        info = save_pbr_set(pref, alb, nrm, rgh, ao)
        manifest["textures"].append(info)
        print(f"[V6 PBR] {pref:24s} | lum_p50={info['albedo_metrics']['lum_p05_p50_p95'][1]:5.1f} | rough={info['rough_range']} | ao={info['ao_range']}")

    # 5. Aged Oak Timber & Illuminated Parchment for Ecclesiastical Props
    oak_a, oak_n, oak_r, oak_ao = make_aged_cathedral_oak(256)
    manifest["textures"].append(save_pbr_set("v6_wood_oak", oak_a, oak_n, oak_r, oak_ao))
    parch = make_illuminated_parchment(128)
    p_parch = OUT_TEX / "v6_parchment_albedo.png"
    Image.fromarray(parch, "RGB").save(p_parch, optimize=True)
    write_import_preset(p_parch)

    # 6. Copy & Harmonize All 8 Verified Independent Multi-Scale Moss Colonies (RGBA + Alpha Masks!)
    moss_ids = [
        "moss_01_clump_large", "moss_02_clump_medium", "moss_03_wall_base", "moss_04_pier_plinth",
        "moss_05_seam_horiz", "moss_06_seam_corner", "moss_07_vertical_sill", "moss_08_vertical_corner",
    ]
    for mid in moss_ids:
        src_rgba = MOSS_V5 / f"{mid}_rgba.png"
        src_mask = MOSS_V5 / f"{mid}_alpha_mask.png"
        im = Image.open(src_rgba).convert("RGBA")
        arr = np.asarray(im).copy()
        # Gently calm overly neon bright tips by ~6% saturation so moss integrates naturally under 3D Forward+ lights!
        rgb_f = arr[:, :, :3].astype(np.float32)
        lum = (0.299 * rgb_f[:, :, 0] + 0.587 * rgb_f[:, :, 1] + 0.114 * rgb_f[:, :, 2])[:, :, None]
        rgb_f = lum + (rgb_f - lum) * 0.90
        rgb_f *= 0.94
        arr[:, :, :3] = np.clip(np.round(rgb_f), 0, 245).astype(np.uint8)
        dst_rgba = OUT_TEX / f"v6_{mid}_rgba.png"
        dst_mask = OUT_TEX / f"v6_{mid}_alpha_mask.png"
        Image.fromarray(arr, "RGBA").save(dst_rgba, optimize=True)
        shutil.copy2(src_mask, dst_mask)
        write_import_preset(dst_rgba)
        write_import_preset(dst_mask, is_data=True)
        manifest["moss_atlas"].append({"id": mid, "res": [arr.shape[1], arr.shape[0]]})
    print(f"[V6 MOSS] exported {len(moss_ids)} independent RGBA moss colonies + alpha masks -> {OUT_TEX}")

    (OUT_TEX / "v6_texture_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
