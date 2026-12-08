# Pixel Material Lab 实验报告（Phase 1 · 规范验证与人工拍板）

> **状态**：`PHASE_1_COMPLETE · AWAITING_USER_CONFIRMATION`  
> **正式 V3 资产状态**：**完全未改动**（冻结基线 tag：`v3-visual-baseline` / commit `62063f2`；`godot/assets/textures/cathedral_v2/`、`godot/scenes/cathedral_hd2d_v2.tscn`、`godot/scripts/cathedral_hd2d_v2.gd` 与 `godot/assets/models/cathedral_v3/` 均保持只读，全部实机镜头对比均在 `pixel_material_lab.tscn` 内存中临时替换材质完成）。  
> **硬件与渲染环境**：NVIDIA GeForce RTX 4060 Ti 8 GB VRAM · Godot `4.7.2-stable` Standard · `Forward+` (Vulkan `1.4.357`) · `1600×900` · ACES (`exposure=1.04`, Unlit 模式严格切换为 `TONE_MAPPER_LINEAR` `1.0` 且关闭全部光照/雾/SSAO/SSIL/Bloom/DoF)。

---

## 1. 公开参考资料核查说明

针对 Square Enix 公开演讲 *"The Fusion of Nostalgia and Novelty in the Development of Octopath Traveler"*（Unreal Fest Europe 2019，Masashi Takahashi / Mika Iizuka / Keisuke Miyauchi）及 *Octopath Traveler II* 开发者访谈，已确认的公开原则包括：
- 通过 3D 建筑几何体 + 原生像素贴图 + 现代动态点光源、实时阴影、景深（微缩模型感/diorama effect）融合 2D 像素角色；
- 保持 3D 场景与 2D 角色之间的**像素密度匹配**，并通过谨慎的纹理过滤与 mipmap 抑制运动闪烁；
- **重要声明**：Square Enix 未公开过内部精确的 `px/m` 数值或调色板色数硬指标。因此 [pixel_art_spec.yaml](file:///d:/GameDev/cathedral-demo/docs/art/pixel_art_spec.yaml) 当前仍标记为 `status: experimental`，下方推荐参数全部基于本项目 **92 × 76 × 36 m** 教堂实测镜头与 `Pixel Material Lab` 渲染结果推导。

### 本项目实机镜头光学 Nyquist 基准（`1600×900`, `FOV=41.0°`, 机位 `(0, 5.10, 35.6)` → `(0, 9.25, -6.0)`）

| 景深平面 | 世界 Z 坐标 | 距镜头距离 | 屏幕物理像素密度 | 与 `96 px` 主角（`43.2 px/m`）比值 |
|---|---:|---:|---:|---:|
| 主角战斗区（前景广场） | `+8.8 m` | `26.8 m` | **~44.9 px/m** | `1.04×` |
| 祭坛与星盘（中景焦点） | `-2.2 m` | `37.8 m` | **~31.8 px/m** | `0.74×` |
| 后殿三联彩窗墙（远景） | `-14.2 m` | `49.8 m` | **~24.2 px/m** | `0.56×` |

> **关键光学结论**：在玩家核心战斗区（`Z = +8.8 m`），屏幕原生分辨率恰好落在 **`~45 px/m`**；而现有 V3 石材为 **`96 px/m`（超采样 2.1× 且为主角的 2.22×）**，导致像素块被压缩为连续 PBR 灰噪。

---

## 2. 冻结 V3 基线自动化审计根因（[audit_v3_baseline.json](file:///d:/GameDev/cathedral-demo/reviews/baseline_v3/audit_v3_baseline.json)）

1. **`5.1×` 的跨资产 UV 纹素密度失衡**：
   - `Mat_Wall_Ashlar` / `Mat_Floor_Stone` / `Mat_Pier_Stone` = **`90.8–96.0 px/m`**（远高于 `43.2 px/m` 主角）；
   - `Mat_Glass_Center` 反而只有 **`36.3 px/m`**（`320×624` 铺在 `8.2×17.8 m` 主窗上，比旁边石墙还糊）；
   - `Mat_Antique_Gold` 在柱头/祭坛为 `43.5–47.5 px/m`（`tile=4.0m`），在 `v3_prop_armillary.glb` 暴涨至 **`127.6 px/m`**（`tile=1.4m`），在 `v3_prop_candelabra.glb` 与 `v3_prop_banner.glb` 挂杆暴涨至 **`178.9–184.5 px/m`**（`tile=1.0m`）。
   - *注*：Lab 内已通过 `uv_scale` 补偿道具密度以做公平对比；**Phase 2 需回到 Blender 脚本统一修正道具 `.glb` 的真实 UV 缩放**。
2. **调色板色数失控（连续浮点污染）**：
   - 非彩窗全局唯一 RGB 高达 **`1,671` 色**（预算 `128` 色）：`wall_px` = **`834` 色**、`floor_px` = **`549` 色**、`carved_px` = **`496` 色**、`pier_px` = **`255` 色**；根因是量化后再做了浮点 RGB 乘算与柔边灰缝混合。
   - 彩绘玻璃为连续插画贴图：`glass_center` = **`72,073` 色（`81.49%` 孤立 1px 像素率）**。
3. **Alpha 镂空黑边与 Mipmap 缺失**：
   - V3 镂空贴图外围 1px 暗边泄漏 **`maxHalo = 100.0%`**；
   - V3 所有 `.png.import` 均为 `mipmaps/generate=false`（Lab 全部 `332` 张贴图已验证 `compress/mode=0` 无损 + `mipmaps/generate=true`）。
4. **全屏像素化禁用检查**：`24/24` 着色器均为 `PASS`（`0` 个全屏马赛克后处理）。

---

## 3. 阶段一：单变量隔离实验结论（严格每次仅变 1 个参数）

### 3.1 纹素密度（`16 / 24 / 32 / 48 / 64 / 96 px/m` @ 固定 6 色阶、干净像素簇）
- 图板：[01_sv_density_sweep.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/01_sv_density_sweep.png) | 原始 NN 放大：[02_single_variable_raw_crops_NN.png](file:///d:/GameDev/cathedral-demo/reviews/raw_textures/02_single_variable_raw_crops_NN.png)
- **`16 px/m`（`64×64`）**：`1 px = 6.25 cm`，近景石砖与柱础像粗糙复古积木，宏伟哥特尺度受损。
- **`24 px/m`（`96×96`）**：复古像素感极强，但近景柱础和祭坛雕刻线条偏厚重。
- **`32 px/m`（`128×128`）**：`1 px = 3.1 cm`（`0.74×` 主角）。Unlit 与实机镜头都极具辨识度，但 1px 深色灰缝在前景石柱基座与后殿墙上略显**漫画粗描边感**。
- **`48 px/m`（`192×192`）**：`1 px = 2.1 cm`（**`1.11×` 主角，与战斗区屏幕密度 `44.9 px/m` 几乎 `1:1` 对齐！**）。既有清晰精致的手绘像素砖块语言，又保留了大教堂应有的庄严精细雕刻感，**无粗黑漫画边**。
- **`64 px/m`（`256×256`）**：`1 px = 1.56 cm`（`1.48×` 主角）。在大广角实机镜头下开始轻微趋向细碎，但非常适合作为**远景彩绘玻璃（`512×1024`）**的叙事细节密度。
- **`96 px/m`（V3 对照）**：明显退化为平滑模糊的低模 3D PBR 质感。

### 3.2 局部色阶数（`4 / 6 / 8 / 12` 色阶 @ `32 px/m`）与像素簇组织（`clean / bayer / noisy`）
- 图板：[02_sv_ramp_and_cluster_sweep.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/02_sv_ramp_and_cluster_sweep.png)
- **色阶数**：`4` 色阶在圆柱柱身上断层偏硬；**`6` 与 `8` 色阶表现最佳**（其中 **`8` 色阶**在大教堂拱券、圆柱曲面与石材倒角上的明暗过渡最接近 *Octopath Traveler II* 的丝滑像素工艺，同时严格维持离散色块）；`12` 色阶开始轻微滑向连续手绘渐变。
- **像素簇组织**：`clean`（干净聚类、无抖动）高贵清晰；`bayer` 有序抖动在大面积石墙上引入明显 CRT 网格噪点；`noisy` 随机噪点直接破坏建筑体积读感。**结论：锁定 `clean` 像素簇，禁止大面积石墙抖动与随机噪点。**

### 3.3 法线强度、地面粗糙度与金属高光风格
- 图板：[03_sv_normal_rough_metal_sweep.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/03_sv_normal_rough_metal_sweep.png)
- **法线深度**：`0.00` 偏平贴画；`0.45` 偏弱；**`0.90`（范围 `0.75–1.0`）最均衡**，在斜射光下清晰勾勒石砖倒角；`1.50` 边缘过冲显脏。
- **地面粗糙度**：`0.92` 纯哑光偏粉笔感；**`0.58–0.96` 阶梯分布最佳**（石板磨损面带克制柔光，凹陷灰缝全哑光吸收彩窗透射光）；`0.18` 镜面 PBR 呈潮湿塑料 CG 感，否决。
- **金属高光（重要纠偏发现！）**：
  - 原先预设的 `Stepped Brass`（3 档量化高光 shader）在星盘与 16 叶鎏金柱头上**反而产生了生硬的焦褐→纯白漫画色带**（见 `03` 第三行与 `08` 特写）；
  - **`Satin GGX (rough 0.48–0.84, met ≤ 0.44)` 叠加严格 7 色索引像素金贴图** 既保留了古旧鎏金的像素色块与厚重暗部质感，又完全避免了 `0.14` 光面镀铬的写实 CG 油腻反光，最贴近设计图 [03/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/03/02_detail.png)！

### 3.4 纹理过滤、Mipmap 与运动稳定性（36 帧斜角地板平移，真实 GPU Mipmap ON）
- 图板：[04_sv_filtering_mipmap_sweep.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/04_sv_filtering_mipmap_sweep.png) | 同步 30fps 视频：[filter_stability_compare.mp4](file:///d:/GameDev/cathedral-demo/reviews/temporal_stability/filter_stability_compare.mp4) (`27.31 MB`)

| 过滤模式（固定 `32 px/m`） | 运动补偿拉普拉斯闪烁 `mc_lap` ↓ | `p95` 残差 ↓ | 像素跳变 `>4.5%` 占比 ↓ | 原始帧差 `raw` | 静态像素锐度（人工目视） |
|---|---:|---:|---:|---:|---|
| `nearest`（无 Mip） | `11.174%` | `53.633%` | `7.180%` | `4.715%` | 极锐利，远端斜角边缘锯齿跳动 |
| `nearest_mip` | `11.059%` | `52.883%` | `7.050%` | `4.697%` | 略降，但斜视角各向异性不足 |
| `nearest_mip_aniso` | `11.064%` | `52.918%` | `7.007%` | `4.706%` | 锐利，但硬步阶仍有亚像素爬行 |
| **`sharp_aniso`（解析 `fwidth` + `textureGrad`）** | **`8.724%`（-21.9%）** | **`41.174%`** | **`4.461%`（-37.9%）** | **`4.074%`** | **像素块内部零糊化，边缘无爬行闪烁** |

> **关键发现**：在真实开启 GPU Mipmap 后，`sharp_aniso`（各向异性硬件过滤 + 解析 `fwidth` 亚像素抗锯齿）在近景特写下保持与 `nearest` 几乎一致的清晰像素方块边界，同时将运动补偿闪烁降低 **21.9%**、大幅像素跳变减少 **37.9%**！

---

## 4. 阶段二：组合风格 A–F + H（混合分层）全景对比

### 客观自动化审计与性能汇总（*注：客观指标 `PASS` 不代表艺术质量达标，所有组艺术评分均为 `MANUAL_VISUAL_REVIEW_REQUIRED`*）

| 组别 | 架构/道具/彩窗 `px/m` | 色阶 | 非彩窗全局唯一 RGB（预算 ≤128） | `wall_px` 色数 / 孤立% | `ivy_px_a` 尺寸 / 孤立% | `glass_center` 尺寸 / 色数 / 孤立% | Cutout 暗边泄漏 | 实机平移 `mc_lap` ↓ | 实机 `jump>4.5%` ↓ | Draw / Tris / VRAM |
|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| **A** | `16 / 16 / 22` | 4 | **22** (PASS) | `6c` / `0.27%` | `38×93` / `37.22%` | `180×392` / `40c` / `5.35%` | `0.0%` | `24.823%` | `18.632%` | `170` / `218k` / `437.2 MB` |
| **B** | `24 / 24 / 32` | 6 | **36** (PASS) | `8c` / `0.08%` | `58×139` / `20.42%` | `262×570` / `40c` / `4.41%` | `0.0%` | `22.841%` | `16.535%` | `170` / `218k` / `442.0 MB` |
| **C** | `32 / 32 / 43` | 6 | **36** (PASS) | `8c` / `0.04%` | `77×186` / `14.98%` | `353×765` / `40c` / `2.95%` | `0.0%` | `22.664%` | `16.241%` | `170` / `218k` / `442.0 MB` |
| **D** | `48 / 48 / 64` | 8 | **44** (PASS) | `10c`* / `0.02%` | `115×278` / **`4.06%`** | `512×1024` / **`40c` / `1.89%`** | `0.0%` | `21.039%` | `14.462%` | `170` / `218k` / `457.5 MB` |
| **D + `sharp_aniso`** | `48 / 48 / 64` | 8 | **44** (PASS) | `10c`* / `0.02%` | `115×278` / **`4.06%`** | `512×1024` / **`40c` / `1.89%`** | `0.0%` | **`20.269%`** | **`13.632%`** | `170` / `218k` / `457.5 MB` |
| **E** | `64 / 64 / 64` | 8 | **44** (PASS) | `10c`* / `0.02%` | `154×371` / `0.73%` | `512×1024` / `40c` / `1.89%` | `0.0%` | `19.822%` | `13.567%` | `170` / `218k` / `474.5 MB` |
| **H (Hybrid)** | `32 / 48 / 64` | 6/8 | **~50** (PASS) | `8c` / `0.04%` | `115×278` / `4.06%` | `512×1024` / `40c` / `1.89%` | `0.0%` | `21.341%` | `14.829%` | `170` / `218k` / `474.5 MB` |
| **H + `sharp_aniso`** | `32 / 48 / 64` | 6/8 | **~50** (PASS) | `8c` / `0.04%` | `115×278` / `4.06%` | `512×1024` / `40c` / `1.89%` | `0.0%` | `20.379%` | `13.808%` | `170` / `218k` / `474.5 MB` |
| **F (V3 基线)** | `96 / 48–185 / 36` | — | **1,671 (FAIL)** | `834c` / `2.15%` | `128×288` / `12.09%` | `320×624` / `72,073c` / `81.49%` | **`100.0%`** | `19.436%` | `13.244%` | `171` / `218k` / `474.5 MB` |

> *\*注 1*：`wall_px` / `floor_px` 的 `10c` = 8 色阶石材 + 2 色阶砖缝苔藓；纯石材色阶严格为 8 档。  
> *注 2（光流算法客观说明）*：实机 `mc_lap` 绝对值在 `19–24%` 区间，因为 `cv2.remap(..., INTER_LINEAR)` 在向后重采样离散 1px 阶跃边缘时会引入线性低通平滑，抬高了锐利像素图相对 `lap(g)` 的基线值；因此应**横向比较同镜头下的相对排序**（`A 24.8% > B 22.8% > C 22.7% > H 21.3% > D 21.0% > H_sharp 20.4% > D_sharp 20.3% > E 19.8% > F 19.4%`），并结合实际 30fps 视频目视验收。

### 全部评审图板与对比视频索引

- 原始贴图与整数倍 NN 放大：[01_groups_AF_raw_albedo_and_NN_zoom.png](file:///d:/GameDev/cathedral-demo/reviews/raw_textures/01_groups_AF_raw_albedo_and_NN_zoom.png) · [02_single_variable_raw_crops_NN.png](file:///d:/GameDev/cathedral-demo/reviews/raw_textures/02_single_variable_raw_crops_NN.png)
- **Unlit 纯贴图 3D 验收**（关光/关雾/关后处理）：[05_groups_AF_unlit.png](file:///d:/GameDev/cathedral-demo/reviews/unlit_materials/05_groups_AF_unlit.png)
- 中性白光棚拍：[06_groups_AF_neutral.png](file:///d:/GameDev/cathedral-demo/reviews/neutral_lighting/06_groups_AF_neutral.png)
- 教堂光照测试台：[07_groups_AF_cathedral_bench.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/07_groups_AF_cathedral_bench.png)
- 近景特写（主角 vs 地板/石柱/鎏金柱头/常春藤/彩窗）：[08_groups_AF_closeup_detail.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/08_groups_AF_closeup_detail.png)
- 实际 `92×76×36 m` 实机镜头总览：[09_groups_AF_ingame_camera.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/09_groups_AF_ingame_camera.png)
- **全尺寸 `1600×900` 实机直出对比**：
  - **推荐**：[full_1600x900_group_D_sharp_ingame.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/full_1600x900_group_D_sharp_ingame.png) · [full_1600x900_group_D_ingame.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/full_1600x900_group_D_ingame.png)
  - 备选 H（32/48/64 混合）：[full_1600x900_group_H_sharp_ingame.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/full_1600x900_group_H_sharp_ingame.png) · [full_1600x900_group_H_ingame.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/full_1600x900_group_H_ingame.png)
  - 备选 C（32/6st）：[full_1600x900_group_C_ingame.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/full_1600x900_group_C_ingame.png)
  - 冻结 V3 基线对照 F：[full_1600x900_group_F_ingame.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/full_1600x900_group_F_ingame.png)
- 与原始设计图 `03/01`、`04/01`、`03/02`、`04/02` 并排对照：[10_candidates_vs_refs_and_v3.png](file:///d:/GameDev/cathedral-demo/reviews/reference_comparison/10_candidates_vs_refs_and_v3.png)
- 动态稳定性热力图与柱状图：[11_temporal_shimmer_report.png](file:///d:/GameDev/cathedral-demo/reviews/temporal_stability/11_temporal_shimmer_report.png) | 原始 JSON：[temporal_stability_metrics.json](file:///d:/GameDev/cathedral-demo/reviews/temporal_stability/temporal_stability_metrics.json)
- 同步 30fps 平移对比视频：[filter_stability_compare.mp4](file:///d:/GameDev/cathedral-demo/reviews/temporal_stability/filter_stability_compare.mp4) · [groups_AF_stability_compare.mp4](file:///d:/GameDev/cathedral-demo/reviews/temporal_stability/groups_AF_stability_compare.mp4) (`37.51 MB`)

---

## 5. 各组优缺点与最终推荐方案

| 方案 | 核心优势 | 主要短板 |
|---|---|---|
| **A (`16 px/m, 4st`)** | 极致复古 16-bit 粗块 | 宏伟教堂尺度垮塌，常春藤孤立像素 `37.2%`，闪烁最重（`24.8%`） |
| **B (`24 px/m, 6st`)** | 复古像素味浓 | 柱础灰缝偏粗，常春藤孤立像素 `20.4%` |
| **C (`32 px/m, 6st`)** | 强像素辨识度，色板极简（`36` 色） | 1px 灰缝宽 `3.1 cm` 略显粗黑漫画线；常春藤 `14.98%` 孤立 |
| **H (`Hybrid 32/48/64`)** | 前景石材颗粒感强 + 道具/彩窗精细 | 主体石墙 `32 px/m` 灰缝仍比 `48 px/m` 略厚，柱身过渡不如 8 阶柔顺 |
| **★ 推荐：`Spec D+`（`D: 48 px/m, 8st` + `64 px/m` 40 色彩窗 + `sharp_aniso` + `Satin GGX` 鎏金）** | **① `48 px/m` 与 `96 px` 主角（`43.2 px/m`）及战斗区屏幕密度（`44.9 px/m`）几乎 `1:1` 对齐（`1.11×`）**；② 1px 灰缝 `2.1 cm` 庄严精致、无粗漫画描边；③ 仅 **44 色**（预算 128）、`0.0%` 暗边、常春藤孤立像素降至 `4.06%`；④ 40 色索引彩窗孤立率由 `81.5%` 骤降至 `1.89%`，宛如古典中世纪铅条宝石镶嵌；⑤ `sharp_aniso` 兼顾近景硬像素边与最低一档动态闪烁（`20.27%` vs `F 19.44%`）；⑥ `Satin GGX` 保留温润古旧鎏金，无油腻镀铬也无生硬漫画色带 | 相比 `32 px/m`，超大广角下砖块颗粒更秀气克制（更偏 *Octopath Traveler II* / *REPLACED* 精致路线，而非复古粗像素路线） |
| **E (`64 px/m, 8st`)** | 闪烁更低（`19.8%`）、常春藤最细腻 | 建筑密度达主角 `1.48×`，大远景像素存在感偏弱 |
| **F (`V3 基线 96 px/m`)** | 仅作回滚基线 | `1,671` 色连续 PBR 感、`72k` 色插画彩窗、`100%` 黑边泄漏、`5.1×` UV 失衡 |

### 进入 Phase 2 正式替换时一并执行的 4 项精修（已从本轮实机直出图确认）
1. **柔化石材最暗灰缝色阶**：将 `wall_px` / `floor_px` / `carved_px` 第 0 档灰缝由过黑的 `#161422` 微抬约 12% 至深蓝灰 `#252336`，进一步消除前景柱础与后殿墙的“硬墨线”感，同时保留 Crisp 砖缝雕刻感。
2. **优化 `pier_px` 柱身纵向风化斑块**：当前前景右侧石柱圆柱面上有略显规律的暗紫灰水渍点，Phase 2 改为更自然的竖向浅层风化条纹，并微降右侧 `RightAisleTwilightRim` 过饱和冷蓝。
3. **Blender 源工程修正道具 UV 缩放**：在 `build_grand_cathedral_v3.py` 中统一修正 `armillary`、`candelabra`、`banner` 挂杆与 `altar_cloth` 的真实世界 UV 密度并重导 `.glb`，让 `audit_pixel_art.py` 全资产 `0` 个密度越界（不再依赖 shader `uv_scale` 临时补偿）。
4. **彩窗透射光、体积雾与主角融合微调**：在锁定 `Spec D+` 后统一校准地面彩窗投影边缘融合、中后景 4 层空气透视对比度衰减与 `96 px` 主角受光/脚步接触阴影，并跑完完整最终验收评分与连续演示录像。
5. **星盘中心球体紫色星空恢复（已在 Lab 验证通过）**：查明 `v2/v3` 重写时 `Mat_Celestial_Orb` 被替换为纯色 `StandardMaterial3D`（丢失了早期 [astral_void.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/astral_void.gdshader) 的深紫星空）。已在 Lab 新增 5 色阶量化深紫星云 + 双层视差金/丁香像素星点 + 烟晶菲涅耳光边着色器 [hd2d_lab_celestial_orb.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_lab_celestial_orb.gdshader)（对比图：[12_celestial_orb_purple_starfield_check.png](file:///d:/GameDev/cathedral-demo/reviews/material_lab/12_celestial_orb_purple_starfield_check.png)），Phase 2 将同步应用至正式场景并接入 `time_sec` 缓慢星云漂移。

---

**下一步**：请确认最终锁定的 `pixel_art_spec.yaml` 方案，确认后我才会将 `status` 切换为 `locked` 并进入 Phase 2 正式教堂资产替换与最终视觉收口。
