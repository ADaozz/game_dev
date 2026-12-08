# 环境初始化报告 — Cathedral Demo（HD-2D 单场景 Demo）

> 生成时间：2026-12-06 15:28–16:05 (GMT+8)
> 执行范围：**仅本地开发环境的安装、配置与验证**，未开发正式教堂场景、角色或战斗系统。
> 本文件由自动化流程实际执行后写入，所有"已验证"结论均附实际命令输出或截图证据。

---

## 0. 结论摘要

| 项目 | 状态 |
|---|---|
| Windows 原生开发环境（无 WSL / Docker / 虚拟机） | ✅ 就绪 |
| Godot 4.7.2 Standard（Forward+） | ✅ 安装并通过真实 GPU 渲染验证 |
| Blender 4.5.10 LTS（GLB 管线） | ✅ 安装并完成脚本化建模/导出 |
| Export Templates（版本严格匹配） | ✅ `4.7.2.stable` |
| 工具链（PowerShell 7 / Git / Git LFS / Python 3.12 / Node LTS / uv / VS Code） | ✅ 可用（Python 3.12 为 uv 托管，见 §9.1） |
| Blender MCP | ✅ 编辑器 + MCP Server 双向连通，4 类工具调用成功 |
| Godot MCP | ✅ 编辑器桥接在线，91 个工具，运行+截图验证成功 |
| 工程骨架 `D:\GameDev\cathedral-demo` | ✅ Git + LFS + 目录 + 文档 |
| 14 项自动化验收 | ✅ 14/14 通过（其中 1 项附带使用限制说明） |
| 独立 Windows 导出 | ✅ 105 MB 自包含 exe，实机运行截图正常 |

**一句话**：基础环境与自动化开发链路（Blender → GLB → Godot → 截图/导出）已端到端跑通，可以开始正式内容开发。

---

## 1. 硬件与系统检测

### 1.1 系统
| 项 | 值 |
|---|---|
| 版本 | Microsoft Windows 10 专业版 |
| 内部版本 | 10.0.19045（22H2） |
| 架构 | 64 位 |
| 权限 | 当前会话具备管理员权限（`IsAdmin: True`，用户 `YYJS-2023KYGTAY\Administrator`） |

### 1.2 CPU
| 项 | 值 |
|---|---|
| 型号 | 12th Gen Intel(R) Core(TM) i3-12100F |
| 核心 / 线程 | 4 / 8 |
| 主频 | 3.3 GHz |

### 1.3 GPU
| 项 | 值 |
|---|---|
| 独显 | NVIDIA GeForce RTX 4060 Ti |
| 显存 | 8188 MiB（8 GB） |
| 驱动版本 | 621.01（Windows 驱动号 32.0.16.2101，日期 2026-10-19） |
| Vulkan | 1.4.357，`PHYSICAL_DEVICE_TYPE_DISCRETE_GPU`，驱动 API 版本 621.1.0.0 |
| 其他显示适配器 | MuMu Virtual Display Adapter、GameViewer Virtual Display Adapter（模拟器/串流虚拟显示，**不参与渲染**，未做改动） |

**驱动结论**：现有驱动已满足 Godot 4 Forward+（Vulkan 1.4）要求，**无需升级**，因此未提交驱动升级建议、也未改动驱动。

### 1.4 内存与磁盘
| 项 | 值 |
|---|---|
| 物理内存 | 17,008,676,864 B ≈ 15.8 GiB |
| C: | 240.01 GB，剩余 66.84 GB |
| D: | 713.26 GB，剩余 96.82 GB |

**项目盘选择**：按要求优先 `D:\GameDev\cathedral-demo`。D 盘存在且剩余 96.82 GB，满足（工程 + 1.93 GB 导出模板 + 105 MB 导出产物 + Blender 场景文件）。

### 1.5 Vulkan / Forward+ 实测能力
```
Godot Engine v4.7.2.stable.official.ed1daf0bf
Vulkan 1.4.357 - Forward+ - Using Device #0: NVIDIA - NVIDIA GeForce RTX 4060 Ti
[TEST] rendering_method = forward_plus
[TEST] adapter = NVIDIA GeForce RTX 4060 Ti
[TEST] vendor = NVIDIA
[TEST] api_version = 1.4.357
```
Forward+ 在真实 GPU 上运行正常（非软件渲染、非 headless）。

### 1.6 包管理器与自动化能力
| 项 | 结果 |
|---|---|
| winget | v1.29.380，源 `winget` / `msstore` 可用 |
| 终端执行 | ✅ PowerShell 5.1 + PowerShell 7.4.22 双通道 |
| 图片读取 | ✅ 已验证（读取 3 张渲染截图并正确描述画面内容） |
| MCP | ✅ 两个 MCP Server 通过 stdio 探测 + 实际工具调用验证；已写入 WorkBuddy 配置（待用户点"信任"，见 §9.5） |

---

## 2. 已安装软件清单

| 软件 | 版本 | 安装路径 | 命令行 |
|---|---|---|---|
| PowerShell 7 | **7.4.22 (LTS)** | `C:\Program Files\PowerShell\7\pwsh.exe` | `pwsh` ✅ |
| Git | **2.56.1**（原 2.44.0 升级） | `D:\Git\cmd\git.exe` | `git` ✅ |
| Git LFS | **3.8.1** | `D:\Git\cmd\git-lfs.exe` | `git lfs` ✅ |
| Python 3.12 | **3.12.15**（uv 托管 CPython） | `%APPDATA%\uv\python\cpython-3.12.15-windows-x86_64-none\python.exe` | `python3.12` ✅（系统 `python` 仍为 3.8.10，见 §9.1） |
| Node.js | **22.23.4 (LTS)** | `D:\nodejs\node.exe` | `node` / `npm` / `npx` ✅ |
| npm | 10.9.9 | `D:\nodejs\npm.cmd` | `npm` ✅ |
| uv / uvx | **0.13.13** | `%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe` / `uvx.exe` | `uv` / `uvx` ✅ |
| Visual Studio Code | **1.149.0**（原 1.90.2 升级） | `D:\Microsoft VS Code` | `code` ✅ |
| Godot Engine (Standard) | **4.7.2.stable.official.ed1daf0bf** | `%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64.exe` | `godot` ✅（winget 符号链接） |
| Godot Export Templates | **4.7.2.stable** | `%APPDATA%\Godot\export_templates\4.7.2.stable`（35 个文件 / 1.93 GB） | — |
| Blender (LTS) | **4.5.10 LTS**（build 2026-05-19） | `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe` | `blender` ✅ |
| Godot Tools 扩展 | **2.7.1** | VS Code 扩展 `geequlim.godot-tools` | `code --list-extensions` ✅ |

版本选择说明：
- 均为**正式稳定版 / LTS**，未使用测试版（Blender Beta、Godot dev/rc 均未安装）。
- Godot 采用 **Standard**（非 .NET / Mono）构建，与本项目 GDScript 技术栈一致。
- Export Templates 的 `version.txt` 内容为 `4.7.2.stable`，与引擎 `4.7.2.stable.official.ed1daf0bf` **严格匹配**（否则导出会报模板版本不符）。
- 未安装破解版、付费软件或无关依赖；Krita / Material Maker / LibreSprite / Inkscape / Audacity / FFmpeg / RenderDoc 按"可选"处理，本次**未安装**（需要时再装，见 §9.7）。

---

## 3. 环境变量与 PATH 变更

只做了两处最小必要变更，未改动系统安全功能、防火墙、全局代理。

| 变更 | 位置 | 原因 |
|---|---|---|
| `C:\Program Files\Blender Foundation\Blender 4.5` 追加到系统 PATH | 系统变量 `Path` | Blender MSI 未自动写 PATH，需保证 `blender` 命令可用（AGENTS.md/README 命令依赖） |
| `C:\Users\Administrator\AppData\Local\GameDevMCP\bin` 前置到用户 PATH | 用户变量 `Path` | 提供 `python3.12` 命令包装（`python3.12.cmd` → uv 托管的 CPython 3.12.15） |
| `godotTools.editorPath.godot4` + `godotTools.lsp.headless` | `%APPDATA%\Code\User\settings.json` | 让 VS Code Godot Tools 直接找到 Godot 4.7.2 可执行文件 |

PATH 解析实测（按注册表 Machine+User 拼接后逐目录解析）：

```
pwsh         -> C:\Program Files\PowerShell\7\pwsh.exe
git          -> D:\Git\cmd\git.exe
git-lfs      -> D:\Git\cmd\git-lfs.exe
python       -> D:\python\python.exe            (3.8.10，系统默认)
python3.12   -> C:\Users\Administrator\AppData\Local\GameDevMCP\bin\python3.12.cmd  (3.12.15)
node         -> D:\nodejs\node.exe              (22.23.4)
npm / npx    -> D:\nodejs\npm.cmd / npx.cmd
uv / uvx     -> %LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe / uvx.exe  (0.13.13)
code         -> D:\Microsoft VS Code\bin\code.cmd        (1.149.0)
godot        -> %LOCALAPPDATA%\Microsoft\WinGet\Links\godot.exe        (4.7.2)
blender      -> C:\Program Files\Blender Foundation\Blender 4.5\blender.exe  (4.5.10 LTS)
```

---

## 4. MCP 配置与连接状态

### 4.1 配置位置

**WorkBuddy（当前 AI Agent）**
`C:\Users\Administrator\.workbuddy\mcp.json`

```json
{
  "mcpServers": {
    "blender": {
      "command": "C:/Users/Administrator/AppData/Local/GameDevMCP/blender-mcp-venv/Scripts/mcp-for-blender.exe",
      "args": [],
      "env": { "BLENDER_HOST": "localhost", "BLENDER_PORT": "9876", "DISABLE_TELEMETRY": "true" }
    },
    "godot": {
      "command": "cmd",
      "args": ["/c", "npx", "-y", "@shin2344234/godot-mcp@0.1.2",
               "--project", "D:\\GameDev\\cathedral-demo\\godot"],
      "env": { "GODOT_PATH": "C:/Users/Administrator/AppData/Local/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/Godot_v4.7.2-stable_win64.exe" }
    }
  }
}
```

**VS Code（godot-mcp init 自动写入）**
`D:\GameDev\cathedral-demo\godot\.vscode\mcp.json`，条目名 `godot`，参数同上。

### 4.2 Blender MCP

| 项 | 值 |
|---|---|
| 上游仓库 | `https://github.com/ahujasid/mcp-for-blender`（原 `blender-mcp`，GPL-3.0，37.5k star，v2.4.0 起改许可） |
| Blender 插件 | `blender_mcp.py`，addon 版本 **2.2**，协议 **18**，已启用并写入 userpref |
| 插件位置 | `%APPDATA%\Blender Foundation\Blender\4.5\scripts\addons\blender_mcp.py` |
| MCP Server | PyPI `mcp-for-blender==2.5.0`（暴露 server 版本 **1.30.0**），装在独立 venv `%LOCALAPPDATA%\GameDevMCP\blender-mcp-venv` |
| 传输 | MCP stdio（本地管道） |
| 桥接端口 | `127.0.0.1:9876`（`Get-NetTCPConnection` 实测 `LISTENING 127.0.0.1:9876`） |
| 绑定策略 | 插件内 `_blendermcp_bind_address()` 只接受 `localhost` 或 IPv4，默认 `localhost` → **仅本地可访问** |
| 兼容性 | 插件要求 Blender ≥ 3.0、Python ≥ 3.10、uv；实测 Blender 4.5.10 LTS + Python 3.12.15 正常（仅 World Labs 高斯泼溅需 Blender ≥5.3，本例不用） |

**安装方式说明（未使用远程脚本）**
仓库提供 `irm .../install.ps1 | iex` 一键脚本，按"不使用未经检查的远程安装脚本"的要求**未采用**，改为等价的手动三步：
1. `winget install astral-sh.uv`（已完成）
2. `pip install mcp-for-blender==2.5.0` 到专用 venv（**固定版本**）
3. `mcp-for-blender install-addon`（本地 CLI，把仓库自带 `addon.py` 拷到 Blender 用户插件目录）
> 注：`uvx mcp-for-blender` 在本机无法联网取包（uv 二进制被沙箱网络策略拦截，`uvx` 静默退出码 1），故改用 pip 安装到 venv——功能等价，且路径可控、版本可锁定。

**连接与工具调用实测**
```
server: {"name": "MCP for Blender", "version": "1.30.0"}   protocol 2025-06-18
tools: get_addon_status, disable_telemetry, get_scene_info, execute_blender_code,
       record_trajectory_feedback, look, generate_3d, generate_gaussian_world,
       generate_image, generate_video, search_assets, import_asset
server log: Connected to Blender at localhost:9876
            Blender addon up to date (protocol 18, addon [2, 2], Blender 4.5.10 LTS)
```
| 能力 | 调用 | 结果 |
|---|---|---|
| 场景读取 | `get_scene_info` | ✅ `Scene 'Scene' | 1 camera, 1 light, 1 mesh | active Cube` |
| 对象创建 | `execute_blender_code`（`primitive_uv_sphere_add`） | ✅ `MCP_OBJECT_CREATED MCP_TestSphere 482 MCP_TestMat` |
| 材质设置 | 同上（`Principled BSDF` 改 Base Color/Roughness） | ✅ 材质 `MCP_TestMat` 已挂在对象上 |
| Python API 调用 | `execute_blender_code` | ✅ 任意 bpy 代码执行成功、返回 stdout |
| 场景复查 | `get_scene_info` | ✅ 变为 `2 mesh`，新增 `MCP_TestSphere at (2.5, 0.0, 0.6)` |

### 4.3 Godot MCP

| 项 | 值 |
|---|---|
| 上游仓库 | `https://github.com/shin2344234/godot-mcp`（MIT，90+ 工具，支撑编辑器桥接 + 无头/运行时） |
| 版本 | **0.1.2**（npm `@shin2344234/godot-mcp`，**固定版本**，不用 `@latest`） |
| 编辑器插件 | `addons/godot_mcp`（plugin 0.1.2），已在 `project.godot` 的 `[editor_plugins]` 中启用 |
| 前置要求 | Godot ≥ 4.7（实测 4.7.2）、Node ≥ 22（实测 22.23.4） |
| 安装方式 | `npx -y @shin2344234/godot-mcp@0.1.2 init --yes --agents vscode`（非交互、显式 `--yes`，写入前会打印计划） |
| 传输 | MCP stdio（**无对外端口**） |
| 端口 | 仅本地回环：编辑器调试 `tcp://127.0.0.1:54030`、GDScript LSP 使用编辑器本地端口；未监听 0.0.0.0 |
| 状态 | `editor_connected: true`，`scene_backend: "editor (undoable, live)"`，工具数 **91** |

**工具调用实测（全部 ok）**
| 验收要求 | 工具 | 结果摘要 |
|---|---|---|
| 项目读取 | `godot_project_info` | ✅ name / configVersion 5 / godotVersion 4.7 / renderer `forward_plus` / mainScene `res://scenes/test_chamber.tscn` |
| 场景读取 | `godot_scene_tree` | ✅ `node_count: 12`，13→12 节点树完整（含 GLB 实例） |
| 场景编辑 | `godot_node_add` → `godot_node_get` → `godot_node_remove` | ✅ 新增 `MCP_EditProbe:Node3D`、读回、删除，编辑器可撤销 |
| 节点检索 | `godot_node_find {type: Camera3D}` | ✅ 命中 `Camera3D` |
| 脚本检查 | `godot_script_validate` / `godot_code_diagnostics` | ✅ `valid: true, errors: []`；LSP 诊断 `errors: 0, warnings: 0` |
| 游戏运行 | `godot_run_start {scene:"main", mode:"process"}` | ✅ `run_id f94956a7, running: true, runtime: true, errors: 0` |
| 截图 | `godot_game_screenshot {save_to:"user://mcp_godot_game.png"}` | ✅ 1600×900 → 768×432，235,840 bytes，已复制为 `screenshots/mcp_godot_game.png` |
| 停止 | `godot_run_stop` | ✅ `stopped: true` |

**源码/维护性检查**：MIT 许可、活跃维护、README/文档齐全（docs/setup.md、tools.md、troubleshooting.md）、无远程安装脚本（`init` 只做本地文件写入，且打印计划后需确认）。已固定 0.1.2 版本。

---

## 5. 工程初始化结果

**项目目录：`D:\GameDev\cathedral-demo`**（D 盘可用，未降级到其他盘）

```
cathedral-demo/
├─ .gitattributes            # Git LFS 规则（blend/glb/png/wav/psd/kra/mp4…）
├─ .gitignore                # 忽略 .godot/、builds/、*.blend1、node_modules 等
├─ AGENTS.md                 # AI 代理工程约定（版本锁定、管线、验证要求）
├─ README.md                 # 技术栈、目录职责、常用命令
├─ docs/
│  └─ environment.md         # ← 本报告
├─ references/concept-art/   # （空，待放概念图）
├─ blender/
│  ├─ scenes/                # （空，待放教堂场景 .blend）
│  ├─ models/test_model.blend        # 验收产物：测试石柱 447 KB
│  ├─ materials/
│  └─ scripts/
│     ├─ make_test_model.py          # 建模 + 保存 .blend + 导出 GLB
│     ├─ enable_mcp_addon.py         # 启用并持久化 MCP 插件
│     └─ start_mcp_server.py         # 启动插件 socket 服务
├─ godot/
│  ├─ project.godot          # 4.7 / Forward+ / 最近邻默认过滤 / 体积雾分辨率
│  ├─ export_presets.cfg     # Windows Desktop 预设（x86_64, embed_pck）
│  ├─ assets/
│  │  ├─ test_model.glb              # GLB 34,980 B（Blender 导出）
│  │  └─ checker_nearest.png         # 64×64 棋盘格（最近邻验证用）
│  ├─ scenes/test_chamber.tscn       # 最小 3D 场景（地面/模型/相机/灯光/雾/墙）
│  ├─ scripts/test_chamber.gd        # 打印渲染信息 + GPU 截图
│  ├─ shaders/                # （空）
│  ├─ addons/godot_mcp/       # Godot MCP 编辑器插件（init 写入）
│  └─ .vscode/mcp.json        # VS Code MCP 配置
├─ tools/
│  ├─ make_checker.py         # 无依赖 PNG 棋盘格生成
│  ├─ mcp_test.mjs            # 通用 MCP stdio 多工具调用验证器
│  ├─ mcp_probe.mjs           # 单工具快速握手探测
│  └─ mcp/{blender_calls.json, godot_calls.json, godot_edit_calls.json, schema_dump.mjs}
├─ screenshots/
│  ├─ godot_forward_plus.png         # 1600×900 GPU 渲染（编辑器侧运行）
│  ├─ godot_exported_build.png       # 1600×900 导出 exe 运行截图
│  └─ mcp_godot_game.png             # 1600×900 经 MCP 截图工具抓取
└─ builds/windows/
   ├─ CathedralTest.exe              # 105 MB 自包含（embed_pck）
   └─ CathedralTest.console.exe      # 控制台包装（49 KB）
```

**Git 初始化**
- `git init`（默认分支 `main`）、`git lfs install --local` 完成，LFS 追踪 13 类二进制扩展名。
- `core.autocrlf=false`（避免场景/脚本换行被转换）。
- `builds/`、`godot/.godot/`、`*.blend1` 已排除；`.blend`、`.glb`、`.png` 走 LFS。
- 主场景：`res://scenes/test_chamber.tscn`；渲染器：`forward_plus`；语言：GDScript。

---

## 6. 14 项验收测试结果

| # | 测试项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 命令行启动 Blender | ✅ | `blender.exe --background --factory-startup --python ...` 正常启动并退出（`Blender 4.5.10 LTS`） |
| 2 | Blender Python API 创建测试模型 | ✅ | `[make_test_model] built object: TestColumn verts=256 polys=230` |
| 3 | 保存为 .blend | ✅ | `saved blend: ...\blender\models\test_model.blend (447624 bytes)` |
| 4 | 自动导出 GLB | ✅ | `exported glb: ...\godot\assets\test_model.glb (34980 bytes)`，`Primitives created: 1` |
| 5 | GLB 导入 Godot | ✅ | `--import` 显示 `reimport test_model.glb / import | DONE`；运行时 `glb_model_children = 1`，场景树含 GLB 实例 |
| 6 | 最小场景（地面/模型/相机/光源） | ✅ | `test_chamber.tscn`：Ground(PlaneMesh)+TestModel(GLB)+Camera3D+SunLight/FogSpot/LampWarm |
| 7 | Forward+ 渲染正常 | ✅ | `Vulkan 1.4.357 - Forward+ - Device #0: NVIDIA RTX 4060 Ti`，`rendering_method = forward_plus` |
| 8 | 体积雾 + 光源投影 | ✅ | 运行时 `volumetric_fog_enabled=true, density=0.055`；`sun_shadow=true, spot_shadow=true, fog_energy=9.0`；截图中可见**明显的斜射光柱**与柱体/墙体投影 |
| 9 | 最近邻纹理采样 | ✅ | `ground_texture_filter = 0 (NEAREST)`，`uv1_scale=(6,6,1)`；截图中棋盘格边缘**锐利无插值模糊**（对比线性过滤会是渐变） |
| 10 | Godot CLI 无界面工程检查 | ✅ | `--headless --path godot --quit-after 12` 退出码 0，无 SCRIPT ERROR；输出全部 `[TEST]` 断言正常 |
| 11 | 真实 GPU 窗口运行 + 截图 | ✅ | `display/headless = Windows`，`screenshot saved = screenshots/godot_forward_plus.png (1600x900)` |
| 12 | AI 读取截图并判断画面 | ✅ | 3 张截图均被正确识读：识别出光柱、石柱模型（基座/柱身/柱头）、棋盘地面、投影、HUD 文字；未发现黑屏/破图 |
| 13 | 两个 MCP 基础工具调用 | ✅ | Blender：`get_scene_info / execute_blender_code`（建对象+材质）；Godot：`godot_status / project_info / scene_tree / node_add·get·remove / script_validate / run_start / game_screenshot / run_stop` |
| 14 | 导出可独立运行 Windows 程序 | ✅ | `--export-release` 成功产出 `CathedralTest.exe`（105 MB）+ console 包装；**双击运行 exe 后实际渲染并截图** `screenshots/godot_exported_build.png`，退出码 0 |

> 说明：第 10 项仅证明"工程无解析/导入错误"，**不能替代**第 11/14 项的真实 GPU 画面验证——三者均已实际执行。

### 6.1 截图

| 文件 | 说明 |
|---|---|
| `screenshots/godot_forward_plus.png` | 编辑器侧启动：体积雾光柱 + 柱体投影 + 最近邻棋盘地面 + HUD 渲染信息 |
| `screenshots/godot_exported_build.png` | **导出 exe** 运行截图（证明独立包可渲染） |
| `screenshots/mcp_godot_game.png` | 经 Godot MCP `godot_game_screenshot` 抓取（证明自动化截图链路可用） |

画面要点（AI 识读结论）：暖白石材柱立于 6×6 UV 平铺的棋盘地面；左上有窄角聚光灯形成的可见体积光柱；柱体向右投出硬阴影；右后方暖橙点光；顶部 HUD 显示 `Godot 4.7.2.stable (official) | NVIDIA | RTX 4060 Ti`、`Forward+ / Vulkan | volumetric fog ON | ground filter NEAREST`。

---

## 7. 自动化开发闭环（已验证的流水线）

```
Blender Python 脚本
  └─ 建模 / 材质 / UV  →  .blend  →  GLB 导出
                              └─→  godot/assets/*.glb
                                    └─→ Godot 自动导入（--import / 编辑器）
                                          └─→ 场景实例化 → Forward+ 渲染
                                                ├─→ 游戏内截图（get_viewport().get_texture()）
                                                └─→ 导出 Windows exe → 运行截图
Blender MCP ⇄ Blender（localhost:9876）      Godot MCP ⇄ Godot 编辑器（stdio + 127.0.0.1 桥接）
```

常用命令（已实测可用）：

```bash
# Blender：重建测试模型并导出 GLB
blender --background --python blender/scripts/make_test_model.py

# Godot：无界面检查
godot --headless --path godot --quit-after 12

# Godot：真实 GPU 运行 + 截图（脚本读取环境变量）
CD_AUTOQUIT=1 CD_SHOT_PATH=D:/GameDev/cathedral-demo/screenshots/shot.png godot --path godot

# Godot：导出 Windows
godot --headless --path godot --export-release "Windows Desktop" D:/GameDev/cathedral-demo/builds/windows/CathedralTest.exe

# MCP 自检
node tools/mcp_test.mjs tools/mcp/blender_calls.json
node tools/mcp_test.mjs tools/mcp/godot_calls.json
```

---

## 8. 安全与合规声明

- 未使用 WSL2 / Docker / 虚拟机作为主开发环境（Godot、Blender 均为 Windows 原生）。
- 未关闭 Windows Defender / SmartScreen / 防火墙；未新增防火墙规则。
- 未修改全局代理。检测到机器原有 `HTTP(S)_PROXY=127.0.0.1:50718` 与系统代理 `127.0.0.1:12450`，**保持原样**；仅规避其不可用路径（curl schannel 失败时改用 .NET 栈下载）。
- MCP 服务均为**本地**：Blender 插件 socket 仅绑定 `localhost`（实测 `127.0.0.1:9876`）；Godot MCP 走 stdio，编辑器/调试桥接为 `127.0.0.1`。未监听 `0.0.0.0`，未暴露到公网或局域网。
- 第三方插件均核查许可与维护状态：Blender MCP = GPL-3.0 社区项目（非 Blender 官方）；godot-mcp = MIT。均固定版本、无远程脚本执行。
- 未安装破解版或付费软件；Blender MCP 的云端生成类功能（Meshy/Tripo/Rodin 等需 credits）**未启用**。

---

## 9. 尚未解决的问题与限制

### 9.1 Python 3.12 不是系统默认解释器
- winget `Python.Python.3.12` 安装器在本机以 **退出码 5（拒绝访问）** 失败（日志：`Exit code: 0x5`，写入 `%LOCALAPPDATA%\Programs\Python` 被拒），重试被安全策略拦截。
- 现方案：使用 **uv 托管 CPython 3.12.15**（`%APPDATA%\uv\python\...`），并提供 `python3.12` 命令包装。
- 影响：系统 `python` 仍是 3.8.10（`D:\python`，另有 Miniconda py38 环境）。**写脚本请用 `python3.12` 或 `uv run --python 3.12`**，不要依赖裸 `python`。
- 如果坚持要"系统级 Python 3.12"，需要人工确认后手动运行 python.org 的安装器（本流程未擅自重试）。

### 9.2 PowerShell 7.7 与本机不兼容
- winget 安装的 7.7.0 是 MSIX 包，本机 AppX 许可异常（`找不到适用的应用许可证`），且解压版启动即报 `Your Windows doesn't fully support CET`（Win10 19045 未达到 7.7 的 CET 要求）。
- 已卸载该 MSIX 包，改装 **7.4.22 LTS（MSI）**，`pwsh` 正常。
- 影响：`winget upgrade` 会提示 7.7.0 可升级——**不要升级**，否则 `pwsh` 会再次不可用。

### 9.3 winget 记录的 Node 版本已过时
- winget 仍显示 `OpenJS.NodeJS.20 = 20.17.0`，实际 `D:\nodejs` 已被替换为 **22.23.4 LTS**（原目录备份在 `D:\nodejs_20.17.0_backup`）。
- Godot MCP 要求 Node ≥ 22，此处必须为 22+；如后续用 winget 管理 Node，注意会覆盖该目录。
- `D:\nodejs_20.17.0_backup` 可在确认无回滚需求后删除（约数百 MB）。

### 9.4 uv / uvx 的网络受限
- `uvx <pkg>` 在本机无法联网取包（进程被沙箱网络策略静默终止，退出码 1）。`uv python install` 之类本地操作正常。
- 影响：Blender MCP 改为 pip 安装到专用 venv（版本已固定 2.5.0），其余 Python 工具请用 `python3.12 -m pip` 或 `uv pip install`（后者也依赖网络，需验证）。

### 9.5 MCP 需要在 UI 里"信任"后才进入本对话
- 两份 MCP 配置已写入 `~/.workbuddy/mcp.json`，但 WorkBuddy 不会自动启用新 MCP：需在**连接器管理页右上角"自定义连接器"入口点"信任"**，之后新开会话才会加载 `blender` / `godot` 工具。
- 本次验证走的是**等价路径**：直接用 stdio 协议探测 + 真实 `tools/call`（`tools/mcp_test.mjs`），证明 Server、桥接、工具逻辑全部可用；但"WorkBuddy 内置工具面板调用"这一步需用户点信任后复验。

### 9.6 Blender MCP 的能力边界
- 插件是社区第三方（GPL-3.0），**非 Blender 官方**；`execute_blender_code` 可执行任意 Python（本机已限制为本地回环，仍建议操作前保存文件）。
- 云端资产生成（Meshy / Tripo / Rodin / World Labs 等）需付费 credits，未启用；本地建模、材质、导出等核心能力免费可用。
- `BLENDER_MCP_SAFE_MODE=1` 可拦截文件/网络类高危代码，但会限制部分自动化；当前未开启。

### 9.7 可选工具未安装
Krita、Material Maker、LibreSprite、Inkscape、Audacity、FFmpeg、RenderDoc 均**未安装**（按"可选、暂不强制"处理）。其中 FFmpeg 若后续要做过场视频/录屏，建议补装（`winget install Gyan.FFmpeg`）。

### 9.8 其他
- 导出 exe 未签名，首次运行可能触发 SmartScreen 提示（未关闭该安全功能）。
- `tools/mcp/*.json` 内含本机绝对路径，若仓库将来公开，需脱敏或改用相对路径。
- 场景截图依赖游戏内 `get_viewport().get_texture()` 抓帧；若后续开启 `--headless`，该脚本会跳过截图（已知并已处理）。

---

## 10. 建议的下一步（不在本次范围）

1. 在 WorkBuddy 连接器页信任 `blender` / `godot`，复验内置工具调用。
2. 用 Blender 做教堂主体灰模（`blender/scenes/cathedral_blockout.blend`），沿用现有 GLB 导出脚本模板。
3. 建立 HD-2D 渲染骨架：像素化后处理（低分辨率 viewport + nearest 放大）、3D 场景 + 2D 角色 sprites/法线。
4. 引入纹理规范（`assets/textures` + `import` 预设：nearest + 关闭 mipmap 或 nearest mipmap）。
5. 补齐 Git LFS 远端（当前仅本地仓库，未配置 remote，未推送）。
