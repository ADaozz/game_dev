"""Assemble the MONUMENTAL Heretical Sanctuary master Blender scene (cathedral_sanctuary.blend)
from all modular .blend assets and render an architectural master preview!

Usage:
    blender --background --factory-startup --python blender/scripts/assemble_cathedral.py
"""
import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_kit as bk


def append_collection_objects(blend_filename, col_name, target_col, prefix="", loc_g=(0, 0, 0), scale=(1, 1, 1), rot_y_deg=0.0):
    filepath = os.path.join(bk.MODELS_BLEND_DIR, blend_filename)
    with bpy.data.libraries.load(filepath, link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
        else:
            data_to.objects = list(data_from.objects)

    parent_empty = bpy.data.objects.new(prefix or col_name, None)
    target_col.objects.link(parent_empty)
    parent_empty.location = bk.g2b(*loc_g)
    parent_empty.scale = (scale[0], scale[2], scale[1])
    parent_empty.rotation_euler = (0.0, 0.0, math.radians(rot_y_deg))

    if col_name in bpy.data.collections and data_to.collections:
        loaded_col = data_to.collections[0]
        src_objs = list(loaded_col.objects)
        bpy.data.collections.remove(loaded_col)
    else:
        src_objs = [o for o in data_to.objects if o is not None]

    for o in src_objs:
        if o.type != "MESH":
            continue
        if prefix:
            o.name = f"{prefix}_{o.name}"
        target_col.objects.link(o)
        o.parent = parent_empty
    return parent_empty


def main():
    bk.reset_scene()
    col_shell = bk.ensure_collection("01_Cathedral_Shell")
    col_piers = bk.ensure_collection("02_Bundled_Piers")
    col_windows = bk.ensure_collection("03_Triptych_Windows")
    col_props = bk.ensure_collection("04_Sanctuary_Props")

    for col_n in ["Shell_FloorAndDais", "Shell_ApseAndVaults", "Shell_ExteriorCloister", "Shell_WeatheringAndFlora"]:
        append_collection_objects("mod_cathedral_shell.blend", col_n, col_shell, prefix=col_n)

    # 12 Colossal Receding Bundled Gothic Piers (creating sweeping one-point cathedral perspective!)
    pier_placements = [
        ("Pier_ApseInner_L", (-3.85, 0.72, -9.55), (0.96, 0.96, 0.96)),
        ("Pier_ApseInner_R", (3.85, 0.72, -9.55), (0.96, 0.96, 0.96)),
        ("Pier_ApseOuter_L", (-10.00, 0.00, -9.55), (1.00, 0.97, 1.00)),
        ("Pier_ApseOuter_R", (10.00, 0.00, -9.55), (1.00, 0.97, 1.00)),
        ("Pier_Cloister_L", (-16.60, 0.22, -9.55), (0.95, 0.94, 0.95)),
        ("Pier_Cloister_R", (16.60, 0.22, -9.55), (0.95, 0.94, 0.95)),
        ("Pier_NaveMid_L", (-12.20, 0.00, -3.20), (1.08, 1.00, 1.08)),
        ("Pier_NaveMid_R", (12.20, 0.00, -3.20), (1.08, 1.00, 1.08)),
        ("Pier_NaveFore_L", (-14.20, 0.00, 3.60), (1.16, 1.03, 1.16)),
        ("Pier_NaveFore_R", (14.20, 0.00, 3.60), (1.16, 1.03, 1.16)),
        ("Pier_Frame_L", (-16.00, 0.00, 10.20), (1.22, 1.06, 1.22)),
        ("Pier_Frame_R", (16.00, 0.00, 10.20), (1.22, 1.06, 1.22)),
    ]
    for pname, loc, sc in pier_placements:
        append_collection_objects("mod_gothic_pier.blend", "Mod_GothicPier", col_piers, prefix=pname, loc_g=loc, scale=sc)

    # Monumental Triptych Lancet Windows (Center 5.4x11.8m, Side 3.2x8.7m!)
    append_collection_objects("mod_lancet_windows.blend", "Lancet_Center", col_windows, prefix="Window_Center", loc_g=(0.0, 2.80, -10.35))
    append_collection_objects("mod_lancet_windows.blend", "Lancet_Left", col_windows, prefix="Window_Left", loc_g=(-6.80, 3.10, -10.35))
    append_collection_objects("mod_lancet_windows.blend", "Lancet_Right", col_windows, prefix="Window_Right", loc_g=(6.80, 3.10, -10.35))
    for o in col_windows.objects:
        if o.type == "MESH":
            o.location = (0.0, 0.0, 0.0)

    # Monumental Altar (scaled 1.38x), Armillary Reliquary (scaled 1.55x), Grand Candelabras (1.35x), Banners (1.38x)
    append_collection_objects("mod_altar_reliquary.blend", "Mod_Altar", col_props, prefix="Sanctuary_Altar", loc_g=(0.0, 0.72, -6.30), scale=(1.38, 1.38, 1.38))
    append_collection_objects("mod_armillary_rings.blend", "Mod_ArmillaryRings", col_props, prefix="Sanctuary_Armillary", loc_g=(0.0, 4.00, -6.30), scale=(1.48, 1.48, 1.48))
    append_collection_objects("mod_candelabra.blend", "Mod_Candelabra", col_props, prefix="Candelabra_Left", loc_g=(-6.20, 0.36, -4.45), scale=(1.32, 1.32, 1.32))
    append_collection_objects("mod_candelabra.blend", "Mod_Candelabra", col_props, prefix="Candelabra_Right", loc_g=(6.20, 0.36, -4.45), scale=(1.32, 1.32, 1.32))

    for bname, loc in [
        ("Banner_Apse_L", (-10.00, 10.10, -8.35)),
        ("Banner_Apse_R", (10.00, 10.10, -8.35)),
        ("Banner_Nave_L", (-12.20, 10.40, -1.95)),
        ("Banner_Nave_R", (12.20, 10.40, -1.95)),
    ]:
        append_collection_objects("mod_banner.blend", "Mod_Banner", col_props, prefix=bname, loc_g=loc, scale=(1.35, 1.35, 1.35))

    blend_out = os.path.join(bk.SCENES_BLEND_DIR, "cathedral_sanctuary.blend")
    bk.save_and_export(blend_out)
    bk.render_asset_preview("05_cathedral_master_assembly.png", (0.0, 5.2, 24.5), (0.0, 6.2, -9.5), width=1280, height=720, lens=32.0)


if __name__ == "__main__":
    main()
