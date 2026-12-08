# Cathedral HD-2D V7 — 评审验收报告（Art Direction Polish & Fixed-Camera Gameplay Integration）

> **状态说明**：本评审包对应 **V7 候选版本**（`status: draft_v7, locked: false`），严格在独立场景与独立资产目录下构建，**未覆盖** V3 基线（`62063f2`）、V4 基线（`cathedral_hd2d_v2.tscn` / `benchmark_v4/`）、V6 候选基线（`cathedral_v6_sanctuary.tscn`）或正式场景 `test_chamber.tscn`。
> **渲染栈**：Godot `4.7.2-stable`（Standard / GDScript）· `Forward+ (Vulkan)` · Blender `4.5.10 LTS -> GLB` · 实测显卡：`NVIDIA GeForce RTX 4060 Ti`。

---

## 一、评审包目录结构与 10 项验收交付物索引

| 目录 / 文件 | 内容说明 |
|---|---|
| `V7_ACCEPTANCE_REPORT.md` | 本报告（含工程/美术/战斗可读性三轨独立评估与实测数据） |
| `01_V7_Acceptance_Boards/` | 全部 10 张高分辨率 V7 验收拼图面板 + 120 帧战斗动态视频（30fps WebP & 15fps GIF） |
| `02_V7_Raw_1600x900_Renders/` | 全部 24 张 `1600×900` 实机 GPU 原始截图（便于 1:1 放大盲审与逐帧切图对比） |
| `03_V6_Baseline_Reference/` | 同机位 V6 基线原始 `1600×900` 空景与角色截图（用于直接 A/B 切换对比） |
| `04_V7_Independent_Art_Masters_and_PBR/` | 5 套独立 `gpt-image-2.6-sunburst` 1024 原图、384 精修色簇母版、以及 22 张 V7 PBR/古黄铜贴图 |
| `05_Specs_Audits_and_Telemetry/` | V7 未锁定候选规范 YAML、材质独立性 Pearson 相关系数审计 JSON、RTX 4060 Ti 实测性能 JSON、生成提示词归档 |

### 10 项必检交付物速查

1. **V6 vs V7 同机位对比**：`01_V7_Acceptance_Boards/01_v7_vs_v6_comparison.png`
2. **5 套独立石材与古橡木母版（0 砖墙复用）**：`01_V7_Acceptance_Boards/02_v7_independent_material_masters_board.png` + `05_Specs_Audits_and_Telemetry/v7_material_independence_audit.json`
3. **6 组独立材质与圣堂工艺特写**：`01_V7_Acceptance_Boards/03_v7_craft_material_macros.png`（石柱、柱头+渐收藤蔓、主祭坛+古黄铜星象仪、磨损阶梯+飞扶壁讲经台、中空镂空橡木跪凳、2.5m 深窗台苔藓）
4. **体积光 / 局部补光 / 调色独立消融**：`01_V7_Acceptance_Boards/04_v7_lighting_volumetric_grading_ablation.png`
5. **1.5×–2.5× 苔藓与有机藤蔓最终镜头可读性**：`01_V7_Acceptance_Boards/05_v7_moss_and_vines_gameplay_readability.png`
6. **3 档固定镜头角色占比（11.7% / 14.9% / 17.9%）+ HD-2D 渲染方案 A/B/C**：`01_V7_Acceptance_Boards/06_v7_three_camera_ratios_and_hd2d_abc.png`
7. **120 帧实机战斗可读性**（完美格挡 4 向星芒、血祭锻刃炎流、近身连斩、Boss 横扫/重砸）：
   - 关键帧故事板：`01_V7_Acceptance_Boards/07_v7_combat_parry_forge_boss_storyboard.png`
   - 30fps 流畅动图：`01_V7_Acceptance_Boards/07_v7_combat_parry_boss_30fps.webp`
   - 15fps 通用动图：`01_V7_Acceptance_Boards/07_v7_combat_parry_boss_15fps.gif`
8. **角色跨越 4 个光照区一致性测试**：`01_V7_Acceptance_Boards/08_v7_hero_lighting_zone_consistency.png`
9. **全后期关闭完整场景（DOF/雾/Bloom/调色全关）+ Pure Albedo**：`01_V7_Acceptance_Boards/09_v7_no_post_and_pure_albedo.png`
10. **RTX 4060 Ti 实测性能与材质独立性总表**：`01_V7_Acceptance_Boards/10_v7_gpu_performance_telemetry_board.png` + `05_Specs_Audits_and_Telemetry/v7_perf_benchmark.json`

---

## 二、定量审计结果汇总

### 1. 专项材质独立性审计（彻底解决 V6 `corr > 0.9999` 复用墙砖问题）

| 独立 V7 资产 | 用途与物理纹理语言 | 自适应色数 | 与主墙灰度 Pearson 相关系数 |
|---|---|---:|---:|
| `v7_column_limestone` | 复合石柱身（整块石灰岩、斜向凿痕、矿物脉理、无砖缝） | 55 | `+0.0107` |
| `v7_carved_limestone` | 雕刻柱头、拱线、窗棂、浮雕碑（浅灰细腻雕琢石面） | 54 | `+0.0200` |
| `v7_worn_stair_stone` | 圣坛阶梯踏面（横向踩踏磨光与圆角磨损、微积尘） | 56 | `+0.0163` |
| `v7_hero_altar_stone` | 主祭坛专属精琢鸽灰方解石纹石材（`Mat_Hero_Altar_Stone`） | 57 | `+0.0247` |
| `v7_antique_oak` | 中空雕花哥特跪凳、飞扶壁讲经台（深核桃橡木纹理与木节） | 56 | `-0.0001` |

- **全矩阵最大非对角相关系数**：`0.1070`（判定标准 `< 0.35`，**PASS**）。
- **星象仪去玫瑰金偏色**：重调 `v7_armillary_atlas_albedo.png` 与 `hd2d_v7_metal.gdshader` 为古黄铜与橄榄氧化青铜，并收冷局部奥术光源至蓝紫色（见特写 `3C`）。

### 2. 三档固定镜头角色占比实测（1600×900，主角 2.24m / Boss 3.55m）

| 镜头候选 | 机位 `(pos -> tgt, fov)` | 主角屏幕高度 | Boss 屏幕高度 | 评审建议 |
|---|---|---:|---:|---|
| **CAM A（V6 控制基线）** | `(0, 5.10, 35.6) -> (0, 9.25, -6.0), 41.0°` | `105.5 px` (**11.7%**) | `159.0 px` (**17.7%**) | 建筑最宏伟，但近身格挡动作偏小 |
| **CAM B（中景 HD-2D 舞台 — 推荐）** | `(0, 4.45, 30.2) -> (0, 6.95, -3.5), 40.0°` | `134.5 px` (**14.9%**) | `200.6 px` (**22.3%**) | **推荐基准**：兼顾前景柱框景、彩窗地标与清晰格挡判读 |
| **CAM C（动作战斗特写）** | `(0, 3.85, 26.8) -> (0, 5.65, -2.5), 39.5°` | `161.3 px` (**17.9%**) | `238.3 px` (**26.5%**) | 动作冲击最强，但两侧前景跪凳被裁切 |

### 3. RTX 4060 Ti 实测性能（Vulkan Forward+，1600×900，VSync OFF，每模式连续 120 帧）

| 渲染候选方案 | 平均帧时间 | 中位帧时间 | 1% Low 帧时间 | 平均 FPS | 1% Low FPS | Draw Calls | 三角面 | VRAM |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Mode A**（V6 写实 PBR 基线） | `2.88 ms` | `2.76 ms` | `9.60 ms` | **346.5** | 104.1 | 337 | 841,736 | 545.6 MB |
| **Mode B**（纯粹 HD-2D 艺术着色） | `2.12 ms` | `2.12 ms` | `2.16 ms` | **472.5** | **464.3** | 290 | 841,642 | 511.9 MB |
| **Mode C**（HD-2D + 校准光束/调色/55m+远景景深） | `3.16 ms` | `3.14 ms` | `3.32 ms` | **317.3** | **300.6** | 337 | 841,736 | 545.6 MB |

---

## 三、三轨独立验收评估与诚实自省

1. **工程验收 — PASS**
   - `tools/verify_godot.ps1 -Scene "res://scenes/cathedral_v7_sanctuary.tscn"` 无界面导入、着色器编译、GDScript 解析 **0 报错**，核心战斗领域单元测试 **24/24 全通过**；所有旧基线零修改；RTX 4060 Ti 三模式均稳定 >300 FPS。
2. **美术验收 — 候选待人工审定（Candidate Ready for Art Gate）**
   - **亮点**：彻底根治石柱/雕饰/阶梯砖墙复用；中央日眼彩窗 100% 脱离光束冲白且绝对锐利；星象仪回归古黄铜/氧化青铜；中空雕花橡木跪凳替换箱状旧模型；1.5×–2.5× 贴地/窗台苔藓在最终镜头清晰可读；全后期关闭（Item #9）仍保持完整空间与材质说服力。
   - **自省不足**：Mode B/C 的整体暗部雕塑感与 *Octopath Traveler II* 最高商业级微缩舞台相比仍有继续拉大局部明暗焦散的空间；跪凳绒布软垫边缘在微距特写 `3E` 中仍可见轻微横向木档穿插，待下轮精修。
3. **战斗可读性验收 — 候选待人工审定（Candidate Ready for Gameplay Gate）**
   - **亮点**：120 帧真实精灵动画（格挡、血祭锻刃、连斩、翻滚、Boss 扫击/重砸）配 4 向锐利格挡星芒与像素级血刃炎流，不遮挡角色剪影；主角与 Boss 具备脚底贴地接触阴影，跨越 4 个光照区响应自然且无白银铠甲过曝。
   - **自省不足**：当前 `hero_albedo.png` 角色整体仍偏亮银色调，在亮区地板上对比度弱于深黑曜石/暗红主色盔甲；正式接入 `test_chamber.tscn` 时建议将主角战甲暗化并补齐剑气残影与受击顿帧。

---

## 四、待人工拍板项

1. **固定镜头比例拍板**：`CAM A (11.7%)` / **`CAM B (14.9% 推荐)`** / `CAM C (17.9%)`
2. **渲染方案拍板**：`Mode A (写实 PBR)` / `Mode B (纯净 HD-2D)` / **`Mode C (HD-2D + 校准光束/调色)`**
3. **是否批准锁定 V7 规范并启动向正式 `test_chamber.tscn` 的落地整合**
