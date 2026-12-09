# Cathedral HD-2D V9.1 — 哥特式复合束柱彻底重建报告（Gate P1 / T1）

**文档路径**：`reviews/cathedral_v9_1/GOTHIC_PIER_RECONSTRUCTION_REPORT.md`  
**Blender 源文件**：[build_cathedral_v9_1.py](file:///D:/GameDev/game_dev/assets/blender/scripts/build_cathedral_v9_1.py) → [cathedral_v9_1.blend](file:///D:/GameDev/game_dev/assets/blender/scenes/cathedral_v9_1.blend)  
**生产模型**：[v9_1_clustered_pier.glb](file:///D:/GameDev/game_dev/game/assets/models/cathedral_v9_1/v9_1_clustered_pier.glb)（同步导出 `16seg / 24seg / 32seg` 对比件）

---

## 1. 彻底根治 V9“酒店瓷砖柱”的四重工程纠偏

| 缺陷根源（V9） | V9.1 重建方案 | 历史建筑依据 |
|---|---|---|
| **8 边低模棱柱**，轮廓生硬 | **24 段光滑圆柱核心 + 4 根 16 段主附属细柱 + 4 根 12 段对角深色天然石灰岩细柱**，保持在 V7.1 精确包络内（高 `23.406m`，包络差 `≤ 0.057m`，零碰撞偏移） | 沙特尔大教堂 *pilier cantonné* 复合束柱 + 索尔兹伯里大教堂 Purbeck 深色石灰岩附柱结构对话 |
| **`apply_box_world_uv`** 导致 45° 转角截断、拉伸与块状拼缝 | 全面改用**真圆柱周向连续 UV 展开（`add_cylindrical_stone_drum`）**：显式保留 `k=0..segs` 独立接缝顶点，`u = (θ/2π)·C/4.0 + drum_phase`，`v = z/4.0`，零折返拉伸、每段石鼓加独立水平相位偏移杜绝竖向重复 | 真实整石鼓段沿圆柱周向连续加工，不存在平面直角贴图接缝 |
| **矩形小砖墙贴图**包覆圆柱形成密集横竖暗线 | 柱身由 **7 段中世纪大型整石鼓（每段高 ~2.20m）**堆叠，仅在真实鼓段水平交界处做 `1.8–2.0cm` 真实微倒角水平缝；搭配专门重绘的 **80% 安静大面精凿整石石灰岩材质**（零竖向砖缝！） | 巴黎圣母院与沙特尔大教堂承重柱整鼓砌筑（`02_column_shafts_01`、`02_column_shafts_04`） |
| **倒圆台贴镀金家具雕花 Trim Sheet** | **100% 纯石灰岩 3D 雕刻双层哥特卷叶柱头**（16 片立体深浮雕 acanthus/crocket 石叶 + 石雕颈环 + 3 阶八角顶板 + 连续起拱块），**零镀金材料**（`zero_gold_stone=True` 已自动化校验通过） | 巴黎圣母院与沙特尔大教堂纯石灰岩立体柱头（`03_capitals_bases_06`、`03_capitals_bases_02`） |

---

## 2. 柱身截面分段数对比实验（16 / 24 / 32 段）

在 Blender 4.5.10 LTS 中导出三组完整复合束柱进行几何轮廓与性能权衡：

| 候选分段模型 | 核心段数 | 主/副附柱段数 | 顶点数 | 三角面数（单柱） | 14 根中殿立柱总面数 | GLB 体积 | 工程评审结论 |
|---|---:|---:|---:|---:|---:|---:|---|
| `v9_1_pier_16seg.glb` | 16 | 12 / 10 | 7,340 | 13,072 | 183,008 | 921 KB | 近景特写可见轻微圆周折棱 |
| **`v9_1_clustered_pier.glb`（选用）** | **24** | **16 / 12** | **8,508** | **15,072** | **211,008** | **1,047 KB** | **最佳平衡**：近景与 `CAM_B` 剪影圆润如真实整石雕凿，仅比 16 段增加 15% 面数，RTX 4060 Ti 负载微不足道 |
| `v9_1_pier_32seg.glb` | 32 | 20 / 16 | 9,804 | 17,264 | 241,696 | 1,190 KB | 与 24 段在 `CAM_B` 及特写下视觉收益趋零，无必要增加顶点开销 |

---

## 3. 材质槽结构分解（4 个独立材质槽）

1. `Mat_Dressed_Limestone`：圆柱核心大石鼓与 4 根主方向附属细柱（连续平静精凿石灰岩，Roughness `0.76–0.91`）。
2. `Mat_Dark_Decorative_Stone`：4 根对角纤细附属柱（索尔兹伯里 Purbeck 含化石深灰青石灰岩，半哑光 Roughness `0.58–0.78`；运行时支持对比纯浅色同质石灰岩）。
3. `Mat_Carved_Limestone`：双层 3D 雕刻卷叶柱头、颈环、3 阶顶板、起拱块、阿提卡圆环柱础与盲拱浮雕（纯石本色，零镀金）。
4. `Mat_Weathered_Limestone`：底部八角水滴斜坡承重柱基（受潮深沉风化面，Roughness `0.80–0.96`）。

> 同步升级：后殿附壁复合柱、窗洞三联窗柱与双侧廊中柱也已全部移除镀金小件并升级为连续圆柱 UV，确保全教堂所有柱体语言 100% 统一。
