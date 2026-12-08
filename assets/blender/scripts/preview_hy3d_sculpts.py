"""Render clean neutral-lit studio clay turntables of auxiliary Hunyuan3D sculpts."""
import math
import os
import bpy
from mathutils import Vector

OUT_DIR = r"d:\GameDev\cathedral-demo\screenshots\acceptance"
HY_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hy3d_out"
os.makedirs(OUT_DIR, exist_ok=True)


def reset():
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
    world = bpy.data.worlds.new("Studio")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.14, 0.14, 0.16, 1.0)
        bg.inputs[1].default_value = 0.55

    # Neutral 3-point studio clay lighting (NO purple/blue cast!)
    for nm, loc, rot, energy, size, col in [
        ("Key", (2.6, -3.2, 3.0), (54, 0, 38), 220, 1.8, (1.0, 0.97, 0.93)),
        ("Fill", (-3.0, -2.0, 1.8), (68, 0, -56), 80, 2.8, (0.90, 0.94, 1.0)),
        ("Rim", (-0.8, 3.4, 2.8), (122, 0, 165), 140, 1.6, (0.96, 0.97, 1.0)),
    ]:
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot)
        sc.collection.objects.link(lo)


def make_clay_mat():
    m = bpy.data.materials.new("StudioClay")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 4
    ao.inputs["Distance"].default_value = 0.16
    ao.inputs["Color"].default_value = (0.62, 0.60, 0.57, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.55
    mix.inputs["A"].default_value = (0.62, 0.60, 0.57, 1.0)
    nt.links.new(ao.outputs["AO"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.52
    bsdf.inputs["Metallic"].default_value = 0.0
    return m


def import_and_normalize(glb_path, target_max=1.80):
    bpy.ops.import_scene.gltf(filepath=glb_path)
    meshes = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    if not meshes:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bb = [Vector(c) for c in obj.bound_box]
    bmin = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    bmax = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    span = bmax - bmin
    sc = target_max / max(span.x, span.y, span.z, 1e-4)
    center_xy = Vector(((bmin.x + bmax.x) * 0.5, (bmin.y + bmax.y) * 0.5, bmin.z))
    for v in obj.data.vertices:
        v.co = (v.co - center_xy) * sc
    obj.data.update()
    # Smooth shading for clay sculpt inspection
    obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    clay = make_clay_mat()
    obj.data.materials.clear()
    obj.data.materials.append(clay)
    print(f"[clay] {os.path.basename(glb_path)}: verts={len(obj.data.vertices)} polys={len(obj.data.polygons)} dims={[round(d,3) for d in obj.dimensions]}")
    return obj


def point_cam(cam, loc, tgt):
    cam.location = loc
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def main():
    tmp_dir = r"d:\GameDev\cathedral-demo\tools\.local\hy3d_previews"
    os.makedirs(tmp_dir, exist_ok=True)
    jobs = [
        ("warrior_mv_ref", 1.87, [
            ("front", (0, -3.2, 0.94)),
            ("qtr", (-2.1, -2.5, 1.05)),
            ("right", (-3.2, 0, 0.94)),
            ("back", (0, 3.2, 0.94)),
            ("head", (-0.18, -0.78, 1.67)),
        ]),
        ("warrior_sword_mv", 1.45, [
            ("front", (0, -2.4, 0.20)),
            ("qtr", (-1.4, -1.9, 0.45)),
        ]),
        ("part_guard_sculpt", 0.90, [
            ("front", (0, -1.6, 0.25)),
            ("qtr", (-1.0, -1.3, 0.45)),
        ]),
        ("part_pommel_sculpt", 0.80, [
            ("front", (0, -1.5, 0.35)),
            ("qtr", (-0.9, -1.2, 0.52)),
        ]),
    ]
    for name, tmax, views in jobs:
        gp = os.path.join(HY_DIR, f"{name}.glb")
        if not os.path.exists(gp):
            print(f"[clay] MISSING {gp}")
            continue
        reset()
        obj = import_and_normalize(gp, tmax)
        cd = bpy.data.cameras.new("Cam")
        cd.lens = 55
        cam = bpy.data.objects.new("Cam", cd)
        bpy.context.scene.collection.objects.link(cam)
        bpy.context.scene.camera = cam
        mid_z = obj.dimensions.z * 0.5
        for vname, loc in views:
            tgt = (0, 0, 1.65) if vname == "head" else (0, 0, mid_z)
            point_cam(cam, loc, tgt)
            bpy.context.scene.render.filepath = os.path.join(tmp_dir, f"{name}_{vname}.png")
            bpy.ops.render.render(write_still=True)
    print("[clay] ALL PREVIEWS RENDERED")


if __name__ == "__main__":
    main()
