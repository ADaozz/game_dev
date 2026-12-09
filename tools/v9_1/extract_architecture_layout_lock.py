# -*- coding: utf-8 -*-
"""Extract exact numerical architectural layout lock from historical V6/V7/V7.1 GLBs & scripts.

Runs inside Blender 4.5.10 LTS (--background --factory-startup --python ...)
to read real mesh geometry from frozen historical GLBs (ZERO visual estimation!):
  - v6_apse_and_arches.glb
  - v6_ribbed_vault.glb
  - v6_floor_and_dais.glb
  - v7_1_clustered_pier.glb
  - v7_hero_altar.glb
  - v6_armillary_animated.glb
  - cathedral_v9_vertical_slice.glb (for quantitative regression delta vs V9!)

Outputs:
  reviews/cathedral_v9_1/architecture_layout_lock.json
"""
from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone

import bpy
from mathutils import Vector

ROOT = r"D:\GameDev\game_dev"
OUT_JSON = os.path.join(ROOT, "reviews", "cathedral_v9_1", "architecture_layout_lock.json")
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)

CAM_POS = Vector((0.0, 4.35, 30.2))
CAM_TGT = Vector((0.0, 5.65, -3.5))
CAM_FOV_DEG = 40.0
IMG_W = 1600
IMG_H = 900

BAY_ZS = [-13.80, -6.30, 1.20, 8.70, 16.20, 23.70, 31.20]
NAVE_PIER_X = 15.20


def blender_to_godot(v: Vector) -> Vector:
    """glTF import into Blender converts Godot (x, y, z) -> Blender (x, -z, y); invert back to Godot Y-up."""
    return Vector((v.x, v.z, -v.y))


def project_godot_point(p: Vector):
    """Exact pinhole camera projection matching Godot Camera3D.look_at_from_position(CAM_POS, CAM_TGT, UP)."""
    fwd = (CAM_TGT - CAM_POS).normalized()
    right = fwd.cross(Vector((0.0, 1.0, 0.0))).normalized()
    up = right.cross(fwd).normalized()
    rel = p - CAM_POS
    z_cam = rel.dot(fwd)
    if z_cam <= 0.1:
        return None
    x_cam = rel.dot(right)
    y_cam = rel.dot(up)
    f_y = 1.0 / math.tan(math.radians(CAM_FOV_DEG) * 0.5)
    aspect = float(IMG_W) / float(IMG_H)
    f_x = f_y / aspect
    ndc_x = (x_cam / z_cam) * f_x
    ndc_y = (y_cam / z_cam) * f_y
    px = (ndc_x * 0.5 + 0.5) * IMG_W
    py = (0.5 - ndc_y * 0.5) * IMG_H
    return [round(px, 2), round(py, 2), round(z_cam, 3)]


def inspect_glb(glb_path: str, world_offset_godot=(0.0, 0.0, 0.0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    off = Vector(world_offset_godot)

    all_min = Vector((1e9, 1e9, 1e9))
    all_max = Vector((-1e9, -1e9, -1e9))
    by_material = {}
    objects_summary = []

    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        mesh = obj.data
        mw = obj.matrix_world
        omin = Vector((1e9, 1e9, 1e9))
        omax = Vector((-1e9, -1e9, -1e9))
        verts_g = []
        for v in mesh.vertices:
            vg = blender_to_godot(mw @ v.co) + off
            verts_g.append(vg)
            for i in range(3):
                omin[i] = min(omin[i], vg[i])
                omax[i] = max(omax[i], vg[i])
                all_min[i] = min(all_min[i], vg[i])
                all_max[i] = max(all_max[i], vg[i])

        tri_count = sum(max(1, len(p.vertices) - 2) for p in mesh.polygons)
        objects_summary.append({
            "name": obj.name,
            "vertices": len(mesh.vertices),
            "triangles": tri_count,
            "bbox_min_godot": [round(omin.x, 4), round(omin.y, 4), round(omin.z, 4)],
            "bbox_max_godot": [round(omax.x, 4), round(omax.y, 4), round(omax.z, 4)],
            "size_godot": [round(omax.x - omin.x, 4), round(omax.y - omin.y, 4), round(omax.z - omin.z, 4)],
        })

        for poly in mesh.polygons:
            mname = "UNASSIGNED"
            if poly.material_index < len(mesh.materials) and mesh.materials[poly.material_index] is not None:
                mname = mesh.materials[poly.material_index].name
            entry = by_material.setdefault(mname, {
                "min": [1e9, 1e9, 1e9],
                "max": [-1e9, -1e9, -1e9],
                "faces": 0,
                "area_m2": 0.0,
            })
            entry["faces"] += 1
            entry["area_m2"] += float(poly.area)
            for vi in poly.vertices:
                vg = verts_g[vi]
                for i in range(3):
                    entry["min"][i] = min(entry["min"][i], vg[i])
                    entry["max"][i] = max(entry["max"][i], vg[i])

    mat_out = {}
    for k, d in sorted(by_material.items()):
        mn, mx = d["min"], d["max"]
        mat_out[k] = {
            "faces": d["faces"],
            "area_m2": round(d["area_m2"], 3),
            "bbox_min_godot": [round(x, 4) for x in mn],
            "bbox_max_godot": [round(x, 4) for x in mx],
            "size_godot": [round(mx[i] - mn[i], 4) for i in range(3)],
        }

    return {
        "glb_path": os.path.relpath(glb_path, ROOT).replace("\\", "/"),
        "file_size_bytes": os.path.getsize(glb_path),
        "world_offset_godot": list(world_offset_godot),
        "bbox_min_godot": [round(all_min.x, 4), round(all_min.y, 4), round(all_min.z, 4)],
        "bbox_max_godot": [round(all_max.x, 4), round(all_max.y, 4), round(all_max.z, 4)],
        "size_godot": [round(all_max.x - all_min.x, 4), round(all_max.y - all_min.y, 4), round(all_max.z - all_min.z, 4)],
        "objects": objects_summary,
        "materials": mat_out,
    }


def window_screen_metrics(center_x: float, half_w: float, sill_y: float, height_y: float, plane_z: float):
    corners = [
        Vector((center_x - half_w, sill_y, plane_z)),
        Vector((center_x + half_w, sill_y, plane_z)),
        Vector((center_x + half_w, sill_y + height_y, plane_z)),
        Vector((center_x - half_w, sill_y + height_y, plane_z)),
    ]
    proj = [project_godot_point(c) for c in corners]
    xs = [p[0] for p in proj if p is not None]
    ys = [p[1] for p in proj if p is not None]
    w_px = round(max(xs) - min(xs), 2) if xs else 0.0
    h_px = round(max(ys) - min(ys), 2) if ys else 0.0
    return {
        "world_center_x": center_x,
        "world_width_m": round(half_w * 2.0, 4),
        "world_sill_y": sill_y,
        "world_apex_y": round(sill_y + height_y, 4),
        "world_height_m": height_y,
        "world_plane_z": plane_z,
        "aspect_h_over_w": round(height_y / (half_w * 2.0), 4),
        "opening_area_bbox_m2": round(half_w * 2.0 * height_y, 3),
        "screen_bbox_px_1600x900": {
            "x_min": round(min(xs), 2),
            "x_max": round(max(xs), 2),
            "y_min": round(min(ys), 2),
            "y_max": round(max(ys), 2),
            "width_px": w_px,
            "height_px": h_px,
            "screen_area_pct": round((w_px * h_px) / float(IMG_W * IMG_H) * 100.0, 3),
        },
    }


def main():
    mod_v6 = os.path.join(ROOT, "game", "assets", "models", "cathedral_v6")
    mod_v7 = os.path.join(ROOT, "game", "assets", "models", "cathedral_v7")
    mod_v7_1 = os.path.join(ROOT, "game", "assets", "models", "cathedral_v7_1")
    mod_v9 = os.path.join(ROOT, "game", "assets", "models", "cathedral_v9")

    apse_v6 = inspect_glb(os.path.join(mod_v6, "v6_apse_and_arches.glb"))
    vault_v6 = inspect_glb(os.path.join(mod_v6, "v6_ribbed_vault.glb"))
    floor_v6 = inspect_glb(os.path.join(mod_v6, "v6_floor_and_dais.glb"))
    pier_v7_1 = inspect_glb(os.path.join(mod_v7_1, "v7_1_clustered_pier.glb"))
    altar_v7 = inspect_glb(os.path.join(mod_v7, "v7_hero_altar.glb"), (0.0, 1.00, -2.20))
    armillary_v6 = inspect_glb(os.path.join(mod_v6, "v6_armillary_animated.glb"), (0.0, 2.97, -2.20))
    spires_v6 = inspect_glb(os.path.join(mod_v6, "v6_distant_spires.glb"))
    v9_slice = inspect_glb(os.path.join(mod_v9, "cathedral_v9_vertical_slice.glb"))

    # Exact historical triptych specs from build_cathedral_v6.py (Blender Y=+14.20..+16.70 -> Godot Z=-14.20..-16.70)
    # Glass plane Blender Y = APSE_Y_FRONT + APSE_DEPTH - 0.26 = 16.44 -> Godot Z = -16.44
    hist_windows = {
        "Glass_Center": window_screen_metrics(0.00, 4.10, 3.80, 17.80, -16.44),
        "Glass_Left":   window_screen_metrics(-10.50, 2.55, 4.20, 10.40, -16.44),
        "Glass_Right":  window_screen_metrics(10.50, 2.55, 4.20, 10.40, -16.44),
    }
    # Add exact GLB mesh bounding boxes for verification
    for wkey, mkey in [("Glass_Center", "Mat_Glass_Center"), ("Glass_Left", "Mat_Glass_Left"), ("Glass_Right", "Mat_Glass_Right")]:
        hist_windows[wkey]["glb_mesh_bbox"] = apse_v6["materials"].get(mkey, {})
        hist_windows[wkey]["boss_hp_shatterable"] = (wkey == "Glass_Center")
        hist_windows[wkey]["hollow_exterior_behind_glass"] = True

    # Unauthorized V9 window specs (for quantitative regression proof!)
    v9_windows = {
        "Glass_Center_V9_REJECTED": window_screen_metrics(0.0, 2.70, 4.30, 11.40, -13.92),
        "Glass_Left_V9_REJECTED":   window_screen_metrics(-10.2, 1.80, 4.55, 8.40, -13.92),
        "Glass_Right_V9_REJECTED":  window_screen_metrics(10.2, 1.80, 4.55, 8.40, -13.92),
    }

    lock_doc = {
        "schema_version": "cathedral_v9_1_architecture_layout_lock_v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "baseline_authority": {
            "primary_baseline": "V7.1 + V8 E1.1 Shared Architectural Geometry (build_cathedral_v6.py + build_cathedral_v7.py + build_cathedral_v7_1.py)",
            "git_reference_commit": "bf053749f8d6128f12116fac0d9fd1c2b5f5f59f",
            "prior_history_commit": "f4d6e82be1c872ce3157e59c5a3c9828acf71347",
            "rejected_regression_version": "cathedral_v9_vertical_slice.glb (unauthorized layout shrinkage)",
        },
        "camera_lock": {
            "name": "CAM_B_V7_1_FINAL",
            "position_godot": [0.0, 4.35, 30.2],
            "target_godot": [0.0, 5.65, -3.5],
            "fov_deg": 40.0,
            "near": 0.25,
            "far": 220.0,
            "reference_resolution": [IMG_W, IMG_H],
            "rule": "ZERO_UNAUTHORIZED_CHANGE — never alter camera transform or FOV to compensate for geometry.",
        },
        "combat_contract_lock": {
            "combat_plane_z": 8.40,
            "playable_x_bounds": [-11.4, 11.4],
            "hero_spawn_world": [-4.4, 0.0, 8.40],
            "boss_spawn_world": [4.2, 0.0, 8.40],
            "hero_height_m": 2.24,
            "sun_eye_medallion_center_godot": [0.0, 0.014, 8.80],
            "sun_eye_medallion_size_m": [8.80, 8.80],
            "combat_plaza_x_bounds": [-10.1, 10.1],
            "combat_plaza_z_bounds": [1.80, 15.60],
            "sun_dir_normalized": [-0.070, -0.520, 0.851],
        },
        "apse_wall_lock": {
            "apse_front_plane_z_godot": -14.20,
            "apse_back_plane_z_godot": -16.70,
            "apse_wall_thickness_m": 2.50,
            "apse_top_y_m": 25.80,
            "apse_x_span": [-15.60, 15.60],
            "engaged_apse_pier_xs": [-5.90, 5.90],
            "blind_arcade_dado_y_range": [0.00, 3.60],
            "overarching_hood_arch_heights_m": {"center": 24.80, "side": 22.40},
            "spandrel_carved_oculi": [
                {"x": -10.50, "y": 18.05, "z": -14.02, "radius_m": 1.15},
                {"x":  10.50, "y": 18.05, "z": -14.02, "radius_m": 1.15},
            ],
        },
        "stained_glass_triptych_lock": hist_windows,
        "v9_unauthorized_window_regression": v9_windows,
        "side_aisle_and_ambulatory_openings_lock": {
            "nave_pier_x": NAVE_PIER_X,
            "aisle_mid_colonnade_x": 24.60,
            "aisle_outer_wall_x": 34.20,
            "ambulatory_back_wall_z_godot": -24.80,
            "aisle_wall_height_m": 22.80,
            "side_aisle_traceried_lancet_count_per_side": 7,
            "back_ambulatory_traceried_lancet_count_per_side": 3,
            "back_ambulatory_bay_xs": [19.60, 27.40, 34.80],
            "transverse_ambulatory_arch_xs": [20.10, 29.40],
            "secondary_grisaille_glass_z_ambulatory": -25.46,
            "secondary_grisaille_glass_x_outer_aisle": 34.88,
            "ruined_vault_sunshaft_bay": {"side": "+X", "bay_index": 1, "z_span": [-6.30, 1.20]},
        },
        "pier_layout_lock": {
            "nave_pier_x": NAVE_PIER_X,
            "bay_zs_godot": BAY_ZS,
            "total_nave_piers": len(BAY_ZS) * 2,
            "pier_envelope_from_v7_1_glb": pier_v7_1["size_godot"],
            "pier_bbox_min_local": pier_v7_1["bbox_min_godot"],
            "pier_bbox_max_local": pier_v7_1["bbox_max_godot"],
            "shaft_z_range_m": [2.26, 17.65],
            "plinth_z_range_m": [0.00, 2.26],
            "capital_z_range_m": [17.65, 19.65],
            "abacus_and_springing_z_range_m": [19.32, 23.38],
        },
        "dais_and_sanctuary_lock": {
            "dais_back_z_godot": -6.20,
            "dais_step_count": 5,
            "dais_steps_godot": [
                {"step": 1, "width_m": 23.40, "front_z":  1.80, "top_y": 0.20},
                {"step": 2, "width_m": 21.40, "front_z":  1.16, "top_y": 0.40},
                {"step": 3, "width_m": 19.40, "front_z":  0.52, "top_y": 0.60},
                {"step": 4, "width_m": 17.40, "front_z": -0.12, "top_y": 0.80},
                {"step": 5, "width_m": 15.40, "front_z": -0.76, "top_y": 1.00},
            ],
            "hero_altar_transform_godot": {"pos": [0.0, 1.00, -2.20], "bbox_min": altar_v7["bbox_min_godot"], "bbox_max": altar_v7["bbox_max_godot"]},
            "armillary_transform_godot": {"pos": [0.0, 2.97, -2.20], "bbox_min": armillary_v6["bbox_min_godot"], "bbox_max": armillary_v6["bbox_max_godot"]},
        },
        "historical_glb_measurements": {
            "v6_apse_and_arches": apse_v6,
            "v6_ribbed_vault": vault_v6,
            "v6_floor_and_dais": floor_v6,
            "v7_1_clustered_pier": pier_v7_1,
            "v7_hero_altar": altar_v7,
            "v6_armillary_animated": armillary_v6,
            "v6_distant_spires": spires_v6,
            "cathedral_v9_vertical_slice_rejected": v9_slice,
        },
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(lock_doc, f, indent=2, ensure_ascii=False)
    print(f"[v9_1] Wrote architecture_layout_lock.json -> {OUT_JSON}")
    print("[v9_1] Historical Center Window:", json.dumps(hist_windows["Glass_Center"]["screen_bbox_px_1600x900"]))
    print("[v9_1] V9 Rejected Center Window:", json.dumps(v9_windows["Glass_Center_V9_REJECTED"]["screen_bbox_px_1600x900"]))


if __name__ == "__main__":
    main()
