"""验收测试 1-4：Blender Python API 生成测试模型，保存 .blend 并导出 GLB。

用法（无界面）：
    blender --background --python blender/scripts/make_test_model.py

产出：
    blender/models/test_model.blend
    godot/assets/test_model.glb
    screenshots/blender_test_model_viewport.png（视图渲染，可选）
"""
import os
import sys

import bpy

ROOT = r"D:/GameDev/cathedral-demo"
BLEND_OUT = os.path.join(ROOT, "blender", "models", "test_model.blend")
GLB_OUT = os.path.join(ROOT, "godot", "assets", "test_model.glb")


def log(msg):
    print("[make_test_model] %s" % msg)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # 单位与场景设置
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def make_material(name, base_color, roughness=0.55, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def add_bevel(obj, width=0.02, segments=2):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_column():
    """低多边形教堂石柱：基座 + 柱身 + 柱头。"""
    stone = make_material("StoneWarm", (0.72, 0.66, 0.58, 1.0), 0.6)
    accent = make_material("StoneAccent", (0.55, 0.42, 0.30, 1.0), 0.4, 0.2)

    parts = []

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.1))
    base = bpy.context.active_object
    base.name = "ColumnBase"
    base.scale = (0.9, 0.9, 0.2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(base)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=0.28, depth=2.6, location=(0, 0, 1.5)
    )
    shaft = bpy.context.active_object
    shaft.name = "ColumnShaft"
    parts.append(shaft)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 2.92))
    cap = bpy.context.active_object
    cap.name = "ColumnCapital"
    cap.scale = (0.8, 0.8, 0.22)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(cap)

    for p in parts:
        add_bevel(p, 0.015, 2)
        p.data.materials.append(stone)
    cap.data.materials.append(accent)

    # 合并为单一网格，便于导出与低 draw call
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = "TestColumn"
    obj.data.name = "TestColumnMesh"

    # 智能 UV，保证材质与贴图可用
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15192, island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")

    # 放置在原点，底部贴地
    obj.location = (0.0, 0.0, 0.0)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def main():
    reset_scene()
    log("scene reset (empty)")

    obj = build_column()
    log("built object: %s verts=%d polys=%d" % (obj.name, len(obj.data.vertices), len(obj.data.polygons)))

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    log("saved blend: %s (%d bytes)" % (BLEND_OUT, os.path.getsize(BLEND_OUT)))

    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        use_selection=False,
    )
    log("exported glb: %s (%d bytes)" % (GLB_OUT, os.path.getsize(GLB_OUT)))

    log("BLENDER_VERSION=%s" % bpy.app.version_string)
    log("DONE")


main()
