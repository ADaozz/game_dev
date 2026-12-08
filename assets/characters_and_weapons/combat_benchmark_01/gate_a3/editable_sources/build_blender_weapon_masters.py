r"""
Blender 5.3 Authoritative Static 3D Digital Weapon Masters Builder — Pass 2 (AAA Dark-Fantasy Polish).
Builds ONE authoritative digital model per weapon strictly matching the frozen orthographic masters:
  - art/combat_benchmark_01/gate_a3/weapon_3d_masters/sword_a/sword_a_master.{blend,glb}
  - art/combat_benchmark_01/gate_a3/weapon_3d_masters/sword_b/sword_b_master.{blend,glb}

Renders ALL 4 mandatory consistent views + structural Region-ID passes from the SAME model:
  1. Broadside (Orthographic) + Broadside Region-ID
  2. Edge-on / Spine Profile (Orthographic)
  3. Three-Quarter Full-Weapon Hero View (Perspective)
  4. Pose-Derived Combat-Ready Orientation (matching Stance 1 exact grip axis: +16.5 deg Sword A, +13.2 deg Sword B!)
     + Combat-Ready Region-ID pass (powering clean 1x / 2x / 4x pixel-density sprites & decoupled future masks!)
"""
import bpy
import bmesh
import json
import math
from pathlib import Path
from mathutils import Vector, Matrix, Euler

ROOT = Path(r"D:\combat_art_benchmark_01")
A3_DIR = ROOT / "art/combat_benchmark_01/gate_a3"
CONTOUR_JSON = A3_DIR / "editable_sources/master_weapon_contours.json"

# Pose-derived grip axes measured directly from approved Stance 1 complete holding-pose masters!
POSE_DERIVED_ANGLES_DEG = {
    "sword_a": {"pitch_down_deg": 16.5, "oblique_yaw_deg": 6.0, "roll_deg": -5.0},
    "sword_b": {"pitch_down_deg": 13.2, "oblique_yaw_deg": 6.0, "roll_deg": -5.0},
}

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def make_pbr_mat(name, base_col, metallic=0.88, roughness=0.36, bump_strength=0.05, noise_scale=42.0, patina_mix=0.22):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.68
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    # Subtle forged surface tonal variation (weathered blackened iron patina!)
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = 'RGBA'
    dark_col = (base_col[0] * (1.0 - patina_mix), base_col[1] * (1.0 - patina_mix), base_col[2] * (1.0 - patina_mix), 1.0)
    hi_col   = (min(1.0, base_col[0] * (1.0 + patina_mix * 0.9)), min(1.0, base_col[1] * (1.0 + patina_mix * 0.9)), min(1.0, base_col[2] * (1.0 + patina_mix * 0.9)), 1.0)
    mix_col.inputs["A"].default_value = dark_col
    mix_col.inputs["B"].default_value = hi_col
    nt.links.new(noise.outputs["Fac"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.25
    ramp.inputs["From Max"].default_value = 0.78
    ramp.inputs["To Min"].default_value = max(0.08, roughness - 0.11)
    ramp.inputs["To Max"].default_value = min(0.95, roughness + 0.14)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], bsdf.inputs["Roughness"])

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.0018
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat

def make_flat_id_mat(name, rgb):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat

def create_material_library():
    """
    Calibrated specifically to match the frozen approved Sword A & Sword B orthographic masters:
    deep weathered forged blackened steel, crisp honed cold-silver edge bevels, dark oxidized
    recessed fuller trough, restrained patinated dark antique bronze, and deep dark-espresso
    worn ribbed leather!
    """
    pbr = {
        "blade_body":      make_pbr_mat("Mat_BladeBody",      (0.072, 0.075, 0.082), metallic=0.92, roughness=0.40, bump_strength=0.055, noise_scale=46.0, patina_mix=0.28),
        "cutting_bevel":   make_pbr_mat("Mat_CuttingBevel",   (0.280, 0.295, 0.318), metallic=0.96, roughness=0.22, bump_strength=0.018, noise_scale=72.0, patina_mix=0.14),
        "blade_spine":     make_pbr_mat("Mat_BladeSpine",     (0.062, 0.064, 0.070), metallic=0.90, roughness=0.44, bump_strength=0.048, noise_scale=40.0, patina_mix=0.22),
        "fuller_recess":   make_pbr_mat("Mat_FullerRecess",   (0.026, 0.028, 0.032), metallic=0.88, roughness=0.48, bump_strength=0.040, noise_scale=52.0, patina_mix=0.20),
        "guard":           make_pbr_mat("Mat_GuardSteel",     (0.054, 0.055, 0.062), metallic=0.90, roughness=0.40, bump_strength=0.050, noise_scale=38.0, patina_mix=0.22),
        "bronze_trim":     make_pbr_mat("Mat_AntiqueBronze",  (0.205, 0.132, 0.062), metallic=0.88, roughness=0.35, bump_strength=0.035, noise_scale=44.0, patina_mix=0.20),
        "grip":            make_pbr_mat("Mat_RibbedLeather",  (0.048, 0.021, 0.011), metallic=0.02, roughness=0.74, bump_strength=0.090, noise_scale=95.0, patina_mix=0.26),
        "pommel":          make_pbr_mat("Mat_PommelSteel",    (0.058, 0.060, 0.067), metallic=0.90, roughness=0.38, bump_strength=0.045, noise_scale=40.0, patina_mix=0.22),
    }
    ids = {
        "blade_body":      make_flat_id_mat("ID_BladeBody",    (0.35, 0.35, 0.42)),
        "cutting_bevel":   make_flat_id_mat("ID_CuttingBevel", (0.95, 0.95, 1.00)),
        "blade_spine":     make_flat_id_mat("ID_BladeSpine",   (0.18, 0.45, 0.72)),
        "fuller_recess":   make_flat_id_mat("ID_FullerRecess", (0.05, 0.82, 0.98)),
        "guard":           make_flat_id_mat("ID_Guard",        (0.92, 0.52, 0.10)),
        "bronze_trim":     make_flat_id_mat("ID_BronzeTrim",   (0.98, 0.84, 0.18)),
        "grip":            make_flat_id_mat("ID_Grip",         (0.68, 0.25, 0.12)),
        "pommel":          make_flat_id_mat("ID_Pommel",       (0.65, 0.22, 0.82)),
    }
    return pbr, ids

def lerp_contour(stations, u):
    if u <= stations[0]["u"]:
        return stations[0]["top_norm"], stations[0]["bot_norm"]
    if u >= stations[-1]["u"]:
        return stations[-1]["top_norm"], stations[-1]["bot_norm"]
    for i in range(len(stations) - 1):
        u0, u1 = stations[i]["u"], stations[i + 1]["u"]
        if u0 <= u <= u1:
            t = (u - u0) / max(1e-6, (u1 - u0))
            return (
                stations[i]["top_norm"] * (1 - t) + stations[i + 1]["top_norm"] * t,
                stations[i]["bot_norm"] * (1 - t) + stations[i + 1]["bot_norm"] * t,
            )
    return 0.0, 0.0

def smooth_val(vals, radius=2):
    out = []
    n = len(vals)
    for i in range(n):
        lo = max(0, i - radius)
        hi = min(n, i + radius + 1)
        out.append(sum(vals[lo:hi]) / (hi - lo))
    return out

def build_ribbed_grip(name, x0, x1, y_center, half_h, half_t, mat_leather, mat_bronze, n_ribs=11):
    bm = bmesh.new()
    n_u = 84
    n_v = 24
    rings = []
    for iu in range(n_u + 1):
        t = iu / n_u
        x = x0 + t * (x1 - x0)
        swell = 1.0 + 0.055 * math.sin(math.pi * t)
        rib = 1.0 + 0.068 * (math.sin(math.pi * n_ribs * t) ** 2)
        is_collar = (t < 0.055 or t > 0.945)
        rad_h = half_h * (1.07 if is_collar else swell * rib)
        rad_t = half_t * (1.08 if is_collar else swell * rib)
        ring = []
        for iv in range(n_v):
            ang = 2.0 * math.pi * iv / n_v
            ring.append(bm.verts.new((x, y_center + math.cos(ang) * rad_h, math.sin(ang) * rad_t)))
        rings.append((ring, is_collar))

    for iu in range(n_u):
        r0, c0 = rings[iu]
        r1, c1 = rings[iu + 1]
        mat_idx = 1 if (c0 and c1) else 0
        for iv in range(n_v):
            jn = (iv + 1) % n_v
            f = bm.faces.new((r0[iv], r1[iv], r1[jn], r0[jn]))
            f.material_index = mat_idx
            f.smooth = True

    bm.faces.new(list(reversed(rings[0][0]))).material_index = 1
    bm.faces.new(rings[-1][0]).material_index = 1

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_leather)
    obj.data.materials.append(mat_bronze)
    return obj

# =============================================================================
# SWORD A — PENITENTIAL CROSS ARMING SWORD (Pass 2 Polished 3D Master)
# =============================================================================
def build_sword_a(contours, pbr):
    L = 1.04
    st = contours["sword_a"]["broadside"]["stations"]
    objs = []

    u_blade_start = 0.218
    u_fuller_start = 0.244
    u_fuller_end = 0.785
    n_u = 96
    us = [u_blade_start + (1.0 - u_blade_start) * (i / n_u) for i in range(n_u + 1)]

    raw_hw = []
    for u in us:
        top, bot = lerp_contour(st, u)
        hw = 0.5 * (abs(top) + abs(bot))
        if u < 0.245:
            hw = 0.0268
        raw_hw.append(hw)
    hw_s = smooth_val(raw_hw, radius=2)
    hw_s[-1] = 0.00035

    v_samples = [-1.0, -0.84, -0.70, -0.44, -0.34, -0.22, -0.10, 0.0, 0.10, 0.22, 0.34, 0.44, 0.70, 0.84, 1.0]
    v_ring = v_samples + list(reversed(v_samples[1:-1]))

    bm = bmesh.new()
    rings = []
    for iu, u in enumerate(us):
        x = u * L
        w_half = hw_s[iu] * L
        t_rel = (u - u_blade_start) / (1.0 - u_blade_start)
        half_thick = (0.0036 * (1.0 - 0.60 * t_rel) + 0.0003) * (1.0 if t_rel < 0.94 else max(0.12, (1.0 - t_rel) / 0.06))

        if u_fuller_start <= u <= u_fuller_end:
            f_t = (u - u_fuller_start) / (u_fuller_end - u_fuller_start)
            ramp_in = min(1.0, f_t / 0.04)
            ramp_out = min(1.0, (1.0 - f_t) / 0.18)
            fuller_env = math.sin(0.5 * math.pi * min(ramp_in, ramp_out))
            # Sharp lancet-point fuller termination taper!
            fuller_half_v = 0.35 * (0.12 + 0.88 * (ramp_out ** 0.7))
        else:
            fuller_env = 0.0
            fuller_half_v = 0.35

        def eval_z(v_abs):
            if v_abs >= 0.70:
                z_base = half_thick * max(0.02, (1.0 - v_abs) / 0.30) * 0.72
            else:
                z_base = half_thick * (0.72 + 0.28 * (1.0 - v_abs / 0.70))
            if fuller_env > 0.0 and v_abs < fuller_half_v:
                fv = v_abs / max(1e-4, fuller_half_v)
                recess = fuller_env * half_thick * 0.62 * (1.0 - fv * fv)
                return max(half_thick * 0.20, z_base - recess)
            return z_base

        ring = []
        for v in v_samples:
            ring.append(bm.verts.new((x, v * w_half, eval_z(abs(v)) if abs(v) < 0.999 else 0.0)))
        for v in reversed(v_samples[1:-1]):
            ring.append(bm.verts.new((x, v * w_half, -eval_z(abs(v)))))
        rings.append((ring, fuller_env, fuller_half_v))

    n_ring = len(rings[0][0])
    for iu in range(n_u):
        r0, f0, fhv0 = rings[iu]
        r1, f1, fhv1 = rings[iu + 1]
        f_mid = 0.5 * (f0 + f1)
        fhv_mid = 0.5 * (fhv0 + fhv1)
        for iv in range(n_ring):
            jn = (iv + 1) % n_ring
            f = bm.faces.new((r0[iv], r1[iv], r1[jn], r0[jn]))
            v_mid = 0.5 * (abs(v_ring[iv]) + abs(v_ring[jn]))
            if v_mid >= 0.71:
                f.material_index = 1
                f.smooth = False
            elif f_mid > 0.14 and v_mid <= fhv_mid:
                f.material_index = 2
                f.smooth = True
            else:
                f.material_index = 0
                f.smooth = False

    bm.faces.new(list(reversed(rings[0][0]))).material_index = 0
    bm.faces.new(rings[-1][0]).material_index = 1

    mesh_blade = bpy.data.meshes.new("SwordA_Blade")
    bm.to_mesh(mesh_blade)
    bm.free()
    obj_blade = bpy.data.objects.new("SwordA_Blade", mesh_blade)
    bpy.context.collection.objects.link(obj_blade)
    for m in (pbr["blade_body"], pbr["cutting_bevel"], pbr["fuller_recess"]):
        obj_blade.data.materials.append(m)
    objs.append(obj_blade)

    # 2. SCULPTED GOTHIC CROSSGUARD
    bm = bmesh.new()
    n_gy = 40
    g_rings = []
    for ig in range(n_gy + 1):
        s = -1.0 + 2.0 * (ig / n_gy)
        y = s * 0.106 * L
        x_center = (0.205 + 0.018 * (abs(s) ** 1.65)) * L
        tip_t = 1.0 - abs(s)
        hx = (0.0055 + 0.0125 * (tip_t ** 1.35)) * L
        hz = (0.0045 + 0.0110 * (tip_t ** 1.20)) * L
        if abs(s) > 0.96:
            hx *= 0.25
            hz *= 0.25
        pts = [
            (x_center + hx, y, 0.0),
            (x_center + hx * 0.35, y, hz),
            (x_center - hx * 0.45, y, hz * 0.85),
            (x_center - hx, y, 0.0),
            (x_center - hx * 0.45, y, -hz * 0.85),
            (x_center + hx * 0.35, y, -hz),
        ]
        g_rings.append([bm.verts.new(p) for p in pts])
    for ig in range(n_gy):
        r0, r1 = g_rings[ig], g_rings[ig + 1]
        for k in range(6):
            kn = (k + 1) % 6
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k])).material_index = 0
    bm.faces.new(g_rings[0]).material_index = 0
    bm.faces.new(list(reversed(g_rings[-1]))).material_index = 0
    mesh_guard = bpy.data.meshes.new("SwordA_Crossguard")
    bm.to_mesh(mesh_guard)
    bm.free()
    obj_guard = bpy.data.objects.new("SwordA_Crossguard", mesh_guard)
    bpy.context.collection.objects.link(obj_guard)
    obj_guard.data.materials.append(pbr["guard"])
    objs.append(obj_guard)

    # Pointed Gothic Bronze Langet Collar
    bm = bmesh.new()
    lx0, lx_mid, lx_tip = 0.193 * L, 0.214 * L, 0.256 * L
    ly_w = 0.023 * L
    lz_h = 0.0155 * L
    v_back_t  = bm.verts.new((lx0,  ly_w * 0.72, 0.0))
    v_back_b  = bm.verts.new((lx0, -ly_w * 0.72, 0.0))
    v_mid_t   = bm.verts.new((lx_mid,  ly_w, 0.0))
    v_mid_b   = bm.verts.new((lx_mid, -ly_w, 0.0))
    v_tip     = bm.verts.new((lx_tip, 0.0, 0.0))
    v_peak_p  = bm.verts.new((lx_mid + 0.004 * L, 0.0,  lz_h))
    v_peak_m  = bm.verts.new((lx_mid + 0.004 * L, 0.0, -lz_h))
    v_bpeak_p = bm.verts.new((lx0, 0.0,  lz_h * 0.82))
    v_bpeak_m = bm.verts.new((lx0, 0.0, -lz_h * 0.82))
    for tri in [
        (v_back_t, v_mid_t, v_peak_p), (v_back_t, v_peak_p, v_bpeak_p),
        (v_mid_t, v_tip, v_peak_p), (v_tip, v_mid_b, v_peak_p),
        (v_mid_b, v_back_b, v_peak_p), (v_back_b, v_bpeak_p, v_peak_p),
        (v_mid_t, v_back_t, v_peak_m), (v_peak_m, v_back_t, v_bpeak_m),
        (v_tip, v_mid_t, v_peak_m), (v_mid_b, v_tip, v_peak_m),
        (v_back_b, v_mid_b, v_peak_m), (v_bpeak_m, v_back_b, v_peak_m),
        (v_back_t, v_bpeak_p, v_bpeak_m), (v_back_b, v_bpeak_m, v_bpeak_p),
    ]:
        bm.faces.new(tri).material_index = 0
    mesh_langet = bpy.data.meshes.new("SwordA_BronzeLanget")
    bm.to_mesh(mesh_langet)
    bm.free()
    obj_langet = bpy.data.objects.new("SwordA_BronzeLanget", mesh_langet)
    bpy.context.collection.objects.link(obj_langet)
    obj_langet.data.materials.append(pbr["bronze_trim"])
    objs.append(obj_langet)

    # 3. 1H RIBBED DARK ESPRESSO LEATHER GRIP
    obj_grip = build_ribbed_grip(
        "SwordA_Grip", 0.068 * L, 0.195 * L, 0.0,
        half_h=0.0165 * L, half_t=0.0115 * L,
        mat_leather=pbr["grip"], mat_bronze=pbr["bronze_trim"], n_ribs=11
    )
    objs.append(obj_grip)

    # 4. BEVELED OCTAGONAL POMMEL WITH RECESSED CENTER WELL & SINGLE-MESH BRONZE CROSS RELIEF
    cx_pom = 0.036 * L
    r_pom = 0.0345 * L
    t_pom = 0.0145 * L
    bm = bmesh.new()
    n_oct = 8
    r_outer, r_bevel, r_inner = r_pom, r_pom * 0.80, r_pom * 0.64
    t_well = t_pom * 0.78
    ring_mid = [bm.verts.new((cx_pom + math.cos((i + 0.5) * math.pi / 4) * r_outer, math.sin((i + 0.5) * math.pi / 4) * r_outer, 0.0)) for i in range(n_oct)]
    ring_fp  = [bm.verts.new((cx_pom + math.cos((i + 0.5) * math.pi / 4) * r_bevel, math.sin((i + 0.5) * math.pi / 4) * r_bevel,  t_pom)) for i in range(n_oct)]
    ring_fm  = [bm.verts.new((cx_pom + math.cos((i + 0.5) * math.pi / 4) * r_bevel, math.sin((i + 0.5) * math.pi / 4) * r_bevel, -t_pom)) for i in range(n_oct)]
    ring_wp  = [bm.verts.new((cx_pom + math.cos((i + 0.5) * math.pi / 4) * r_inner, math.sin((i + 0.5) * math.pi / 4) * r_inner,  t_well)) for i in range(n_oct)]
    ring_wm  = [bm.verts.new((cx_pom + math.cos((i + 0.5) * math.pi / 4) * r_inner, math.sin((i + 0.5) * math.pi / 4) * r_inner, -t_well)) for i in range(n_oct)]
    for i in range(n_oct):
        jn = (i + 1) % n_oct
        bm.faces.new((ring_mid[i], ring_mid[jn], ring_fp[jn], ring_fp[i])).material_index = 0
        bm.faces.new((ring_fp[i], ring_fp[jn], ring_wp[jn], ring_wp[i])).material_index = 0
        bm.faces.new((ring_mid[jn], ring_mid[i], ring_fm[i], ring_fm[jn])).material_index = 0
        bm.faces.new((ring_fm[jn], ring_fm[i], ring_wm[i], ring_wm[jn])).material_index = 0
    bm.faces.new(ring_wp).material_index = 0
    bm.faces.new(list(reversed(ring_wm))).material_index = 0
    mesh_pom = bpy.data.meshes.new("SwordA_Pommel")
    bm.to_mesh(mesh_pom)
    bm.free()
    obj_pom = bpy.data.objects.new("SwordA_Pommel", mesh_pom)
    bpy.context.collection.objects.link(obj_pom)
    obj_pom.data.materials.append(pbr["pommel"])
    objs.append(obj_pom)

    # Single clean non-overlapping extruded 12-vertex Greek/Gothic cross relief on BOTH faces!
    bm = bmesh.new()
    a = r_pom * 0.44
    b = r_pom * 0.115
    cross_2d = [
        (-b,  a), ( b,  a), ( b,  b), ( a,  b),
        ( a, -b), ( b, -b), ( b, -a), (-b, -a),
        (-b, -b), (-a, -b), (-a,  b), (-b,  b),
    ]
    for sgn in (1.0, -1.0):
        z0 = sgn * t_well
        z1 = sgn * (t_pom + 0.0012 * L)
        v_bot = [bm.verts.new((cx_pom + px, py, z0)) for (px, py) in cross_2d]
        v_top = [bm.verts.new((cx_pom + px, py, z1)) for (px, py) in cross_2d]
        for k in range(12):
            kn = (k + 1) % 12
            if sgn > 0:
                bm.faces.new((v_bot[k], v_bot[kn], v_top[kn], v_top[k])).material_index = 0
            else:
                bm.faces.new((v_bot[kn], v_bot[k], v_top[k], v_top[kn])).material_index = 0
        bm.faces.new(v_top if sgn > 0 else list(reversed(v_top))).material_index = 0
    mesh_cross = bpy.data.meshes.new("SwordA_PommelCross")
    bm.to_mesh(mesh_cross)
    bm.free()
    obj_cross = bpy.data.objects.new("SwordA_PommelCross", mesh_cross)
    bpy.context.collection.objects.link(obj_cross)
    obj_cross.data.materials.append(pbr["bronze_trim"])
    objs.append(obj_cross)

    grip_x = 0.132 * L
    for o in objs:
        o.location.x -= grip_x
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.select_all(action='DESELECT')

    landmarks = {
        "total_length_m": L,
        "grip_origin_m": [0.0, 0.0, 0.0],
        "pommel_end_m": [round(-grip_x, 4), 0.0, 0.0],
        "blade_root_m": [round(0.218 * L - grip_x, 4), 0.0, 0.0],
        "fuller_start_m": [round(u_fuller_start * L - grip_x, 4), 0.0, 0.0],
        "fuller_end_m": [round(u_fuller_end * L - grip_x, 4), 0.0, 0.0],
        "blade_tip_m": [round(L - grip_x, 4), 0.0, 0.0],
    }
    return objs, landmarks

# =============================================================================
# SWORD B — CHURCH WAR BLADE (Pass 2 Polished 3D Master)
# =============================================================================
def build_sword_b(contours, pbr):
    L = 1.18
    st = contours["sword_b"]["broadside"]["stations"]
    objs = []

    u_blade_start = 0.222
    u_fuller_start = 0.242
    u_fuller_end = 0.745
    n_u = 104
    us = [u_blade_start + (1.0 - u_blade_start) * (i / n_u) for i in range(n_u + 1)]

    raw_top, raw_bot = [], []
    for u in us:
        top, bot = lerp_contour(st, u)
        if u < 0.242:
            top, bot = 0.0241, -0.0224
        raw_top.append(top)
        raw_bot.append(bot)
    top_s = smooth_val(smooth_val(raw_top, radius=3), radius=2)
    bot_s = smooth_val(smooth_val(raw_bot, radius=3), radius=2)
    tip_y = 0.5 * (top_s[-1] + bot_s[-1])
    top_s[-1] = tip_y + 0.00025
    bot_s[-1] = tip_y - 0.00025

    s_samples = [0.0, 0.14, 0.28, 0.48, 0.62, 0.69, 0.76, 0.83, 0.90, 0.97, 1.0]
    s_ring = s_samples + list(reversed(s_samples[1:]))

    bm = bmesh.new()
    rings = []
    for iu, u in enumerate(us):
        x = u * L
        y_bot = bot_s[iu] * L
        y_top = top_s[iu] * L
        w_blade = max(0.0007, y_top - y_bot)
        t_rel = (u - u_blade_start) / (1.0 - u_blade_start)
        half_thick = (0.0033 * (1.0 - 0.62 * t_rel) + 0.00025) * (1.0 if t_rel < 0.94 else max(0.12, (1.0 - t_rel) / 0.06))

        if u_fuller_start <= u <= u_fuller_end:
            f_t = (u - u_fuller_start) / (u_fuller_end - u_fuller_start)
            ramp_in = min(1.0, f_t / 0.04)
            ramp_out = min(1.0, (1.0 - f_t) / 0.18)
            fuller_env = math.sin(0.5 * math.pi * min(ramp_in, ramp_out))
        else:
            fuller_env = 0.0

        def eval_z_b(s):
            if s <= 0.28:
                z_base = half_thick * (0.02 + 0.68 * (s / 0.28))
            elif s <= 0.94:
                z_base = half_thick * (0.70 + 0.30 * ((s - 0.28) / 0.66))
            else:
                z_base = half_thick * (1.0 - 0.18 * ((s - 0.94) / 0.06))
            if fuller_env > 0.0 and 0.63 <= s <= 0.86:
                fs = (s - 0.745) / 0.115
                recess = fuller_env * half_thick * 0.64 * max(0.0, 1.0 - fs * fs)
                return max(half_thick * 0.18, z_base - recess)
            return z_base

        ring = []
        for s in s_samples:
            ring.append(bm.verts.new((x, y_bot + s * w_blade, eval_z_b(s) if s > 0.001 else 0.0)))
        for s in reversed(s_samples[1:]):
            ring.append(bm.verts.new((x, y_bot + s * w_blade, -eval_z_b(s))))
        rings.append((ring, fuller_env))

    n_ring = len(rings[0][0])
    for iu in range(n_u):
        r0, f0 = rings[iu]
        r1, f1 = rings[iu + 1]
        f_mid = 0.5 * (f0 + f1)
        u_mid = 0.5 * (us[iu] + us[iu + 1])
        for iv in range(n_ring):
            jn = (iv + 1) % n_ring
            f = bm.faces.new((r0[iv], r1[iv], r1[jn], r0[jn]))
            s_mid = 0.5 * (s_ring[iv] + s_ring[jn])
            if s_mid <= 0.28 or (u_mid >= 0.84 and s_mid >= 0.86):
                f.material_index = 1
                f.smooth = False
            elif f_mid > 0.14 and 0.65 <= s_mid <= 0.84:
                f.material_index = 2
                f.smooth = True
            elif s_mid >= 0.93:
                f.material_index = 3
                f.smooth = False
            else:
                f.material_index = 0
                f.smooth = False

    bm.faces.new(list(reversed(rings[0][0]))).material_index = 0
    bm.faces.new(rings[-1][0]).material_index = 1

    mesh_blade = bpy.data.meshes.new("SwordB_Blade")
    bm.to_mesh(mesh_blade)
    bm.free()
    obj_blade = bpy.data.objects.new("SwordB_Blade", mesh_blade)
    bpy.context.collection.objects.link(obj_blade)
    for m in (pbr["blade_body"], pbr["cutting_bevel"], pbr["fuller_recess"], pbr["blade_spine"]):
        obj_blade.data.materials.append(m)
    objs.append(obj_blade)

    # 2A. SCULPTED ANGLED GOTHIC SHIELD GUARD HOUSING (matching sword_b_hero_orthographic_master.png!)
    bm = bmesh.new()
    # Hexagonal faceted shield outline in XY extruded with beveled central ridge!
    shield_xy = [
        (0.194 * L,  0.025 * L),
        (0.214 * L,  0.035 * L),
        (0.244 * L,  0.022 * L),
        (0.248 * L, -0.004 * L),
        (0.236 * L, -0.028 * L),
        (0.200 * L, -0.036 * L),
    ]
    gz = 0.0155 * L
    v_mid = [bm.verts.new((px, py, 0.0)) for (px, py) in shield_xy]
    v_fp  = [bm.verts.new((px * 0.995 + 0.218 * L * 0.005, py * 0.78,  gz)) for (px, py) in shield_xy]
    v_fm  = [bm.verts.new((px * 0.995 + 0.218 * L * 0.005, py * 0.78, -gz)) for (px, py) in shield_xy]
    for i in range(6):
        jn = (i + 1) % 6
        bm.faces.new((v_mid[i], v_mid[jn], v_fp[jn], v_fp[i])).material_index = 0
        bm.faces.new((v_mid[jn], v_mid[i], v_fm[i], v_fm[jn])).material_index = 0
    bm.faces.new(v_fp).material_index = 0
    bm.faces.new(list(reversed(v_fm))).material_index = 0
    mesh_gh = bpy.data.meshes.new("SwordB_GuardHousing")
    bm.to_mesh(mesh_gh)
    bm.free()
    obj_gh = bpy.data.objects.new("SwordB_GuardHousing", mesh_gh)
    bpy.context.collection.objects.link(obj_gh)
    obj_gh.data.materials.append(pbr["guard"])
    objs.append(obj_gh)

    # 2B. Curved Rear Spine Quillon Spur
    bm = bmesh.new()
    spur_pts = [
        (0.200 * L, 0.026 * L, 0.0082 * L),
        (0.207 * L, 0.043 * L, 0.0064 * L),
        (0.216 * L, 0.056 * L, 0.0044 * L),
        (0.230 * L, 0.067 * L, 0.0012 * L),
    ]
    sp_rings = [[bm.verts.new((px + math.cos(k * math.pi / 3) * rad, py, math.sin(k * math.pi / 3) * rad * 0.85)) for k in range(6)] for (px, py, rad) in spur_pts]
    for i in range(len(sp_rings) - 1):
        r0, r1 = sp_rings[i], sp_rings[i + 1]
        for k in range(6):
            kn = (k + 1) % 6
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k])).material_index = 0
    bm.faces.new(sp_rings[-1]).material_index = 0
    mesh_spur = bpy.data.meshes.new("SwordB_RearSpur")
    bm.to_mesh(mesh_spur)
    bm.free()
    obj_spur = bpy.data.objects.new("SwordB_RearSpur", mesh_spur)
    bpy.context.collection.objects.link(obj_spur)
    obj_spur.data.materials.append(pbr["guard"])
    objs.append(obj_spur)

    # 2C. SUBSTANTIAL SCULPTED ASYMMETRICAL KNUCKLE-BOW
    bow_ctrl = [
        (0.078 * L, -0.014 * L, 0.0054 * L),
        (0.080 * L, -0.041 * L, 0.0058 * L),
        (0.095 * L, -0.061 * L, 0.0066 * L),
        (0.125 * L, -0.069 * L, 0.0072 * L),
        (0.160 * L, -0.068 * L, 0.0078 * L),
        (0.188 * L, -0.059 * L, 0.0094 * L),
        (0.207 * L, -0.044 * L, 0.0118 * L),
        (0.220 * L, -0.024 * L, 0.0132 * L),
    ]
    bow_dense = []
    for i in range(len(bow_ctrl) - 1):
        p0, p1, p2, p3 = bow_ctrl[max(0, i - 1)], bow_ctrl[i], bow_ctrl[i + 1], bow_ctrl[min(len(bow_ctrl) - 1, i + 2)]
        for sub in range(5):
            t = sub / 5.0
            t2, t3 = t * t, t * t * t
            def cr(a, b, c, d):
                return 0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3)
            bow_dense.append((cr(p0[0], p1[0], p2[0], p3[0]), cr(p0[1], p1[1], p2[1], p3[1]), cr(p0[2], p1[2], p2[2], p3[2])))
    bow_dense.append(bow_ctrl[-1])

    bm = bmesh.new()
    b_rings = []
    for i, (px, py, rad) in enumerate(bow_dense):
        p_prev = bow_dense[max(0, i - 1)]
        p_next = bow_dense[min(len(bow_dense) - 1, i + 1)]
        tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tl = max(1e-6, math.hypot(tx, ty))
        nx, ny = -ty / tl, tx / tl
        hz, hr = rad * 1.15, rad * 0.78
        prof = [(hr, 0.0), (hr * 0.65, hz), (-hr * 0.65, hz), (-hr, 0.0), (-hr * 0.65, -hz), (hr * 0.65, -hz)]
        b_rings.append([bm.verts.new((px + nx * a, py + ny * a, b)) for (a, b) in prof])
    for i in range(len(b_rings) - 1):
        r0, r1 = b_rings[i], b_rings[i + 1]
        for k in range(6):
            kn = (k + 1) % 6
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k])).material_index = 0
    bm.faces.new(b_rings[0]).material_index = 0
    bm.faces.new(list(reversed(b_rings[-1]))).material_index = 0
    mesh_bow = bpy.data.meshes.new("SwordB_KnuckleBow")
    bm.to_mesh(mesh_bow)
    bm.free()
    obj_bow = bpy.data.objects.new("SwordB_KnuckleBow", mesh_bow)
    bpy.context.collection.objects.link(obj_bow)
    obj_bow.data.materials.append(pbr["guard"])
    objs.append(obj_bow)

    # 2D. Three Warm Antique Dark-Bronze Rivets cleanly visible along lower curved cheek + subtle bronze trim
    bm = bmesh.new()
    rivet_locs = [(0.220 * L, -0.025 * L), (0.210 * L, -0.039 * L), (0.197 * L, -0.052 * L)]
    for (rx, ry) in rivet_locs:
        for sgn in (1.0, -1.0):
            bmesh.ops.create_icosphere(
                bm, subdivisions=2, radius=0.0044 * L,
                matrix=Matrix.Translation((rx, ry, sgn * 0.0138 * L)) @ Matrix.Diagonal((1.0, 1.0, 0.65, 1.0))
            )
    # Subtle beveled bronze inlay lozenge on guard cheek
    for sgn in (1.0, -1.0):
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=4, radius1=0.011 * L, radius2=0.007 * L, depth=0.0028 * L,
            matrix=Matrix.Translation((0.218 * L, 0.002 * L, sgn * 0.0156 * L))
        )
    mesh_riv = bpy.data.meshes.new("SwordB_BronzeRivets")
    bm.to_mesh(mesh_riv)
    bm.free()
    obj_riv = bpy.data.objects.new("SwordB_BronzeRivets", mesh_riv)
    bpy.context.collection.objects.link(obj_riv)
    obj_riv.data.materials.append(pbr["bronze_trim"])
    objs.append(obj_riv)

    # 3. 1H RIBBED DARK ESPRESSO LEATHER GRIP
    obj_grip = build_ribbed_grip(
        "SwordB_Grip", 0.076 * L, 0.196 * L, 0.002 * L,
        half_h=0.0155 * L, half_t=0.0112 * L,
        mat_leather=pbr["grip"], mat_bronze=pbr["bronze_trim"], n_ribs=10
    )
    objs.append(obj_grip)

    # 4. FACETED ELONGATED GOTHIC POMMEL
    bm = bmesh.new()
    pom_prof = [
        (0.000 * L, 0.0014 * L, 0.0014 * L),
        (0.016 * L, 0.0155 * L, 0.0115 * L),
        (0.042 * L, 0.0205 * L, 0.0145 * L),
        (0.064 * L, 0.0155 * L, 0.0115 * L),
        (0.078 * L, 0.0165 * L, 0.0120 * L),
    ]
    p_rings = [[bm.verts.new((px, 0.002 * L + math.cos(k * math.pi / 4) * rh, math.sin(k * math.pi / 4) * rt)) for k in range(8)] for (px, rh, rt) in pom_prof]
    for i in range(len(p_rings) - 1):
        r0, r1 = p_rings[i], p_rings[i + 1]
        for k in range(8):
            kn = (k + 1) % 8
            bm.faces.new((r0[k], r1[k], r1[kn], r0[kn])).material_index = 0
    bm.faces.new(list(reversed(p_rings[0]))).material_index = 0
    bm.faces.new(p_rings[-1]).material_index = 0
    mesh_pom = bpy.data.meshes.new("SwordB_Pommel")
    bm.to_mesh(mesh_pom)
    bm.free()
    obj_pom = bpy.data.objects.new("SwordB_Pommel", mesh_pom)
    bpy.context.collection.objects.link(obj_pom)
    obj_pom.data.materials.append(pbr["pommel"])
    objs.append(obj_pom)

    grip_x, grip_y = 0.136 * L, 0.002 * L
    for o in objs:
        o.location.x -= grip_x
        o.location.y -= grip_y
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.select_all(action='DESELECT')

    landmarks = {
        "total_length_m": L,
        "grip_origin_m": [0.0, 0.0, 0.0],
        "pommel_end_m": [round(-grip_x, 4), 0.0, 0.0],
        "blade_root_m": [round(0.222 * L - grip_x, 4), 0.0, 0.0],
        "fuller_start_m": [round(u_fuller_start * L - grip_x, 4), round(0.017 * L, 4), 0.0],
        "fuller_end_m": [round(u_fuller_end * L - grip_x, 4), round(0.016 * L, 4), 0.0],
        "blade_tip_m": [round(L - grip_x, 4), round(tip_y * L - grip_y, 4), 0.0],
    }
    return objs, landmarks

def compute_mesh_physics_proxy(objs):
    total_vol, total_mass = 0.0, 0.0
    weighted_com = Vector((0.0, 0.0, 0.0))
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        vol = abs(bm.calc_volume(signed=True))
        c_sum, area_sum = Vector((0.0, 0.0, 0.0)), 0.0
        for f in bm.faces:
            a = f.calc_area()
            c_sum += f.calc_center_median() * a
            area_sum += a
        c = c_sum / max(1e-9, area_sum)
        bm.free()
        rho = 1150.0 if "Grip" in o.name else (8600.0 if ("Bronze" in o.name or "Cross" in o.name) else 7850.0)
        m = vol * rho
        total_vol += vol
        total_mass += m
        weighted_com += c * m
    com = weighted_com / max(1e-9, total_mass)
    return {
        "proxy_mesh_volume_cm3": round(total_vol * 1e6, 2),
        "proxy_estimated_mass_kg": round(total_mass, 3),
        "proxy_center_of_mass_from_grip_mm": [round(com.x * 1000.0, 1), round(com.y * 1000.0, 1), round(com.z * 1000.0, 1)],
        "disclaimer": "Static 3D Blender art-master mesh volume/centroid estimate (solid carbon steel 7850 kg/m3, leather/wood grip 1150 kg/m3); full dynamic inertia tuning remains Stage B."
    }

def setup_moody_gothic_lighting():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - High Contrast'

    world = bpy.data.worlds.new("GothicMoodyWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.018, 0.021, 0.028, 1.0)
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    def add_area(name, loc, rot_deg, energy, sx, sy, col):
        ld = bpy.data.lights.new(name=name, type='AREA')
        ld.energy = energy
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)

    # Sculpted top-front directional cold-silver key (carves deep crisp recessed shadow in fuller + sharp lower catch ridge!)
    add_area("Key_GothicSilver", (0.45, 0.85, 0.90), (-44, 12, 0), 34.0, 1.35, 0.24, (0.88, 0.93, 1.0))
    # Cool-neutral lower cutting-bevel catch light (ensures Sword B's lower curved single cutting edge gleams crisply!)
    add_area("Fill_BevelCatch", (0.42, -0.82, 0.68), (52, -8, 0), 26.0, 1.55, 0.26, (0.94, 0.90, 0.86))
    # Crisp grazing rim behind-top for cold-silver bevel pop
    add_area("Rim_SteelEdge", (0.55, 0.42, -0.82), (154, 0, 0), 28.0, 1.50, 0.22, (0.80, 0.89, 1.0))

def create_ortho_camera(name, loc, target, ortho_scale, res_x, res_y, up_axis='Y'):
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = ortho_scale
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', up_axis).to_euler()
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.render.resolution_x = res_x
    bpy.context.scene.render.resolution_y = res_y
    return cam_obj

def create_persp_camera(name, loc, target, lens, res_x, res_y):
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = 'PERSP'
    cam_data.lens = lens
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.render.resolution_x = res_x
    bpy.context.scene.render.resolution_y = res_y
    return cam_obj

def render_region_id_pass(objs, pbr, ids, out_path):
    pbr_to_id = {pbr[k]: ids[k] for k in pbr}
    saved = []
    for o in objs:
        mats = list(o.data.materials)
        saved.append((o, mats))
        for i, m in enumerate(mats):
            if m in pbr_to_id:
                o.data.materials[i] = pbr_to_id[m]
    scene = bpy.context.scene
    old_vt, old_lk, old_s, old_dn = scene.view_settings.view_transform, scene.view_settings.look, scene.cycles.samples, scene.cycles.use_denoising
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.cycles.samples = 1
    scene.cycles.use_denoising = False
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    for o, mats in saved:
        for i, m in enumerate(mats):
            o.data.materials[i] = m
    scene.view_settings.view_transform, scene.view_settings.look, scene.cycles.samples, scene.cycles.use_denoising = old_vt, old_lk, old_s, old_dn

def build_and_render_weapon(weapon_id: str, contours: dict):
    clear_scene()
    pbr, ids = create_material_library()
    setup_moody_gothic_lighting()

    out_dir = A3_DIR / "weapon_3d_masters" / weapon_id
    out_dir.mkdir(parents=True, exist_ok=True)

    if weapon_id == "sword_a":
        objs, landmarks = build_sword_a(contours, pbr)
        cy = 0.0
    else:
        objs, landmarks = build_sword_b(contours, pbr)
        cy = -0.012
    L = landmarks["total_length_m"]
    cx = 0.5 * (landmarks["pommel_end_m"][0] + landmarks["blade_tip_m"][0])
    phys = compute_mesh_physics_proxy(objs)

    # Create parent root Empty at grip_origin=(0,0,0) so pose-derived 3D rotation pivots cleanly around grip!
    root_empty = bpy.data.objects.new(f"{weapon_id}_GripOrigin", None)
    bpy.context.collection.objects.link(root_empty)
    root_empty.location = (0.0, 0.0, 0.0)
    for o in objs:
        o.parent = root_empty

    # Save authoritative canonical .blend & .glb masters!
    blend_path = out_dir / f"{weapon_id}_master.blend"
    glb_path = out_dir / f"{weapon_id}_master.glb"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format='GLB')

    # VIEW 1: Orthographic Broadside + Region ID
    create_ortho_camera("Cam_Broadside", (cx, cy, 2.0), (cx, cy, 0.0), ortho_scale=L * 1.08, res_x=1800, res_y=520)
    bpy.context.scene.render.filepath = str(out_dir / f"{weapon_id}_3d_broadside.png")
    bpy.ops.render.render(write_still=True)
    render_region_id_pass(objs, pbr, ids, out_dir / f"{weapon_id}_3d_broadside_region_id.png")

    # VIEW 2: Orthographic Edge-On / Spine Profile
    create_ortho_camera("Cam_EdgeProfile", (cx, 1.8, 0.0), (cx, 0.0, 0.0), ortho_scale=L * 1.08, res_x=1800, res_y=240, up_axis='Z')
    bpy.context.scene.render.filepath = str(out_dir / f"{weapon_id}_3d_edge_profile.png")
    bpy.ops.render.render(write_still=True)

    # VIEW 3: Dramatic Full-Weapon Three-Quarter Hero View (entire weapon pommel-to-tip 100% inside frame!)
    create_persp_camera("Cam_ThreeQuarter", (cx - L * 0.58, cy - L * 0.62, L * 1.58), (cx - L * 0.04, cy - L * 0.02, 0.0), lens=34.0, res_x=1600, res_y=640)
    bpy.context.scene.render.filepath = str(out_dir / f"{weapon_id}_3d_three_quarter.png")
    bpy.ops.render.render(write_still=True)

    # VIEW 4: POSE-DERIVED COMBAT-READY ORIENTATION (from SAME authoritative 3D model — ZERO separate regeneration!)
    ang = POSE_DERIVED_ANGLES_DEG[weapon_id]
    # Rotate around Grip Origin (0,0,0): pitch downward by -pitch_down_deg around Z, subtle 3/4 yaw & roll!
    root_empty.rotation_euler = Euler((
        math.radians(ang["roll_deg"]),
        math.radians(ang["oblique_yaw_deg"]),
        math.radians(-ang["pitch_down_deg"]),
    ), 'XYZ')
    bpy.context.view_layer.update()

    # Project exact grip_origin (0,0,0) into the orthographic Combat-Ready camera so we know pixel-exact grip coordinates!
    # Keep fixed ortho scale covering full rotated weapon cleanly centered around (0.35*L, -0.10*L, 0)!
    cam_cx, cam_cy = 0.34 * L, -0.11 * L
    ortho_w = L * 1.18
    res_x, res_y = 1800, 900
    create_ortho_camera("Cam_CombatReady", (cam_cx, cam_cy, 2.0), (cam_cx, cam_cy, 0.0), ortho_scale=ortho_w, res_x=res_x, res_y=res_y)
    bpy.context.scene.render.filepath = str(out_dir / f"{weapon_id}_3d_combat_ready.png")
    bpy.ops.render.render(write_still=True)
    render_region_id_pass(objs, pbr, ids, out_dir / f"{weapon_id}_3d_combat_ready_region_id.png")

    # Compute exact pixel coordinates of grip_origin, blade_root, and blade_tip inside Cam_CombatReady (1800x900)!
    mat_w = root_empty.matrix_world
    px_per_m = res_x / ortho_w  # Ortho scale maps to horizontal width when res_x >= res_y!
    def world_to_cam_px(pt_local):
        pw = mat_w @ Vector(pt_local)
        u_px = (res_x * 0.5) + (pw.x - cam_cx) * px_per_m
        v_px = (res_y * 0.5) - (pw.y - cam_cy) * px_per_m
        return [round(u_px, 2), round(v_px, 2)]

    combat_proj = {
        "render_res_px": [res_x, res_y],
        "ortho_scale_m": round(ortho_w, 5),
        "px_per_m": round(px_per_m, 3),
        "pose_derived_rotation_deg": ang,
        "grip_origin_px": world_to_cam_px(landmarks["grip_origin_m"]),
        "pommel_end_px": world_to_cam_px(landmarks["pommel_end_m"]),
        "blade_root_px": world_to_cam_px(landmarks["blade_root_m"]),
        "blade_tip_px": world_to_cam_px(landmarks["blade_tip_m"]),
    }

    meta = {
        "weapon_id": weapon_id,
        "blend_file": str(blend_path),
        "glb_file": str(glb_path),
        "landmarks_m": landmarks,
        "physics_proxy": phys,
        "combat_ready_projection": combat_proj,
    }
    (out_dir / f"{weapon_id}_3d_master_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"=== PASS 2 3D MASTER COMPLETE: {weapon_id} | grip_px={combat_proj['grip_origin_px']} | tip_px={combat_proj['blade_tip_px']} ===")

def main():
    contours = json.loads(CONTOUR_JSON.read_text(encoding="utf-8"))
    build_and_render_weapon("sword_a", contours)
    build_and_render_weapon("sword_b", contours)

if __name__ == "__main__":
    main()
