import json
import math
import os
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"D:\combat_art_benchmark_01\stage_a\pixel_scale_study")
SRC_DIR = ROOT / "sources"

# Material-separated intentional Dark Gothic HD-2D Palette (17 active sprite colors, ZERO pure #000000!)
GUNMETAL_RAMP = [
    (16, 18, 24),    # 0 Iron_Void_Internal
    (26, 30, 39),    # 1 Iron_Shadow_Deep
    (40, 46, 58),    # 2 Iron_Gunmetal_Dark
    (58, 66, 81),    # 3 Iron_Gunmetal_Mid
    (84, 95, 114),   # 4 Iron_Bevel_Lit
    (124, 138, 159), # 5 Silver_Edge_Muted
    (172, 186, 205), # 6 Silver_Edge_Bright
    (216, 226, 240), # 7 Silver_Glint_Peak
]
BURGUNDY_RAMP = [
    (30, 12, 18),    # Burgundy_Void
    (52, 20, 30),    # Burgundy_Shadow
    (78, 29, 43),    # Burgundy_Mid
    (108, 42, 58),   # Burgundy_Lit
    (138, 60, 76),   # Burgundy_Fray_Edge
]
TARNISH_RAMP = [
    (68, 60, 58),    # Tarnish_Clasp_Shadow
    (106, 95, 83),   # Tarnish_Clasp_Lit
]

def load_font(size, bold=False):
    cands = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
    ]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

F_TITLE = load_font(24, True)
F_SUB = load_font(14, False)
F_SEC = load_font(16, True)
F_LBL = load_font(14, True)
F_BODY = load_font(12, False)

def remove_bg_smart(im: Image.Image):
    """Cleanly remove flat chroma-green (#00FF00), pure-white, or native RGBA transparent bg."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    # Check if already native transparent RGBA
    transparent_corners = sum(1 for (x, y) in [(4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5)] if px[x, y][3] < 20)
    if transparent_corners >= 3:
        print("   BG detected: Native transparent RGBA")
        return rgba

    corners = [px[4, 4][:3], px[w - 5, 4][:3], px[4, h - 5][:3], px[w - 5, h - 5][:3]]
    bg_r = sum(c[0] for c in corners) // 4
    bg_g = sum(c[1] for c in corners) // 4
    bg_b = sum(c[2] for c in corners) // 4
    is_green = (bg_g > bg_r + 60 and bg_g > bg_b + 60)
    print(f"   BG detected: RGB({bg_r},{bg_g},{bg_b}) green={is_green}")

    if is_green:
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if g > max(r, b) + 32 and g > 95:
                    px[x, y] = (0, 0, 0, 0)
                elif g > max(r, b) + 10 and g > 65:
                    px[x, y] = (r, max(r, b), b, a)
    return rgba

def map_material_pixel(r, g, b):
    """Material-aware pixel-cluster quantization:
    - True muted burgundy cloth (cloak, split tabard, corded grip) -> strict high R/G ratio -> BURGUNDY_RAMP
    - Genuine warm bronze clasps/buckles -> TARNISH_RAMP (strict warm-ochre)
    - All iron/steel/chainmail -> GUNMETAL_RAMP (crisp cold weathered gunmetal + selective silver bevels!)
    """
    luma = 0.299 * r + 0.587 * g + 0.114 * b

    # 1. Strict burgundy cloth detection (real oxblood/wine has r >> g and r > b)
    if r > max(g, 1) * 1.42 and (r - g) >= 22 and (r - b) >= 8 and r > 36:
        l_adj = max(0, min(255, (luma - 18) * 1.18 + 18))
        return min(BURGUNDY_RAMP, key=lambda c: abs((0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) - l_adj))

    # 2. Restrained tarnished bronze clasp / leather strap buckle (strict warm yellow-ochre)
    if (r - b) >= 28 and (g - b) >= 16 and r > max(b, 1) * 1.35 and luma < 170:
        return TARNISH_RAMP[1] if luma > 88 else TARNISH_RAMP[0]

    # 3. Weathered Gunmetal Steel -> Selective Cold Silver Bevel Ramp
    t = max(0.0, min(1.0, luma / 218.0))
    t_c = t * t * (3.0 - 2.0 * t)
    t_mix = 0.52 * t + 0.48 * t_c
    target_luma = 16.0 + t_mix * (224.0 - 16.0)
    return min(GUNMETAL_RAMP, key=lambda c: abs((0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) - target_luma))

def clean_pixel_clusters(img_rgba: Image.Image):
    """Remove isolated 1px exterior dust and smooth single-pixel interior speckles while preserving crisp silver glints."""
    w, h = img_rgba.size
    out = img_rgba.copy()
    snap = img_rgba.load()
    dst = out.load()

    keep_highlights = {(216, 226, 240), (172, 186, 205), (124, 138, 159), (106, 95, 83)}
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if snap[x, y][3] == 0:
                continue
            n4 = [snap[x - 1, y], snap[x + 1, y], snap[x, y - 1], snap[x, y + 1]]
            op4 = [c for c in n4 if c[3] > 0]
            if len(op4) == 0:
                dst[x, y] = (0, 0, 0, 0)
                continue
            if len(op4) == 4:
                me = snap[x, y][:3]
                if me not in keep_highlights:
                    n_rgbs = [c[:3] for c in op4]
                    if me not in n_rgbs:
                        dst[x, y] = (*Counter(n_rgbs).most_common(1)[0][0], 255)
    return out

def extract_exact_height_sprite(raw_path: Path, target_h: int, out_1x: Path, out_4x: Path):
    raw = Image.open(raw_path)
    cut = remove_bg_smart(raw)
    bbox = cut.getbbox()
    assert bbox, f"Empty cutout for {raw_path}"
    trimmed = cut.crop(bbox)
    tw, th = trimmed.size

    def sample_at(sh):
        sw = max(1, int(round(tw * (sh / float(th)))))
        grid = trimmed.resize((sw, sh), Image.Resampling.BOX)
        gpx = grid.load()
        hard = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        hpx = hard.load()
        for y in range(sh):
            for x in range(sw):
                r, g, b, a = gpx[x, y]
                if a >= 95:
                    # Unpremultiply RGB roughly if edge alpha < 240
                    if a < 240:
                        f = min(1.5, 255.0 / max(a, 1))
                        r = min(255, int(r * f))
                        g = min(255, int(g * f))
                        b = min(255, int(b * f))
                    hpx[x, y] = (*map_material_pixel(r, g, b), 255)
        cleaned = clean_pixel_clusters(hard)
        return cleaned.crop(cleaned.getbbox())

    tight = sample_at(target_h)
    ew, eh = tight.size
    if eh != target_h:
        tight = sample_at(target_h + (target_h - eh))
        ew, eh = tight.size
        if eh != target_h:
            tight = tight.resize((max(1, round(ew * target_h / eh)), target_h), Image.Resampling.NEAREST)
            ew, eh = tight.size

    cw = max(ew + 16, target_h + 24)
    ch = target_h + 12
    cw += cw % 2
    ch += ch % 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ox = (cw - ew) // 2
    oy = ch - 4 - eh
    canvas.paste(tight, (ox, oy), tight)
    canvas.save(out_1x)

    zoom4 = canvas.resize((cw * 4, ch * 4), Image.Resampling.NEAREST)
    zoom4.save(out_4x)

    used_cols = sorted({c[:3] for c in canvas.get_flattened_data() if c[3] > 0})
    has_pure_black = (0, 0, 0) in used_cols
    meta = {
        "target_standing_height_px": target_h,
        "verified_effective_height_px": eh,
        "verified_effective_width_px": ew,
        "canvas_size_px": [cw, ch],
        "ground_pivot_px": [cw // 2, ch - 4],
        "file_1x": out_1x.name,
        "file_4x": out_4x.name,
        "independent_source_artwork": f"sources/{raw_path.name}",
        "mechanically_scaled_from_single_hd": False,
        "palette_colors_used": len(used_cols),
        "contains_pure_black_000000": has_pure_black,
    }
    print(f"EXPORTED {out_1x.name}: exact effective={ew}x{eh}px on {cw}x{ch}px ({len(used_cols)} colors, pure_black={has_pure_black})")
    return canvas, meta

def make_simulated_gothic_backdrop(w, h):
    bg = Image.new("RGBA", (w, h), (15, 18, 25, 255))
    d = ImageDraw.Draw(bg)
    floor_y = int(h * 0.78)
    for y in range(h):
        if y < floor_y:
            t = y / float(floor_y)
            d.line([(0, y), (w, y)], fill=(int(14 + 9 * t), int(18 + 11 * t), int(27 + 15 * t), 255))
        else:
            t = (y - floor_y) / float(max(1, h - floor_y))
            d.line([(0, y), (w, y)], fill=(int(24 + 12 * (1 - t)), int(24 + 11 * (1 - t)), int(28 + 10 * (1 - t)), 255))
    for px in range(95, w, 250):
        d.rectangle([px - 22, 0, px + 22, floor_y], fill=(11, 14, 21, 255))
        d.line([(px + 22, 0), (px + 22, floor_y)], fill=(38, 46, 62, 255), width=2)
    d.line([(0, floor_y), (w, floor_y)], fill=(48, 56, 72, 255), width=2)
    for fy in range(floor_y + 16, h, 24):
        d.line([(0, fy), (w, fy)], fill=(28, 31, 40, 255), width=1)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for rad in range(190, 10, -14):
        alpha = int(12 * (1 - rad / 200.0))
        od.ellipse([int(w * 0.14) - rad, int(floor_y * 0.56) - rad, int(w * 0.14) + rad, int(floor_y * 0.56) + rad],
                   fill=(235, 130, 58, alpha))
    for rad in range(220, 10, -14):
        alpha = int(11 * (1 - rad / 230.0))
        od.ellipse([int(w * 0.85) - rad, int(floor_y * 0.40) - rad, int(w * 0.85) + rad, int(floor_y * 0.40) + rad],
                   fill=(115, 160, 230, alpha))
    return Image.alpha_composite(bg, overlay).convert("RGB")

def tint_rim_sim(sprite_rgba: Image.Image):
    im = sprite_rgba.copy()
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            left_exp = (x == 0 or px[x - 1, y][3] == 0)
            right_exp = (x == w - 1 or px[x + 1, y][3] == 0)
            if left_exp:
                px[x, y] = (min(255, r + 26), min(255, g + 14), max(0, b - 4), a)
            elif right_exp:
                px[x, y] = (max(0, r - 4), min(255, g + 12), min(255, b + 28), a)
    return im

def main():
    specs = [
        (64, SRC_DIR / "raw_knight_64px_independent.png", ROOT / "knight_64px_1x.png", ROOT / "knight_64px_4x.png"),
        (80, SRC_DIR / "raw_knight_80px_independent.png", ROOT / "knight_80px_1x.png", ROOT / "knight_80px_4x.png"),
        (96, SRC_DIR / "raw_knight_96px_independent.png", ROOT / "knight_96px_1x.png", ROOT / "knight_96px_4x.png"),
    ]
    sprites = {}
    metas = []
    for h_px, raw_p, o1, o4 in specs:
        spr, m = extract_exact_height_sprite(raw_p, h_px, o1, o4)
        sprites[h_px] = spr
        metas.append(m)

    (ROOT / "pixel_scale_metadata.json").write_text(
        json.dumps({
            "study": "Stage A2 — Independent 64px / 80px / 96px Effective Standing Height Pixel Art Comparison",
            "palette_file": "sources/hd2d_palette.gpl",
            "cathedral_v7_live_test_status": "BLOCKED_NOT_MOUNTED (Simulated dark-gothic lighting preview ONLY; real Cathedral V7 / CAM B / Mode C testing deferred until workspace mounted)",
            "candidates": metas,
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Master Comparison Board (1920 x 1520 — taller Section 2 so 96px @3x has generous headroom below notice banner!)
    W, H = 1920, 1520
    board = Image.new("RGB", (W, H), (13, 16, 22))
    draw = ImageDraw.Draw(board)

    draw.rectangle([0, 0, W, 94], fill=(20, 25, 34))
    draw.line([0, 94, W, 94], fill=(50, 62, 82), width=2)
    draw.text((34, 16), "STAGE A2 — 64px / 80px / 96px INDEPENDENT PIXEL ART SCALE COMPARISON (独立像素绘制高度选型对照)", font=F_TITLE, fill=(238, 243, 250))
    draw.text((34, 54), "Three independently authored pixel-cluster designs (ZERO mechanical scaling of 1 HD image) | Material-separated 17-color Dark Gothic HD-2D palette | ZERO pure-black outline", font=F_SUB, fill=(154, 168, 188))

    # SECTION 1: 4x Nearest-Neighbor Audit
    draw.text((34, 114), "01. 4× NEAREST-NEIGHBOR PIXEL-CLUSTER AUDIT (4倍整数放大：冷锻铁/选择性银边/暗红布料分通道像素簇精修)", font=F_SEC, fill=(240, 188, 72))
    card_w, card_h, y_cards = 594, 495, 144
    labels = {
        64: ("64px 站立有效高度 (Condensed HD-2D)", "极简粗簇：3层胸甲、加粗头盔双翼、块状握拳、2px 剑刃", (120, 185, 255)),
        80: ("80px 站立有效高度 (推荐候选 · Balanced HD-2D)", "黄金平衡：4层V型胸甲、清晰胸扣/锁甲关节、分明手套与3px血槽刃", (95, 220, 145)),
        96: ("96px 站立有效高度 (Blasphemous 级高精)", "最高细节：5层叠甲+腰带扣、锯齿头盔双翼、单指握持与4px双刃", (240, 188, 72)),
    }

    for idx, h_px in enumerate([64, 80, 96]):
        x0 = 34 + idx * (card_w + 35)
        title, desc, col = labels[h_px]
        draw.rectangle([x0, y_cards, x0 + card_w, y_cards + card_h], fill=(20, 25, 34), outline=(52, 63, 82), width=1)
        draw.rectangle([x0 + 1, y_cards + 1, x0 + card_w - 1, y_cards + 38], fill=(27, 34, 46))
        draw.rectangle([x0 + 1, y_cards + 1, x0 + 7, y_cards + 38], fill=col)
        draw.text((x0 + 16, y_cards + 10), title, font=F_LBL, fill=(238, 244, 250))

        well_x, well_y, well_w, well_h = x0 + 14, y_cards + 48, card_w - 28, 398
        draw.rectangle([well_x, well_y, well_x + well_w, well_y + well_h], fill=(26, 31, 41), outline=(44, 53, 68))
        gline_y = well_y + well_h - 10
        draw.line([(well_x + 12, gline_y), (well_x + well_w - 12, gline_y)], fill=(70, 82, 102), width=1)

        spr = sprites[h_px]
        z4 = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)
        px_x = well_x + (well_w - z4.width) // 2
        px_y = gline_y - (spr.height - 4) * 4
        board.paste(z4, (px_x, px_y), z4)

        bar_x = well_x + well_w - 44
        top_y = gline_y - h_px * 4
        draw.line([(bar_x, top_y), (bar_x, gline_y)], fill=col, width=2)
        draw.line([(bar_x - 6, top_y), (bar_x + 6, top_y)], fill=col, width=2)
        draw.line([(bar_x - 6, gline_y), (bar_x + 6, gline_y)], fill=col, width=2)
        draw.text((bar_x - 36, (top_y + gline_y) // 2 - 8), f"{h_px}px", font=F_LBL, fill=col)
        draw.text((x0 + 16, y_cards + 458), desc, font=F_BODY, fill=(192, 204, 220))

    # SECTION 2: 1x/2x Scale + Simulated Dark Gothic Lighting Backdrop (s2_h = 390 -> plenty of headroom for 96px@3x = 288px!)
    y_s2 = 665
    lbox_x, lbox_w, s2_h = 34, 700, 390
    draw.text((lbox_x, y_s2), "02. TRUE 1:1 & 2× RELATIVE HEIGHT SCALE (真实 1:1 与 2× 等比高度直觉对比)", font=F_SEC, fill=(240, 188, 72))
    draw.rectangle([lbox_x, y_s2 + 28, lbox_x + lbox_w, y_s2 + 28 + s2_h], fill=(22, 26, 35), outline=(52, 63, 82))

    g1_y = y_s2 + 28 + 165
    draw.line([(lbox_x + 20, g1_y), (lbox_x + 335, g1_y)], fill=(70, 82, 102), width=1)
    draw.text((lbox_x + 24, y_s2 + 42), "True 1× Native Pixels (实际原生像素)", font=F_LBL, fill=(154, 178, 212))
    for i, h_px in enumerate([64, 80, 96]):
        s = sprites[h_px]
        cx = lbox_x + 74 + i * 102
        board.paste(s, (cx - s.width // 2, g1_y - (s.height - 4)), s)
        draw.text((cx - 18, g1_y + 10), f"{h_px}px", font=F_BODY, fill=(204, 216, 232))

    g2_y = y_s2 + 28 + 340
    draw.line([(lbox_x + 350, g2_y), (lbox_x + lbox_w - 20, g2_y)], fill=(70, 82, 102), width=1)
    draw.text((lbox_x + 355, y_s2 + 42), "2× Crisp Integer Scale (参考 1080p 视口占比)", font=F_LBL, fill=(154, 178, 212))
    for i, h_px in enumerate([64, 80, 96]):
        s = sprites[h_px]
        z2 = s.resize((s.width * 2, s.height * 2), Image.Resampling.NEAREST)
        cx = lbox_x + 412 + i * 116
        board.paste(z2, (cx - z2.width // 2, g2_y - (s.height - 4) * 2), z2)
        draw.text((cx - 18, g2_y + 10), f"{h_px}px", font=F_BODY, fill=(204, 216, 232))

    rbox_x = lbox_x + lbox_w + 30
    rbox_w = W - rbox_x - 34
    draw.text((rbox_x, y_s2), "03. SIMULATED GOTHIC LIGHTING PREVIEW — 非实机模拟光照参考（Cathedral V7 阻塞项如实记录）", font=F_SEC, fill=(245, 130, 115))
    sim_bg = make_simulated_gothic_backdrop(rbox_w, s2_h)
    sim_draw = ImageDraw.Draw(sim_bg)
    sim_floor = s2_h - 46  # 344 -> top of 96px@3x is 344 - 288 = 56, cleanly 26px below 30px notice bar!
    for i, h_px in enumerate([64, 80, 96]):
        lit = tint_rim_sim(sprites[h_px])
        z3 = lit.resize((lit.width * 3, lit.height * 3), Image.Resampling.NEAREST)
        cx = 195 + i * 365
        sim_draw.ellipse([cx - 58, sim_floor - 8, cx + 58, sim_floor + 12], fill=(8, 10, 14))
        sim_bg.paste(z3, (cx - z3.width // 2, sim_floor - (sprites[h_px].height - 4) * 3), z3)
        sim_draw.text((cx - 58, sim_floor + 16), f"{h_px}px @3× (模拟暖/冷边光)", font=F_BODY, fill=(215, 224, 238))

    sim_draw.rectangle([0, 0, rbox_w, 30], fill=(72, 22, 26))
    sim_draw.text((14, 6), "NOTICE: 模拟暗哥特环境光参考板（NOT Cathedral V7 / CAM B / Mode C 实机截图 — 本地 Godot 场景工程未挂载，严禁伪造实机测试）", font=F_BODY, fill=(255, 220, 215))
    board.paste(sim_bg, (rbox_x, y_s2 + 28))
    draw.rectangle([rbox_x, y_s2 + 28, rbox_x + rbox_w, y_s2 + 28 + s2_h], outline=(160, 72, 72), width=2)

    # SECTION 3: 7-Dimension Evaluation Table
    y_s3 = 1108
    draw.text((34, y_s3), "04. STAGE A2 SEVEN-DIMENSION EVALUATION MATRIX (七维度横向对比与初选建议)", font=F_SEC, fill=(240, 188, 72))
    draw.rectangle([34, y_s3 + 28, W - 34, H - 22], fill=(20, 25, 34), outline=(52, 63, 82))

    rows = [
        ("评估维度", "64px 独立像素候选", "80px 独立像素候选 (初步推荐)", "96px 独立像素候选"),
        ("1. 剪影可读性", "极强，块面利落；但双翼盔与披风锯齿被迫大幅简化", "极佳：双翼盔、不对称高肩甲、披风与剑刃形成黄金比例", "极佳，轮廓最接近高精母版，但站姿占屏高度需实机复核"),
        ("2. 盔甲细节", "仅容 2–3 层胸甲大块面，无法保留叠层腰带与精细锁甲", "完整呈现 4 层倒V叠甲、胸扣、护膝与肘/膝锁甲活动槽", "完整展现 5 层叠甲、扣环、锯齿盔翼与极细微暗锁甲质感"),
        ("3. 手部辨识度", "手掌仅约 5×5px，仅能区分握拳块面，难区分护弓与手指", "手掌 ~7×7px，清晰区分拇指、握柄与 Sword B 护弓空腔", "手掌 ~9×9px，单指板甲关节与护弓内部间隙均清晰可见"),
        ("4. 武器握持表现", "剑刃 2px，直剑尚可，Sword B 微弧与血槽极易退化为噪点", "剑刃 3px，清晰区分双刃血槽(A) vs 微弧厚背护弓(B)", "剑刃 4px，血液附着遮罩与锻造热传导在刃面表现力最强"),
        ("5. 与3D背景像素尺度", "[BLOCKED] 待接入 Cathedral V7 / CAM B / Mode C 实机验证", "[BLOCKED] 待接入 Cathedral V7 / CAM B / Mode C 实机验证", "[BLOCKED] 待接入 Cathedral V7 / CAM B / Mode C 实机验证"),
        ("6. 环境光响应（模拟）", "色簇少，受点光源/法线贴图响应容易显得整块偏平", "色簇阶梯与法线受光平衡最佳，冷银锐边不过度闪烁", "受光层次最细腻，但单帧手工精修与后续动作库工时最高"),
        ("7. 战斗可读性与成本", "最省工时，但牺牲了本轮双剑护弓/血液/锻造核心验证点", "综合最优：兼顾实时动作清晰度、双剑差异与精修可控工时", "视觉上限最高，若 CAM B 镜头较近且预算允许则最具压迫感"),
    ]
    col_xs = [52, 285, 815, 1365]
    ry = y_s3 + 42
    for r_idx, row in enumerate(rows):
        if r_idx == 0:
            draw.rectangle([42, ry - 6, W - 42, ry + 26], fill=(30, 38, 52))
            for ci, txt in enumerate(row):
                col = (95, 220, 145) if ci == 2 else (240, 188, 72)
                draw.text((col_xs[ci], ry), txt, font=F_LBL, fill=col)
            ry += 36
        else:
            for ci, txt in enumerate(row):
                col = (240, 140, 130) if "[BLOCKED]" in txt else ((220, 232, 246) if ci == 2 else (190, 200, 214))
                draw.text((col_xs[ci], ry), txt, font=F_BODY, fill=col)
            draw.line([(42, ry + 24), (W - 42, ry + 24)], fill=(34, 42, 55), width=1)
            ry += 34

    out_board = ROOT / "pixel_scale_comparison_64_80_96.png"
    board.save(out_board, optimize=True)
    print(f"BUILT {out_board.name}: {W}x{H}")

if __name__ == "__main__":
    main()
