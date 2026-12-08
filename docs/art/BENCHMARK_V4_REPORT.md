# Cathedral HD-2D · 核心基准材质与圣器重制验收报告（Benchmark v4）

> **状态**：`BENCHMARK_V4_READY · AWAITING_HUMAN_APPROVAL`  
> **正式 V3 场景状态**：**完全未改动**（冻结基线 tag `v3-visual-baseline` / `62063f2`；`cathedral_v2/`、`cathedral_hd2d_v2.{tscn,gd}`、`cathedral_v3/*.glb` 保持只读；所有实机镜头均在独立场景 [benchmark_materials_showcase.tscn](file:///d:/GameDev/cathedral-demo/godot/scenes/benchmark_materials_showcase.tscn) 内存中临时替换验证）。  
> **规范文件**：[pixel_art_spec.yaml](file:///d:/GameDev/cathedral-demo/docs/art/pixel_art_spec.yaml)（已同步更新三类材质候选规范，`status: experimental`，确认后锁定）。  
> **硬件与渲染**：NVIDIA GeForce RTX 4060 Ti 8 GB · Godot `4.7.2-stable` Standard · `Forward+` (Vulkan `1.4.357`) · `1600×900` · ACES (`1.04`)。

---

## 1. 绘制管线升级（告别简单噪声 + 机械量化）

彻底放弃单纯 Python 噪声/矩形/色阶量化的程序化路线，建立**高工艺像素母版 → 结构保持网格重采样 → Efros-Freeman DP 无缝拼接 → 策划色板 CIELAB 索引 → 物理 PBR 与独立遮罩合成 → Blender 工艺几何重建模**管线（[craft_benchmark_materials.py](file:///d:/GameDev/cathedral-demo/tools/craft_benchmark_materials.py) & [build_benchmark_relics_v4.py](file:///d:/GameDev/cathedral-demo/blender/scripts/build_benchmark_relics_v4.py)）：

1. **高工艺像素母版**：基于你上传的 4 张 *Octopath Traveler II* 风格风化哥特石材参考图提取精确色域，并通过 `image-generator` 并行生成 5 张全新手绘像素母版（`stone_floor`、`stone_trim`、`column_shaft`、`antique_brass`、`sacred_fabric`）。
   - *透明说明*：`armillary_atlas` 与 `sacred_banner` 在第二波调用时触发 `gemini-3.1-flash-image` 配额上限 `429 RESOURCE_EXHAUSTED`（预计 `19:53:49Z` 重置）。我们未做无意义重试，而是利用已生成的真实手绘像素母版 `antique_brass` + `stone_trim` 叠加**手工设计的 13×15 中世纪星象/黄道符文位图与精确度刻度尺**合成 `512×512` 星象仪专用图集；利用真实手绘 `sacred_fabric` 紫锦缎提花天鹅绒叠加**沿真实布料垂坠褶皱变形并带斜向金线针脚/暗色锁边的日眼十字刺绣**合成 `132×332` 旗帜专用图——反而获得了比 AI 乱码更精准的刻度、符文与刺绣针脚！
2. **边缘/裂缝保持重采样（非双线性直接缩小）**：先双边去 JPEG 蚊噪，再对每个目标像素格做结构感知 Medoid/暗裂缝/亮倒角优先采样，保留 1px 碎裂纹与金属细高光。
3. **Efros-Freeman 动态规划无缝拼接**：在高分辨率源图沿暗灰缝/纵向凹槽自动寻找最小误差接缝路径（杜绝虚影叠化）；`sacred_fabric` 先通过顶/底褶皱互相关拉伸校正垂直外扩，再统一列向垂坠亮度，实现 `3×3` 零断层平铺。
4. **独立物理遮罩**：
   - 古旧金属：[hd2d_bench_metal.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_bench_metal.gdshader) 独立读取 **`_oxidation_mask.png`**（裸露黄铜 `metallic [0.80, 0.98], roughness [0.35, 0.50]`，铜绿/深褐凹槽氧化层压低金属度并升至 `roughness 0.70`，`normal 0.34`）。
   - 宗教布料：[hd2d_bench_fabric.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_bench_fabric.gdshader) 独立读取 **`_embroidery_mask.png`**（天鹅绒 `metallic 0.0, roughness [0.82, 0.98]` + 微绒掠射柔光；金线刺绣 `metallic 0.84, roughness 0.42` 呈现真实动态金属反光，`normal 0.24`）。
   - 石材：[hd2d_bench_stone.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_bench_stone.gdshader) 严格遵循 `metallic 0.0, roughness [0.75, 0.95], normal 0.38–0.44`。

---

## 2. 八种首批基准资产量化与验收卡索引

> 全部 8 套贴图汇总全局非彩窗唯一 RGB = **`80 / 128`（PASS）**；全部 `.import` 验证 **`compress/mode=0`（无损）+ `mipmaps/generate=true`**；全部着色器 **`0` 个全屏像素化**。*(客观合规不替代人工美感裁定：`MANUAL_VISUAL_REVIEW_REQUIRED`)*

| # | 基准资产 | 目标 `px/m` | 原生分辨率 | 精确色数（目标区间） | 孤立 1px % | 无缝边界 L1（X / Y） | 独立遮罩 | 完整验收卡（1:1 / 4×NN / 色板 / PBR / 3×3 / 3D / 前后对比） |
|---:|---|---:|---:|---:|---:|---|---|---|
| 1 | `stone_wall` | `48` | `192×192` | **`23`** (`[16,32]`) | `3.85%` | `0.027 / 0.025` (`3×3`) | AO | [01_stone_wall_card.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/01_stone_wall_card.png) |
| 2 | `stone_floor` | `48` | `192×192` | **`22`** (`[16,32]`) | `1.09%` | `0.010 / 0.043` (`3×3`) | AO | [02_stone_floor_card.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/02_stone_floor_card.png) |
| 3 | `stone_trim` | `64` | `256×256` | **`21`** (`[16,32]`) | `7.14%` | `0.033 / —` (`3×1`) | AO | [03_stone_trim_card.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/03_stone_trim_card.png) |
| 4 | `column_shaft` | `48` | `192×192` | **`20`** (`[16,32]`) | `1.30%` | `0.032 / 0.005` (`3×3`) | AO | [04_column_shaft_card.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/04_column_shaft_card.png) |
| 5 | `antique_brass` | `64` | `256×256` | **`24`** (`[16,32]`) | `4.72%` | `0.022 / —` (`3×1`) | **`oxidation_mask`** | [05_antique_brass_card.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/05_antique_brass_card.png) |
| 6 | `armillary_atlas` | `96` | `512×512` | **`25`** (`[16,32]`) | `4.42%` | `0.028 / —` (`2×1`) | **`oxidation_mask`** | [06_armillary_atlas_card.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/06_armillary_atlas_card.png) |
| 7 | `sacred_fabric` | `64` | `256×256` | **`14`** (`[12,24]`) | `1.21%` | `0.020 / 0.021` (`3×3`) | AO | [07_sacred_fabric_card.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/07_sacred_fabric_card.png) |
| 8 | `sacred_banner` | `64` | `132×332` | **`22`** (`[12,24]`) | `6.14%` | 专用唯一 UV | **`embroidery_mask`** | [08_sacred_banner_card.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/08_sacred_banner_card.png) |

---

## 3. 英雄模型重制三视图、工艺特写与实机验证

- **星象仪完整重制**（[v4_armillary_sphere.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_armillary_sphere.glb)，`5,932` 面，带倒角凸缘多环截面、12 处铆接卡箍与尖刺、顶冠哥特十字、宽幅 12 符文黄道带、精确度刻度环、内轨日球指针、倾斜极轴轴承、八角盲花窗青铜底座 + 4 道 S 形飞扶壁卷轴支架 + 深紫像素星空水晶球）：[09_armillary_turnaround_and_macros.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/09_armillary_turnaround_and_macros.png)
- **哥特卷叶鎏金柱头重制**（[v4_gilded_capital.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_gilded_capital.glb)，`1,974` 面，双层错位 8+8=16 片实心三维外卷叶饰/卷苞、凸起中脉、串珠颈环、八角齿饰石雕顶板）：[10_gilded_capital_turnaround_and_macros.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/10_gilded_capital_turnaround_and_macros.png)
- **三维垂坠刺绣旗帜重制**（[v4_sacred_banner.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_sacred_banner.glb)，`1,384` 面，与贴图褶皱严格对齐的 3D 重力波浪褶皱、5 枚金属吊环穿透顶部鸡眼孔、车削矛尖横杆）：[11_sacred_banner_turnaround_and_macros.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/11_sacred_banner_turnaround_and_macros.png)
- **全尺寸 `1600×900` 实机教堂效果（内存临时替换）**：
  - `sharp_aniso`（推荐）：[12_ingame_cathedral_benchmark_v4_1600x900.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/12_ingame_cathedral_benchmark_v4_1600x900.png)
  - `nearest_mipmap` 对照：[12b_ingame_cathedral_nearmip_1600x900.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/12b_ingame_cathedral_nearmip_1600x900.png)
- **四代演进并排对比（设计图 `03/01` vs V3 基线 vs Lab D 程序化 vs Benchmark v4）**：[13_ingame_before_after_and_refs.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/13_ingame_before_after_and_refs.png)
- **全教堂纯 Unlit / 中性白光 / 祭坛与石柱旗帜长焦实拍**：[14_ingame_unlit_neutral_macros.png](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/14_ingame_unlit_neutral_macros.png)
- **动态稳定性（36 帧 `±0.85 m` 平移，Farneback 运动补偿光流 + 30fps 并排视频）**：[15_benchmark_v4_motion_pan.mp4](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/15_benchmark_v4_motion_pan.mp4) (`16.95 MB`) | [benchmark_v4_audit_summary.json](file:///d:/GameDev/cathedral-demo/reviews/benchmark_v4/benchmark_v4_audit_summary.json)
  - `nearest_mipmap`：`mc_lap = 22.358%` · `jump>4.5% = 15.41%` · `hf_jitter = 0.400%`
  - **`sharp_aniso`**：**`mc_lap = 20.329%`（-9.1%）** · **`jump>4.5% = 13.30%`（-13.7%）** · **`hf_jitter = 0.391%`**（相比 V3 `0.979%` 降幅达 **60%**）
  - **实时性能（RTX 4060 Ti `Forward+`）**：`VRAM = 438.7 MB`（较 V3 `474.5 MB` 下降 **35.8 MB**）· `Draw Calls = 198` · `Tris = 252,572`

---

## 4. 自我审片发现的 3 处可顺手微调点（待你确认是否纳入全场景替换）

1. **地砖最亮灰米色块明度**：`stone_floor` 前景 3 块高磨损浅米石板（`#a5949a / #b7a6a6`）在实机广角下对比略跳，建议全场景落地时压暗约 `12–15%` 至 `#7e717c–#8e808a`，让彩窗投影与主角剪影更突出。
2. **石柱亮棱对比度**：`column_shaft` 纵向凹槽极富结构感，但前景两根近柱的亮棱（`#cabab4`）略显高对比竖条，建议下调 1 档亮色并柔和过渡，更自然融入后殿石墙。
3. **柱头极近微距 UV 与细窄倒角 V 向密度收口**：中远景柱头效果极佳，极近 50 cm 微距下叶片暗侧条纹略硬；同时实测 3 个新 `.glb` 有效面积密度为：`v4_sacred_banner` 布料 **`59.4 px/m`**（目标 `64`，`-7.2%` 达标）、`v4_gilded_capital` 金属 **`73.5 px/m`** / 石雕 `83.7` / 柱身 `40.0`，而 `v4_armillary_sphere`（`315.5 px/m`）与旗杆（`323.3 px/m`）虽然 **U 向沿环周长为精确 `96 / 64 px/m`**，但窄至 `2–8 cm` 的凸缘倒角面整段映射了 `80 px` 宽 Trim Band 导致 V 向过密。正式全场景落地时将同步按物理宽度裁剪窄边 V 区间，并将 `stone_trim` 真实 UV 映射进 Blender 祭坛浮雕、柱础与尖拱券中。

*(注：`14_ingame_unlit_neutral_macros.png` 左上纯 Unlit 图中主角剪影发黑仅因测试台关灯时未临时替换 `HeroWarrior2D` 的受光着色器，正常实机图 `12/13` 中主角受光完全正常。)*

---

**一票否决自检（12/12 未触发）**：无石材迷彩/单色块、无亮黄塑料金属、星象仪具备完整多层凸缘环/刻度/符文/盲花窗底座、布料具真实提花织物与三维重力褶皱、刺绣随褶皱弯曲且带独立金属遮罩、无随机噪点/简单降采样/全屏像素化、Unlit 具独立像素艺术辨识度、动态平移稳定。

**等待你的视觉验收与确认**：确认后我将按以上基准锁定 `pixel_art_spec.yaml`（`status: locked`），同步应用微调并将全套 v4 材质与 Blender 源模型（含 `stone_trim` 祭坛/拱券真实 UV 映射与烛台/道具 UV 统一）正式替换进 `cathedral_hd2d_v2.tscn` 完成最终收口。
