# -*- coding: utf-8 -*-
"""Assemble side-by-side RTX 4060 Ti visual comparison boards for V7.1 x Knight Gate A2 Pixelization."""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(r"D:\GameDev\game_dev")
RAW = ROOT / "reviews" / "cathedral_v7_1_knight_px" / "gpu_raw"
OUT = ROOT / "reviews" / "cathedral_v7_1_knight_px" / "boards"


def fit(im: Image.Image, tw: int, th: int) -> Image.Image:
    im = im.convert("RGB")
    s = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(im.width * s)), max(1, int(im.height * s))
    r = im.resize((nw, nh), Image.LANCZOS)
    c = Image.new("RGB", (tw, th), (16, 18, 22))
    c.paste(r, ((tw - nw) // 2, (th - nh) // 2))
    return c


def make_3col_board(title: str, subtitle: str, rows: list[tuple[str, list[pathlib.Path]]], out_p: pathlib.Path, zoom_crop=None):
    pad, hdr, pw, ph = 14, 62, 600, 338
    W = 3 * (pw + pad) + pad
    H = hdr + len(rows) * (ph + 30 + pad) + pad
    b = Image.new("RGB", (W, H), (16, 18, 22))
    d = ImageDraw.Draw(b)
    d.text((pad, 14), title, fill=(242, 236, 220))
    d.text((pad, 36), subtitle, fill=(170, 182, 198))
    col_titles = [
        "1. Original Frozen V7.1 (384-1024px)",
        "2. V7.1 x Knight Pipeline Tier 1 (160px stone, ~40-48px/m)",
        "3. V7.1 x Knight Pipeline Tier 2 (112px stone, ~28-32px/m)",
    ]
    for ri, (row_lbl, paths) in enumerate(rows):
        y0 = hdr + ri * (ph + 30 + pad)
        for ci, p in enumerate(paths):
            x0 = pad + ci * (pw + pad)
            im = Image.open(p).convert("RGB")
            if zoom_crop is not None and ri == len(rows) - 1:
                box = zoom_crop
                crop = im.crop(box).resize((pw, ph), Image.NEAREST)
                b.paste(crop, (x0, y0))
            else:
                b.paste(fit(im, pw, ph), (x0, y0))
            d.text((x0 + 2, y0 + ph + 6), f"{col_titles[ci]} | {row_lbl}", fill=(225, 228, 236))
    OUT.mkdir(parents=True, exist_ok=True)
    b.save(out_p, optimize=True)
    print(f"[BOARD] Saved {out_p.name}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    # Board 1: Full CAM_B + 3x NEAREST Knight-on-Floor Compatibility Crop!
    make_3col_board(
        "BOARD 01 - V7.1 x KNIGHT GATE A2 PIXELIZATION (STAINED GLASS ORIGINAL UNCHANGED): FULL CAM_B & 3x KNIGHT ZOOM",
        "Frozen V7.1 lighting + Original V7.1 Stained Glass UNCHANGED + All stone/floor/metal/banner/moss/ivy via Gate A2 Knight pixel pipeline",
        [
            ("CAM_B Mode C + 128px Knight", [RAW / "orig_01_camb_mode_C_knight.png", RAW / "t1_01_camb_mode_C_knight.png", RAW / "t2_01_camb_mode_C_knight.png"]),
            ("Pure Albedo (Zero Post)",     [RAW / "orig_06_camb_pure_albedo.png",   RAW / "t1_06_camb_pure_albedo.png",   RAW / "t2_06_camb_pure_albedo.png"]),
            ("3x NEAREST Zoom Around Knight & Floor", [RAW / "orig_01_camb_mode_C_knight.png", RAW / "t1_01_camb_mode_C_knight.png", RAW / "t2_01_camb_mode_C_knight.png"]),
        ],
        OUT / "board_01_camb_and_knight_3x_zoom.png",
        zoom_crop=(580, 560, 580 + 280, 560 + 158),
    )

    # Board 2: Close-up Inspection — Knight+Floor, Pier+Wall, Altar+Stained Glass!
    make_3col_board(
        "BOARD 02 - V7.1 x KNIGHT PIXELIZATION (STAINED GLASS UNCHANGED): CLOSE-UP AUDIT (FLOOR / PIER / ALTAR & GLASS)",
        "Original crisp V7.1 stained-glass murals preserved 100% while all masonry, flagstones, piers, brass & banners share Knight pixel language",
        [
            ("Close: 128px Knight + Floor & Steps", [RAW / "orig_02_close_knight_floor.png", RAW / "t1_02_close_knight_floor.png", RAW / "t2_02_close_knight_floor.png"]),
            ("Close: Compound Pier + Ashlar Wall",  [RAW / "orig_03_close_pier_wall.png",    RAW / "t1_03_close_pier_wall.png",    RAW / "t2_03_close_pier_wall.png"]),
            ("Close: Hero Altar + Stained Glass",   [RAW / "orig_04_close_altar_glass.png",  RAW / "t1_04_close_altar_glass.png",  RAW / "t2_04_close_altar_glass.png"]),
        ],
        OUT / "board_02_closeups_floor_pier_altar_glass.png",
    )


if __name__ == "__main__":
    main()
