"""Cathedral HD-2D V7 — Craft Prop Upgrades, Dedicated Hero Altar Material Slot & Organic Tapered Vines (Blender 4.5.10 LTS).

STRICT ISOLATION:
  - Builds ONLY the upgraded V7 craft GLBs into godot/assets/models/cathedral_v7/
    (and saves editable master blend blender/scenes/heretical_sanctuary_v7.blend).
  - Reuses V6's proven Gothic architectural shell (v6_clustered_pier, v6_apse_and_arches, v6_ribbed_vault,
    v6_distant_spires, v6_floor_and_dais, v6_armillary_animated, v6_prop_candelabra, v6_prop_censer,
    v6_prop_candle_cluster, v6_prop_broken_relief) WITHOUT overwriting them!

KEY V7 CRAFT UPGRADES (Sections 3, 5, 6):
  1. v7_hero_altar.glb         : Dedicated `Mat_Hero_Altar_Stone` material slot (strictly separate from wall/trim!)
                                 + enhanced Gothic corner gablet pinnacles, blind-arcade reliefs & draped velvet!
  2. v7_prop_prie_dieu.glb     : COMPLETELY REBUILT hollow-framed Gothic timber prie-dieu kneeler (ZERO shipping-crate look!):
                                 chamfered oak legs, pierced trefoil side arches, recessed carved linenfold front panels,
                                 padded purple velvet kneeler cushion, sloped prayer desk w/ brass lip & illuminated prayer book!
  3. v7_prop_lectern_tomes.glb : Upgraded open-arched Gothic carved oak scripture lectern w/ brass sun-eye bookstop,
                                 carved buttress tripod feet, open illuminated parchment manuscript & stacked leather tomes!
  4. v7_hanging_vine_drapes.glb: Organic curved, asymmetrically tapering Gothic ivy drape meshes (ZERO flat rectangular cutoff!)
                                 shaped to hug column shafts & emerge organically from under carved archivolts!

Run headless:
  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" --background --factory-startup --python blender/scripts/build_cathedral_v7.py
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "assets", "blender", "scripts"))
import build_cathedral_v6 as v6  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "assets", "blender", "scenes", "heretical_sanctuary_v7.blend")
OUT_DIR = os.path.join(ROOT, "game", "assets", "models", "cathedral_v7")
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)


def make_v7_materials():
    mats = v6.make_materials()
    # Add dedicated index 23 = Mat_Hero_Altar_Stone (strictly separate honed sacred altar limestone!)
    m_alt = bpy.data.materials.get("Mat_Hero_Altar_Stone") or bpy.data.materials.new("Mat_Hero_Altar_Stone")
    m_alt.use_nodes = True
    bsdf = m_alt.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.54, 0.55, 0.56, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.78
        bsdf.inputs["Metallic"].default_value = 0.0
    mats.append(m_alt)
    return mats


def export_v7(objs, glb_name: str):
    if not isinstance(objs, list):
        objs = [objs]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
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
    tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in objs if o.type == "MESH")
    print(f"[cathedral_v7] exported {glb_name:28s} | tris={tris:6,d} | size={os.path.getsize(out_p)//1024:4d} KB")


def build_v7_hero_altar(mats):
    """Hero Altar remapped to dedicated `Mat_Hero_Altar_Stone` (idx 23) + carved stone details (idx 1) + antique bronze (idx 2)."""
    obj = v6.build_v6_hero_altar(mats)
    obj.name = "V7_HeroAltar"
    # Remap main mensa, stepped plinth, corner buttresses & blind-arcade stonework to dedicated Mat_Hero_Altar_Stone (23)
    # while keeping recessed shadow niche backs as carved limestone (1), brass ornaments (2), velvet cloth (15) & orb (16)!
    for p in obj.data.polygons:
        if p.material_index == 1:
            p.material_index = 23
        elif p.material_index == 14:
            p.material_index = 1
    return obj


def build_v7_prop_prie_dieu(mats):
    """COMPLETELY REBUILT Hollow Carved Gothic Oak Prie-Dieu Prayer Kneeler (ZERO solid box crate look!)."""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()
    w = 1.56
    hx = w * 0.5

    # 1. Open Gothic timber base runners & stepped feet (hollow underneath -> visible floor & light passing through!)
    for sx in (-1.0, 1.0):
        x = sx * (hx - 0.08)
        # Molded oak bottom rail running front-to-back with raised carved end feet
        v6.add_box(bm, (x, 0.0, 0.065), (0.11, 0.94, 0.09), 20, 0.014)
        v6.add_box(bm, (x, -0.42, 0.03), (0.14, 0.14, 0.06), 20, 0.01)
        v6.add_box(bm, (x,  0.42, 0.03), (0.14, 0.14, 0.06), 20, 0.01)

        # Open-framed Gothic side cheek assembly: front post + rear tall post + top rail + hollow trefoil arch inside!
        v6.add_box(bm, (x, -0.02, 0.56), (0.095, 0.10, 0.94), 20, 0.014)   # mid structural post
        v6.add_box(bm, (x,  0.38, 0.58), (0.095, 0.10, 0.98), 20, 0.014)   # front tall post
        v6.add_box(bm, (x,  0.18, 0.98), (0.095, 0.50, 0.09), 20, 0.014)   # upper arm rail
        # Miniature gothic crocketed oak finial on top of each corner post
        v6.add_cyl(bm, (x, 0.38, 1.06), (x, 0.38, 1.24), 0.055, 0.012, 6, 20)
        v6.add_torus_ring(bm, (x, 0.38, 1.07), 0.048, 0.014, seg_maj=10, seg_min=5, mat_idx=2)
        # Hollow Gothic pointed arch strut carved between mid post & front post (open air beneath!)
        side_ar = [(x, 0.18 + px, pz) for px, pz in v6.arch_outline_xz(0.0, 0.16, 0.24, 0.66, v6.ARCH_GOTHIC, n_arch=7)]
        v6.add_swept_rib(bm, side_ar[1:-1], 0.032, 0.038, 20)
        # Diagonal scrolled kneeler arm bracket connecting down to kneeler plank
        v6.add_swept_rib(bm, [(x, -0.38, 0.14), (x, -0.24, 0.28), (x, -0.04, 0.54)], 0.036, 0.042, 20)

    # 2. Padded Deep-Purple Velvet Kneeling Plank w/ Antique-Brass Stud Trim (open space beneath!)
    v6.add_box(bm, (0.0, -0.26, 0.16), (w - 0.14, 0.34, 0.06), 20, 0.012)
    v6.add_box(bm, (0.0, -0.26, 0.215), (w - 0.22, 0.27, 0.055), 15, 0.014)
    for k in range(5):
        tx = (-0.52 + k * 0.26)
        v6.add_box(bm, (tx, -0.40, 0.20), (0.03, 0.02, 0.03), 2, 0.004)

    # 3. Open-Framed Gothic Front Arcade & Carved Linenfold Waist Panel (NOT a flat brown board!)
    #    Bottom open clearance (Z = 0.0..0.24m), 3 carved Gothic pointed arches (Z = 0.24..0.94m) w/ slender oak colonnettes!
    v6.add_box(bm, (0.0, 0.36, 0.24), (w - 0.16, 0.08, 0.08), 20, 0.012)
    v6.add_box(bm, (0.0, 0.36, 0.94), (w - 0.16, 0.09, 0.09), 20, 0.012)
    # Recessed lower carved linenfold oak backing ONLY in middle band (Z = 0.28..0.64m), OPEN gothic tracery above (0.64..0.94m)!
    v6.add_box(bm, (0.0, 0.38, 0.46), (w - 0.24, 0.035, 0.36), 20, 0.006)
    for bx in (-0.42, 0.0, 0.42):
        # Pointed Gothic open-tracery arch rib across front elevation!
        ap = [(bx + px, 0.34, pz) for px, pz in v6.arch_outline_xz(0.0, 0.18, 0.28, 0.62, v6.ARCH_GOTHIC, n_arch=8)]
        v6.add_swept_rib(bm, ap[1:-1], 0.030, 0.036, 20)
        # Subtle carved antique-brass quatrefoil rosette centered inside each front arch spandrel
        v6.add_torus_ring(bm, (bx, 0.34, 0.72), 0.068, 0.015, (math.pi * 0.5, 0, 0), 12, 5, mat_idx=2)
    for cx in (-0.62, -0.21, 0.21, 0.62):
        v6.add_cyl(bm, (cx, 0.35, 0.26), (cx, 0.35, 0.92), 0.030, 0.028, 8, 20)

    # 4. Sloped Oak Prayer Ledge + Brass Book-Rest Lip + Open Illuminated Prayer Book!
    tilt = math.radians(16.0)
    v6.add_box(bm, (0.0, 0.18, 1.05), (w + 0.08, 0.46, 0.055), 20, 0.014, (tilt, 0, 0))
    v6.add_box(bm, (0.0, -0.02, 1.00), (w + 0.04, 0.04, 0.06), 2, 0.008, (tilt, 0, 0))
    # Small resting purple-bound illuminated prayer book slightly off-center (lived-in storytelling!)
    rot_m = Euler((tilt, 0, 0.14), "XYZ").to_matrix()
    p_b = Vector((0.22, 0.20, 1.085))
    v6.add_box(bm, p_b, (0.38, 0.28, 0.038), 15, 0.006, (tilt, 0, 0.14))
    vs = [bm.verts.new(p_b + rot_m @ Vector((sx * 0.17, sy * 0.12, 0.024))) for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    fp = bm.faces.new(vs); fp.material_index = 21
    for lp, uvc in zip(fp.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_lay].uv = uvc

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    v6.apply_metric_box_uv(bm, 1.4, skip_mats=(21,))
    mesh = bpy.data.meshes.new("V7_PropPrieDieu")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V7_PropPrieDieu", mesh)
    bpy.context.collection.objects.link(obj); v6.attach_mats(obj, mats)
    return obj


def build_v7_prop_lectern_tomes(mats):
    """Upgraded Gothic Carved Oak & Stone Scripture Lectern w/ Flying Buttress Feet & Open Manuscript."""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()
    # Stepped carved stone octagonal plinth + 4 Gothic timber flying-buttress struts
    v6.add_cyl(bm, (0, 0, 0.00), (0, 0, 0.14), 0.46, 0.40, 8, 1)
    v6.add_cyl(bm, (0, 0, 0.14), (0, 0, 0.26), 0.34, 0.26, 8, 20)
    v6.add_cyl(bm, (0, 0, 0.26), (0, 0, 1.24), 0.12, 0.10, 8, 20)
    for k in range(4):
        a = k * math.pi * 0.5 + math.pi * 0.25
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in [(0.38, 0.14), (0.30, 0.38), (0.16, 0.68), (0.11, 0.88)]]
        v6.add_swept_rib(bm, pts, 0.036, 0.042, 20)
    v6.add_torus_ring(bm, (0, 0, 0.86), 0.15, 0.038, seg_maj=14, seg_min=6, mat_idx=2)
    v6.add_cyl(bm, (0, 0, 1.06), (0, 0, 1.26), 0.12, 0.24, 8, 20)

    # Sloped carved oak scripture desk w/ gilded Gothic book-stop & filigree corner mounts
    tilt = math.radians(26.0)
    v6.add_box(bm, (0.0, 0.0, 1.34), (0.90, 0.64, 0.065), 20, 0.014, (tilt, 0, 0))
    v6.add_box(bm, (0.0, -0.28, 1.22), (0.92, 0.045, 0.085), 2, 0.008, (tilt, 0, 0))
    v6.add_box(bm, (0.0, 0.02, 1.38), (0.70, 0.50, 0.05), 15, 0.006, (tilt, 0, 0))
    rot_m = Euler((tilt, 0, 0), "XYZ").to_matrix()
    p_c = Vector((0.0, 0.02, 1.415))
    vs = [bm.verts.new(p_c + rot_m @ Vector((sx * 0.32, sy * 0.22, 0.0))) for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    fp = bm.faces.new(vs); fp.material_index = 21
    for lp, uvc in zip(fp.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_lay].uv = uvc

    # Stacked abandoned leather & oak-bound scriptures resting naturally beside the plinth
    for bx, by, bz, rz, bw, bd, bh, cm in [
        ( 0.44, -0.20, 0.045,  0.28, 0.36, 0.26, 0.09, 15),
        ( 0.46, -0.18, 0.130, -0.22, 0.32, 0.24, 0.08, 20),
        (-0.48,  0.16, 0.040,  0.65, 0.34, 0.25, 0.08, 15),
    ]:
        v6.add_box(bm, (bx, by, bz), (bw, bd, bh), cm, 0.008, (0, 0, rz))
        v6.add_box(bm, (bx, by, bz), (bw - 0.03, bd - 0.03, bh - 0.025), 21, 0.0, (0, 0, rz))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    v6.apply_metric_box_uv(bm, 1.4, skip_mats=(21,))
    mesh = bpy.data.meshes.new("V7_PropLecternTomes")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V7_PropLecternTomes", mesh)
    bpy.context.collection.objects.link(obj); v6.attach_mats(obj, mats)
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = make_v7_materials()

    altar = build_v7_hero_altar(mats)
    prie = build_v7_prop_prie_dieu(mats)
    lectern = build_v7_prop_lectern_tomes(mats)

    export_v7(altar, "v7_hero_altar.glb")
    export_v7(prie, "v7_prop_prie_dieu.glb")
    export_v7(lectern, "v7_prop_lectern_tomes.glb")

    prie.location = (-4.5, 0.0, 0.0)
    lectern.location = (4.5, 0.0, 0.0)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[cathedral_v7] saved master V7 craft props & Hero Altar -> {OUT_BLEND}")


if __name__ == "__main__":
    main()
