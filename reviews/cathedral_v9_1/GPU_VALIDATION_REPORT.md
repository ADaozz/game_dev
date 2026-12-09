# Cathedral HD-2D V9.1 — RTX 4060 Ti 真机 GPU 渲染验证报告 (`GPU_VALIDATION_REPORT.md`)

> **硬件与引擎环境**：`NVIDIA GeForce RTX 4060 Ti` | `Vulkan 1.4.357` | `Godot 4.7.2-stable (Standard, Forward+)` | 分辨率 `1600 × 900`  
> **隔离验证场景**：[cathedral_v9_1_sanctuary.tscn](file:///D:/GameDev/game_dev/game/scenes/cathedral_v9_1_sanctuary.tscn) / [cathedral_v9_1_sanctuary.gd](file:///D:/GameDev/game_dev/game/scripts/v9_1/cathedral_v9_1_sanctuary.gd)  
> **实时遥测数据**：[v9_1_gpu_telemetry.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/gpu_raw/v9_1_gpu_telemetry.json)  
> **日志零报错证据**：[gpu_run_stdout.log](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/gpu_run_stdout.log)（`EXIT=0`，`gpu_run_stderr.log` 为空）

---

## 1. 无界面编译与领域单元测试结果

| 验证项 | 执行命令 | 结果 |
|---|---|---|
| Godot 无界面全资产导入、场景加载与脚本编译 | `pwsh -File tools/verify_godot.ps1 -Scene "res://scenes/cathedral_v9_1_sanctuary.tscn"` | **PASS**（88 项新 V9.1 模型/贴图零错误零警告导入，`ALL CHECKS PASSED`） |
| 战斗领域单元测试（含 Boss 彩窗破碎阶段联动） | `verify_godot.ps1` Step 3 | **24 / 24 PASS** |
| Gate M1 苔藓领域单元测试 | `godot --headless --path game -s res://scripts/v9/test_moss_m1_domain.gd` | **PASS（Exit 0）** |

---

## 2. RTX 4060 Ti 真机实时性能与显存对照（同机位 `CAM_B_V7_1_FINAL`, `1600×900`）

| 指标 | 冻结 V7.1 只读基线 (Mode C) | V9.1 修正大教堂 (Mode D 全特效 + 24 处苔藓 + 骑士) | 变化评估 |
|---|---:|---:|---|
| **平均帧耗时 (`avg_frame_ms`)** | `7.10 ms` | `13.06 ms` | **稳定 76.6 FPS**（远超 60 FPS 实机门槛，含全套 SSIL + SSAO + 体积雾 + 24 边高精束柱 + 光学彩窗投影） |
| **实时帧率 (`est_fps`)** | `141.0 FPS` | **`76.6 FPS`** | 商业动作 RPG 实机流畅运行 |
| **Draw Calls** | `183` | `252` | `+69`（含 24 处独立 Gate M3 苔藓贴花与独立可碎中窗节点，仍处于极低 Draw Call 区间） |
| **三角形图元数 (`primitives`)** | `300,966` | `1,025,654` | 完整恢复 24 边多鼓段复合束柱、3D 16 叶雕刻柱头与 20 扇侧廊窗花真实几何 |
| **显存占用 (`video_mem_mb`)** | `534.7 MB` | **`445.1 MB`** | **较 V7.1 反而降低 `-89.6 MB`（-16.8%）**，得益于精炼原生像素网格与高效共享材质家族 |
| **横移视角闪烁稳定度 (`hf_energy_cv_pct`)** | — | **`0.345%`** (`[19.968, 19.908, 19.803]`) | `filter_nearest_mipmap_anisotropic` 实机零闪烁、零摩尔纹 |

---

## 3. Gate M3 苔藓重锚定实机核验

通过重构独立适配器 [moss_v9_1_anchors.gd](file:///D:/GameDev/game_dev/game/scripts/v9_1/moss_v9_1_anchors.gd)（严格复用 Gate M1 验证过的 21 份手绘透明像素苔藓资产，**完全不复用 V9 已废坐标**）：

- **实机生成群落数**：`24` 处（最大单群落宽度 `1.85 m`，总不透明覆盖面积 `3.56 m²`）
- **中央战斗区覆盖率**：**`0.00%`**（严格限制地板边缘苔藓位于 `|X| ≥ 11.4 m`）
- **主祭坛与 5 级台基覆盖率**：**`0.00%`**
- **几何贴合与非对称性**：严格紧贴恢复后的西侧（`-X`）阴暗后殿盲拱基座、左侧窗台渗水径、以及 `NAVE_PIER_X = ±15.20m` 柱基阶梯面（`X = ±13.78 / ±13.97m`）；东侧柱列（如 `Z=8.70`）刻意留白保持自然非镜像节奏，杜绝任何柱角悬空或遮掩低质石材行为。

---

## 4. 全部 16 项 Gate V1 强制视觉验收产出索引（均已由真机原始截图逐张核验）

所有原图位于 `reviews/cathedral_v9_1/gpu_raw/`（零 PS 润色），组合对照展板位于 `reviews/cathedral_v9_1/boards/`：

| Gate V1 编号 | 验收内容 | 实机展板 / 原图链接 | 视觉审阅摘要 |
|---:|---|---|---|
| **#1** | V7.1 / V8 E1.1 / V9（否决）/ V9.1 同机位演进对照 | [v1_01_progression_v71_v8_v9_v91.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_01_progression_v71_v8_v9_v91.png) | 完整夺回 V7.1 宏伟建筑格局，同时质变提升石柱、石板、光影与材质统一性 |
| **#2** | 历史三联彩窗与建筑布局轮廓 50/50 配准叠加 | [v1_02_layout_window_contour_overlay.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_02_layout_window_contour_overlay.png) | 绿色历史锁定窗框与 V9.1 实机像素级重合，`0.00000m` 零漂移 |
| **#3 & #4** | 真实沙特尔/索尔兹伯里束柱 vs V9 贴砖柱 vs V9.1 重建束柱近景 | [v1_03_04_real_vs_v9_vs_v91_pier_shaft.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_03_04_real_vs_v9_vs_v91_pier_shaft.png) | 瓷砖网格彻底清零，24 边连续灰岩核 + 深色 Purbeck 附柱 + 真柱面无缝 UV |
| **#5** | 巴黎圣母院纯石雕柱头 vs V9 镀金柱头 vs V9.1 纯单色 3D 雕刻柱头与柱基护圈 | [v1_05_capital_and_plinth_before_after.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_05_capital_and_plinth_before_after.png) | 零金色油漆，16 叶真实 3D 雕刻柱头由冷暖光线塑形；柱基切割护圈与苔藓自然贴合 |
| **#6 & #12** | V9 现代地砖/亮白台阶 vs V9.1 历史石灰岩石板/磨损重石阶 + 128px 骑士兼容近景 | [v1_06_12_floor_steps_knight_before_after.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_06_12_floor_steps_knight_before_after.png) | 消除仿古地砖与亮白台阶；骑士脚底接地阴影扎实，剪影与深红披风在哑光灰岩石板上清晰夺目 |
| **#7** | 三档历史石板铺装尺度实机对照（`0.45×0.65` / `0.60×0.90` / `0.80×1.20m`） | [v1_07_flagstone_paving_scales.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_07_flagstone_paving_scales.png) | `0.60×0.90m`（中图）与 2.24m 骑士步幅及建筑宏大尺度最协调 |
| **#8** | 真实欧洲哥特石材照片 vs V9.1 统一像素艺术石材母版对照 | [v1_08_real_stone_vs_v91_pixel_masters.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_08_real_stone_vs_v91_pixel_masters.png) | 四类核心石材清晰呈现真实地质脉络向手绘像素簇的原创转译（零照片贴图） |
| **#9** | 四种独立渲染模式实机对照（Mode A / B / C / D） | [v1_09_four_render_modes_ABCD.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_09_four_render_modes_ABCD.png) | Mode A 纯固有色与 Mode B 中性白光即可独立成立，Mode C/D 逐级叠加光学彩窗投影与克制暮光氛围 |
| **#10** | 实机纹素密度对照（32 / 48 / 64 / 96 px/m + 3× NEAREST 放大裁切） | [v1_10_texel_density_32_48_64_96.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_10_texel_density_32_48_64_96.png) | 64 px/m / 原生精修在 `CAM_B` 与 3× 放大下平衡了像素簇辨识度与透视稳定性 |
| **#11** | 同机位 Gate M3 苔藓关闭 vs 开启对照 | [v1_11_moss_off_vs_on.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_11_moss_off_vs_on.png) | 无苔藓时纯净建筑立得住；开启后 24 处苔藓仅于潮湿墙角/柱基增添历史年代感，零污染主战斗区 |
| **#13** | 战斗轴横向移镜纹理闪烁稳定性测试 | [v1_13_camera_motion_shimmer.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_13_camera_motion_shimmer.png) | 三帧连续偏移梯度标准差 CV = `0.345%`，石板与束柱无闪烁抖动 |
| **#14** | Boss 血量联动中央彩窗破碎与透射光切换验证（`0% / 50% / 100%`） | [v1_14_boss_glass_shatter_compatibility.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/v1_14_boss_glass_shatter_compatibility.png) | 0% 完整蓝紫金彩窗光学投影 → 50% 裂口透入夜空 → 100% 全碎暴露通透天穹并倾泻清冷月光于地砖 |
| **#15 & #16** | 原始未修饰 1600×900 最终英雄帧（含骑士 / 纯场景） | [04_camb_mode_D_final_with_knight.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/gpu_raw/04_camb_mode_D_final_with_knight.png) / [05_camb_mode_D_scene_only.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/gpu_raw/05_camb_mode_D_scene_only.png) | 具备商业级暗黑幻想 HD-2D 宣传截图潜力，待人工美术总监最终评审 |

---

## 5. 首轮真机审阅触发的迭代调优记录（实机自查闭环）

首次 RTX 4060 Ti 截屏审阅暴露了 4 处真实画面瑕疵，均已立刻定位根因并在二次真机重拍中验证修复：
1. **Gate M3 苔藓零生成 Bug**：`moss_v9_1_anchors.gd` 误用 `_rgba.png` 后缀（实际为 `_native_rgba.png`）导致首轮 `colony_count = 0`；修复后 `24` 处苔藓精确贴合石面，总覆盖 `3.56 m²`。
2. **中厅地面过亮泛平**：首轮 `arena_fill = 11.5` 冲淡了彩窗光学投影与烛火暖池对比；降至 `3.4` 并将 Mode D 环境光压至 `0.14`、提升彩窗投影增益与右上高窗金光后，画面立体明暗关系显著趋近 Concept A/B。
3. **骑士脚底接地阴影偏弱**：收紧接触阴影椭圆并提升至 `0.56` 遮蔽强度，消除任何“纸片漂浮感”。
4. **展板缺字框与 `close_plinth` 视角遮挡**：清理 PIL 字体中不支持的 `—` 字符，并为 `v1_10` 补充 3× `NEAREST` 局部像素放大行。
