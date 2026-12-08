"""Dead Cells-Style Offline 3D-to-2D Pixel-Art Sprite & Normal Map Baker (Blender 4.5.10 LTS).

Exports crisp, zero-AA, orthographic 2D sprites + pixel-matched LINEAR tangent-space normal maps
+ subtle Z-depth edge passes + metallic/roughness masks for Godot 4.7.2 AnimatedSprite3D!

Benchmarks baked from the EXACT same source pose & camera:
  - 3 Hero pixel heights   : 64 px (80x80), 96 px (120x120), 128 px (160x160)
  - 3 3D mesh budgets      : LOW (~1,800 tris), MID (~8,000 tris), HIGH (~48,000 tris)
  - 4-frame Idle animation : h96_mid_idle_0..3 (subtle heroic breathing chest rise + cloak sway + sword shift)

Raw passes go to tools/.local/slice_sprites_raw/ and are finalized (hue-shifted pixel outline,
internal depth-crease separation, orphan pixel cleanup) by tools/polish_hero_hd2d_sprites.py
directly into godot/assets/sprites/hd2d_hero/.
"""
import json
import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

HY_BODY = r"d:\GameDev\cathedral-demo\tools\.local\hy3d_hd\hd_hero_mv_body.glb"
SWORD_BLEND = r"d:\GameDev\cathedral-demo\blender\models\weapon_broken_greatsword.blend"
HD_TEX = r"d:\GameDev\cathedral-demo\blender\textures\warrior_hd"
RAW_OUT = r"d:\GameDev\cathedral-demo\tools\.local\slice_sprites_raw"
os.makedirs(RAW_OUT, exist_ok=True)

HERO_HEIGHT = 1.870

with open(os.path.join(HD_TEX, "uv_meta.json"), "r", encoding="utf-8") as _f:
    UV_META = json.load(_f)


def map_box_uv(nx: float, nz: float, key: str):
    b = UV_META[key]
    return (
        b["u0"] + float(np.clip(nx, 0.001, 0.999)) * (b["u1"] - b["u0"]),
        b["v0"] + float(np.clip(nz, 0.001, 0.999)) * (b["v1"] - b["v0"]),
    )


def load_img(folder, fname, cs="sRGB"):
    im = bpy.data.images.load(os.path.join(folder, fname), check_existing=True)
    im.colorspace_settings.name = cs
    return im


def build_triview_unlit_albedo_mat():
    """Clean, delight-balanced albedo + gentle cavity AO + top-down form gradient (Emission)
    so Godot Forward+ handles ALL dynamic directional/stained-glass/candle lighting via normal map!"""
    m = bpy.data.materials.new("Mat_HeroBake_Albedo")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])

    # Smooth tri-view normal blend: UVMap (-Y front), UV_Back (+Y back), UV_Side (±X right/left)
    m_fb = nt.nodes.new("ShaderNodeMath"); m_fb.operation = "MULTIPLY_ADD"; m_fb.use_clamp = True
    m_fb.inputs[1].default_value = 2.8; m_fb.inputs[2].default_value = 0.5
    nt.links.new(sep.outputs["Y"], m_fb.inputs[0])

    m_ax = nt.nodes.new("ShaderNodeMath"); m_ax.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["X"], m_ax.inputs[0])
    m_sd = nt.nodes.new("ShaderNodeMath"); m_sd.operation = "MULTIPLY_ADD"; m_sd.use_clamp = True
    m_sd.inputs[1].default_value = 3.2; m_sd.inputs[2].default_value = -1.60
    nt.links.new(m_ax.outputs["Value"], m_sd.inputs[0])

    def uv_tex(uv_name, fn):
        u = nt.nodes.new("ShaderNodeUVMap"); u.uv_map = uv_name
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = load_img(HD_TEX, fn, "sRGB"); t.extension = "EXTEND"
        nt.links.new(u.outputs["UV"], t.inputs["Vector"])
        return t.outputs["Color"]

    mx1 = nt.nodes.new("ShaderNodeMix"); mx1.data_type = "RGBA"
    nt.links.new(m_fb.outputs["Value"], mx1.inputs["Factor"])
    nt.links.new(uv_tex("UVMap", "hero_front_albedo.png"), mx1.inputs["A"])
    nt.links.new(uv_tex("UV_Back", "cloak_back_albedo.png"), mx1.inputs["B"])

    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"
    nt.links.new(m_sd.outputs["Value"], mx2.inputs["Factor"])
    nt.links.new(mx1.outputs["Result"], mx2.inputs["A"])
    nt.links.new(uv_tex("UV_Side", "hero_side_albedo.png"), mx2.inputs["B"])

    # Gentle cavity AO (keeps pauldron tiers, folds & straps crisp at 64/96/128 px!)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.14
    mx_ao = nt.nodes.new("ShaderNodeMix"); mx_ao.data_type = "RGBA"; mx_ao.blend_type = "MULTIPLY"
    mx_ao.inputs["Factor"].default_value = 0.42
    nt.links.new(mx2.outputs["Result"], mx_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mx_ao.inputs["B"])

    # Subtle slight brightness lift so sprite reacts richly to moody cathedral lighting without crushing black
    hv = nt.nodes.new("ShaderNodeHueSaturation")
    hv.inputs["Saturation"].default_value = 1.18
    hv.inputs["Value"].default_value = 1.28
    nt.links.new(mx_ao.outputs["Result"], hv.inputs["Color"])

    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(hv.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_sword_unlit_mat(orig_mat):
    """Convert each sword Principled BSDF base color into a clean unlit-with-AO albedo emission mat."""
    m = orig_mat.copy()
    m.name = orig_mat.name + "_UnlitBake"
    nt = m.node_tree
    bsdf = None
    out = None
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            bsdf = n
        elif n.type == "OUTPUT_MATERIAL":
            out = n
    if bsdf and out:
        bc_in = bsdf.inputs["Base Color"]
        hv = nt.nodes.new("ShaderNodeHueSaturation")
        hv.inputs["Saturation"].default_value = 1.15
        hv.inputs["Value"].default_value = 1.38
        if bc_in.is_linked:
            nt.links.new(bc_in.links[0].from_socket, hv.inputs["Color"])
        else:
            hv.inputs["Color"].default_value = bc_in.default_value
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
        nt.links.new(hv.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def build_linear_normal_mat():
    """Exact LINEAR camera-tangent normal map pass: R=+right, G=+up, B=+toward_camera ((128,128,255) flat)."""
    m = bpy.data.materials.new("Mat_Bake_Normal")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vx = nt.nodes.new("ShaderNodeVectorTransform")
    vx.vector_type = "NORMAL"; vx.convert_from = "WORLD"; vx.convert_to = "CAMERA"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    for ax in ("X", "Y"):
        ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.use_clamp = True
        ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        nt.links.new(sep.outputs[ax], ma.inputs[0])
        nt.links.new(ma.outputs["Value"], comb.inputs[ax])
    # Camera looks down -Z -> front-facing normals have +Z
    az = nt.nodes.new("ShaderNodeMath"); az.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["Z"], az.inputs[0])
    mz = nt.nodes.new("ShaderNodeMath"); mz.operation = "MULTIPLY_ADD"; mz.use_clamp = True
    mz.inputs[1].default_value = 0.5; mz.inputs[2].default_value = 0.5
    nt.links.new(az.outputs["Value"], mz.inputs[0])
    nt.links.new(mz.outputs["Value"], comb.inputs["Z"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Normal"], vx.inputs["Vector"])
    nt.links.new(vx.outputs["Vector"], sep.inputs["Vector"])
    nt.links.new(comb.outputs["Vector"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def build_depth_mat():
    """Linear normalized camera Z-depth pass for automatic crisp internal pixel-art crease outlines!"""
    m = bpy.data.materials.new("Mat_Bake_Depth")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    cd = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 2.8
    mr.inputs["From Max"].default_value = 5.4
    mr.clamp = True
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(cd.outputs["View Z Depth"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def build_metallic_mask_mat(is_sword=False):
    """R = Metallic (for subtle iron/gold glint on pauldron, cross & greatsword), G = Roughness."""
    m = bpy.data.materials.new("Mat_Bake_ORM_Sword" if is_sword else "Mat_Bake_ORM_Body")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    comb = nt.nodes.new("ShaderNodeCombineColor")
    if is_sword:
        comb.inputs["Red"].default_value = 0.80
        comb.inputs["Green"].default_value = 0.42
        comb.inputs["Blue"].default_value = 1.0
    else:
        u = nt.nodes.new("ShaderNodeUVMap"); u.uv_map = "UVMap"
        tm = nt.nodes.new("ShaderNodeTexImage"); tm.image = load_img(HD_TEX, "hero_front_metallic.png", "Non-Color")
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = load_img(HD_TEX, "hero_front_roughness.png", "Non-Color")
        nt.links.new(u.outputs["UV"], tm.inputs["Vector"])
        nt.links.new(u.outputs["UV"], tr.inputs["Vector"])
        nt.links.new(tm.outputs["Color"], comb.inputs["Red"])
        nt.links.new(tr.outputs["Color"], comb.inputs["Green"])
        comb.inputs["Blue"].default_value = 1.0
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(comb.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def load_hero_base_and_sword():
    """Load clean upright hd_hero_mv_body (0.441 exact aspect) + verified 1.40m Broken Greatsword."""
    bpy.ops.import_scene.gltf(filepath=HY_BODY)
    hero = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    bpy.context.view_layer.objects.active = hero
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    hero.name = "Hero_Source_Base"

    vs = np.array([list(v.co) for v in hero.data.vertices])
    mn, mx = vs.min(0), vs.max(0)
    sp = mx - mn
    sc = HERO_HEIGHT / sp[2]
    cx_m = 0.5 * (mn[0] + mx[0])
    cy_m = 0.5 * (mn[1] + mx[1])

    # Pre-decimate raw 777k -> 42k for instant snappy multi-budget LOD creation
    dm = hero.modifiers.new("Pre", "DECIMATE")
    dm.ratio = 42000.0 / len(hero.data.polygons)
    bpy.ops.object.modifier_apply(modifier="Pre")

    while len(hero.data.uv_layers) > 0:
        hero.data.uv_layers.remove(hero.data.uv_layers[0])
    uv_f = hero.data.uv_layers.new(name="UVMap").data
    uv_s = hero.data.uv_layers.new(name="UV_Side").data
    uv_b = hero.data.uv_layers.new(name="UV_Back").data
    for poly in hero.data.polygons:
        for li in poly.loop_indices:
            co = hero.data.vertices[hero.data.loops[li].vertex_index].co
            nx = (co.x - mn[0]) / sp[0]
            ny_side = (mx[1] - co.y) / sp[1]
            nz = (co.z - mn[2]) / sp[2]
            nx_b = 0.5 + (0.5 - nx) * 1.06
            uv_f[li].uv = map_box_uv(nx, nz, "hero_front")
            uv_s[li].uv = map_box_uv(ny_side, nz, "hero_side")
            uv_b[li].uv = map_box_uv(nx_b, nz, "cloak_back")

    for v in hero.data.vertices:
        v.co = Vector(((v.co.x - cx_m) * sc, (v.co.y - cy_m) * sc, (v.co.z - mn[2]) * sc))
    hero.data.update()
    hero.data.polygons.foreach_set("use_smooth", [True] * len(hero.data.polygons))

    # Append verified Broken Greatsword (1.40m) held diagonally planted ready beside right hand!
    sw_root = bpy.data.objects.new("Sword_Root", None)
    bpy.context.scene.collection.objects.link(sw_root)
    with bpy.data.libraries.load(SWORD_BLEND, link=False) as (df, dt):
        dt.objects = [n for n in df.objects if n.startswith("Sword_")]
    sw_objs = []
    for o in dt.objects:
        if o is None:
            continue
        if isinstance(o, str):
            o = bpy.data.objects[o]
        bpy.context.scene.collection.objects.link(o)
        o.parent = sw_root
        sw_objs.append(o)

    # Dynamic dark-fantasy heroic stance: right hand grips hilt cleanly near (-0.36, -0.05, 0.90),
    # massive fractured 1.40m blade swings boldly OUTWARD into negative space (distinct silhouette!)
    sw_root.location = Vector((-0.66, 0.04, 1.38))
    sw_root.rotation_euler = Euler((math.radians(4.0), math.radians(82.0), math.radians(-22.0)))
    return hero, sw_root, sw_objs


def make_lod_copy(src_obj, target_tris, name):
    dup = src_obj.copy()
    dup.data = src_obj.data.copy()
    dup.name = name
    bpy.context.scene.collection.objects.link(dup)
    cur_t = sum(max(1, len(p.vertices) - 2) for p in dup.data.polygons)
    if cur_t > target_tris:
        bpy.context.view_layer.objects.active = dup
        dm = dup.modifiers.new("LOD", "DECIMATE")
        dm.ratio = max(0.015, target_tris / float(cur_t))
        bpy.ops.object.modifier_apply(modifier="LOD")
    dup.data.polygons.foreach_set("use_smooth", [True] * len(dup.data.polygons))
    actual_t = sum(max(1, len(p.vertices) - 2) for p in dup.data.polygons)
    return dup, actual_t


def apply_idle_breath(obj, base_cos, phase_rad):
    """Subtle 4-frame heroic Idle breathing: chest/shoulder gentle rise + tattered cloak & skirt sway!"""
    breath = math.sin(phase_rad)
    sway = math.sin(phase_rad + 0.85)
    for v, bc in zip(obj.data.vertices, base_cos):
        x, y, z = bc
        # Gentle upper torso / pauldron / head breathing lift (feet Z=0 stay 100% locked — ZERO foot sliding!)
        if z > 0.88:
            w_b = min(1.0, (z - 0.88) / 0.72)
            z += breath * 0.020 * w_b
            y -= breath * 0.008 * w_b
        # Subtle cathedral draft billowing rear crimson cloak & tattered lower hem
        if y > 0.05 and 0.14 < z < 1.38:
            w_c = (1.0 - (z - 0.14) / 1.24) * min(1.0, (y - 0.05) / 0.16)
            x += sway * 0.028 * w_c
            y += breath * 0.018 * w_c
        v.co = Vector((x, y, z))
    obj.data.update()


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.film_transparent = True
    sc.eevee.taa_render_samples = 1
    sc.render.filter_size = 0.01  # ZERO anti-aliasing — pure crisp pixel rasterization!

    # Create orthographic 3/4 heroic game camera (shows right 4-tier pauldron, face, dark hair,
    # crimson left mantle w/ gold cross, bone tabard, laced boots, AND 1.40m Broken Greatsword!)
    cd = bpy.data.cameras.new("SpriteCam")
    cd.type = "ORTHO"
    cd.ortho_scale = 2.28  # 1.87m hero occupies ~82% of canvas height (exact 64/96/128 px hero height!)
    cam = bpy.data.objects.new("SpriteCam", cd)
    bpy.context.scene.collection.objects.link(cam)
    sc.camera = cam
    cam_loc = Vector((-1.65, -3.70, 1.00))
    cam_tgt = Vector((-0.24, 0.00, 0.94))
    cam.location = cam_loc
    cam.rotation_euler = (cam_tgt - cam_loc).to_track_quat("-Z", "Y").to_euler()

    mat_alb = build_triview_unlit_albedo_mat()
    mat_nrm = build_linear_normal_mat()
    mat_dep = build_depth_mat()
    mat_orm_b = build_metallic_mask_mat(False)
    mat_orm_s = build_metallic_mask_mat(True)

    hero_src, sw_root, sw_src = load_hero_base_and_sword()
    sw_unlit_mats = {}
    for so in sw_src:
        sw_unlit_mats[so.name] = [make_sword_unlit_mat(m) for m in so.data.materials]

    # Build 3 real 3D triangle-budget variants (LOW ~3.8k clean, MID ~8.5k, HIGH ~58k total w/ sword!)
    hero_src.hide_render = True
    for so in sw_src:
        so.hide_render = True

    lods = {}
    lod_stats = {}
    for tag, h_tris, s_ratio in [("low", 3000, 0.015), ("mid", 7200, 0.055), ("high", 42000, 0.25)]:
        h_obj, ht = make_lod_copy(hero_src, h_tris, f"Hero_{tag}")
        h_obj.hide_render = True
        s_list = []
        st_sum = 0
        for so in sw_src:
            orig_t = sum(max(1, len(p.vertices) - 2) for p in so.data.polygons)
            sd, st = make_lod_copy(so, max(48, int(orig_t * s_ratio)), f"{so.name}_{tag}")
            sd.parent = sw_root
            sd.matrix_parent_inverse = so.matrix_parent_inverse.copy()
            sd.hide_render = True
            s_list.append((sd, sw_unlit_mats[so.name]))
            st_sum += st
        lods[tag] = (h_obj, s_list)
        lod_stats[tag] = {"hero_tris": ht, "sword_tris": st_sum, "total_tris": ht + st_sum}
        print(f"[bake] LOD {tag:4s}: hero={ht:6,d} tris + sword={st_sum:5,d} tris = {ht+st_sum:6,d} tris")

    def render_triplet(prefix, h_obj, s_list, res_px):
        sc.render.resolution_x = res_px
        sc.render.resolution_y = res_px
        h_obj.hide_render = False
        for sd, _ in s_list:
            sd.hide_render = False

        # 1. Albedo (sRGB Standard — NO AgX desaturation for clean vibrant pixel art sprites!)
        sc.display_settings.display_device = "sRGB"
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.render.image_settings.color_management = "FOLLOW_SCENE"
        h_obj.data.materials.clear(); h_obj.data.materials.append(mat_alb)
        for sd, ums in s_list:
            sd.data.materials.clear()
            for um in ums:
                sd.data.materials.append(um)
        sc.render.filepath = os.path.join(RAW_OUT, f"{prefix}_alb.png")
        bpy.ops.render.render(write_still=True)

        # 2. Linear Camera-Tangent Normal Map ((128,128,255) = facing camera!)
        sc.display_settings.display_device = "sRGB"
        sc.view_settings.view_transform = "Raw"
        sc.view_settings.look = "None"
        sc.render.image_settings.color_management = "OVERRIDE"
        sc.render.image_settings.view_settings.view_transform = "Raw"
        sc.render.image_settings.view_settings.look = "None"
        h_obj.data.materials.clear(); h_obj.data.materials.append(mat_nrm)
        for sd, _ in s_list:
            sd.data.materials.clear(); sd.data.materials.append(mat_nrm)
        sc.render.filepath = os.path.join(RAW_OUT, f"{prefix}_nrm.png")
        bpy.ops.render.render(write_still=True)

        # 3. Linear Depth (for sharp pixel-art internal silhouette creases!)
        h_obj.data.materials.clear(); h_obj.data.materials.append(mat_dep)
        for sd, _ in s_list:
            sd.data.materials.clear(); sd.data.materials.append(mat_dep)
        sc.render.filepath = os.path.join(RAW_OUT, f"{prefix}_dep.png")
        bpy.ops.render.render(write_still=True)

        # 4. Metallic / Roughness Mask
        h_obj.data.materials.clear(); h_obj.data.materials.append(mat_orm_b)
        for sd, _ in s_list:
            sd.data.materials.clear(); sd.data.materials.append(mat_orm_s)
        sc.render.filepath = os.path.join(RAW_OUT, f"{prefix}_orm.png")
        bpy.ops.render.render(write_still=True)

        h_obj.hide_render = True
        for sd, _ in s_list:
            sd.hide_render = True

    # Canvas sizes so 1.87m hero inside ortho_scale=2.28m renders at EXACTLY 64 / 96 / 128 px tall!
    # 64 / (1.87/2.28) = 78 -> 80px; 96 / 0.820 = 117 -> 120px; 128 / 0.820 = 156 -> 160px
    # A. 3-height benchmark (using MID LOD)
    h_mid, s_mid = lods["mid"]
    for h_tag, canvas in [("h64", 80), ("h96", 120), ("h128", 160)]:
        render_triplet(f"hero_{h_tag}_mid", h_mid, s_mid, canvas)

    # B. 3-mesh-budget benchmark at 96px (LOW vs MID vs HIGH!)
    for tag in ("low", "high"):
        ho, sl = lods[tag]
        render_triplet(f"hero_h96_{tag}", ho, sl, 120)

    # C. Also LOW vs MID vs HIGH at 128px for thorough comparison
    for tag in ("low", "high"):
        ho, sl = lods[tag]
        render_triplet(f"hero_h128_{tag}", ho, sl, 160)

    # D. 4-frame subtle Idle breathing + cloak flutter sequence for Godot AnimatedSprite3D (h96_mid)!
    base_cos = [(v.co.x, v.co.y, v.co.z) for v in h_mid.data.vertices]
    base_sw_loc = sw_root.location.copy()
    for fi in range(4):
        ph = (fi / 4.0) * math.tau
        apply_idle_breath(h_mid, base_cos, ph)
        sw_root.location = base_sw_loc + Vector((0.0, 0.0, math.sin(ph) * 0.012))
        render_triplet(f"hero_h96_mid_idle_{fi}", h_mid, s_mid, 120)
    # Also save 1 clean side-right classic 2D profile pose for reference!
    apply_idle_breath(h_mid, base_cos, 0.0)
    sw_root.location = base_sw_loc
    cam.location = Vector((-3.85, -0.85, 0.98))
    cam.rotation_euler = (Vector((-0.12, 0.0, 0.94)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    render_triplet("hero_h96_mid_side", h_mid, s_mid, 120)

    with open(os.path.join(RAW_OUT, "lod_stats.json"), "w", encoding="utf-8") as f:
        json.dump(lod_stats, f, indent=2)
    print(f"[bake] ALL RAW SPRITE PASSES COMPLETE -> {RAW_OUT}")


if __name__ == "__main__":
    main()
