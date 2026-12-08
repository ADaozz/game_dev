"""在 Blender 内启动 MCP 插件自带的 socket 服务（仅监听 localhost:9876）。

用法（GUI 模式，窗口需保持运行）：
    blender --python blender/scripts/start_mcp_server.py
该脚本会在启动服务后打印端口并保持 Blender 运行，供 MCP Server 连接。
"""
import addon_utils
import bpy

MODULE = "blender_mcp"

if not addon_utils.check(MODULE)[1]:
    addon_utils.enable(MODULE, default_set=True, persistent=True)
    print("[mcp_server] addon enabled")

scene = bpy.context.scene
print("[mcp_server] addon port property:", getattr(scene, "blendermcp_port", None))

res = bpy.ops.blendermcp.start_server()
print("[mcp_server] start_server result:", res)

server = getattr(bpy.types, "blendermcp_server", None)
if server is not None:
    print("[mcp_server] running:", server.running, "host:", server.host, "port:", server.port)
else:
    print("[mcp_server] ERROR: no server instance")
