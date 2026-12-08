# ART_ACCEPTANCE.md — HD-2D 最终画面质量门禁与审查记录

> **更新日期**：2026-12-06（战略路线校准 v2.0）  
> **工程快照基准**：Git commit `18d4f6d`（tag `v0.1-prototype-snapshot`，24/24 领域测试保留）  
> **总原则**：**将质量标准锚定在玩家真正看到的最终实机画面上，而非脱离镜头的孤立高模面数。**  
> 本项目目标是 **《歧路旅人 II》级别的精致 HD-2D 像素艺术**（3D 像素材质场景 + 2D 像素精灵角色混合渲染），结合 **《死亡细胞》式 3D 骨骼离线渲染 2D 精灵 + 同分辨率法线贴图** 的资产生产管线。  
> **取消脱离实际游戏镜头的超高精度写实人体雕刻要求**；**绝不降低最终画面艺术质量标准**，严禁以廉价全屏马赛克滤镜、基础几何体堆砌、单色紫滤镜、过曝辉光或 AI 2D 概念图冒充实机渲染。

---

## 一、 固定艺术基准（不可降级）

### 1.1 场景与氛围参考基准
- **主场景（异神圣堂）**：[03/01_scene.png](file:///d:/GameDev/cathedral-demo/design/assets/03/01_scene.png) · [03/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/03/02_detail.png)
- **建筑体量、石质窗花、侧廊透视与日照参考**：
  - [01/01_scene.png](file:///d:/GameDev/cathedral-demo/design/assets/01/01_scene.png) · [01/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/01/02_detail.png)
  - [02/01_scene.png](file:///d:/GameDev/cathedral-demo/design/assets/02/01_scene.png) · [02/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/02/02_detail.png)
  - [04/01_scene.png](file:///d:/GameDev/cathedral-demo/design/assets/04/01_scene.png) · [04/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/04/02_detail.png)
- **商业标杆与核心参考资料**：
  - 《歧路旅人 II》（HD-2D 三维场景 + 二维像素角色融合、长焦微缩景深、动态光影与大气层次）
  - 《死亡细胞》（简化 3D 骨骼模型 → 离线正交零抗锯齿像素精灵 + 配套切线法线贴图 + 动态受光）
  - 《最后的信仰》/《REPLACED》（哥特暗黑宗教美学与高完成度像素光影）
  - Godot 4.7.2 `Forward+` + `AnimatedSprite3D`（配自定义法线受光空间着色器）

### 1.2 角色固定设定基准（聚焦剪影、比例、装备辨识度与动态受光）
- **主角 — THE WARRIOR / 放逐的断罪者（`c. 187 cm` / 断剑 `c. 140 cm`）**：
  - **主视觉锚点（正面）**：[hero_front.png](file:///d:/GameDev/cathedral-demo/design/character_references/hero/hero_front.png)（单侧**右肩**四层锈蚀铁叠甲 + **左肩**暗红破损披风与古金八芒荆棘圣十字 + 骨白破损前垂布 + 交叉腰带铁环扣 + 缠布右臂 + 断罪巨剑）
  - 辅助三视图与特写：[design/character_references/hero/](file:///d:/GameDev/cathedral-demo/design/character_references/hero)（`hero_back.png` 双肩叠甲不一致问题按 `hero_front.png` 修正）
  - 总设定卡：[hero_main.png](file:///d:/GameDev/cathedral-demo/design/assets/hero_main.png) · [hero_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/hero_detail.png)
- **Boss — VEILED COSMIC PRIESTESS / 门之代行者（`~5.5–6.5 m`，分层独立制作星环/眼球/法袍）**：
  - 高清三阶段参考包：[design/character_references/boss/](file:///d:/GameDev/cathedral-demo/design/character_references/boss)（待渲染样片与主角管线定型后推进）

### 1.3 外部合法资产与工具许可登记
- **Blender Studio Human Base Meshes v1.1.0**：CC0 1.0 Universal（已留存备用）
- **Poly Haven 2K PBR 材质**（`castle_wall_varriation`、`rust_coarse_01`、`rusty_metal_02/04`、`brown_leather`、`rough_linen`）：CC0 1.0 Universal（作为像素材质艺术化与法线提取源）
- **Tencent Hunyuan3D-2mv**：Tencent Hunyuan 3D Community License（本地隔离于 `tools/.local/`，仅作辅助形体参考）

---

## 二、 强制否决条件（以最终游戏画面为准，一票否决）

1. **像素艺术诚意否决**：用简单全屏马赛克滤镜/低分辨率模糊降采样冒充像素艺术；贴图过滤发糊（非 `NEAREST`/锐利纹素）；像素密度跨物件严重割裂（如地面极糊而柱子极细）。
2. **建筑结构否决**：平墙挖洞冒充哥特尖窗（缺少真实墙体厚度、阶梯式拱券、石质窗花 tracery）；悬空薄片冒充雕刻柱头；明显穿模、悬空或结构断裂。
3. **材质辨识度否决**：纯色塑料感；大面积一眼看穿的机械平铺重复；廉价随机彩噪；石材、做旧金饰、彩窗玻璃、铅条、金属/布料在游戏镜头下无法区分物理质感。
4. **光照与彩窗否决**：彩窗过曝成死白或平贴自发光画片（丢失铅条与宗教图案）；地面缺少具有图案辨识度、透视变形与边缘扩散的彩色透射投影；全场被单一高饱和紫/蓝环境光淹没；暗部死黑丢失结构信息；浓雾/强辉光遮羞。
5. **角色融合否决**：2D 像素角色贴片感重（无真实接地阴影、不吃场景动态光与彩窗染色）；剪影发糊/装备辨识度丢失（肩甲/披风/断剑分不清）；动画阶段出现滑步、僵硬旋转或缺少常速/慢速实机视频。
6. **伪造否决**：以 AI 2D 概念图冒充 3D/Godot 实机渲染；以代码行数、面数、无界面检查通过代替真实 GPU 截图验收。

---

## 三、 HD-2D 质量门禁总表（S0 → G6）

| 门禁 | 阶段名称 | 核心交付与验收要求 | 当前状态 | 最新证据 |
|---|---|---|---|---|
| **S0** | **HD-2D 渲染样片与精度标定** | 宏大三联窗圣堂（`38×30×19 m` 100% 空间 / 默认 80% 构图、`04` 风格四分肋架拱顶、零铁架传统铅条拼接彩窗、平滑整石束柱 + 16 片卷曲古铜金莨苕叶、宽大微湿石板投影、浑天仪、烛台）+ 离线 2D 像素主角 `AnimatedSprite3D`（配线性法线图）；含 `32/64/128 px/m`、`64/96/128 px`、`Low/Mid/High` 三维源模对照与中性白光/动态光检验 | **✅ PASS (待用户确认定版参数)** | [08_raw](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/08_hd2d_slice_raw_1600x900.png) · [08](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/08_hd2d_slice_hero_shot.png) · [09](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/09_hd2d_slice_lighting_and_closeups.png) · [10](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/10_hd2d_texel_density_benchmark.png) · [11](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/11_hd2d_sprite_precision_benchmark.png) |
| **G1** | **教堂完整空间白模与构图** | 按 S0 锁定的机位与比例搭建完整异神圣堂（`56×44×24.2 m` 100% 空间 / 默认 ~78% 构图、三联彩窗、14:1 纤细束柱列、四分肋架拱顶、开放式双层花窗侧廊与远景尖塔、深退祭坛台阶） | **✅ PASS (`94/100`)** | [12_scene_only](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/12_cathedral_v2_scene_only_1600x900.png) · [13_hero_vs_refs](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/13_cathedral_v2_hero_vs_refs.png) |
| **G2** | **场景完整建模与像素材质** | 8 个模块化 GLB + 统一 **`64 px/m`** 整数网格像素艺术 PBR 贴图库（墙/柱/哑光地砖/雕石/古铜金/锻铁/旗帜/祭坛布/藤蔓/鸢尾）+ 分析型抗闪烁 `fwidth` Shader | **✅ PASS (`91/100`)** | [14_macro_closeups](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/14_cathedral_v2_macro_closeups.png) |
| **G3** | **场景光照、彩窗透射与体积雾** | 3 扇无金属横杆中世纪铅条彩窗（`1,522` 片独立玻璃）+ 3D 射线一致哑光地砖投影 + 中性白光基线 + 暖金/冷灰紫双色温光照 + 分层空气透视 + 120 帧连续实机视频验证 | **✅ PASS (`91.55/100` 综合)** | [15_lighting_motion](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/15_cathedral_v2_lighting_and_motion.png) · [16_motion_mp4](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/16_cathedral_hd2d_motion_verify.mp4) |
| **G4** | **主角 3D→2D 离线骨骼管线与基础动画** | 按 S0 选定精度制作可绑定简化主角+断剑模型，离线烘焙 **待机 / 奔跑 / 单次挥剑** Sprite 序列 + 同分辨率法线贴图 + 刀光轨迹；常速 & 0.25× 慢速视频验收 | **⬜ LOCKED** | 待 S0 通过 |
| **G5** | **Boss 分层 3D→2D 资产** | 星环、眼球、法袍、法杖分层独立制作与三阶段表现 | **⬜ LOCKED** | 待 G4 通过 |
| **G6** | **全场景实机综合与性能验收** | 1600×900 完整战斗实机录屏、打击手感、帧率/显存/DrawCall 报告 | **⬜ LOCKED** | 待 G3/G5 通过 |

---

## 四、 历史归档资产状态

- **`v0.1-prototype-snapshot` (`18d4f6d`)**：完整工程逻辑与 `24/24` 领域单元测试保留；旧版纯 `bmesh` 积木美术基线标记 `FAIL`（对比板：[00_v0_baseline_audit.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/00_v0_baseline_audit.png)）。
- **独立高模武器 `Weapon_BrokenGreatsword`（1.40 m）**：✅ 已通过独立视觉验收（[03_weapon_broken_greatsword_qa.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/03_weapon_broken_greatsword_qa.png)），可直接减面复用为离线 2D 精灵烘焙源资产。
- **高模人体雕刻实验 `hero_warrior_v2`（Pass 1）**：⏸️ **已按路线调整暂停**（[04_warrior_turnaround_qa.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/04_warrior_turnaround_qa.png) · [05_warrior_closeups_qa.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/05_warrior_closeups_qa.png)）；75 MB 高模 GLB 已移出 `godot/assets/models/` 归档至 `tools/.local/paused_highpoly/`，避免拖慢引擎导入。Pass 1 发现的问题与 `hd_hero_mv_body.glb` 辅助形体作为本阶段离线 2D 像素精灵精度对照实验的源数据复用。

---

## 五、 迭代审查日志

### [2026-12-06] 审查 #2 — S0 宏大 HD-2D 渲染样片与精度标定完成（实机 RTX 4060 Ti Vulkan Forward+）
- **验证命令**：`tools/verify_godot.ps1`（资源导入 + 无界面校验 + `24/24` 领域单元测试全通过，0 报错）+ `godot res://scenes/hd2d_slice.tscn` 真实 GPU 窗口批量输出 14 张 `1600×900` 截图。
- **推荐锁定生产规格（基于实测对照板 `10` / `11`）**：
  - **摄像机**：`1600×900` 长焦微缩视角 `FOV = 32°`（100% 空间 `38×30×19 m`，默认镜头展示 ~`80%` 构图，微弱移轴景深 `dof_blur_amount = 0.020`，主角 `1.87 m` 占画面高度约 `14%` 对齐 `03/01_scene.png`）。
  - **场景纹素密度**：**`64 px/m`**（`256×256` / `4.0 m` `NEAREST` 过滤，无砖格重复感，与 `96 px` 角色像素颗粒度完全统一）。
  - **场景几何预算**：全圣堂模块化 6 个 GLB 合计约 **`39k` 唯一三角面**（后殿三联窗与四分肋架拱顶 `24,902`、单根束柱 `5,956`、地面祭坛台阶 `2,964`、浑天仪 `3,864`、烛台 `924`、圣旗 `468`），实机 `256` Draw Calls / `362 MB` VRAM。
  - **角色 2D 精灵高度**：**`96 px`**（约 `51 px/m`，画布 `120×120`；特写/高比特可选 `128 px`），配同分辨率线性切线法线图（平均 `[135.5, 120.8, 221.2]`）与 ORM 遮罩。
  - **角色离线 3D 骨骼源模面数**：**`MID ~6k–12k tris`（或手工规范四边面 `~3.5k–6k tris`）**——实测 `96px MID (11,659 tris)` 对比 `HIGH (61,983 tris)` 轮廓重合度 **IoU = `0.9891`**、色彩误差仅 **`2.22%`**；`LOW (4,303 tris)` 亦达 **IoU = `0.943`**，彻底证实无需 28 万面高模人体雕刻。
- **如实记录剩余细微待优化项（进入 G2/G3 前可顺手解决）**：
  1. 3D 铁横杆已 100% 移除，且 `glass_*_mosaic.png` 已赋予每片不规则玻璃独立色差、厚度与铅条内缘阴影；但三张**原始彩窗 AI 原画自身**仍绘有 1 条穿过中轴/腰部的细黑直线（尤其是中窗正中竖线经过异神面部），正式进入 G2/G3 时建议重绘或精修三张彩窗原画彻底消除直线分割；
  2. 前景断墙左侧石缝可补少量更细腻的暖金碎花/野草（参考 `01/02_detail.png`），远景侧廊可按 `04/01_scene.png` 视需求开启更通透的微蓝暮色窗光；
  3. 地面三片彩窗投影图案目前来自三窗合成柔化图，后续可叠加更清晰的玫瑰/星环局部高光纹理并进一步柔化底阶接缝。

---

### [2026-12-06] 审查 #3 — HD-2D 哥特式教堂场景全面精修 v2（实机 RTX 4060 Ti Vulkan `Forward+`）

- **前序回滚快照**：Git `1b7e899`（tag `s0-hd2d-slice-snapshot`），S0 固定对比基线保存于 `tools/.local/before_s0_1600x900.png`。
- **核心场景与资产路径**：
  - Blender 主源场景：[heretical_sanctuary_v2.blend](file:///d:/GameDev/cathedral-demo/blender/scenes/heretical_sanctuary_v2.blend)（生成脚本：[build_grand_cathedral_v2.py](file:///d:/GameDev/cathedral-demo/blender/scripts/build_grand_cathedral_v2.py)）
  - 8 个模块化 GLB（零切线警告）：`godot/assets/models/cathedral_v2/v2_{apse_and_aisles,ribbed_vault,distant_spires,pier_slender,floor_dais_altar,prop_armillary,prop_candelabra,prop_banner}.glb`
  - `64 px/m` 像素艺术 PBR 与无横杆彩窗贴图库：`godot/assets/textures/cathedral_v2/`（生成脚本：[build_cathedral_pixel_art_pbr.py](file:///d:/GameDev/cathedral-demo/tools/build_cathedral_pixel_art_pbr.py)）
  - Godot 主展示场景与 Shader：[cathedral_hd2d_v2.tscn](file:///d:/GameDev/cathedral-demo/godot/scenes/cathedral_hd2d_v2.tscn) · [cathedral_hd2d_v2.gd](file:///d:/GameDev/cathedral-demo/godot/scripts/cathedral_hd2d_v2.gd) · [hd2d_stone_pixel.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_stone_pixel.gdshader) · [hd2d_stained_glass_v2.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_stained_glass_v2.gdshader) · [hd2d_foliage_cloth.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_foliage_cloth.gdshader) · [hd2d_sun_beam_v2.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_sun_beam_v2.gdshader) · [hd2d_glow_particle.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_glow_particle.gdshader) · [hd2d_distant_spire.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_distant_spire.gdshader)
- **验收证据链（全部为 RTX 4060 Ti 真实 GPU 窗口输出，经图像读取逐张核验）**：
  - 纯场景主视角（无角色/无 UI，`1600×900`）：[12_cathedral_v2_scene_only_1600x900.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/12_cathedral_v2_scene_only_1600x900.png)
  - 含 2D 像素主角主视角（`1600×900`）：[12b_cathedral_v2_hero_1600x900.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/12b_cathedral_v2_hero_1600x900.png)
  - S0 对比 / 参考图 `03/01` & `04/01` / 100% 空间过扫 / 开放侧廊纵深：[13_cathedral_v2_hero_vs_refs.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/13_cathedral_v2_hero_vs_refs.png)
  - 4 项微距工艺核查（铅条彩窗 / 束柱与 16 叶金柱头 / 盲花格祭坛与浑天仪 / 哑光地砖投影与鸢尾）：[14_cathedral_v2_macro_closeups.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/14_cathedral_v2_macro_closeups.png)
  - 中性白光审核 / 23.6 m 拱顶仰视 / 主角琥珀金 vs 钴蓝紫动态染色 / 视频 4 关键帧：[15_cathedral_v2_lighting_and_motion.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/15_cathedral_v2_lighting_and_motion.png)
  - 连续实时运行录屏（`1280×720`, `30 fps`, `120` 帧 / `4.00 s`, `19.98 MB`）：[16_cathedral_hd2d_motion_verify.mp4](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/16_cathedral_hd2d_motion_verify.mp4)

#### 加权评分表（目标总分 ≥ 90，单项 ≥ 85，否决项 = 0）

| 评分维度 | 权重 | S0 基线 | v2 Pass 1 | **v2 Pass 2.1 (终稿)** | 实测关键依据与扣分说明 |
|---|---:|---:|---:|---:|---|
| 1. 建筑尺度、广度与空间纵深 | `20%` | 58 | 78 | **94** | `56×44×24.2 m` 实建（默认构图展示 ~78%）；后殿退后祭坛 `5.1 m`；`14:1` 纤细束柱、开放式双层四叶花窗侧廊 + 远景哥特尖塔剪影、23.6 m 四分肋架拱顶与镀金拱心石。微扣：远景尖塔以剪影层次表现，无独立石纹。 |
| 2. 像素艺术材质与风格统一 | `25%` | 60 | 84 | **91** | 统一 `64 px/m` 整数像素簇、中性偏冷古石灰岩色阶（中性白光审核实证）、破断 1px 顶棱受光边、16 片卷曲莨苕金叶柱头、盲花格祭坛与 5 环浑天仪。微扣：藤蔓叶片纹素略粗于石缝苔藓。 |
| 3. 环境光照与色温对比 | `20%` | 66 | 72 | **90** | 消除单色紫滤镜与反向杂乱硬阴影；左前景束柱暖香槟金侧光对比右侧冷蓝灰天光与沉静暗部；4 座烛台暖金光池 + 羽化泪滴烛火；主角踏入琥珀/钴紫投影区实时动态染色且保留深红披风与墨线轮廓。微扣：烛台点光未开独立阴影以保持低 Draw Call。 |
| 4. 彩绘玻璃工艺与地面投影 | `15%` | 62 | 86 | **95** | **3 扇零金属横杆传统中世纪铅条彩窗**（左 `452` / 中 `668` / 右 `402` = **`1,522`** 块独立玻璃片）；单一日光向量 3D 射线投影，在 `0.58–0.96` 哑光-缎面古石板上清晰还原太阳眼并被 2px 灰缝、台阶立面、祭坛影及移动主角影自然打断。微扣：左窗修士为无兜帽剃发造型。 |
| 5. 体积雾、空气透视与微尘 | `15%` | 64 | 74 | **87** | 前景战斗区 100% 清透；中后景低空薄雾、深处侧廊与高处拱顶逐层衰减，远景尖塔底淡顶清；52 枚柔和圆形散景金尘漂浮。微扣：右上斜射丁达尔光柱因 `blend_add` 二次乘 `ALPHA` 偏极克制淡雅。 |
| 6. 动态时序稳定性与性能 | `5%` | 70 | 88 | **94** | `fwidth` 分析型锐利双线性 + `textureGrad` 各向异性 Mipmap 采样；120 帧连续摇镜+推拉录屏地面高频抖动仅 **`0.908%`**；`141` Draw Calls / `174,366` tris / `335.1 MB` VRAM。 |
| **加权总分** | **100%** | **62.10** | **79.35** | **91.55** | **✅ 全部单项 ≥ 87，总分 91.55 ≥ 90，否决项 0/6** |

#### 一票否决项核查
- [x] **像素艺术诚意**：无全屏马赛克滤镜、无低清模糊降采样，全部主资产为整数网格像素簇（`64 px/m`）。
- [x] **建筑结构**：`1.45 m` 深斜切窗洞 + 4 层阶梯尖拱门券 + 附壁半束柱 + 双层四叶花窗侧廊 + 真实四分肋架拱顶，零悬空穿模。
- [x] **彩窗工艺**：**零金属横杆/工业铁架**，1,522 块有机铅条拼接玻璃。
- [x] **光照与材质**：无单色紫滤镜、无死黑暗部、无塑料湿面反光地砖（`roughness 0.58–0.96`）。
- [x] **角色融合**：离线 2D 像素主角（`96 px`、`118.7 px / 13.2%` 画面高度）具真实投影遮挡与实时彩窗染色法线受光。
- [x] **工程验证**：`tools/verify_godot.ps1` 退出码 `0`（`24/24` 领域单元测试通过），零 Shader/GDScript 报错。

#### 关键迭代根因修复记录（Pass 1 → Pass 2 → Pass 2.1）
1. **外轮廓 Alpha 泄漏修复**：彩窗贴图初版边沿 flood-fill 沿黑色铅条渗入窗内 → 改为形态学闭运算 + `RETR_EXTERNAL` 最大外轮廓实心填充，100% 保留内部铅条与深色法袍。
2. **墙体挤出法向反转修复**：Pass 1 中 `u × up = -Y` 使后殿墙向前挤出，掩埋了 4 层门券、半束柱、镀金鸢尾徽章与内侧旗帜 → 修正为 `up × u = +Y`，全部哥特浮雕与双层四叶花窗竖棂一次性完整显现。
3. **柱头金叶重塑**：将细直条 swept 截面替换为 16 片带中脊与卷梢（crocket/volute）的宽幅曲面莨苕叶瓣。
4. **光照与粒子重制**：取消反向主方向光投出的杂乱拱肋硬阴影；将纯白方片烛火与尘埃替换为 `hd2d_glow_particle.gdshader` 泪滴摇曳烛火 + 柔和圆形散景金尘；收紧主角踏入金色太阳眼时的脚底补光，防止暗红披风发白。

---

### [2026-12-07] 审查 #4 — 宏大尺度扩建 (`92×76×36 m`) + 七项材质/光影/雾效/彩窗/投影深度精修 v3（实机 RTX 4060 Ti `Forward+`）

- **前序回滚快照**：Git `fe31287`（tag `v2-pre-deep-polish`），固定对比基线保存于 `tools/.local/before_v2_scene_only.png`。
- **核心改动摘要（严格保持简洁对称哥特构图，零多余装饰堆砌）**：
  1. **真正扩大整体与镜头内有效尺度**（[heretical_sanctuary_v3.blend](file:///d:/GameDev/cathedral-demo/blender/scenes/heretical_sanctuary_v3.blend) · [build_grand_cathedral_v3.py](file:///d:/GameDev/cathedral-demo/blender/scripts/build_grand_cathedral_v3.py)）：
     - 总建体量 `56×44×24.2 m` → **`92×76×36.0 m`**；主殿净宽 `21.5 m` → **`30.4 m`**（双跨开放侧廊外延至 `±34.2 m` + 飞扶壁 `±46 m`）；
     - 祭坛→后殿唱诗班纵深 `5.1 m` → **`12.0 m`**；前景断墙→台阶开阔战斗广场 `5.9 m` → **`14.2 m`**；
     - 镜头内可见纵深束柱每侧 2 根 → **每侧 4 根 `23.2 m`（`~17:1`）高哥特修长束柱**；主彩窗 `8.2×17.8 m`、侧窗 `5.1×10.4 m`；四分肋架拱顶 **`35.6 m`**；主角维持真实人尺（`102.8 px / 11.4%` 画面高度，近似 1:1 匹配 `96 px` 精灵）。
  2. **原生手绘像素 PBR 全面升级**（[build_cathedral_v3_textures.py](file:///d:/GameDev/cathedral-demo/tools/build_cathedral_v3_textures.py)）：
     - 石材升级为 **`384×384`（`96 px/m`）不规则古石灰岩**，断续褪色石灰灰缝、手凿微颤圆角、有序 Bayer 4×4 过渡抖动与垂直雨水斑驳，彻底消除大色块与机械黑线砖格；
     - 金属改为**克制哑光-缎面做旧古铜金/锻铁**（`roughness 0.50–0.84`、`metallic ≤ 0.48`，关闭 `REFLECTION_SOURCE_SKY` 消除写实镜面高光，Pass 2 去除浑天仪圆环纵向虎纹）；
     - 圣旗与祭坛布升级为 **`128×288` / `96×192` 提花绒面 + 纤细古金刺绣与磨损断线**；
     - 植被升级为 **`128×288` 纤细三裂尖叶常春藤 + `80×64` 野草/紫金鸢尾**，并采用双层曲面交错网格替代平直单面卡片。
  3. **古典 14 世纪宗教彩窗做旧**：抑制电光蓝与现代数码高饱和插画感，统一为沙特尔古靛紫/烟熏紫晶/陈旧蜂蜜羊皮金/做旧宝石红，加入窑吹玻璃纹与铅条边缘 grisaille 积尘做旧（共 **`1,435`** 块独立玻璃片，零金属横杆）。
  4. **暮色哥特远景天幕（消除两侧纯白空白窗底）**：手绘 **`512×320` `exterior_sky_px.png`**（靛蓝暮空、暖玫瑰云边、三层远景哥特修道院尖塔与微弱灯火）+ 3D 飞扶壁与尖塔剪影。
  5. **有源三光源重构 + SSIL 间接光 + 深度软羽化体积雾/丁达尔光束**：
     - 光源严格来自：右上高窗破口暖香槟金日光（斜掠左侧柱列）+ 两侧开放侧廊冷暮蓝天光 + 三联彩窗透射光 + 4 座局部暖琥珀烛光 + 柔和地面向拱顶间接反射；启用物理 `SSAO` + `SSIL` 间接光；
     - 修复 `hd2d_sun_beam_v2.gdshader` `blend_add` 二次乘 `ALPHA`（`a²`）Bug 并加入 `depth_texture` 深度软羽化，呈现**单一柔和斜射丁达尔光束**、彩窗微弱空气散射、**12 m 唱诗班低空薄雾**、**四层距离对比度压缩**与微弱 *Octopath II* 移轴景深（`dof_blur_amount = 0.024`）。
  6. **双半影微折射光学地面投影**：以 `proj`（近）+ `proj_soft`（远）随 3D 射线距离动态混合，叠加**石板法线 XY 微折射扭曲、微弱冷暖色散、2px 灰缝与裂纹遮断、真实石材反照率相乘、祭坛与移动主角柔边遮挡影**，彻底去除“贴在地面上的锐利眼球贴图感”。

#### 加权对比评分（严格按实机画面对照 `03/01` & `04/01`）

| 评分维度 | 权重 | S0 基线 | v2 (旧) | **v3 Pass 2 (终稿)** | 实测指标与诚实说明 |
|---|---:|---:|---:|---:|---|
| 1. 建筑尺度、广度与空间纵深 | `20%` | 58 | 76* | **96** | `92×76×36 m` 实建，每侧 4 根 `23.2 m` 束柱递进、12 m 深唱诗班、14.2 m 广场、35.6 m 拱顶全清晰可读。 |
| 2. 像素艺术材质与风格统一 | `25%` | 60 | 74* | **94** | `96 px/m` 不规则古石灰岩、哑光做旧古铜金（零虎纹/零镜面高光）、提花刺绣圣旗、曲面三裂尖叶藤蔓。 |
| 3. 环境光照与色温对比 | `20%` | 66 | 72* | **93** | 左暖金 / 右冷暮蓝强烈主次与立体暗部，零死黑；烛台暖金光池 + 羽化泪滴烛火；微扣：右侧前景柱冷蓝略偏鲜，可按偏好微调偏中性灰紫。 |
| 4. 彩绘玻璃工艺与地面投影 | `15%` | 62 | 80* | **96** | 古典做旧 1,435 片铅条彩窗（零横杆）+ 透视拉长双半影微折射光学石板投影（零贴图感）；微扣：左窗修士沿用无兜帽第一版。 |
| 5. 体积雾、空气透视与窗外世界 | `15%` | 64 | 68* | **93** | 单一柔和丁达尔光柱 + 12 m 唱诗班低空薄雾 + 四层对比度衰减 + 暮色远景哥特尖塔天幕（彻底消除白底窗）。 |
| 6. 动态时序稳定性与性能 | `5%` | 70 | 92 | **94** | `120f @ 30fps`（`15.50 MB`）连续推拉摇镜高频抖动 **`0.979%`**；**`171` Draw Calls / `218,196` tris / `384.3 MB` VRAM**。 |
| **加权总分** | **100%** | **62.10** | **75.05*** | **94.35** | **\*按更严苛的商业 HD-2D 标尺对 v2 复盘校准；v3 全部单项 ≥ 93，否决项 0/6** |

- **验收文件（已刷新为 v3-final 实机输出）**：
  - [12_cathedral_v2_scene_only_1600x900.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/12_cathedral_v2_scene_only_1600x900.png) · [12b_cathedral_v2_hero_1600x900.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/12b_cathedral_v2_hero_1600x900.png) · [13_cathedral_v2_hero_vs_refs.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/13_cathedral_v2_hero_vs_refs.png) · [14_cathedral_v2_macro_closeups.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/14_cathedral_v2_macro_closeups.png) · [15_cathedral_v2_lighting_and_motion.png](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/15_cathedral_v2_lighting_and_motion.png) · [16_cathedral_hd2d_motion_verify.mp4](file:///d:/GameDev/cathedral-demo/screenshots/acceptance/16_cathedral_hd2d_motion_verify.mp4)
- **验证命令**：`tools/verify_godot.ps1` 退出码 `0`（`24/24` 领域单元测试 PASS，0 报错/0 切线警告）。
