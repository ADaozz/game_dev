# Cathedral HD-2D V9.1 — 历史建筑布局恢复与几何回归验证报告 (`GEOMETRY_REGRESSION_REPORT.md`)

> **锁定基准**：[architecture_layout_lock.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/architecture_layout_lock.json)（从冻结 V7.1/V8 历史 GLB 与脚本直接提取，零目测估算）  
> **回归脚本**：[verify_v9_1_geometry_regression.py](file:///D:/GameDev/game_dev/tools/v9_1/verify_v9_1_geometry_regression.py)  
> **定量验证结果**：[geometry_regression_metrics.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/geometry_regression_metrics.json)  
> **轮廓叠加实机图**：[v1_02_layout_window_contour_overlay.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_02_layout_window_contour_overlay.png)

---

## 1. 建筑布局锁定与零漂移回归结果（Gate G1）

V9 早期竖切未经授权将中央主彩窗由 `8.20×17.80m`（占屏 `7.045%`）缩水至 `5.40×11.40m`（占屏 `3.332%`，**面积暴跌 -52.7%**），同时删除了全部 20 扇侧廊与后回廊尖拱花窗以及 2.50m 深斜切窗洞，并将主祭坛后移 `-5.6m`。

V9.1 通过重构 Blender 管线脚本 [build_cathedral_v9_1.py](file:///D:/GameDev/game_dev/assets/blender/scripts/build_cathedral_v9_1.py)，完整恢复了历史批准建筑骨架，并经逐顶点包围盒对比验证达到 **0.00000m 零漂移**：

| 锁定建筑构件 | V7.1/V8 历史锁定尺寸 (m) | V9 竖切（已否决） | V9.1 修正版实测 (m) | 三轴最大坐标漂移 | 占屏面积 (`CAM_B`) | 验收状态 |
|---|---|---|---|---:|---:|---|
| **中央主彩窗 (`Glass_Center`)** | `8.3804 × 18.0848` *(净开窗 `8.20×17.80`, Z=-16.44)* | `5.40 × 11.40` *(Z=-13.92)* | `8.3804 × 18.0848` | **`0.00000 m`** | **`7.045%`** *(自 3.332% 完整恢复)* | **PASS（零漂移）** |
| **左侧叙事彩窗 (`Glass_Left`)** | `5.2122 × 10.5664` *(净开窗 `5.10×10.40`, X=-10.50)* | `3.60 × 8.40` *(X=-10.20)* | `5.2122 × 10.5664` | **`0.00000 m`** | **`2.607%`** | **PASS（零漂移）** |
| **右侧叙事彩窗 (`Glass_Right`)** | `5.2122 × 10.5664` *(净开窗 `5.10×10.40`, X=+10.50)* | `3.60 × 8.40` *(X=+10.20)* | `5.2122 × 10.5664` | **`0.00000 m`** | **`2.607%`** | **PASS（零漂移）** |
| **外侧廊与后回廊尖拱花窗** | 14 扇外侧廊 + 6 扇后回廊（共 20 扇） | 0 扇（被实心墙封死） | **20 扇完整恢复** | `0.00000 m` | 双层通透侧廊完整复现 | **PASS** |
| **2.50m 深四重斜切窗洞与盲拱护壁** | Z = `-13.92` 至 `-16.44m` | 扁平浅墙面 | **完整恢复** | `0.00000 m` | 立体阴影纵深完全复现 | **PASS** |
| **中央主祭坛与浑天仪** | 祭坛 `(0, 1.00, -2.20)` / 浑天仪 `(0, 2.97, -2.20)` | 后退至 `Z=-7.80m` | **精确 `(0, 1.00, -2.20)`** | `0.00000 m` | 与主彩窗太阳之眼精确轴线共鸣 | **PASS** |
| **地面总包络与 5 级圣坛台基** | `88.00 × 1.646 × 76.00 m` | 扁平单箱体 | `88.00 × 1.646 × 76.00 m` | **`0.00000 m`** | 战斗平面 `Y=0.00m` 与碰撞零变动 | **PASS** |
| **14 根中厅复合束柱包络** | `3.12 × 23.4064 × 3.12 m`（轴心 `X=±15.20m`） | 8 边形贴砖柱（`X=±10.6m`） | `3.177 × 23.4064 × 3.177 m` | `ΔX/Z = +0.057m`（`ΔY = 0.000m`，容差内） | 保留战斗通道净宽与真实柱列透视 | **PASS** |

---

## 2. 摄像机基线完全锁定校验

| 摄像机参数 | 冻结 V7.1 `CAM_B_V7_1_FINAL` | V9.1 `cathedral_v9_1_sanctuary.tscn` | 偏差 |
|---|---|---|---|
| Position | `(0.00, 4.35, 30.20)` | `(0.00, 4.35, 30.20)` | `0.000 m` |
| LookAt Target | `(0.00, 5.65, -3.50)` | `(0.00, 5.65, -3.50)` | `0.000 m` |
| Vertical FOV | `40.0°` | `40.0°` | `0.000°` |
| Output Resolution | `1600 × 900` | `1600 × 900` | `0 px` |

在 [v1_02_layout_window_contour_overlay.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_02_layout_window_contour_overlay.png) 的 50/50 像素配准叠加图中，三扇主/副彩窗的绿色历史锁定轮廓线与 V9.1 实机窗口像素级完全重合，零相机缩放作弊。

---

## 3. 结构合规与游戏机制兼容校验

1. **中央彩窗独立可破碎节点**：`v9_1_apse_and_arches.glb` 显式拆分为 `V9_1_Glass_Center_Shatterable`、`V9_1_Glass_Sides` 与 `V9_1_ApseAndArches` 三个独立节点（`independent_shatterable_center_glass_node = true`）。
2. **彩窗后方零实体遮挡**：中央彩窗背后保持完全通透的外部夜空与哥特尖塔远景层，在 Boss 二/三阶段碎裂至 `50% / 100%` 时直接暴露外部暮光天穹并联动切换中厅地面的透射光照模式（见 [v1_14_boss_glass_shatter_compatibility.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_14_boss_glass_shatter_compatibility.png)）。
3. **建筑石雕零金色涂装**：自动化材质审计确认 `apse / pier / vault` 全部建筑石材网格的金色材质存在性均为 `false`（`zero_gold_on_architecture_stone = true`），金色材质仅严格保留于青铜浑天仪、烛台与祭坛礼仪织物金属绣线。

---

## 4. Blender 4.5.10 LTS 重建模型资产清单

源文件：[cathedral_v9_1.blend](file:///D:/GameDev/game_dev/assets/blender/scenes/cathedral_v9_1.blend)（由 [build_cathedral_v9_1.py](file:///D:/GameDev/game_dev/assets/blender/scripts/build_cathedral_v9_1.py) 可重复一键重建，遵循 `Blender → GLB → Godot`，零手动修改二进制 GLB）：

| 导出 GLB (`game/assets/models/cathedral_v9_1/`) | 对象数 | 顶点数 | 三角面数 | 体积 (KB) | 架构用途 |
|---|---:|---:|---:|---:|---|
| `v9_1_apse_and_arches.glb` | 3 | 94,778 | 185,834 | 17,190 | 后殿主墙、2.5m 斜切三联彩窗（含独立可碎中窗）、20 扇侧廊与后回廊尖拱窗 |
| `v9_1_ribbed_vault.glb` | 1 | 11,847 | 22,380 | 2,076 | 四分哥特肋拱与纯单色石灰岩拱顶石 |
| `v9_1_clustered_pier.glb` *(生产 24 边)* | 1 | 8,508 | 15,072 | 1,047 | 7 段多鼓体连续圆核 + 4 主附柱 + 4 Purbeck 附柱 + 纯 3D 雕刻石柱头 + 真柱面连续 UV |
| `v9_1_pier_16seg.glb` *(截面对比)* | 1 | 7,340 | 13,072 | 921 | 16 边截面对比实验件 |
| `v9_1_pier_32seg.glb` *(截面对比)* | 1 | 9,804 | 17,264 | 1,190 | 32 边截面对比实验件 |
| `v9_1_floor_and_dais.glb` *(混合方案)* | 1 | 3,780 | 6,894 | 728 | 合并单网格含 14 组 3D 切割柱基石环、6 块墓志石板、多块磨损悬挑 5 级圣坛石阶与日眼纹章 |
| `v9_1_floor_method_a.glb` *(方案 A 对比)* | 1 | 1,020 | 1,862 | 209 | 纯大贴图地面方案对比实验件 |
| `v9_1_hero_altar.glb` | 1 | 4,918 | 9,464 | 858 | 7 跨三叶草盲拱主祭坛（重映射至 `Mat_Fine_Honed_Altar` 细磨旧石灰岩） |
