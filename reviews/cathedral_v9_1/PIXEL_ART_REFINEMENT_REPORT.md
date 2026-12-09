# Cathedral HD-2D V9.1 — 原生像素艺术精修、密度实验与结构化 PBR 报告 (`PIXEL_ART_REFINEMENT_REPORT.md`)

> **管线脚本**：[process_v9_1_materials.py](file:///D:/GameDev/game_dev/tools/v9_1/process_v9_1_materials.py)  
> **定量数据**：[pixel_refinement_metrics.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/pixel_refinement_metrics.json)  
> **视觉审阅展板**：[phase08_pixel_refinement_and_pbr_audit.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/phase08_pixel_refinement_and_pbr_audit.png) | [v1_10_texel_density_32_48_64_96.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_10_texel_density_32_48_64_96.png)

---

## 1. 五类资产严格溯源分离（杜绝机械缩放冒充艺术精修）

V9.1 严格落实五类材质资产物理目录与 SHA-256 哈希隔离：

| 资产类别 | 存储目录 | 定义与用途 |
|---|---|---|
| **Class 1 — 未经修改的原始 APIyi 母版** | `assets/environment/cathedral_v9_1/raw_masters/` | APIyi `gpt-image-2.6-sunburst` 返回的 `1024×1024` 原始 PNG，零后处理永久归档 |
| **Class 2 — 原生像素网格恢复源** | `assets/environment/cathedral_v9_1/native_recovered/` | 经基频去谐波梯度自相关检测（`detect_native_grid_pitch`）提取像素格心生成的原生网格图 |
| **Class 3 — 机械密度变体（32/48/64/96 px/m）** | `assets/environment/cathedral_v9_1/resampled_densities/` & `game/assets/textures/cathedral_v9_1/*_{32,48,64,96}pxm.png` | 用于 Godot RTX 4060 Ti 实机跨密度对照测试，明确标注为机械重采样变体 |
| **Class 4 — 独立艺术候选母版** | `raw_masters/*_{a,b}_*_raw.png` | 5 类核心石材每类独立生成 A/B 两版（如 `wall_a` vs `wall_b`、`floor_a` vs `floor_b`），绝非同一张图缩放复用 |
| **Class 5 — 有明确艺术意图的像素级精修源** | `assets/environment/cathedral_v9_1/refined_native/` & `game/assets/textures/cathedral_v9_1/*_albedo.png` | 仅执行三项具明确美术目的的像素级精修并记录前后定量差异（绝不含糊宣称“精修”） |

---

## 2. 基频去谐波原生网格检测与诚实置信度审计

初版脚本曾在未去谐波时将 `p=4`（256×256）误检为二倍谐波 `p=8`（128×128）。引入基频优先去谐波判据后，对 10 份原始母版执行诚实状态分类——凡 AI 采用柔边缘表现力色块而非严格机械网格者（`boundary_ratio < 1.12`），**显式标注 `soft_authored_clusters_working_grid_4px` 而不伪造高置信度**：

| 资产 ID | 游戏贴图前缀 | 检测步距 (px) | 边界梯度比 | 置信度 | 网格恢复状态 | 恢复尺寸 | 清理孤立噪点 (px) | 亮度校准 (前 → 后) | 四方无缝接缝误差 (前 → 后) |
|---|---|---:|---:|---:|---|---|---:|---|---|
| `v9_1_col_shaft_b_weathered_shaft` | `v9_1_pier_dressed` | `5` | `1.131` | `0.155` | `fundamental_grid_recovered` | `204×205` | `66` | `0.5710 → 0.5590` | `3.74 → 0.00` |
| `v9_1_col_shaft_a_dressed_limestone` *(淘汰归档)* | `v9_1_pier_cand_a_archived` | `4` | `1.216` | `0.287` | `fundamental_grid_recovered` | `256×256` | `726` | `0.5691 → 0.5725` | `4.50 → 0.00` |
| `v9_1_floor_a_nave_worn_flagstones` | `v9_1_floor_nave` | `8` | `1.230` | `0.308` | `fundamental_grid_recovered` | `128×128` | `706` | `0.5348 → 0.4837` | `20.70 → 0.00` |
| `v9_1_floor_b_aisle_weathered_flags` | `v9_1_floor_aisle` | `4` | `1.055` | `0.038` | `soft_authored_clusters_working_grid_4px` | `256×256` | `2106` | `0.4597 → 0.4233` | `8.20 → 0.00` |
| `v9_1_wall_a_dressed_ashlar` | `v9_1_wall_ashlar` | `4` | `1.042` | `0.018` | `soft_authored_clusters_working_grid_4px` | `255×256` | `1711` | `0.5997 → 0.5304` | `7.45 → 0.00` |
| `v9_1_wall_b_weathered_ashlar` | `v9_1_wall_weathered` | `8` | `1.127` | `0.149` | `fundamental_grid_recovered` | `128×127` | `247` | `0.4584 → 0.4515` | `7.19 → 0.00` |
| `v9_1_carved_a_monochrome_sculpture_stone` | `v9_1_carved_stone` | `4` | `1.101` | `0.109` | `soft_authored_clusters_working_grid_4px` | `256×256` | `6` | `0.6249 → 0.6019` | `2.77 → 0.00` |
| `v9_1_carved_b_weathered_plinth_purbeck` | `v9_1_purbeck_dark` | `4` | `1.559` | **`0.813`** | `fundamental_grid_recovered` | `256×256` | `10` | `0.2910 → 0.3444` | `2.48 → 0.00` |
| `v9_1_altar_a_fine_honed_aged_limestone` | `v9_1_altar_honed` | `8` | `1.131` | `0.155` | `fundamental_grid_recovered` | `128×128` | `0` | `0.5628 → 0.5712` | `2.29 → 0.00` |
| `v9_1_steps_b_worn_choir_limestone` | `v9_1_steps_worn` | `4` | `1.039` | `0.014` | `soft_authored_clusters_working_grid_4px` | `256×256` | `435` | `0.5305 → 0.5113` | `4.51 → 0.00` |

### Class 5 像素精修三项具体操作
1. **孤立单像素杂点清理**：仅替换 8 邻域中 ≥6 邻居色彩高度一致、而中心单像素突兀偏离的孤立杂点，完整保留刻意绘制的 1–2px 凿痕与石缝转折。
2. **区域石灰岩矿脉色温和亮度对齐**：以 `v9_1_pier_dressed` 为地质基准，按各构件角色（墙体/柱身/地板/祭坛）温和牵引 45% 通道色偏，保留天然矿斑变化同时根除“冷蓝墙+暖黄柱+白瓷阶”的拼盘感。
3. **四方周期性边界无缝咬合**：仅在最外圈 7% 边缘带执行周期性对称衔接，将所有 10 张材质的平铺边界色差从最高 `20.70` 降至 `0.00`，避免大墙面与柱身出现任何接缝硬边。

---

## 3. 物理结构化 PBR 合成（严禁反转 Albedo 亮度冒充 Height Map）

本轮对 V9 早期简单将颜色深浅当作凹凸的做法进行根本重构：

- **有真实砌缝材质（`floor_nave` / `floor_aisle` / `wall_ashlar` / `wall_weathered` / `steps_worn`）**：
  1. 先沿潜在水平/垂直缝隙方向执行各向异性周期平滑，消除石面内部细小斑点；
  2. 通过方向形态学闭运算黑帽（`np_grey_closing_rect_wrap`）仅提取**连续的水平砌层灰缝与垂直石板接缝**；
  3. 块体内部强制保持共面平整，仅在真实灰缝处形成受控浅凹与柔和历史圆角（arris bevel），彻底杜绝深色石板被错误压成凹坑、或每块石砖鼓成“枕头面包”的假凹凸；
  4. 由结构化高度图经周期性 Sobel 生成 OpenGL `+Y` 切线空间法线、缝隙腔体 AO 及按磨损分区标定的 Roughness（中心踩踏微滑、缝隙干燥粗糙）。
- **连续整石材质（`pier_dressed` / `carved_stone` / `purbeck_dark` / `altar_honed`）**：
  - 显式置 `joint_mask = 0`，Height/Normal 仅保留极克制的细微凿痕与沉积微起伏，确保柱身与 3D 雕刻柱头绝不产生伪砖格凹凸。

> **视觉实证**：在 [phase08_pixel_refinement_and_pbr_audit.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/phase08_pixel_refinement_and_pbr_audit.png) 第 4–6 列中可直观看到：所有砌筑石面内部平坦如真实凿平灰岩，仅直线砌缝与板缝呈现清晰法线刻痕；柱身与雕石法线平滑沉静。

---

## 4. 实机 GPU 纹素密度对比结论（32 / 48 / 64 / 96 px/m）

基于 RTX 4060 Ti `1600×900` 实机 Mode C 截图与 3× `NEAREST` 局部放大对照（[v1_10_texel_density_32_48_64_96.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_10_texel_density_32_48_64_96.png)）：

| 密度档位 | 4m 贴图尺寸 | 实机 `CAM_B` 与 3× 放大观察结论 |
|---|---:|---|
| **32 px/m** | `128 px` | 前景石板与侧廊束柱像素颗粒略显粗重，较 128px 精绘骑士略偏“复古低模感”，细节表现偏弱 |
| **48 px/m** | `192 px` | 像素集群清晰，与骑士兼容性良好；在近景柱基与斜视石板处颗粒稍大于理想细度 |
| **64 px/m / 原生精修（推荐基准）** | `256 px` | **最佳平衡点**：在 `CAM_B` 实机视角下兼具明确的手绘像素集群语言、历史石灰岩砌缝可读性与与 128px 骑士高度一致的像素精度；动态移镜闪烁 CV 仅 `0.345%` |
| **96 px/m** | `384 px` | 远景后殿与斜视石板处像素集群开始趋细、接近高清写实贴图观感，削弱 HD-2D 像素艺术辨识度 |

> 本结论仅作为人工验收建议选项，最终密度锁定等待人工美术确认。
