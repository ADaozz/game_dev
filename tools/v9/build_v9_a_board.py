# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\GameDev\game_dev"
CONCEPTS = os.path.join(ROOT, "assets", "environment", "cathedral_v9", "concepts")
REFS = os.path.join(ROOT, "assets", "environment", "cathedral_v9", "references")
OUT_DIR = os.path.join(ROOT, "reviews", "cathedral_v9", "art_direction")
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for p in [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\consola.ttf",
    ]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def lum_stats(im: Image.Image) -> tuple[float, float, float]:
    g = np.asarray(im.convert("L"), dtype=np.float32)
    return float(g.mean()), float(np.percentile(g, 10)), float(np.percentile(g, 90))


def main() -> None:
    items = [
        (
            "USER TARGET VISUAL REFERENCE (HD-2D Quality Anchor)",
            "Warm-ash ashlar piers, deep aisle shadow framing, calm reflective stone floor, golden upper-left clerestory beams",
            os.path.join(REFS, "user_target_hd2d_cathedral_ref.jpg"),
        ),
        (
            "DIRECTION A — Sacred Monumentality",
            "Warm sunlit ashlar sanctuary, grand bronze Armillary focal altar, clean open combat flagstones, warm candlelight",
            os.path.join(CONCEPTS, "v9_a_dir_a_sacred_monumentality_raw.png"),
        ),
        (
            "DIRECTION B — Decayed Liturgical Beauty (Bridges Gate M1 Moss)",
            "Cooler weathered ashlar, shattered lancet light, subtle moisture-driven moss on plinths/steps, clean center combat lane",
            os.path.join(CONCEPTS, "v9_a_dir_b_decayed_liturgical_beauty_raw.png"),
        ),
        (
            "DIRECTION C — Occult Architectural Elegance",
            "Deep slate-indigo masonry, high-contrast celestial brass astrolabe & eclipse altar, razor-crisp Knight silhouette contrast",
            os.path.join(CONCEPTS, "v9_a_dir_c_occult_architectural_elegance_raw.png"),
        ),
    ]

    pad = 24
    cell_w = 880
    img_h = 495  # 16:9
    thumb_w, thumb_h = 220, 124
    gray_w, gray_h = 220, 124
    header_h = 74
    card_h = 56 + img_h + 12 + thumb_h + 18

    W = pad * 3 + cell_w * 2
    H = header_h + pad * 3 + card_h * 2
    canvas = Image.new("RGB", (W, H), (16, 17, 21))
    draw = ImageDraw.Draw(canvas)

    f_title = load_font(26)
    f_sub = load_font(15)
    f_card = load_font(18)
    f_small = load_font(13)

    draw.text(
        (pad, 14),
        "GATE V9-A — THREE INDEPENDENT ART DIRECTIONS vs TARGET REFERENCE (WSL Codex gpt-5.6-sol + image_gen)",
        fill=(235, 226, 204),
        font=f_title,
    )
    draw.text(
        (pad, 46),
        "All 3 directions enforce open combat floor (no blocking pews), immutable 128px Knight proportion/silhouette, sculpted Gothic hierarchy & controlled value contrast.",
        fill=(168, 174, 186),
        font=f_sub,
    )

    for idx, (title, desc, path) in enumerate(items):
        col = idx % 2
        row = idx // 2
        x0 = pad + col * (cell_w + pad)
        y0 = header_h + pad + row * (card_h + pad)

        draw.rectangle([x0 - 2, y0 - 2, x0 + cell_w + 2, y0 + card_h + 2], fill=(24, 26, 32), outline=(66, 70, 82))
        draw.text((x0 + 10, y0 + 6), title, fill=(242, 224, 176) if idx > 0 else (164, 212, 255), font=f_card)
        draw.text((x0 + 10, y0 + 30), desc, fill=(175, 180, 190), font=f_small)

        im = Image.open(path).convert("RGB")
        mean_l, p10_l, p90_l = lum_stats(im)
        main_im = im.resize((cell_w, img_h), Image.Resampling.LANCZOS)
        canvas.paste(main_im, (x0, y0 + 52))

        strip_y = y0 + 52 + img_h + 10
        # 1) Grayscale value check
        gray_im = im.convert("L").resize((gray_w, gray_h), Image.Resampling.LANCZOS).convert("RGB")
        canvas.paste(gray_im, (x0 + 8, strip_y))
        draw.rectangle([x0 + 8, strip_y, x0 + 8 + gray_w, strip_y + 18], fill=(12, 13, 16))
        draw.text((x0 + 12, strip_y + 2), "Grayscale Value Readability", fill=(220, 222, 228), font=f_small)

        # 2) True 160x90 thumbnail scaled nearest/box into 220x124
        th160 = im.resize((160, 90), Image.Resampling.BOX).resize((thumb_w, thumb_h), Image.Resampling.NEAREST)
        tx = x0 + 8 + gray_w + 14
        canvas.paste(th160, (tx, strip_y))
        draw.rectangle([tx, strip_y, tx + thumb_w, strip_y + 18], fill=(12, 13, 16))
        draw.text((tx + 4, strip_y + 2), "160x90 Thumbnail Read", fill=(220, 222, 228), font=f_small)

        # 3) Luminance stats & artistic summary box
        sx = tx + thumb_w + 16
        draw.rectangle([sx, strip_y, x0 + cell_w - 8, strip_y + thumb_h], fill=(18, 20, 25), outline=(52, 56, 68))
        draw.text((sx + 10, strip_y + 8), f"Luma Mean: {mean_l:5.1f} / 255", fill=(235, 225, 200), font=f_small)
        draw.text((sx + 10, strip_y + 28), f"Shadows p10: {p10_l:4.1f}   Highlights p90: {p90_l:5.1f}", fill=(195, 202, 214), font=f_small)
        draw.text((sx + 10, strip_y + 48), f"Dynamic Span (p90-p10): {p90_l - p10_l:5.1f}", fill=(175, 212, 185), font=f_small)
        draw.text((sx + 10, strip_y + 68), f"Source: {os.path.basename(path)}", fill=(140, 148, 160), font=f_small)
        draw.text((sx + 10, strip_y + 88), f"Native Size: {im.width}x{im.height} px", fill=(140, 148, 160), font=f_small)

    out_path = os.path.join(OUT_DIR, "v9_a_three_art_directions_board.png")
    canvas.save(out_path)
    print(f"Saved: {out_path} ({W}x{H})")


if __name__ == "__main__":
    main()
