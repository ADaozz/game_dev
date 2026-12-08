"""Composite all S0 HD-2D Rendering Vertical Slice GPU screenshots into 4 crystal-clear acceptance plates:
  - 08_hd2d_slice_hero_shot.png            : Full 1600x900 Godot Forward+ Beauty Frame + Ref comparison strip
  - 09_hd2d_slice_lighting_and_closeups.png: Neutral white audit + Dynamic Left/Right candle relighting + Pier/Hero closeups
  - 10_hd2d_texel_density_benchmark.png    : Empirical 32 vs 64 vs 128 px/m scene texel density + 2.5x stone/floor crops
  - 11_hd2d_sprite_precision_benchmark.png : Hero 64/96/128 px height in-engine + LOW/MID/HIGH 3D mesh offline bake diff!
"""
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw

SHOT_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hd2d_slice_shots"
SPR_DIR = r"d:\GameDev\cathedral-demo\godot\assets\sprites\hd2d_hero"
REF_SCENE = r"d:\GameDev\cathedral-demo\design\assets\03\01_scene.png"
REF_DETAIL = r"d:\GameDev\cathedral-demo\design\assets\03\02_detail.png"
REF_HERO = r"d:\GameDev\cathedral-demo\design\character_references\hero\hero_front.png"
OUT_DIR = r"d:\GameDev\cathedral-demo\screenshots\acceptance"
os.makedirs(OUT_DIR, exist_ok=True)


def draw_ascii(draw, xy, text, fill=(240, 234, 222)):
    safe = text.replace("—", "-").replace("★", "[REC]")
    draw.text(xy, safe, fill=fill)


def paste_fit(canvas, draw, path, box, title, border=(98, 168, 140), bg=(20, 20, 26), mode=Image.LANCZOS):
    x0, y0, x1, y1 = box
    draw.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=border, width=2)
    draw.rectangle([x0, y0, x1, y1], fill=bg)
    if os.path.exists(path):
        im = Image.open(path).convert("RGB")
        bw, bh = x1 - x0, y1 - y0 - 24
        sc = min(bw / im.width, bh / im.height)
        nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
        ir = im.resize((nw, nh), mode)
        canvas.paste(ir, (x0 + (bw - nw) // 2, y0 + 24 + (bh - nh) // 2))
    draw.rectangle([x0, y0, x1, y0 + 24], fill=(18, 18, 24))
    draw_ascii(draw, (x0 + 8, y0 + 5), title, fill=(240, 234, 222))


def paste_crop_nearest(canvas, draw, path, norm_box, box, title, border=(130, 145, 205)):
    x0, y0, x1, y1 = box
    draw.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=border, width=2)
    draw.rectangle([x0, y0, x1, y1], fill=(18, 18, 24))
    if os.path.exists(path):
        im = Image.open(path).convert("RGB")
        nx0, ny0, nx1, ny1 = norm_box
        cr = im.crop((int(im.width * nx0), int(im.height * ny0), int(im.width * nx1), int(im.height * ny1)))
        bw, bh = x1 - x0, y1 - y0 - 24
        sc = min(bw / cr.width, bh / cr.height)
        nw, nh = max(1, int(cr.width * sc)), max(1, int(cr.height * sc))
        ir = cr.resize((nw, nh), Image.NEAREST)
        canvas.paste(ir, (x0 + (bw - nw) // 2, y0 + 24 + (bh - nh) // 2))
    draw.rectangle([x0, y0, x1, y0 + 24], fill=(18, 18, 24))
    draw.text((x0 + 8, y0 + 5), title, fill=(238, 232, 220))


def paste_sprite_tight(canvas, draw, path, box, title, bg=(30, 28, 38), border=(110, 178, 150)):
    x0, y0, x1, y1 = box
    draw.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=border, width=2)
    draw.rectangle([x0, y0, x1, y1], fill=bg)
    if os.path.exists(path):
        im = Image.open(path).convert("RGBA")
        a = np.array(im)
        # If RGB normal map (alpha all 255), crop using paired albedo alpha mask!
        alb_guess = path.replace("_nrm.png", ".png")
        if path.endswith("_nrm.png") and os.path.exists(alb_guess):
            am = np.array(Image.open(alb_guess).convert("RGBA"))[:, :, 3] > 128
        else:
            am = a[:, :, 3] > 128
        ys, xs = np.where(am)
        if len(xs):
            pad = 2
            im = im.crop((max(0, int(xs.min()) - pad), max(0, int(ys.min()) - pad),
                          min(im.width, int(xs.max()) + pad + 1), min(im.height, int(ys.max()) + pad + 1)))
        bg_im = Image.new("RGBA", im.size, (*bg, 255))
        comp = Image.alpha_composite(bg_im, im).convert("RGB")
        bw, bh = x1 - x0 - 12, y1 - y0 - 34
        mult = max(1, min(bw // comp.width, bh // comp.height))
        up = comp.resize((comp.width * mult, comp.height * mult), Image.NEAREST)
        canvas.paste(up, (x0 + (x1 - x0 - up.width) // 2, y0 + 28 + (bh - up.height) // 2))
        title = f"{title} ({comp.width}x{comp.height} x{mult})"
    draw.rectangle([x0, y0, x1, y0 + 24], fill=(18, 18, 24))
    draw.text((x0 + 8, y0 + 5), title, fill=(238, 232, 220))


def main():
    perf_str = ""
    pp = os.path.join(SHOT_DIR, "godot_perf_stats.json")
    if os.path.exists(pp):
        pd = json.load(open(pp, encoding="utf-8"))
        s0 = pd["shots"][0] if pd.get("shots") else {}
        perf_str = f"GPU: {pd.get('adapter','')} | DrawCalls: {s0.get('draw_calls','?')} | Prims: {s0.get('primitives','?')} | VRAM: {s0.get('vram_mb','?')} MB"

    # Also copy pure un-annotated 1600x900 native Forward+ hero beauty render!
    raw_hero = os.path.join(SHOT_DIR, "01_hero_slice_beauty.png")
    if os.path.exists(raw_hero):
        shutil.copy2(raw_hero, os.path.join(OUT_DIR, "08_hd2d_slice_raw_1600x900.png"))

    # PLATE 08: Main Beauty Frame + Wide Arena + Canonical Reference Comparison (1920 x 1240)
    c8 = Image.new("RGB", (1920, 1240), (14, 14, 18))
    d8 = ImageDraw.Draw(c8)
    draw_ascii(d8, (22, 12), f"S0 HD-2D GRAND SANCTUARY - REAL GODOT 4.7.2 FORWARD+ GPU RENDER (Triptych + 04 Vaults + 100% Overscan + 2D Warrior) | {perf_str}", fill=(244, 234, 210))
    paste_fit(c8, d8, raw_hero, (20, 44, 1340, 810), "GODOT 4.7 FORWARD+ - 80% DEFAULT CAMERA (FOV 32, 64 px/m Quiet Stone, 96px 2D Warrior + Normal Map, Tilt-Shift DOF)", (96, 194, 142))
    paste_fit(c8, d8, REF_SCENE, (1360, 44, 1900, 415), "FIXED REF: 03/01_scene.png (Heretical Sanctuary)", (205, 168, 92))
    paste_fit(c8, d8, REF_DETAIL, (1360, 435, 1900, 810), "FIXED REF: 03/02_detail.png (Pier Capital & Floor)", (205, 168, 92))

    paste_fit(c8, d8, os.path.join(SHOT_DIR, "02_wide_arena_beauty.png"), (20, 832, 635, 1220), "100% SPACE OVERSCAN: 04-Style Ribbed Vault & Side Aisles", (96, 178, 136))
    paste_fit(c8, d8, os.path.join(SHOT_DIR, "04_pier_capital_close.png"), (655, 832, 1270, 1220), "MACRO: Traditional Leaded Stained Glass (Zero Metal Bars!)", (96, 178, 136))
    paste_fit(c8, d8, os.path.join(SHOT_DIR, "05_hero_sprite_close.png"), (1290, 832, 1900, 1220), "CLOSEUP: 96px 2D Warrior Sprite + Separated Broken Sword", (96, 178, 136))
    c8.save(os.path.join(OUT_DIR, "08_hd2d_slice_hero_shot.png"))
    print("Saved 08_hd2d_slice_hero_shot.png")

    # PLATE 09: Neutral White-Light Audit + Dynamic 2D Sprite Normal-Map Relighting Proof! (1920 x 1080)
    c9 = Image.new("RGB", (1920, 1080), (14, 14, 18))
    d9 = ImageDraw.Draw(c9)
    d9.text((22, 12), "S0 LIGHTING & NORMAL-MAP VERIFICATION — Neutral White Audit (No Purple Wash) + Live Dynamic Relighting on Flat 2D Sprite3D", fill=(244, 234, 210))
    paste_fit(c9, d9, os.path.join(SHOT_DIR, "03_neutral_white_audit.png"), (20, 44, 950, 550), "NEUTRAL WHITE DAYLIGHT AUDIT (Zero Fog/Glow/Caustic — Pure Geometry & Pixel PBR)", (158, 162, 178))
    paste_fit(c9, d9, raw_hero, (970, 44, 1900, 550), "FINAL CATHEDRAL ATMOSPHERE (Backlit Lancet + Floor Projection + Restrained Fog)", (96, 194, 142))
    paste_fit(c9, d9, os.path.join(SHOT_DIR, "06_hero_candle_left.png"), (20, 570, 635, 1060), "DYNAMIC LIGHT LEFT (Warm Amber -> Lights Right Pauldron!)", (225, 152, 72))
    paste_fit(c9, d9, os.path.join(SHOT_DIR, "07_hero_candle_right.png"), (655, 570, 1270, 1060), "DYNAMIC LIGHT RIGHT (Cool Cyan -> Lights Left Cloak Mantle!)", (82, 172, 230))
    paste_fit(c9, d9, os.path.join(SHOT_DIR, "13_hero_h96_side.png"), (1290, 570, 1900, 1060), "CLOSEUP: Carved Altar, Astral Armillary & Floor Mosaic", (96, 178, 136))
    c9.save(os.path.join(OUT_DIR, "09_hd2d_slice_lighting_and_closeups.png"))
    print("Saved 09_hd2d_slice_lighting_and_closeups.png")

    # PLATE 10: Scene Texel Density Empirical Benchmark (32 vs 64 vs 128 px/m!) (1920 x 1040)
    c10 = Image.new("RGB", (1920, 1040), (14, 14, 18))
    d10 = ImageDraw.Draw(c10)
    draw_ascii(d10, (22, 12), "EMPIRICAL BENCHMARK A - SCENE TEXEL DENSITY IN GODOT FORWARD+ (1.0 UV = 4.0m Exact World Metric, NEAREST Filtering)", fill=(244, 234, 210))
    cols = [
        ("08_texel_d32.png", "32 px/m (128x128 / 4m) - Chunky 16-bit HD-2D", (175, 145, 100)),
        ("09_texel_d64.png", "64 px/m (256x256 / 4m) - Octopath II Sweet Spot [REC]", (96, 198, 142)),
        ("10_texel_d128.png", "128 px/m (512x512 / 4m) - Hi-Bit Dense Masonry", (120, 155, 215)),
    ]
    cw3 = (1920 - 20 * 4) // 3
    for i, (fn, title, bc) in enumerate(cols):
        x0 = 20 + i * (cw3 + 20)
        p = os.path.join(SHOT_DIR, fn)
        paste_fit(c10, d10, p, (x0, 44, x0 + cw3, 470), title, bc)
        paste_crop_nearest(c10, d10, p, (0.08, 0.30, 0.44, 0.72), (x0, 490, x0 + cw3, 755), f"ZOOM 2.5x: Pier Plinth & Wall Masonry ({fn[9:-4]})", bc)
        paste_crop_nearest(c10, d10, p, (0.42, 0.56, 0.86, 0.94), (x0, 773, x0 + cw3, 1022), f"ZOOM 2.5x: Flagstone Floor + 96px Warrior", bc)
    c10.save(os.path.join(OUT_DIR, "10_hd2d_texel_density_benchmark.png"))
    print("Saved 10_hd2d_texel_density_benchmark.png")

    # PLATE 11: Hero Pixel Height (64/96/128 px) & Offline 3D Mesh Budget (LOW/MID/HIGH) Benchmark! (1920 x 1140)
    rep = {}
    rp = os.path.join(SPR_DIR, "sprite_benchmark_report.json")
    if os.path.exists(rp):
        rep = json.load(open(rp, encoding="utf-8"))
    ls = rep.get("lod_stats", {})
    df = rep.get("diffs", {})

    c11 = Image.new("RGB", (1920, 1140), (14, 14, 18))
    d11 = ImageDraw.Draw(c11)
    d11.text((22, 12), "EMPIRICAL BENCHMARK B — HERO SPRITE HEIGHT (64 vs 96 vs 128 px) & DEAD CELLS 3D SOURCE MESH BUDGET (LOW vs MID vs HIGH)", fill=(244, 234, 210))

    # Row 1: In-engine 64px vs 96px vs 128px hero height comparison (all locked to 1.87m world height!)
    r1 = [
        ("11_hero_res_h64.png", "IN-ENGINE: 64 px Tall Hero (34 px/m)", (175, 145, 100)),
        ("05_hero_sprite_close.png", "IN-ENGINE: 96 px Tall Hero (51 px/m) ★", (96, 198, 142)),
        ("12_hero_res_h128.png", "IN-ENGINE: 128 px Tall Hero (68 px/m)", (120, 155, 215)),
    ]
    for i, (fn, lb, bc) in enumerate(r1):
        x0 = 20 + i * (cw3 + 20)
        paste_fit(c11, d11, os.path.join(SHOT_DIR, fn), (x0, 44, x0 + cw3, 420), lb, bc)

    # Row 2: Raw integer-zoomed sprites & linear normal maps for LOW / MID / HIGH 3D source mesh at 96px!
    t_lo = ls.get("low", {}).get("total_tris", "?")
    t_md = ls.get("mid", {}).get("total_tris", "?")
    t_hi = ls.get("high", {}).get("total_tris", "?")
    d_lo = df.get("h96_low_vs_high", {})
    d_md = df.get("h96_mid_vs_high", {})
    d128_lo = df.get("h128_low_vs_high", {})
    d128_md = df.get("h128_mid_vs_high", {})

    cw6 = (1920 - 16 * 7) // 6
    r2 = [
        (REF_HERO, "REF: hero_front.png", (205, 168, 92), False),
        (os.path.join(SPR_DIR, "hero_h96_low.png"), f"96px LOW ({t_lo} tris)", (190, 145, 95), True),
        (os.path.join(SPR_DIR, "hero_h96_mid.png"), f"96px MID ({t_md} tris)", (96, 198, 142), True),
        (os.path.join(SPR_DIR, "hero_h96_high.png"), f"96px HIGH ({t_hi} tris)", (120, 155, 215), True),
        (os.path.join(SPR_DIR, "hero_h96_low_nrm.png"), "Normal LOW", (150, 130, 220), True),
        (os.path.join(SPR_DIR, "hero_h96_mid_nrm.png"), "Normal MID", (150, 130, 220), True),
    ]
    for i, (p, lb, bc, is_sp) in enumerate(r2):
        x0 = 16 + i * (cw6 + 16)
        if is_sp:
            bgc = (128, 128, 255) if "_nrm" in p else (30, 28, 38)
            paste_sprite_tight(c11, d11, p, (x0, 444, x0 + cw6, 800), lb, bg=bgc, border=bc)
        else:
            paste_fit(c11, d11, p, (x0, 444, x0 + cw6, 800), lb, bc)

    # Row 3: 64px vs 96px vs 128px zoomed sprites + 4-frame Idle strip preview!
    r3 = [
        (os.path.join(SPR_DIR, "hero_h64_mid.png"), "ZOOM: 64px MID", (175, 145, 100)),
        (os.path.join(SPR_DIR, "hero_h128_low.png"), "ZOOM: 128px LOW", (190, 145, 95)),
        (os.path.join(SPR_DIR, "hero_h128_mid.png"), "ZOOM: 128px MID", (96, 198, 142)),
        (os.path.join(SPR_DIR, "hero_h128_high.png"), "ZOOM: 128px HIGH", (120, 155, 215)),
        (os.path.join(SPR_DIR, "hero_h96_mid_idle_0.png"), "Idle Frame 0", (96, 178, 136)),
        (os.path.join(SPR_DIR, "hero_h96_mid_idle_2.png"), "Idle Frame 2", (96, 178, 136)),
    ]
    for i, (p, lb, bc) in enumerate(r3):
        x0 = 16 + i * (cw6 + 16)
        paste_sprite_tight(c11, d11, p, (x0, 818, x0 + cw6, 1094), lb, bg=(30, 28, 38), border=bc)

    summary = (
        f"QUANTITATIVE DIFF vs HIGH ({t_hi} tris):   "
        f"96px LOW ({t_lo} tris) IoU={d_lo.get('silhouette_iou','?')} RGB_MAE={d_lo.get('rgb_mae_pct','?')}% NrmErr={d_lo.get('normal_mean_deg','?')} deg   |   "
        f"96px MID ({t_md} tris) IoU={d_md.get('silhouette_iou','?')} RGB_MAE={d_md.get('rgb_mae_pct','?')}% NrmErr={d_md.get('normal_mean_deg','?')} deg   |   "
        f"128px MID IoU={d128_md.get('silhouette_iou','?')} RGB_MAE={d128_md.get('rgb_mae_pct','?')}% NrmErr={d128_md.get('normal_mean_deg','?')} deg"
    )
    d11.rectangle([16, 1104, 1904, 1132], fill=(24, 26, 36), outline=(96, 168, 136))
    d11.text((28, 1111), summary, fill=(224, 244, 228))
    c11.save(os.path.join(OUT_DIR, "11_hd2d_sprite_precision_benchmark.png"))
    print("Saved 11_hd2d_sprite_precision_benchmark.png")


if __name__ == "__main__":
    main()
