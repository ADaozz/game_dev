"""启用 MCP for Blender 插件并持久化用户设置（无界面执行一次即可）。

用法：
    blender --background --python blender/scripts/enable_mcp_addon.py
"""
import addon_utils
import bpy

MODULE = "blender_mcp"

enabled = addon_utils.enable(MODULE, default_set=True, persistent=True)
print("[mcp_addon] enable() returned:", enabled)

mods = [m.__name__ for m in addon_utils.modules() if MODULE in m.__name__.lower()]
print("[mcp_addon] matched modules:", mods)

state = addon_utils.check(MODULE)
print("[mcp_addon] enabled defaults:", state[0], "enabled current:", state[1])

bpy.ops.wm.save_userpref()
print("[mcp_addon] userpref saved; DONE")
