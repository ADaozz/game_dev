"""Build Grand Monumental Open Gothic Cathedral v2 (Heretical Sanctuary / 异神圣堂)
in Blender 4.5.10 LTS for Godot 4.7.2 Forward+ HD-2D rendering.

Architectural scale (100% built space; default hero camera frames ~76-80%!):
  - Total interior span : 56.0 m wide (X: -28..+28) x 44.0 m deep (Blender Y: -26..+18) x 24.2 m tall!
  - Blender Z-up -> Godot Y-up (export_yup=True):
      * Blender +X -> Godot +X (Right)
      * Blender +Z -> Godot +Y (Up)
      * Blender +Y -> Godot -Z (Deep behind altar, away from camera)
      * Blender -Y -> Godot +Z (Toward player camera)
  - Metric UV contract: 1.0 UV unit == 4.00 world meters across ALL stone surfaces
    -> 256x256 px textures yield EXACT 64 px/m unified pixel-art texel density!
  - STRICTLY ZERO iron crossbars / metal frames / industrial grids on any stained-glass lancet!
    Pure stone Gothic archivolts + engaged jamb shafts + traditional organic leaded glass panes.

Exports 7 clean MikkTSpace-tangent modular GLBs into godot/assets/models/cathedral_v2/:
  1. v2_apse_and_aisles.glb   : Recessed triptych apse wall (Blender Y=+5.45..+6.90m, 1.45m deep
                                splayed embrasures, 4 stepped pointed archivolts, engaged jamb
                                colonnettes w/ gilded mini-capitals, gilded spandrel fleur-de-lis
                                crests, exact per-window glass arch fit) + TRUE OPEN VAULTED SIDE
                                AISLES with double-tier Gothic stone traceried windows (quatrefoil
                                oculi + twin sub-lancets, ref: 04/01_scene.png!) + 5 depth bays of
                                longitudinal pointed nave arcade arches!
  2. v2_ribbed_vault.glb      : Soaring 04-style quadripartite ribbed Gothic vault ceiling
                                (Y = 13.4..23.6m, 6 full depth bays): domical severy webbing,
                                transverse pointed ribs, diagonal X-ribs, tiercerons, ridge ribs,
                                gilded carved keystone bosses + side-aisle vaults + subtle asymmetric
                                upper-right clerestory break for 1 restrained diagonal sunbeam.
  3. v2_distant_spires.glb    : Layered exterior silhouetted Gothic cathedral spires, pinnacles &
                                flying buttresses visible through the open side-aisle traceried
                                windows (destroys closed-box stage feeling!).
  4. v2_pier_slender.glb      : Soaring 15.8m slender clustered Gothic pier (~14:1 elegance, core
                                radius 0.56m): chamfered octagonal plinth w/ weathered corner chips,
                                Attic torus/scotia base, 8 smooth bundled shafts (4 cardinal + 4
                                colonnettes), 2 crisp annulet bands, gilded astragal, 16 sculpted
                                curved acanthus leaves in 2 tiers, stepped abacus.
  5. v2_floor_dais_altar.glb  : 58m x 48m broad stone plaza + 4 low wide weathered dais steps
                                (Blender Y=+0.35m -> Godot Z=-0.35m, 5.1m ahead of apse wall!) +
                                broken low carved foreground curb stones framing far bottom corners
                                (wide open center arena!) + carved Gothic blind-tracery altar
                                (ref: 04/02_detail.png: 6 recessed trefoil niches, gilded colonnettes,
                                central radiant Golden Astral Eye / Sun-Wheel, overhanging chipped
                                mensa slab, twin UV-mapped cloth runner drapes!).
  6. v2_prop_armillary.glb    : Ancient esoteric bronze-gold Astral Armillary Sphere (浑天仪:
                                clawed gothic tripod base, 5 nested beveled zodiac rings w/ raised
                                notch bosses & star spikes, dark etched celestial globe w/ inlaid
                                gold meridian/equator bands, slanted axial spire).
  7. v2_prop_candelabra.glb   : Slender forged wrought-iron & antique-gold 5-branch Gothic candelabra
                                with tiered drip cups & tapered ivory wax candles.
  8. v2_prop_banner.glb       : Gracefully rippled UV-mapped hanging sanctuary banner + iron crossbar.

Editable master scene saved to: blender/scenes/heretical_sanctuary_v2.blend
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

OUT_BLEND = r"d:\GameDev\cathedral-demo\blender\scenes\heretical_sanctuary_v2.blend"
OUT_DIR = r"d:\GameDev\cathedral-demo\godot\assets\models\cathedral_v2"
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

TILE_METERS = 4.0  # 1.0 UV == 4.00 m -> 256x256 == exact 64 px/m!

# Exact measured half-width profiles from freshly generated crossbar-free stained-glass masks!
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

# Core apse & bay metric constants (Blender coords: +Y = away from camera = Godot -Z!)
APSE_Y_FRONT = 5.45   # Godot Z = -5.45 m (5.1 m behind altar center!)
APSE_DEPTH = 1.45     # Deep splayed Gothic embrasure (5.45 -> 6.90 m)
APSE_HALF_W = 11.15   # Apse solid stone triptych ends cleanly at X = +/-11.15 -> opens to vaulted side aisles!
APSE_TOP_Z = 17.60    # Rises cleanly into soaring quadripartite vault springing!

NAVE_PIER_X = 10.75   # Wide 21.5 m clear open nave span!
AISLE_MID_X = 17.40   # Side-aisle outer arcade piers!
AISLE_WALL_X = 23.80  # Outer traceried side-aisle window wall (56 m total w/ exterior buttresses!)
AMBUL_WALL_Y = 12.20  # Rear open traceried ambulatory window wall behind side aisles (Godot Z = -12.2 m!)

BAY_YS = [5.20, -0.80, -6.80, -12.80, -18.80, -24.80]  # 6.0 m rhythmic Gothic bays (5 full bays = 30 m!)

# Triptych lancets (exact aspect ratios matching generated stained-glass artworks!)
WIN_SPECS = [
    ("Glass_Left",   -7.35, 1.85, 2.85,  7.45, ARCH_SIDE,   5),  # W=3.70, H=7.45 -> 0.497 (src 0.539)
    ("Glass_Center",  0.00, 2.82, 2.65, 12.15, ARCH_CENTER, 4),  # W=5.64, H=12.15 -> 0.464 (src 0.457)
    ("Glass_Right",  +7.35, 1.85, 2.85,  7.45, ARCH_SIDE,   6),  # W=3.70, H=7.45 -> 0.497 (src 0.506)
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
    """Return ordered list of (x, z) points going up the left jamb, over pointed apex, down right jamb."""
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
    verts = ret["verts"]
    vset = set(verts)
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
    rot = Matrix((x_ax, y_ax, z_ax)).transposed().to_4x4()
    mid = (v0 + v1) * 0.5
    mat = Matrix.Translation(mid) @ rot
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
    """Sweep an octagonal/chamfered stone moulding profile along any 3D polyline."""
    n = len(pts)
    if n < 2:
        return
    pvs = [Vector(p) for p in pts]
    rings = []
    # Profile angles (chamfered gothic rib section)
    prof = []
    for k in range(segs):
        a = (k / float(segs)) * 2.0 * math.pi + math.pi / segs
        prof.append((math.cos(a) * rx, math.sin(a) * ry))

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
        ring = [bm.verts.new(pvs[i] + b1 * px + b2 * py) for px, py in prof]
        rings.append(ring)

    rc = len(rings)
    end = rc if closed else rc - 1
    for i in range(end):
        r0 = rings[i]
        r1 = rings[(i + 1) % rc]
        for k in range(segs):
            kn = (k + 1) % segs
            try:
                f = bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
                f.material_index = mat_idx
                f.smooth = False
            except ValueError:
                pass
    if not closed:
        try:
            f0 = bm.faces.new(rings[0][::-1]); f0.material_index = mat_idx
        except ValueError:
            pass
        try:
            f1 = bm.faces.new(rings[-1]); f1.material_index = mat_idx
        except ValueError:
            pass


def add_torus_ring(bm, center, major_r, minor_r, rot_euler=(0, 0, 0), seg_maj=36, seg_min=8, mat_idx=2, flat_band=1.0):
    c = Vector(center)
    rmat = Euler(rot_euler, "XYZ").to_matrix()
    rings = []
    for i in range(seg_maj):
        th = (i / float(seg_maj)) * 2.0 * math.pi
        ct, st = math.cos(th), math.sin(th)
        radial = Vector((ct, st, 0.0))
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


def add_fleur_crest(bm, cx, y_front, cz, scale=1.0, mat_idx=2):
    """Delicate gilded Gothic fleur-de-lis / diamond spandrel crest (ref: 04/01_scene.png!)."""
    add_cyl(bm, (cx, y_front, cz - 0.65 * scale), (cx, y_front, cz + 0.65 * scale), 0.042 * scale, 0.015 * scale, 6, mat_idx)
    add_cyl(bm, (cx, y_front, cz + 0.05 * scale), (cx, y_front, cz - 0.65 * scale), 0.042 * scale, 0.015 * scale, 6, mat_idx)
    add_cyl(bm, (cx - 0.42 * scale, y_front, cz), (cx + 0.42 * scale, y_front, cz), 0.030 * scale, 0.030 * scale, 6, mat_idx)
    # 4 diamond center boss petals
    for sx, sz in [(-1, 1), (1, 1), (-1, -1), (1, -1)]:
        add_cyl(bm, (cx, y_front, cz), (cx + sx * 0.24 * scale, y_front - 0.02, cz + sz * 0.28 * scale), 0.036 * scale, 0.010 * scale, 6, mat_idx)
    add_box(bm, (cx, y_front - 0.03, cz), (0.14 * scale, 0.08 * scale, 0.14 * scale), mat_idx, 0.01, (0, math.pi * 0.25, 0))


def add_pointed_wall_with_arch_opening(bm, p_center, axis_u, width, height, y_thick, open_hw, open_sill, open_h, curve, mat_wall=0, mat_trim=1, invert_u=False):
    """Build a solid watertight stone wall panel centered horizontally at p_center (base at z=p_center.z)
    spanning width along axis_u, thickness y_thick along axis_v (normal pointing -axis_v), with a clean
    pointed Gothic arched cutout + splayed jamb embrasure + 2 stepped outer stone archivolts!"""
    u = Vector(axis_u).normalized()
    w_up = Vector((0, 0, 1))
    # CRITICAL: w_up.cross(u) points +Y (away from camera) when u = (+1, 0, 0)!
    # So front wall face sits exactly at p_center (sv=0, normal=-v=-Y toward camera) and thickness extends BACK (+v=+Y)!
    v = w_up.cross(u).normalized()
    if invert_u:
        v = -v
    c = Vector(p_center)
    hw_tot = width * 0.5
    z0 = c.z
    z_top = z0 + height

    def pt(su, sv, sz):
        return c + u * su + v * sv + w_up * sz

    # 1. Dado solid wall below sill (z0 .. open_sill)
    if open_sill > z0 + 0.02:
        dsz = open_sill - z0
        vs = [
            bm.verts.new(pt(-hw_tot, 0, z0)), bm.verts.new(pt(hw_tot, 0, z0)),
            bm.verts.new(pt(hw_tot, 0, open_sill)), bm.verts.new(pt(-hw_tot, 0, open_sill)),
            bm.verts.new(pt(-hw_tot, y_thick, z0)), bm.verts.new(pt(hw_tot, y_thick, z0)),
            bm.verts.new(pt(hw_tot, y_thick, open_sill)), bm.verts.new(pt(-hw_tot, y_thick, open_sill)),
        ]
        for q in [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 5, 1, 0), (4, 0, 3, 7), (1, 5, 6, 2)]:
            f = bm.faces.new([vs[i] for i in q])
            f.material_index = mat_wall if q[0] in (0, 5) else mat_trim
        # Chamfered projecting sill ledge on front face
        sil_vs = [
            bm.verts.new(pt(-open_hw - 0.35, -0.18, open_sill - 0.16)),
            bm.verts.new(pt(open_hw + 0.35, -0.18, open_sill - 0.16)),
            bm.verts.new(pt(open_hw + 0.35, -0.18, open_sill + 0.03)),
            bm.verts.new(pt(-open_hw - 0.35, -0.18, open_sill + 0.03)),
            bm.verts.new(pt(-open_hw - 0.35, y_thick + 0.06, open_sill - 0.16)),
            bm.verts.new(pt(open_hw + 0.35, y_thick + 0.06, open_sill - 0.16)),
            bm.verts.new(pt(open_hw + 0.35, y_thick + 0.06, open_sill + 0.03)),
            bm.verts.new(pt(-open_hw - 0.35, y_thick + 0.06, open_sill + 0.03)),
        ]
        for q in [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 5, 1, 0), (4, 0, 3, 7), (1, 5, 6, 2)]:
            f = bm.faces.new([sil_vs[i] for i in q]); f.material_index = mat_trim

    # 2. Inner opening contour & outer rectangular boundary mapped strip-by-strip (100% manifold quads!)
    in_pts = arch_outline_xz(0.0, open_hw, open_sill, open_h, curve, expand=0.0, n_arch=14)
    # Build matching outer frame points along left edge -> top edge -> right edge
    out_pts = []
    n_p = len(in_pts)
    mid_i = n_p // 2
    for i, (ix, iz) in enumerate(in_pts):
        if i == mid_i:
            out_pts.append((0.0, z_top))
        elif i < mid_i:
            # Left half: vertical below spring, then sweep cleanly across top border!
            t = i / float(mid_i)
            if iz < open_sill + open_h * 0.68:
                out_pts.append((-hw_tot, iz))
            else:
                tt = (iz - (open_sill + open_h * 0.68)) / max(open_h * 0.32, 0.01)
                ox = -hw_tot * (1.0 - tt * 0.96)
                out_pts.append((ox, z_top))
        else:
            ox, oz = out_pts[n_p - 1 - i]
            out_pts.append((-ox, oz))

    vf_in = [bm.verts.new(pt(ix, 0.0, iz)) for ix, iz in in_pts]
    vf_out = [bm.verts.new(pt(ox, 0.0, oz)) for ox, oz in out_pts]
    vb_in = [bm.verts.new(pt(ix * 0.94, y_thick, iz - 0.02)) for ix, iz in in_pts]  # subtle inward Gothic splay!
    vb_out = [bm.verts.new(pt(ox, y_thick, oz)) for ox, oz in out_pts]

    for i in range(n_p - 1):
        # Front wall spandrel face (normal pointing -v toward viewer!)
        try:
            f_fr = bm.faces.new((vf_out[i], vf_in[i], vf_in[i + 1], vf_out[i + 1]))
            f_fr.material_index = mat_wall
        except ValueError:
            pass
        # Back wall face (+v)
        try:
            f_bk = bm.faces.new((vb_in[i], vb_out[i], vb_out[i + 1], vb_in[i + 1]))
            f_bk.material_index = mat_wall
        except ValueError:
            pass
        # Deep splayed jamb / intrados reveal connecting front -> back
        try:
            f_jm = bm.faces.new((vf_in[i], vb_in[i], vb_in[i + 1], vf_in[i + 1]))
            f_jm.material_index = mat_trim
        except ValueError:
            pass
        # Outer rim cap connecting front outer -> back outer
        try:
            f_rm = bm.faces.new((vb_out[i], vf_out[i], vf_out[i + 1], vb_out[i + 1]))
            f_rm.material_index = mat_wall
        except ValueError:
            pass

    # Cap bottom left & right corner jamb pockets at open_sill
    for i_idx, flip in [(0, False), (n_p - 1, True)]:
        try:
            q = (vf_out[i_idx], vb_out[i_idx], vb_in[i_idx], vf_in[i_idx])
            f = bm.faces.new(q[::-1] if flip else q); f.material_index = mat_trim
        except ValueError:
            pass

    return u, v


def add_open_traceried_lancet(bm, p_center, axis_u, width, height, y_thick, mat_wall=0, mat_trim=1, mat_gold=2, double_tier=True):
    """Build 04/01_scene.png style OPEN Gothic stone traceried side-aisle window bay
    (lower sub-lancets + upper pointed arch with twin mullions & carved quatrefoil/rose oculus!)
    showing luminous atmospheric sky & distant Gothic spires right through the carved stone!"""
    u = Vector(axis_u).normalized()
    w_up = Vector((0, 0, 1))
    v = w_up.cross(u).normalized()  # +v extends outward away from nave interior!
    c = Vector(p_center)

    def pt(su, sv, sz):
        return c + u * su + v * sv + w_up * sz

    if double_tier:
        # Lower arcade tier (0.0 -> 5.55 m) with twin open pointed sub-arches seated solidly into sill!
        tier_h = 5.55
        add_pointed_wall_with_arch_opening(
            bm, c, u, width, tier_h, y_thick,
            open_hw=width * 0.35, open_sill=0.55, open_h=4.35, curve=ARCH_GOTHIC,
            mat_wall=mat_wall, mat_trim=mat_trim
        )
        m_y = y_thick * 0.48
        # Central stone mullion grounded solidly from sill to lower arch apex
        add_cyl(bm, pt(0, m_y, 0.50), pt(0, m_y, 4.92), 0.13, 0.12, 8, mat_trim)
        for sx in (-1.0, 1.0):
            s_hw = width * 0.175
            sub_pts = [pt(sx * s_hw + px, m_y, pz) for px, pz in arch_outline_xz(0, s_hw, 0.55, 3.65, ARCH_GOTHIC, n_arch=9)]
            add_swept_rib(bm, sub_pts[2:-2], 0.095, 0.13, mat_trim, 6)
        # Molded outer archivolt framing lower opening
        lo_ar = [pt(px, -0.06, pz) for px, pz in arch_outline_xz(0, width * 0.35 + 0.10, 0.55, 4.42, ARCH_GOTHIC, n_arch=10)]
        add_swept_rib(bm, lo_ar, 0.13, 0.16, mat_trim, 6)

        # Horizontal carved gallery transom band between lower & upper tier
        band_c = c + v * (y_thick * 0.46) + w_up * tier_h
        add_swept_rib(bm, [band_c - u * (width * 0.52), band_c + u * (width * 0.52)], 0.28, y_thick * 0.62, mat_trim, 6)

        # Upper soaring traceried clerestory/aisle window (5.55 -> height)
        up_h = height - tier_h
        up_open_hw = width * 0.39
        up_open_h = up_h - 1.05
        z_sill = tier_h + 0.25
        add_pointed_wall_with_arch_opening(
            bm, c + w_up * tier_h, u, width, up_h, y_thick,
            open_hw=up_open_hw, open_sill=z_sill, open_h=up_open_h, curve=ARCH_GOTHIC,
            mat_wall=mat_wall, mat_trim=mat_trim
        )
        # Molded outer archivolt ring on upper window
        ar_pts = [pt(px, -0.08, pz) for px, pz in arch_outline_xz(0, up_open_hw + 0.12, z_sill, up_open_h + 0.12, ARCH_GOTHIC, n_arch=12)]
        add_swept_rib(bm, ar_pts, 0.15, 0.18, mat_trim, 6)

        # Crisp grounded stone mullions + twin pointed sub-lancets + carved quatrefoil rose oculus (04/01_scene.png!)
        z_spr = z_sill + up_open_h * 0.62
        add_cyl(bm, pt(0, m_y, z_sill - 0.05), pt(0, m_y, z_spr), 0.125, 0.115, 8, mat_trim)
        for sx in (-1.0, 1.0):
            s_hw = up_open_hw * 0.49
            s_pts = [pt(sx * s_hw + px, m_y, pz) for px, pz in arch_outline_xz(0, s_hw, z_sill, up_open_h * 0.65, ARCH_GOTHIC, n_arch=9)]
            # Keep full vertical jamb segments all the way down to z_sill so NOTHING floats!
            add_swept_rib(bm, s_pts, 0.095, 0.13, mat_trim, 6)
        # Upper rose oculus ring tied solidly to twin sub-lancets & outer pointed apex!
        oc_z = z_sill + up_open_h * 0.75
        oc_r = up_open_hw * 0.34
        oc_pts = [pt(math.cos(a) * oc_r, m_y, oc_z + math.sin(a) * oc_r) for a in [k * 2 * math.pi / 18.0 for k in range(18)]]
        add_swept_rib(bm, oc_pts, 0.095, 0.12, mat_trim, 6, closed=True)
        # Top tie bar to pointed apex & side tie bars to outer arch
        add_cyl(bm, pt(0, m_y, oc_z + oc_r * 0.90), pt(0, m_y, z_sill + up_open_h + 0.05), 0.08, 0.08, 6, mat_trim)
        add_cyl(bm, pt(0, m_y, z_spr - 0.1), pt(0, m_y, oc_z - oc_r * 0.85), 0.09, 0.09, 6, mat_trim)
        for k in range(4):
            ang = k * math.pi * 0.5 + math.pi * 0.25
            lx, lz = math.cos(ang) * oc_r * 0.42, math.sin(ang) * oc_r * 0.42
            add_cyl(bm, pt(math.cos(ang) * oc_r * 0.98, m_y, oc_z + math.sin(ang) * oc_r * 0.98),
                    pt(lx, m_y, oc_z + lz), 0.068, 0.036, 6, mat_trim)
        # Center tiny quatrefoil ring boss
        c_pts = [pt(math.cos(a) * (oc_r * 0.26), m_y, oc_z + math.sin(a) * (oc_r * 0.26)) for a in [k * 2 * math.pi / 12.0 for k in range(12)]]
        add_swept_rib(bm, c_pts, 0.05, 0.08, mat_trim, 6, closed=True)
        # Small upper side trefoil tie rings anchored neatly between oculus & outer arch!
        for sx in (-1.0, 1.0):
            tx, tz, tr = sx * up_open_hw * 0.46, z_sill + up_open_h * 0.60, up_open_hw * 0.15
            t_pts = [pt(tx + math.cos(a) * tr, m_y, tz + math.sin(a) * tr) for a in [k * 2 * math.pi / 12.0 for k in range(12)]]
            add_swept_rib(bm, t_pts, 0.068, 0.095, mat_trim, 6, closed=True)
    else:
        add_pointed_wall_with_arch_opening(
            bm, c, u, width, height, y_thick,
            open_hw=width * 0.38, open_sill=0.8, open_h=height - 2.0, curve=ARCH_GOTHIC,
            mat_wall=mat_wall, mat_trim=mat_trim
        )


def finalize_and_export(obj, glb_name: str):
    """Apply EDGE_SPLIT + TRIANGULATE (min_vertices=5 -> zero glTF tangent warnings!) and export GLB."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    mod_es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    mod_es.split_angle = math.radians(48.0)
    mod_es.use_edge_sharp = True
    bpy.ops.object.modifier_apply(modifier=mod_es.name)

    mod_tri = obj.modifiers.new("TriNgons", "TRIANGULATE")
    mod_tri.min_vertices = 5
    bpy.ops.object.modifier_apply(modifier=mod_tri.name)

    out_path = os.path.join(OUT_DIR, glb_name)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_normals=True,
        export_tangents=True,
        export_texcoords=True,
        export_materials="EXPORT",
    )
    tri_cnt = sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)
    print(f"[cathedral_v2] exported {glb_name:26s} | tris={tri_cnt:7,d} | size={os.path.getsize(out_path)//1024:4d} KB")


def make_materials():
    return [
        ensure_mat("Mat_Wall_Ashlar",   (0.36, 0.36, 0.42, 1.0), 0.85, 0.0),   # 0
        ensure_mat("Mat_Carved_Stone",  (0.46, 0.45, 0.50, 1.0), 0.76, 0.0),   # 1
        ensure_mat("Mat_Antique_Gold",  (0.62, 0.49, 0.28, 1.0), 0.44, 0.78),  # 2
        ensure_mat("Mat_Wrought_Iron",  (0.16, 0.16, 0.22, 1.0), 0.48, 0.82),  # 3
        ensure_mat("Mat_Glass_Center",  (0.75, 0.62, 0.90, 1.0), 0.12, 0.0),   # 4
        ensure_mat("Mat_Glass_Left",    (0.62, 0.58, 0.92, 1.0), 0.12, 0.0),   # 5
        ensure_mat("Mat_Glass_Right",   (0.68, 0.58, 0.90, 1.0), 0.12, 0.0),   # 6
        ensure_mat("Mat_Pier_Stone",    (0.42, 0.42, 0.48, 1.0), 0.72, 0.0),   # 7
        ensure_mat("Mat_Floor_Stone",   (0.38, 0.38, 0.44, 1.0), 0.78, 0.0),   # 8
        ensure_mat("Mat_Banner_Cloth",  (0.36, 0.22, 0.42, 1.0), 0.88, 0.0),   # 9
        ensure_mat("Mat_Altar_Cloth",   (0.34, 0.20, 0.40, 1.0), 0.88, 0.0),   # 10
        ensure_mat("Mat_Celestial_Orb", (0.14, 0.12, 0.22, 1.0), 0.38, 0.45),  # 11
        ensure_mat("Mat_Wax_Candle",    (0.92, 0.86, 0.72, 1.0), 0.62, 0.0),   # 12
        ensure_mat("Mat_Distant_Spire", (0.28, 0.30, 0.40, 1.0), 0.95, 0.0),   # 13
    ]


def attach_mats(obj, mats):
    for m in mats:
        obj.data.materials.append(m)


def build_apse_and_aisles(mats):
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    # 1. Three monumental apse triptych wall bays (manifold front normals strictly -Y toward camera!)
    bay_defs = [
        # (bay_cx, bay_width, win_spec_idx)
        (-7.60, 7.10, 0),   # X = -11.15 .. -4.05 (holds Left lancet at -7.35, hw=1.85 -> -9.20..-5.50!)
        ( 0.00, 8.10, 1),   # X =  -4.05 .. +4.05 (holds Center lancet at 0.0, hw=2.82 -> -2.82..+2.82!)
        (+7.60, 7.10, 2),   # X =  +4.05 .. +11.15 (holds Right lancet at +7.35, hw=1.85 -> +5.50..+9.20!)
    ]
    for bcx, bw, wi in bay_defs:
        wname, wcx, whw, wsill, wh, curve, gmat = WIN_SPECS[wi]
        # Center bay directly over window center, pad outer edge neatly so joins are watertight at X=+/-4.05!
        p_c = Vector((wcx, APSE_Y_FRONT, 0.0))
        add_pointed_wall_with_arch_opening(
            bm, p_c, Vector((1, 0, 0)), bw, APSE_TOP_Z, APSE_DEPTH,
            open_hw=whw, open_sill=wsill, open_h=wh, curve=curve,
            mat_wall=0, mat_trim=1
        )
        # 4 deep concentric stepped pointed stone archivolt mouldings (04/01_scene.png cathedral richness!)
        for st_i, (exp, y_off, rx, ry) in enumerate([
            (0.05, 0.92, 0.13, 0.14),
            (0.20, 0.56, 0.16, 0.18),
            (0.39, 0.24, 0.18, 0.20),
            (0.60, -0.05, 0.17, 0.20),
        ]):
            pts_3d = [(px, APSE_Y_FRONT + y_off, pz) for px, pz in arch_outline_xz(wcx, whw, wsill, wh, curve, expand=exp, n_arch=16)]
            add_swept_rib(bm, pts_3d, rx, ry, mat_idx=1, segs=6)

        # Engaged slender jamb colonnettes + delicate antique-gold mini-capitals on BOTH window sides!
        z_spr = wsill + wh * 0.55
        for side in (-1.0, 1.0):
            for exp_j, y_j, rad_j in [(0.16, 0.66, 0.085), (0.38, 0.30, 0.105)]:
                jx = wcx + side * (whw + exp_j)
                add_cyl(bm, (jx, APSE_Y_FRONT + y_j, wsill + 0.02), (jx, APSE_Y_FRONT + y_j, z_spr - 0.18), rad_j, rad_j * 0.94, 8, 7)
                # Mini plinth + gilded foliate capital ring
                add_cyl(bm, (jx, APSE_Y_FRONT + y_j, wsill), (jx, APSE_Y_FRONT + y_j, wsill + 0.18), rad_j * 1.4, rad_j * 1.15, 8, 1)
                add_cyl(bm, (jx, APSE_Y_FRONT + y_j, z_spr - 0.22), (jx, APSE_Y_FRONT + y_j, z_spr + 0.04), rad_j * 1.05, rad_j * 1.65, 8, 2)
                add_box(bm, (jx, APSE_Y_FRONT + y_j, z_spr + 0.09), (rad_j * 3.4, rad_j * 3.4, 0.10), 1, 0.015)

        # Tall overarching framing blind Gothic hood-arch rising above each flanking window (like 04/01_scene.png!)
        if wi in (0, 2):
            frame_pts = [(px, APSE_Y_FRONT - 0.14, pz) for px, pz in arch_outline_xz(wcx, 2.75, 0.0, 14.95, ARCH_GOTHIC, expand=0.0, n_arch=14)]
            add_swept_rib(bm, frame_pts[3:-3], 0.22, 0.26, mat_idx=1, segs=6)
            # Gilded Gothic fleur-de-lis spandrel crest right between window apex & grand hood-arch!
            add_fleur_crest(bm, wcx, APSE_Y_FRONT - 0.10, wsill + wh + 2.35, scale=1.18, mat_idx=2)
        else:
            # Grand soaring hood-arch framing the Center Astral Deity lancet + subtle gilded keystone finial!
            frame_pts = [(px, APSE_Y_FRONT - 0.18, pz) for px, pz in arch_outline_xz(wcx, 3.65, 0.0, 16.55, ARCH_GOTHIC, expand=0.0, n_arch=16)]
            add_swept_rib(bm, frame_pts[3:-3], 0.26, 0.30, mat_idx=1, segs=6)
            add_fleur_crest(bm, wcx, APSE_Y_FRONT - 0.16, wsill + wh + 1.05, scale=0.88, mat_idx=2)

        # Recessed PURE TRADITIONAL LEADED STAINED-GLASS PANE (ZERO iron crossbars! Oversized by +2% tucked inside inner stone rabbet!)
        gy = APSE_Y_FRONT + APSE_DEPTH - 0.16
        gw_pad = whw * 1.02
        gh_pad = wh * 1.015
        gs_pad = wsill - 0.04
        # Subdivided quad grid (1x1 exact UV: u=0..1 left-to-right, v=0..1 bottom-to-top; Godot flips V -> map top=1!)
        v0 = bm.verts.new((wcx - gw_pad, gy, gs_pad))
        v1 = bm.verts.new((wcx + gw_pad, gy, gs_pad))
        v2 = bm.verts.new((wcx + gw_pad, gy, gs_pad + gh_pad))
        v3 = bm.verts.new((wcx - gw_pad, gy, gs_pad + gh_pad))
        fg = bm.faces.new((v0, v1, v2, v3))
        fg.material_index = gmat
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for lp, uvc in zip(fg.loops, uvs):
            lp[uv_lay].uv = uvc

        # Subtle dado horizontal stone stringcourse & plinth moulding across base of apse wall
        add_box(bm, (wcx, APSE_Y_FRONT - 0.08, 0.36), (bw + 0.08, 0.28, 0.72), 1, 0.025)
        add_box(bm, (wcx, APSE_Y_FRONT - 0.10, wsill - 0.28), (bw + 0.08, 0.26, 0.24), 1, 0.02)

    # Watertight tiny seam-fillers between center bay (+/-4.05) and side bays (-7.35+3.55=-3.80 -> overlap 0.25m)
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * 4.05, APSE_Y_FRONT + APSE_DEPTH * 0.5, APSE_TOP_Z * 0.5), (0.85, APSE_DEPTH + 0.04, APSE_TOP_Z), 0, 0.0)
        # Tall engaged intermediate clustered wall-piers separating Center from Left & Right lancets (ref: 04/01_scene.png!)
        px = sx * 4.18
        py = APSE_Y_FRONT - 0.22
        add_box(bm, (px, py, 0.65), (1.06, 0.85, 1.30), 1, 0.03)
        for ox, oy, rad in [(0.0, -0.24, 0.24), (-0.28, -0.06, 0.18), (0.28, -0.06, 0.18), (-0.42, 0.12, 0.13), (0.42, 0.12, 0.13)]:
            add_cyl(bm, (px + ox, py + oy, 1.28), (px + ox, py + oy, 12.15), rad, rad * 0.96, 10, 7)
            for az in (5.2, 8.8):
                add_cyl(bm, (px + ox, py + oy, az - 0.07), (px + ox, py + oy, az + 0.07), rad * 1.15, rad * 1.15, 10, 1)
        # Gilded acanthus capital crown on engaged apse pier
        add_cyl(bm, (px, py - 0.08, 12.12), (px, py - 0.08, 12.28), 0.50, 0.54, 12, 2)
        add_cyl(bm, (px, py - 0.08, 12.26), (px, py - 0.08, 13.05), 0.48, 0.78, 12, 2)
        for k in range(10):
            a = (k / 10.0) * math.pi + math.pi  # front hemisphere toward -Y!
            lx, ly = px + math.cos(a) * 0.52, py - 0.08 + math.sin(a) * 0.42
            add_cyl(bm, (lx * 0.98 + px * 0.02, ly, 12.30), (px + math.cos(a) * 0.82, py - 0.08 + math.sin(a) * 0.68, 12.98), 0.11, 0.045, 6, 2)
        add_box(bm, (px, py - 0.10, 13.22), (1.58, 1.18, 0.34), 1, 0.03)
        # Upper vault shaft continuing from abacus into soaring vault ribs!
        add_cyl(bm, (px, py - 0.12, 13.38), (px, py - 0.12, APSE_TOP_Z), 0.22, 0.22, 8, 1)

    # Outer apse stone pier jambs at X = +/-11.05 closing apse cleanly before opening into side aisles!
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * 11.00, APSE_Y_FRONT + APSE_DEPTH * 0.5, APSE_TOP_Z * 0.5), (0.85, APSE_DEPTH + 0.04, APSE_TOP_Z), 0, 0.02)

    # 2. TRUE OPEN VAULTED SIDE AISLES — Rear Ambulatory Open Double-Tier Traceried Windows (ref: 04/01_scene.png!)
    # Placed behind the apse line at Blender Y = AMBUL_WALL_Y (+12.2m) from X = +/-11.1 to +/-24.1m!
    # Also add arched side-aisle opening portals at Y = APSE_Y_FRONT (+5.45m) so you peer deeply through TWO layers of Gothic arches!
    for sx in (-1.0, 1.0):
        # Foreground ambulatory transverse open archway at Y = +5.45m (X = 11.1 .. 17.5 and 17.5 .. 23.9)
        for ax_c, aw in [(sx * 14.25, 6.30), (sx * 20.60, 6.40)]:
            add_pointed_wall_with_arch_opening(
                bm, Vector((ax_c, APSE_Y_FRONT, 0.0)), Vector((1, 0, 0)), aw, 15.8, 0.95,
                open_hw=aw * 0.40, open_sill=0.0, open_h=12.6, curve=ARCH_GOTHIC,
                mat_wall=0, mat_trim=1
            )
            ar_p = [(px, APSE_Y_FRONT - 0.08, pz) for px, pz in arch_outline_xz(ax_c, aw * 0.40 + 0.16, 0.0, 12.78, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, ar_p[3:-3], 0.19, 0.22, 1, 6)

        # Deep rear open double-tier Gothic TRACERIED window wall (Y = +12.2m) letting luminous sky & spires shine in!
        for wx_c, ww in [(sx * 13.80, 5.40), (sx * 19.20, 5.40), (sx * 24.40, 5.10)]:
            add_open_traceried_lancet(
                bm, Vector((wx_c, AMBUL_WALL_Y, 0.0)), Vector((1, 0, 0)),
                width=ww, height=15.6, y_thick=0.85, mat_wall=0, mat_trim=1, mat_gold=2, double_tier=True
            )
            # Slender buttress pier between traceried ambulatory windows
            bx = wx_c + sx * (ww * 0.5)
            add_box(bm, (bx, AMBUL_WALL_Y + 0.45, 7.8), (0.68, 1.35, 15.6), 1, 0.025)

        # Solid flank bridge returning from apse edge X=+/-10.95 back to ambulatory wall Y=12.2 (with open arch!)
        add_pointed_wall_with_arch_opening(
            bm, Vector((sx * 10.95, (APSE_Y_FRONT + AMBUL_WALL_Y) * 0.5, 0.0)),
            Vector((0, 1, 0)), AMBUL_WALL_Y - APSE_Y_FRONT, 15.8, 0.85,
            open_hw=2.45, open_sill=0.0, open_h=11.8, curve=ARCH_GOTHIC,
            mat_wall=0, mat_trim=1, invert_u=(sx < 0)
        )

        # Outer longitudinal side-aisle curtain walls (X = +/-AISLE_WALL_X = +/-23.8m!) lined with open double-tier Gothic traceried windows!
        # With v = w_up.cross(u): for +X wall, u=(0,+1,0) -> v=(-1,0,0), so u=(0,-1,0) -> v=(+1,0,0) outward!
        for bi in range(len(BAY_YS) - 1):
            ym = 0.5 * (BAY_YS[bi] + BAY_YS[bi + 1])
            blen = abs(BAY_YS[bi] - BAY_YS[bi + 1])
            add_open_traceried_lancet(
                bm, Vector((sx * AISLE_WALL_X, ym, 0.0)),
                Vector((0, -1 if sx > 0 else 1, 0)),
                width=blen, height=15.8, y_thick=0.90, mat_wall=0, mat_trim=1, mat_gold=2, double_tier=True
            )
            # Buttress pier sealing seam between outer aisle window bays
            add_box(bm, (sx * (AISLE_WALL_X + 0.45), BAY_YS[bi], 7.9), (1.15, 0.72, 15.8), 1, 0.02)
            # Transverse pointed arcade arch tying mid-aisle pier (X=17.4) to outer wall (X=23.8)
            by = BAY_YS[bi]
            t_pts = [(sx * (17.4 + (3.2 + px)), by, pz) for px, pz in arch_outline_xz(0, 2.75, 9.6, 4.4, ARCH_GOTHIC, n_arch=10)]
            add_swept_rib(bm, t_pts[4:-4], 0.22, 0.26, 1, 6)
            # Transverse arch tying main nave pier (X=10.75) to mid-aisle pier (X=17.4)
            t2_pts = [(sx * (10.75 + (3.325 + px)), by, pz) for px, pz in arch_outline_xz(0, 2.85, 9.8, 4.8, ARCH_GOTHIC, n_arch=10)]
            add_swept_rib(bm, t2_pts[4:-4], 0.24, 0.28, 1, 6)

        # 3. Soaring longitudinal NAVE ARCADE pointed arches (X = +/-NAVE_PIER_X = +/-10.75m) across all 5 depth bays!
        for bi in range(len(BAY_YS) - 1):
            ym = 0.5 * (BAY_YS[bi] + BAY_YS[bi + 1])
            blen = abs(BAY_YS[bi] - BAY_YS[bi + 1])
            # Delicate upper-right clerestory ruin break on bay 0 right side (X=+10.75, Y=+2.2) for single diagonal sunbeam!
            is_ruin_bay = (sx > 0 and bi == 0)
            arc_top = 16.5 if not is_ruin_bay else 15.6
            a_pts = [(sx * NAVE_PIER_X, ym + px, pz) for px, pz in arch_outline_xz(0.0, blen * 0.455, 11.4, arc_top - 11.4, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, a_pts[4:-4], 0.34, 0.42, mat_idx=1, segs=6)
            # Secondary stepped inner moulding
            a_in = [(sx * NAVE_PIER_X, ym + px, pz) for px, pz in arch_outline_xz(0.0, blen * 0.425, 11.3, arc_top - 11.65, ARCH_GOTHIC, n_arch=12)]
            add_swept_rib(bm, a_in[4:-4], 0.20, 0.28, mat_idx=1, segs=6)
            # Solid watertight clerestory spandrel wall sealing vault edge cleanly (no stray sky slivers in upward view!)
            if not is_ruin_bay:
                add_pointed_wall_with_arch_opening(
                    bm, Vector((sx * (NAVE_PIER_X - 0.36), ym, 13.0)),
                    Vector((0, -1 if sx > 0 else 1, 0)),
                    blen + 0.12, 6.2, 0.78,
                    open_hw=blen * 0.40, open_sill=12.9, open_h=3.4, curve=ARCH_GOTHIC,
                    mat_wall=0, mat_trim=1
                )
            else:
                # Subtle jagged broken masonry edges around the upper-right sunlit clerestory gap
                for oy, oz, sw in [(-2.1, 16.9, 1.5), (2.2, 16.7, 1.4), (-1.4, 17.8, 1.1)]:
                    add_box(bm, (sx * NAVE_PIER_X, ym + oy, oz), (0.76, sw, 1.05), 0, 0.03)
            # Longitudinal aisle arcade at X = +/-17.4m
            la_pts = [(sx * AISLE_MID_X, ym + px, pz) for px, pz in arch_outline_xz(0.0, blen * 0.45, 9.8, 4.4, ARCH_GOTHIC, n_arch=10)]
            add_swept_rib(bm, la_pts[4:-4], 0.24, 0.30, mat_idx=1, segs=6)

        # Slender secondary side-aisle colonnade piers at X = +/-AISLE_MID_X (17.4m)
        for by in BAY_YS[:5]:
            ax = sx * AISLE_MID_X
            add_box(bm, (ax, by, 0.52), (1.15, 1.15, 1.04), 1, 0.03)
            add_cyl(bm, (ax, by, 1.04), (ax, by, 10.65), 0.36, 0.34, 12, 7)
            for k in range(4):
                ang = k * math.pi * 0.5
                add_cyl(bm, (ax + math.cos(ang) * 0.34, by + math.sin(ang) * 0.34, 1.04),
                        (ax + math.cos(ang) * 0.34, by + math.sin(ang) * 0.34, 10.65), 0.14, 0.13, 8, 7)
            add_cyl(bm, (ax, by, 10.62), (ax, by, 11.25), 0.38, 0.62, 12, 2)
            add_box(bm, (ax, by, 11.40), (1.34, 1.34, 0.28), 1, 0.03)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Explicitly guarantee front apse glass panes & front apse wall spandrels face -Y (toward camera in Godot +Z!)
    for f in bm.faces:
        if f.material_index in (4, 5, 6) and f.normal.y > 0.0:
            f.normal_flip()
        elif abs(f.calc_center_median().y - APSE_Y_FRONT) < 0.08 and abs(f.normal.y) > 0.85 and f.normal.y > 0.0:
            f.normal_flip()

    apply_metric_box_uv(bm, TILE_METERS, skip_mats=(4, 5, 6))

    mesh = bpy.data.meshes.new("V2_ApseAndAisles")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("V2_ApseAndAisles", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_ribbed_vault(mats):
    """Soaring 04/01_scene.png quadripartite ribbed Gothic vault ceiling (Y = 14.0 -> 23.6 m!)
    spanning all 5 central nave bays + vaulted side-aisle ceilings + gilded keystone bosses."""
    bm = bmesh.new()

    def vault_z(x_frac: float, y_frac: float, z_spr=14.6, z_apex=23.2, z_trans=21.6) -> float:
        """Domical pointed Gothic quadripartite vault height (x_frac in [-1,1], y_frac in [-1,1])."""
        ax = min(1.0, abs(x_frac))
        ay = min(1.0, abs(y_frac))
        # Pointed transverse arch rise across X
        zx = z_spr + (z_trans - z_spr) * (1.0 - ax ** 1.65)
        # Subtle domical lift toward bay center (0,0)
        dome = (z_apex - z_trans) * (1.0 - ay * ay) * (1.0 - ax * ax * 0.85)
        # Groin crease lifting nicely along the X-crossing diagonals
        groin = 0.42 * (1.0 - abs(ax - ay)) * (1.0 - max(ax, ay) * 0.4)
        return zx + dome + groin

    nx, ny = 10, 8
    hw = NAVE_PIER_X + 0.15
    for bi in range(len(BAY_YS) - 1):
        y0, y1 = BAY_YS[bi], BAY_YS[bi + 1]
        ym = 0.5 * (y0 + y1)
        hy = abs(y0 - y1) * 0.5

        # Curved vault webbing (severies) — skip small upper-right clerestory break patch in bay 0!
        grid = []
        for ix in range(nx + 1):
            xf = -1.0 + 2.0 * (ix / float(nx))
            row = []
            for iy in range(ny + 1):
                yf = -1.0 + 2.0 * (iy / float(ny))
                px = xf * hw
                py = ym + yf * hy
                pz = vault_z(xf, yf)
                row.append(bm.verts.new((px, py, pz)))
            grid.append(row)

        for ix in range(nx):
            for iy in range(ny):
                # Subtle upper-right ruin opening letting 1 diagonal sunbeam cut into bay 0!
                if bi == 0 and ix >= nx - 2 and 2 <= iy <= 5:
                    continue
                v00, v10 = grid[ix][iy], grid[ix + 1][iy]
                v11, v01 = grid[ix + 1][iy + 1], grid[ix][iy + 1]
                # Winding so underside normal points DOWN (-Z) into the cathedral!
                f = bm.faces.new((v00, v01, v11, v10))
                f.material_index = 0
                f.smooth = True

        # Transverse pointed ribs at y0 (and final y1)
        for ry_pos in ([y0, y1] if bi == len(BAY_YS) - 2 else [y0]):
            t_pts = [((-1.0 + 2.0 * k / 18.0) * hw, ry_pos, vault_z(-1.0 + 2.0 * k / 18.0, 1.0) - 0.18) for k in range(19)]
            add_swept_rib(bm, t_pts, 0.28, 0.38, mat_idx=1, segs=6)

        # Diagonal X-crossing quadripartite ribs
        for sgn in (-1.0, 1.0):
            d_pts = []
            for k in range(17):
                t = -1.0 + 2.0 * (k / 16.0)
                d_pts.append((t * hw, ym + sgn * t * hy, vault_z(t, sgn * t) - 0.16))
            add_swept_rib(bm, d_pts, 0.22, 0.30, mat_idx=1, segs=6)

        # Tierceron decorative secondary ribs fanning from pier capitals (authentic High Gothic richness!)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                tc_pts = []
                for k in range(11):
                    u = k / 10.0
                    xf = sx * (1.0 - u)
                    yf = sy * (1.0 - u * 0.5)
                    tc_pts.append((xf * hw, ym + yf * hy, vault_z(xf, yf) - 0.14))
                add_swept_rib(bm, tc_pts, 0.14, 0.20, mat_idx=1, segs=6)

        # Longitudinal ridge rib + transverse crown rib + gilded carved keystone boss!
        r_pts = [(0.0, ym + (-1.0 + 2.0 * k / 8.0) * hy, vault_z(0.0, -1.0 + 2.0 * k / 8.0) - 0.14) for k in range(9)]
        add_swept_rib(bm, r_pts, 0.16, 0.20, mat_idx=1, segs=6)
        kz = vault_z(0.0, 0.0) - 0.24
        add_cyl(bm, (0.0, ym, kz - 0.18), (0.0, ym, kz + 0.14), 0.52, 0.32, 10, 2)
        add_box(bm, (0.0, ym, kz - 0.16), (0.62, 0.62, 0.16), 2, 0.02, (0, 0, math.pi * 0.25))

        # Side-aisle vaulted ceilings (inner aisle 10.75..17.4m & outer aisle 17.4..23.8m)
        for sx in (-1.0, 1.0):
            for x_a, x_b, za_spr, za_top in [(10.75, 17.40, 13.6, 16.0), (17.40, 23.80, 13.2, 15.4)]:
                xm = sx * 0.5 * (x_a + x_b)
                ahw = 0.5 * (x_b - x_a)
                ag = []
                for ix in range(5):
                    xf = -1.0 + 2.0 * (ix / 4.0)
                    arow = []
                    for iy in range(5):
                        yf = -1.0 + 2.0 * (iy / 4.0)
                        az = za_spr + (za_top - za_spr) * (1.0 - 0.72 * (xf * xf) - 0.28 * (yf * yf))
                        arow.append(bm.verts.new((xm + xf * ahw, ym + yf * hy, az)))
                    ag.append(arow)
                for ix in range(4):
                    for iy in range(4):
                        f = bm.faces.new((ag[ix][iy], ag[ix][iy + 1], ag[ix + 1][iy + 1], ag[ix + 1][iy]))
                        f.material_index = 0
                        f.smooth = True
                # Diagonal side-aisle X-ribs
                for sgn in (-1.0, 1.0):
                    sd = [(xm + t * ahw, ym + sgn * t * hy, za_spr + (za_top - za_spr) * (1.0 - t * t) - 0.12)
                          for t in [-1.0 + 2.0 * k / 8.0 for k in range(9)]]
                    add_swept_rib(bm, sd, 0.14, 0.18, 1, 6)

    # Rear ambulatory ceiling slab (Y = +5.45 .. +13.2m, X = +/-10.6 .. +/-25.0m) + outer vault roof eaves seal!
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * 17.8, 9.2, 15.70), (14.4, 8.2, 0.55), 0, 0.0)
        # Longitudinal cornice sealing nave vault edge (X=+/-10.95) to side-aisle vault ceiling cleanly
        add_box(bm, (sx * 11.15, -9.8, 15.20), (0.95, 31.0, 1.40), 0, 0.0)
    # Apse head wall upper lunette closing vault neatly above APSE_TOP_Z=17.6 -> 24.4m (wider span seals corners!)
    add_box(bm, (0.0, APSE_Y_FRONT + 0.75, 20.9), (24.0, 1.45, 7.2), 0, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.calc_center_median().z > 13.0 and abs(f.normal.z) > 0.45 and f.normal.z > 0.0:
            f.normal_flip()

    apply_metric_box_uv(bm, TILE_METERS)
    mesh = bpy.data.meshes.new("V2_RibbedVault")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("V2_RibbedVault", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_distant_spires(mats):
    """Distant silhouetted Gothic cathedral spires, pinnacles & flying buttresses seen outside
    the open double-tier side-aisle traceried windows (ref: 04/01_scene.png far left & right!)."""
    bm = bmesh.new()
    rng = random.Random(42)

    def add_spire_tower(tx, ty, base_z, w, body_h, spire_h):
        add_box(bm, (tx, ty, base_z + body_h * 0.5), (w, w, body_h), 13, 0.0)
        # Main sharp Gothic pyramidal/octagonal spire
        add_cyl(bm, (tx, ty, base_z + body_h), (tx, ty, base_z + body_h + spire_h), w * 0.56, 0.05, 8, 13)
        # Finial cross needle
        add_cyl(bm, (tx, ty, base_z + body_h + spire_h - 0.1), (tx, ty, base_z + body_h + spire_h + 1.4), 0.07, 0.02, 4, 13)
        # 4 corner pinnacle turret spires
        for ox in (-0.48, 0.48):
            for oy in (-0.48, 0.48):
                px, py = tx + ox * w, ty + oy * w
                add_box(bm, (px, py, base_z + body_h + 0.9), (w * 0.24, w * 0.24, 1.8), 13, 0.0)
                add_cyl(bm, (px, py, base_z + body_h + 1.8), (px, py, base_z + body_h + 1.8 + spire_h * 0.42), w * 0.16, 0.03, 6, 13)

    for sx in (-1.0, 1.0):
        # Rich multi-tiered Gothic spires positioned specifically along the hero camera sightlines
        # right through BOTH left & right open double-tier ambulatory & aisle traceried windows!
        spires = [
            (sx * 13.6, 17.8, -0.5, 1.85, 6.2, 7.2),
            (sx * 16.4, 21.5, -0.5, 2.45, 7.6, 9.6),
            (sx * 19.6, 18.8, -0.5, 2.10, 6.8, 8.2),
            (sx * 23.2, 22.8, -0.5, 2.80, 8.2, 10.6),
            (sx * 27.0, 17.2, -0.5, 2.25, 7.2, 8.6),
            # Outer side-aisle horizon spires visible through oblique & side-aisle views
            (sx * 29.8,  5.5, -0.5, 2.35, 7.4, 8.8),
            (sx * 31.8, -1.5, -0.5, 2.95, 8.6, 10.8),
            (sx * 29.4, -8.5, -0.5, 2.20, 7.0, 8.2),
            (sx * 31.0, -14.8, -0.5, 2.60, 7.8, 9.4),
        ]
        for tx, ty, bz, w, bh, sh in spires:
            jit_h = rng.uniform(-0.5, 0.6)
            add_spire_tower(tx, ty, bz, w, bh + jit_h, sh + jit_h * 0.7)
        # Stepped lower monastery cloister roofs connecting spires in soft atmospheric silhouette
        add_box(bm, (sx * 19.8, 20.5, 2.1), (19.0, 1.5, 5.2), 13, 0.0)
        add_box(bm, (sx * 30.8, -1.5, 2.0), (1.6, 36.0, 5.0), 13, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, TILE_METERS * 2.0)
    mesh = bpy.data.meshes.new("V2_DistantSpires")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("V2_DistantSpires", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_pier_slender(mats):
    """Soaring 15.8m SLENDER clustered Gothic pier (~14:1 elegance, core radius 0.56m vs S0's stubby 0.94m!).
    Smooth monolithic column drums, chamfered octagonal plinth, Attic torus/scotia base,
    2 crisp annulet rings, antique-gold astragal, 16 sculpted curved acanthus leaves in 2 tiers, abacus."""
    bm = bmesh.new()

    # 1. Stepped chamfered octagonal plinth (0.0 -> 1.38 m)
    add_cyl(bm, (0, 0, 0.00), (0, 0, 0.42), 1.08, 1.04, 8, 1)
    add_cyl(bm, (0, 0, 0.42), (0, 0, 0.54), 1.04, 0.90, 8, 1)
    add_cyl(bm, (0, 0, 0.54), (0, 0, 1.12), 0.88, 0.84, 8, 1)
    add_cyl(bm, (0, 0, 1.12), (0, 0, 1.24), 0.84, 0.74, 8, 1)
    # Attic torus / scotia / torus moulded base (1.24 -> 1.62 m)
    add_torus_ring(bm, (0, 0, 1.32), 0.66, 0.095, seg_maj=24, seg_min=8, mat_idx=1)
    add_cyl(bm, (0, 0, 1.38), (0, 0, 1.50), 0.62, 0.59, 16, 1)
    add_torus_ring(bm, (0, 0, 1.54), 0.60, 0.068, seg_maj=24, seg_min=8, mat_idx=1)

    # 2. Slender smooth monolithic bundled shafts (1.58 -> 12.15 m!)
    z_s0, z_s1 = 1.58, 12.15
    add_cyl(bm, (0, 0, z_s0), (0, 0, z_s1), 0.44, 0.42, 16, 7)  # central core
    # 4 cardinal principal shafts + 4 delicate diagonal colonnettes (true compound Gothic pier!)
    for k in range(4):
        ang = k * math.pi * 0.5
        sx, sy = math.cos(ang) * 0.42, math.sin(ang) * 0.42
        add_cyl(bm, (sx, sy, z_s0), (sx, sy, z_s1), 0.215, 0.205, 12, 7)
        # Mini Attic ring at foot of each shaft
        add_torus_ring(bm, (sx, sy, z_s0 + 0.06), 0.215, 0.042, seg_maj=12, seg_min=6, mat_idx=1)
        # Delicate diagonal colonnette
        da = ang + math.pi * 0.25
        dx, dy = math.cos(da) * 0.46, math.sin(da) * 0.46
        add_cyl(bm, (dx, dy, z_s0), (dx, dy, z_s1), 0.130, 0.124, 10, 7)
        add_torus_ring(bm, (dx, dy, z_s0 + 0.05), 0.130, 0.032, seg_maj=10, seg_min=6, mat_idx=1)

    # 2 subtle crisp horizontal stone annulet bands breaking vertical monotony gracefully
    for az in (5.35, 8.90):
        add_torus_ring(bm, (0, 0, az), 0.60, 0.055, seg_maj=24, seg_min=6, mat_idx=1)

    # 3. Lush Sculpted Antique-Gold Foliate Corinthian/Gothic Acanthus Capital (12.10 -> 13.36 m!)
    # Ref: 03/02_detail.png & 04/02_detail.png — broad curved flared acanthus leaf petals w/ curled volutes!
    add_torus_ring(bm, (0, 0, 12.14), 0.62, 0.075, seg_maj=24, seg_min=8, mat_idx=2)
    add_torus_ring(bm, (0, 0, 12.24), 0.59, 0.045, seg_maj=24, seg_min=6, mat_idx=2)
    # Recessed flared carved bell core (darkened stone neck transitioning into antique-gold foliate chalice!)
    add_cyl(bm, (0, 0, 12.18), (0, 0, 12.70), 0.56, 0.68, 16, 1)
    add_cyl(bm, (0, 0, 12.68), (0, 0, 13.18), 0.68, 0.90, 16, 1)

    def add_sculpted_acanthus_leaf(ang_rad: float, z0: float, z1: float, r0: float, r1: float, half_w: float, curl: float):
        """Build a lush broad flared curved gothic acanthus petal with central ridge & volute scroll tip!"""
        rad_v = Vector((math.cos(ang_rad), math.sin(ang_rad), 0.0))
        tan_v = Vector((-math.sin(ang_rad), math.cos(ang_rad), 0.0))
        up_v = Vector((0.0, 0.0, 1.0))
        # (t_height, r_offset, width_scale, thick_ridge)
        stations = [
            (0.00, 0.00, 0.72, 0.055),
            (0.28, 0.04, 1.02, 0.078),
            (0.58, 0.08, 1.12, 0.088),
            (0.84, 0.14, 0.86, 0.074),
            (1.00, 0.22 + curl, 0.52, 0.056),
            (0.92, 0.26 + curl * 1.15, 0.34, 0.042),  # downward-curled gothic crocket tip!
        ]
        rings = []
        for th, ro, ws, tk in stations:
            zz = z0 + (z1 - z0) * th
            rr = r0 + (r1 - r0) * (th ** 1.15) + ro
            hw = half_w * ws
            c_p = rad_v * rr + up_v * zz
            # 6-point sculpted ridged leaf section (convex center rib outward, softly recessed inner side)
            pts_s = [
                c_p - tan_v * hw - rad_v * 0.03,
                c_p - tan_v * (hw * 0.45) + rad_v * (tk * 0.65),
                c_p + rad_v * tk,
                c_p + tan_v * (hw * 0.45) + rad_v * (tk * 0.65),
                c_p + tan_v * hw - rad_v * 0.03,
                c_p - rad_v * 0.05,
            ]
            rings.append([bm.verts.new(p) for p in pts_s])
        for si in range(len(rings) - 1):
            ra, rb = rings[si], rings[si + 1]
            for k in range(6):
                kn = (k + 1) % 6
                try:
                    f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
                    f.material_index = 2
                    f.smooth = True
                except ValueError:
                    pass
        try:
            f0 = bm.faces.new(rings[0][::-1]); f0.material_index = 2
            f1 = bm.faces.new(rings[-1]); f1.material_index = 2
        except ValueError:
            pass

    # Lower collar of 8 lush broad overlapping acanthus leaves
    for i in range(8):
        add_sculpted_acanthus_leaf((i / 8.0) * 2.0 * math.pi, 12.16, 12.78, 0.54, 0.72, 0.21, 0.03)
    # Upper crown of 8 tall corner-curling gothic volute/crocket acanthus leaves
    for i in range(8):
        add_sculpted_acanthus_leaf((i / 8.0) * 2.0 * math.pi + math.pi / 8.0, 12.34, 13.18, 0.56, 0.86, 0.23, 0.07)
    # Gilded echinus lip collar directly under stepped stone abacus
    add_torus_ring(bm, (0, 0, 13.16), 0.94, 0.062, seg_maj=24, seg_min=8, mat_idx=2)

    # 4. Stepped moulded octagonal abacus + upper vault tas-de-charge springing (13.22 -> 15.80 m)
    add_cyl(bm, (0, 0, 13.20), (0, 0, 13.38), 0.98, 1.08, 8, 1)
    add_cyl(bm, (0, 0, 13.38), (0, 0, 13.56), 1.12, 1.12, 8, 1)
    add_cyl(bm, (0, 0, 13.56), (0, 0, 13.68), 1.12, 0.92, 8, 1)
    add_cyl(bm, (0, 0, 13.68), (0, 0, 15.80), 0.60, 0.72, 12, 1)
    for k in range(4):
        ang = k * math.pi * 0.5
        add_cyl(bm, (math.cos(ang) * 0.42, math.sin(ang) * 0.42, 13.65),
                (math.cos(ang) * 0.62, math.sin(ang) * 0.62, 15.85), 0.16, 0.22, 8, 1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, TILE_METERS)
    mesh = bpy.data.meshes.new("V2_PierSlender")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("V2_PierSlender", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_floor_dais_altar(mats):
    """58m x 48m broad stone plaza + 4 wide weathered altar dais steps + broken low foreground
    corner curbs + museum-grade 04/02_detail carved Gothic blind-tracery altar w/ twin draped
    UV-mapped liturgical cloth runners!"""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    # 1. Vast flat weathered sanctuary flagstone floor (X: -29..+29, Y: -28..+17 -> Godot Z: -17..+28!)
    add_box(bm, (0.0, -5.5, -0.25), (58.0, 45.0, 0.50), mat_idx=8, bevel_w=0.0)

    # 2. Broad 4-step weathered stone altar dais centered at Blender Y = +0.35 m (Godot Z = -0.35 m!)
    # Leaves a deep dramatic ~4.0 m gap behind altar to the recessed triptych apse wall (Y=+5.45m)!
    dais_y_back = 2.85  # steps wrap front & left/right sides cleanly!
    steps = [
        # (width, y_front, height_top, step_h)
        (17.20, -2.55, 0.19, 0.19),
        (15.60, -2.02, 0.38, 0.19),
        (14.00, -1.49, 0.57, 0.19),
        (12.40, -0.96, 0.76, 0.19),
    ]
    for w, yf, zt, sh in steps:
        depth = dais_y_back - yf
        yc = 0.5 * (dais_y_back + yf)
        add_box(bm, (0.0, yc, zt - sh * 0.5), (w, depth, sh), mat_idx=1, bevel_w=0.022)
    # Subtle rear stone riser extension tying dais floor gently toward apse wall
    add_box(bm, (0.0, 4.15, 0.14), (18.8, 2.75, 0.28), mat_idx=8, bevel_w=0.018)

    # 3. Broken low carved stone foreground parapet/curb stones framing ONLY far bottom-left & bottom-right
    # (ref: 03/01_scene.png — leaves central X = -4.8..+4.8 m 100% wide open for sweeping glass projection!)
    curb_y = -8.45  # Godot Z = +8.45 m (very bottom frame corners!)
    rng = random.Random(77)
    for sx in (-1.0, 1.0):
        blocks = [
            (5.45, 0.92, 0.28), (6.45, 1.05, 0.44), (7.55, 1.12, 0.54),
            (8.72, 1.18, 0.62), (9.95, 1.25, 0.58), (11.20, 1.22, 0.48),
        ]
        for bx, bw, bh in blocks:
            add_box(
                bm,
                (sx * bx, curb_y + rng.uniform(-0.08, 0.08), bh * 0.5),
                (bw, 0.96, bh),
                mat_idx=1, bevel_w=0.026,
                rot_euler=(rng.uniform(-0.02, 0.02), rng.uniform(-0.025, 0.025), rng.uniform(-0.04, 0.04))
            )
        # Subtle settled loose chamfered stone rubble block tucked near base of curb (very restrained!)
        add_box(bm, (sx * 4.82, curb_y + 0.15, 0.10), (0.58, 0.46, 0.20), 1, 0.02, (0.03, -0.04, sx * 0.22))

    # 4. Museum-grade Carved Gothic Blind-Tracery Altar (ref: 04/02_detail.png & 03/01_scene.png!)
    ay = 0.35
    az0 = 0.76
    alt_w, alt_d, alt_h = 4.95, 1.48, 1.48  # top mensa at Z = 2.24 m!
    # Stepped moulded altar foot plinth
    add_box(bm, (0.0, ay, az0 + 0.11), (alt_w + 0.34, alt_d + 0.28, 0.22), 1, 0.025)
    add_box(bm, (0.0, ay, az0 + 0.25), (alt_w + 0.16, alt_d + 0.14, 0.09), 1, 0.018)
    # Recessed inner altar body block (allows crisp 3D blind-tracery relief shadows!)
    add_box(bm, (0.0, ay, az0 + 0.79), (alt_w - 0.14, alt_d - 0.16, 1.00), 0, 0.015)
    # Corner projecting carved pilasters + antique-gold trim caps
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (alt_w * 0.5 - 0.12), ay + sy * (alt_d * 0.5 - 0.10)
            add_box(bm, (px, py, az0 + 0.79), (0.28, 0.24, 1.02), 1, 0.018)
            add_box(bm, (px, py, az0 + 1.26), (0.33, 0.29, 0.07), 2, 0.01)

    # 6 Carved Gothic Blind-Tracery Pointed Trefoil Niches along front face (Y = ay - alt_d*0.5!)
    fy = ay - alt_d * 0.5 + 0.06
    niche_xs = [-1.88, -1.24, -0.62, 0.62, 1.24, 1.88]  # center panel hosts the grand Astral Eye wheel!
    for nx in niche_xs:
        ap = [(nx + px, fy - 0.04, pz) for px, pz in arch_outline_xz(0.0, 0.26, az0 + 0.34, 0.86, ARCH_GOTHIC, n_arch=8)]
        add_swept_rib(bm, ap[2:-2], 0.045, 0.055, mat_idx=1, segs=6)
        # Inner trefoil cusp bar
        add_cyl(bm, (nx, fy - 0.02, az0 + 0.34), (nx, fy - 0.02, az0 + 0.94), 0.022, 0.022, 6, 2)
    # Mini gilded colonnettes dividing niches
    for cx in [-2.18, -1.56, -0.93, -0.36, 0.36, 0.93, 1.56, 2.18]:
        add_cyl(bm, (cx, fy - 0.05, az0 + 0.32), (cx, fy - 0.05, az0 + 1.18), 0.040, 0.036, 8, 1)
        add_cyl(bm, (cx, fy - 0.05, az0 + 1.16), (cx, fy - 0.05, az0 + 1.25), 0.042, 0.064, 8, 2)

    # Central Sculpted Antique-Gold Radiant Astral Eye / Sun-Wheel Medallion (ref: 03/01 & 04/02!)
    mz = az0 + 0.79
    my = fy - 0.09
    add_torus_ring(bm, (0.0, my, mz), 0.38, 0.042, rot_euler=(math.pi * 0.5, 0, 0), seg_maj=24, seg_min=6, mat_idx=2)
    add_torus_ring(bm, (0.0, my - 0.01, mz), 0.22, 0.026, rot_euler=(math.pi * 0.5, 0, 0), seg_maj=18, seg_min=6, mat_idx=2)
    # 8 radiant star spikes crossing wheel
    for k in range(8):
        a = k * math.pi * 0.25
        r_out = 0.46 if (k % 2 == 0) else 0.34
        add_cyl(bm, (0, my - 0.01, mz), (math.cos(a) * r_out, my - 0.01, mz + math.sin(a) * r_out), 0.026, 0.008, 6, 2)
    # Dark eye pupil gem in center
    add_cyl(bm, (0, my + 0.01, mz), (0, my - 0.045, mz), 0.11, 0.08, 12, 11)

    # Projecting moulded overhanging mensa stone slab + gold trim fillet (top Z = 2.24 m!)
    add_box(bm, (0.0, ay, az0 + 1.32), (alt_w + 0.20, alt_d + 0.18, 0.09), 2, 0.012)
    add_box(bm, (0.0, ay, az0 + 1.42), (alt_w + 0.50, alt_d + 0.40, 0.13), 1, 0.024)
    # Subtle chipped corner indent visual notch on upper left mensa
    add_box(bm, (0.0, ay + 0.10, az0 + 1.52), (3.10, 0.88, 0.08), 1, 0.015)

    # Twin draped UV-mapped royal-violet & gold liturgical altar cloth runners (ref: 03/01 & 04/02!)
    for sx in (-1.0, 1.0):
        rx = sx * 1.48
        rw = 0.33
        y_drape = ay - alt_d * 0.5 - 0.23
        z_top_m = az0 + 1.495
        z_bot_m = az0 + 0.24
        segs_u, segs_v = 4, 6
        # Top strip resting over mensa slab + front hanging rippled drape
        c_grid = []
        for iv in range(segs_v + 1):
            vf = iv / float(segs_v)
            row = []
            for iu in range(segs_u + 1):
                uf = iu / float(segs_u)
                xx = rx + (uf - 0.5) * 2.0 * rw
                ripple = math.sin(uf * math.pi * 3.0) * 0.024 * math.sin(vf * math.pi)
                zz = z_top_m - vf * (z_top_m - z_bot_m)
                yy = y_drape - ripple
                row.append((bm.verts.new((xx, yy, zz)), uf, 1.0 - vf))
            c_grid.append(row)
        for iv in range(segs_v):
            for iu in range(segs_u):
                (v00, u00, w00) = c_grid[iv][iu]
                (v10, u10, w10) = c_grid[iv][iu + 1]
                (v11, u11, w11) = c_grid[iv + 1][iu + 1]
                (v01, u01, w01) = c_grid[iv + 1][iu]
                f = bm.faces.new((v01, v11, v10, v00))
                f.material_index = 10
                f.smooth = True
                for lp, uu, ww in zip(f.loops, [u01, u11, u10, u00], [w01, w11, w10, w00]):
                    lp[uv_lay].uv = (uu, ww)
        # Top horizontal cloth strip crossing mensa
        add_box(bm, (rx, ay, z_top_m - 0.004), (rw * 1.98, alt_d + 0.44, 0.024), 10, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.material_index == 10 and abs(f.normal.y) > 0.7 and f.normal.y > 0.0:
            f.normal_flip()
    apply_metric_box_uv(bm, TILE_METERS, skip_mats=(10,))

    mesh = bpy.data.meshes.new("V2_FloorDaisAltar")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("V2_FloorDaisAltar", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_prop_armillary(mats):
    """Ancient esoteric bronze-gold Astral Armillary Sphere (浑天仪, ref: 03/01 & 03/02_detail!).
    Base rests cleanly at local Z = 0.0 (placed on altar top Z = 2.28 m -> rises to ~5.65 m!)."""
    bm = bmesh.new()

    # Tiered clawed Gothic tripod pedestal (0.0 -> 0.96 m)
    add_cyl(bm, (0, 0, 0.00), (0, 0, 0.14), 0.76, 0.66, 12, 2)
    add_cyl(bm, (0, 0, 0.14), (0, 0, 0.28), 0.56, 0.36, 12, 2)
    add_cyl(bm, (0, 0, 0.28), (0, 0, 0.66), 0.20, 0.14, 12, 2)
    add_torus_ring(bm, (0, 0, 0.48), 0.22, 0.055, seg_maj=16, seg_min=6, mat_idx=2)
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0) + math.pi / 6.0
        pts = [
            (math.cos(a) * 0.78, math.sin(a) * 0.78, 0.05),
            (math.cos(a) * 0.56, math.sin(a) * 0.56, 0.28),
            (math.cos(a) * 0.26, math.sin(a) * 0.26, 0.58),
            (math.cos(a) * 0.14, math.sin(a) * 0.14, 0.76),
        ]
        add_swept_rib(bm, pts, 0.055, 0.055, 2, 6)
    # Half-cradle outer support yoke holding outer meridian ring
    cz = 2.04
    yoke = [(math.cos(a) * 1.38, 0.0, cz + math.sin(a) * 1.38) for a in [math.radians(-155 + k * 13.0) for k in range(11)]]
    add_swept_rib(bm, yoke, 0.068, 0.088, 2, 6)

    # 5 Nested Beveled Antique-Gold Zodiac & Meridian Rings + raised degree notch bosses!
    ring_defs = [
        (1.30, 0.072, (math.pi * 0.5, 0.0, 0.06),   1.45, 16),  # grand outer meridian
        (1.16, 0.062, (0.34, 0.28, 0.12),           1.65, 12),  # wide zodiac ecliptic band
        (1.04, 0.044, (math.pi * 0.5, 0.76, -0.35), 1.15,  8),  # tilted colure
        (0.92, 0.038, (-0.52, -0.44, 0.40),         1.10,  8),  # inner lunar ring
        (1.36, 0.048, (0.04, 0.0, 0.0),             1.35, 12),  # horizontal horizon ring!
    ]
    for mr, minr, reul, fb, n_boss in ring_defs:
        add_torus_ring(bm, (0, 0, cz), mr, minr, rot_euler=reul, seg_maj=40, seg_min=8, mat_idx=2, flat_band=fb)
        rmat = Euler(reul, "XYZ").to_matrix()
        for k in range(n_boss):
            th = (k / float(n_boss)) * 2.0 * math.pi
            d = rmat @ Vector((math.cos(th), math.sin(th), 0.0))
            p0 = Vector((0, 0, cz)) + d * (mr + minr * 0.65)
            p1 = Vector((0, 0, cz)) + d * (mr + minr * (2.6 if (k % 4 == 0) else 1.55))
            add_cyl(bm, p0, p1, 0.032, 0.008, 6, 2)

    # Central Dark Etched Celestial Sphere + delicate inlaid gold meridian & equator bands!
    ret = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.58, matrix=Matrix.Translation((0, 0, cz)))
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = 11
            f.smooth = True
    add_torus_ring(bm, (0, 0, cz), 0.588, 0.018, (0.28, 0.20, 0.0), 32, 6, 2)
    add_torus_ring(bm, (0, 0, cz), 0.588, 0.015, (math.pi * 0.5, 0.25, 0.0), 32, 6, 2)

    # Slanted celestial polar axis spear piercing the sphere + finial star-spike at zenith!
    ax_dir = Vector((0.18, 0.06, 0.98)).normalized()
    c_v = Vector((0, 0, cz))
    add_cyl(bm, c_v - ax_dir * 1.44, c_v + ax_dir * 1.72, 0.028, 0.010, 8, 2)
    add_cyl(bm, (0, 0, cz + 1.30), (0, 0, cz + 1.88), 0.048, 0.008, 8, 2)
    add_box(bm, (0, 0, cz + 1.52), (0.34, 0.04, 0.06), 2, 0.008)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.2)
    mesh = bpy.data.meshes.new("V2_PropArmillary")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("V2_PropArmillary", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_prop_candelabra(mats):
    """Slender forged antique-gold & wrought-iron 5-branch Gothic cathedral floor candelabra (height ~3.05 m)."""
    bm = bmesh.new()
    # Tripod scroll base
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.16), 0.34, 0.16, 10, 2)
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0)
        pts = [
            (math.cos(a) * 0.52, math.sin(a) * 0.52, 0.02),
            (math.cos(a) * 0.36, math.sin(a) * 0.36, 0.18),
            (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.36),
        ]
        add_swept_rib(bm, pts, 0.036, 0.036, 3, 6)
    # Slender knopped stem
    add_cyl(bm, (0, 0, 0.14), (0, 0, 2.38), 0.062, 0.038, 10, 3)
    for kz, kr in [(0.42, 0.11), (1.18, 0.095), (1.88, 0.105), (2.28, 0.12)]:
        add_torus_ring(bm, (0, 0, kz), kr * 0.72, kr * 0.42, seg_maj=14, seg_min=6, mat_idx=2)

    # 5 graceful curved candle arms (center tall + 2 mid + 2 outer spread along X!)
    arms = [
        ( 0.00, 2.52, 0.46),
        (-0.34, 2.40, 0.36),
        (+0.34, 2.40, 0.36),
        (-0.66, 2.26, 0.31),
        (+0.66, 2.26, 0.31),
    ]
    for ax, az, ch in arms:
        if abs(ax) > 0.01:
            s_pts = [
                (0.0, 0.0, 2.02),
                (ax * 0.48, 0.0, 1.94),
                (ax * 0.88, 0.0, az - 0.16),
                (ax, 0.0, az),
            ]
            add_swept_rib(bm, s_pts, 0.026, 0.026, 2, 6)
        else:
            add_cyl(bm, (0, 0, 2.36), (0, 0, az), 0.042, 0.034, 8, 2)
        # Ornate bobeche drip saucer
        add_cyl(bm, (ax, 0, az - 0.04), (ax, 0, az + 0.04), 0.04, 0.125, 10, 2)
        # Ivory taper candle
        add_cyl(bm, (ax, 0, az + 0.03), (ax, 0, az + 0.03 + ch), 0.042, 0.034, 8, 12)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, 1.0)
    mesh = bpy.data.meshes.new("V2_PropCandelabra")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("V2_PropCandelabra", mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def build_prop_banner(mats):
    """Hanging rippled tattered sanctuary banner (UV-mapped 1:1 to banner_px_albedo.png, origin at top rod!)."""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()
    bw, bh = 1.65, 4.15
    # Forged antique-gold hanging rod & finials
    add_cyl(bm, (-bw * 0.62, 0, 0), (bw * 0.62, 0, 0), 0.042, 0.042, 8, 2)
    for sx in (-1.0, 1.0):
        add_cyl(bm, (sx * bw * 0.62, 0, 0), (sx * bw * 0.72, 0, 0), 0.072, 0.015, 8, 2)
    # Softly draped cloth mesh hanging down -Z (facing -Y toward camera!)
    nu, nv = 8, 14
    grid = []
    for iv in range(nv + 1):
        vf = iv / float(nv)
        row = []
        for iu in range(nu + 1):
            uf = iu / float(nu)
            x = (uf - 0.5) * bw
            z = -vf * bh
            y = math.sin(uf * math.pi * 3.0) * 0.065 * (0.25 + 0.75 * vf) + math.sin(vf * math.pi * 1.4) * 0.055 * vf
            row.append((bm.verts.new((x, y, z)), uf, 1.0 - vf))
        grid.append(row)
    for iv in range(nv):
        for iu in range(nu):
            (v00, u00, w00) = grid[iv][iu]
            (v10, u10, w10) = grid[iv][iu + 1]
            (v11, u11, w11) = grid[iv + 1][iu + 1]
            (v01, u01, w01) = grid[iv + 1][iu]
            f = bm.faces.new((v01, v11, v10, v00))
            f.material_index = 9
            f.smooth = True
            for lp, uu, ww in zip(f.loops, [u01, u11, u10, u00], [w01, w11, w10, w00]):
                lp[uv_lay].uv = (uu, ww)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.material_index == 9 and f.normal.y > 0.0:
            f.normal_flip()
    apply_metric_box_uv(bm, 1.0, skip_mats=(9,))
    mesh = bpy.data.meshes.new("V2_PropBanner")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("V2_PropBanner", mesh)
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

    # Export each modular asset centered cleanly at origin for flexible Godot instancing
    finalize_and_export(apse, "v2_apse_and_aisles.glb")
    finalize_and_export(vault, "v2_ribbed_vault.glb")
    finalize_and_export(spires, "v2_distant_spires.glb")
    finalize_and_export(pier, "v2_pier_slender.glb")
    finalize_and_export(floor_altar, "v2_floor_dais_altar.glb")
    finalize_and_export(armillary, "v2_prop_armillary.glb")
    finalize_and_export(candelabra, "v2_prop_candelabra.glb")
    finalize_and_export(banner, "v2_prop_banner.glb")

    # Arrange preview placement inside master .blend so opening in Blender shows the complete cathedral!
    pier.location = (-NAVE_PIER_X, BAY_YS[2], 0.0)
    for sx in (-1.0, 1.0):
        for by in BAY_YS[:5]:
            if sx < 0 and abs(by - BAY_YS[2]) < 0.01:
                continue
            dup = pier.copy()
            dup.name = f"Pier_{'L' if sx < 0 else 'R'}_{int(round(by))}"
            dup.location = (sx * NAVE_PIER_X, by, 0.0)
            bpy.context.collection.objects.link(dup)
    armillary.location = (0.0, 0.35, 2.28)
    candelabra.location = (-6.15, -0.40, 0.0)
    banner.location = (-4.18, APSE_Y_FRONT - 0.85, 11.45)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[cathedral_v2] saved master scene -> {OUT_BLEND}")


if __name__ == "__main__":
    main()
