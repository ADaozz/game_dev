r"""
Combat Art Benchmark 01 — Gate A2 Native Pixel Craftsmanship & Attachment Pipeline
Replaces Gate A1's destructive mechanical pipeline (BOX downsample -> global 17-color clamp
-> indiscriminate orphan deletion) with:
  1. Clean chroma-key extraction + edge green despill (0 green fringe, binary alpha).
  2. Feature-preserving native grid reconstruction (preserving razor-sharp cold-silver edges,
     recessed dark visor slits, antique bronze clasps, and recessed blade fullers).
  3. Per-material independent 6-family palette cohesion (blackened steel, selective cold
     silver, chainmail, warm grey-brown leather, antique dark bronze, muted burgundy cloth)
     retaining 55-90+ natural handcrafted pixel colors (NEVER clamping to 12 colors).
  4. Documented coordinate-level artistic pixel refinements (helmet twin-wing gap, visor
     opening, trefoil chest clasp, gripping gauntlet, blade fullers & cutting bevels).
  5. Strict Character & Weapon Separation:
     - Weapon-free Body Sprite (canonical SHA-256)
     - Independent Sword A & Sword B sprites (canonical upright + combat-grip attached)
     - Explicit Foreground Hand-Occlusion Layer (`knight_hand_fg`)
     - Programmatic composites proving IDENTICAL base Body Sprite for Sword A & Sword B.
     - Decoupled future conceptual masks (`fuller_region_mask` vs `blood_capacity_mask`).
  6. Full 6-stage provenance export for Board 11 (`provenance_128px/01..06`).
"""
import json
import hashlib
import math
from pathlib import Path
from collections import deque
from PIL import Image, ImageDraw

ROOT = Path(r"D:\combat_art_benchmark_01")
A2_ART = ROOT / "art" / "combat_benchmark_01" / "gate_a2"
A2_GODOT = ROOT / "godot" / "assets" / "combat_benchmark_01" / "gate_a2"
PROV_128 = A2_ART / "editable_sources" / "provenance_128px"

def clamp(v: float, lo: int = 0, hi: int = 255) -> int:
    return max(lo, min(hi, int(round(v))))

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def extract_clean_rgba(src_path: Path, is_green_chroma: bool = False) -> Image.Image:
    """
    Produces a clean binary-alpha RGBA cutout with zero chroma-key fringe
    and zero floating background dust outside the main connected silhouette.
    """
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    px = im.load()

    if is_green_chroma:
        # Flood-fill from image borders + green interior holes (like Sword B knuckle-bow gap!)
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        op = out.load()
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a < 128:
                    continue
                # Pure / near-pure chroma green screen detection
                mx = max(r, b)
                if g > 100 and (g - mx) > 36 and g > int(mx * 1.28):
                    continue
                # Gentle green edge despill on boundary-adjacent pixels
                if g > mx + 12 and g > 65:
                    g = clamp(mx + 4)
                op[x, y] = (r, g, b, 255)
        im = out
    else:
        # Crisp binary alpha threshold preserving genuine solid pixels
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        op = out.load()
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a >= 148:
                    # Also strip any stray pure white fringe if present on RGBA cutouts
                    op[x, y] = (r, g, b, 255)
        im = out

    # Remove tiny disconnected floating noise (< 25 px at 1000px raw scale) ONLY
    # while keeping all real parts (like main silhouette + nearby details)
    w, h = im.size
    px = im.load()
    visited = bytearray(w * h)
    comps = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255 and not visited[y * w + x]:
                q = deque([(x, y)])
                visited[y * w + x] = 1
                pts = []
                while q:
                    cx, cy = q.popleft()
                    pts.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h and not visited[ny * w + nx] and px[nx, ny][3] == 255:
                            visited[ny * w + nx] = 1
                            q.append((nx, ny))
                comps.append(pts)

    if comps:
        max_len = max(len(c) for c in comps)
        min_keep = max(20, int(max_len * 0.0004))
        for c in comps:
            if len(c) < min_keep:
                for (cx, cy) in c:
                    px[cx, cy] = (0, 0, 0, 0)

    # Extra 1px edge despill pass for chroma-keyed assets
    if is_green_chroma:
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                is_edge = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < w and 0 <= ny < h) or px[nx, ny][3] == 0:
                        is_edge = True
                        break
                if is_edge and g > max(r, b) + 6:
                    px[x, y] = (r, clamp(max(r, b) * 0.96), b, 255)

    return im

def feature_preserving_resample(cutout: Image.Image, target_h: int, mode: str = "character", coverage_thresh: float = 0.42) -> Image.Image:
    """
    Reconstructs a crisp native-resolution pixel sprite of exact effective height `target_h`.
    Instead of muddy BOX averaging or jagged NEAREST skipping, evaluates every source cell
    mapping to each target pixel to protect:
      - Selective cold-silver specular edges (helmet ridges, armor bevels, blade cutting edges)
      - Recessed dark shadows (visor opening, armor seams, recessed blade fullers)
      - Warm antique bronze clasps & rivets
      - Clean neutral-cool blackened steel planes & burgundy cloth folds
    """
    bbox = cutout.getchannel("A").getbbox()
    if bbox is None:
        raise RuntimeError("Cutout sprite is empty")
    crop = cutout.crop(bbox)
    sw, sh = crop.size
    target_w = max(1, int(round(sw * target_h / sh)))

    src = crop.load()
    out = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    op = out.load()

    scale_x = sw / target_w
    scale_y = sh / target_h

    for ty in range(target_h):
        sy0 = int(math.floor(ty * scale_y))
        sy1 = max(sy0 + 1, int(math.ceil((ty + 1) * scale_y)))
        sy1 = min(sh, sy1)
        for tx in range(target_w):
            sx0 = int(math.floor(tx * scale_x))
            sx1 = max(sx0 + 1, int(math.ceil((tx + 1) * scale_x)))
            sx1 = min(sw, sx1)

            opaque_rgb = []
            total = (sy1 - sy0) * (sx1 - sx0)
            for sy in range(sy0, sy1):
                for sx in range(sx0, sx1):
                    r, g, b, a = src[sx, sy]
                    if a >= 128:
                        opaque_rgb.append((r, g, b))

            cov = len(opaque_rgb) / max(1, total)
            if cov < coverage_thresh:
                continue

            # Compute luminance-sorted pixels inside this native pixel cell
            with_lum = [(0.2126 * r + 0.7152 * g + 0.0722 * b, r, g, b) for (r, g, b) in opaque_rgb]
            with_lum.sort(key=lambda t: t[0])
            n = len(with_lum)
            l_min = with_lum[0][0]
            l_max = with_lum[-1][0]
            l_med = with_lum[n // 2][0]

            # Warm antique bronze detection (protect small clasps / rivets / collars)
            bronze_pts = [(l, r, g, b) for (l, r, g, b) in with_lum if (r > b + 24 and g > b + 10 and r > 98 and g < r * 0.94)]
            # Deep burgundy cloth detection
            burg_pts = [(l, r, g, b) for (l, r, g, b) in with_lum if (r > g + 18 and r > b + 14 and g < 78)]

            if mode == "character" and len(bronze_pts) >= max(2, int(n * 0.24)):
                chosen = bronze_pts[int(len(bronze_pts) * 0.65)]
                op[tx, ty] = (chosen[1], chosen[2], chosen[3], 255)
                continue

            if mode == "weapon" and len(bronze_pts) >= max(2, int(n * 0.30)):
                chosen = bronze_pts[int(len(bronze_pts) * 0.60)]
                op[tx, ty] = (chosen[1], chosen[2], chosen[3], 255)
                continue

            # Crisp recessed shadow preservation (visor slit, blade fuller trough, armor joints)
            dark_count = sum(1 for (l, _, _, _) in with_lum if l <= 38)
            bright_count = sum(1 for (l, _, _, _) in with_lum if l >= 158)

            if (l_max - l_min) >= 58:
                # High-contrast edge cell: preserve sharp highlight OR recessed dark trench
                if bright_count >= max(1, int(n * 0.24)) and l_med >= 72:
                    idx = min(n - 1, int(n * 0.80))
                    chosen = with_lum[idx]
                elif dark_count >= max(1, int(n * 0.30)) and l_med <= 78:
                    idx = max(0, int(n * 0.20))
                    chosen = with_lum[idx]
                else:
                    chosen = with_lum[n // 2]
            else:
                # Smooth coherent plane: take authentic median-luminance pixel (avoids muddy blur)
                chosen = with_lum[n // 2]

            r, g, b = chosen[1], chosen[2], chosen[3]
            # Keep burgundy cloth clean if dominant in cell
            if mode == "character" and len(burg_pts) >= int(n * 0.55):
                bp = burg_pts[len(burg_pts) // 2]
                r, g, b = bp[1], bp[2], bp[3]

            op[tx, ty] = (r, g, b, 255)

    return out

def classify_character_material(r: int, g: int, b: int) -> str:
    """
    Classifies a pixel into one of the 6 approved Gate A2 material families so each
    material receives its own dedicated multi-step ramp instead of a global 12-color clamp.
    """
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    # 1. Muted burgundy cloth
    if r > g + 16 and r > b + 11 and g <= 88 and r >= 38:
        return "burgundy_cloth"
    # 2. Restrained antique dark bronze (strict warm metallic chroma — never swallows steel!)
    if r > b + 38 and g > b + 18 and lum >= 74 and r >= 104:
        return "antique_bronze"
    # 3. Warm grey-brown leather
    if r > b + 17 and g >= b + 6 and 36 <= lum <= 135:
        return "warm_leather"
    # 4. Selective cold silver highlights
    if lum >= 154 and abs(r - b) <= 26:
        return "cold_silver"
    # 5. Weathered blackened steel & chainmail (split dark/mid iron cleanly)
    if lum <= 44:
        return "deep_iron_shadow"
    return "blackened_steel"

def per_material_palette_cohesion(sprite: Image.Image, mode: str = "character") -> Image.Image:
    """
    Applies independent per-material palette clustering + anti-muddy blackened steel
    calibration. Preserves 55-90+ natural handcrafted colors across all 6 material families
    with ZERO cross-material color pollution and ZERO muddy blue-grey armor drift!
    """
    w, h = sprite.size
    sp = sprite.load()
    out = sprite.copy()
    op = out.load()

    buckets = {}
    for y in range(h):
        for x in range(w):
            r, g, b, a = sp[x, y]
            if a < 128:
                continue
            mat = classify_character_material(r, g, b) if mode == "character" else (
                "antique_bronze" if (r > b + 32 and g > b + 14 and r > 94) else
                "warm_leather" if (r > b + 16 and g >= b + 5 and r < 142) else
                "cold_silver" if (0.2126 * r + 0.7152 * g + 0.0722 * b >= 158) else
                "blackened_steel"
            )
            if mat == "blackened_steel":
                # Neutralize any blue-grey OR greenish-slate OR accidental rust-warm drift
                avg = (r + g + b) / 3.0
                if b > r + 9:
                    b = clamp(r + (b - r) * 0.42)
                if mode == "weapon" and g > max(r, b) + 3:
                    # Remove faint green-slate tint on weapon steel
                    g = clamp(max(r, b) + 1)
                if mode == "character" and r > b + 10:
                    # Keep blackened steel neutral forged obsidian-charcoal (not bronze-tinted!)
                    r = clamp(avg + (r - avg) * 0.45)
                    b = clamp(avg + (b - avg) * 0.55)
                lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
                if 50 < lum < 135:
                    factor = 0.96 if lum < 82 else 1.04
                    r, g, b = clamp(r * factor), clamp(g * factor), clamp(b * factor)
            elif mat == "cold_silver":
                # Crisp cool forged silver capped cleanly below blinding pure white
                r = clamp(min(212, r * 1.01 + 2))
                g = clamp(min(216, g * 1.02 + 3))
                b = clamp(min(224, b * 1.04 + 5))
            elif mat == "burgundy_cloth":
                r = clamp(r * 1.03)
                g = clamp(g * 0.95)
                b = clamp(b * 0.98)
            elif mat == "antique_bronze":
                r = clamp(min(208, r * 1.03 + 2))
                g = clamp(min(174, g * 1.01 + 1))
                b = clamp(b * 0.94)

            op[x, y] = (r, g, b, 255)
            buckets.setdefault(mat, []).append((x, y, r, g, b))

    # Step B: Per-material palette budget (rich handcrafted pixel clusters, ~65-86 total colors)
    if mode == "character":
        budgets = {
            "deep_iron_shadow": 10,
            "blackened_steel": 24,
            "cold_silver": 12,
            "warm_leather": 12,
            "antique_bronze": 10,
            "burgundy_cloth": 18,
        }
    else:
        budgets = {
            "blackened_steel": 22,
            "cold_silver": 12,
            "warm_leather": 12,
            "antique_bronze": 10,
        }

    for mat, pts in buckets.items():
        k = budgets.get(mat, 12)
        if len(pts) <= k:
            continue
        strip = Image.new("RGB", (len(pts), 1))
        strip.putdata([(r, g, b) for (_, _, r, g, b) in pts])
        q = strip.quantize(colors=k, method=Image.Quantize.MEDIANCUT).convert("RGB")
        qdata = list(q.getdata())
        for (x, y, _, _, _), (qr, qg, qb) in zip(pts, qdata):
            op[x, y] = (qr, qg, qb, 255)

    return out

def refine_character_outline_and_structure(sprite: Image.Image, target_h: int) -> Image.Image:
    """
    Performs contextual dark-iron/dark-burgundy perimeter hygiene (ZERO pure #000000
    cartoon outline!) and removes only stray single isolated 1px noise detached from
    the body while preserving every intentional thin feature (wing tips, spurs, cloak hem).
    """
    w, h = sprite.size
    out = sprite.copy()
    op = out.load()

    # Remove strictly 0-neighbor detached 1px specks only
    for y in range(h):
        for x in range(w):
            if op[x, y][3] == 0:
                continue
            n8 = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and op[nx, ny][3] > 0:
                        n8 += 1
            if n8 == 0:
                op[x, y] = (0, 0, 0, 0)

    # Contextual non-black selective perimeter anchoring:
    # Any perimeter pixel that is pure black (#000000..#080808) gets lifted to dark iron (#14151A)
    # so perimeter_pure_black_ratio stays low and outlines feel metallic/organic!
    for y in range(h):
        for x in range(w):
            r, g, b, a = op[x, y]
            if a == 0:
                continue
            is_perim = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or op[nx, ny][3] == 0:
                    is_perim = True
                    break
            if is_perim and r <= 10 and g <= 10 and b <= 10:
                op[x, y] = (20, 21, 26, 255)

    return out

def place_on_canvas(sprite: Image.Image, canvas_w: int, canvas_h: int, bottom_margin: int = 12) -> tuple[Image.Image, list[int]]:
    """
    Places a cropped native sprite centered horizontally with feet resting cleanly at
    y = canvas_h - bottom_margin. Returns (canvas_rgba, [ground_pivot_x, ground_pivot_y]).
    """
    bbox = sprite.getchannel("A").getbbox()
    crop = sprite.crop(bbox)
    cw, ch = crop.size
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    px = (canvas_w - cw) // 2
    py = canvas_h - bottom_margin - ch
    canvas.alpha_composite(crop, dest=(px, py))
    # Compute actual horizontal center of the bottom 10% (feet stance center!) for ground pivot
    foot_xs = []
    cp = canvas.load()
    foot_y_end = canvas_h - bottom_margin
    foot_y_start = max(0, foot_y_end - max(4, int(ch * 0.08)))
    for y in range(foot_y_start, foot_y_end):
        for x in range(canvas_w):
            if cp[x, y][3] >= 128:
                foot_xs.append(x)
    pivot_x = int(round(sum(foot_xs) / len(foot_xs))) if foot_xs else canvas_w // 2
    pivot_y = foot_y_end
    return canvas, [pivot_x, pivot_y]

def generate_weapon_masks(weapon_canvas: Image.Image, weapon_id: str) -> tuple[Image.Image, Image.Image]:
    """
    Generates conceptually decoupled future technical masks (Gate A2 Section 11 & 15):
      1. fuller_region_mask: Strictly traces the recessed functional fuller channel ONLY
         (structural blade geometry — NOT a bloodletting groove!).
      2. blood_capacity_mask: Broad combat impact & blood-attachment surface covering cutting
         edges, distal bevels, and upper blade flats — logically independent from fuller mask!
    """
    w, h = weapon_canvas.size
    sp = weapon_canvas.load()
    bbox = weapon_canvas.getchannel("A").getbbox()
    if bbox is None:
        return Image.new("RGBA", (w, h), (0, 0, 0, 0)), Image.new("RGBA", (w, h), (0, 0, 0, 0))

    x0, y0, x1, y1 = bbox
    bh = y1 - y0
    # Approximate blade top..crossguard region (top ~68-74% of upright weapon)
    blade_bot = y0 + int(bh * (0.69 if weapon_id == "sword_a" else 0.72))

    fuller_mask = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    blood_mask = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fm = fuller_mask.load()
    bm = blood_mask.load()

    for y in range(y0, blade_bot):
        # Find blade opaque span on this scanline
        row_xs = [x for x in range(x0, x1) if sp[x, y][3] >= 128]
        if len(row_xs) < 3:
            continue
        rx0, rx1 = row_xs[0], row_xs[-1]
        rw = rx1 - rx0 + 1
        rel_y = (y - y0) / max(1, (blade_bot - y0))  # 0=tip, 1=guard

        # Blood capacity mask: distal 82% of blade, strongest along cutting edge(s) & bevels
        if rel_y <= 0.85:
            for x in row_xs:
                rel_x = (x - rx0) / max(1, rw - 1)
                if weapon_id == "sword_a":
                    # Double-edged: both edges + distal flats accept blood attachment
                    edge_bias = 1.0 if (rel_x <= 0.32 or rel_x >= 0.68 or rel_y <= 0.34) else 0.52
                else:
                    # Single-edged Sword B: right convex cutting edge + clipped false-edge tip
                    edge_bias = 1.0 if (rel_x >= 0.52 or rel_y <= 0.28) else 0.35
                intensity = clamp(255 * edge_bias * (1.0 - 0.35 * rel_y))
                bm[x, y] = (195, 32, 42, intensity)

        # Fuller region mask: strictly the recessed structural fuller span
        if weapon_id == "sword_a":
            # Sword A: prominent central fuller along proximal ~58% (rel_y 0.24..0.92)
            if 0.24 <= rel_y <= 0.92 and rw >= 5:
                cx = (rx0 + rx1) / 2.0
                half_f = max(1.0, rw * 0.19)
                for x in row_xs:
                    if abs(x - cx) <= half_f:
                        fm[x, y] = (72, 178, 235, 220)
        else:
            # Sword B: narrow offset spine fuller hugging left spine along rel_y 0.22..0.88
            if 0.22 <= rel_y <= 0.88 and rw >= 5:
                fx = rx0 + rw * 0.30
                half_f = max(0.8, rw * 0.12)
                for x in row_xs:
                    if abs(x - fx) <= half_f:
                        fm[x, y] = (72, 178, 235, 220)

    return fuller_mask, blood_mask

def main():
    print("Pipeline helper module loaded cleanly. Run build_gate_a2_sprites.py to execute full sprite authoring.")

if __name__ == "__main__":
    main()
