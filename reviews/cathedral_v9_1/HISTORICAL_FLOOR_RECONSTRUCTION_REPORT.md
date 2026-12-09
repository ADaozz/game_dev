# Cathedral HD-2D V9.1 — 历史哥特教堂石板地面与圣坛台阶重建报告（Gate F1）

**文档路径**：`reviews/cathedral_v9_1/HISTORICAL_FLOOR_RECONSTRUCTION_REPORT.md`  
**生产模型**：[v9_1_floor_and_dais.glb](file:///D:/GameDev/game_dev/game/assets/models/cathedral_v9_1/v9_1_floor_and_dais.glb)（同步导出方案 A 对比模型 [v9_1_floor_method_a.glb](file:///D:/GameDev/game_dev/game/assets/models/cathedral_v9_1/v9_1_floor_method_a.glb)）

---

## 1. 材料方向纠偏：回归百年风化中世纪石灰岩石板

放弃 V9 中无历史依据的暗褐仿古地砖与亮白米色瓷砖台阶，依据沙特尔、索尔兹伯里与坎特伯雷大教堂实拍证据（`05_floor_flagstones_01 / 03 / 08 / 10`、`06_arches_ribs_tracery_06`），重建为**Weathered Medieval Limestone Flagstones（百年磨损天然石灰岩石板铺装）**：
- **战斗主区（`Mat_Floor_Combat_Flagstone`）**：大尺幅错缝矩形天然石灰岩石板（中性灰褐/灰青，偶见冷灰历史替换石），百年朝圣行走磨出柔和圆棱与低频平静表面，**既具备可信历史厚重感，又绝不抢夺 128px 骑士脚步、武器轨迹与格挡火花的可读性**。
- **侧廊与柱基边缘（`Mat_Floor_Aisle_Weathered`）**：积灰、受潮、粗糙度更高（`0.78–0.94`），与中央踩磨区形成真实物理磨损分区。
- **仪式区域与 8.8m 太阳之眼纹章（`Mat_Floor_Ceremonial` / `Mat_Floor_Medallion`）**：恢复历史 8.8m 嵌平雕刻石纹章，并降低高对比眩光。
- **5 级历史圣坛台阶（`Mat_Fine_Honed_Step_Tread` / `Mat_Fine_Honed_Step_Riser`）**：同一地质家族的**古旧精磨石灰岩**（彻底抛弃 V9 崭新米白色厨房瓷砖感！），含柔和踏面磨损与微暗阴影踢面。

---

## 2. 方案 A vs 混合生产方案（方案 B / Hybrid）工程对比

| 维度 | 方案 A（`v9_1_floor_method_a.glb`） | **混合生产方案（`v9_1_floor_and_dais.glb`，选用）** |
|---|---|---|
| 顶点数 / 三角面数 | 1,020 verts / 1,862 tris（209 KB） | **3,780 verts / 6,894 tris（728 KB）** |
| 网格合并与 Draw Call | 单网格 8 材质槽 | **单网格 8 材质槽（零新增 Draw Call！）** |
| 物理碰撞体与玩法判定 | 零变化（严格保留 `Y=0.0` 战斗面与 5 级台阶标高） | **零变化**（绝不为每块石板建独立碰撞体；微倒角与 `±3mm` 历史沉降严格在视觉层） |
| 柱基交接真实度 | 地板直接穿插柱基八角边 | **14 根中殿立柱全部内置真实 3D 精切石灰岩柱基围边石板环** |
| 历史仪式铺装层次 | 仅靠贴图分区 | **侧廊边内置 6 处坎特伯雷风格嵌平墓志石板（Ledger Slabs）与深色石灰岩嵌边条** |
| 圣坛台阶真实度 | 5 条整根通长长方体 | **按中世纪真实石块跨度（`1.65–2.35m`）切分拼装独立微倒角悬挑踏步块 + 中央行走微凹磨损** |
| 防短周期纹理重复 | 大尺度 `4.8m / 5.2m` UV 周期 | **`4.8m / 5.2m` 宏观 UV 周期 + Shader 世界空间石板色温/风化调制 + 3D 构造打破规律性** |

---

## 3. 石板铺装尺度候选验证设计（`0.45×0.65` / `0.60×0.90` / `0.80×1.20m`）

- 资产基础铺装图在 `4.8m × 4.8m` 宏观块内包含约 `6 × 5` 至 `8 × 6` 错缝大型矩形石灰岩石板（默认等效约 **`0.60m × 0.90m`**）；
- Godot V9.1 场景支持运行期无缝切换 `uv_scale` 对比三组物理石板尺度：
  1. **`0.45m × 0.65m`**（`uv_scale = 1.33`）
  2. **`0.60m × 0.90m`**（`uv_scale = 1.00`，默认基线候选，最匹配 2.24m 骑士步幅与宏伟教堂尺度）
  3. **`0.80m × 1.20m`**（`uv_scale = 0.75`）
- 最终尺度将在 Phase 12 真实 GPU 截图中结合 128px 骑士站立实机对比敲定。
