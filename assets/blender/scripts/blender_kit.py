"""Shared Blender 4.5 architectural modeling, material, UV, and EEVEE preview toolkit.

Provides genuine Blender modeling primitives (lathe/spin turned stone & metal profiles,
Bezier/poly curve molded rib sweeps, sculpted Gothic acanthus leaves, chipped beveled stone,
exact world-space texel-density UVs, and EEVEE clay/shaded asset inspection renders).
"""
import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TEX_DIR = os.path.join(ROOT, "game", "assets", "textures")
MODELS_BLEND_DIR = os.path.join(ROOT, "assets", "blender", "models")
SCENES_BLEND_DIR = os.path.join(ROOT, "assets", "blender", "scenes")
GLB_OUT_DIR = os.path.join(ROOT, "game", "assets", "models")
PREVIEW_DIR = os.path.join(ROOT, "reviews", "screenshots", "blender_assets")

TEXEL_WORLD_TILE = 4.0  # 128px @ 32px/m


def g2b(gx, gy, gz):
    """Godot Y-up (X right, Y up, Z toward camera) -> Blender Z-up (X right, Y back, Z up)."""
    return Vector((gx, -gz, gy))


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    return scene


def ensure_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def load_image_nearest(filename, colorspace="sRGB"):
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def make_pbr_mat(
    name,
    albedo_file=None,
    normal_file=None,
    rough_file=None,
    base_color=None,
    roughness=0.78,
    metallic=0.0,
    emission=None,
    alpha_clip=False,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if base_color is not None:
        bsdf.inputs["Base Color"].default_value = base_color
    if albedo_file:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = load_image_nearest(albedo_file, "sRGB")
        t.interpolation = "Closest"
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if alpha_clip:
            nt.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
            if hasattr(mat, "blend_method"):
                mat.blend_method = "CLIP"
    if normal_file:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = load_image_nearest(normal_file, "Non-Color")
        tn.interpolation = "Closest"
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.85
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if rough_file:
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.image = load_image_nearest(rough_file, "Non-Color")
        tr.interpolation = "Closest"
        nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = emission[0]
        bsdf.inputs["Emission Strength"].default_value = emission[1]
    return mat


def apply_box_uv(obj, tile_meters=TEXEL_WORLD_TILE):
    """World/local consistent triplanar UV projection at strict pixel-art texel density."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify()
    inv = 1.0 / tile_meters
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv].uv = (co.x * inv, co.y * inv)
            elif ay >= ax and ay >= az:
                loop[uv].uv = (co.x * inv, co.z * inv)
            else:
                loop[uv].uv = (co.y * inv, co.z * inv)
    bm.to_mesh(obj.data)
    bm.free()


def set_smooth_by_angle(obj, angle_deg=38.0):
    """Clean architectural shading (flat crisp stone bevels, smooth curved shafts)."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    thresh = math.radians(angle_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            ang = e.calc_face_angle(0.0)
            if ang > thresh:
                e.smooth = False
        else:
            e.smooth = False
    bm.to_mesh(mesh)
    bm.free()


def finish_bmesh(name, bm, mat, collection=None, tile_meters=TEXEL_WORLD_TILE, auto_uv=True, smooth_angle=38.0):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    if collection is not None:
        collection.objects.link(obj)
    else:
        bpy.context.scene.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    if auto_uv:
        apply_box_uv(obj, tile_meters)
    set_smooth_by_angle(obj, smooth_angle)
    return obj


def add_lathe_profile(bm, profile_rz, segments=16, center_g=(0.0, 0.0, 0.0), cap_ends=True):
    """Revolve a 2D (radius, godot_y) molding profile cleanly around vertical axis!
    Creates authentic turned Gothic plinths, balusters, capitals, bobeches, and candles.
    """
    cx, cy, cz = center_g
    rings = []
    for r, py in profile_rz:
        ring = []
        for s in range(segments):
            ang = (s / float(segments)) * math.pi * 2.0
            gx = cx + math.cos(ang) * r
            gz = cz + math.sin(ang) * r
            ring.append(bm.verts.new(g2b(gx, cy + py, gz)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0 = rings[i]
        r1 = rings[i + 1]
        for s in range(segments):
            sn = (s + 1) % segments
            try:
                bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
            except ValueError:
                pass
    if cap_ends and len(rings) >= 2:
        try:
            bm.faces.new(list(reversed(rings[0])))
        except ValueError:
            pass
        try:
            bm.faces.new(rings[-1])
        except ValueError:
            pass


def add_swept_molding(bm, path_pts_g, profile_2d, closed_path=False, closed_profile=True):
    """Sweep a custom 2D cross-section molding profile [(u_side, v_normal), ...] along a 3D Godot path!
    Used for Gothic roll-molded archivolts, curved S-scroll candelabra arms, chamfered vault ribs, and tracery!
    """
    n_pts = len(path_pts_g)
    if n_pts < 2:
        return
    pts = [Vector(p) for p in path_pts_g]
    rings = []
    prev_up = Vector((0.0, 0.0, 1.0))

    for i, pt in enumerate(pts):
        if closed_path:
            tang = (pts[(i + 1) % n_pts] - pts[(i - 1) % n_pts]).normalized()
        elif i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == n_pts - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i + 1] - pts[i - 1]).normalized()

        # Frame perpendicular to tangent: prefer Z as depth axis when path lies in XY plane
        side = Vector((0.0, 0.0, 1.0))
        if abs(tang.dot(side)) > 0.92:
            side = Vector((1.0, 0.0, 0.0))
        normal = side.cross(tang).normalized()
        side = tang.cross(normal).normalized()

        ring = []
        for u, v in profile_2d:
            p_world = pt + side * u + normal * v
            ring.append(bm.verts.new(g2b(p_world.x, p_world.y, p_world.z)))
        rings.append(ring)

    n_prof = len(profile_2d)
    seg_count = n_pts if closed_path else n_pts - 1
    for i in range(seg_count):
        r0 = rings[i]
        r1 = rings[(i + 1) % n_pts]
        p_count = n_prof if closed_profile else n_prof - 1
        for j in range(p_count):
            jn = (j + 1) % n_prof
            try:
                bm.faces.new([r0[j], r1[j], r1[jn], r0[jn]])
            except ValueError:
                pass
    if not closed_path and closed_profile:
        try:
            bm.faces.new(list(reversed(rings[0])))
            bm.faces.new(rings[-1])
        except ValueError:
            pass


def add_beveled_stone_block(bm, x0, x1, y0, y1, z0, z1, bevel_w=0.025, segments=2):
    """Create a chamfered/beveled stone ashlar block (never razor-sharp CG cube edges!)."""
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    m = Matrix.Translation(g2b(cx, cy, cz)) @ Matrix.Diagonal((sx, sz, sy, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    verts = ret["verts"]
    edges = list({e for v in verts for e in v.link_edges})
    bw = min(bevel_w, min(sx, sy, sz) * 0.22)
    if bw > 0.002:
        bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=bw,
            offset_type="OFFSET",
            segments=segments,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
        )


def lancet_half_width(u_y, spring_ratio=0.57):
    if u_y <= spring_ratio:
        return 1.0
    t = min(1.0, max(0.0, (u_y - spring_ratio) / max(1e-5, 1.0 - spring_ratio)))
    rad = max(0.0, 4.0 - (t * math.sqrt(3.0)) ** 2)
    return max(0.0, math.sqrt(rad) - 1.0)


def save_and_export(blend_path, glb_path=None, export_objs=None):
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[blender] saved {blend_path}")
    if glb_path:
        os.makedirs(os.path.dirname(glb_path), exist_ok=True)
        bpy.ops.object.select_all(action="DESELECT")
        if export_objs is not None:
            for o in export_objs:
                o.select_set(True)
            use_sel = True
        else:
            for o in bpy.data.objects:
                if o.type == "MESH":
                    o.select_set(True)
            use_sel = True
        bpy.ops.export_scene.gltf(
            filepath=glb_path,
            export_format="GLB",
            use_selection=use_sel,
            export_apply=True,
            export_yup=True,
            export_texcoords=True,
            export_normals=True,
            export_materials="EXPORT",
        )
        print(f"[blender] exported {glb_path} ({os.path.getsize(glb_path)} bytes)")


def render_asset_preview(out_name, cam_pos_g, target_g, width=800, height=800, lens=50.0):
    """Render a crisp studio-lit Blender EEVEE inspection shot of the modular asset."""
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.filepath = os.path.join(PREVIEW_DIR, out_name)
    scene.render.image_settings.file_format = "PNG"

    # Subtle studio dark violet background so stone & gold silhouette pops cleanly
    world = bpy.data.worlds.new("PreviewWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.04, 0.035, 0.06, 1.0)
    bg.inputs["Strength"].default_value = 0.6
    scene.world = world

    # Camera
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = lens
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_pos = g2b(*cam_pos_g)
    target = g2b(*target_g)
    cam_obj.location = cam_pos
    cam_obj.rotation_euler = (target - cam_pos).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    # 3-point warm/cool Gothic key-rim-fill lighting for honest geometry inspection
    lights = []
    for lname, lpos, energy, col, rad in [
        ("KeyLight", (cam_pos_g[0] + 4.5, cam_pos_g[1] + 5.0, cam_pos_g[2] + 3.0), 420.0, (1.0, 0.90, 0.78), 1.8),
        ("RimLight", (target_g[0] - 5.0, target_g[1] + 4.0, target_g[2] - 4.0), 340.0, (0.52, 0.58, 1.0), 1.6),
        ("FillLight", (target_g[0] - 3.5, target_g[1] + 1.5, cam_pos_g[2] + 2.0), 140.0, (0.68, 0.52, 0.95), 2.5),
    ]:
        ld = bpy.data.lights.new(lname, type="AREA")
        ld.energy = energy
        ld.color = col
        ld.size = rad
        lo = bpy.data.objects.new(lname, ld)
        scene.collection.objects.link(lo)
        lp = g2b(*lpos)
        lo.location = lp
        lo.rotation_euler = (target - lp).to_track_quat("-Z", "Y").to_euler()
        lights.append(lo)

    bpy.ops.render.render(write_still=True)
    print(f"[blender] preview saved: {scene.render.filepath}")

    # Clean temporary preview camera/lights so exported .blend stays pure!
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.worlds.remove(world, do_unlink=True)
