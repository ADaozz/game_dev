"""
Compose all Phase 1 Pixel Material Lab inspection boards, reference comparisons,
Farneback motion-compensated optical-flow temporal stability heatmaps, and
synchronized 30fps MP4 panning comparison videos into reviews/.

Strict ASCII-only text labels (renders crisp Consolas with zero missing-glyph boxes).
"""
import glob
import json
import os
import shutil
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\GameDev\cathedral-demo"
LAB_RUN = os.path.join(ROOT, "tools", ".local", "lab_run")
REV = os.path.join(ROOT, "reviews")
REF_DIR = os.path.join(ROOT, "design", "assets")

sys.path.insert(0, os.path.join(ROOT, "tools"))
from audit_pixel_art import analyze_temporal_stability  # noqa: E402


def get_font(sz: int):
    for fp in [r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\arialbd.ttf"]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, sz)
    return ImageFont.load_default()


F_TITLE = get_font(26)
F_SUB = get_font(16)
F_LBL = get_font(15)
F_SM = get_font(13)

BG = (16, 15, 22)
HDR_BG = (25, 23, 35)
BORDER = (72, 66, 94)
ACCENT = (232, 198, 130)
TXT = (234, 232, 242)
MUTED = (172, 168, 190)


def load_rgb(path: str, size=None, interp=Image.Resampling.LANCZOS) -> Image.Image:
    if not os.path.exists(path):
        w, h = size if size else (640, 360)
        im = Image.new("RGB", (w, h), (60, 20, 30))
        d = ImageDraw.Draw(im)
        d.text((12, 12), f"MISSING: {os.path.basename(path)}", fill=(255, 180, 180), font=F_SM)
        return im
    im = Image.open(path).convert("RGB")
    if size and im.size != size:
        im = im.resize(size, interp)
    return im


def crop_norm(im: Image.Image, box_norm) -> Image.Image:
    w, h = im.size
    x0, y0, x1, y1 = box_norm
    return im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))


def make_grid(title: str, subtitle: str, rows: list, cell_w: int, cell_h: int, out_path: str, pad: int = 12, cap_h: int = 28, highlight_keys=None):
    """rows = list of lists of dicts: {img: PIL.Image, label: str, tag?: str, hl?: bool}"""
    n_rows = len(rows)
    n_cols = max(len(r) for r in rows)
    top_h = 74
    w = pad + n_cols * (cell_w + pad)
    h = top_h + pad + n_rows * (cell_h + cap_h + pad) + 8
    canvas = Image.new("RGB", (w, h), BG)
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, w, top_h], fill=HDR_BG)
    dr.line([0, top_h - 1, w, top_h - 1], fill=ACCENT, width=2)
    dr.text((18, 13), title, fill=ACCENT, font=F_TITLE)
    dr.text((18, 45), subtitle, fill=MUTED, font=F_SUB)

    for ri, row in enumerate(rows):
        y0 = top_h + pad + ri * (cell_h + cap_h + pad)
        for ci, item in enumerate(row):
            x0 = pad + ci * (cell_w + pad)
            im = item["img"]
            if im.size != (cell_w, cell_h):
                im = im.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            is_hl = item.get("hl", False)
            bc = (238, 198, 102) if is_hl else BORDER
            bw = 3 if is_hl else 1
            dr.rectangle([x0 - 1, y0 - 1, x0 + cell_w + 1, y0 + cap_h + cell_h + 1], fill=(28, 26, 38), outline=bc, width=bw)
            canvas.paste(im, (x0, y0 + cap_h))
            dr.text((x0 + 8, y0 + 6), item["label"], fill=ACCENT if is_hl else TXT, font=F_LBL)
            if item.get("tag"):
                tw = dr.textlength(item["tag"], font=F_SM)
                dr.text((x0 + cell_w - tw - 8, y0 + 7), item["tag"], fill=MUTED, font=F_SM)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, optimize=True)
    print(f"[plate] saved {out_path} ({w}x{h})")


def encode_mp4_grid(panel_specs: list, grid_rc: tuple, out_mp4: str, fps: float = 30.0):
    """panel_specs = list of {dir, label, sub}. Ping-pong loop for effortless visual shimmer audit!"""
    nr, nc = grid_rc
    first_frames = sorted(glob.glob(os.path.join(panel_specs[0]["dir"], "f_*.png")))
    if not first_frames:
        print(f"[mp4] SKIP {out_mp4} (no frames)")
        return
    sample = cv2.imread(first_frames[0])
    ph, pw = sample.shape[:2]
    bar_h = 28
    out_w = nc * pw
    out_h = nr * (ph + bar_h)
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    vw = cv2.VideoWriter(out_mp4, cv2.VideoWriter_fourcc(*"mp4v"), fps, (out_w, out_h))

    n = len(first_frames)
    seq = list(range(n)) + list(range(n - 2, 0, -1))  # smooth forward + backward pan loop (~2.3s @ 30fps)
    seq = seq * 2  # ~4.6s comfortable review loop
    for fi in seq:
        canvas = np.full((out_h, out_w, 3), (22, 15, 16), dtype=np.uint8)
        for idx, sp in enumerate(panel_specs):
            r, c = divmod(idx, nc)
            y0 = r * (ph + bar_h)
            x0 = c * pw
            fp = os.path.join(sp["dir"], f"f_{fi:04d}.png")
            frm = cv2.imread(fp)
            if frm is not None:
                if frm.shape[:2] != (ph, pw):
                    frm = cv2.resize(frm, (pw, ph))
                canvas[y0 + bar_h:y0 + bar_h + ph, x0:x0 + pw] = frm
            cv2.rectangle(canvas, (x0, y0), (x0 + pw, y0 + bar_h), (36, 24, 26), -1)
            cv2.rectangle(canvas, (x0, y0), (x0 + pw - 1, y0 + bar_h + ph - 1), (95, 72, 82), 1)
            cv2.putText(canvas, sp["label"], (x0 + 8, y0 + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (130, 200, 238), 1, cv2.LINE_AA)
            if sp.get("sub"):
                cv2.putText(canvas, sp["sub"], (x0 + pw - 210, y0 + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (210, 205, 222), 1, cv2.LINE_AA)
        vw.write(canvas)
    vw.release()
    mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"[mp4] encoded {out_mp4} ({out_w}x{out_h}, {len(seq)}f @ {fps:.0f}fps, {mb:.2f} MB)")


def make_residual_heatmap(frames_dir: str, out_size=(480, 270), vmax: float = 0.28) -> Image.Image:
    """Visualize motion-compensated Farneback optical-flow Laplacian residual (bright = true pixel shimmer!)."""
    fps = sorted(glob.glob(os.path.join(frames_dir, "f_*.png")))
    if len(fps) < 20:
        return Image.new("RGB", out_size, (20, 20, 28))
    acc = None
    cnt = 0
    for i in range(6, min(len(fps) - 1, 26), 2):
        g0 = cv2.imread(fps[i], cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
        g1 = cv2.imread(fps[i + 1], cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
        flow = cv2.calcOpticalFlowFarneback((g0 * 255).astype(np.uint8), (g1 * 255).astype(np.uint8), None, 0.5, 3, 15, 3, 5, 1.2, 0)
        h, w = g0.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        w0 = cv2.remap(g0, xx - flow[:, :, 0], yy - flow[:, :, 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        l0 = np.abs(cv2.Laplacian(w0, cv2.CV_32F, ksize=3))
        l1 = np.abs(cv2.Laplacian(g1, cv2.CV_32F, ksize=3))
        diff = np.abs(l1 - l0)
        acc = diff if acc is None else (acc + diff)
        cnt += 1
    mean_d = (acc / max(1, cnt))
    u8 = np.clip(mean_d / max(1e-4, vmax) * 255.0, 0, 255).astype(np.uint8)
    heat = cv2.applyColorMap(u8, cv2.COLORMAP_INFERNO)
    heat_rgb = cv2.cvtColor(heat, cv2.COLOR_BGR2RGB)
    return Image.fromarray(heat_rgb).resize(out_size, Image.Resampling.LANCZOS)


def main():
    perf_p = os.path.join(LAB_RUN, "perf_metrics.json")
    perf = json.load(open(perf_p, "r")) if os.path.exists(perf_p) else {}

    # 1. Analyze Farneback Motion-Compensated Temporal Stability across filters & groups!
    print("[stability] Computing Farneback motion-compensated optical flow metrics...")
    flt_modes = [
        ("nearest", "Nearest (No Mip)"),
        ("nearest_mip", "Nearest + Mipmap"),
        ("nearest_mip_aniso", "Nearest + Mip + Aniso"),
        ("sharp_aniso", "Sharp Bilinear + Aniso"),
    ]
    stab = {"filters": {}, "groups": {}}
    for fk, flbl in flt_modes:
        fd = os.path.join(LAB_RUN, f"frames_flt_{fk}")
        stab["filters"][fk] = analyze_temporal_stability(fd, roi_frac=(0.08, 0.92, 0.42, 0.96))
        print(f"  filter {fk:20s}: mc_lap={stab['filters'][fk]['mc_laplacian_shimmer_mean_pct']:.3f}%  p95={stab['filters'][fk]['mc_laplacian_shimmer_p95_pct']:.3f}%  jump={stab['filters'][fk]['mc_pixel_jump_gt4p5_pct']:.3f}%  raw={stab['filters'][fk]['raw_frame_delta_pct']:.3f}%")

    g_defs = [
        ("A", "A: 16 px/m | 4st"),
        ("B", "B: 24 px/m | 6st"),
        ("C", "C: 32 px/m | 6st"),
        ("D", "D: 48 px/m | 8st"),
        ("E", "E: 64 px/m | 8st"),
        ("F", "F: 96 px/m V3 Base"),
        ("H", "H: Hybrid 32/48/64"),
    ]
    for gid, glbl in g_defs:
        gd = os.path.join(LAB_RUN, f"frames_g{gid}")
        stab["groups"][gid] = analyze_temporal_stability(gd, roi_frac=(0.08, 0.92, 0.14, 0.94))
        print(f"  group  {gid:20s}: mc_lap={stab['groups'][gid]['mc_laplacian_shimmer_mean_pct']:.3f}%  p95={stab['groups'][gid]['mc_laplacian_shimmer_p95_pct']:.3f}%  jump={stab['groups'][gid]['mc_pixel_jump_gt4p5_pct']:.3f}%  raw={stab['groups'][gid]['raw_frame_delta_pct']:.3f}%")

    for sg in ["D", "H"]:
        gd_s = os.path.join(LAB_RUN, f"frames_g{sg}_sharp")
        if os.path.isdir(gd_s):
            k = f"{sg}_sharp"
            stab["groups"][k] = analyze_temporal_stability(gd_s, roi_frac=(0.08, 0.92, 0.14, 0.94))
            print(f"  group  {k:20s}: mc_lap={stab['groups'][k]['mc_laplacian_shimmer_mean_pct']:.3f}%  p95={stab['groups'][k]['mc_laplacian_shimmer_p95_pct']:.3f}%  jump={stab['groups'][k]['mc_pixel_jump_gt4p5_pct']:.3f}%  raw={stab['groups'][k]['raw_frame_delta_pct']:.3f}%")

    stab["perf"] = perf
    stab_json = os.path.join(REV, "temporal_stability", "temporal_stability_metrics.json")
    os.makedirs(os.path.dirname(stab_json), exist_ok=True)
    with open(stab_json, "w", encoding="utf-8") as f:
        json.dump(stab, f, indent=2)

    # === PLATE 01: Single-Variable 1A Texel Density Sweep (Bench Macro + In-Game 1600x900) ===
    dens_list = [16, 24, 32, 48, 64, 96]
    r_bench, r_game = [], []
    for d in dens_list:
        tag = f"{d} px/m" + (" (V3)" if d == 96 else " (6st)")
        ib = crop_norm(load_rgb(os.path.join(LAB_RUN, f"sv_dens_{d}_bench.png")), (0.08, 0.10, 0.94, 0.96))
        ig = load_rgb(os.path.join(LAB_RUN, f"sv_dens_{d}_ingame.png"))
        ig_c = crop_norm(ig, (0.14, 0.34, 0.86, 0.96))  # focus on Hero + Floor + Altar + Piers!
        r_bench.append({"img": ib, "label": f"Bench Macro: {tag}", "tag": f"tile={d*4}px", "hl": d in (32, 48)})
        r_game.append({"img": ig_c, "label": f"In-Game View: {tag}", "tag": f"ratio={d/43.2:.2f}x Hero", "hl": d in (32, 48)})
    make_grid(
        "PHASE 1A - SINGLE-VARIABLE ISOLATION: TEXEL DENSITY (16 .. 96 px/m)",
        "Fixed: 6 local ramp stops (96 = V3 834c control) | clean clusters (no dither) | nearest_mipmap_aniso | Hero = 43.2 px/m",
        [r_bench, r_game], 400, 270,
        os.path.join(REV, "material_lab", "01_sv_density_sweep.png"),
    )

    # === PLATE 02: Single-Variable 1B Color Ramp Count + 1C Pixel Cluster Organization ===
    r_ru, r_rl, r_cl = [], [], []
    for st in [4, 6, 8, 12]:
        r_ru.append({"img": crop_norm(load_rgb(os.path.join(LAB_RUN, f"sv_ramp_{st}_unlit.png")), (0.12, 0.12, 0.88, 0.92)), "label": f"Unlit: {st} stops", "tag": "32 px/m clean", "hl": st in (6, 8)})
        r_rl.append({"img": crop_norm(load_rgb(os.path.join(LAB_RUN, f"sv_ramp_{st}_lit.png")), (0.12, 0.12, 0.88, 0.92)), "label": f"Cathedral Lit: {st} stops", "tag": "ACES 1.04", "hl": st in (6, 8)})
    for cm, clbl in [("clean", "Clean Clusters (no dither)"), ("bayer", "Ordered Bayer Dither"), ("noisy", "Unorganized Random Noise")]:
        r_cl.append({"img": crop_norm(load_rgb(os.path.join(LAB_RUN, f"sv_clust_{cm}_unlit.png")), (0.16, 0.16, 0.84, 0.86)), "label": f"Unlit: {clbl}", "tag": "32px / 6st", "hl": cm == "clean"})
    r_cl.append({"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "sv_clust_clean_lit.png")), (0.16, 0.16, 0.84, 0.86)), "label": "Lit: Clean Clusters", "tag": "reference", "hl": True})
    make_grid(
        "PHASE 1B & 1C - SINGLE-VARIABLE: RAMP COUNT (4..12) & PIXEL CLUSTER ORGANIZATION",
        "Fixed: 32 px/m (128x128 / 4m tile) | nearest_mipmap_aniso | Rows 1-2: ramp stops | Row 3: clean vs Bayer vs noisy clusters",
        [r_ru, r_rl, r_cl], 460, 300,
        os.path.join(REV, "material_lab", "02_sv_ramp_and_cluster_sweep.png"),
    )

    # === PLATE 03: Single-Variable 1D Normal Strength + 1E Roughness & Metal Specular ===
    r_nrm = []
    for tag, val in [("000", "0.00 (Flat)"), ("045", "0.45 (Subtle)"), ("090", "0.90 (Balanced)"), ("150", "1.50 (Heavy)")]:
        r_nrm.append({"img": crop_norm(load_rgb(os.path.join(LAB_RUN, f"sv_nrm_{tag}.png")), (0.10, 0.12, 0.92, 0.92)), "label": f"Normal Depth = {val}", "tag": "raking key", "hl": tag == "090"})
    r_rm = [
        {"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "sv_rgh_matte.png")), (0.12, 0.42, 0.88, 0.98)), "label": "Floor Rough: Flat Matte 0.92", "tag": "raking key"},
        {"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "sv_rgh_stepped_px.png")), (0.12, 0.42, 0.88, 0.98)), "label": "Floor Rough: Stepped 0.58-0.96", "tag": "recommended", "hl": True},
        {"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "sv_rgh_glossy_pbr.png")), (0.12, 0.42, 0.88, 0.98)), "label": "Floor Rough: Glossy PBR 0.18", "tag": "too wet/CG"},
        {"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "sv_met_stepped.png")), (0.18, 0.08, 0.86, 0.88)), "label": "Metal: Stepped Antique Brass", "tag": "3-band px", "hl": True},
    ]
    r_m2 = [
        {"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "sv_met_stepped.png")), (0.24, 0.14, 0.78, 0.78)), "label": "Armillary Zoom: Stepped Brass", "tag": "pixel-art spec", "hl": True},
        {"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "sv_met_ggx.png")), (0.24, 0.14, 0.78, 0.78)), "label": "Armillary Zoom: Satin GGX (0.48-0.84)", "tag": "soft PBR"},
        {"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "sv_met_chrome.png")), (0.24, 0.14, 0.78, 0.78)), "label": "Armillary Zoom: Glossy Chrome (0.14)", "tag": "realistic CG"},
        {"img": crop_norm(load_rgb(os.path.join(LAB_RUN, "gC_bench_unlit.png")), (0.56, 0.28, 0.82, 0.74)), "label": "Armillary Reference: Unlit Albedo", "tag": "raw gold ramp"},
    ]
    make_grid(
        "PHASE 1D & 1E - SINGLE-VARIABLE: NORMAL STRENGTH, FLOOR ROUGHNESS & METAL SPECULAR",
        "Fixed: Group C (32 px/m, 6 stops) | nearest_mipmap_aniso | Evaluates raking pixel-bevel relief & stylized metal vs glossy CG",
        [r_nrm, r_rm, r_m2], 460, 290,
        os.path.join(REV, "material_lab", "03_sv_normal_rough_metal_sweep.png"),
    )

    # === PLATE 04: Single-Variable 1F Texture Filtering & Mipmap (Static + Shimmer Heatmap!) ===
    r_fs, r_fz, r_fh = [], [], []
    for fk, flbl in flt_modes:
        im = load_rgb(os.path.join(LAB_RUN, f"sv_flt_{fk}_static.png"))
        m = stab["filters"][fk]
        hl = fk in ("nearest_mip_aniso", "sharp_aniso")
        r_fs.append({"img": crop_norm(im, (0.08, 0.36, 0.92, 0.98)), "label": flbl, "tag": f"shimmer={m['mc_laplacian_shimmer_mean_pct']:.3f}%", "hl": hl})
        r_fz.append({"img": crop_norm(im, (0.34, 0.56, 0.66, 0.82)).resize((460, 270), Image.Resampling.NEAREST), "label": f"NN Zoom: {fk}", "tag": f"p95={m['mc_laplacian_shimmer_p95_pct']:.3f}%", "hl": hl})
        r_fh.append({"img": make_residual_heatmap(os.path.join(LAB_RUN, f"frames_flt_{fk}"), (460, 270), vmax=0.14), "label": f"Flow Residual Heatmap", "tag": f"jump>4.5%={m['mc_pixel_jump_gt4p5_pct']:.2f}%", "hl": hl})
    make_grid(
        "PHASE 1F - SINGLE-VARIABLE: TEXTURE FILTERING & MIPMAP (STATIC + MOTION STABILITY)",
        "Fixed: Group C (32 px/m) oblique floor pan (36f) | Real GPU mipmaps ON | Bright heatmap = motion-compensated pixel shimmer",
        [r_fs, r_fz, r_fh], 460, 270,
        os.path.join(REV, "material_lab", "04_sv_filtering_mipmap_sweep.png"),
    )

    # === PLATES 05..09: Combined Style Groups A..F + H (3x2 for A..F, plus H highlighted alongside!) ===
    def make_group_plate(suffix, title, sub, out_p, box=None, cw=600, ch=338):
        # 2 rows x 4 cols: [A, B, C, D] / [E, F(V3), H(Hybrid), H-or-C note]
        order = [("A", "A: 16 px/m | 4st"), ("B", "B: 24 px/m | 6st"), ("C", "C: 32 px/m | 6st"), ("D", "D: 48 px/m | 8st"),
                 ("E", "E: 64 px/m | 8st"), ("F", "F: 96 px/m (V3 Base)"), ("H", "H: Hybrid 32/48/64")]
        items = []
        for gid, glbl in order:
            im = load_rgb(os.path.join(LAB_RUN, f"g{gid}_{suffix}.png"))
            if box:
                im = crop_norm(im, box)
            tag = "spec candidate" if gid == "H" else ("V3 control" if gid == "F" else "uniform")
            items.append({"img": im, "label": glbl, "tag": tag, "hl": gid in ("C", "D", "H")})
        # 8th slot: H sharp_aniso if ingame, else V3 vs H info card!
        if suffix == "ingame" and os.path.exists(os.path.join(LAB_RUN, "gH_ingame_sharp.png")):
            items.append({"img": load_rgb(os.path.join(LAB_RUN, "gH_ingame_sharp.png")), "label": "H + sharp_aniso filter", "tag": "AA comparison", "hl": True})
        else:
            card = Image.new("RGB", (cw, ch), (22, 20, 32))
            dr = ImageDraw.Draw(card)
            lines = [
                ("BENCH ASSET CHECKLIST (1:1 SCALE)", ACCENT),
                ("1. Plain Stone Wall (4x4m, 1UV=4m)", TXT),
                ("2. Gothic Clustered Pier (v3 GLB)", TXT),
                ("3. 16-Leaf Gold Capital (eye level)", TXT),
                ("4. Ancient Flagstone Floor (1UV=4m)", TXT),
                ("5. Astral Armillary + Candelabra", TXT),
                ("6. Banner + Draped Altar Cloth", TXT),
                ("7. Hanging Ivy + Iris/Grass Flora", TXT),
                ("8. Leaded Glass Sun-Eye (1:1 crop)", TXT),
                ("9. Real 96px Hero2D (~43.2 px/m)", ACCENT),
                ("", TXT),
                ("H (Hybrid) = 32px arch / 48px carved,", MUTED),
                ("metal, cloth, veg / 64px 40c glass", MUTED),
                ("F (V3) = unmodified 96px 1,671-RGB", MUTED),
            ]
            y = 18
            for ln, col in lines:
                dr.text((22, y), ln, fill=col, font=F_LBL)
                y += 22
            items.append({"img": card, "label": "Legend & 8 Asset Classes", "tag": "true 1:1m"})
        make_grid(title, sub, [items[:4], items[4:]], cw, ch, out_p)

    make_group_plate(
        "bench_unlit",
        "UNLIT 3D BENCH AUDIT - GROUPS A..F + H (ZERO LIGHTING / FOG / BLOOM / ACES)",
        "CRITICAL TEST: Does every material read unmistakably as native pixel art purely from its indexed albedo & clusters?",
        os.path.join(REV, "unlit_materials", "05_groups_AF_unlit.png"),
    )
    make_group_plate(
        "bench_neutral",
        "NEUTRAL WHITE STUDIO LIGHTING - GROUPS A..F + H (ACES 1.04, SSAO ON)",
        "Locked exposure & pure white daylight verifying raw value separation, mortar readability & zero muddy hue drift",
        os.path.join(REV, "neutral_lighting", "06_groups_AF_neutral.png"),
    )
    make_group_plate(
        "bench_cathedral",
        "CATHEDRAL MOTIVATED LIGHTING BENCH - GROUPS A..F + H (ACES 1.04)",
        "Warm clerestory gold key + cool twilight aisle rim + amber candelabra pool + violet stained-glass bounce",
        os.path.join(REV, "material_lab", "07_groups_AF_cathedral_bench.png"),
    )
    make_group_plate(
        "closeup",
        "TIGHT MACRO DENSITY MATCH - HERO (43.2 px/m) VS FLOOR, PIER, GOLD, IVY & GLASS",
        "Evaluates relative pixel-size harmony between 96px 2D Hero sprite and adjacent 3D architecture / gilded relic / leaded glass",
        os.path.join(REV, "material_lab", "08_groups_AF_closeup_detail.png"),
    )
    make_group_plate(
        "ingame",
        "ACTUAL IN-GAME CATHEDRAL CAMERA (92x76x36m, 1600x900) - RAM-ONLY MATERIAL SWAP",
        "Formal V3 cathedral files UNTOUCHED | Screen density: Hero Z=8.8m (~45 px/m), Altar Z=-2.2m (~32 px/m), Apse (~24 px/m)",
        os.path.join(REV, "material_lab", "09_groups_AF_ingame_camera.png"),
    )

    # === PLATE 10: Side-by-Side Reference Comparison (Top Candidates C / D / H vs V3 & Design Refs!) ===
    ref03_1 = load_rgb(os.path.join(REF_DIR, "03", "01_scene.png"))
    ref04_1 = load_rgb(os.path.join(REF_DIR, "04", "01_scene.png"))
    ref03_2 = load_rgb(os.path.join(REF_DIR, "03", "02_detail.png"))
    ref04_2 = load_rgb(os.path.join(REF_DIR, "04", "02_detail.png"))
    make_grid(
        "DESIGN REFERENCE COMPARISON - TOP LAB CANDIDATES (C, D, H) VS V3 BASELINE & REFS",
        "Top: Full in-game camera vs Design 03/01 & 04/01 | Bottom: Tight material detail vs Design 03/02 & 04/02",
        [
            [
                {"img": ref03_1, "label": "REF 03/01 (Mood & Color)", "tag": "target"},
                {"img": ref04_1, "label": "REF 04/01 (Aisles & Vault)", "tag": "target"},
                {"img": load_rgb(os.path.join(LAB_RUN, "gF_ingame.png")), "label": "V3 Baseline (F: 96px)", "tag": "1671 RGB"},
                {"img": load_rgb(os.path.join(LAB_RUN, "gC_ingame.png")), "label": "Group C (32px / 6st)", "tag": "33 RGB", "hl": True},
                {"img": load_rgb(os.path.join(LAB_RUN, "gH_ingame.png")), "label": "Group H (Hybrid 32/48/64)", "tag": "40c glass", "hl": True},
            ],
            [
                {"img": ref03_2, "label": "REF 03/02 (Stone Detail)", "tag": "target"},
                {"img": ref04_2, "label": "REF 04/02 (Altar & Arch)", "tag": "target"},
                {"img": load_rgb(os.path.join(LAB_RUN, "gF_closeup.png")), "label": "V3 Macro (F: 96px)", "tag": "continuous"},
                {"img": load_rgb(os.path.join(LAB_RUN, "gD_closeup.png")), "label": "Group D Macro (48px/8st)", "tag": "44 RGB", "hl": True},
                {"img": load_rgb(os.path.join(LAB_RUN, "gH_closeup.png")), "label": "Group H Macro (32/48/64)", "tag": "candidate", "hl": True},
            ],
        ],
        480, 290,
        os.path.join(REV, "reference_comparison", "10_candidates_vs_refs_and_v3.png"),
    )

    # === PLATE 11: Motion-Compensated Temporal Stability Bar Chart & In-Game Heatmaps ===
    hm_row = []
    for gid in ["A", "C", "D", "F", "H"]:
        m = stab["groups"][gid]
        hm_row.append({
            "img": make_residual_heatmap(os.path.join(LAB_RUN, f"frames_g{gid}"), (420, 240)),
            "label": f"In-Game Flow Residual: {gid}",
            "tag": f"mc={m['mc_laplacian_shimmer_mean_pct']:.3f}%",
            "hl": gid in ("C", "H"),
        })
    # Draw crisp quantitative bar chart comparing all filters & groups
    chart_w, chart_h = 2148, 405
    ch_im = Image.new("RGB", (chart_w, chart_h), (22, 20, 32))
    dr = ImageDraw.Draw(ch_im)
    dr.text((28, 18), "FARNEBACK MOTION-COMPENSATED LAPLACIAN SHIMMER % (LOWER = STABLER, CAMERA PAN SUBTRACTED)", fill=ACCENT, font=F_SUB)
    # Left half: Filtering modes | Right half: Groups A..H + H_sharp
    def draw_bars(x_orig, title_txt, entries, max_v):
        dr.text((x_orig, 48), title_txt, fill=TXT, font=F_LBL)
        y = 82
        for lbl, val, p95, jmp, raw, is_best in entries:
            dr.text((x_orig, y + 4), f"{lbl:22s}", fill=ACCENT if is_best else TXT, font=F_SM)
            bx = x_orig + 195
            bw_max = 430
            bw = int(min(1.0, val / max(1e-4, max_v)) * bw_max)
            bar_c = (110, 212, 152) if is_best else (142, 130, 214)
            dr.rectangle([bx, y + 2, bx + bw_max, y + 22], fill=(34, 32, 46), outline=(58, 54, 78))
            dr.rectangle([bx, y + 2, bx + max(2, bw), y + 22], fill=bar_c)
            dr.text((bx + bw_max + 10, y + 4), f"mc={val:.3f}%  p95={p95:.2f}%  jmp={jmp:.2f}%  raw={raw:.2f}%", fill=MUTED, font=F_SM)
            y += 32

    f_vals = [stab["filters"][k]["mc_laplacian_shimmer_mean_pct"] for k, _ in flt_modes]
    f_best = min(f_vals)
    draw_bars(
        28, "1F. Oblique Floor Pan (36f @ 32 px/m):",
        [(fl, stab["filters"][fk]["mc_laplacian_shimmer_mean_pct"], stab["filters"][fk]["mc_laplacian_shimmer_p95_pct"],
          stab["filters"][fk]["mc_pixel_jump_gt4p5_pct"], stab["filters"][fk]["raw_frame_delta_pct"],
          stab["filters"][fk]["mc_laplacian_shimmer_mean_pct"] == f_best) for fk, fl in flt_modes],
        max(f_vals) * 1.15,
    )
    g_keys = [("A","A: 16px/4st (NMA)"), ("B","B: 24px/6st (NMA)"), ("C","C: 32px/6st (NMA)"),
              ("D","D: 48px/8st (NMA)"), ("E","E: 64px/8st (NMA)"), ("F","F: 96px V3 (sharp)"),
              ("H","H: Hybrid (NMA)")]
    if "D_sharp" in stab["groups"]:
        g_keys.append(("D_sharp", "D: 48px/8st (sharp_aniso)"))
    if "H_sharp" in stab["groups"]:
        g_keys.append(("H_sharp", "H: Hybrid (sharp_aniso)"))
    g_vals = [stab["groups"][k]["mc_laplacian_shimmer_mean_pct"] for k, _ in g_keys]
    g_best = min(g_vals)
    draw_bars(
        1060, "2. Actual In-Game Cathedral Lateral Pan (36f):",
        [(gl, stab["groups"][gk]["mc_laplacian_shimmer_mean_pct"], stab["groups"][gk]["mc_laplacian_shimmer_p95_pct"],
          stab["groups"][gk]["mc_pixel_jump_gt4p5_pct"], stab["groups"][gk]["raw_frame_delta_pct"],
          stab["groups"][gk]["mc_laplacian_shimmer_mean_pct"] == g_best) for gk, gl in g_keys],
        max(g_vals) * 1.15,
    )

    hm_plate = os.path.join(REV, "temporal_stability", "11_temporal_shimmer_report.png")
    # Stack hm_row + bar chart neatly
    top_p = Image.new("RGB", (chart_w + 24, 74 + 12 + 268 + 12 + chart_h + 16), BG)
    drt = ImageDraw.Draw(top_p)
    drt.rectangle([0, 0, top_p.width, 74], fill=HDR_BG)
    drt.line([0, 73, top_p.width, 73], fill=ACCENT, width=2)
    drt.text((18, 13), "TEMPORAL STABILITY REPORT - MOTION-COMPENSATED OPTICAL FLOW (36F CAMERA PANS)", fill=ACCENT, font=F_TITLE)
    drt.text((18, 45), "Farneback dense flow cancels normal camera movement & illumination drift to isolate TRUE sub-pixel aliasing crawl", fill=MUTED, font=F_SUB)
    for i, it in enumerate(hm_row):
        x0 = 12 + i * (420 + 12)
        y0 = 86
        drt.rectangle([x0 - 1, y0 - 1, x0 + 421, y0 + 269], fill=(28, 26, 38), outline=ACCENT if it["hl"] else BORDER, width=2 if it["hl"] else 1)
        top_p.paste(it["img"], (x0, y0 + 28))
        drt.text((x0 + 8, y0 + 6), it["label"], fill=ACCENT if it["hl"] else TXT, font=F_LBL)
        tw = drt.textlength(it["tag"], font=F_SM)
        drt.text((x0 + 420 - tw - 8, y0 + 7), it["tag"], fill=MUTED, font=F_SM)
    top_p.paste(ch_im, (12, 86 + 268 + 12))
    top_p.save(hm_plate, optimize=True)
    print(f"[plate] saved {hm_plate} ({top_p.width}x{top_p.height})")

    # === SYNCHRONIZED 30FPS COMPARISON VIDEOS ===
    encode_mp4_grid(
        [{"dir": os.path.join(LAB_RUN, f"frames_flt_{fk}"), "label": fl, "sub": f"mc={stab['filters'][fk]['mc_laplacian_shimmer_mean_pct']:.3f}%"} for fk, fl in flt_modes],
        (2, 2),
        os.path.join(REV, "temporal_stability", "filter_stability_compare.mp4"),
        fps=30.0,
    )
    encode_mp4_grid(
        [{"dir": os.path.join(LAB_RUN, f"frames_g{gid}"), "label": glbl, "sub": f"mc={stab['groups'][gid]['mc_laplacian_shimmer_mean_pct']:.3f}%"}
         for gid, glbl in [("A","A: 16px/4st"), ("B","B: 24px/6st"), ("C","C: 32px/6st"), ("D","D: 48px/8st"), ("F","F: 96px V3 Base"), ("H","H: Hybrid 32/48/64")]],
        (2, 3),
        os.path.join(REV, "temporal_stability", "groups_AF_stability_compare.mp4"),
        fps=30.0,
    )

    # Also copy standalone full-res 1600x900 key candidates into reviews/final_render/ (lab preview only!)
    for gid in ["C", "D", "H", "F"]:
        src = os.path.join(LAB_RUN, f"g{gid}_ingame.png")
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(REV, "material_lab", f"full_1600x900_group_{gid}_ingame.png"))
    for sg in ["D", "H"]:
        sp = os.path.join(LAB_RUN, f"g{sg}_ingame_sharp.png")
        if os.path.exists(sp):
            shutil.copyfile(sp, os.path.join(REV, "material_lab", f"full_1600x900_group_{sg}_sharp_ingame.png"))

    # Remove bulky temporary raw pan frame folders after MP4 encoding succeeds!
    for fd in glob.glob(os.path.join(LAB_RUN, "frames_*")):
        shutil.rmtree(fd, ignore_errors=True)
    print("[compose] DONE! All plates, JSON metrics & MP4s saved to reviews/. Temp pan frames cleaned.")


if __name__ == "__main__":
    main()
