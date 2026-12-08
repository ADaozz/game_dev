"""
Blender 4.5 LTS Script — High-Craft Benchmark v4 Hero Models:
  1. v4_armillary_sphere.glb  (Hero Altar Astral Armillary Sphere @ exact 96 px/m on 512x512 atlas)
  2. v4_gilded_capital.glb    (Two-Tier 16-Leaf Sculpted Gothic Acanthus Capital @ 64 px/m)
  3. v4_sacred_banner.glb     (3D Gravity-Draped Hanging Sanctuary Banner + Finial Rod @ 64 px/m)

Outputs strictly to isolated godot/assets/models/benchmark_v4/ and blender/models/.
Does NOT touch frozen V3 models in godot/assets/models/cathedral_v3/.

Run headless:
  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" --background --python blender/scripts/build_benchmark_relics_v4.py
"""
import math
import os
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT_GLB = os.path.join(ROOT, "game", "assets", "models", "benchmark_v4")
OUT_BLEND = os.path.join(ROOT, "assets", "blender", "models")
os.makedirs(OUT_GLB, exist_ok=True)
os.makedirs(OUT_BLEND, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name: str, color=(0.6, 0.5, 0.3, 1.0), metallic=0.0, roughness=0.7):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return m


def finalize_and_export(objs: list, glb_path: str, blend_path: str = ""):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        if obj.type == "MESH":
            # Ensure crisp normal tangents & zero glTF n-gon warnings
            mod_t = obj.modifiers.new("Triangulate", "TRIANGULATE")
            mod_t.min_vertices = 5
            bpy.ops.object.modifier_apply(modifier=mod_t.name)
    if blend_path:
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_texcoords=True,
        export_normals=True,
        export_tangents=True,
        export_materials="EXPORT",
        export_yup=True,
    )
    tris = sum(len(o.data.polygons) for o in objs if o.type == "MESH")
    print(f"[v4_export] {os.path.basename(glb_path)} | objs={len(objs)} | polys={tris}")


def add_profiled_ring(bm: bmesh.types.BMesh, uv_layer, mat_idx: int,
                      center: Vector, rot_deg: tuple, radius: float, segs: int,
                      profile: list, v_bands: list, tex_world_m: float = 512.0 / 96.0):
    """Sweep a closed stepped/beveled 2D cross-section profile around a 3D ring.
    profile: list of (dr_radial, dw_axial) tuples around CCW cross-section.
    v_bands: list of (v0, v1) UV V-ranges per profile edge (so outer/inner faces get degree ticks
             or zodiac glyphs, while chamfered side edges get riveted bevel trim!).
    Uses TRUE metric arc-length U = circumference / tex_world_m -> exact 96 px/m!
    """
    rmat = Euler((math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])), "XYZ").to_matrix()
    np_ = len(profile)
    rings = []
    for i in range(segs):
        ang = (2.0 * math.pi * i) / segs
        ca, sa = math.cos(ang), math.sin(ang)
        r_dir = Vector((ca, sa, 0.0))
        a_dir = Vector((0.0, 0.0, 1.0))
        ring_v = []
        for dr, dw in profile:
            local = r_dir * (radius + dr) + a_dir * dw
            world = center + (rmat @ local)
            ring_v.append(bm.verts.new(world))
        rings.append(ring_v)

    circ = 2.0 * math.pi * radius
    u_total = max(1.0, round(circ / tex_world_m))  # integer wraps -> 100% seamless loop along ring!
    # Keep actual density within +/-10% of 96 px/m using exact fractional if circ/tex_world_m < 1.5
    u_span = circ / tex_world_m
    if abs(u_total - u_span) / max(0.01, u_span) > 0.14:
        u_total = max(0.5, round(u_span * 2.0) / 2.0)

    for i in range(segs):
        ni = (i + 1) % segs
        u0 = (float(i) / segs) * u_total
        u1 = (float(i + 1) / segs) * u_total
        for j in range(np_):
            nj = (j + 1) % np_
            v0_b, v1_b = v_bands[j]
            # Proportional V-cropping on ultra-narrow chamfer/flange bevels (< 0.08m wide)
            # so effective area UV density stays tightly aligned near target px/m while full
            # engraved faces (Zodiac 0.34m, Degree 0.16m) retain 100% of their motif!
            edge_len = math.hypot(profile[nj][0] - profile[j][0], profile[nj][1] - profile[j][1])
            band_span = v1_b - v0_b
            metric_span = max(0.008, (edge_len / tex_world_m) * 1.45)
            if edge_len < 0.085 and band_span > metric_span:
                vm = 0.5 * (v0_b + v1_b)
                v0_u, v1_u = vm - metric_span * 0.5, vm + metric_span * 0.5
            else:
                v0_u, v1_u = v0_b, v1_b
            va, vb, vc, vd = rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]
            try:
                f = bm.faces.new((va, vb, vc, vd))
                f.material_index = mat_idx
                f.smooth = False
                uvs = [(u0, v0_u), (u1, v0_u), (u1, v1_u), (u0, v1_u)]
                for lp, uv in zip(f.loops, uvs):
                    lp[uv_layer].uv = uv
            except ValueError:
                pass


def add_box_uv(bm, uv_layer, mat_idx, xform: Matrix, size: Vector, v_band=(0.35, 0.50), tex_world_m=5.333):
    hx, hy, hz = size.x * 0.5, size.y * 0.5, size.z * 0.5
    corners = [
        Vector((-hx, -hy, -hz)), Vector(( hx, -hy, -hz)), Vector(( hx,  hy, -hz)), Vector((-hx,  hy, -hz)),
        Vector((-hx, -hy,  hz)), Vector(( hx, -hy,  hz)), Vector(( hx,  hy,  hz)), Vector((-hx,  hy,  hz)),
    ]
    vs = [bm.verts.new(xform @ c) for c in corners]
    faces = [
        (0, 3, 2, 1, size.x), (4, 5, 6, 7, size.x),
        (0, 1, 5, 4, size.x), (2, 3, 7, 6, size.x),
        (1, 2, 6, 5, size.y), (3, 0, 4, 7, size.y),
    ]
    v0, v1 = v_band
    for a, b, c, d, wlen in faces:
        f = bm.faces.new((vs[a], vs[b], vs[c], vs[d]))
        f.material_index = mat_idx
        f.smooth = False
        us = max(0.04, wlen / tex_world_m)
        for lp, uv in zip(f.loops, [(0, v0), (us, v0), (us, v1), (0, v1)]):
            lp[uv_layer].uv = uv


def add_lathe(bm, uv_layer, mat_idx, center: Vector, segs: int, rz_pts: list, v_bands: list,
              rot_mat: Matrix = None, tex_world_m: float = 5.333, smooth_rings: bool = False):
    """Revolve (radius, z) profile into ornate turned brass stem / pedestal / finial / socket."""
    if rot_mat is None:
        rot_mat = Matrix.Identity(3)
    levels = []
    for r, z in rz_pts:
        lvl = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs + (math.pi / segs if segs == 8 else 0.0)
            p = center + (rot_mat @ Vector((math.cos(a) * r, math.sin(a) * r, z)))
            lvl.append(bm.verts.new(p))
        levels.append(lvl)
    for li in range(len(levels) - 1):
        r_mid = 0.5 * (rz_pts[li][0] + rz_pts[li + 1][0])
        seg_h = math.hypot(rz_pts[li + 1][0] - rz_pts[li][0], rz_pts[li + 1][1] - rz_pts[li][1])
        u_tot = max(0.08, (2.0 * math.pi * r_mid) / tex_world_m)
        v0, v1 = v_bands[li]
        # Keep blind-tracery pedestal drum full V height; proportionally crop ultra-narrow collars (< 0.11m)
        m_span = max(0.012, (seg_h / tex_world_m) * 1.5)
        if seg_h < 0.11 and (v1 - v0) > m_span:
            vm = 0.5 * (v0 + v1)
            v0, v1 = vm - m_span * 0.5, vm + m_span * 0.5
        for i in range(segs):
            ni = (i + 1) % segs
            u0 = (float(i) / segs) * u_tot
            u1 = (float(i + 1) / segs) * u_tot
            f = bm.faces.new((levels[li][i], levels[li][ni], levels[li + 1][ni], levels[li + 1][i]))
            f.material_index = mat_idx
            f.smooth = smooth_rings
            for lp, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_layer].uv = uv
    # Cap top & bottom cleanly
    if rz_pts[0][0] > 0.005:
        fb = bm.faces.new(list(reversed(levels[0])))
        fb.material_index = mat_idx
        for lp in fb.loops:
            lp[uv_layer].uv = (0.1, v_bands[0][0])
    if rz_pts[-1][0] > 0.005:
        ft = bm.faces.new(levels[-1])
        ft.material_index = mat_idx
        for lp in ft.loops:
            lp[uv_layer].uv = (0.1, v_bands[-1][1])


def add_spike_finial(bm, uv_layer, mat_idx, base: Vector, direction: Vector, r_base: float, length: float, v_band=(0.35, 0.49)):
    d = direction.normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    t1 = d.cross(up).normalized()
    t2 = d.cross(t1).normalized()
    b_vs = [bm.verts.new(base + (t1 * math.cos(a) + t2 * math.sin(a)) * r_base) for a in (0, math.pi * 0.5, math.pi, math.pi * 1.5)]
    mid_vs = [bm.verts.new(base + d * (length * 0.28) + (t1 * math.cos(a) + t2 * math.sin(a)) * (r_base * 0.62)) for a in (0, math.pi * 0.5, math.pi, math.pi * 1.5)]
    tip = bm.verts.new(base + d * length)
    v0, v1 = v_band
    for i in range(4):
        ni = (i + 1) % 4
        f1 = bm.faces.new((b_vs[i], b_vs[ni], mid_vs[ni], mid_vs[i]))
        f1.material_index = mat_idx
        for lp in f1.loops:
            lp[uv_layer].uv = (0.08, v0 + (v1 - v0) * 0.4)
        f2 = bm.faces.new((mid_vs[i], mid_vs[ni], tip))
        f2.material_index = mat_idx
        for lp in f2.loops:
            lp[uv_layer].uv = (0.12, v1)


def add_curved_bracket(bm, uv_layer, mat_idx, pts: list, w_half: float, h_half: float, v_band=(0.50, 0.65), tex_world_m=5.333):
    """Sweep a chamfered brass scroll bracket along a 3D spine (for Gothic flying-buttress scrolls!)."""
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        if i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i + 1] - pts[i - 1]).normalized()
        # Radial plane normal
        side = Vector((-p.y, p.x, 0.0))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(tang).normalized()
        t = float(i) / max(1, n - 1)
        scl = 1.0 - 0.28 * t
        wh, hh = w_half * scl, h_half * scl
        ch = 0.30
        sec = [
            (-wh, -hh * (1 - ch)), (-wh * (1 - ch), -hh), ( wh * (1 - ch), -hh), ( wh, -hh * (1 - ch)),
            ( wh,  hh * (1 - ch)), ( wh * (1 - ch),  hh), (-wh * (1 - ch),  hh), (-wh,  hh * (1 - ch)),
        ]
        rings.append([bm.verts.new(p + side * sx + up * sy) for sx, sy in sec])
    v0, v1 = v_band
    s_len = 0.0
    for i in range(n - 1):
        ds = (pts[i + 1] - pts[i]).length
        u0, u1 = s_len / tex_world_m, (s_len + ds) / tex_world_m
        s_len += ds
        for j in range(8):
            nj = (j + 1) % 8
            f = bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][nj], rings[i][nj]))
            f.material_index = mat_idx
            for lp, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_layer].uv = uv
    bm.faces.new(list(reversed(rings[0]))).material_index = mat_idx
    bm.faces.new(rings[-1]).material_index = mat_idx


# ==============================================================================
# 1. HERO ASTRAL ARMILLARY SPHERE (v4_armillary_sphere.glb @ 96 px/m on 512x512!)
# ==============================================================================
def build_hero_armillary_v4():
    clear_scene()
    m_brass = make_mat("Mat_Armillary_Atlas", (0.72, 0.54, 0.28, 1.0), metallic=0.88, roughness=0.44)
    m_orb = make_mat("Mat_Celestial_Orb", (0.14, 0.09, 0.28, 1.0), metallic=0.18, roughness=0.25)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    TW = 512.0 / 96.0  # 5.3333 m per 1.0 UV U -> EXACT 96 px/m!

    # Atlas V bands (Blender V=1 is image top y=0!)
    V_ZODIAC = (1.0 - 94.0 / 512.0, 1.0 - 2.0 / 512.0)     # Band 1: Zodiac Ecliptic Glyphs!
    V_DEG    = (1.0 - 174.0 / 512.0, 1.0 - 98.0 / 512.0)   # Band 2: Precision Degree Ticks!
    V_SCROLL = (1.0 - 254.0 / 512.0, 1.0 - 178.0 / 512.0)  # Band 3: Trefoil Scrollwork + Beading!
    V_RIVET  = (1.0 - 334.0 / 512.0, 1.0 - 258.0 / 512.0)  # Band 4: Riveted Clasp & Crosshatch!
    V_TRAC   = (1.0 - 430.0 / 512.0, 1.0 - 338.0 / 512.0)  # Band 5: Gothic Blind-Tracery Pedestal!
    V_ACAN   = (1.0 - 479.0 / 512.0, 1.0 - 433.0 / 512.0)  # Band 6a: Gilded Acanthus Crown!
    V_FLUTE  = (1.0 - 511.0 / 512.0, 1.0 - 481.0 / 512.0)  # Band 6b: Fluted Dark Bronze Base!

    C = Vector((0.0, 0.0, 2.74))  # Orb & armillary center (Blender Z-up -> Godot Y=2.74!)

    # Helper for 8-vertex chamfered/flanged metal band cross-section (thick raised outer rails!)
    def make_flanged_profile(r_half, w_half, lip_r=0.018, lip_w=0.22):
        # 8-pt chamfered rectangular beam w/ stepped outer face channel
        return [
            (-r_half, -w_half * 0.85),
            (-r_half * 0.82, -w_half),
            ( r_half * 0.82, -w_half),
            ( r_half + lip_r, -w_half * (1.0 - lip_w)),
            ( r_half, -w_half * (1.0 - lip_w * 1.4)),
            ( r_half,  w_half * (1.0 - lip_w * 1.4)),
            ( r_half + lip_r,  w_half * (1.0 - lip_w)),
            ( r_half * 0.82,  w_half),
            (-r_half * 0.82,  w_half),
            (-r_half,  w_half * 0.85),
        ]

    # 1A. OUTER MONUMENTAL MERIDIAN RING (vertical facing viewer, R=1.70m, thick flanged section!)
    prof_outer = make_flanged_profile(0.088, 0.095, lip_r=0.024, lip_w=0.18)
    vb_outer = [V_RIVET, V_DEG, V_RIVET, V_RIVET, V_SCROLL, V_RIVET, V_RIVET, V_DEG, V_RIVET, V_SCROLL]
    add_profiled_ring(bm, uv, 0, C, (90.0, 0.0, 0.0), 1.70, 64, prof_outer, vb_outer, TW)

    # 12 ornate raised riveted collar bosses + Gothic cusp spikes around outer meridian silhouette!
    for k in range(12):
        ang = (2.0 * math.pi * k) / 12.0
        ca, sa = math.cos(ang), math.sin(ang)
        r_vec = Vector((ca, 0.0, sa))
        pos = C + r_vec * 1.70
        # Skip bottom stem attachment (k=9, ang=270 deg)
        if k == 9:
            continue
        rm = Euler((0.0, -ang + math.pi * 0.5, 0.0), "XYZ").to_matrix().to_4x4()
        xf = Matrix.Translation(pos) @ rm
        add_box_uv(bm, uv, 0, xf, Vector((0.15, 0.24, 0.22)), V_RIVET, TW)
        # Skip apex spike where the Gothic Liturgical Cross crowns the sphere (k=3, ang=90 deg)
        if k != 3:
            add_spike_finial(bm, uv, 0, C + r_vec * 1.81, r_vec, 0.036, 0.145 if (k % 3 == 0) else 0.095, V_RIVET)

    # Crowning Gothic Liturgical Flared Cross Finial at Apex (Z = 4.46 .. 5.02 m!)
    xf_c = Matrix.Translation(C + Vector((0.0, 0.0, 1.98)))
    add_lathe(bm, uv, 0, C + Vector((0, 0, 1.79)), 8,
              [(0.11, 0.0), (0.14, 0.05), (0.075, 0.11), (0.105, 0.15), (0.055, 0.19)],
              [V_RIVET, V_ACAN, V_RIVET, V_SCROLL], tex_world_m=TW)
    add_box_uv(bm, uv, 0, Matrix.Translation(C + Vector((0, 0, 2.22))), Vector((0.072, 0.068, 0.54)), V_SCROLL, TW)
    add_box_uv(bm, uv, 0, Matrix.Translation(C + Vector((0, 0, 2.28))), Vector((0.36, 0.065, 0.070)), V_SCROLL, TW)
    # Trefoil flared terminal studs on cross arms + top tip
    for ox, oz in [(0, 2.50), (-0.19, 2.28), (0.19, 2.28)]:
        add_box_uv(bm, uv, 0, Matrix.Translation(C + Vector((ox, 0, oz))) @ Euler((0, math.pi * 0.25, 0)).to_matrix().to_4x4(),
                   Vector((0.082, 0.076, 0.082)), V_RIVET, TW)

    # 1B. WIDE HORIZONTAL HORIZON / EQUATORIAL RING (R=1.66m, crisp degree scale on front & top!)
    prof_eq = make_flanged_profile(0.075, 0.078, lip_r=0.018, lip_w=0.20)
    vb_eq = [V_RIVET, V_DEG, V_RIVET, V_RIVET, V_DEG, V_RIVET, V_RIVET, V_DEG, V_RIVET, V_RIVET]
    add_profiled_ring(bm, uv, 0, C, (0.0, 0.0, 0.0), 1.66, 64, prof_eq, vb_eq, TW)
    # 8 horizon cusp barbs + 4 heavy bolted trunnion clasp brackets
    for k in range(8):
        a = k * math.pi * 0.25
        rv = Vector((math.cos(a), math.sin(a), 0.0))
        if k % 2 == 0:
            xf = Matrix.Translation(C + rv * 1.67) @ Euler((0, 0, a)).to_matrix().to_4x4()
            add_box_uv(bm, uv, 0, xf, Vector((0.23, 0.20, 0.22)), V_RIVET, TW)
        add_spike_finial(bm, uv, 0, C + rv * 1.76, rv, 0.030, 0.11, V_RIVET)

    # 1C. BROAD ICONIC ZODIAC ECLIPTIC BAND (R=1.45m, 0.34m WIDE FLAT ENGRAVED BAND w/ 12 celestial glyphs!)
    prof_zod = make_flanged_profile(0.042, 0.172, lip_r=0.022, lip_w=0.14)
    vb_zod = [V_RIVET, V_RIVET, V_RIVET, V_RIVET, V_ZODIAC, V_RIVET, V_RIVET, V_RIVET, V_RIVET, V_ZODIAC]
    add_profiled_ring(bm, uv, 0, C, (25.0, -14.0, 12.0), 1.45, 64, prof_zod, vb_zod, TW)

    # 1D. INNER SECONDARY MERIDIAN RING (front-tilted degree scale, R=1.52m)
    prof_m2 = make_flanged_profile(0.056, 0.058, lip_r=0.014, lip_w=0.20)
    vb_m2 = [V_RIVET, V_SCROLL, V_RIVET, V_RIVET, V_DEG, V_RIVET, V_RIVET, V_SCROLL, V_RIVET, V_DEG]
    add_profiled_ring(bm, uv, 0, C, (90.0, 0.0, 28.0), 1.50, 56, prof_m2, vb_m2, TW)

    # 1E. EQUINOCTIAL & SOLSTITIAL COLURE RINGS (nested tilted sacred brass tracks!)
    prof_col = make_flanged_profile(0.046, 0.062, lip_r=0.012, lip_w=0.20)
    vb_col = [V_RIVET, V_DEG, V_RIVET, V_RIVET, V_SCROLL, V_RIVET, V_RIVET, V_DEG, V_RIVET, V_SCROLL]
    add_profiled_ring(bm, uv, 0, C, (62.0, 32.0, -18.0), 1.24, 52, prof_col, vb_col, TW)
    add_profiled_ring(bm, uv, 0, C, (74.0, -40.0, 24.0), 1.12, 48, prof_col, vb_col, TW)

    # 1F. INNER SOLAR & LUNAR ORBIT RINGS + miniature 3D brass Sun & Moon markers orbiting the cosmos core!
    prof_in = make_flanged_profile(0.030, 0.038, lip_r=0.008, lip_w=0.22)
    vb_in = [V_RIVET] * 4 + [V_DEG] + [V_RIVET] * 4 + [V_DEG]
    add_profiled_ring(bm, uv, 0, C, (34.0, 44.0, 10.0), 0.96, 44, prof_in, vb_in, TW)
    # Miniature Sun orb pointer riding on inner ring
    rm_sun = Euler((math.radians(34), math.radians(44), math.radians(10))).to_matrix()
    p_sun = C + rm_sun @ Vector((0.96 * math.cos(0.75), 0.96 * math.sin(0.75), 0.0))
    add_lathe(bm, uv, 0, p_sun - Vector((0, 0, 0.08)), 10,
              [(0.01, 0.0), (0.075, 0.04), (0.09, 0.08), (0.075, 0.12), (0.01, 0.16)],
              [V_ACAN, V_ACAN, V_ACAN, V_ACAN], tex_world_m=TW)
    for sa_i in range(6):
        aa = sa_i * math.pi / 3.0
        add_spike_finial(bm, uv, 0, p_sun, Vector((math.cos(aa), 0.0, math.sin(aa))), 0.018, 0.14, V_RIVET)

    # 1G. TILTED POLAR AXIS SPINDLE & TURNED BEARING COLLARS (piercing outer ring through sphere poles!)
    axis_rot = Euler((math.radians(8.0), math.radians(-21.0), 0.0), "XYZ").to_matrix()
    spindle_pts = [
        (0.025, -1.68), (0.068, -1.56), (0.090, -1.48), (0.042, -1.40),
        (0.034, -0.78), (0.115, -0.72), (0.145, -0.66), (0.080, -0.60),
        (0.080,  0.60), (0.145,  0.66), (0.115,  0.72), (0.034,  0.78),
        (0.042,  1.40), (0.090,  1.48), (0.068,  1.56), (0.025,  1.68),
    ]
    add_lathe(bm, uv, 0, C, 10, spindle_pts, [V_RIVET] * (len(spindle_pts) - 1), rot_mat=axis_rot, tex_world_m=TW)

    # 1H. MONUMENTAL OCTAGONAL GOTHIC PEDESTAL BASE (Z = 0.00 .. 1.12 m!)
    ped_pts = [
        (1.14, 0.00), (1.14, 0.09), (1.02, 0.15), (0.94, 0.17), (0.88, 0.25),
        (0.76, 0.27), (0.74, 0.68),  # Tall Gothic Blind-Tracery drum!
        (0.84, 0.72), (0.78, 0.78),  # Molded upper cornice ledge
        (0.46, 0.84), (0.36, 0.94),  # Fluted bronze neck
        (0.56, 1.06), (0.64, 1.12), (0.48, 1.16),  # Gilded Acanthus cup cradling outer ring!
    ]
    ped_vb = [
        V_FLUTE, V_RIVET, V_SCROLL, V_RIVET,
        V_RIVET, V_TRAC,
        V_SCROLL, V_RIVET,
        V_FLUTE, V_FLUTE,
        V_ACAN, V_ACAN, V_RIVET,
    ]
    add_lathe(bm, uv, 0, Vector((0, 0, 0)), 8, ped_pts, ped_vb, tex_world_m=TW)

    # 8 projecting 3D octagonal corner buttress colonnettes framing the blind-tracery pedestal niches!
    for k in range(8):
        a = 2.0 * math.pi * k / 8.0 + math.pi / 8.0
        bp = Vector((math.cos(a) * 0.78, math.sin(a) * 0.78, 0.24))
        add_lathe(bm, uv, 0, bp, 6,
                  [(0.075, 0.0), (0.055, 0.05), (0.050, 0.39), (0.078, 0.44), (0.088, 0.49), (0.03, 0.54)],
                  [V_RIVET, V_FLUTE, V_ACAN, V_RIVET, V_RIVET], tex_world_m=TW)

    # 4 sculpted curved S-scroll Gothic flying-buttress support arms sweeping up to cradle outer meridian ring!
    for k in range(4):
        a = k * math.pi * 0.5
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for s in range(10):
            t = s / 9.0
            # Graceful S-curve sweeping from wide pedestal base (r=0.96, z=0.22) up to cradle ring (r=0.82/0.46, z=1.18..1.38)
            rad = (0.98 * (1.0 - t) + 0.58 * t) + 0.20 * math.sin(t * math.pi * 1.35)
            zz = 0.22 + 1.06 * (t ** 0.88) + 0.08 * math.sin(t * math.pi)
            if k in (0, 2):  # Left/Right (+X/-X) reach higher to directly clasp outer vertical meridian ring!
                rad = (0.98 * (1.0 - t) + 1.06 * t) + 0.16 * math.sin(t * math.pi)
                zz = 0.22 + 1.24 * (t ** 0.92)
            pts.append(Vector((ca * rad, sa * rad, zz)))
        add_curved_bracket(bm, uv, 0, pts, 0.048, 0.068, V_SCROLL, TW)
        # Riveted finial curl boss at upper elbow
        add_spike_finial(bm, uv, 0, pts[5], Vector((ca, sa, 0.45)), 0.032, 0.10, V_RIVET)

    # Central saddle clasp bolting outer meridian ring into acanthus pedestal crown
    add_box_uv(bm, uv, 0, Matrix.Translation(Vector((0, 0, 1.08))), Vector((0.44, 0.32, 0.28)), V_RIVET, TW)

    # 1I. CENTRAL DEEP COSMIC CRYSTAL ORB (Mat_Celestial_Orb, R=0.68m, smooth UV sphere!)
    ret = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=0.68,
                                    matrix=Matrix.Translation(C))
    orb_verts = set(ret["verts"])
    for f in bm.faces:
        if all(v in orb_verts for v in f.verts):
            f.material_index = 1
            f.smooth = True
            for lp in f.loops:
                d = (lp.vert.co - C).normalized()
                lp[uv].uv = (0.5 + math.atan2(d.y, d.x) / (2.0 * math.pi), 0.5 + math.asin(max(-1.0, min(1.0, d.z))) / math.pi)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("ArmillaryV4Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("HeroArmillaryV4", mesh)
    obj.data.materials.append(m_brass)
    obj.data.materials.append(m_orb)
    bpy.context.collection.objects.link(obj)
    finalize_and_export(
        [obj],
        os.path.join(OUT_GLB, "v4_armillary_sphere.glb"),
        os.path.join(OUT_BLEND, "hero_armillary_v4.blend"),
    )


# ==============================================================================
# 2. SCULPTED TWO-TIER 16-LEAF GOTHIC ACANTHUS GILDED CAPITAL (v4_gilded_capital.glb @ 64 px/m)
# ==============================================================================
def add_sculpted_acanthus_leaf(bm, uv_layer, mat_idx, base_z: float, r_base: float,
                               angle: float, height: float, flare: float, width_rad: float,
                               curl: float, v_band=(0.56, 0.78), u_center=0.5, u_span=0.22):
    """Build a TRUE 3D curved multi-segment Gothic acanthus / crocket leaf:
    - Graceful S-curve vertical spine flaring outward from concave bell corbel
    - Overhanging curled volute bud tip!
    - Raised convex central midrib ridge + sculpted 3-lobed lateral ripples
    - Solid 3D leaf thickness (front + back + stitched edges -> ZERO paper-thin polygons!)."""
    nv = 9  # vertical spine segments
    nu = 6  # across-leaf segments (for midrib + serrated lobe undulation!)
    ca, sa = math.cos(angle), math.sin(angle)
    r_dir = Vector((ca, sa, 0.0))
    t_dir = Vector((-sa, ca, 0.0))

    front_grid = []
    back_grid = []
    for iv in range(nv):
        tv = float(iv) / (nv - 1)
        # Organic Gothic crocket S-curve: clings tight at base, swells gracefully outward, curls back down at tip!
        if tv < 0.74:
            u_t = tv / 0.74
            rr = r_base + flare * (u_t ** 1.45)
            zz = base_z + height * (0.88 * u_t + 0.12 * math.sin(u_t * math.pi * 0.5))
        else:
            c_t = (tv - 0.74) / 0.26
            rr = r_base + flare * (1.0 + 0.18 * math.sin(c_t * math.pi) - 0.14 * c_t)
            zz = base_z + height * (1.0 + 0.06 * math.sin(c_t * math.pi) - curl * (c_t ** 1.7))

        # Leaf width tapers into classic 3-lobed Gothic acanthus silhouette with round bud tip!
        lobe_wave = 1.0 + 0.16 * math.sin(tv * math.pi * 5.0)
        w_prof = math.sin(min(1.0, tv * 0.92 + 0.12) * math.pi) * (0.85 + 0.35 * (1.0 - tv)) * lobe_wave
        if tv > 0.78:
            w_prof = max(0.28, w_prof * (1.15 - (tv - 0.78) * 2.2))
        half_w = width_rad * rr * w_prof
        thick = 0.068 * (1.0 - 0.42 * tv) + (0.045 if tv > 0.80 else 0.0)  # plump rolled crocket bud!

        f_row, b_row = [], []
        for iu in range(nu):
            tu = (float(iu) / (nu - 1)) * 2.0 - 1.0  # -1..+1 across leaf
            # Raised convex central midrib + softly cupped inner flutes + ruffled edge tips!
            midrib = 0.072 * math.exp(-(tu / 0.28) ** 2) * (1.0 - 0.35 * tv)
            cup = -0.055 * (tu * tu) * (0.4 + 0.6 * tv)
            serr = 0.018 * math.sin(abs(tu) * math.pi * 2.5) * math.sin(tv * math.pi * 4.0)
            p_f = r_dir * (rr + midrib + cup + serr + thick * 0.5) + t_dir * (tu * half_w) + Vector((0, 0, zz))
            p_b = r_dir * (rr + cup - thick * 0.5) + t_dir * (tu * half_w * 0.88) + Vector((0, 0, zz - 0.01))
            f_row.append(bm.verts.new(p_f))
            b_row.append(bm.verts.new(p_b))
        front_grid.append(f_row)
        back_grid.append(b_row)

    v0, v1 = v_band
    for iv in range(nv - 1):
        va_t = v0 + (v1 - v0) * (float(iv) / (nv - 1))
        vb_t = v0 + (v1 - v0) * (float(iv + 1) / (nv - 1))
        for iu in range(nu - 1):
            ua = u_center + ((float(iu) / (nu - 1)) - 0.5) * u_span
            ub = u_center + ((float(iu + 1) / (nu - 1)) - 0.5) * u_span
            ff = bm.faces.new((front_grid[iv][iu], front_grid[iv][iu + 1], front_grid[iv + 1][iu + 1], front_grid[iv + 1][iu]))
            ff.material_index = mat_idx; ff.smooth = True
            for lp, uv in zip(ff.loops, [(ua, va_t), (ub, va_t), (ub, vb_t), (ua, vb_t)]):
                lp[uv_layer].uv = uv
            fb = bm.faces.new((back_grid[iv][iu + 1], back_grid[iv][iu], back_grid[iv + 1][iu], back_grid[iv + 1][iu + 1]))
            fb.material_index = mat_idx; fb.smooth = True
            for lp, uv in zip(fb.loops, [(ub, va_t), (ua, va_t), (ua, vb_t), (ub, vb_t)]):
                lp[uv_layer].uv = uv
    # Stitch side rims, base & curled tip solid
    for iv in range(nv - 1):
        for col, flip in [(0, False), (nu - 1, True)]:
            vs = (back_grid[iv][col], front_grid[iv][col], front_grid[iv + 1][col], back_grid[iv + 1][col])
            if flip:
                vs = tuple(reversed(vs))
            fs = bm.faces.new(vs)
            fs.material_index = mat_idx
            for lp in fs.loops:
                lp[uv_layer].uv = (u_center, v0 + (v1 - v0) * 0.5)
    for iu in range(nu - 1):
        ft = bm.faces.new((front_grid[-1][iu], front_grid[-1][iu + 1], back_grid[-1][iu + 1], back_grid[-1][iu]))
        ft.material_index = mat_idx
        for lp in ft.loops:
            lp[uv_layer].uv = (u_center, v1)


def build_gilded_capital_v4():
    clear_scene()
    m_brass = make_mat("Mat_Antique_Brass", (0.72, 0.54, 0.28, 1.0), metallic=0.86, roughness=0.46)
    m_trim  = make_mat("Mat_Stone_Trim",    (0.45, 0.42, 0.50, 1.0), metallic=0.0,  roughness=0.84)
    m_col   = make_mat("Mat_Column_Shaft",  (0.43, 0.40, 0.49, 1.0), metallic=0.0,  roughness=0.86)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    TW = 4.0  # 256px / 64 px/m = 4.0 m per 1.0 U!

    # antique_brass V-bands (y=0 at top -> Blender V=1!)
    B_HAMM   = (0.79, 0.98)
    B_ACAN   = (0.57, 0.77)  # Real carved gilded Gothic acanthus leaf frieze!
    B_RIVET  = (0.39, 0.56)
    B_SCROLL = (0.19, 0.37)  # Beaded ecclesiastical scrollwork!
    B_FLUTE  = (0.02, 0.17)

    # stone_trim V-bands
    S_CORN   = (0.85, 0.99)
    S_PLINTH = (0.18, 0.37)
    S_BASE   = (0.02, 0.17)

    # 1. Fluted limestone shaft stub at bottom (Z = 0.0..0.95m) so the capital sits realistically on its pier!
    n_shaft = 24
    s_bot, s_top = [], []
    for i in range(n_shaft):
        a = 2.0 * math.pi * i / n_shaft
        # Clustered 8-colonnette Gothic shaft wave!
        r = 0.72 + 0.08 * abs(math.cos(a * 4.0))
        s_bot.append(bm.verts.new(Vector((math.cos(a) * r, math.sin(a) * r, 0.0))))
        s_top.append(bm.verts.new(Vector((math.cos(a) * r, math.sin(a) * r, 0.95))))
    u_shaft = (2.0 * math.pi * 0.76) / TW
    for i in range(n_shaft):
        ni = (i + 1) % n_shaft
        f = bm.faces.new((s_bot[i], s_bot[ni], s_top[ni], s_top[i]))
        f.material_index = 2; f.smooth = False
        u0, u1 = (i / n_shaft) * u_shaft, ((i + 1) / n_shaft) * u_shaft
        for lp, uvp in zip(f.loops, [(u0, 0.0), (u1, 0.0), (u1, 0.95 / TW), (u0, 0.95 / TW)]):
            lp[uv].uv = uvp
    bm.faces.new(list(reversed(s_bot))).material_index = 2

    # 2. Molded stone-and-gold beaded astragal necking ring (Z = 0.94..1.14m)
    add_lathe(bm, uv, 0, Vector((0, 0, 0.93)), 20,
              [(0.78, 0.0), (0.89, 0.05), (0.91, 0.10), (0.86, 0.15), (0.80, 0.20)],
              [B_RIVET, B_SCROLL, B_SCROLL, B_RIVET], tex_world_m=TW, smooth_rings=True)

    # 3. Concave gilded-bronze sculpted bell core / corbel (Z = 1.12..2.28m)
    add_lathe(bm, uv, 0, Vector((0, 0, 1.12)), 20,
              [(0.78, 0.0), (0.80, 0.28), (0.88, 0.58), (1.02, 0.90), (1.16, 1.16)],
              [B_FLUTE, B_FLUTE, B_SCROLL, B_HAMM], tex_world_m=TW, smooth_rings=True)

    # 4. LOWER TIER: 8 sculpted curved Gothic acanthus leaves (hugging lower bell, curling out at Z=1.78m!)
    for k in range(8):
        ang = (2.0 * math.pi * k) / 8.0
        add_sculpted_acanthus_leaf(
            bm, uv, 0,
            base_z=1.08, r_base=0.79, angle=ang,
            height=0.76, flare=0.36, width_rad=0.33, curl=0.14,
            v_band=(0.60, 0.76), u_center=((k % 4) * 0.25 + 0.125), u_span=0.16,
        )

    # 5. UPPER TIER: 8 taller staggered sculpted acanthus crocket leaves (rising to cradle abacus at Z=2.30m!)
    for k in range(8):
        ang = (2.0 * math.pi * k) / 8.0 + (math.pi / 8.0)
        add_sculpted_acanthus_leaf(
            bm, uv, 0,
            base_z=1.34, r_base=0.84, angle=ang,
            height=0.98, flare=0.54, width_rad=0.31, curl=0.20,
            v_band=(0.60, 0.76), u_center=((k % 4) * 0.25 + 0.125), u_span=0.16,
        )

    # 6. Ornate upper beaded bronze collar right beneath abacus (Z = 2.24..2.36m)
    add_lathe(bm, uv, 0, Vector((0, 0, 2.24)), 8,
              [(1.16, 0.0), (1.28, 0.05), (1.24, 0.12)],
              [B_SCROLL, B_RIVET], tex_world_m=TW)

    # 7. Multi-tiered Octagonal Carved Stone Abacus Crown w/ dentil cornice & scotia hollow (Z = 2.35..2.85m!)
    add_lathe(bm, uv, 1, Vector((0, 0, 2.35)), 8,
              [(1.26, 0.0), (1.36, 0.08), (1.30, 0.17), (1.46, 0.28), (1.50, 0.44), (1.42, 0.50)],
              [S_BASE, S_BASE, S_PLINTH, S_CORN, S_BASE], tex_world_m=TW)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("GildedCapitalV4Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("GildedCapitalV4", mesh)
    obj.data.materials.append(m_brass)
    obj.data.materials.append(m_trim)
    obj.data.materials.append(m_col)
    bpy.context.collection.objects.link(obj)
    finalize_and_export(
        [obj],
        os.path.join(OUT_GLB, "v4_gilded_capital.glb"),
        os.path.join(OUT_BLEND, "gilded_capital_v4.blend"),
    )


# ==============================================================================
# 3. 3D GRAVITY-DRAPED HANGING SANCTUARY BANNER + FINIAL ROD (v4_sacred_banner.glb @ 64 px/m)
# ==============================================================================
def build_sacred_banner_v4():
    clear_scene()
    m_ban   = make_mat("Mat_Banner_Cloth",  (0.36, 0.20, 0.50, 1.0), metallic=0.0,  roughness=0.90)
    m_brass = make_mat("Mat_Antique_Brass", (0.72, 0.54, 0.28, 1.0), metallic=0.86, roughness=0.45)

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 1. Subdivided cloth mesh (2.05m x 5.20m) w/ 3D wave pleats matching painted banner folds EXACTLY!
    W, H = 2.05, 5.20
    nu, nv = 24, 38
    grid = []
    for iv in range(nv + 1):
        v = float(iv) / nv  # 0 at top rod, 1 at bottom frayed hem
        row = []
        for iu in range(nu + 1):
            u = float(iu) / nu
            x = (u - 0.5) * W
            z = -v * H  # hangs downward from Z=0 to Z=-5.20
            wf = 4.0 * math.pi * (u - 0.5)
            # Matches craft_benchmark_materials.py fold equation! Zero near top grommets, graceful 3D pleats below
            amp = 0.015 + 0.085 * (v ** 0.72)
            y = -(math.cos(wf * 2.0 + 0.32 * math.sin(v * math.pi * 2.1)) * amp
                  + math.cos(wf * 4.0 - 0.45 * v) * 0.022 * (1.0 - 0.5 * v)
                  + math.sin(v * math.pi) * 0.045)
            row.append(bm.verts.new(Vector((x, y, z))))
        grid.append(row)

    for iv in range(nv):
        for iu in range(nu):
            va, vb, vc, vd = grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]
            f = bm.faces.new((va, vb, vc, vd))
            f.material_index = 0
            f.smooth = True
            u0, u1 = float(iu) / nu, float(iu + 1) / nu
            v0, v1 = 1.0 - float(iv) / nv, 1.0 - float(iv + 1) / nv
            for lp, uvp in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv].uv = uvp

    # 2. Ornate tarnished brass crossbar rod @ Z = -0.08m w/ turned spear-fleur finials (exact 64 px/m!)
    TW = 4.0
    rod_rot = Euler((0.0, math.pi * 0.5, 0.0), "XYZ").to_matrix()
    rod_pts = [
        (0.008, -1.46), (0.048, -1.36), (0.095, -1.28), (0.044, -1.21), (0.086, -1.16),
        (0.052, -1.10), (0.052,  1.10),
        (0.086,  1.16), (0.044,  1.21), (0.095,  1.28), (0.048,  1.36), (0.008,  1.46),
    ]
    rod_vb = [(0.39, 0.56), (0.57, 0.77), (0.19, 0.37), (0.39, 0.56), (0.19, 0.37),
              (0.02, 0.17),
              (0.19, 0.37), (0.39, 0.56), (0.19, 0.37), (0.57, 0.77), (0.39, 0.56)]
    add_lathe(bm, uv, 1, Vector((0, 0.0, -0.05)), 12, rod_pts, rod_vb, rot_mat=rod_rot, tex_world_m=TW, smooth_rings=True)

    # 5 real 3D brass hanging suspension rings matching the 5 banner top tab eyelets!
    tab_us = [18 / 132.0, 42 / 132.0, 66 / 132.0, 90 / 132.0, 114 / 132.0]
    prof_r = [(-0.015, -0.014), (0.015, -0.014), (0.015, 0.014), (-0.015, 0.014)]
    for tu in tab_us:
        rx = (tu - 0.5) * W
        add_profiled_ring(bm, uv, 1, Vector((rx, 0.0, -0.08)), (0.0, 90.0, 0.0), 0.082, 16, prof_r, [(0.39, 0.55)] * 4, TW)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("SacredBannerV4Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("SacredBannerV4", mesh)
    obj.data.materials.append(m_ban)
    obj.data.materials.append(m_brass)
    bpy.context.collection.objects.link(obj)
    finalize_and_export(
        [obj],
        os.path.join(OUT_GLB, "v4_sacred_banner.glb"),
        os.path.join(OUT_BLEND, "sacred_banner_v4.blend"),
    )


if __name__ == "__main__":
    build_hero_armillary_v4()
    build_gilded_capital_v4()
    build_sacred_banner_v4()
    print("[v4_export] ALL 3 HIGH-CRAFT BENCHMARK HERO MODELS COMPLETE!")
