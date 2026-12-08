"""Build labeled pixel-art animation contact sheets for visual QA review.

Usage:
    D:/python/python.exe tools/make_contact_sheet.py <sprite_dir> <out_png> [scale]
"""
import json
import os
import sys
from PIL import Image, ImageDraw


def main():
    if len(sys.argv) < 3:
        print("Usage: make_contact_sheet.py <sprite_dir> <out_png> [scale]")
        sys.exit(1)

    sprite_dir = sys.argv[1]
    out_png = sys.argv[2]
    scale = int(sys.argv[3]) if len(sys.argv) > 3 else 2

    meta_path = os.path.join(sprite_dir, "animations.json")
    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    sheet = Image.open(os.path.join(sprite_dir, meta["albedo_sheet"])).convert("RGBA")
    fw = meta["frame_width"]
    fh = meta["frame_height"]
    anims = meta["animations"]

    max_frames = max(a["frames"] for a in anims.values())
    label_w = 180
    pad = 4
    cell_w = fw * scale + pad
    cell_h = fh * scale + pad
    row_h = cell_h + 18

    total_w = label_w + max_frames * cell_w + 16
    total_h = 36 + len(anims) * row_h + 12

    canvas = Image.new("RGBA", (total_w, total_h), (24, 21, 32, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 10), f"Contact Sheet: {os.path.basename(sprite_dir)}  ({fw}x{fh}px @ {scale}x)", fill=(235, 215, 165, 255))

    y = 36
    for name, info in anims.items():
        row_idx = info["row"]
        n_frames = info["frames"]
        fps = info.get("fps", 12)
        draw.rectangle([0, y, total_w, y + row_h - 4], fill=(32, 28, 42, 255))
        draw.text((10, y + 8), f"{name}\n{n_frames}f @ {fps}fps", fill=(225, 215, 240, 255))
        for fi in range(n_frames):
            sx = fi * fw
            sy = row_idx * fh
            frame = sheet.crop((sx, sy, sx + fw, sy + fh))
            frame_up = frame.resize((fw * scale, fh * scale), Image.Resampling.NEAREST)
            dx = label_w + fi * cell_w
            dy = y + 14
            # Draw subtle ground-line reference at foot baseline
            draw.rectangle([dx, dy, dx + fw * scale, dy + fh * scale], fill=(42, 38, 54, 255), outline=(64, 58, 82, 255))
            foot_y = dy + int(meta.get("foot_baseline_y", fh - 10) * scale)
            draw.line([dx, foot_y, dx + fw * scale, foot_y], fill=(115, 92, 140, 180), width=1)
            canvas.alpha_composite(frame_up, (dx, dy))
            draw.text((dx + 3, y + 2), f"#{fi}", fill=(160, 150, 185, 255))
        y += row_h

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    canvas.save(out_png)
    print(f"[contact_sheet] wrote {out_png} ({total_w}x{total_h})")


if __name__ == "__main__":
    main()
