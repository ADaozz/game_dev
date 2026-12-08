"""Composite all Pass-2 rendered 3D Warrior acceptance views into 4 labeled comparison plates:
  - 04_warrior_turnaround_qa.png  : Front/Right/Left/Back ortho vs HD refs + 3/4 (Cycles & RT) + Clay + Wireframe
  - 05_warrior_closeups_qa.png    : Macro closeups side-by-side vs official 1254x1254 detail sheets (incl. Cycles Principled Hair!)
  - 06_warrior_hd2d_pixel_qa.png  : Tightly cropped integer-scaled native HD-2D pixel-art renders + true purple-blue normal map!
  - 07_warrior_iteration_diff.png : Pass 1 (before) vs Pass 2 (after) side-by-side fix comparison!
"""
import os
import numpy as np
from PIL import Image, ImageDraw

QA_DIR = r"d:\GameDev\cathedral-demo\tools\.local\warrior_qa"
V1_DIR = r"d:\GameDev\cathedral-demo\tools\.local\warrior_qa_v1"
REF_DIR = r"d:\GameDev\cathedral-demo\design\character_references\hero"
OUT_DIR = r"d:\GameDev\cathedral-demo\screenshots\acceptance"
os.makedirs(OUT_DIR, exist_ok=True)


def paste_fit(canvas, draw, path, box, title, border=(100, 102, 118), bg=(28, 28, 33)):
    x0, y0, x1, y1 = box
    draw.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=border, width=2)
    draw.rectangle([x0, y0, x1, y1], fill=bg)
    if os.path.exists(path):
        im = Image.open(path).convert("RGB")
        bw, bh = x1 - x0, y1 - y0 - 24
        sc = min(bw / im.width, bh / im.height)
        nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
        ir = im.resize((nw, nh), Image.LANCZOS)
        canvas.paste(ir, (x0 + (bw - nw) // 2, y0 + 24 + (bh - nh) // 2))
    draw.rectangle([x0, y0, x1, y0 + 24], fill=(22, 22, 27))
    draw.text((x0 + 8, y0 + 5), title, fill=(238, 232, 220))


def add_pixel_outline(rgba_pil: Image.Image, outline_rgb=(18, 14, 22)) -> Image.Image:
    a = np.array(rgba_pil.convert("RGBA"))
    mask = a[:, :, 3] > 128
    pad = np.pad(mask, 1, mode="constant", constant_values=False)
    dil = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    edge = dil & (~mask)
    out = a.copy()
    out[edge, 0] = outline_rgb[0]
    out[edge, 1] = outline_rgb[1]
    out[edge, 2] = outline_rgb[2]
    out[edge, 3] = 255
    out[~(mask | edge), 3] = 0
    return Image.fromarray(out)


def crop_alpha_tight(rgba_pil: Image.Image, pad=4) -> Image.Image:
    a = np.array(rgba_pil.convert("RGBA"))
    ys, xs = np.where(a[:, :, 3] > 64)
    if len(xs) == 0:
        return rgba_pil
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(a.shape[1], int(xs.max()) + pad + 1)
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(a.shape[0], int(ys.max()) + pad + 1)
    return rgba_pil.crop((x0, y0, x1, y1))


def main():
    stats_line = ""
    sp = os.path.join(QA_DIR, "warrior_stats.txt")
    if os.path.exists(sp):
        stats_line = open(sp, encoding="utf-8").readline().strip()

    # 1. TURNAROUND + CLAY + WIREFRAME + CYCLES SHOWCASE (1920 x 1460)
    W, H = 1920, 1460
    c1 = Image.new("RGB", (W, H), (16, 16, 20))
    d1 = ImageDraw.Draw(c1)
    d1.text((22, 12), f"WARRIOR V2 (PASS 2) — TURNAROUND, CLAY & TOPOLOGY  |  c. 187 cm  |  {stats_line}  |  Neutral Studio", fill=(242, 232, 210))

    r1_items = [
        (os.path.join(REF_DIR, "hero_front.png"), "REF: hero_front (Anchor)", (198, 164, 96)),
        (os.path.join(QA_DIR, "ortho_front_pbr.png"), "3D ORTHO FRONT (RT PBR)", (96, 178, 136)),
        (os.path.join(REF_DIR, "hero_side.png"), "REF: hero_side (Right)", (198, 164, 96)),
        (os.path.join(QA_DIR, "ortho_right_pbr.png"), "3D ORTHO RIGHT (Tri-View)", (96, 178, 136)),
        (os.path.join(REF_DIR, "hero_back.png"), "REF: hero_back (2x pauldron fixed)", (198, 164, 96)),
        (os.path.join(QA_DIR, "ortho_back_pbr.png"), "3D ORTHO BACK (L-sh Fixed!)", (96, 178, 136)),
    ]
    cw = (W - 20 * 7) // 6
    for i, (p, lb, bc) in enumerate(r1_items):
        x0 = 20 + i * (cw + 20)
        paste_fit(c1, d1, p, (x0, 44, x0 + cw, 504), lb, bc)

    r2_items = [
        (os.path.join(QA_DIR, "cycles_hero_34_with_sword.png"), "CYCLES 3/4 + SWORD (Hair BSDF)", (180, 145, 225)),
        (os.path.join(QA_DIR, "ortho_left_pbr.png"), "3D ORTHO LEFT (Mantle Side)", (96, 178, 136)),
        (os.path.join(QA_DIR, "hero_34_back.png"), "3/4 BACK BEAUTY (Crimson+Cross)", (96, 178, 136)),
        (os.path.join(QA_DIR, "clay_front.png"), "WHITE CLAY FRONT (No Tex+AO)", (148, 148, 162)),
        (os.path.join(QA_DIR, "clay_right.png"), "WHITE CLAY RIGHT", (148, 148, 162)),
        (os.path.join(QA_DIR, "clay_back.png"), "WHITE CLAY BACK", (148, 148, 162)),
    ]
    for i, (p, lb, bc) in enumerate(r2_items):
        x0 = 20 + i * (cw + 20)
        paste_fit(c1, d1, p, (x0, 526, x0 + cw, 986), lb, bc)

    r3_items = [
        (os.path.join(QA_DIR, "wire_34.png"), "MESH TOPOLOGY: 3/4 Wireframe", (130, 145, 185)),
        (os.path.join(QA_DIR, "clay_face_34.png"), "HEAD WHITE CLAY (Combed Locks)", (148, 148, 162)),
        (os.path.join(QA_DIR, "cycles_face_34.png"), "CYCLES HEAD 3/4 (Principled Hair BSDF)", (180, 145, 225)),
        (os.path.join(QA_DIR, "close_face_34.png"), "EEVEE/GLB HEAD 3/4 (RT Quad Locks)", (96, 178, 136)),
    ]
    cw3 = (W - 20 * 5) // 4
    for i, (p, lb, bc) in enumerate(r3_items):
        x0 = 20 + i * (cw3 + 20)
        paste_fit(c1, d1, p, (x0, 1008, x0 + cw3, 1440), lb, bc)
    p1 = os.path.join(OUT_DIR, "04_warrior_turnaround_qa.png")
    c1.save(p1)
    print("Saved", p1)

    # 2. MACRO CLOSEUPS SIDE-BY-SIDE VS OFFICIAL 1254x1254 SHEETS (1920 x 1220)
    c2 = Image.new("RGB", (1920, 1220), (16, 16, 20))
    d2 = ImageDraw.Draw(c2)
    d2.text((22, 12), "WARRIOR V2 (PASS 2) — MACRO DETAIL CLOSEUPS vs OFFICIAL 1254x1254 REFS (Both Cycles Hair BSDF & EEVEE/GLB Shown!)", fill=(242, 232, 210))
    pairs = [
        (os.path.join(REF_DIR, "hero_face_closeup.png"), "REF: Face & Hair (1254^2)", (198, 164, 96),
         os.path.join(QA_DIR, "cycles_face_front.png"), "CYCLES: Principled Hair BSDF", (180, 145, 225)),
        (os.path.join(QA_DIR, "close_face_front.png"), "EEVEE/GLB: RT Hair Locks Front", (96, 178, 136),
         os.path.join(QA_DIR, "close_face_34.png"), "EEVEE/GLB: RT Hair Locks 3/4", (96, 178, 136)),
        (os.path.join(REF_DIR, "hero_shoulder_chest_armor_closeup.png"), "REF: Upper Armor (1254^2)", (198, 164, 96),
         os.path.join(QA_DIR, "close_upper_armor.png"), "3D: Pauldron, Cowl & Ring", (96, 178, 136)),
        (os.path.join(REF_DIR, "hero_belt_equipment_closeup.png"), "REF: Belt & Pouch (1254^2)", (198, 164, 96),
         os.path.join(QA_DIR, "close_belt_pouch.png"), "3D: Sculpted Belt + Iron Ring", (96, 178, 136)),
        (os.path.join(REF_DIR, "hero_cloak_fabric_emblem_closeup.png"), "REF: Cloak & Emblem (1254^2)", (198, 164, 96),
         os.path.join(QA_DIR, "close_cloak_back.png"), "3D: Deep Crimson + Gold Cross", (96, 178, 136)),
        (os.path.join(QA_DIR, "close_arm_hand.png"), "3D: Dirty Wraps, Bracer & Hand", (96, 178, 136),
         os.path.join(QA_DIR, "close_boots.png"), "3D: Lean Laced Boots (Z=0.0)", (96, 178, 136)),
    ]
    cw6 = (1920 - 16 * 7) // 6
    for i, (tp, tl, tc, bp, bl, bc) in enumerate(pairs):
        x0 = 16 + i * (cw6 + 16)
        paste_fit(c2, d2, tp, (x0, 44, x0 + cw6, 614), tl, tc)
        paste_fit(c2, d2, bp, (x0, 634, x0 + cw6, 1200), bl, bc)
    p2 = os.path.join(OUT_DIR, "05_warrior_closeups_qa.png")
    c2.save(p2)
    print("Saved", p2)

    # 3. NATIVE HD-2D PIXEL-ART ADAPTATION PLATE — TIGHTLY CROPPED + INTEGER NEAREST! (1920 x 760)
    c3 = Image.new("RGB", (1920, 760), (20, 19, 25))
    d3 = ImageDraw.Draw(c3)
    d3.text((22, 12), "WARRIOR V2 (PASS 2) — NATIVE 3D-TO-2D HD-2D PIXEL ART (Tight-Cropped Integer NEAREST Zoom, Zero Blur, True Normal Map)", fill=(242, 232, 210))

    px_items = [
        ("pixel_wide_96.png", "Wide Arena (~96px Hero)", True, (34, 32, 42)),
        ("pixel_side_160.png", "Combat Profile (~125px Hero)", True, (34, 32, 42)),
        ("pixel_34_240.png", "Hi-Bit 3/4 Neutral (~190px)", True, (34, 32, 42)),
        ("pixel_34_240_cathedral.png", "Hi-Bit 3/4 Cathedral Lit", True, (24, 20, 34)),
        ("pixel_34_240_normal.png", "Linear Camera Normal Map", False, (128, 128, 255)),
    ]
    cw_p = (1920 - 18 * 6) // 5
    for i, (fn, title, do_outline, bgc) in enumerate(px_items):
        x0 = 18 + i * (cw_p + 18)
        y0, x1, y1 = 46, x0 + cw_p, 736
        d3.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=(130, 122, 178), width=2)
        d3.rectangle([x0, y0, x1, y1], fill=bgc)
        fp = os.path.join(QA_DIR, fn)
        sz_tag = ""
        if os.path.exists(fp):
            raw = crop_alpha_tight(Image.open(fp).convert("RGBA"), pad=3)
            sz_tag = f" [{raw.width}x{raw.height}]"
            if do_outline:
                raw = add_pixel_outline(raw)
            bg_im = Image.new("RGBA", raw.size, (*bgc, 255))
            comp = Image.alpha_composite(bg_im, raw).convert("RGB")
            bw, bh = cw_p - 16, (y1 - y0 - 40)
            mult = max(1, min(bw // comp.width, bh // comp.height))
            up = comp.resize((comp.width * mult, comp.height * mult), Image.NEAREST)
            c3.paste(up, (x0 + (cw_p - up.width) // 2, y0 + 28 + (bh - up.height) // 2))
            sz_tag += f" x{mult}"
        d3.rectangle([x0, y0, x1, y0 + 24], fill=(22, 22, 28))
        d3.text((x0 + 8, y0 + 5), title + sz_tag, fill=(236, 232, 245))
    p3 = os.path.join(OUT_DIR, "06_warrior_hd2d_pixel_qa.png")
    c3.save(p3)
    print("Saved", p3)

    # 4. MANDATORY BEFORE / AFTER ITERATION DIFF PLATE (Pass 1 vs Pass 2!)
    if os.path.exists(os.path.join(V1_DIR, "ortho_front_pbr.png")):
        c4 = Image.new("RGB", (1920, 960), (15, 15, 19))
        d4 = ImageDraw.Draw(c4)
        d4.text((22, 12), "WARRIOR ITERATION DIFF — TOP: PASS 1 (BEFORE)   |   BOTTOM: PASS 2 (AFTER ROOT-CAUSE FIXES)", fill=(246, 228, 192))
        diffs = [
            ("ortho_front_pbr.png", "ortho_front_pbr.png", "Front Full Body & Proportions"),
            ("ortho_back_pbr.png", "ortho_back_pbr.png", "Back Cloak Crimson & L-Shoulder"),
            ("close_face_front.png", "cycles_face_front.png", "Face & Hair (Cycles Hair BSDF)"),
            ("close_belt_pouch.png", "close_belt_pouch.png", "Belt, Iron Ring & Skirt Detail"),
            ("close_arm_hand.png", "close_arm_hand.png", "Forearm Wraps & Scarred Bracer"),
            ("close_boots.png", "close_boots.png", "Laced Boots & Floor Grounding"),
        ]
        for i, (f1, f2, lb) in enumerate(diffs):
            x0 = 16 + i * (cw6 + 16)
            paste_fit(c4, d4, os.path.join(V1_DIR, f1), (x0, 44, x0 + cw6, 488), f"BEFORE: {lb}", (185, 92, 92))
            paste_fit(c4, d4, os.path.join(QA_DIR, f2), (x0, 506, x0 + cw6, 944), f"AFTER: {lb}", (96, 192, 136))
        p4 = os.path.join(OUT_DIR, "07_warrior_iteration_diff.png")
        c4.save(p4)
        print("Saved", p4)


if __name__ == "__main__":
    main()
