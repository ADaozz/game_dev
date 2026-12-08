"""Build the high-craft rigged 3D Boss ('门之代行者' / Servant of the Gate), author 10
complete solemn liturgical animations (idle, glide, sweep, judgment slam, astral thrust,
rift cast, phase ascension, stagger, hurt, death), save .blend/.glb, and render multi-pass
HD-2D pixel-art sprite sheets (Albedo + Normal + Material/EmissiveMask)!

Outputs:
    blender/models/boss_hierarch.blend
    godot/assets/models/boss_hierarch.glb
    godot/assets/sprites/boss/boss_albedo.png
    godot/assets/sprites/boss/boss_normal.png
    godot/assets/sprites/boss/boss_material.png
    godot/assets/sprites/boss/animations.json

Usage:
    blender --background --factory-startup --python blender/scripts/rig_and_render_boss.py
"""
import json
import math
import os
import sys
import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_kit as bk

SPRITE_OUT_DIR = os.path.join(bk.ROOT, "godot", "assets", "sprites", "boss")
FRAME_W = 192
FRAME_H = 160
ORTHO_H = 4.00  # 40 px/m (exact same pixel density as Hero! Roomy for 3.1m towering scepter!)
ORTHO_W = ORTHO_H * (FRAME_W / float(FRAME_H))  # 4.80m horizontal span
CAM_CENTER_Y = 1.68
FOOT_BASELINE_PX = int(round((1.0 - (0.0 - (CAM_CENTER_Y - ORTHO_H * 0.5)) / ORTHO_H) * FRAME_H))

L_UPPER_ARM = 0.44
L_FOREARM = 0.42

# Palette matching design/assets/boss_detail.png!
PALETTE = {
    "ivory_veil":  ((0.84, 0.80, 0.72, 1.0), 0.82, 0.00, 0.0),
    "ivory_shade": ((0.64, 0.60, 0.55, 1.0), 0.86, 0.00, 0.0),
    "crimson_in":  ((0.40, 0.09, 0.17, 1.0), 0.85, 0.00, 0.0),
    "void_cloth":  ((0.13, 0.10, 0.20, 1.0), 0.88, 0.00, 0.0),
    "antique_gold":((0.76, 0.60, 0.30, 1.0), 0.30, 0.88, 0.0),
    "gold_glow":   ((0.92, 0.74, 0.38, 1.0), 0.25, 0.85, 1.0),  # emissive_mask = 1.0!
    "cosmic_orb":  ((0.44, 0.22, 0.78, 1.0), 0.18, 0.35, 1.0),  # emissive_mask = 1.0!
    "pale_hand":   ((0.74, 0.70, 0.68, 1.0), 0.65, 0.00, 0.0),
}


def make_mat(name, rgba, rough, metal, emis_mask=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    mat["cd_albedo"] = list(rgba[:3])
    mat["cd_rough"] = float(rough)
    mat["cd_metal"] = float(metal)
    mat["cd_emis"] = float(emis_mask)
    return mat


def finish_part(name, bm, mat, parent=None, loc=(0, 0, 0), smooth_ang=52.0):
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


def bm_draped_cone(bm, height, r_top_x, r_top_y, r_bot_x, r_bot_y, pleats=6, pleat_amp=0.045, segs=18, rows=8, z_start=0.0, tatter=False):
    """Sculpted pleated ecclesiastical vestment cone with vertical drapery folds & optional tattered hem."""
    rings = []
    for j in range(rows):
        vf = j / float(rows - 1)
        rx = r_top_x * (1 - vf) + r_bot_x * vf
        ry = r_top_y * (1 - vf) + r_bot_y * vf
        z = z_start - vf * height
        ring = []
        for s in range(segs):
            a = (s / float(segs)) * math.pi * 2.0
            fold = math.sin(a * pleats) * pleat_amp * (0.2 + 0.8 * vf)
            dz = -0.10 * (s % 2) if (tatter and j == rows - 1) else 0.0
            x = math.cos(a) * (rx + fold)
            y = math.sin(a) * (ry + fold)
            ring.append(bm.verts.new((x, y, z + dz)))
        rings.append(ring)
    for j in range(rows - 1):
        r0, r1 = rings[j], rings[j + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def bm_limb(bm, length, r1, r2, segs=10, rows=5, axis="-Z", offset=(0, 0, 0)):
    rings = []
    for i in range(rows):
        t = i / float(rows - 1)
        r = r1 * (1 - t) + r2 * t
        d = t * length
        ring = []
        for s in range(segs):
            a = (s / float(segs)) * math.pi * 2.0
            if axis == "-Z":
                pt = (math.cos(a) * r + offset[0], math.sin(a) * r + offset[1], -d + offset[2])
            else:
                pt = (math.cos(a) * r + offset[0], math.sin(a) * r + offset[1], d + offset[2])
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for i in range(rows - 1):
        r0, r1_r = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new([r0[s], r0[sn], r1_r[sn], r1_r[s]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def build_boss_rig():
    """Tall, slender, haunting Veiled Hierarch ('门之代行者'). Faces +X, camera at -Y looking +Y."""
    bk.reset_scene()
    mats = {k: make_mat(f"Mat_Boss_{k}", *v) for k, v in PALETTE.items()}

    def jnt(name, parent=None, loc=(0, 0, 0)):
        e = bpy.data.objects.new(name, None)
        e.empty_display_size = 0.08
        bpy.context.collection.objects.link(e)
        e.location = loc
        if parent:
            e.parent = parent
        return e

    rig = {}
    rig["Root"] = jnt("Boss_Root", None, (0, 0, 0))
    rig["Pelvis"] = jnt("Pelvis", rig["Root"], (0, 0, 1.38))
    rig["Spine"] = jnt("Spine", rig["Pelvis"], (0, 0, 0.24))
    rig["Chest"] = jnt("Chest", rig["Spine"], (0, 0, 0.34))
    rig["Head"] = jnt("Head", rig["Chest"], (0.02, 0, 0.32))

    # Multi-bone flowing skirt vestments + outer ivory veil trail!
    rig["Skirt_Mid"] = jnt("Skirt_Mid", rig["Pelvis"], (0.0, 0.0, 0.0))
    rig["Skirt_Train"] = jnt("Skirt_Train", rig["Pelvis"], (-0.18, 0.0, -0.04))
    rig["Veil_0"] = jnt("Veil_0", rig["Head"], (-0.08, 0.0, 0.16))
    rig["Veil_1"] = jnt("Veil_1", rig["Veil_0"], (0.0, 0.0, -0.52))
    rig["Veil_2"] = jnt("Veil_2", rig["Veil_1"], (0.0, 0.0, -0.56))

    # Slender liturgical arms (Right = near camera -Y holding Armillary Scepter, Left = far +Y casting benediction!)
    rig["Shoulder_R"] = jnt("Shoulder_R", rig["Chest"], (0.0, -0.24, 0.20))
    rig["Elbow_R"] = jnt("Elbow_R", rig["Shoulder_R"], (0, 0, -L_UPPER_ARM))
    rig["Hand_R"] = jnt("Hand_R", rig["Elbow_R"], (0, 0, -L_FOREARM))

    rig["Shoulder_L"] = jnt("Shoulder_L", rig["Chest"], (0.0, 0.24, 0.20))
    rig["Elbow_L"] = jnt("Elbow_L", rig["Shoulder_L"], (0, 0, -L_UPPER_ARM))
    rig["Hand_L"] = jnt("Hand_L", rig["Elbow_L"], (0, 0, -L_FOREARM))

    # Independent Towering Armillary Scepter
    rig["Scepter"] = jnt("Scepter_Root", rig["Root"], (0.45, -0.22, 1.45))

    # --- SCULPTED LITURGICAL ROBES & SILHOUETTE ---

    # 1. Inner Crimson-Gold Cassock & Void Under-Robe (reaches down to flagstones!)
    bm = bmesh.new()
    bm_draped_cone(bm, 1.38, 0.16, 0.18, 0.44, 0.46, pleats=7, pleat_amp=0.04, segs=18, rows=9, z_start=0.08)
    finish_part("Boss_CrimsonCassock", bm, mats["crimson_in"], rig["Skirt_Mid"])

    # Ornate Golden Vertical Cross-Stole hanging down front of cassock!
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.28, 0.0, -0.62)) @ Matrix.Rotation(math.radians(-11), 4, "Y") @ Matrix.Diagonal((0.035, 0.13, 1.24, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.24, 0.0, -0.35)) @ Matrix.Diagonal((0.04, 0.26, 0.045, 1.0)))
    finish_part("Boss_GoldStole", bm, mats["antique_gold"], rig["Skirt_Mid"])

    # Sweeping Outer Ivory-and-Crimson Rear Vestment Train (trails dramatically!)
    bm = bmesh.new()
    bm_draped_cone(bm, 1.34, 0.18, 0.26, 0.56, 0.52, pleats=6, pleat_amp=0.055, segs=16, rows=8, z_start=0.14, tatter=True)
    finish_part("Boss_OuterIvoryTrain", bm, mats["ivory_shade"], rig["Skirt_Train"])

    # 2. Seamless Slender Torso Cassock (deep overlap into pelvis skirt — ZERO waist gap!) + Tiered Ivory Mantle!
    bm = bmesh.new()
    bm_draped_cone(bm, 0.96, 0.145, 0.175, 0.21, 0.23, pleats=6, pleat_amp=0.02, segs=16, rows=8, z_start=0.58)
    finish_part("Boss_UpperCassock", bm, mats["crimson_in"], rig["Spine"])

    # Golden braided ecclesiastical waist cincture sash!
    bm = bmesh.new()
    bm_draped_cone(bm, 0.14, 0.195, 0.22, 0.215, 0.24, pleats=6, pleat_amp=0.015, segs=16, rows=4, z_start=0.14)
    finish_part("Boss_WaistGoldSash", bm, mats["antique_gold"], rig["Pelvis"])

    # Tiered Ivory Ceremonial Mantle / Capelet draping organically across shoulders & upper waist
    bm = bmesh.new()
    bm_draped_cone(bm, 0.64, 0.145, 0.175, 0.36, 0.44, pleats=10, pleat_amp=0.042, segs=20, rows=8, z_start=0.28, tatter=True)
    finish_part("Boss_IvoryMantle", bm, mats["ivory_veil"], rig["Chest"], smooth_ang=65.0)

    bm = bmesh.new()
    bm_draped_cone(bm, 0.12, 0.155, 0.185, 0.22, 0.26, pleats=8, pleat_amp=0.018, segs=16, rows=4, z_start=0.29)
    finish_part("Boss_MantleGoldCollar", bm, mats["antique_gold"], rig["Chest"])

    # 3. Veiled Faceless Head + Draped Soft Ivory Head-Veil + Embroidered Vertical Lace Band + Golden Halo Crown!
    bm = bmesh.new()
    bm_draped_cone(bm, 0.48, 0.082, 0.082, 0.185, 0.195, pleats=8, pleat_amp=0.022, segs=18, rows=9, z_start=0.31)
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.106, matrix=Matrix.Translation((0.0, 0.0, 0.28)) @ Matrix.Diagonal((0.96, 0.92, 1.24, 1.0)))
    finish_part("Boss_VeiledHead", bm, mats["ivory_veil"], rig["Head"], smooth_ang=65.0)

    # Delicate vertical gold embroidery seam down center of face veil (matching boss_detail.png!)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.12, 0.0, 0.08)) @ Matrix.Rotation(math.radians(-11), 4, "Y") @ Matrix.Diagonal((0.02, 0.032, 0.42, 1.0)))
    finish_part("Boss_VeilGoldTrim", bm, mats["antique_gold"], rig["Head"])

    # Spiked Golden Sunburst Halo Crown behind veiled head (iconic boss_detail.png silhouette!)
    bm = bmesh.new()
    # Outer & inner halo rings in Y-Z plane? Wait: facing +X in side view, halo sits tilted slightly so its radiant spikes read clearly in profile AND 3/4!
    halo_mat = Matrix.Translation((-0.06, 0.0, 0.28)) @ Matrix.Rotation(math.radians(38), 4, "Z") @ Matrix.Rotation(math.pi * 0.5, 4, "X")
    # Build torus ring + 12 radiant golden crown spikes
    segs = 28
    rad = 0.28
    tube = 0.018
    rings = []
    for i in range(segs):
        a = (i / float(segs)) * math.pi * 2.0
        c = Vector((math.cos(a) * rad, math.sin(a) * rad, 0.0))
        rdir = Vector((math.cos(a), math.sin(a), 0.0))
        ring = [bm.verts.new(halo_mat @ (c + rdir * (math.cos(b) * tube) + Vector((0, 0, math.sin(b) * tube)))) for b in [j * math.pi * 0.5 for j in range(4)]]
        rings.append(ring)
    for i in range(segs):
        r0, r1 = rings[i], rings[(i + 1) % segs]
        for j in range(4):
            jn = (j + 1) % 4
            bm.faces.new([r0[j], r1[j], r1[jn], r0[jn]])
    for s in range(12):
        ang = (s / 12.0) * math.pi * 2.0
        sp_len = 0.24 if s % 2 == 0 else 0.14
        pos_l = Vector((math.cos(ang) * (rad + sp_len * 0.45), math.sin(ang) * (rad + sp_len * 0.45), 0.0))
        dir_l = Vector((math.cos(ang), math.sin(ang), 0.0))
        q = dir_l.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.020, radius2=0.003, depth=sp_len, matrix=halo_mat @ Matrix.Translation(pos_l) @ q)
    finish_part("Boss_GoldHaloCrown", bm, mats["gold_glow"], rig["Head"], smooth_ang=40.0)

    # 4. Smooth Curved Flowing Multi-Bone Ivory Veil Ribbons (organic arched cross-section, NOT flat slabs!)
    for idx, (w_top, w_bot, seg_l) in enumerate([(0.14, 0.24, 0.56), (0.22, 0.32, 0.60), (0.28, 0.38, 0.56)]):
        bm = bmesh.new()
        nx, ny = 10, 6
        vf_g, vb_g = [], []
        for j in range(ny + 1):
            vf = j / float(ny)
            w = w_top * (1 - vf) + w_bot * vf
            z = -vf * seg_l + 0.06  # Slight overlap between segments for seamless flowing veil!
            curve_back = -0.05 * math.sin(vf * math.pi)
            rf, rb = [], []
            for i in range(nx + 1):
                uf = i / float(nx)
                y = (uf - 0.5) * w * 2.0
                # Cupped semi-cylindrical cloth drape + soft sinusoidal vertical ripples!
                cup = -0.08 * ((uf - 0.5) * 2.0) ** 2
                pl = math.sin(uf * math.pi * 5.0) * 0.025 * (0.4 + 0.6 * vf) + cup + curve_back
                tat = -0.14 * ((i % 2) * 0.8 + (0.4 if i in (2, 8) else 0.0)) if (idx == 2 and j == ny) else 0.0
                rf.append(bm.verts.new((pl + 0.012, y, z + tat)))
                rb.append(bm.verts.new((pl - 0.012, y, z + tat)))
            vf_g.append(rf)
            vb_g.append(rb)
        for j in range(ny):
            for i in range(nx):
                bm.faces.new([vf_g[j][i], vf_g[j + 1][i], vf_g[j + 1][i + 1], vf_g[j][i + 1]])
                bm.faces.new([vb_g[j][i], vb_g[j][i + 1], vb_g[j + 1][i + 1], vb_g[j + 1][i]])
        finish_part(f"Boss_VeilTrail_{idx}", bm, mats["ivory_veil"] if idx < 2 else mats["ivory_shade"], rig[f"Veil_{idx}"], smooth_ang=70.0)

    # 5. Graceful Tapered Ceremonial Sleeves + Hanging Liturgical Cuff Drape + Slender Pale Hands!
    for side in ("R", "L"):
        bm = bmesh.new()
        bm_limb(bm, L_UPPER_ARM, 0.088, 0.078, segs=12, rows=5)
        finish_part(f"Boss_UpperSleeve_{side}", bm, mats["ivory_veil"], rig[f"Shoulder_{side}"], smooth_ang=65.0)

        # Fitted elegant tapered forearm sleeve + gold cuff band + crimson inner hanging drape!
        bm = bmesh.new()
        bm_limb(bm, L_FOREARM * 0.94, 0.076, 0.062, segs=12, rows=6)
        # Hanging graceful tapered gothic sleeve pennant draping behind elbow/wrist
        bm_draped_cone(bm, 0.34, 0.065, 0.045, 0.14, 0.05, pleats=4, pleat_amp=0.015, segs=10, rows=5, z_start=-0.10, tatter=True)
        finish_part(f"Boss_BellSleeve_{side}", bm, mats["ivory_veil"], rig[f"Elbow_{side}"], smooth_ang=65.0)

        bm = bmesh.new()
        bm_limb(bm, 0.06, 0.068, 0.068, segs=12, rows=2, offset=(0, 0, -L_FOREARM * 0.86))
        finish_part(f"Boss_CuffGold_{side}", bm, mats["antique_gold"], rig[f"Elbow_{side}"])

        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.048, matrix=Matrix.Translation((0.02, 0, -0.04)) @ Matrix.Diagonal((0.92, 0.65, 1.55, 1.0)))
        finish_part(f"Boss_Hand_{side}", bm, mats["pale_hand"], rig[f"Hand_{side}"], smooth_ang=65.0)

    # 6. TOWERING ANTIQUE-GOLD ARMILLARY SCEPTER (3.15m total length! Grip at Z=0, Head at Z=+1.55, Butt at Z=-1.45!)
    bm = bmesh.new()
    bm_limb(bm, 2.85, 0.024, 0.030, segs=10, rows=6, axis="+Z", offset=(0, 0, -1.42))
    # Decorative liturgical knops along staff
    for kz, kr in [(-1.42, 0.055), (-0.40, 0.052), (0.35, 0.058), (1.12, 0.068)]:
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=kr, matrix=Matrix.Translation((0, 0, kz)) @ Matrix.Diagonal((1.0, 1.0, 1.35, 1.0)))
    # Finial astrolabe cage rings crowning the scepter (Z = +1.48)
    for rot_e, rad_c in [((0, 0, 0), 0.28), ((0, math.radians(55), 0), 0.23), ((math.radians(90), 0, 0), 0.28)]:
        cm = Matrix.Translation((0, 0, 1.48)) @ Euler(rot_e, "XYZ").to_matrix().to_4x4() @ Matrix.Rotation(math.pi * 0.5, 4, "X")
        r_segs = 24
        rr_list = []
        for i in range(r_segs):
            a = (i / float(r_segs)) * math.pi * 2.0
            c = Vector((math.cos(a) * rad_c, math.sin(a) * rad_c, 0.0))
            rd = Vector((math.cos(a), math.sin(a), 0.0))
            rr_list.append([bm.verts.new(cm @ (c + rd * (math.cos(b) * 0.018) + Vector((0, 0, math.sin(b) * 0.018)))) for b in [j * math.pi * 0.5 for j in range(4)]])
        for i in range(r_segs):
            r0, r1 = rr_list[i], rr_list[(i + 1) % r_segs]
            for j in range(4):
                jn = (j + 1) % 4
                bm.faces.new([r0[j], r1[j], r1[jn], r0[jn]])
    # 8 Golden starburst spikes radiating from scepter astrolabe head!
    for s in range(8):
        ang = (s / 8.0) * math.pi * 2.0
        sp_l = 0.26 if s % 2 == 0 else 0.16
        pos_s = Vector((math.cos(ang) * (0.28 + sp_l * 0.45), 0.0, 1.48 + math.sin(ang) * (0.28 + sp_l * 0.45)))
        dir_s = Vector((math.cos(ang), 0.0, math.sin(ang)))
        q = dir_s.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.022, radius2=0.004, depth=sp_l, matrix=Matrix.Translation(pos_s) @ q)
    finish_part("Boss_ArmillaryScepter", bm, mats["antique_gold"], rig["Scepter"], smooth_ang=40.0)

    # Luminous Cosmic Void Orb cradled inside scepter head!
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.145, matrix=Matrix.Translation((0, 0, 1.48)))
    finish_part("Boss_ScepterCosmicOrb", bm, mats["cosmic_orb"], rig["Scepter"], smooth_ang=60.0)

    return rig, mats


def solve_arm_ik(origin_xz, target_xz, l1, l2):
    dx = target_xz[0] - origin_xz[0]
    dz = target_xz[1] - origin_xz[1]
    dist = max(abs(l1 - l2) + 0.01, min((l1 + l2) * 0.995, math.hypot(dx, dz)))
    base = math.atan2(dx, -dz)
    cos_a = max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2.0 * l1 * dist)))
    cos_b = max(-1.0, min(1.0, (l1 * l1 + l2 * l2 - dist * dist) / (2.0 * l1 * l2)))
    upper_fwd = base - math.acos(cos_a)
    lower_rel = math.pi - math.acos(cos_b)
    return -upper_fwd, -lower_rel


def apply_boss_pose(rig, p, veil_angs):
    px = p.get("px", 0.0)
    pz = p.get("pz", 1.38)
    pitch = p.get("pitch", 0.0)
    yaw = p.get("yaw", 0.0)
    sp = p.get("spine_pitch", 0.02)
    cy = p.get("chest_yaw", 0.0)
    hp = p.get("head_pitch", 0.0)

    rig["Pelvis"].location = (px, 0.0, pz)
    rig["Pelvis"].rotation_euler = Euler((0.0, pitch, yaw), "XYZ")
    rig["Spine"].rotation_euler = Euler((0.0, sp, cy * 0.4), "XYZ")
    rig["Chest"].rotation_euler = Euler((0.0, sp * 0.6, cy * 0.6), "XYZ")
    rig["Head"].rotation_euler = Euler((0.0, hp - pitch * 0.5, -cy * 0.5), "XYZ")

    # Flowing skirt vestments & multi-bone veil wave!
    rig["Skirt_Mid"].rotation_euler = Euler((0.0, -pitch * 0.65 + veil_angs[0] * 0.22, 0.0), "XYZ")
    rig["Skirt_Train"].rotation_euler = Euler((0.0, -pitch * 0.5 + 0.14 + veil_angs[0] * 0.55, 0.0), "XYZ")
    for k in range(3):
        rig[f"Veil_{k}"].rotation_euler = Euler((0.0, veil_angs[k], 0.0), "XYZ")

    # Scepter transform
    rig["Scepter"].location = p["scepter_pos"]
    rig["Scepter"].rotation_euler = Euler((p.get("scepter_roll", 0.0), p["scepter_pitch"], 0.0), "XYZ")
    bpy.context.view_layer.update()

    # Right hand locks cleanly onto scepter grip!
    grip_r = rig["Scepter"].matrix_world @ Vector((0.0, 0.0, 0.05))
    sh_r = rig["Shoulder_R"].matrix_world.translation
    r_sh, r_el = solve_arm_ik((sh_r.x, sh_r.z), (grip_r.x, grip_r.z), L_UPPER_ARM, L_FOREARM)
    tot_p = pitch + sp * 1.6
    rig["Shoulder_R"].rotation_euler = Euler((0.0, r_sh - tot_p, 0.0), "XYZ")
    rig["Elbow_R"].rotation_euler = Euler((0.0, r_el, 0.0), "XYZ")

    # Left hand reaches expressive liturgical gesture target!
    hl_tgt = p.get("hand_l_pos", (px + 0.36, 0.24, pz + 0.38))
    sh_l = rig["Shoulder_L"].matrix_world.translation
    l_sh, l_el = solve_arm_ik((sh_l.x, sh_l.z), (hl_tgt[0], hl_tgt[2]), L_UPPER_ARM, L_FOREARM)
    rig["Shoulder_L"].rotation_euler = Euler((0.0, l_sh - tot_p, 0.0), "XYZ")
    rig["Elbow_L"].rotation_euler = Euler((0.0, l_el, 0.0), "XYZ")
    bpy.context.view_layer.update()


def lerp(a, b, t):
    return a + (b - a) * t


def build_all_boss_animations():
    anims = {}

    # 0. IDLE (8f @ 8fps, loop): eerie solemn hover sway holding armillary scepter vertically!
    idle = []
    for i in range(8):
        ph = (i / 8.0) * math.pi * 2.0
        h = math.sin(ph)
        idle.append({
            "px": 0.0, "pz": 1.40 + h * 0.04, "pitch": 0.02 + h * 0.02, "yaw": -0.15, "chest_yaw": 0.14,
            "scepter_pos": (0.48 + h * 0.02, -0.22, 1.44 + h * 0.03), "scepter_pitch": 0.04 + h * 0.02,
            "hand_l_pos": (0.46, 0.26, 1.66 + h * 0.05), "vel_x": 0.4 + 0.2 * math.sin(ph - 0.7), "vel_z": h * 0.4,
        })
    anims["idle"] = {"fps": 8, "loop": True, "poses": idle}

    # 1. GLIDE (8f @ 12fps, loop): eerie floating cathedral procession glide!
    glide = []
    for i in range(8):
        ph = (i / 8.0) * math.pi * 2.0
        h = math.sin(ph)
        glide.append({
            "px": 0.06, "pz": 1.48 + h * 0.05, "pitch": 0.18 + h * 0.03, "yaw": -0.12, "chest_yaw": 0.16,
            "scepter_pos": (0.30, -0.24, 1.48 + h * 0.04), "scepter_pitch": -0.46 + h * 0.04,
            "hand_l_pos": (0.52, 0.26, 1.72 + h * 0.06), "vel_x": 4.8, "vel_z": h * 0.6,
        })
    anims["glide"] = {"fps": 12, "loop": True, "poses": glide}

    # 2. ATTACK_SWEEP (11f @ 15fps): Clear 4-frame regal telegraph -> wide horizontal scepter arc!
    sweep = [
        {"px": -0.12, "pz": 1.42, "pitch": -0.06, "yaw": -0.42, "chest_yaw": -0.42, "scepter_pos": (-0.18, -0.24, 1.66), "scepter_pitch": -1.15, "hand_l_pos": (0.38, 0.26, 1.74), "vel_x": -1.5, "vel_z": 0.5},
        {"px": -0.24, "pz": 1.46, "pitch": -0.12, "yaw": -0.72, "chest_yaw": -0.68, "scepter_pos": (-0.42, -0.26, 1.82), "scepter_pitch": -1.62, "hand_l_pos": (0.48, 0.24, 1.82), "vel_x": -2.4, "vel_z": 0.8},
        {"px": -0.28, "pz": 1.48, "pitch": -0.14, "yaw": -0.82, "chest_yaw": -0.78, "scepter_pos": (-0.48, -0.26, 1.86), "scepter_pitch": -1.78, "hand_l_pos": (0.54, 0.24, 1.84), "vel_x": -2.0, "vel_z": 0.4},
        {"px": -0.24, "pz": 1.46, "pitch": -0.10, "yaw": -0.76, "chest_yaw": -0.70, "scepter_pos": (-0.44, -0.26, 1.84), "scepter_pitch": -1.72, "hand_l_pos": (0.50, 0.24, 1.80), "vel_x": -0.5, "vel_z": 0.0},
        # f4: SNAP ACCELERATION
        {"px": 0.12, "pz": 1.40, "pitch": 0.16, "yaw": 0.18, "chest_yaw": 0.28, "scepter_pos": (0.42, -0.20, 1.54), "scepter_pitch": 1.05, "hand_l_pos": (0.04, 0.28, 1.62), "vel_x": 7.5, "vel_z": -0.6},
        # f5: PEAK WIDE SWEEP (parry / active hit frame!)
        {"px": 0.34, "pz": 1.36, "pitch": 0.24, "yaw": 0.62, "chest_yaw": 0.72, "scepter_pos": (0.76, -0.16, 1.34), "scepter_pitch": 1.62, "hand_l_pos": (-0.18, 0.30, 1.56), "vel_x": 8.0, "vel_z": -0.8},
        # f6: follow-through
        {"px": 0.32, "pz": 1.36, "pitch": 0.22, "yaw": 0.72, "chest_yaw": 0.80, "scepter_pos": (0.70, -0.14, 1.24), "scepter_pitch": 1.94, "hand_l_pos": (-0.24, 0.30, 1.54), "vel_x": 4.2, "vel_z": 0.0},
        {"px": 0.24, "pz": 1.38, "pitch": 0.16, "yaw": 0.52, "chest_yaw": 0.56, "scepter_pos": (0.58, -0.16, 1.30), "scepter_pitch": 1.52, "hand_l_pos": (-0.08, 0.28, 1.58), "vel_x": 1.8, "vel_z": 0.0},
        {"px": 0.14, "pz": 1.39, "pitch": 0.10, "yaw": 0.22, "chest_yaw": 0.32, "scepter_pos": (0.52, -0.18, 1.38), "scepter_pitch": 0.85, "hand_l_pos": (0.18, 0.26, 1.62), "vel_x": 0.6, "vel_z": 0.0},
        {"px": 0.04, "pz": 1.40, "pitch": 0.05, "yaw": -0.05, "chest_yaw": 0.18, "scepter_pos": (0.50, -0.21, 1.42), "scepter_pitch": 0.26, "hand_l_pos": (0.38, 0.26, 1.66), "vel_x": 0.3, "vel_z": 0.0},
        {"px": 0.00, "pz": 1.40, "pitch": 0.02, "yaw": -0.15, "chest_yaw": 0.14, "scepter_pos": (0.48, -0.22, 1.44), "scepter_pitch": 0.04, "hand_l_pos": (0.46, 0.26, 1.66), "vel_x": 0.3, "vel_z": 0.0},
    ]
    anims["attack_sweep"] = {
        "fps": 15, "loop": False, "poses": sweep,
        "smear_frames": {5: {"pivot": (0.62, 1.38), "r_in": 0.72, "r_out": 1.88, "ang0": -0.60, "ang1": 0.88}},
    }

    # 3. ATTACK_SLAM (12f @ 14fps): High liturgical elevation -> crushing judgment scepter slam!
    slam = [
        {"px": -0.06, "pz": 1.46, "pitch": -0.08, "yaw": -0.18, "chest_yaw": 0.10, "scepter_pos": (0.28, -0.18, 1.82), "scepter_pitch": -0.35, "hand_l_pos": (0.36, 0.22, 1.98), "vel_x": -0.8, "vel_z": 1.5},
        {"px": -0.12, "pz": 1.58, "pitch": -0.16, "yaw": -0.24, "chest_yaw": 0.06, "scepter_pos": (0.04, -0.14, 2.22), "scepter_pitch": -0.82, "hand_l_pos": (0.14, 0.20, 2.28), "vel_x": -1.2, "vel_z": 3.0},
        {"px": -0.14, "pz": 1.66, "pitch": -0.22, "yaw": -0.26, "chest_yaw": 0.04, "scepter_pos": (-0.12, -0.12, 2.38), "scepter_pitch": -1.16, "hand_l_pos": (0.02, 0.20, 2.36), "vel_x": -1.0, "vel_z": 2.4},
        {"px": -0.12, "pz": 1.68, "pitch": -0.20, "yaw": -0.24, "chest_yaw": 0.05, "scepter_pos": (-0.10, -0.12, 2.40), "scepter_pitch": -1.12, "hand_l_pos": (0.04, 0.20, 2.36), "vel_x": 0.0, "vel_z": 1.0},
        # f4: downward descent
        {"px": 0.14, "pz": 1.46, "pitch": 0.18, "yaw": 0.14, "chest_yaw": 0.22, "scepter_pos": (0.48, -0.16, 1.86), "scepter_pitch": 0.65, "hand_l_pos": (0.32, 0.24, 1.72), "vel_x": 5.5, "vel_z": -5.5},
        # f5: CRUSHING SLAM IMPACT!
        {"px": 0.28, "pz": 1.24, "pitch": 0.38, "yaw": 0.30, "chest_yaw": 0.36, "scepter_pos": (0.68, -0.18, 1.04), "scepter_pitch": 1.82, "hand_l_pos": (0.28, 0.28, 1.26), "vel_x": 4.0, "vel_z": -7.0},
        # f6-f7: solemn impact hold (punish window!)
        {"px": 0.28, "pz": 1.22, "pitch": 0.40, "yaw": 0.30, "chest_yaw": 0.36, "scepter_pos": (0.70, -0.18, 0.98), "scepter_pitch": 1.86, "hand_l_pos": (0.28, 0.28, 1.22), "vel_x": 1.2, "vel_z": -3.0},
        {"px": 0.24, "pz": 1.25, "pitch": 0.34, "yaw": 0.24, "chest_yaw": 0.30, "scepter_pos": (0.66, -0.18, 1.06), "scepter_pitch": 1.72, "hand_l_pos": (0.30, 0.28, 1.30), "vel_x": 0.4, "vel_z": -0.5},
        {"px": 0.16, "pz": 1.30, "pitch": 0.22, "yaw": 0.12, "chest_yaw": 0.22, "scepter_pos": (0.58, -0.20, 1.22), "scepter_pitch": 1.18, "hand_l_pos": (0.36, 0.26, 1.46), "vel_x": 0.2, "vel_z": 0.5},
        {"px": 0.08, "pz": 1.36, "pitch": 0.12, "yaw": 0.0, "chest_yaw": 0.18, "scepter_pos": (0.52, -0.21, 1.36), "scepter_pitch": 0.52, "hand_l_pos": (0.42, 0.26, 1.58), "vel_x": 0.2, "vel_z": 0.4},
        {"px": 0.02, "pz": 1.39, "pitch": 0.05, "yaw": -0.10, "chest_yaw": 0.15, "scepter_pos": (0.49, -0.22, 1.42), "scepter_pitch": 0.14, "hand_l_pos": (0.45, 0.26, 1.64), "vel_x": 0.2, "vel_z": 0.0},
        {"px": 0.00, "pz": 1.40, "pitch": 0.02, "yaw": -0.15, "chest_yaw": 0.14, "scepter_pos": (0.48, -0.22, 1.44), "scepter_pitch": 0.04, "hand_l_pos": (0.46, 0.26, 1.66), "vel_x": 0.2, "vel_z": 0.0},
    ]
    anims["attack_slam"] = {
        "fps": 14, "loop": False, "poses": slam,
        "smear_frames": {5: {"pivot": (0.52, 1.42), "r_in": 0.72, "r_out": 1.92, "ang0": -0.92, "ang1": 1.25}},
    }

    # 4. ATTACK_THRUST (10f @ 16fps): Darting Astral Rift Scepter Thrust!
    thrust = [
        {"px": -0.14, "pz": 1.42, "pitch": 0.04, "yaw": -0.32, "chest_yaw": -0.30, "scepter_pos": (-0.24, -0.22, 1.46), "scepter_pitch": 1.54, "hand_l_pos": (0.48, 0.24, 1.62), "vel_x": -2.2, "vel_z": 0.0},
        {"px": -0.28, "pz": 1.44, "pitch": 0.06, "yaw": -0.44, "chest_yaw": -0.40, "scepter_pos": (-0.48, -0.22, 1.48), "scepter_pitch": 1.56, "hand_l_pos": (0.56, 0.22, 1.64), "vel_x": -3.0, "vel_z": 0.0},
        {"px": -0.32, "pz": 1.44, "pitch": 0.08, "yaw": -0.46, "chest_yaw": -0.42, "scepter_pos": (-0.54, -0.22, 1.48), "scepter_pitch": 1.57, "hand_l_pos": (0.58, 0.22, 1.64), "vel_x": -1.5, "vel_z": 0.0},
        {"px": 0.16, "pz": 1.42, "pitch": 0.26, "yaw": 0.12, "chest_yaw": 0.22, "scepter_pos": (0.46, -0.18, 1.46), "scepter_pitch": 1.57, "hand_l_pos": (0.04, 0.28, 1.54), "vel_x": 9.0, "vel_z": 0.0},
        {"px": 0.42, "pz": 1.40, "pitch": 0.34, "yaw": 0.36, "chest_yaw": 0.44, "scepter_pos": (0.88, -0.16, 1.44), "scepter_pitch": 1.57, "hand_l_pos": (-0.22, 0.30, 1.50), "vel_x": 9.5, "vel_z": 0.0},
        {"px": 0.40, "pz": 1.40, "pitch": 0.30, "yaw": 0.34, "chest_yaw": 0.40, "scepter_pos": (0.84, -0.16, 1.44), "scepter_pitch": 1.56, "hand_l_pos": (-0.20, 0.30, 1.52), "vel_x": 4.2, "vel_z": 0.0},
        {"px": 0.28, "pz": 1.40, "pitch": 0.20, "yaw": 0.18, "chest_yaw": 0.26, "scepter_pos": (0.66, -0.18, 1.44), "scepter_pitch": 1.22, "hand_l_pos": (0.02, 0.28, 1.56), "vel_x": 1.5, "vel_z": 0.0},
        {"px": 0.14, "pz": 1.40, "pitch": 0.10, "yaw": 0.02, "chest_yaw": 0.20, "scepter_pos": (0.56, -0.20, 1.44), "scepter_pitch": 0.68, "hand_l_pos": (0.24, 0.26, 1.62), "vel_x": 0.5, "vel_z": 0.0},
        {"px": 0.04, "pz": 1.40, "pitch": 0.04, "yaw": -0.10, "chest_yaw": 0.16, "scepter_pos": (0.50, -0.22, 1.44), "scepter_pitch": 0.20, "hand_l_pos": (0.40, 0.26, 1.65), "vel_x": 0.3, "vel_z": 0.0},
        {"px": 0.00, "pz": 1.40, "pitch": 0.02, "yaw": -0.15, "chest_yaw": 0.14, "scepter_pos": (0.48, -0.22, 1.44), "scepter_pitch": 0.04, "hand_l_pos": (0.46, 0.26, 1.66), "vel_x": 0.3, "vel_z": 0.0},
    ]
    anims["attack_thrust"] = {"fps": 16, "loop": False, "poses": thrust}

    # 5. CAST_RIFT (11f @ 14fps): Sacred benediction summoning cosmic eye-orbs & gate rings!
    cast = []
    for i in range(11):
        t = i / 10.0
        peak = math.sin(t * math.pi)
        cast.append({
            "px": -0.04 * peak, "pz": 1.40 + peak * 0.24, "pitch": -0.14 * peak, "yaw": -0.12, "chest_yaw": 0.12,
            "head_pitch": -0.22 * peak,
            "scepter_pos": (0.46 + peak * 0.12, -0.20, 1.46 + peak * 0.44), "scepter_pitch": 0.04 - peak * 0.18,
            "hand_l_pos": (0.56 + peak * 0.26, 0.24, 1.72 + peak * 0.48),
            "vel_x": 0.5, "vel_z": -4.5 * peak,  # Updraft billows veil & robes dramatically!
        })
    anims["cast_rift"] = {"fps": 14, "loop": False, "poses": cast}

    # 6. PHASE_SHIFT (12f @ 13fps): Blasphemous Benediction — mirrors the Central Stained Glass Deity!
    pshift = []
    for i in range(12):
        t = i / 11.0
        peak = math.sin(min(1.0, t * 1.15) * math.pi)
        pshift.append({
            "px": 0.0, "pz": 1.40 + peak * 0.42, "pitch": -0.24 * peak, "yaw": 0.0, "chest_yaw": 0.0,
            "head_pitch": -0.32 * peak,
            "scepter_pos": (0.54 + peak * 0.24, -0.22, 1.56 + peak * 0.56), "scepter_pitch": 0.04 + peak * 0.32,
            "hand_l_pos": (-0.38 * peak + 0.42 * (1 - peak), 0.28, 1.78 + peak * 0.46),
            "vel_x": 0.2, "vel_z": -7.2 * peak,
        })
    anims["phase_shift"] = {"fps": 13, "loop": False, "poses": pshift}

    # 7. STAGGER (6f @ 13fps): Poise break / Perfect Parry vulnerability stagger!
    stag = []
    for i in range(6):
        t = i / 5.0
        w = math.sin(min(1.0, t * 1.2) * math.pi)
        stag.append({
            "px": -0.28 * w, "pz": 1.38 - 0.10 * w, "pitch": -0.34 * w, "yaw": -0.38 * w, "chest_yaw": -0.32 * w,
            "head_pitch": 0.34 * w,
            "scepter_pos": (0.24 - 0.36 * w, -0.26, 1.32 - 0.14 * w), "scepter_pitch": -0.68 * w,
            "hand_l_pos": (0.20, 0.26, 1.48 - 0.14 * w),
            "vel_x": -5.2 * w, "vel_z": 0.5,
        })
    anims["stagger"] = {"fps": 13, "loop": False, "poses": stag}

    # 8. HURT (4f @ 16fps): Crisp dignified recoil
    hurt = []
    for i in range(4):
        w = math.sin((i + 1) / 4.0 * math.pi)
        hurt.append({
            "px": -0.16 * w, "pz": 1.40, "pitch": -0.22 * w, "yaw": -0.24 * w, "chest_yaw": -0.18 * w,
            "scepter_pos": (0.42 - 0.18 * w, -0.22, 1.44), "scepter_pitch": -0.24 * w,
            "hand_l_pos": (0.38, 0.26, 1.62), "vel_x": -4.0 * w, "vel_z": 0.0,
        })
    anims["hurt"] = {"fps": 16, "loop": False, "poses": hurt}

    # 9. DEATH (12f @ 11fps): Solemn collapse toward the shattered stained glass!
    death = []
    for i in range(12):
        t = i / 11.0
        if i <= 3:
            u = i / 3.0
            death.append({
                "px": lerp(0.0, -0.18, u), "pz": lerp(1.40, 1.56, u), "pitch": lerp(0.0, -0.30, u),
                "yaw": -0.15, "chest_yaw": 0.0, "head_pitch": -0.35 * u,
                "scepter_pos": (lerp(0.48, 0.72, u), -0.22, lerp(1.44, 1.18, u)), "scepter_pitch": lerp(0.04, 0.92, u),
                "hand_l_pos": (0.48, 0.26, lerp(1.66, 2.08, u)), "vel_x": -1.5, "vel_z": -3.5 * u,
            })
        else:
            u = (i - 3) / 8.0
            death.append({
                "px": lerp(-0.18, -0.28, u), "pz": lerp(1.56, 0.34, u * u), "pitch": lerp(-0.30, 1.15, u),
                "yaw": -0.20, "chest_yaw": 0.10, "head_pitch": 0.28 * u,
                "scepter_pos": (lerp(0.72, 0.92, u), -0.24, lerp(1.18, 0.14, min(1.0, u * 1.4))), "scepter_pitch": lerp(0.92, 1.57, min(1.0, u * 1.4)),
                "hand_l_pos": (lerp(0.48, 0.36, u), 0.26, lerp(2.08, 0.24, u * u)), "vel_x": 0.6, "vel_z": -4.0 * (1 - u),
            })
    anims["death"] = {"fps": 11, "loop": False, "poses": death}

    return anims


def simulate_veil_chain(poses, loop=False):
    n = len(poses)
    total = n * 2 if loop else n
    ang = [0.24, 0.14, 0.10]
    vel = [0.0, 0.0, 0.0]
    out = []
    for step in range(total):
        p = poses[step % n]
        vx = p.get("vel_x", 0.3)
        vz = p.get("vel_z", 0.0)
        targets = [
            max(-0.45, min(1.42, 0.22 + vx * 0.11 - vz * 0.12)),
            max(-0.35, min(0.60, 0.10 + vx * 0.05 - vz * 0.06 + math.sin(step * 0.75) * 0.09)),
            max(-0.35, min(0.60, 0.08 + vx * 0.04 - vz * 0.05 + math.sin(step * 0.75 - 1.2) * 0.12)),
        ]
        for k in range(3):
            acc = (targets[k] - ang[k]) * (0.48 - k * 0.08)
            vel[k] = vel[k] * 0.48 + acc
            ang[k] += vel[k]
        if (not loop) or step >= n:
            out.append(list(ang))
    return out


def setup_pixel_cam():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = FRAME_W
    scene.render.resolution_y = FRAME_H
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filter_size = 0.01
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 1
    if hasattr(scene.eevee, "use_taa_reprojection"):
        scene.eevee.use_taa_reprojection = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"

    cam_d = bpy.data.cameras.new("BossPixelCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = ORTHO_W
    cam_d.clip_start = 0.1
    cam_d.clip_end = 50.0
    cam_o = bpy.data.objects.new("BossPixelCam", cam_d)
    scene.collection.objects.link(cam_o)
    yaw = math.radians(8.0)
    cam_p = Vector((math.sin(yaw) * 9.0, -math.cos(yaw) * 9.0, CAM_CENTER_Y))
    tgt = Vector((0.0, 0.0, CAM_CENTER_Y))
    cam_o.location = cam_p
    cam_o.rotation_euler = (tgt - cam_p).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_o
    return cam_o


def configure_pass(mats, mode):
    for mat in mats.values():
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        emis = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])

        if mode == "albedo":
            base = mat["cd_albedo"]
            metal = mat["cd_metal"]
            geom = nt.nodes.new("ShaderNodeNewGeometry")
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 8
            ao.inputs["Distance"].default_value = 0.45
            ao.inputs["Color"].default_value = (base[0], base[1], base[2], 1.0)
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geom.outputs["Normal"], sep.inputs["Vector"])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value = -1.0
            mr.inputs["From Max"].default_value = 1.0
            mr.inputs["To Min"].default_value = 0.72
            mr.inputs["To Max"].default_value = 1.18 if metal > 0.5 else 1.10
            nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.blend_type = "MULTIPLY"
            mx.inputs["Factor"].default_value = 1.0
            nt.links.new(ao.outputs["Color"], mx.inputs[6])
            nt.links.new(mr.outputs["Result"], mx.inputs[7])
            nt.links.new(mx.outputs[2], emis.inputs["Color"])
        elif mode == "normal":
            geom = nt.nodes.new("ShaderNodeNewGeometry")
            vt = nt.nodes.new("ShaderNodeVectorTransform")
            vt.vector_type = "NORMAL"
            vt.convert_from = "WORLD"
            vt.convert_to = "CAMERA"
            nt.links.new(geom.outputs["Normal"], vt.inputs["Vector"])
            vm = nt.nodes.new("ShaderNodeVectorMath")
            vm.operation = "SCALE"
            vm.inputs["Scale"].default_value = 0.5
            nt.links.new(vt.outputs["Vector"], vm.inputs[0])
            va = nt.nodes.new("ShaderNodeVectorMath")
            va.operation = "ADD"
            va.inputs[1].default_value = (0.5, 0.5, 0.5)
            nt.links.new(vm.outputs["Vector"], va.inputs[0])
            nt.links.new(va.outputs["Vector"], emis.inputs["Color"])
        elif mode == "material":
            emis.inputs["Color"].default_value = (mat["cd_rough"], mat["cd_metal"], mat["cd_emis"], 1.0)


def render_rgba(tmp_path):
    bpy.context.scene.render.filepath = tmp_path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp_path, check_existing=False)
    w, h = img.size
    arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
    bpy.data.images.remove(img)
    return np.flipud(arr)


def postprocess(alb_f, nrm_f, mat_f, smear_spec=None):
    h, w, _ = alb_f.shape
    alpha = (alb_f[..., 3] > 0.45)
    alb_rgb = np.clip(np.round(alb_f[..., :3] * 18.0) / 18.0, 0.0, 1.0)
    nrm_rgb = np.clip(nrm_f[..., :3], 0.0, 1.0)

    padded = np.pad(alpha, 1, mode="constant", constant_values=False)
    outline = (padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]) & (~alpha)

    out_alb = np.zeros((h, w, 4), dtype=np.float32)
    out_alb[alpha, :3] = alb_rgb[alpha]
    out_alb[alpha, 3] = 1.0
    out_alb[outline, :3] = np.array([0.08, 0.06, 0.11], dtype=np.float32)
    out_alb[outline, 3] = 1.0

    out_nrm = np.zeros((h, w, 4), dtype=np.float32)
    out_nrm[..., :3] = np.array([0.5, 0.5, 1.0], dtype=np.float32)
    out_nrm[alpha, :3] = nrm_rgb[alpha]
    out_nrm[alpha | outline, 3] = 1.0

    out_mat = np.zeros((h, w, 4), dtype=np.float32)
    out_mat[alpha, 0] = np.clip(mat_f[alpha, 0], 0.0, 1.0)
    out_mat[alpha, 1] = np.clip(mat_f[alpha, 1], 0.0, 1.0)
    out_mat[alpha, 2] = np.where(mat_f[alpha, 2] > 0.48, 1.0, 0.0)
    out_mat[alpha, 3] = 1.0
    out_mat[outline, 0] = 0.85

    if smear_spec is not None:
        px_c = (smear_spec["pivot"][0] / ORTHO_W + 0.5) * w
        py_c = (1.0 - (smear_spec["pivot"][1] - (CAM_CENTER_Y - ORTHO_H * 0.5)) / ORTHO_H) * h
        r_in_px = (smear_spec["r_in"] / ORTHO_H) * h
        r_out_px = (smear_spec["r_out"] / ORTHO_H) * h
        ang0, ang1 = smear_spec["ang0"], smear_spec["ang1"]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dx, dy = xx - px_c, -(yy - py_c)
        rr = np.sqrt(dx * dx + dy * dy)
        aa = np.arctan2(dy, dx)
        in_arc = (rr >= r_in_px) & (rr <= r_out_px) & (aa >= ang0) & (aa <= ang1) & (~(alpha | outline))
        if in_arc.any():
            t_ang = np.clip((aa - ang0) / max(1e-4, ang1 - ang0), 0.0, 1.0)
            t_rad = np.clip((rr - r_in_px) / max(1e-4, r_out_px - r_in_px), 0.0, 1.0)
            dither = ((xx.astype(np.int32) + yy.astype(np.int32)) % 2 == 0)
            sm = in_arc & (t_rad > (1.0 - np.sin(t_ang * math.pi) * 0.22)) & ((t_rad > 0.88) | dither)
            out_alb[sm, :3] = np.array([0.86, 0.72, 0.44], dtype=np.float32)
            out_alb[sm, 3] = 1.0
            out_nrm[sm, :3] = np.array([0.5, 0.6, 0.92], dtype=np.float32)
            out_nrm[sm, 3] = 1.0
            out_mat[sm, 0] = 0.25
            out_mat[sm, 1] = 0.85
            out_mat[sm, 2] = 1.0
            out_mat[sm, 3] = 1.0

    return out_alb, out_nrm, out_mat


def save_np_png(arr_f, out_path):
    h, w, _ = arr_f.shape
    flipped = np.flipud(np.clip(arr_f, 0.0, 1.0)).astype(np.float32)
    img = bpy.data.images.new("_tmp_bsave", width=w, height=h, alpha=True)
    img.pixels.foreach_set(flipped.ravel())
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    print(f"[boss] wrote {out_path} ({w}x{h})")


def main():
    rig, mats = build_boss_rig()
    anims = build_all_boss_animations()

    # Bake full timeline into boss_hierarch.blend AND track exact frame indices per (row, fi)!
    frame_cursor = 1
    frame_map = {}
    for row_idx, aname in enumerate(anims.keys()):
        ainfo = anims[aname]
        veils = simulate_veil_chain(ainfo["poses"], loop=ainfo["loop"])
        for fi, pose in enumerate(ainfo["poses"]):
            bpy.context.scene.frame_set(frame_cursor)
            apply_boss_pose(rig, pose, veils[fi])
            for j in rig.values():
                j.keyframe_insert(data_path="location", frame=frame_cursor)
                j.keyframe_insert(data_path="rotation_euler", frame=frame_cursor)
            frame_map[(row_idx, fi)] = frame_cursor
            frame_cursor += 1
    bpy.context.scene.frame_end = frame_cursor - 1
    bpy.context.scene.frame_set(1)

    bk.save_and_export(
        os.path.join(bk.MODELS_BLEND_DIR, "boss_hierarch.blend"),
        os.path.join(bk.GLB_OUT_DIR, "boss_hierarch.glb"),
    )
    bk.render_asset_preview("07_boss_3d_model_preview.png", (2.0, 1.65, 4.4), (0.0, 1.50, 0.0), width=768, height=840, lens=50.0)

    # Multi-pass sprite sheet render (stepping actual baked Blender frames!)
    setup_pixel_cam()
    anim_names = list(anims.keys())
    max_cols = max(len(a["poses"]) for a in anims.values())
    n_rows = len(anim_names)

    sheet_alb = np.zeros((n_rows * FRAME_H, max_cols * FRAME_W, 4), dtype=np.float32)
    sheet_nrm = np.zeros((n_rows * FRAME_H, max_cols * FRAME_W, 4), dtype=np.float32)
    sheet_mat = np.zeros((n_rows * FRAME_H, max_cols * FRAME_W, 4), dtype=np.float32)

    os.makedirs(SPRITE_OUT_DIR, exist_ok=True)
    tmp_png = os.path.join(SPRITE_OUT_DIR, "_tmp_boss.png")

    raw = {"albedo": {}, "normal": {}, "material": {}}
    for mode in ("albedo", "normal", "material"):
        configure_pass(mats, mode)
        for row_idx, aname in enumerate(anim_names):
            ainfo = anims[aname]
            for fi in range(len(ainfo["poses"])):
                bpy.context.scene.frame_set(frame_map[(row_idx, fi)])
                raw[mode][(row_idx, fi)] = render_rgba(tmp_png)
        print(f"[boss] finished pass: {mode}")

    if os.path.exists(tmp_png):
        os.remove(tmp_png)

    meta_anims = {}
    for row_idx, aname in enumerate(anim_names):
        ainfo = anims[aname]
        smears = ainfo.get("smear_frames", {})
        for fi in range(len(ainfo["poses"])):
            alb, nrm, mat = postprocess(
                raw["albedo"][(row_idx, fi)],
                raw["normal"][(row_idx, fi)],
                raw["material"][(row_idx, fi)],
                smear_spec=smears.get(fi),
            )
            y0, y1 = row_idx * FRAME_H, (row_idx + 1) * FRAME_H
            x0, x1 = fi * FRAME_W, (fi + 1) * FRAME_W
            sheet_alb[y0:y1, x0:x1] = alb
            sheet_nrm[y0:y1, x0:x1] = nrm
            sheet_mat[y0:y1, x0:x1] = mat
        meta_anims[aname] = {"row": row_idx, "frames": len(ainfo["poses"]), "fps": ainfo["fps"], "loop": ainfo["loop"]}

    save_np_png(sheet_alb, os.path.join(SPRITE_OUT_DIR, "boss_albedo.png"))
    save_np_png(sheet_nrm, os.path.join(SPRITE_OUT_DIR, "boss_normal.png"))
    save_np_png(sheet_mat, os.path.join(SPRITE_OUT_DIR, "boss_material.png"))

    meta = {
        "frame_width": FRAME_W,
        "frame_height": FRAME_H,
        "cols": max_cols,
        "rows": n_rows,
        "pixel_size": ORTHO_H / float(FRAME_H),
        "foot_baseline_y": FOOT_BASELINE_PX,
        "albedo_sheet": "boss_albedo.png",
        "normal_sheet": "boss_normal.png",
        "material_sheet": "boss_material.png",
        "animations": meta_anims,
    }
    with open(os.path.join(SPRITE_OUT_DIR, "animations.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[boss] ALL {n_rows} ANIMATIONS ({sum(len(a['poses']) for a in anims.values())} FRAMES) RENDERED!")


if __name__ == "__main__":
    main()
