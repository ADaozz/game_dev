r"""
Extracts 100% pixel-accurate, connected-component-cleaned silhouette contours,
landmark measurements, and binary silhouette masks directly from the frozen
approved Sword A & Sword B orthographic masters.
Outputs:
  - art/combat_benchmark_01/gate_a3/editable_sources/master_weapon_contours.json
  - art/combat_benchmark_01/gate_a3/editable_sources/master_sword_a_broadside_mask.png
  - art/combat_benchmark_01/gate_a3/editable_sources/master_sword_b_broadside_mask.png
  - art/combat_benchmark_01/gate_a3/editable_sources/master_contours_debug.png
"""
import json
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"D:\combat_art_benchmark_01")
MASTER_A = ROOT / "art/combat_benchmark_01/gate_a2/weapon_master/sword_a/sword_a_hero_orthographic_master.png"
MASTER_B = ROOT / "art/combat_benchmark_01/gate_a2/weapon_master/sword_b/sword_b_hero_orthographic_master.png"
OUT_DIR = ROOT / "art/combat_benchmark_01/gate_a3/editable_sources"

def extract_connected_sword(img: Image.Image, crop_box: tuple[int, int, int, int], thresh: int = 38):
    sub = img.crop(crop_box).convert("RGB")
    w, h = sub.size
    px = sub.load()

    fg = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if lum > thresh or abs(r - b) > 12:
                fg[y * w + x] = 1

    # Dilate slightly by 1px to bridge dark interior grip ribs/grooves, then keep largest component
    dil = bytearray(fg)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if fg[y * w + x]:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        dil[(y + dy) * w + (x + dx)] = 1

    visited = bytearray(w * h)
    best_comp = []
    for y in range(h):
        for x in range(w):
            idx = y * w + x
            if dil[idx] and not visited[idx]:
                q = deque([(x, y)])
                visited[idx] = 1
                comp = []
                while q:
                    cx, cy = q.popleft()
                    comp.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if dil[nidx] and not visited[nidx]:
                                visited[nidx] = 1
                                q.append((nx, ny))
                if len(comp) > len(best_comp):
                    best_comp = comp

    # Build clean binary mask intersecting original fg pixels inside best_comp
    mask_im = Image.new("L", (w, h), 0)
    mp = mask_im.load()
    col_ys = {}
    for (x, y) in best_comp:
        if fg[y * w + x]:
            mp[x, y] = 255
            col_ys.setdefault(x, []).append(y)

    xs_sorted = sorted(col_ys.keys())
    x_min, x_max = xs_sorted[0], xs_sorted[-1]
    total_len = max(1, x_max - x_min)

    # Compute horizontal baseline y_ref from the grip center (u=0.07..0.15)
    grip_mids = []
    for x in range(x_min + int(total_len * 0.07), x_min + int(total_len * 0.15)):
        if x in col_ys:
            ys = col_ys[x]
            # For Sword B knuckle-bow, take the upper grip portion (top 45% of column)
            top_y = min(ys)
            grip_mids.append(top_y + 18)
    y_ref = sum(grip_mids) / max(1, len(grip_mids))

    # Better y_ref for straight blade centerline: use Sword A mid-blade u=0.35..0.55 or Sword B grip top+half_grip
    blade_mids = []
    for x in range(x_min + int(total_len * 0.35), x_min + int(total_len * 0.55)):
        if x in col_ys:
            ys = col_ys[x]
            blade_mids.append(0.5 * (min(ys) + max(ys)))
    y_ref = sum(blade_mids) / max(1, len(blade_mids))

    stations = []
    for i in range(101):
        u = i / 100.0
        qx = int(round(x_min + u * total_len))
        found = None
        for d in (0, -1, 1, -2, 2):
            if (qx + d) in col_ys:
                ys = col_ys[qx + d]
                found = (min(ys), max(ys))
                break
        if found is None:
            continue
        y0, y1 = found
        top_norm = (y_ref - y0) / total_len
        bot_norm = (y_ref - y1) / total_len
        stations.append({
            "u": round(u, 4),
            "x_px": qx + crop_box[0],
            "y_top_px": y0 + crop_box[1],
            "y_bot_px": y1 + crop_box[1],
            "top_norm": round(top_norm, 5),
            "bot_norm": round(bot_norm, 5),
            "width_norm": round(top_norm - bot_norm, 5),
            "center_norm": round(0.5 * (top_norm + bot_norm), 5),
        })

    # Crop tight mask for IoU & Board A silhouette overlay
    mbb = mask_im.getbbox()
    tight_mask = mask_im.crop(mbb)
    return {
        "crop_box": list(crop_box),
        "tight_bbox_in_master": [mbb[0] + crop_box[0], mbb[1] + crop_box[1], mbb[2] + crop_box[0], mbb[3] + crop_box[1]],
        "x_min_px": x_min + crop_box[0],
        "x_max_px": x_max + crop_box[0],
        "length_px": total_len,
        "y_ref_px": round(y_ref + crop_box[1], 2),
        "stations": stations,
    }, tight_mask

def main():
    im_a = Image.open(MASTER_A).convert("RGB")
    im_b = Image.open(MASTER_B).convert("RGB")

    # Tight vertical windows keeping complete guards while staying clear of adjacent view graphics
    a_broad, a_mask = extract_connected_sword(im_a, (40, 50, 1640, 392), thresh=38)
    a_edge,  _      = extract_connected_sword(im_a, (40, 415, 1640, 495), thresh=38)
    b_broad, b_mask = extract_connected_sword(im_b, (60, 62, 1645, 294), thresh=38)
    b_spine, _      = extract_connected_sword(im_b, (60, 515, 1645, 600), thresh=38)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    a_mask.save(OUT_DIR / "master_sword_a_broadside_mask.png")
    b_mask.save(OUT_DIR / "master_sword_b_broadside_mask.png")
    (OUT_DIR / "master_weapon_contours.json").write_text(json.dumps({
        "sword_a": {"broadside": a_broad, "edge": a_edge},
        "sword_b": {"broadside": b_broad, "spine": b_spine},
    }, indent=2), encoding="utf-8")

    # Clean debug overlay
    dbg = Image.new("RGB", (1672, 920), (16, 17, 22))
    dbg.paste(im_a.crop((0, 40, 1672, 510)), (0, 0))
    dr = ImageDraw.Draw(dbg)
    for st in a_broad["stations"]:
        dr.ellipse([st["x_px"] - 2, st["y_top_px"] - 40 - 2, st["x_px"] + 2, st["y_top_px"] - 40 + 2], fill=(0, 255, 255))
        dr.ellipse([st["x_px"] - 2, st["y_bot_px"] - 40 - 2, st["x_px"] + 2, st["y_bot_px"] - 40 + 2], fill=(255, 120, 80))
    for st in a_edge["stations"]:
        dr.ellipse([st["x_px"] - 1, st["y_top_px"] - 40 - 1, st["x_px"] + 1, st["y_top_px"] - 40 + 1], fill=(120, 255, 120))
        dr.ellipse([st["x_px"] - 1, st["y_bot_px"] - 40 - 1, st["x_px"] + 1, st["y_bot_px"] - 40 + 1], fill=(120, 255, 120))

    dbg.paste(im_b.crop((0, 55, 1672, 305)), (0, 470))
    dbg.paste(im_b.crop((0, 505, 1672, 615)), (0, 735))
    for st in b_broad["stations"]:
        dr.ellipse([st["x_px"] - 2, st["y_top_px"] - 55 + 470 - 2, st["x_px"] + 2, st["y_top_px"] - 55 + 470 + 2], fill=(0, 255, 255))
        dr.ellipse([st["x_px"] - 2, st["y_bot_px"] - 55 + 470 - 2, st["x_px"] + 2, st["y_bot_px"] - 55 + 470 + 2], fill=(255, 120, 80))
    for st in b_spine["stations"]:
        dr.ellipse([st["x_px"] - 1, st["y_top_px"] - 505 + 735 - 1, st["x_px"] + 1, st["y_top_px"] - 505 + 735 + 1], fill=(120, 255, 120))
        dr.ellipse([st["x_px"] - 1, st["y_bot_px"] - 505 + 735 - 1, st["x_px"] + 1, st["y_bot_px"] - 505 + 735 + 1], fill=(120, 255, 120))
    dbg.save(OUT_DIR / "master_contours_debug.png")

    for nm, prof in [("Sword A", a_broad), ("Sword B", b_broad)]:
        print(f"\n=== {nm}: len={prof['length_px']}px, tight={prof['tight_bbox_in_master']} ===")
        for st in prof["stations"]:
            if int(round(st["u"] * 100)) in (0, 4, 8, 12, 16, 19, 20, 22, 24, 26, 30, 40, 50, 60, 70, 80, 85, 90, 95, 100):
                print(f"  u={st['u']:0.2f}: top={st['top_norm']:+.4f}, bot={st['bot_norm']:+.4f}, w={st['width_norm']:.4f}, c={st['center_norm']:+.4f}")

if __name__ == "__main__":
    main()
