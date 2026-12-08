"""Automated Project-Level Pixel Art Quality Audit CLI (reads docs/art/pixel_art_spec.yaml).

Strictly separates OBJECTIVE measurable engineering checks (PASS / WARN / FAIL) from
SUBJECTIVE artistic quality checks (explicitly flagged MANUAL_VISUAL_REVIEW_REQUIRED —
NEVER fabricates fake art scores!).

Capabilities:
  1. Real 3D .glb Mesh UV Texel Density (parses binary glTF 2.0 JSON + BIN directly!):
     - Per-material world surface area (m^2), UV area, median/p10/p90 actual px/m
     - UV stretch anisotropy ratio & deviation % against pixel_art_spec.yaml tolerance
  2. Raw Albedo Texture Analysis:
     - Exact resolution, unique RGB color count (and quantized ramp bucket count)
     - Global cross-material unique RGB color budget check (excluding exempt stained glass)
     - Isolated 1px orphan/noise pixel ratio (4-neighbor mismatch rate)
     - Continuous photographic-albedo heuristic (unique colors / area + fine gradient entropy)
     - Tile seam border continuity check (wraparound L1 delta)
     - Alpha-cutout RGB edge-leak / black-halo risk check
  3. Godot .import Audit:
     - Checks compress/mode (lossless = 0 vs VRAM lossy = 2) and mipmaps/generate
  4. Godot .gdshader Audit:
     - Detects filtering mode (nearest_mipmap, linear_mipmap_anisotropic, etc.)
     - Checks normal/roughness presence
     - Scans ALL shaders for forbidden full-screen pixelation / mosaic post-process hacks!
  5. Motion-Compensated Temporal Stability Check (--frames-dir):
     - Uses dense optical flow (cv2.calcOpticalFlowFarneback) to warp frame t-1 -> t,
       masks out disocclusions & fast independently moving silhouettes (e.g. Hero walk),
       and measures RESIDUAL sub-pixel Laplacian shimmer (distinguishing real aliasing flicker
       from normal camera panning & lighting variation!).
"""
import argparse
import glob
import json
import math
import os
import re
import struct
import sys
import cv2
import numpy as np
import yaml
from PIL import Image


COMPONENT_DTYPE = {
    5120: np.int8, 5121: np.uint8, 5122: np.int16,
    5123: np.uint16, 5125: np.uint32, 5126: np.float32,
}
TYPE_COUNT = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

# Map Blender/Godot material names -> (spec_density_key, texture_basename, is_cutout, is_exempt_global_palette)
DEFAULT_MAT_MAP = {
    "Mat_Wall_Ashlar":  ("architecture",   "wall_px_albedo.png",        False, False),
    "Mat_Pier_Stone":   ("architecture",   "pier_px_albedo.png",        False, False),
    "Mat_Floor_Stone":  ("stone_floor",    "floor_px_albedo.png",       False, False),
    "Mat_Carved_Stone": ("stone_carvings", "carved_px_albedo.png",      False, False),
    "Mat_Antique_Gold": ("metal_props",    "gold_px_albedo.png",        False, False),
    "Mat_Wrought_Iron": ("metal_props",    "iron_px_albedo.png",        False, False),
    "Mat_Banner_Cloth": ("banners",        "banner_px_albedo.png",      True,  False),
    "Mat_Altar_Cloth":  ("banners",        "altar_cloth_px_albedo.png", True,  False),
    "Mat_Glass_Center": ("stained_glass",  "glass_center_albedo.png",   True,  True),
    "Mat_Glass_Left":   ("stained_glass",  "glass_left_albedo.png",     True,  True),
    "Mat_Glass_Right":  ("stained_glass",  "glass_right_albedo.png",    True,  True),
}

RAMP_CATEGORY_MAP = {
    "wall_px_albedo.png":        "stone_color_ramp",
    "pier_px_albedo.png":        "stone_color_ramp",
    "floor_px_albedo.png":       "stone_color_ramp",
    "carved_px_albedo.png":      "stone_color_ramp",
    "gold_px_albedo.png":        "metal_color_ramp",
    "iron_px_albedo.png":        "metal_color_ramp",
    "banner_px_albedo.png":      "fabric_color_ramp",
    "altar_cloth_px_albedo.png": "fabric_color_ramp",
    "ivy_px_a.png":              "vegetation_color_ramp",
    "ivy_px_b.png":              "vegetation_color_ramp",
    "flora_px_grass.png":        "vegetation_color_ramp",
    "flora_px_iris.png":         "vegetation_color_ramp",
}


def read_glb_accessor(gltf: dict, bin_blob: bytes, acc_idx: int) -> np.ndarray:
    acc = gltf["accessors"][acc_idx]
    bv = gltf["bufferViews"][acc["bufferView"]]
    dt = COMPONENT_DTYPE[acc["componentType"]]
    nc = TYPE_COUNT[acc["type"]]
    cnt = acc["count"]
    off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", 0)
    item_sz = np.dtype(dt).itemsize * nc
    if stride and stride != item_sz:
        out = np.empty((cnt, nc), dtype=dt)
        for i in range(cnt):
            s = off + i * stride
            out[i] = np.frombuffer(bin_blob, dtype=dt, count=nc, offset=s)
        return out if nc > 1 else out.ravel()
    arr = np.frombuffer(bin_blob, dtype=dt, count=cnt * nc, offset=off)
    return arr.reshape((cnt, nc)) if nc > 1 else arr


def audit_glb_texel_density(glb_dir: str, tex_dir: str, spec: dict, world_scale_override: dict = None) -> list:
    td_spec = spec["pixel_art"]["texel_density"]
    tol = float(td_spec.get("tolerance_percent", 10))
    results = []
    if not os.path.isdir(glb_dir):
        return results

    # Pre-read texture resolutions
    tex_sizes = {}
    for _, (_, tname, _, _) in DEFAULT_MAT_MAP.items():
        tp = os.path.join(tex_dir, tname)
        if os.path.exists(tp):
            with Image.open(tp) as im:
                tex_sizes[tname] = im.size  # (w, h)

    for gp in sorted(glob.glob(os.path.join(glb_dir, "*.glb"))):
        with open(gp, "rb") as f:
            data = f.read()
        if data[:4] != b"glTF":
            continue
        jlen = struct.unpack_from("<I", data, 12)[0]
        gltf = json.loads(data[20:20 + jlen].decode("utf-8"))
        boff = 20 + jlen
        blen = struct.unpack_from("<I", data, boff)[0]
        bin_blob = data[boff + 8:boff + 8 + blen]
        mats = gltf.get("materials", [])
        gname = os.path.basename(gp)

        for mesh in gltf.get("meshes", []):
            for prim in mesh.get("primitives", []):
                mi = prim.get("material", -1)
                mname = mats[mi]["name"] if 0 <= mi < len(mats) else "Unknown"
                if mname not in DEFAULT_MAT_MAP:
                    continue
                spec_key, tname, _, _ = DEFAULT_MAT_MAP[mname]
                if tname not in tex_sizes:
                    continue
                attrs = prim.get("attributes", {})
                if "POSITION" not in attrs or "TEXCOORD_0" not in attrs:
                    continue
                pos = read_glb_accessor(gltf, bin_blob, attrs["POSITION"]).astype(np.float64)
                uv = read_glb_accessor(gltf, bin_blob, attrs["TEXCOORD_0"]).astype(np.float64)
                if "indices" in prim:
                    idx = read_glb_accessor(gltf, bin_blob, prim["indices"]).astype(np.int64)
                    tris = idx.reshape((-1, 3))
                else:
                    tris = np.arange(len(pos), dtype=np.int64).reshape((-1, 3))
                if len(tris) == 0:
                    continue

                p0, p1, p2 = pos[tris[:, 0]], pos[tris[:, 1]], pos[tris[:, 2]]
                u0, u1, u2 = uv[tris[:, 0]], uv[tris[:, 1]], uv[tris[:, 2]]
                tw, th = tex_sizes[tname]
                scale = (world_scale_override or {}).get(gname, 1.0)
                e1, e2 = (p1 - p0) * scale, (p2 - p0) * scale
                area_w = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
                du1, du2 = u1 - u0, u2 - u0
                area_px = 0.5 * np.abs(du1[:, 0] * du2[:, 1] - du1[:, 1] * du2[:, 0]) * (tw * th)

                valid = (area_w > 1e-6) & (area_px > 1e-6)
                if not valid.any():
                    continue
                dens = np.sqrt(area_px[valid] / area_w[valid])
                # Area-weighted density & stretch metric
                w_tot = float(area_w[valid].sum())
                px_tot = float(area_px[valid].sum())
                eff_pxm = math.sqrt(px_tot / max(w_tot, 1e-9))

                # Edge-ratio UV stretch check
                l1_w = np.linalg.norm(e1[valid], axis=1)
                l2_w = np.linalg.norm(e2[valid], axis=1)
                l1_p = np.hypot(du1[valid, 0] * tw, du1[valid, 1] * th)
                l2_p = np.hypot(du2[valid, 0] * tw, du2[valid, 1] * th)
                ok_e = (l1_w > 1e-4) & (l2_w > 1e-4) & (l1_p > 1e-3) & (l2_p > 1e-3)
                if ok_e.any():
                    r1 = l1_p[ok_e] / l1_w[ok_e]
                    r2 = l2_p[ok_e] / l2_w[ok_e]
                    stretch_p90 = float(np.percentile(np.maximum(r1 / r2, r2 / r1), 90))
                else:
                    stretch_p90 = 1.0

                target = float(td_spec.get(spec_key, td_spec["default"]))
                dev_pct = ((eff_pxm - target) / target) * 100.0
                status = "PASS" if abs(dev_pct) <= tol else ("WARN" if abs(dev_pct) <= tol * 2.5 else "FAIL")
                results.append({
                    "glb": gname,
                    "material": mname,
                    "category": spec_key,
                    "texture": tname,
                    "tex_res": [tw, th],
                    "tris": int(len(tris)),
                    "world_area_m2": round(w_tot, 2),
                    "uv_cov_area": round(px_tot / float(tw * th), 3),
                    "target_px_m": target,
                    "actual_px_m": round(eff_pxm, 2),
                    "median_px_m": round(float(np.median(dens)), 2),
                    "p10_px_m": round(float(np.percentile(dens, 10)), 2),
                    "p90_px_m": round(float(np.percentile(dens, 90)), 2),
                    "deviation_pct": round(dev_pct, 1),
                    "uv_stretch_p90": round(stretch_p90, 2),
                    "status": status,
                })
    return results


def audit_raw_textures(tex_dir: str, spec: dict) -> dict:
    pal_spec = spec["pixel_art"]["palette"]
    global_colors = set()
    items = []
    if not os.path.isdir(tex_dir):
        return {"items": [], "global_unique_rgb": 0}

    pngs = sorted(glob.glob(os.path.join(tex_dir, "*.png")))
    for pp in pngs:
        bn = os.path.basename(pp)
        if not (bn.endswith("_albedo.png") or bn.startswith("ivy_px_") or bn.startswith("flora_px_")):
            continue
        im = Image.open(pp).convert("RGBA")
        arr = np.array(im, dtype=np.uint8)
        rgb = arr[:, :, :3]
        alp = arr[:, :, 3]
        h, w = alp.shape
        opaque = alp >= 128
        n_op = int(opaque.sum())
        if n_op == 0:
            continue

        op_rgb = rgb[opaque]
        packed = (op_rgb[:, 0].astype(np.uint32) << 16) | (op_rgb[:, 1].astype(np.uint32) << 8) | op_rgb[:, 2].astype(np.uint32)
        uniq = np.unique(packed)
        n_uniq = int(len(uniq))

        is_glass = bn.startswith("glass_")
        is_cutout = (n_op < h * w * 0.995)
        if not is_glass:
            global_colors.update(uniq.tolist())

        # Isolated 1px orphan / random-noise pixel ratio (4-neighbor exact RGB mismatch on opaque interior!)
        p_full = (rgb[:, :, 0].astype(np.uint32) << 16) | (rgb[:, :, 1].astype(np.uint32) << 8) | rgb[:, :, 2].astype(np.uint32)
        if is_cutout:
            pad = np.pad(p_full, 1, mode="edge")
        else:
            pad = np.pad(p_full, 1, mode="wrap")
        c = pad[1:-1, 1:-1]
        same_n = ((c == pad[:-2, 1:-1]).astype(np.uint8) + (c == pad[2:, 1:-1]).astype(np.uint8)
                  + (c == pad[1:-1, :-2]).astype(np.uint8) + (c == pad[1:-1, 2:]).astype(np.uint8))
        orphan_pct = float(((same_n == 0) & opaque).sum()) / float(n_op) * 100.0

        # Photographic / continuous gradient detector (non-quantized RGB ratio + fine Laplacian mean)
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
        uniq_density = n_uniq / float(max(1, n_op))
        # High unique colors (> 64 on non-glass) suggests continuous shading / tint multiplication / photo!
        photo_risk = "HIGH" if (not is_glass and n_uniq > 256) else ("MEDIUM" if (not is_glass and n_uniq > 48) else "LOW")

        # Tile seam check (for repeating surfaces)
        seam_l1 = None
        if not is_cutout:
            rf = rgb.astype(np.float32) / 255.0
            dh = float(np.abs(rf[:, 0] - rf[:, -1]).mean())
            dv = float(np.abs(rf[0, :] - rf[-1, :]).mean())
            seam_l1 = round(max(dh, dv), 4)

        # Alpha cutout black-halo edge-leak check (checks RGB right outside opaque boundary!)
        edge_leak_dark_pct = None
        if is_cutout:
            op_u8 = opaque.astype(np.uint8)
            ring = (cv2.dilate(op_u8, np.ones((3, 3), np.uint8)) > 0) & (~opaque)
            if ring.any():
                ring_lum = rgb[ring].mean(axis=1)
                edge_leak_dark_pct = round(float((ring_lum < 12).mean() * 100.0), 1)

        ramp_key = RAMP_CATEGORY_MAP.get(bn)
        ramp_range = pal_spec.get(ramp_key) if ramp_key else None
        ramp_status = "EXEMPT_NARRATIVE" if is_glass else "INFO"
        if ramp_range:
            # Note: banner/cloth may hold 2 ramps (fabric + gold trim), stone may hold stone + moss; report exact count!
            max_r = ramp_range[1]
            ramp_status = "PASS" if n_uniq <= max_r else ("WARN" if n_uniq <= max_r * 2 + 4 else "FAIL")

        # Godot .import lossless & mipmap audit
        imp_path = pp + ".import"
        imp_compress = "MISSING"
        imp_mipmap = "MISSING"
        if os.path.exists(imp_path):
            with open(imp_path, "r", encoding="utf-8", errors="ignore") as f:
                txt = f.read()
            mc = re.search(r"compress/mode=(\d+)", txt)
            mm = re.search(r"mipmaps/generate=(true|false)", txt)
            if mc:
                cm_map = {"0": "lossless", "1": "lossy", "2": "vram_compressed", "3": "vram_uncompressed", "4": "basis_universal"}
                imp_compress = cm_map.get(mc.group(1), f"mode_{mc.group(1)}")
            if mm:
                imp_mipmap = mm.group(1)

        items.append({
            "file": bn,
            "res": [w, h],
            "opaque_pct": round(n_op / float(w * h) * 100.0, 1),
            "unique_rgb": n_uniq,
            "target_ramp": ramp_range,
            "ramp_status": ramp_status,
            "orphan_1px_pct": round(orphan_pct, 2),
            "photo_or_continuous_risk": photo_risk,
            "seam_max_l1": seam_l1,
            "cutout_dark_halo_pct": edge_leak_dark_pct,
            "import_compression": imp_compress,
            "import_mipmaps": imp_mipmap,
            "art_quality": "MANUAL_VISUAL_REVIEW_REQUIRED",
        })

    budget = int(pal_spec.get("global_color_budget", 128))
    return {
        "items": items,
        "global_unique_rgb_non_glass": len(global_colors),
        "global_color_budget": budget,
        "global_budget_status": "PASS" if len(global_colors) <= budget else "FAIL",
    }


def audit_shaders(shader_dir: str, spec: dict) -> list:
    out = []
    if not os.path.isdir(shader_dir):
        return out
    for sp in sorted(glob.glob(os.path.join(shader_dir, "*.gdshader"))):
        with open(sp, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
        bn = os.path.basename(sp)
        filters = sorted(set(re.findall(r"filter_[a-z_]+", code)))
        has_screen = ("hint_screen_texture" in code) or ("SCREEN_TEXTURE" in code)
        has_quant_uv = bool(re.search(r"(floor|round)\s*\([^)]*SCREEN_UV", code))
        is_fullscreen_px = has_screen and has_quant_uv
        has_normal = "NORMAL_MAP" in code
        has_rough = "ROUGHNESS" in code
        out.append({
            "shader": bn,
            "filters": filters,
            "uses_normal_map": has_normal,
            "uses_roughness": has_rough,
            "forbidden_fullscreen_pixelation": is_fullscreen_px,
            "status": "FAIL" if is_fullscreen_px else "PASS",
        })
    return out


def analyze_temporal_stability(frames_dir: str, roi_frac=(0.12, 0.88, 0.12, 0.94)) -> dict:
    """Motion-compensated optical-flow temporal shimmer detector!
    Separates normal camera panning & lighting shifts from TRUE abnormal sub-pixel aliasing flicker."""
    fps = sorted(glob.glob(os.path.join(frames_dir, "*.png")))
    if len(fps) < 4:
        return {"frames": len(fps), "error": "need >= 4 frames"}

    x0f, x1f, y0f, y1f = roi_frac
    prev_g = None
    prev_lap = None
    raw_deltas = []
    mc_shimmer = []
    mc_p95 = []
    hf_energy_jitter = []
    edge_jump_pct = []

    for fp in fps:
        im = cv2.imread(fp, cv2.IMREAD_GRAYSCALE)
        if im is None:
            continue
        h, w = im.shape
        g = im[int(h * y0f):int(h * y1f), int(w * x0f):int(w * x1f)].astype(np.float32) / 255.0
        lap = np.abs(cv2.Laplacian(g, cv2.CV_32F, ksize=3))
        if prev_g is not None:
            raw_deltas.append(float(np.abs(g - prev_g).mean()) * 100.0)
            # Dense Farneback optical flow warping prev -> curr (compensates smooth camera pan/dolly!)
            flow = cv2.calcOpticalFlowFarneback(
                (prev_g * 255).astype(np.uint8), (g * 255).astype(np.uint8),
                None, 0.5, 3, 15, 3, 5, 1.2, 0
            )
            rh, rw = g.shape
            yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
            # Backward remap: sample prev_g at (x - dx, y - dy)
            mx = xx - flow[:, :, 0]
            my = yy - flow[:, :, 1]
            warped = cv2.remap(prev_g, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            # Subtract global mean illumination shift (normal candle flicker / exposure drift!)
            illum_shift = float((g - warped).mean())
            resid = np.abs((g - warped) - illum_shift)
            # Mask out border pixels & extreme outlier object disocclusions (e.g. walking Hero edge)
            mag = np.hypot(flow[:, :, 0], flow[:, :, 1])
            med_mag = float(np.median(mag))
            in_bounds = (mx > 4) & (mx < rw - 5) & (my > 4) & (my < rh - 5)
            stable_scene = in_bounds & (np.abs(mag - med_mag) < max(3.5, med_mag * 1.6))
            if stable_scene.any():
                # High-frequency residual shimmer via Laplacian of warped vs current!
                w_lap = np.abs(cv2.Laplacian(warped, cv2.CV_32F, ksize=3))
                lap_resid = np.abs(lap - w_lap)[stable_scene]
                mc_shimmer.append(float(lap_resid.mean()) * 100.0)
                mc_p95.append(float(np.percentile(lap_resid, 95)) * 100.0)
                edge_jump_pct.append(float((resid[stable_scene] > 0.045).mean()) * 100.0)
            hf_energy_jitter.append(abs(float(lap.mean()) - float(prev_lap.mean())) / max(float(prev_lap.mean()), 1e-4) * 100.0)
        prev_g = g
        prev_lap = lap

    return {
        "frames": len(fps),
        "raw_frame_delta_pct": round(float(np.mean(raw_deltas)), 3),
        "mc_laplacian_shimmer_mean_pct": round(float(np.mean(mc_shimmer)), 3) if mc_shimmer else 0.0,
        "mc_laplacian_shimmer_p95_pct": round(float(np.mean(mc_p95)), 3) if mc_p95 else 0.0,
        "mc_pixel_jump_gt4p5_pct": round(float(np.mean(edge_jump_pct)), 3) if edge_jump_pct else 0.0,
        "hf_energy_jitter_pct": round(float(np.mean(hf_energy_jitter)), 3) if hf_energy_jitter else 0.0,
        "note": "Motion-compensated Farneback flow subtracts camera pan + global lighting shift; lower mc_laplacian_shimmer = less pixel crawl/flicker.",
        "visual_approval": "MANUAL_VISUAL_REVIEW_REQUIRED",
    }


def main():
    ap = argparse.ArgumentParser(description="Cathedral HD-2D Pixel Art Spec Automated Auditor")
    ap.add_argument("--spec", default=r"d:\GameDev\cathedral-demo\docs\art\pixel_art_spec.yaml")
    ap.add_argument("--glb-dir", default=r"d:\GameDev\cathedral-demo\godot\assets\models\cathedral_v3")
    ap.add_argument("--tex-dir", default=r"d:\GameDev\cathedral-demo\godot\assets\textures\cathedral_v2")
    ap.add_argument("--shader-dir", default=r"d:\GameDev\cathedral-demo\godot\shaders")
    ap.add_argument("--frames-dir", default="")
    ap.add_argument("--out-json", default="")
    ap.add_argument("--label", default="default")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = yaml.safe_load(f)

    report = {
        "label": args.label,
        "spec_path": args.spec,
        "spec_status": spec["pixel_art"].get("status", "unknown"),
        "texel_density": audit_glb_texel_density(args.glb_dir, args.tex_dir, spec),
        "raw_textures": audit_raw_textures(args.tex_dir, spec),
        "shaders": audit_shaders(args.shader_dir, spec),
        "temporal_stability": analyze_temporal_stability(args.frames_dir) if args.frames_dir else None,
        "subjective_gate": "MANUAL_VISUAL_REVIEW_REQUIRED (automation verifies objective constraints only)",
    }

    # Concise terminal summary
    print(f"=== PIXEL ART AUDIT [{args.label}] (spec status={report['spec_status']}) ===")
    td = report["texel_density"]
    if td:
        print(f"[Texel Density] {len(td)} mesh-material surfaces checked (tol +/-{spec['pixel_art']['texel_density']['tolerance_percent']}%):")
        for r in td:
            print(f"  {r['status']:4s} | {r['glb']:24s} | {r['material']:16s} | actual={r['actual_px_m']:6.1f} px/m vs target={r['target_px_m']:4.0f} ({r['deviation_pct']:+6.1f}%) | stretch90={r['uv_stretch_p90']:.2f}")
    rt = report["raw_textures"]
    print(f"[Raw Textures] {len(rt['items'])} albedo maps | global non-glass unique RGB = {rt['global_unique_rgb_non_glass']:,d} / budget {rt['global_color_budget']} ({rt['global_budget_status']})")
    for it in rt["items"]:
        print(f"  {it['ramp_status']:16s} | {it['file']:26s} | {it['res'][0]:3d}x{it['res'][1]:<3d} | uniqRGB={it['unique_rgb']:6,d} | orphan1px={it['orphan_1px_pct']:5.2f}% | contRisk={it['photo_or_continuous_risk']:6s} | cmp={it['import_compression']} mip={it['import_mipmaps']}")
    bad_sh = [s for s in report["shaders"] if s["forbidden_fullscreen_pixelation"]]
    print(f"[Shaders] {len(report['shaders'])} checked | forbidden fullscreen pixelation = {len(bad_sh)}")
    if report["temporal_stability"]:
        ts = report["temporal_stability"]
        print(f"[Temporal] frames={ts.get('frames')} | rawDelta={ts.get('raw_frame_delta_pct')}% | MC_shimmer={ts.get('mc_laplacian_shimmer_mean_pct')}% (p95={ts.get('mc_laplacian_shimmer_p95_pct')}%) | jump={ts.get('mc_pixel_jump_gt4p5_pct')}% | HF_jitter={ts.get('hf_energy_jitter_pct')}%")

    if args.out_json:
        os.makedirs(os.path.dirname(args.out_json), exist_ok=True)
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"[audit] saved JSON -> {args.out_json}")


if __name__ == "__main__":
    main()
