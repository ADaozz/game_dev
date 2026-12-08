"""Model the MONUMENTAL Heretical Sanctuary Gothic Cathedral architectural shell in Blender:
- Expansive 36m wide x 24m deep cathedral nave floor with broad 4-step monumental altar dais
- Monumental Sanctuary Apse Wall (X in [-10.0, +10.0]) with exact cutouts for the giant Triptych
  Stained Glass (Center 5.4m x 11.8m, Left/Right 3.2m x 8.7m)
- OPEN Gothic Side-Aisle Pointed Arcades beyond X = ±10.0 (NO flat wall!) opening out into
  deep vaulted ambulatory side aisles with tall outer Gothic mullioned cloister windows letting
  pale cool twilight & diagonal sunbeams filter into the cathedral depths!
- Soaring 19.2m quadripartite ribbed groin vaults, monumental transverse & longitudinal pointed
  arches converging in dramatic one-point cathedral perspective, plus ONE restrained upper-right
  collapsed vault breach!
- Distant exterior Gothic spires & flying-buttress silhouettes visible through side cloisters and
  behind the central stained glass!
- Restrained foreground ruined stone curbs, chipped masonry blocks, and sparse floor moss/grass!

Exports:
    blender/models/mod_cathedral_shell.blend
    godot/assets/models/mod_cathedral_shell.glb

Usage:
    blender --background --factory-startup --python blender/scripts/model_cathedral_shell.py
"""
import math
import os
import random
import sys
import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_kit as bk


def add_pointed_rib_molded(bm, p_start, p_end, apex_y, w=0.62, h=0.76, segs=22):
    """Sweep an authentic monumental Gothic chamfered + soffit-roll stone arch profile."""
    p0 = Vector(p_start)
    p1 = Vector(p_end)
    horiz = Vector((p1.x - p0.x, 0.0, p1.z - p0.z))
    span = horiz.length
    if span < 0.1:
        return
    h_dir = horiz.normalized()
    side_dir = Vector((-h_dir.z, 0.0, h_dir.x))
    base_y = (p0.y + p1.y) * 0.5
    rise = max(0.8, apex_y - base_y)

    curve = []
    half = segs // 2
    for i in range(half + 1):
        t = i / float(half)
        ang = t * (math.pi / 3.0)
        hf = (1.0 - (math.cos(ang) - 0.5) * 2.0) * 0.5
        vf = math.sin(ang) / math.sin(math.pi / 3.0)
        curve.append(p0 + h_dir * (span * hf) + Vector((0.0, rise * vf, 0.0)))
    for i in range(half - 1, -1, -1):
        t = i / float(half)
        ang = t * (math.pi / 3.0)
        hf = 1.0 - (1.0 - (math.cos(ang) - 0.5) * 2.0) * 0.5
        vf = math.sin(ang) / math.sin(math.pi / 3.0)
        curve.append(p0 + h_dir * (span * hf) + Vector((0.0, rise * vf, 0.0)))

    hw, hh = w * 0.5, h * 0.5
    prof = [
        (-hw, hh), (hw, hh),
        (hw, -hh * 0.15), (hw * 0.62, -hh * 0.68),
        (hw * 0.25, -hh), (-hw * 0.25, -hh),
        (-hw * 0.62, -hh * 0.68), (-hw, -hh * 0.15),
    ]
    rings = []
    for idx, pt in enumerate(curve):
        if idx == 0:
            tang = (curve[1] - curve[0]).normalized()
        elif idx == len(curve) - 1:
            tang = (curve[-1] - curve[-2]).normalized()
        else:
            tang = (curve[idx + 1] - curve[idx - 1]).normalized()
        up_n = side_dir.cross(tang).normalized()
        if up_n.y < 0:
            up_n = -up_n
        ring = [bm.verts.new(bk.g2b(*(pt + side_dir * u + up_n * v))) for u, v in prof]
        rings.append(ring)

    n_p = len(prof)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(n_p):
            kn = (k + 1) % n_p
            try:
                bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
            except ValueError:
                pass


def add_wall_spandrel_arch(bm, cx, y_bot, y_top, width, spring_r, z_front, z_back, wall_top):
    """Build solid masonry around a pointed Gothic opening (sill below, arch spandrels, wall above)."""
    hw = width * 0.5
    h = y_top - y_bot
    if y_bot > 0.02:
        bk.add_beveled_stone_block(bm, cx - hw, cx + hw, 0.0, y_bot, z_back, z_front, bevel_w=0.02, segments=1)
    if wall_top > y_top + 0.02:
        bk.add_beveled_stone_block(bm, cx - hw, cx + hw, y_top, wall_top, z_back, z_front, bevel_w=0.02, segments=1)
    arc_segs = 20
    for side in (-1.0, 1.0):
        corner_x = cx + side * hw
        for i in range(arc_segs):
            u0 = spring_r + (1.0 - spring_r) * (i / float(arc_segs))
            u1 = spring_r + (1.0 - spring_r) * ((i + 1) / float(arc_segs))
            y0, y1 = y_bot + u0 * h, y_bot + u1 * h
            ax0 = cx + side * bk.lancet_half_width(u0, spring_r) * hw
            ax1 = cx + side * bk.lancet_half_width(u1, spring_r) * hw
            poly = [(ax0, y0), (corner_x, y0), (corner_x, y1), (ax1, y1)]
            vf = [bm.verts.new(bk.g2b(px, py, z_front)) for px, py in poly]
            vb = [bm.verts.new(bk.g2b(px, py, z_back)) for px, py in poly]
            try:
                bm.faces.new(vf if side > 0 else list(reversed(vf)))
                bm.faces.new(list(reversed(vb)) if side > 0 else vb)
            except ValueError:
                pass
            for k in range(4):
                kn = (k + 1) % 4
                try:
                    bm.faces.new([vf[k], vf[kn], vb[kn], vb[k]])
                except ValueError:
                    pass


def add_chipped_stone(bm, center_g, dims, rot_y, seed=0):
    rng = random.Random(seed)
    sx, sy, sz = dims
    m = Matrix.Translation(bk.g2b(*center_g)) @ Matrix.Rotation(rot_y, 4, "Z") @ Matrix.Diagonal((sx, sz, sy, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    verts = ret["verts"]
    edges = list({e for v in verts for e in v.link_edges})
    res = bmesh.ops.bevel(bm, geom=edges, offset=min(sx, sy, sz) * 0.14, segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
    for v in res["verts"]:
        v.co.x += rng.uniform(-0.025, 0.025)
        v.co.y += rng.uniform(-0.025, 0.025)
        v.co.z += rng.uniform(-0.018, 0.018)


def main():
    bk.reset_scene()
    col_floor = bk.ensure_collection("Shell_FloorAndDais")
    col_walls = bk.ensure_collection("Shell_ApseAndVaults")
    col_ext = bk.ensure_collection("Shell_ExteriorCloister")
    col_det = bk.ensure_collection("Shell_WeatheringAndFlora")

    mat_wall = bk.make_pbr_mat("Mat_StoneWall", "stone_wall_albedo.png", "stone_wall_normal.png", "stone_wall_roughness.png")
    mat_floor = bk.make_pbr_mat("Mat_StoneFloor", "stone_floor_albedo.png", "stone_floor_normal.png", "stone_floor_roughness.png")
    mat_pillar = bk.make_pbr_mat("Mat_StonePillar", "stone_pillar_albedo.png", "stone_pillar_normal.png", "stone_pillar_roughness.png")
    mat_gold = bk.make_pbr_mat("Mat_AntiqueGold", "antique_gold_albedo.png", "antique_gold_normal.png", "antique_gold_roughness.png", metallic=0.84)
    mat_grass = bk.make_pbr_mat("Mat_GrassTuft", "foliage_grass_albedo.png", alpha_clip=True)

    # --------------------------------------------------------------------------
    # 1. EXPANSIVE MONUMENTAL CATHEDRAL NAVE FLOOR & 4-STEP ALTAR DAIS
    # --------------------------------------------------------------------------
    bm_floor = bmesh.new()
    # Huge continuous nave + side aisle flagstones (44m wide x 26m deep!)
    bk.add_beveled_stone_block(bm_floor, -24.0, 24.0, -0.50, 0.0, -14.0, 12.0, bevel_w=0.02, segments=1)
    # Side-aisle raised stone ambulatory floor borders
    bk.add_beveled_stone_block(bm_floor, -24.0, -13.6, 0.0, 0.22, -13.0, 10.5, bevel_w=0.025, segments=2)
    bk.add_beveled_stone_block(bm_floor, 13.6, 24.0, 0.0, 0.22, -13.0, 10.5, bevel_w=0.025, segments=2)
    bk.finish_bmesh("NaveFloor", bm_floor, mat_floor, col_floor, tile_meters=8.0)

    # Broad Monumental 4-Step Sanctuary Altar Dais (matches 03_scene wide grand steps!)
    bm_dais = bmesh.new()
    step_specs = [
        (9.20, 0.00, 0.18, -3.55),
        (8.65, 0.18, 0.36, -4.10),
        (8.10, 0.36, 0.54, -4.65),
        (7.55, 0.54, 0.72, -5.20),
    ]
    for xh, y0, y1, z_front in step_specs:
        bk.add_beveled_stone_block(bm_dais, -xh, xh, y0, y1, -11.2, z_front, bevel_w=0.025, segments=2)
        bk.add_beveled_stone_block(bm_dais, -(xh + 0.05), (xh + 0.05), y1 - 0.045, y1 + 0.005, z_front - 0.05, z_front + 0.04, bevel_w=0.015, segments=1)
    bk.finish_bmesh("AltarDais", bm_dais, mat_floor, col_floor, tile_meters=8.0)

    # Foreground Ruined Stone Curb & Stepped Parapet Corners (Z = +5.2 .. +6.4 — matches 03_scene bottom frame!)
    bm_fg = bmesh.new()
    bk.add_beveled_stone_block(bm_fg, -18.0, 18.0, -0.55, 0.04, 5.15, 6.80, bevel_w=0.025, segments=2)
    # Stepped ruined stone parapet wings on far left & right foreground (never blocking arena center!)
    for sx in (-1.0, 1.0):
        for x_in, x_out, h_top, z0, z1 in [
            (8.6, 17.0, 0.42, 4.90, 6.20),
            (10.2, 17.0, 0.78, 5.02, 6.10),
            (12.0, 17.0, 1.12, 5.10, 6.02),
        ]:
            a, b = (sx * x_in, sx * x_out) if sx > 0 else (sx * x_out, sx * x_in)
            bk.add_beveled_stone_block(bm_fg, a, b, 0.0, h_top, z0, z1, bevel_w=0.035, segments=2)
    bk.finish_bmesh("ForegroundCurb", bm_fg, mat_wall, col_floor, tile_meters=6.5)

    # --------------------------------------------------------------------------
    # 2. MONUMENTAL APSE WALL (CENTER TRIPTYCH ONLY!) + OPEN SIDE-AISLE CLOISTER ARCADES!
    # --------------------------------------------------------------------------
    z_front, z_back = -10.35, -11.55
    wall_top = 19.60
    bm_wall = bmesh.new()

    # Solid masonry piers ONLY around the 3 Triptych lancet windows (X in [-10.0, +10.0]):
    # Left lancet: X=-6.80, W=3.20 -> [-8.40, -5.20]
    # Center lancet: X=0.00, W=5.40 -> [-2.70, +2.70]
    # Right lancet: X=+6.80, W=3.20 -> [+5.20, +8.40]
    for x0, x1 in [(-10.05, -8.40), (-5.20, -2.70), (2.70, 5.20), (8.40, 10.05)]:
        bk.add_beveled_stone_block(bm_wall, x0, x1, 0.0, wall_top, z_back, z_front, bevel_w=0.02, segments=1)

    # Exact pointed lancet cutouts in central apse wall!
    add_wall_spandrel_arch(bm_wall, -6.80, 3.10, 11.80, 3.20, 0.60, z_front, z_back, wall_top)
    add_wall_spandrel_arch(bm_wall, 0.00, 2.80, 14.60, 5.40, 0.57, z_front, z_back, wall_top)
    add_wall_spandrel_arch(bm_wall, 6.80, 3.10, 11.80, 3.20, 0.60, z_front, z_back, wall_top)

    # Molded dado stringcourse strictly across the apse wall [-10.05, +10.05]
    bk.add_beveled_stone_block(bm_wall, -10.05, 10.05, 2.38, 2.66, z_front - 0.05, z_front + 0.24, bevel_w=0.03, segments=2)
    bk.add_beveled_stone_block(bm_wall, -10.05, 10.05, 0.72, 1.24, z_front - 0.05, z_front + 0.18, bevel_w=0.03, segments=2)

    # OPEN SIDE-AISLE AMBULATORY WALLS BEYOND X = ±10.05 (Recessed DEEP to Z = -15.6 with TALL OPEN POINTED CLOISTER WINDOWS!)
    # Just like images 01, 02, 03, 04: massive open side arches look into deep vaulted aisles & pale daylight exterior!
    for sx in (-1.0, 1.0):
        # Deep back wall of side aisle at Z = -15.6 with tall open pointed cloister window at X = ±13.6!
        x_mid = sx * 13.6
        add_wall_spandrel_arch(bm_wall, x_mid, 2.20, 13.00, 4.40, 0.58, -15.2, -16.2, 19.2)
        # Flanking masonry piers of deep side-aisle back wall
        p1a, p1b = (sx * 10.0, sx * 11.4) if sx > 0 else (sx * 11.4, sx * 10.0)
        p2a, p2b = (sx * 15.8, sx * 21.5) if sx > 0 else (sx * 21.5, sx * 15.8)
        bk.add_beveled_stone_block(bm_wall, p1a, p1b, 0.0, 19.2, -16.2, -15.2, bevel_w=0.02, segments=1)
        bk.add_beveled_stone_block(bm_wall, p2a, p2b, 0.0, 19.2, -16.2, -15.2, bevel_w=0.02, segments=1)
        # Low side-aisle stone parapet balustrade beneath the open cloister arch
        ba, bb = (sx * 10.0, sx * 21.5) if sx > 0 else (sx * 21.5, sx * 10.0)
        bk.add_beveled_stone_block(bm_wall, ba, bb, 0.0, 2.20, -15.4, -14.8, bevel_w=0.03, segments=2)

        # Far outer side-aisle wall (at X = ±21.2) with sculpted Gothic twin-lancet mullions so side windows read rich!
        wx0, wx1 = (20.8, 21.8) if sx > 0 else (-21.8, -20.8)
        bk.add_beveled_stone_block(bm_wall, wx0, wx1, 0.0, 3.2, -16.4, 12.0, bevel_w=0.02, segments=1)
        bk.add_beveled_stone_block(bm_wall, wx0, wx1, 13.0, 21.0, -16.4, 12.0, bevel_w=0.02, segments=1)
        for z_pier in (-12.0, -5.8, 0.4, 6.6):
            bk.add_beveled_stone_block(bm_wall, wx0, wx1, 3.2, 13.0, z_pier - 1.35, z_pier + 1.35, bevel_w=0.03, segments=1)
        # Gothic stone transom & mullion inside outer side-aisle windows
        bk.add_beveled_stone_block(bm_wall, wx0 + 0.15, wx1 - 0.15, 7.6, 8.0, -16.0, 10.5, bevel_w=0.02, segments=1)
        for z_mul in (-8.9, -2.7, 3.5):
            bk.add_beveled_stone_block(bm_wall, wx0 + 0.15, wx1 - 0.15, 3.2, 13.0, z_mul - 0.16, z_mul + 0.16, bevel_w=0.02, segments=1)

    # Vaulted Stone Roof Slabs soaring at Y = 19.2m (fully closed corners, ONE poetic upper-right breach!)
    bk.add_beveled_stone_block(bm_wall, -24.0, 4.5, 19.1, 20.2, -17.0, 14.5, bevel_w=0.03, segments=1)
    bk.add_beveled_stone_block(bm_wall, 4.5, 24.0, 19.1, 20.2, -17.0, -6.0, bevel_w=0.03, segments=1)
    bk.add_beveled_stone_block(bm_wall, 4.5, 24.0, 19.1, 20.2, -1.2, 14.5, bevel_w=0.03, segments=1)
    bk.add_beveled_stone_block(bm_wall, 9.5, 24.0, 19.1, 20.2, -6.0, -1.2, bevel_w=0.03, segments=1)
    # Upper spandrel wall band closing any top gap behind transverse front vault
    bk.add_beveled_stone_block(bm_wall, -24.0, 24.0, 18.8, 22.0, -16.4, -15.4, bevel_w=0.02, segments=1)

    bk.finish_bmesh("ApseWallAndVaultCeiling", bm_wall, mat_wall, col_walls, tile_meters=9.5)

    # --------------------------------------------------------------------------
    # 3. SOARING MULTI-TIERED GOTHIC POINTED ARCHES & QUADRIPARTITE VAULT RIBS!
    # --------------------------------------------------------------------------
    bm_ribs = bmesh.new()
    bm_boss = bmesh.new()

    # Apse Monumental Framing Pointed Arches above the 3 Triptych Bays!
    add_pointed_rib_molded(bm_ribs, (-3.85, 12.80, -9.55), (3.85, 12.80, -9.55), 18.00, 0.78, 0.90, 24)
    add_pointed_rib_molded(bm_ribs, (-10.00, 12.20, -9.55), (-3.85, 12.80, -9.55), 16.20, 0.68, 0.80, 20)
    add_pointed_rib_molded(bm_ribs, (3.85, 12.80, -9.55), (10.00, 12.20, -9.55), 16.20, 0.68, 0.80, 20)
    # Open side-aisle entrance pointed arches (X = ±10.0 to ±16.5)!
    add_pointed_rib_molded(bm_ribs, (-16.60, 12.00, -9.55), (-10.00, 12.20, -9.55), 15.80, 0.64, 0.74, 18)
    add_pointed_rib_molded(bm_ribs, (10.00, 12.20, -9.55), (16.60, 12.00, -9.55), 15.80, 0.64, 0.74, 18)

    # Colossal Transverse Nave Pointed Arches framing the receding perspective!
    add_pointed_rib_molded(bm_ribs, (-12.20, 12.60, -3.20), (12.20, 12.60, -3.20), 19.00, 0.82, 0.94, 24)
    add_pointed_rib_molded(bm_ribs, (-14.20, 13.00, 3.60), (14.20, 13.00, 3.60), 19.30, 0.88, 1.00, 24)
    add_pointed_rib_molded(bm_ribs, (-16.00, 13.40, 10.20), (16.00, 13.40, 10.20), 19.50, 0.92, 1.05, 24)

    # Dramatic Longitudinal Side Arcade Pointed Arches (receding from foreground to apse!)
    for sx in (-1.0, 1.0):
        add_pointed_rib_molded(bm_ribs, (sx * 10.00, 12.20, -9.55), (sx * 12.20, 12.60, -3.20), 16.80, 0.68, 0.80, 18)
        add_pointed_rib_molded(bm_ribs, (sx * 12.20, 12.60, -3.20), (sx * 14.20, 13.00, 3.60), 17.20, 0.72, 0.84, 18)
        add_pointed_rib_molded(bm_ribs, (sx * 14.20, 13.00, 3.60), (sx * 16.00, 13.40, 10.20), 17.60, 0.76, 0.88, 18)

        # Secondary outer side-aisle pointed tracery mullions inside the open cloister windows!
        cx = sx * 13.6
        for mx in (-1.1, 0.0, 1.1):
            bk.add_beveled_stone_block(bm_ribs, cx + mx - 0.10, cx + mx + 0.10, 2.20, 11.40, -15.8, -15.3, bevel_w=0.02, segments=1)
        bk.add_beveled_stone_block(bm_ribs, cx - 2.1, cx + 2.1, 6.60, 6.86, -15.8, -15.3, bevel_w=0.02, segments=1)
        # Side-aisle vault transverse ribs
        add_pointed_rib_molded(bm_ribs, (sx * 12.20, 12.20, -3.20), (sx * 20.80, 12.20, -3.20), 16.20, 0.52, 0.62, 16)
        add_pointed_rib_molded(bm_ribs, (sx * 14.20, 12.60, 3.60), (sx * 20.80, 12.60, 3.60), 16.60, 0.52, 0.62, 16)

    # Crossing Diagonal Quadripartite Groin Vault Ribs soaring overhead!
    add_pointed_rib_molded(bm_ribs, (-10.00, 12.20, -9.55), (12.20, 12.60, -3.20), 18.80, 0.44, 0.54, 22)
    add_pointed_rib_molded(bm_ribs, (10.00, 12.20, -9.55), (-12.20, 12.60, -3.20), 18.80, 0.44, 0.54, 22)
    add_pointed_rib_molded(bm_ribs, (-12.20, 12.60, -3.20), (14.20, 13.00, 3.60), 19.10, 0.46, 0.56, 22)
    add_pointed_rib_molded(bm_ribs, (12.20, 12.60, -3.20), (-14.20, 13.00, 3.60), 19.10, 0.46, 0.56, 22)

    # Fractured jagged stone ribs around the restrained upper-right vault roof breach
    for idx, (cx, cy, cz, dims, ry) in enumerate([
        (4.55, 18.75, -3.80, (1.10, 0.85, 2.20), 0.14),
        (9.35, 18.70, -3.20, (1.05, 0.90, 2.40), -0.18),
        (6.85, 18.82, -5.90, (2.40, 0.80, 0.95), 0.08),
    ]):
        add_chipped_stone(bm_ribs, (cx, cy, cz), dims, ry, seed=90 + idx)

    # Sculpted Gilded Keystone Bosses at vault rib intersections!
    for bx, by, bz in [(0.0, 18.00, -9.50), (0.0, 18.80, -6.40), (0.0, 19.00, -3.20), (0.0, 19.15, 0.20), (-6.80, 16.20, -9.50), (6.80, 16.20, -9.50)]:
        bk.add_lathe_profile(bm_boss, [(0.24, -0.26), (0.46, -0.08), (0.48, 0.08), (0.30, 0.24)], 10, (bx, by, bz))

    bk.finish_bmesh("GothicVaultRibs", bm_ribs, mat_pillar, col_walls, tile_meters=4.5, smooth_angle=35.0)
    bk.finish_bmesh("VaultGoldBosses", bm_boss, mat_gold, col_walls, tile_meters=1.8, smooth_angle=45.0)

    # --------------------------------------------------------------------------
    # 4. DISTANT EXTERIOR CATHEDRAL SPIRES & CLOISTER BUTTRESSES (Atmospheric Depth!)
    # --------------------------------------------------------------------------
    bm_ext = bmesh.new()
    # Distant misty gothic spires & flying buttress towers visible through side cloisters AND shattered central glass!
    for ex, ez, h_tower in [
        (-18.5, -24.0, 22.0), (-13.0, -25.5, 18.5), (-5.2, -23.0, 21.0),
        (5.2, -23.0, 21.0), (13.0, -25.5, 18.5), (18.5, -24.0, 22.0),
    ]:
        bk.add_beveled_stone_block(bm_ext, ex - 0.95, ex + 0.95, 0.0, h_tower, ez - 0.95, ez + 0.95, bevel_w=0.08, segments=1)
        # Pointed Gothic spire pinnacle atop distant tower
        bk.add_lathe_profile(bm_ext, [(0.92, h_tower), (0.06, h_tower + 5.8)], segments=4, center_g=(ex, 0.0, ez))
    # Distant flying buttress arcade spanning behind apse
    add_pointed_rib_molded(bm_ext, (-5.2, 8.8, -23.0), (5.2, 8.8, -23.0), 15.2, 0.95, 1.05, 16)
    add_pointed_rib_molded(bm_ext, (-18.5, 8.2, -24.0), (-13.0, 8.2, -25.5), 14.0, 0.85, 0.95, 14)
    add_pointed_rib_molded(bm_ext, (13.0, 8.2, -25.5), (18.5, 8.2, -24.0), 14.0, 0.85, 0.95, 14)
    bk.finish_bmesh("ExteriorCloister", bm_ext, mat_wall, col_ext, tile_meters=8.0)

    # --------------------------------------------------------------------------
    # 5. RESTRAINED CHIPPED MASONRY RUBBLE & SPARSE FLOOR/STEP GRASS TUFTS
    # --------------------------------------------------------------------------
    bm_rub = bmesh.new()
    for idx, (gx, gy, gz, dims, ry) in enumerate([
        (-12.6, 0.22, 4.1, (0.95, 0.44, 0.65), 0.25),
        (-11.5, 0.15, 4.5, (0.60, 0.30, 0.48), -0.42),
        (12.5, 0.22, 4.0, (0.90, 0.46, 0.68), -0.32),
        (11.4, 0.15, 4.6, (0.56, 0.30, 0.46), 0.55),
        (-10.8, 0.18, -7.2, (0.72, 0.36, 0.52), 0.18),
        (10.9, 0.18, -7.0, (0.68, 0.38, 0.54), -0.22),
    ]):
        add_chipped_stone(bm_rub, (gx, gy, gz), dims, ry, seed=300 + idx)
    bk.finish_bmesh("CathedralRubble", bm_rub, mat_wall, col_det, tile_meters=4.0, smooth_angle=35.0)

    bm_grass = bmesh.new()
    uv_g = bm_grass.loops.layers.uv.verify()
    tuft_spots = [
        (-11.8, 0.0, 4.4, 0.72, 0.52), (-9.2, 0.0, 4.7, 0.58, 0.42),
        (-5.8, 0.0, 4.9, 0.52, 0.38), (-2.6, 0.0, 5.0, 0.46, 0.34),
        (2.8, 0.0, 5.0, 0.48, 0.35), (6.1, 0.0, 4.8, 0.56, 0.40),
        (9.4, 0.0, 4.6, 0.64, 0.46), (11.9, 0.0, 4.3, 0.74, 0.54),
        (-8.2, 0.18, -3.52, 0.52, 0.38), (-4.4, 0.18, -3.52, 0.44, 0.32),
        (4.6, 0.18, -3.52, 0.46, 0.34), (8.1, 0.18, -3.52, 0.52, 0.38),
        (-11.8, 0.0, -2.6, 0.64, 0.48), (11.9, 0.0, -2.5, 0.66, 0.48),
        (-9.4, 0.0, -8.8, 0.60, 0.45), (9.5, 0.0, -8.7, 0.60, 0.45),
    ]
    for idx, (gx, gy, gz, w, h) in enumerate(tuft_spots):
        for ang_deg in (16.0 + idx * 17.0, 74.0 + idx * 17.0, 132.0 + idx * 17.0):
            ang = math.radians(ang_deg)
            dx, dz = math.cos(ang) * (w * 0.5), math.sin(ang) * (w * 0.5)
            v0 = bm_grass.verts.new(bk.g2b(gx - dx, gy, gz - dz))
            v1 = bm_grass.verts.new(bk.g2b(gx + dx, gy, gz + dz))
            v2 = bm_grass.verts.new(bk.g2b(gx + dx * 1.06, gy + h * 0.55, gz + dz * 1.06 + 0.03))
            v3 = bm_grass.verts.new(bk.g2b(gx - dx * 1.06, gy + h * 0.55, gz - dz * 1.06 + 0.03))
            v4 = bm_grass.verts.new(bk.g2b(gx + dx * 1.12, gy + h, gz + dz * 1.12 + 0.07))
            v5 = bm_grass.verts.new(bk.g2b(gx - dx * 1.12, gy + h, gz - dz * 1.12 + 0.07))
            f1 = bm_grass.faces.new([v0, v1, v2, v3])
            for loop, uv in zip(f1.loops, [(0, 0), (1, 0), (1, 0.55), (0, 0.55)]):
                loop[uv_g].uv = uv
            f2 = bm_grass.faces.new([v3, v2, v4, v5])
            for loop, uv in zip(f2.loops, [(0, 0.55), (1, 0.55), (1, 1), (0, 1)]):
                loop[uv_g].uv = uv
    bk.finish_bmesh("CathedralGrassTufts", bm_grass, mat_grass, col_det, auto_uv=False, smooth_angle=60.0)

    bk.save_and_export(
        os.path.join(bk.MODELS_BLEND_DIR, "mod_cathedral_shell.blend"),
        os.path.join(bk.GLB_OUT_DIR, "mod_cathedral_shell.glb"),
    )


if __name__ == "__main__":
    main()
