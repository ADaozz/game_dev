"""Model reusable high-craft Gothic Pointed Lancet Windows (Center + Side) in Blender.

Features:
- Multi-order swept Gothic roll-molded stone archivolts (authentic stepped torus + cavetto profiles
  swept smoothly along exact equilateral pointed-arch curves!)
- Exterior hood-molding dripstone with carved gothic terminal corbel bosses
- Deeply splayed chamfered stone sill with overhanging drip ledge
- Delicate carved Gothic stone tracery (cusped trefoil arch tips + slender mullions + saddle bars)
- Exact UV-mapped stained-glass panes recessed inside the stone tracery

Exports:
    blender/models/mod_lancet_windows.blend
    godot/assets/models/mod_lancet_center.glb
    godot/assets/models/mod_lancet_side_left.glb
    godot/assets/models/mod_lancet_side_right.glb

Usage:
    blender --background --factory-startup --python blender/scripts/model_lancet_windows.py
"""
import math
import os
import sys
import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_kit as bk


def make_glass_mat(name, tex_file):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bk.load_image_nearest(tex_file, "sRGB")
    t.interpolation = "Closest"
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.5
    nt.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
    return mat


def lancet_path_3d(width, height, spring_ratio, z_offset=0.0, expand=0.0, arc_segs=24):
    """Return ordered 3D Godot path along Left jamb -> Left pointed arch -> Apex -> Right arch -> Right jamb."""
    hw = width * 0.5
    pts = []
    # Left jamb bottom -> spring
    pts.append((-(hw + expand), 0.0, z_offset))
    pts.append((-(hw + expand), height * spring_ratio, z_offset))
    # Left arch spring -> apex
    for i in range(1, arc_segs + 1):
        u_y = spring_ratio + (1.0 - spring_ratio) * (i / float(arc_segs))
        r_hw = bk.lancet_half_width(u_y, spring_ratio) * hw
        # Offset outward roughly along arch normal
        pts.append((-(r_hw + expand * (1.0 - 0.15 * (i / float(arc_segs)))), u_y * height + expand * 0.7 * (i / float(arc_segs)), z_offset))
    # Right arch apex -> spring
    for i in range(arc_segs - 1, -1, -1):
        u_y = spring_ratio + (1.0 - spring_ratio) * (i / float(arc_segs))
        r_hw = bk.lancet_half_width(u_y, spring_ratio) * hw
        pts.append(((r_hw + expand * (1.0 - 0.15 * (i / float(arc_segs)))), u_y * height + expand * 0.7 * (i / float(arc_segs)), z_offset))
    # Right jamb spring -> bottom
    pts.append(((hw + expand), 0.0, z_offset))
    return pts


def build_single_lancet(name, width, height, spring_ratio, tex_file, mat_stone, mat_gold, col):
    """Build complete sculpted Gothic lancet stone frame + tracery + UV-exact glass mesh (local origin at bottom-center sill)."""
    bm_stone = bmesh.new()
    bm_gold = bmesh.new()

    # 3 recessed stepped Gothic archivolt orders with authentic roll-molding cross-sections!
    # Profile coords: (u_depth_along_Z, v_outward_from_opening)
    # Order 1: Outer bold projecting torus/roll-molding hood arch
    prof_outer = [
        (0.00, 0.02), (0.14, 0.02), (0.24, 0.07), (0.26, 0.15),
        (0.20, 0.22), (0.08, 0.24), (-0.08, 0.24), (-0.08, 0.02),
    ]
    bk.add_swept_molding(bm_stone, lancet_path_3d(width, height, spring_ratio, z_offset=0.14, expand=0.06, arc_segs=22), prof_outer)

    # Order 2: Mid recessed splayed chamfered stone archivolt
    prof_mid = [
        (-0.22, -0.02), (0.04, -0.02), (0.08, 0.04), (0.04, 0.11),
        (-0.22, 0.12),
    ]
    bk.add_swept_molding(bm_stone, lancet_path_3d(width, height, spring_ratio, z_offset=-0.02, expand=0.00, arc_segs=22), prof_mid)

    # Order 3: Deep inner glass-retainer molding
    prof_inner = [
        (-0.46, -0.06), (-0.18, -0.06), (-0.16, 0.03), (-0.46, 0.04),
    ]
    bk.add_swept_molding(bm_stone, lancet_path_3d(width, height, spring_ratio, z_offset=-0.20, expand=-0.03, arc_segs=22), prof_inner)

    # Sculpted exterior Gothic hood-molding dripstone (only over upper pointed arch!) with gilded finial apex
    hw = width * 0.5
    hood_pts = []
    for i in range(18):
        u_y = spring_ratio + (1.0 - spring_ratio) * (i / 17.0)
        r_hw = bk.lancet_half_width(u_y, spring_ratio) * hw
        hood_pts.append((-(r_hw + 0.28), u_y * height + 0.18 * (i / 17.0), 0.26))
    for i in range(16, -1, -1):
        u_y = spring_ratio + (1.0 - spring_ratio) * (i / 17.0)
        r_hw = bk.lancet_half_width(u_y, spring_ratio) * hw
        hood_pts.append(((r_hw + 0.28), u_y * height + 0.18 * (i / 17.0), 0.26))
    prof_hood = [(-0.08, 0.0), (0.10, 0.02), (0.13, 0.07), (0.06, 0.13), (-0.08, 0.11)]
    bk.add_swept_molding(bm_stone, hood_pts, prof_hood)

    # Carved gothic hood-stop corbels at springing points & gilded apex finial!
    for sx in (-1.0, 1.0):
        bk.add_lathe_profile(bm_stone, [(0.06, -0.10), (0.12, -0.02), (0.13, 0.06), (0.08, 0.10)], 8, (sx * (hw + 0.28), height * spring_ratio - 0.04, 0.28))
    bk.add_lathe_profile(bm_gold, [(0.05, 0.0), (0.13, 0.08), (0.08, 0.22), (0.14, 0.30), (0.02, 0.48)], 8, (0.0, height + 0.22, 0.28))

    # Deep beveled Gothic stone window sill with overhanging drip ledge
    bk.add_beveled_stone_block(bm_stone, -(hw + 0.28), (hw + 0.28), -0.22, 0.05, -0.52, 0.38, bevel_w=0.032, segments=2)
    bk.add_beveled_stone_block(bm_stone, -(hw + 0.22), (hw + 0.22), -0.34, -0.20, -0.48, 0.24, bevel_w=0.025, segments=2)

    # Slender interior forged-iron/stone Gothic mullions & horizontal saddle bars (recessed near glass)
    bar_z0, bar_z1 = -0.31, -0.22
    if width > 3.0:
        for frac in (0.31, 0.56):
            ty = height * frac
            bk.add_beveled_stone_block(bm_stone, -hw + 0.04, hw - 0.04, ty - 0.032, ty + 0.032, bar_z0, bar_z1, bevel_w=0.008, segments=1)
        bk.add_beveled_stone_block(bm_stone, -0.028, 0.028, 0.03, height * 0.62, bar_z0, bar_z1, bevel_w=0.008, segments=1)
    else:
        for frac in (0.33, 0.62):
            ty = height * frac
            bk.add_beveled_stone_block(bm_stone, -hw + 0.04, hw - 0.04, ty - 0.026, ty + 0.026, bar_z0, bar_z1, bevel_w=0.007, segments=1)

    # UV-Exact Stained Glass Plane Mesh recessed at local Z = -0.34
    bm_g = bmesh.new()
    uv_layer = bm_g.loops.layers.uv.verify()
    rows, cols = 28, 14
    grid_v = []
    for r in range(rows + 1):
        vf = r / float(rows)
        gy = vf * height
        rhw = bk.lancet_half_width(vf, spring_ratio) * hw
        row_vs = []
        for c in range(cols + 1):
            uf = c / float(cols)
            gx = (uf * 2.0 - 1.0) * rhw
            v = bm_g.verts.new(bk.g2b(gx, gy, -0.34))
            u_bbox = 0.5 + (gx / max(width, 1e-5))
            row_vs.append((v, u_bbox, vf))
        grid_v.append(row_vs)
    for r in range(rows):
        for c in range(cols):
            corners = [grid_v[r][c], grid_v[r][c + 1], grid_v[r + 1][c + 1], grid_v[r + 1][c]]
            uniq = []
            for tup in corners:
                if all((tup[0].co - ex[0].co).length > 1e-4 for ex in uniq):
                    uniq.append(tup)
            if len(uniq) >= 3:
                try:
                    f = bm_g.faces.new([t[0] for t in uniq])
                    for loop, (_, uu, vv) in zip(f.loops, uniq):
                        loop[uv_layer].uv = (uu, vv)
                except ValueError:
                    pass

    obj_frame = bk.finish_bmesh(f"LancetFrame_{name}", bm_stone, mat_stone, col, tile_meters=3.0, smooth_angle=38.0)
    obj_finial = bk.finish_bmesh(f"LancetFinial_{name}", bm_gold, mat_gold, col, tile_meters=1.2, smooth_angle=45.0)
    obj_glass = bk.finish_bmesh(f"StainedGlass_{name}", bm_g, make_glass_mat(f"Mat_Glass_{name}", tex_file), col, auto_uv=False, smooth_angle=60.0)
    return [obj_frame, obj_finial, obj_glass]


def main():
    bk.reset_scene()
    mat_stone = bk.make_pbr_mat("Mat_StonePillar", "stone_pillar_albedo.png", "stone_pillar_normal.png", "stone_pillar_roughness.png")
    mat_gold = bk.make_pbr_mat("Mat_AntiqueGold", "antique_gold_albedo.png", "antique_gold_normal.png", "antique_gold_roughness.png", metallic=0.84)

    col_c = bk.ensure_collection("Lancet_Center")
    objs_c = build_single_lancet("Center", 5.40, 11.80, 0.57, "stained_glass_center.png", mat_stone, mat_gold, col_c)

    col_l = bk.ensure_collection("Lancet_Left")
    objs_l = build_single_lancet("Left", 3.20, 8.70, 0.60, "stained_glass_left.png", mat_stone, mat_gold, col_l)
    for o in objs_l:
        o.location = bk.g2b(-6.80, 0.30, 0.0)

    col_r = bk.ensure_collection("Lancet_Right")
    objs_r = build_single_lancet("Right", 3.20, 8.70, 0.60, "stained_glass_right.png", mat_stone, mat_gold, col_r)
    for o in objs_r:
        o.location = bk.g2b(6.80, 0.30, 0.0)

    # Render Triptych Preview directly in Blender before resetting local offsets for individual GLB exports!
    bk.render_asset_preview("02_lancet_triptych_preview.png", (0.0, 6.2, 19.2), (0.0, 5.9, 0.0), width=1024, height=768, lens=40.0)

    # Save master modular blend with clean triptych spacing
    blend_path = os.path.join(bk.MODELS_BLEND_DIR, "mod_lancet_windows.blend")
    bk.save_and_export(blend_path)

    # Export each lancet cleanly centered at its own local origin (0,0,0)!
    bk.save_and_export(blend_path, os.path.join(bk.GLB_OUT_DIR, "mod_lancet_center.glb"), objs_c)
    for o in objs_l:
        o.location = (0, 0, 0)
    bk.save_and_export(blend_path, os.path.join(bk.GLB_OUT_DIR, "mod_lancet_left.glb"), objs_l)
    for o in objs_r:
        o.location = (0, 0, 0)
    bk.save_and_export(blend_path, os.path.join(bk.GLB_OUT_DIR, "mod_lancet_right.glb"), objs_r)


if __name__ == "__main__":
    main()
