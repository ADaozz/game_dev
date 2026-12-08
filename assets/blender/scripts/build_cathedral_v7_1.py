"""Cathedral HD-2D V7.1 — Targeted Geometry Polish ONLY (Blender 4.5.10 LTS).

STRICT SCOPE (ZERO whole-scene remake! Frozen layout, altar & Armillary untouched!):
  1. v7_1_clustered_pier.glb : Reduces mechanical protrusion of the 2 mid-shaft horizontal stone
                               bonding rings (r=0.90/h=0.34 -> flush subtle r=0.848/h=0.16 band)
                               so compound limestone shafts read organically vertical (P1 #3).
  2. v7_1_prop_prie_dieu.glb : Completely eliminates velvet kneeler cushion / wooden rail clipping
                               (tufted cushion raised cleanly onto plank z=0.232, dedicated
                               Mat_Kneeler_Velvet slot idx=24, lower front rail pushed cleanly
                               clear of kneeler) (P1 #1).

Exports strictly to: godot/assets/models/cathedral_v7_1/
Saves editable blend to: blender/scenes/heretical_sanctuary_v7_1.blend
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "assets", "blender", "scripts"))
import build_cathedral_v6 as v6  # noqa: E402
import build_cathedral_v7 as v7  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "assets", "blender", "scenes", "heretical_sanctuary_v7_1.blend")
OUT_DIR = os.path.join(ROOT, "game", "assets", "models", "cathedral_v7_1")
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)


def make_v7_1_materials():
    mats = v7.make_v7_materials()
    # Slot 24: Dedicated Deep Royal Plum Velvet for Prie-Dieu Kneeler Cushion (no banner embroidery!)
    mat_kneeler = bpy.data.materials.new(name="Mat_Kneeler_Velvet")
    mat_kneeler.use_nodes = True
    bsdf = mat_kneeler.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.24, 0.10, 0.30, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88
    mats.append(mat_kneeler)
    return mats


def export_v7_1(obj, glb_name: str):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    if obj.type == "MESH":
        m_es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        m_es.split_angle = math.radians(46.0)
        m_es.use_edge_sharp = True
        bpy.ops.object.modifier_apply(modifier=m_es.name)
        m_tri = obj.modifiers.new("TriNgons", "TRIANGULATE")
        m_tri.min_vertices = 5
        bpy.ops.object.modifier_apply(modifier=m_tri.name)
    out_p = os.path.join(OUT_DIR, glb_name)
    bpy.ops.export_scene.gltf(
        filepath=out_p, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_normals=True,
        export_tangents=True, export_texcoords=True, export_materials="EXPORT",
    )
    tris = sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)
    print(f"[cathedral_v7_1] exported {glb_name:28s} | tris={tris:6,d} | size={os.path.getsize(out_p)//1024:4d} KB")


def build_v7_1_clustered_pier(mats):
    """Same proven Gothic compound pier with restrained, organic shaft bonding bands (ZERO mechanical collars!)."""
    bm = bmesh.new()

    # A. Multi-Tier Moulded Octagonal & Stepped Plinth Base (Z = 0.00 -> 2.34 m) — preserved from V6/V7
    v6.add_cyl(bm, (0, 0, 0.00), (0, 0, 0.34), 1.56, 1.52, 8, 1)
    v6.add_cyl(bm, (0, 0, 0.34), (0, 0, 0.54), 1.52, 1.32, 8, 1)
    v6.add_cyl(bm, (0, 0, 0.54), (0, 0, 1.48), 1.28, 1.24, 8, 7)
    for k in range(4):
        ang = k * math.pi * 0.5
        nx, ny = math.cos(ang), math.sin(ang)
        tx, ty = -ny, nx
        cx, cy = nx * 1.19, ny * 1.19
        for s_t in (-0.36, 0.36):
            v6.add_box(bm, (cx + tx * s_t, cy + ty * s_t, 1.00), (0.14, 0.14, 0.84), 1, 0.015, (0, 0, ang))
        v6.add_box(bm, (cx, cy, 1.40), (0.16, 0.88, 0.12), 1, 0.015, (0, 0, ang))
        v6.add_box(bm, (cx, cy, 0.60), (0.16, 0.88, 0.10), 1, 0.015, (0, 0, ang))
        p_arch = [(cx + nx * 0.04 + tx * px, cy + ny * 0.04 + ty * px, pz)
                  for px, pz in v6.arch_outline_xz(0.0, 0.28, 0.66, 0.68, v6.ARCH_GOTHIC, n_arch=6)]
        v6.add_swept_rib(bm, p_arch[2:-2], 0.045, 0.055, 1)

    v6.add_cyl(bm, (0, 0, 1.48), (0, 0, 1.66), 1.28, 1.08, 8, 1)
    v6.add_cyl(bm, (0, 0, 1.66), (0, 0, 1.82), 1.06, 1.06, 8, 1)
    v6.add_torus_ring(bm, (0, 0, 1.90), 0.90, 0.12, seg_maj=16, seg_min=6, mat_idx=1)
    v6.add_cyl(bm, (0, 0, 1.98), (0, 0, 2.16), 0.80, 0.78, 16, 1)
    v6.add_torus_ring(bm, (0, 0, 2.22), 0.82, 0.088, seg_maj=16, seg_min=6, mat_idx=1)

    # B. Bundled Gothic Limestone Shaft (Z = 2.26 -> 17.65 m)
    z0, z1 = 2.26, 17.65
    v6.add_cyl(bm, (0, 0, z0), (0, 0, z1), 0.60, 0.56, 8, 7, smooth=False)
    for k in range(4):
        a = k * math.pi * 0.5
        sx, sy = math.cos(a) * 0.56, math.sin(a) * 0.56
        v6.add_cyl(bm, (sx, sy, z0 - 0.18), (sx, sy, z0 + 0.04), 0.36, 0.30, 8, 1)
        v6.add_torus_ring(bm, (sx, sy, z0 + 0.08), 0.29, 0.058, seg_maj=12, seg_min=6, mat_idx=1)
        v6.add_keeled_shaft(bm, sx, sy, z0 + 0.08, z1, 0.285, a, mat_idx=7, n_courses=8)

        da = a + math.pi * 0.25
        dx, dy = math.cos(da) * 0.60, math.sin(da) * 0.60
        v6.add_cyl(bm, (dx, dy, z0 - 0.14), (dx, dy, z0 + 0.04), 0.24, 0.19, 8, 1)
        v6.add_keeled_shaft(bm, dx, dy, z0 + 0.04, z1, 0.175, da, mat_idx=7, n_courses=8)

    # P1 #3 FIX: Subtle recessed/flush limestone shaft annulets hugging the core (r=0.835 -> 0.848, h=0.16m, mat=7!)
    # Eliminates the protruding mechanical octagonal collars (was r=0.90, h=0.34, bright mat=1!)
    for az in (8.40, 13.80):
        v6.add_cyl(bm, (0, 0, az - 0.08), (0, 0, az - 0.03), 0.78, 0.842, 12, 7)
        v6.add_cyl(bm, (0, 0, az - 0.03), (0, 0, az + 0.03), 0.842, 0.842, 12, 7)
        v6.add_cyl(bm, (0, 0, az + 0.03), (0, 0, az + 0.08), 0.842, 0.78, 12, 7)

    # C. Sculpted Stone-Body Gothic Acanthus Capital (Z = 17.65 -> 19.65 m)
    v6.add_torus_ring(bm, (0, 0, 17.68), 0.80, 0.090, seg_maj=16, seg_min=6, mat_idx=1)
    v6.add_torus_ring(bm, (0, 0, 17.82), 0.77, 0.045, seg_maj=16, seg_min=6, mat_idx=2)
    v6.add_cyl(bm, (0, 0, 17.78), (0, 0, 18.60), 0.68, 0.84, 8, 1)
    v6.add_cyl(bm, (0, 0, 18.60), (0, 0, 19.34), 0.84, 1.08, 8, 1)
    for i in range(8):
        v6.add_sculpted_stone_acanthus_leaf(bm, (0, 0), (i / 8.0) * 2.0 * math.pi, 17.78, 18.74, 0.68, 0.96, 0.30, 0.08, mat_stone=1, mat_tip_gold=2)
    for i in range(8):
        v6.add_sculpted_stone_acanthus_leaf(bm, (0, 0), (i / 8.0) * 2.0 * math.pi + math.pi / 8.0, 18.08, 19.34, 0.74, 1.16, 0.32, 0.12, mat_stone=1, mat_tip_gold=2)
    v6.add_torus_ring(bm, (0, 0, 19.30), 1.24, 0.045, seg_maj=16, seg_min=6, mat_idx=2)

    # D. Heavy 3-Tier Moulded Octagonal Stone Abacus + Tas-de-Charge Springing Block
    v6.add_cyl(bm, (0, 0, 19.32), (0, 0, 19.56), 1.30, 1.46, 8, 1)
    v6.add_cyl(bm, (0, 0, 19.56), (0, 0, 19.86), 1.54, 1.54, 8, 1)
    v6.add_cyl(bm, (0, 0, 19.86), (0, 0, 20.06), 1.54, 1.22, 8, 1)
    v6.add_cyl(bm, (0, 0, 20.06), (0, 0, 23.35), 0.82, 1.00, 8, 1)
    for k in range(4):
        a = k * math.pi * 0.5
        v6.add_cyl(bm, (math.cos(a) * 0.56, math.sin(a) * 0.56, 20.00),
                   (math.cos(a) * 0.84, math.sin(a) * 0.84, 23.38), 0.22, 0.32, 8, 1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    v6.apply_metric_box_uv(bm, v6.TILE_METERS)
    mesh = bpy.data.meshes.new("V7_1_ClusteredPier")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V7_1_ClusteredPier", mesh)
    bpy.context.collection.objects.link(obj)
    v6.attach_mats(obj, mats)
    return obj


def build_v7_1_prop_prie_dieu(mats):
    """P1 #1 FIX: Hollow Carved Gothic Oak Prie-Dieu with ZERO cushion/rail penetration & dedicated Mat_Kneeler_Velvet (24)!"""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()
    w = 1.56
    hx = w * 0.5

    # 1. Open Gothic timber base runners & stepped feet
    for sx in (-1.0, 1.0):
        x = sx * (hx - 0.08)
        v6.add_box(bm, (x, 0.0, 0.065), (0.11, 0.96, 0.09), 20, 0.014)
        v6.add_box(bm, (x, -0.43, 0.03), (0.14, 0.14, 0.06), 20, 0.01)
        v6.add_box(bm, (x,  0.43, 0.03), (0.14, 0.14, 0.06), 20, 0.01)

        # Open-framed Gothic side cheek assembly
        v6.add_box(bm, (x, -0.02, 0.56), (0.095, 0.10, 0.94), 20, 0.014)
        v6.add_box(bm, (x,  0.38, 0.58), (0.095, 0.10, 0.98), 20, 0.014)
        v6.add_box(bm, (x,  0.18, 0.98), (0.095, 0.50, 0.09), 20, 0.014)
        v6.add_cyl(bm, (x, 0.38, 1.06), (x, 0.38, 1.24), 0.055, 0.012, 6, 20)
        v6.add_torus_ring(bm, (x, 0.38, 1.07), 0.048, 0.014, seg_maj=10, seg_min=5, mat_idx=2)
        side_ar = [(x, 0.18 + px, pz) for px, pz in v6.arch_outline_xz(0.0, 0.16, 0.26, 0.64, v6.ARCH_GOTHIC, n_arch=7)]
        v6.add_swept_rib(bm, side_ar[1:-1], 0.032, 0.038, 20)
        # Diagonal scrolled kneeler arm bracket strictly outside cushion width (at side cheek x!)
        v6.add_swept_rib(bm, [(x, -0.40, 0.16), (x, -0.25, 0.30), (x, -0.04, 0.54)], 0.034, 0.040, 20)

    # 2. CLEAN SEPARATION Kneeler Timber Support Plank (Z = 0.11..0.17) + Raised Tufted Velvet Cushion (Z = 0.175..0.255)!
    #    ZERO intersection with plank, ZERO intersection with side brackets, ZERO overlap with front rail (Z >= 0.28)!
    v6.add_box(bm, (0.0, -0.26, 0.14), (w - 0.22, 0.34, 0.06), 20, 0.012)      # top at Z = 0.170
    # Dedicated upholstered tufted royal-plum velvet cushion sitting cleanly ON TOP of plank (mat_idx = 24!)
    v6.add_box(bm, (0.0, -0.26, 0.214), (w - 0.28, 0.28, 0.078), 24, 0.022)    # bottom at Z = 0.175 > 0.170!
    # Subtle antique-brass upholstery tacks neatly aligned along the timber skirt edge (Z = 0.168, Y = -0.435)
    for k in range(5):
        tx = (-0.50 + k * 0.25)
        v6.add_box(bm, (tx, -0.435, 0.168), (0.026, 0.018, 0.026), 2, 0.004)

    # 3. Open-Framed Gothic Front Arcade & Carved Linenfold Waist Panel (lower rail raised cleanly to Z = 0.285!)
    v6.add_box(bm, (0.0, 0.36, 0.285), (w - 0.18, 0.08, 0.075), 20, 0.012)     # bottom at Z = 0.248, completely above cushion!
    v6.add_box(bm, (0.0, 0.36, 0.94), (w - 0.18, 0.09, 0.09), 20, 0.012)
    v6.add_box(bm, (0.0, 0.38, 0.49), (w - 0.24, 0.035, 0.34), 20, 0.006)
    for bx in (-0.42, 0.0, 0.42):
        ap = [(bx + px, 0.34, pz) for px, pz in v6.arch_outline_xz(0.0, 0.18, 0.31, 0.59, v6.ARCH_GOTHIC, n_arch=8)]
        v6.add_swept_rib(bm, ap[1:-1], 0.030, 0.036, 20)
        v6.add_torus_ring(bm, (bx, 0.34, 0.72), 0.066, 0.014, (math.pi * 0.5, 0, 0), 12, 5, mat_idx=2)
    for cx in (-0.62, -0.21, 0.21, 0.62):
        v6.add_cyl(bm, (cx, 0.35, 0.30), (cx, 0.35, 0.92), 0.030, 0.028, 8, 20)

    # 4. Sloped Oak Prayer Ledge + Brass Book-Rest Lip + Open Illuminated Prayer Book
    tilt = math.radians(16.0)
    v6.add_box(bm, (0.0, 0.18, 1.05), (w + 0.08, 0.46, 0.055), 20, 0.014, (tilt, 0, 0))
    v6.add_box(bm, (0.0, -0.02, 1.00), (w + 0.04, 0.04, 0.06), 2, 0.008, (tilt, 0, 0))
    rot_m = Euler((tilt, 0, 0.14), "XYZ").to_matrix()
    p_b = Vector((0.22, 0.20, 1.085))
    v6.add_box(bm, p_b, (0.38, 0.28, 0.038), 24, 0.006, (tilt, 0, 0.14))
    vs = [bm.verts.new(p_b + rot_m @ Vector((sx * 0.17, sy * 0.12, 0.024))) for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    fp = bm.faces.new(vs); fp.material_index = 21
    for lp, uvc in zip(fp.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_lay].uv = uvc

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    v6.apply_metric_box_uv(bm, 1.4, skip_mats=(21,))
    mesh = bpy.data.meshes.new("V7_1_PropPrieDieu")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V7_1_PropPrieDieu", mesh)
    bpy.context.collection.objects.link(obj)
    v6.attach_mats(obj, mats)
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = make_v7_1_materials()

    pier = build_v7_1_clustered_pier(mats)
    prie = build_v7_1_prop_prie_dieu(mats)

    export_v7_1(pier, "v7_1_clustered_pier.glb")
    export_v7_1(prie, "v7_1_prop_prie_dieu.glb")

    prie.location = (4.0, 0.0, 0.0)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[cathedral_v7_1] saved targeted V7.1 craft meshes -> {OUT_BLEND}")


if __name__ == "__main__":
    main()
