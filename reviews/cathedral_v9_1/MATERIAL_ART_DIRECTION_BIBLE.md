# Cathedral HD-2D V9.1 — 历史材质美术指导圣经 (`MATERIAL_ART_DIRECTION_BIBLE.md`)

> **审阅基线**：分支 `feat/cathedral-v9-1-architectural-correction`（派生自 `bf053749f8d6128f12116fac0d9fd1c2b5f5f59f`）  
> **核心理念**：真实中世纪哥特式石材地质与施工逻辑为骨，*Octopath Traveler II* 级高清像素艺术为魂，Godot 4.7.2 Forward+ 实时光学为魄。

---

## 1. 区域统一石灰岩采石场体系（Unified Medieval Limestone Quarry Family）

V9 早期竖切被否决的核心材质病因之一，是**各构件彼此割裂的色相与材料逻辑**：墙体偏工业深蓝灰、柱身偏暖黄瓷砖、柱头涂抹金黄漆面、台阶近似崭新米白陶瓷、地板呈现现代暗褐仿古砖。

V9.1 参照巴黎圣母院（Lutetian Limestone）、沙特尔大教堂（Berchères Limestone）、索尔兹伯里大教堂（Chilmark Limestone + Purbeck Marble）及坎特伯雷大教堂（Caen Stone）的真实历史建筑材料谱系，将整座教堂石材统一至**同一区域中世纪石灰岩矿脉家族**，通过**加工精度、承重等级、使用磨损与空间光照**而非孤立染色区分材质层级：

| 材质槽 (`Mat_*`) | 运行时贴图前缀 | 对应真实历史参照 | 校准后平均亮度 (Luma) | 目标色偏 (RGB Bias) | 物理粗糙度区间 | 是否有结构灰缝 | 视觉与空间职责 |
|---|---|---|---:|---|---|---:|---|
| `Mat_Dressed_Limestone` | `v9_1_pier_dressed` | 沙特尔 / 巴黎圣母院精凿承重柱石 | `0.5590` | `(1.015, 0.998, 0.960)` | `0.76 – 0.91` | 否（连续鼓段石材） | 复合束柱核心与四向主附柱；≥80% 安静低频石面，彻底消灭砖格感 |
| `Mat_Carved_Limestone` | `v9_1_carved_stone` | 巴黎圣母院细粒雕刻石灰岩 | `0.6019` | `(1.016, 1.000, 0.960)` | `0.74 – 0.89` | 否（纯单色雕石） | 3D 雕刻柱头、拱券线脚、肋拱与窗棂；**严禁金色涂装**，全靠真实几何与光照塑形 |
| `Mat_Dark_Decorative_Stone` | `v9_1_purbeck_dark` | 索尔兹伯里 Purbeck 贝壳灰岩 | `0.3444` | `(0.985, 1.002, 1.018)` | `0.58 – 0.78` | 否（深色细磨灰岩） | 束柱四斜向纤细附柱、地面日眼纹章深色石框；克制缎哑光泽，非现代抛光黑大理石 |
| `Mat_Ashlar_Limestone` | `v9_1_wall_ashlar` | 巴黎圣母院 / 沙特尔精砌方石墙 | `0.5304` | `(1.012, 1.000, 0.968)` | `0.74 – 0.93` | 是（浅灰细灰缝 `0.44`） | 后殿主墙与上层拱壁；**零蓝色墙漆 Albedo**，冷调暮光完全来自实时光源 |
| `Mat_Weathered_Limestone` | `v9_1_wall_weathered` | 沙特尔下层受潮风化方石 | `0.4515` | `(1.004, 1.000, 0.978)` | `0.78 – 0.95` | 是（风化浅灰缝 `0.52`） | 柱基承重台、下层盲拱护壁与外侧廊墙面；自然承接潮湿旧化与 Gate M3 苔藓 |
| `Mat_Floor_Combat_Flagstone` | `v9_1_floor_nave` | 索尔兹伯里 / 坎特伯雷中厅石板 | `0.4837` | `(1.015, 1.000, 0.962)` | `0.54 – 0.80` | 是（圆角旧缝 `0.55`） | 主战斗区大尺幅错缝石灰岩石板（0.60×0.90m 基准）；中央朝圣通道轻微磨滑，确保骑士与血迹可读 |
| `Mat_Floor_Aisle_Weathered` | `v9_1_floor_aisle` | 坎特伯雷侧廊与墓志石板 | `0.4233` | `(1.000, 1.002, 0.985)` | `0.76 – 0.93` | 是（积灰深缝 `0.62`） | 侧廊、柱基外缘与历史墓志石板区；高粗糙度哑光、低频沉静，与中厅自然分区 |
| `Mat_Fine_Honed_Step_Tread` / `Riser` | `v9_1_steps_worn` | 历史唱诗班磨损重石阶 | `0.5113` | `(1.016, 1.000, 0.960)` | `0.56 – 0.82` | 是（大块宽缝 `0.42`） | 5 级圣坛台基多块拼接磨损石阶；自然桥接地面石板与祭坛细石，消除“崭新米白地砖”违和感 |
| `Mat_Fine_Honed_Altar` | `v9_1_altar_honed` | 细磨包浆礼仪石灰岩 | `0.5712` | `(1.022, 1.000, 0.952)` | `0.58 – 0.79` | 否（细磨整石） | 7 跨三叶草盲拱主祭坛；温润陈旧象牙灰石包浆，非亮白现代大理石 |

> **实景对照展板**：[v1_08_real_stone_vs_v91_pixel_masters.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_08_real_stone_vs_v91_pixel_masters.png)

---

## 2. 固定建筑布局下的两套艺术方向概念锚点（Concept A vs Concept B）

在严格锁定历史 `CAM_B_V7_1_FINAL` 构图与 0.000m 彩窗轮廓的前提下，基于 APIyi `gpt-image-2.6-sunburst` 参考引导工作流生成了两套具实质差异的艺术方向北极星（仅作方向探索与光影目标，不替代引擎实机画面）：

| 方案 | 艺术定位 | 材质与空间特征 | 概念图文件 |
|---|---|---|---|
| **Concept A — Sacred Limestone Monumentality** | 庄严神圣的石灰岩纪念碑感 | 沙特尔式淡暖精凿灰岩主柱、纯单色石雕柱头、大尺幅暖灰石板地面，配合彩窗蓝紫金光学投影与右上高窗暖金光柱 | [v9_1_concept_a_sacred_limestone_monumentality.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/concepts/v9_1_concept_a_sacred_limestone_monumentality.png) |
| **Concept B — Decayed Liturgical Beauty** | 肃穆沧桑的废败礼仪之美 | 索尔兹伯里式深色 Purbeck 附柱与风化淡灰主墙形成强结构张力，冷暮蓝侧廊深度衬托暖金烛火，克制的潮湿苔藓仅附着于阴暗柱基与后殿墙角 | [v9_1_concept_b_decayed_liturgical_beauty.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/concepts/v9_1_concept_b_decayed_liturgical_beauty.png) |

**V9.1 实机引擎整合取向**：以 **Concept B 的空间纵深、Purbeck 附柱材质层次与克制潮湿苔藓逻辑** 为骨架，融合 **Concept A 的温暖石灰岩采石场基调与清澈战斗可读性**，在实机 `Mode D` 中呈现既具历史庄严感、又不以重雾或压黑掩盖材质细节的 HD-2D 画面。

---

## 3. 几何详情 vs 材质详情分工规范（Gate T1）

- **必须由真实 3D Mesh 承担的结构**：
  - 24 边多鼓段圆柱核心 + 4 向 16 边主附柱 + 4 斜向 12 边 Purbeck 附柱 + 柱颈箍环（annulets）
  - 阶梯式水台柱基、八边形基座鼓体、16 叶 3D 雕刻石柱头与柱头顶板（abacus）
  - 2.50m 深四重斜切彩窗门洞、双层侧廊 20 扇石窗花尖拱开口、三段式盲拱护壁、7 跨三叶草主祭坛浮雕
  - 14 组柱基切割石板护圈、6 块历史墓志石板、多块拼接悬挑 5 级圣坛石阶
- **必须由 Albedo / Normal / Roughness / AO 承担的细节**：
  - 像素簇级别的天然石灰岩沉积肌理、细微石匠凿痕、历史圆角边缘与极稀疏风化剥落
  - 严格禁止用 2D 贴图伪造 3D 立体柱头雕花、金色家具纹饰或木质横梁质感

---

## 4. 色彩脚本与四级战斗视觉层级

1. **Level 1（战斗核心）**：128px 不可变骑士精灵（高对比暗钢 + 深绯红披风）、武器血痕附着、完美格挡火花与脚底精准接地阴影。
2. **Level 2（宗教与机制焦点）**：中央可破碎 Boss 血量主彩窗（8.20×17.80m，蓝紫金太阳之眼）、青铜浑天仪、7 跨细磨石灰岩主祭坛与烛台暖池。
3. **Level 3（建筑结构骨架）**：24 边复合束柱、深色 Purbeck 附柱、纯单色石雕柱头、尖拱肋券与侧廊透光窗花。
4. **Level 4（沉静视觉休息面）**：中厅磨损石灰岩石板（哑光 `SPECULAR ≤ 0.085`）、大面平静精砌方石墙体与后殿冷暮蓝纵深空间。
