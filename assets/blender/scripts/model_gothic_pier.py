"""Model reusable high-craft Gothic Clustered Pier (mod_gothic_pier.blend + .glb).

Features:
- Lathe-turned stepped octagonal Gothic plinth (base plinth, chamfer, lower torus, scotia, upper torus)
- Bundled pier shafts: central stone drum + 4 cardinal engaged shafts + 4 slender diagonal colonnettes
- Individual molded colonnette bases + carved horizontal annulet shaft-rings
- Sculpted Gothic Foliated Capital: flared bell + 2 staggered tiers of 8 organically curling acanthus leaves
  (gilded gold highlights) + beaded necking ring + triple-molded beveled square abacus
- Origin cleanly at floor center (0, 0, 0), standard height 8.40m (scales cleanly for inner/outer/fg piers)

Usage:
    blender --background --factory-startup --python blender/scripts/model_gothic_pier.py
"""
import math
import os
import sys
import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_kit as bk


def add_sculpted_acanthus_leaf(bm, base_g, angle_rad, scale=1.0, height=0.42, curl_out=0.22):
    """Build a genuine curved, cupped, outward-curling Gothic crocket / acanthus leaf frond."""
    bx, by, bz = base_g
    dir_r = Vector((math.cos(angle_rad), 0.0, math.sin(angle_rad)))
    dir_t = Vector((-math.sin(angle_rad), 0.0, math.cos(angle_rad)))
    up = Vector((0.0, 1.0, 0.0))

    # 7 vertical ribs along the leaf stem, cupping inward slightly then curling dramatically outward at tip!
    rows = 7
    rings = []
    for i in range(rows):
        t = i / float(rows - 1)  # 0 base .. 1 curled tip
        # Width profile: widens in mid-leaf, tapers cleanly to sculpted crocket tip
        half_w = (0.045 + 0.085 * math.sin(t * math.pi * 0.88)) * (1.0 - 0.55 * (t ** 2.5)) * scale
        thick = (0.036 * (1.0 - 0.5 * t)) * scale
        # Radial flare & classical S-curve outward crocket curl near top
        r_off = (0.02 + (t ** 1.7) * curl_out + (0.045 * math.sin(max(0.0, t - 0.6) * math.pi * 2.5))) * scale
        y_off = (t * height - (0.05 * max(0.0, t - 0.78) ** 2 * 10.0)) * scale

        center = Vector((bx, by, bz)) + dir_r * r_off + up * y_off
        # 6-point cupped cross-section (central spine rib + cupped edges + solid back)
        cup = 0.025 * math.sin(t * math.pi) * scale
        pts = [
            center - dir_t * half_w + dir_r * cup,
            center + dir_r * (thick * 0.65),
            center + dir_t * half_w + dir_r * cup,
            center + dir_t * (half_w * 0.65) - dir_r * thick,
            center - dir_r * (thick * 0.8),
            center - dir_t * (half_w * 0.65) - dir_r * thick,
        ]
        rings.append([bm.verts.new(bk.g2b(p.x, p.y, p.z)) for p in pts])

    for i in range(rows - 1):
        r0 = rings[i]
        r1 = rings[i + 1]
        for k in range(6):
            kn = (k + 1) % 6
            try:
                bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
            except ValueError:
                pass
    try:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    except ValueError:
        pass


def build_gothic_pier():
    bk.reset_scene()
    col = bk.ensure_collection("Mod_GothicPier")

    mat_stone = bk.make_pbr_mat("Mat_StonePillar", "stone_pillar_albedo.png", "stone_pillar_normal.png", "stone_pillar_roughness.png")
    mat_gold = bk.make_pbr_mat("Mat_AntiqueGold", "antique_gold_albedo.png", "antique_gold_normal.png", "antique_gold_roughness.png", metallic=0.84)

    H_CAP = 12.60
    SHAFT_Y0 = 1.45
    SHAFT_Y1 = 11.15

    bm_stone = bmesh.new()
    bm_gold = bmesh.new()

    # 1. Monumental Stepped Octagonal Gothic Plinth (cathedral-scale pedestal!)
    plinth_profile = [
        (0.96, 0.00),
        (0.96, 0.36),
        (0.86, 0.45),
        (0.86, 0.64),
        (0.76, 0.74),
        (0.79, 0.84),
        (0.72, 0.94),
        (0.65, 1.06),
        (0.71, 1.18),
        (0.63, 1.32),
        (0.58, SHAFT_Y0),
    ]
    bk.add_lathe_profile(bm_stone, plinth_profile, segments=8, center_g=(0.0, 0.0, 0.0))

    # 2. Central Clustered Pier Core Shaft (soaring 12-sided stone drum)
    bk.add_lathe_profile(
        bm_stone,
        [(0.44, SHAFT_Y0), (0.43, SHAFT_Y1)],
        segments=12,
        center_g=(0.0, 0.0, 0.0),
    )

    # 3. Four Cardinal Engaged Major Shafts + Turned Torus Attic Bases!
    for i in range(4):
        ang = i * (math.pi * 0.5)
        ox = math.cos(ang) * 0.44
        oz = math.sin(ang) * 0.44
        col_base = [
            (0.28, SHAFT_Y0 - 0.18),
            (0.28, SHAFT_Y0 - 0.05),
            (0.25, SHAFT_Y0 + 0.04),
            (0.215, SHAFT_Y0 + 0.12),
            (0.235, SHAFT_Y0 + 0.20),
            (0.205, SHAFT_Y0 + 0.28),
            (0.200, SHAFT_Y1),
        ]
        bk.add_lathe_profile(bm_stone, col_base, segments=12, center_g=(ox, 0.0, oz))

    # 4. Four Diagonal Slender Colonnettes (creating deep Gothic light-and-shadow fluting!)
    for i in range(4):
        ang = (i + 0.5) * (math.pi * 0.5)
        ox = math.cos(ang) * 0.43
        oz = math.sin(ang) * 0.43
        slender_prof = [
            (0.175, SHAFT_Y0 - 0.10),
            (0.155, SHAFT_Y0 + 0.08),
            (0.124, SHAFT_Y0 + 0.22),
            (0.118, SHAFT_Y1),
        ]
        bk.add_lathe_profile(bm_stone, slender_prof, segments=10, center_g=(ox, 0.0, oz))

    # 5. Carved Mid-Shaft Gothic Annulet Binding Bands (3 tiers for soaring vertical scale!)
    for frac in (0.28, 0.56, 0.82):
        ring_y = SHAFT_Y0 + (SHAFT_Y1 - SHAFT_Y0) * frac
        annulet_prof = [
            (0.62, ring_y - 0.11),
            (0.69, ring_y - 0.05),
            (0.71, ring_y),
            (0.69, ring_y + 0.05),
            (0.62, ring_y + 0.11),
        ]
        bk.add_lathe_profile(bm_stone, annulet_prof, segments=16, center_g=(0.0, 0.0, 0.0))

    # 6. Sculpted Gothic Capital Bell + Gilded Necking Astragal + Two-Tier Acanthus Crocket Foliage!
    neck_prof = [
        (0.61, SHAFT_Y1 - 0.08),
        (0.71, SHAFT_Y1),
        (0.68, SHAFT_Y1 + 0.09),
        (0.62, SHAFT_Y1 + 0.15),
    ]
    bk.add_lathe_profile(bm_gold, neck_prof, segments=16, center_g=(0.0, 0.0, 0.0))

    bell_prof = [
        (0.62, SHAFT_Y1 + 0.12),
        (0.66, SHAFT_Y1 + 0.42),
        (0.78, SHAFT_Y1 + 0.78),
        (0.92, H_CAP - 0.36),
    ]
    bk.add_lathe_profile(bm_stone, bell_prof, segments=12, center_g=(0.0, 0.0, 0.0))

    for i in range(8):
        ang = i * (math.pi * 0.25)
        r_start = 0.64
        add_sculpted_acanthus_leaf(
            bm_gold,
            (math.cos(ang) * r_start, SHAFT_Y1 + 0.16, math.sin(ang) * r_start),
            ang,
            scale=1.42,
            height=0.52,
            curl_out=0.26,
        )

    for i in range(8):
        ang = (i + 0.5) * (math.pi * 0.25)
        r_start = 0.74
        add_sculpted_acanthus_leaf(
            bm_gold,
            (math.cos(ang) * r_start, SHAFT_Y1 + 0.46, math.sin(ang) * r_start),
            ang,
            scale=1.55,
            height=0.54,
            curl_out=0.28,
        )

    # 7. Triple-Stepped Beveled Square Gothic Abacus + Vault Springing Tas-de-Charge
    bk.add_beveled_stone_block(bm_stone, -0.96, 0.96, H_CAP - 0.36, H_CAP - 0.18, -0.96, 0.96, bevel_w=0.04, segments=2)
    bk.add_beveled_stone_block(bm_stone, -1.08, 1.08, H_CAP - 0.18, H_CAP + 0.06, -1.08, 1.08, bevel_w=0.045, segments=2)
    bk.add_beveled_stone_block(bm_gold, -1.00, 1.00, H_CAP - 0.21, H_CAP - 0.15, -1.00, 1.00, bevel_w=0.015, segments=1)
    bk.add_lathe_profile(bm_stone, [(0.74, H_CAP + 0.06), (0.54, H_CAP + 1.55)], segments=8, center_g=(0.0, 0.0, 0.0))

    obj_stone = bk.finish_bmesh("GothicPier_Stone", bm_stone, mat_stone, col, tile_meters=4.5, smooth_angle=35.0)
    obj_gold = bk.finish_bmesh("GothicPier_GoldCapital", bm_gold, mat_gold, col, tile_meters=1.8, smooth_angle=45.0)

    blend_path = os.path.join(bk.MODELS_BLEND_DIR, "mod_gothic_pier.blend")
    glb_path = os.path.join(bk.GLB_OUT_DIR, "mod_gothic_pier.glb")
    bk.save_and_export(blend_path, glb_path, [obj_stone, obj_gold])

    bk.render_asset_preview("01_gothic_pier_full.png", (4.5, 6.4, 13.8), (0.0, 6.4, 0.0), width=640, height=960, lens=45.0)
    bk.render_asset_preview("01_gothic_pier_capital_closeup.png", (2.2, 11.4, 3.6), (0.0, 11.75, 0.0), width=768, height=768, lens=55.0)


if __name__ == "__main__":
    build_gothic_pier()
