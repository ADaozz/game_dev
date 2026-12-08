"""Build the high-craft rigged 3D Hero ('The Exiled Executioner'), author 18 complete
weight-balanced animations using analytical 2-bone IK foot-planting, two-handed greatsword
momentum arcs, and multi-bone crimson cloak secondary physics, save .blend/.glb, and
render multi-pass HD-2D pixel-art sprite sheets (Albedo + Normal + Material/BladeMask)!

Outputs:
    blender/models/hero_executioner.blend
    godot/assets/models/hero_executioner.glb
    godot/assets/sprites/hero/hero_albedo.png
    godot/assets/sprites/hero/hero_normal.png
    godot/assets/sprites/hero/hero_material.png
    godot/assets/sprites/hero/animations.json

Usage:
    blender --background --factory-startup --python blender/scripts/rig_and_render_hero.py
"""
import json
import math
import os
import sys
import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_kit as bk

SPRITE_OUT_DIR = os.path.join(bk.ROOT, "godot", "assets", "sprites", "hero")
FRAME_W = 160
FRAME_H = 128
ORTHO_H = 3.20  # 3.20m vertical span -> 40 px/m (hero 1.92m = ~77px tall, roomy for greatsword arcs!)
ORTHO_W = ORTHO_H * (FRAME_W / float(FRAME_H))  # 4.00m horizontal span
FOOT_WORLD_Y = 0.0
CAM_CENTER_Y = 1.24  # Places Y=0.0 cleanly at ~15px above bottom edge (foot_baseline_y = 113)
FOOT_BASELINE_PX = int(round((1.0 - (FOOT_WORLD_Y - (CAM_CENTER_Y - ORTHO_H * 0.5)) / ORTHO_H) * FRAME_H))

# Anatomical segment lengths (meters, hero total height ~1.92m, broad heroic warrior build)
L_THIGH = 0.46
L_SHIN = 0.45
FOOT_H = 0.09
L_UPPER_ARM = 0.34
L_FOREARM = 0.32

# Palette (matches design/assets/hero_detail.png!)
PALETTE = {
    "iron_dark":   ((0.26, 0.25, 0.30, 1.0), 0.42, 0.84, 0.0),
    "iron_worn":   ((0.44, 0.44, 0.50, 1.0), 0.34, 0.88, 0.0),
    "leather_dk":  ((0.18, 0.14, 0.16, 1.0), 0.78, 0.05, 0.0),
    "leather_brn": ((0.36, 0.25, 0.18, 1.0), 0.72, 0.05, 0.0),
    "cloak_red":   ((0.58, 0.13, 0.17, 1.0), 0.88, 0.00, 0.0),
    "cloak_dark":  ((0.36, 0.08, 0.11, 1.0), 0.90, 0.00, 0.0),
    "linen":       ((0.70, 0.65, 0.57, 1.0), 0.86, 0.00, 0.0),
    "skin":        ((0.76, 0.57, 0.46, 1.0), 0.65, 0.00, 0.0),
    "hair":        ((0.11, 0.09, 0.12, 1.0), 0.74, 0.00, 0.0),
    "bronze_gold": ((0.68, 0.52, 0.28, 1.0), 0.34, 0.86, 0.0),
    "sword_blade": ((0.50, 0.49, 0.56, 1.0), 0.38, 0.88, 1.0),  # blade_mask = 1.0!
}


def make_char_mat(name, rgba, rough, metal, blade_mask=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    # Store custom pass metadata right on material custom props for lightning-fast shader pass switching!
    mat["cd_albedo"] = list(rgba[:3])
    mat["cd_rough"] = float(rough)
    mat["cd_metal"] = float(metal)
    mat["cd_blade"] = float(blade_mask)
    return mat


def create_sculpted_part(name, bm, mat, parent=None, loc=(0, 0, 0), smooth_ang=48.0):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.location = loc
    bk.set_smooth_by_angle(obj, smooth_ang)
    if parent:
        obj.parent = parent
    return obj


def bm_tapered_limb(bm, length, r_top_x, r_top_y, r_bot_x, r_bot_y, segs=12, rows=6, axis="-Z", offset=(0, 0, 0)):
    """Organic sculpted tapered anatomical segment along axis ('-Z' downward or '+Z' upward or '+Y' forward)."""
    rings = []
    for i in range(rows):
        t = i / float(rows - 1)
        # Natural muscle fullness curve
        bulge = 1.0 + 0.14 * math.sin(t * math.pi)
        rx = (r_top_x * (1 - t) + r_bot_x * t) * bulge
        ry = (r_top_y * (1 - t) + r_bot_y * t) * bulge
        d = t * length
        ring = []
        for s in range(segs):
            a = (s / float(segs)) * math.pi * 2.0
            ca, sa = math.cos(a), math.sin(a)
            if axis == "-Z":
                pt = Vector((ca * rx + offset[0], sa * ry + offset[1], -d + offset[2]))
            elif axis == "+Z":
                pt = Vector((ca * rx + offset[0], sa * ry + offset[1], d + offset[2]))
            else:
                pt = Vector((ca * rx + offset[0], d + offset[1], sa * ry + offset[2]))
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for i in range(rows - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def build_hero_rig():
    """Construct the complete articulated 3D Exiled Executioner hierarchy (Godot-aligned in Blender:
    Character faces +X in side view! Depth is Blender Y (camera looks from -Y toward +Y!).
    WAIT: Let's define clear Hero Local Space in Blender:
        +X = Forward (Hero faces RIGHT -> +X!)
        +Z = Up (Head is +Z, Ground is Z = 0.0!)
        -Y = Front/Right-shoulder facing the side camera (Camera sits at -Y looking +Y!)
        +Y = Left/Back-shoulder away from camera!
    This matches Godot side-view (+X right, +Y up, +Z toward camera) seamlessly with zero confusion!
    """
    bk.reset_scene()
    mats = {k: make_char_mat(f"Mat_Hero_{k}", *v) for k, v in PALETTE.items()}

    # Hierarchical Empty Rig Joints (clean, exact FK/IK transform control & exportable!)
    def make_joint(name, parent=None, loc=(0, 0, 0)):
        e = bpy.data.objects.new(name, None)
        e.empty_display_size = 0.08
        bpy.context.collection.objects.link(e)
        e.location = loc
        if parent:
            e.parent = parent
        return e

    rig = {}
    rig["Root"] = make_joint("Hero_Root", None, (0, 0, 0))
    rig["Pelvis"] = make_joint("Pelvis", rig["Root"], (0, 0, 0.98))
    rig["Spine"] = make_joint("Spine", rig["Pelvis"], (0, 0, 0.14))
    rig["Chest"] = make_joint("Chest", rig["Spine"], (0, 0, 0.24))
    rig["Head"] = make_joint("Head", rig["Chest"], (0.02, 0, 0.24))

    # Multi-bone Tattered Crimson Cloak Chain (4 trailing cloth bones attached to upper back of Chest!)
    rig["Cloak_0"] = make_joint("Cloak_0", rig["Chest"], (-0.16, 0.02, 0.16))
    rig["Cloak_1"] = make_joint("Cloak_1", rig["Cloak_0"], (0.0, 0.0, -0.32))
    rig["Cloak_2"] = make_joint("Cloak_2", rig["Cloak_1"], (0.0, 0.0, -0.34))
    rig["Cloak_3"] = make_joint("Cloak_3", rig["Cloak_2"], (0.0, 0.0, -0.34))

    # Front & Back Ragged Tabard Flaps attached to Pelvis
    rig["Tabard_F"] = make_joint("Tabard_F", rig["Pelvis"], (0.14, 0.0, -0.06))
    rig["Tabard_B"] = make_joint("Tabard_B", rig["Pelvis"], (-0.14, 0.0, -0.06))

    # Arms (Right = near camera -Y with heavy iron pauldron; Left = far +Y)
    rig["Shoulder_R"] = make_joint("Shoulder_R", rig["Chest"], (0.0, -0.25, 0.14))
    rig["Elbow_R"] = make_joint("Elbow_R", rig["Shoulder_R"], (0, 0, -L_UPPER_ARM))
    rig["Hand_R"] = make_joint("Hand_R", rig["Elbow_R"], (0, 0, -L_FOREARM))

    rig["Shoulder_L"] = make_joint("Shoulder_L", rig["Chest"], (0.0, 0.25, 0.14))
    rig["Elbow_L"] = make_joint("Elbow_L", rig["Shoulder_L"], (0, 0, -L_UPPER_ARM))
    rig["Hand_L"] = make_joint("Hand_L", rig["Elbow_L"], (0, 0, -L_FOREARM))

    # Legs (Right = near -Y, Left = far +Y)
    rig["Hip_R"] = make_joint("Hip_R", rig["Pelvis"], (0.0, -0.12, -0.04))
    rig["Knee_R"] = make_joint("Knee_R", rig["Hip_R"], (0, 0, -L_THIGH))
    rig["Foot_R"] = make_joint("Foot_R", rig["Knee_R"], (0, 0, -L_SHIN))

    rig["Hip_L"] = make_joint("Hip_L", rig["Pelvis"], (0.0, 0.12, -0.04))
    rig["Knee_L"] = make_joint("Knee_L", rig["Hip_L"], (0, 0, -L_THIGH))
    rig["Foot_L"] = make_joint("Foot_L", rig["Knee_L"], (0, 0, -L_SHIN))

    # Independent Greatsword Root (hands IK cleanly to its upper & lower grips!)
    rig["Sword"] = make_joint("Greatsword_Root", rig["Root"], (0.2, -0.15, 1.0))

    # --- SCULPTED ANATOMY & ARMOR MESHES ---

    # 1. Pelvis + Heavy Buckled Waist Belt + Side Leather Pouch
    bm = bmesh.new()
    bm_tapered_limb(bm, 0.22, 0.15, 0.20, 0.14, 0.19, segs=12, rows=4, axis="+Z", offset=(0, 0, -0.10))
    create_sculpted_part("Pelvis_Tunic", bm, mats["leather_dk"], rig["Pelvis"])

    bm = bmesh.new()
    bm_tapered_limb(bm, 0.10, 0.175, 0.225, 0.17, 0.22, segs=12, rows=3, axis="+Z", offset=(0, 0, -0.02))
    # Side hip pouch on near (-Y) side
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.02, -0.24, -0.06)) @ Matrix.Diagonal((0.12, 0.08, 0.14, 1.0)))
    create_sculpted_part("WaistBelt", bm, mats["leather_brn"], rig["Pelvis"])

    # Golden belt buckle ring
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.18, 0.0, 0.03)) @ Matrix.Diagonal((0.03, 0.09, 0.09, 1.0)))
    create_sculpted_part("BeltBuckle", bm, mats["bronze_gold"], rig["Pelvis"])

    # 2. Broad Muscular Torso + Chest Armor Plate + Diagonal Leather Cross-Straps
    bm = bmesh.new()
    bm_tapered_limb(bm, 0.44, 0.145, 0.195, 0.19, 0.265, segs=14, rows=6, axis="+Z", offset=(0, 0, -0.04))
    create_sculpted_part("Torso_Gambeson", bm, mats["leather_dk"], rig["Spine"])

    # Diagonal leather harness straps snugly wrapping the torso (flush sculpted cylinders/bands!)
    bm = bmesh.new()
    for sx_tilt in (-0.42, 0.42):
        m_strap = Matrix.Translation((0.01, 0.0, 0.21)) @ Matrix.Rotation(sx_tilt, 4, "X") @ Matrix.Diagonal((0.39, 0.045, 0.48, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m_strap)
    create_sculpted_part("Torso_Harness", bm, mats["leather_brn"], rig["Spine"])

    # Heavy Draped Crimson Mantle Cowl & High Weathered Collar wrapping shoulders & lower chin!
    bm = bmesh.new()
    bm_tapered_limb(bm, 0.26, 0.25, 0.34, 0.16, 0.20, segs=16, rows=6, axis="+Z", offset=(-0.03, 0.0, 0.02))
    # Draped front crimson shoulder fold falling across left chest (matches hero_detail.png!)
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.22, matrix=Matrix.Translation((0.02, 0.10, 0.14)) @ Matrix.Diagonal((0.92, 1.05, 0.72, 1.0)))
    create_sculpted_part("Crimson_MantleCowl", bm, mats["cloak_red"], rig["Chest"])

    # 3. Sculpted Noble Warrior Head (organic contoured skull, jaw, brow — ZERO boxy cubes!)
    bm = bmesh.new()
    bm_tapered_limb(bm, 0.14, 0.072, 0.070, 0.064, 0.064, segs=12, rows=4, axis="+Z", offset=(-0.01, 0, -0.05))
    # Contoured cranium + tapered lower jaw
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.118, matrix=Matrix.Translation((0.0, 0, 0.16)) @ Matrix.Diagonal((1.06, 0.88, 1.18, 1.0)))
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=10, radius=0.086, matrix=Matrix.Translation((0.045, 0, 0.085)) @ Matrix.Diagonal((1.05, 0.78, 0.92, 1.0)))
    # Subtle sculpted brow ridge & nose bridge
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.026, matrix=Matrix.Translation((0.115, 0, 0.14)) @ Matrix.Diagonal((1.15, 0.55, 1.35, 1.0)))
    create_sculpted_part("Hero_Head", bm, mats["skin"], rig["Head"], smooth_ang=65.0)

    # Flowing Layered Dark Tousled Warrior Hair (organic sweeping sculpted locks, NOT cone thorns!)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.130, matrix=Matrix.Translation((-0.02, 0, 0.185)) @ Matrix.Diagonal((1.12, 0.98, 1.06, 1.0)))
    # Thick layered sweeping hair clumps framing brow, temple, and nape
    for loc, rot, scale_v in [
        ((0.065, -0.02, 0.255), (0.0, 0.55, 0.0), (0.095, 0.095, 0.045)),
        ((0.095, 0.0, 0.215), (0.0, 1.15, 0.0), (0.065, 0.082, 0.032)),
        ((-0.075, -0.03, 0.235), (0.12, -0.75, 0.0), (0.105, 0.098, 0.052)),
        ((-0.110, 0.0, 0.160), (0.0, -1.25, 0.0), (0.095, 0.105, 0.055)),
        ((-0.095, 0.02, 0.095), (-0.1, -1.55, 0.0), (0.078, 0.095, 0.048)),
    ]:
        m = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((scale_v[0], scale_v[1], scale_v[2], 1.0))
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.0, matrix=m)
    create_sculpted_part("Hero_Hair", bm, mats["hair"], rig["Head"], smooth_ang=65.0)

    # 4. Iconic Asymmetrical Layered Flanged Iron Pauldron (curved articulated gothic armor lames!)
    bm = bmesh.new()
    # Build 3 curved overlapping dome-shell armor lames wrapping cleanly over Shoulder_R!
    for idx, (z_off, rad_x, rad_y, h_lame, tilt_x) in enumerate([
        (0.055, 0.195, 0.175, 0.115, -0.18),
        (-0.025, 0.185, 0.165, 0.105, -0.32),
        (-0.100, 0.168, 0.152, 0.092, -0.44),
    ]):
        # Swept curved armor shell (only outer 210 deg arc wrapping shoulder cleanly!)
        segs_u, segs_v = 10, 4
        grid_o, grid_i = [], []
        thick = 0.022
        rot_m = Matrix.Translation((0.0, -0.045, z_off)) @ Matrix.Rotation(tilt_x, 4, "X")
        for j in range(segs_v + 1):
            vf = j / float(segs_v)
            z_l = (0.5 - vf) * h_lame
            flare = 1.0 + 0.18 * vf
            ro, ri = [], []
            for i in range(segs_u + 1):
                uf = i / float(segs_u)
                ang = -math.pi * 0.95 + uf * math.pi * 1.15  # Wraps from back around outer -Y to front!
                px = math.cos(ang) * rad_x * flare
                py = math.sin(ang) * rad_y * flare
                ro.append(bm.verts.new(rot_m @ Vector((px, py, z_l))))
                ri.append(bm.verts.new(rot_m @ Vector((px * 0.86, py * 0.86, z_l))))
            grid_o.append(ro)
            grid_i.append(ri)
        for j in range(segs_v):
            for i in range(segs_u):
                bm.faces.new([grid_o[j][i], grid_o[j + 1][i], grid_o[j + 1][i + 1], grid_o[j][i + 1]])
                bm.faces.new([grid_i[j][i], grid_i[j][i + 1], grid_i[j + 1][i + 1], grid_i[j + 1][i]])
    create_sculpted_part("Hero_AsymmetricPauldron", bm, mats["iron_worn"], rig["Shoulder_R"], smooth_ang=55.0)

    # Smaller ragged leather shoulder guard on far left shoulder
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.14, matrix=Matrix.Translation((0, 0.02, 0.02)) @ Matrix.Diagonal((1.0, 0.8, 0.55, 1.0)))
    create_sculpted_part("Hero_LeftShoulder", bm, mats["cloak_dark"], rig["Shoulder_L"])

    # 5. Articulated 4-Segment Tattered Crimson Cloak (multi-bone secondary cloth!)
    cloak_widths = [(0.26, 0.30, 0.34), (0.30, 0.36, 0.36), (0.35, 0.42, 0.36), (0.40, 0.46, 0.34)]
    for idx in range(4):
        bm = bmesh.new()
        w_top, w_bot, seg_l = cloak_widths[idx]
        # Sculpted billowing cape segment with pleated thickness (visible from both sides!)
        nx, ny = 6, 4
        verts_f, verts_b = [], []
        for j in range(ny + 1):
            vf = j / float(ny)
            w = w_top * (1 - vf) + w_bot * vf
            z = -vf * seg_l
            row_f, row_b = [], []
            for i in range(nx + 1):
                uf = i / float(nx)
                y = (uf - 0.5) * w * 2.0
                pleat = math.sin(uf * math.pi * 3.0) * 0.035 + math.sin(uf * math.pi) * (-0.045)
                # Tattered jagged bottom fringe on final segment!
                tatter = -0.10 * ((i % 2) * 0.8 + (1 if i in (1, 5) else 0) * 0.5) if (idx == 3 and j == ny) else 0.0
                row_f.append(bm.verts.new((pleat + 0.022, y, z + tatter)))
                row_b.append(bm.verts.new((pleat - 0.022, y, z + tatter)))
            verts_f.append(row_f)
            verts_b.append(row_b)
        for j in range(ny):
            for i in range(nx):
                bm.faces.new([verts_f[j][i], verts_f[j + 1][i], verts_f[j + 1][i + 1], verts_f[j][i + 1]])
                bm.faces.new([verts_b[j][i], verts_b[j][i + 1], verts_b[j + 1][i + 1], verts_b[j + 1][i]])
        create_sculpted_part(f"Hero_CloakSeg_{idx}", bm, mats["cloak_red"] if idx < 3 else mats["cloak_dark"], rig[f"Cloak_{idx}"], smooth_ang=60.0)

    # Front & Back Ragged Tabard Strips (linen + dark leather)
    for tname, jname, mat_k, xdir in [("Tabard_Front", "Tabard_F", "linen", 1.0), ("Tabard_Back", "Tabard_B", "leather_dk", -1.0)]:
        bm = bmesh.new()
        for strip_y in (-0.11, 0.0, 0.11):
            bmesh.ops.create_cube(
                bm,
                size=1.0,
                matrix=Matrix.Translation((xdir * 0.02, strip_y, -0.26)) @ Matrix.Diagonal((0.032, 0.085, 0.48, 1.0)),
            )
        create_sculpted_part(tname, bm, mats[mat_k], rig[jname])

    # 6. Muscular Arms, Bandaged Forearm, Iron Vambraces & Sculpted Gauntlets
    for side in ("R", "L"):
        # Upper Arm (muscular skin/torn sleeve)
        bm = bmesh.new()
        bm_tapered_limb(bm, L_UPPER_ARM, 0.082, 0.078, 0.068, 0.066, segs=10, rows=5, axis="-Z")
        create_sculpted_part(f"UpperArm_{side}", bm, mats["skin"] if side == "R" else mats["leather_dk"], rig[f"Shoulder_{side}"])
        # Forearm (linen bandage wrap + iron vambrace)
        bm = bmesh.new()
        bm_tapered_limb(bm, L_FOREARM * 0.45, 0.070, 0.068, 0.064, 0.062, segs=10, rows=4, axis="-Z")
        create_sculpted_part(f"ForearmWrap_{side}", bm, mats["linen"], rig[f"Elbow_{side}"])
        bm = bmesh.new()
        bm_tapered_limb(bm, L_FOREARM * 0.58, 0.066, 0.064, 0.056, 0.054, segs=10, rows=4, axis="-Z", offset=(0, 0, -L_FOREARM * 0.42))
        create_sculpted_part(f"Vambrace_{side}", bm, mats["iron_dark"], rig[f"Elbow_{side}"])
        # Gauntlet Fist
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.065, matrix=Matrix.Diagonal((1.15, 0.85, 1.05, 1.0)))
        create_sculpted_part(f"Gauntlet_{side}", bm, mats["iron_worn"], rig[f"Hand_{side}"])

    # 7. Muscular Legs, Iron Knee Poleyns & Heavy Armored Boots
    for side in ("R", "L"):
        bm = bmesh.new()
        bm_tapered_limb(bm, L_THIGH, 0.112, 0.108, 0.082, 0.080, segs=12, rows=5, axis="-Z")
        create_sculpted_part(f"Thigh_{side}", bm, mats["leather_dk"], rig[f"Hip_{side}"])

        # Iron knee poleyn cap
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.088, matrix=Matrix.Translation((0.03, 0, 0)) @ Matrix.Diagonal((1.05, 0.92, 1.12, 1.0)))
        create_sculpted_part(f"KneeCap_{side}", bm, mats["iron_worn"], rig[f"Knee_{side}"])

        # Greave shin armor
        bm = bmesh.new()
        bm_tapered_limb(bm, L_SHIN, 0.082, 0.080, 0.064, 0.062, segs=10, rows=5, axis="-Z")
        create_sculpted_part(f"Shin_{side}", bm, mats["iron_dark"], rig[f"Knee_{side}"])

        # Sculpted tapered armored leather boot (cuffed ankle, contoured instep, tapered toe cap, ZERO boxy bricks!)
        bm = bmesh.new()
        bm_tapered_limb(bm, 0.14, 0.078, 0.074, 0.068, 0.066, segs=10, rows=4, axis="-Z", offset=(0.0, 0.0, 0.08))
        # Tapered foot vamp & rounded steel-capped toe sitting flush on Z = -FOOT_H!
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0, matrix=Matrix.Translation((0.06, 0.0, -FOOT_H * 0.48)) @ Matrix.Diagonal((0.15, 0.068, FOOT_H * 0.50, 1.0)))
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0, matrix=Matrix.Translation((0.16, 0.0, -FOOT_H * 0.62)) @ Matrix.Diagonal((0.075, 0.056, FOOT_H * 0.36, 1.0)))
        create_sculpted_part(f"Boot_{side}", bm, mats["leather_brn"], rig[f"Foot_{side}"], smooth_ang=55.0)

    # 8. THE BROAD NOTCHED GREATSWORD (2.16m total length! Origin at Lower/Primary Grip Center, Blade extends along +Z!)
    # Pommel + Wrapped Two-Handed Grip (Z = -0.34 .. +0.12)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.052, matrix=Matrix.Translation((0, 0, -0.35)))
    create_sculpted_part("Sword_Pommel", bm, mats["bronze_gold"], rig["Sword"])

    bm = bmesh.new()
    bm_tapered_limb(bm, 0.46, 0.028, 0.026, 0.032, 0.028, segs=10, rows=4, axis="+Z", offset=(0, 0, -0.32))
    create_sculpted_part("Sword_Grip", bm, mats["leather_brn"], rig["Sword"])

    # Ornate Arched Gothic Crossguard + Starburst Boss (Z = +0.14)
    bm = bmesh.new()
    # Curved wings along ±X (sword cutting plane is X-Z!)
    for sx in (-1.0, 1.0):
        pts_g = [(sx * 0.03, 0.0, 0.14), (sx * 0.14, 0.0, 0.17), (sx * 0.25, 0.0, 0.13)]
        for i in range(len(pts_g) - 1):
            p0, p1 = Vector(pts_g[i]), Vector(pts_g[i + 1])
            seg = p1 - p0
            mid = (p0 + p1) * 0.5
            q = seg.to_track_quat("Z", "Y").to_matrix().to_4x4()
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.048, 0.056, seg.length + 0.02, 1.0)))
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.068, matrix=Matrix.Translation((0, 0, 0.16)) @ Matrix.Diagonal((1.0, 0.72, 1.35, 1.0)))
    create_sculpted_part("Sword_Crossguard", bm, mats["bronze_gold"], rig["Sword"])

    # MASSIVE RAZOR-CLEAN BEVELED IRON EXECUTIONER BLADE (clean crisp straight edges + subtle chipped notches!)
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    z_start, z_tip = 0.18, 1.84
    blade_rows = 24
    rings = []
    for i in range(blade_rows + 1):
        t = i / float(blade_rows)
        z = z_start + t * (z_tip - z_start)
        if t < 0.83:
            hw = 0.128 * (1.0 - 0.16 * t)
            thick = 0.028 * (1.0 - 0.25 * t)
        else:
            tp = (t - 0.83) / 0.17
            hw = 0.128 * 0.867 * (1.0 - tp)
            thick = 0.028 * 0.75 * (1.0 - tp * 0.88)
        # Sharp crisp single-vertex battle chips (never wobbly!)
        notch_p = -0.022 if i == 10 else (-0.016 if i == 16 else 0.0)
        notch_n = -0.018 if i == 7 else 0.0
        hw_p = max(0.004, hw + notch_p)
        hw_n = max(0.004, hw + notch_n)
        pts = [
            (hw_p, 0.0, z),
            (hw_p * 0.30, -thick, z),
            (-hw_n * 0.30, -thick, z),
            (-hw_n, 0.0, z),
            (-hw_n * 0.30, thick, z),
            (hw_p * 0.30, thick, z),
        ]
        rings.append(([bm.verts.new(p) for p in pts], t))
    for i in range(blade_rows):
        r0, t0 = rings[i]
        r1, t1 = rings[i + 1]
        for k in range(6):
            kn = (k + 1) % 6
            f = bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
            for loop in f.loops:
                v_t = t0 if loop.vert in r0 else t1
                loop[uv_l].uv = (0.5, v_t)
    create_sculpted_part("Sword_Blade", bm, mats["sword_blade"], rig["Sword"], smooth_ang=18.0)

    return rig, mats


# ==============================================================================
# ANALYTICAL 2-BONE IK & WEIGHT-BALANCED ANIMATION BIOMECHANICS ENGINE
# ==============================================================================

def solve_2bone_ik_2d(origin_xz, target_xz, l1, l2, bend_sign=1.0):
    """Exact 2-bone analytical IK in sagittal X-Z plane (X forward, Z up).
    Returns (mid_xz, end_xz, angle_upper_from_negZ, angle_lower_rel).
    bend_sign = +1 -> knee bends forward (+X); -1 -> elbow bends backward (-X).
    """
    dx = target_xz[0] - origin_xz[0]
    dz = target_xz[1] - origin_xz[1]
    dist = math.hypot(dx, dz)
    max_d = (l1 + l2) * 0.996
    min_d = abs(l1 - l2) + 0.01
    dist = max(min_d, min(max_d, dist))

    # Angle from straight down (-Z) toward +X: atan2(dx, -dz)
    base_ang = math.atan2(dx, -dz)
    cos_a = max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2.0 * l1 * dist)))
    alpha = math.acos(cos_a)
    cos_b = max(-1.0, min(1.0, (l1 * l1 + l2 * l2 - dist * dist) / (2.0 * l1 * l2)))
    beta = math.acos(cos_b)

    # Upper bone rotation around +Y (note: rotating (0,0,-1) by +theta around +Y gives (-sin, 0, -cos)!)
    # Let's verify: R_y(th) * (0,0,-1) = (-sin(th), 0, -cos(th))!
    # So to move tip toward +X (+dx), rotation around Y must be NEGATIVE!
    # Let's define pitch_fwd = angle toward +X; then rot_y = -pitch_fwd!
    upper_fwd = base_ang + bend_sign * alpha
    knee_rel_fwd = -bend_sign * (math.pi - beta)

    mid_x = origin_xz[0] + math.sin(upper_fwd) * l1
    mid_z = origin_xz[1] - math.cos(upper_fwd) * l1
    end_x = mid_x + math.sin(upper_fwd + knee_rel_fwd) * l2
    end_z = mid_z - math.cos(upper_fwd + knee_rel_fwd) * l2
    return (mid_x, mid_z), (end_x, end_z), -upper_fwd, -knee_rel_fwd


def apply_pose(rig, p, cloak_angles):
    """Apply a complete biomechanical pose dictionary `p` with EXACT 2-bone IK foot planting
    and two-handed greatsword grip solving!
    """
    pelvis_x = p.get("pelvis_x", 0.0)
    pelvis_z = p.get("pelvis_z", 0.94)
    pelvis_pitch = p.get("pelvis_pitch", 0.0)  # + leans forward (+X) -> rot_y = +pitch
    pelvis_yaw = p.get("pelvis_yaw", 0.0)      # torso twist around Z
    spine_pitch = p.get("spine_pitch", 0.08)
    chest_yaw = p.get("chest_yaw", 0.0)
    head_pitch = p.get("head_pitch", -0.05)

    rig["Pelvis"].location = (pelvis_x, 0.0, pelvis_z)
    rig["Pelvis"].rotation_euler = Euler((0.0, pelvis_pitch, pelvis_yaw), "XYZ")
    rig["Spine"].rotation_euler = Euler((0.0, spine_pitch, chest_yaw * 0.45), "XYZ")
    rig["Chest"].rotation_euler = Euler((0.0, spine_pitch * 0.65, chest_yaw * 0.55), "XYZ")
    rig["Head"].rotation_euler = Euler((0.0, head_pitch - (pelvis_pitch + spine_pitch * 1.4) * 0.72, -chest_yaw * 0.65), "XYZ")

    # Multi-bone secondary crimson cloak trailing angles!
    for idx in range(4):
        rig[f"Cloak_{idx}"].rotation_euler = Euler((0.0, cloak_angles[idx], 0.0), "XYZ")

    # Tabard subtle sway
    rig["Tabard_F"].rotation_euler = Euler((0.0, -pelvis_pitch - 0.14 + cloak_angles[0] * 0.18, 0.0), "XYZ")
    rig["Tabard_B"].rotation_euler = Euler((0.0, -pelvis_pitch + 0.18 + cloak_angles[0] * 0.35, 0.0), "XYZ")

    # Force matrix update so exact world Hip & Shoulder coordinates are known before IK!
    bpy.context.view_layer.update()

    # --- EXACT 2-BONE LEG IK (ZERO FOOT SLIDING!) ---
    for side, f_key, fp_key in [("R", "foot_r", "foot_r_pitch"), ("L", "foot_l", "foot_l_pitch")]:
        hip_w = rig[f"Hip_{side}"].matrix_world.translation
        fx, fz = p[f_key]
        # Ankle sits FOOT_H above sole!
        target_ankle = (fx, fz + FOOT_H)
        _, _, rot_hip_y, rot_knee_y = solve_2bone_ik_2d((hip_w.x, hip_w.z), target_ankle, L_THIGH, L_SHIN, bend_sign=1.0)
        # Cancel parent pelvis pitch so leg hits exact world ankle!
        rig[f"Hip_{side}"].rotation_euler = Euler((0.0, rot_hip_y - pelvis_pitch, -pelvis_yaw * 0.6), "XYZ")
        rig[f"Knee_{side}"].rotation_euler = Euler((0.0, rot_knee_y, 0.0), "XYZ")
        # Foot pitch in world space (0 = flat sole planted on flagstones!)
        world_foot_pitch = p.get(fp_key, 0.0)
        rig[f"Foot_{side}"].rotation_euler = Euler((0.0, world_foot_pitch - (rot_hip_y + rot_knee_y), 0.0), "XYZ")

    # --- GREATSWORD TRANSFORM + EXACT TWO-HANDED ARM IK ---
    sw_pos = p["sword_pos"]  # (x, y, z) world position of grip center
    sw_pitch = p["sword_pitch"]  # 0 = pointing straight up (+Z), +pi/2 = horizontal forward (+X), -pi/2 = horizontal back (-X)
    sw_roll = p.get("sword_roll", 0.0)
    sw_yaw = p.get("sword_yaw", 0.0)
    rig["Sword"].location = sw_pos
    rig["Sword"].rotation_euler = Euler((sw_roll, sw_pitch, sw_yaw), "XYZ")
    bpy.context.view_layer.update()

    sw_mat = rig["Sword"].matrix_world
    # Primary hand (Right) grips upper handle near crossguard (local Z = +0.02); Left hand grips lower handle (local Z = -0.22)!
    # Optional custom left-hand override (e.g. Blood Rite dragging gauntlet along blade edge!)
    grip_r_w = sw_mat @ Vector((0.0, 0.0, 0.02))
    if "hand_l_override" in p:
        grip_l_w = sw_mat @ Vector(p["hand_l_override"])
    else:
        grip_l_w = sw_mat @ Vector((0.0, 0.0, -0.22))

    torso_total_pitch = pelvis_pitch + spine_pitch * 1.65
    for side, grip_w, bend_s in [("R", grip_r_w, -1.0), ("L", grip_l_w, -1.0)]:
        sh_w = rig[f"Shoulder_{side}"].matrix_world.translation
        _, _, rot_sh_y, rot_el_y = solve_2bone_ik_2d((sh_w.x, sh_w.z), (grip_w.x, grip_w.z), L_UPPER_ARM, L_FOREARM, bend_sign=bend_s)
        # Subtle shoulder adduction (X roll) to reach sword depth Y cleanly
        dy = grip_w.y - sh_w.y
        adduct = max(-0.48, min(0.48, dy * 1.35))
        rig[f"Shoulder_{side}"].rotation_euler = Euler((adduct, rot_sh_y - torso_total_pitch, -chest_yaw * 0.4), "XYZ")
        rig[f"Elbow_{side}"].rotation_euler = Euler((0.0, rot_el_y, 0.0), "XYZ")
        rig[f"Hand_{side}"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    bpy.context.view_layer.update()


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1.0 - ((-2 * t + 2) ** 3) * 0.5


def build_all_hero_animations():
    """Author all 18 complete Hero animations with true principles of animation:
    anticipation, weight transfer, non-sliding foot contacts, greatsword swing arcs,
    and dynamic smear frame metadata!
    Returns ordered dict: anim_name -> {fps, loop, poses: [pose_dict...], smear_frames: {idx: (start_ang, end_ang, pivot, radius)}}
    """
    anims = {}

    # ------------------------------------------------------------------
    # 0. IDLE (8f @ 9fps, seamless loop): grounded stoic warrior breathing,
    #    subtle knee/pelvis settle, greatsword resting diagonally in low guard.
    # ------------------------------------------------------------------
    idle_poses = []
    for i in range(8):
        ph = (i / 8.0) * math.pi * 2.0
        breath = math.sin(ph)
        idle_poses.append({
            "pelvis_x": 0.0,
            "pelvis_z": 0.915 + breath * 0.016,
            "pelvis_pitch": 0.07 + breath * 0.018,
            "pelvis_yaw": -0.18,
            "spine_pitch": 0.09 + breath * 0.022,
            "chest_yaw": 0.16,
            "head_pitch": -0.04 - breath * 0.02,
            "foot_r": (0.24, 0.0),
            "foot_l": (-0.28, 0.0),
            "foot_r_pitch": 0.0,
            "foot_l_pitch": 0.0,
            "sword_pos": (0.16 + breath * 0.012, -0.18, 0.86 + breath * 0.018),
            "sword_pitch": -0.78 + breath * 0.025,  # Rests diagonally behind shoulder/back-low!
            "sword_roll": 0.12,
            "vel_x": 0.35 + 0.18 * math.sin(ph - 0.8),  # Gentle sanctuary draft
            "vel_z": 0.0,
        })
    anims["idle"] = {"fps": 9, "loop": True, "poses": idle_poses}

    # ------------------------------------------------------------------
    # 1. RUN_START (4f @ 16fps): explosive forward warrior launch!
    # ------------------------------------------------------------------
    rs_poses = []
    for i in range(4):
        t = i / 3.0
        rs_poses.append({
            "pelvis_x": lerp(0.0, 0.12, t),
            "pelvis_z": lerp(0.84, 0.88, t),
            "pelvis_pitch": lerp(0.28, 0.36, t),
            "pelvis_yaw": lerp(-0.15, 0.12, t),
            "spine_pitch": lerp(0.18, 0.24, t),
            "chest_yaw": lerp(0.18, -0.14, t),
            "head_pitch": -0.12,
            "foot_r": (lerp(0.26, 0.44, t), 0.0 if t < 0.7 else 0.08),
            "foot_l": (lerp(-0.32, -0.52, t), 0.0 if t < 0.5 else 0.12),
            "foot_l_pitch": lerp(0.0, -0.45, t),
            "sword_pos": (lerp(0.05, -0.12, t), -0.22, lerp(0.84, 0.90, t)),
            "sword_pitch": lerp(-1.02, -1.32, t),
            "sword_roll": 0.18,
            "vel_x": lerp(1.5, 5.2, t),
            "vel_z": 0.0,
        })
    anims["run_start"] = {"fps": 16, "loop": False, "poses": rs_poses}

    # ------------------------------------------------------------------
    # 2. RUN_LOOP (8f @ 15fps, ZERO FOOT SLIDING!):
    #    Exact stride geometry: contact(0) -> down(1) -> passing(2) -> push(3) -> swap!
    #    Planted foot translates strictly backward linearly while on Z=0.0!
    # ------------------------------------------------------------------
    run_poses = []
    stride_half = 0.54
    for i in range(8):
        u = i / 8.0  # 0..1 full 2-step cycle
        # Right foot grounded for u in [0.0, 0.46], swing in [0.46, 1.0]
        def foot_traj(phase):
            phase = phase % 1.0
            if phase <= 0.48:
                # Grounded stance: linear constant speed backward -> ZERO SLIP!
                s = phase / 0.48
                fx = lerp(stride_half, -stride_half, s)
                fz = 0.0
                # Natural ankle roll: heel strike (+0.22) -> flat (0) -> toe push-off (-0.42)
                fp = 0.22 * (1.0 - s * 4.0) if s < 0.25 else (-0.42 * ((s - 0.65) / 0.35) if s > 0.65 else 0.0)
                return (fx, fz), fp
            else:
                # Athletic recovery swing: tucked knee lifts foot cleanly off flagstones!
                s = (phase - 0.48) / 0.52
                fx = lerp(-stride_half, stride_half, smoothstep(s))
                fz = math.sin(s * math.pi) * 0.34
                fp = lerp(-0.42, 0.26, s)
                return (fx, fz), fp

        fr, fpr = foot_traj(u)
        fl, fpl = foot_traj(u + 0.5)
        # Double-frequency pelvis bob (lowest on down frames 1 & 5, highest on push-off 3 & 7!)
        bob = -math.sin(u * math.pi * 4.0) * 0.065
        twist = math.cos(u * math.pi * 2.0) * 0.26
        run_poses.append({
            "pelvis_x": 0.04,
            "pelvis_z": 0.87 + bob,
            "pelvis_pitch": 0.26 + bob * 0.35,
            "pelvis_yaw": twist,
            "spine_pitch": 0.22,
            "chest_yaw": -twist * 0.85,
            "head_pitch": -0.08,
            "foot_r": fr,
            "foot_l": fl,
            "foot_r_pitch": fpr,
            "foot_l_pitch": fpl,
            # Heavy greatsword carried low-trailing behind right hip, counter-bobbing with stride!
            "sword_pos": (-0.08 + math.sin(u * math.pi * 2.0) * 0.05, -0.25, 0.84 + bob * 0.8),
            "sword_pitch": -1.34 + math.sin(u * math.pi * 4.0) * 0.08,
            "sword_roll": 0.22,
            "vel_x": 6.4,
            "vel_z": bob * 2.0,
        })
    anims["run_loop"] = {"fps": 15, "loop": True, "poses": run_poses}

    # ------------------------------------------------------------------
    # 3. RUN_STOP (4f @ 15fps): sharp armored boot skid-brace + cape whips forward!
    # ------------------------------------------------------------------
    stop_poses = []
    for i in range(4):
        t = i / 3.0
        stop_poses.append({
            "pelvis_x": lerp(-0.14, 0.0, t),
            "pelvis_z": lerp(0.76, 0.90, ease_out(t)),
            "pelvis_pitch": lerp(-0.16, 0.06, t),
            "pelvis_yaw": lerp(-0.28, -0.18, t),
            "spine_pitch": lerp(-0.08, 0.08, t),
            "chest_yaw": lerp(0.24, 0.16, t),
            "head_pitch": 0.04,
            "foot_r": (lerp(0.46, 0.26, t), 0.0),
            "foot_l": (lerp(-0.22, -0.28, t), 0.0),
            "foot_r_pitch": lerp(0.18, 0.0, t),
            "sword_pos": (lerp(0.06, 0.16, t), -0.20, lerp(0.74, 0.86, t)),
            "sword_pitch": lerp(-0.52, -0.78, t),
            "sword_roll": 0.14,
            "vel_x": lerp(-2.8, 0.2, t),  # Deceleration whips cloak slightly forward then settles!
            "vel_z": 0.0,
        })
    anims["run_stop"] = {"fps": 15, "loop": False, "poses": stop_poses}

    # ------------------------------------------------------------------
    # 4. TURNAROUND (4f @ 18fps): crisp torso-led pivot, greatsword drags through!
    # ------------------------------------------------------------------
    turn_poses = []
    for i in range(4):
        t = i / 3.0
        turn_poses.append({
            "pelvis_x": 0.0,
            "pelvis_z": 0.84 + 0.07 * abs(t - 0.5) * 2.0,
            "pelvis_pitch": 0.14,
            "pelvis_yaw": lerp(-0.85, 0.15, t),
            "spine_pitch": 0.14,
            "chest_yaw": lerp(-0.65, 0.25, t),
            "foot_r": (lerp(-0.22, 0.28, t), 0.0 if t > 0.35 else 0.09),
            "foot_l": (lerp(0.24, -0.26, t), 0.0),
            "sword_pos": (lerp(-0.18, 0.16, ease_in_out(t)), -0.22, 0.88),
            "sword_pitch": lerp(-1.45, -0.82, ease_in_out(t)),
            "sword_roll": 0.18,
            "vel_x": lerp(-3.5, 3.2, t),
            "vel_z": 0.0,
        })
    anims["turnaround"] = {"fps": 18, "loop": False, "poses": turn_poses}

    # ------------------------------------------------------------------
    # 5. JUMP_RISE (4f @ 14fps), 6. JUMP_APEX (3f @ 10fps), 7. JUMP_FALL (4f @ 14fps), 8. LAND (4f @ 16fps)
    # ------------------------------------------------------------------
    jr_poses = []
    for i in range(4):
        t = i / 3.0
        jr_poses.append({
            "pelvis_x": 0.04,
            "pelvis_z": lerp(0.98, 1.12, t),
            "pelvis_pitch": lerp(0.18, 0.10, t),
            "pelvis_yaw": -0.14,
            "spine_pitch": 0.14,
            "chest_yaw": 0.15,
            "foot_r": (lerp(0.28, 0.36, t), lerp(0.18, 0.44, t)),  # Front knee tucked dynamically!
            "foot_l": (lerp(-0.24, -0.28, t), lerp(0.04, 0.16, t)),  # Trailing leg extended!
            "foot_r_pitch": -0.22,
            "foot_l_pitch": -0.52,
            "sword_pos": (-0.06, -0.22, lerp(0.96, 1.10, t)),
            "sword_pitch": lerp(-1.05, -1.28, t),
            "sword_roll": 0.16,
            "vel_x": 2.2,
            "vel_z": 6.5,  # Cloak trails downward!
        })
    anims["jump_rise"] = {"fps": 14, "loop": False, "poses": jr_poses}

    ja_poses = []
    for i in range(3):
        t = i / 2.0
        ja_poses.append({
            "pelvis_x": 0.04,
            "pelvis_z": 1.12 + math.sin(t * math.pi) * 0.04,
            "pelvis_pitch": lerp(0.10, 0.20, t),
            "pelvis_yaw": -0.10,
            "spine_pitch": 0.16,
            "chest_yaw": 0.12,
            "foot_r": (0.32, 0.36),
            "foot_l": (-0.22, 0.24),
            "foot_r_pitch": -0.18,
            "foot_l_pitch": -0.30,
            "sword_pos": (-0.02, -0.22, 1.10),
            "sword_pitch": lerp(-1.24, -1.04, t),
            "sword_roll": 0.16,
            "vel_x": 1.8,
            "vel_z": lerp(1.5, -1.8, t),
        })
    anims["jump_apex"] = {"fps": 10, "loop": True, "poses": ja_poses}

    jf_poses = []
    for i in range(4):
        t = i / 3.0
        jf_poses.append({
            "pelvis_x": 0.02,
            "pelvis_z": 1.06,
            "pelvis_pitch": 0.22,
            "pelvis_yaw": -0.16,
            "spine_pitch": 0.18,
            "chest_yaw": 0.16,
            "foot_r": (0.28, 0.18 + 0.04 * math.sin(t * math.pi)),
            "foot_l": (-0.26, 0.28 - 0.04 * math.sin(t * math.pi)),
            "foot_r_pitch": 0.10,
            "foot_l_pitch": -0.20,
            "sword_pos": (0.04, -0.22, 1.04),
            "sword_pitch": -0.88 - 0.08 * math.sin(t * math.pi),
            "sword_roll": 0.14,
            "vel_x": 1.6,
            "vel_z": -6.8,  # Cloak whips straight upward!
        })
    anims["jump_fall"] = {"fps": 14, "loop": True, "poses": jf_poses}

    land_poses = []
    for i in range(4):
        t = i / 3.0
        # Deep shock-absorbing knee compression at f0/f1 -> rise smoothly back to idle!
        crouch = math.sin(min(1.0, t * 1.15) * math.pi)
        land_poses.append({
            "pelvis_x": 0.04,
            "pelvis_z": lerp(0.68, 0.91, ease_out(t)) - crouch * 0.06,
            "pelvis_pitch": lerp(0.38, 0.08, ease_out(t)),
            "pelvis_yaw": -0.18,
            "spine_pitch": lerp(0.28, 0.09, ease_out(t)),
            "chest_yaw": 0.16,
            "foot_r": (0.34, 0.0),
            "foot_l": (-0.34, 0.0),
            "sword_pos": (0.14, -0.20, lerp(0.60, 0.86, ease_out(t))),
            "sword_pitch": lerp(-0.54, -0.78, ease_out(t)),
            "sword_roll": 0.14,
            "vel_x": 0.6,
            "vel_z": lerp(-5.5, 0.2, t),  # Cape flares up then settles!
        })
    anims["land"] = {"fps": 16, "loop": False, "poses": land_poses}

    # ------------------------------------------------------------------
    # 9. DODGE_ROLL (8f @ 18fps): tight Dead-Cells armored shoulder-roll!
    # ------------------------------------------------------------------
    roll_poses = []
    for i in range(8):
        t = i / 7.0
        if i == 0:
            # Coil low forward
            roll_poses.append({
                "pelvis_x": 0.10, "pelvis_z": 0.66, "pelvis_pitch": 0.65, "pelvis_yaw": -0.2,
                "spine_pitch": 0.45, "chest_yaw": 0.2,
                "foot_r": (0.24, 0.0), "foot_l": (-0.36, 0.0),
                "sword_pos": (-0.12, -0.22, 0.68), "sword_pitch": -1.45, "sword_roll": 0.2,
                "vel_x": 7.5, "vel_z": -1.5,
            })
        elif i <= 5:
            # Tucked armored roll rotation (body curls tightly around heavy pauldron!)
            rt = (i - 1) / 4.0
            roll_ang = lerp(1.15, 5.25, rt)
            px = math.sin(rt * math.pi) * 0.12
            pz = 0.56 + math.sin(rt * math.pi) * 0.16
            # Legs tucked compactly around rolling pelvis
            fr_x = px + math.cos(roll_ang + 1.8) * 0.42
            fr_z = max(0.02, pz - math.sin(roll_ang + 1.8) * 0.42)
            fl_x = px + math.cos(roll_ang + 2.2) * 0.40
            fl_z = max(0.02, pz - math.sin(roll_ang + 2.2) * 0.40)
            roll_poses.append({
                "pelvis_x": px, "pelvis_z": pz, "pelvis_pitch": roll_ang, "pelvis_yaw": -0.15,
                "spine_pitch": 0.45, "chest_yaw": 0.15,
                "foot_r": (fr_x, fr_z), "foot_l": (fl_x, fl_z),
                "sword_pos": (px - 0.14, -0.28, pz + 0.06), "sword_pitch": roll_ang - 1.6, "sword_roll": 0.28,
                "vel_x": 9.5, "vel_z": 0.0,
            })
        else:
            # Explosive combat exit crouch -> ready stance!
            et = (i - 6) / 1.0
            roll_poses.append({
                "pelvis_x": lerp(0.08, 0.0, et), "pelvis_z": lerp(0.68, 0.88, et),
                "pelvis_pitch": lerp(0.42, 0.10, et), "pelvis_yaw": -0.18,
                "spine_pitch": lerp(0.26, 0.10, et), "chest_yaw": 0.18,
                "foot_r": (0.36, 0.0), "foot_l": (-0.34, 0.0),
                "sword_pos": (lerp(0.04, 0.16, et), -0.20, lerp(0.70, 0.86, et)),
                "sword_pitch": lerp(-1.10, -0.80, et), "sword_roll": 0.15,
                "vel_x": lerp(5.5, 0.8, et), "vel_z": 0.0,
            })
    anims["dodge_roll"] = {"fps": 18, "loop": False, "poses": roll_poses}

    # ------------------------------------------------------------------
    # 10. ATTACK_LIGHT_1 (8f @ 18fps): Heavy Diagonal Rising/Forward Cleave!
    #     f0-f1: coiled wind-up (blade drawn low-back, weight on rear leg)
    #     f2: SNAP RELEASE (hips explode forward, torso leads blade!)
    #     f3: PEAK IMPACT FRAME (wide sweeping arc + crisp pixel smear!)
    #     f4-f7: weighty follow-through & recovery brace
    # ------------------------------------------------------------------
    atk1 = [
        # f0: anticipation start
        {"pelvis_x": -0.14, "pelvis_z": 0.82, "pelvis_pitch": 0.16, "pelvis_yaw": -0.55, "spine_pitch": 0.14, "chest_yaw": -0.45,
         "foot_r": (0.18, 0.0), "foot_l": (-0.38, 0.0), "sword_pos": (-0.28, -0.22, 0.72), "sword_pitch": -2.18, "sword_roll": 0.25, "vel_x": -1.5, "vel_z": 0.0},
        # f1: deep coiled wind-up (clear readable telegraph!)
        {"pelvis_x": -0.20, "pelvis_z": 0.78, "pelvis_pitch": 0.22, "pelvis_yaw": -0.78, "spine_pitch": 0.18, "chest_yaw": -0.68,
         "foot_r": (0.16, 0.0), "foot_l": (-0.42, 0.0), "sword_pos": (-0.36, -0.24, 0.64), "sword_pitch": -2.42, "sword_roll": 0.30, "vel_x": -2.2, "vel_z": 0.0},
        # f2: explosive hip drive (torso already rotating forward, blade lagging at bottom of arc!)
        {"pelvis_x": 0.12, "pelvis_z": 0.84, "pelvis_pitch": 0.26, "pelvis_yaw": 0.28, "spine_pitch": 0.16, "chest_yaw": 0.32,
         "foot_r": (0.50, 0.0), "foot_l": (-0.38, 0.0), "sword_pos": (0.24, -0.18, 0.84), "sword_pitch": 2.45, "sword_roll": 0.12, "vel_x": 6.5, "vel_z": 0.5},
        # f3: PEAK CLEAVE (full forward lunge, greatsword cutting upward-forward!)
        {"pelvis_x": 0.24, "pelvis_z": 0.86, "pelvis_pitch": 0.18, "pelvis_yaw": 0.58, "spine_pitch": 0.06, "chest_yaw": 0.62,
         "foot_r": (0.56, 0.0), "foot_l": (-0.40, 0.0), "sword_pos": (0.46, -0.12, 1.38), "sword_pitch": 0.82, "sword_roll": -0.10, "vel_x": 5.5, "vel_z": 1.2},
        # f4: high follow-through overhang
        {"pelvis_x": 0.22, "pelvis_z": 0.90, "pelvis_pitch": 0.08, "pelvis_yaw": 0.64, "spine_pitch": 0.02, "chest_yaw": 0.68,
         "foot_r": (0.54, 0.0), "foot_l": (-0.38, 0.0), "sword_pos": (0.38, -0.10, 1.54), "sword_pitch": 0.22, "sword_roll": -0.14, "vel_x": 2.4, "vel_z": 0.4},
        # f5: heavy blade deceleration settle
        {"pelvis_x": 0.16, "pelvis_z": 0.88, "pelvis_pitch": 0.10, "pelvis_yaw": 0.46, "spine_pitch": 0.06, "chest_yaw": 0.48,
         "foot_r": (0.48, 0.0), "foot_l": (-0.34, 0.0), "sword_pos": (0.30, -0.12, 1.44), "sword_pitch": 0.05, "sword_roll": -0.08, "vel_x": 0.8, "vel_z": 0.0},
        # f6: recovery pull
        {"pelvis_x": 0.08, "pelvis_z": 0.90, "pelvis_pitch": 0.09, "pelvis_yaw": 0.14, "spine_pitch": 0.08, "chest_yaw": 0.26,
         "foot_r": (0.36, 0.0), "foot_l": (-0.30, 0.0), "sword_pos": (0.24, -0.15, 1.18), "sword_pitch": -0.40, "sword_roll": 0.04, "vel_x": 0.2, "vel_z": 0.0},
        # f7: return to combat stance
        {"pelvis_x": 0.02, "pelvis_z": 0.91, "pelvis_pitch": 0.08, "pelvis_yaw": -0.12, "spine_pitch": 0.09, "chest_yaw": 0.18,
         "foot_r": (0.26, 0.0), "foot_l": (-0.28, 0.0), "sword_pos": (0.18, -0.18, 0.92), "sword_pitch": -0.72, "sword_roll": 0.10, "vel_x": 0.2, "vel_z": 0.0},
    ]
    anims["attack_light_1"] = {
        "fps": 18, "loop": False, "poses": atk1,
        "smear_frames": {3: {"pivot": (0.40, 1.15), "r_in": 0.72, "r_out": 1.65, "ang0": -0.95, "ang1": 0.92}},
    }

    # ------------------------------------------------------------------
    # 11. ATTACK_LIGHT_2 (8f @ 18fps): Reverse Wide Horizontal-Downward Sweep!
    #     Flows seamlessly from Attack 1's high finish!
    # ------------------------------------------------------------------
    atk2 = [
        {"pelvis_x": 0.10, "pelvis_z": 0.88, "pelvis_pitch": 0.08, "pelvis_yaw": 0.55, "spine_pitch": 0.05, "chest_yaw": 0.62,
         "foot_r": (0.38, 0.0), "foot_l": (-0.32, 0.0), "sword_pos": (0.24, -0.06, 1.56), "sword_pitch": -0.35, "sword_roll": -0.25, "vel_x": -1.2, "vel_z": 0.0},
        {"pelvis_x": -0.06, "pelvis_z": 0.84, "pelvis_pitch": 0.12, "pelvis_yaw": 0.72, "spine_pitch": 0.08, "chest_yaw": 0.78,
         "foot_r": (0.28, 0.0), "foot_l": (-0.38, 0.0), "sword_pos": (0.04, 0.04, 1.64), "sword_pitch": -0.68, "sword_roll": -0.34, "vel_x": -2.0, "vel_z": 0.0},
        {"pelvis_x": 0.16, "pelvis_z": 0.82, "pelvis_pitch": 0.24, "pelvis_yaw": -0.15, "spine_pitch": 0.16, "chest_yaw": -0.18,
         "foot_r": (0.52, 0.0), "foot_l": (-0.36, 0.0), "sword_pos": (0.44, -0.14, 1.24), "sword_pitch": 1.32, "sword_roll": 0.05, "vel_x": 7.0, "vel_z": 0.0},
        {"pelvis_x": 0.26, "pelvis_z": 0.78, "pelvis_pitch": 0.28, "pelvis_yaw": -0.58, "spine_pitch": 0.20, "chest_yaw": -0.62,
         "foot_r": (0.58, 0.0), "foot_l": (-0.40, 0.0), "sword_pos": (0.46, -0.22, 0.82), "sword_pitch": 2.08, "sword_roll": 0.22, "vel_x": 6.2, "vel_z": -0.6},
        {"pelvis_x": 0.22, "pelvis_z": 0.76, "pelvis_pitch": 0.26, "pelvis_yaw": -0.68, "spine_pitch": 0.22, "chest_yaw": -0.72,
         "foot_r": (0.54, 0.0), "foot_l": (-0.38, 0.0), "sword_pos": (0.26, -0.24, 0.70), "sword_pitch": 2.45, "sword_roll": 0.28, "vel_x": 2.6, "vel_z": 0.0},
        {"pelvis_x": 0.14, "pelvis_z": 0.82, "pelvis_pitch": 0.18, "pelvis_yaw": -0.45, "spine_pitch": 0.16, "chest_yaw": -0.35,
         "foot_r": (0.44, 0.0), "foot_l": (-0.34, 0.0), "sword_pos": (0.12, -0.22, 0.76), "sword_pitch": -2.40, "sword_roll": 0.22, "vel_x": 0.8, "vel_z": 0.0},
        {"pelvis_x": 0.06, "pelvis_z": 0.88, "pelvis_pitch": 0.12, "pelvis_yaw": -0.25, "spine_pitch": 0.12, "chest_yaw": 0.02,
         "foot_r": (0.32, 0.0), "foot_l": (-0.30, 0.0), "sword_pos": (0.14, -0.20, 0.82), "sword_pitch": -1.30, "sword_roll": 0.16, "vel_x": 0.2, "vel_z": 0.0},
        {"pelvis_x": 0.00, "pelvis_z": 0.91, "pelvis_pitch": 0.08, "pelvis_yaw": -0.18, "spine_pitch": 0.09, "chest_yaw": 0.16,
         "foot_r": (0.24, 0.0), "foot_l": (-0.28, 0.0), "sword_pos": (0.16, -0.18, 0.86), "sword_pitch": -0.78, "sword_roll": 0.12, "vel_x": 0.2, "vel_z": 0.0},
    ]
    anims["attack_light_2"] = {
        "fps": 18, "loop": False, "poses": atk2,
        "smear_frames": {3: {"pivot": (0.38, 1.08), "r_in": 0.72, "r_out": 1.66, "ang0": -0.82, "ang1": 1.10}},
    }

    # ------------------------------------------------------------------
    # 12. ATTACK_LIGHT_3 (10f @ 18fps): Overhead Executioner Judgment Slam!
    #     Dramatic high two-handed hoist -> crushing downward cleave into flagstones!
    # ------------------------------------------------------------------
    atk3 = [
        {"pelvis_x": -0.10, "pelvis_z": 0.92, "pelvis_pitch": -0.06, "pelvis_yaw": -0.24, "spine_pitch": -0.04, "chest_yaw": 0.12,
         "foot_r": (0.14, 0.0), "foot_l": (-0.34, 0.0), "sword_pos": (-0.06, -0.14, 1.62), "sword_pitch": -0.52, "sword_roll": 0.08, "vel_x": -1.6, "vel_z": 1.5},
        {"pelvis_x": -0.18, "pelvis_z": 0.96, "pelvis_pitch": -0.18, "pelvis_yaw": -0.32, "spine_pitch": -0.14, "chest_yaw": 0.06,
         "foot_r": (0.06, 0.14), "foot_l": (-0.34, 0.0), "sword_pos": (-0.26, -0.10, 1.72), "sword_pitch": -1.18, "sword_roll": 0.05, "vel_x": -2.4, "vel_z": 2.2},
        {"pelvis_x": -0.14, "pelvis_z": 0.98, "pelvis_pitch": -0.22, "pelvis_yaw": -0.26, "spine_pitch": -0.16, "chest_yaw": 0.04,
         "foot_r": (0.20, 0.22), "foot_l": (-0.36, 0.0), "sword_pos": (-0.28, -0.08, 1.78), "sword_pitch": -1.42, "sword_roll": 0.02, "vel_x": 0.5, "vel_z": 1.8},
        {"pelvis_x": 0.16, "pelvis_z": 0.86, "pelvis_pitch": 0.24, "pelvis_yaw": 0.18, "spine_pitch": 0.22, "chest_yaw": 0.26,
         "foot_r": (0.54, 0.0), "foot_l": (-0.42, 0.0), "sword_pos": (0.36, -0.14, 1.48), "sword_pitch": 0.72, "sword_roll": 0.04, "vel_x": 7.8, "vel_z": -3.5},
        # f4: CRUSHING IMPACT SLAM!
        {"pelvis_x": 0.28, "pelvis_z": 0.68, "pelvis_pitch": 0.44, "pelvis_yaw": 0.36, "spine_pitch": 0.32, "chest_yaw": 0.42,
         "foot_r": (0.62, 0.0), "foot_l": (-0.44, 0.0), "sword_pos": (0.52, -0.18, 0.62), "sword_pitch": 1.92, "sword_roll": 0.10, "vel_x": 6.5, "vel_z": -6.0},
        # f5: Heavy impact hold (blade biting stone!)
        {"pelvis_x": 0.30, "pelvis_z": 0.65, "pelvis_pitch": 0.48, "pelvis_yaw": 0.40, "spine_pitch": 0.34, "chest_yaw": 0.44,
         "foot_r": (0.62, 0.0), "foot_l": (-0.44, 0.0), "sword_pos": (0.54, -0.18, 0.56), "sword_pitch": 1.98, "sword_roll": 0.12, "vel_x": 2.0, "vel_z": -3.0},
        # f6: Heavy wrench upward from flagstones
        {"pelvis_x": 0.24, "pelvis_z": 0.72, "pelvis_pitch": 0.38, "pelvis_yaw": 0.30, "spine_pitch": 0.26, "chest_yaw": 0.34,
         "foot_r": (0.56, 0.0), "foot_l": (-0.40, 0.0), "sword_pos": (0.46, -0.18, 0.66), "sword_pitch": 1.88, "sword_roll": 0.12, "vel_x": 0.4, "vel_z": 0.0},
        {"pelvis_x": 0.16, "pelvis_z": 0.80, "pelvis_pitch": 0.26, "pelvis_yaw": 0.10, "spine_pitch": 0.18, "chest_yaw": 0.22,
         "foot_r": (0.44, 0.0), "foot_l": (-0.36, 0.0), "sword_pos": (0.34, -0.18, 0.76), "sword_pitch": 1.48, "sword_roll": 0.12, "vel_x": 0.2, "vel_z": 0.0},
        {"pelvis_x": 0.06, "pelvis_z": 0.87, "pelvis_pitch": 0.14, "pelvis_yaw": -0.10, "spine_pitch": 0.12, "chest_yaw": 0.18,
         "foot_r": (0.32, 0.0), "foot_l": (-0.32, 0.0), "sword_pos": (0.22, -0.18, 0.84), "sword_pitch": -0.35, "sword_roll": 0.12, "vel_x": 0.2, "vel_z": 0.0},
        {"pelvis_x": 0.00, "pelvis_z": 0.91, "pelvis_pitch": 0.08, "pelvis_yaw": -0.18, "spine_pitch": 0.09, "chest_yaw": 0.16,
         "foot_r": (0.24, 0.0), "foot_l": (-0.28, 0.0), "sword_pos": (0.16, -0.18, 0.86), "sword_pitch": -0.78, "sword_roll": 0.12, "vel_x": 0.2, "vel_z": 0.0},
    ]
    anims["attack_light_3"] = {
        "fps": 18, "loop": False, "poses": atk3,
        "smear_frames": {4: {"pivot": (0.35, 1.15), "r_in": 0.70, "r_out": 1.72, "ang0": -0.78, "ang1": 1.45}},
    }

    # ------------------------------------------------------------------
    # 13. ATTACK_HEAVY (11f @ 16fps): Charged Boss-Blood Rending Cleave!
    #     Deep shoulder-rest power draw (f0-f3) -> lunging horizontal-rending burst (f4-f6) -> recoil!
    # ------------------------------------------------------------------
    atk_h = [
        {"pelvis_x": -0.16, "pelvis_z": 0.82, "pelvis_pitch": 0.16, "pelvis_yaw": -0.60, "spine_pitch": 0.14, "chest_yaw": -0.58,
         "foot_r": (0.16, 0.0), "foot_l": (-0.40, 0.0), "sword_pos": (-0.24, -0.22, 1.06), "sword_pitch": -1.48, "sword_roll": 0.18, "vel_x": -1.8, "vel_z": 0.0},
        {"pelvis_x": -0.26, "pelvis_z": 0.75, "pelvis_pitch": 0.22, "pelvis_yaw": -0.86, "spine_pitch": 0.18, "chest_yaw": -0.82,
         "foot_r": (0.12, 0.0), "foot_l": (-0.46, 0.0), "sword_pos": (-0.38, -0.22, 1.02), "sword_pitch": -1.68, "sword_roll": 0.24, "vel_x": -2.8, "vel_z": 0.0},
        {"pelvis_x": -0.30, "pelvis_z": 0.72, "pelvis_pitch": 0.26, "pelvis_yaw": -0.94, "spine_pitch": 0.20, "chest_yaw": -0.90,
         "foot_r": (0.10, 0.0), "foot_l": (-0.48, 0.0), "sword_pos": (-0.44, -0.22, 0.98), "sword_pitch": -1.78, "sword_roll": 0.26, "vel_x": -2.4, "vel_z": 0.0},
        {"pelvis_x": -0.28, "pelvis_z": 0.73, "pelvis_pitch": 0.24, "pelvis_yaw": -0.90, "spine_pitch": 0.20, "chest_yaw": -0.86,
         "foot_r": (0.12, 0.0), "foot_l": (-0.48, 0.0), "sword_pos": (-0.42, -0.22, 1.00), "sword_pitch": -1.74, "sword_roll": 0.24, "vel_x": -1.2, "vel_z": 0.0},
        # f4: explosive forward lunge release!
        {"pelvis_x": 0.14, "pelvis_z": 0.78, "pelvis_pitch": 0.34, "pelvis_yaw": 0.22, "spine_pitch": 0.22, "chest_yaw": 0.34,
         "foot_r": (0.56, 0.0), "foot_l": (-0.44, 0.0), "sword_pos": (0.34, -0.16, 1.08), "sword_pitch": 1.38, "sword_roll": 0.06, "vel_x": 9.2, "vel_z": 0.0},
        # f5: FULL RENDING EXTENSION!
        {"pelvis_x": 0.34, "pelvis_z": 0.74, "pelvis_pitch": 0.38, "pelvis_yaw": 0.64, "spine_pitch": 0.24, "chest_yaw": 0.74,
         "foot_r": (0.68, 0.0), "foot_l": (-0.46, 0.0), "sword_pos": (0.62, -0.12, 1.06), "sword_pitch": 1.56, "sword_roll": 0.02, "vel_x": 8.0, "vel_z": 0.4},
        # f6: follow-through carve
        {"pelvis_x": 0.32, "pelvis_z": 0.76, "pelvis_pitch": 0.32, "pelvis_yaw": 0.76, "spine_pitch": 0.20, "chest_yaw": 0.82,
         "foot_r": (0.66, 0.0), "foot_l": (-0.44, 0.0), "sword_pos": (0.54, -0.10, 1.12), "sword_pitch": 1.32, "sword_roll": -0.06, "vel_x": 4.2, "vel_z": 0.2},
        {"pelvis_x": 0.26, "pelvis_z": 0.80, "pelvis_pitch": 0.24, "pelvis_yaw": 0.62, "spine_pitch": 0.16, "chest_yaw": 0.66,
         "foot_r": (0.58, 0.0), "foot_l": (-0.40, 0.0), "sword_pos": (0.44, -0.12, 1.10), "sword_pitch": 1.08, "sword_roll": -0.04, "vel_x": 1.6, "vel_z": 0.0},
        {"pelvis_x": 0.16, "pelvis_z": 0.85, "pelvis_pitch": 0.16, "pelvis_yaw": 0.28, "spine_pitch": 0.12, "chest_yaw": 0.36,
         "foot_r": (0.44, 0.0), "foot_l": (-0.34, 0.0), "sword_pos": (0.32, -0.15, 1.02), "sword_pitch": 0.32, "sword_roll": 0.04, "vel_x": 0.5, "vel_z": 0.0},
        {"pelvis_x": 0.06, "pelvis_z": 0.89, "pelvis_pitch": 0.10, "pelvis_yaw": -0.04, "spine_pitch": 0.10, "chest_yaw": 0.22,
         "foot_r": (0.30, 0.0), "foot_l": (-0.30, 0.0), "sword_pos": (0.20, -0.17, 0.92), "sword_pitch": -0.52, "sword_roll": 0.10, "vel_x": 0.2, "vel_z": 0.0},
        {"pelvis_x": 0.00, "pelvis_z": 0.91, "pelvis_pitch": 0.08, "pelvis_yaw": -0.18, "spine_pitch": 0.09, "chest_yaw": 0.16,
         "foot_r": (0.24, 0.0), "foot_l": (-0.28, 0.0), "sword_pos": (0.16, -0.18, 0.86), "sword_pitch": -0.78, "sword_roll": 0.12, "vel_x": 0.2, "vel_z": 0.0},
    ]
    anims["attack_heavy"] = {
        "fps": 16, "loop": False, "poses": atk_h,
        "smear_frames": {5: {"pivot": (0.48, 1.06), "r_in": 0.66, "r_out": 1.82, "ang0": -0.55, "ang1": 0.72}},
    }

    # ------------------------------------------------------------------
    # 14. ATTACK_AIR (7f @ 18fps): Sweeping 180-deg Aerial Greatsword Cleave!
    # ------------------------------------------------------------------
    atk_a = [
        {"pelvis_x": 0.0, "pelvis_z": 1.06, "pelvis_pitch": -0.12, "pelvis_yaw": -0.42, "spine_pitch": -0.06, "chest_yaw": -0.35,
         "foot_r": (0.22, 0.42), "foot_l": (-0.28, 0.24), "sword_pos": (-0.18, -0.14, 1.66), "sword_pitch": -1.08, "sword_roll": 0.10, "vel_x": 2.2, "vel_z": 2.0},
        {"pelvis_x": 0.08, "pelvis_z": 1.08, "pelvis_pitch": 0.18, "pelvis_yaw": 0.18, "spine_pitch": 0.16, "chest_yaw": 0.26,
         "foot_r": (0.34, 0.34), "foot_l": (-0.30, 0.28), "sword_pos": (0.36, -0.14, 1.48), "sword_pitch": 0.78, "sword_roll": 0.04, "vel_x": 5.2, "vel_z": -1.0},
        {"pelvis_x": 0.14, "pelvis_z": 1.04, "pelvis_pitch": 0.34, "pelvis_yaw": 0.56, "spine_pitch": 0.24, "chest_yaw": 0.62,
         "foot_r": (0.20, 0.26), "foot_l": (-0.36, 0.38), "sword_pos": (0.48, -0.18, 0.88), "sword_pitch": 2.15, "sword_roll": 0.14, "vel_x": 4.8, "vel_z": -3.0},
        {"pelvis_x": 0.12, "pelvis_z": 1.02, "pelvis_pitch": 0.36, "pelvis_yaw": 0.62, "spine_pitch": 0.26, "chest_yaw": 0.64,
         "foot_r": (0.14, 0.22), "foot_l": (-0.34, 0.34), "sword_pos": (0.32, -0.20, 0.72), "sword_pitch": 2.55, "sword_roll": 0.18, "vel_x": 3.0, "vel_z": -4.2},
        {"pelvis_x": 0.06, "pelvis_z": 1.04, "pelvis_pitch": 0.28, "pelvis_yaw": 0.32, "spine_pitch": 0.20, "chest_yaw": 0.32,
         "foot_r": (0.22, 0.20), "foot_l": (-0.28, 0.30), "sword_pos": (0.18, -0.20, 0.82), "sword_pitch": -2.20, "sword_roll": 0.16, "vel_x": 2.0, "vel_z": -5.2},
        {"pelvis_x": 0.02, "pelvis_z": 1.05, "pelvis_pitch": 0.22, "pelvis_yaw": 0.0, "spine_pitch": 0.18, "chest_yaw": 0.18,
         "foot_r": (0.26, 0.18), "foot_l": (-0.26, 0.28), "sword_pos": (0.08, -0.22, 0.96), "sword_pitch": -1.18, "sword_roll": 0.14, "vel_x": 1.6, "vel_z": -6.0},
        {"pelvis_x": 0.02, "pelvis_z": 1.06, "pelvis_pitch": 0.22, "pelvis_yaw": -0.14, "spine_pitch": 0.18, "chest_yaw": 0.16,
         "foot_r": (0.28, 0.18), "foot_l": (-0.26, 0.28), "sword_pos": (0.04, -0.22, 1.04), "sword_pitch": -0.90, "sword_roll": 0.14, "vel_x": 1.6, "vel_z": -6.5},
    ]
    anims["attack_air"] = {
        "fps": 18, "loop": False, "poses": atk_a,
        "smear_frames": {2: {"pivot": (0.30, 1.18), "r_in": 0.68, "r_out": 1.66, "ang0": -1.10, "ang1": 1.35}},
    }

    # ------------------------------------------------------------------
    # 15. PARRY_GUARD (6f @ 16fps): Slams Broad Flat of Greatsword Vertically in Front!
    # ------------------------------------------------------------------
    parry = [
        {"pelvis_x": -0.06, "pelvis_z": 0.84, "pelvis_pitch": 0.16, "pelvis_yaw": 0.18, "spine_pitch": 0.12, "chest_yaw": 0.28,
         "foot_r": (0.36, 0.0), "foot_l": (-0.38, 0.0), "sword_pos": (0.38, -0.14, 0.78), "sword_pitch": 0.12, "sword_roll": 0.0, "sword_yaw": 0.25, "vel_x": -2.2, "vel_z": 0.0},
        {"pelvis_x": -0.12, "pelvis_z": 0.80, "pelvis_pitch": 0.20, "pelvis_yaw": 0.24, "spine_pitch": 0.14, "chest_yaw": 0.34,
         "foot_r": (0.42, 0.0), "foot_l": (-0.42, 0.0), "sword_pos": (0.46, -0.10, 0.72), "sword_pitch": 0.06, "sword_roll": 0.0, "sword_yaw": 0.35, "vel_x": -3.2, "vel_z": 0.0},
        {"pelvis_x": -0.10, "pelvis_z": 0.81, "pelvis_pitch": 0.18, "pelvis_yaw": 0.22, "spine_pitch": 0.14, "chest_yaw": 0.32,
         "foot_r": (0.42, 0.0), "foot_l": (-0.42, 0.0), "sword_pos": (0.48, -0.10, 0.74), "sword_pitch": 0.08, "sword_roll": 0.0, "sword_yaw": 0.32, "vel_x": -1.8, "vel_z": 0.0},
        {"pelvis_x": -0.08, "pelvis_z": 0.83, "pelvis_pitch": 0.16, "pelvis_yaw": 0.18, "spine_pitch": 0.12, "chest_yaw": 0.26,
         "foot_r": (0.38, 0.0), "foot_l": (-0.38, 0.0), "sword_pos": (0.44, -0.12, 0.78), "sword_pitch": 0.14, "sword_roll": 0.0, "sword_yaw": 0.24, "vel_x": -0.6, "vel_z": 0.0},
        {"pelvis_x": -0.04, "pelvis_z": 0.88, "pelvis_pitch": 0.12, "pelvis_yaw": 0.0, "spine_pitch": 0.10, "chest_yaw": 0.20,
         "foot_r": (0.30, 0.0), "foot_l": (-0.32, 0.0), "sword_pos": (0.28, -0.16, 0.84), "sword_pitch": -0.38, "sword_roll": 0.08, "vel_x": 0.2, "vel_z": 0.0},
        {"pelvis_x": 0.00, "pelvis_z": 0.91, "pelvis_pitch": 0.08, "pelvis_yaw": -0.18, "spine_pitch": 0.09, "chest_yaw": 0.16,
         "foot_r": (0.24, 0.0), "foot_l": (-0.28, 0.0), "sword_pos": (0.16, -0.18, 0.86), "sword_pitch": -0.78, "sword_roll": 0.12, "vel_x": 0.2, "vel_z": 0.0},
    ]
    anims["parry_guard"] = {"fps": 16, "loop": False, "poses": parry}

    # ------------------------------------------------------------------
    # 16. BLOOD_RITE (9f @ 14fps): Active Self-Blood Attachment Ritual!
    #     Holds greatsword horizontally across chest; drags left hand cleanly along
    #     the blade edge from crossguard (z=+0.22) all the way toward tip (z=+1.35)!
    # ------------------------------------------------------------------
    rite = []
    for i in range(9):
        t = i / 8.0
        if i <= 1:
            u = i / 1.0
            blade_slide = lerp(0.0, 0.24, u)
            sw_p = lerp(-0.78, 1.46, u)
            sw_pos = (lerp(0.16, -0.04, u), -0.18, lerp(0.86, 1.18, u))
            pel_z = lerp(0.91, 0.85, u)
        elif i <= 6:
            # Solemn deliberate draw of hand along the notched steel edge!
            u = (i - 2) / 4.0
            blade_slide = lerp(0.26, 1.24, smoothstep(u))
            sw_p = 1.48 - 0.06 * math.sin(u * math.pi)
            sw_pos = (-0.06 - u * 0.10, -0.18, 1.18 - 0.04 * math.sin(u * math.pi))
            pel_z = 0.84 - 0.03 * math.sin(u * math.pi)
        else:
            u = (i - 6) / 2.0
            blade_slide = lerp(1.10, -0.22, u)
            sw_p = lerp(1.42, -0.78, u)
            sw_pos = (lerp(-0.14, 0.16, u), -0.18, lerp(1.14, 0.86, u))
            pel_z = lerp(0.85, 0.91, u)
        pose = {
            "pelvis_x": -0.02, "pelvis_z": pel_z, "pelvis_pitch": 0.14, "pelvis_yaw": 0.14,
            "spine_pitch": 0.16, "chest_yaw": 0.20, "head_pitch": 0.24,
            "foot_r": (0.28, 0.0), "foot_l": (-0.30, 0.0),
            "sword_pos": sw_pos, "sword_pitch": sw_p, "sword_roll": 0.06,
            "vel_x": 0.4, "vel_z": 0.0,
        }
        if 1 <= i <= 6:
            pose["hand_l_override"] = (0.04, 0.04, blade_slide)
        rite.append(pose)
    anims["blood_rite"] = {"fps": 14, "loop": False, "poses": rite}

    # ------------------------------------------------------------------
    # 17. HURT (5f @ 15fps): Heavy knockback stagger, chest caves, boots dig in!
    # ------------------------------------------------------------------
    hurt = [
        {"pelvis_x": -0.18, "pelvis_z": 0.86, "pelvis_pitch": -0.34, "pelvis_yaw": -0.38, "spine_pitch": -0.24, "chest_yaw": -0.32, "head_pitch": -0.38,
         "foot_r": (0.24, 0.06), "foot_l": (-0.38, 0.0), "sword_pos": (-0.08, -0.22, 0.88), "sword_pitch": -1.35, "sword_roll": 0.22, "vel_x": -6.5, "vel_z": 1.0},
        {"pelvis_x": -0.26, "pelvis_z": 0.80, "pelvis_pitch": -0.40, "pelvis_yaw": -0.46, "spine_pitch": -0.28, "chest_yaw": -0.38, "head_pitch": -0.44,
         "foot_r": (0.18, 0.0), "foot_l": (-0.44, 0.0), "sword_pos": (-0.18, -0.22, 0.80), "sword_pitch": -1.52, "sword_roll": 0.26, "vel_x": -5.5, "vel_z": 0.0},
        {"pelvis_x": -0.18, "pelvis_z": 0.82, "pelvis_pitch": -0.22, "pelvis_yaw": -0.34, "spine_pitch": -0.10, "chest_yaw": -0.12, "head_pitch": -0.18,
         "foot_r": (0.20, 0.0), "foot_l": (-0.40, 0.0), "sword_pos": (-0.06, -0.20, 0.82), "sword_pitch": -1.20, "sword_roll": 0.20, "vel_x": -2.0, "vel_z": 0.0},
        {"pelvis_x": -0.08, "pelvis_z": 0.87, "pelvis_pitch": -0.04, "pelvis_yaw": -0.22, "spine_pitch": 0.04, "chest_yaw": 0.08, "head_pitch": -0.06,
         "foot_r": (0.22, 0.0), "foot_l": (-0.32, 0.0), "sword_pos": (0.08, -0.19, 0.84), "sword_pitch": -0.92, "sword_roll": 0.14, "vel_x": -0.4, "vel_z": 0.0},
        {"pelvis_x": 0.00, "pelvis_z": 0.91, "pelvis_pitch": 0.07, "pelvis_yaw": -0.18, "spine_pitch": 0.09, "chest_yaw": 0.16, "head_pitch": -0.04,
         "foot_r": (0.24, 0.0), "foot_l": (-0.28, 0.0), "sword_pos": (0.16, -0.18, 0.86), "sword_pitch": -0.78, "sword_roll": 0.12, "vel_x": 0.2, "vel_z": 0.0},
    ]
    anims["hurt"] = {"fps": 15, "loop": False, "poses": hurt}

    # ------------------------------------------------------------------
    # 18. DEATH (10f @ 12fps): Solemn drop to one knee planting greatsword, then collapse!
    # ------------------------------------------------------------------
    death = [
        {"pelvis_x": -0.14, "pelvis_z": 0.82, "pelvis_pitch": -0.28, "pelvis_yaw": -0.32, "spine_pitch": -0.14, "chest_yaw": -0.24, "head_pitch": -0.26,
         "foot_r": (0.22, 0.0), "foot_l": (-0.36, 0.0), "sword_pos": (0.10, -0.20, 0.86), "sword_pitch": -1.10, "sword_roll": 0.16, "vel_x": -4.0, "vel_z": 0.0},
        {"pelvis_x": -0.08, "pelvis_z": 0.64, "pelvis_pitch": 0.18, "pelvis_yaw": -0.20, "spine_pitch": 0.26, "chest_yaw": 0.05, "head_pitch": 0.22,
         "foot_r": (0.30, 0.0), "foot_l": (-0.36, 0.0), "sword_pos": (0.32, -0.16, 1.38), "sword_pitch": 3.04, "sword_roll": 0.06, "vel_x": -1.0, "vel_z": -2.5},
        {"pelvis_x": -0.06, "pelvis_z": 0.50, "pelvis_pitch": 0.34, "pelvis_yaw": -0.16, "spine_pitch": 0.36, "chest_yaw": 0.08, "head_pitch": 0.42,
         "foot_r": (0.32, 0.0), "foot_l": (-0.42, 0.0), "sword_pos": (0.34, -0.14, 1.32), "sword_pitch": 3.08, "sword_roll": 0.04, "vel_x": 0.0, "vel_z": -2.0},
        {"pelvis_x": -0.08, "pelvis_z": 0.46, "pelvis_pitch": 0.42, "pelvis_yaw": -0.14, "spine_pitch": 0.42, "chest_yaw": 0.08, "head_pitch": 0.54,
         "foot_r": (0.32, 0.0), "foot_l": (-0.44, 0.0), "sword_pos": (0.34, -0.14, 1.30), "sword_pitch": 3.10, "sword_roll": 0.04, "vel_x": 0.0, "vel_z": -0.5},
        {"pelvis_x": -0.16, "pelvis_z": 0.42, "pelvis_pitch": 0.62, "pelvis_yaw": -0.20, "spine_pitch": 0.38, "chest_yaw": 0.14, "head_pitch": 0.48,
         "foot_r": (0.28, 0.0), "foot_l": (-0.48, 0.0), "sword_pos": (0.28, -0.18, 0.96), "sword_pitch": 2.48, "sword_roll": 0.10, "vel_x": 1.2, "vel_z": -2.2},
        {"pelvis_x": -0.22, "pelvis_z": 0.32, "pelvis_pitch": 0.95, "pelvis_yaw": -0.26, "spine_pitch": 0.32, "chest_yaw": 0.18, "head_pitch": 0.32,
         "foot_r": (0.16, 0.0), "foot_l": (-0.54, 0.0), "sword_pos": (0.24, -0.22, 0.52), "sword_pitch": 1.98, "sword_roll": 0.14, "vel_x": 2.0, "vel_z": -3.5},
        {"pelvis_x": -0.24, "pelvis_z": 0.22, "pelvis_pitch": 1.28, "pelvis_yaw": -0.28, "spine_pitch": 0.20, "chest_yaw": 0.16, "head_pitch": 0.12,
         "foot_r": (0.04, 0.0), "foot_l": (-0.60, 0.0), "sword_pos": (0.24, -0.22, 0.22), "sword_pitch": 1.66, "sword_roll": 0.16, "vel_x": 1.5, "vel_z": -4.0},
        {"pelvis_x": -0.26, "pelvis_z": 0.16, "pelvis_pitch": 1.44, "pelvis_yaw": -0.30, "spine_pitch": 0.12, "chest_yaw": 0.14, "head_pitch": 0.05,
         "foot_r": (-0.04, 0.0), "foot_l": (-0.64, 0.0), "sword_pos": (0.26, -0.22, 0.12), "sword_pitch": 1.58, "sword_roll": 0.16, "vel_x": 0.5, "vel_z": -1.5},
        {"pelvis_x": -0.26, "pelvis_z": 0.15, "pelvis_pitch": 1.48, "pelvis_yaw": -0.30, "spine_pitch": 0.10, "chest_yaw": 0.12, "head_pitch": 0.04,
         "foot_r": (-0.06, 0.0), "foot_l": (-0.64, 0.0), "sword_pos": (0.26, -0.22, 0.11), "sword_pitch": 1.57, "sword_roll": 0.16, "vel_x": 0.1, "vel_z": 0.0},
        {"pelvis_x": -0.26, "pelvis_z": 0.15, "pelvis_pitch": 1.48, "pelvis_yaw": -0.30, "spine_pitch": 0.10, "chest_yaw": 0.12, "head_pitch": 0.04,
         "foot_r": (-0.06, 0.0), "foot_l": (-0.64, 0.0), "sword_pos": (0.26, -0.22, 0.11), "sword_pitch": 1.57, "sword_roll": 0.16, "vel_x": 0.1, "vel_z": 0.0},
    ]
    anims["death"] = {"fps": 12, "loop": False, "poses": death}

    return anims


def simulate_cloak_chain(poses, loop=False):
    """Compute genuine delayed spring-wave trailing angles for the 4-bone crimson cloak chain!"""
    n = len(poses)
    # Run 2 full cycles for loops so frame 0 wraps seamlessly from frame N-1!
    total_steps = n * 2 if loop else n
    ang = [0.22, 0.12, 0.08, 0.06]
    vel = [0.0, 0.0, 0.0, 0.0]
    results = []
    for step in range(total_steps):
        p = poses[step % n]
        vx = p.get("vel_x", 0.3)
        vz = p.get("vel_z", 0.0)
        pitch = p.get("pelvis_pitch", 0.0) + p.get("spine_pitch", 0.0)
        # Positive rot_y swings the downward-hanging cloak backward (-X)!
        # Wait: let's verify! R_y(+theta) * (0,0,-1) = (-sin(th), 0, -cos(th)) -> swings toward -X (trailing behind)!
        target0 = max(-0.55, min(1.38, 0.22 + vx * 0.115 - vz * 0.095 - pitch * 0.42))
        targets = [
            target0,
            max(-0.35, min(0.55, 0.08 + vx * 0.045 - vz * 0.04 + math.sin(step * 0.9) * 0.06)),
            max(-0.35, min(0.55, 0.06 + vx * 0.035 - vz * 0.03 + math.sin(step * 0.9 - 1.1) * 0.08)),
            max(-0.35, min(0.55, 0.04 + vx * 0.030 - vz * 0.02 + math.sin(step * 0.9 - 2.2) * 0.10)),
        ]
        # Damped wave propagation (each child bone lags slightly behind its parent!)
        for k in range(4):
            stiff = 0.56 - k * 0.08
            damp = 0.42
            acc = (targets[k] - ang[k]) * stiff
            vel[k] = vel[k] * damp + acc
            ang[k] += vel[k]
        if (not loop) or step >= n:
            results.append(list(ang))
    return results


# ==============================================================================
# MULTI-PASS PIXEL-ART RENDERER (ALBEDO + NORMAL + MATERIAL/BLADE_MASK)
# ==============================================================================

def setup_pixel_render_scene():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = FRAME_W
    scene.render.resolution_y = FRAME_H
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filter_size = 0.01  # ZERO anti-aliasing -> crisp 1px pixel-art edges!
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 1
    if hasattr(scene.eevee, "use_taa_reprojection"):
        scene.eevee.use_taa_reprojection = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Orthographic camera from -Y looking slightly 3/4 (+10 deg yaw) toward +Y
    cam_data = bpy.data.cameras.new("PixelSpriteCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ORTHO_W  # Wide sensor: ortho_scale applies to max(W,H) -> width=4.0m, height=3.2m!
    cam_data.clip_start = 0.1
    cam_data.clip_end = 50.0
    cam_obj = bpy.data.objects.new("PixelSpriteCam", cam_data)
    scene.collection.objects.link(cam_obj)
    # Slight 9-degree heroic 3/4 side view so heavy pauldron, chest straps, and greatsword bevels pop!
    yaw = math.radians(9.0)
    dist = 8.0
    cam_pos = Vector((math.sin(yaw) * dist, -math.cos(yaw) * dist, CAM_CENTER_Y))
    target = Vector((0.0, 0.0, CAM_CENTER_Y))
    cam_obj.location = cam_pos
    cam_obj.rotation_euler = (target - cam_pos).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    return cam_obj


def configure_pass_materials(mats, mode, cam_obj):
    """Switch all character materials cleanly between 'albedo', 'normal', and 'material' AOV passes!"""
    cam_inv_rot = cam_obj.matrix_world.to_3x3().inverted()
    for mat in mats.values():
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        emis = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])

        if mode == "albedo":
            # Painterly unlit albedo + subtle top-down ambient-occlusion shading + crisp specular hint on metal!
            # (Direct 3D lighting comes in real time from Godot Forward+ via our Normal Map!)
            base = mat["cd_albedo"]
            metal = mat["cd_metal"]
            geom = nt.nodes.new("ShaderNodeNewGeometry")
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 8
            ao.inputs["Distance"].default_value = 0.35
            ao.inputs["Color"].default_value = (base[0], base[1], base[2], 1.0)

            # Subtle vertical form shading (top slightly brighter, undersides slightly cooler-darker for pixel readability!)
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geom.outputs["Normal"], sep.inputs["Vector"])
            map_r = nt.nodes.new("ShaderNodeMapRange")
            map_r.inputs["From Min"].default_value = -1.0
            map_r.inputs["From Max"].default_value = 1.0
            map_r.inputs["To Min"].default_value = 0.72
            map_r.inputs["To Max"].default_value = 1.18 if metal > 0.5 else 1.10
            nt.links.new(sep.outputs["Z"], map_r.inputs["Value"])

            mix_ao = nt.nodes.new("ShaderNodeMix")
            mix_ao.data_type = "RGBA"
            mix_ao.blend_type = "MULTIPLY"
            mix_ao.inputs["Factor"].default_value = 1.0
            nt.links.new(ao.outputs["Color"], mix_ao.inputs[6])
            nt.links.new(map_r.outputs["Result"], mix_ao.inputs[7])
            nt.links.new(mix_ao.outputs[2], emis.inputs["Color"])

        elif mode == "normal":
            # Exact Camera-Space Normal -> Tangent-Space RGB for Godot Sprite3D!
            geom = nt.nodes.new("ShaderNodeNewGeometry")
            vtx = nt.nodes.new("ShaderNodeVectorTransform")
            vtx.vector_type = "NORMAL"
            vtx.convert_from = "WORLD"
            vtx.convert_to = "CAMERA"
            nt.links.new(geom.outputs["Normal"], vtx.inputs["Vector"])

            # In Blender Camera space: +X right, +Y up, +Z toward camera -> Godot OpenGL Normal Map expects (+X right, -Y up or +Y up; Godot Sprite3D tangent +X right, +Y down -> invert Y? Let's verify: Godot standard normal map +G = downward in UV = +Y up in screen? Standard OpenGL normal map has +G = UP! Let's keep (nx*0.5+0.5, ny*0.5+0.5, nz*0.5+0.5)!)
            vmul = nt.nodes.new("ShaderNodeVectorMath")
            vmul.operation = "SCALE"
            vmul.inputs["Scale"].default_value = 0.5
            nt.links.new(vtx.outputs["Vector"], vmul.inputs[0])

            vadd = nt.nodes.new("ShaderNodeVectorMath")
            vadd.operation = "ADD"
            vadd.inputs[1].default_value = (0.5, 0.5, 0.5)
            nt.links.new(vmul.outputs["Vector"], vadd.inputs[0])
            nt.links.new(vadd.outputs["Vector"], emis.inputs["Color"])

        elif mode == "material":
            # Pack R=roughness, G=metallic, B=blade_mask, and blade_len in UV.y!
            rough = mat["cd_rough"]
            metal = mat["cd_metal"]
            blade = mat["cd_blade"]
            if blade > 0.5:
                uv_n = nt.nodes.new("ShaderNodeUVMap")
                sep = nt.nodes.new("ShaderNodeSeparateXYZ")
                nt.links.new(uv_n.outputs["UV"], sep.inputs["Vector"])
                # We pack blade_len into a 4th render or pack cleanly:
                # Wait: PNG RGB stores R=rough, G=metal, B=blade_mask (or encoded blade_len in B: 0.5..1.0 = blade length 0..1!)
                # GENIUS! If B = 0.0 on body, and B = 0.52 + 0.48 * blade_len on blade, we preserve crisp silhouette Alpha AND full blade_len in 3 passes!
                # Even better: we pass exact blade_len into Alpha during post-pack? No, keeping RGB clean AND packing A=blade_len into material PNG directly!
                comb = nt.nodes.new("ShaderNodeCombineColor")
                comb.inputs["Red"].default_value = rough
                comb.inputs["Green"].default_value = metal
                # Put blade_len (0.50..1.00) into Blue channel, then unpack into (B=1.0, A=blade_len) in numpy!
                map_b = nt.nodes.new("ShaderNodeMapRange")
                map_b.inputs["From Min"].default_value = 0.0
                map_b.inputs["From Max"].default_value = 1.0
                map_b.inputs["To Min"].default_value = 0.52
                map_b.inputs["To Max"].default_value = 1.00
                nt.links.new(sep.outputs["Y"], map_b.inputs["Value"])
                nt.links.new(map_b.outputs["Result"], comb.inputs["Blue"])
                nt.links.new(comb.outputs["Color"], emis.inputs["Color"])
            else:
                emis.inputs["Color"].default_value = (rough, metal, 0.0, 1.0)


def render_frame_rgba(tmp_path):
    bpy.context.scene.render.filepath = tmp_path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp_path, check_existing=False)
    w, h = img.size
    arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
    bpy.data.images.remove(img)
    # Blender pixels are bottom-to-top -> flip vertically for standard top-down PNG!
    return np.flipud(arr)


def postprocess_pixel_frame(alb_f, nrm_f, mat_f, smear_spec=None):
    """Crisp pixel-art finish:
    1) Hard alpha threshold (zero fuzzy anti-aliased fringe)
    2) Subtle palette step quantization for authentic pixel craft
    3) Hand-crafted 1px dark violet-charcoal silhouette outline (never thick black cartoon border!)
    4) Optional restrained pixel-art blade motion smear arc on peak greatsword swing frames!
    """
    h, w, _ = alb_f.shape
    alpha = (alb_f[..., 3] > 0.45)

    # Quantize RGB gently (18 levels) for refined HD-2D pixel-art shading
    alb_rgb = np.clip(np.round(alb_f[..., :3] * 18.0) / 18.0, 0.0, 1.0)
    nrm_rgb = np.clip(nrm_f[..., :3], 0.0, 1.0)

    # Unpack material pass: if B > 0.48 -> blade_mask=1.0 and blade_len=(B-0.52)/0.48!
    mat_r = np.clip(mat_f[..., 0], 0.0, 1.0)
    mat_g = np.clip(mat_f[..., 1], 0.0, 1.0)
    raw_b = mat_f[..., 2]
    is_blade = raw_b > 0.48
    mat_b = np.where(is_blade, 1.0, 0.0)
    mat_a = np.where(is_blade, np.clip((raw_b - 0.52) / 0.48, 0.0, 1.0), 0.0)

    # Add crisp 1px dark-tinted silhouette outline (only on exterior 4-neighbors!)
    padded = np.pad(alpha, 1, mode="constant", constant_values=False)
    neighbor = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
    outline = neighbor & (~alpha)

    out_alb = np.zeros((h, w, 4), dtype=np.float32)
    out_alb[alpha, :3] = alb_rgb[alpha]
    out_alb[alpha, 3] = 1.0
    # Dark cool-slate outline tint (blends harmoniously into Gothic cathedral shadows!)
    out_alb[outline, :3] = np.array([0.07, 0.06, 0.095], dtype=np.float32)
    out_alb[outline, 3] = 1.0

    out_nrm = np.zeros((h, w, 4), dtype=np.float32)
    out_nrm[..., :3] = np.array([0.5, 0.5, 1.0], dtype=np.float32)
    out_nrm[alpha, :3] = nrm_rgb[alpha]
    out_nrm[alpha | outline, 3] = 1.0

    out_mat = np.zeros((h, w, 4), dtype=np.float32)
    out_mat[alpha, 0] = mat_r[alpha]
    out_mat[alpha, 1] = mat_g[alpha]
    out_mat[alpha, 2] = mat_b[alpha]
    out_mat[alpha, 3] = mat_a[alpha]
    out_mat[outline, 0] = 0.85
    out_mat[outline, 1] = 0.0

    # Restrained brushed-steel pixel motion streak ONLY along trailing edge of peak swing (subtle, realistic!)
    if smear_spec is not None:
        px_c = (smear_spec["pivot"][0] / ORTHO_W + 0.5) * w
        py_c = (1.0 - (smear_spec["pivot"][1] - (CAM_CENTER_Y - ORTHO_H * 0.5)) / ORTHO_H) * h
        r_in_px = (smear_spec["r_in"] / ORTHO_H) * h
        r_out_px = (smear_spec["r_out"] / ORTHO_H) * h
        ang0, ang1 = smear_spec["ang0"], smear_spec["ang1"]

        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dx = xx - px_c
        dy = -(yy - py_c)
        rr = np.sqrt(dx * dx + dy * dy)
        aa = np.arctan2(dy, dx)
        in_arc = (rr >= r_in_px) & (rr <= r_out_px) & (aa >= ang0) & (aa <= ang1) & (~(alpha | outline))
        if in_arc.any():
            t_ang = np.clip((aa - ang0) / max(1e-4, ang1 - ang0), 0.0, 1.0)
            t_rad = np.clip((rr - r_in_px) / max(1e-4, r_out_px - r_in_px), 0.0, 1.0)
            # Slender crisp trailing glint ribbon (only outer 24% radius, dithered fade!)
            dither = ((xx.astype(np.int32) + yy.astype(np.int32)) % 2 == 0)
            crescent = (t_rad > (1.0 - np.sin(t_ang * math.pi) * 0.24)) & ((t_rad > 0.88) | dither)
            smear_m = in_arc & crescent
            out_alb[smear_m, :3] = np.array([0.68, 0.68, 0.78], dtype=np.float32)
            out_alb[smear_m, 3] = 1.0
            out_nrm[smear_m, :3] = np.array([0.5, 0.62, 0.94], dtype=np.float32)
            out_nrm[smear_m, 3] = 1.0
            out_mat[smear_m, 0] = 0.25
            out_mat[smear_m, 1] = 0.85
            out_mat[smear_m, 2] = 1.0
            out_mat[smear_m, 3] = np.clip(t_rad, 0.55, 1.0)[smear_m]

    return out_alb, out_nrm, out_mat


def save_np_png(arr_f, out_path):
    """Save float32 RGBA (H,W,4) [0..1] top-down array cleanly via Blender Image API."""
    h, w, _ = arr_f.shape
    flipped = np.flipud(np.clip(arr_f, 0.0, 1.0)).astype(np.float32)
    img = bpy.data.images.new("_tmp_save", width=w, height=h, alpha=True)
    img.pixels.foreach_set(flipped.ravel())
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    print(f"[hero] wrote {out_path} ({w}x{h})")


def main():
    rig, mats = build_hero_rig()
    anims = build_all_hero_animations()

    # Apply neutral idle pose first & export clean rigged 3D hero .blend and .glb!
    idle_cloaks = simulate_cloak_chain(anims["idle"]["poses"], loop=True)
    apply_pose(rig, anims["idle"]["poses"][0], idle_cloaks[0])

    # Bake full keyframe timeline into hero_executioner.blend AND record exact frame index per (row, fi)!
    frame_cursor = 1
    frame_map = {}
    for row_idx, aname in enumerate(anims.keys()):
        ainfo = anims[aname]
        cloaks = simulate_cloak_chain(ainfo["poses"], loop=ainfo["loop"])
        for fi, pose in enumerate(ainfo["poses"]):
            bpy.context.scene.frame_set(frame_cursor)
            apply_pose(rig, pose, cloaks[fi])
            for j in rig.values():
                j.keyframe_insert(data_path="location", frame=frame_cursor)
                j.keyframe_insert(data_path="rotation_euler", frame=frame_cursor)
            frame_map[(row_idx, fi)] = frame_cursor
            frame_cursor += 1
    bpy.context.scene.frame_end = frame_cursor - 1
    bpy.context.scene.frame_set(1)

    blend_path = os.path.join(bk.MODELS_BLEND_DIR, "hero_executioner.blend")
    glb_path = os.path.join(bk.GLB_OUT_DIR, "hero_executioner.glb")
    bk.save_and_export(blend_path, glb_path)

    # Studio 3D EEVEE hero beauty shot before switching to pixel sprite passes!
    bk.render_asset_preview("06_hero_3d_model_preview.png", (1.6, 1.15, 3.2), (0.0, 0.98, 0.0), width=768, height=768, lens=50.0)

    # --- RENDER MULTI-PASS PIXEL SPRITE SHEETS (stepping actual baked Blender timeline frames!) ---
    cam_obj = setup_pixel_render_scene()
    anim_names = list(anims.keys())
    max_cols = max(len(a["poses"]) for a in anims.values())
    n_rows = len(anim_names)

    sheet_alb = np.zeros((n_rows * FRAME_H, max_cols * FRAME_W, 4), dtype=np.float32)
    sheet_nrm = np.zeros((n_rows * FRAME_H, max_cols * FRAME_W, 4), dtype=np.float32)
    sheet_mat = np.zeros((n_rows * FRAME_H, max_cols * FRAME_W, 4), dtype=np.float32)

    os.makedirs(SPRITE_OUT_DIR, exist_ok=True)
    tmp_png = os.path.join(SPRITE_OUT_DIR, "_tmp_frame.png")

    raw_passes = {"albedo": {}, "normal": {}, "material": {}}
    for mode in ("albedo", "normal", "material"):
        configure_pass_materials(mats, mode, cam_obj)
        for row_idx, aname in enumerate(anim_names):
            ainfo = anims[aname]
            for fi in range(len(ainfo["poses"])):
                bpy.context.scene.frame_set(frame_map[(row_idx, fi)])
                raw_passes[mode][(row_idx, fi)] = render_frame_rgba(tmp_png)
        print(f"[hero] finished Blender pass: {mode}")

    if os.path.exists(tmp_png):
        os.remove(tmp_png)

    # Composite pixel-crisp sprite sheets!
    meta_anims = {}
    for row_idx, aname in enumerate(anim_names):
        ainfo = anims[aname]
        smears = ainfo.get("smear_frames", {})
        for fi in range(len(ainfo["poses"])):
            alb, nrm, mat = postprocess_pixel_frame(
                raw_passes["albedo"][(row_idx, fi)],
                raw_passes["normal"][(row_idx, fi)],
                raw_passes["material"][(row_idx, fi)],
                smear_spec=smears.get(fi),
            )
            y0, y1 = row_idx * FRAME_H, (row_idx + 1) * FRAME_H
            x0, x1 = fi * FRAME_W, (fi + 1) * FRAME_W
            sheet_alb[y0:y1, x0:x1] = alb
            sheet_nrm[y0:y1, x0:x1] = nrm
            sheet_mat[y0:y1, x0:x1] = mat

        meta_anims[aname] = {
            "row": row_idx,
            "frames": len(ainfo["poses"]),
            "fps": ainfo["fps"],
            "loop": ainfo["loop"],
        }

    save_np_png(sheet_alb, os.path.join(SPRITE_OUT_DIR, "hero_albedo.png"))
    save_np_png(sheet_nrm, os.path.join(SPRITE_OUT_DIR, "hero_normal.png"))
    save_np_png(sheet_mat, os.path.join(SPRITE_OUT_DIR, "hero_material.png"))

    meta = {
        "frame_width": FRAME_W,
        "frame_height": FRAME_H,
        "cols": max_cols,
        "rows": n_rows,
        "pixel_size": ORTHO_H / float(FRAME_H),  # 0.025m/px (exact 1:1 world scale!)
        "foot_baseline_y": FOOT_BASELINE_PX,
        "albedo_sheet": "hero_albedo.png",
        "normal_sheet": "hero_normal.png",
        "material_sheet": "hero_material.png",
        "animations": meta_anims,
    }
    with open(os.path.join(SPRITE_OUT_DIR, "animations.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[hero] ALL {n_rows} ANIMATIONS ({sum(len(a['poses']) for a in anims.values())} FRAMES) RENDERED!")


if __name__ == "__main__":
    main()
