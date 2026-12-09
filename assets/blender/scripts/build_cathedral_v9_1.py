# -*- coding: utf-8 -*-
"""Cathedral HD-2D V9.1 — Historical Gothic Architecture Correction & Pier/Floor Reconstruction (Blender 4.5.10 LTS).

STRICT ISOLATION:
  - Saves editable master scene ONLY to: assets/blender/scenes/cathedral_v9_1.blend
  - Exports clean MikkTSpace GLBs ONLY to: game/assets/models/cathedral_v9_1/
  - NEVER modifies V6, V7, V7.1, V8, or V9 historical GLBs or .blend files!

IMPLEMENTS GATES G1, P1, F1, T1:
  1. Gate G1 — 100% Historical Layout Lock Restoration:
       * Preserves EXACT V6/V7.1 apse wall, 2.50m deep splayed embrasures, 4-order archivolts,
         3-tier blind-arcade dado, overarching hood-arches, spandrel oculi, and ALL 20 side-aisle
         and back-ambulatory traceried lancet openings!
       * Preserves EXACT stained-glass triptych coordinates & dimensions:
           Glass_Center: X=0.00, W=8.20m, sill=3.80m, H=17.80m, Godot Z=-16.44m (independent shatterable mesh!)
           Glass_Left:   X=-10.50, W=5.10m, sill=4.20m, H=10.40m, Godot Z=-16.44m
           Glass_Right:  X=+10.50, W=5.10m, sill=4.20m, H=10.40m, Godot Z=-16.44m
       * Removes ALL gilded tips from stone capitals/oculi (monochrome sculpted stone ONLY!).
       * Replaces box UV on apse engaged shafts & jamb colonnettes with true cylindrical UV!
  2. Gate P1 + T1 — Gothic Compound Clustered Pier Reconstruction (Chartres Pilier Cantonne + Salisbury Purbeck):
       * Exports 16-seg, 24-seg (production), and 32-seg comparison GLBs inside exact V7.1 pier envelope (H=23.38m).
       * Monolithic cylindrical dressed-limestone core built from 7 large medieval stone drums (~2.2m course height)
         with subtle chamfered horizontal drum joints (ZERO rectangular brick grid!).
       * 4 cardinal engaged limestone shafts (16-seg with delicate Gothic fillet) + 4 diagonal slender shafts
         (12-seg Mat_Dark_Decorative_Limestone — Salisbury Purbeck fossiliferous limestone).
       * TRUE cylindrical / circumference-continuous UV mapping with per-drum phase stagger (ZERO box UV!).
       * Pure monochrome 3D carved limestone double-tier foliate capital (16 sculpted acanthus/crocket leaves,
         ZERO gilded paint!), 3-tier moulded abacus, tas-de-charge vault springing, and stepped water-table plinth.
  3. Gate F1 — Weathered Medieval Limestone Flagstone Floor & Historic Dais Reconstruction:
       * Exports Method A (macro multi-slab UV) AND Hybrid Production (macro multi-slab UV + merged 3D pier plinth
         paving collars + ledger-stone flush inlays + multi-block worn cantilevered 5-step dais with subtle historic
         joint bevels + flush 8.8m Sun-Eye stone medallion).
       * Exact V7.1 floor/dais/combat plane heights — ZERO gameplay collision or hitbox drift!
"""
from __future__ import annotations

import json
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

ROOT = r"D:\GameDev\game_dev"
sys.path.insert(0, os.path.join(ROOT, "assets", "blender", "scripts"))
import build_cathedral_v6 as v6  # noqa: E402

OUT_BLEND = os.path.join(ROOT, "assets", "blender", "scenes", "cathedral_v9_1.blend")
OUT_DIR = os.path.join(ROOT, "game", "assets", "models", "cathedral_v9_1")
STATS_JSON = os.path.join(ROOT, "reviews", "cathedral_v9_1", "blender_v9_1_geometry_stats.json")
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(STATS_JSON), exist_ok=True)

TILE_WALL_M = 4.0
TILE_SHAFT_M = 4.0
TILE_FLOOR_M = 4.8   # Larger macro tile period eliminates short-period floor repetition!
TILE_AISLE_M = 5.2

# Unified V9.1 Regional Medieval Limestone Material Table
V91_MATS = [
    ("Mat_Ashlar_Limestone",       (0.55, 0.53, 0.50, 1.0), 0.86, 0.00),  # 0: Main ashlar cathedral walls
    ("Mat_Carved_Limestone",       (0.62, 0.60, 0.56, 1.0), 0.82, 0.00),  # 1: Pure sculpted stone capitals, ribs, tracery, trims
    ("Mat_Antique_Gold",           (0.56, 0.44, 0.25, 1.0), 0.52, 0.88),  # 2: Restrained aged bronze/brass ONLY for Armillary/altar accents
    ("Mat_Wrought_Iron",           (0.18, 0.19, 0.21, 1.0), 0.68, 0.88),  # 3: Lead cames, saddle bars, iron frames
    ("Mat_Glass_Center",           (0.75, 0.62, 0.90, 1.0), 0.12, 0.00),  # 4: Central Boss-HP shatterable Sun-Eye stained glass
    ("Mat_Glass_Left",             (0.62, 0.58, 0.92, 1.0), 0.12, 0.00),  # 5: Left narrative lancet stained glass
    ("Mat_Glass_Right",            (0.68, 0.58, 0.90, 1.0), 0.12, 0.00),  # 6: Right narrative lancet stained glass
    ("Mat_Dressed_Limestone",      (0.60, 0.58, 0.55, 1.0), 0.84, 0.00),  # 7: Continuous dressed pier shafts (ZERO brick grid!)
    ("Mat_Floor_Ceremonial",       (0.52, 0.50, 0.47, 1.0), 0.74, 0.00),  # 8: Historic choir & ceremonial flagstones
    ("Mat_Floor_Aisle_Weathered",  (0.45, 0.44, 0.42, 1.0), 0.84, 0.00),  # 9: Damp dusty side-aisle & ledger-border limestone
    ("Mat_Floor_Combat_Flagstone", (0.50, 0.48, 0.45, 1.0), 0.66, 0.00),  # 10: Centuries-worn main nave limestone flagstones
    ("Mat_Floor_Medallion",        (0.51, 0.49, 0.46, 1.0), 0.72, 0.00),  # 11: Calmed carved stone 8.8m Sun-Eye floor medallion
    ("Mat_Fine_Honed_Step_Tread",  (0.57, 0.54, 0.50, 1.0), 0.68, 0.00),  # 12: Aged worn honed limestone stair treads (NOT white!)
    ("Mat_Fine_Honed_Step_Riser",  (0.48, 0.46, 0.43, 1.0), 0.84, 0.00),  # 13: Recessed aged limestone stair risers
    ("Mat_Weathered_Limestone",    (0.47, 0.45, 0.43, 1.0), 0.88, 0.00),  # 14: Weathered plinths, lower damp walls, outer aisle stone
    ("Mat_Altar_Cloth",            (0.32, 0.16, 0.34, 1.0), 0.90, 0.00),  # 15: Liturgical altar frontal / runners
    ("Mat_Celestial_Orb",          (0.14, 0.10, 0.26, 1.0), 0.30, 0.25),  # 16: Starfield orb
    ("Mat_Dark_Decorative_Stone",  (0.33, 0.35, 0.37, 1.0), 0.68, 0.00),  # 17: Salisbury Purbeck-inspired dark fossiliferous limestone shafts
    ("Mat_Fine_Honed_Altar",       (0.59, 0.56, 0.52, 1.0), 0.70, 0.00),  # 18: Fine honed aged limestone Hero Altar
]


def make_v91_materials():
    mats = []
    for name, col, rough, met in V91_MATS:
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
    if len(obj.data.materials) == 0:
        for m in mats:
            obj.data.materials.append(m)
    else:
        for i, m in enumerate(mats):
            if i < len(obj.data.materials):
                obj.data.materials[i] = m
            else:
                obj.data.materials.append(m)


def export_glb(objs, glb_name: str, stats_dict: dict):
    if not isinstance(objs, list):
        objs = [objs]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        if obj.type == "MESH":
            # Respect smooth cylindrical shafts while keeping architectural crisp edges sharp
            m_tri = obj.modifiers.new("TriNgons", "TRIANGULATE")
            m_tri.min_vertices = 5
            bpy.ops.object.modifier_apply(modifier=m_tri.name)
    out_p = os.path.join(OUT_DIR, glb_name)
    bpy.ops.export_scene.gltf(
        filepath=out_p, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_normals=True,
        export_tangents=True, export_texcoords=True, export_materials="EXPORT",
    )
    verts = sum(len(o.data.vertices) for o in objs if o.type == "MESH")
    tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in objs if o.type == "MESH")
    kb = os.path.getsize(out_p) // 1024
    stats_dict[glb_name] = {"objects": len(objs), "vertices": verts, "triangles": tris, "size_kb": kb}
    print(f"[cathedral_v9_1] exported {glb_name:34s} | verts={verts:6,d} | tris={tris:7,d} | {kb:4d} KB", flush=True)


# ==============================================================================
# TRUE CYLINDRICAL / CIRCUMFERENCE-CONTINUOUS SHAFT BUILDER (ZERO BOX UV!)
# ==============================================================================
def add_cylindrical_stone_drum(
    bm: bmesh.types.BMesh,
    uv_lay,
    cx: float,
    cy: float,
    z0: float,
    z1: float,
    r0: float,
    r1: float,
    segs: int = 24,
    mat_idx: int = 7,
    tile_m: float = TILE_SHAFT_M,
    u_phase: float = 0.0,
    chamfer_h: float = 0.018,
    chamfer_in: float = 0.008,
    fillet_angle: float | None = None,
    smooth: bool = True,
):
    """Builds a true continuous circular/filleted limestone drum with seam-safe circumference-continuous UVs.

    Creates explicit UV seam vertices at k=0 and k=segs so u runs smoothly from u_phase to u_phase + circ/tile_m
    with ZERO wrap-around folding, ZERO box-projection discontinuity, and authentic horizontal drum bevels!
    """
    h = z1 - z0
    if h < 1e-4:
        return

    # 4 vertical stations per drum: recessed bottom joint -> lower shoulder -> upper shoulder -> recessed top joint
    if chamfer_h > 0.002 and h > chamfer_h * 4.0:
        z_levels = [
            (z0, r0 - chamfer_in, r1 - chamfer_in),
            (z0 + chamfer_h, r0, r1),
            (z1 - chamfer_h, r0, r1),
            (z1, r0 - chamfer_in, r1 - chamfer_in),
        ]
    else:
        z_levels = [(z0, r0, r1), (z1, r0, r1)]

    avg_r = 0.5 * (r0 + r1)
    circ = 2.0 * math.pi * avg_r
    u_span = circ / tile_m

    # Build rings with segs+1 vertices to keep cylindrical UV seam clean & unwrap-distortion-free!
    rings = []
    for zl, rb, rt in z_levels:
        t = (zl - z0) / max(h, 1e-5)
        rr = rb + (rt - rb) * t
        ring = []
        for k in range(segs + 1):
            frac = k / float(segs)
            th = frac * 2.0 * math.pi
            # Optional delicate High Gothic Chartres/Amiens front fillet crest along outward axis
            r_eff = rr
            if fillet_angle is not None:
                d_ang = abs(math.atan2(math.sin(th - fillet_angle), math.cos(th - fillet_angle)))
                if d_ang < 0.22:
                    r_eff = rr * (1.0 + 0.055 * (1.0 - d_ang / 0.22))
            vx = cx + math.cos(th) * r_eff
            vy = cy + math.sin(th) * r_eff
            ring.append((bm.verts.new((vx, vy, zl)), u_phase + frac * u_span, zl / tile_m))
        rings.append(ring)

    for ri in range(len(rings) - 1):
        ra, rb = rings[ri], rings[ri + 1]
        is_bevel = (len(rings) == 4 and (ri == 0 or ri == 2))
        for k in range(segs):
            v00, u00, w00 = ra[k]
            v10, u10, w10 = ra[k + 1]
            v11, u11, w11 = rb[k + 1]
            v01, u01, w01 = rb[k]
            try:
                f = bm.faces.new((v00, v10, v11, v01))
                f.material_index = mat_idx
                f.smooth = smooth and (not is_bevel)
                for lp, uvc in zip(f.loops, [(u00, w00), (u10, w10), (u11, w11), (u01, w01)]):
                    lp[uv_lay].uv = uvc
            except ValueError:
                pass


def add_sculpted_limestone_acanthus_leaf(
    bm: bmesh.types.BMesh,
    center_xy,
    ang_rad: float,
    z0: float,
    z1: float,
    r0: float,
    r1: float,
    half_w: float,
    curl: float,
    mat_stone: int = 1,
):
    """Pure 100% MONOCHROME CARVED LIMESTONE High Gothic crocket/acanthus capital leaf (ZERO gold paint!)."""
    cx, cy = center_xy
    rad_v = Vector((math.cos(ang_rad), math.sin(ang_rad), 0.0))
    tan_v = Vector((-math.sin(ang_rad), math.cos(ang_rad), 0.0))
    up_v = Vector((0.0, 0.0, 1.0))
    base_xy = Vector((cx, cy, 0.0))
    # Deeply undercut High Gothic crocket profile (Notre-Dame / Chartres style!)
    stations = [
        (0.00, 0.00, 0.72, 0.078),
        (0.26, 0.06, 1.08, 0.106),
        (0.55, 0.13, 1.22, 0.122),
        (0.82, 0.22, 0.92, 0.102),
        (1.00, 0.34 + curl, 0.58, 0.082),
        (0.90, 0.40 + curl * 1.22, 0.36, 0.058),
    ]
    rings = []
    for th, ro, ws, tk in stations:
        zz = z0 + (z1 - z0) * th
        rr = r0 + (r1 - r0) * (th ** 1.15) + ro
        hw = half_w * ws
        c_p = base_xy + rad_v * rr + up_v * zz
        pts_s = [
            c_p - tan_v * hw - rad_v * 0.04,
            c_p - tan_v * (hw * 0.45) + rad_v * (tk * 0.68),
            c_p + rad_v * tk,
            c_p + tan_v * (hw * 0.45) + rad_v * (tk * 0.68),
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
                f.material_index = mat_stone
                f.smooth = False
            except ValueError:
                pass
    try:
        bm.faces.new(rings[0][::-1]).material_index = mat_stone
        bm.faces.new(rings[-1]).material_index = mat_stone
    except ValueError:
        pass


# ==============================================================================
# 1. GATE P1 + T1 — RECONSTRUCTED HIGH GOTHIC COMPOUND CLUSTERED PIER
# ==============================================================================
def build_v91_clustered_pier(mats, core_segs: int = 24, name: str = "V9_1_ClusteredPier"):
    """Rebuilds the compound Gothic pier inside exact V7.1 envelope (H=23.38m) with TRUE cylindrical UV."""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    shaft_faces_before = set()

    # A. Stepped Water-Table Octagonal Plinth & Attic Base Mouldings (Z = 0.00 -> 2.26m)
    v6.add_cyl(bm, (0, 0, 0.00), (0, 0, 0.34), 1.56, 1.52, 8, 14)   # Weathered stone foot
    v6.add_cyl(bm, (0, 0, 0.34), (0, 0, 0.56), 1.52, 1.32, 8, 14)   # Bold Gothic water-table bevel
    v6.add_cyl(bm, (0, 0, 0.56), (0, 0, 1.48), 1.28, 1.24, 8, 14)   # Octagonal plinth drum
    # Carved pointed blind-arch stone relief frames on 4 cardinal plinth faces
    for k in range(4):
        ang = k * math.pi * 0.5
        nx, ny = math.cos(ang), math.sin(ang)
        tx, ty = -ny, nx
        cx, cy = nx * 1.19, ny * 1.19
        for s_t in (-0.36, 0.36):
            v6.add_box(bm, (cx + tx * s_t, cy + ty * s_t, 1.00), (0.14, 0.14, 0.84), 1, 0.016, (0, 0, ang))
        v6.add_box(bm, (cx, cy, 1.40), (0.16, 0.88, 0.12), 1, 0.015, (0, 0, ang))
        v6.add_box(bm, (cx, cy, 0.60), (0.16, 0.88, 0.10), 1, 0.015, (0, 0, ang))
        p_arch = [(cx + nx * 0.04 + tx * px, cy + ny * 0.04 + ty * px, pz)
                  for px, pz in v6.arch_outline_xz(0.0, 0.28, 0.66, 0.68, v6.ARCH_GOTHIC, n_arch=6)]
        v6.add_swept_rib(bm, p_arch[2:-2], 0.045, 0.055, 1)

    # Attic water-holding stone base mouldings (lower torus, scotia hollow, upper torus)
    v6.add_cyl(bm, (0, 0, 1.48), (0, 0, 1.66), 1.28, 1.08, 8, 1)
    v6.add_cyl(bm, (0, 0, 1.66), (0, 0, 1.82), 1.06, 1.06, 16, 1)
    v6.add_torus_ring(bm, (0, 0, 1.90), 0.90, 0.13, seg_maj=core_segs, seg_min=8, mat_idx=1, smooth=True)
    v6.add_cyl(bm, (0, 0, 1.98), (0, 0, 2.16), 0.80, 0.78, core_segs, 1, smooth=True)
    v6.add_torus_ring(bm, (0, 0, 2.22), 0.82, 0.095, seg_maj=core_segs, seg_min=8, mat_idx=1, smooth=True)

    # Individual Attic stone bases under the 4 cardinal + 4 diagonal engaged shafts
    z0, z1 = 2.26, 17.65
    for k in range(4):
        a = k * math.pi * 0.5
        sx, sy = math.cos(a) * 0.57, math.sin(a) * 0.57
        v6.add_cyl(bm, (sx, sy, z0 - 0.18), (sx, sy, z0 + 0.04), 0.35, 0.29, 16, 1, smooth=True)
        v6.add_torus_ring(bm, (sx, sy, z0 + 0.08), 0.28, 0.058, seg_maj=16, seg_min=6, mat_idx=1, smooth=True)
        da = a + math.pi * 0.25
        dx, dy = math.cos(da) * 0.62, math.sin(da) * 0.62
        v6.add_cyl(bm, (dx, dy, z0 - 0.14), (dx, dy, z0 + 0.04), 0.22, 0.17, 12, 1, smooth=True)
        v6.add_torus_ring(bm, (dx, dy, z0 + 0.06), 0.165, 0.038, seg_maj=12, seg_min=6, mat_idx=1, smooth=True)

    # Subtle medieval dressed limestone shaft annulets (Salisbury/Chartres structural shaft-rings, Mat_Carved_Limestone)
    for az in (8.40, 13.80):
        v6.add_torus_ring(bm, (0, 0, az), 0.78, 0.075, seg_maj=core_segs, seg_min=8, mat_idx=1, smooth=True)
        for k in range(4):
            a = k * math.pi * 0.5
            v6.add_torus_ring(bm, (math.cos(a) * 0.57, math.sin(a) * 0.57, az), 0.275, 0.042, seg_maj=16, seg_min=6, mat_idx=1, smooth=True)
            da = a + math.pi * 0.25
            v6.add_torus_ring(bm, (math.cos(da) * 0.62, math.sin(da) * 0.62, az), 0.165, 0.032, seg_maj=12, seg_min=6, mat_idx=1, smooth=True)

    # C. PURE MONOCHROME 3D SCULPTED LIMESTONE GOTHIC ACANTHUS CAPITAL (Z = 17.65 -> 19.65m — ZERO GOLD!)
    v6.add_torus_ring(bm, (0, 0, 17.68), 0.80, 0.095, seg_maj=core_segs, seg_min=8, mat_idx=1, smooth=True)
    v6.add_torus_ring(bm, (0, 0, 17.82), 0.77, 0.048, seg_maj=core_segs, seg_min=8, mat_idx=1, smooth=True)  # Stone astragal!
    v6.add_cyl(bm, (0, 0, 17.78), (0, 0, 18.60), 0.68, 0.84, core_segs, 1, smooth=True)
    v6.add_cyl(bm, (0, 0, 18.60), (0, 0, 19.34), 0.84, 1.08, core_segs, 1, smooth=True)
    for i in range(8):
        add_sculpted_limestone_acanthus_leaf(bm, (0, 0), (i / 8.0) * 2.0 * math.pi, 17.78, 18.74, 0.68, 0.96, 0.30, 0.08, mat_stone=1)
    for i in range(8):
        add_sculpted_limestone_acanthus_leaf(bm, (0, 0), (i / 8.0) * 2.0 * math.pi + math.pi / 8.0, 18.08, 19.34, 0.74, 1.16, 0.32, 0.12, mat_stone=1)
    v6.add_torus_ring(bm, (0, 0, 19.30), 1.24, 0.055, seg_maj=core_segs, seg_min=8, mat_idx=1, smooth=True)

    # D. Heavy 3-Tier Moulded Octagonal Stone Abacus + Tas-de-Charge Springing (Z = 19.32 -> 23.38m)
    v6.add_cyl(bm, (0, 0, 19.32), (0, 0, 19.56), 1.30, 1.46, 8, 1)
    v6.add_cyl(bm, (0, 0, 19.56), (0, 0, 19.86), 1.54, 1.54, 8, 1)
    v6.add_cyl(bm, (0, 0, 19.86), (0, 0, 20.06), 1.54, 1.22, 8, 1)
    v6.add_cyl(bm, (0, 0, 20.06), (0, 0, 23.35), 0.82, 1.00, 16, 1, smooth=True)
    for k in range(4):
        a = k * math.pi * 0.5
        v6.add_cyl(bm, (math.cos(a) * 0.56, math.sin(a) * 0.56, 20.00),
                   (math.cos(a) * 0.84, math.sin(a) * 0.84, 23.38), 0.22, 0.32, 12, 1, smooth=True)

    # Apply box UV ONLY to plinth/capital/abacus faces BEFORE adding cylindrical shafts!
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    v6.apply_metric_box_uv(bm, TILE_WALL_M)
    non_shaft_faces = set(bm.faces)

    # B. TRUE MONOLITHIC MULTI-DRUM CYLINDRICAL CORE + 4+4 ENGAGED SHAFTS WITH CONTINUOUS CYLINDRICAL UV!
    #    7 medieval stone drum courses (~2.20m each) — subtle horizontal drum bevels, ZERO vertical brick grid!
    n_drums = 7
    drum_zs = [z0 + (z1 - z0) * (i / float(n_drums)) for i in range(n_drums + 1)]
    rng = random.Random(9101)
    for di in range(n_drums):
        za, zb = drum_zs[di], drum_zs[di + 1]
        ta = (za - z0) / (z1 - z0)
        tb = (zb - z0) / (z1 - z0)
        ra = 0.64 - 0.04 * ta
        rb = 0.64 - 0.04 * tb
        add_cylindrical_stone_drum(
            bm, uv_lay, 0.0, 0.0, za, zb, ra, rb,
            segs=core_segs, mat_idx=7, tile_m=TILE_SHAFT_M,
            u_phase=rng.uniform(0.0, 1.0), chamfer_h=0.020, chamfer_in=0.009, smooth=True,
        )

    # 4 Cardinal Engaged Limestone Shafts (Chartres Pilier Cantonne responds) + 4 Diagonal Purbeck Shafts (Salisbury)
    card_segs = max(12, core_segs // 2 + 4)  # 16 for 24-seg core
    diag_segs = max(10, core_segs // 2)      # 12 for 24-seg core
    for k in range(4):
        a = k * math.pi * 0.5
        sx, sy = math.cos(a) * 0.57, math.sin(a) * 0.57
        # 5 large tall monolith drums per cardinal shaft (~3.0m each)
        for di in range(5):
            za = (z0 + 0.08) + (z1 - z0 - 0.08) * (di / 5.0)
            zb = (z0 + 0.08) + (z1 - z0 - 0.08) * ((di + 1) / 5.0)
            ta = (za - z0) / (z1 - z0)
            tb = (zb - z0) / (z1 - z0)
            add_cylindrical_stone_drum(
                bm, uv_lay, sx, sy, za, zb,
                0.260 * (1.0 - 0.04 * ta), 0.260 * (1.0 - 0.04 * tb),
                segs=card_segs, mat_idx=7, tile_m=TILE_SHAFT_M,
                u_phase=rng.uniform(0.0, 1.0), chamfer_h=0.015, chamfer_in=0.006,
                fillet_angle=a, smooth=True,
            )

        # Diagonal recessed slender Purbeck-style dark fossiliferous limestone colonnettes (Salisbury!)
        da = a + math.pi * 0.25
        dx, dy = math.cos(da) * 0.62, math.sin(da) * 0.62
        for di in range(4):
            za = (z0 + 0.06) + (z1 - z0 - 0.06) * (di / 4.0)
            zb = (z0 + 0.06) + (z1 - z0 - 0.06) * ((di + 1) / 4.0)
            ta = (za - z0) / (z1 - z0)
            tb = (zb - z0) / (z1 - z0)
            add_cylindrical_stone_drum(
                bm, uv_lay, dx, dy, za, zb,
                0.152 * (1.0 - 0.03 * ta), 0.152 * (1.0 - 0.03 * tb),
                segs=diag_segs, mat_idx=17, tile_m=TILE_SHAFT_M,
                u_phase=rng.uniform(0.0, 1.0), chamfer_h=0.012, chamfer_in=0.005,
                fillet_angle=None, smooth=True,
            )

    shaft_faces = [f for f in bm.faces if f not in non_shaft_faces]
    bmesh.ops.recalc_face_normals(bm, faces=shaft_faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


# ==============================================================================
# 2. GATE G1 — 100% RESTORED APSE, ARCHES, SIDE AISLES & SEPARABLE BOSS GLASS
# ==============================================================================
def build_v91_apse_and_arches(mats):
    """Restores EXACT V6/V7.1 apse/window/side-aisle geometry with ZERO layout drift,
    removes ALL gold paint from stone capitals/oculi, applies cylindrical UV to engaged shafts,
    and splits Glass_Center into an independent shatterable node with hollow exterior behind!
    """
    # Build exact V6 apse & arches first to guarantee 0.000m coordinate regression on ALL openings!
    obj_raw = v6.build_v6_apse_and_arches(mats)

    # Convert to bmesh to cleanly separate glass panes, strip gold paint off stone sculpture, and upgrade shaft UVs!
    bm_stone = bmesh.new()
    bm_stone.from_mesh(obj_raw.data)
    uv_lay = bm_stone.loops.layers.uv.verify()

    # 1. Extract Glass_Center (mat 4) and Glass_Side (mats 5, 6) into dedicated objects!
    def extract_mat_faces(src_bm, mat_ids, new_name):
        bm_g = bmesh.new()
        uv_g = bm_g.loops.layers.uv.verify()
        src_uv = src_bm.loops.layers.uv.verify()
        to_del = []
        for f in src_bm.faces:
            if f.material_index in mat_ids:
                nvs = [bm_g.verts.new(lp.vert.co.copy()) for lp in f.loops]
                nf = bm_g.faces.new(nvs)
                nf.material_index = f.material_index
                for nlp, olp in zip(nf.loops, f.loops):
                    nlp[uv_g].uv = olp[src_uv].uv.copy()
                to_del.append(f)
        bmesh.ops.delete(src_bm, geom=to_del, context="FACES")
        m_g = bpy.data.meshes.new(new_name)
        bm_g.to_mesh(m_g)
        bm_g.free()
        o_g = bpy.data.objects.new(new_name, m_g)
        bpy.context.collection.objects.link(o_g)
        attach_mats(o_g, mats)
        return o_g

    obj_glass_center = extract_mat_faces(bm_stone, (4,), "V9_1_Glass_Center_Shatterable")
    obj_glass_sides = extract_mat_faces(bm_stone, (5, 6), "V9_1_Glass_Sides")

    # 2. Strip ALL gold paint (mat_idx=2) from stone capitals, label-stops, and oculi -> pure Carved Limestone (1)!
    for f in bm_stone.faces:
        if f.material_index == 2:
            f.material_index = 1

    # 3. Upgrade engaged shafts (mat_idx=7) in apse & side aisles to smooth circumference-continuous cylindrical UV!
    #    Identify local shaft centers (engaged apse piers X=+-5.9, jamb colonnettes, aisle mid-piers X=+-24.6)
    shaft_centers = [(-5.90, v6.APSE_Y_FRONT - 0.36), (5.90, v6.APSE_Y_FRONT - 0.36)]
    for sx in (-1.0, 1.0):
        for by in v6.BAY_YS[:7]:
            shaft_centers.append((sx * v6.AISLE_MID_X, by))
    for _, wcx, whw, _, _, _, _ in v6.WIN_SPECS:
        for side in (-1.0, 1.0):
            for exp_j, y_j, _ in [(0.24, 1.32, 0.115), (0.54, 0.72, 0.145), (0.86, 0.16, 0.165)]:
                shaft_centers.append((wcx + side * (whw + exp_j), v6.APSE_Y_FRONT + y_j))

    for f in bm_stone.faces:
        if f.material_index == 7:
            c = f.calc_center_median()
            # Find nearest known shaft axis
            best_cx, best_cy = min(shaft_centers, key=lambda sc: (c.x - sc[0]) ** 2 + (c.y - sc[1]) ** 2)
            # Compute consistent face angle around axis to prevent seam wrap-around
            f_ang = math.atan2(c.y - best_cy, c.x - best_cx)
            r_est = max(0.12, math.hypot(c.x - best_cx, c.y - best_cy))
            circ_scale = (2.0 * math.pi * r_est) / TILE_SHAFT_M
            for lp in f.loops:
                p = lp.vert.co
                ang = math.atan2(p.y - best_cy, p.x - best_cx)
                # Unwrap angle relative to face center angle so single quad never wraps across +-pi
                da = ang - f_ang
                while da > math.pi:
                    da -= 2.0 * math.pi
                while da < -math.pi:
                    da += 2.0 * math.pi
                u = ((f_ang + da) / (2.0 * math.pi)) * circ_scale
                lp[uv_lay].uv = (u, p.z / TILE_SHAFT_M)
            f.smooth = True

    m_stone = bpy.data.meshes.new("V9_1_ApseAndArches")
    bm_stone.to_mesh(m_stone)
    bm_stone.free()
    obj_stone = bpy.data.objects.new("V9_1_ApseAndArches", m_stone)
    bpy.context.collection.objects.link(obj_stone)
    attach_mats(obj_stone, mats)

    # Remove temporary raw V6 object
    bpy.data.objects.remove(obj_raw, do_unlink=True)
    return [obj_stone, obj_glass_center, obj_glass_sides]


def build_v91_ribbed_vault(mats):
    """Exact V6 ribbed vault coordinates with monochrome carved limestone bosses (ZERO gold paint!)."""
    obj = v6.build_v6_ribbed_vault(mats)
    obj.name = "V9_1_RibbedVault"
    for p in obj.data.polygons:
        if p.material_index == 2:
            p.material_index = 1
    attach_mats(obj, mats)
    return obj


def build_v91_hero_altar(mats):
    """Exact V7 7-bay trefoil blind-arcade Hero Altar remapped to V9.1 aged Fine Honed Limestone."""
    obj = v6.build_v6_hero_altar(mats)
    obj.name = "V9_1_HeroAltar"
    for p in obj.data.polygons:
        if p.material_index == 1:
            p.material_index = 18  # Fine Honed Aged Limestone
        elif p.material_index == 14:
            p.material_index = 1   # Recessed carved stone niches
    attach_mats(obj, mats)
    return obj


# ==============================================================================
# 3. GATE F1 — HISTORICAL MEDIEVAL LIMESTONE FLAGSTONE FLOOR & AGED DAIS
# ==============================================================================
def build_v91_floor_and_dais(mats, hybrid_3d_details: bool = True, name: str = "V9_1_FloorAndDais"):
    """Builds exact V7.1 footprint cathedral floor & 5-step dais.
    hybrid_3d_details=False -> Method A (clean macro multi-slab UV only)
    hybrid_3d_details=True  -> Method B / Hybrid (macro UV + 3D pier plinth paving collars + ledger slabs
                               + multi-block weathered 5-step stone treads with subtle historic wear!)
    """
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()

    # Zone 1: Side-Aisle & Outer Sanctuary Weathered Limestone Floor (mat 9)
    v6.add_box(bm, (0.0, -6.0, -0.32), (88.0, 76.0, 0.64), mat_idx=9, bevel_w=0.0)

    def add_slab(cx, cy, w, d, z_top, mat_i, thick=0.06, bev=0.008):
        v6.add_box(bm, (cx, cy, z_top - thick * 0.5), (w, d, thick), mat_idx=mat_i, bevel_w=bev)

    # Zone 2: Foreground Approach & Flanking Ceremonial Flagstone Corridors (mat 8)
    add_slab(0.0, -24.5, 29.2, 18.0, 0.004, 8)
    for sx in (-1.0, 1.0):
        add_slab(sx * 12.6, -8.8, 4.0, 14.4, 0.006, 8)
        # Dark decorative limestone framing strips separating combat plaza & aisles (mat 17)
        add_slab(sx * 10.35, -8.8, 0.56, 14.4, 0.010, 17, bev=0.006)
        add_slab(sx * 14.85, -8.8, 0.56, 15.0, 0.010, 17, bev=0.006)

    # Zone 3: Calm Centuries-Worn Central Combat Plaza Flagstones (mat 10, exact V7.1 bounds!)
    add_slab(0.0, -8.70, 20.2, 14.0, 0.005, 10)
    add_slab(0.0, -15.55, 29.6, 0.62, 0.010, 17, bev=0.006)
    add_slab(0.0, -2.05,  21.4, 0.56, 0.010, 17, bev=0.006)

    # Zone 4: Flush 8.8m Carved Stone Sun-Eye Medallion Centerpiece (mat 11)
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
    for sx in (-1.0, 1.0):
        v6.add_box(bm, (sx * (med_hw + 0.14), med_y, 0.008), (0.28, med_hw * 2.0 + 0.56, 0.016), 17, 0.005)
        v6.add_box(bm, (0.0, med_y + sx * (med_hw + 0.14), 0.008), (med_hw * 2.0, 0.28, 0.016), 17, 0.005)

    # Hybrid 3D Historical Paving Details (merged cleanly -> ZERO extra draw calls, ZERO extra colliders!)
    if hybrid_3d_details:
        rng_f = random.Random(9142)
        # (a) Custom cut limestone plinth-junction collar slabs around all 14 nave piers!
        for sx in (-1.0, 1.0):
            px = sx * v6.NAVE_PIER_X
            for by in v6.BAY_YS[:7]:
                # 4 chamfered cut surrounding stone collar slabs tightly framing the octagonal pier plinth (r=1.56 -> 2.18m)
                v6.add_cyl(bm, (px, by, -0.02), (px, by, 0.018), 2.22, 2.18, 8, 14)
                v6.add_cyl(bm, (px, by, 0.018), (px, by, 0.024), 1.88, 1.84, 8, 9)

        # (b) Canterbury/Salisbury-style recessed historic ledger slabs along ceremonial nave margins
        ledger_positions = [
            (-12.55, -12.60, 1.18, 2.15), (-12.55, -5.20, 1.15, 2.10),
            ( 12.55, -12.60, 1.18, 2.15), ( 12.55, -5.20, 1.15, 2.10),
            (-12.55, -19.20, 1.22, 2.25), ( 12.55, -19.20, 1.22, 2.25),
        ]
        for lx, ly, lw, ld in ledger_positions:
            v6.add_box(bm, (lx, ly, 0.006), (lw, ld, 0.016), 17, 0.006)
            v6.add_box(bm, (lx, ly, 0.008), (lw - 0.14, ld - 0.14, 0.014), 9, 0.004)

    # Zone 5: Historic 5-Step Sanctuary Dais (Exact V7.1 widths/heights, multi-block dressed stone treads in Hybrid!)
    dais_y_back = 6.20
    steps = [
        (23.40, -1.80, 0.20, 0.20),
        (21.40, -1.16, 0.40, 0.20),
        (19.40, -0.52, 0.60, 0.20),
        (17.40,  0.12, 0.80, 0.20),
        (15.40,  0.76, 1.00, 0.20),
    ]
    rng_s = random.Random(9155)
    for si, (w, yf, zt, sh) in enumerate(steps):
        depth = dais_y_back - yf
        # Recessed aged limestone riser core (mat 13)
        v6.add_box(bm, (0.0, 0.5 * (dais_y_back + yf) + 0.03, zt - sh * 0.5 - 0.02),
                   (w - 0.06, depth - 0.04, sh - 0.04), mat_idx=13, bevel_w=0.012)
        if not hybrid_3d_details:
            if si < len(steps) - 1:
                v6.add_box(bm, (0.0, 0.5 * (dais_y_back + yf), zt - 0.025),
                           (w + 0.04, depth + 0.05, 0.052), mat_idx=12, bevel_w=0.016)
            else:
                v6.add_box(bm, (0.0, 0.5 * (dais_y_back + yf), zt - 0.03),
                           (w + 0.04, depth + 0.05, 0.06), mat_idx=12, bevel_w=0.018)
                v6.add_box(bm, (0.0, 0.5 * (dais_y_back + yf) + 0.15, zt - 0.018),
                           (w - 0.72, depth - 0.68, 0.048), mat_idx=8, bevel_w=0.008)
        else:
            # Individual medieval cut stone tread blocks along the visible step front & flanks (1.6-2.3m varied lengths!)
            tread_d = 0.74 if si < len(steps) - 1 else 0.78
            # Inner structural deck behind front nosing blocks
            if si < len(steps) - 1:
                v6.add_box(bm, (0.0, 0.5 * (dais_y_back + (yf + tread_d - 0.06)), zt - 0.028),
                           (w - 0.40, max(0.2, depth - tread_d + 0.08), 0.048), mat_idx=12, bevel_w=0.010)
            else:
                v6.add_box(bm, (0.0, 0.5 * (dais_y_back + yf) + 0.15, zt - 0.018),
                           (w - 0.72, depth - 0.68, 0.048), mat_idx=8, bevel_w=0.008)

            # Split front overhang nosing into authentic staggered cut stone blocks with subtle historic wear!
            x_cur = -w * 0.5 - 0.02
            x_end = w * 0.5 + 0.02
            while x_cur < x_end - 0.05:
                blk_w = min(x_end - x_cur, rng_s.uniform(1.65, 2.35))
                if (x_end - (x_cur + blk_w)) < 0.85:
                    blk_w = x_end - x_cur
                bx = x_cur + blk_w * 0.5
                # Subtle 3mm historic settling & central walking wear (zero collision disruption!)
                center_wear = -0.004 * max(0.0, 1.0 - abs(bx) / 5.5)
                settle = rng_s.uniform(-0.0025, 0.0025)
                v6.add_box(
                    bm,
                    (bx, yf + tread_d * 0.5 - 0.025, zt - 0.025 + center_wear + settle),
                    (blk_w - 0.008, tread_d + 0.04, 0.056),
                    mat_idx=12,
                    bevel_w=0.018,
                )
                x_cur += blk_w

            # Side return tread blocks along left/right ends of each dais tier
            for sx in (-1.0, 1.0):
                y_cur = yf + tread_d - 0.02
                while y_cur < dais_y_back - 0.05:
                    seg_d = min(dais_y_back - y_cur, rng_s.uniform(1.4, 2.1))
                    if (dais_y_back - (y_cur + seg_d)) < 0.70:
                        seg_d = dais_y_back - y_cur
                    v6.add_box(
                        bm,
                        (sx * (w * 0.5 - 0.28), y_cur + seg_d * 0.5, zt - 0.025 + rng_s.uniform(-0.002, 0.002)),
                        (0.62, seg_d - 0.008, 0.056),
                        mat_idx=12,
                        bevel_w=0.016,
                    )
                    y_cur += seg_d

    # Rear Choir Ceremonial Floor connecting dais back to apse dado (Blender Y = 6.2..14.2m)
    v6.add_box(bm, (0.0, 10.20, 0.16), (25.6, 8.20, 0.32), mat_idx=8, bevel_w=0.02)

    # Zone 6: Weathered Foreground Corner Parapet Curbs (exact V7.1 positions, keeping 14.6m center sightline clear!)
    curb_y = -16.0
    rng_c = random.Random(77)
    for sx in (-1.0, 1.0):
        blocks = [
            (7.6, 1.25, 0.28), (8.9, 1.38, 0.44), (10.35, 1.45, 0.56),
            (11.85, 1.50, 0.66), (13.4, 1.55, 0.62), (15.0, 1.60, 0.54), (16.6, 1.55, 0.46),
        ]
        for bx, bw, bh in blocks:
            v6.add_box(
                bm,
                (sx * bx, curb_y + rng_c.uniform(-0.08, 0.08), bh * 0.5),
                (bw, 1.18, bh), 14, 0.032,
                (rng_c.uniform(-0.018, 0.018), rng_c.uniform(-0.022, 0.022), rng_c.uniform(-0.035, 0.035))
            )
        v6.add_box(bm, (sx * 6.75, curb_y + 0.22, 0.11), (0.72, 0.56, 0.22), 14, 0.022, (0.03, -0.04, sx * 0.22))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Zone-aware macro UVs (large tile periods eliminate short-period floor repetition!)
    for f in bm.faces:
        if f.material_index == 11:
            continue  # preserve [0..1] Sun-Eye medallion UV
        tm = TILE_FLOOR_M
        if f.material_index == 9:
            tm = TILE_AISLE_M
        elif f.material_index in (12, 13, 14, 17):
            tm = TILE_WALL_M
        inv = 1.0 / tm
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            p = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv_lay].uv = (p.x * inv, p.y * inv)
            elif ax >= ay:
                lp[uv_lay].uv = (p.y * inv, p.z * inv)
            else:
                lp[uv_lay].uv = (p.x * inv, p.z * inv)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    attach_mats(obj, mats)
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = make_v91_materials()
    stats = {}

    # 1. Pier segment study (16 vs 24 vs 32 segments) + production clustered pier (24-seg selected!)
    pier_16 = build_v91_clustered_pier(mats, core_segs=16, name="V9_1_ClusteredPier_16seg")
    pier_24 = build_v91_clustered_pier(mats, core_segs=24, name="V9_1_ClusteredPier")
    pier_32 = build_v91_clustered_pier(mats, core_segs=32, name="V9_1_ClusteredPier_32seg")

    export_glb(pier_16, "v9_1_pier_16seg.glb", stats)
    export_glb(pier_24, "v9_1_clustered_pier.glb", stats)
    export_glb(pier_32, "v9_1_pier_32seg.glb", stats)

    # Remove comparison clones from master scene before assembly
    bpy.data.objects.remove(pier_16, do_unlink=True)
    bpy.data.objects.remove(pier_32, do_unlink=True)

    # 2. Restored 100% locked apse, arches, side aisles & separable Boss glass + ribbed vault + Hero Altar
    apse_objs = build_v91_apse_and_arches(mats)
    vault = build_v91_ribbed_vault(mats)
    altar = build_v91_hero_altar(mats)

    export_glb(apse_objs, "v9_1_apse_and_arches.glb", stats)
    export_glb(vault, "v9_1_ribbed_vault.glb", stats)
    export_glb(altar, "v9_1_hero_altar.glb", stats)

    # 3. Historical limestone flagstone floor & dais: Method A vs Hybrid Production
    floor_a = build_v91_floor_and_dais(mats, hybrid_3d_details=False, name="V9_1_FloorAndDais_MethodA")
    floor_hybrid = build_v91_floor_and_dais(mats, hybrid_3d_details=True, name="V9_1_FloorAndDais")

    export_glb(floor_a, "v9_1_floor_method_a.glb", stats)
    export_glb(floor_hybrid, "v9_1_floor_and_dais.glb", stats)
    bpy.data.objects.remove(floor_a, do_unlink=True)

    # 4. Assemble full preview layout in cathedral_v9_1.blend for human Blender inspection
    pier_24.location = (-v6.NAVE_PIER_X, v6.BAY_YS[3], 0.0)
    for sx in (-1.0, 1.0):
        for by in v6.BAY_YS[:7]:
            if sx < 0 and abs(by - v6.BAY_YS[3]) < 0.01:
                continue
            dup = pier_24.copy()
            dup.location = (sx * v6.NAVE_PIER_X, by, 0.0)
            bpy.context.collection.objects.link(dup)
    altar.location = (0.0, 2.20, 1.00)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    with open(STATS_JSON, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
    print(f"[cathedral_v9_1] saved master scene -> {OUT_BLEND}", flush=True)
    print(f"[cathedral_v9_1] wrote geometry stats -> {STATS_JSON}", flush=True)


if __name__ == "__main__":
    main()
