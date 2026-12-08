"""Render properly centered neutral studio clay inspections of all 8 HD Hero sculpts."""
import math
import os
import bpy
from mathutils import Vector

HY_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hy3d_hd"
TMP_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hy3d_hd_previews"
os.makedirs(TMP_DIR, exist_ok=True)


def setup_studio():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 640
    sc.render.resolution_y = 640
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.eevee.taa_render_samples = 8
    w = bpy.data.worlds.new("Studio")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.14, 0.14, 0.16, 1.0)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.48

    for nm, loc, energy, size, col in [
        ("Key", (2.2, -2.8, 2.4), 210, 1.8, (1.0, 0.98, 0.94)),
        ("Fill", (-2.6, -1.8, 1.2), 75, 2.6, (0.90, 0.94, 1.0)),
        ("Rim", (-0.6, 2.8, 2.2), 145, 1.6, (0.96, 0.98, 1.0)),
    ]:
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)


def make_clay():
    m = bpy.data.materials.new("NeutralClay")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 4
    ao.inputs["Distance"].default_value = 0.12
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.60
    mix.inputs["A"].default_value = (0.64, 0.62, 0.59, 1.0)
    nt.links.new(ao.outputs["AO"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.48
    return m


def render_part(name, angles):
    gp = os.path.join(HY_DIR, f"{name}.glb")
    if not os.path.exists(gp):
        print(f"[hd-clay] MISSING {name}")
        return
    setup_studio()
    bpy.ops.import_scene.gltf(filepath=gp)
    ms = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    bpy.context.view_layer.objects.active = ms[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj = ms[0]
    raw_polys = len(obj.data.polygons)
    # Decimate ONLY for ultra-fast preview rendering if > 350k faces (source .glb untouched!)
    if raw_polys > 350000:
        mod = obj.modifiers.new("PrevDec", "DECIMATE")
        mod.ratio = 280000.0 / raw_polys
        bpy.ops.object.modifier_apply(modifier="PrevDec")
    vs = [v.co for v in obj.data.vertices]
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    ctr = (mn + mx) * 0.5
    span = mx - mn
    sc = 1.65 / max(span.x, span.y, span.z, 1e-4)
    for v in obj.data.vertices:
        v.co = (v.co - ctr) * sc
    obj.data.update()
    obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    obj.data.materials.clear()
    obj.data.materials.append(make_clay())
    print(f"[hd-clay] {name}: raw_polys={raw_polys} prev_polys={len(obj.data.polygons)} norm_span={[round(d*sc,3) for d in span]}")

    cd = bpy.data.cameras.new("Cam")
    cd.lens = 55
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    for vname, loc in angles:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = os.path.join(TMP_DIR, f"{name}_{vname}.png")
        bpy.ops.render.render(write_still=True)


def main():
    jobs = [
        ("hd_hero_mv_body", [("front", (0, -2.8, 0.0)), ("qtr", (-1.8, -2.1, 0.25)), ("right", (-2.8, 0, 0.0)), ("back", (0, 2.8, 0.0))]),
        ("hd_hero_head_mv", [("front", (0, -2.5, 0.0)), ("qtr", (-1.5, -2.0, 0.15)), ("right", (-2.5, 0, 0.0))]),
        ("hd_hero_upper_armor", [("front", (0, -2.5, 0.0)), ("qtr", (-1.5, -2.0, 0.25))]),
        ("hd_hero_belt_gear", [("front", (0, -2.5, 0.0)), ("qtr", (-1.5, -2.0, 0.20))]),
        ("hd_hero_cloak_mantle", [("front", (0, -2.5, 0.0)), ("qtr", (1.4, -2.0, 0.25))]),
        ("hd_hero_sword_full", [("front", (0, -2.5, 0.0)), ("qtr", (-1.2, -2.1, 0.35))]),
        ("hd_hero_sword_guard", [("front", (0, -2.5, 0.0)), ("qtr", (-1.4, -2.0, 0.25))]),
        ("hd_hero_sword_pommel", [("front", (0, -2.5, 0.0)), ("qtr", (-1.4, -2.0, 0.25))]),
    ]
    for nm, angs in jobs:
        render_part(nm, angs)
    print("[hd-clay] DONE")


if __name__ == "__main__":
    main()
