# -*- coding: utf-8 -*-
"""Cathedral HD-2D V9 — Sculpted Architectural Vertical Slice Builder (Blender 4.5.10 LTS).

Builds a true sculpted dark-fantasy Gothic cathedral vertical slice aligned strictly to
the immutable CAM_B_V7_1_FINAL camera coordinate frame:
  - Camera: pos=(0, 4.35, 30.2), target=(0, 5.65, -3.5), FOV=40 deg
  - Combat Plane: Z = 8.40 (open pew-free arena, Knight stands at ~2.24m height)
  - Rear Apse: Z = -14.10
  - Flanking Compound Piers: X = +-13.80, Z = 16.2, 8.7, 1.2, -6.3 (with pointed nave arches!)
  - Side Aisle Outer Walls: X = +-22.20 (deep shadowed framing aisles like Target Reference!)
  - Hero Altar & Tiered Dais: Z = -7.80, Y = 0.0..2.25 + sculpted Antique-Bronze Armillary Sphere
  - Hanging Gothic Wrought-Iron Ring Chandeliers, Pier Lantern Sconces, Draped Banners, Framed Lancets

CRITICAL ARCHITECTURAL UV SEPARATION (Fixes E1.1's #1 defect):
  Every architectural sub-element receives its own explicit Blender Material Slot & clean UV island:
    - Mat_V9_Wall                (4.0m world-space cubic UV)
    - Mat_V9_Column_Shaft        (4.0m world-space cylindrical/box UV — calm monolithic drum ONLY!)
    - Mat_V9_Arch_Trim_Capital   (UV V in [0.75, 1.00] -> top 25% of 4-band trim sheet in OpenGL UV!)
    - Mat_V9_Arch_Trim_Voussoir  (UV V in [0.50, 0.75] -> 2nd 25% band)
    - Mat_V9_Arch_Trim_Cornice   (UV V in [0.25, 0.50] -> 3rd 25% band)
    - Mat_V9_Arch_Trim_Plinth    (UV V in [0.00, 0.25] -> bottom 25% band)
    - Mat_V9_Floor_Combat        (4.0m top-down UV)
    - Mat_V9_Floor_Border        (perimeter frame UV tiling along run)
    - Mat_V9_Altar_Mensa         (2.0m fine sacred limestone UV)
    - Mat_V9_Altar_Relief        (0..1 full elevation relief UV)
    - Mat_V9_Metal_Bronze        (0..1 horizontal band UV for Armillary, chandeliers, lanterns, braziers)
    - Mat_V9_Banner_Cloth        (0..1 full vertical drapery UV)
    - Mat_V9_Stained_Glass_Center / Side (0..1 lancet UV)

Run headless via:
  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" --background --python build_cathedral_v9_vertical_slice.py
"""
from __future__ import annotations

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = r"D:\GameDev\game_dev"
BLEND_OUT = os.path.join(ROOT, "assets", "blender", "scenes", "cathedral_v9_vertical_slice.blend")
GLB_OUT = os.path.join(ROOT, "game", "assets", "models", "cathedral_v9", "cathedral_v9_vertical_slice.glb")

os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)

TILE_M = 4.0
ALTAR_TILE_M = 2.0


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_mat(name: str, rgba=(0.5, 0.5, 0.5, 1.0), rough=0.85, metal=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
    return m


def _godot_to_blender(x: float, y: float, z: float) -> Vector:
    # Standard glTF export from Blender (+Z up, -Y forward) -> Godot (+Y up, -Z forward):
    # Blender (bx, by, bz) -> Godot (bx, bz, -by)
    # Therefore Godot (gx, gy, gz) -> Blender (gx, -gz, gy)!
    return Vector((x, -z, y))


def finalize_mesh(name: str, bm: bmesh.types.BMesh, mat, parent=None) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def apply_box_world_uv(bm: bmesh.types.BMesh, tile_m: float = TILE_M) -> None:
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            v = loop.vert.co
            if az >= ax and az >= ay:
                u, w = v.x / tile_m, v.y / tile_m
            elif ax >= ay:
                u, w = v.y / tile_m, v.z / tile_m
            else:
                u, w = v.x / tile_m, v.z / tile_m
            loop[uv_layer].uv = (u, w)


def apply_trim_band_uv(bm: bmesh.types.BMesh, v_min: float, v_max: float, tile_u: float = 2.4) -> None:
    """Maps faces cleanly into a horizontal band [v_min, v_max] of our 4-band trim sheet."""
    uv_layer = bm.loops.layers.uv.verify()
    zs = [v.co.z for v in bm.verts]
    z0, z1 = (min(zs), max(zs)) if zs else (0.0, 1.0)
    dz = max(z1 - z0, 1e-4)
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            v = loop.vert.co
            if az >= ax and az >= ay:
                u = (v.x + v.y) / tile_u
                t = 0.5
            elif ax >= ay:
                u = v.y / tile_u
                t = (v.z - z0) / dz
            else:
                u = v.x / tile_u
                t = (v.z - z0) / dz
            loop[uv_layer].uv = (u, v_min + t * (v_max - v_min))


def add_box_godot(bm: bmesh.types.BMesh, gx: float, gy: float, gz: float, sx: float, sy: float, sz: float) -> None:
    """Adds an axis-aligned box centered at Godot (gx, gy, gz) with Godot dimensions (sx, sy, sz)."""
    c = _godot_to_blender(gx, gy, gz)
    # Godot (sx, sy, sz) -> Blender (sx, sz, sy)
    mat = Matrix.Translation(c) @ Matrix.Diagonal((sx, sz, sy, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)


def add_octagonal_drum_godot(
    bm: bmesh.types.BMesh,
    gx: float,
    gy_bot: float,
    gy_top: float,
    gz: float,
    r_bot: float,
    r_top: float,
    sides: int = 8,
    angle_offset: float = math.pi / 8.0,
) -> None:
    """Adds a sculpted octagonal/polygonal tapered stone drum in Godot coordinates."""
    h = gy_top - gy_bot
    c_mid = _godot_to_blender(gx, 0.5 * (gy_bot + gy_top), gz)
    mat = Matrix.Translation(c_mid) @ Matrix.Rotation(angle_offset, 4, "Z")
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=sides,
        radius1=r_bot,
        radius2=r_top,
        depth=h,
        matrix=mat,
    )


def build_pointed_arch_mesh(
    name: str,
    p_start_g: tuple[float, float, float],
    p_end_g: tuple[float, float, float],
    rise_h: float,
    thickness: float,
    depth: float,
    mat_voussoir,
    v_band=(0.50, 0.75),
    parent=None,
) -> bpy.types.Object:
    """Builds a true sculpted Gothic pointed two-centered arch with stepped voussoir profile."""
    bm = bmesh.new()
    p0 = Vector(p_start_g)
    p1 = Vector(p_end_g)
    span_vec = p1 - p0
    span_len = span_vec.length
    dir_h = span_vec.normalized()
    # Perpendicular horizontal normal in Godot XZ plane
    perp_g = Vector((-dir_h.z, 0.0, dir_h.x)).normalized()

    segs = 14
    half_span = span_len * 0.5
    # Generate smooth pointed Gothic arch centerline along t in [0..1]
    pts_inner = []
    pts_outer = []
    for i in range(segs + 1):
        t = i / float(segs)
        # Distance from nearest spring point in [0..1]
        s = t * 2.0 if t <= 0.5 else (1.0 - t) * 2.0
        # Gothic ogive curve: crisp pointed apex at s=1.0
        x_frac = t
        y_off = rise_h * math.pow(math.sin(s * math.pi * 0.5), 0.78)
        base_pt = p0 + dir_h * (x_frac * span_len) + Vector((0.0, y_off, 0.0))
        # Radial outward vector approximates arch thickness
        out_dir = Vector((0.0, 1.0, 0.0))
        if t < 0.5:
            out_dir = (Vector((0.0, 0.85, 0.0)) - dir_h * (0.55 * (1.0 - s))).normalized()
        elif t > 0.5:
            out_dir = (Vector((0.0, 0.85, 0.0)) + dir_h * (0.55 * (1.0 - s))).normalized()
        pts_inner.append(base_pt)
        pts_outer.append(base_pt + out_dir * thickness)

    uv_layer = bm.loops.layers.uv.verify()
    # Build two stepped mouldings: wide outer extrados + slightly narrower recessed inner intrados
    for order_idx, (d_scale, r_shift) in enumerate([(1.0, 0.0), (0.64, -0.18)]):
        half_d = depth * 0.5 * d_scale
        ring_verts = []
        for i in range(segs + 1):
            pi = pts_inner[i] + Vector((0.0, r_shift, 0.0))
            po = pts_outer[i] + Vector((0.0, r_shift * 0.4, 0.0))
            v0 = bm.verts.new(_godot_to_blender(*(pi - perp_g * half_d)))
            v1 = bm.verts.new(_godot_to_blender(*(po - perp_g * half_d)))
            v2 = bm.verts.new(_godot_to_blender(*(po + perp_g * half_d)))
            v3 = bm.verts.new(_godot_to_blender(*(pi + perp_g * half_d)))
            ring_verts.append((v0, v1, v2, v3))

        for i in range(segs):
            a0, a1, a2, a3 = ring_verts[i]
            b0, b1, b2, b3 = ring_verts[i + 1]
            u0 = i * 0.45
            u1 = (i + 1) * 0.45
            quads = [
                (a0, b0, b1, a1),
                (a1, b1, b2, a2),
                (a2, b2, b3, a3),
                (a3, b3, b0, a0),
            ]
            for q in quads:
                try:
                    f = bm.faces.new(q)
                    uvs = [(u0, v_band[0]), (u1, v_band[0]), (u1, v_band[1]), (u0, v_band[1])]
                    for loop, uv in zip(f.loops, uvs):
                        loop[uv_layer].uv = uv
                except ValueError:
                    pass

    return finalize_mesh(name, bm, mat_voussoir, parent=parent)


def build_armillary_sphere(mat_bronze, parent=None) -> bpy.types.Object:
    """Builds a monumental, crisp-silhouette sculpted Antique-Bronze Armillary Sphere atop the Hero Altar."""
    bm = bmesh.new()
    # Mounted centered at Hero Altar top: Godot (0, 3.85, -7.80)
    cx, cy, cz = 0.0, 3.85, -7.80

    # Stepped bronze pedestal base (Y = 2.15..2.75)
    add_octagonal_drum_godot(bm, cx, 2.15, 2.34, cz, 0.92, 0.78, sides=12)
    add_octagonal_drum_godot(bm, cx, 2.34, 2.66, cz, 0.42, 0.28, sides=12)
    add_octagonal_drum_godot(bm, cx, 2.66, 2.86, cz, 0.56, 0.48, sides=12)

    # Central dark-bronze celestial orb core
    c_orb = _godot_to_blender(cx, cy, cz)
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.38, matrix=Matrix.Translation(c_orb))

    # Helper to add bold sculptural torus-like ring (readable at 32m CAM B!)
    def add_ring(radius: float, tube_w: float, tube_t: float, rx_deg: float, ry_deg: float, rz_deg: float, segs: int = 32):
        rot = (
            Matrix.Rotation(math.radians(rz_deg), 4, "Z")
            @ Matrix.Rotation(math.radians(ry_deg), 4, "Y")
            @ Matrix.Rotation(math.radians(rx_deg), 4, "X")
        )
        rings = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            r_in = radius - tube_t * 0.5
            r_out = radius + tube_t * 0.5
            hw = tube_w * 0.5
            pts_local = [
                Vector((r_in * ca, r_in * sa, -hw)),
                Vector((r_out * ca, r_out * sa, -hw)),
                Vector((r_out * ca, r_out * sa, hw)),
                Vector((r_in * ca, r_in * sa, hw)),
            ]
            ring_v = [bm.verts.new(c_orb + (rot @ p)) for p in pts_local]
            rings.append(ring_v)
        for i in range(segs):
            a = rings[i]
            b = rings[(i + 1) % segs]
            for k in range(4):
                kn = (k + 1) % 4
                try:
                    bm.faces.new((a[k], b[k], b[kn], a[kn]))
                except ValueError:
                    pass

    # Outer meridian ring (bold vertical silhouette)
    add_ring(1.52, 0.20, 0.14, 90.0, 0.0, 0.0, 36)
    # Broad engraved ecliptic zodiac band (tilted 28 deg — unmistakable astrolabe signature!)
    add_ring(1.36, 0.28, 0.10, 62.0, 18.0, 14.0, 32)
    # Equatorial ring
    add_ring(1.22, 0.16, 0.10, 12.0, -22.0, 0.0, 28)
    # Inner tilted meridian ring
    add_ring(0.96, 0.14, 0.09, 88.0, 0.0, 52.0, 28)
    # Diagonal celestial polar axis rod piercing sphere
    axis_rot = Matrix.Rotation(math.radians(24.0), 4, "Y") @ Matrix.Rotation(math.radians(15.0), 4, "X")
    bmesh.ops.create_cone(
        bm, cap_ends=True, segments=8, radius1=0.05, radius2=0.05, depth=3.45,
        matrix=Matrix.Translation(c_orb) @ axis_rot,
    )

    # Apply metal trim band UVs (top strip V in [0.75, 1.0] for engraved bronze)
    apply_trim_band_uv(bm, 0.50, 0.98, tile_u=1.6)
    return finalize_mesh("V9_Hero_Armillary_Sphere", bm, mat_bronze, parent=parent)


def build_ring_chandelier(name: str, gx: float, gy: float, gz: float, ceiling_y: float, mat_bronze, parent=None) -> bpy.types.Object:
    """Builds a suspended wrought-iron & bronze Gothic ring chandelier with chains & candle holders."""
    bm = bmesh.new()
    c_ring = _godot_to_blender(gx, gy, gz)
    rad = 1.65
    segs = 24
    # Heavy wrought-iron main hoop
    rings = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        pts = [
            Vector(((rad - 0.08) * ca, (rad - 0.08) * sa, -0.15)),
            Vector(((rad + 0.08) * ca, (rad + 0.08) * sa, -0.15)),
            Vector(((rad + 0.08) * ca, (rad + 0.08) * sa,  0.15)),
            Vector(((rad - 0.08) * ca, (rad - 0.08) * sa,  0.15)),
        ]
        rings.append([bm.verts.new(c_ring + p) for p in pts])
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for k in range(4):
            kn = (k + 1) % 4
            try:
                bm.faces.new((a[k], b[k], b[kn], a[kn]))
            except ValueError:
                pass

    # Central hanging iron rod + 4 diagonal suspension chains
    chain_h = max(ceiling_y - gy, 2.0)
    bmesh.ops.create_cone(
        bm, cap_ends=True, segments=6, radius1=0.045, radius2=0.045, depth=chain_h,
        matrix=Matrix.Translation(_godot_to_blender(gx, gy + chain_h * 0.5, gz)),
    )
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        p_bot = Vector((gx + rad * math.cos(ang), gy + 0.12, gz + rad * math.sin(ang)))
        p_top = Vector((gx, gy + 2.6, gz))
        mid = (p_bot + p_top) * 0.5
        dvec = _godot_to_blender(*p_top) - _godot_to_blender(*p_bot)
        qrot = dvec.normalized().to_track_quat("Z", "X").to_matrix().to_4x4()
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=6, radius1=0.025, radius2=0.025, depth=dvec.length,
            matrix=Matrix.Translation(_godot_to_blender(*mid)) @ qrot,
        )

    # 8 bronze candle saucers & tapers around hoop
    for k in range(8):
        ang = k * (2.0 * math.pi / 8.0)
        cx = gx + (rad + 0.04) * math.cos(ang)
        cz = gz + (rad + 0.04) * math.sin(ang)
        add_octagonal_drum_godot(bm, cx, gy + 0.14, gy + 0.24, cz, 0.14, 0.16, sides=8)
        add_octagonal_drum_godot(bm, cx, gy + 0.24, gy + 0.52, cz, 0.045, 0.04, sides=6)

    apply_trim_band_uv(bm, 0.25, 0.50, tile_u=1.2)
    return finalize_mesh(name, bm, mat_bronze, parent=parent)


def build_draped_banner(name: str, gx: float, gy_top: float, gz: float, w: float, h: float, rot_y_deg: float, mat_banner, parent=None) -> bpy.types.Object:
    """Builds a sculpted hanging ceremonial banner with gentle 3D vertical cloth waves & V-tapered hem."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    nu, nv = 8, 12
    grid = []
    rot = Matrix.Rotation(math.radians(rot_y_deg), 4, "Z")
    origin = _godot_to_blender(gx, gy_top, gz)

    for iv in range(nv + 1):
        v = iv / float(nv)  # 0 at top, 1 at bottom
        row = []
        for iu in range(nu + 1):
            u = iu / float(nu)
            # Subtle V-pointed swallowtail bottom hem
            taper_y = 0.0 if v < 0.82 else (abs(u - 0.5) * 2.0) * (v - 0.82) * h * 0.55
            lx = (u - 0.5) * w
            lz = -v * h + taper_y
            # 3 gentle vertical cloth fold waves (matching pixel-art drapery folds!)
            ly = math.sin(u * math.pi * 3.0) * 0.065 * (0.35 + 0.65 * v)
            pt = origin + (rot @ Vector((lx, ly, lz)))
            row.append(bm.verts.new(pt))
        grid.append(row)

    for iv in range(nv):
        for iu in range(nu):
            v00 = grid[iv][iu]
            v10 = grid[iv][iu + 1]
            v11 = grid[iv + 1][iu + 1]
            v01 = grid[iv + 1][iu]
            f = bm.faces.new((v00, v01, v11, v10))
            u0, u1 = iu / float(nu), (iu + 1) / float(nu)
            # OpenGL V=1 at top of image, V=0 at bottom
            tv0, tv1 = 1.0 - (iv / float(nv)), 1.0 - ((iv + 1) / float(nv))
            for loop, uv in zip(f.loops, [(u0, tv0), (u0, tv1), (u1, tv1), (u1, tv0)]):
                loop[uv_layer].uv = uv

    return finalize_mesh(name, bm, mat_banner, parent=parent)


def build_stained_glass_lancet(
    name: str, gx: float, gy_bot: float, gz: float, w: float, h: float, mat_glass, mat_frame, parent=None
) -> None:
    """Builds a tall pointed Gothic lancet stained glass panel framed by sculpted 3D stone mullions."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    # Pointed arch silhouette for the glass panel (10 vertical rings)
    nv = 10
    rows = []
    for iv in range(nv + 1):
        vf = iv / float(nv)  # 0 bottom -> 1 apex
        if vf <= 0.68:
            hw = w * 0.5
        else:
            t = (vf - 0.68) / 0.32
            hw = w * 0.5 * math.sqrt(max(0.0, 1.0 - t * t))
        y = gy_bot + vf * h
        vL = bm.verts.new(_godot_to_blender(gx - hw, y, gz))
        vR = bm.verts.new(_godot_to_blender(gx + hw, y, gz))
        rows.append((vL, vR, vf, hw / (w * 0.5)))

    for iv in range(nv):
        aL, aR, va, wa = rows[iv]
        bL, bR, vb, wb = rows[iv + 1]
        if wb < 1e-4:
            f = bm.faces.new((aL, aR, bL))
            uvs = [(0.5 - 0.5 * wa, va), (0.5 + 0.5 * wa, va), (0.5, vb)]
        else:
            f = bm.faces.new((aL, aR, bR, bL))
            uvs = [
                (0.5 - 0.5 * wa, va),
                (0.5 + 0.5 * wa, va),
                (0.5 + 0.5 * wb, vb),
                (0.5 - 0.5 * wb, vb),
            ]
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv
    finalize_mesh(name, bm, mat_glass, parent=parent)

    # Sculpted 3D recessed stone sill & flanking jambs around the lancet
    bmf = bmesh.new()
    # Projecting chamfered stone window sill (explicit moisture runoff anchor for Gate M1!)
    add_box_godot(bmf, gx, gy_bot - 0.22, gz + 0.28, w + 0.90, 0.44, 0.72)
    # Left & right recessed stone jamb moldings
    jamb_h = h * 0.70
    add_box_godot(bmf, gx - w * 0.5 - 0.26, gy_bot + jamb_h * 0.5, gz + 0.18, 0.52, jamb_h, 0.56)
    add_box_godot(bmf, gx + w * 0.5 + 0.26, gy_bot + jamb_h * 0.5, gz + 0.18, 0.52, jamb_h, 0.56)
    apply_trim_band_uv(bmf, 0.25, 0.50, tile_u=2.0)
    finalize_mesh(name + "_Frame", bmf, mat_frame, parent=parent)

    # Pointed Gothic hood-mould arch crowning the lancet
    build_pointed_arch_mesh(
        name + "_ArchHood",
        (gx - w * 0.5 - 0.10, gy_bot + h * 0.68, gz + 0.22),
        (gx + w * 0.5 + 0.10, gy_bot + h * 0.68, gz + 0.22),
        rise_h=h * 0.34,
        thickness=0.58,
        depth=0.66,
        mat_voussoir=mat_frame,
        v_band=(0.50, 0.75),
        parent=parent,
    )


def build_cathedral_v9_vertical_slice() -> None:
    clear_scene()

    # Create clean empty root
    root = bpy.data.objects.new("Cathedral_V9_VerticalSlice_Root", None)
    bpy.context.collection.objects.link(root)

    # 13 cleanly separated material slots
    m_wall = get_mat("Mat_V9_Wall", (0.42, 0.39, 0.36, 1.0), 0.90, 0.0)
    m_col = get_mat("Mat_V9_Column_Shaft", (0.44, 0.41, 0.38, 1.0), 0.88, 0.0)
    m_cap = get_mat("Mat_V9_Arch_Trim_Capital", (0.50, 0.47, 0.42, 1.0), 0.86, 0.0)
    m_vous = get_mat("Mat_V9_Arch_Trim_Voussoir", (0.40, 0.38, 0.36, 1.0), 0.88, 0.0)
    m_corn = get_mat("Mat_V9_Arch_Trim_Cornice", (0.46, 0.43, 0.40, 1.0), 0.88, 0.0)
    m_plinth = get_mat("Mat_V9_Arch_Trim_Plinth", (0.28, 0.27, 0.27, 1.0), 0.92, 0.0)
    m_floor = get_mat("Mat_V9_Floor_Combat", (0.24, 0.26, 0.30, 1.0), 0.72, 0.0)
    m_border = get_mat("Mat_V9_Floor_Border", (0.36, 0.33, 0.29, 1.0), 0.78, 0.0)
    m_altar_m = get_mat("Mat_V9_Altar_Mensa", (0.62, 0.58, 0.52, 1.0), 0.76, 0.0)
    m_altar_r = get_mat("Mat_V9_Altar_Relief", (0.56, 0.52, 0.46, 1.0), 0.84, 0.0)
    m_bronze = get_mat("Mat_V9_Metal_Bronze", (0.52, 0.40, 0.24, 1.0), 0.46, 0.78)
    m_banner = get_mat("Mat_V9_Banner_Cloth", (0.42, 0.14, 0.18, 1.0), 0.92, 0.0)
    m_glass_c = get_mat("Mat_V9_Stained_Glass_Center", (0.24, 0.36, 0.68, 1.0), 0.25, 0.0)
    m_glass_s = get_mat("Mat_V9_Stained_Glass_Side", (0.18, 0.28, 0.56, 1.0), 0.25, 0.0)

    # =========================================================================
    # 1. OPEN COMBAT ARENA FLOOR + SIDE AISLE FLOOR + CEREMONIAL BORDER TRIM
    # =========================================================================
    bm_fl = bmesh.new()
    # Main open pew-free sanctuary floor (X in [-24, 24], Z in [-16, 36])
    add_box_godot(bm_fl, 0.0, -0.25, 10.0, 48.0, 0.50, 52.0)
    apply_box_world_uv(bm_fl, TILE_M)
    finalize_mesh("V9_Floor_Combat_Arena", bm_fl, m_floor, parent=root)

    # Ceremonial Floor Border Trim framing the open combat plane (Z in [2.5..21.5], X in [-11.4..11.4])
    bm_bd = bmesh.new()
    uv_bd = bm_bd.loops.layers.uv.verify()

    def add_border_strip(gx: float, gz: float, sx: float, sz: float, along_x: bool):
        bm_tmp = bmesh.new()
        add_box_godot(bm_tmp, gx, 0.014, gz, sx, 0.028, sz)
        uv_t = bm_tmp.loops.layers.uv.verify()
        for f in bm_tmp.faces:
            for loop in f.loops:
                v = loop.vert.co
                if along_x:
                    u = (v.x + 20.0) / 2.2
                    w = (v.y - (-gz - sz * 0.5)) / max(sz, 0.1)
                else:
                    u = (v.y + 20.0) / 2.2
                    w = (v.x - (gx - sx * 0.5)) / max(sx, 0.1)
                loop[uv_t].uv = (u, clamp(w, 0.0, 1.0))
        # Merge into bm_bd cleanly
        for f in bm_tmp.faces:
            verts = [bm_bd.verts.new(lp.vert.co) for lp in f.loops]
            nf = bm_bd.faces.new(verts)
            for dst_lp, src_lp in zip(nf.loops, f.loops):
                dst_lp[uv_bd].uv = src_lp[uv_t].uv
        bm_tmp.free()

    def clamp(val: float, lo: float, hi: float) -> float:
        return max(lo, min(hi, val))

    add_border_strip(0.0, 2.6, 22.8, 1.15, True)
    add_border_strip(0.0, 19.8, 22.8, 1.15, True)
    add_border_strip(-10.85, 11.2, 1.15, 16.05, False)
    add_border_strip(10.85, 11.2, 1.15, 16.05, False)
    finalize_mesh("V9_Floor_Ceremonial_Border", bm_bd, m_border, parent=root)

    # =========================================================================
    # 2. SCULPTED ARCHITECTURAL SHELL: REAR APSE WALL, DEEP SIDE AISLES & VAULT
    # =========================================================================
    bm_wall = bmesh.new()
    # Rear Apse Masonry Wall (Z = -14.60, front face at Z = -14.10)
    add_box_godot(bm_wall, 0.0, 11.5, -14.60, 46.0, 23.0, 1.0)
    # Outer shadowed Left & Right Side-Aisle Walls (X = +-22.60)
    add_box_godot(bm_wall, -22.60, 11.5, 9.0, 1.0, 23.0, 48.0)
    add_box_godot(bm_wall,  22.60, 11.5, 9.0, 1.0, 23.0, 48.0)
    # Upper Clerestory Triforium Walls above colonnade arcades (X = +-14.3, Y = 12.6..22.5)
    add_box_godot(bm_wall, -14.35, 17.6, 9.0, 1.25, 10.0, 46.0)
    add_box_godot(bm_wall,  14.35, 17.6, 9.0, 1.25, 10.0, 46.0)
    # High dark vaulted ceiling slab enclosing nave & aisles cleanly
    add_box_godot(bm_wall, 0.0, 23.2, 9.0, 47.0, 1.2, 49.0)
    # Rear Apse Buttress Pilasters flanking central & side lancets (gives real sculpted relief depth!)
    for px in (-14.1, -6.2, 6.2, 14.1):
        add_box_godot(bm_wall, px, 10.5, -13.78, 1.65, 21.0, 0.72)
    apply_box_world_uv(bm_wall, TILE_M)
    finalize_mesh("V9_Masonry_Walls_Shell", bm_wall, m_wall, parent=root)

    # Horizontal Rear Apse Stringcourse / Dado Cornice (Y = 3.85) — Band 3 trim!
    bm_corn_wall = bmesh.new()
    add_box_godot(bm_corn_wall, 0.0, 3.85, -13.72, 34.0, 0.42, 0.64)
    add_box_godot(bm_corn_wall, -14.15, 12.35, 9.0, 1.75, 0.56, 46.0)
    add_box_godot(bm_corn_wall,  14.15, 12.35, 9.0, 1.75, 0.56, 46.0)
    apply_trim_band_uv(bm_corn_wall, 0.25, 0.50, tile_u=2.6)
    finalize_mesh("V9_Architectural_Cornices", bm_corn_wall, m_corn, parent=root)

    # =========================================================================
    # 3. SCULPTED COMPOUND GOTHIC PIERS (SEPARATED PLINTH / SHAFT / COLLAR / CAPITAL!)
    # =========================================================================
    pier_zs = [23.7, 16.2, 8.7, 1.2, -6.3]
    pier_xs = [-14.0, 14.0]

    bm_shafts = bmesh.new()
    bm_plinths = bmesh.new()
    bm_caps = bmesh.new()
    bm_collars = bmesh.new()
    bm_sconces = bmesh.new()

    for px in pier_xs:
        inward = 1.0 if px < 0 else -1.0
        for pz in pier_zs:
            # (a) Heavy Two-Tier Stepped Octagonal Plinth Base (Y = 0.00..1.32) -> Band 4 Trim!
            add_octagonal_drum_godot(bm_plinths, px, 0.00, 0.62, pz, 1.56, 1.48, sides=8)
            add_octagonal_drum_godot(bm_plinths, px, 0.62, 1.18, pz, 1.38, 1.24, sides=8)
            add_octagonal_drum_godot(bm_plinths, px, 1.18, 1.38, pz, 1.22, 1.06, sides=8)

            # (b) Calm Monolithic Compound Column Shaft (Y = 1.38..9.60) -> V9_Column_Shaft ONLY!
            add_octagonal_drum_godot(bm_shafts, px, 1.38, 9.60, pz, 0.96, 0.93, sides=8)
            # Engaged slender colonnette shafts on cardinal faces (true compound Gothic pier profile!)
            for dx, dz in [(0.92, 0.0), (-0.92, 0.0), (0.0, 0.92), (0.0, -0.92)]:
                add_octagonal_drum_godot(bm_shafts, px + dx, 1.38, 9.60, pz + dz, 0.24, 0.23, sides=8)

            # (c) Mid-Shaft Sculpted Stone Collar Ring (Y = 5.30..5.65) + Upper Necking (Y = 9.52..9.86) -> Band 3 Trim!
            add_octagonal_drum_godot(bm_collars, px, 5.32, 5.64, pz, 1.16, 1.16, sides=8)
            add_octagonal_drum_godot(bm_collars, px, 9.52, 9.86, pz, 1.14, 1.22, sides=8)

            # (d) Sculpted Flared Gothic Capital Bell & Projecting Abacus (Y = 9.86..11.20) -> Band 1 Trim!
            add_octagonal_drum_godot(bm_caps, px, 9.86, 10.76, pz, 1.06, 1.46, sides=8)
            add_octagonal_drum_godot(bm_caps, px, 10.76, 11.18, pz, 1.56, 1.56, sides=8)

            # (e) Wrought-Iron Wall Lantern Sconce mounted cleanly on inward nave face (Y = 3.85)!
            if pz in (16.2, 8.7, 1.2):
                lx = px + inward * 1.28
                add_box_godot(bm_sconces, px + inward * 1.05, 4.18, pz, 0.42, 0.10, 0.10)  # iron bracket
                add_box_godot(bm_sconces, lx, 3.88, pz, 0.38, 0.56, 0.38)                 # lantern cage frame
                add_octagonal_drum_godot(bm_sconces, lx, 4.16, 4.44, pz, 0.28, 0.06, sides=4)  # peaked cap

    apply_box_world_uv(bm_shafts, TILE_M)
    apply_trim_band_uv(bm_plinths, 0.00, 0.25, tile_u=2.6)
    apply_trim_band_uv(bm_collars, 0.25, 0.50, tile_u=2.2)
    apply_trim_band_uv(bm_caps,    0.75, 1.00, tile_u=2.4)
    apply_trim_band_uv(bm_sconces, 0.25, 0.50, tile_u=0.8)

    finalize_mesh("V9_Pier_Shafts", bm_shafts, m_col, parent=root)
    finalize_mesh("V9_Pier_Plinths", bm_plinths, m_plinth, parent=root)
    finalize_mesh("V9_Pier_Collars", bm_collars, m_corn, parent=root)
    finalize_mesh("V9_Pier_Capitals", bm_caps, m_cap, parent=root)
    finalize_mesh("V9_Pier_Lantern_Sconces", bm_sconces, m_bronze, parent=root)

    # =========================================================================
    # 4. POINTED GOTHIC NAVE ARCADE ARCHES + TRANSVERSE VAULT RIBS (Band 2 Trim!)
    # =========================================================================
    for side_idx, px in enumerate(pier_xs):
        for i in range(len(pier_zs) - 1):
            z0, z1 = pier_zs[i], pier_zs[i + 1]
            build_pointed_arch_mesh(
                f"V9_Arcade_Arch_{side_idx}_{i}",
                (px, 11.05, z0),
                (px, 11.05, z1),
                rise_h=3.65,
                thickness=0.92,
                depth=1.42,
                mat_voussoir=m_vous,
                v_band=(0.50, 0.75),
                parent=root,
            )
    # Monumental transverse Gothic nave vault arches spanning left-to-right piers!
    for i, pz in enumerate([16.2, 8.7, 1.2, -6.3]):
        build_pointed_arch_mesh(
            f"V9_Vault_Transverse_Arch_{i}",
            (-14.0, 12.2, pz),
            ( 14.0, 12.2, pz),
            rise_h=9.20,
            thickness=1.05,
            depth=1.18,
            mat_voussoir=m_vous,
            v_band=(0.50, 0.75),
            parent=root,
        )

    # =========================================================================
    # 5. TIERED SANCTUARY DAIS + SCULPTED HERO ALTAR (Mensa + Relief + Armillary!)
    # =========================================================================
    bm_dais = bmesh.new()
    # 4 monumental wide sanctuary choir steps rising from Y=0.0 to Y=0.96 (Z = 1.6..-13.9)
    step_specs = [
        (0.12, 0.24, -6.10, 21.8, 15.6),
        (0.36, 0.24, -6.65, 20.6, 14.5),
        (0.60, 0.24, -7.20, 19.4, 13.4),
        (0.84, 0.24, -7.75, 18.2, 12.3),
    ]
    for sy_c, sh, sz_c, sw, sd in step_specs:
        add_box_godot(bm_dais, 0.0, sy_c, sz_c, sw, sh, sd)

    # Hero Altar Body, Moulded Mensa Tabletop & Stepped Footpace (centered Z = -7.80)
    add_box_godot(bm_dais, 0.0, 1.08, -7.80, 6.80, 0.24, 3.80)   # Predella base
    add_box_godot(bm_dais, 0.0, 1.62, -7.80, 5.80, 0.86, 2.75)   # Core altar block
    add_box_godot(bm_dais, 0.0, 2.12, -7.80, 6.36, 0.24, 3.24)   # Projecting beveled Mensa slab
    # Flanking sculpted altar corner pilasters
    for ax in (-2.75, 2.75):
        add_box_godot(bm_dais, ax, 1.62, -6.44, 0.56, 0.92, 0.36)
    apply_box_world_uv(bm_dais, ALTAR_TILE_M)
    finalize_mesh("V9_Hero_Altar_And_Dais", bm_dais, m_altar_m, parent=root)

    # Dedicated Front Sculpted Altar Relief Panel (clean 0..1 elevation UV on Z = -6.38!)
    bm_rel = bmesh.new()
    uv_rel = bm_rel.loops.layers.uv.verify()
    rw, rh = 4.90, 0.88
    ry0, ry1 = 1.18, 2.06
    rz = -6.37
    v0 = bm_rel.verts.new(_godot_to_blender(-rw * 0.5, ry0, rz))
    v1 = bm_rel.verts.new(_godot_to_blender( rw * 0.5, ry0, rz))
    v2 = bm_rel.verts.new(_godot_to_blender( rw * 0.5, ry1, rz))
    v3 = bm_rel.verts.new(_godot_to_blender(-rw * 0.5, ry1, rz))
    fr = bm_rel.faces.new((v0, v1, v2, v3))
    for lp, uv in zip(fr.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        lp[uv_rel].uv = uv
    finalize_mesh("V9_Hero_Altar_Relief_Front", bm_rel, m_altar_r, parent=root)

    # =========================================================================
    # 6. SCULPTED BRONZE ARMILLARY + HANGING CHANDELIERS + ALTAR BRAZIERS
    # =========================================================================
    build_armillary_sphere(m_bronze, parent=root)
    build_ring_chandelier("V9_Chandelier_Left",  -7.6, 10.6, 5.2, 22.8, m_bronze, parent=root)
    build_ring_chandelier("V9_Chandelier_Right",  7.6, 10.6, 5.2, 22.8, m_bronze, parent=root)

    # Twin Ritual Altar Candelabra / Fire Braziers flanking the Hero Altar (X = +-4.55, Z = -6.2)
    bm_braz = bmesh.new()
    for bx in (-4.65, 4.65):
        add_octagonal_drum_godot(bm_braz, bx, 0.96, 1.24, -6.10, 0.62, 0.44, sides=8)
        add_octagonal_drum_godot(bm_braz, bx, 1.24, 2.08, -6.10, 0.24, 0.18, sides=8)
        add_octagonal_drum_godot(bm_braz, bx, 2.08, 2.52, -6.10, 0.30, 0.72, sides=10)
    apply_trim_band_uv(bm_braz, 0.50, 0.75, tile_u=1.2)
    finalize_mesh("V9_Altar_Braziers", bm_braz, m_bronze, parent=root)

    # =========================================================================
    # 7. DRAPED CEREMONIAL SANCTUARY BANNERS (Zero black outlines, clean cloth!)
    # =========================================================================
    banner_specs = [
        ("V9_Banner_L1", -12.6, 9.5,  12.4, 1.65, 4.20,  90.0),
        ("V9_Banner_R1",  12.6, 9.5,  12.4, 1.65, 4.20, -90.0),
        ("V9_Banner_L2", -12.6, 9.5,   4.9, 1.65, 4.20,  90.0),
        ("V9_Banner_R2",  12.6, 9.5,   4.9, 1.65, 4.20, -90.0),
        ("V9_Banner_Apse_L", -6.1, 9.2, -13.25, 1.55, 4.10, 0.0),
        ("V9_Banner_Apse_R",  6.1, 9.2, -13.25, 1.55, 4.10, 0.0),
    ]
    for bname, bx, by, bz, bw, bh, brot in banner_specs:
        build_draped_banner(bname, bx, by, bz, bw, bh, brot, m_banner, parent=root)

    # =========================================================================
    # 8. PIXEL-AUTHORED FRAMED GOTHIC LANCET STAINED GLASS TRIPTYCH
    # =========================================================================
    build_stained_glass_lancet("V9_Stained_Glass_Center",  0.0, 4.30, -13.92, 5.40, 11.40, m_glass_c, m_corn, parent=root)
    build_stained_glass_lancet("V9_Stained_Glass_Left",  -10.2, 4.55, -13.92, 3.60,  8.40, m_glass_s, m_corn, parent=root)
    build_stained_glass_lancet("V9_Stained_Glass_Right",  10.2, 4.55, -13.92, 3.60,  8.40, m_glass_s, m_corn, parent=root)

    # Save native .blend source + export clean GLB!
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
    )
    print(f"[V9-BLENDER] Saved BLEND: {BLEND_OUT}")
    print(f"[V9-BLENDER] Exported GLB: {GLB_OUT} ({os.path.getsize(GLB_OUT)} bytes)")


if __name__ == "__main__":
    build_cathedral_v9_vertical_slice()
