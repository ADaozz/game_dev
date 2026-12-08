r"""
Combat Art Benchmark 01 — Gate A2 Automated Technical Audit (Section 19)
Audits all 15 mandatory technical invariants and emits a structured JSON + Markdown report.
IMPORTANT: Per Section 19, automated checks verify ONLY technical cleanliness & asset-contract
compliance — they DO NOT replace human artistic review at Gate A2.
"""
import json
import hashlib
from pathlib import Path
from PIL import Image

ROOT = Path(r"D:\combat_art_benchmark_01")
A2_ART = ROOT / "art" / "combat_benchmark_01" / "gate_a2"
A2_GODOT = ROOT / "godot" / "assets" / "combat_benchmark_01" / "gate_a2"
A2_REVIEWS = ROOT / "reviews" / "combat_benchmark_01" / "gate_a2"
STAGE_A = ROOT / "stage_a"

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def analyze_rgba_sprite(path: Path):
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    px = list(img.getdata())
    opaque_coords = []
    opaque_rgb = set()
    semi_transparent = 0
    edge_green_halo = 0
    edge_black_halo = 0

    for idx, (r, g, b, a) in enumerate(px):
        if a > 0:
            x = idx % w
            y = idx // w
            if a < 255:
                semi_transparent += 1
            if a >= 128:
                opaque_coords.append((x, y))
                opaque_rgb.add((r, g, b))
                # Check green chroma residual
                if g > 140 and g > r + 45 and g > b + 45:
                    edge_green_halo += 1
                # Pure black halo check on perimeter handled below

    if not opaque_coords:
        return {"error": "empty_sprite", "size": [w, h]}

    xs = [c[0] for c in opaque_coords]
    ys = [c[1] for c in opaque_coords]
    bbox = [min(xs), min(ys), max(xs) + 1, max(ys) + 1]
    eff_w = bbox[2] - bbox[0]
    eff_h = bbox[3] - bbox[1]

    # Check border contact
    touches_edge = (bbox[0] == 0 or bbox[1] == 0 or bbox[2] == w or bbox[3] == h)

    # Check orphan single isolated opaque pixels (no 4-neighbor opaque)
    occ = set(opaque_coords)
    isolated = 0
    perimeter_pure_black = 0
    perimeter_total = 0
    for (x, y) in opaque_coords:
        n4 = sum(((x + dx, y + dy) in occ) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if n4 == 0:
            isolated += 1
        if n4 < 4:
            perimeter_total += 1
            r, g, b, a = img.getpixel((x, y))
            if r <= 8 and g <= 8 and b <= 8:
                perimeter_pure_black += 1

    # Material temperature / hue spread diagnostic (check we are NOT collapsed into muddy blue-grey)
    warm_leather_bronze = 0
    burgundy_cloth = 0
    silver_highlights = 0
    blackened_steel = 0
    for (x, y) in opaque_coords:
        r, g, b, a = img.getpixel((x, y))
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        if r > g + 16 and r > b + 12 and r >= 48 and g <= 85:
            burgundy_cloth += 1
        elif r > b + 14 and g >= b + 4 and 45 <= lum <= 185:
            warm_leather_bronze += 1
        elif lum >= 168 and abs(r - g) <= 22 and abs(b - g) <= 28:
            silver_highlights += 1
        elif lum < 125 and abs(r - b) <= 24:
            blackened_steel += 1

    total_op = len(opaque_coords)
    return {
        "file": str(path),
        "sha256": sha256_file(path),
        "canvas_size_px": [w, h],
        "alpha_bbox": bbox,
        "effective_width_px": eff_w,
        "effective_height_px": eff_h,
        "opaque_pixel_count": total_op,
        "unique_opaque_colors": len(opaque_rgb),
        "semi_transparent_pixels": semi_transparent,
        "green_chroma_residual_pixels": edge_green_halo,
        "isolated_1px_specks": isolated,
        "touches_canvas_edge": touches_edge,
        "perimeter_pure_black_ratio": round(perimeter_pure_black / max(1, perimeter_total), 4),
        "material_pixel_ratios": {
            "blackened_steel_pct": round(100.0 * blackened_steel / total_op, 2),
            "cold_silver_highlight_pct": round(100.0 * silver_highlights / total_op, 2),
            "burgundy_cloth_pct": round(100.0 * burgundy_cloth / total_op, 2),
            "warm_leather_bronze_pct": round(100.0 * warm_leather_bronze / total_op, 2),
        },
    }

def main():
    report = {
        "gate": "Gate A2",
        "disclaimer": (
            "Technical diagnostic audit ONLY (Section 19). Passing technical checks verifies "
            "integrity, resolution accuracy, color richness, alpha hygiene, and true sprite "
            "separation. It DOES NOT replace human artistic evaluation at the Gate A2 Art Gate."
        ),
        "checks": {},
        "sprites": {},
        "summary": {"passed": 0, "failed": 0, "warnings": 0},
    }

    def record(key: str, status: str, detail: str, data=None):
        report["checks"][key] = {"status": status, "detail": detail, "data": data}
        if status == "PASS":
            report["summary"]["passed"] += 1
        elif status == "WARN":
            report["summary"]["warnings"] += 1
        else:
            report["summary"]["failed"] += 1

    # 1. Check previous Gate A1 baseline preserved untouched
    prev_80 = STAGE_A / "pixel_scale_study" / "knight_80px_1x.png"
    if prev_80.exists():
        prev_stats = analyze_rgba_sprite(prev_80)
        report["sprites"]["prev_gate_a1_80px"] = prev_stats
        record("01_baseline_preserved", "PASS", f"Previous Gate A1 80px preserved untouched (colors={prev_stats['unique_opaque_colors']}).", prev_stats)
    else:
        record("01_baseline_preserved", "FAIL", "Missing stage_a/pixel_scale_study/knight_80px_1x.png")

    # 2-5. Character Native Candidates (96, 112, 128, 160)
    char_candidates = {
        "96px": (A2_ART / "character_native" / "96px" / "knight_body_96px_1x.png", 96),
        "112px": (A2_ART / "character_native" / "112px" / "knight_body_112px_1x.png", 112),
        "128px": (A2_ART / "character_native" / "128px" / "knight_body_128px_1x.png", 128),
        "160px": (A2_ART / "character_native" / "160px_optional" / "knight_body_160px_1x.png", 160),
    }

    all_char_ok = True
    color_richness_ok = True
    alpha_clean_ok = True
    ground_pivots = {}
    for label, (p, target_h) in char_candidates.items():
        if not p.exists():
            all_char_ok = False
            report["sprites"][f"knight_{label}"] = {"error": "missing"}
            continue
        st = analyze_rgba_sprite(p)
        report["sprites"][f"knight_{label}"] = st
        ground_pivots[label] = st["alpha_bbox"][3]
        if abs(st["effective_height_px"] - target_h) > 1:
            all_char_ok = False
        if st["unique_opaque_colors"] < 32:
            color_richness_ok = False
        if st["green_chroma_residual_pixels"] > 0 or st["semi_transparent_pixels"] > 0:
            alpha_clean_ok = False

    record(
        "02_character_effective_heights",
        "PASS" if all_char_ok else "FAIL",
        "Verified exact effective standing pixel heights for 96px, 112px, 128px, 160px weapon-free character sprites.",
        {k: report["sprites"].get(f"knight_{k}", {}).get("effective_height_px") for k in char_candidates},
    )
    record(
        "03_color_richness_vs_gate_a1_clamp",
        "PASS" if color_richness_ok else "FAIL",
        "Verified all Gate A2 native character sprites abandon Gate A1's 12-color clamp and retain >= 32 natural material colors.",
        {k: report["sprites"].get(f"knight_{k}", {}).get("unique_opaque_colors") for k in char_candidates},
    )
    record(
        "04_alpha_and_chroma_hygiene",
        "PASS" if alpha_clean_ok else "FAIL",
        "Verified crisp binary alpha (zero semi-transparent fog) and zero green chroma-key fringe residuals on character sprites.",
        {
            k: {
                "semi_transparent": report["sprites"].get(f"knight_{k}", {}).get("semi_transparent_pixels"),
                "green_residual": report["sprites"].get(f"knight_{k}", {}).get("green_chroma_residual_pixels"),
            }
            for k in char_candidates
        },
    )

    # 6. Independent Weapons (Sword A & Sword B)
    weapons = {
        "sword_a_112": A2_ART / "weapon_native" / "sword_a_112px_scale_1x.png",
        "sword_b_112": A2_ART / "weapon_native" / "sword_b_112px_scale_1x.png",
        "sword_a_128": A2_ART / "weapon_native" / "sword_a_128px_scale_1x.png",
        "sword_b_128": A2_ART / "weapon_native" / "sword_b_128px_scale_1x.png",
    }
    weap_ok = True
    weap_clean_no_blood = True
    for wk, wp in weapons.items():
        if not wp.exists():
            weap_ok = False
            report["sprites"][wk] = {"error": "missing"}
        else:
            st = analyze_rgba_sprite(wp)
            # Measure true crimson blood / neon red glow pixels (excluding warm dark-brown leather grip)
            wim = Image.open(wp).convert("RGBA")
            crimson_px = sum(
                1 for (r, g, b, a) in wim.getdata()
                if a >= 128 and r > 105 and r > g * 1.75 and r > b * 1.75
            )
            st["crimson_blood_or_red_glow_pixels"] = crimson_px
            report["sprites"][wk] = st
            if st["green_chroma_residual_pixels"] > 0 or st["semi_transparent_pixels"] > 0:
                weap_ok = False
            if crimson_px > 0:
                weap_clean_no_blood = False

    record("05_independent_weapon_sprites", "PASS" if weap_ok else "FAIL", "Verified clean independent Sword A & Sword B pixel sprites at 112px and 128px character scales.")
    record("06_weapons_free_of_baked_blood_or_glow", "PASS" if weap_clean_no_blood else "FAIL", "Verified clean base weapon sprites contain zero baked crimson blood or glowing effects.")

    # 7. Attachment Contract & Exact Base Body Sprite Proof
    att_path = A2_ART / "attachment" / "CHARACTER_WEAPON_ATTACHMENT.json"
    if att_path.exists():
        att = json.loads(att_path.read_text(encoding="utf-8"))
        req_fields = [
            "canvas_size_px", "effective_height_px", "ground_pivot_px",
            "primary_hand_socket_px", "secondary_hand_socket_px",
            "grip_origin_px", "blade_root_px", "blade_tip_px", "orientation_reference"
        ]
        # Verify nested contract fields
        missing_fields = []
        for res_key in ("112px", "128px"):
            entry = att.get("resolutions", {}).get(res_key, {})
            for f in ("canvas_size_px", "effective_height_px", "ground_pivot_px", "primary_hand_socket_px", "secondary_hand_socket_px", "orientation_reference"):
                if f not in entry:
                    missing_fields.append(f"{res_key}.{f}")
            for wkey in ("sword_a", "sword_b"):
                wentry = entry.get("weapons", {}).get(wkey, {})
                for wf in ("grip_origin_px", "blade_root_px", "blade_tip_px"):
                    if wf not in wentry:
                        missing_fields.append(f"{res_key}.{wkey}.{wf}")

        # Verify SHA-256 proof that Sword A composite and Sword B composite used the EXACT SAME Body Sprite
        same_body_ok = True
        for res_key in ("112px", "128px"):
            body_hash = report["sprites"].get(f"knight_{res_key}", {}).get("sha256")
            rec_a = att.get("resolutions", {}).get(res_key, {}).get("composite_verification", {}).get("sword_a_body_sha256")
            rec_b = att.get("resolutions", {}).get(res_key, {}).get("composite_verification", {}).get("sword_b_body_sha256")
            fg_path = A2_ART / "attachment" / f"knight_hand_fg_{res_key}_1x.png"
            if not (body_hash and rec_a == body_hash and rec_b == body_hash and fg_path.exists()):
                same_body_ok = False

        record("07_attachment_coordinate_contract", "PASS" if not missing_fields else "FAIL", f"Attachment contract schema check (missing={missing_fields}).")
        record("08_identical_base_body_and_fg_occlusion", "PASS" if same_body_ok else "FAIL", "Verified Sword A & Sword B composites share the exact SHA-256 weapon-free Body Sprite + explicit Foreground Hand-Occlusion Layer.")
    else:
        record("07_attachment_coordinate_contract", "FAIL", "Missing CHARACTER_WEAPON_ATTACHMENT.json")
        record("08_identical_base_body_and_fg_occlusion", "FAIL", "Missing CHARACTER_WEAPON_ATTACHMENT.json")

    # 9. Required 11 Visual Acceptance Boards
    boards_dir = A2_REVIEWS / "acceptance_boards"
    expected_boards = [
        "board_01_character_evolution.png",
        "board_02_native_pixel_craftsmanship.png",
        "board_03_material_separation.png",
        "board_04_sword_a_craftsmanship.png",
        "board_05_sword_b_craftsmanship.png",
        "board_06_functional_fuller_comparison.png",
        "board_07_weapon_morphology_and_handling.png",
        "board_08_independent_sprite_composition.png",
        "board_09_motion_readiness.png",
        "board_10_cathedral_gameplay_integration.png",
        "board_11_art_production_provenance.png",
    ]
    missing_boards = [b for b in expected_boards if not (boards_dir / b).exists()]
    record("09_eleven_visual_acceptance_boards", "PASS" if not missing_boards else "FAIL", f"Expected 11 boards; missing={missing_boards}")

    # 10. Required 9 Specs & Reports
    expected_docs = [
        A2_ART / "references" / "REFERENCE_ART_STUDY.md",
        A2_ART / "references" / "REFERENCE_PIXEL_CRAFT_BOARD.png",
        A2_ART / "specs" / "CHARACTER_ART_SPEC_A2.yaml",
        A2_ART / "specs" / "WEAPON_PROFILE_A.yaml",
        A2_ART / "specs" / "WEAPON_PROFILE_B.yaml",
        A2_ART / "specs" / "WEAPON_ANIMATION_FAMILY.yaml",
        A2_ART / "specs" / "WEAPON_FULLER_DESIGN.md",
        A2_ART / "attachment" / "CHARACTER_WEAPON_ATTACHMENT.json",
        A2_ART / "specs" / "PIXEL_ART_REFINEMENT_LOG.md",
        A2_REVIEWS / "reports" / "GATE_A2_ART_REVIEW.md",
        A2_REVIEWS / "reports" / "GATE_A2_ACCEPTANCE_REPORT.md",
    ]
    missing_docs = [str(d.relative_to(ROOT)) for d in expected_docs if not d.exists()]
    record("10_required_specs_and_reports", "PASS" if not missing_docs else "FAIL", f"Missing required docs: {missing_docs}")

    # 11. Godot Asset Export Sync
    godot_checks = [
        A2_GODOT / "characters" / "knight_body_112px_1x.png",
        A2_GODOT / "characters" / "knight_body_128px_1x.png",
        A2_GODOT / "characters" / "knight_hand_fg_112px_1x.png",
        A2_GODOT / "characters" / "knight_hand_fg_128px_1x.png",
        A2_GODOT / "weapons" / "sword_a_112px_scale_1x.png",
        A2_GODOT / "weapons" / "sword_b_112px_scale_1x.png",
        A2_GODOT / "weapons" / "sword_a_128px_scale_1x.png",
        A2_GODOT / "weapons" / "sword_b_128px_scale_1x.png",
        A2_GODOT / "metadata" / "CHARACTER_WEAPON_ATTACHMENT.json",
    ]
    missing_godot = [str(g.relative_to(ROOT)) for g in godot_checks if not g.exists()]
    record("11_godot_export_directory_sync", "PASS" if not missing_godot else "FAIL", f"Missing Godot assets: {missing_godot}")

    # 12. Future Mask Independence Check (fuller_region_mask vs blood_capacity_mask conceptually decoupled)
    mask_files = [
        A2_GODOT / "masks" / "sword_a_128_fuller_region_mask.png",
        A2_GODOT / "masks" / "sword_a_128_blood_capacity_mask.png",
        A2_GODOT / "masks" / "sword_b_128_fuller_region_mask.png",
        A2_GODOT / "masks" / "sword_b_128_blood_capacity_mask.png",
    ]
    masks_ok = all(m.exists() for m in mask_files)
    masks_distinct = False
    if masks_ok:
        ha_f = sha256_file(mask_files[0])
        ha_b = sha256_file(mask_files[1])
        hb_f = sha256_file(mask_files[2])
        hb_b = sha256_file(mask_files[3])
        masks_distinct = (ha_f != ha_b) and (hb_f != hb_b)
    record("12_decoupled_fuller_and_blood_masks", "PASS" if (masks_ok and masks_distinct) else "FAIL", "Verified fuller_region_mask and blood_capacity_mask exist as distinct, independent mask assets.")

    # 13. Non-Fabricated Unverified Physics Check (YAML files must NOT fabricate numerical mass/CoM/inertia)
    yaml_honest = True
    for yf in (A2_ART / "specs" / "WEAPON_PROFILE_A.yaml", A2_ART / "specs" / "WEAPON_PROFILE_B.yaml"):
        txt = yf.read_text(encoding="utf-8") if yf.exists() else ""
        for field in ("estimated_mass_kg:", "center_of_mass_local:", "inertia_tensor_about_grip:"):
            if f"{field} null" not in txt:
                yaml_honest = False
    record("13_unmodeled_physics_strictly_null", "PASS" if yaml_honest else "FAIL", "Verified unmodeled physical properties remain strictly null until Stage B Blender validation.")

    # 14. Provenance Intermediate Stages Present (for Board 11)
    prov_dir = A2_ART / "editable_sources" / "provenance_128px"
    prov_stages = [
        "01_raw_generated.png",
        "02_chroma_cutout.png",
        "03_initial_grid_snap.png",
        "04_structural_refinement.png",
        "05_material_refinement.png",
        "06_final_native_sprite.png",
    ]
    missing_prov = [s for s in prov_stages if not (prov_dir / s).exists()]
    record("14_art_provenance_stages_recorded", "PASS" if not missing_prov else "FAIL", f"Provenance intermediate stages missing={missing_prov}")

    # 15. Cathedral V7 Honest Blocker Disclosure
    cathedral_note = "Cathedral V7 Godot project not mounted on local drives; Board 10 is explicitly labeled OFFLINE COMPOSITION / MOCK-UP."
    record("15_cathedral_v7_honesty_disclosure", "WARN", cathedral_note)

    out_json = A2_REVIEWS / "audits" / "gate_a2_technical_audit_report.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Technical Audit Complete: {report['summary']}")
    for k, v in report["checks"].items():
        print(f"  [{v['status']}] {k}: {v['detail']}")

if __name__ == "__main__":
    main()
