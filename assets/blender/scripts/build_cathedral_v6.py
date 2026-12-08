"""Cathedral HD-2D V6 — High-Craft Gothic Architectural & Ecclesiastical Prop Builder (Blender 4.5.10 LTS).

STRICT ISOLATION:
  - Saves master editable scene ONLY to: blender/scenes/heretical_sanctuary_v6.blend
  - Exports clean MikkTSpace GLBs ONLY to: godot/assets/models/cathedral_v6/
  - NEVER modifies cathedral_v3/, benchmark_v4/, or any frozen V3/V4 assets.

KEY ARCHITECTURAL CRAFTSMANSHIP UPGRADES (V6):
  1. v6_clustered_pier.glb      : Authentic Gothic compound pier (chamfered limestone core + 4 keeled cardinal
                                  shafts + 4 diagonal shafts + recessed trefoil plinth niches + carved STONE
                                  acanthus capital with restrained localized antique-brass gilding — ZERO metallic pipes!)
  2. v6_apse_and_arches.glb     : 3-tier back wall (recessed Gothic blind-arcade dado wainscoting + 2.5m deep
                                  stepped stained-glass embrasures w/ label-stops & subtle stone cusped frame +
                                  upper formeret wall-ribs & blind-lancet spandrels) + 3-order moulded pointed arches!
  3. v6_ribbed_vault.glb        : Profiled chamfered vault ribs + sculpted stone foliate bosses (restrained brass rosettes).
  4. v6_distant_spires.glb      : Layered exterior Gothic abbey spires & flying buttresses seen through open aisles.
  5. v6_floor_and_dais.glb      : 6 distinct floor zones (Slate aisles, Ceremonial Floor B v2 nave/dais, Calm Combat
                                  arena + framed 8.6m Sun-Eye Medallion centerpiece, separate overhanging step treads & risers!).
  6. v6_hero_altar.glb          : Dedicated Hero Altar matching the Armillary's craft (7 deeply recessed trefoil blind-arcade
                                  niches, corner buttress pinnacles, Sun-Eye stone-and-brass relief, cantilevered moulded
                                  mensa slab, 3D gravity-pleated liturgical frontal & embroidered runners!).
  7. v6_armillary_animated.glb  : Split animatable hero Armillary Sphere (Pedestal + OuterRing + InnerRing + StarOrb)
                                  with exact local rotation pivots at the celestial orb center!
  8. Ecclesiastical storytelling props: v6_prop_candelabra, v6_prop_censer, v6_prop_lectern_tomes,
                                  v6_prop_prie_dieu, v6_prop_candle_cluster, v6_prop_broken_relief.

Run headless:
  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" --background --factory-startup --python blender/scripts/build_cathedral_v6.py
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT_BLEND = os.path.join(ROOT, "assets", "blender", "scenes", "heretical_sanctuary_v6.blend")
OUT_DIR = os.path.join(ROOT, "game", "assets", "models", "cathedral_v6")
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

TILE_METERS = 4.0  # 384 px / 4.0 m = exact 96 px/m architectural stone density!

ARCH_CENTER = [
    (0.00, 1.000), (0.30, 1.000), (0.55, 1.000), (0.62, 1.000),
    (0.66, 0.992), (0.70, 0.976), (0.74, 0.942), (0.78, 0.888),
    (0.82, 0.816), (0.85, 0.738), (0.88, 0.642), (0.91, 0.530),
    (0.94, 0.398), (0.96, 0.290), (0.98, 0.168), (0.992, 0.082), (1.00, 0.000),
]
ARCH_SIDE = [
    (0.00, 1.000), (0.30, 1.000), (0.55, 1.000), (0.60, 0.992),
    (0.64, 0.974), (0.70, 0.935), (0.74, 0.892), (0.78, 0.832),
    (0.82, 0.758), (0.85, 0.678), (0.88, 0.588), (0.91, 0.490),
    (0.94, 0.368), (0.96, 0.265), (0.98, 0.152), (0.992, 0.072), (1.00, 0.000),
]
ARCH_GOTHIC = [
    (0.00, 1.000), (0.48, 1.000), (0.56, 0.986), (0.64, 0.944),
    (0.72, 0.868), (0.79, 0.764), (0.85, 0.638), (0.90, 0.492),
    (0.94, 0.338), (0.97, 0.188), (1.00, 0.000),
]

# Exact Cathedral Envelope matching V4 fixed-camera coordinates (Blender +Y = Godot -Z!)
APSE_Y_FRONT = 14.20
APSE_DEPTH = 2.50      # Deeper 2.50 m Gothic stone embrasure depth (was 2.10 m)!
APSE_TOP_Z = 25.80
NAVE_PIER_X = 15.20
AISLE_MID_X = 24.60
AISLE_WALL_X = 34.20
AMBUL_WALL_Y = 24.80
BAY_YS = [13.80, 6.30, -1.20, -8.70, -16.20, -23.70, -31.20, -38.70]

# Preserves exact Sun-Eye triptych stained-glass coordinates & aspect ratios!
WIN_SPECS = [
    ("Glass_Left",  -10.50, 2.55, 4.20, 10.40, ARCH_SIDE,   5),
    ("Glass_Center",  0.00, 4.10, 3.80, 17.80, ARCH_CENTER, 4),
    ("Glass_Right", +10.50, 2.55, 4.20, 10.40, ARCH_SIDE,   6),
]

# Unified V6 Material Table (index -> resource_name in Godot!)
MAT_NAMES = [
    ("Mat_Wall_Main",         (0.45, 0.47, 0.50, 1.0), 0.88, 0.0),   # 0: Wall A v2 (Main Sanctuary)
    ("Mat_Carved_Stone",      (0.52, 0.53, 0.55, 1.0), 0.84, 0.0),   # 1: Dressed Limestone Trim / Capitals / Altar
    ("Mat_Antique_Gold",      (0.62, 0.49, 0.28, 1.0), 0.52, 0.72),  # 2: Restrained Oxidized Brass Gilding
    ("Mat_Wrought_Iron",      (0.18, 0.19, 0.22, 1.0), 0.62, 0.55),  # 3: Wrought Iron / Lead Cames
    ("Mat_Glass_Center",      (0.75, 0.62, 0.90, 1.0), 0.12, 0.0),   # 4: Central Sun-Eye Stained Glass
    ("Mat_Glass_Left",        (0.62, 0.58, 0.92, 1.0), 0.12, 0.0),   # 5: Left Lancet Stained Glass
    ("Mat_Glass_Right",       (0.68, 0.58, 0.90, 1.0), 0.12, 0.0),   # 6: Right Lancet Stained Glass
    ("Mat_Column_Stone",      (0.47, 0.49, 0.52, 1.0), 0.86, 0.0),   # 7: Matte Compound Pier Limestone (ZERO pipe sheen!)
    ("Mat_Floor_Ceremonial",  (0.46, 0.46, 0.47, 1.0), 0.80, 0.0),   # 8: Floor B v2 Ceremonial Nave & Dais
    ("Mat_Floor_Slate",       (0.32, 0.34, 0.36, 1.0), 0.84, 0.0),   # 9: Floor C v2 Cool Iron-Slate Side Aisles & Borders
    ("Mat_Floor_Combat",      (0.41, 0.42, 0.44, 1.0), 0.82, 0.0),   # 10: Calm Readable Central Combat Plaza
    ("Mat_Floor_Medallion",   (0.46, 0.45, 0.44, 1.0), 0.80, 0.0),   # 11: 8.6m Monumental Sun-Eye Floor Medallion
    ("Mat_Step_Tread",        (0.48, 0.49, 0.50, 1.0), 0.80, 0.0),   # 12: Bevelled Overhanging Step Treads
    ("Mat_Step_Riser",        (0.40, 0.41, 0.44, 1.0), 0.88, 0.0),   # 13: Recessed Step Risers
    ("Mat_Wall_Weathered",    (0.42, 0.42, 0.44, 1.0), 0.90, 0.0),   # 14: Wall B Localized Weathered Abbey Stone
    ("Mat_Altar_Cloth",       (0.32, 0.18, 0.38, 1.0), 0.90, 0.0),   # 15: Deep Purple Liturgical Altar Frontal / Runners
    ("Mat_Celestial_Orb",     (0.14, 0.10, 0.26, 1.0), 0.30, 0.25),  # 16: Abyssal Starfield Crystal Orb
    ("Mat_Wax_Candle",        (0.90, 0.84, 0.70, 1.0), 0.70, 0.0),   # 17: Melted Pillar Wax
    ("Mat_Distant_Spire",     (0.26, 0.29, 0.36, 1.0), 0.95, 0.0),   # 18: Exterior Silhouette Spires
    ("Mat_Armillary_Atlas",   (0.68, 0.52, 0.28, 1.0), 0.46, 0.84),  # 19: 96 px/m Engraved Armillary Brass Atlas
    ("Mat_Wood_Oak",          (0.28, 0.20, 0.15, 1.0), 0.82, 0.0),   # 20: Aged Cathedral Oak
    ("Mat_Parchment",         (0.80, 0.74, 0.60, 1.0), 0.88, 0.0),   # 21: Illuminated Scripture Vellum
    ("Mat_Censer_Ember",      (0.95, 0.42, 0.14, 1.0), 0.60, 0.0),   # 22: Glowing Incense Ember
]


def make_materials():
    mats = []
    for name, col, rough, met in MAT_NAMES:
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = col
            bsdf.inputs["Roughness"].default_value = rough
            bsdf.inputs["Metallic"].default_value = met
        mats.append(m)
    return mats


def attach_mats(obj, mats):
    for m in mats:
        obj.data.materials.append(m)


def sample_curve(curve, hf: float) -> float:
    h = max(0.0, min(1.0, hf))
    for i in range(len(curve) - 1):
        h0, w0 = curve[i]
        h1, w1 = curve[i + 1]
        if h0 <= h <= h1:
            t = (h - h0) / max(h1 - h0, 1e-6)
            return w0 + (w1 - w0) * t
    return 0.0


def arch_outline_xz(cx: float, hw: float, sill_z: float, win_h: float, curve, expand: float = 0.0, n_arch: int = 16):
    pts = []
    z_bot = sill_z - expand * 0.12
    spr_f = 0.54
    z_spr = sill_z + win_h * spr_f
    for i in range(5):
        pts.append((cx - (hw + expand), z_bot + (z_spr - z_bot) * (i / 5.0)))
    for i in range(n_arch):
        hf = spr_f + (i / float(n_arch)) * (1.0 - spr_f)
        w = sample_curve(curve, hf) * hw
        z = sill_z + hf * win_h
        hfp, hfm = min(1.0, hf + 0.012), max(spr_f, hf - 0.012)
        dx = (sample_curve(curve, hfp) - sample_curve(curve, hfm)) * hw
        dz = (hfp - hfm) * win_h
        ln = max(math.hypot(dx, dz), 1e-5)
        nx, nz = dz / ln, -dx / ln
        pts.append((cx - (w + expand * nx), z + expand * nz))
    pts.append((cx, sill_z + win_h + expand * 1.15))
    for lx, lz in pts[:-1][::-1]:
        pts.append((2.0 * cx - lx, lz))
    return pts


def apply_metric_box_uv(bm, tile_m: float = TILE_METERS, skip_mats=()):
    uv_lay = bm.loops.layers.uv.verify()
    inv = 1.0 / tile_m
    for f in bm.faces:
        if f.material_index in skip_mats:
            continue
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            p = lp.vert.co
            if ax >= ay and ax >= az:
                lp[uv_lay].uv = (p.y * inv, p.z * inv)
            elif ay >= az:
                lp[uv_lay].uv = (p.x * inv, p.z * inv)
            else:
                lp[uv_lay].uv = (p.x * inv, p.y * inv)


def add_box(bm, center, size, mat_idx=0, bevel_w=0.0, rot_euler=None):
    m = Matrix.Translation(center)
    if rot_euler is not None:
        m = m @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    m = m @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    vset = set(ret["verts"])
    faces = [f for f in bm.faces if all(v in vset for v in f.verts)]
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    if bevel_w > 0.002:
        edges = list({e for f in faces for e in f.edges})
        bev = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=1, affect="EDGES", clamp_overlap=True)
        for f in bev["faces"]:
            f.material_index = mat_idx
            f.smooth = False
    return faces


def add_cyl(bm, p0, p1, r0, r1=None, segs=10, mat_idx=0, cap_ends=True, smooth=False):
    if r1 is None:
        r1 = r0
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    ln = dv.length
    if ln < 1e-5:
        return []
    z_ax = dv.normalized()
    up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    mat = Matrix.Translation((v0 + v1) * 0.5) @ Matrix((x_ax, y_ax, z_ax)).transposed().to_4x4()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=cap_ends, cap_tris=True, segments=segs,
        radius1=r0, radius2=r1, depth=ln, matrix=mat
    )
    vset = set(ret["verts"])
    faces = [f for f in bm.faces if all(v in vset for v in f.verts)]
    for f in faces:
        f.material_index = mat_idx
        f.smooth = smooth
    return faces


def add_keeled_shaft(bm, cx, cy, z0, z1, radius, keel_angle_rad, mat_idx=7, n_courses=1):
    """Authentic Gothic filleted/keeled stone colonnette (crisp limestone masonry facets — NEVER glossy metal pipe!)."""
    # 10-vertex Gothic keeled & filleted profile pointing outward along keel_angle_rad
    prof_local = [
        (1.08,  0.00),  # subtle projecting front fillet keel
        (0.95,  0.34),
        (0.68,  0.74),
        (0.22,  0.96),
        (-0.38, 0.90),
        (-0.85, 0.52),
        (-0.85,-0.52),
        (-0.38,-0.90),
        (0.22, -0.96),
        (0.68, -0.74),
        (0.95, -0.34),
    ]
    ca, sa = math.cos(keel_angle_rad), math.sin(keel_angle_rad)
    n_p = len(prof_local)
    zs = [z0 + (z1 - z0) * (i / float(max(1, n_courses))) for i in range(n_courses + 1)]
    rings = []
    for z in zs:
        taper = 1.0 - 0.045 * ((z - z0) / max(0.01, z1 - z0))
        ring = []
        for lx, ly in prof_local:
            wx = cx + (lx * ca - ly * sa) * radius * taper
            wy = cy + (lx * sa + ly * ca) * radius * taper
            ring.append(bm.verts.new((wx, wy, z)))
        rings.append(ring)
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(n_p):
            kn = (k + 1) % n_p
            try:
                f = bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
                f.material_index = mat_idx
                # Crisp limestone facet shading (smooth=False avoids metallic cylinder specular stripes!)
                f.smooth = False
            except ValueError:
                pass
    try:
        bm.faces.new(rings[0][::-1]).material_index = mat_idx
        bm.faces.new(rings[-1]).material_index = mat_idx
    except ValueError:
        pass


def add_swept_moulding(bm, pts, profile_2d, mat_idx=1, closed=False, smooth=False):
    """Sweep an arbitrary Gothic chamfered/stepped stone moulding cross-section along a 3D spine."""
    n = len(pts)
    if n < 2:
        return
    pvs = [Vector(p) for p in pts]
    np_ = len(profile_2d)
    rings = []
    for i in range(n):
        if closed:
            t = (pvs[(i + 1) % n] - pvs[(i - 1) % n]).normalized()
        elif i == 0:
            t = (pvs[1] - pvs[0]).normalized()
        elif i == n - 1:
            t = (pvs[-1] - pvs[-2]).normalized()
        else:
            t = (pvs[i + 1] - pvs[i - 1]).normalized()
        ref = Vector((0, 1, 0)) if abs(t.y) < 0.90 else Vector((1, 0, 0))
        b1 = t.cross(ref).normalized()
        b2 = b1.cross(t).normalized()
        rings.append([bm.verts.new(pvs[i] + b1 * px + b2 * py) for px, py in profile_2d])
    rc = len(rings)
    for i in range(rc if closed else rc - 1):
        r0, r1 = rings[i], rings[(i + 1) % rc]
        for k in range(np_):
            kn = (k + 1) % np_
            try:
                f = bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
                f.material_index = mat_idx
                f.smooth = smooth
            except ValueError:
                pass
    if not closed:
        try:
            bm.faces.new(rings[0][::-1]).material_index = mat_idx
            bm.faces.new(rings[-1]).material_index = mat_idx
        except ValueError:
            pass


def gothic_chamfer_profile(rx: float, ry: float) -> list:
    """8-point Gothic chamfered hollow-rib cross section (replaces crude 6-sided cylinders!)."""
    return [
        (-rx * 0.55, -ry), ( rx * 0.55, -ry),
        ( rx, -ry * 0.45), ( rx * 0.82,  ry * 0.20),
        ( rx * 0.42,  ry), (-rx * 0.42,  ry),
        (-rx * 0.82,  ry * 0.20), (-rx, -ry * 0.45),
    ]


def add_swept_rib(bm, pts, rx, ry, mat_idx=1, closed=False):
    add_swept_moulding(bm, pts, gothic_chamfer_profile(rx, ry), mat_idx=mat_idx, closed=closed, smooth=False)


def add_torus_ring(bm, center, major_r, minor_r, rot_euler=(0, 0, 0), seg_maj=24, seg_min=8, mat_idx=1, flat_band=1.0, smooth=False):
    c = Vector(center)
    rmat = Euler(rot_euler, "XYZ").to_matrix()
    rings = []
    for i in range(seg_maj):
        th = (i / float(seg_maj)) * 2.0 * math.pi
        radial = Vector((math.cos(th), math.sin(th), 0.0))
        ring = []
        for j in range(seg_min):
            ph = (j / float(seg_min)) * 2.0 * math.pi + math.pi / seg_min
            off = radial * (major_r + math.cos(ph) * minor_r) + Vector((0.0, 0.0, math.sin(ph) * minor_r * flat_band))
            ring.append(bm.verts.new(c + rmat @ off))
        rings.append(ring)
    for i in range(seg_maj):
        r0, r1 = rings[i], rings[(i + 1) % seg_maj]
        for j in range(seg_min):
            jn = (j + 1) % seg_min
            try:
                f = bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
                f.material_index = mat_idx
                f.smooth = smooth
            except ValueError:
                pass


def add_sculpted_stone_acanthus_leaf(bm, center_xy, ang_rad: float, z0: float, z1: float, r0: float, r1: float,
                                     half_w: float, curl: float, mat_stone=1, mat_tip_gold=2):
    """Carved Gothic limestone acanthus crocket leaf: STONE body + restrained antique-brass gilt tip ONLY!"""
    cx, cy = center_xy
    rad_v = Vector((math.cos(ang_rad), math.sin(ang_rad), 0.0))
    tan_v = Vector((-math.sin(ang_rad), math.cos(ang_rad), 0.0))
    up_v = Vector((0.0, 0.0, 1.0))
    base_xy = Vector((cx, cy, 0.0))
    stations = [
        (0.00, 0.00, 0.72, 0.072),
        (0.28, 0.05, 1.05, 0.098),
        (0.58, 0.11, 1.16, 0.112),
        (0.84, 0.19, 0.88, 0.092),
        (1.00, 0.30 + curl, 0.56, 0.072),
        (0.92, 0.36 + curl * 1.18, 0.36, 0.054),
    ]
    rings = []
    for th, ro, ws, tk in stations:
        zz = z0 + (z1 - z0) * th
        rr = r0 + (r1 - r0) * (th ** 1.15) + ro
        hw = half_w * ws
        c_p = base_xy + rad_v * rr + up_v * zz
        pts_s = [
            c_p - tan_v * hw - rad_v * 0.04,
            c_p - tan_v * (hw * 0.45) + rad_v * (tk * 0.65),
            c_p + rad_v * tk,
            c_p + tan_v * (hw * 0.45) + rad_v * (tk * 0.65),
            c_p + tan_v * hw - rad_v * 0.04,
            c_p - rad_v * 0.06,
        ]
        rings.append([bm.verts.new(p) for p in pts_s])
    for si in range(len(rings) - 1):
        ra, rb = rings[si], rings[si + 1]
        # Full sculpted LIMESTONE leaf body (si 0..3), restrained antique-brass gilt ONLY on very tip (si == 4)!
        m_i = mat_tip_gold if si >= 4 else mat_stone
        for k in range(6):
            kn = (k + 1) % 6
            try:
                f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
                f.material_index = m_i
                f.smooth = False
            except ValueError:
                pass
    try:
        bm.faces.new(rings[0][::-1]).material_index = mat_stone
        bm.faces.new(rings[-1]).material_index = mat_tip_gold
    except ValueError:
        pass


def add_pointed_wall_with_arch_opening(bm, p_center, axis_u, width, height, y_thick, open_hw, open_sill, open_h,
                                       curve, mat_wall=0, mat_trim=1, invert_u=False):
    u = Vector(axis_u).normalized()
    w_up = Vector((0, 0, 1))
    v = w_up.cross(u).normalized()
    if invert_u:
        v = -v
    c = Vector(p_center)
    hw_tot = width * 0.5
    z0 = c.z
    z_top = z0 + height

    def pt(su, sv, sz):
        return c + u * su + v * sv + w_up * sz

    if open_sill > z0 + 0.02:
        vs = [
            bm.verts.new(pt(-hw_tot, 0, z0)), bm.verts.new(pt(hw_tot, 0, z0)),
            bm.verts.new(pt(hw_tot, 0, open_sill)), bm.verts.new(pt(-hw_tot, 0, open_sill)),
            bm.verts.new(pt(-hw_tot, y_thick, z0)), bm.verts.new(pt(hw_tot, y_thick, z0)),
            bm.verts.new(pt(hw_tot, y_thick, open_sill)), bm.verts.new(pt(-hw_tot, y_thick, open_sill)),
        ]
        for q in [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 5, 1, 0), (4, 0, 3, 7), (1, 5, 6, 2)]:
            bm.faces.new([vs[i] for i in q]).material_index = mat_wall if q[0] in (0, 5) else mat_trim
        # Projecting chamfered water-drip stone window sill!
        sil_vs = [
            bm.verts.new(pt(-open_hw - 0.68, -0.42, open_sill - 0.30)),
            bm.verts.new(pt( open_hw + 0.68, -0.42, open_sill - 0.30)),
            bm.verts.new(pt( open_hw + 0.68, -0.36, open_sill + 0.05)),
            bm.verts.new(pt(-open_hw - 0.68, -0.36, open_sill + 0.05)),
            bm.verts.new(pt(-open_hw - 0.68, y_thick + 0.12, open_sill - 0.30)),
            bm.verts.new(pt( open_hw + 0.68, y_thick + 0.12, open_sill - 0.30)),
            bm.verts.new(pt( open_hw + 0.68, y_thick + 0.12, open_sill + 0.05)),
            bm.verts.new(pt(-open_hw - 0.68, y_thick + 0.12, open_sill + 0.05)),
        ]
        for q in [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 5, 1, 0), (4, 0, 3, 7), (1, 5, 6, 2)]:
            bm.faces.new([sil_vs[i] for i in q]).material_index = mat_trim

    in_pts = arch_outline_xz(0.0, open_hw, open_sill, open_h, curve, expand=0.0, n_arch=16)
    out_pts = []
    n_p = len(in_pts)
    mid_i = n_p // 2
    for i, (ix, iz) in enumerate(in_pts):
        if i == mid_i:
            out_pts.append((0.0, z_top))
        elif i < mid_i:
            if iz < open_sill + open_h * 0.68:
                out_pts.append((-hw_tot, iz))
            else:
                tt = (iz - (open_sill + open_h * 0.68)) / max(open_h * 0.32, 0.01)
                out_pts.append((-hw_tot * (1.0 - tt * 0.96), z_top))
        else:
            ox, oz = out_pts[n_p - 1 - i]
            out_pts.append((-ox, oz))

    vf_in = [bm.verts.new(pt(ix, 0.0, iz)) for ix, iz in in_pts]
    vf_out = [bm.verts.new(pt(ox, 0.0, oz)) for ox, oz in out_pts]
    vb_in = [bm.verts.new(pt(ix * 0.91, y_thick, iz - 0.04)) for ix, iz in in_pts]
    vb_out = [bm.verts.new(pt(ox, y_thick, oz)) for ox, oz in out_pts]

    for i in range(n_p - 1):
        for quad, mi in [
            ((vf_out[i], vf_in[i], vf_in[i + 1], vf_out[i + 1]), mat_wall),
            ((vb_in[i], vb_out[i], vb_out[i + 1], vb_in[i + 1]), mat_wall),
            ((vf_in[i], vb_in[i], vb_in[i + 1], vf_in[i + 1]), mat_trim),
            ((vb_out[i], vf_out[i], vf_out[i + 1], vb_out[i + 1]), mat_wall),
        ]:
            try:
                bm.faces.new(quad).material_index = mi
            except ValueError:
                pass
    for i_idx, flip in [(0, False), (n_p - 1, True)]:
        try:
            q = (vf_out[i_idx], vb_out[i_idx], vb_in[i_idx], vf_in[i_idx])
            bm.faces.new(q[::-1] if flip else q).material_index = mat_trim
        except ValueError:
            pass


def add_open_traceried_lancet(bm, p_center, axis_u, width, height, y_thick, mat_wall=14, mat_trim=1):
    u = Vector(axis_u).normalized()
    w_up = Vector((0, 0, 1))
    v = w_up.cross(u).normalized()
    c = Vector(p_center)

    def pt(su, sv, sz):
        return c + u * su + v * sv + w_up * sz

    tier_h = height * 0.36
    m_y = y_thick * 0.48
    add_pointed_wall_with_arch_opening(
        bm, c, u, width, tier_h, y_thick,
        open_hw=width * 0.34, open_sill=0.85, open_h=tier_h - 1.75, curve=ARCH_GOTHIC,
        mat_wall=mat_wall, mat_trim=mat_trim
    )
    add_cyl(bm, pt(0, m_y, 0.80), pt(0, m_y, tier_h - 0.88), 0.16, 0.15, 8, mat_trim)
    for sx in (-1.0, 1.0):
        s_hw = width * 0.17
        sub_pts = [pt(sx * s_hw + px, m_y, pz) for px, pz in arch_outline_xz(0, s_hw, 0.85, tier_h - 2.65, ARCH_GOTHIC, n_arch=8)]
        add_swept_rib(bm, sub_pts[1:-1], 0.11, 0.16, mat_trim)
    lo_ar = [pt(px, -0.08, pz) for px, pz in arch_outline_xz(0, width * 0.34 + 0.14, 0.85, tier_h - 1.65, ARCH_GOTHIC, n_arch=10)]
    add_swept_rib(bm, lo_ar, 0.18, 0.23, mat_trim)

    band_c = c + v * (y_thick * 0.48) + w_up * tier_h
    add_swept_rib(bm, [band_c - u * (width * 0.52), band_c + u * (width * 0.52)], 0.42, y_thick * 0.65, mat_trim)

    up_h = height - tier_h
    up_open_hw = width * 0.39
    up_open_h = up_h - 1.55
    z_sill = tier_h + 0.38
    add_pointed_wall_with_arch_opening(
        bm, c + w_up * tier_h, u, width, up_h, y_thick,
        open_hw=up_open_hw, open_sill=z_sill, open_h=up_open_h, curve=ARCH_GOTHIC,
        mat_wall=mat_wall, mat_trim=mat_trim
    )
    ar_pts = [pt(px, -0.10, pz) for px, pz in arch_outline_xz(0, up_open_hw + 0.18, z_sill, up_open_h + 0.18, ARCH_GOTHIC, n_arch=12)]
    add_swept_rib(bm, ar_pts, 0.22, 0.26, mat_trim)

    z_spr = z_sill + up_open_h * 0.63
    add_cyl(bm, pt(0, m_y, z_sill - 0.08), pt(0, m_y, z_spr), 0.17, 0.15, 8, mat_trim)
    for sx in (-1.0, 1.0):
        s_hw = up_open_hw * 0.49
        s_pts = [pt(sx * s_hw + px, m_y, pz) for px, pz in arch_outline_xz(0, s_hw, z_sill, up_open_h * 0.65, ARCH_GOTHIC, n_arch=9)]
        add_swept_rib(bm, s_pts, 0.13, 0.17, mat_trim)
    oc_z = z_sill + up_open_h * 0.76
    oc_r = up_open_hw * 0.34
    oc_pts = [pt(math.cos(a) * oc_r, m_y, oc_z + math.sin(a) * oc_r) for a in [k * 2 * math.pi / 18.0 for k in range(18)]]
    add_swept_rib(bm, oc_pts, 0.13, 0.16, mat_trim, closed=True)
    add_cyl(bm, pt(0, m_y, oc_z + oc_r * 0.88), pt(0, m_y, z_sill + up_open_h + 0.08), 0.11, 0.11, 6, mat_trim)
    add_cyl(bm, pt(0, m_y, z_spr - 0.12), pt(0, m_y, oc_z - oc_r * 0.85), 0.12, 0.12, 6, mat_trim)
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        add_cyl(bm, pt(math.cos(ang) * oc_r * 0.98, m_y, oc_z + math.sin(ang) * oc_r * 0.98),
                pt(math.cos(ang) * oc_r * 0.38, m_y, oc_z + math.sin(ang) * oc_r * 0.38), 0.088, 0.048, 6, mat_trim)
    c_pts = [pt(math.cos(a) * (oc_r * 0.26), m_y, oc_z + math.sin(a) * (oc_r * 0.26)) for a in [k * 2 * math.pi / 12.0 for k in range(12)]]
    add_swept_rib(bm, c_pts, 0.07, 0.11, mat_trim, closed=True)


def finalize_and_export(objs, glb_name: str):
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
    print(f"[cathedral_v6] exported {glb_name:28s} | objs={len(objs)} | tris={tris:7,d} | size={os.path.getsize(out_p)//1024:4d} KB")


# ==============================================================================
# 1. AUTHENTIC GOTHIC COMPOUND CLUSTERED PIER (ZERO METALLIC PIPE LOOK!)
# ==============================================================================
def build_v6_clustered_pier(mats):
    bm = bmesh.new()

    # A. Multi-Tier Moulded Octagonal & Stepped Plinth Base (Z = 0.00 -> 2.34 m)
    #    - Grounded square-chamfered masonry foot & water-table bevels
    add_cyl(bm, (0, 0, 0.00), (0, 0, 0.34), 1.56, 1.52, 8, 1)
    add_cyl(bm, (0, 0, 0.34), (0, 0, 0.54), 1.52, 1.32, 8, 1)  # bold Gothic water-table slope
    add_cyl(bm, (0, 0, 0.54), (0, 0, 1.48), 1.28, 1.24, 8, 7)  # main octagonal plinth drum
    # Carved pointed blind-arch relief panels on the 4 cardinal plinth faces (foreground detail!)
    for k in range(4):
        ang = k * math.pi * 0.5
        nx, ny = math.cos(ang), math.sin(ang)
        tx, ty = -ny, nx
        cx, cy = nx * 1.19, ny * 1.19
        # Projecting chamfered gothic niche frame piers + pointed hood moulding on plinth face!
        for s_t in (-0.36, 0.36):
            add_box(bm, (cx + tx * s_t, cy + ty * s_t, 1.00), (0.14, 0.14, 0.84), 1, 0.015, (0, 0, ang))
        add_box(bm, (cx, cy, 1.40), (0.16, 0.88, 0.12), 1, 0.015, (0, 0, ang))
        add_box(bm, (cx, cy, 0.60), (0.16, 0.88, 0.10), 1, 0.015, (0, 0, ang))
        # Subtle recessed pointed trefoil arch rib on plinth
        p_arch = [(cx + nx * 0.04 + tx * px, cy + ny * 0.04 + ty * px, pz)
                  for px, pz in arch_outline_xz(0.0, 0.28, 0.66, 0.68, ARCH_GOTHIC, n_arch=6)]
        add_swept_rib(bm, p_arch[2:-2], 0.045, 0.055, 1)

    # Upper stepped plinth cornice + Attic base mouldings (lower torus, scotia hollow, upper torus)
    add_cyl(bm, (0, 0, 1.48), (0, 0, 1.66), 1.28, 1.08, 8, 1)
    add_cyl(bm, (0, 0, 1.66), (0, 0, 1.82), 1.06, 1.06, 8, 1)
    add_torus_ring(bm, (0, 0, 1.90), 0.90, 0.13, seg_maj=16, seg_min=6, mat_idx=1)
    add_cyl(bm, (0, 0, 1.98), (0, 0, 2.16), 0.80, 0.78, 16, 1)
    add_torus_ring(bm, (0, 0, 2.22), 0.82, 0.095, seg_maj=16, seg_min=6, mat_idx=1)

    # B. Authentic Gothic Compound Bundled Shaft (Z = 2.26 -> 17.65 m)
    #    Uses chamfered octagonal core + 4 keeled cardinal limestone shafts + 4 recessed diagonal shafts!
    #    ZERO glossy smooth cylinders, ZERO metallic pipe reflections!
    z0, z1 = 2.26, 17.65
    add_cyl(bm, (0, 0, z0), (0, 0, z1), 0.60, 0.56, 8, 7, smooth=False)  # octagonal core w/ flat stone facets
    for k in range(4):
        a = k * math.pi * 0.5
        sx, sy = math.cos(a) * 0.56, math.sin(a) * 0.56
        # Individual Attic stone base plinth under each cardinal shaft
        add_cyl(bm, (sx, sy, z0 - 0.18), (sx, sy, z0 + 0.04), 0.36, 0.30, 8, 1)
        add_torus_ring(bm, (sx, sy, z0 + 0.08), 0.29, 0.062, seg_maj=12, seg_min=6, mat_idx=1)
        add_keeled_shaft(bm, sx, sy, z0 + 0.08, z1, 0.285, a, mat_idx=7, n_courses=8)

        # Diagonal recessed slender octagonal limestone shafts
        da = a + math.pi * 0.25
        dx, dy = math.cos(da) * 0.60, math.sin(da) * 0.60
        add_cyl(bm, (dx, dy, z0 - 0.14), (dx, dy, z0 + 0.04), 0.24, 0.19, 8, 1)
        add_keeled_shaft(bm, dx, dy, z0 + 0.04, z1, 0.175, da, mat_idx=7, n_courses=8)

    # Only 2 architectural dressed-limestone chamfered bonding courses (Mat_Carved_Stone — NEVER metal rings!)
    for az in (8.40, 13.80):
        add_cyl(bm, (0, 0, az - 0.16), (0, 0, az - 0.06), 0.80, 0.90, 8, 1)
        add_cyl(bm, (0, 0, az - 0.06), (0, 0, az + 0.08), 0.90, 0.90, 8, 1)
        add_cyl(bm, (0, 0, az + 0.08), (0, 0, az + 0.18), 0.90, 0.80, 8, 1)

    # C. Sculpted Stone-Body Gothic Acanthus Capital (Z = 17.65 -> 19.65 m)
    #    PRIMARY MATERIAL = Carved Pale Limestone (1) standing proud in full 3D relief;
    #    RESTRAINED GILDING (2) ONLY on delicate necking bead, curled finial tip & upper fillet!
    add_torus_ring(bm, (0, 0, 17.68), 0.80, 0.095, seg_maj=16, seg_min=6, mat_idx=1)
    add_torus_ring(bm, (0, 0, 17.82), 0.77, 0.048, seg_maj=16, seg_min=6, mat_idx=2)
    add_cyl(bm, (0, 0, 17.78), (0, 0, 18.60), 0.68, 0.84, 8, 1)  # slimmer stone bell so leaves stand proud!
    add_cyl(bm, (0, 0, 18.60), (0, 0, 19.34), 0.84, 1.08, 8, 1)
    for i in range(8):
        add_sculpted_stone_acanthus_leaf(bm, (0, 0), (i / 8.0) * 2.0 * math.pi, 17.78, 18.74, 0.68, 0.96, 0.30, 0.08, mat_stone=1, mat_tip_gold=2)
    for i in range(8):
        add_sculpted_stone_acanthus_leaf(bm, (0, 0), (i / 8.0) * 2.0 * math.pi + math.pi / 8.0, 18.08, 19.34, 0.74, 1.16, 0.32, 0.12, mat_stone=1, mat_tip_gold=2)
    add_torus_ring(bm, (0, 0, 19.30), 1.24, 0.048, seg_maj=16, seg_min=6, mat_idx=2)

    # D. Heavy 3-Tier Moulded Octagonal Stone Abacus + Tas-de-Charge Springing Block (Z = 19.32 -> 23.35 m)
    add_cyl(bm, (0, 0, 19.32), (0, 0, 19.56), 1.30, 1.46, 8, 1)
    add_cyl(bm, (0, 0, 19.56), (0, 0, 19.86), 1.54, 1.54, 8, 1)
    add_cyl(bm, (0, 0, 19.86), (0, 0, 20.06), 1.54, 1.22, 8, 1)
    add_cyl(bm, (0, 0, 20.06), (0, 0, 23.35), 0.82, 1.00, 8, 1)
    for k in range(4):
        a = k * math.pi * 0.5
        add_cyl(bm, (math.cos(a) * 0.56, math.sin(a) * 0.56, 20.00),
                (math.cos(a) * 0.84, math.sin(a) * 0.84, 23.38), 0.22, 0.32, 8, 1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, TILE_METERS)
    mesh = bpy.data.meshes.new("V6_ClusteredPier")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_ClusteredPier", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


# ==============================================================================
# 2. 3-TIER BACK APSE WALL + 2.5m RECESSED STAINED GLASS + 3-ORDER POINTED ARCHES
# ==============================================================================
def build_v6_apse_and_arches(mats):
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    # 1. Monumental 3-Tier Triptych Apse Wall (X = -15.6..+15.6 m, Blender Y = +14.20..+16.70 m!)
    bay_defs = [
        (-10.50, 10.20, 0),
        (  0.00, 11.80, 1),
        (+10.50, 10.20, 2),
    ]
    for bcx, bw, wi in bay_defs:
        _, wcx, whw, wsill, wh, curve, gmat = WIN_SPECS[wi]
        add_pointed_wall_with_arch_opening(
            bm, Vector((wcx, APSE_Y_FRONT, 0.0)), Vector((1, 0, 0)), bw, APSE_TOP_Z, APSE_DEPTH,
            open_hw=whw, open_sill=wsill, open_h=wh, curve=curve, mat_wall=0, mat_trim=1
        )
        # 4 deep dramatic stepped Gothic stone archivolt orders (2.5m real wall depth!)
        for exp, y_off, rx, ry in [
            (0.06, 1.72, 0.18, 0.22),
            (0.28, 1.18, 0.22, 0.26),
            (0.56, 0.62, 0.26, 0.30),
            (0.88, 0.08, 0.28, 0.32),
            (1.18,-0.16, 0.16, 0.22),  # Outer projecting Gothic hood-mould dripstone!
        ]:
            pts_3d = [(px, APSE_Y_FRONT + y_off, pz) for px, pz in arch_outline_xz(wcx, whw, wsill, wh, curve, expand=exp, n_arch=18)]
            add_swept_rib(bm, pts_3d, rx, ry, mat_idx=1)

        # Carved stone hood-mould label-stops right at arch springing height!
        z_spr = wsill + wh * 0.55
        for side in (-1.0, 1.0):
            lx = wcx + side * (whw + 1.22)
            add_box(bm, (lx, APSE_Y_FRONT - 0.24, z_spr - 0.10), (0.34, 0.36, 0.34), 1, 0.03)
            add_box(bm, (lx, APSE_Y_FRONT - 0.32, z_spr - 0.10), (0.20, 0.16, 0.20), 2, 0.015, (0, math.pi * 0.25, 0))
            # Triple engaged slender limestone jamb colonnettes w/ carved stone capitals & brass necking!
            for exp_j, y_j, rad_j in [(0.24, 1.32, 0.115), (0.54, 0.72, 0.145), (0.86, 0.16, 0.165)]:
                jx = wcx + side * (whw + exp_j)
                add_keeled_shaft(bm, jx, APSE_Y_FRONT + y_j, wsill + 0.24, z_spr - 0.28, rad_j, -math.pi * 0.5, mat_idx=7, n_courses=4)
                add_cyl(bm, (jx, APSE_Y_FRONT + y_j, wsill), (jx, APSE_Y_FRONT + y_j, wsill + 0.28), rad_j * 1.45, rad_j * 1.12, 8, 1)
                add_torus_ring(bm, (jx, APSE_Y_FRONT + y_j, z_spr - 0.30), rad_j * 1.08, 0.028, seg_maj=12, seg_min=6, mat_idx=2)
                add_cyl(bm, (jx, APSE_Y_FRONT + y_j, z_spr - 0.28), (jx, APSE_Y_FRONT + y_j, z_spr + 0.08), rad_j * 1.05, rad_j * 1.65, 8, 1)
                add_box(bm, (jx, APSE_Y_FRONT + y_j, z_spr + 0.15), (rad_j * 3.5, rad_j * 3.5, 0.15), 1, 0.02)

        # Recessed Stained-Glass Pane + Physical 3D Lead Perimeter Frame & Subtle Stone Sill Glazing Groove!
        gy = APSE_Y_FRONT + APSE_DEPTH - 0.26
        gw_pad = whw * 1.022
        gh_pad = wh * 1.016
        gs_pad = wsill - 0.06
        vs = [
            bm.verts.new((wcx - gw_pad, gy, gs_pad)),
            bm.verts.new((wcx + gw_pad, gy, gs_pad)),
            bm.verts.new((wcx + gw_pad, gy, gs_pad + gh_pad)),
            bm.verts.new((wcx - gw_pad, gy, gs_pad + gh_pad)),
        ]
        fg = bm.faces.new(vs)
        fg.material_index = gmat
        for lp, uvc in zip(fg.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[uv_lay].uv = uvc
        # Physical 3D outer leaded wrought-iron glazing frame & delicate horizontal saddle-bars hugging perimeter!
        lead_ar = [(px, gy - 0.07, pz) for px, pz in arch_outline_xz(wcx, whw * 0.985, wsill, wh * 0.99, curve, expand=0.0, n_arch=16)]
        add_swept_rib(bm, lead_ar, 0.065, 0.08, mat_idx=3)
        # Delicate thin iron saddle-bars ONLY in the lower decorative apron (< 26% height)
        for frac_z in (0.14, 0.28):
            bz = wsill + wh * frac_z
            bw_bar = sample_curve(curve, frac_z) * whw * 0.99
            add_box(bm, (wcx, gy - 0.05, bz), (bw_bar * 2.0, 0.026, 0.026), 3, 0.0)

        # Soaring overarching pointed Gothic hood-arches & upper blind-lancet spandrels (Tier 3!)
        if wi in (0, 2):
            fp = [(px, APSE_Y_FRONT - 0.24, pz) for px, pz in arch_outline_xz(wcx, 4.10, 0.0, 22.4, ARCH_GOTHIC, n_arch=16)]
            add_swept_rib(bm, fp[3:-3], 0.34, 0.42, mat_idx=1)
            fp2 = [(px, APSE_Y_FRONT - 0.14, pz) for px, pz in arch_outline_xz(wcx, 3.72, 0.0, 21.8, ARCH_GOTHIC, n_arch=14)]
            add_swept_rib(bm, fp2[3:-3], 0.20, 0.26, mat_idx=1)
            # Upper spandrel carved trefoil oculus medallion (real 3D carved limestone!)
            oz = wsill + wh + 3.45
            oc_p = [(wcx + math.cos(a) * 1.15, APSE_Y_FRONT - 0.18, oz + math.sin(a) * 1.15) for a in [k * 2 * math.pi / 16.0 for k in range(16)]]
            add_swept_rib(bm, oc_p, 0.14, 0.18, mat_idx=1, closed=True)
            add_torus_ring(bm, (wcx, APSE_Y_FRONT - 0.22, oz), 0.46, 0.06, (math.pi * 0.5, 0, 0), 16, 6, mat_idx=2)
        else:
            fp = [(px, APSE_Y_FRONT - 0.28, pz) for px, pz in arch_outline_xz(wcx, 5.45, 0.0, 24.8, ARCH_GOTHIC, n_arch=18)]
            add_swept_rib(bm, fp[3:-3], 0.40, 0.48, mat_idx=1)
            fp2 = [(px, APSE_Y_FRONT - 0.16, pz) for px, pz in arch_outline_xz(wcx, 5.05, 0.0, 24.2, ARCH_GOTHIC, n_arch=16)]
            add_swept_rib(bm, fp2[3:-3], 0.22, 0.28, mat_idx=1)
            # Carved stone apex keystone crest over central Sun-Eye window
            add_box(bm, (wcx, APSE_Y_FRONT - 0.28, wsill + wh + 1.55), (0.68, 0.34, 0.68), 1, 0.03, (0, math.pi * 0.25, 0))
            add_torus_ring(bm, (wcx, APSE_Y_FRONT - 0.44, wsill + wh + 1.55), 0.24, 0.045, (math.pi * 0.5, 0, 0), 14, 6, mat_idx=2)

        # TIER 1: RECESSED GOTHIC BLIND-ARCADE DADO WAINSCOTING (Z = 0.00 -> 3.60 m!)
        # Stepped wall-base stone bench plinth & projecting string-course cornice under window sills
        add_box(bm, (wcx, APSE_Y_FRONT - 0.22, 0.42), (bw + 0.14, 0.56, 0.84), 1, 0.035)
        add_box(bm, (wcx, APSE_Y_FRONT - 0.20, 0.88), (bw + 0.16, 0.64, 0.12), 1, 0.02)
        add_box(bm, (wcx, APSE_Y_FRONT - 0.22, wsill - 0.44), (bw + 0.16, 0.48, 0.36), 1, 0.03)
        # Rhythmic Gothic blind-arcade bays with slender stone colonnettes & carved pointed hood arches!
        n_dado = 6 if wi == 1 else 5
        bay_span = (bw - 1.50) / float(n_dado)
        x_start = wcx - (bw - 1.50) * 0.5
        z_dado_bot = 0.94
        z_dado_top = wsill - 0.68
        for di in range(n_dado):
            dx_c = x_start + (di + 0.5) * bay_span
            # Recessed dark shadow back-panel + pointed stone arch moulding!
            ap_d = [(dx_c + px, APSE_Y_FRONT - 0.16, pz)
                    for px, pz in arch_outline_xz(0.0, bay_span * 0.44, z_dado_bot, z_dado_top - z_dado_bot, ARCH_GOTHIC, n_arch=8)]
            add_swept_rib(bm, ap_d[1:-1], 0.085, 0.11, mat_idx=1)
        for di in range(n_dado + 1):
            cx_d = x_start + di * bay_span
            add_cyl(bm, (cx_d, APSE_Y_FRONT - 0.20, z_dado_bot), (cx_d, APSE_Y_FRONT - 0.20, z_dado_bot + 0.18), 0.14, 0.10, 8, 1)
            add_cyl(bm, (cx_d, APSE_Y_FRONT - 0.20, z_dado_bot + 0.16), (cx_d, APSE_Y_FRONT - 0.20, z_dado_bot + (z_dado_top - z_dado_bot) * 0.56), 0.085, 0.080, 8, 7)
            add_cyl(bm, (cx_d, APSE_Y_FRONT - 0.20, z_dado_bot + (z_dado_top - z_dado_bot) * 0.54), (cx_d, APSE_Y_FRONT - 0.20, z_dado_bot + (z_dado_top - z_dado_bot) * 0.68), 0.085, 0.145, 8, 1)

    # Tall engaged intermediate compound wall-piers separating Center from Left & Right lancets (X = +/-5.90 m!)
    for sx in (-1.0, 1.0):
        px = sx * 5.90
        add_box(bm, (px, APSE_Y_FRONT + APSE_DEPTH * 0.5, APSE_TOP_Z * 0.5), (1.28, APSE_DEPTH + 0.06, APSE_TOP_Z), 0, 0.0)
        py = APSE_Y_FRONT - 0.36
        add_box(bm, (px, py, 0.98), (1.62, 1.32, 1.96), 1, 0.04)
        for ox, oy, rad in [(0.0, -0.36, 0.34), (-0.42, -0.10, 0.24), (0.42, -0.10, 0.24), (-0.62, 0.14, 0.17), (0.62, 0.14, 0.17)]:
            add_keeled_shaft(bm, px + ox, py + oy, 1.96, 17.80, rad, -math.pi * 0.5, mat_idx=7, n_courses=8)
            for az in (8.4, 13.8):
                add_cyl(bm, (px + ox, py + oy, az - 0.12), (px + ox, py + oy, az + 0.12), rad * 1.18, rad * 1.18, 8, 1)
        # Carved STONE capital w/ restrained antique-brass gilt tips!
        add_torus_ring(bm, (px, py - 0.10, 17.82), 0.72, 0.06, seg_maj=16, seg_min=6, mat_idx=2)
        add_cyl(bm, (px, py - 0.10, 17.84), (px, py - 0.10, 19.16), 0.68, 1.08, 8, 1)
        for k in range(6):
            a = math.pi + (k + 0.5) * (math.pi / 6.0)
            add_sculpted_stone_acanthus_leaf(bm, (px, py - 0.10), a, 17.86, 19.12, 0.64, 0.98, 0.26, 0.07, mat_stone=1, mat_tip_gold=2)
        add_box(bm, (px, py - 0.14, 19.42), (2.36, 1.70, 0.48), 1, 0.04)
        add_cyl(bm, (px, py - 0.16, 19.64), (px, py - 0.16, APSE_TOP_Z), 0.32, 0.32, 8, 1)
        add_box(bm, (sx * 15.55, APSE_Y_FRONT + APSE_DEPTH * 0.5, APSE_TOP_Z * 0.5), (1.18, APSE_DEPTH + 0.06, APSE_TOP_Z), 14, 0.025)

    # 2. COLOSSAL OPEN VAULTED DOUBLE SIDE AISLES (localized WEATHERED Wall B = mat 14!) & 3-ORDER POINTED ARCHES!
    aisle_h = 22.8
    for sx in (-1.0, 1.0):
        for ax_c, aw in [(sx * 20.10, 9.20), (sx * 29.40, 9.60)]:
            add_pointed_wall_with_arch_opening(
                bm, Vector((ax_c, APSE_Y_FRONT, 0.0)), Vector((1, 0, 0)), aw, aisle_h + 0.4, 1.32,
                open_hw=aw * 0.40, open_sill=0.0, open_h=18.2, curve=ARCH_GOTHIC, mat_wall=14, mat_trim=1
            )
            # 2-order moulded transverse ambulatory arch
            for exp_a, y_a, ra, rb in [(0.06, 0.24, 0.22, 0.26), (0.34, -0.14, 0.28, 0.34)]:
                ar_p = [(px, APSE_Y_FRONT + y_a, pz) for px, pz in arch_outline_xz(ax_c, aw * 0.40 + exp_a, 0.0, 18.2 + exp_a * 1.1, ARCH_GOTHIC, n_arch=14)]
                add_swept_rib(bm, ar_p[3:-3], ra, rb, 1)

        for wx_c, ww in [(sx * 19.60, 7.80), (sx * 27.40, 7.80), (sx * 34.80, 7.20)]:
            add_open_traceried_lancet(bm, Vector((wx_c, AMBUL_WALL_Y, 0.0)), Vector((1, 0, 0)), ww, aisle_h, 1.20, 14, 1)
            add_box(bm, (wx_c + sx * (ww * 0.5), AMBUL_WALL_Y + 0.65, aisle_h * 0.5), (0.98, 2.00, aisle_h), 1, 0.03)

        add_pointed_wall_with_arch_opening(
            bm, Vector((sx * 15.40, (APSE_Y_FRONT + AMBUL_WALL_Y) * 0.5, 0.0)),
            Vector((0, 1, 0)), AMBUL_WALL_Y - APSE_Y_FRONT, aisle_h + 0.4, 1.20,
            open_hw=3.9, open_sill=0.0, open_h=17.4, curve=ARCH_GOTHIC, mat_wall=14, mat_trim=1, invert_u=(sx < 0)
        )

        for bi in range(len(BAY_YS) - 1):
            ym = 0.5 * (BAY_YS[bi] + BAY_YS[bi + 1])
            blen = abs(BAY_YS[bi] - BAY_YS[bi + 1])
            add_open_traceried_lancet(
                bm, Vector((sx * AISLE_WALL_X, ym, 0.0)),
                Vector((0, -1 if sx > 0 else 1, 0)),
                width=blen, height=aisle_h, y_thick=1.22, mat_wall=14, mat_trim=1
            )
            add_box(bm, (sx * (AISLE_WALL_X + 0.72), BAY_YS[bi], aisle_h * 0.5), (1.90, 0.98, aisle_h), 1, 0.025)
            by = BAY_YS[bi]
            t_out = [(sx * (AISLE_MID_X + (4.8 + px)), by, pz) for px, pz in arch_outline_xz(0, 4.15, 14.2, 6.4, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, t_out[4:-4], 0.30, 0.38, 1)
            t_in = [(sx * (NAVE_PIER_X + (4.7 + px)), by, pz) for px, pz in arch_outline_xz(0, 4.10, 14.8, 6.8, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, t_in[4:-4], 0.34, 0.42, 1)

        # 3. 3-ORDER MOULDED LONGITUDINAL NAVE ARCADE POINTED ARCHES (X = +/-15.20 m!)
        for bi in range(len(BAY_YS) - 1):
            ym = 0.5 * (BAY_YS[bi] + BAY_YS[bi + 1])
            blen = abs(BAY_YS[bi] - BAY_YS[bi + 1])
            is_ruin_bay = (sx > 0 and bi == 1)
            arc_top = 24.4 if not is_ruin_bay else 23.0
            # Order 1 (outer hood-mould facing nave), Order 2 (main stepped voussoir), Order 3 (inner soffit rib)!
            for xo, hw_f, z_off, rx, ry in [
                (-sx * 0.42, 0.475, 0.34, 0.22, 0.26),
                ( 0.00,      0.450, 0.00, 0.46, 0.56),
                ( 0.00,      0.415,-0.32, 0.26, 0.34),
            ]:
                a_pts = [(sx * NAVE_PIER_X + xo, ym + px, pz)
                         for px, pz in arch_outline_xz(0.0, blen * hw_f, 17.2, (arc_top + z_off) - 17.2, ARCH_GOTHIC, n_arch=14)]
                add_swept_rib(bm, a_pts[4:-4], rx, ry, mat_idx=1)

            if not is_ruin_bay:
                add_pointed_wall_with_arch_opening(
                    bm, Vector((sx * (NAVE_PIER_X - 0.48), ym, 19.2)),
                    Vector((0, -1 if sx > 0 else 1, 0)),
                    blen + 0.16, 8.6, 1.06,
                    open_hw=blen * 0.40, open_sill=19.1, open_h=4.9, curve=ARCH_GOTHIC, mat_wall=0, mat_trim=1
                )
            else:
                for oy, oz, sw in [(-2.6, 24.8, 1.8), (2.7, 24.5, 1.7), (-1.7, 26.0, 1.3)]:
                    add_box(bm, (sx * NAVE_PIER_X, ym + oy, oz), (1.0, sw, 1.35), 14, 0.03)
            la_pts = [(sx * AISLE_MID_X, ym + px, pz) for px, pz in arch_outline_xz(0.0, blen * 0.45, 14.4, 6.2, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, la_pts[4:-4], 0.32, 0.40, mat_idx=1)

        # Slender secondary side-aisle compound colonnade piers (STONE capitals w/ subtle brass astragal!)
        for by in BAY_YS[:7]:
            ax = sx * AISLE_MID_X
            add_cyl(bm, (ax, by, 0.0), (ax, by, 1.44), 1.02, 0.88, 8, 1)
            add_cyl(bm, (ax, by, 1.44), (ax, by, 15.65), 0.48, 0.44, 8, 7)
            for k in range(4):
                ang = k * math.pi * 0.5
                add_keeled_shaft(bm, ax + math.cos(ang) * 0.46, by + math.sin(ang) * 0.46, 1.44, 15.65, 0.19, ang, mat_idx=7, n_courses=6)
            add_torus_ring(bm, (ax, by, 15.62), 0.52, 0.048, seg_maj=14, seg_min=6, mat_idx=2)
            add_cyl(bm, (ax, by, 15.64), (ax, by, 16.52), 0.50, 0.84, 8, 1)
            add_box(bm, (ax, by, 16.74), (1.88, 1.88, 0.40), 1, 0.035)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.material_index in (4, 5, 6) and f.normal.y > 0.0:
            f.normal_flip()
        elif abs(f.calc_center_median().y - APSE_Y_FRONT) < 0.12 and abs(f.normal.y) > 0.85 and f.normal.y > 0.0:
            f.normal_flip()

    apply_metric_box_uv(bm, TILE_METERS, skip_mats=(4, 5, 6))
    mesh = bpy.data.meshes.new("V6_ApseAndArches")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_ApseAndArches", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


# ==============================================================================
# 3. PROFILED RIBBED GOTHIC VAULT & DISTANT EXTERIOR SPIRES
# ==============================================================================
def build_v6_ribbed_vault(mats):
    bm = bmesh.new()

    def vault_z(xf: float, yf: float, z_spr=21.8, z_apex=35.2, z_trans=32.8) -> float:
        ax, ay = min(1.0, abs(xf)), min(1.0, abs(yf))
        zx = z_spr + (z_trans - z_spr) * (1.0 - ax ** 1.65)
        dome = (z_apex - z_trans) * (1.0 - ay * ay) * (1.0 - ax * ax * 0.85)
        groin = 0.62 * (1.0 - abs(ax - ay)) * (1.0 - max(ax, ay) * 0.4)
        return zx + dome + groin

    nx, ny = 10, 8
    hw = NAVE_PIER_X + 0.25
    for bi in range(len(BAY_YS) - 1):
        y0, y1 = BAY_YS[bi], BAY_YS[bi + 1]
        ym, hy = 0.5 * (y0 + y1), abs(y0 - y1) * 0.5
        grid = [[bm.verts.new(((-1.0 + 2.0 * ix / nx) * hw, ym + (-1.0 + 2.0 * iy / ny) * hy,
                               vault_z(-1.0 + 2.0 * ix / nx, -1.0 + 2.0 * iy / ny)))
                 for iy in range(ny + 1)] for ix in range(nx + 1)]
        for ix in range(nx):
            for iy in range(ny):
                if bi == 1 and ix >= nx - 2 and 2 <= iy <= 5:
                    continue
                f = bm.faces.new((grid[ix][iy], grid[ix][iy + 1], grid[ix + 1][iy + 1], grid[ix + 1][iy]))
                f.material_index = 0; f.smooth = True

        for ry_pos in ([y0, y1] if bi == len(BAY_YS) - 2 else [y0]):
            t_pts = [((-1.0 + 2.0 * k / 18.0) * hw, ry_pos, vault_z(-1.0 + 2.0 * k / 18.0, 1.0) - 0.28) for k in range(19)]
            add_swept_rib(bm, t_pts, 0.40, 0.54, 1)
        for sgn in (-1.0, 1.0):
            d_pts = [((-1.0 + 2.0 * k / 16.0) * hw, ym + sgn * (-1.0 + 2.0 * k / 16.0) * hy,
                      vault_z(-1.0 + 2.0 * k / 16.0, sgn * (-1.0 + 2.0 * k / 16.0)) - 0.24) for k in range(17)]
            add_swept_rib(bm, d_pts, 0.30, 0.42, 1)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                tc = [(sx * (1.0 - k / 10.0) * hw, ym + sy * (1.0 - 0.5 * k / 10.0) * hy,
                       vault_z(sx * (1.0 - k / 10.0), sy * (1.0 - 0.5 * k / 10.0)) - 0.22) for k in range(11)]
                add_swept_rib(bm, tc, 0.20, 0.28, 1)
        r_pts = [(0.0, ym + (-1.0 + 2.0 * k / 8.0) * hy, vault_z(0.0, -1.0 + 2.0 * k / 8.0) - 0.22) for k in range(9)]
        add_swept_rib(bm, r_pts, 0.24, 0.30, 1)
        # Carved STONE foliate boss with restrained antique-brass center rosette
        kz = vault_z(0.0, 0.0) - 0.34
        add_cyl(bm, (0.0, ym, kz - 0.24), (0.0, ym, kz + 0.18), 0.78, 0.48, 8, 1)
        add_box(bm, (0.0, ym, kz - 0.24), (0.72, 0.72, 0.20), 2, 0.025, (0, 0, math.pi * 0.25))

        for sx in (-1.0, 1.0):
            for xa, xb, zs, zt in [(NAVE_PIER_X, AISLE_MID_X, 19.8, 23.4), (AISLE_MID_X, AISLE_WALL_X, 19.2, 22.8)]:
                xm, ahw = sx * 0.5 * (xa + xb), 0.5 * (xb - xa)
                ag = [[bm.verts.new((xm + (-1.0 + 2.0 * ix / 4.0) * ahw, ym + (-1.0 + 2.0 * iy / 4.0) * hy,
                                     zs + (zt - zs) * (1.0 - 0.72 * (-1.0 + 2.0 * ix / 4.0) ** 2 - 0.28 * (-1.0 + 2.0 * iy / 4.0) ** 2)))
                       for iy in range(5)] for ix in range(5)]
                for ix in range(4):
                    for iy in range(4):
                        f = bm.faces.new((ag[ix][iy], ag[ix][iy + 1], ag[ix + 1][iy + 1], ag[ix + 1][iy]))
                        f.material_index = 14; f.smooth = True
                for sgn in (-1.0, 1.0):
                    sd = [(xm + (-1.0 + 2.0 * k / 8.0) * ahw, ym + sgn * (-1.0 + 2.0 * k / 8.0) * hy,
                           zs + (zt - zs) * (1.0 - (-1.0 + 2.0 * k / 8.0) ** 2) - 0.18) for k in range(9)]
                    add_swept_rib(bm, sd, 0.20, 0.26, 1)

    for sx in (-1.0, 1.0):
        add_box(bm, (sx * 25.0, 19.8, 23.0), (20.5, 12.2, 0.75), 14, 0.0)
        add_box(bm, (sx * (NAVE_PIER_X + 0.55), -12.5, 22.2), (1.35, 54.0, 2.2), 0, 0.0)
    add_box(bm, (0.0, APSE_Y_FRONT + 1.25, 30.8), (33.5, 2.45, 10.6), 0, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.calc_center_median().z > 19.0 and abs(f.normal.z) > 0.45 and f.normal.z > 0.0:
            f.normal_flip()
    apply_metric_box_uv(bm, TILE_METERS)
    mesh = bpy.data.meshes.new("V6_RibbedVault")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_RibbedVault", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_v6_distant_spires(mats):
    bm = bmesh.new()
    rng = random.Random(303)

    def add_spire(tx, ty, bz, w, bh, sh):
        add_box(bm, (tx, ty, bz + bh * 0.5), (w, w, bh), 18, 0.0)
        add_cyl(bm, (tx, ty, bz + bh), (tx, ty, bz + bh + sh), w * 0.56, 0.07, 8, 18)
        add_cyl(bm, (tx, ty, bz + bh + sh - 0.1), (tx, ty, bz + bh + sh + 2.2), 0.10, 0.03, 4, 18)
        for ox in (-0.48, 0.48):
            for oy in (-0.48, 0.48):
                px, py = tx + ox * w, ty + oy * w
                add_box(bm, (px, py, bz + bh + 1.4), (w * 0.24, w * 0.24, 2.8), 18, 0.0)
                add_cyl(bm, (px, py, bz + bh + 2.8), (px, py, bz + bh + 2.8 + sh * 0.42), w * 0.16, 0.04, 6, 18)

    for sx in (-1.0, 1.0):
        for tx, ty, bz, w, bh, sh in [
            (sx * 19.2, 33.5, -1.0, 2.6,  9.4, 11.2), (sx * 23.8, 39.0, -1.0, 3.6, 11.8, 15.0),
            (sx * 28.6, 34.5, -1.0, 2.9, 10.2, 12.6), (sx * 33.8, 41.5, -1.0, 4.1, 13.0, 16.5),
            (sx * 39.2, 32.0, -1.0, 3.1, 10.8, 13.0), (sx * 43.0, 14.0, -1.0, 3.4, 11.5, 13.8),
            (sx * 46.5,  2.5, -1.0, 4.2, 13.2, 16.0), (sx * 42.5, -9.5, -1.0, 3.0, 10.4, 12.2),
            (sx * 45.0, -21.0,-1.0, 3.8, 12.0, 14.4),
        ]:
            j = rng.uniform(-0.8, 0.9)
            add_spire(tx, ty, bz, w, bh + j, sh + j * 0.7)
        for by in BAY_YS[:5]:
            bx_out = sx * (AISLE_WALL_X + 5.8)
            add_box(bm, (bx_out, by, 7.8), (1.8, 1.3, 15.6), 18, 0.0)
            add_cyl(bm, (bx_out, by, 15.6), (bx_out, by, 21.0), 1.05, 0.08, 6, 18)
            fl_p = [(sx * (AISLE_WALL_X + 0.5 + 5.3 * (k / 6.0)), by, 18.2 - 5.2 * ((k / 6.0) ** 1.3)) for k in range(7)]
            add_swept_rib(bm, fl_p, 0.45, 0.65, 18)
        add_box(bm, (sx * 29.0, 37.5, 3.0), (28.0, 2.0, 8.2), 18, 0.0)
        add_box(bm, (sx * 44.5, -2.0, 2.8), (2.2, 54.0, 7.8), 18, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, TILE_METERS * 2.0)
    mesh = bpy.data.meshes.new("V6_DistantSpires")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_DistantSpires", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


# ==============================================================================
# 4. ZONED 6-SURFACE ARCHITECTURAL FLOOR & STEPPED DAIS (ZERO MONOTONE TILING!)
# ==============================================================================
def build_v6_floor_and_dais(mats):
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    # Zone 1: Base Side-Aisle & Outer Sanctuary Floor (Mat_Floor_Slate = 9, Floor C v2!)
    add_box(bm, (0.0, -6.0, -0.32), (88.0, 76.0, 0.64), mat_idx=9, bevel_w=0.0)

    # Zone 2: Ceremonial Processional Nave Runner & Flanking Borders (Mat_Floor_Ceremonial = 8, Floor B v2!)
    #   Runs from far foreground (Blender Y = -36 -> -15.8) AND flanks the combat plaza (|X| in 10.6..14.6)
    #   PLUS rear sanctuary choir (Blender Y = 6.2..14.2)!
    def add_floor_slab(cx, cy, w, d, z_top, mat_i, thick=0.06):
        add_box(bm, (cx, cy, z_top - thick * 0.5), (w, d, thick), mat_idx=mat_i, bevel_w=0.008)

    # Foreground approach & flanking ceremonial quatrefoil corridors
    add_floor_slab(0.0, -24.5, 29.2, 18.0, 0.004, 8)
    for sx in (-1.0, 1.0):
        # Ceremonial quatrefoil side nave bays flanking the combat arena (X = +/-10.6 .. +/-14.6!)
        add_floor_slab(sx * 12.6, -8.8, 4.0, 14.4, 0.006, 8)
        # Dark iron-slate framing stone border strips separating ceremonial nave from combat plaza & side aisles
        add_floor_slab(sx * 10.35, -8.8, 0.56, 14.4, 0.010, 9)
        add_floor_slab(sx * 14.85, -8.8, 0.56, 15.0, 0.010, 9)

    # Zone 3: Calm, Readable Central Combat Plaza (Mat_Floor_Combat = 10, X: -10.1..+10.1, Blender Y: -15.6..-1.8 -> Godot Z: +1.8..+15.6!)
    add_floor_slab(0.0, -8.70, 20.2, 14.0, 0.005, 10)
    # Transverse dark iron-slate framing bands closing front & back of combat court
    add_floor_slab(0.0, -15.55, 29.6, 0.62, 0.010, 9)
    add_floor_slab(0.0, -2.05,  21.4, 0.56, 0.010, 9)

    # Zone 4: Monumental 8.8 m x 8.8 m Carved Stone Sun-Eye Medallion Centerpiece (Mat_Floor_Medallion = 11!)
    #   Embedded flush in the heart of the combat arena (X=0, Blender Y=-8.80 -> Godot Z=+8.80!)
    med_y = -8.80
    med_hw = 4.40
    mz = 0.014
    v_med = [
        bm.verts.new((-med_hw, med_y - med_hw, mz)),
        bm.verts.new(( med_hw, med_y - med_hw, mz)),
        bm.verts.new(( med_hw, med_y + med_hw, mz)),
        bm.verts.new((-med_hw, med_y + med_hw, mz)),
    ]
    f_med = bm.faces.new(v_med)
    f_med.material_index = 11
    for lp, uvc in zip(f_med.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        lp[uv_lay].uv = uvc
    # Subtle dark bevelled slate border curb framing the medallion flush into the combat plaza
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * (med_hw + 0.14), med_y, 0.008), (0.28, med_hw * 2.0 + 0.56, 0.016), 9, 0.004)
        add_box(bm, (0.0, med_y + sx * (med_hw + 0.14), 0.008), (med_hw * 2.0, 0.28, 0.016), 9, 0.004)

    # Zone 5: Monumental 5-Step Sanctuary Dais with SEPARATE Overhanging Bevelled Treads (12) & Recessed Risers (13)
    #         + Ceremonial Floor B v2 Upper Altar Platform (8)!
    dais_y_back = 6.20
    steps = [
        (23.40, -1.80, 0.20, 0.20),
        (21.40, -1.16, 0.40, 0.20),
        (19.40, -0.52, 0.60, 0.20),
        (17.40,  0.12, 0.80, 0.20),
        (15.40,  0.76, 1.00, 0.20),
    ]
    for si, (w, yf, zt, sh) in enumerate(steps):
        depth = dais_y_back - yf
        # Recessed riser structural core (Mat_Step_Riser = 13)
        add_box(bm, (0.0, 0.5 * (dais_y_back + yf) + 0.03, zt - sh * 0.5 - 0.02), (w - 0.06, depth - 0.04, sh - 0.04), mat_idx=13, bevel_w=0.012)
        # Overhanging bevelled stone tread nosing cap (Mat_Step_Tread = 12, +0.05 m proud nosing!)
        if si < len(steps) - 1:
            add_box(bm, (0.0, 0.5 * (dais_y_back + yf), zt - 0.025), (w + 0.04, depth + 0.05, 0.052), mat_idx=12, bevel_w=0.016)
        else:
            # Top dais outer border curb (tread stone) + recessed Ceremonial Floor B v2 sanctuary deck!
            add_box(bm, (0.0, 0.5 * (dais_y_back + yf), zt - 0.03), (w + 0.04, depth + 0.05, 0.06), mat_idx=12, bevel_w=0.018)
            add_box(bm, (0.0, 0.5 * (dais_y_back + yf) + 0.15, zt - 0.018), (w - 0.72, depth - 0.68, 0.048), mat_idx=8, bevel_w=0.008)

    # Rear Choir Ceremonial Floor B v2 connecting dais back to apse blind-arcade dado (Blender Y = 6.2..14.2 m)
    add_box(bm, (0.0, 10.20, 0.16), (25.6, 8.20, 0.32), mat_idx=8, bevel_w=0.02)

    # Zone 6: Weathered Foreground Corner Parapet Curbs ONLY at far left/right (wide open 14.6 m center sightline!)
    curb_y = -16.0
    rng = random.Random(77)
    for sx in (-1.0, 1.0):
        blocks = [
            (7.6, 1.25, 0.28), (8.9, 1.38, 0.44), (10.35, 1.45, 0.56),
            (11.85, 1.50, 0.66), (13.4, 1.55, 0.62), (15.0, 1.60, 0.54), (16.6, 1.55, 0.46),
        ]
        for bx, bw, bh in blocks:
            add_box(
                bm,
                (sx * bx, curb_y + rng.uniform(-0.08, 0.08), bh * 0.5),
                (bw, 1.18, bh), 1, 0.032,
                (rng.uniform(-0.018, 0.018), rng.uniform(-0.022, 0.022), rng.uniform(-0.035, 0.035))
            )
        add_box(bm, (sx * 6.75, curb_y + 0.22, 0.11), (0.72, 0.56, 0.22), 1, 0.022, (0.03, -0.04, sx * 0.22))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, TILE_METERS, skip_mats=(11,))
    mesh = bpy.data.meshes.new("V6_FloorAndDais")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_FloorAndDais", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


# ==============================================================================
# 5. DEDICATED HERO GOTHIC ALTAR (MATCHES ARMILLARY SPHERE CRAFTSMANSHIP!)
# ==============================================================================
def build_v6_hero_altar(mats):
    """Independent Hero Asset (placed at Godot (0, 1.00, -2.20), top relic predella at local Z = 1.95 m!)."""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    alt_w, alt_d = 6.50, 2.02

    # 1. Three-tier stepped bevelled Gothic plinth base (Z = 0.00 -> 0.44 m)
    add_box(bm, (0.0, 0.0, 0.10), (alt_w + 0.62, alt_d + 0.52, 0.20), 1, 0.032)
    add_box(bm, (0.0, 0.0, 0.27), (alt_w + 0.36, alt_d + 0.30, 0.14), 1, 0.024)
    add_box(bm, (0.0, 0.0, 0.39), (alt_w + 0.18, alt_d + 0.16, 0.10), 1, 0.018)

    # 2. Recessed core altar chest (Z = 0.44 -> 1.56 m, recessed by 0.22 m behind front arcade colonnettes!)
    add_box(bm, (0.0, 0.06, 1.00), (alt_w - 0.36, alt_d - 0.38, 1.12), 14, 0.018)

    # 3. Four heavy corner Gothic buttress pilasters with stepped gablets & carved crocketed pinnacles!
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (alt_w * 0.5 - 0.12), sy * (alt_d * 0.5 - 0.10)
            add_box(bm, (px, py, 1.00), (0.42, 0.38, 1.18), 1, 0.026)
            # Projecting outer buttress offset face
            add_box(bm, (px + sx * 0.08, py + sy * 0.08, 0.88), (0.28, 0.26, 0.90), 1, 0.022)
            # Stepped capital band (stone + subtle antique-brass fillet)
            add_box(bm, (px, py, 1.54), (0.48, 0.44, 0.10), 1, 0.016)
            add_box(bm, (px, py, 1.61), (0.46, 0.42, 0.04), 2, 0.008)

    # 4. Seven deeply recessed pointed Gothic blind-arcade bays across the front face!
    fy = -alt_d * 0.5 + 0.08
    bay_xs = [-2.52, -1.72, -0.92, 0.92, 1.72, 2.52]
    for bx in bay_xs:
        # Deep outer pointed stone arch + inner trefoil cusp moulding!
        ap = [(bx + px, fy - 0.09, pz) for px, pz in arch_outline_xz(0.0, 0.34, 0.46, 1.04, ARCH_GOTHIC, n_arch=10)]
        add_swept_rib(bm, ap[2:-2], 0.060, 0.075, 1)
        ap_in = [(bx + px, fy - 0.04, pz) for px, pz in arch_outline_xz(0.0, 0.25, 0.46, 0.92, ARCH_GOTHIC, n_arch=8)]
        add_swept_rib(bm, ap_in[2:-2], 0.032, 0.042, 1)
        # Carved miniature stone quatrefoil in niche head
        add_torus_ring(bm, (bx, fy - 0.03, 1.24), 0.11, 0.022, (math.pi * 0.5, 0, 0), 12, 5, mat_idx=1)

    # Free-standing slender Gothic colonnettes framing each blind-arcade bay!
    for cx in [-2.92, -2.12, -1.32, -0.56, 0.56, 1.32, 2.12, 2.92]:
        add_cyl(bm, (cx, fy - 0.10, 0.42), (cx, fy - 0.10, 0.54), 0.082, 0.060, 8, 1)
        add_cyl(bm, (cx, fy - 0.10, 0.52), (cx, fy - 0.10, 1.40), 0.052, 0.048, 8, 7)
        add_torus_ring(bm, (cx, fy - 0.10, 1.40), 0.056, 0.018, seg_maj=10, seg_min=5, mat_idx=2)
        add_cyl(bm, (cx, fy - 0.10, 1.41), (cx, fy - 0.10, 1.54), 0.054, 0.092, 8, 1)

    # 5. Central Hero Sculpted Stone & Oxidized-Brass Sun-Eye Relief Medallion!
    mz, my = 1.00, fy - 0.12
    # Carved stone recessed octagonal medallion surround
    add_cyl(bm, (0.0, my + 0.12, mz), (0.0, my - 0.01, mz), 0.58, 0.54, 8, 1)
    add_torus_ring(bm, (0.0, my - 0.02, mz), 0.48, 0.055, (math.pi * 0.5, 0, 0), 24, 6, mat_idx=2)
    add_torus_ring(bm, (0.0, my - 0.035, mz), 0.28, 0.032, (math.pi * 0.5, 0, 0), 18, 6, mat_idx=2)
    for k in range(12):
        a = k * (2.0 * math.pi / 12.0)
        ro = 0.56 if (k % 2 == 0) else 0.42
        add_cyl(bm, (0.0, my - 0.03, mz), (math.cos(a) * ro, my - 0.03, mz + math.sin(a) * ro), 0.028, 0.008, 6, 2)
    # Almond Sun-Eye stone-and-brass lids + deep abyssal pupil!
    add_torus_ring(bm, (0.0, my - 0.045, mz), 0.17, 0.024, (math.pi * 0.5, 0, 0), 16, 6, mat_idx=2, flat_band=0.72)
    add_cyl(bm, (0.0, my + 0.01, mz), (0.0, my - 0.072, mz), 0.11, 0.085, 12, 16)

    # 6. Heavy Cantilevered Moulded Limestone Mensa Slab + Cornice Drip-Moulding + Relic Predella!
    add_box(bm, (0.0, 0.0, 1.62), (alt_w + 0.24, alt_d + 0.22, 0.10), 1, 0.02)
    add_box(bm, (0.0, 0.0, 1.69), (alt_w + 0.40, alt_d + 0.36, 0.06), 2, 0.012)  # restrained antique brass cornice fillet
    add_box(bm, (0.0, 0.0, 1.80), (alt_w + 0.72, alt_d + 0.58, 0.18), 1, 0.032)  # thick overhanging mensa table slab (top Z=1.89)
    # Stepped carved stone relic predella plinth supporting the Armillary Sphere (top Z = 1.97 m!)
    add_box(bm, (0.0, 0.12, 1.93), (3.92, 1.18, 0.08), 1, 0.018)

    # 7. Sculpted 3D Gravity-Pleated Deep-Purple Embroidered Liturgical Altar Runners!
    for sx in (-1.0, 1.0):
        rx, rw = sx * 1.92, 0.42
        y_drape = -alt_d * 0.5 - 0.31
        z_t, z_b = 1.90, 0.32
        nu, nv = 6, 8
        cg = [[(bm.verts.new((rx + (iu / nu - 0.5) * 2.0 * rw,
                              y_drape - math.sin((iu / nu) * math.pi * 3.0) * 0.036 * math.sin((iv / nv) * math.pi),
                              z_t - (iv / nv) * (z_t - z_b))), iu / nu, 1.0 - iv / nv)
               for iu in range(nu + 1)] for iv in range(nv + 1)]
        for iv in range(nv):
            for iu in range(nu):
                (v00, u00, w00), (v10, u10, w10) = cg[iv][iu], cg[iv][iu + 1]
                (v11, u11, w11), (v01, u01, w01) = cg[iv + 1][iu + 1], cg[iv + 1][iu]
                f = bm.faces.new((v01, v11, v10, v00))
                f.material_index = 15; f.smooth = True
                for lp, uu, ww in zip(f.loops, [u01, u11, u10, u00], [w01, w11, w10, w00]):
                    lp[uv_lay].uv = (uu, ww)
        # Top runner drape across mensa slab + antique brass bottom fringe bar
        add_box(bm, (rx, 0.0, z_t - 0.004), (rw * 2.0, alt_d + 0.62, 0.025), 15, 0.0)
        add_box(bm, (rx, y_drape - 0.01, z_b - 0.025), (rw * 2.02, 0.035, 0.055), 2, 0.006)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.material_index == 15 and abs(f.normal.y) > 0.7 and f.normal.y > 0.0:
            f.normal_flip()
    apply_metric_box_uv(bm, TILE_METERS, skip_mats=(15,))
    mesh = bpy.data.meshes.new("V6_HeroAltar")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_HeroAltar", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


# ==============================================================================
# 6. SPLIT ANIMATABLE HERO ASTRAL ARMILLARY SPHERE (EXACT LOCAL ROTATION PIVOTS!)
# ==============================================================================
def build_v6_armillary_animated(mats):
    """Exports 4 named child objects inside v6_armillary_animated.glb so rings counter-rotate cleanly in Godot!"""
    orb_z = 2.74
    TW = 512.0 / 96.0
    V_ZODIAC = (1.0 - 94.0 / 512.0, 1.0 - 2.0 / 512.0)
    V_DEG    = (1.0 - 174.0 / 512.0, 1.0 - 98.0 / 512.0)
    V_SCROLL = (1.0 - 254.0 / 512.0, 1.0 - 178.0 / 512.0)
    V_RIVET  = (1.0 - 334.0 / 512.0, 1.0 - 258.0 / 512.0)

    def make_ring_mesh(bm, uv, center: Vector, rot_deg, radius, segs, r_half, w_half, v_face, v_edge):
        rmat = Euler((math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])), "XYZ").to_matrix()
        prof = [
            (-r_half, -w_half * 0.85), (-r_half * 0.82, -w_half), ( r_half * 0.82, -w_half),
            ( r_half + 0.02, -w_half * 0.80), ( r_half, -w_half * 0.65), ( r_half,  w_half * 0.65),
            ( r_half + 0.02,  w_half * 0.80), ( r_half * 0.82,  w_half), (-r_half * 0.82,  w_half),
            (-r_half,  w_half * 0.85),
        ]
        vb = [v_edge, v_face, v_edge, v_edge, v_face, v_edge, v_edge, v_face, v_edge, v_face]
        rings = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            rd = Vector((math.cos(ang), math.sin(ang), 0.0))
            rings.append([bm.verts.new(center + rmat @ (rd * (radius + dr) + Vector((0, 0, dw)))) for dr, dw in prof])
        u_tot = max(1.0, round((2.0 * math.pi * radius) / TW))
        for i in range(segs):
            ni = (i + 1) % segs
            u0, u1 = (i / segs) * u_tot, ((i + 1) / segs) * u_tot
            for j in range(len(prof)):
                nj = (j + 1) % len(prof)
                v0, v1 = vb[j]
                f = bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
                f.material_index = 19; f.smooth = False
                for lp, uvc in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                    lp[uv].uv = uvc

    # Part A: Static Pedestal & Cradle Yoke (origin at 0,0,0!)
    bm_ped = bmesh.new()
    add_cyl(bm_ped, (0, 0, 0.00), (0, 0, 0.22), 1.02, 0.92, 8, 19)
    add_cyl(bm_ped, (0, 0, 0.22), (0, 0, 0.42), 0.88, 0.64, 8, 19)
    add_cyl(bm_ped, (0, 0, 0.42), (0, 0, 0.94), 0.56, 0.46, 8, 19)
    add_torus_ring(bm_ped, (0, 0, 0.72), 0.54, 0.08, seg_maj=16, seg_min=6, mat_idx=19)
    for k in range(4):
        a = k * math.pi * 0.5 + math.pi * 0.25
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in [(1.02, 0.08), (0.78, 0.36), (0.44, 0.74), (0.28, 1.00)]]
        add_swept_rib(bm_ped, pts, 0.07, 0.07, 19)
    yoke = [(math.cos(a) * 1.84, 0.0, orb_z + math.sin(a) * 1.84) for a in [math.radians(-155 + k * 13.0) for k in range(11)]]
    add_swept_rib(bm_ped, yoke, 0.085, 0.105, 19)
    add_cyl(bm_ped, (0, 0, 0.90), (0, 0, orb_z - 1.80), 0.22, 0.16, 10, 19)
    # Fixed Sun-Eye Crown Finial at very top
    add_cyl(bm_ped, (0, 0, orb_z + 1.72), (0, 0, orb_z + 2.48), 0.055, 0.012, 8, 19)
    add_box(bm_ped, (0, 0, orb_z + 2.02), (0.42, 0.06, 0.08), 19, 0.01)
    bmesh.ops.recalc_face_normals(bm_ped, faces=bm_ped.faces)
    apply_metric_box_uv(bm_ped, 2.2)
    m_ped = bpy.data.meshes.new("Armillary_Pedestal")
    bm_ped.to_mesh(m_ped); bm_ped.free()
    o_ped = bpy.data.objects.new("Armillary_Pedestal", m_ped)
    bpy.context.collection.objects.link(o_ped); attach_mats(o_ped, mats)

    # Part B: Outer Meridian & Zodiac Cage (local pivot AT (0,0,orb_z)!)
    bm_out = bmesh.new()
    uv_o = bm_out.loops.layers.uv.new("UVMap")
    make_ring_mesh(bm_out, uv_o, Vector((0, 0, 0)), (90.0, 0.0, 0.0), 1.68, 56, 0.086, 0.095, V_DEG, V_RIVET)
    make_ring_mesh(bm_out, uv_o, Vector((0, 0, 0)), (23.5, 16.0, 0.0), 1.54, 56, 0.072, 0.165, V_ZODIAC, V_RIVET)
    make_ring_mesh(bm_out, uv_o, Vector((0, 0, 0)), (4.0, 0.0, 0.0), 1.62, 56, 0.055, 0.078, V_SCROLL, V_RIVET)
    # Ornamental compass pointer spikes around outer meridian
    for k in range(16):
        th = k * (2.0 * math.pi / 16.0)
        d = Vector((math.cos(th), 0.0, math.sin(th)))
        add_cyl(bm_out, d * 1.74, d * (1.96 if k % 4 == 0 else 1.86), 0.036, 0.008, 6, 19)
    bmesh.ops.recalc_face_normals(bm_out, faces=bm_out.faces)
    m_out = bpy.data.meshes.new("Armillary_OuterRing")
    bm_out.to_mesh(m_out); bm_out.free()
    o_out = bpy.data.objects.new("Armillary_OuterRing", m_out)
    o_out.location = (0.0, 0.0, orb_z)
    bpy.context.collection.objects.link(o_out); attach_mats(o_out, mats)

    # Part C: Inner Counter-Rotating Colure Rings (local pivot AT (0,0,orb_z)!)
    bm_in = bmesh.new()
    uv_i = bm_in.loops.layers.uv.new("UVMap")
    make_ring_mesh(bm_in, uv_i, Vector((0, 0, 0)), (90.0, 48.0, -24.0), 1.28, 48, 0.055, 0.075, V_DEG, V_RIVET)
    make_ring_mesh(bm_in, uv_i, Vector((0, 0, 0)), (-34.0, -28.0, 22.0), 1.12, 48, 0.048, 0.068, V_SCROLL, V_RIVET)
    ax = Vector((0.20, 0.08, 0.97)).normalized()
    add_cyl(bm_in, -ax * 1.48, ax * 1.56, 0.032, 0.014, 8, 19)
    bmesh.ops.recalc_face_normals(bm_in, faces=bm_in.faces)
    m_in = bpy.data.meshes.new("Armillary_InnerRing")
    bm_in.to_mesh(m_in); bm_in.free()
    o_in = bpy.data.objects.new("Armillary_InnerRing", m_in)
    o_in.location = (0.0, 0.0, orb_z)
    bpy.context.collection.objects.link(o_in); attach_mats(o_in, mats)

    # Part D: Central Abyssal Starfield Crystal Orb (local pivot AT (0,0,orb_z)!)
    bm_orb = bmesh.new()
    ret = bmesh.ops.create_uvsphere(bm_orb, u_segments=28, v_segments=18, radius=0.72)
    for f in bm_orb.faces:
        f.material_index = 16; f.smooth = True
    add_torus_ring(bm_orb, (0, 0, 0), 0.735, 0.022, (0.28, 0.20, 0.0), 32, 6, mat_idx=19, smooth=True)
    add_torus_ring(bm_orb, (0, 0, 0), 0.735, 0.018, (math.pi * 0.5, 0.25, 0.0), 32, 6, mat_idx=19, smooth=True)
    bmesh.ops.recalc_face_normals(bm_orb, faces=bm_orb.faces)
    apply_metric_box_uv(bm_orb, 1.4)
    m_orb = bpy.data.meshes.new("Armillary_StarOrb")
    bm_orb.to_mesh(m_orb); bm_orb.free()
    o_orb = bpy.data.objects.new("Armillary_StarOrb", m_orb)
    o_orb.location = (0.0, 0.0, orb_z)
    bpy.context.collection.objects.link(o_orb); attach_mats(o_orb, mats)

    return [o_ped, o_out, o_in, o_orb]


# ==============================================================================
# 7. PURPOSEFUL ECCLESIASTICAL STORYTELLING PROPS (SECTION 7!)
# ==============================================================================
def build_v6_prop_candelabra(mats):
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.18), 0.38, 0.18, 8, 2)
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0)
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in [(0.56, 0.02), (0.38, 0.20), (0.14, 0.40)]]
        add_swept_rib(bm, pts, 0.042, 0.042, 3)
    add_cyl(bm, (0, 0, 0.14), (0, 0, 2.40), 0.068, 0.042, 10, 3)
    for kz, kr in [(0.44, 0.12), (1.18, 0.105), (1.88, 0.115), (2.28, 0.13)]:
        add_torus_ring(bm, (0, 0, kz), kr * 0.72, kr * 0.44, seg_maj=14, seg_min=6, mat_idx=2)
    for ax, az, ch in [(0.0, 2.54, 0.48), (-0.36, 2.42, 0.37), (0.36, 2.42, 0.35), (-0.68, 2.28, 0.32), (0.68, 2.28, 0.30)]:
        if abs(ax) > 0.01:
            add_swept_rib(bm, [(0, 0, 2.02), (ax * 0.48, 0, 1.92), (ax * 0.88, 0, az - 0.16), (ax, 0, az)], 0.028, 0.028, 2)
        else:
            add_cyl(bm, (0, 0, 2.38), (0, 0, az), 0.045, 0.036, 8, 2)
        add_cyl(bm, (ax, 0, az - 0.04), (ax, 0, az + 0.045), 0.045, 0.135, 10, 2)
        add_cyl(bm, (ax, 0, az + 0.03), (ax, 0, az + 0.03 + ch), 0.045, 0.036, 8, 17)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.0)
    mesh = bpy.data.meshes.new("V6_PropCandelabra")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_PropCandelabra", mesh)
    bpy.context.collection.objects.link(obj); attach_mats(obj, mats)
    return obj


def build_v6_prop_censer(mats):
    """Standing Gothic pierced antique-brass incense censer / brazier (香炉) on tripod iron stand!"""
    bm = bmesh.new()
    # Wrought-iron tripod stand with Gothic scrolls
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.14), 0.34, 0.22, 6, 3)
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0)
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in [(0.44, 0.02), (0.34, 0.40), (0.28, 0.96), (0.32, 1.24)]]
        add_swept_rib(bm, pts, 0.028, 0.028, 3)
    add_torus_ring(bm, (0, 0, 0.92), 0.30, 0.032, seg_maj=16, seg_min=6, mat_idx=2)
    # Ornate pierced brass censer bowl + glowing incense coal bed + pointed gothic spire lid!
    add_cyl(bm, (0, 0, 0.84), (0, 0, 1.02), 0.16, 0.34, 12, 2)
    add_cyl(bm, (0, 0, 1.02), (0, 0, 1.14), 0.35, 0.32, 12, 2)
    add_cyl(bm, (0, 0, 1.08), (0, 0, 1.15), 0.26, 0.24, 10, 22)  # warm glowing incense ember bed
    # 6 miniature brass gothic finial ribs supporting pierced spire crown
    for k in range(6):
        a = k * (math.pi / 3.0)
        pts = [(math.cos(a) * 0.31, math.sin(a) * 0.31, 1.14),
               (math.cos(a) * 0.22, math.sin(a) * 0.22, 1.44),
               (math.cos(a) * 0.05, math.sin(a) * 0.05, 1.72)]
        add_swept_rib(bm, pts, 0.022, 0.022, 2)
    add_cyl(bm, (0, 0, 1.66), (0, 0, 1.92), 0.048, 0.010, 6, 2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.2)
    mesh = bpy.data.meshes.new("V6_PropCenser")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_PropCenser", mesh)
    bpy.context.collection.objects.link(obj); attach_mats(obj, mats)
    return obj


def build_v6_prop_lectern_tomes(mats):
    """Carved Gothic oak & stone scripture lectern (祈祷经架) + open illuminated tome + stacked abandoned scriptures!"""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()
    # Stepped octagonal carved stone base + turned dark oak Gothic stem
    add_cyl(bm, (0, 0, 0.00), (0, 0, 0.16), 0.44, 0.38, 8, 1)
    add_cyl(bm, (0, 0, 0.16), (0, 0, 0.32), 0.34, 0.24, 8, 20)
    add_cyl(bm, (0, 0, 0.32), (0, 0, 1.22), 0.13, 0.11, 8, 20)
    add_torus_ring(bm, (0, 0, 0.78), 0.15, 0.04, seg_maj=12, seg_min=6, mat_idx=2)
    # Angled oak scripture desk with brass lip
    tilt = math.radians(26.0)
    add_box(bm, (0.0, 0.0, 1.32), (0.86, 0.62, 0.07), 20, 0.012, (tilt, 0, 0))
    add_box(bm, (0.0, -0.27, 1.21), (0.88, 0.05, 0.09), 2, 0.008, (tilt, 0, 0))
    # Open illuminated leather-bound scripture on lectern!
    add_box(bm, (0.0, 0.02, 1.36), (0.68, 0.48, 0.05), 15, 0.006, (tilt, 0, 0))  # deep purple leather cover
    # Crisp UV-mapped open double-page vellum quad
    rot_m = Euler((tilt, 0, 0), "XYZ").to_matrix()
    p_c = Vector((0.0, 0.02, 1.395))
    vs = [bm.verts.new(p_c + rot_m @ Vector((sx * 0.31, sy * 0.21, 0.0))) for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    fp = bm.faces.new(vs); fp.material_index = 21
    for lp, uvc in zip(fp.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_lay].uv = uvc
    # 3 stacked abandoned thick leather scripture tomes resting at base!
    for bx, by, bz, rz, bw, bd, bh, cm in [
        ( 0.42, -0.20, 0.045,  0.25, 0.36, 0.26, 0.09, 15),
        ( 0.44, -0.18, 0.130, -0.18, 0.32, 0.24, 0.08, 20),
        (-0.46,  0.16, 0.040,  0.62, 0.34, 0.25, 0.08, 15),
    ]:
        add_box(bm, (bx, by, bz), (bw, bd, bh), cm, 0.008, (0, 0, rz))
        add_box(bm, (bx, by, bz), (bw - 0.03, bd - 0.03, bh - 0.025), 21, 0.0, (0, 0, rz))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.5, skip_mats=(21,))
    mesh = bpy.data.meshes.new("V6_PropLecternTomes")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_PropLecternTomes", mesh)
    bpy.context.collection.objects.link(obj); attach_mats(obj, mats)
    return obj


def build_v6_prop_prie_dieu(mats):
    """Weathered Gothic dark-oak & stone prie-dieu prayer kneeler bench (祈祷台) for side-aisle margin."""
    bm = bmesh.new()
    w = 1.65
    # Kneeling cushioned step plank
    add_box(bm, (0.0, -0.28, 0.14), (w, 0.48, 0.10), 20, 0.015)
    add_box(bm, (0.0, -0.28, 0.20), (w - 0.14, 0.34, 0.05), 15, 0.01)  # worn purple velvet kneel pad
    # Carved gothic side cheek panels + vertical front wainscoting + sloped armrest shelf
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * (w * 0.5 - 0.06), 0.08, 0.54), (0.10, 0.72, 1.08), 20, 0.016)
        add_box(bm, (sx * (w * 0.5 - 0.06), 0.08, 0.06), (0.16, 0.88, 0.12), 1, 0.015)
    add_box(bm, (0.0, 0.28, 0.52), (w - 0.16, 0.08, 0.96), 20, 0.012)
    add_box(bm, (0.0, 0.22, 1.04), (w + 0.10, 0.44, 0.07), 20, 0.014, (math.radians(14.0), 0, 0))
    # Subtle antique-brass corner rosettes
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * (w * 0.5 + 0.01), 0.24, 0.82), (0.04, 0.12, 0.12), 2, 0.008, (math.pi * 0.25, 0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.6)
    mesh = bpy.data.meshes.new("V6_PropPrieDieu")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_PropPrieDieu", mesh)
    bpy.context.collection.objects.link(obj); attach_mats(obj, mats)
    return obj


def build_v6_prop_candle_cluster(mats):
    """Organic cluster of 7 varied melted & extinguished pillar wax candles on a stone/wax drip tray."""
    bm = bmesh.new()
    # Pooled melted wax base puddle
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.03), 0.34, 0.28, 10, 17)
    candles = [
        ( 0.00,  0.00, 0.062, 0.42),
        (-0.14,  0.06, 0.054, 0.29),
        ( 0.15,  0.04, 0.056, 0.34),
        (-0.08, -0.13, 0.048, 0.19),
        ( 0.11, -0.12, 0.050, 0.24),
        (-0.22, -0.05, 0.044, 0.13),  # melted stub (extinguished!)
        ( 0.23, -0.04, 0.042, 0.11),  # melted stub (extinguished!)
    ]
    for cx, cy, cr, ch in candles:
        add_cyl(bm, (cx, cy, 0.02), (cx, cy, 0.02 + ch), cr, cr * 0.86, 8, 17)
        # Charred iron/black wick tip
        add_cyl(bm, (cx, cy, 0.02 + ch), (cx, cy, 0.02 + ch + 0.04), 0.008, 0.005, 4, 3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.0)
    mesh = bpy.data.meshes.new("V6_PropCandleCluster")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_PropCandleCluster", mesh)
    bpy.context.collection.objects.link(obj); attach_mats(obj, mats)
    return obj


def build_v6_prop_broken_relief(mats):
    """Weathered chipped Sun-Eye stone relief stele & fallen Gothic finial fragment (破损宗教浮雕)."""
    bm = bmesh.new()
    # Leaning fractured Gothic stone relief slab with diagonal break
    add_box(bm, (0.0, 0.0, 0.62), (1.12, 0.26, 1.24), 14, 0.032, (math.radians(-10.0), math.radians(4.0), 0.0))
    # Carved Sun-Eye relief medallion half-preserved on front of slab
    add_torus_ring(bm, (-0.06, -0.15, 0.68), 0.34, 0.045, (math.pi * 0.5 - 0.17, 0, 0), 16, 6, mat_idx=1)
    for k in range(6):
        a = k * (math.pi / 3.0)
        add_cyl(bm, (-0.06, -0.15, 0.68), (-0.06 + math.cos(a) * 0.44, -0.15, 0.68 + math.sin(a) * 0.44), 0.026, 0.008, 5, 1)
    # Fallen broken Gothic stone pinnacle & rubble stones resting beside it
    add_cyl(bm, (0.72, -0.25, 0.16), (1.36, 0.18, 0.10), 0.18, 0.04, 6, 1)
    add_box(bm, (-0.64, -0.22, 0.12), (0.38, 0.30, 0.24), 14, 0.03, (0.08, -0.12, 0.42))
    add_box(bm, (0.38, -0.34, 0.08), (0.28, 0.22, 0.16), 1, 0.02, (-0.06, 0.10, -0.35))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 2.5)
    mesh = bpy.data.meshes.new("V6_PropBrokenRelief")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V6_PropBrokenRelief", mesh)
    bpy.context.collection.objects.link(obj); attach_mats(obj, mats)
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = make_materials()

    pier = build_v6_clustered_pier(mats)
    apse = build_v6_apse_and_arches(mats)
    vault = build_v6_ribbed_vault(mats)
    spires = build_v6_distant_spires(mats)
    floor_dais = build_v6_floor_and_dais(mats)
    altar = build_v6_hero_altar(mats)
    arm_parts = build_v6_armillary_animated(mats)
    cand = build_v6_prop_candelabra(mats)
    censer = build_v6_prop_censer(mats)
    lectern = build_v6_prop_lectern_tomes(mats)
    prie = build_v6_prop_prie_dieu(mats)
    candles = build_v6_prop_candle_cluster(mats)
    relief = build_v6_prop_broken_relief(mats)

    finalize_and_export(pier, "v6_clustered_pier.glb")
    finalize_and_export(apse, "v6_apse_and_arches.glb")
    finalize_and_export(vault, "v6_ribbed_vault.glb")
    finalize_and_export(spires, "v6_distant_spires.glb")
    finalize_and_export(floor_dais, "v6_floor_and_dais.glb")
    finalize_and_export(altar, "v6_hero_altar.glb")
    finalize_and_export(arm_parts, "v6_armillary_animated.glb")
    finalize_and_export(cand, "v6_prop_candelabra.glb")
    finalize_and_export(censer, "v6_prop_censer.glb")
    finalize_and_export(lectern, "v6_prop_lectern_tomes.glb")
    finalize_and_export(prie, "v6_prop_prie_dieu.glb")
    finalize_and_export(candles, "v6_prop_candle_cluster.glb")
    finalize_and_export(relief, "v6_prop_broken_relief.glb")

    # Assemble preview placement inside master .blend for artist inspection
    pier.location = (-NAVE_PIER_X, BAY_YS[3], 0.0)
    for sx in (-1.0, 1.0):
        for by in BAY_YS[:7]:
            if sx < 0 and abs(by - BAY_YS[3]) < 0.01:
                continue
            dup = pier.copy()
            dup.location = (sx * NAVE_PIER_X, by, 0.0)
            bpy.context.collection.objects.link(dup)
    altar.location = (0.0, 2.20, 1.00)
    for ap in arm_parts:
        ap.location = (ap.location.x, ap.location.y + 2.20, ap.location.z + 2.97)
    cand.location = (-9.6, -0.4, 0.0)
    censer.location = (-5.8, 1.8, 1.0)
    lectern.location = (-11.6, 5.2, 0.0)
    prie.location = (-18.4, -3.5, 0.0)
    candles.location = (-2.6, 1.2, 1.0)
    relief.location = (13.4, 4.2, 0.0)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[cathedral_v6] saved master editable V6 scene -> {OUT_BLEND}")


if __name__ == "__main__":
    main()
