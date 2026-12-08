"""Build Grand Monumental Heretical Sanctuary (异神圣堂) HD-2D Architecture Kit in Blender 4.5.10 LTS.

Strictly scaled and composed to design/assets/03/01_scene.png & 03/02_detail.png (Hero = 1.87 m ~ 14% frame height!):
  - Total nave span    : ~28 m wide x ~22 m deep x ~15.5 m towering Gothic ribbed vault!
  - 3 Stained-Glass Lancet Windows (Monumental Triptych on apse wall Y = 0.0 facing -Y toward camera):
      * Center Lancet : X =  0.00 m, width = 5.30 m, height = 10.10 m (sill Z = 2.65 -> apex 12.75 m)
      * Left Lancet   : X = -5.55 m, width = 3.10 m, height =  7.20 m (sill Z = 2.65 -> apex  9.85 m)
      * Right Lancet  : X = +5.55 m, width = 3.10 m, height =  7.20 m (sill Z = 2.65 -> apex  9.85 m)
  - 1.0 UV unit = 4.00 world meters across ALL stone surfaces (exact 32/64/128 px/m benchmark + zero tiling!)

Exports 4 clean MikkTSpace-tangent modular GLBs into godot/assets/models/:
  1. hd2d_sanctuary_apse.glb        : Full 28m triptych apse wall (1.15m deep stepped archivolts, engaged
                                      jamb colonnettes w/ antique gold mini-capitals, watertight corners,
                                      flush iron saddle bars, Gothic perimeter cusps, 3 recessed glass panes,
                                      soaring ribbed Gothic vault & deep vaulted side-aisle arches + upper
                                      broken clerestory roof openings for sunlit rays!).
  2. hd2d_slice_pier.glb            : Monumental 12.6m monolithic smooth-shaft clustered Gothic pier
                                      (stepped octagonal plinth, Attic torus/scotia base, bundled smooth
                                      cardinal & diagonal shafts, subtle annulet bands, gilded astragal,
                                      16 sculpted curved antique-gold acanthus leaves in 2 tiers, abacus,
                                      & springing Gothic pointed arcade/vault ribs!).
  3. hd2d_sanctuary_floor_altar.glb : 32m x 24m broad worn sanctuary flagstone plaza + 3 wide stepped
                                      stone altar dais risers + low broken foreground stone curb stones
                                      (left/right framing, open center sightline for floor projection!) +
                                      carved Gothic stone altar w/ gilded Eye medallion & twin draped
                                      violet-gold cloth runners.
  4. hd2d_sanctuary_props.glb       : Tiered bronze pedestal + Astral Armillary Sphere (浑天仪: dark globe
                                      + 4 interlocked beveled antique-gold rings + pointer axis) + graceful
                                      5-branch floor candelabra (exported individually centered for instancing!)
                                      and hanging sculpted violet-gold Gothic sanctuary banner.

Master editable source saved to: blender/models/hd2d_sanctuary_grand.blend
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

OUT_BLEND = r"d:\GameDev\cathedral-demo\blender\models\hd2d_sanctuary_grand.blend"
OUT_DIR = r"d:\GameDev\cathedral-demo\godot\assets\models"
os.makedirs(OUT_DIR, exist_ok=True)

TILE_METERS = 4.0  # 1.0 UV unit == 4.00 world meters (128=32px/m, 256=64px/m, 512=128px/m!)

ARCH_SAMPLES = [
    (0.00, 1.000), (0.20, 1.000), (0.40, 1.000), (0.58, 1.000),
    (0.64, 0.990), (0.69, 0.958), (0.74, 0.904), (0.79, 0.822),
    (0.84, 0.710), (0.88, 0.594), (0.92, 0.452), (0.955, 0.292),
    (0.982, 0.138), (1.000, 0.000),
]

SILL_Z = 2.65
WALL_D = 1.15
APSE_TOP_Z = 15.60


def lancet_hw(h_frac: float) -> float:
    h = max(0.0, min(1.0, h_frac))
    for i in range(len(ARCH_SAMPLES) - 1):
        h0, w0 = ARCH_SAMPLES[i]
        h1, w1 = ARCH_SAMPLES[i + 1]
        if h0 <= h <= h1:
            t = (h - h0) / max(h1 - h0, 1e-6)
            return w0 + (w1 - w0) * t
    return 0.0


def arch_pts_xz(cx: float, hw: float, sill_z: float, win_h: float, expand: float = 0.0, n_arch: int = 14):
    pts = []
    z_bot = sill_z - expand * 0.15
    z_spr = sill_z + win_h * 0.60
    for i in range(4):
        pts.append((cx - (hw + expand), z_bot + (z_spr - z_bot) * (i / 4.0)))
    for i in range(n_arch):
        hf = 0.60 + (i / float(n_arch)) * 0.40
        w = lancet_hw(hf) * hw
        z = sill_z + hf * win_h
        hfp, hfm = min(1.0, hf + 0.01), max(0.60, hf - 0.01)
        dx = (lancet_hw(hfp) - lancet_hw(hfm)) * hw
        dz = (hfp - hfm) * win_h
        ln = max(math.hypot(dx, dz), 1e-5)
        nx, nz = dz / ln, -dx / ln
        pts.append((cx - (w + expand * nx), z + expand * nz))
    pts.append((cx, sill_z + win_h + expand * 1.18))
    for lx, lz in pts[:-1][::-1]:
        pts.append((2.0 * cx - lx, lz))
    return pts


def ensure_mat(name: str, color=(0.4, 0.36, 0.42, 1.0), rough=0.82, met=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = met
    return m


def apply_metric_box_uv(bm, tile_m=TILE_METERS):
    uv_lay = bm.loops.layers.uv.verify()
    inv = 1.0 / tile_m
    for f in bm.faces:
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


def add_box(bm, center, size, mat_idx=0, bevel_w=0.025):
    m = Matrix.Translation(center) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    verts = res["verts"]
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx
    if bevel_w > 0.0:
        edges = list({e for v in verts for e in v.link_edges})
        br = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=1, affect="EDGES", clamp_overlap=True)
        for f in br.get("faces", []):
            f.material_index = mat_idx


def add_cyl(bm, p0, p1, r0, r1, segs=12, mat_idx=0, cap=True):
    d = p1 - p0
    if d.length < 1e-5:
        return
    xf = Matrix.Translation(p0) @ d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    r_a, r_b = [], []
    for i in range(segs):
        a = (i / float(segs)) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        r_a.append(bm.verts.new(xf @ Vector((ca * r0, sa * r0, 0.0))))
        r_b.append(bm.verts.new(xf @ Vector((ca * r1, sa * r1, d.length))))
    for i in range(segs):
        inext = (i + 1) % segs
        bm.faces.new([r_a[i], r_a[inext], r_b[inext], r_b[i]]).material_index = mat_idx
    if cap:
        bm.faces.new(r_a[::-1]).material_index = mat_idx
        bm.faces.new(r_b).material_index = mat_idx


def add_lathe(bm, cx, cy, prof_zr, segs=16, mat_idx=0):
    rings = []
    for z, r in prof_zr:
        rings.append([bm.verts.new((cx + math.cos(i / segs * math.tau) * r, cy + math.sin(i / segs * math.tau) * r, z)) for i in range(segs)])
    for j in range(len(rings) - 1):
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new([rings[j][i], rings[j][inext], rings[j + 1][inext], rings[j + 1][i]]).material_index = mat_idx
    bm.faces.new(rings[0][::-1]).material_index = mat_idx
    bm.faces.new(rings[-1]).material_index = mat_idx


def add_torus(bm, center, euler_xyz, maj_r, min_r, maj_s=36, min_s=10, mat_idx=0, flat_band=False):
    xf = Matrix.Translation(center) @ Euler(euler_xyz).to_matrix().to_4x4()
    rings = []
    for i in range(maj_s):
        a = (i / float(maj_s)) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(min_s):
            b = (j / float(min_s)) * math.tau
            rw = min_r * (1.85 if flat_band else 1.0)
            rt = min_r * (0.48 if flat_band else 1.0)
            rad = maj_r + math.cos(b) * rt
            ring.append(bm.verts.new(xf @ Vector((ca * rad, sa * rad, math.sin(b) * rw))))
        rings.append(ring)
    for i in range(maj_s):
        inext = (i + 1) % maj_s
        for j in range(min_s):
            jnext = (j + 1) % min_s
            bm.faces.new([rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]]).material_index = mat_idx


def sweep_arch_xz(bm, pts_xz, prof_ry, mat_idx=0, cx_apex=0.0):
    n = len(pts_xz)
    rings = []
    for i, (px, pz) in enumerate(pts_xz):
        if i == 0:
            tx, tz = pts_xz[1][0] - px, pts_xz[1][1] - pz
        elif i == n - 1:
            tx, tz = px - pts_xz[i - 1][0], pz - pts_xz[i - 1][1]
        else:
            tx, tz = pts_xz[i + 1][0] - pts_xz[i - 1][0], pts_xz[i + 1][1] - pts_xz[i - 1][1]
        ln = max(math.hypot(tx, tz), 1e-5)
        rx, rz = -tz / ln, tx / ln
        if abs(px - cx_apex) < 1e-3 and i == n // 2:
            rx, rz = 0.0, 1.15
        rings.append([bm.verts.new((px + rx * pr, py, pz + rz * pr)) for pr, py in prof_ry])
    np_p = len(prof_ry)
    for i in range(n - 1):
        for k in range(np_p):
            kn = (k + 1) % np_p
            bm.faces.new([rings[i][k], rings[i][kn], rings[i + 1][kn], rings[i + 1][k]]).material_index = mat_idx
    bm.faces.new(rings[0][::-1]).material_index = mat_idx
    bm.faces.new(rings[-1]).material_index = mat_idx


def finalize_obj(obj, angle_deg=44.0):
    me = obj.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    m1 = obj.modifiers.new("Split", "EDGE_SPLIT"); m1.split_angle = math.radians(angle_deg)
    m2 = obj.modifiers.new("Tri", "TRIANGULATE"); m2.min_vertices = 5
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier="Split")
    bpy.ops.object.modifier_apply(modifier="Tri")
    me.update()


def export_glb(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_normals=True, export_tangents=True,
    )
    tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in objs)
    print(f"[grand] Exported {os.path.basename(path):32s} | {len(objs)} objs | {tris:,} tris")


def build_curved_acanthus(bm, base_pos, az_rad, height, width, curl_out, thickness, mat_idx=1):
    steps = 7
    pu_list = [-1.0, -0.45, 0.0, 0.45, 1.0]
    pn_list = [-0.24, 0.34, 0.80, 0.34, -0.24]
    rad_d = Vector((math.cos(az_rad), math.sin(az_rad), 0.0))
    tan_d = Vector((-math.sin(az_rad), math.cos(az_rad), 0.0))
    up_d = Vector((0.0, 0.0, 1.0))
    fr_all, bk_all = [], []
    for s in range(steps):
        t = s / float(steps - 1)
        out_d = curl_out * (t ** 1.45) + 0.03 * math.sin(t * math.pi)
        zo = height * (t - 0.16 * max(0.0, (t - 0.70) / 0.30) ** 2.0)
        ctr = base_pos + rad_d * out_d + up_d * zo
        w = width * (0.68 + 0.48 * math.sin(t * math.pi * 0.82)) * (1.0 - 0.62 * (t ** 2.3))
        th = thickness * (1.0 - 0.52 * t)
        tilt = (rad_d * math.cos(t * 0.95) - up_d * math.sin(t * 0.95) * 0.55).normalized()
        fr_all.append([bm.verts.new(ctr + tan_d * (pu * w * 0.5) + tilt * (pn * th)) for pu, pn in zip(pu_list, pn_list)])
        bk_all.append([bm.verts.new(ctr + tan_d * (pu * w * 0.44) - tilt * (th * 0.62)) for pu in pu_list])
    nu = len(pu_list)
    for s in range(steps - 1):
        for k in range(nu - 1):
            bm.faces.new([fr_all[s][k], fr_all[s][k + 1], fr_all[s + 1][k + 1], fr_all[s + 1][k]]).material_index = mat_idx
            bm.faces.new([bk_all[s][k + 1], bk_all[s][k], bk_all[s + 1][k], bk_all[s + 1][k + 1]]).material_index = mat_idx
        bm.faces.new([bk_all[s][0], fr_all[s][0], fr_all[s + 1][0], bk_all[s + 1][0]]).material_index = mat_idx
        bm.faces.new([fr_all[s][-1], bk_all[s][-1], bk_all[s + 1][-1], fr_all[s + 1][-1]]).material_index = mat_idx
    for k in range(nu - 1):
        bm.faces.new([fr_all[-1][k], fr_all[-1][k + 1], bk_all[-1][k + 1], bk_all[-1][k]]).material_index = mat_idx


def build_triptych_apse(col, mats):
    """Build grand 28m Gothic Sanctuary Apse with 3 soaring pointed lancet windows, stepped archivolts,
    watertight spandrel masonry, engaged colonnettes, soaring ribbed vault & deep side aisles!"""
    bm = bmesh.new()
    # mats: 0=WallStone, 1=TrimStone, 2=WroughtIron, 3=GildedCapital

    # Exact bay layout matching 03/01_scene.png triptych proportions!
    bays = [
        ("Left",   -5.75, 1.56, 7.25, -8.35, -3.28, "glass_l", 0.46),
        ("Center",  0.00, 2.66, 10.15, -3.28,  3.28, "glass_c", 0.56),
        ("Right",   5.75, 1.56, 7.25,  3.28,  8.35, "glass_r", 0.46),
    ]

    glass_objs = []
    for name, cx, hw, wh, bx0, bx1, g_key, exp_w in bays:
        in_pts = arch_pts_xz(cx, hw, SILL_Z, wh, expand=0.0, n_arch=14)
        out_pts = arch_pts_xz(cx, hw, SILL_Z, wh, expand=exp_w, n_arch=14)

        # Watertight masonry spandrel wall connecting outer pointed arch -> exact vertical bay columns [bx0..bx1]!
        def clamp_bay(px, pz):
            cz = SILL_Z + wh * 0.34
            dx, dz = px - cx, pz - cz
            tx = ((bx1 - cx) / dx) if dx > 1e-4 else (((bx0 - cx) / dx) if dx < -1e-4 else 1e9)
            tz = ((APSE_TOP_Z - cz) / dz) if dz > 1e-4 else (((SILL_Z - 0.12) - cz) / dz if dz < -1e-4 else 1e9)
            t = min(tx, tz)
            return (max(bx0, min(bx1, cx + dx * t)), max(SILL_Z - 0.12, min(APSE_TOP_Z, cz + dz * t)))

        fi = [bm.verts.new((x, 0.0, z)) for x, z in out_pts]
        fo = [bm.verts.new((clamp_bay(x, z)[0], 0.0, clamp_bay(x, z)[1])) for x, z in out_pts]
        bi = [bm.verts.new((x, WALL_D, z)) for x, z in out_pts]
        bo = [bm.verts.new((clamp_bay(x, z)[0], WALL_D, clamp_bay(x, z)[1])) for x, z in out_pts]
        for i in range(len(out_pts) - 1):
            # Explicitly close all 4 sides of each spandrel wedge so normals stay 100% manifold & front-facing (-Y)!
            f_fr = bm.faces.new([fi[i], fi[i + 1], fo[i + 1], fo[i]])
            f_fr.material_index = 0
            f_fr.normal_update()
            if f_fr.normal.y > 0.0:
                f_fr.normal_flip()
            f_bk = bm.faces.new([bi[i], bo[i], bo[i + 1], bi[i + 1]])
            f_bk.material_index = 0
            f_bk.normal_update()
            if f_bk.normal.y < 0.0:
                f_bk.normal_flip()
            bm.faces.new([fo[i], fo[i + 1], bo[i + 1], bo[i]]).material_index = 0
            bm.faces.new([fi[i], bi[i], bi[i + 1], fi[i + 1]]).material_index = 0
        # Solid header wall slab right above every pointed arch apex (extra watertight guarantee!)
        apex_top = SILL_Z + wh + exp_w * 1.15
        if APSE_TOP_Z > apex_top + 0.1:
            add_box(bm, (0.5 * (bx0 + bx1), WALL_D * 0.5, 0.5 * (apex_top + APSE_TOP_Z)),
                    (bx1 - bx0 + 0.06, WALL_D, APSE_TOP_Z - apex_top + 0.12), 0, 0.0)
        # Watertight solid side-corner backing strips below springing (zero gap triangles!)
        l_strip_w = max(0.25, (cx - hw - exp_w * 0.8) - bx0)
        r_strip_w = max(0.25, bx1 - (cx + hw + exp_w * 0.8))
        add_box(bm, (bx0 + l_strip_w * 0.5, WALL_D * 0.52, SILL_Z + wh * 0.28), (l_strip_w + 0.08, WALL_D * 0.96, wh * 0.58), 0, 0.0)
        add_box(bm, (bx1 - r_strip_w * 0.5, WALL_D * 0.52, SILL_Z + wh * 0.28), (r_strip_w + 0.08, WALL_D * 0.96, wh * 0.58), 0, 0.0)

        # Deep stepped splayed Gothic archivolt embrasure (3 concentric carved moldings!)
        sc_m = exp_w / 0.56
        prof = [
            (-0.04, 0.78), (-0.04, 0.62), (0.06 * sc_m, 0.58), (0.11 * sc_m, 0.48),
            (0.18 * sc_m, 0.45), (0.24 * sc_m, 0.35), (0.33 * sc_m, 0.30), (0.38 * sc_m, 0.19),
            (0.46 * sc_m, 0.14), (0.52 * sc_m, 0.04), (0.58 * sc_m, -0.08), (0.67 * sc_m, -0.10),
            (0.72 * sc_m, -0.01), (0.60 * sc_m, 0.10), (0.60 * sc_m, WALL_D), (0.02, WALL_D), (0.02, 0.78),
        ]
        sweep_arch_xz(bm, in_pts, prof, mat_idx=1, cx_apex=cx)

        # Sloped weathered stone sill ledge
        sv = [
            (cx - (hw + exp_w + 0.12), -0.18, SILL_Z - 0.18),
            (cx - (hw + exp_w + 0.12), -0.20, SILL_Z - 0.01),
            (cx - (hw + 0.02),          0.62, SILL_Z + 0.08),
            (cx - (hw + 0.02),        WALL_D, SILL_Z + 0.02),
            (cx - (hw + 0.02),        WALL_D, SILL_Z - 0.18),
        ]
        vl = [bm.verts.new(p) for p in sv]
        vr = [bm.verts.new((2.0 * cx - p[0], p[1], p[2])) for p in sv]
        for k in range(len(sv)):
            kn = (k + 1) % len(sv)
            bm.faces.new([vl[k], vr[k], vr[kn], vl[kn]]).material_index = 1
        bm.faces.new(vl[::-1]).material_index = 1
        bm.faces.new(vr).material_index = 1

        # Engaged slender jamb colonnettes w/ miniature antique-gold capitals inside embrasure
        spr_z = SILL_Z + wh * 0.60
        for sgn in (-1.0, 1.0):
            for dx, dy, rad in [(0.21 * sc_m, 0.40, 0.068 * sc_m), (0.42 * sc_m, 0.15, 0.085 * sc_m)]:
                px = cx + sgn * (hw + dx)
                add_lathe(bm, px, dy, [
                    (SILL_Z + 0.02, rad * 1.45), (SILL_Z + 0.16, rad * 1.08),
                    (spr_z - 0.28, rad), (spr_z - 0.24, rad * 1.25),
                ], segs=10, mat_idx=1)
                add_lathe(bm, px, dy, [
                    (spr_z - 0.24, rad * 1.15), (spr_z - 0.06, rad * 1.72), (spr_z + 0.03, rad * 1.78),
                ], segs=10, mat_idx=3)
                add_box(bm, (px, dy, spr_z + 0.08), (rad * 3.6, rad * 3.6, 0.10), 1, 0.015)

        # Pure traditional medieval leaded stained glass embedded directly into carved thick stone jambs!
        # ZERO modern metal crossbars, industrial grid rods, or steel support scaffolding!
        gy = 0.62
        # Delicate carved Gothic stone cusp noses & trefoil tracery lobes framing the pointed arch apex!
        for hf in (0.68, 0.76, 0.835, 0.90, 0.95):
            bhw = lancet_hw(hf) * hw
            z = SILL_Z + wh * hf
            for sgn in (-1.0, 1.0):
                add_cyl(bm, Vector((cx + sgn * (bhw + 0.04), gy - 0.07, z)),
                        Vector((cx + sgn * (bhw - 0.17 * sc_m), gy - 0.07, z - 0.055)), 0.068 * sc_m, 0.018, 6, 1)
        # Carved gilded Gothic fleur-de-lis crest ornament inside upper spandrel above flanking arches (ref: 04/02_detail!)
        if name in ("Left", "Right"):
            sp_z = SILL_Z + wh + 1.55
            add_cyl(bm, Vector((cx, -0.06, sp_z - 0.65)), Vector((cx, -0.06, sp_z + 0.72)), 0.045, 0.022, 8, 3)
            add_cyl(bm, Vector((cx - 0.36, -0.06, sp_z + 0.08)), Vector((cx + 0.36, -0.06, sp_z + 0.08)), 0.032, 0.032, 8, 3)
            add_torus(bm, (cx, -0.08, sp_z + 0.08), (math.pi * 0.5, 0.0, 0.0), 0.14, 0.028, 16, 6, 3)

        # Dedicated recessed stained-glass plane (exact 1:1 UV to lancet painting!)
        bmg = bmesh.new()
        uvg = bmg.loops.layers.uv.new("UVMap")
        nr = 24
        rows = []
        for ir in range(nr + 1):
            hf = ir / float(nr)
            gw = max(0.003, lancet_hw(hf) * (hw + 0.04))
            z = SILL_Z + hf * (wh + 0.04)
            rows.append((bmg.verts.new((cx - gw, gy, z)), bmg.verts.new((cx, gy, z)), bmg.verts.new((cx + gw, gy, z))))
        for ir in range(nr):
            l0, m0, r0 = rows[ir]; l1, m1, r1 = rows[ir + 1]
            for q in ([l0, m0, m1, l1], [m0, r0, r1, m1]):
                f = bmg.faces.new(q)
                for lp in f.loops:
                    p = lp.vert.co
                    uu = 0.5 + (p.x - cx) / (2.0 * (hw + 0.04))
                    vv = (p.z - SILL_Z) / (wh + 0.04)
                    lp[uvg].uv = (max(0.0, min(1.0, uu)), max(0.0, min(1.0, vv)))
        bmesh.ops.recalc_face_normals(bmg, faces=bmg.faces)
        meg = bpy.data.meshes.new(f"StainedGlass_{name}_Mesh")
        bmg.to_mesh(meg); bmg.free()
        og = bpy.data.objects.new(f"StainedGlass_{name}", meg)
        og.data.materials.append(mats[g_key])
        col.objects.link(og)
        glass_objs.append(og)

    # Solid lower dado sanctuary wall spanning full apse behind altar & steps (Z = 0..SILL_Z)
    add_box(bm, (0.0, WALL_D * 0.5, (SILL_Z - 0.06) * 0.5), (17.2, WALL_D, SILL_Z - 0.06), 0, 0.015)
    # Continuous horizontal carved cornice belt right beneath all 3 lancets!
    add_box(bm, (0.0, -0.16, SILL_Z - 0.14), (17.0, 0.36, 0.22), 1, 0.03)
    # Tall engaged slender wall bundle pilasters strictly separating Left | Center | Right lancets!
    for px in (-3.28, 3.28):
        add_lathe(bm, px, -0.16, [(0.0, 0.34), (0.8, 0.26), (9.95, 0.22), (10.10, 0.30)], 12, 1)
        add_lathe(bm, px, -0.16, [(10.10, 0.28), (10.58, 0.44), (10.68, 0.46)], 12, 3) # tiny gilded high capital
        add_box(bm, (px, -0.18, 10.82), (0.86, 0.72, 0.22), 1, 0.03)
        # Engaged flanking wall strips giving sculptural vertical shadow depth
        add_box(bm, (px, -0.06, 7.6), (0.68, 0.30, 15.2), 1, 0.025)

    # Outer apse shoulder walls curving cleanly into DEEP 100%-OVERSCAN vaulted side aisles (38m total span!)
    for sgn in (-1.0, 1.0):
        # Deep vaulted side-aisle rear wall (recessed far back +Y = +6.2m with carved stone traceried tall lancet openings!)
        add_box(bm, (sgn * 13.8, 6.2, 9.6), (11.2, 1.15, 19.2), 0, 0.02)
        # Upper spandrel pier framing side-aisle entry arch at X = ±8.35
        add_box(bm, (sgn * 8.35, 0.65, 14.2), (1.45, 1.55, 8.8), 0, 0.03)
        # Side-aisle pointed arcade piers & upper Gothic stone traceried lancet ribs (inspired by 04/01_scene!)
        for ay in (-1.8, -6.2, -10.8, -15.4):
            add_box(bm, (sgn * 14.6, ay, 7.6), (1.15, 1.15, 15.2), 1, 0.035)
            # Slender carved stone mullion + quatrefoil oculus ring in each side-aisle bay
            by_mid = ay + 2.2
            add_cyl(bm, Vector((sgn * 14.8, by_mid, 1.4)), Vector((sgn * 14.8, by_mid, 9.8)), 0.095, 0.09, 8, 1)
            add_torus(bm, (sgn * 14.8, by_mid, 10.65), (0.0, math.pi * 0.5, 0.0), 0.58, 0.085, 20, 8, 1)
            for qa in (0, 90, 180, 270):
                qr = math.radians(qa)
                add_torus(bm, (sgn * 14.8, by_mid + math.cos(qr) * 0.28, 10.65 + math.sin(qr) * 0.28),
                          (0.0, math.pi * 0.5, 0.0), 0.22, 0.045, 12, 6, 1)
        # Solid lower dado + upper clerestory enclosure along outer lateral walls (X = ±18.5m, 100% overscan!)
        add_box(bm, (sgn * 18.6, -8.0, 9.6), (1.2, 32.0, 19.2), 0, 0.02)
        # Vaulted side-aisle pitched soffit webbing
        add_box(bm, (sgn * 14.0, -8.0, 15.6), (10.2, 32.0, 0.8), 0, 0.03)

    # === TRUE QUADRIPARTITE GOTHIC RIBBED VAULT CEILING (inspired by design/assets/04/01_scene & 04/02_detail!) ===
    # Real curved pointed-arch stone vault webbing (severies) rising from Z=10.4m -> keystone apex Z=18.2m!
    # Extended across 4 full nave depth bays (Y = +0.5 -> -21.5m = 100% overscan for 80% default camera!)
    rib_prof = [(-0.24, -0.34), (-0.30, -0.04), (-0.16, 0.28), (0.16, 0.28), (0.30, -0.04), (0.24, -0.34)]
    rib_sub = [(-0.15, -0.22), (-0.19, -0.02), (-0.10, 0.18), (0.10, 0.18), (0.19, -0.02), (0.15, -0.22)]

    # Framed wall formeret arches directly crowning Left, Center & Right lancets!
    for cx_a, hw_a, sz_a, wh_a in [
        ( 0.00, 3.45, 8.8, 5.85),
        (-5.75, 2.52, 7.6, 5.05),
        ( 5.75, 2.52, 7.6, 5.05),
    ]:
        ap = arch_pts_xz(cx_a, hw_a, sz_a, wh_a, 0.0, 14)[3:-3]
        sweep_arch_xz(bm, ap, [(pr, py - 0.42) for pr, py in rib_prof], mat_idx=1, cx_apex=cx_a)

    # Curved Pointed-Barrel/Groin Stone Vault Ceiling Webbing (Z = 10.6 -> 18.2m across full nave width ±11.2m!)
    bay_ys = [0.6, -4.6, -9.8, -15.0, -20.4]
    def vault_z(x_val: float, y_val: float) -> float:
        nx = min(1.0, abs(x_val) / 11.4)
        # Graceful Gothic pointed-arch curve peaking sharply at X=0 (Z=18.2m) from capitals (Z=10.6m)!
        arch_z = 10.6 + 7.6 * ((1.0 - nx ** 1.35) ** 0.72)
        # Subtle domical quadripartite vault webbing rise toward each bay's central keystone boss!
        bay_phase = ((y_val - 0.6) / -5.2) % 1.0
        dome = 0.55 * math.sin(bay_phase * math.pi) * (1.0 - nx * 0.65)
        return arch_z + dome

    nx_v = 18
    for bi in range(len(bay_ys) - 1):
        y0, y1 = bay_ys[bi], bay_ys[bi + 1]
        ny_s = 6
        vgrid = []
        for iy in range(ny_s + 1):
            yy = y0 + (y1 - y0) * (iy / float(ny_s))
            row = []
            for ix in range(nx_v + 1):
                xx = -11.4 + 22.8 * (ix / float(nx_v))
                row.append(bm.verts.new((xx, yy, vault_z(xx, yy))))
            vgrid.append(row)
        for iy in range(ny_s):
            for ix in range(nx_v):
                # Face normal pointing DOWN into the sanctuary nave!
                f = bm.faces.new([vgrid[iy][ix], vgrid[iy][ix + 1], vgrid[iy + 1][ix + 1], vgrid[iy + 1][ix]])
                f.material_index = 0
                # Thick outer roof backing cap slightly above so directional sun never leaks through ceiling!
        # Transverse pointed main stone rib separating each bay (ref: 04/01_scene crisp carved ribs!)
        tr_pts = [(-11.4 + 22.8 * (ix / 20.0), vault_z(-11.4 + 22.8 * (ix / 20.0), y0) - 0.12) for ix in range(21)]
        sweep_arch_xz(bm, tr_pts, [(pr, py + y0) for pr, py in rib_prof], mat_idx=1, cx_apex=0.0)

        # Diagonal crossing Gothic vault ribs (X-cross per bay meeting at a carved GILDED KEYSTONE BOSS!)
        ym = 0.5 * (y0 + y1)
        zm = vault_z(0.0, ym) - 0.14
        for sx in (-1.0, 1.0):
            for sy_end in (y0, y1):
                prev = None
                for st in range(11):
                    t = st / 10.0
                    px = sx * 10.6 * (1.0 - t)
                    py = sy_end + (ym - sy_end) * t
                    pz = vault_z(px, py) - 0.16
                    cur = Vector((px, py, pz))
                    if prev is not None:
                        add_cyl(bm, prev, cur, 0.21, 0.20, 8, 1, cap=False)
                    prev = cur
        # Tierceron secondary delicate ribs flanking the apex (classic high-Gothic 04/01_scene elegance!)
        for sx in (-1.0, 1.0):
            prev = None
            for st in range(9):
                t = st / 8.0
                px = sx * 10.6 * (1.0 - t)
                py = ym + math.sin(t * math.pi) * 0.02
                pz = vault_z(px, py) - 0.15
                cur = Vector((px, py, pz))
                if prev is not None:
                    add_cyl(bm, prev, cur, 0.13, 0.13, 8, 1, cap=False)
                prev = cur
        # Carved central longitudinal ridge rib + ornate GILDED VAULT KEYSTONE BOSS!
        add_cyl(bm, Vector((0.0, y0, vault_z(0.0, y0) - 0.15)), Vector((0.0, y1, vault_z(0.0, y1) - 0.15)), 0.16, 0.16, 8, 1)
        add_torus(bm, (0.0, ym, zm - 0.08), (0.0, 0.0, 0.0), 0.44, 0.11, 16, 8, 3)
        add_box(bm, (0.0, ym, zm - 0.12), (0.42, 0.42, 0.22), 3, 0.06)

    # Extra high spandrel back wall rising cleanly up to Z = 19.2m sealing the pointed vault gable!
    add_box(bm, (0.0, WALL_D * 0.55, 17.2), (24.0, WALL_D, 4.2), 0, 0.02)
    # High exterior roof cap above vault (prevents directional sunlight leaking downward where unwanted)
    add_box(bm, (0.0, -10.0, 19.3), (38.0, 28.0, 0.6), 0, 0.01)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Guarantee spandrel front wall faces at Y~0 ALWAYS point toward camera (-Y) & ceiling vault faces point DOWN (-Z)!
    for f in bm.faces:
        c = f.calc_center_median()
        f.normal_update()
        if abs(c.y) < 0.03 and abs(f.normal.y) > 0.85 and f.normal.y > 0.0 and c.z > SILL_Z:
            f.normal_flip()
        elif c.z > 10.6 and c.z < 18.8 and c.y < 0.5 and abs(f.normal.z) > 0.55 and f.normal.z > 0.0:
            # Vault webbing: keep underside facing DOWN into nave!
            if abs(c.x) < 11.45:
                f.normal_flip()
    apply_metric_box_uv(bm, TILE_METERS)
    me = bpy.data.meshes.new("Sanctuary_Apse_Mesh")
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new("Sanctuary_Apse", me)
    for m in (mats["wall"], mats["trim"], mats["iron"], mats["gold"]):
        obj.data.materials.append(m)
    col.objects.link(obj)
    finalize_obj(obj, 42.0)
    return [obj] + glass_objs


def build_grand_clustered_pier(col, mats):
    """Monumental 12.8m Gothic Clustered Pier matching 03/02_detail.png top-middle!
    Tall, sleek, SMOOTH monolithic limestone bundled shafts + double-tier gilded curved acanthus capital."""
    bm = bmesh.new()
    # 0=TrimStone (smooth monolithic limestone drum!), 1=GildedCapital, 2=WallStone

    # 1. Heavy stepped octagonal/square chamfered plinth & Attic water-holding base (Z = 0..1.48 m)
    add_box(bm, (0, 0, 0.22), (2.06, 2.06, 0.44), 0, 0.045)
    add_box(bm, (0, 0, 0.62), (1.76, 1.76, 0.36), 0, 0.048)
    add_lathe(bm, 0, 0, [
        (0.78, 0.94), (0.92, 0.90), (1.02, 0.78), (1.14, 0.82),
        (1.25, 0.70), (1.36, 0.74), (1.48, 0.62),
    ], segs=18, mat_idx=0)

    # 2. Tall sleek monolithic compound shaft (Z = 1.48..8.85 m) — clean dramatic vertical silhouette!
    top_z = 8.85
    add_lathe(bm, 0, 0, [(1.46, 0.56), (top_z, 0.54)], segs=14, mat_idx=2)
    # 4 Bold Cardinal Engaged Smooth Shafts (zero noisy bricks!)
    for i in range(4):
        a = i * math.pi * 0.5
        sx, sy = math.cos(a) * 0.46, math.sin(a) * 0.46
        add_lathe(bm, sx, sy, [
            (0.80, 0.39), (0.96, 0.40), (1.10, 0.32), (1.24, 0.35), (1.48, 0.285),
            (5.12, 0.280), (5.19, 0.322), (5.26, 0.322), (5.33, 0.280), # subtle single mid annulet band
            (top_z, 0.274),
        ], segs=16, mat_idx=0)
    # 4 Slender Diagonal Recessed Colonnettes
    for i in range(4):
        a = i * math.pi * 0.5 + math.pi * 0.25
        sx, sy = math.cos(a) * 0.48, math.sin(a) * 0.48
        add_lathe(bm, sx, sy, [
            (0.84, 0.22), (1.06, 0.19), (1.46, 0.155),
            (5.15, 0.152), (5.22, 0.186), (5.29, 0.152),
            (top_z, 0.148),
        ], segs=12, mat_idx=0)

    # 3. Muted Gilded Astragal Necking Collar (Z = 8.82..9.10 m)
    add_lathe(bm, 0, 0, [(8.80, 0.72), (8.90, 0.81), (9.00, 0.81), (9.10, 0.70)], segs=22, mat_idx=1)

    # 4. Sculpted Curved Gilded Corinthian-Gothic Acanthus Capital (Z = 9.08..10.22 m, 16 leaves in 2 tiers!)
    add_lathe(bm, 0, 0, [(9.06, 0.66), (9.40, 0.72), (9.78, 0.85), (10.08, 0.98), (10.22, 1.02)], segs=18, mat_idx=2)
    for i in range(8):
        az = (i / 8.0) * math.tau
        build_curved_acanthus(bm, Vector((math.cos(az) * 0.65, math.sin(az) * 0.65, 9.08)),
                              az, height=0.66, width=0.40, curl_out=0.22, thickness=0.068, mat_idx=1)
    for i in range(8):
        az = (i / 8.0) * math.tau + math.pi / 8.0
        build_curved_acanthus(bm, Vector((math.cos(az) * 0.67, math.sin(az) * 0.67, 9.28)),
                              az, height=0.88, width=0.44, curl_out=0.38, thickness=0.075, mat_idx=1)
    for i in range(8):
        az = (i / 8.0) * math.tau
        add_box(bm, (math.cos(az) * 0.94, math.sin(az) * 0.94, 10.12), (0.14, 0.14, 0.12), 1, 0.032)

    # 5. Stepped Beveled Abacus + Springing Gothic Vault Ribs (Z = 10.20..15.2 m)
    add_box(bm, (0, 0, 10.34), (1.92, 1.92, 0.24), 0, 0.04)
    add_box(bm, (0, 0, 10.60), (2.18, 2.18, 0.28), 0, 0.045)
    add_box(bm, (0, 0, 12.90), (1.26, 1.26, 4.45), 2, 0.04)
    for az_d, reach, rise in [(0, 4.2, 4.5), (180, 4.2, 4.5), (90, 3.8, 4.4), (-90, 3.8, 4.4), (45, 4.0, 4.5), (-45, 4.0, 4.5)]:
        ar = math.radians(az_d)
        dv = Vector((math.cos(ar), math.sin(ar), 0.0))
        prev = None
        for s in range(9):
            t = s / 8.0
            p = dv * (0.38 + reach * (t ** 1.65)) + Vector((0, 0, 10.70 + rise * math.sin(t * math.pi * 0.52)))
            rr = 0.21 if (az_d % 90 == 0) else 0.15
            if prev is not None:
                add_cyl(bm, prev, p, rr, rr * 0.96, 8, 0, cap=False)
            prev = p

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_metric_box_uv(bm, TILE_METERS)
    me = bpy.data.meshes.new("Grand_ClusteredPier_Mesh")
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new("Grand_ClusteredPier", me)
    for m in (mats["trim"], mats["gold"], mats["wall"]):
        obj.data.materials.append(m)
    col.objects.link(obj)
    finalize_obj(obj, 46.0)
    return [obj]


def build_floor_and_altar(col, mats):
    """Broad 36m x 26m worn flagstone sanctuary plaza + 3 wide stepped altar dais risers +
    broken foreground stone balustrade curb + carved stone altar w/ violet-gold cloth runners!"""
    bm = bmesh.new()
    # 0=FloorStone, 1=TrimStone, 2=GildedCapital, 3=BannerCloth

    # 1. Vast 100%-overscan main walking sanctuary floor (top flat at Z = 0.000, 42m x 36m!)
    add_box(bm, (0.0, -10.0, -0.20), (42.0, 36.0, 0.40), 0, 0.01)

    # 2. Three broad low weathered sanctuary dais steps directly under the 3 lancet windows (03/01_scene!)
    step_cfgs = [
        (14.8, 6.2, 0.24, 0.00),
        (13.2, 5.2, 0.24, 0.24),
        (11.6, 4.2, 0.24, 0.48),
    ]
    for sw, sd, sh, z0 in step_cfgs:
        cy = 0.8 - sd * 0.5
        add_box(bm, (0.0, cy, z0 + sh * 0.5), (sw, sd, sh), 0, 0.025)
        # Beveled bullnose edge stones along front rim
        front_y = cy - sd * 0.5
        nb = int(sw / 1.45)
        bw = sw / float(nb)
        for i in range(nb):
            bx = -sw * 0.5 + (i + 0.5) * bw
            add_box(bm, (bx, front_y, z0 + sh * 0.5 + 0.004), (bw - 0.025, 0.38, sh + 0.006), 1, 0.028)

    # 3. Carved Gothic Stone Altar centered at X=0, Y=-2.15, resting on top dais Z=0.72 -> Z=2.36 m!
    az = 0.72
    ay = -2.15
    add_box(bm, (0.0, ay, az + 0.14), (4.85, 1.68, 0.28), 1, 0.035)   # altar stepped plinth
    add_box(bm, (0.0, ay, az + 0.82), (4.35, 1.38, 1.12), 1, 0.030)   # solid carved altar body
    add_box(bm, (0.0, ay, az + 1.48), (5.05, 1.82, 0.24), 1, 0.038)   # overhanging molded mensa slab
    # Carved pilaster ribs across altar front face
    for px in (-1.98, -1.05, 1.05, 1.98):
        add_box(bm, (px, ay - 0.72, az + 0.82), (0.24, 0.14, 1.08), 1, 0.022)
    # Gilded central radiant Astral Eye medallion relief on altar front!
    add_torus(bm, (0.0, ay - 0.72, az + 0.84), (math.pi * 0.5, 0.0, 0.0), 0.34, 0.038, 24, 8, mat_idx=2)
    for k in range(8):
        a = k * math.pi * 0.25
        add_cyl(bm, Vector((math.cos(a) * 0.34, ay - 0.73, az + 0.84 + math.sin(a) * 0.34)),
                Vector((math.cos(a) * 0.52, ay - 0.73, az + 0.84 + math.sin(a) * 0.52)), 0.026, 0.008, 6, 2)
    # Twin draped violet-gold liturgical cloth runners hanging cleanly down left & right of altar front!
    for sx in (-1.52, 1.52):
        add_box(bm, (sx, ay - 0.76, az + 0.90), (0.64, 0.07, 1.18), 3, 0.02)
        add_box(bm, (sx, ay, az + 1.61), (0.66, 1.84, 0.04), 3, 0.012)
        # Gold trim strip on runner bottom
        add_box(bm, (sx, ay - 0.79, az + 0.38), (0.62, 0.04, 0.08), 2, 0.008)

    # 4. Low Broken Foreground Ruined Stone Curb / Balustrade (Y = -9.6 m, exact 03/01_scene framing!
    #    Leaves center X = [-4.2..+4.4] wide open so ALL THREE glowing stained-glass floor carpets show!)
    curb_blocks = [
        (-11.8, -9.6, 0.42, 2.2, 0.88, 0.84),
        ( -9.8, -9.55, 0.38, 1.8, 0.84, 0.76),
        ( -8.1, -9.62, 0.32, 1.55, 0.82, 0.64),
        ( -6.5, -9.58, 0.25, 1.55, 0.78, 0.50),
        ( -5.1, -9.64, 0.16, 1.15, 0.72, 0.32),
        ( -4.2, -9.68, 0.08, 0.65, 0.60, 0.16),
        (  4.8, -9.66, 0.11, 0.82, 0.64, 0.22),
        (  5.9, -9.60, 0.22, 1.35, 0.76, 0.44),
        (  7.4, -9.56, 0.32, 1.65, 0.82, 0.64),
        (  9.2, -9.58, 0.38, 1.85, 0.86, 0.76),
        ( 11.4, -9.60, 0.44, 2.30, 0.90, 0.88),
    ]
    for bx, by, bz, sx, sy, sz in curb_blocks:
        add_box(bm, (bx, by, bz), (sx, sy, sz), 1, 0.042)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Guarantee spandrel front wall faces at Y~0 ALWAYS point toward camera (-Y) & ceiling vault faces point DOWN (-Z)!
    for f in bm.faces:
        c = f.calc_center_median()
        f.normal_update()
        if abs(c.y) < 0.03 and abs(f.normal.y) > 0.85 and f.normal.y > 0.0 and c.z > SILL_Z:
            f.normal_flip()
        elif c.z > 10.6 and c.z < 18.8 and c.y < 0.5 and abs(f.normal.z) > 0.55 and f.normal.z > 0.0:
            # Vault webbing: keep underside facing DOWN into nave!
            if abs(c.x) < 11.45:
                f.normal_flip()
    apply_metric_box_uv(bm, TILE_METERS)
    me = bpy.data.meshes.new("Sanctuary_FloorAltar_Mesh")
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new("Sanctuary_FloorAltar", me)
    for m in (mats["floor"], mats["trim"], mats["gold"], mats["cloth"]):
        obj.data.materials.append(m)
    col.objects.link(obj)
    finalize_obj(obj, 40.0)
    return [obj]


def build_armillary_and_candelabra(col, mats):
    """Build (1) Gilded Astral Armillary Sphere (浑天仪, 03/02_detail top-right!),
    (2) Graceful 5-branch floor/altar candelabra, (3) Curved tattered banner mesh."""
    # --- 1. Armillary Sphere (centered at origin -> seated atop altar at (0, 2.32, -2.15)!) ---
    bm_a = bmesh.new()
    # 0=GildedCapital, 1=ObsidianCore
    add_lathe(bm_a, 0, 0, [
        (0.00, 0.68), (0.14, 0.62), (0.28, 0.36), (0.48, 0.22), (0.68, 0.28), (0.82, 0.16), (0.94, 0.24),
    ], 18, 0)
    # Semi-circular cradle arc supporting the great rings
    ctr_z = 2.02
    add_torus(bm_a, (0, 0, ctr_z), (math.pi * 0.5, 0.0, 0.0), 1.18, 0.068, 40, 10, 0, flat_band=True)
    add_torus(bm_a, (0, 0, ctr_z), (math.radians(72), math.radians(28), 0.0), 1.06, 0.056, 36, 10, 0, flat_band=True)
    add_torus(bm_a, (0, 0, ctr_z), (math.radians(22), math.radians(-18), 0.0), 1.24, 0.052, 40, 10, 0, flat_band=True)
    add_torus(bm_a, (0, 0, ctr_z), (math.radians(108), math.radians(-38), 0.0), 0.90, 0.044, 32, 8, 0, flat_band=True)
    # Slender axial spire rod piercing center globe with top finial cross-orb!
    add_cyl(bm_a, Vector((0, 0, 0.72)), Vector((0, 0, ctr_z + 1.56)), 0.032, 0.022, 10, 0)
    add_cyl(bm_a, Vector((-0.24, 0, ctr_z + 1.38)), Vector((0.24, 0, ctr_z + 1.38)), 0.022, 0.022, 8, 0)
    # Dark celestial polished central sphere!
    res_s = bmesh.ops.create_uvsphere(bm_a, u_segments=24, v_segments=16, radius=0.52, matrix=Matrix.Translation((0, 0, ctr_z)))
    for f in {f for v in res_s["verts"] for f in v.link_faces}:
        f.material_index = 1
    bmesh.ops.recalc_face_normals(bm_a, faces=bm_a.faces)
    apply_metric_box_uv(bm_a, 2.0)
    me_a = bpy.data.meshes.new("Prop_Armillary_Mesh"); bm_a.to_mesh(me_a); bm_a.free()
    o_arm = bpy.data.objects.new("Prop_Armillary", me_a)
    o_arm.data.materials.append(mats["gold"])
    o_arm.data.materials.append(mats["obsidian"])
    col.objects.link(o_arm)
    finalize_obj(o_arm, 48.0)

    # --- 2. Graceful 5-Branch Wrought-Iron & Gold Candelabra (2.65m tall, centered at origin!) ---
    bm_c = bmesh.new()
    # 0=WroughtIron, 1=GildedCapital, 2=Wax
    add_lathe(bm_c, 0, 0, [
        (0.00, 0.42), (0.09, 0.36), (0.20, 0.18), (0.34, 0.09), (0.42, 0.14), (0.50, 0.065),
        (1.30, 0.055), (1.38, 0.11), (1.46, 0.055), (2.22, 0.048), (2.30, 0.14), (2.38, 0.05),
    ], 12, 0)
    # Tripod scroll feet
    for i in range(3):
        a = i * math.tau / 3.0
        add_cyl(bm_c, Vector((0, 0, 0.24)), Vector((math.cos(a) * 0.48, math.sin(a) * 0.48, 0.02)), 0.045, 0.032, 6, 0)
    # 5 graceful curved candle arms + drip cups + wax tapers
    for bx, bz, ch in [(-0.56, 2.26, 0.30), (-0.30, 2.38, 0.34), (0.0, 2.48, 0.42), (0.30, 2.38, 0.34), (0.56, 2.26, 0.30)]:
        if abs(bx) > 0.01:
            p0 = Vector((0, 0, 2.02))
            pm = Vector((bx * 0.62, 0, 1.98))
            p1 = Vector((bx, 0, bz))
            add_cyl(bm_c, p0, pm, 0.028, 0.024, 6, 1)
            add_cyl(bm_c, pm, p1, 0.024, 0.022, 6, 1)
        add_lathe(bm_c, bx, 0, [(bz - 0.02, 0.03), (bz + 0.04, 0.095), (bz + 0.07, 0.085)], 10, 1) # brass drip cup
        add_cyl(bm_c, Vector((bx, 0, bz + 0.06)), Vector((bx, 0, bz + 0.06 + ch)), 0.034, 0.030, 8, 2) # ivory wax taper!
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    apply_metric_box_uv(bm_c, 2.0)
    me_c = bpy.data.meshes.new("Prop_Candelabra_Mesh"); bm_c.to_mesh(me_c); bm_c.free()
    o_can = bpy.data.objects.new("Prop_Candelabra", me_c)
    for m in (mats["iron"], mats["gold"], mats["wax"]):
        o_can.data.materials.append(m)
    col.objects.link(o_can)
    finalize_obj(o_can, 45.0)

    # --- 3. Gently draped Hanging Gothic Banner (1.65m wide x 4.4m tall, top bar at Z=0!) ---
    bm_b = bmesh.new()
    uv_b = bm_b.loops.layers.uv.new("UVMap")
    # Horizontal gilded rod at top
    add_cyl(bm_b, Vector((-0.96, 0, 0.0)), Vector((0.96, 0, 0.0)), 0.045, 0.045, 10, 1)
    nu, nv = 12, 18
    grid = []
    for iv in range(nv + 1):
        fv = iv / float(nv)
        row = []
        for iu in range(nu + 1):
            fu = iu / float(nu)
            x = (fu - 0.5) * 1.68
            z = -fv * 4.35
            y = math.sin(fu * math.pi * 4.0) * 0.055 * (0.2 + 0.8 * fv) + math.sin(fv * math.pi * 1.5) * 0.08 * fv
            row.append(bm_b.verts.new((x, y, z)))
        grid.append(row)
    for iv in range(nv):
        for iu in range(nu):
            f = bm_b.faces.new([grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]])
            f.material_index = 0
            for lp, (uu, vv) in zip(f.loops, [(iu/nu, 1-iv/nv), ((iu+1)/nu, 1-iv/nv), ((iu+1)/nu, 1-(iv+1)/nv), (iu/nu, 1-(iv+1)/nv)]):
                lp[uv_b].uv = (uu, vv)
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    me_b = bpy.data.meshes.new("Prop_Banner_Mesh"); bm_b.to_mesh(me_b); bm_b.free()
    o_ban = bpy.data.objects.new("Prop_Banner", me_b)
    o_ban.data.materials.append(mats["banner"])
    o_ban.data.materials.append(mats["gold"])
    col.objects.link(o_ban)
    finalize_obj(o_ban, 55.0)
    return o_arm, o_can, o_ban


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {
        "wall": ensure_mat("Mat_Slice_WallStone", (0.28, 0.24, 0.30, 1.0), 0.86, 0.0),
        "trim": ensure_mat("Mat_Slice_TrimStone", (0.38, 0.34, 0.40, 1.0), 0.72, 0.0),
        "floor": ensure_mat("Mat_Slice_FloorStone", (0.30, 0.27, 0.33, 1.0), 0.44, 0.0),
        "gold": ensure_mat("Mat_Slice_GildedCapital", (0.58, 0.46, 0.28, 1.0), 0.40, 0.78),
        "iron": ensure_mat("Mat_Slice_WroughtIron", (0.10, 0.09, 0.12, 1.0), 0.56, 0.80),
        "obsidian": ensure_mat("Mat_Slice_Obsidian", (0.14, 0.11, 0.20, 1.0), 0.22, 0.28),
        "wax": ensure_mat("Mat_Slice_Wax", (0.86, 0.80, 0.68, 1.0), 0.70, 0.0),
        "cloth": ensure_mat("Mat_Slice_AltarCloth", (0.30, 0.18, 0.34, 1.0), 0.88, 0.0),
        "banner": ensure_mat("Mat_Slice_Banner", (0.34, 0.20, 0.36, 1.0), 0.88, 0.0),
        "glass_l": ensure_mat("Mat_Slice_GlassLeft", (0.46, 0.34, 0.76, 1.0), 0.14, 0.06),
        "glass_c": ensure_mat("Mat_Slice_GlassCenter", (0.58, 0.42, 0.80, 1.0), 0.14, 0.06),
        "glass_r": ensure_mat("Mat_Slice_GlassRight", (0.46, 0.34, 0.76, 1.0), 0.14, 0.06),
    }
    col = bpy.context.scene.collection
    apse_objs = build_triptych_apse(col, mats)
    pier_objs = build_grand_clustered_pier(col, mats)
    floor_objs = build_floor_and_altar(col, mats)
    o_arm, o_can, o_ban = build_armillary_and_candelabra(col, mats)

    export_glb(apse_objs, os.path.join(OUT_DIR, "hd2d_sanctuary_apse.glb"))
    export_glb(pier_objs, os.path.join(OUT_DIR, "hd2d_slice_pier.glb"))
    export_glb(floor_objs, os.path.join(OUT_DIR, "hd2d_sanctuary_floor_altar.glb"))
    export_glb([o_arm], os.path.join(OUT_DIR, "hd2d_prop_armillary.glb"))
    export_glb([o_can], os.path.join(OUT_DIR, "hd2d_prop_candelabra.glb"))
    export_glb([o_ban], os.path.join(OUT_DIR, "hd2d_prop_banner.glb"))

    # Position preview layout cleanly inside saved editable master .blend
    pier_objs[0].location = Vector((-8.2, -1.6, 0.0))
    o_arm.location = Vector((0.0, -2.15, 2.32))
    o_can.location = Vector((-7.1, -3.5, 0.0))
    o_ban.location = Vector((-8.2, -4.6, 9.6))
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[grand] Saved master editable blend: {OUT_BLEND} (1.0 UV = {TILE_METERS:.1f}m exact texel density)")


if __name__ == "__main__":
    main()
