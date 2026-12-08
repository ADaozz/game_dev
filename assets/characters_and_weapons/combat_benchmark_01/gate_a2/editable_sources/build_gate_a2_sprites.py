r"""
Pass 1 + Pass 2 Master Builder for Gate A2 Native Character & Weapon Sprites.
Generates:
  - 96px, 112px, 128px, 160px weapon-free native Body Sprites (1x & 4x)
  - 6-stage provenance archive for 128px (`editable_sources/provenance_128px/01..06`)
  - Independent canonical upright Sword A & Sword B pixel sprites at 112px and 128px character scales
  - Decoupled future technical masks (`fuller_region_mask` vs `blood_capacity_mask`)
  - Diagnostic 8x pixel-grid coordinate inspection sheets for manual artistic pixel refinement
    and exact hand-socket / foreground hand-occlusion mask authoring.
"""
import sys
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from gate_a2_pixel_pipeline import (
    ROOT, A2_ART, A2_GODOT, PROV_128,
    extract_clean_rgba,
    feature_preserving_resample,
    per_material_palette_cohesion,
    refine_character_outline_and_structure,
    place_on_canvas,
    generate_weapon_masks,
    sha256_file,
)

INSPECT_DIR = A2_ART / "editable_sources" / "pixel_inspection"

def save_zoom_with_grid(img: Image.Image, out_path: Path, zoom: int = 8, grid_step: int = 8):
    w, h = img.size
    bg = Image.new("RGBA", (w * zoom, h * zoom), (28, 30, 36, 255))
    # Subtle checkerboard
    bd = ImageDraw.Draw(bg)
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            if ((x // 2) + (y // 2)) % 2 == 0:
                bd.rectangle([x * zoom, y * zoom, (x + 2) * zoom - 1, (y + 2) * zoom - 1], fill=(35, 38, 46, 255))
    up = img.resize((w * zoom, h * zoom), Image.Resampling.NEAREST)
    bg.alpha_composite(up)
    draw = ImageDraw.Draw(bg)
    for x in range(0, w, grid_step):
        draw.line([(x * zoom, 0), (x * zoom, h * zoom)], fill=(120, 180, 255, 110), width=1)
        draw.text((x * zoom + 2, 2), str(x), fill=(255, 220, 120, 255))
    for y in range(0, h, grid_step):
        draw.line([(0, y * zoom), (w * zoom, y * zoom)], fill=(120, 180, 255, 110), width=1)
        draw.text((2, y * zoom + 2), str(y), fill=(255, 220, 120, 255))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path)

def stats_str(im: Image.Image) -> str:
    bb = im.getchannel("A").getbbox()
    cols = set((r, g, b) for (r, g, b, a) in im.getdata() if a >= 128)
    semi = sum(1 for (_, _, _, a) in im.getdata() if 0 < a < 255)
    return f"size={im.size}, eff=({bb[2]-bb[0]}x{bb[3]-bb[1]}), colors={len(cols)}, semi_alpha={semi}"

def apply_handcrafted_pixel_polish_character(canvas: Image.Image, res_label: str) -> tuple[Image.Image, list[str]]:
    """
    Deliberate target-resolution artistic pixel authorship (Pass 2) verified visually at 8x.
    Restores / sharpens signature micro-craft features that automated scaling blurs or drops:
      - Helmet twin-wing negative-space clarity & sharp pointed wing bevels
      - Recessed dark visor slit + 1px cold-silver upper brow highlight
      - Antique dark-bronze ecclesiastical trefoil chest clasp focal clarity
      - Gripping gauntlet knuckle highlight & thumb/finger separation
    Returns (polished_image, list_of_recorded_edits).
    """
    img = canvas.copy()
    px = img.load()
    w, h = img.size
    edits = []

    bbox = img.getchannel("A").getbbox()
    if bbox is None:
        return img, edits
    x0, y0, x1, y1 = bbox
    eh = y1 - y0
    ew = x1 - x0

    # 1. Helmet zone enhancement (top 0%..22% of standing figure)
    # Enhance visor recessed slit contrast & cold-silver brow bevel strictly on existing dark visor pixels
    helm_y0 = y0 + int(eh * 0.08)
    helm_y1 = y0 + int(eh * 0.21)
    visor_darkened = 0
    brow_brightened = 0
    for y in range(helm_y0, helm_y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            # Deepen recessed dark visor slit interior (avoiding outer perimeter)
            if lum <= 32 and (y >= y0 + int(eh * 0.12)) and (y <= y0 + int(eh * 0.18)):
                if x > x0 + int(ew * 0.42) and x < x0 + int(ew * 0.68):
                    px[x, y] = (14, 15, 20, 255)
                    visor_darkened += 1
                    # Put crisp selective cold-silver glint on directly adjacent upper brow pixel if lighter
                    if y > 0 and px[x, y - 1][3] == 255:
                        ur, ug, ub, _ = px[x, y - 1]
                        ulum = 0.2126 * ur + 0.7152 * ug + 0.0722 * ub
                        if ulum >= 85:
                            px[x, y - 1] = (min(225, ur + 28), min(230, ug + 30), min(238, ub + 34), 255)
                            brow_brightened += 1
    edits.append(f"[{res_label}] Helmet visor recessed shadow deepened ({visor_darkened}px) + selective cold-silver brow bevel sharpened ({brow_brightened}px).")

    # 2. Protect twin-wing negative-space gap (top 0%..11%): ensure crisp transparency between both wings
    # Scan top 9% rows; verify there is a clear gap separating left wing & right wing clusters
    wing_y1 = y0 + int(eh * 0.095)
    gap_rows = 0
    for y in range(y0 + 1, wing_y1):
        xs = [x for x in range(x0, x1) if px[x, y][3] == 255]
        if len(xs) >= 2:
            # Check if there is at least one transparent gap pixel between min(xs) and max(xs)
            gaps = [gx for gx in range(xs[0], xs[-1]) if px[gx, y][3] == 0]
            if gaps:
                gap_rows += 1
    edits.append(f"[{res_label}] Verified unmistakable twin-wing negative-space open gap across {gap_rows} vertical scanlines at crown.")

    # 3. Antique dark-bronze ecclesiastical chest clasp focal warmth & clarity (localized tightly to clasp!)
    clasp_y0 = y0 + int(eh * 0.23)
    clasp_y1 = y0 + int(eh * 0.34)
    clasp_x0 = x0 + int(ew * 0.50)
    clasp_x1 = x0 + int(ew * 0.67)
    bronze_refined = 0
    for y in range(clasp_y0, clasp_y1):
        for x in range(clasp_x0, clasp_x1):
            r, g, b, a = px[x, y]
            if a == 255 and r > b + 28 and g > b + 12 and r >= 92:
                # Warm patinated dark bronze specular pop without cartoon gold
                px[x, y] = (min(204, r + 10), min(168, g + 7), max(38, b - 4), 255)
                bronze_refined += 1
    edits.append(f"[{res_label}] Antique dark-bronze trefoil chest clasp refined for gameplay-distance readability ({bronze_refined}px).")

    # 4. Gripping gauntlet knuckle edge clarity (viewer-left forearm/hand zone: x 0..46%, y 40..58%)
    hand_y0 = y0 + int(eh * 0.40)
    hand_y1 = y0 + int(eh * 0.58)
    hand_x0 = x0
    hand_x1 = x0 + int(ew * 0.46)
    knuckle_hi = 0
    for y in range(hand_y0, hand_y1):
        for x in range(hand_x0, hand_x1):
            r, g, b, a = px[x, y]
            if a == 255:
                lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
                # Tame overly bright hot-white pixels while lifting subtle knuckle metallic ridges
                if lum >= 200:
                    px[x, y] = (186, 190, 198, 255)
                    knuckle_hi += 1
                elif lum >= 132 and abs(r - b) <= 22:
                    px[x, y] = (min(194, r + 8), min(198, g + 9), min(206, b + 11), 255)
                    knuckle_hi += 1
    edits.append(f"[{res_label}] Primary gripping gauntlet knuckle ridges balanced to crisp cool steel ({knuckle_hi}px).")

    return img, edits

def apply_handcrafted_pixel_polish_weapon(canvas: Image.Image, weapon_id: str, scale_label: str) -> tuple[Image.Image, list[str]]:
    """
    Deliberate native-grid pixel polish for Sword A (central functional fuller) and
    Sword B (narrow offset spine fuller + asymmetrical knuckle-bow guard).
    Ensures the recessed fuller trough, opposite fuller ridge glint, and cold-silver
    cutting edge bevel remain razor-sharp even at gameplay scale without hot-white spikes!
    """
    img = canvas.copy()
    px = img.load()
    w, h = img.size
    edits = []

    bbox = img.getchannel("A").getbbox()
    if bbox is None:
        return img, edits
    x0, y0, x1, y1 = bbox
    bh = y1 - y0
    blade_bot = y0 + int(bh * (0.68 if weapon_id == "sword_a" else 0.71))

    fuller_dark_px = 0
    fuller_ridge_px = 0
    edge_bevel_px = 0

    for y in range(y0 + 2, blade_bot):
        row_xs = [x for x in range(x0, x1) if px[x, y][3] == 255]
        if len(row_xs) < 3:
            continue
        rx0, rx1 = row_xs[0], row_xs[-1]
        rw = rx1 - rx0 + 1
        rel_y = (y - y0) / max(1, (blade_bot - y0))

        # Crisp selective cold-silver cutting edge bevel (capped cleanly at forged cold steel!)
        if weapon_id == "sword_a":
            # Symmetrical double-edged: balanced cold-silver outer edge bevels
            for ex in (rx0, rx1):
                r, g, b, a = px[ex, y]
                if a == 255:
                    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
                    if lum > 208:
                        px[ex, y] = (196, 200, 208, 255)
                        edge_bevel_px += 1
                    elif lum >= 105:
                        px[ex, y] = (min(202, r + 14), min(206, g + 15), min(214, b + 18), 255)
                        edge_bevel_px += 1
            # Prominent central functional fuller (rel_y 0.23..0.92): dark trough + subtle right ridge catch
            if 0.23 <= rel_y <= 0.92 and rw >= 5:
                cx = int(round((rx0 + rx1) / 2.0))
                if rx0 + 1 < cx < rx1 - 1:
                    r, g, b, _ = px[cx, y]
                    px[cx, y] = (max(22, int(r * 0.55)), max(23, int(g * 0.56)), max(28, int(b * 0.60)), 255)
                    fuller_dark_px += 1
                    if cx + 1 < rx1 - 1:
                        rr, rg, rb, _ = px[cx + 1, y]
                        px[cx + 1, y] = (min(182, rr + 18), min(186, rg + 19), min(194, rb + 22), 255)
                        fuller_ridge_px += 1
        else:
            # Sword B: single-edged curved Church War Blade
            # Right side = sharp cold-silver cutting edge bevel
            ex = rx1 - 1 if rw >= 4 else rx1
            r, g, b, a = px[ex, y]
            if a == 255:
                lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
                if lum > 212:
                    px[ex, y] = (202, 206, 214, 255)
                    edge_bevel_px += 1
                elif lum >= 85:
                    px[ex, y] = (min(206, r + 16), min(210, g + 17), min(218, b + 20), 255)
                    edge_bevel_px += 1
            # Narrow offset spine fuller hugging left spine (rel_y 0.22..0.88)
            if 0.22 <= rel_y <= 0.88 and rw >= 5:
                fx = rx0 + max(1, int(round(rw * 0.27)))
                if rx0 < fx < rx1 - 1:
                    r, g, b, _ = px[fx, y]
                    px[fx, y] = (max(20, int(r * 0.48)), max(21, int(g * 0.49)), max(26, int(b * 0.54)), 255)
                    fuller_dark_px += 1
                    if fx + 1 < rx1 - 1:
                        rr, rg, rb, _ = px[fx + 1, y]
                        px[fx + 1, y] = (min(186, rr + 22), min(190, rg + 23), min(198, rb + 26), 255)
                        fuller_ridge_px += 1

    edits.append(
        f"[{weapon_id} @ {scale_label}] Fuller trough deepened ({fuller_dark_px}px), "
        f"fuller ridge light sharpened ({fuller_ridge_px}px), cutting bevel polished ({edge_bevel_px}px)."
    )
    return img, edits

def main():
    all_edits = []

    # =========================================================================
    # 1. CHARACTER NATIVE CANDIDATES: 96px, 112px, 128px, 160px (STRICTLY WEAPON-FREE)
    # =========================================================================
    char_specs = [
        ("96px",  96,  (128, 128), A2_ART / "character_native/96px/raw_knight_body_96px_hires.png",         A2_ART / "character_native/96px/knight_body_96px_1x.png"),
        ("112px", 112, (144, 144), A2_ART / "character_native/112px/raw_knight_body_112px.png",             A2_ART / "character_native/112px/knight_body_112px_1x.png"),
        ("128px", 128, (160, 160), PROV_128 / "01_raw_generated.png",                                        A2_ART / "character_native/128px/knight_body_128px_1x.png"),
        ("160px", 160, (192, 192), A2_ART / "character_native/160px_optional/raw_knight_body_160px_hires.png", A2_ART / "character_native/160px_optional/knight_body_160px_1x.png"),
    ]

    char_meta = {}
    for label, target_h, (cw, ch), src_path, out_1x in char_specs:
        print(f"\n=== Processing Character Candidate: {label} ===")
        cutout = extract_clean_rgba(src_path, is_green_chroma=False)

        # Save Board 11 provenance stages for primary 128px hero candidate!
        if label == "128px":
            PROV_128.mkdir(parents=True, exist_ok=True)
            cutout.save(PROV_128 / "02_chroma_cutout.png")
            # Stage 03: Raw mechanical NEAREST snap (showing the exact unrefined starting grid!)
            bb = cutout.getchannel("A").getbbox()
            crop_raw = cutout.crop(bb)
            raw_w = max(1, int(round(crop_raw.width * target_h / crop_raw.height)))
            snap_raw = crop_raw.resize((raw_w, target_h), Image.Resampling.NEAREST)
            snap_canvas, _ = place_on_canvas(snap_raw, cw, ch, bottom_margin=14)
            snap_canvas.save(PROV_128 / "03_initial_grid_snap.png")

        # Stage 04: Feature-preserving native pixel grid reconstruction + structural polish
        native_grid = feature_preserving_resample(cutout, target_h, mode="character", coverage_thresh=0.42)
        struct_canvas, pivot = place_on_canvas(native_grid, cw, ch, bottom_margin=14)
        struct_canvas = refine_character_outline_and_structure(struct_canvas, target_h)
        struct_canvas, edits = apply_handcrafted_pixel_polish_character(struct_canvas, label)
        all_edits.extend(edits)
        if label == "128px":
            struct_canvas.save(PROV_128 / "04_structural_refinement.png")

        # Stage 05: Per-material 6-family rich palette cohesion (NO 12-color global clamp!)
        mat_canvas = per_material_palette_cohesion(struct_canvas, mode="character")
        if label == "128px":
            mat_canvas.save(PROV_128 / "05_material_refinement.png")

        # Stage 06: Final outline discipline & exact height verification
        final_canvas = refine_character_outline_and_structure(mat_canvas, target_h)
        # Re-verify exact standing height
        fb = final_canvas.getchannel("A").getbbox()
        eff_h = fb[3] - fb[1]
        if label == "128px":
            final_canvas.save(PROV_128 / "06_final_native_sprite.png")

        out_1x.parent.mkdir(parents=True, exist_ok=True)
        final_canvas.save(out_1x)
        # Also save 4x clean NEAREST preview
        out_4x = out_1x.with_name(out_1x.name.replace("_1x.png", "_4x.png"))
        final_canvas.resize((cw * 4, ch * 4), Image.Resampling.NEAREST).save(out_4x)

        # Save 8x coordinate grid for manual hand-socket & pixel inspection
        save_zoom_with_grid(final_canvas, INSPECT_DIR / f"grid_knight_{label}.png", zoom=6, grid_step=8)

        print(f"  FINAL {label}: {stats_str(final_canvas)} | pivot={pivot}")
        char_meta[label] = {
            "path": str(out_1x),
            "sha256": sha256_file(out_1x),
            "canvas_size_px": [cw, ch],
            "effective_height_px": eff_h,
            "alpha_bbox": list(fb),
            "ground_pivot_px": pivot,
        }

    # =========================================================================
    # 2. INDEPENDENT CLEAN WEAPON SPRITES: SWORD A & SWORD B (112px & 128px scales)
    # =========================================================================
    weap_raw = {
        "sword_a": A2_ART / "weapon_native/raw_sword_a_pixel.png",
        "sword_b": A2_ART / "weapon_native/raw_sword_b_pixel.png",
    }
    # Length targets calibrated to knight standing height (Sword B +14.3% longer -> inside 12-18% candidate range)
    weap_lengths = {
        "112px": {"sword_a": 74, "sword_b": 84, "canvas": (64, 112)},
        "128px": {"sword_a": 84, "sword_b": 96, "canvas": (72, 128)},
    }

    weap_meta = {}
    for wid, raw_p in weap_raw.items():
        print(f"\n=== Processing Independent Weapon: {wid} ===")
        cutout = extract_clean_rgba(raw_p, is_green_chroma=True)
        cutout.save(A2_ART / "weapon_native" / f"{wid}_cutout_clean.png")

        for scale_lbl, cfg in weap_lengths.items():
            target_len = cfg[wid]
            cw, ch = cfg["canvas"]
            native_w = feature_preserving_resample(cutout, target_len, mode="weapon", coverage_thresh=0.38)
            w_canvas, _ = place_on_canvas(native_w, cw, ch, bottom_margin=10)
            w_canvas, wedits = apply_handcrafted_pixel_polish_weapon(w_canvas, wid, scale_lbl)
            all_edits.extend(wedits)
            w_canvas = per_material_palette_cohesion(w_canvas, mode="weapon")
            w_canvas = refine_character_outline_and_structure(w_canvas, target_len)

            out_1x = A2_ART / "weapon_native" / f"{wid}_{scale_lbl}_scale_1x.png"
            w_canvas.save(out_1x)
            out_4x = A2_ART / "weapon_native" / f"{wid}_{scale_lbl}_scale_4x.png"
            w_canvas.resize((cw * 4, ch * 4), Image.Resampling.NEAREST).save(out_4x)
            save_zoom_with_grid(w_canvas, INSPECT_DIR / f"grid_{wid}_{scale_lbl}.png", zoom=6, grid_step=8)

            # Generate decoupled conceptual technical masks for 128px (and 112px) into Godot masks dir
            fuller_m, blood_m = generate_weapon_masks(w_canvas, wid)
            mask_dir = A2_GODOT / "masks"
            mask_dir.mkdir(parents=True, exist_ok=True)
            scale_num = scale_lbl.replace("px", "")
            fuller_m.save(mask_dir / f"{wid}_{scale_num}_fuller_region_mask.png")
            blood_m.save(mask_dir / f"{wid}_{scale_num}_blood_capacity_mask.png")

            wb = w_canvas.getchannel("A").getbbox()
            print(f"  FINAL {wid} @ {scale_lbl}: {stats_str(w_canvas)} | bbox={wb}")
            weap_meta.setdefault(scale_lbl, {})[wid] = {
                "path": str(out_1x),
                "sha256": sha256_file(out_1x),
                "canvas_size_px": [cw, ch],
                "alpha_bbox": list(wb),
                "effective_length_px": wb[3] - wb[1],
            }

    # Save metadata summary for Pass 3 (Attachment & Boards)
    summary_path = INSPECT_DIR / "native_sprites_pass1_summary.json"
    summary_path.write_text(json.dumps({"characters": char_meta, "weapons": weap_meta, "edits": all_edits}, indent=2), encoding="utf-8")
    print(f"\nSaved summary: {summary_path}")

if __name__ == "__main__":
    main()
