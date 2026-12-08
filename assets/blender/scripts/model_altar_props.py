"""Model high-craft Gothic Altar, Rotating Armillary Reliquary, Wrought-Gold Candelabra,
Draped Banners, and Boss Phase II/III 3D Astral Artifacts as separate modular .blend + .glb files.

Usage:
    blender --background --factory-startup --python blender/scripts/model_altar_props.py
"""
import math
import os
import sys
import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_kit as bk


def add_molded_ring(bm, radius, tube_r, major_segs=40, minor_segs=10, mat_xform=Matrix.Identity(4)):
    """Swept beveled octagonal metallic astrolabe ring."""
    rings = []
    for i in range(major_segs):
        a = (i / float(major_segs)) * math.pi * 2.0
        ca, sa = math.cos(a), math.sin(a)
        center = Vector((ca * radius, sa * radius, 0.0))
        r_dir = Vector((ca, sa, 0.0))
        z_dir = Vector((0.0, 0.0, 1.0))
        # Octagonal graduated brass ring cross-section (flat engraved faces + beveled corners)
        prof = [
            (1.0, 0.45), (0.65, 1.25), (-0.65, 1.25), (-1.0, 0.45),
            (-1.0, -0.45), (-0.65, -1.25), (0.65, -1.25), (1.0, -0.45),
        ]
        ring = [bm.verts.new(mat_xform @ (center + r_dir * (u * tube_r) + z_dir * (v * tube_r))) for u, v in prof]
        rings.append(ring)
    for i in range(major_segs):
        r0, r1 = rings[i], rings[(i + 1) % major_segs]
        for j in range(len(r0)):
            jn = (j + 1) % len(r0)
            bm.faces.new([r0[j], r1[j], r1[jn], r0[jn]])


def model_altar_and_armillary():
    bk.reset_scene()
    col_altar = bk.ensure_collection("Mod_Altar")
    col_arm = bk.ensure_collection("Mod_ArmillaryRings")

    mat_altar = bk.make_pbr_mat("Mat_AltarStone", "altar_stone_albedo.png", "altar_stone_normal.png", "altar_stone_roughness.png")
    mat_pillar = bk.make_pbr_mat("Mat_StonePillar", "stone_pillar_albedo.png", "stone_pillar_normal.png", "stone_pillar_roughness.png")
    mat_cloth = bk.make_pbr_mat("Mat_AltarCloth", "altar_cloth_albedo.png", "altar_cloth_normal.png", roughness=0.88)
    mat_gold = bk.make_pbr_mat("Mat_AntiqueGold", "antique_gold_albedo.png", "antique_gold_normal.png", "antique_gold_roughness.png", metallic=0.86)
    mat_orb = bk.make_pbr_mat("Mat_CosmicOrb", base_color=(0.06, 0.04, 0.14, 1.0), roughness=0.16, metallic=0.35, emission=((0.35, 0.18, 0.65, 1.0), 0.55))

    bm_base = bmesh.new()
    # Multi-stepped chamfered limestone plinth & overhanging mensa slab (clean dressed stone!)
    bk.add_beveled_stone_block(bm_base, -1.92, 1.92, 0.00, 0.14, -0.74, 0.74, 0.025, 2)
    bk.add_beveled_stone_block(bm_base, -1.78, 1.78, 0.14, 0.26, -0.64, 0.64, 0.025, 2)
    # Side wings solid dressed stone
    bk.add_beveled_stone_block(bm_base, -1.68, -1.48, 0.24, 1.14, -0.58, 0.58, 0.025, 2)
    bk.add_beveled_stone_block(bm_base, 1.48, 1.68, 0.24, 1.14, -0.58, 0.58, 0.025, 2)
    # 5 True 3D Sculpted Gothic Blind-Arcade Colonnettes & Pointed Archivolts across front face!
    niche_xs = [-1.44, -0.86, -0.34, 0.34, 0.86, 1.44]
    for nx in niche_xs:
        bk.add_lathe_profile(
            bm_base,
            [(0.068, 0.26), (0.055, 0.34), (0.044, 0.42), (0.044, 0.90), (0.064, 0.98), (0.072, 1.04)],
            segments=10,
            center_g=(nx, 0.0, 0.52),
        )
    for i in range(len(niche_xs) - 1):
        x0, x1 = niche_xs[i], niche_xs[i + 1]
        span_hw = (x1 - x0) * 0.5
        arch_pts = []
        for s in range(9):
            t = s / 8.0
            ang = t * (math.pi / 3.0)
            px = x0 + span_hw * (1.0 - (math.cos(ang) - 0.5) * 2.0)
            py = 0.86 + 0.22 * (math.sin(ang) / math.sin(math.pi / 3.0))
            arch_pts.append((px, py, 0.52))
        for s in range(7, -1, -1):
            t = s / 8.0
            ang = t * (math.pi / 3.0)
            px = x1 - span_hw * (1.0 - (math.cos(ang) - 0.5) * 2.0)
            py = 0.86 + 0.22 * (math.sin(ang) / math.sin(math.pi / 3.0))
            arch_pts.append((px, py, 0.52))
        bk.add_swept_molding(bm_base, arch_pts, [(-0.04, -0.02), (0.05, -0.02), (0.05, 0.04), (-0.04, 0.04)])

    # Molded overhanging mensa altar tabletop slab (clean dressed limestone!)
    bk.add_beveled_stone_block(bm_base, -1.76, 1.76, 1.06, 1.14, -0.60, 0.62, 0.022, 2)
    bk.add_beveled_stone_block(bm_base, -1.88, 1.88, 1.14, 1.26, -0.68, 0.70, 0.032, 2)

    # Recessed carved inner altar chest (uses carved altar relief material ONLY on vertical niches!)
    bm_stone = bmesh.new()
    bk.add_beveled_stone_block(bm_stone, -1.58, 1.58, 0.26, 1.08, -0.52, 0.44, 0.015, 1)

    # Sculpted pleated liturgical altar frontal cloth runners (symmetrical L/R with draped vertical wave folds!)
    bm_cloth = bmesh.new()
    uv_c = bm_cloth.loops.layers.uv.verify()
    for sx in (-1.15, 1.15):
        nx, ny = 8, 12
        cw = 0.48
        # Wrap over top mensa and hang down front with organic pleats!
        grid = []
        for j in range(ny + 1):
            vf = j / float(ny)
            row = []
            for i in range(nx + 1):
                uf = i / float(nx)
                gx = sx + (uf - 0.5) * cw
                pleat = math.sin(uf * math.pi * 5.0) * 0.018 * (vf if vf > 0.25 else 0.0)
                if vf <= 0.28:
                    # Top mensa run (Z from -0.68 to +0.71)
                    t_top = vf / 0.28
                    gy = 1.268
                    gz = -0.68 + t_top * 1.39
                else:
                    # Front hanging drapery down to Y=0.22
                    t_hang = (vf - 0.28) / 0.72
                    gy = 1.268 - t_hang * 1.04
                    gz = 0.715 + pleat + 0.015 * math.sin(t_hang * math.pi)
                v = bm_cloth.verts.new(bk.g2b(gx, gy, gz))
                row.append((v, uf, 1.0 - vf))
            grid.append(row)
        for j in range(ny):
            for i in range(nx):
                f = bm_cloth.faces.new([grid[j][i][0], grid[j + 1][i][0], grid[j + 1][i + 1][0], grid[j][i + 1][0]])
                for loop, (_, uu, vv) in zip(f.loops, [grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]]):
                    loop[uv_c].uv = (uu, vv)

    # Gilded Altar Eye-Cross Relief & Lathe-Turned Armillary Pedestal
    bm_gold = bmesh.new()
    add_molded_ring(bm_gold, 0.22, 0.022, 28, 8, Matrix.Translation(bk.g2b(0.0, 0.66, 0.48)) @ Matrix.Rotation(math.pi * 0.5, 4, "X"))
    bk.add_beveled_stone_block(bm_gold, -0.025, 0.025, 0.34, 0.98, 0.46, 0.52, 0.008, 1)
    bk.add_beveled_stone_block(bm_gold, -0.30, 0.30, 0.635, 0.685, 0.46, 0.52, 0.008, 1)
    # Turned Baroque/Gothic reliquary pedestal on top of altar mensa (Y=1.26..1.84)
    ped_prof = [
        (0.42, 1.26), (0.40, 1.33), (0.30, 1.38), (0.18, 1.44),
        (0.12, 1.54), (0.20, 1.62), (0.13, 1.70), (0.26, 1.78), (0.16, 1.85),
    ]
    bk.add_lathe_profile(bm_gold, ped_prof, segments=16, center_g=(0.0, 0.0, 0.0))
    # Cradle semicircular support fork holding the armillary sphere
    cradle_pts = [(math.cos(a) * 0.84, 2.38 + math.sin(a) * 0.84, 0.0) for a in [math.radians(d) for d in range(-155, -20, 10)]]
    bk.add_swept_molding(bm_gold, cradle_pts, [(-0.024, -0.024), (0.024, -0.024), (0.024, 0.024), (-0.024, 0.024)])

    o_base = bk.finish_bmesh("Altar_DressedMensaAndArcade", bm_base, mat_pillar, col_altar, tile_meters=2.4, smooth_angle=35.0)
    o_stone = bk.finish_bmesh("Altar_CarvedBacking", bm_stone, mat_altar, col_altar, tile_meters=1.35, smooth_angle=35.0)
    o_cloth = bk.finish_bmesh("Altar_PleatedCloth", bm_cloth, mat_cloth, col_altar, auto_uv=False, smooth_angle=60.0)
    o_gold = bk.finish_bmesh("Altar_GoldReliquaryBase", bm_gold, mat_gold, col_altar, tile_meters=0.8, smooth_angle=42.0)

    # Separate rotating Armillary Sphere Reliquary components (centered around local origin (0,0,0) for export!)
    arm_objs = []
    bm_r1 = bmesh.new()
    add_molded_ring(bm_r1, 0.78, 0.032, 44, 8, Matrix.Rotation(math.pi * 0.5, 4, "X"))
    # Connected radial finial spikes directly mounted onto outer meridian ring!
    for ang in [i * (math.pi * 0.25) for i in range(8)]:
        dir_v = Vector((math.cos(ang), 0.0, math.sin(ang)))
        q = dir_v.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation(bk.g2b(math.cos(ang) * 0.85, math.sin(ang) * 0.85, 0.0)) @ q
        bmesh.ops.create_cone(bm_r1, cap_ends=True, segments=6, radius1=0.026, radius2=0.005, depth=0.14, matrix=m)
    o_r1 = bk.finish_bmesh("ArmillaryOuterRing", bm_r1, mat_gold, col_arm, tile_meters=0.6, smooth_angle=42.0)
    arm_objs.append(o_r1)

    bm_r2 = bmesh.new()
    add_molded_ring(bm_r2, 0.65, 0.026, 36, 8, Matrix.Rotation(math.radians(56), 4, "X") @ Matrix.Rotation(math.radians(22), 4, "Y"))
    o_r2 = bk.finish_bmesh("ArmillaryMiddleRing", bm_r2, mat_gold, col_arm, tile_meters=0.6, smooth_angle=42.0)
    arm_objs.append(o_r2)

    bm_r3 = bmesh.new()
    add_molded_ring(bm_r3, 0.53, 0.022, 32, 8, Matrix.Rotation(math.radians(-42), 4, "Y") @ Matrix.Rotation(math.radians(30), 4, "X"))
    o_r3 = bk.finish_bmesh("ArmillaryInnerRing", bm_r3, mat_gold, col_arm, tile_meters=0.6, smooth_angle=42.0)
    arm_objs.append(o_r3)

    bm_orb = bmesh.new()
    bmesh.ops.create_uvsphere(bm_orb, u_segments=24, v_segments=16, radius=0.32)
    o_orb = bk.finish_bmesh("ArmillaryCosmicOrb", bm_orb, mat_orb, col_arm, tile_meters=0.8, smooth_angle=60.0)
    arm_objs.append(o_orb)

    # Temporarily place armillary atop altar pedestal for a combined studio EEVEE preview!
    for o in arm_objs:
        o.location = bk.g2b(0.0, 2.38, 0.0)
    bk.render_asset_preview("03_altar_reliquary_preview.png", (2.4, 2.2, 4.6), (0.0, 1.45, 0.0), width=900, height=768, lens=45.0)

    blend_path = os.path.join(bk.MODELS_BLEND_DIR, "mod_altar_reliquary.blend")
    bk.save_and_export(blend_path, os.path.join(bk.GLB_OUT_DIR, "mod_altar_reliquary.glb"), [o_base, o_stone, o_cloth, o_gold])

    # Export Armillary Rings centered cleanly at (0,0,0) so Godot spins them smoothly in place!
    for o in arm_objs:
        o.location = (0.0, 0.0, 0.0)
    bk.save_and_export(os.path.join(bk.MODELS_BLEND_DIR, "mod_armillary_rings.blend"), os.path.join(bk.GLB_OUT_DIR, "mod_armillary_rings.glb"), arm_objs)


def model_candelabra():
    """High-craft forged antique-gold 3-branch Gothic standing candelabra with lathe baluster,
    swept S-scroll branches, scalloped bobeches, and organically sculpted dripping beeswax candles.
    """
    bk.reset_scene()
    col = bk.ensure_collection("Mod_Candelabra")

    mat_gold = bk.make_pbr_mat("Mat_AntiqueGold", "antique_gold_albedo.png", "antique_gold_normal.png", "antique_gold_roughness.png", metallic=0.86)
    mat_wax = bk.make_pbr_mat("Mat_Beeswax", base_color=(0.88, 0.80, 0.64, 1.0), roughness=0.48)
    mat_wick = bk.make_pbr_mat("Mat_Wick", base_color=(0.06, 0.05, 0.05, 1.0), roughness=0.95)

    bm_g = bmesh.new()
    # 1. Lathe-turned Gothic baluster stem with smoothly curved Baroque pear knops & collar rings!
    stem_prof = [
        (0.30, 0.00), (0.29, 0.04), (0.25, 0.08), (0.21, 0.14),
        (0.14, 0.22), (0.085, 0.30), (0.062, 0.40), (0.052, 0.56),
        (0.072, 0.60), (0.098, 0.64), (0.104, 0.67), (0.082, 0.71), (0.056, 0.75),
        (0.048, 1.02),
        (0.072, 1.07), (0.106, 1.12), (0.112, 1.16), (0.090, 1.20), (0.056, 1.25),
        (0.044, 1.42),
        (0.075, 1.47), (0.092, 1.52), (0.078, 1.56), (0.044, 1.61), (0.036, 1.68),
    ]
    bk.add_lathe_profile(bm_g, stem_prof, segments=16, center_g=(0.0, 0.0, 0.0))

    # 3 sculpted scroll tripod feet neatly integrated into the base plinth
    for k in range(3):
        ang = k * (math.pi * 2.0 / 3.0) + math.pi * 0.5
        ca, sa = math.cos(ang), math.sin(ang)
        foot_pts = [
            (ca * 0.12, 0.22, sa * 0.12),
            (ca * 0.23, 0.14, sa * 0.23),
            (ca * 0.31, 0.06, sa * 0.31),
            (ca * 0.35, 0.02, sa * 0.35),
        ]
        bk.add_swept_molding(bm_g, foot_pts, [(-0.022, -0.018), (0.022, -0.018), (0.016, 0.024), (-0.016, 0.024)])

    # 2. Swept S-scroll Gothic candelabra branches (Left & Right) + crisp lower brace strut!
    for side in (-1.0, 1.0):
        arm_pts = []
        for i in range(17):
            t = i / 16.0
            x = side * (0.04 + 0.34 * t)
            y = 1.44 - 0.15 * math.sin(t * math.pi * 0.90) + 0.16 * (t ** 1.8)
            arm_pts.append((x, y, 0.0))
        bk.add_swept_molding(bm_g, arm_pts, [(-0.018, -0.020), (0.018, -0.020), (0.020, 0.012), (0.0, 0.024), (-0.020, 0.012)])

        # Clean Gothic cusped brace strut linking stem knop to branch elbow
        brace_pts = [
            (side * 0.05, 1.18, 0.0),
            (side * 0.12, 1.24, 0.0),
            (side * 0.19, 1.32, 0.0),
        ]
        bk.add_swept_molding(bm_g, brace_pts, [(-0.010, -0.010), (0.010, -0.010), (0.010, 0.010), (-0.010, 0.010)])

    # 3. Turned Gothic drip-pan bobeches + prickets (L: -0.38, C: 0.00, R: +0.38)
    candle_specs = [
        (-0.38, 1.60, 0.36),  # Candle 0 (left)
        (0.00, 1.68, 0.44),   # Candle 1 (center tall)
        (0.38, 1.60, 0.36),   # Candle 2 (right)
    ]
    for cx, cy, _ in candle_specs:
        bob_prof = [
            (0.036, cy - 0.06), (0.052, cy - 0.02), (0.118, cy + 0.02),
            (0.125, cy + 0.045), (0.092, cy + 0.06), (0.055, cy + 0.04),
        ]
        bk.add_lathe_profile(bm_g, bob_prof, segments=14, center_g=(cx, 0.0, 0.0))

    o_stand = bk.finish_bmesh("Candelabra_GoldStand", bm_g, mat_gold, col, tile_meters=0.7, smooth_angle=42.0)

    # 4. Three individually named organically sculpted Beeswax Candles + melted wax drips + wicks!
    candle_objs = [o_stand]
    for idx, (cx, cy, ch) in enumerate(candle_specs):
        bm_c = bmesh.new()
        y0 = cy + 0.04
        # Slightly organically tapered beeswax body with concave melted top rim
        wax_prof = [
            (0.048, y0),
            (0.046, y0 + ch * 0.35),
            (0.044, y0 + ch * 0.72),
            (0.046, y0 + ch * 0.94),
            (0.040, y0 + ch),
            (0.024, y0 + ch - 0.018),
        ]
        bk.add_lathe_profile(bm_c, wax_prof, segments=12, center_g=(cx, 0.0, 0.0))
        # Subtle melted wax drip rivulets on front/sides
        for d_ang, d_len in [(0.4 + idx, 0.12), (2.2 + idx, 0.08), (4.6 + idx, 0.15)]:
            dx = cx + math.cos(d_ang) * 0.044
            dz = math.sin(d_ang) * 0.044
            bk.add_lathe_profile(bm_c, [(0.008, y0 + ch - d_len), (0.011, y0 + ch - d_len * 0.85), (0.009, y0 + ch - 0.01)], 6, (dx, 0.0, dz))
        candle_objs.append(bk.finish_bmesh(f"CandleWax_{idx}", bm_c, mat_wax, col, tile_meters=0.4, smooth_angle=55.0))

        bm_w = bmesh.new()
        bk.add_lathe_profile(bm_w, [(0.005, y0 + ch - 0.01), (0.004, y0 + ch + 0.032)], 6, (cx, 0.0, 0.0))
        candle_objs.append(bk.finish_bmesh(f"CandleWick_{idx}", bm_w, mat_wick, col, tile_meters=0.2, smooth_angle=50.0))

    bk.render_asset_preview("04_candelabra_preview.png", (0.7, 1.35, 3.0), (0.0, 1.15, 0.0), width=640, height=840, lens=50.0)
    bk.save_and_export(
        os.path.join(bk.MODELS_BLEND_DIR, "mod_candelabra.blend"),
        os.path.join(bk.GLB_OUT_DIR, "mod_candelabra.glb"),
        candle_objs,
    )


def model_banner_and_boss_artifacts():
    # --- Hanging Cathedral Banner ---
    bk.reset_scene()
    col_b = bk.ensure_collection("Mod_Banner")
    mat_gold = bk.make_pbr_mat("Mat_AntiqueGold", "antique_gold_albedo.png", "antique_gold_normal.png", "antique_gold_roughness.png", metallic=0.86)
    mat_banner = bk.make_pbr_mat("Mat_Banner", "banner_heretical_albedo.png", "banner_heretical_normal.png", "banner_heretical_roughness.png", alpha_clip=True)

    bm_rod = bmesh.new()
    # Forged bronze crossbar + ornate finials + curved scroll bracket
    rod_pts = [(-0.74, 0.0, 0.0), (0.74, 0.0, 0.0)]
    bk.add_swept_molding(bm_rod, rod_pts, [(-0.028, -0.028), (0.028, -0.028), (0.028, 0.028), (-0.028, 0.028)])
    for sx in (-0.76, 0.76):
        bk.add_lathe_profile(bm_rod, [(0.04, -0.04), (0.06, 0.0), (0.04, 0.04)], 8, (sx, 0.0, 0.0))
    # Rear wall mount bracket with decorative diagonal strut
    bk.add_beveled_stone_block(bm_rod, -0.035, 0.035, -0.035, 0.035, -0.52, 0.02, 0.008, 1)
    bk.add_beveled_stone_block(bm_rod, -0.08, 0.08, -0.22, 0.14, -0.56, -0.48, 0.012, 1)
    o_rod = bk.finish_bmesh("Banner_BronzeBracket", bm_rod, mat_gold, col_b, tile_meters=0.6)

    bm_cl = bmesh.new()
    uv = bm_cl.loops.layers.uv.verify()
    nx, ny = 8, 20
    w, h = 1.18, 3.54
    grid = []
    for j in range(ny + 1):
        vf = j / float(ny)
        gy = -vf * h
        row = []
        for i in range(nx + 1):
            uf = i / float(nx)
            gx = (uf - 0.5) * w
            gz = math.sin(uf * math.pi * 3.0) * 0.042 * (0.25 + 0.75 * vf) + math.sin(vf * math.pi * 2.0) * 0.02
            v = bm_cl.verts.new(bk.g2b(gx, gy, gz))
            row.append((v, uf, 1.0 - vf))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            f = bm_cl.faces.new([grid[j][i][0], grid[j + 1][i][0], grid[j + 1][i + 1][0], grid[j][i + 1][0]])
            for loop, (_, uu, vv) in zip(f.loops, [grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]]):
                loop[uv].uv = (uu, vv)
    o_cloth = bk.finish_bmesh("Banner_Cloth", bm_cl, mat_banner, col_b, auto_uv=False, smooth_angle=60.0)
    bk.save_and_export(os.path.join(bk.MODELS_BLEND_DIR, "mod_banner.blend"), os.path.join(bk.GLB_OUT_DIR, "mod_banner.glb"), [o_rod, o_cloth])

    # --- Boss Phase II/III 3D Spiked Astral Gate Rings & Cosmic Eye-Orbs ---
    bk.reset_scene()
    col_rings = bk.ensure_collection("Boss_AstralRings")
    col_orb = bk.ensure_collection("Boss_EyeOrb")
    mat_gold = bk.make_pbr_mat("Mat_AntiqueGold", "antique_gold_albedo.png", "antique_gold_normal.png", "antique_gold_roughness.png", metallic=0.88)
    mat_orb = bk.make_pbr_mat("Mat_CosmicOrb", base_color=(0.05, 0.03, 0.14, 1.0), roughness=0.14, metallic=0.35, emission=((0.42, 0.20, 0.78, 1.0), 0.75))
    mat_iris = bk.make_pbr_mat("Mat_EyeIris", base_color=(1.0, 0.72, 0.24, 1.0), roughness=0.22, emission=((1.0, 0.72, 0.24, 1.0), 3.0))

    ring_objs = []
    for idx, (rad, tube, spikes) in enumerate([(1.05, 0.034, 8), (1.46, 0.040, 12), (1.92, 0.046, 16)]):
        bm = bmesh.new()
        add_molded_ring(bm, rad, tube, 44, 8, Matrix.Rotation(math.pi * 0.5, 4, "X"))
        for s in range(spikes):
            ang = (s / float(spikes)) * math.pi * 2.0
            dir_v = Vector((math.cos(ang), 0.0, math.sin(ang)))
            q = dir_v.to_track_quat("Z", "Y").to_matrix().to_4x4()
            m = Matrix.Translation(bk.g2b(math.cos(ang) * (rad + 0.14), math.sin(ang) * (rad + 0.14), 0.0)) @ q
            bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.042, radius2=0.004, depth=0.28, matrix=m)
        ring_objs.append(bk.finish_bmesh(f"BossGateRing_{idx}", bm, mat_gold, col_rings, tile_meters=0.7, smooth_angle=40.0))

    bk.save_and_export(os.path.join(bk.MODELS_BLEND_DIR, "mod_boss_astral_rings.blend"), os.path.join(bk.GLB_OUT_DIR, "mod_boss_astral_rings.glb"), ring_objs)

    # Clear rings before building eye-orb cleanly
    for o in ring_objs:
        bpy.data.objects.remove(o, do_unlink=True)

    orb_objs = []
    bm_c = bmesh.new()
    bmesh.ops.create_uvsphere(bm_c, u_segments=20, v_segments=14, radius=0.24)
    orb_objs.append(bk.finish_bmesh("EyeOrb_Core", bm_c, mat_orb, col_orb, tile_meters=0.6, smooth_angle=60.0))

    bm_cage = bmesh.new()
    add_molded_ring(bm_cage, 0.30, 0.022, 28, 8, Matrix.Rotation(math.pi * 0.5, 4, "X"))
    add_molded_ring(bm_cage, 0.32, 0.018, 28, 8, Matrix.Rotation(math.radians(68), 4, "Y"))
    orb_objs.append(bk.finish_bmesh("EyeOrb_GoldCage", bm_cage, mat_gold, col_orb, tile_meters=0.5, smooth_angle=40.0))

    bm_ir = bmesh.new()
    m_ir = Matrix.Translation(bk.g2b(0.0, 0.0, 0.215)) @ Matrix.Diagonal((0.11, 0.04, 0.14, 1.0))
    bmesh.ops.create_uvsphere(bm_ir, u_segments=12, v_segments=10, radius=1.0, matrix=m_ir)
    orb_objs.append(bk.finish_bmesh("EyeOrb_Iris", bm_ir, mat_iris, col_orb, tile_meters=0.4, smooth_angle=60.0))

    bk.save_and_export(os.path.join(bk.MODELS_BLEND_DIR, "mod_boss_eye_orb.blend"), os.path.join(bk.GLB_OUT_DIR, "mod_boss_eye_orb.glb"), orb_objs)


def main():
    model_altar_and_armillary()
    model_candelabra()
    model_banner_and_boss_artifacts()
    print("[model_altar_props] ALL MODULAR PROPS BUILT")


if __name__ == "__main__":
    main()
