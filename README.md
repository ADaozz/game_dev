# The Heretical Sanctuary — Cathedral HD-2D

基于 **Godot `4.7.2-stable` (Forward+)** 与 **Blender `4.5.10 LTS`** 的暗黑哥特宗教 HD-2D 动作游戏研发总仓，统一整合**完整可执行教堂游戏工程**、**人物与武器美术研发体系（Combat Art Benchmark 01）**及**场景环境美术重制管线（Cathedral HD-2D V8）**。

---

## 仓库目录结构（五大核心模块）

```text
game_dev/
├── README.md                              # 项目总览与运行指南（本文件）
├── AGENTS.md                              # 开发规范、工程边界与验收硬性约定
├── INDEX_Visual_Portal.html               # 全项目图文评审总门户（离线浏览器即开）
├── .gitignore                             # 统一排除缓存、导出产物与大体积中间抓帧/录像
│
├── game/                                  # [1] Godot 4.7.2-stable (Forward+) 完整游戏工程
│   ├── project.godot                      # Godot 工程入口（res:// 自洽，主场景 main_cathedral.tscn）
│   ├── scenes/                            # 全部 .tscn 场景（含 test_chamber / v6 / v7 / v7_1 整合场景）
│   ├── scripts/                           # GDScript（领域层、应用层、场景适配器与单元测试）
│   ├── shaders/                           # HD-2D 石材、金属、彩窗、布料、植被着色器（预留 cathedral_v8/）
│   └── assets/                            # 游戏运行时资产（GLB 模型、贴图、精灵与人物/武器运行时包）
│       ├── models/                        # 教堂模块化与历史版本 GLB（v2 / v3 / v4 / v6 / v7 / v7_1 / v8）
│       ├── textures/                      # 各版本场景运行时贴图
│       ├── sprites/                       # 现有原型角色/Boss 精灵
│       └── combat_benchmark_01/           # Gate A2 / A3 角色与武器运行时精灵、掩码与挂点契约
│
├── assets/                                # [2] DCC 源文件、美术母版与参考资产库
│   ├── blender/                           # Blender 4.5.10 LTS 源文件、独立模型、纹理与可复现建模脚本
│   ├── characters_and_weapons/            # 人物与武器研发资产
│   │   ├── combat_benchmark_01/           # Gate A2 / A3（Blender 3D 武器母版、1×/2×/4× 精灵、挂点与规范）
│   │   ├── stage_a/                       # Gate A1 骑士英雄母版、四视图、ROM 与 64/80/96px 像素研究
│   │   └── research_gate_r/               # Gate R v2.1 跨游戏 1080p60 动作调研、Contact Sheets 与时序分析
│   ├── environment/                       # 场景环境美术母版
│   │   ├── cathedral_v8/                  # V8 环境重制母版（精选 OT2 参考、Prompt、9 张 Codex 原图与原生像素）
│   │   └── cathedral_v5_sources/          # 历史 V5 石材与苔藓母版源图
│   └── references/                        # 概念参考图与角色设定参考图
│
├── docs/                                  # [3] 策划、美术规格与工程环境文档
│   ├── design/                            # 圣堂概念设计、UI 交互理念、角色/Boss 设定与战斗机制策划案
│   ├── art/                               # 美术规格书（含未锁定 pixel_art_spec_v8_candidate.yaml 等）
│   ├── architecture_and_art_bible.md      # 架构与美术圣经
│   ├── ART_ACCEPTANCE.md                  # 视觉验收规范
│   └── environment.md                     # 本地 Godot / Blender / MCP 工具链配置说明
│
├── reviews/                               # [4] 阶段评审展板、技术审计报告与精选截图证据
│   ├── combat_benchmark_01/               # 人物与武器 Gate A2 / A3 评审展板、HTML 门户与审计报告
│   ├── cathedral_v8/                      # 场景 V8 调研报告、Gate E1 四套评审图版与 Codex 溯源清单
│   ├── cathedral_history/                 # 历史 V3 / V4 / V5 / V6 / V7 / V7.1 精选评审展板与验收报告
│   └── screenshots/                       # 各阶段最终验收截图与动图（中间抓帧 raw/ 已由 .gitignore 排除）
│
└── tools/                                 # [5] 自动化验证、真 GPU 截图与资产构建脚本
    ├── verify_godot.ps1                   # Godot 无界面导入 + 编译报错检查 + 领域单元测试
    ├── capture_shot.ps1                   # Forward+ 真实 GPU 窗口截图脚本
    ├── v5/ v6/ v7/ v7_1/ v8/              # 各阶段贴图、评审图版与 WSL Codex 出图编排脚本
    └── mcp/                               # Godot / Blender MCP 桥接配置示例
```

---

## 快速验证与运行

### 1. 图文总门户（离线查看所有角色、武器与场景评审展板）
直接在浏览器中打开根目录下的 `INDEX_Visual_Portal.html`。

### 2. Godot 无界面导入、脚本校验与单元测试
```powershell
powershell -ExecutionPolicy Bypass -File .\tools\verify_godot.ps1
```

### 3. 真实 GPU Forward+ 场景截图验证
```powershell
# 主教堂场景（main_cathedral.tscn）真 GPU Forward+ 截图校验
powershell -ExecutionPolicy Bypass -File .\tools\capture_shot.ps1 `
  -Scene "res://scenes/main_cathedral.tscn" `
  -Mode "combat_phase1" `
  -ShotPath ".\reviews\screenshots\verify_unified_main_cathedral.png" `
  -WarmupFrames 25
```

### 4. 在 Godot 编辑器中打开游戏工程
使用 **Godot 4.7.2-stable (Standard)** 打开 `game/project.godot`。

---

## 当前研发进度快照

| 模块 | 最新阶段 | 状态 |
|---|---|---|
| **教堂游戏主工程** | V7.1 固定镜头（CAM B + Mode C）整合基线 | 已冻结保护，可在 `game/` 直接运行与验证 |
| **场景环境美术重制** | Cathedral V8 — Phase 0 调研 + Gate E1（4 类试点石材母版） | 9 张 WSL Codex `image_gen` 母版与 4 份评审图版待审 |
| **人物与武器美术** | Combat Art Benchmark 01 — Gate A3 定向纠偏 | 3D 武器母版、2× 密度精灵、战斗站姿与 5 张展板待审 |
