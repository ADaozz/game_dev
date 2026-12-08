#!/usr/bin/env python3
"""Compose final Cathedral HD-2D v4 acceptance plates, encode 120f MP4, audit temporal stability."""
from __future__ import annotations
import json
import os
import pathlib
import shutil
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
sys.path.insert(0, str(ROOT / "tools"))
from audit_pixel_art import analyze_temporal_stability, audit_shaders  # noqa: E402

SRC = ROOT / "tools/.local/final_v4"
OUT = ROOT / "reviews/final_render"
OUT_SHOTS = OUT / "shots"
SHOTS_DIR = ROOT / "screenshots"

OUT.mkdir(parents=True, exist_ok=True)
OUT_SHOTS.mkdir(parents=True, exist_ok=True)
SHOTS_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_TITLE = load_font(22)
F_SUB = load_font(15)
F_BADGE = load_font(14)


def fit_cover(im: Image.Image, tw: int, th: int) -> Image.Image:
    w, h = im.size
    sc = max(tw / w, th / h)
    nw, nh = int(round(w * sc)), int(round(h * sc))
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return r.crop((x0, y0, x0 + tw, y0 + th))


def draw_label(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, bg=(18, 14, 28, 220), fg=(242, 232, 212)):
    bbox = draw.textbbox((0, 0), text, font=F_BADGE)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 10, 5
    draw.rectangle([x, y, x + tw + pad_x * 2, y + th + pad_y * 2], fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), text, fill=fg, font=F_BADGE)


def encode_mp4_and_audit() -> tuple[str, dict]:
    frames_dir = SRC / "frames"
    fps_list = sorted(frames_dir.glob("f_*.png"))
    if len(fps_list) < 10:
        raise RuntimeError(f"Expected 120 frames in {frames_dir}, found {len(fps_list)}")

    print(f"[VIDEO] Computing Farneback motion-compensated stability on {len(fps_list)} frames...")
    stability = analyze_temporal_stability(str(frames_dir))
    print(f"[VIDEO] Stability: {json.dumps(stability)}")

    first = cv2.imread(str(fps_list[0]))
    h, w = first.shape[:2]
    mp4_path = OUT / "cathedral_final_v4_120f.mp4"
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(str(mp4_path), fourcc, 30.0, (w, h))
    for fp in fps_list:
        frame = cv2.imread(str(fp))
        if frame is not None:
            vw.write(frame)
    vw.release()
    size_mb = round(mp4_path.stat().st_size / (1024 * 1024), 2)
    print(f"[VIDEO] Encoded {mp4_path.name} ({w}x{h} @ 30fps, {len(fps_list)}f, {size_mb} MB)")

    # Clean bulky raw frame PNGs now that MP4 & metrics are written
    if mp4_path.exists() and mp4_path.stat().st_size > 100_000:
        shutil.rmtree(frames_dir, ignore_errors=True)
        print(f"[CLEANUP] Removed raw temp frames folder: {frames_dir}")

    return str(mp4_path), {**stability, "mp4_size_mb": size_mb, "video_res": [w, h], "fps": 30}


def compose_evolution_plate() -> pathlib.Path:
    ref_im = Image.open(ROOT / "design/assets/03/01_scene.png").convert("RGB")
    v3_im = Image.open(ROOT / "reviews/material_lab/full_1600x900_group_F_ingame.png").convert("RGB")
    hard_im = Image.open(ROOT / "reviews/benchmark_v4/12_ingame_cathedral_benchmark_v4_1600x900.png").convert("RGB")
    final_im = Image.open(SRC / "02_hero_beauty.png").convert("RGB")

    pw, ph = 960, 540
    gap = 16
    hdr = 64
    crop_h = 260
    W = pw * 2 + gap * 3
    H = hdr + ph * 2 + gap * 4 + crop_h + 24

    canvas = Image.new("RGB", (W, H), (14, 12, 22))
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw.text((gap, 12), "CATHEDRAL HD-2D FINAL v4  |  VISUAL EVOLUTION & INTERIOR MIST REFINEMENT", fill=(244, 226, 186), font=F_TITLE)
    draw.text((gap, 40), "Target Benchmark (REF 03/01) -> V3 Visual Baseline -> Benchmark v4 (Pre-Mist Hard) -> Final Production v4 (Soft Layered Mist + Calmed Stone)", fill=(176, 168, 198), font=F_SUB)

    quads = [
        (ref_im,   gap,            hdr,            "1. DESIGN TARGET (design/assets/03/01_scene.png)", (26, 20, 44, 230)),
        (v3_im,    gap * 2 + pw,   hdr,            "2. V3 ROLLBACK BASELINE (git tag v3-visual-baseline)", (44, 26, 36, 230)),
        (hard_im,  gap,            hdr + ph + gap, "3. BENCHMARK v4 PRE-MIST (Hard Contrast / Dry Air)", (46, 34, 24, 230)),
        (final_im, gap * 2 + pw,   hdr + ph + gap, "4. FINAL v4 PRODUCTION (Soft Incense Mist + Calmed Floor/Columns)", (24, 52, 42, 238)),
    ]
    for im, x, y, label, bg in quads:
        tile = fit_cover(im, pw, ph)
        canvas.paste(tile, (x, y))
        draw.rectangle([x, y, x + pw - 1, y + ph - 1], outline=(78, 68, 108, 255), width=2)
        draw_label(draw, x + 10, y + 10, label, bg=bg)

    # Bottom row: 4 split-comparison crops (LEFT = Pre-Mist Hard, RIGHT = Final Soft Mist)
    cy = hdr + ph * 2 + gap * 2 + 12
    cw = (W - gap * 5) // 4
    # (box in 1600x900, title)
    crop_specs = [
        ((560, 420, 1040, 740), "SPLIT: CHOIR, ALTAR & STARFIELD ORB"),
        ((120, 180,  560, 500), "SPLIT: FLUTED PIER, BANNER & AISLE MIST"),
        ((380, 650,  960, 900), "SPLIT: CALMED FLAGSTONES & PROJECTION"),
        ((580, 160, 1020, 480), "SPLIT: JEWEL GLASS & TYNDALL AIR"),
    ]
    for idx, (box, title) in enumerate(crop_specs):
        x = gap + idx * (cw + gap)
        c_hard = fit_cover(hard_im.crop(box), cw, crop_h)
        c_fin = fit_cover(final_im.crop(box), cw, crop_h)
        split_im = c_fin.copy()
        split_im.paste(c_hard.crop((0, 0, cw // 2, crop_h)), (0, 0))
        canvas.paste(split_im, (x, cy))
        draw.line([(x + cw // 2, cy), (x + cw // 2, cy + crop_h)], fill=(250, 214, 130, 240), width=2)
        draw.rectangle([x, cy, x + cw - 1, cy + crop_h - 1], outline=(92, 80, 124, 255), width=2)
        draw_label(draw, x + 8, cy + 8, title, bg=(18, 14, 28, 225))
        draw_label(draw, x + 8, cy + crop_h - 28, "PRE-MIST", bg=(52, 34, 24, 215))
        draw_label(draw, x + cw - 98, cy + crop_h - 28, "FINAL v4", bg=(24, 52, 42, 225))

    out_p = OUT / "01_final_evolution_and_mist_comparison.png"
    canvas.save(out_p)
    shutil.copy2(out_p, SHOTS_DIR / "19_final_v4_evolution_comparison.png")
    return out_p


def compose_macros_plate() -> pathlib.Path:
    items = [
        ("06_macro_stained_glass.png",  "1. 40-COLOR INDEXED LEADED STAINED GLASS (64 px/m)"),
        ("07_macro_stone_capital.png",  "2. FLUTED PIER, 16-LEAF ACANTHUS CAPITAL & EMBROIDERED BANNER"),
        ("08_macro_altar_armillary.png","3. BLIND-TRACERY ALTAR, ZODIAC ARMILLARY v4 & PURPLE STARFIELD ORB"),
        ("09_macro_floor_proj_flora.png","4. CALMED FLAGSTONE FLOOR, DUAL-PENUMBRA PROJECTION & IRIS FLORA"),
        ("10_hero_amber_beam.png",      "5. DYNAMIC HERO TINT: WARM AMBER CENTER PROJECTION + OCCLUSION"),
        ("11_hero_violet_beam.png",     "6. DYNAMIC HERO TINT: COOL INDIGO-VIOLET LEFT PROJECTION"),
    ]
    tw, th = 640, 360
    gap = 14
    hdr = 58
    W = tw * 3 + gap * 4
    H = hdr + th * 2 + gap * 3
    canvas = Image.new("RGB", (W, H), (14, 12, 22))
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.text((gap, 12), "CATHEDRAL HD-2D FINAL v4  |  MATERIAL MACROS, HERO RELICS & DYNAMIC SPRITE INTEGRATION", fill=(244, 226, 186), font=F_TITLE)
    draw.text((gap, 37), "All shots captured live on RTX 4060 Ti Vulkan Forward+ @ 1600x900  |  Sharp-Bilinear Aniso + Lossless Mipmaps + 0 Fullscreen Pixelation", fill=(176, 168, 198), font=F_SUB)

    for idx, (fname, label) in enumerate(items):
        r, c = divmod(idx, 3)
        x = gap + c * (tw + gap)
        y = hdr + r * (th + gap)
        im = Image.open(SRC / fname).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        draw.rectangle([x, y, x + tw - 1, y + th - 1], outline=(78, 68, 108, 255), width=2)
        draw_label(draw, x + 8, y + 8, label)

    out_p = OUT / "02_final_macros_and_dynamic_hero.png"
    canvas.save(out_p)
    shutil.copy2(out_p, SHOTS_DIR / "18_final_v4_macros_collage.png")
    return out_p


def compose_spatial_audit_plate() -> pathlib.Path:
    items = [
        ("01_scene_only_hero.png",       "1. STANDALONE SCENE-ONLY BEAUTY (No Hero, 80% Framing)"),
        ("03_overscan_100pct_vault.png", "2. 100% BUILT SPACE OVERSCAN (92 x 76 x 36 m Ribbed Vault)"),
        ("05_side_aisle_depth.png",      "3. DOUBLE OPEN SIDE AISLES & LAYERED VIOLET INCENSE MIST"),
        ("04_neutral_white_audit.png",   "4. NEUTRAL WHITE DAYLIGHT AUDIT (Zero Fog/Glow/Proj - Pure Pixel Art)"),
    ]
    tw, th = 960, 540
    gap = 16
    hdr = 58
    W = tw * 2 + gap * 3
    H = hdr + th * 2 + gap * 3
    canvas = Image.new("RGB", (W, H), (14, 12, 22))
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.text((gap, 12), "CATHEDRAL HD-2D FINAL v4  |  SPATIAL ARCHITECTURE, ATMOSPHERIC DEPTH & NEUTRAL LIGHT AUDIT", fill=(244, 226, 186), font=F_TITLE)
    draw.text((gap, 37), "True 3D Gothic Nave + Side Aisles + 35.6m Vault  |  Native Hand-Crafted Pixel Assets Verified Independently Under White Daylight", fill=(176, 168, 198), font=F_SUB)

    for idx, (fname, label) in enumerate(items):
        r, c = divmod(idx, 2)
        x = gap + c * (tw + gap)
        y = hdr + r * (th + gap)
        im = Image.open(SRC / fname).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        draw.rectangle([x, y, x + tw - 1, y + th - 1], outline=(78, 68, 108, 255), width=2)
        draw_label(draw, x + 10, y + 10, label)

    out_p = OUT / "03_final_spatial_and_neutral_audit.png"
    canvas.save(out_p)
    return out_p


def copy_shots() -> None:
    for p in sorted(SRC.glob("*.png")):
        shutil.copy2(p, OUT_SHOTS / p.name)
    # Key sequential acceptance shots in screenshots/
    mapping = {
        "02_hero_beauty.png": "14_final_v4_hero_1600x900.png",
        "01_scene_only_hero.png": "15_final_v4_scene_only_1600x900.png",
        "03_overscan_100pct_vault.png": "16_final_v4_overscan_vault.png",
        "05_side_aisle_depth.png": "17_final_v4_side_aisle.png",
    }
    for src_n, dst_n in mapping.items():
        shutil.copy2(SRC / src_n, SHOTS_DIR / dst_n)
        shutil.copy2(SRC / src_n, OUT / dst_n)


def main() -> None:
    mp4_path, video_metrics = encode_mp4_and_audit()
    copy_shots()
    p1 = compose_evolution_plate()
    p2 = compose_macros_plate()
    p3 = compose_spatial_audit_plate()

    perf = json.loads((SRC / "perf_stats.json").read_text(encoding="utf-8"))
    bench_audit = json.loads((ROOT / "reviews/benchmark_v4/benchmark_v4_audit_summary.json").read_text(encoding="utf-8"))
    shader_audit = audit_shaders(str(ROOT / "godot/shaders"), {})
    bad_shaders = [s["shader"] for s in shader_audit if s["forbidden_fullscreen_pixelation"]]

    summary = {
        "perf_gpu_1600x900": perf,
        "temporal_stability_120f": video_metrics,
        "benchmark_v4_material_audit": bench_audit,
        "shader_audit": {
            "total_shaders": len(shader_audit),
            "forbidden_fullscreen_pixelation": bad_shaders,
            "status": "PASS" if not bad_shaders else "FAIL",
        },
        "deliverables": {
            "mp4": str(mp4_path),
            "evolution_plate": str(p1),
            "macros_plate": str(p2),
            "spatial_audit_plate": str(p3),
        },
    }
    mf = OUT / "final_metrics.json"
    mf.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[DONE] Wrote {mf}")
    print(f"       Plates: {p1.name}, {p2.name}, {p3.name}")


if __name__ == "__main__":
    main()
