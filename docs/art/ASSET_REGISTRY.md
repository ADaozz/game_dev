# ASSET_REGISTRY.md — 教堂场景资产与版本基线登记表

## 1. Git 回滚快照基线
| Tag | Commit | 说明 |
|---|---|---|
| `v0.1-prototype-snapshot` | `18d4f6d` | 初始工程原型与 24/24 领域单元测试 |
| `s0-hd2d-slice-snapshot` | `1b7e899` | S0 宏大 HD-2D 渲染样片与离线 2D 主角精灵 |
| `v2-pre-deep-polish` | `fe31287` | V2 开放式 56×44×24 m 教堂 |
| `v3-visual-baseline` | `62063f2` | **V3 92×76×36 m 视觉回滚基线（`godot/assets/textures/cathedral_v2/` 完整保留未覆盖）** |

## 2. 正式三维建筑主体 GLB（`godot/assets/models/cathedral_v3/`）
源文件：[heretical_sanctuary_v3.blend](file:///d:/GameDev/cathedral-demo/blender/scenes/heretical_sanctuary_v3.blend) · 脚本：[build_grand_cathedral_v3.py](file:///d:/GameDev/cathedral-demo/blender/scripts/build_grand_cathedral_v3.py)（UV 基准 `1.0 UV = 4.00 m`）

| 文件 | 唯一三角面 | 职责 |
|---|---:|---|
| `v3_apse_and_aisles.glb` | `118,582` | 后殿三联窗、4 层阶梯尖拱门券、附壁半束柱、双跨双层四叶花窗开放侧廊 |
| `v3_ribbed_vault.glb` | `17,376` | 35.6 m 四分肋架拱顶、次肋、镀金拱心石与右上高窗破口 |
| `v3_distant_spires.glb` | `4,880` | 外部飞扶壁与远景哥特尖塔剪影 |
| `v3_pier_slender.glb` | `5,840` | 23.2 m（~17:1）纤细束柱主体（柱头由 v4 英雄柱头接管） |
| `v3_floor_dais_altar.glb` | `4,748` | 88×76 m 广场、5 级祭坛台阶、前景角部断墙、6 拱盲花格祭坛 |
| `v3_prop_candelabra.glb` | `1,416` | 5 叉哥特烛台 |

## 3. Final v4 正式精雕英雄圣器 GLB（`godot/assets/models/benchmark_v4/`）
生成脚本：[build_benchmark_relics_v4.py](file:///d:/GameDev/cathedral-demo/blender/scripts/build_benchmark_relics_v4.py)（Blender `4.5.10 LTS`，含斜边物理宽度 V-UV 裁切与 0 切线告警导出）

| 文件 | 三角面 | Blender 源文件 | 职责 |
|---|---:|---|---|
| [v4_armillary_sphere.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_armillary_sphere.glb) | `11,520` | `blender/models/hero_armillary_v4.blend` | 祭坛 5 环刻字黄道星象浑天仪 + 八角浮雕基座 + 星空水晶球 |
| [v4_gilded_capital.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_gilded_capital.glb) | `3,830` | `blender/models/gilded_capital_v4.blend` | 16 片曲面卷梢莨苕叶镀金哥特柱头（全厅 14 根主柱） |
| [v4_sacred_banner.glb](file:///d:/GameDev/cathedral-demo/godot/assets/models/benchmark_v4/v4_sacred_banner.glb) | `2,748` | `blender/models/sacred_banner_v4.blend` | 悬垂多折天鹅绒刺绣圣旗 + 吊环横杆 + 流苏下摆（4 面） |

## 4. 正式与实验贴图库目录
- **Final v4 锁定正式像素贴图库（当前主场景使用）**：`godot/assets/textures/benchmark_v4/`
  - 生成脚本：[craft_benchmark_materials.py](file:///d:/GameDev/cathedral-demo/tools/craft_benchmark_materials.py)
  - 全部 `50` 张贴图均为 `compress/mode=0`（无损）+ `mipmaps/generate=true`：含 `stone_wall`、`stone_floor`、`stone_trim`、`column_shaft`、`antique_brass`（+`oxidation_mask`）、`armillary_atlas`（+`oxidation_mask`）、`sacred_fabric`、`sacred_banner`（+`embroidery_mask`）、`altar_cloth`（+`embroidery_mask`）、40 色索引铅条彩窗（`glass_{center,left,right}_{albedo,mosaic}`）与 48 px/m 植被（`ivy_px_{a,b}`, `flora_px_{iris,grass}`）。
  - 9 套核心材质总唯一色数：`80 / 128`（严守 [pixel_art_spec.yaml](file:///d:/GameDev/cathedral-demo/docs/art/pixel_art_spec.yaml)）。
- **V3 回滚基线贴图（冻结保留）**：`godot/assets/textures/cathedral_v2/`
- **Pixel Material Lab 实验存档**：`godot/assets/textures/material_lab/`
- **主角离线 2D 像素精灵 + 线性切线法线/ORM**：`godot/assets/sprites/hd2d_hero/`（`hero_h96_mid_idle_{0..3}`，96 px 身高 ≈ `43.2 px/m`）

## 5. 核心正式着色器（`godot/shaders/`）
- [hd2d_bench_stone.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_bench_stone.gdshader)：`sharp_bilinear_aniso`（`textureGrad`）+ 距离微对比柔化 + 5 层室内熏香薄雾 + 双半影光学彩窗投影与主角遮挡
- [hd2d_bench_metal.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_bench_metal.gdshader)：Satin GGX 宗教旧金 + 独立 `oxidation_mask` 铜绿凹槽 + 暖环境反弹 + 室内空气雾
- [hd2d_bench_fabric.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_bench_fabric.gdshader)：丝绒提花 + 独立 `embroidery_mask` 金属刺绣 + 轻风摇曳 + 室内空气雾
- [hd2d_lab_celestial_orb.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_lab_celestial_orb.gdshader)：深渊暮紫星云 + 双层视差像素星辰 + 熏晶菲涅尔轮廓光
- [hd2d_lab_glass.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_lab_glass.gdshader)：40 色铅条彩窗透射 + 实时外部云影漂移
- [hd2d_sprite_lit.gdshader](file:///d:/GameDev/cathedral-demo/godot/shaders/hd2d_sprite_lit.gdshader)：2D 像素主角法线/ORM 受光 + 彩窗动态地面反弹染色

## 6. 外部参考/基础资源许可
- Blender Studio Human Base Meshes v1.1.0 — CC0 1.0 Universal（备用）
- Poly Haven 2K PBR 参考材质 — CC0 1.0 Universal（仅作物理属性参考，不作最终 Albedo）
- Tencent Hunyuan3D-2mv — Tencent Hunyuan 3D Community License（本地隔离于 `tools/.local/`）
