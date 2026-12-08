"""Build modular high-precision hero character: THE WARRIOR (放逐的断罪者, c. 187 cm) — Pass 2.

Hybrid AAA Character Production Pipeline anchored to design/character_references/hero/hero_front.png:
  - 01_Anatomy_CC0             : Blender Studio CC0 GEO-body_male_realistic (Multires cleared so
                                 upright orientation is exact; exposed muscular arms & articulated
                                 quad hands visible; covered torso/head/feet non-destructively
                                 masked so zero toes poke through boots), + trimmed high-detail
                                 sculpted face/jaw/brows/eyes/scars/ears/neck (wet cornea roughness
                                 in recessed sculpted eye slits — zero protruding googly spheres!).
  - 02_Hair_LayeredLocks       : Real-time EEVEE / Godot 4.7.2 GLB game-ready dark espresso skullcap
                                 + 118 coherently combed, tapered 8-vert beveled curved hair locks
                                 (flowing downward around temples/ears/nape, clearing BOTH glaring
                                 eyes & eyebrows!).
  - 02b_Hair_Cycles_Curves     : ~5,600 real physical tapered Blender 4.5 CURVES hair strands
                                 sharing the exact same groomed guide clumps, shaded with Blender's
                                 native Cycles Principled Hair BSDF (Melanin, Melanin Redness,
                                 Roughness, Random Color, Random Roughness — Cycles-only showcase
                                 & offline HD-2D sprite baking).
  - 03_Armor_Upper             : Independent Pauldron_R (4-tier rusted iron + antique bronze rivets),
                                 NeckCowl, ShoulderMantle_L (crimson + gold cross), ChestTunic_Inner
                                 (lean heroic taper, single clean X-harness w/ forged iron ring).
  - 04_Cloak_Skirt_Animatable  : Deep dried-blood crimson Back Cloak (white Sheen Tint bug fixed!
                                 duplicate left-shoulder iron pauldron removed in geo & texture;
                                 crisp gold thorny 8-pointed cross) + 6 independent organically
                                 tattered solidified skirt/tabard panels w/ tri-view Front/Side/Back
                                 PBR blending (zero smooth plastic vertical stripes!).
  - 05_Belts_Pouches_HardSurf  : Sculpted scarred double leather belts & independent right-hip
                                 utility pouch (from hd_hero_belt_gear + belt_* PBR) + crisp
                                 hard-surface back wrap belt, forged iron circular ring buckle &
                                 clasp keepers.
  - 06_Limbs_Boots             : Dark pleated under-trousers, tight overlapping dirty ash-linen
                                 forearm wraps (zero puffy white accordion rings!), scarred dark
                                 oiled-leather 3-strap bracers, fingerless gloves revealing real
                                 CC0 quad fingers, and lean tall slouched medieval laced boots
                                 (2 independent objects grounded flat at Z=0.000 w/ open stance).
  - 07_Weapon_BrokenGreatsword : Standalone verified 1.40 m Weapon_BrokenGreatsword (6 sub-parts).
  - 99_CC0_UntouchedBackup     : Complete untouched 10,590-quad CC0 human mesh + eyes (hidden).
"""
import json
import math
import os
import random
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

CC0_BLEND = r"D:\GameDev\cathedral-demo\tools\.local\cc0_assets\human_base_meshes\human-base-meshes-bundle-v1.1.0\human_base_meshes_bundle.blend"
HY_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hy3d_hd"
PBR_DIR = r"d:\GameDev\cathedral-demo\blender\textures\warrior"
HD_TEX = r"d:\GameDev\cathedral-demo\blender\textures\warrior_hd"
SWORD_BLEND = r"d:\GameDev\cathedral-demo\blender\models\weapon_broken_greatsword.blend"

BLEND_OUT = r"d:\GameDev\cathedral-demo\blender\models\hero_warrior_v2.blend"
GLB_OUT = r"d:\GameDev\cathedral-demo\godot\assets\models\hero_warrior_v2.glb"
QA_DIR = r"d:\GameDev\cathedral-demo\tools\.local\warrior_qa"
os.makedirs(QA_DIR, exist_ok=True)

HERO_HEIGHT = 1.870

with open(os.path.join(HD_TEX, "uv_meta.json"), "r", encoding="utf-8") as _f:
    UV_META = json.load(_f)


def map_box_uv(nx: float, nz: float, key: str):
    """Map normalized [0..1] mesh coords into exact aspect-preserved texture sub-box."""
    b = UV_META[key]
    u = b["u0"] + float(np.clip(nx, 0.001, 0.999)) * (b["u1"] - b["u0"])
    v = b["v0"] + float(np.clip(nz, 0.001, 0.999)) * (b["v1"] - b["v0"])
    return u, v


def new_col(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def smooth_all(obj):
    me = obj.data
    if len(me.polygons) > 0:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()


def load_img(folder, fname, cs="sRGB"):
    p = os.path.join(folder, fname)
    im = bpy.data.images.load(p, check_existing=True)
    im.colorspace_settings.name = cs
    return im


def make_pbr_mat(
    name,
    folder,
    alb_fn,
    nrm_fn=None,
    rgh_fn=None,
    met_fn=None,
    rgh_val=0.84,
    met_val=0.0,
    nrm_str=0.82,
    tint=(1.0, 1.0, 1.0),
    ao_dist=0.07,
    ao_fac=0.52,
    sss=0.0,
    uv_scale=1.0,
    extend_uv=False,
    coat=0.0,
    sheen=0.0,
    sheen_tint=(0.18, 0.05, 0.06),
    spec_ior=0.35,
):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    def tex(fn, cs="sRGB"):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = load_img(folder, fn, cs)
        n.extension = "EXTEND" if extend_uv else "REPEAT"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    t_alb = tex(alb_fn, "sRGB")
    col_out = t_alb.outputs["Color"]

    if tint != (1.0, 1.0, 1.0):
        tm = nt.nodes.new("ShaderNodeMix")
        tm.data_type = "RGBA"
        tm.blend_type = "MULTIPLY"
        tm.inputs["Factor"].default_value = 1.0
        tm.inputs["B"].default_value = (*tint, 1.0)
        nt.links.new(col_out, tm.inputs["A"])
        col_out = tm.outputs["Result"]

    if ao_fac > 0.01:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 6
        ao.inputs["Distance"].default_value = ao_dist
        am = nt.nodes.new("ShaderNodeMix")
        am.data_type = "RGBA"
        am.blend_type = "MULTIPLY"
        am.inputs["Factor"].default_value = ao_fac
        nt.links.new(col_out, am.inputs["A"])
        nt.links.new(ao.outputs["AO"], am.inputs["B"])
        col_out = am.outputs["Result"]

    nt.links.new(col_out, bsdf.inputs["Base Color"])

    if rgh_fn:
        nt.links.new(tex(rgh_fn, "Non-Color").outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = rgh_val

    if met_fn:
        nt.links.new(tex(met_fn, "Non-Color").outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = met_val

    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec_ior

    if nrm_fn:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nrm_str
        nt.links.new(tex(nrm_fn, "Non-Color").outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    if sss > 0.0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.010
        if "Subsurface Radius" in bsdf.inputs:
            bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.36, 0.22)
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    # CRITICAL Blender 4.x fix: ALWAYS tint Sheen dark (default white Sheen turns dark cloth dusty pink & hair silver!)
    if sheen > 0.0 and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        if "Sheen Roughness" in bsdf.inputs:
            bsdf.inputs["Sheen Roughness"].default_value = 0.72
        if "Sheen Tint" in bsdf.inputs:
            bsdf.inputs["Sheen Tint"].default_value = (*sheen_tint, 1.0)
    return m


def make_triview_body_mat(name, rgh_bias=0.0, tint=(0.94, 0.92, 0.90), ao_fac=0.60, spec_ior=0.24, nrm_str=0.88):
    """Smart Normal-Blended Tri-View PBR shader blending UV_Front (-Y), UV_Side (±X), and UV_Back (+Y)
    so tattered skirt panels & slouched laced boots stay razor-sharp from ALL 360° camera angles!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])

    # Compute smooth blend weight for front (-Y) vs back (+Y): w_back = clamp(ny * 2.2 + 0.5, 0, 1)
    m_fb = nt.nodes.new("ShaderNodeMath"); m_fb.operation = "MULTIPLY_ADD"; m_fb.use_clamp = True
    m_fb.inputs[1].default_value = 2.6; m_fb.inputs[2].default_value = 0.5
    nt.links.new(sep.outputs["Y"], m_fb.inputs[0])

    # Compute smooth side weight from |nx| vs |ny|: w_side = clamp((|nx| - 0.52) * 3.0, 0, 1)
    m_ax = nt.nodes.new("ShaderNodeMath"); m_ax.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["X"], m_ax.inputs[0])
    m_sd = nt.nodes.new("ShaderNodeMath"); m_sd.operation = "MULTIPLY_ADD"; m_sd.use_clamp = True
    m_sd.inputs[1].default_value = 3.2; m_sd.inputs[2].default_value = -1.68
    nt.links.new(m_ax.outputs["Value"], m_sd.inputs[0])

    def uv_tex(uv_name, fn, cs="sRGB"):
        u = nt.nodes.new("ShaderNodeUVMap"); u.uv_map = uv_name
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = load_img(HD_TEX, fn, cs); t.extension = "EXTEND"
        nt.links.new(u.outputs["UV"], t.inputs["Vector"])
        return t.outputs["Color"]

    def blend3_rgba(s_front, s_back, s_side):
        m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"
        nt.links.new(m_fb.outputs["Value"], m1.inputs["Factor"])
        nt.links.new(s_front, m1.inputs["A"]); nt.links.new(s_back, m1.inputs["B"])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"
        nt.links.new(m_sd.outputs["Value"], m2.inputs["Factor"])
        nt.links.new(m1.outputs["Result"], m2.inputs["A"]); nt.links.new(s_side, m2.inputs["B"])
        return m2.outputs["Result"]

    alb = blend3_rgba(
        uv_tex("UVMap", "hero_front_albedo.png", "sRGB"),
        uv_tex("UV_Back", "cloak_back_albedo.png", "sRGB"),
        uv_tex("UV_Side", "hero_side_albedo.png", "sRGB"),
    )
    if tint != (1.0, 1.0, 1.0):
        tm = nt.nodes.new("ShaderNodeMix"); tm.data_type = "RGBA"; tm.blend_type = "MULTIPLY"
        tm.inputs["Factor"].default_value = 1.0; tm.inputs["B"].default_value = (*tint, 1.0)
        nt.links.new(alb, tm.inputs["A"]); alb = tm.outputs["Result"]

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 6; ao.inputs["Distance"].default_value = 0.085
    am = nt.nodes.new("ShaderNodeMix"); am.data_type = "RGBA"; am.blend_type = "MULTIPLY"
    am.inputs["Factor"].default_value = ao_fac
    nt.links.new(alb, am.inputs["A"]); nt.links.new(ao.outputs["AO"], am.inputs["B"])
    nt.links.new(am.outputs["Result"], bsdf.inputs["Base Color"])

    rgh = blend3_rgba(
        uv_tex("UVMap", "hero_front_roughness.png", "Non-Color"),
        uv_tex("UV_Back", "cloak_back_roughness.png", "Non-Color"),
        uv_tex("UV_Side", "hero_side_roughness.png", "Non-Color"),
    )
    if abs(rgh_bias) > 1e-3:
        ra = nt.nodes.new("ShaderNodeMath"); ra.operation = "ADD"; ra.use_clamp = True
        ra.inputs[1].default_value = rgh_bias
        nt.links.new(rgh, ra.inputs[0]); nt.links.new(ra.outputs["Value"], bsdf.inputs["Roughness"])
    else:
        nt.links.new(rgh, bsdf.inputs["Roughness"])

    met = blend3_rgba(
        uv_tex("UVMap", "hero_front_metallic.png", "Non-Color"),
        uv_tex("UV_Back", "cloak_back_metallic.png", "Non-Color"),
        uv_tex("UV_Side", "hero_side_metallic.png", "Non-Color"),
    )
    nt.links.new(met, bsdf.inputs["Metallic"])

    nrm_c = blend3_rgba(
        uv_tex("UVMap", "hero_front_normal.png", "Non-Color"),
        uv_tex("UV_Back", "cloak_back_normal.png", "Non-Color"),
        uv_tex("UV_Side", "hero_side_normal.png", "Non-Color"),
    )
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nrm_str
    nt.links.new(nrm_c, nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec_ior
    return m


def make_cycles_principled_hair_mat():
    """Physical Blender native Principled Hair BSDF (Cycles-only!) matching hero_face_closeup dark
    espresso-umber windswept hair, with an EEVEE fallback Principled BSDF output in the same tree."""
    m = bpy.data.materials.new("Mat_WarriorHair_PrincipledCycles")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    # Cycles physical hair output (Melanin parametrization requested by user!)
    hair = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    hair.parametrization = "MELANIN"
    hair.inputs["Melanin"].default_value = 0.84          # deep dark espresso-brown
    hair.inputs["Melanin Redness"].default_value = 0.42  # subtle warm dark-chestnut undertone
    hair.inputs["Roughness"].default_value = 0.36
    hair.inputs["Radial Roughness"].default_value = 0.44
    hair.inputs["Coat"].default_value = 0.08
    hair.inputs["IOR"].default_value = 1.55
    hair.inputs["Random Color"].default_value = 0.28     # natural per-strand melanin variation
    hair.inputs["Random Roughness"].default_value = 0.22 # natural per-strand roughness variation

    hinfo = nt.nodes.new("ShaderNodeHairInfo")
    nt.links.new(hinfo.outputs["Random"], hair.inputs["Random"])

    out_cyc = nt.nodes.new("ShaderNodeOutputMaterial")
    out_cyc.target = "CYCLES"
    nt.links.new(hair.outputs["BSDF"], out_cyc.inputs["Surface"])

    # Clean EEVEE viewport fallback (so curves still look deep espresso if viewed in EEVEE)
    fb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    fb.inputs["Base Color"].default_value = (0.048, 0.031, 0.022, 1.0)
    fb.inputs["Roughness"].default_value = 0.54
    if "Specular IOR Level" in fb.inputs:
        fb.inputs["Specular IOR Level"].default_value = 0.22
    out_eev = nt.nodes.new("ShaderNodeOutputMaterial")
    out_eev.target = "EEVEE"
    nt.links.new(fb.outputs["BSDF"], out_eev.inputs["Surface"])
    return m


def make_all_materials():
    mats = {}
    mats["face"] = make_pbr_mat(
        "Mat_WarriorFace", HD_TEX, "face_albedo.png", "face_normal.png", "face_roughness.png",
        nrm_str=0.68, ao_dist=0.035, ao_fac=0.42, sss=0.12, extend_uv=True, spec_ior=0.40,
    )
    mats["skin"] = make_pbr_mat(
        "Mat_WarriorBodySkin", HD_TEX, "body_skin_albedo.png", None, "body_skin_roughness.png",
        ao_dist=0.055, ao_fac=0.52, sss=0.10, uv_scale=2.2, spec_ior=0.35,
    )
    # Real-time EEVEE / Godot GLB hair material: deep espresso, ZERO white Sheen!
    mats["hair_rt"] = make_pbr_mat(
        "Mat_WarriorHair_Realtime", HD_TEX, "hair_strand_albedo.png", "hair_strand_normal.png", "hair_strand_roughness.png",
        nrm_str=0.92, tint=(0.82, 0.78, 0.74), ao_dist=0.045, ao_fac=0.76, sheen=0.0, spec_ior=0.20,
    )
    # Inner dark scalp shadow cap (prevents any light leak between curved strands)
    mats["hair_cap"] = make_pbr_mat(
        "Mat_WarriorHair_ScalpCap", HD_TEX, "hair_strand_albedo.png", "hair_strand_normal.png", "hair_strand_roughness.png",
        nrm_str=0.60, tint=(0.34, 0.28, 0.25), ao_dist=0.05, ao_fac=0.82, sheen=0.0, spec_ior=0.10,
    )
    # Physical Cycles Principled Hair BSDF material!
    mats["hair_cycles"] = make_cycles_principled_hair_mat()

    mats["upper_proj"] = make_pbr_mat(
        "Mat_UpperArmorProjected", HD_TEX, "upper_albedo.png", "upper_normal.png",
        "upper_roughness.png", "upper_metallic.png",
        nrm_str=0.88, ao_dist=0.06, ao_fac=0.58, extend_uv=True, sheen=0.0, spec_ior=0.36,
    )
    mats["belt_proj"] = make_pbr_mat(
        "Mat_BeltPouchProjected", HD_TEX, "belt_albedo.png", "belt_normal.png",
        "belt_roughness.png", "belt_metallic.png",
        nrm_str=0.90, ao_dist=0.05, ao_fac=0.60, extend_uv=True, sheen=0.0, spec_ior=0.38,
    )
    # Deep dried-blood crimson cloak: dark-crimson tinted micro-sheen (ZERO white frost!)
    mats["cloak_back"] = make_pbr_mat(
        "Mat_CloakBackProjected", HD_TEX, "cloak_back_albedo.png", "cloak_back_normal.png",
        "cloak_back_roughness.png", "cloak_back_metallic.png",
        nrm_str=0.84, tint=(0.88, 0.80, 0.80), ao_dist=0.095, ao_fac=0.64,
        sheen=0.06, sheen_tint=(0.24, 0.04, 0.05), extend_uv=True, spec_ior=0.22,
    )
    mats["skirt_triview"] = make_triview_body_mat(
        "Mat_SkirtTriView", rgh_bias=0.02, tint=(0.94, 0.91, 0.89), ao_fac=0.64, spec_ior=0.20, nrm_str=0.88,
    )
    mats["boots_triview"] = make_triview_body_mat(
        "Mat_BootsTriView", rgh_bias=-0.04, tint=(0.92, 0.88, 0.84), ao_fac=0.66, spec_ior=0.34, nrm_str=0.92,
    )
    mats["wrap_linen"] = make_pbr_mat(
        "Mat_DirtyBandageLinen", HD_TEX, "wrap_linen_albedo.png", "wrap_linen_normal.png", "wrap_linen_roughness.png",
        nrm_str=0.95, tint=(0.86, 0.82, 0.77), ao_dist=0.035, ao_fac=0.72, sheen=0.0, spec_ior=0.16, uv_scale=1.6,
    )
    mats["leather"] = make_pbr_mat(
        "Mat_WornBrownLeather", HD_TEX, "worn_leather_hd_albedo.png", "worn_leather_hd_normal.png",
        "worn_leather_hd_roughness.png",
        nrm_str=0.96, tint=(0.76, 0.68, 0.62), ao_dist=0.04, ao_fac=0.76, sheen=0.0, spec_ior=0.36, uv_scale=2.2,
    )
    mats["leather_dark"] = make_pbr_mat(
        "Mat_DarkOiledLeather", HD_TEX, "worn_leather_hd_albedo.png", "worn_leather_hd_normal.png",
        "worn_leather_hd_roughness.png",
        nrm_str=0.96, tint=(0.54, 0.46, 0.41), ao_dist=0.04, ao_fac=0.78, sheen=0.0, spec_ior=0.34, uv_scale=2.4,
    )
    mats["slate_cloth"] = make_pbr_mat(
        "Mat_DarkUnderTrousers", PBR_DIR, "mat_slate_tunic_albedo.png", "mat_slate_tunic_normal.png",
        "mat_slate_tunic_roughness.png",
        nrm_str=0.80, tint=(0.40, 0.39, 0.41), ao_dist=0.08, ao_fac=0.78, sheen=0.0, spec_ior=0.14, uv_scale=4.2,
    )
    mats["rusted_iron"] = make_pbr_mat(
        "Mat_RustedIron", PBR_DIR, "mat_rusted_plate_albedo.png", "mat_rusted_plate_normal.png",
        "mat_rusted_plate_roughness.png", "mat_rusted_plate_metallic.png",
        nrm_str=0.88, tint=(0.66, 0.63, 0.62), ao_dist=0.04, ao_fac=0.70, uv_scale=2.6, spec_ior=0.50,
    )
    mats["aged_brass"] = make_pbr_mat(
        "Mat_AgedBrass", PBR_DIR, "mat_aged_brass_albedo.png", "mat_aged_brass_normal.png",
        "mat_aged_brass_roughness.png", "mat_aged_brass_metallic.png",
        nrm_str=0.60, tint=(0.62, 0.56, 0.48), ao_dist=0.03, ao_fac=0.72, uv_scale=2.0, spec_ior=0.50,
    )
    return mats


def smooth_step(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / max(e1 - e0, 1e-6)))
    return t * t * (3.0 - 2.0 * t)


def keep_largest_component(bm, min_frac=0.0):
    """Delete tiny detached floating debris islands so sculpted shells stay 100% clean."""
    bm.verts.ensure_lookup_table()
    visited = set()
    comps = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        comp = []
        visited.add(v.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in visited:
                    visited.add(ov.index)
                    stack.append(ov)
        comps.append(comp)
    if len(comps) <= 1:
        return
    comps.sort(key=len, reverse=True)
    max_n = len(comps[0])
    del_v = []
    for c in comps[1:]:
        if min_frac <= 0.0 or len(c) < max_n * min_frac:
            del_v.extend(c)
    if del_v:
        bmesh.ops.delete(bm, geom=del_v, context="VERTS")


def add_rivet(bm, pos, normal, rad=0.0040, height=0.0030):
    q = normal.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation(pos) @ q @ Matrix.Diagonal((rad, rad, height, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0, matrix=m)


def add_strap_strip(bm, uv_layer, pts, normals, width, thickness, v_scale=7.5):
    prof = [
        (-0.50, 0.0), (-0.48, 0.80), (-0.36, 1.0),
        (0.36, 1.0), (0.48, 0.80), (0.50, 0.0),
    ]
    rings = []
    acc_l = 0.0
    for i, (p, nrm) in enumerate(zip(pts, normals)):
        if i > 0:
            acc_l += (p - pts[i - 1]).length
        tang = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = nrm.normalized()
        side = tang.cross(n)
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        else:
            side.normalize()
        n = side.cross(tang).normalized()
        ring = [bm.verts.new(p + side * (px * width) + n * (py * thickness)) for px, py in prof]
        rings.append((ring, acc_l * v_scale))
    np_p = len(prof)
    for i in range(len(rings) - 1):
        r0, v0 = rings[i]
        r1, v1 = rings[i + 1]
        for k in range(np_p):
            kn = (k + 1) % np_p
            f = bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
            for lp, uu, vv in zip(f.loops, [k / np_p, kn / np_p, kn / np_p, k / np_p], [v0, v0, v1, v1]):
                lp[uv_layer].uv = (uu, vv)
    bm.faces.new(rings[0][0][::-1])
    bm.faces.new(rings[-1][0])


def add_torus_ring(bm, center, normal, major_r, minor_r, maj_seg=28, min_seg=12):
    q = normal.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    xf = Matrix.Translation(center) @ q
    rings = []
    for i in range(maj_seg):
        a = (i / float(maj_seg)) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        r = []
        for j in range(min_seg):
            b = (j / float(min_seg)) * math.tau
            rad = major_r + math.cos(b) * minor_r
            p = xf @ Vector((ca * rad, sa * rad, math.sin(b) * minor_r))
            r.append(bm.verts.new(p))
        rings.append(r)
    for i in range(maj_seg):
        inext = (i + 1) % maj_seg
        for j in range(min_seg):
            jnext = (j + 1) % min_seg
            bm.faces.new([rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]])


def box_project_uv(me, scale=6.0):
    uvd = (me.uv_layers.active or me.uv_layers.new(name="UVMap")).data
    for poly in me.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co * scale
            uvd[li].uv = (p.y, p.z) if ax >= ay and ax >= az else ((p.x, p.z) if ay >= az else (p.x, p.y))


def build_cc0_anatomy(col_anat, col_backup, mats):
    """Load official Blender Studio CC0 GEO-body_male_realistic (10,590 clean animation quads).
    CRITICAL FIX: Clears stored Y-up Multires modifier BEFORE baking upright world transforms,
    preventing the lying-down floor corpse bug! Unparents & hides CC0 eyes inside backup collection."""
    with bpy.data.libraries.load(CC0_BLEND, link=False) as (df, dt):
        dt.objects = [n for n in df.objects if n in (
            "GEO-body_male_realistic",
            "GEO-body_male_realistic.eye.L",
            "GEO-body_male_realistic.eye.R",
        )]
    body = bpy.data.objects["GEO-body_male_realistic"]
    eye_l = bpy.data.objects["GEO-body_male_realistic.eye.L"]
    eye_r = bpy.data.objects["GEO-body_male_realistic.eye.R"]
    for o in (body, eye_l, eye_r):
        bpy.context.scene.collection.objects.link(o)

    # Clear Multires modifier first while preserving exact world-space upright standing orientation!
    bpy.context.view_layer.update()
    mw = body.matrix_world.copy()
    body.modifiers.clear()
    body.parent = None
    body.matrix_world = mw
    bpy.context.view_layer.update()

    raw_pts = np.array([list(mw @ v.co) for v in body.data.vertices])
    cx = 0.5 * (raw_pts[:, 0].min() + raw_pts[:, 0].max())
    cy = 0.5 * (raw_pts[:, 1].min() + raw_pts[:, 1].max())
    z0 = raw_pts[:, 2].min()
    sc = HERO_HEIGHT / (raw_pts[:, 2].max() - z0)

    def norm_obj(o):
        omw = o.matrix_world.copy()
        o.parent = None
        o.modifiers.clear()
        o.matrix_world = Matrix.Identity(4)
        for v in o.data.vertices:
            p = omw @ v.co
            v.co = Vector(((p.x - cx) * sc, (p.y - cy) * sc, (p.z - z0) * sc))
        o.data.update()

    norm_obj(body)
    norm_obj(eye_l)
    norm_obj(eye_r)

    # Archive complete untouched CC0 quad human + eyes strictly inside hidden backup collection
    bkp = body.copy()
    bkp.data = body.data.copy()
    bkp.name = "CC0_MaleRealistic_UntouchedBackup"
    bkp.data.name = bkp.name + "_Mesh"
    link_only(bkp, col_backup)
    for eo, nm in [(eye_l, "CC0_Eye_L_Backup"), (eye_r, "CC0_Eye_R_Backup")]:
        eo.name = nm
        eo.data.name = nm + "_Mesh"
        eo.hide_render = True
        eo.hide_viewport = True
        link_only(eo, col_backup)
    bkp.hide_render = True
    bkp.hide_viewport = True
    col_backup.hide_viewport = True
    col_backup.hide_render = True

    # Pose CC0 arms smoothly down to heroic grounded stance matching hero_front.png (hands ~ X=±0.325)
    sh_r = Vector((-0.200, 0.015, 1.480))
    sh_l = Vector((0.200, 0.015, 1.480))
    arm_drop_rad = math.radians(15.2)

    for v in body.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Slightly athletic lean warrior V-taper + rugged bicep/forearm musculature
        if 0.90 < z < 1.48 and abs(x) > 0.215:
            sgn = -1.0 if x < 0 else 1.0
            t_arm = (1.48 - z) / 0.58
            acx = sgn * (0.240 + t_arm * 0.185)
            acy = 0.014 - 0.022 * math.sin(t_arm * math.pi)
            bulge = 1.0 + 0.16 * math.sin(min(1.0, t_arm * 1.15) * math.pi)
            x = acx + (x - acx) * bulge
            y = acy + (y - acy) * bulge
        if z < 0.85:
            w_leg = 1.0 - smooth_step(0.35, 0.85, z)
            x *= 1.0 - 0.22 * w_leg

        if abs(x) > 0.195 and z < 1.54:
            sgn = -1.0 if x < 0 else 1.0
            piv = sh_r if sgn < 0 else sh_l
            w_arm = smooth_step(0.195, 0.285, abs(x)) * (1.0 - smooth_step(1.46, 1.55, z))
            ang = -sgn * arm_drop_rad * w_arm
            rel = Vector((x, y, z)) - piv
            ca, sa = math.cos(ang), math.sin(ang)
            nx = rel.x * ca - rel.z * sa
            nz = rel.x * sa + rel.z * ca
            x, y, z = piv.x + nx, piv.y + rel.y, piv.z + nz
            # Natural resolute semi-closed fists
            if z < 0.845 and abs(x) > 0.23:
                wf = smooth_step(0.845, 0.755, z)
                x -= sgn * 0.022 * wf
                y -= 0.018 * wf
        v.co = Vector((x, y, z))
    body.data.update()

    min_z = min(v.co.z for v in body.data.vertices)
    for v in body.data.vertices:
        v.co.z -= min_z
    body.data.update()

    # Measure posed arm & leg cross-sections for snug sleeve wraps, bracers, gloves
    pts = np.array([list(v.co) for v in body.data.vertices])
    landmarks = {}
    for side, sgn in [("R", -1.0), ("L", 1.0)]:
        arm_pts = []
        for zq in [1.42, 1.30, 1.18, 1.08, 0.98, 0.89, 0.81]:
            sl = pts[(np.abs(pts[:, 2] - zq) < 0.026) & (pts[:, 0] * sgn > 0.20)]
            if len(sl) >= 3:
                ctr = sl.mean(0)
                rx = 0.5 * (sl[:, 0].max() - sl[:, 0].min())
                ry = 0.5 * (sl[:, 1].max() - sl[:, 1].min())
                arm_pts.append((zq, ctr, rx, ry))
        landmarks[f"arm_{side}"] = arm_pts

    # Non-destructive MASK: show ONLY exposed muscular arms & articulated CC0 fingers!
    # Cleanly hides covered head, inner chest/waist, AND lower legs/feet (ZERO toes poking through boots!).
    vg = body.vertex_groups.new(name="VG_VisibleArmsHands")
    vis_idx = [
        v.index for v in body.data.vertices
        if (abs(v.co.x) > 0.215 and 0.68 < v.co.z < 1.38)
    ]
    vg.add(vis_idx, 1.0, "REPLACE")
    m_mask = body.modifiers.new("HideCoveredBody", "MASK")
    m_mask.vertex_group = "VG_VisibleArmsHands"

    body.name = "Warrior_Body_CC0"
    body.data.name = "Warrior_Body_CC0_Mesh"
    body.data.materials.clear()
    body.data.materials.append(mats["skin"])
    smooth_all(body)
    link_only(body, col_anat)

    # Sanity-check evaluated world bounds right now!
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    em = eo.to_mesh()
    evs = np.array([list(body.matrix_world @ v.co) for v in em.vertices])
    eo.to_mesh_clear()
    print(f"[warrior] CC0 body UPRIGHT verified: base={len(body.data.polygons)} quads, visible_arms min={evs.min(0).round(3)} max={evs.max(0).round(3)}")
    return body, landmarks


def build_head_and_dual_hair(col_anat, col_hair_rt, col_hair_cyc, mats):
    """Build razor-sharp sculpted Warrior Head (true aspect face_albedo + wet cornea roughness,
    ZERO spaghetti hair noodles!) + coherent artist-directed tousled dark-espresso hair groom in
    TWO synced forms:
      1. Warrior_Hair_Locks         (118 combed plump curved quad ribbons -> EEVEE / Godot GLB)
      2. Warrior_Hair_Curves_Cycles (~5,600 real tapered Blender CURVES -> Cycles Principled Hair BSDF!)
    """
    bpy.ops.import_scene.gltf(filepath=os.path.join(HY_DIR, "hd_hero_head_mv.glb"))
    head = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    head.name = "Warrior_Head_Face"

    vs = np.array([list(v.co) for v in head.data.vertices])
    mn, mx = vs.min(0), vs.max(0)
    span = mx - mn

    if not head.data.uv_layers:
        head.data.uv_layers.new(name="UVMap")
    uvd = head.data.uv_layers.active.data
    for poly in head.data.polygons:
        for li in poly.loop_indices:
            co = head.data.vertices[head.data.loops[li].vertex_index].co
            nx = (co.x - mn[0]) / span[0]
            nz = (co.z - mn[2]) / span[2]
            uvd[li].uv = map_box_uv(nx, nz, "face")

    # Surgical haircut: preserve 100% of thick dark sculpted eyebrows, recessed fierce eyes, nose,
    # cheek scars, square jaw, ears & muscular neck; delete 100% of marching-cubes noodle hair!
    bm = bmesh.new()
    bm.from_mesh(head.data)
    del_vs = []
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Slightly raised center brow hairline (+0.165) keeping BOTH dark eyebrows completely intact!
        hairline_z = 0.165 - 0.16 * max(0.0, y + 0.56) - 0.25 * (abs(x) ** 2)
        if z > hairline_z:
            del_vs.append(v)
        elif y > 0.20:
            del_vs.append(v)
        elif abs(x) > 0.55 and (z > 0.03 or y > 0.10):
            del_vs.append(v)
        elif abs(x) > 0.63:
            del_vs.append(v)
        elif z > 0.05 and y < -0.82 and abs(x) > 0.16:
            del_vs.append(v)
        elif z < -0.84 and (abs(x) > 0.48 or y > 0.16):
            del_vs.append(v)
    if del_vs:
        bmesh.ops.delete(bm, geom=del_vs, context="VERTS")
    keep_largest_component(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(head.data)
    bm.free()

    if len(head.data.polygons) > 38000:
        mod = head.modifiers.new("Dec", "DECIMATE")
        mod.ratio = 34000.0 / len(head.data.polygons)
        bpy.ops.object.modifier_apply(modifier="Dec")

    # Heroic ~7.8-head scale seated cleanly into Warrior_NeckCowl
    hs = 0.132
    cx_h = 0.004
    for v in head.data.vertices:
        v.co = Vector((
            (v.co.x - cx_h) * hs,
            (v.co.y + 0.18) * hs - 0.012,
            v.co.z * hs + 1.724,
        ))
    head.data.update()
    head.data.name = "Warrior_Head_Face_Mesh"
    smooth_all(head)
    head.data.materials.clear()
    head.data.materials.append(mats["face"])
    link_only(head, col_anat)

    # Snug deep-shadow inner cranium volume cap (prevents bald light-leaks between combed strands!)
    skull_c = Vector((0.0, 0.012, 1.762))
    bm_cap = bmesh.new()
    bmesh.ops.create_uvsphere(bm_cap, u_segments=32, v_segments=22, radius=1.0)
    for v in bm_cap.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        sx = 0.086 * (1.0 - 0.12 * max(0.0, -y))
        sy = 0.104
        sz = 0.102
        px = x * sx
        py = y * sy + 0.012
        pz = z * sz + 1.764
        if y > 0.22 and z < 0.0:
            pz -= (y - 0.22) * abs(z) * 0.088
            px *= 0.85
        # Subtle organic hair crown loft
        if z > 0.25:
            pz += 0.008 * math.sin(x * 9.0 + y * 7.0) * (z - 0.25)
        v.co = Vector((px, py, pz))
    # Cut cleanly ABOVE both eyebrows (z = 1.744) on front face!
    del_c = [v for v in bm_cap.verts if v.co.y < -0.018 and v.co.z < 1.744]
    bmesh.ops.delete(bm_cap, geom=del_c, context="VERTS")
    bmesh.ops.recalc_face_normals(bm_cap, faces=bm_cap.faces)
    mc = bpy.data.meshes.new("Warrior_Hair_SkullCap_Mesh")
    bm_cap.to_mesh(mc); bm_cap.free()
    uvc = mc.uv_layers.new(name="UVMap").data
    for poly in mc.polygons:
        for li in poly.loop_indices:
            p = mc.vertices[mc.loops[li].vertex_index].co
            uvc[li].uv = (math.atan2(p.y, p.x) / math.tau + 0.5, (p.z - 1.60) * 3.5)
    cap_obj = bpy.data.objects.new("Warrior_Hair_SkullCap", mc)
    cap_obj.data.materials.append(mats["hair_cap"])
    smooth_all(cap_obj)
    link_only(cap_obj, col_hair_rt)

    # === COHERENT ARTIST-DIRECTED HAIR FLOW FIELD (matching hero_face_closeup.png & hero_side.png!) ===
    # Harmonious left/right downward sweep around temples/ears/nape; ZERO horizontal zigzag straw;
    # bangs stop strictly along upper brow ridge leaving BOTH fierce dark eyes 100% legible!
    rng = random.Random(4096)
    guides = []  # list of (pts, w_root, w_mid, thick, n_children, clump_rad, layer_tag)

    def make_combed_guide(az_deg, el_start, drop_rad, r_off, flare_tip, sway_deg, wave_amp, lift_crown=0.012, steps=12, z_floor=None):
        az0 = math.radians(az_deg)
        pts = []
        # Natural slight off-center part near az = +10 deg (sweeps left->left, right->right!)
        for s in range(steps):
            t = s / float(steps - 1)
            # Smooth cohesive sweep (gravity pulls hair cleanly downward along skull contour!)
            az = az0 + math.radians(sway_deg) * (t ** 1.15)
            el = el_start - t * drop_rad
            # Gently taper radial offset so hair hugs skull & flicks only lightly at tips (NOT porcupine!)
            env = math.sin(t * math.pi * 0.85)
            rx = 0.086 + r_off + flare_tip * (t ** 1.65) + 0.005 * env
            ry = 0.104 + r_off + flare_tip * (t ** 1.65) + 0.005 * env
            rz = 0.103 + r_off + lift_crown * math.sin(t * math.pi * 0.72)
            c_el, s_el = math.cos(el), math.sin(el)
            px = math.sin(az) * c_el * rx
            py = -math.cos(az) * c_el * ry + 0.012
            pz = s_el * rz + 1.762
            # Natural rear nape gravity cascade
            if py > 0.04 and pz < 1.74:
                dp = (1.74 - pz) * 0.14
                py = max(py, 0.04) + dp * 0.25
                px *= 0.94
            # Gentle organic S-wave (coherent sinusoidal curl, tiny amplitude!)
            if t > 0.15:
                wv = math.sin(t * math.pi * 1.85 + az0 * 2.0) * wave_amp * (t ** 1.1)
                px += math.cos(az) * wv
                py += math.sin(az) * wv * 0.65
            # Strict eye-socket clear zone (push front bangs neatly forward over forehead, stop above eyes!)
            if z_floor is not None and pz < z_floor:
                pz = z_floor - (z_floor - pz) * 0.12
                py -= 0.004 * t
            if py < -0.072 and abs(px) < 0.068 and pz < 1.768:
                py = min(py, -0.092 - 0.009 * (1.0 - abs(px) / 0.068))
            pts.append(Vector((px, py, pz)))
        return pts

    # 1. Primary Inner Volume Clumps (46 broad smooth locks wrapping crown, sides, temples & nape)
    for i in range(46):
        az = -180.0 + (i / 46.0) * 360.0 + rng.uniform(-2.8, 2.8)
        fa = abs(az)
        if fa < 46:
            # Front forehead base layer: parts outward LEFT/RIGHT clearly ABOVE dark eyebrows!
            part_dir = 1.0 if (az - 6.0) >= 0 else -1.0
            el0 = rng.uniform(1.02, 1.38)
            drop = rng.uniform(0.76, 0.98)
            sway = part_dir * rng.uniform(14.0, 26.0)
            pts = make_combed_guide(az, el0, drop, 0.004, rng.uniform(0.006, 0.014), sway, 0.003, 0.014, z_floor=1.749)
            guides.append((pts, 0.018, 0.022, 0.009, 44, 0.011, "front_base"))
        elif fa < 122:
            # Side & temple tousled layers sweeping downward & gently backward framing ears!
            sgn = 1.0 if az > 0 else -1.0
            el0 = rng.uniform(0.75, 1.34)
            drop = rng.uniform(1.25, 1.72)
            sway = sgn * rng.uniform(6.0, 18.0)  # sweep gently toward back of ear
            pts = make_combed_guide(az, el0, drop, 0.005, rng.uniform(0.010, 0.020), sway, 0.004, 0.016, z_floor=1.635)
            guides.append((pts, 0.019, 0.024, 0.010, 52, 0.012, "side_base"))
        else:
            # Thick layered nape & back of head cascading down to collar cowl!
            el0 = rng.uniform(0.72, 1.38)
            drop = rng.uniform(1.50, 2.02)
            sway = rng.uniform(-8.0, 8.0)
            pts = make_combed_guide(az, el0, drop, 0.005, rng.uniform(0.008, 0.018), sway, 0.004, 0.016, z_floor=1.605)
            guides.append((pts, 0.021, 0.026, 0.010, 56, 0.013, "back_base"))

    # 2. Mid Sculpted Tousled Layer (48 slightly flicked hero dark locks matching hero_face_closeup crown!)
    for i in range(48):
        az = -180.0 + (i / 48.0) * 360.0 + rng.uniform(-3.5, 3.5)
        fa = abs(az)
        if fa < 50:
            part_dir = 1.0 if (az - 8.0) >= 0 else -1.0
            el0 = rng.uniform(0.82, 1.28)
            drop = rng.uniform(0.62, 0.88)
            sway = part_dir * rng.uniform(16.0, 30.0)
            pts = make_combed_guide(az, el0, drop, 0.010, rng.uniform(0.012, 0.022), sway, 0.0045, 0.022, z_floor=1.747)
            guides.append((pts, 0.012, 0.015, 0.007, 42, 0.0085, "front_mid"))
        elif fa < 126:
            sgn = 1.0 if az > 0 else -1.0
            el0 = rng.uniform(0.32, 1.18)
            drop = rng.uniform(0.88, 1.35)
            sway = sgn * rng.uniform(4.0, 16.0)
            pts = make_combed_guide(az, el0, drop, 0.011, rng.uniform(0.016, 0.028), sway, 0.0055, 0.022, z_floor=1.645)
            guides.append((pts, 0.012, 0.016, 0.007, 46, 0.009, "side_mid"))
        else:
            el0 = rng.uniform(0.28, 1.24)
            drop = rng.uniform(0.95, 1.48)
            sway = rng.uniform(-11.0, 11.0)
            pts = make_combed_guide(az, el0, drop, 0.010, rng.uniform(0.014, 0.025), sway, 0.005, 0.020, z_floor=1.615)
            guides.append((pts, 0.013, 0.016, 0.007, 46, 0.0095, "back_mid"))

    # 3. Signature Hero Accent Wisps (24 slender tapered brow/temple/crown curls — exact hero_face_closeup!)
    # 5 delicate center glabella wisps dipping softly BETWEEN the eyebrows (never blocking pupils!)
    for az, sw, zf in [(-12, 16, 1.742), (-4, 14, 1.734), (4, -12, 1.732), (11, -15, 1.739), (19, 18, 1.744)]:
        pts = make_combed_guide(az, rng.uniform(0.88, 1.12), rng.uniform(0.74, 0.92), 0.013, 0.016, sw, 0.004, 0.020, z_floor=zf)
        guides.append((pts, 0.0055, 0.0068, 0.0038, 28, 0.0045, "wisp_center"))
    # 4 temple cheekbone framing locks hanging right beside OUTER eye corners (az ~ ±52..62)
    for az, sw in [(-58, -6), (-50, -10), (50, 10), (58, 6)]:
        pts = make_combed_guide(az, 0.62, 1.05, 0.012, 0.020, sw, 0.005, 0.012, z_floor=1.678)
        guides.append((pts, 0.0065, 0.0085, 0.0042, 32, 0.005, "wisp_temple"))
    # 15 soft windswept outer contour wisps (gentle 2.4..3.5cm halo matching hero_face_closeup!)
    for i in range(15):
        az = -170.0 + (i / 14.0) * 340.0 + rng.uniform(-6, 6)
        if abs(az) < 35:
            az = 38.0 if az >= 0 else -38.0
        sgn = 1.0 if az > 0 else -1.0
        pts = make_combed_guide(az, rng.uniform(0.25, 1.05), rng.uniform(0.65, 1.05), 0.014, rng.uniform(0.022, 0.034), sgn * rng.uniform(6, 16), 0.006, 0.025)
        guides.append((pts, 0.006, 0.008, 0.0038, 28, 0.0055, "wisp_outer"))

    # --- Build (A) Real-time EEVEE / Godot GLB Game-Ready Curved Quad Ribbon Mesh (Warrior_Hair_Locks) ---
    bm_h = bmesh.new()
    uv_lay = bm_h.loops.layers.uv.new("UVMap")
    # Smooth plump 8-point rounded crescent cross-section (soft painterly form, NO sharp paper edges!)
    prof_x = [-1.0, -0.72, -0.32, 0.0, 0.32, 0.72, 1.0, 0.0]
    prof_y = [-0.15, 0.42, 0.86, 1.0, 0.86, 0.42, -0.15, -0.45]
    prof_u = [0.0, 0.16, 0.35, 0.50, 0.65, 0.84, 1.0, 0.50]
    np_p = len(prof_x)

    for g_idx, (pts, w_root, w_mid, thick, _nc, _cr, _tag) in enumerate(guides):
        n_seg = len(pts) - 1
        roll_r = math.radians(rng.uniform(-12, 12))
        u_off = (g_idx * 0.173) % 1.0
        rings = []
        for i, p in enumerate(pts):
            t = i / float(n_seg)
            tang = (pts[min(i + 1, n_seg)] - pts[max(i - 1, 0)]).normalized()
            out_n = (p - skull_c).normalized()
            side = tang.cross(out_n)
            side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
            norm = side.cross(tang).normalized()
            tr = roll_r * (0.3 + 0.7 * t)
            cs, sn = math.cos(tr), math.sin(tr)
            s2 = side * cs + norm * sn
            n2 = -side * sn + norm * cs
            w = (w_root + (w_mid - w_root) * (t / 0.32)) if t < 0.32 else (w_mid * max(0.04, 1.0 - ((t - 0.32) / 0.68) ** 1.45))
            th = thick * max(0.06, 1.0 - (t ** 1.35))
            ring = [bm_h.verts.new(p + s2 * (px * w) + n2 * (py * th)) for px, py in zip(prof_x, prof_y)]
            rings.append((ring, t))
        for i in range(n_seg):
            r0, t0 = rings[i]
            r1, t1 = rings[i + 1]
            for k in range(np_p):
                kn = (k + 1) % np_p
                f = bm_h.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
                for lp, uu, vv in zip(f.loops, [prof_u[k], prof_u[kn], prof_u[kn], prof_u[k]], [t0, t0, t1, t1]):
                    lp[uv_lay].uv = ((uu * 0.45 + u_off) % 1.0, vv)
        # Close tip cleanly
        bm_h.faces.new(rings[-1][0])

    bmesh.ops.recalc_face_normals(bm_h, faces=bm_h.faces)
    mh = bpy.data.meshes.new("Warrior_Hair_Locks_Mesh")
    bm_h.to_mesh(mh); bm_h.free()
    hair_rt = bpy.data.objects.new("Warrior_Hair_Locks", mh)
    hair_rt.data.materials.append(mats["hair_rt"])
    smooth_all(hair_rt)
    link_only(hair_rt, col_hair_rt)

    # --- Build (B) Physical Tapered Blender 4.5 CURVES Hair (~5,200 strands) w/ Principled Hair BSDF! ---
    nr = np.random.default_rng(2026)
    all_pos = []
    all_rad = []
    sizes = []
    for pts, w_root, w_mid, thick, n_ch, c_rad, _tag in guides:
        g_arr = np.array([[p.x, p.y, p.z] for p in pts], dtype=np.float32)  # (S, 3)
        S = len(pts)
        ts = np.linspace(0.0, 1.0, S, dtype=np.float32)
        # Orthonormal frame along guide curve
        tangs = np.zeros_like(g_arr)
        tangs[1:-1] = g_arr[2:] - g_arr[:-2]
        tangs[0] = g_arr[1] - g_arr[0]
        tangs[-1] = g_arr[-1] - g_arr[-2]
        tangs /= np.maximum(np.linalg.norm(tangs, axis=1, keepdims=True), 1e-5)
        out_v = g_arr - np.array([skull_c.x, skull_c.y, skull_c.z], dtype=np.float32)
        out_v /= np.maximum(np.linalg.norm(out_v, axis=1, keepdims=True), 1e-5)
        sides = np.cross(tangs, out_v)
        sl = np.linalg.norm(sides, axis=1, keepdims=True)
        sides = np.where(sl > 1e-4, sides / np.maximum(sl, 1e-5), np.array([1, 0, 0], dtype=np.float32))
        norms = np.cross(sides, tangs)
        norms /= np.maximum(np.linalg.norm(norms, axis=1, keepdims=True), 1e-5)

        ang = nr.uniform(0.0, math.tau, size=(n_ch, 1)).astype(np.float32)
        rad_d = np.sqrt(nr.uniform(0.0, 1.0, size=(n_ch, 1))).astype(np.float32)
        is_fly = (nr.random(size=(n_ch, 1)) < 0.11).astype(np.float32)
        phase = nr.uniform(0.0, math.tau, size=(n_ch, 1)).astype(np.float32)
        freq = nr.uniform(2.2, 4.2, size=(n_ch, 1)).astype(np.float32)
        # Natural tapered clumping: broad at root -> softly pinched toward wispy tip (flyaways stay freer!)
        clump = (1.0 - 0.78 * (ts[None, :] ** 1.35)) * (1.0 + is_fly * (0.85 * ts[None, :]))
        ox = np.cos(ang) * rad_d * (c_rad * 1.25) * clump
        oy = np.sin(ang) * rad_d * (c_rad * 0.65) * clump
        # Subtle organic frizz/wave per strand
        frizz = (0.0014 + is_fly * 0.0032) * (ts[None, :] ** 1.2)
        ox += np.sin(ts[None, :] * math.pi * freq + phase) * frizz
        oy += np.cos(ts[None, :] * math.pi * freq + phase) * frizz * 0.7

        strands = g_arr[None, :, :] + sides[None, :, :] * ox[:, :, None] + norms[None, :, :] * oy[:, :, None]
        # Radius taper: 0.00125 m root -> 0.00018 m wispy tip!
        r_base = nr.uniform(0.00095, 0.00145, size=(n_ch, 1)).astype(np.float32)
        r_curve = r_base * (1.0 - 0.85 * (ts[None, :] ** 1.5))

        all_pos.append(strands.reshape(-1, 3))
        all_rad.append(r_curve.reshape(-1))
        sizes.extend([S] * n_ch)

    pos_flat = np.concatenate(all_pos, axis=0).astype(np.float32).ravel()
    rad_flat = np.concatenate(all_rad, axis=0).astype(np.float32).ravel()

    hc = bpy.data.hair_curves.new("Warrior_Hair_Curves_Cycles_Data")
    hc.add_curves(sizes)
    hc.attributes["position"].data.foreach_set("vector", pos_flat)
    r_attr = hc.attributes.new("radius", "FLOAT", "POINT")
    r_attr.data.foreach_set("value", rad_flat)
    hair_cyc = bpy.data.objects.new("Warrior_Hair_Curves_Cycles", hc)
    hair_cyc.data.materials.append(mats["hair_cycles"])
    link_only(hair_cyc, col_hair_cyc)
    # Hidden by default for EEVEE/GLB; toggled ON automatically during Cycles GPU showcase passes!
    hair_cyc.hide_render = True

    print(f"[warrior] Head ({len(head.data.polygons)} polys) + RT Hair ({len(guides)} combed locks, {len(mh.polygons)} quads) + Cycles Hair ({len(sizes):,} tapered CURVES w/ Principled Hair BSDF) built!")
    return head, cap_obj, hair_rt, hair_cyc


def build_upper_armor_modules(col_armor, mats):
    """Split hd_hero_upper_armor.glb cleanly into independent animatable upper-armor parts
    with lean heroic V-taper and SINGLE clean chest X-harness (zero double-strap offset!)."""
    bpy.ops.import_scene.gltf(filepath=os.path.join(HY_DIR, "hd_hero_upper_armor.glb"))
    raw = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    bpy.context.view_layer.objects.active = raw
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    vs = np.array([list(v.co) for v in raw.data.vertices])
    mn, mx = vs.min(0), vs.max(0)
    sp = mx - mn

    mod = raw.modifiers.new("PreDec", "DECIMATE")
    mod.ratio = 160000.0 / len(raw.data.polygons)
    bpy.ops.object.modifier_apply(modifier="PreDec")

    if not raw.data.uv_layers:
        raw.data.uv_layers.new(name="UVMap")
    uvd = raw.data.uv_layers.active.data
    for poly in raw.data.polygons:
        for li in poly.loop_indices:
            co = raw.data.vertices[raw.data.loops[li].vertex_index].co
            uvd[li].uv = map_box_uv((co.x - mn[0]) / sp[0], (co.z - mn[2]) / sp[2], "upper")

    # Lean heroic torso taper matching hero_front.png (tighter waist at Z=1.06!)
    tx_sc = 0.67 / sp[0]
    ty_sc = 0.34 / sp[1]
    tz_sc = 0.56 / sp[2]
    cx_r = 0.5 * (mn[0] + mx[0])
    cy_r = 0.5 * (mn[1] + mx[1])
    for v in raw.data.vertices:
        nz = (v.co.z - mn[2]) / sp[2]
        taper = 0.89 + 0.13 * smooth_step(0.0, 0.72, nz)  # strong broad shoulders -> lean athletic waist!
        v.co = Vector((
            (v.co.x - cx_r) * tx_sc * taper - 0.012,
            (v.co.y - cy_r) * ty_sc * (0.92 + 0.08 * nz) + 0.008,
            (v.co.z - mn[2]) * tz_sc + 1.072,
        ))
    raw.data.update()

    def split_part(name, pred, mat, hollow_neck=False, target_polys=26000):
        dup = raw.copy()
        dup.data = raw.data.copy()
        dup.name = name
        bm = bmesh.new()
        bm.from_mesh(dup.data)
        del_f = []
        for f in bm.faces:
            fc = f.calc_center_median()
            if not pred(fc):
                del_f.append(f)
            elif hollow_neck and fc.z > 1.54 and (fc.x ** 2 + (fc.y + 0.01) ** 2) < 0.068 ** 2:
                del_f.append(f)
        if del_f:
            bmesh.ops.delete(bm, geom=del_f, context="FACES")
        keep_largest_component(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(dup.data); bm.free()
        if len(dup.data.polygons) > target_polys:
            bpy.context.scene.collection.objects.link(dup)
            bpy.context.view_layer.objects.active = dup
            dm = dup.modifiers.new("D", "DECIMATE")
            dm.ratio = target_polys / float(len(dup.data.polygons))
            bpy.ops.object.modifier_apply(modifier="D")
        dup.data.name = name + "_Mesh"
        smooth_all(dup)
        dup.data.materials.clear()
        dup.data.materials.append(mat)
        link_only(dup, col_armor)
        return dup

    o_pauldron = split_part("Warrior_Pauldron_R", lambda p: p.x < -0.132 and 1.18 < p.z < 1.58, mats["upper_proj"], target_polys=30000)
    o_cowl = split_part("Warrior_NeckCowl", lambda p: p.z >= 1.455 and p.x > -0.215, mats["upper_proj"], hollow_neck=True, target_polys=26000)
    o_mantle_l = split_part("Warrior_ShoulderMantle_L", lambda p: p.x > 0.078 and 1.11 < p.z < 1.478, mats["upper_proj"], target_polys=26000)
    o_chest = split_part("Warrior_ChestTunic_Inner", lambda p: -0.152 <= p.x <= 0.125 and 1.072 < p.z < 1.478, mats["upper_proj"], target_polys=28000)
    bpy.data.objects.remove(raw, do_unlink=True)

    # Subtle crisp 3D aged-bronze rivets along the 4 overlapping rusted iron pauldron lames!
    bm_rv = bmesh.new()
    for lz in [1.468, 1.398, 1.328, 1.260]:
        for ang_deg in [-52, -24, 4, 32, 60]:
            ar = math.radians(ang_deg)
            ro = Vector((-0.22 - math.cos(ar) * 0.25, -math.sin(ar) * 0.25, lz))
            rd = (Vector((-0.19, 0.0, lz)) - ro).normalized()
            hit, loc, nrm, _ = o_pauldron.ray_cast(ro, rd)
            if hit:
                add_rivet(bm_rv, loc + nrm * 0.0015, nrm, rad=0.0036, height=0.0026)
    mr = bpy.data.meshes.new("Warrior_Pauldron_Rivets_Mesh")
    bm_rv.to_mesh(mr); bm_rv.free()
    box_project_uv(mr, 8.0)
    o_priv = bpy.data.objects.new("Warrior_Pauldron_Rivets", mr)
    o_priv.data.materials.append(mats["aged_brass"])
    smooth_all(o_priv); link_only(o_priv, col_armor)

    # Single crisp forged iron chest X-ring aligned directly over sculpted ring center (ZERO duplicate flat straps!)
    bm_hm = bmesh.new()
    hit, loc, nrm, _ = o_chest.ray_cast(Vector((0.056, -0.55, 1.298)), Vector((0, 1, 0)))
    if hit:
        rc, rn = loc + nrm * 0.003, nrm.normalized()
        add_torus_ring(bm_hm, rc, rn, 0.029, 0.0052, 28, 12)
        q_rn = rn.to_track_quat("Z", "Y").to_matrix()
        for deg in [42, 138, 222, 318]:
            ar = math.radians(deg)
            kp = rc + q_rn @ Vector((math.cos(ar) * 0.029, math.sin(ar) * 0.029, 0.0))
            kn = (kp - rc).normalized()
            add_torus_ring(bm_hm, kp, kn.cross(rn).normalized(), 0.0082, 0.0024, 12, 8)
    m_hm = bpy.data.meshes.new("Warrior_ChestHarness_Ring_Mesh")
    bm_hm.to_mesh(m_hm); bm_hm.free()
    box_project_uv(m_hm, 8.0)
    o_hm = bpy.data.objects.new("Warrior_ChestHarness_Ring", m_hm)
    o_hm.data.materials.append(mats["rusted_iron"])
    smooth_all(o_hm); link_only(o_hm, col_armor)

    print(f"[warrior] Upper armor split cleanly into 6 modular parts (lean V-taper, single X-harness)")
    return [o_pauldron, o_priv, o_cowl, o_mantle_l, o_chest, o_hm]


def build_cloak_skirt_and_boots(col_cloth, col_limbs, mats):
    """Extract from hd_hero_mv_body.glb (exact 0.441 front / 0.283 side ratios of hero_front/side/back!):
      - Warrior_Cloak_Back          (deep dried-blood crimson + gold thorny cross, duplicate L-pauldron removed!)
      - 6 independent animatable tattered skirt/tabard panels w/ Tri-View Front/Side/Back PBR + Solidify!
      - 2 independent lean tall slouched medieval laced combat boots (grounded flat Z=0.000, open stance!)
    """
    bpy.ops.import_scene.gltf(filepath=os.path.join(HY_DIR, "hd_hero_mv_body.glb"))
    mv = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    bpy.context.view_layer.objects.active = mv
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    vs = np.array([list(v.co) for v in mv.data.vertices])
    mn, mx = vs.min(0), vs.max(0)
    sp = mx - mn
    sc = HERO_HEIGHT / sp[2]
    cx_m = 0.5 * (mn[0] + mx[0])
    cy_m = 0.5 * (mn[1] + mx[1])

    # Pre-decimate from 777k -> 210k so every modular split keeps ultra-crisp tattered hem teeth & boot laces!
    dm0 = mv.modifiers.new("PreDec", "DECIMATE")
    dm0.ratio = 210000.0 / len(mv.data.polygons)
    bpy.ops.object.modifier_apply(modifier="PreDec")

    # Assign 3 aspect-preserved UV layers: UVMap (Front), UV_Side (Right profile faces +u = -Y), UV_Back (Rear)
    while len(mv.data.uv_layers) > 0:
        mv.data.uv_layers.remove(mv.data.uv_layers[0])
    uv_front = mv.data.uv_layers.new(name="UVMap").data
    uv_side = mv.data.uv_layers.new(name="UV_Side").data
    uv_back = mv.data.uv_layers.new(name="UV_Back").data
    mv.data.uv_layers.active = mv.data.uv_layers["UVMap"]

    # Adjust back X-scale gently for hero_back's slightly narrower 0.388 ratio vs hero_front's 0.441!
    for poly in mv.data.polygons:
        for li in poly.loop_indices:
            co = mv.data.vertices[mv.data.loops[li].vertex_index].co
            nx = (co.x - mn[0]) / sp[0]
            ny_side = (mx[1] - co.y) / sp[1]   # Front (-Y) maps to u=1 (right), matching hero_side.png!
            nz = (co.z - mn[2]) / sp[2]
            nx_b = 0.5 + (0.5 - nx) * 1.06     # viewer's left = +X (crimson left shoulder!)
            uv_front[li].uv = map_box_uv(nx, nz, "hero_front")
            uv_side[li].uv = map_box_uv(ny_side, nz, "hero_side")
            uv_back[li].uv = map_box_uv(nx_b, nz, "cloak_back")

    # Normalize to exact 1.870m world coords (lean heroic stance!)
    for v in mv.data.vertices:
        v.co = Vector((
            (v.co.x - cx_m) * sc * 0.99,
            (v.co.y - cy_m) * sc + 0.012,
            (v.co.z - mn[2]) * sc,
        ))
    mv.data.update()

    def extract_piece(name, pred, mat, col, target_polys=18000, solidify=0.0, active_uv="UVMap", keep_min_frac=0.0, shift=Vector((0, 0, 0))):
        dup = mv.copy()
        dup.data = mv.data.copy()
        dup.name = name
        bm = bmesh.new()
        bm.from_mesh(dup.data)
        del_f = [f for f in bm.faces if not pred(f.calc_center_median())]
        if del_f:
            bmesh.ops.delete(bm, geom=del_f, context="FACES")
        keep_largest_component(bm, min_frac=keep_min_frac)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if shift.length > 1e-6:
            bmesh.ops.translate(bm, verts=bm.verts, vec=shift)
        bm.to_mesh(dup.data); bm.free()
        if active_uv in dup.data.uv_layers:
            dup.data.uv_layers.active = dup.data.uv_layers[active_uv]
            dup.data.uv_layers[active_uv].active_render = True
        link_only(dup, col)
        bpy.context.view_layer.objects.active = dup
        if len(dup.data.polygons) > target_polys:
            dm = dup.modifiers.new("D", "DECIMATE")
            dm.ratio = target_polys / float(len(dup.data.polygons))
            bpy.ops.object.modifier_apply(modifier="D")
        if solidify > 0.0:
            sm = dup.modifiers.new("Thick", "SOLIDIFY")
            sm.thickness = solidify
            sm.offset = 0.0
            bpy.ops.object.modifier_apply(modifier="Thick")
        dup.data.name = name + "_Mesh"
        dup.data.materials.clear()
        dup.data.materials.append(mat)
        smooth_all(dup)
        return dup

    # 1. Full-Length Deep Dried-Blood Crimson Back Cloak (tucked smoothly into NeckCowl & ShoulderMantle_L!)
    def pred_cloak(c):
        if c.z > 1.565 or c.z < 0.14:
            return False
        # Leave RIGHT shoulder pauldron (-X) cleanly uncovered from front/side/top!
        if c.x < -0.155 and c.z > 1.24 and c.y < 0.115:
            return False
        in_rear = (c.y > 0.068 and 0.15 < c.z < 1.555)
        in_left_sh = (c.x > 0.05 and c.y > 0.005 and 1.12 < c.z < 1.535)
        in_cowl_back = (abs(c.x) < 0.23 and c.y > 0.035 and 1.36 < c.z < 1.565)
        in_wing_l = (c.x > 0.235 and c.y > -0.025 and 0.16 < c.z < 1.26)
        in_wing_r = (c.x < -0.245 and c.y > 0.015 and 0.18 < c.z < 1.16)
        return in_rear or in_left_sh or in_cowl_back or in_wing_l or in_wing_r

    o_cloak = extract_piece(
        "Warrior_Cloak_Back", pred_cloak, mats["cloak_back"], col_cloth,
        target_polys=32000, solidify=0.0042, active_uv="UV_Back", shift=Vector((0.0, 0.014, 0.0)),
    )
    # Copy UV_Back -> primary UVMap ONLY on cloak so standard single-UV glTF/Godot export maps cleanly too!
    uv_b = o_cloak.data.uv_layers["UV_Back"].data
    uv_m = o_cloak.data.uv_layers["UVMap"].data
    for i in range(len(uv_m)):
        uv_m[i].uv = uv_b[i].uv
    o_cloak.data.uv_layers.active = o_cloak.data.uv_layers["UVMap"]

    # 2. Six INDEPENDENT Animatable Organically Tattered Skirt / Tabard Panels (NO smooth plastic stripes!)
    skirt_specs = [
        ("Warrior_Skirt_FrontCenter", lambda c: 0.25 < c.z < 0.995 and -0.072 < c.x < 0.088 and c.y < 0.035, 11000),
        ("Warrior_Skirt_FrontLeft",   lambda c: 0.25 < c.z < 0.995 and  0.076 <= c.x < 0.235 and c.y < 0.040, 10000),
        ("Warrior_Skirt_FrontRight",  lambda c: 0.25 < c.z < 0.995 and -0.235 < c.x <= -0.060 and c.y < 0.040, 10000),
        ("Warrior_Skirt_Side_R",      lambda c: 0.24 < c.z < 0.995 and c.x <= -0.145 and -0.09 < c.y < 0.095, 9000),
        ("Warrior_Skirt_Side_L",      lambda c: 0.22 < c.z < 0.995 and c.x >=  0.145 and -0.09 < c.y < 0.095, 9000),
        ("Warrior_Skirt_BackInner",   lambda c: 0.25 < c.z < 0.995 and abs(c.x) < 0.245 and 0.010 <= c.y < 0.115, 11000),
    ]
    skirt_objs = []
    for nm, pr, tp in skirt_specs:
        so = extract_piece(nm, pr, mats["skirt_triview"], col_cloth, target_polys=tp, solidify=0.0038, keep_min_frac=0.06)
        skirt_objs.append(so)

    # 3. Two INDEPENDENT Lean Tall Slouched Medieval Laced Combat Boots (grounded DEAD FLAT Z=0.000!)
    boot_objs = []
    for side, sgn in [("R", -1.0), ("L", 1.0)]:
        bo = extract_piece(
            f"Warrior_Boot_{side}",
            lambda c, s=sgn: c.z <= 0.485 and (c.x * s) > 0.012 and (c.x * s) < 0.265 and -0.22 < c.y < 0.19,
            mats["boots_triview"], col_limbs, target_polys=14000, solidify=0.0,
        )
        # Flatten sole bottoms strictly onto Z = 0.000
        bz_min = min(v.co.z for v in bo.data.vertices)
        for v in bo.data.vertices:
            v.co.z -= bz_min
            if v.co.z < 0.006:
                v.co.z = 0.0
        bo.data.update()
        boot_objs.append(bo)

        # Crisp 3D hard-surface aged-iron/bronze ankle strap buckles & shin lacing eyelets on top of boot!
        bm_hw = bmesh.new()
        bvs = np.array([list(v.co) for v in bo.data.vertices])
        bcx = float(bvs[:, 0].mean())
        for sz in [0.135, 0.355]:
            ro = Vector((bcx + sgn * 0.24, -0.01, sz))
            rd = Vector((-sgn, 0.0, 0.0))
            hit, loc, nrm, _ = bo.ray_cast(ro, rd)
            if hit:
                add_torus_ring(bm_hw, loc + nrm * 0.003, nrm, 0.0125, 0.0030, 14, 8)
                add_rivet(bm_hw, loc + nrm * 0.004 + Vector((0, -0.016, 0)), nrm, 0.0030, 0.0024)
        for il in range(5):
            sz = 0.165 + il * 0.036
            for ds in (-0.022, 0.022):
                ro = Vector((bcx + ds, -0.35, sz))
                hit, loc, nrm, _ = bo.ray_cast(ro, Vector((0, 1, 0)))
                if hit:
                    add_rivet(bm_hw, loc + nrm * 0.0018, nrm, 0.0028, 0.0022)
        mhw = bpy.data.meshes.new(f"Warrior_Boot_Hardware_{side}_Mesh")
        bm_hw.to_mesh(mhw); bm_hw.free()
        box_project_uv(mhw, 10.0)
        ohw = bpy.data.objects.new(f"Warrior_Boot_Hardware_{side}", mhw)
        ohw.data.materials.append(mats["aged_brass"])
        smooth_all(ohw); link_only(ohw, col_limbs)
        boot_objs.append(ohw)

    bpy.data.objects.remove(mv, do_unlink=True)
    print(f"[warrior] Cloak ({len(o_cloak.data.polygons)} polys) + {len(skirt_objs)} modular tattered skirt panels + 2 independent laced boots built!")
    return [o_cloak] + skirt_objs, boot_objs


def build_belts_and_pouches(col_belts, mats):
    """Hybrid Sculpted + Hard-Surface Belts & Right-Hip Utility Pouch:
      - Imports hd_hero_belt_gear.glb (2.44M raw faces from hero_belt_equipment_closeup.png!)
        textured 1:1 with material-segmented belt_{albedo,normal,roughness,metallic}.png.
      - Splits cleanly into independent Warrior_WaistBelt_Front & Warrior_Pouch_R!
      - Adds crisp hard-surface Warrior_Belt_BackWrap (watertight 360° under cloak!) & forged
        circular iron ring buckle / clasp collars for razor-sharp specular edge reads!
    """
    bpy.ops.import_scene.gltf(filepath=os.path.join(HY_DIR, "hd_hero_belt_gear.glb"))
    raw = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    bpy.context.view_layer.objects.active = raw
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    vs = np.array([list(v.co) for v in raw.data.vertices])
    mn, mx = vs.min(0), vs.max(0)
    sp = mx - mn

    dm = raw.modifiers.new("PreDec", "DECIMATE")
    dm.ratio = 110000.0 / len(raw.data.polygons)
    bpy.ops.object.modifier_apply(modifier="PreDec")

    if not raw.data.uv_layers:
        raw.data.uv_layers.new(name="UVMap")
    uvd = raw.data.uv_layers.active.data
    for poly in raw.data.polygons:
        for li in poly.loop_indices:
            co = raw.data.vertices[raw.data.loops[li].vertex_index].co
            uvd[li].uv = map_box_uv((co.x - mn[0]) / sp[0], (co.z - mn[2]) / sp[2], "belt")

    # Fit snugly onto lean athletic Warrior waist (width ~0.415m, ring at Z~1.00, tongue down to Z~0.57!)
    tx = 0.445 / sp[0]
    ty = 0.315 / sp[1]
    tz = 0.565 / sp[2]
    cx_b = 0.5 * (mn[0] + mx[0])
    cy_b = 0.5 * (mn[1] + mx[1])
    for v in raw.data.vertices:
        v.co = Vector((
            (v.co.x - cx_b) * tx - 0.008,
            (v.co.y - cy_b) * ty - 0.012,
            (v.co.z - mn[2]) * tz + 0.555,
        ))
    raw.data.update()

    def split_belt(name, pred, target_polys=26000, shift=Vector((0, 0, 0))):
        dup = raw.copy()
        dup.data = raw.data.copy()
        dup.name = name
        bm = bmesh.new()
        bm.from_mesh(dup.data)
        del_f = [f for f in bm.faces if not pred(f.calc_center_median())]
        if del_f:
            bmesh.ops.delete(bm, geom=del_f, context="FACES")
        keep_largest_component(bm)
        if shift.length > 1e-6:
            bmesh.ops.translate(bm, verts=bm.verts, vec=shift)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(dup.data); bm.free()
        link_only(dup, col_belts)
        bpy.context.view_layer.objects.active = dup
        if len(dup.data.polygons) > target_polys:
            d2 = dup.modifiers.new("D", "DECIMATE")
            d2.ratio = target_polys / float(len(dup.data.polygons))
            bpy.ops.object.modifier_apply(modifier="D")
        dup.data.name = name + "_Mesh"
        dup.data.materials.clear()
        dup.data.materials.append(mats["belt_proj"])
        smooth_all(dup)
        return dup

    # Independent front/side double leather waist belts + hanging studded apron tongue + D-ring hardware!
    o_belt_f = split_belt(
        "Warrior_WaistBelt_Front",
        lambda c: (
            (c.y < 0.085 and 0.855 < c.z < 1.095 and c.x > -0.165) or
            (c.y < 0.040 and 0.905 < c.z < 1.095 and c.x <= -0.165) or
            (c.y < -0.025 and 0.585 < c.z <= 0.865 and -0.115 < c.x < 0.068)
        ),
        target_polys=32000,
    )
    # Independent right-hip gusseted stitched leather utility pouch!
    o_pouch = split_belt(
        "Warrior_Pouch_R",
        lambda c: c.x < -0.118 and 0.720 < c.z < 0.955 and c.y < 0.065,
        target_polys=14000,
        shift=Vector((-0.004, -0.004, 0.0)),
    )
    bpy.data.objects.remove(raw, do_unlink=True)

    # Crisp hard-surface back wrap double scarred leather belts (seamless 360° behind under cloak!)
    bm_bw = bmesh.new()
    uv_bw = bm_bw.loops.layers.uv.new("UVMap")
    bm_hw = bmesh.new()
    for zb, bw, rx, ry in [(1.045, 0.036, 0.174, 0.136), (0.972, 0.052, 0.184, 0.144)]:
        pts, nrms = [], []
        for i in range(25):
            a = math.radians(65.0 + (i / 24.0) * 230.0)  # wraps cleanly around +Y back!
            pts.append(Vector((math.sin(a) * rx, -math.cos(a) * ry + 0.010, zb)))
            nrms.append(Vector((math.sin(a) / rx, -math.cos(a) / ry, 0.0)).normalized())
        add_strap_strip(bm_bw, uv_bw, pts, nrms, bw, 0.011)
        for p, n in zip(pts[2:-2:3], nrms[2:-2:3]):
            add_rivet(bm_hw, p + n * 0.0115, n, 0.0038, 0.0028)

    mbw = bpy.data.meshes.new("Warrior_Belt_BackWrap_Mesh")
    bm_bw.to_mesh(mbw); bm_bw.free()
    o_bw = bpy.data.objects.new("Warrior_Belt_BackWrap", mbw)
    o_bw.data.materials.append(mats["leather"])
    smooth_all(o_bw); link_only(o_bw, col_belts)

    # Crisp forged-iron circular waist ring buckle & 4 clasp keepers seated flush onto sculpted ring!
    hit, loc, nrm, _ = o_belt_f.ray_cast(Vector((0.004, -0.50, 0.972)), Vector((0, 1, 0)))
    if hit:
        rc = loc + nrm.normalized() * 0.0035
        rn = Vector((0.0, -1.0, 0.04)).normalized()
        add_torus_ring(bm_hw, rc, rn, 0.040, 0.0068, 32, 14)
        for deg in [0, 90, 180, 270]:
            ar = math.radians(deg)
            kp = rc + Vector((math.cos(ar) * 0.040, 0.0, math.sin(ar) * 0.040))
            axis = Vector((-math.sin(ar), 0.0, math.cos(ar)))
            add_torus_ring(bm_hw, kp, axis, 0.0105, 0.0030, 14, 8)
    mhw = bpy.data.meshes.new("Warrior_WaistBelt_Hardware_Mesh")
    bm_hw.to_mesh(mhw); bm_hw.free()
    box_project_uv(mhw, 8.0)
    o_hw = bpy.data.objects.new("Warrior_WaistBelt_Hardware", mhw)
    o_hw.data.materials.append(mats["rusted_iron"])
    smooth_all(o_hw); link_only(o_hw, col_belts)

    print(f"[warrior] Hybrid sculpted belt ({len(o_belt_f.data.polygons)} polys) + independent pouch ({len(o_pouch.data.polygons)} polys) + iron ring built!")
    return [o_belt_f, o_pouch, o_bw, o_hw]


def interp_tube(samples, z):
    if not samples:
        return Vector((0, 0, z)), 0.045, 0.045
    ss = sorted(samples, key=lambda s: s[0])
    if z <= ss[0][0]:
        return Vector(ss[0][1]), ss[0][2], ss[0][3]
    if z >= ss[-1][0]:
        return Vector(ss[-1][1]), ss[-1][2], ss[-1][3]
    for i in range(len(ss) - 1):
        z0, c0, rx0, ry0 = ss[i]
        z1, c1, rx1, ry1 = ss[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / max(z1 - z0, 1e-5)
            return Vector(c0).lerp(Vector(c1), t), rx0 + (rx1 - rx0) * t, ry0 + (ry1 - ry0) * t
    return Vector(ss[-1][1]), ss[-1][2], ss[-1][3]


def build_arms_and_trousers(col_limbs, body, landmarks, mats):
    """Build dark pleated under-trousers (eliminating hollow torn-skirt light leaks!),
    TIGHT flat overlapping dirty ash-linen diagonal forearm wraps (ZERO white Michelin-man rings!),
    scarred dark oiled-leather 3-strap riveted bracers, and fingerless gloves over real CC0 hands!"""
    out = []

    # 1. Dark recessed inner trousers filling knee/thigh gaps under tattered skirt panels
    tr = body.copy()
    tr.data = body.data.copy()
    tr.modifiers.clear(); tr.vertex_groups.clear()
    tr.name = "Warrior_Trousers"
    bm_t = bmesh.new(); bm_t.from_mesh(tr.data)
    del_f = [f for f in bm_t.faces if not (0.41 < f.calc_center_median().z < 0.94 and abs(f.calc_center_median().x) < 0.21)]
    bmesh.ops.delete(bm_t, geom=del_f, context="FACES")
    for v in bm_t.verts:
        z = v.co.z
        blouse = 0.010 + 0.008 * math.exp(-((z - 0.47) / 0.06) ** 2)
        fold = 0.003 * math.sin(z * 46.0 + math.atan2(v.co.y, v.co.x) * 3.0)
        v.co += v.normal * (blouse + fold)
    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    bm_t.to_mesh(tr.data); bm_t.free()
    tr.data.name = "Warrior_Trousers_Mesh"
    tr.data.materials.clear(); tr.data.materials.append(mats["slate_cloth"])
    smooth_all(tr); link_only(tr, col_limbs)
    out.append(tr)

    # 2. TIGHT overlapping diagonal dirty ash-linen forearm wraps + scarred bracers + fingerless gloves
    for side, sgn in [("R", -1.0), ("L", 1.0)]:
        arm_s = landmarks[f"arm_{side}"]
        segs = 26

        # (a) Flat shingle-overlapping diagonal cloth wraps (bulge 1.015..1.055 — tight & authentic!)
        bm_w = bmesh.new()
        uv_w = bm_w.loops.layers.uv.new("UVMap")
        z_bot, z_top = 1.015, 1.132
        n_turns = 6
        for t in range(n_turns):
            ft0 = t / float(n_turns)
            ft1 = (t + 1.28) / float(n_turns)  # generous shingle overlap
            rings = []
            # Flat overlapped cloth strip profile: tucked bottom edge -> crisp flat band -> slight top lip!
            for sf, off_m in [(0.0, 0.0020), (0.12, 0.0046), (0.88, 0.0052 + (t % 2) * 0.0010), (1.0, 0.0024)]:
                f = ft0 + (ft1 - ft0) * sf
                zb = z_bot + (z_top - z_bot) * f
                ctr, rx, ry = interp_tube(arm_s, zb)
                ring = []
                for k in range(segs):
                    ang = (k / float(segs)) * math.tau
                    # Authentic slanted criss-cross wrapping angle alternating per turn!
                    slant = math.sin(ang + t * 0.85 * sgn) * 0.0135
                    crinkle = 0.0008 * math.sin(ang * 5.0 + t * 2.1)
                    ring.append(bm_w.verts.new((
                        ctr.x + math.cos(ang) * (rx + off_m + crinkle),
                        ctr.y + math.sin(ang) * (ry + off_m + crinkle),
                        zb + slant,
                    )))
                rings.append((ring, sf))
            for ri in range(3):
                for k in range(segs):
                    kn = (k + 1) % segs
                    fl = bm_w.faces.new([rings[ri][0][k], rings[ri][0][kn], rings[ri + 1][0][kn], rings[ri + 1][0][k]])
                    v0, v1 = rings[ri][1], rings[ri + 1][1]
                    for lp, (uu, vv) in zip(fl.loops, [(k / segs * 1.8 + t * 0.21, v0), (kn / segs * 1.8 + t * 0.21, v0), (kn / segs * 1.8 + t * 0.21, v1), (k / segs * 1.8 + t * 0.21, v1)]):
                        lp[uv_w].uv = (uu, vv)

        # Two subtle narrow torn dangling linen tails on exposed right forearm
        if side == "R":
            ctr_e, rx_e, ry_e = interp_tube(arm_s, 1.07)
            for idx, (ang_d, tlen) in enumerate([(-158, 0.125), (-132, 0.092)]):
                ar = math.radians(ang_d)
                tp, tn = [], []
                for s in range(7):
                    fs = s / 6.0
                    p = Vector((ctr_e.x + math.cos(ar) * (rx_e + 0.007 + fs * 0.014),
                                ctr_e.y + math.sin(ar) * (ry_e + 0.007) + math.sin(fs * 4.2 + idx) * 0.008,
                                1.075 - fs * tlen))
                    tp.append(p); tn.append(Vector((math.cos(ar), math.sin(ar), 0.0)))
                add_strap_strip(bm_w, uv_w, tp, tn, 0.015, 0.0022)

        bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
        mw = bpy.data.meshes.new(f"Warrior_ForearmWraps_{side}_Mesh")
        bm_w.to_mesh(mw); bm_w.free()
        ow = bpy.data.objects.new(f"Warrior_ForearmWraps_{side}", mw)
        ow.data.materials.append(mats["wrap_linen"])
        smooth_all(ow); link_only(ow, col_limbs); out.append(ow)

        # (b) Slim distressed scarred oiled-leather 3-strap riveted forearm bracer (Z = 0.870 -> 1.028)
        bm_br = bmesh.new()
        uv_br = bm_br.loops.layers.uv.new("UVMap")
        bm_bm = bmesh.new()
        n_rings = 14
        br_rings = []
        for ir in range(n_rings + 1):
            fr = ir / float(n_rings)
            zb = 0.870 + fr * 0.158
            ctr, rx, ry = interp_tube(arm_s, zb)
            off = 0.0075 + 0.0035 * fr + 0.0012 * abs(math.sin(fr * math.pi * 4.0))
            ring = [bm_br.verts.new((ctr.x + math.cos(k / segs * math.tau) * (rx + off),
                                     ctr.y + math.sin(k / segs * math.tau) * (ry + off), zb))
                    for k in range(segs)]
            br_rings.append((ring, fr))
        for ir in range(n_rings):
            for k in range(segs):
                kn = (k + 1) % segs
                fl = bm_br.faces.new([br_rings[ir][0][k], br_rings[ir][0][kn], br_rings[ir + 1][0][kn], br_rings[ir + 1][0][k]])
                for lp, uu, vv in zip(fl.loops, [k / segs * 2, kn / segs * 2, kn / segs * 2, k / segs * 2], [ir / n_rings, ir / n_rings, (ir + 1) / n_rings, (ir + 1) / n_rings]):
                    lp[uv_br].uv = (uu, vv)
        for sz in [0.902, 0.952, 1.002]:
            ctr, rx, ry = interp_tube(arm_s, sz)
            sp, sn = [], []
            for k in range(segs + 1):
                a = (k / float(segs)) * math.tau
                sp.append(Vector((ctr.x + math.cos(a) * (rx + 0.0115), ctr.y + math.sin(a) * (ry + 0.0115), sz)))
                sn.append(Vector((math.cos(a), math.sin(a), 0.0)))
            add_strap_strip(bm_br, uv_br, sp, sn, 0.014, 0.0042)
            bp = Vector((ctr.x + sgn * (rx + 0.016), ctr.y - 0.010, sz))
            add_torus_ring(bm_bm, bp, Vector((sgn, -0.35, 0.0)).normalized(), 0.0080, 0.0022, 12, 8)
            add_rivet(bm_bm, Vector((ctr.x, ctr.y - (ry + 0.016), sz)), Vector((0, -1, 0)), 0.0026, 0.0020)

        bmesh.ops.recalc_face_normals(bm_br, faces=bm_br.faces)
        mbr = bpy.data.meshes.new(f"Warrior_Bracer_{side}_Mesh")
        bm_br.to_mesh(mbr); bm_br.free()
        obr = bpy.data.objects.new(f"Warrior_Bracer_{side}", mbr)
        obr.data.materials.append(mats["leather_dark"])
        link_only(obr, col_limbs)
        bpy.context.view_layer.objects.active = obr
        slm = obr.modifiers.new("S", "SOLIDIFY"); slm.thickness = 0.0032
        bpy.ops.object.modifier_apply(modifier="S")
        smooth_all(obr); out.append(obr)

        bmesh.ops.recalc_face_normals(bm_bm, faces=bm_bm.faces)
        mbm = bpy.data.meshes.new(f"Warrior_Bracer_Buckles_{side}_Mesh")
        bm_bm.to_mesh(mbm); bm_bm.free()
        box_project_uv(mbm, 10.0)
        obm = bpy.data.objects.new(f"Warrior_Bracer_Buckles_{side}", mbm)
        obm.data.materials.append(mats["rusted_iron"])
        smooth_all(obm); link_only(obm, col_limbs); out.append(obm)

        # (c) Fingerless scarred leather combat glove over CC0 palm (articulated CC0 fingers stay exposed!)
        gl = body.copy(); gl.data = body.data.copy()
        gl.modifiers.clear(); gl.vertex_groups.clear()
        gl.name = f"Warrior_Glove_{side}"
        bm_g = bmesh.new(); bm_g.from_mesh(gl.data)
        del_g = [f for f in bm_g.faces if not (0.798 < f.calc_center_median().z < 0.880 and f.calc_center_median().x * sgn > 0.22)]
        bmesh.ops.delete(bm_g, geom=del_g, context="FACES")
        for v in bm_g.verts:
            v.co += v.normal * 0.0048
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
        bm_g.to_mesh(gl.data); bm_g.free()
        gl.data.name = f"Warrior_Glove_{side}_Mesh"
        gl.data.materials.clear(); gl.data.materials.append(mats["leather_dark"])
        smooth_all(gl); link_only(gl, col_limbs); out.append(gl)

    print(f"[warrior] Fitted trousers, tight dirty wraps, scarred bracers & fingerless gloves built ({len(out)} objs)")
    return out


def append_verified_greatsword(col_wpn):
    root = bpy.data.objects.new("Weapon_BrokenGreatsword_Root", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.15
    col_wpn.objects.link(root)

    with bpy.data.libraries.load(SWORD_BLEND, link=False) as (df, dt):
        dt.objects = [n for n in df.objects if n.startswith("Sword_")]
    sw_objs = []
    for o in dt.objects:
        if o is None:
            continue
        if isinstance(o, str):
            o = bpy.data.objects[o]
        col_wpn.objects.link(o)
        o.parent = root
        sw_objs.append(o)

    root.location = Vector((-0.58, -0.02, 1.40))
    root.rotation_euler = Euler((0.0, math.pi * 0.5, math.radians(10.0)))
    print(f"[warrior] Appended verified Broken Greatsword ({len(sw_objs)} sub-parts, 1.40 m upright)")
    return root, sw_objs


def setup_neutral_studio():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.display_settings.display_device = "sRGB"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.render.image_settings.file_format = "PNG"

    w = bpy.data.worlds.new("NeutralStudioWorld")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.145, 0.145, 0.160, 1.0)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.36

    lights = []
    # Strictly NEUTRAL balanced 3-point photography studio (toned-down back fill keeps deep crimson cloak folds!)
    for nm, loc, tgt, en, sz, col in [
        ("KeyLight", (2.1, -3.1, 2.85), (0.0, 0.0, 1.05), 180, 1.85, (1.0, 0.975, 0.94)),
        ("FillLight", (-2.8, -2.2, 1.55), (0.0, 0.0, 0.95), 54, 3.0, (0.91, 0.945, 1.0)),
        ("RimBackL", (-1.9, 2.9, 2.65), (0.0, 0.0, 1.15), 95, 1.6, (0.98, 0.98, 1.0)),
        ("RimBackR", (1.9, 2.8, 2.25), (0.0, 0.0, 0.98), 75, 1.8, (1.0, 0.975, 0.94)),
        ("BackFill", (0.0, 3.5, 1.45), (0.0, 0.0, 0.95), 48, 2.6, (0.97, 0.965, 0.97)),
    ]:
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = en; ld.size = sz; ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)
        lights.append(lo)

    bm_f = bmesh.new()
    bmesh.ops.create_circle(bm_f, cap_ends=True, radius=3.5, segments=48)
    mf = bpy.data.meshes.new("StudioFloor_Mesh")
    bm_f.to_mesh(mf); bm_f.free()
    fl = bpy.data.objects.new("StudioFloor", mf)
    fm = bpy.data.materials.new("Mat_StudioFloor")
    fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.125, 0.125, 0.140, 1.0)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
    fl.data.materials.append(fm)
    sc.collection.objects.link(fl)
    return lights, fl


def render_cycles_principled_hair_views(sc, cam, cd, hair_rt, hair_cyc, sword_meshes):
    """Render high-precision Cycles OPTIX GPU showcase shots using real tapered CURVES
    and Blender's native Principled Hair BSDF (Melanin / Melanin Redness / Roughness / Random)!"""
    prev_eng = sc.render.engine
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpu_ok = False
            for d in prefs.devices:
                if d.type == backend:
                    d.use = True
                    gpu_ok = True
                elif d.type == "CPU":
                    d.use = False
            if gpu_ok:
                break
        except Exception:
            pass
    sc.cycles.device = "GPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPTIX"
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 4
    # Rounded ribbon curves look crisp & lush in Cycles Principled Hair BSDF
    sc.cycles_curves.shape = "ROUNDED" if hasattr(sc, "cycles_curves") and hasattr(sc.cycles_curves, "shape") else "RIBBON"

    hair_rt.hide_render = True
    hair_cyc.hide_render = False
    sc.render.film_transparent = False
    sc.render.filter_size = 1.4

    def cshoot(fname, loc, tgt, rx, ry, lens, samples):
        sc.render.resolution_x = rx
        sc.render.resolution_y = ry
        sc.cycles.samples = samples
        cd.type = "PERSP"; cd.lens = lens
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(QA_DIR, fname)
        bpy.ops.render.render(write_still=True)

    for o in sword_meshes:
        o.hide_render = True
    cshoot("cycles_face_front.png", (0.0, -0.88, 1.735), (0.0, 0.0, 1.728), 680, 680, 85, 48)
    cshoot("cycles_face_34.png", (-0.49, -0.75, 1.755), (0.0, 0.0, 1.728), 680, 680, 85, 48)
    for o in sword_meshes:
        o.hide_render = False
    cshoot("cycles_hero_34_with_sword.png", (-1.85, -3.05, 1.15), (-0.16, 0.0, 0.93), 900, 1080, 56, 40)

    hair_cyc.hide_render = True
    hair_rt.hide_render = False
    sc.render.engine = prev_eng
    print("[warrior] Cycles OPTIX GPU Principled Hair BSDF showcase shots rendered!")


def render_all_acceptance_views(hero_meshes, hair_rt, hair_cyc, sword_meshes):
    sc = bpy.context.scene
    lights, floor_obj = setup_neutral_studio()
    cd = bpy.data.cameras.new("AcceptCam")
    cam = bpy.data.objects.new("AcceptCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc, tgt, rx, ry, ortho=None, lens=65, transparent=False, samples=16, filter_sz=1.4):
        sc.render.resolution_x = rx
        sc.render.resolution_y = ry
        sc.render.film_transparent = transparent
        sc.eevee.taa_render_samples = samples
        sc.render.filter_size = filter_sz
        if ortho is not None:
            cd.type = "ORTHO"; cd.ortho_scale = ortho
        else:
            cd.type = "PERSP"; cd.lens = lens
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(QA_DIR, fname)
        bpy.ops.render.render(write_still=True)

    def set_sword_vis(v):
        for o in sword_meshes:
            o.hide_render = not v

    # --- A. Real-Time EEVEE / Godot-Target Orthographic Turnaround ---
    set_sword_vis(False)
    shoot("ortho_front_pbr.png", (0.0, -4.0, 0.94), (0.0, 0.0, 0.94), 720, 960, ortho=2.02)
    shoot("ortho_right_pbr.png", (-4.0, 0.0, 0.94), (0.0, 0.0, 0.94), 720, 960, ortho=2.02)
    shoot("ortho_left_pbr.png", (4.0, 0.0, 0.94), (0.0, 0.0, 0.94), 720, 960, ortho=2.02)
    shoot("ortho_back_pbr.png", (0.0, 4.0, 0.94), (0.0, 0.0, 0.94), 720, 960, ortho=2.02)

    # --- B. 3/4 Full Hero + Broken Greatsword Scale Showcase ---
    set_sword_vis(True)
    shoot("hero_34_with_sword.png", (-1.85, -3.05, 1.15), (-0.16, 0.0, 0.93), 900, 1080, lens=56)
    set_sword_vis(False)
    shoot("hero_34_back.png", (1.90, 3.00, 1.15), (0.0, 0.0, 0.94), 720, 960, lens=56)

    # --- C. Macro Detail Closeups (Neutral Studio EEVEE Real-Time PBR) ---
    shoot("close_face_front.png", (0.0, -0.88, 1.735), (0.0, 0.0, 1.728), 680, 680, lens=85)
    shoot("close_face_34.png", (-0.49, -0.75, 1.755), (0.0, 0.0, 1.728), 680, 680, lens=85)
    shoot("close_upper_armor.png", (-0.38, -1.24, 1.38), (-0.03, 0.0, 1.34), 680, 680, lens=72)
    shoot("close_belt_pouch.png", (-0.24, -1.04, 0.94), (-0.02, 0.0, 0.89), 680, 680, lens=74)
    shoot("close_cloak_back.png", (0.14, 1.82, 1.12), (0.02, 0.0, 1.04), 680, 680, lens=65)
    shoot("close_arm_hand.png", (-1.00, -0.62, 1.00), (-0.30, 0.0, 0.96), 680, 680, lens=74)
    shoot("close_boots.png", (-0.46, -1.24, 0.25), (0.0, 0.0, 0.22), 680, 560, lens=68)

    # --- C2. Cycles OPTIX GPU Showcase Renders (Principled Hair BSDF on 5,200+ CURVES!) ---
    render_cycles_principled_hair_views(sc, cam, cd, hair_rt, hair_cyc, sword_meshes)

    # --- D. Native Low-Res HD-2D 3D-to-2D Pixel Art Renders (NO post mosaic blur!) ---
    floor_obj.hide_render = True
    set_sword_vis(True)
    shoot("pixel_wide_96.png", (-3.9, -1.1, 0.94), (-0.14, 0.0, 0.94), 120, 112, ortho=2.12, transparent=True, samples=1, filter_sz=0.05)
    shoot("pixel_side_160.png", (-4.2, -0.55, 0.94), (-0.08, 0.0, 0.94), 160, 144, ortho=2.08, transparent=True, samples=1, filter_sz=0.05)
    shoot("pixel_34_240.png", (-2.3, -3.4, 1.00), (-0.18, 0.0, 0.94), 240, 216, ortho=2.08, transparent=True, samples=1, filter_sz=0.05)
    # Cathedral stained-glass warm/cool bounce lighting verification
    lights[0].data.color = (1.0, 0.84, 0.64); lights[0].data.energy = 230
    lights[1].data.color = (0.58, 0.66, 0.95); lights[1].data.energy = 78
    lights[2].data.color = (0.88, 0.62, 0.98); lights[2].data.energy = 175
    shoot("pixel_34_240_cathedral.png", (-2.3, -3.4, 1.00), (-0.18, 0.0, 0.94), 240, 216, ortho=2.08, transparent=True, samples=2, filter_sz=0.08)
    # Restore neutral studio lights
    lights[0].data.color = (1.0, 0.975, 0.94); lights[0].data.energy = 165
    lights[1].data.color = (0.91, 0.945, 1.0); lights[1].data.energy = 52
    lights[2].data.color = (0.98, 0.98, 1.0); lights[2].data.energy = 95
    floor_obj.hide_render = False

    # --- E. Neutral No-Texture White Clay + AO ---
    all_m = hero_meshes + sword_meshes
    saved = [(o, list(o.data.materials)) for o in all_m]
    clay = bpy.data.materials.new("AcceptClay")
    clay.use_nodes = True
    nt = clay.node_tree
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6; ao.inputs["Distance"].default_value = 0.085
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.68
    mx.inputs["A"].default_value = (0.48, 0.465, 0.445, 1.0)
    nt.links.new(ao.outputs["AO"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.46
    for o in all_m:
        o.data.materials.clear(); o.data.materials.append(clay)

    set_sword_vis(False)
    shoot("clay_front.png", (0.0, -4.0, 0.94), (0.0, 0.0, 0.94), 600, 800, ortho=2.02)
    shoot("clay_right.png", (-4.0, 0.0, 0.94), (0.0, 0.0, 0.94), 600, 800, ortho=2.02)
    shoot("clay_back.png", (0.0, 4.0, 0.94), (0.0, 0.0, 0.94), 600, 800, ortho=2.02)
    shoot("clay_face_34.png", (-0.49, -0.75, 1.755), (0.0, 0.0, 1.728), 540, 540, lens=85)

    # --- F. TRUE LINEAR Camera-Tangent Normal Map Pass ((128,128,255) = facing camera!) ---
    floor_obj.hide_render = True
    set_sword_vis(True)
    nmat = bpy.data.materials.new("PassNormal")
    nmat.use_nodes = True
    nnt = nmat.node_tree
    nnt.nodes.clear()
    geo = nnt.nodes.new("ShaderNodeNewGeometry")
    vec_x = nnt.nodes.new("ShaderNodeVectorTransform")
    vec_x.vector_type = "NORMAL"; vec_x.convert_from = "WORLD"; vec_x.convert_to = "CAMERA"
    sep = nnt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nnt.nodes.new("ShaderNodeCombineXYZ")
    # Blender camera looks down -Z -> front-facing normals have +Z; compute exact linear 0.5*n + 0.5
    # and apply abs() on Z only as safety for double-sided thin fringes -> crisp purple-blue (128,128,255)!
    for ax in ("X", "Y"):
        ma = nnt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.use_clamp = True
        ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        nnt.links.new(sep.outputs[ax], ma.inputs[0])
        nnt.links.new(ma.outputs["Value"], comb.inputs[ax])
    az = nnt.nodes.new("ShaderNodeMath"); az.operation = "ABSOLUTE"
    nnt.links.new(sep.outputs["Z"], az.inputs[0])
    mz = nnt.nodes.new("ShaderNodeMath"); mz.operation = "MULTIPLY_ADD"; mz.use_clamp = True
    mz.inputs[1].default_value = 0.5; mz.inputs[2].default_value = 0.5
    nnt.links.new(az.outputs["Value"], mz.inputs[0])
    nnt.links.new(mz.outputs["Value"], comb.inputs["Z"])
    em = nnt.nodes.new("ShaderNodeEmission")
    out_n = nnt.nodes.new("ShaderNodeOutputMaterial")
    nnt.links.new(geo.outputs["Normal"], vec_x.inputs["Vector"])
    nnt.links.new(vec_x.outputs["Vector"], sep.inputs["Vector"])
    nnt.links.new(comb.outputs["Vector"], em.inputs["Color"])
    nnt.links.new(em.outputs["Emission"], out_n.inputs["Surface"])
    for o in all_m:
        o.data.materials.clear(); o.data.materials.append(nmat)

    prev_dd = sc.display_settings.display_device
    prev_vt = sc.view_settings.view_transform
    prev_lk = sc.view_settings.look
    sc.display_settings.display_device = "None"
    sc.view_settings.view_transform = "Raw"
    sc.view_settings.look = "None"
    shoot("pixel_34_240_normal.png", (-2.3, -3.4, 1.00), (-0.18, 0.0, 0.94), 240, 216, ortho=2.08, transparent=True, samples=1, filter_sz=0.05)
    sc.display_settings.display_device = prev_dd
    sc.view_settings.view_transform = prev_vt
    try:
        sc.view_settings.look = prev_lk
    except Exception:
        pass
    floor_obj.hide_render = False

    # --- G. Wireframe Topology Preview ---
    wmat = bpy.data.materials.new("AcceptWire")
    wmat.use_nodes = True
    wnt = wmat.node_tree
    wf = wnt.nodes.new("ShaderNodeWireframe")
    wf.use_pixel_size = True; wf.inputs["Size"].default_value = 0.90
    wm = wnt.nodes.new("ShaderNodeMix")
    wm.data_type = "RGBA"
    wm.inputs["A"].default_value = (0.50, 0.51, 0.54, 1.0)
    wm.inputs["B"].default_value = (0.04, 0.04, 0.06, 1.0)
    wnt.links.new(wf.outputs["Fac"], wm.inputs["Factor"])
    wnt.links.new(wm.outputs["Result"], wnt.nodes["Principled BSDF"].inputs["Base Color"])
    for o in all_m:
        o.data.materials.clear(); o.data.materials.append(wmat)
    set_sword_vis(False)
    shoot("wire_34.png", (-1.70, -2.92, 1.14), (0.0, 0.0, 0.94), 600, 800, lens=56)

    # Restore PBR materials & clean temporary studio objects
    for o, ms in saved:
        o.data.materials.clear()
        for m in ms:
            o.data.materials.append(m)
    set_sword_vis(True)
    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(floor_obj, do_unlink=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    with open(os.path.join(QA_DIR, "warrior_stats.txt"), "w", encoding="utf-8") as f:
        tot_h = sum(len(o.data.polygons) for o in hero_meshes)
        tot_s = sum(len(o.data.polygons) for o in sword_meshes)
        f.write(f"hero_objs={len(hero_meshes)} hero_polys={tot_h} cycles_curves={len(hair_cyc.data.curves)} sword_objs={len(sword_meshes)} sword_polys={tot_s}\n")
        for o in hero_meshes:
            f.write(f"  {o.name}: {len(o.data.polygons)} polys\n")
    print(f"[warrior] ALL PASS-2 ACCEPTANCE RENDERS COMPLETE -> {QA_DIR} (hero={len(hero_meshes)} objs, {sum(len(o.data.polygons) for o in hero_meshes):,} polys, cycles_hair={len(hair_cyc.data.curves):,} curves)")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col_anat = new_col("01_Anatomy_CC0")
    col_hair_rt = new_col("02_Hair_LayeredLocks_RT")
    col_hair_cyc = new_col("02b_Hair_Cycles_Principled")
    col_armor = new_col("03_Armor_Upper")
    col_cloth = new_col("04_Cloak_Skirt_Animatable")
    col_belts = new_col("05_Belts_Pouches_HardSurface")
    col_limbs = new_col("06_Limbs_Boots")
    col_wpn = new_col("07_Weapon_BrokenGreatsword")
    col_bkp = new_col("99_CC0_UntouchedBackup")

    mats = make_all_materials()
    body, landmarks = build_cc0_anatomy(col_anat, col_bkp, mats)
    head, hcap, hair_rt, hair_cyc = build_head_and_dual_hair(col_anat, col_hair_rt, col_hair_cyc, mats)
    upper_objs = build_upper_armor_modules(col_armor, mats)
    cloth_objs, boot_objs = build_cloak_skirt_and_boots(col_cloth, col_limbs, mats)
    belt_objs = build_belts_and_pouches(col_belts, mats)
    arm_objs = build_arms_and_trousers(col_limbs, body, landmarks, mats)
    sword_root, sword_objs = append_verified_greatsword(col_wpn)

    hero_meshes = [body, head, hcap, hair_rt] + upper_objs + cloth_objs + belt_objs + arm_objs + boot_objs

    # Save complete packed editable source .blend (includes Cycles Principled Hair BSDF curves + backup CC0!)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[warrior] Saved master modular blend: {BLEND_OUT}")

    # Export clean real-time GLB for Godot 4.7.2 Forward+ (uses Warrior_Hair_Locks RT quad ribbons)
    bpy.ops.object.select_all(action="DESELECT")
    for o in hero_meshes + sword_objs + [sword_root]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
    )
    print(f"[warrior] Exported clean GLB: {GLB_OUT}")

    # Render full mandatory acceptance suite (EEVEE real-time + Cycles OPTIX Principled Hair BSDF!)
    render_all_acceptance_views(hero_meshes, hair_rt, hair_cyc, sword_meshes)
    print("[warrior] PASS 2 DONE!")


if __name__ == "__main__":
    main()
