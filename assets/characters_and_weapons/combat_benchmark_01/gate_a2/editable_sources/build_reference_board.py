r"""
Build Gate A2 5-Game Pixel Craftsmanship Reference Study Board.
Uses real captured 1080p60 gameplay frames from:
  1. Octopath Traveler II
  2. Blasphemous II
  3. The Last Faith
  4. Castlevania: Symphony of the Night
  5. Castlevania: Order of Ecclesia

Outputs:
  D:\combat_art_benchmark_01\art\combat_benchmark_01\gate_a2\references\REFERENCE_PIXEL_CRAFT_BOARD.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REF_DIR = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\2ec40164-ad0a-45f2-bddf-c0ecae095777\scratch\a2_refs")
BLASPHEMOUS_FRAME = Path(r"D:\combat_art_benchmark_01\research\combat\contact_sheets\frames\cs_04_blasphemous2_ruego_al_alba_1080p60__01_f068.png")
OUT_PATH = Path(r"D:\combat_art_benchmark_01\art\combat_benchmark_01\gate_a2\references\REFERENCE_PIXEL_CRAFT_BOARD.png")

def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

def extract_dominant_swatches(img: Image.Image, n: int = 10):
    # Quantize with median cut via PIL to find representative colors
    q = img.convert("RGB").quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: n * 3]
    cols = [(pal[i], pal[i + 1], pal[i + 2]) for i in range(0, len(pal), 3)]
    # Sort by luminance
    cols.sort(key=lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])
    return cols

def wrap_text(draw, text, font, max_w):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def main():
    W, H = 2600, 1780
    bg = (16, 17, 21)
    card_bg = (24, 26, 33)
    border = (62, 66, 80)
    accent_gold = (196, 165, 114)
    accent_silver = (190, 204, 218)
    accent_burgundy = (178, 72, 86)
    text_main = (232, 234, 240)
    text_dim = (164, 170, 184)

    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)

    f_title = load_font(34, bold=True)
    f_sub = load_font(19, bold=False)
    f_h2 = load_font(22, bold=True)
    f_h3 = load_font(16, bold=True)
    f_body = load_font(15, bold=False)
    f_small = load_font(13, bold=False)

    # Header
    draw.rectangle([0, 0, W, 118], fill=(20, 22, 28))
    draw.line([0, 118, W, 118], fill=accent_gold, width=2)
    draw.text((40, 20), "GATE A2 MANDATORY REFERENCE STUDY — FIVE-GAME PIXEL CRAFTSMANSHIP & HD-2D INTEGRATION BOARD", font=f_title, fill=text_main)
    draw.text((40, 68), "Direct Visual Inspection of Real 1080p60 Gameplay Frames  |  Strict Separation of [Direct Observation] vs. [Project Design Interpretation]", font=f_sub, fill=accent_gold)

    entries = [
        {
            "title": "01. OCTOPATH TRAVELER II",
            "role": "Primary Benchmark: HD-2D 3D Integration & Lighting",
            "path": REF_DIR / "octopath2_live_f1.png",
            "env_box": (420, 240, 1520, 860),
            "sprite_box": (895, 392, 1020, 540),
            "obs": [
                "Crisp pixel edges stay sharp inside blurred 3D DoF terrain & grounded cast shadows.",
                "Armored figure uses dark steel body separated from crimson surcoat by 1-2px pale specular trim.",
                "Hue-shifted warm shadow & sunlit shoulder accents respond to scene light without washing out silhouette."
            ],
            "rule": [
                "Target HD-2D pixel-to-architecture clarity: zero bilinear sprite smear against 3D stone.",
                "Keep dark armor coherent planes with selective cold-silver rim ridges so Cathedral light reads cleanly."
            ]
        },
        {
            "title": "02. BLASPHEMOUS II",
            "role": "Primary Benchmark: Gothic Helm, Armor & Combat Readability",
            "path": BLASPHEMOUS_FRAME,
            "env_box": (120, 80, 740, 432),
            "sprite_box": (422, 232, 650, 432),
            "obs": [
                "Conical Capirote helm owns instant silhouette via vertical apex + sharp metallic specular strip.",
                "Breastplate renders as bold cohesive dark-slate-to-bright-steel planes, NOT noisy speckled dithering.",
                "Ruego al Alba sword reads immediately via clean pale edge bevel contrasted against crimson grip wrap."
            ],
            "rule": [
                "Protect twin-winged Gothic helmet negative-space gap & crisp visor bevel at native pixel resolution.",
                "Express blade fullness & cutting edge through clean 2-3 value metal planes, never muddy gray outline."
            ]
        },
        {
            "title": "03. THE LAST FAITH",
            "role": "Primary Benchmark: Cathedral Scale & Dark Gothic Wardrobe",
            "path": REF_DIR / "the_last_faith_f2.png",
            "env_box": (380, 260, 1540, 960),
            "sprite_box": (935, 705, 1110, 895),
            "obs": [
                "Standing figure is ~165px in 1080p (~15.3% frame height) — nearly matching Cathedral V7 (~14.9% at 900p).",
                "Low-contrast slate-blue cathedral nave lets character separate via warm amber leather & bright silver sword edge.",
                "Dark longcoat folds remain structured mass planes catching top-down moonlight shafts."
            ],
            "rule": [
                "Validate 112px/128px standing candidates directly at ~134.5px @ 1600x900 Cathedral V7 screen scale.",
                "Use warm grey-brown leather + muted burgundy fabric + selective silver bevels to pop off cool dark stone."
            ]
        },
        {
            "title": "04. CASTLEVANIA: SYMPHONY OF THE NIGHT",
            "role": "Primary Benchmark: Cloak Massing & Dark Silhouette Elegance",
            "path": REF_DIR / "sotn_alucard_f1.png",
            "env_box": (460, 320, 1460, 940),
            "sprite_box": (840, 640, 1135, 895),
            "obs": [
                "Charcoal-black torso stays crisp in deep red/black shadow via sharp gold trim & pale inner value breaks.",
                "Billowing cape reads as 2-3 broad sweeping value planes rather than jagged sawtooth noise strips.",
                "Refined tall heroic proportions preserve hand, torso, and cloak legibility during fast combat movement."
            ],
            "rule": [
                "Reduce Stage A1 sawtooth cloak hem noise into 2-3 heavy layered burgundy cloth masses with grounded weight.",
                "Keep restrained antique-bronze clasps & cold-silver ridges sharp against blackened steel core."
            ]
        },
        {
            "title": "05. CASTLEVANIA: ORDER OF ECCLESIA",
            "role": "Primary Benchmark: Tight-Palette Material Separation",
            "path": REF_DIR / "ooe_shanoa_stand1.png",
            "env_box": (140, 280, 1180, 880),
            "sprite_box": (550, 440, 745, 720),
            "obs": [
                "Separates matte fabric, glossy deep-indigo sash, warm tan leather accents, and dark boots in one tight sprite.",
                "Each material uses distinct highlight sharpness & hue temperature instead of collapsing into flat monochrome.",
                "Limb articulation and posture stay cleanly readable against detailed stone masonry bricks."
            ],
            "rule": [
                "Abandon Gate A1's 12-color global clamp: author dedicated multi-step ramps for all 6 armor/cloth materials.",
                "Differentiate specular crispness: sharp on steel/silver, medium warm on bronze, soft matte on leather & burgundy cloth."
            ]
        },
    ]

    # Layout: 5 columns? No — 2 rows! Row 1: 3 wide cards (01, 02, 03), Row 2: 2 wide cards (04, 05) + 1 Synthesis Matrix Card!
    margin_x = 36
    gap = 26
    card_w = (W - 2 * margin_x - 2 * gap) // 3
    row1_y = 142
    card_h = 770
    row2_y = row1_y + card_h + 26

    positions = [
        (margin_x + 0 * (card_w + gap), row1_y),
        (margin_x + 1 * (card_w + gap), row1_y),
        (margin_x + 2 * (card_w + gap), row1_y),
        (margin_x + 0 * (card_w + gap), row2_y),
        (margin_x + 1 * (card_w + gap), row2_y),
    ]

    for idx, item in enumerate(entries):
        cx, cy = positions[idx]
        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=card_bg, outline=border, width=2)
        # Card header bar
        draw.rectangle([cx, cy, cx + card_w, cy + 62], fill=(32, 35, 45))
        draw.line([cx, cy + 62, cx + card_w, cy + 62], fill=border, width=1)
        draw.text((cx + 16, cy + 10), item["title"], font=f_h2, fill=text_main)
        draw.text((cx + 16, cy + 38), item["role"], font=f_small, fill=accent_gold)

        src = Image.open(item["path"]).convert("RGB")
        # Env crop (left)
        env_crop = src.crop(item["env_box"])
        env_target_w, env_target_h = 435, 250
        env_crop.thumbnail((env_target_w, env_target_h), Image.Resampling.LANCZOS)
        # Center inside box
        ex, ey = cx + 16, cy + 76
        draw.rectangle([ex, ey, ex + env_target_w, ey + env_target_h], fill=(12, 13, 16), outline=(52, 56, 68))
        px = ex + (env_target_w - env_crop.width) // 2
        py = ey + (env_target_h - env_crop.height) // 2
        canvas.paste(env_crop, (px, py))
        draw.rectangle([ex + 1, ey + env_target_h - 24, ex + env_target_w - 1, ey + env_target_h - 1], fill=(12, 13, 18))
        draw.text((ex + 8, ey + env_target_h - 20), "Gameplay Context Crop (1080p60 Source)", font=f_small, fill=(215, 220, 232))

        # Sprite crop (right, nearest neighbor zoom)
        sp_crop = src.crop(item["sprite_box"])
        sp_target_w, sp_target_h = card_w - env_target_w - 46, 250
        sx, sy = ex + env_target_w + 14, ey
        draw.rectangle([sx, sy, sx + sp_target_w, sy + sp_target_h], fill=(12, 13, 16), outline=accent_gold, width=2)
        # Fit preserving aspect using NEAREST
        scale = min((sp_target_w - 12) / sp_crop.width, (sp_target_h - 28) / sp_crop.height)
        nw = max(1, int(sp_crop.width * scale))
        nh = max(1, int(sp_crop.height * scale))
        sp_zoom = sp_crop.resize((nw, nh), Image.Resampling.NEAREST)
        canvas.paste(sp_zoom, (sx + (sp_target_w - nw) // 2, sy + 4 + (sp_target_h - 28 - nh) // 2))
        draw.rectangle([sx + 2, sy + sp_target_h - 24, sx + sp_target_w - 2, sy + sp_target_h - 2], fill=(16, 17, 22))
        draw.text((sx + 8, sy + sp_target_h - 20), f"Sprite Zoom ({scale:.1f}x NEAREST)", font=f_small, fill=accent_gold)

        # Sampled color strip from sprite crop
        swatches = extract_dominant_swatches(sp_crop, n=12)
        sw_y = ey + env_target_h + 12
        draw.text((cx + 16, sw_y), "Sampled Sprite Region Color Range (Luminance-Sorted):", font=f_small, fill=text_dim)
        sw_y += 20
        sw_w = (card_w - 32) // len(swatches)
        for i, col in enumerate(swatches):
            draw.rectangle([cx + 16 + i * sw_w, sw_y, cx + 16 + (i + 1) * sw_w - 3, sw_y + 22], fill=col, outline=(70, 74, 86))

        # Direct Observations
        ty = sw_y + 34
        draw.text((cx + 16, ty), "[DIRECT VISUAL OBSERVATIONS]", font=f_h3, fill=accent_silver)
        ty += 24
        for bullet in item["obs"]:
            lines = wrap_text(draw, "• " + bullet, f_body, card_w - 36)
            for ln in lines:
                draw.text((cx + 18, ty), ln, font=f_body, fill=text_main)
                ty += 20
            ty += 5

        ty += 6
        draw.line([cx + 16, ty, cx + card_w - 16, ty], fill=(50, 54, 66), width=1)
        ty += 10
        draw.text((cx + 16, ty), "[PROJECT DESIGN INTERPRETATION FOR GATE A2]", font=f_h3, fill=accent_burgundy)
        ty += 24
        for bullet in item["rule"]:
            lines = wrap_text(draw, "→ " + bullet, f_body, card_w - 36)
            for ln in lines:
                draw.text((cx + 18, ty), ln, font=f_body, fill=(224, 210, 214))
                ty += 20
            ty += 5

    # Card 6: Gate A2 Pixel Craftsmanship Synthesis Matrix
    cx, cy = margin_x + 2 * (card_w + gap), row2_y
    draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(28, 26, 32), outline=accent_gold, width=2)
    draw.rectangle([cx, cy, cx + card_w, cy + 62], fill=(42, 34, 40))
    draw.line([cx, cy + 62, cx + card_w, cy + 62], fill=accent_gold, width=2)
    draw.text((cx + 16, cy + 10), "06. GATE A2 SYNTHESIS & TARGET RULES", font=f_h2, fill=accent_gold)
    draw.text((cx + 16, cy + 38), "Actionable Production Standards Derived From 5-Game Audit", font=f_small, fill=text_main)

    sections = [
        ("1. Resolution & Screen-Scale Budget", [
            "Evaluate 96px, 112px (priority), 128px (priority), and 160px (optional) native weapon-free standing heights.",
            "Cathedral V7 CAM B reference (~134.5px @ 1600x900 = ~14.9% frame height) aligns directly with The Last Faith (~15.3% @ 1080p)."
        ]),
        ("2. Replace Mechanical Quantization (Gate A1 Defect)", [
            "NO global 12-color/17-color clamp, NO indiscriminate orphan pixel deletion, NO raw BOX downsample.",
            "Author 6 distinct material color ramps (40–95+ natural colors) with sharp steel speculars vs matte cloth/leather."
        ]),
        ("3. Hero Silhouette & Anatomical Hierarchy", [
            "Twin-winged Gothic helm MUST retain unmistakable open negative-space gap & recessed dark visor opening.",
            "Armor plates read as broad coherent blackened-steel planes (NOT muddy blue-grey or noisy V-stripes)."
        ]),
        ("4. Cloak Weight & Material Craft", [
            "Consolidate tattered burgundy cloak into 2–3 heavy coherent folded masses (SotN / OoE clarity).",
            "Eliminate Gate A1 sawtooth hem noise & baked extreme wind."
        ]),
        ("5. Functional Weapons & True Separation", [
            "Sword A (broad central fuller) & Sword B (narrow spine-offset fuller + knuckle-bow) authored clean & independent.",
            "Weapon-free Body Sprite + explicit Foreground Hand-Occlusion Layer verify true grip wrap without floating."
        ]),
    ]

    ty = cy + 80
    for heading, bullets in sections:
        draw.text((cx + 18, ty), heading, font=f_h3, fill=accent_gold)
        ty += 24
        for b in bullets:
            lines = wrap_text(draw, "• " + b, f_body, card_w - 40)
            for ln in lines:
                draw.text((cx + 22, ty), ln, font=f_body, fill=text_main)
                ty += 20
            ty += 4
        ty += 10

    # Footer
    draw.rectangle([0, H - 42, W, H], fill=(14, 15, 19))
    draw.text((40, H - 30), "Combat Art Benchmark 01  |  Gate A2 Mandatory Reference Study  |  Sources: Real 1080p60 Gameplay Captures (YouTube / Local Contact Sheets)  |  No Unverified Engine Claims", font=f_small, fill=text_dim)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_PATH)
    print(f"Saved: {OUT_PATH} ({canvas.size})")

if __name__ == "__main__":
    main()
