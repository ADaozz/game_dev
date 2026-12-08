#!/usr/bin/env python3
"""
Combat Art Benchmark 01 — Gate A3 Technical Integrity & Completeness Audit.
Honest technical audit only: NEVER overrides artistic judgment, NEVER self-approves Gate A3.
"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
ART = ROOT / "art" / "combat_benchmark_01" / "gate_a3"
GODOT = ROOT / "godot" / "assets" / "combat_benchmark_01" / "gate_a3"
REV = ROOT / "reviews" / "combat_benchmark_01" / "gate_a3"
OUT_JSON = REV / "audits" / "gate_a3_technical_audit_report.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_sprite_rgba(path: Path) -> dict:
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    alpha = arr[..., 3]
    opaque = alpha == 255
    semi = (alpha > 0) & (alpha < 255)
    rgb = arr[..., :3]
    # Check green/magenta matte fringes on visible pixels
    vis = alpha > 0
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    green_fringe = int(np.sum(vis & (g - r > 55) & (g - b > 55) & (g > 110)))
    magenta_fringe = int(np.sum(vis & (r - g > 60) & (b - g > 60) & (r > 130) & (b > 130)))
    # Check bright crimson blood pixels (decoupled rule for clean weapons)
    crimson_blood = int(np.sum(vis & (r > 130) & (r - g > 65) & (r - b > 65) & (g < 55) & (b < 55)))
    # Unique opaque colors
    if np.any(opaque):
        uniq_colors = int(len(np.unique(rgb[opaque].reshape(-1, 3), axis=0)))
        ys, xs = np.where(opaque)
        bbox_w = int(xs.max() - xs.min() + 1)
        bbox_h = int(ys.max() - ys.min() + 1)
        fill_ratio = float(np.sum(opaque) / max(1, bbox_w * bbox_h))
    else:
        uniq_colors = 0
        bbox_w = bbox_h = 0
        fill_ratio = 0.0
    return {
        "size_px": [im.width, im.height],
        "opaque_pixels": int(np.sum(opaque)),
        "semi_transparent_pixels": int(np.sum(semi)),
        "unique_opaque_colors": uniq_colors,
        "bbox_px": [bbox_w, bbox_h],
        "bbox_fill_ratio": round(fill_ratio, 4),
        "green_fringe_pixels": green_fringe,
        "magenta_fringe_pixels": magenta_fringe,
        "crimson_blood_pixels": crimson_blood,
    }


def main() -> None:
    checks = []

    def add_check(check_id: str, title: str, status: str, details: dict) -> None:
        checks.append({
            "id": check_id,
            "title": title,
            "status": status,  # PASS | WARN | FAIL
            "details": details,
        })

    # 1. Authoritative Blender 3D Weapon Masters & Multi-View Renders
    expected_3d = []
    for key in ("sword_a", "sword_b"):
        base = ART / "weapon_3d_masters" / key
        expected_3d.extend([
            base / f"{key}_master.blend",
            base / f"{key}_master.glb",
            base / f"{key}_3d_broadside.png",
            base / f"{key}_3d_broadside_region_id.png",
            base / f"{key}_3d_edge_profile.png",
            base / f"{key}_3d_three_quarter.png",
            base / f"{key}_3d_combat_ready.png",
            base / f"{key}_3d_combat_ready_region_id.png",
            base / f"{key}_3d_master_meta.json",
        ])
    missing_3d = [str(p.relative_to(ROOT)) for p in expected_3d if not p.is_file() or p.stat().st_size == 0]
    add_check(
        "A3-01",
        "Authoritative Blender 3D weapon masters (.blend/.glb) & 4 required views + Region-ID passes",
        "PASS" if not missing_3d else "FAIL",
        {"expected_count": len(expected_3d), "missing": missing_3d},
    )

    # 2. Combat stance candidates (3) + joint Stance 1 Sword B ref + weapon-free hi-res ref
    expected_stances = [
        ART / "combat_stance_candidates" / "stance_01_low_combat_guard.png",
        ART / "combat_stance_candidates" / "stance_02_mid_forward_ready.png",
        ART / "combat_stance_candidates" / "stance_03_diagonal_duelist_guard.png",
        ART / "joint_pose_reference" / "stance_01_low_combat_guard_sword_b.png",
        ART / "joint_pose_reference" / "stance_01_body_weapon_free_hires.png",
    ]
    missing_stances = [str(p.relative_to(ROOT)) for p in expected_stances if not p.is_file() or p.stat().st_size == 0]
    add_check(
        "A3-02",
        "Three combat stance candidates + joint Sword B & weapon-free Stance 1 art references",
        "PASS" if not missing_stances else "FAIL",
        {"expected_count": len(expected_stances), "missing": missing_stances},
    )

    # 3. Decoupled weapon density study (1x / 2x / 4x) with exact 1:2:4 scaling ratio & clean pixels
    density_specs = {
        "sword_a": [84, 168, 336],
        "sword_b": [96, 192, 384],
    }
    density_stats = {}
    density_issues = []
    for key, lengths in density_specs.items():
        widths_observed = []
        for L in lengths:
            for view in ("broadside", "combat_ready"):
                p = ART / "weapon_density_study" / key / f"{key}_{view}_{L}px.png"
                if not p.is_file():
                    density_issues.append(f"missing: {p.relative_to(ROOT)}")
                    continue
                st = inspect_sprite_rgba(p)
                density_stats[f"{key}_{view}_{L}px"] = st
                if view == "broadside":
                    widths_observed.append(st["size_px"][0])
                if st["semi_transparent_pixels"] > 0:
                    density_issues.append(f"semi_alpha in {p.name}: {st['semi_transparent_pixels']}")
                if st["green_fringe_pixels"] > 0 or st["magenta_fringe_pixels"] > 0:
                    density_issues.append(f"matte_fringe in {p.name}")
                if st["crimson_blood_pixels"] > 0:
                    density_issues.append(f"baked_blood_pixels in {p.name}: {st['crimson_blood_pixels']}")
                if L in (168, 192) and st["unique_opaque_colors"] < 30:
                    density_issues.append(f"low_palette_2x in {p.name}: {st['unique_opaque_colors']}")
        if widths_observed != lengths:
            density_issues.append(f"{key} broadside widths {widths_observed} != expected {lengths}")
    add_check(
        "A3-03",
        "Decoupled weapon pixel density sprites (Sword A 84/168/336px, Sword B 96/192/384px) & clean pixels",
        "PASS" if not density_issues else "FAIL",
        {"sprite_count": len(density_stats), "issues": density_issues, "stats": density_stats},
    )

    # 4. 128px weapon-free combat body SHA-256 identity & pixel cleanliness
    body_art = ART / "character_combat_128px" / "knight_combat_body_128px_1x.png"
    body_godot = GODOT / "characters" / "knight_combat_body_128px_1x.png"
    contract_path = ART / "attachment" / "CHARACTER_WEAPON_ATTACHMENT_A3.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    body_sha_art = sha256_file(body_art)
    body_sha_godot = sha256_file(body_godot)
    body_stats = inspect_sprite_rgba(body_art)
    body_ok = (
        body_sha_art == body_sha_godot == contract["character_body_sha256"]
        == contract["weapons"]["sword_a"]["composite_body_sha256_verified"]
        == contract["weapons"]["sword_b"]["composite_body_sha256_verified"]
        and body_stats["semi_transparent_pixels"] == 0
        and body_stats["green_fringe_pixels"] == 0
        and body_stats["magenta_fringe_pixels"] == 0
    )
    add_check(
        "A3-04",
        "Weapon-free 128px combat body SHA-256 identity across art/, godot/, and attachment contract",
        "PASS" if body_ok else "FAIL",
        {
            "sha256_art": body_sha_art,
            "sha256_godot": body_sha_godot,
            "sha256_contract": contract["character_body_sha256"],
            "pixel_stats": body_stats,
        },
    )

    # 5. Anatomical finger-contour occlusion (non-rectangular) + full 11-field attachment contract
    fg_1x = ART / "attachment" / "knight_combat_hand_fg_128px_1x.png"
    fg_2x = ART / "attachment" / "knight_combat_hand_fg_2x_space.png"
    fg_1x_stats = inspect_sprite_rgba(fg_1x)
    fg_2x_stats = inspect_sprite_rgba(fg_2x)
    required_contract_keys = [
        "character_wrist_position_px",
        "primary_hand_socket_px",
        "secondary_hand_socket_px",
        "hand_grip_axis_vec",
        "palm_orientation",
        "thumb_region_poly_px",
        "palm_region_poly_px",
        "wrist_gauntlet_poly_px",
        "foreground_finger_region_poly_px",
        "occlusion_method",
    ]
    missing_keys = [k for k in required_contract_keys if k not in contract]
    weapon_required_keys = [
        "weapon_grip_origin_2x_px",
        "weapon_grip_axis_vec",
        "weapon_blade_orientation_deg",
        "weapon_guard_clearance_note",
        "occlusion_relationships",
    ]
    for w in ("sword_a", "sword_b"):
        for k in weapon_required_keys:
            if k not in contract["weapons"][w]:
                missing_keys.append(f"weapons.{w}.{k}")
    non_rect_ok = (
        fg_2x_stats["opaque_pixels"] > 0
        and fg_2x_stats["bbox_fill_ratio"] < 0.85
        and fg_1x_stats["semi_transparent_pixels"] == 0
        and fg_2x_stats["semi_transparent_pixels"] == 0
        and len(contract.get("foreground_finger_region_poly_px", [])) >= 8
    )
    add_check(
        "A3-05",
        "Pose-derived attachment contract (all 11 fields) & organic curved finger-contour occlusion",
        "PASS" if (not missing_keys and non_rect_ok) else "FAIL",
        {
            "missing_keys": missing_keys,
            "occlusion_method": contract.get("occlusion_method"),
            "finger_polygon_vertices": len(contract.get("foreground_finger_region_poly_px", [])),
            "fg_1x_stats": fg_1x_stats,
            "fg_2x_stats": fg_2x_stats,
        },
    )

    # 6. Decoupled Godot 2x Shader Masks (20 clean binary/grayscale masks for blood & forging)
    mask_types = [
        "fuller_region_mask",
        "cutting_edge_mask",
        "blade_material_mask",
        "blood_capacity_mask",
        "forging_emissive_mask",
    ]
    expected_masks = []
    for w, L in (("sword_a", 168), ("sword_b", 192)):
        for view in ("broadside", "combat_ready"):
            for m in mask_types:
                expected_masks.append(GODOT / "masks" / f"{w}_{view}_{L}px_{m}.png")
    missing_masks = [str(p.relative_to(ROOT)) for p in expected_masks if not p.is_file() or p.stat().st_size == 0]
    add_check(
        "A3-06",
        "Decoupled Godot 2x weapon shader masks (20 files: fuller/edge/material/blood/forging)",
        "PASS" if not missing_masks else "FAIL",
        {"expected_count": len(expected_masks), "missing": missing_masks},
    )

    # 7. Targeted Reduced Acceptance Package: EXACTLY 5 boards (A through E)
    boards_dir = REV / "acceptance_boards"
    expected_boards = [
        "board_A_weapon_morphology_fidelity.png",
        "board_B_weapon_pixel_density.png",
        "board_C_combat_stance_selection.png",
        "board_D_hand_and_weapon_attachment.png",
        "board_E_actual_gameplay_readability.png",
    ]
    actual_boards = sorted([p.name for p in boards_dir.glob("*.png")])
    board_sizes = {b: list(Image.open(boards_dir / b).size) for b in actual_boards}
    add_check(
        "A3-07",
        "Targeted reduced visual acceptance package (exactly 5 boards: Board A through Board E)",
        "PASS" if actual_boards == sorted(expected_boards) else "FAIL",
        {"actual_boards": actual_boards, "board_sizes_px": board_sizes},
    )

    # 8. Updated Weapon Profiles, Correction Report & Gate A3 Portal
    docs = [
        ART / "specs" / "WEAPON_PROFILE_A_A3.yaml",
        ART / "specs" / "WEAPON_PROFILE_B_A3.yaml",
        REV / "reports" / "GATE_A3_CORRECTION_REPORT.md",
        REV / "Gate_A3_Visual_Portal.html",
        ROOT / "INDEX_Visual_Portal.html",
        GODOT / "metadata" / "CHARACTER_WEAPON_ATTACHMENT_A3.json",
        GODOT / "metadata" / "WEAPON_PROFILE_A_A3.yaml",
        GODOT / "metadata" / "WEAPON_PROFILE_B_A3.yaml",
    ]
    missing_docs = [str(p.relative_to(ROOT)) for p in docs if not p.is_file() or p.stat().st_size == 0]
    add_check(
        "A3-08",
        "Updated Gate A3 weapon profiles, correction report, synced Godot metadata & visual portals",
        "PASS" if not missing_docs else "FAIL",
        {"expected_count": len(docs), "missing": missing_docs},
    )

    # 9. Frozen Baselines Immutability Check (Gate R / Gate A1 / Gate A2 untouched in git)
    # Use core.autocrlf=true & core.filemode=false + --ignore-cr-at-eol so WSL vs Windows CRLF
    # config differences never cause false positives while catching any actual content change.
    git_diff_out = subprocess.check_output(
        [
            "git", "-C", str(ROOT),
            "-c", "core.autocrlf=true", "-c", "core.filemode=false",
            "diff", "--ignore-cr-at-eol", "--name-only", "HEAD",
        ],
        text=True,
        encoding="utf-8",
    )
    git_untracked_out = subprocess.check_output(
        [
            "git", "-C", str(ROOT),
            "-c", "core.autocrlf=true", "-c", "core.filemode=false",
            "ls-files", "--others", "--exclude-standard",
        ],
        text=True,
        encoding="utf-8",
    )
    frozen_prefixes = (
        "research/",
        "stage_a/",
        "art/combat_benchmark_01/gate_a2/",
        "godot/assets/combat_benchmark_01/gate_a2/",
        "reviews/combat_benchmark_01/gate_a2/",
    )
    frozen_violations = []
    for rel in (git_diff_out.splitlines() + git_untracked_out.splitlines()):
        rel = rel.strip().strip('"').replace("\\", "/")
        if rel.startswith(frozen_prefixes):
            frozen_violations.append(rel)
    add_check(
        "A3-09",
        "Frozen baselines immutability (Gate R v2.1, Gate A1, Gate A2 100% untouched)",
        "PASS" if not frozen_violations else "FAIL",
        {"frozen_violations": frozen_violations},
    )

    # 10. Honest Environment Disclosure — Cathedral V7 Godot Scene Unmounted
    add_check(
        "A3-10",
        "Honest Cathedral V7 live-capture status (Board E labeled OFFLINE COMPOSITION / MOCK-UP)",
        "WARN",
        {
            "cathedral_v7_project_mounted": False,
            "board_e_disclosure": "Explicitly labeled OFFLINE COMPOSITION / MOCK-UP (not live Cathedral V7 capture)",
            "stage_b_dynamic_compatibility": "Unverified pending Stage B 12-frame attack / 8-frame parry experiment",
        },
    )

    summary = {
        "pass": sum(1 for c in checks if c["status"] == "PASS"),
        "warn": sum(1 for c in checks if c["status"] == "WARN"),
        "fail": sum(1 for c in checks if c["status"] == "FAIL"),
    }
    report = {
        "gate": "Gate A3 — Targeted Weapon & Combat Stance Correction",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "audit_disclaimer": "Automated technical integrity check ONLY. Does not override human artistic acceptance; Gate A3 remains PENDING HUMAN ART REVIEW.",
        "summary": summary,
        "checks": checks,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    for c in checks:
        print(f"[{c['status']:4s}] {c['id']} - {c['title']}")
        if c["status"] == "FAIL":
            print("       DETAILS:", json.dumps(c["details"], ensure_ascii=False))


if __name__ == "__main__":
    main()
