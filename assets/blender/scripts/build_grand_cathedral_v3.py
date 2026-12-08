"""Build Colossal Monumental Open Gothic Cathedral v3 (92m x 76m x 36m — Heretical Sanctuary)
in Blender 4.5.10 LTS for Godot 4.7.2 Forward+ HD-2D rendering.

TRUE High-Gothic Cathedral Scale (stones keep human-scale 1.0 UV = 4.0m so architecture towers!):
  - Total built envelope  : ~92.0 m wide (X: -46..+46 w/ exterior buttresses)
                            x ~76.0 m deep (Blender Y: -44..+32 -> Godot Z: -32..+44)
                            x ~36.0 m tall soaring quadripartite ribbed vault!
  - Clear central nave    : 30.4 m wide (NAVE_PIER_X = +/-15.20 m, vs v2's 21.5 m!)
  - Double open side aisles: mid arcade +/-24.6 m, outer traceried curtain wall +/-34.2 m!
  - Apse triptych wall    : Blender Y = +14.20 m -> Godot Z = -14.20 m (12.0 m behind altar center!)
  - Rear ambulatory window wall : Blender Y = +24.80 m -> Godot Z = -24.80 m (10.6 m deep misty ambulatory!)
  - Rhythmic Gothic bays  : 7.5 m spacing across 7 bays (4 full receding pier bays visible IN FRAME!)
  - Playable combat plaza : Godot Z = +1.8 .. +16.0 m (30.4 m wide x 14.2 m deep sweeping open arena!)
  - Towering clustered piers: 23.2 m tall (~17:1 vertical High-Gothic elegance, 16 curved acanthus petals!)
  - Towering leaded stained-glass triptych (ZERO metal crossbars, exact source aspect match!):
      * Center Lancet : X =   0.00 m, W = 8.20 m, H = 17.80 m (sill 3.80 -> apex 21.60 m, ratio 0.461!)
      * Left Lancet   : X = -10.50 m, W = 5.10 m, H = 10.40 m (sill 4.20 -> apex 14.60 m, ratio 0.490!)
      * Right Lancet  : X = +10.50 m, W = 5.10 m, H = 10.40 m (sill 4.20 -> apex 14.60 m, ratio 0.490!)
  - Keeps EXACT clean, solemn, symmetric Gothic composition — ZERO extra clutter props!

Exports 8 clean MikkTSpace-tangent modular GLBs into godot/assets/models/cathedral_v3/.
Master editable source saved to: blender/scenes/heretical_sanctuary_v3.blend
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

OUT_BLEND = r"d:\GameDev\cathedral-demo\blender\scenes\heretical_sanctuary_v3.blend"
OUT_DIR = r"d:\GameDev\cathedral-demo\godot\assets\models\cathedral_v3"
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

TILE_METERS = 4.0  # KEEP human-scale stone density (384x384 / 4.0m = 96 px/m -> makes 36m cathedral feel COLOSSAL!)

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

# Colossal cathedral coordinates (Blender +Y = away from camera = Godot -Z!)
APSE_Y_FRONT = 14.20   # Godot Z = -14.20 m (12.0 m DEEP misty choir behind altar at Z = -2.20 m!)
APSE_DEPTH = 2.10      # Monumental 2.1m thick Gothic stone wall & deep splayed embrasures!
APSE_TOP_Z = 25.80     # Rises cleanly into 35.6m soaring quadripartite vault!

NAVE_PIER_X = 15.20    # 30.4 m clear open nave span!
AISLE_MID_X = 24.60    # Mid-aisle clustered colonnade!
AISLE_WALL_X = 34.20   # Outer traceried side-aisle window wall (~76m interior + exterior buttresses = 92m!)
AMBUL_WALL_Y = 24.80   # Deep rear open double-tier ambulatory window wall (Godot Z = -24.8 m!)

# 7 full rhythmic 7.5 m Gothic depth bays (52.5 m nave + 10.6 m rear ambulatory + camera tail = 76 m deep!)
BAY_YS = [13.80, 6.30, -1.20, -8.70, -16.20, -23.70, -31.20, -38.70]

# Monumental Triptych Lancets (exact aspect ratio match to artworks, ZERO stretching, ZERO metal bars!)
WIN_SPECS = [
    ("Glass_Left",  -10.50, 2.55, 4.20, 10.40, ARCH_SIDE,   5),  # W=5.10, H=10.40 -> 0.490
    ("Glass_Center",  0.00, 4.10, 3.80, 17.80, ARCH_CENTER, 4),  # W=8.20, H=17.80 -> 0.461
    ("Glass_Right", +10.50, 2.55, 4.20, 10.40, ARCH_SIDE,   6),  # W=5.10, H=10.40 -> 0.490
]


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


def ensure_mat(name: str, color=(0.42, 0.42, 0.48, 1.0), rough=0.82, met=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = met
    return m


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
    if bevel_w > 0.002:
        edges = list({e for f in faces for e in f.edges})
        bev = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=1, affect="EDGES", clamp_overlap=True)
        for f in bev["faces"]:
            f.material_index = mat_idx
    return faces


def add_cyl(bm, p0, p1, r0, r1=None, segs=12, mat_idx=0, cap_ends=True):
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
        f.smooth = (segs >= 10)
    return faces


def add_swept_rib(bm, pts, rx, ry, mat_idx=1, segs=6, closed=False):
    n = len(pts)
    if n < 2:
        return
    pvs = [Vector(p) for p in pts]
    prof = [(math.cos((k / float(segs)) * 2.0 * math.pi + math.pi / segs) * rx,
             math.sin((k / float(segs)) * 2.0 * math.pi + math.pi / segs) * ry) for k in range(segs)]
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
        rings.append([bm.verts.new(pvs[i] + b1 * px + b2 * py) for px, py in prof])
    rc = len(rings)
    for i in range(rc if closed else rc - 1):
        r0, r1 = rings[i], rings[(i + 1) % rc]
        for k in range(segs):
            kn = (k + 1) % segs
            try:
                f = bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
                f.material_index = mat_idx
            except ValueError:
                pass
    if not closed:
        try:
            bm.faces.new(rings[0][::-1]).material_index = mat_idx
            bm.faces.new(rings[-1]).material_index = mat_idx
        except ValueError:
            pass


def add_torus_ring(bm, center, major_r, minor_r, rot_euler=(0, 0, 0), seg_maj=36, seg_min=8, mat_idx=2, flat_band=1.0):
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
                f.smooth = True
            except ValueError:
                pass


def add_sculpted_acanthus_leaf(bm, center_xy, ang_rad: float, z0: float, z1: float, r0: float, r1: float, half_w: float, curl: float, mat_idx=2):
    cx, cy = center_xy
    rad_v = Vector((math.cos(ang_rad), math.sin(ang_rad), 0.0))
    tan_v = Vector((-math.sin(ang_rad), math.cos(ang_rad), 0.0))
    up_v = Vector((0.0, 0.0, 1.0))
    base_xy = Vector((cx, cy, 0.0))
    stations = [
        (0.00, 0.00, 0.72, 0.068),
        (0.28, 0.05, 1.04, 0.095),
        (0.58, 0.10, 1.14, 0.108),
        (0.84, 0.17, 0.86, 0.090),
        (1.00, 0.27 + curl, 0.52, 0.068),
        (0.92, 0.32 + curl * 1.15, 0.34, 0.050),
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
        for k in range(6):
            kn = (k + 1) % 6
            try:
                f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
                f.material_index = mat_idx
                f.smooth = True
            except ValueError:
                pass
    try:
        bm.faces.new(rings[0][::-1]).material_index = mat_idx
        bm.faces.new(rings[-1]).material_index = mat_idx
    except ValueError:
        pass


def add_fleur_crest(bm, cx, y_front, cz, scale=1.0, mat_idx=2):
    add_cyl(bm, (cx, y_front, cz - 0.72 * scale), (cx, y_front, cz + 0.72 * scale), 0.052 * scale, 0.018 * scale, 6, mat_idx)
    add_cyl(bm, (cx, y_front, cz + 0.05 * scale), (cx, y_front, cz - 0.72 * scale), 0.052 * scale, 0.018 * scale, 6, mat_idx)
    add_cyl(bm, (cx - 0.48 * scale, y_front, cz), (cx + 0.48 * scale, y_front, cz), 0.036 * scale, 0.036 * scale, 6, mat_idx)
    for sx, sz in [(-1, 1), (1, 1), (-1, -1), (1, -1)]:
        add_cyl(bm, (cx, y_front, cz), (cx + sx * 0.28 * scale, y_front - 0.03, cz + sz * 0.34 * scale), 0.044 * scale, 0.012 * scale, 6, mat_idx)
    add_box(bm, (cx, y_front - 0.04, cz), (0.18 * scale, 0.10 * scale, 0.18 * scale), mat_idx, 0.012, (0, math.pi * 0.25, 0))


def add_pointed_wall_with_arch_opening(bm, p_center, axis_u, width, height, y_thick, open_hw, open_sill, open_h, curve, mat_wall=0, mat_trim=1, invert_u=False):
    """Watertight manifold stone wall: front face sits strictly at p_center (sv=0, normal=-v),
    extruded thickness extends BACK along +v = w_up.cross(u) (+Y when u=(+1,0,0)!)."""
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
        sil_vs = [
            bm.verts.new(pt(-open_hw - 0.55, -0.26, open_sill - 0.24)),
            bm.verts.new(pt( open_hw + 0.55, -0.26, open_sill - 0.24)),
            bm.verts.new(pt( open_hw + 0.55, -0.26, open_sill + 0.04)),
            bm.verts.new(pt(-open_hw - 0.55, -0.26, open_sill + 0.04)),
            bm.verts.new(pt(-open_hw - 0.55, y_thick + 0.08, open_sill - 0.24)),
            bm.verts.new(pt( open_hw + 0.55, y_thick + 0.08, open_sill - 0.24)),
            bm.verts.new(pt( open_hw + 0.55, y_thick + 0.08, open_sill + 0.04)),
            bm.verts.new(pt(-open_hw - 0.55, y_thick + 0.08, open_sill + 0.04)),
        ]
        for q in [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 5, 1, 0), (4, 0, 3, 7), (1, 5, 6, 2)]:
            bm.faces.new([sil_vs[i] for i in q]).material_index = mat_trim

    in_pts = arch_outline_xz(0.0, open_hw, open_sill, open_h, curve, expand=0.0, n_arch=14)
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
    vb_in = [bm.verts.new(pt(ix * 0.93, y_thick, iz - 0.03)) for ix, iz in in_pts]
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


def add_open_traceried_lancet(bm, p_center, axis_u, width, height, y_thick, mat_wall=0, mat_trim=1):
    """Monumental double-tier Gothic stone traceried exterior side-aisle window (ref: 04/01_scene.png!)."""
    u = Vector(axis_u).normalized()
    w_up = Vector((0, 0, 1))
    v = w_up.cross(u).normalized()
    c = Vector(p_center)

    def pt(su, sv, sz):
        return c + u * su + v * sv + w_up * sz

    tier_h = height * 0.36  # ~8.1 m lower cloister arcade tier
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
        add_swept_rib(bm, sub_pts[1:-1], 0.11, 0.16, mat_trim, 6)
    lo_ar = [pt(px, -0.08, pz) for px, pz in arch_outline_xz(0, width * 0.34 + 0.14, 0.85, tier_h - 1.65, ARCH_GOTHIC, n_arch=10)]
    add_swept_rib(bm, lo_ar, 0.17, 0.22, mat_trim, 6)

    # Heavy triforium stone gallery transom
    band_c = c + v * (y_thick * 0.48) + w_up * tier_h
    add_swept_rib(bm, [band_c - u * (width * 0.52), band_c + u * (width * 0.52)], 0.42, y_thick * 0.65, mat_trim, 6)

    # Upper soaring traceried lancet tier (~8.1 -> 22.8 m!)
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
    add_swept_rib(bm, ar_pts, 0.21, 0.25, mat_trim, 6)

    z_spr = z_sill + up_open_h * 0.63
    add_cyl(bm, pt(0, m_y, z_sill - 0.08), pt(0, m_y, z_spr), 0.17, 0.15, 8, mat_trim)
    for sx in (-1.0, 1.0):
        s_hw = up_open_hw * 0.49
        s_pts = [pt(sx * s_hw + px, m_y, pz) for px, pz in arch_outline_xz(0, s_hw, z_sill, up_open_h * 0.65, ARCH_GOTHIC, n_arch=9)]
        add_swept_rib(bm, s_pts, 0.125, 0.17, mat_trim, 6)
    oc_z = z_sill + up_open_h * 0.76
    oc_r = up_open_hw * 0.34
    oc_pts = [pt(math.cos(a) * oc_r, m_y, oc_z + math.sin(a) * oc_r) for a in [k * 2 * math.pi / 18.0 for k in range(18)]]
    add_swept_rib(bm, oc_pts, 0.125, 0.16, mat_trim, 6, closed=True)
    add_cyl(bm, pt(0, m_y, oc_z + oc_r * 0.88), pt(0, m_y, z_sill + up_open_h + 0.08), 0.11, 0.11, 6, mat_trim)
    add_cyl(bm, pt(0, m_y, z_spr - 0.12), pt(0, m_y, oc_z - oc_r * 0.85), 0.12, 0.12, 6, mat_trim)
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        add_cyl(bm, pt(math.cos(ang) * oc_r * 0.98, m_y, oc_z + math.sin(ang) * oc_r * 0.98),
                pt(math.cos(ang) * oc_r * 0.38, m_y, oc_z + math.sin(ang) * oc_r * 0.38), 0.088, 0.048, 6, mat_trim)
    c_pts = [pt(math.cos(a) * (oc_r * 0.26), m_y, oc_z + math.sin(a) * (oc_r * 0.26)) for a in [k * 2 * math.pi / 12.0 for k in range(12)]]
    add_swept_rib(bm, c_pts, 0.07, 0.11, mat_trim, 6, closed=True)
    for sx in (-1.0, 1.0):
        tx, tz, tr = sx * up_open_hw * 0.46, z_sill + up_open_h * 0.60, up_open_hw * 0.15
        t_pts = [pt(tx + math.cos(a) * tr, m_y, tz + math.sin(a) * tr) for a in [k * 2 * math.pi / 12.0 for k in range(12)]]
        add_swept_rib(bm, t_pts, 0.09, 0.12, mat_trim, 6, closed=True)


def finalize_and_export(obj, glb_name: str):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    m_es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    m_es.split_angle = math.radians(48.0)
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
    print(f"[cathedral_v3] exported {glb_name:26s} | tris={tris:7,d} | size={os.path.getsize(out_p)//1024:4d} KB")


def make_materials():
    return [
        ensure_mat("Mat_Wall_Ashlar",   (0.36, 0.36, 0.42, 1.0), 0.85, 0.0),   # 0
        ensure_mat("Mat_Carved_Stone",  (0.46, 0.45, 0.50, 1.0), 0.76, 0.0),   # 1
        ensure_mat("Mat_Antique_Gold",  (0.62, 0.49, 0.28, 1.0), 0.58, 0.46),  # 2
        ensure_mat("Mat_Wrought_Iron",  (0.16, 0.16, 0.22, 1.0), 0.62, 0.52),  # 3
        ensure_mat("Mat_Glass_Center",  (0.75, 0.62, 0.90, 1.0), 0.12, 0.0),   # 4
        ensure_mat("Mat_Glass_Left",    (0.62, 0.58, 0.92, 1.0), 0.12, 0.0),   # 5
        ensure_mat("Mat_Glass_Right",   (0.68, 0.58, 0.90, 1.0), 0.12, 0.0),   # 6
        ensure_mat("Mat_Pier_Stone",    (0.42, 0.42, 0.48, 1.0), 0.74, 0.0),   # 7
        ensure_mat("Mat_Floor_Stone",   (0.38, 0.38, 0.44, 1.0), 0.78, 0.0),   # 8
        ensure_mat("Mat_Banner_Cloth",  (0.36, 0.22, 0.42, 1.0), 0.90, 0.0),   # 9
        ensure_mat("Mat_Altar_Cloth",   (0.34, 0.20, 0.40, 1.0), 0.90, 0.0),   # 10
        ensure_mat("Mat_Celestial_Orb", (0.14, 0.12, 0.22, 1.0), 0.44, 0.40),  # 11
        ensure_mat("Mat_Wax_Candle",    (0.92, 0.86, 0.72, 1.0), 0.66, 0.0),   # 12
        ensure_mat("Mat_Distant_Spire", (0.28, 0.30, 0.40, 1.0), 0.95, 0.0),   # 13
    ]


def attach_mats(obj, mats):
    for m in mats:
        obj.data.materials.append(m)


def build_apse_and_aisles(mats):
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    # 1. Monumental Triptych Apse Wall (X = -15.6 .. +15.6 m, Blender Y = +14.20 .. +16.30 m!)
    bay_defs = [
        (-10.50, 10.20, 0),  # X = -15.60 .. -5.40 (Left lancet -10.5, hw=2.55 -> -13.05..-7.95)
        (  0.00, 11.80, 1),  # X =  -5.90 .. +5.90 (Center lancet 0.0, hw=4.10 -> -4.10..+4.10)
        (+10.50, 10.20, 2),  # X =  +5.40 .. +15.60 (Right lancet +10.5, hw=2.55 -> +7.95..+13.05)
    ]
    for bcx, bw, wi in bay_defs:
        _, wcx, whw, wsill, wh, curve, gmat = WIN_SPECS[wi]
        add_pointed_wall_with_arch_opening(
            bm, Vector((wcx, APSE_Y_FRONT, 0.0)), Vector((1, 0, 0)), bw, APSE_TOP_Z, APSE_DEPTH,
            open_hw=whw, open_sill=wsill, open_h=wh, curve=curve, mat_wall=0, mat_trim=1
        )
        # 4 deep dramatic concentric stepped stone archivolt mouldings
        for exp, y_off, rx, ry in [
            (0.08, 1.38, 0.18, 0.20),
            (0.30, 0.86, 0.22, 0.25),
            (0.56, 0.38, 0.25, 0.28),
            (0.86, -0.06, 0.24, 0.28),
        ]:
            pts_3d = [(px, APSE_Y_FRONT + y_off, pz) for px, pz in arch_outline_xz(wcx, whw, wsill, wh, curve, expand=exp, n_arch=16)]
            add_swept_rib(bm, pts_3d, rx, ry, mat_idx=1, segs=6)

        # Engaged slender jamb colonnettes + delicate tarnished antique-gold mini-capitals
        z_spr = wsill + wh * 0.55
        for side in (-1.0, 1.0):
            for exp_j, y_j, rad_j in [(0.24, 0.96, 0.12), (0.55, 0.44, 0.15)]:
                jx = wcx + side * (whw + exp_j)
                add_cyl(bm, (jx, APSE_Y_FRONT + y_j, wsill + 0.04), (jx, APSE_Y_FRONT + y_j, z_spr - 0.24), rad_j, rad_j * 0.94, 8, 7)
                add_cyl(bm, (jx, APSE_Y_FRONT + y_j, wsill), (jx, APSE_Y_FRONT + y_j, wsill + 0.26), rad_j * 1.4, rad_j * 1.15, 8, 1)
                add_cyl(bm, (jx, APSE_Y_FRONT + y_j, z_spr - 0.30), (jx, APSE_Y_FRONT + y_j, z_spr + 0.06), rad_j * 1.05, rad_j * 1.65, 8, 2)
                add_box(bm, (jx, APSE_Y_FRONT + y_j, z_spr + 0.14), (rad_j * 3.4, rad_j * 3.4, 0.14), 1, 0.02)

        # Soaring overarching pointed Gothic hood-arches & delicate gilded spandrel crests!
        if wi in (0, 2):
            fp = [(px, APSE_Y_FRONT - 0.22, pz) for px, pz in arch_outline_xz(wcx, 3.85, 0.0, 21.8, ARCH_GOTHIC, n_arch=14)]
            add_swept_rib(bm, fp[3:-3], 0.32, 0.38, mat_idx=1, segs=6)
            add_fleur_crest(bm, wcx, APSE_Y_FRONT - 0.16, wsill + wh + 3.45, scale=1.62, mat_idx=2)
        else:
            fp = [(px, APSE_Y_FRONT - 0.26, pz) for px, pz in arch_outline_xz(wcx, 5.20, 0.0, 24.4, ARCH_GOTHIC, n_arch=16)]
            add_swept_rib(bm, fp[3:-3], 0.38, 0.44, mat_idx=1, segs=6)
            add_fleur_crest(bm, wcx, APSE_Y_FRONT - 0.22, wsill + wh + 1.55, scale=1.22, mat_idx=2)

        # Recessed PURE TRADITIONAL LEADED STAINED-GLASS PANE (ZERO iron crossbars!)
        gy = APSE_Y_FRONT + APSE_DEPTH - 0.22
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

        # Grounded stone dado base & horizontal stringcourse under window sills
        add_box(bm, (wcx, APSE_Y_FRONT - 0.14, 0.56), (bw + 0.12, 0.42, 1.12), 1, 0.03)
        add_box(bm, (wcx, APSE_Y_FRONT - 0.16, wsill - 0.40), (bw + 0.12, 0.38, 0.34), 1, 0.025)

    # Tall engaged intermediate clustered wall-piers separating Center from Left & Right lancets (X = +/-5.90 m!)
    for sx in (-1.0, 1.0):
        px = sx * 5.90
        add_box(bm, (px, APSE_Y_FRONT + APSE_DEPTH * 0.5, APSE_TOP_Z * 0.5), (1.20, APSE_DEPTH + 0.06, APSE_TOP_Z), 0, 0.0)
        py = APSE_Y_FRONT - 0.32
        add_box(bm, (px, py, 0.95), (1.50, 1.25, 1.90), 1, 0.04)
        for ox, oy, rad in [(0.0, -0.34, 0.33), (-0.39, -0.08, 0.24), (0.39, -0.08, 0.24), (-0.58, 0.16, 0.17), (0.58, 0.16, 0.17)]:
            add_cyl(bm, (px + ox, py + oy, 1.88), (px + ox, py + oy, 17.80), rad, rad * 0.96, 10, 7)
            for az in (7.4, 12.6):
                add_cyl(bm, (px + ox, py + oy, az - 0.10), (px + ox, py + oy, az + 0.10), rad * 1.16, rad * 1.16, 10, 1)
        # Sculpted gilded acanthus capital on engaged apse pier
        add_cyl(bm, (px, py - 0.10, 17.75), (px, py - 0.10, 18.00), 0.68, 0.74, 12, 2)
        add_cyl(bm, (px, py - 0.10, 17.96), (px, py - 0.10, 19.15), 0.66, 1.06, 12, 1)
        for k in range(6):
            a = math.pi + (k + 0.5) * (math.pi / 6.0)
            add_sculpted_acanthus_leaf(bm, (px, py - 0.10), a, 17.90, 19.10, 0.62, 0.96, 0.26, 0.07, 2)
        add_box(bm, (px, py - 0.14, 19.40), (2.28, 1.65, 0.48), 1, 0.04)
        add_cyl(bm, (px, py - 0.16, 19.62), (px, py - 0.16, APSE_TOP_Z), 0.30, 0.30, 8, 1)
        # Outer apse jamb closing seamlessly to open double side aisles
        add_box(bm, (sx * 15.55, APSE_Y_FRONT + APSE_DEPTH * 0.5, APSE_TOP_Z * 0.5), (1.15, APSE_DEPTH + 0.06, APSE_TOP_Z), 0, 0.025)

    # 2. COLOSSAL OPEN VAULTED DOUBLE SIDE AISLES & DEEP REAR AMBULATORY (X = +/-15.2 .. +/-34.2 m!)
    aisle_h = 22.8
    for sx in (-1.0, 1.0):
        # First transverse open ambulatory archway plane right at apse line (Y = +14.20 m)
        for ax_c, aw in [(sx * 20.10, 9.20), (sx * 29.40, 9.60)]:
            add_pointed_wall_with_arch_opening(
                bm, Vector((ax_c, APSE_Y_FRONT, 0.0)), Vector((1, 0, 0)), aw, aisle_h + 0.4, 1.25,
                open_hw=aw * 0.40, open_sill=0.0, open_h=18.2, curve=ARCH_GOTHIC, mat_wall=0, mat_trim=1
            )
            ar_p = [(px, APSE_Y_FRONT - 0.12, pz) for px, pz in arch_outline_xz(ax_c, aw * 0.40 + 0.22, 0.0, 18.45, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, ar_p[3:-3], 0.26, 0.30, 1, 6)

        # Deep rear open double-tier Gothic TRACERIED ambulatory windows (Y = +24.80 m = 10.6m behind apse!)
        for wx_c, ww in [(sx * 19.60, 7.80), (sx * 27.40, 7.80), (sx * 34.80, 7.20)]:
            add_open_traceried_lancet(bm, Vector((wx_c, AMBUL_WALL_Y, 0.0)), Vector((1, 0, 0)), ww, aisle_h, 1.15, 0, 1)
            add_box(bm, (wx_c + sx * (ww * 0.5), AMBUL_WALL_Y + 0.65, aisle_h * 0.5), (0.95, 1.95, aisle_h), 1, 0.03)

        # Open flank arcade returning from apse edge X=+/-15.4 back to ambulatory wall Y=24.8
        add_pointed_wall_with_arch_opening(
            bm, Vector((sx * 15.40, (APSE_Y_FRONT + AMBUL_WALL_Y) * 0.5, 0.0)),
            Vector((0, 1, 0)), AMBUL_WALL_Y - APSE_Y_FRONT, aisle_h + 0.4, 1.15,
            open_hw=3.9, open_sill=0.0, open_h=17.4, curve=ARCH_GOTHIC, mat_wall=0, mat_trim=1, invert_u=(sx < 0)
        )

        # Outer longitudinal side-aisle curtain walls (X = +/-34.2 m!) w/ double-tier Gothic traceried windows!
        for bi in range(len(BAY_YS) - 1):
            ym = 0.5 * (BAY_YS[bi] + BAY_YS[bi + 1])
            blen = abs(BAY_YS[bi] - BAY_YS[bi + 1])
            add_open_traceried_lancet(
                bm, Vector((sx * AISLE_WALL_X, ym, 0.0)),
                Vector((0, -1 if sx > 0 else 1, 0)),
                width=blen, height=aisle_h, y_thick=1.18, mat_wall=0, mat_trim=1
            )
            add_box(bm, (sx * (AISLE_WALL_X + 0.70), BAY_YS[bi], aisle_h * 0.5), (1.85, 0.96, aisle_h), 1, 0.025)
            # Transverse pointed arches across outer & inner side aisles
            by = BAY_YS[bi]
            t_out = [(sx * (AISLE_MID_X + (4.8 + px)), by, pz) for px, pz in arch_outline_xz(0, 4.15, 14.2, 6.4, ARCH_GOTHIC, n_arch=10)]
            add_swept_rib(bm, t_out[4:-4], 0.29, 0.36, 1, 6)
            t_in = [(sx * (NAVE_PIER_X + (4.7 + px)), by, pz) for px, pz in arch_outline_xz(0, 4.10, 14.8, 6.8, ARCH_GOTHIC, n_arch=10)]
            add_swept_rib(bm, t_in[4:-4], 0.32, 0.38, 1, 6)

        # 3. Soaring longitudinal NAVE ARCADE pointed arches (X = +/-15.20 m) across all 7 depth bays!
        for bi in range(len(BAY_YS) - 1):
            ym = 0.5 * (BAY_YS[bi] + BAY_YS[bi + 1])
            blen = abs(BAY_YS[bi] - BAY_YS[bi + 1])
            is_ruin_bay = (sx > 0 and bi == 1)  # Upper-right clerestory break right over the choir/altar!
            arc_top = 24.4 if not is_ruin_bay else 23.0
            a_pts = [(sx * NAVE_PIER_X, ym + px, pz) for px, pz in arch_outline_xz(0.0, blen * 0.455, 17.2, arc_top - 17.2, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, a_pts[4:-4], 0.44, 0.54, mat_idx=1, segs=6)
            a_in = [(sx * NAVE_PIER_X, ym + px, pz) for px, pz in arch_outline_xz(0.0, blen * 0.425, 17.0, arc_top - 17.6, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, a_in[4:-4], 0.28, 0.36, mat_idx=1, segs=6)
            if not is_ruin_bay:
                add_pointed_wall_with_arch_opening(
                    bm, Vector((sx * (NAVE_PIER_X - 0.48), ym, 19.2)),
                    Vector((0, -1 if sx > 0 else 1, 0)),
                    blen + 0.16, 8.6, 1.02,
                    open_hw=blen * 0.40, open_sill=19.1, open_h=4.9, curve=ARCH_GOTHIC, mat_wall=0, mat_trim=1
                )
            else:
                for oy, oz, sw in [(-2.6, 24.8, 1.8), (2.7, 24.5, 1.7), (-1.7, 26.0, 1.3)]:
                    add_box(bm, (sx * NAVE_PIER_X, ym + oy, oz), (1.0, sw, 1.35), 0, 0.03)
            la_pts = [(sx * AISLE_MID_X, ym + px, pz) for px, pz in arch_outline_xz(0.0, blen * 0.45, 14.4, 6.2, ARCH_GOTHIC, n_arch=10)]
            add_swept_rib(bm, la_pts[4:-4], 0.30, 0.38, mat_idx=1, segs=6)

        # Slender secondary side-aisle colonnade piers at X = +/-24.6 m
        for by in BAY_YS[:7]:
            ax = sx * AISLE_MID_X
            add_box(bm, (ax, by, 0.72), (1.58, 1.58, 1.44), 1, 0.035)
            add_cyl(bm, (ax, by, 1.44), (ax, by, 15.65), 0.46, 0.43, 12, 7)
            for k in range(4):
                ang = k * math.pi * 0.5
                add_cyl(bm, (ax + math.cos(ang) * 0.44, by + math.sin(ang) * 0.44, 1.44),
                        (ax + math.cos(ang) * 0.44, by + math.sin(ang) * 0.44, 15.65), 0.18, 0.17, 8, 7)
            add_cyl(bm, (ax, by, 15.60), (ax, by, 16.50), 0.48, 0.82, 12, 2)
            add_box(bm, (ax, by, 16.72), (1.82, 1.82, 0.38), 1, 0.035)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.material_index in (4, 5, 6) and f.normal.y > 0.0:
            f.normal_flip()
        elif abs(f.calc_center_median().y - APSE_Y_FRONT) < 0.12 and abs(f.normal.y) > 0.85 and f.normal.y > 0.0:
            f.normal_flip()

    apply_metric_box_uv(bm, TILE_METERS, skip_mats=(4, 5, 6))
    mesh = bpy.data.meshes.new("V3_ApseAndAisles")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V3_ApseAndAisles", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_ribbed_vault(mats):
    """Colossal 35.6 m tall quadripartite ribbed Gothic vault ceiling across all 7 depth bays!"""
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
                    continue  # Subtle upper-right clerestory break admitting 1 soft Tyndall sunbeam!
                f = bm.faces.new((grid[ix][iy], grid[ix][iy + 1], grid[ix + 1][iy + 1], grid[ix + 1][iy]))
                f.material_index = 0; f.smooth = True

        for ry_pos in ([y0, y1] if bi == len(BAY_YS) - 2 else [y0]):
            t_pts = [((-1.0 + 2.0 * k / 18.0) * hw, ry_pos, vault_z(-1.0 + 2.0 * k / 18.0, 1.0) - 0.26) for k in range(19)]
            add_swept_rib(bm, t_pts, 0.36, 0.50, 1, 6)
        for sgn in (-1.0, 1.0):
            d_pts = [((-1.0 + 2.0 * k / 16.0) * hw, ym + sgn * (-1.0 + 2.0 * k / 16.0) * hy,
                      vault_z(-1.0 + 2.0 * k / 16.0, sgn * (-1.0 + 2.0 * k / 16.0)) - 0.22) for k in range(17)]
            add_swept_rib(bm, d_pts, 0.28, 0.40, 1, 6)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                tc = [(sx * (1.0 - k / 10.0) * hw, ym + sy * (1.0 - 0.5 * k / 10.0) * hy,
                       vault_z(sx * (1.0 - k / 10.0), sy * (1.0 - 0.5 * k / 10.0)) - 0.20) for k in range(11)]
                add_swept_rib(bm, tc, 0.18, 0.26, 1, 6)
        r_pts = [(0.0, ym + (-1.0 + 2.0 * k / 8.0) * hy, vault_z(0.0, -1.0 + 2.0 * k / 8.0) - 0.20) for k in range(9)]
        add_swept_rib(bm, r_pts, 0.22, 0.28, 1, 6)
        kz = vault_z(0.0, 0.0) - 0.34
        add_cyl(bm, (0.0, ym, kz - 0.24), (0.0, ym, kz + 0.18), 0.72, 0.44, 10, 2)
        add_box(bm, (0.0, ym, kz - 0.22), (0.86, 0.86, 0.22), 2, 0.025, (0, 0, math.pi * 0.25))

        # Double side-aisle vaulted ceilings (15.2..24.6 & 24.6..34.2 m)
        for sx in (-1.0, 1.0):
            for xa, xb, zs, zt in [(NAVE_PIER_X, AISLE_MID_X, 19.8, 23.4), (AISLE_MID_X, AISLE_WALL_X, 19.2, 22.8)]:
                xm, ahw = sx * 0.5 * (xa + xb), 0.5 * (xb - xa)
                ag = [[bm.verts.new((xm + (-1.0 + 2.0 * ix / 4.0) * ahw, ym + (-1.0 + 2.0 * iy / 4.0) * hy,
                                     zs + (zt - zs) * (1.0 - 0.72 * (-1.0 + 2.0 * ix / 4.0) ** 2 - 0.28 * (-1.0 + 2.0 * iy / 4.0) ** 2)))
                       for iy in range(5)] for ix in range(5)]
                for ix in range(4):
                    for iy in range(4):
                        f = bm.faces.new((ag[ix][iy], ag[ix][iy + 1], ag[ix + 1][iy + 1], ag[ix + 1][iy]))
                        f.material_index = 0; f.smooth = True
                for sgn in (-1.0, 1.0):
                    sd = [(xm + (-1.0 + 2.0 * k / 8.0) * ahw, ym + sgn * (-1.0 + 2.0 * k / 8.0) * hy,
                           zs + (zt - zs) * (1.0 - (-1.0 + 2.0 * k / 8.0) ** 2) - 0.18) for k in range(9)]
                    add_swept_rib(bm, sd, 0.19, 0.25, 1, 6)

    # Watertight ambulatory roof + vault cornice eaves + upper apse lunette
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * 25.0, 19.8, 23.0), (20.5, 12.2, 0.75), 0, 0.0)
        add_box(bm, (sx * (NAVE_PIER_X + 0.55), -12.5, 22.2), (1.35, 54.0, 2.2), 0, 0.0)
    add_box(bm, (0.0, APSE_Y_FRONT + 1.05, 30.8), (33.5, 2.05, 10.6), 0, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.calc_center_median().z > 19.0 and abs(f.normal.z) > 0.45 and f.normal.z > 0.0:
            f.normal_flip()
    apply_metric_box_uv(bm, TILE_METERS)
    mesh = bpy.data.meshes.new("V3_RibbedVault")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V3_RibbedVault", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_distant_spires(mats):
    """Multi-layered exterior Gothic abbey spires, flying buttresses & cloisters framing the twilight sky!"""
    bm = bmesh.new()
    rng = random.Random(303)

    def add_spire(tx, ty, bz, w, bh, sh):
        add_box(bm, (tx, ty, bz + bh * 0.5), (w, w, bh), 13, 0.0)
        add_cyl(bm, (tx, ty, bz + bh), (tx, ty, bz + bh + sh), w * 0.56, 0.07, 8, 13)
        add_cyl(bm, (tx, ty, bz + bh + sh - 0.1), (tx, ty, bz + bh + sh + 2.2), 0.10, 0.03, 4, 13)
        for ox in (-0.48, 0.48):
            for oy in (-0.48, 0.48):
                px, py = tx + ox * w, ty + oy * w
                add_box(bm, (px, py, bz + bh + 1.4), (w * 0.24, w * 0.24, 2.8), 13, 0.0)
                add_cyl(bm, (px, py, bz + bh + 2.8), (px, py, bz + bh + 2.8 + sh * 0.42), w * 0.16, 0.04, 6, 13)

    for sx in (-1.0, 1.0):
        # Near exterior flying buttresses & abbey pinnacles seen through deep double-tier ambulatory windows
        spires = [
            (sx * 19.2, 33.5, -1.0, 2.6,  9.4, 11.2),
            (sx * 23.8, 39.0, -1.0, 3.6, 11.8, 15.0),
            (sx * 28.6, 34.5, -1.0, 2.9, 10.2, 12.6),
            (sx * 33.8, 41.5, -1.0, 4.1, 13.0, 16.5),
            (sx * 39.2, 32.0, -1.0, 3.1, 10.8, 13.0),
            # Outer side-aisle horizon spires
            (sx * 43.0, 14.0, -1.0, 3.4, 11.5, 13.8),
            (sx * 46.5,  2.5, -1.0, 4.2, 13.2, 16.0),
            (sx * 42.5, -9.5, -1.0, 3.0, 10.4, 12.2),
            (sx * 45.0, -21.0, -1.0, 3.8, 12.0, 14.4),
        ]
        for tx, ty, bz, w, bh, sh in spires:
            j = rng.uniform(-0.8, 0.9)
            add_spire(tx, ty, bz, w, bh + j, sh + j * 0.7)
        # Exterior flying buttress piers along outer flank connecting silhouette organically
        for by in BAY_YS[:5]:
            bx_out = sx * (AISLE_WALL_X + 5.8)
            add_box(bm, (bx_out, by, 7.8), (1.8, 1.3, 15.6), 13, 0.0)
            add_cyl(bm, (bx_out, by, 15.6), (bx_out, by, 21.0), 1.05, 0.08, 6, 13)
            # Sweeping diagonal flyer arch toward main wall
            fl_p = [(sx * (AISLE_WALL_X + 0.5 + 5.3 * (k / 6.0)), by, 18.2 - 5.2 * ((k / 6.0) ** 1.3)) for k in range(7)]
            add_swept_rib(bm, fl_p, 0.45, 0.65, 13, 6)
        add_box(bm, (sx * 29.0, 37.5, 3.0), (28.0, 2.0, 8.2), 13, 0.0)
        add_box(bm, (sx * 44.5, -2.0, 2.8), (2.2, 54.0, 7.8), 13, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, TILE_METERS * 2.0)
    mesh = bpy.data.meshes.new("V3_DistantSpires")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V3_DistantSpires", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_pier_slender(mats):
    """Soaring 23.2 m HIGH-GOTHIC clustered pier (~17:1 vertical elegance, core radius 0.68 m!)."""
    bm = bmesh.new()
    # 1. Grounded chamfered octagonal plinth (0.0 -> 1.85 m)
    add_cyl(bm, (0, 0, 0.00), (0, 0, 0.56), 1.40, 1.35, 8, 1)
    add_cyl(bm, (0, 0, 0.56), (0, 0, 0.72), 1.35, 1.16, 8, 1)
    add_cyl(bm, (0, 0, 0.72), (0, 0, 1.50), 1.14, 1.08, 8, 1)
    add_cyl(bm, (0, 0, 1.50), (0, 0, 1.66), 1.08, 0.94, 8, 1)
    add_torus_ring(bm, (0, 0, 1.76), 0.84, 0.12, seg_maj=24, seg_min=8, mat_idx=1)
    add_cyl(bm, (0, 0, 1.84), (0, 0, 2.00), 0.78, 0.74, 16, 1)
    add_torus_ring(bm, (0, 0, 2.06), 0.76, 0.088, seg_maj=24, seg_min=8, mat_idx=1)

    # 2. Towering slender smooth monolithic bundled shafts (2.10 -> 17.80 m!)
    z0, z1 = 2.10, 17.80
    add_cyl(bm, (0, 0, z0), (0, 0, z1), 0.55, 0.52, 16, 7)
    for k in range(4):
        a = k * math.pi * 0.5
        sx, sy = math.cos(a) * 0.53, math.sin(a) * 0.53
        add_cyl(bm, (sx, sy, z0), (sx, sy, z1), 0.27, 0.255, 12, 7)
        add_torus_ring(bm, (sx, sy, z0 + 0.08), 0.27, 0.052, seg_maj=12, seg_min=6, mat_idx=1)
        da = a + math.pi * 0.25
        dx, dy = math.cos(da) * 0.58, math.sin(da) * 0.58
        add_cyl(bm, (dx, dy, z0), (dx, dy, z1), 0.165, 0.156, 10, 7)
        add_torus_ring(bm, (dx, dy, z0 + 0.07), 0.165, 0.040, seg_maj=10, seg_min=6, mat_idx=1)

    # 3 crisp delicate horizontal stone annulet shaft-bands scaling the towering height!
    for az in (6.4, 10.6, 14.4):
        add_torus_ring(bm, (0, 0, az), 0.75, 0.068, seg_maj=24, seg_min=6, mat_idx=1)

    # 3. Lush sculpted antique bronze-gold 16-leaf acanthus capital (17.75 -> 19.50 m!)
    add_torus_ring(bm, (0, 0, 17.80), 0.77, 0.095, seg_maj=24, seg_min=8, mat_idx=2)
    add_torus_ring(bm, (0, 0, 17.94), 0.73, 0.055, seg_maj=24, seg_min=6, mat_idx=2)
    add_cyl(bm, (0, 0, 17.86), (0, 0, 18.60), 0.70, 0.86, 16, 1)
    add_cyl(bm, (0, 0, 18.58), (0, 0, 19.28), 0.86, 1.15, 16, 1)
    for i in range(8):
        add_sculpted_acanthus_leaf(bm, (0, 0), (i / 8.0) * 2.0 * math.pi, 17.84, 18.68, 0.68, 0.90, 0.27, 0.04, 2)
    for i in range(8):
        add_sculpted_acanthus_leaf(bm, (0, 0), (i / 8.0) * 2.0 * math.pi + math.pi / 8.0, 18.08, 19.26, 0.70, 1.10, 0.29, 0.09, 2)
    add_torus_ring(bm, (0, 0, 19.24), 1.19, 0.078, seg_maj=24, seg_min=8, mat_idx=2)

    # 4. Moulded octagonal abacus + upper vault tas-de-charge (19.28 -> 23.20 m)
    add_cyl(bm, (0, 0, 19.28), (0, 0, 19.54), 1.24, 1.38, 8, 1)
    add_cyl(bm, (0, 0, 19.54), (0, 0, 19.78), 1.44, 1.44, 8, 1)
    add_cyl(bm, (0, 0, 19.78), (0, 0, 19.96), 1.44, 1.16, 8, 1)
    add_cyl(bm, (0, 0, 19.96), (0, 0, 23.20), 0.76, 0.92, 12, 1)
    for k in range(4):
        a = k * math.pi * 0.5
        add_cyl(bm, (math.cos(a) * 0.52, math.sin(a) * 0.52, 19.92),
                (math.cos(a) * 0.78, math.sin(a) * 0.78, 23.25), 0.20, 0.28, 8, 1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, TILE_METERS)
    mesh = bpy.data.meshes.new("V3_PierSlender")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V3_PierSlender", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_floor_dais_altar(mats):
    """88m x 76m sweeping flagstone sanctuary plaza + monumental 5-step dais (12m ahead of apse wall!)
    + wide 14.2m deep open combat plaza + low broken foreground corner curbs + carved Gothic altar."""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    # 1. Vast flat weathered flagstone floor (X: -44..+44, Blender Y: -44..+32 -> Godot Z: -32..+44!)
    add_box(bm, (0.0, -6.0, -0.30), (88.0, 76.0, 0.60), mat_idx=8, bevel_w=0.0)

    # 2. Broad 5-step monumental weathered altar dais (altar center at Blender Y = +2.20 m -> Godot Z = -2.20 m!)
    #    Leaves a HUGE 12.0 m deep misty choir space behind altar to the apse wall (Y = +14.20 m)!
    #    Bottom front step hits Blender Y = -1.80 m (Godot Z = +1.80 m) -> 14.2 m open plaza to curb (Z = +16.0 m)!
    dais_y_back = 6.20
    steps = [
        (23.40, -1.80, 0.20, 0.20),
        (21.40, -1.16, 0.40, 0.20),
        (19.40, -0.52, 0.60, 0.20),
        (17.40,  0.12, 0.80, 0.20),
        (15.40,  0.76, 1.00, 0.20),
    ]
    for w, yf, zt, sh in steps:
        depth = dais_y_back - yf
        add_box(bm, (0.0, 0.5 * (dais_y_back + yf), zt - sh * 0.5), (w, depth, sh), mat_idx=1, bevel_w=0.024)
    # Subtle rear choir sanctuary pavement step connecting back toward apse wall (Y = 6.2 .. 14.2 m!)
    add_box(bm, (0.0, 10.20, 0.16), (25.6, 8.20, 0.32), mat_idx=8, bevel_w=0.02)

    # 3. Broken low carved stone foreground parapet curbs ONLY at far bottom-left & bottom-right corners
    #    (Blender Y = -16.0 m -> Godot Z = +16.0 m, wide open 14.6 m center sightline!)
    curb_y = -16.0
    rng = random.Random(77)
    for sx in (-1.0, 1.0):
        blocks = [
            (7.6, 1.25, 0.30), (8.9, 1.38, 0.46), (10.35, 1.45, 0.60),
            (11.85, 1.50, 0.72), (13.4, 1.55, 0.68), (15.0, 1.60, 0.58), (16.6, 1.55, 0.48),
        ]
        for bx, bw, bh in blocks:
            add_box(
                bm,
                (sx * bx, curb_y + rng.uniform(-0.10, 0.10), bh * 0.5),
                (bw, 1.18, bh), 1, 0.03,
                (rng.uniform(-0.02, 0.02), rng.uniform(-0.025, 0.025), rng.uniform(-0.04, 0.04))
            )
        add_box(bm, (sx * 6.75, curb_y + 0.22, 0.11), (0.72, 0.56, 0.22), 1, 0.022, (0.03, -0.04, sx * 0.22))

    # 4. Monumental Carved Gothic Blind-Tracery Altar (scaled harmoniously to grand choir!)
    ay = 2.20
    az0 = 1.00
    alt_w, alt_d = 6.20, 1.82  # top mensa at Z = 2.86 m!
    add_box(bm, (0.0, ay, az0 + 0.14), (alt_w + 0.42, alt_d + 0.34, 0.28), 1, 0.028)
    add_box(bm, (0.0, ay, az0 + 0.31), (alt_w + 0.20, alt_d + 0.18, 0.11), 1, 0.02)
    add_box(bm, (0.0, ay, az0 + 0.99), (alt_w - 0.18, alt_d - 0.20, 1.26), 0, 0.018)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (alt_w * 0.5 - 0.15), ay + sy * (alt_d * 0.5 - 0.12)
            add_box(bm, (px, py, az0 + 0.99), (0.35, 0.30, 1.28), 1, 0.02)
            add_box(bm, (px, py, az0 + 1.58), (0.41, 0.36, 0.09), 2, 0.012)

    fy = ay - alt_d * 0.5 + 0.07
    for nx in [-2.36, -1.56, -0.78, 0.78, 1.56, 2.36]:
        ap = [(nx + px, fy - 0.05, pz) for px, pz in arch_outline_xz(0.0, 0.32, az0 + 0.42, 1.08, ARCH_GOTHIC, n_arch=8)]
        add_swept_rib(bm, ap[2:-2], 0.055, 0.068, 1, 6)
        add_cyl(bm, (nx, fy - 0.02, az0 + 0.42), (nx, fy - 0.02, az0 + 1.18), 0.026, 0.026, 6, 2)
    for cx in [-2.74, -1.96, -1.17, -0.45, 0.45, 1.17, 1.96, 2.74]:
        add_cyl(bm, (cx, fy - 0.06, az0 + 0.40), (cx, fy - 0.06, az0 + 1.48), 0.050, 0.044, 8, 1)
        add_cyl(bm, (cx, fy - 0.06, az0 + 1.45), (cx, fy - 0.06, az0 + 1.56), 0.052, 0.080, 8, 2)

    mz, my = az0 + 0.99, fy - 0.11
    add_torus_ring(bm, (0.0, my, mz), 0.48, 0.052, (math.pi * 0.5, 0, 0), 24, 6, 2)
    add_torus_ring(bm, (0.0, my - 0.012, mz), 0.28, 0.032, (math.pi * 0.5, 0, 0), 18, 6, 2)
    for k in range(8):
        a = k * math.pi * 0.25
        ro = 0.58 if (k % 2 == 0) else 0.42
        add_cyl(bm, (0, my - 0.012, mz), (math.cos(a) * ro, my - 0.012, mz + math.sin(a) * ro), 0.032, 0.010, 6, 2)
    add_cyl(bm, (0, my + 0.01, mz), (0, my - 0.055, mz), 0.14, 0.10, 12, 11)

    add_box(bm, (0.0, ay, az0 + 1.66), (alt_w + 0.25, alt_d + 0.22, 0.11), 2, 0.015)
    add_box(bm, (0.0, ay, az0 + 1.78), (alt_w + 0.62, alt_d + 0.50, 0.16), 1, 0.028)
    add_box(bm, (0.0, ay + 0.12, az0 + 1.90), (3.85, 1.10, 0.10), 1, 0.018)  # altar relic plinth top Z = 2.95 m!

    # Twin draped UV-mapped embroidered liturgical altar cloth runners
    for sx in (-1.0, 1.0):
        rx, rw = sx * 1.86, 0.41
        y_drape = ay - alt_d * 0.5 - 0.28
        z_t, z_b = az0 + 1.87, az0 + 0.30
        nu, nv = 4, 6
        cg = [[(bm.verts.new((rx + (iu / nu - 0.5) * 2.0 * rw,
                              y_drape - math.sin((iu / nu) * math.pi * 3.0) * 0.03 * math.sin((iv / nv) * math.pi),
                              z_t - (iv / nv) * (z_t - z_b))), iu / nu, 1.0 - iv / nv)
               for iu in range(nu + 1)] for iv in range(nv + 1)]
        for iv in range(nv):
            for iu in range(nu):
                (v00, u00, w00), (v10, u10, w10) = cg[iv][iu], cg[iv][iu + 1]
                (v11, u11, w11), (v01, u01, w01) = cg[iv + 1][iu + 1], cg[iv + 1][iu]
                f = bm.faces.new((v01, v11, v10, v00))
                f.material_index = 10; f.smooth = True
                for lp, uu, ww in zip(f.loops, [u01, u11, u10, u00], [w01, w11, w10, w00]):
                    lp[uv_lay].uv = (uu, ww)
        add_box(bm, (rx, ay, z_t - 0.005), (rw * 1.98, alt_d + 0.54, 0.03), 10, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.material_index == 10 and abs(f.normal.y) > 0.7 and f.normal.y > 0.0:
            f.normal_flip()
    apply_metric_box_uv(bm, TILE_METERS, skip_mats=(10,))
    mesh = bpy.data.meshes.new("V3_FloorDaisAltar")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V3_FloorDaisAltar", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_prop_armillary(mats):
    """Ancient bronze-gold Astral Armillary Sphere (scaled harmoniously to grand altar, H ~ 4.4 m!)."""
    bm = bmesh.new()
    s = 1.24
    add_cyl(bm, (0, 0, 0.00), (0, 0, 0.14 * s), 0.76 * s, 0.66 * s, 12, 2)
    add_cyl(bm, (0, 0, 0.14 * s), (0, 0, 0.28 * s), 0.56 * s, 0.36 * s, 12, 2)
    add_cyl(bm, (0, 0, 0.28 * s), (0, 0, 0.66 * s), 0.20 * s, 0.14 * s, 12, 2)
    add_torus_ring(bm, (0, 0, 0.48 * s), 0.22 * s, 0.055 * s, seg_maj=16, seg_min=6, mat_idx=2)
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0) + math.pi / 6.0
        pts = [(math.cos(a) * r * s, math.sin(a) * r * s, z * s) for r, z in [(0.78, 0.05), (0.56, 0.28), (0.26, 0.58), (0.14, 0.76)]]
        add_swept_rib(bm, pts, 0.055 * s, 0.055 * s, 2, 6)
    cz = 2.04 * s
    yoke = [(math.cos(a) * 1.38 * s, 0.0, cz + math.sin(a) * 1.38 * s) for a in [math.radians(-155 + k * 13.0) for k in range(11)]]
    add_swept_rib(bm, yoke, 0.068 * s, 0.088 * s, 2, 6)
    for mr, minr, reul, fb, nb in [
        (1.30, 0.068, (math.pi * 0.5, 0.0, 0.06),   1.45, 16),
        (1.16, 0.058, (0.34, 0.28, 0.12),           1.65, 12),
        (1.04, 0.042, (math.pi * 0.5, 0.76, -0.35), 1.15,  8),
        (0.92, 0.036, (-0.52, -0.44, 0.40),         1.10,  8),
        (1.36, 0.045, (0.04, 0.0, 0.0),             1.35, 12),
    ]:
        add_torus_ring(bm, (0, 0, cz), mr * s, minr * s, reul, 40, 8, 2, fb)
        rmat = Euler(reul, "XYZ").to_matrix()
        for k in range(nb):
            th = (k / float(nb)) * 2.0 * math.pi
            d = rmat @ Vector((math.cos(th), math.sin(th), 0.0))
            p0 = Vector((0, 0, cz)) + d * ((mr + minr * 0.65) * s)
            p1 = Vector((0, 0, cz)) + d * ((mr + minr * (2.5 if k % 4 == 0 else 1.5)) * s)
            add_cyl(bm, p0, p1, 0.030 * s, 0.008 * s, 6, 2)
    ret = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.58 * s, matrix=Matrix.Translation((0, 0, cz)))
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = 11; f.smooth = True
    add_torus_ring(bm, (0, 0, cz), 0.588 * s, 0.018 * s, (0.28, 0.20, 0.0), 32, 6, 2)
    add_torus_ring(bm, (0, 0, cz), 0.588 * s, 0.015 * s, (math.pi * 0.5, 0.25, 0.0), 32, 6, 2)
    ax_dir = Vector((0.18, 0.06, 0.98)).normalized()
    c_v = Vector((0, 0, cz))
    add_cyl(bm, c_v - ax_dir * (1.44 * s), c_v + ax_dir * (1.72 * s), 0.028 * s, 0.010 * s, 8, 2)
    add_cyl(bm, (0, 0, cz + 1.30 * s), (0, 0, cz + 1.88 * s), 0.046 * s, 0.008 * s, 8, 2)
    add_box(bm, (0, 0, cz + 1.52 * s), (0.34 * s, 0.04 * s, 0.06 * s), 2, 0.008)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.4)
    mesh = bpy.data.meshes.new("V3_PropArmillary")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V3_PropArmillary", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_prop_candelabra(mats):
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.16), 0.34, 0.16, 10, 2)
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0)
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in [(0.52, 0.02), (0.36, 0.18), (0.12, 0.36)]]
        add_swept_rib(bm, pts, 0.036, 0.036, 3, 6)
    add_cyl(bm, (0, 0, 0.14), (0, 0, 2.38), 0.062, 0.038, 10, 3)
    for kz, kr in [(0.42, 0.11), (1.18, 0.095), (1.88, 0.105), (2.28, 0.12)]:
        add_torus_ring(bm, (0, 0, kz), kr * 0.72, kr * 0.42, seg_maj=14, seg_min=6, mat_idx=2)
    for ax, az, ch in [(0.0, 2.52, 0.46), (-0.34, 2.40, 0.36), (0.34, 2.40, 0.36), (-0.66, 2.26, 0.31), (0.66, 2.26, 0.31)]:
        if abs(ax) > 0.01:
            add_swept_rib(bm, [(0, 0, 2.02), (ax * 0.48, 0, 1.94), (ax * 0.88, 0, az - 0.16), (ax, 0, az)], 0.026, 0.026, 2, 6)
        else:
            add_cyl(bm, (0, 0, 2.36), (0, 0, az), 0.042, 0.034, 8, 2)
        add_cyl(bm, (ax, 0, az - 0.04), (ax, 0, az + 0.04), 0.04, 0.125, 10, 2)
        add_cyl(bm, (ax, 0, az + 0.03), (ax, 0, az + 0.03 + ch), 0.042, 0.034, 8, 12)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.0)
    mesh = bpy.data.meshes.new("V3_PropCandelabra")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V3_PropCandelabra", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_prop_banner(mats):
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()
    bw, bh = 2.05, 5.20
    add_cyl(bm, (-bw * 0.62, 0, 0), (bw * 0.62, 0, 0), 0.048, 0.048, 8, 2)
    for sx in (-1.0, 1.0):
        add_cyl(bm, (sx * bw * 0.62, 0, 0), (sx * bw * 0.72, 0, 0), 0.082, 0.018, 8, 2)
    nu, nv = 10, 16
    grid = [[(bm.verts.new(((iu / nu - 0.5) * bw,
                            math.sin((iu / nu) * math.pi * 3.0) * 0.09 * (0.22 + 0.78 * iv / nv) + math.sin((iv / nv) * math.pi * 1.4) * 0.075 * iv / nv,
                            -(iv / nv) * bh)), iu / nu, 1.0 - iv / nv)
             for iu in range(nu + 1)] for iv in range(nv + 1)]
    for iv in range(nv):
        for iu in range(nu):
            (v00, u00, w00), (v10, u10, w10) = grid[iv][iu], grid[iv][iu + 1]
            (v11, u11, w11), (v01, u01, w01) = grid[iv + 1][iu + 1], grid[iv + 1][iu]
            f = bm.faces.new((v01, v11, v10, v00))
            f.material_index = 9; f.smooth = True
            for lp, uu, ww in zip(f.loops, [u01, u11, u10, u00], [w01, w11, w10, w00]):
                lp[uv_lay].uv = (uu, ww)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.material_index == 9 and f.normal.y > 0.0:
            f.normal_flip()
    apply_metric_box_uv(bm, 1.0, skip_mats=(9,))
    mesh = bpy.data.meshes.new("V3_PropBanner")
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new("V3_PropBanner", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = make_materials()
    apse = build_apse_and_aisles(mats)
    vault = build_ribbed_vault(mats)
    spires = build_distant_spires(mats)
    pier = build_pier_slender(mats)
    floor_altar = build_floor_dais_altar(mats)
    armillary = build_prop_armillary(mats)
    candelabra = build_prop_candelabra(mats)
    banner = build_prop_banner(mats)

    finalize_and_export(apse, "v3_apse_and_aisles.glb")
    finalize_and_export(vault, "v3_ribbed_vault.glb")
    finalize_and_export(spires, "v3_distant_spires.glb")
    finalize_and_export(pier, "v3_pier_slender.glb")
    finalize_and_export(floor_altar, "v3_floor_dais_altar.glb")
    finalize_and_export(armillary, "v3_prop_armillary.glb")
    finalize_and_export(candelabra, "v3_prop_candelabra.glb")
    finalize_and_export(banner, "v3_prop_banner.glb")

    pier.location = (-NAVE_PIER_X, BAY_YS[3], 0.0)
    for sx in (-1.0, 1.0):
        for by in BAY_YS[:7]:
            if sx < 0 and abs(by - BAY_YS[3]) < 0.01:
                continue
            dup = pier.copy()
            dup.location = (sx * NAVE_PIER_X, by, 0.0)
            bpy.context.collection.objects.link(dup)
    armillary.location = (0.0, 2.20, 2.95)
    candelabra.location = (-9.2, 0.6, 0.0)
    banner.location = (-5.90, APSE_Y_FRONT - 1.15, 16.0)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[cathedral_v3] saved master 92x76x36m scene -> {OUT_BLEND}")


if __name__ == "__main__":
    main()
