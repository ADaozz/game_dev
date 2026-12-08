# Cathedral HD-2D Final v4 · 最终技术美术精修与视觉收口验收报告

> **项目**：*The Heretical Sanctuary（异神圣堂）*  
> **正式验收场景**：[cathedral_hd2d_v2.tscn](file:///d:/GameDev/cathedral-demo/godot/scenes/cathedral_hd2d_v2.tscn) / [cathedral_hd2d_v2.gd](file:///d:/GameDev/cathedral-demo/godot/scripts/cathedral_hd2d_v2.gd)  
> **锁定规范**：[pixel_art_spec.yaml](file:///d:/GameDev/cathedral-demo/docs/art/pixel_art_spec.yaml)（`status: locked`, `locked_date: 2026-12-07`）  
> **回滚基线**：Git Tag `v3-visual-baseline`（commit `62063f2`，`godot/assets/textures/cathedral_v2/` 保持原样未覆盖）  
> **硬件与引擎**：Godot `4.7.2-stable` Standard · Vulkan `Forward+` · NVIDIA GeForce RTX 4060 Ti · Blender `4.5.10 LTS`

---

## 1. 本轮视觉收口与终版演进结论

本轮围绕原画基准 [01_scene.png](file:///d:/GameDev/cathedral-demo/design/assets/03/01_scene.png) 与用户两轮定向反馈（**修复浑天仪中央紫色星空球** + **三大核心材质手绘级重制与全场景替换** + **增加室内雾气软化整体生硬感**），完成了从“风格化低模 PBR（V3 基线）”到“精致原生 HD-2D 像素艺术 + 真实三维建筑 + 柔和分层空气透视（Final v4）”的全面闭环：

1. **三类核心材质原生重制并锁定**：全部基于手绘像素母版经由保裂纹 Medoid 降采样 + Efros-Freeman DP 最小代价无缝缝合 + CIELAB 严格索引调色板生成，配独立 `oxidation_mask`（金属氧化掩码）与 `embroidery_mask`（刺绣金丝掩码），9 套核心材质总唯一色数严格控制在 **`80 / 128`（PASS）**。
2. **地砖与石柱二度柔化调优**：针对 Benchmark v4 初版反馈，收敛了 `stone_floor` 过亮的浅色耐磨地砖并柔化了 `column_shaft` 强竖条纹棱线，使前景广场更沉稳统一、让位给主角与彩窗光学投影。
3. **三件英雄圣器 Blender 4.5 精修重导出**：[v4_armillary_sphere.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_armillary_sphere.glb)（祭坛星象浑天仪 + 动态紫罗兰星空水晶球 [hd2d_lab_celestial_orb.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_lab_celestial_orb.gdshader)）、[v4_gilded_capital.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_gilded_capital.glb)（全厅 14 根主柱 16 片曲面莨苕镀金柱头）、[v4_sacred_banner.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_sacred_banner.glb)（4 面褶皱流苏刺绣圣旗），均在斜边/窄环上应用等比物理宽度 V-UV 裁切以消除拉伸。
4. **室内分层熏香雾气与空气软化（消除生硬感）**：
   - 将原过硬的 `adjustment_contrast: 1.09`、`ssao_intensity: 2.15` 与干燥 `volumetric_fog_density: 0.0028` 重构为 **低空/侧廊/拱顶/丁达尔四维分层雾气体系**（`volumetric_fog_density = 0.0044`, `anisotropy = 0.66`, `adjustment_contrast = 1.03`, `ssao_intensity = 1.48`, SOFTLIGHT 柔光微晕）。
   - 室内熏香雾气柔和沉降在地面、祭坛基座、四座烛台背后与双层开放侧廊，同时让三联铅条彩绘玻璃与浑天仪保持宝石般的深邃彩度与清晰度；远景石材引入随距离衰减的微对比柔化（`depth_soften_strength = 0.38`），彻底消除干燥 CG 硬边。

---

## 2. 自动化客观审计结果（Objective Automated Gates）

> **声明**：以下全部为可复现命令与脚本的客观实测数据，与第 3 节人工主观审图结论严格区分；本文不虚构任何未公开商业游戏内部参数。

### 2.1 工程、着色器与导入审计

| 审计项 | 目标标准 | 实测结果 | 结论 |
|---|---|---|---|
| GDScript 严格类型检查 (`--check-only`) | 0 错误 / 0 Variant 推断报错 | `cathedral_hd2d_v2.gd` exit `0` | **PASS** |
| [verify_godot.ps1](file:///d:/GameDev/cathedral-demo/tools/verify_godot.ps1) 无界面导入 + 领域测试 | 全部资产导入 + 24/24 通过 | `passed=24 failed=0`，全部 50 贴图 + 3 GLB 无报错导入 | **PASS** |
| 贴图导入规范（`benchmark_v4/*.png.import`） | `compress/mode=0` 无损 + `mipmaps/generate=true` | `50 / 50` 合规，`0` 项不合规 | **PASS** |
| 禁止全屏像素化后处理审计（全仓 `godot/shaders/`） | 0 份 `SCREEN_UV` 量化滤镜 | `28 / 28` 着色器全部合规（`0` 命中） | **PASS** |
| 锁定过滤策略 | `sharp_bilinear_aniso` (`textureGrad`) | 石材 / 金属 / 布料全量启用，近景像素锐利、远景无闪烁 | **PASS** |

### 2.2 核心材质库量化审计（磁盘实测）

| 资产名称 | 分辨率 | 目标密度 | 唯一 RGB 色数 | 1px 孤立像素率 | 水平接缝 L1 | 垂直接缝 L1 | 特殊通道 / 备注 |
|---|---:|---:|---:|---:|---:|---:|---|
| `stone_wall` | `192×192` | `48 px/m` | `23` | `3.93%` | `0.0268` | `0.0247` | 4×4 m 连续无缝哥特灰紫块石 |
| `stone_floor` | `192×192` | `48 px/m` | `20` | `0.95%` | `0.0100` | `0.0392` | 二度收敛浅砖噪点，承载彩窗光学投影 |
| `stone_trim` | `256×256` | `64 px/m` | `21` | `7.17%` | `0.0333` | N/A（横向饰带） | 哥特尖拱四叶盲花格祭坛与檐口 |
| `column_shaft` | `192×192` | `48 px/m` | `16` | `0.75%` | `0.0235` | `0.0039` | 二度柔化竖棱对比，消除远距摩尔纹 |
| `antique_brass` | `256×256` | `64 px/m` | `24` | `4.75%` | `0.0219` | N/A（横向） | 独立 `oxidation_mask` 铜绿凹槽 |
| `armillary_atlas` | `512×512` | `165 px/m`（英雄级） | `25` | `4.47%` | `0.0277` | N/A（图集） | 13×15 手绘星象刻度与黄道浮雕 |
| `sacred_fabric` | `256×256` | `64 px/m` | `14` | `1.24%` | `0.0200` | `0.0212` | 深紫红提花天鹅绒（柔光丝绒） |
| `sacred_banner` | `132×332` | `60 px/m` | `22` | `6.14%` | N/A（独立片） | N/A（独立片） | 独立 `embroidery_mask`，`0.0%` 暗边光晕 |
| `altar_cloth` | `64×120` | `64 px/m` | `18` | `2.96%` | N/A（独立片） | N/A（独立片） | 祭坛垂幔金丝刺绣，`0.0%` 暗边光晕 |
| **全局汇总** | — | — | **`80 / 128`** | — | — | — | 全部在锁定色板预算内（**PASS**） |

### 2.3 三件英雄 GLB 模型 UV 密度审计

| 模型文件 | 三角面数 | 贴图分辨率 | 面积加权 UV 密度（p10 / 中位数 / 均值 / p90） |
|---|---:|---:|---|
| [v4_armillary_sphere.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_armillary_sphere.glb) | `11,520` | `512×512` | `104.6` / **`165.3`** / `178.2` / `284.5 px/m` |
| [v4_gilded_capital.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_gilded_capital.glb) | `3,830` | `192×192` | `30.1`（中位数） / `30.5`（均值） / `74.9 px/m`（p90） |
| [v4_sacred_banner.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_sacred_banner.glb) | `2,748` | `132×332` | `53.2` / **`59.7`** / `59.2` / `63.9 px/m`（`1.2×` 极均匀分布） |

### 2.4 实时性能与 120 帧动态光流时间稳定性（RTX 4060 Ti · `Forward+`）

完整数据见 [final_metrics.json](file:///d:/GameDev/cathedral-demo/reviews/final_render/final_metrics.json)：

| 指标 | V3 视觉基线 | Benchmark v4（柔雾前） | **Final v4 正式版（柔雾后）** | 变化解读 |
|---|---:|---:|---:|---|
| 分辨率 / 渲染器 | `1600×900` Forward+ | `1600×900` Forward+ | **`1600×900` Forward+** | 严守 `AGENTS.md` 硬性约定 |
| Draw Calls / 对象数 | — | `198` | **`201` / `250`** | 极轻渲染开销 |
| 场景三角面 | — | `252,572` | **`252,620`** | 全实景 92×76×36 m 建筑 + 14 精雕柱头 + 英雄浑天仪 |
| 显存占用（VRAM） | — | `438.7 MB` | **`395.2 MB`** | 较 Lab 实验再省 43.5 MB |
| 主角 900p 屏幕身高 | — | `102.8 px` | **`102.8 px` (`11.4%`)** | 与 `48 px/m` 地面及 `43.2 px/m` 精灵近 1:1 匹配 |
| Farneback 运动补偿闪烁 (`mc_lap_mean`) | — | `20.33%`（sharp）/ `22.36%`（nearmip） | **`13.70%`** | **再降 32.6%**，运镜平移极其丝滑稳定 |
| 异常像素跳变率 (`jump > 4.5%`) | — | `13.30%`（sharp）/ `15.41%`（nearmip） | **`7.28%`** | **近乎腰斩**，远景石纹零噪点爬行 |
| 高频能量抖动 (`hf_energy_jitter`) | `0.979%` | `0.391%` | **`0.269%`** | **较 V3 基线稳健 3.6 倍** |

---

## 3. 人工视觉审图与验收评估（Subjective Art Review）

全部 12 张 `1600×900` 实时截图及 3 张终版对比图板已通过图像读取逐张人工核验：

1. **演进与室内雾气对比板**：[01_final_evolution_and_mist_comparison.png](file:///d:/GameDev/cathedral-demo/reviews/final_render/01_final_evolution_and_mist_comparison.png)（同步归档至 [19_final_v4_evolution_comparison.png](file:///d:/GameDev/cathedral-demo/screenshots/19_final_v4_evolution_comparison.png)）
   - 对比 `Pre-Mist Hard` 与 `Final v4` 的四组中缝分屏特写可见：低空与侧廊的暮紫熏香雾气把柱基、四座烛台、唱诗班后景与主祭坛自然托出空间层次，彻底消除了此前略显干硬的 CG 割裂感；同时中央三联彩绘玻璃依然通透如宝石，斜射丁达尔暖光与漂浮尘埃点亮空气质感。
2. **微距材质与动态主角融合板**：[02_final_macros_and_dynamic_hero.png](file:///d:/GameDev/cathedral-demo/reviews/final_render/02_final_macros_and_dynamic_hero.png)（同步归档至 [18_final_v4_macros_collage.png](file:///d:/GameDev/cathedral-demo/screenshots/18_final_v4_macros_collage.png)）
   - 40 色铅条彩窗碎片拼接工艺清晰；16 叶莨苕金柱头与提花金丝圣旗在近景微距下像素簇组织工整、无暗边光晕；浑天仪黄道刻字清晰、中央深紫星空水晶球繁星闪烁且带熏晶菲涅尔边缘；主角在琥珀暖光与靛紫冷光投射区动态承接环境反弹与软投影，2D/3D 融合自然。
3. **空间广度、侧廊与纯白中性光审计板**：[03_final_spatial_and_neutral_audit.png](file:///d:/GameDev/cathedral-demo/reviews/final_render/03_final_spatial_and_neutral_audit.png)
   - `100%` 实建大空间（`92 × 76 × 36 m`）与 `80%` 主构图余量完整；在关闭全部雾气、辉光、SSIL 与投影的纯白中性光（`04_neutral_white_audit.png`）下，原生像素石材、圣器金属与宗教刺绣布料依然具备独立完整的绘画品质。
4. **4 秒 30fps 连续动态运行视频**：[cathedral_final_v4_120f.mp4](file:///d:/GameDev/cathedral-demo/reviews/final_render/cathedral_final_v4_120f.mp4)（`1280×720`, 120 帧, `13.74 MB`），覆盖摄像机横移推拉、主角横穿彩窗投影光区、烛火摇曳、圣旗常春藤微摆、星空球自转与彩窗外部云影飘动。

---

## 4. 终版交付物清单

| 类别 | 文件路径 | 说明 |
|---|---|---|
| **主美验收截图（1600×900）** | [14_final_v4_hero_1600x900.png](file:///d:/GameDev/cathedral-demo/screenshots/14_final_v4_hero_1600x900.png) | 终版正式主构图（含主角与分层室内雾气） |
| **纯场景主图（1600×900）** | [15_final_v4_scene_only_1600x900.png](file:///d:/GameDev/cathedral-demo/screenshots/15_final_v4_scene_only_1600x900.png) | 无主角纯建筑光影构图 |
| **100% 大空间拱顶图** | [16_final_v4_overscan_vault.png](file:///d:/GameDev/cathedral-demo/screenshots/16_final_v4_overscan_vault.png) | 92×76×36 m 实建空间与 35.6 m 肋架拱顶 |
| **侧廊纵深与雾气图** | [17_final_v4_side_aisle.png](file:///d:/GameDev/cathedral-demo/screenshots/17_final_v4_side_aisle.png) | 双跨开放式哥特侧廊与远景尖塔 |
| **微距与动态染色拼板** | [02_final_macros_and_dynamic_hero.png](file:///d:/GameDev/cathedral-demo/reviews/final_render/02_final_macros_and_dynamic_hero.png) | 6 视角材质微距 + 主角暖/冷双光区实测 |
| **演进与柔雾分屏对比板** | [01_final_evolution_and_mist_comparison.png](file:///d:/GameDev/cathedral-demo/reviews/final_render/01_final_evolution_and_mist_comparison.png) | REF 03/01 vs V3 基线 vs 柔雾前 vs Final v4 + 4 组分屏 |
| **空间与纯白光审计板** | [03_final_spatial_and_neutral_audit.png](file:///d:/GameDev/cathedral-demo/reviews/final_render/03_final_spatial_and_neutral_audit.png) | 纯场景 + 拱顶 + 侧廊 + 纯白中性光审计 |
| **连续运行动态视频** | [cathedral_final_v4_120f.mp4](file:///d:/GameDev/cathedral-demo/reviews/final_render/cathedral_final_v4_120f.mp4) | 1280×720 @ 30fps, 120 帧实时实录 |
| **12 视角全量单图** | `reviews/final_render/shots/01..12_*.png` | 完整 12 视角 `1600×900` 无损 PNG |
| **量化指标 JSON** | [final_metrics.json](file:///d:/GameDev/cathedral-demo/reviews/final_render/final_metrics.json) | GPU 性能、光流稳定性、色板与着色器全量数据 |
| **锁定美术生产规范** | [pixel_art_spec.yaml](file:///d:/GameDev/cathedral-demo/docs/art/pixel_art_spec.yaml) | 可复用于后续所有关卡与资产的生产约束 |
