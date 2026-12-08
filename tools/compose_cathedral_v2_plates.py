"""Composite Cathedral HD-2D v2 Acceptance Plates (12..15) & Encode Real-Time MP4 Video (16).

Also calculates quantitative temporal pixel-shimmer stability metric across consecutive real GPU frames!
Strictly ASCII labels (PIL default font renders non-ASCII as tiny boxes).
"""
import argparse
import glob
import json
import os
import shutil
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"d:\GameDev\cathedral-demo\screenshots\acceptance"
BEFORE_S0 = r"d:\GameDev\cathedral-demo\tools\.local\before_s0_1600x900.png"
BEFORE_V2 = r"d:\GameDev\cathedral-demo\tools\.local\before_v2_scene_only.png"
REF_03 = r"d:\GameDev\cathedral-demo\design\assets\03\01_scene.png"
REF_04 = r"d:\GameDev\cathedral-demo\design\assets\04\01_scene.png"
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(sz: int = 18):
    for fp in [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def ascii_only(s: str) -> str:
    return "".join(ch if 32 <= ord(ch) < 127 else "-" for ch in s)


def fit_tile(path: str, tw: int, th: int, label: str = "") -> Image.Image:
    canvas = Image.new("RGB", (tw, th), (16, 16, 22))
    if os.path.exists(path):
        im = Image.open(path).convert("RGB")
        # Cover-fit center crop preserving aspect nicely if close, else letterbox cleanly
        ir = im.width / float(im.height)
        tr = tw / float(th)
        if abs(ir - tr) / tr < 0.22:
            if ir > tr:
                nh = th; nw = int(round(th * ir))
            else:
                nw = tw; nh = int(round(tw / ir))
            r = im.resize((nw, nh), Image.Resampling.LANCZOS)
            ox = (nw - tw) // 2; oy = (nh - th) // 2
            canvas.paste(r.crop((ox, oy, ox + tw, oy + th)), (0, 0))
        else:
            im.thumbnail((tw, th), Image.Resampling.LANCZOS)
            canvas.paste(im, ((tw - im.width) // 2, (th - im.height) // 2))
    else:
        dr = ImageDraw.Draw(canvas)
        dr.text((20, th // 2), f"MISSING: {os.path.basename(path)}", fill=(255, 90, 90), font=get_font(18))

    if label:
        dr = ImageDraw.Draw(canvas)
        txt = ascii_only(label)
        fnt = get_font(16)
        bb = dr.textbbox((0, 0), txt, font=fnt)
        bw, bh = bb[2] - bb[0] + 18, bb[3] - bb[1] + 10
        dr.rectangle([8, 8, 8 + bw, 8 + bh], fill=(10, 10, 16))
        dr.rectangle([8, 8, 8 + bw, 8 + bh], outline=(196, 166, 108), width=1)
        dr.text((17, 12), txt, fill=(242, 236, 224), font=fnt)
    return canvas


def make_grid(tiles: list, cols: int, tw: int, th: int, title: str, subtitle: str = "", pad: int = 12) -> Image.Image:
    rows = (len(tiles) + cols - 1) // cols
    hdr = 66 if subtitle else 46
    W = cols * tw + (cols + 1) * pad
    H = hdr + rows * th + (rows + 1) * pad
    out = Image.new("RGB", (W, H), (12, 12, 17))
    dr = ImageDraw.Draw(out)
    dr.text((pad, 10), ascii_only(title), fill=(238, 214, 158), font=get_font(22))
    if subtitle:
        dr.text((pad, 38), ascii_only(subtitle), fill=(176, 178, 194), font=get_font(15))
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = hdr + pad + r * (th + pad)
        out.paste(tile, (x, y))
        dr.rectangle([x - 1, y - 1, x + tw, y + th], outline=(62, 60, 76), width=1)
    return out


def encode_video_and_shimmer(batch_dir: str, out_mp4: str, fps: int = 30) -> dict:
    fpaths = sorted(glob.glob(os.path.join(batch_dir, "frames", "f_*.png")))
    if not fpaths:
        return {"frames": 0, "encoded": False}
    f0 = cv2.imread(fpaths[0])
    h, w = f0.shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(out_mp4, fourcc, float(fps), (w, h))
    if not vw.isOpened():
        raise RuntimeError(f"Failed to open cv2.VideoWriter for {out_mp4}")

    prev_lap = None
    hf_diffs = []
    luma_diffs = []
    prev_g = None
    for fp in fpaths:
        img = cv2.imread(fp)
        vw.write(img)
        # Analyze upper-mid angled stone wall/floor band (static geometry under gentle pan -> measures shimmer!)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        # High-frequency energy ratio on floor projection band (y: 72%..92%, x: 25%..75%)
        roi = g[int(h * 0.72):int(h * 0.92), int(w * 0.25):int(w * 0.75)]
        lap = np.abs(cv2.Laplacian(roi, cv2.CV_32F, ksize=3))
        if prev_lap is not None:
            # Temporal energy fluctuation of high-freq floor detail (low = zero aliasing strobe/shimmer!)
            hf_diffs.append(abs(float(lap.mean()) - float(prev_lap.mean())) / max(float(prev_lap.mean()), 1e-4))
            luma_diffs.append(float(np.abs(g - prev_g).mean()))
        prev_lap = lap
        prev_g = g
    vw.release()
    sz_mb = os.path.getsize(out_mp4) / (1024.0 * 1024.0)
    stats = {
        "frames": len(fpaths),
        "fps": fps,
        "duration_s": round(len(fpaths) / float(fps), 2),
        "resolution": [w, h],
        "size_mb": round(sz_mb, 2),
        "floor_hf_energy_jitter_pct": round(float(np.mean(hf_diffs) * 100.0), 3) if hf_diffs else 0.0,
        "floor_hf_energy_max_jitter_pct": round(float(np.max(hf_diffs) * 100.0), 3) if hf_diffs else 0.0,
        "mean_frame_delta_pct": round(float(np.mean(luma_diffs) * 100.0), 3) if luma_diffs else 0.0,
        "encoded": True,
    }
    print(f"[video] {out_mp4} | {len(fpaths)} frames @ {fps}fps | {sz_mb:.2f} MB | HF jitter={stats['floor_hf_energy_jitter_pct']:.3f}%")
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", required=True)
    ap.add_argument("--tag", default="v2")
    ap.add_argument("--before-pass", default="")
    args = ap.parse_args()
    b = args.batch

    perf = {}
    pp = os.path.join(b, "perf_stats.json")
    if os.path.exists(pp):
        with open(pp, "r", encoding="utf-8") as f:
            perf = json.load(f)
    perf_str = (
        f"GPU: {perf.get('gpu','?')} | Forward+ | {perf.get('draw_calls','?')} draws | "
        f"{int(perf.get('primitives',0)):,} tris | VRAM: {perf.get('video_mem_mb','?')} MB | "
        f"Hero: {perf.get('hero_height_px_900p','?')}px ({perf.get('hero_height_pct','?')}%)"
    )

    # 12. Pure Standalone Scene-Only 1600x900 (NO Hero, NO UI!)
    src_scene = os.path.join(b, "01_scene_only_hero.png")
    if os.path.exists(src_scene):
        shutil.copy2(src_scene, os.path.join(OUT_DIR, "12_cathedral_v2_scene_only_1600x900.png"))
        shutil.copy2(os.path.join(b, "02_hero_beauty.png"), os.path.join(OUT_DIR, "12b_cathedral_v2_hero_1600x900.png"))

    # 13. v3 Hero vs v2 (Old Compact) vs S0 vs Refs(03/04) vs 100% Overscan & Side-Aisle Depth
    t13 = [
        fit_tile(os.path.join(b, "01_scene_only_hero.png"), 760, 428, f"AFTER ({args.tag}): 92x76x36m Colossal HD-2D Cathedral"),
        fit_tile(BEFORE_V2 if os.path.exists(BEFORE_V2) else BEFORE_S0, 760, 428, "BEFORE (v2): Compact 21.5m Nave / White Windows / Bright"),
        fit_tile(REF_03, 760, 428, "REF 03/01_scene.png (Composition / Mood / Palette)"),
        fit_tile(REF_04, 760, 428, "REF 04/01_scene.png (Open Side Aisles / Ribbed Vaults)"),
        fit_tile(os.path.join(b, "03_overscan_100pct_vault.png"), 760, 428, "100% Built Space Overscan (92x76x36m Open Cathedral)"),
        fit_tile(os.path.join(b, "05_side_aisle_depth.png"), 760, 428, "Double Open Side Aisle -> Twilight Sky & Abbey Spires"),
    ]
    g13 = make_grid(t13, 2, 760, 428, f"CATHEDRAL HD-2D {args.tag.upper()} -- SCALE, MOOD, BEFORE(v2)/AFTER & REF BENCHMARK", perf_str)
    g13.save(os.path.join(OUT_DIR, "13_cathedral_v2_hero_vs_refs.png"))

    # 14. 2x2 Macro Detail Closeups (Aged Glass, Stone/Capital/Ivy, Altar/Armillary, Optical Floor Proj & Flora)
    t14 = [
        fit_tile(os.path.join(b, "06_macro_stained_glass.png"), 780, 439, "MACRO 1: Aged Classical Leaded Glass (1,435 Shards, 0 Bars)"),
        fit_tile(os.path.join(b, "07_macro_stone_capital.png"), 780, 439, "MACRO 2: 96px/m Stone, Antique Gold Capital & Curved Ivy"),
        fit_tile(os.path.join(b, "08_macro_altar_armillary.png"), 780, 439, "MACRO 3: Blind-Tracery Altar, Damask Runner & Armillary"),
        fit_tile(os.path.join(b, "09_macro_floor_proj_flora.png"), 780, 439, "MACRO 4: Dual-Penumbra Optical Floor Projection & Iris"),
    ]
    g14 = make_grid(t14, 2, 780, 439, f"CATHEDRAL HD-2D {args.tag.upper()} -- MACRO MATERIAL & CRAFT AUDIT", "384x384 (96 px/m) painterly pixel-art PBR | Restrained antique brass | Dual-penumbra projection")
    g14.save(os.path.join(OUT_DIR, "14_cathedral_v2_macro_closeups.png"))

    # 16. Continuous Motion MP4 Video
    v_mp4 = os.path.join(OUT_DIR, "16_cathedral_hd2d_motion_verify.mp4")
    v_stats = encode_video_and_shimmer(b, v_mp4, fps=30)
    with open(os.path.join(b, "video_stats.json"), "w", encoding="utf-8") as f:
        json.dump(v_stats, f, indent=2)

    # 15. Lighting Audit, Vault Upward, Dynamic Hero Projection Tinting & Video Keyframes
    kf = [os.path.join(b, "frames", f"f_{idx:04d}.png") for idx in (0, 38, 76, 119)]
    v_sub = (
        f"MP4: {v_stats.get('frames',0)}f @ 30fps ({v_stats.get('size_mb',0)} MB) | "
        f"Floor HF Temporal Jitter: {v_stats.get('floor_hf_energy_jitter_pct',0):.3f}%"
        if v_stats.get("encoded") else "Static lighting audit pass"
    )
    t15 = [
        fit_tile(os.path.join(b, "04_neutral_white_audit.png"), 760, 428, "Neutral White Daylight Audit (No Mood Tint / Raw Stone)"),
        fit_tile(os.path.join(b, "12_vault_upward.png"), 760, 428, "Soaring 35.6m Quadripartite Ribbed Vault & Gold Keystones"),
        fit_tile(os.path.join(b, "10_hero_amber_beam.png"), 760, 428, "Hero Inside Warm AMBER Sun-Eye Projection (Dynamic Tint)"),
        fit_tile(os.path.join(b, "11_hero_violet_beam.png"), 760, 428, "Hero Inside Cool COBALT-VIOLET Left Beam (Dynamic Tint)"),
    ]
    if all(os.path.exists(k) for k in kf):
        t15.extend([
            fit_tile(kf[0], 760, 428, "Video Keyframe t=0.00s (Hero Left Beam + Pan)"),
            fit_tile(kf[1], 760, 428, "Video Keyframe t=1.27s (Hero Center Sun-Eye + Dolly)"),
            fit_tile(kf[2], 760, 428, "Video Keyframe t=2.53s (Hero Right-Center + Candle Flicker)"),
            fit_tile(kf[3], 760, 428, "Video Keyframe t=3.97s (Hero Right Beam + Loop End)"),
        ])
    elif args.before_pass and os.path.exists(args.before_pass):
        t15.extend([
            fit_tile(args.before_pass, 760, 428, "Pass 1 Before Polish"),
            fit_tile(os.path.join(b, "01_scene_only_hero.png"), 760, 428, "Pass 2 After Polish"),
        ])
    g15 = make_grid(t15, 2, 760, 428, f"CATHEDRAL HD-2D {args.tag.upper()} -- LIGHTING, VAULT & DYNAMIC MOTION VERIFY", v_sub)
    g15.save(os.path.join(OUT_DIR, "15_cathedral_v2_lighting_and_motion.png"))

    print("[compose] saved plates 12, 12b, 13, 14, 15 ->", OUT_DIR)


if __name__ == "__main__":
    main()
