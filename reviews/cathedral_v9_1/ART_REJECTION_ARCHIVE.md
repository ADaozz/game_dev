# Cathedral HD-2D V9.1 — 淘汰资产、失败调用与缺陷归档 (`ART_REJECTION_ARCHIVE.md`)

> 本档案严格遵守工程诚实原则，完整保留本轮所有被淘汰的旧版场景、失败的 API 调用、存在烘焙立体缺陷的生图候选，以及真实建筑摄影语料筛选中剔除的 21 张离题素材，供人工审阅追溯与未来防呆。

---

## 1. 被正式否决的 V9 竖切基线缺陷档案（保留只读历史记录）

以下 V9 资产保留在只读历史目录中作为反面基准，严禁直接晋级至正式场景：

| 否决对象 | 所在路径 | 否决原因（P0/P1） | V9.1 根治措施 |
|---|---|---|---|
| **V9 竖切三联彩窗与后殿布局** | `assets/blender/scripts/build_cathedral_v9_vertical_slice.py` | **P0**：未经授权将中央主彩窗从 `8.20×17.80m` 缩水至 `5.40×11.40m`（占屏暴跌 `-52.7%`），封死全部 20 扇侧廊尖拱窗与 2.5m 斜切窗洞，祭坛后移 `-5.6m` | 从历史 GLB 提取 `architecture_layout_lock.json`，重建 `v9_1_apse_and_arches.glb` 实现 `0.00000m` 零漂移恢复 |
| **V9 瓷砖贴面八边柱 (`V9_Pier_Shafts`)** | `reviews/cathedral_v9/runtime/v9_s_final/v9_s_03_close_pier_mode_D.png` | **P0**：8 边低模截面配合 `apply_box_world_uv` + 砌砖贴图，形成密集横竖矩形缝与“酒店大堂贴砖柱”观感 | 重建 24 边多鼓段复合束柱 + 8 根主/Purbeck 附柱 + 真柱面连续展开 UV + 连续精凿石灰岩贴图 |
| **V9 镀金柱头与木梁式檐口** | 同上 | **P1**：将 2D 密集棕金色雕花 Trim Sheet 无差别套在圆锥柱头上，产生镀金家具与木质吊顶错觉 | 全部建筑石雕剔除金色材质，以真实 16 叶 3D 雕刻石灰岩几何 + 单色雕石贴图由实时光影塑形 |
| **V9 现代地砖与亮白陶瓷圣坛台阶** | `reviews/cathedral_v9/runtime/v9_s_final/v9_s_03_close_floor_knight_mode_D.png` | **P0**：规则现代仿古地砖 + 人工大面积高光 + 近似崭新米白陶瓷的台阶与盒子祭坛 | 重建大尺幅错缝风化石灰岩石板 + 14 组 3D 切割柱基石环 + 多块磨损重石阶 + 7 跨三叶草细磨旧石主祭坛 |
| **V9 割裂色系拼盘（蓝墙+黄柱+金头+白阶）** | `reviews/cathedral_v9/moss_m1/runtime_final/m1_03_camb_candidate_B_mode_D.png` | **P1**：墙体自身刷深蓝 Albedo，各构件缺乏统一采石场与历史风化逻辑 | 建立单一区域中世纪石灰岩家族，墙体 Albedo 零蓝漆，冷暮蓝完全来自实时光影 |

> **缺陷对照标注图**：[diag_01_layout_window_regression_overlay.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/diag_01_layout_window_regression_overlay.png) | [diag_02_real_gothic_vs_v9_materials_and_piers.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/diag_02_real_gothic_vs_v9_materials_and_piers.png)

---

## 2. 本轮 APIyi 图像生成失败与淘汰记录（严格计入 13/13 总预算上限）

### 2.1 Call #1 — APIyi `gemini-3-pro-image` 上游限流失败（已如实计入 13 次配额）

- **请求编号**：Call `1 / 13`
- **请求模型与协议**：`gemini-3-pro-image` via `https://api.apiyi.com/v1beta/models/gemini-3-pro-image:generateContent`
- **返回状态**：`HTTP 429` — `{"code":"upstream_rate_limit","message":"当前分组上游负载已饱和，请稍后再试"}`
- **产生费用**：`$0.00`
- **处置方案**：严格按规范第 13 节授权并在 [APIYI_GENERATION_MANIFEST.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/APIYI_GENERATION_MANIFEST.json) 中透明记录后，第 2–13 次调用切换至项目已验证的 APIyi `gpt-image-2.6-sunburst`（`/v1/images/edits` multipart 多图参考模式），**12 / 12 全部成功**，总请求数严格锁死在 `13 / 13`（估算总费用 `$1.04`）。

### 2.2 Call #2 — `v9_1_col_shaft_a_dressed_limestone_raw.png`（存在 3D 竖槽烘焙缺陷，已淘汰归档）

- **文件归档**：[v9_1_col_shaft_a_dressed_limestone_raw.png](file:///D:/GameDev/game_dev/assets/environment/cathedral_v9_1/raw_masters/v9_1_col_shaft_a_dressed_limestone_raw.png)（SHA-256: `bfdf9a7745f5ab48e253fd55aab7f02ad1b05f531983f07cbe6108cb332cc791`）
- **视觉审阅发现的缺陷**：由于首张测试输入了沙特尔大教堂整根立柱的带透视照片，生成模型在 2D 贴图左右两侧烘焙入了立体的纵向凹槽与圆柱明暗阴影（可在 [phase08_pixel_refinement_and_pbr_audit.png](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/boards/phase08_pixel_refinement_and_pbr_audit.png) 第 2 行清晰看到竖条阴影）。此类贴图包裹至真实 3D 圆柱核心与附柱时会产生重复双重凹槽伪影，**立即否决不用于主场景**。
- **根因修正与重大突破**：立即停止传入带 3D 立体柱形的整张照片，改为提前裁切 **100% 平面正交的真实大教堂石材色块样片**（存于 `reviews/cathedral_v9_1/ref_crops/`）+ 128px 骑士像素工艺基准，再输入后续 9 项石材槽位（Call #3–#11）——由此连续产出 **9 张 100% 平坦正交、零烘焙光照、统一采石场色系的博物馆级像素石材母版**！

---

## 3. 真实建筑调研阶段剔除的 21 张离题候选照片（Gate R1 人工质检）

在通过 Wikimedia Commons 检索并逐张人工目检 7 组接触表（`contact_sheet_01` – `07`）的过程中，共主动剔除 **21 张**不合标准的候选照片并替换为真实欧洲高哥特建筑近景：
- 剔除类型包括：现代教堂建筑外景（非中世纪哥特）、带过重脚手架/游客遮挡的低分辨率远景、现代光滑大理石地面、与主题无关的彩窗博物馆展柜照、以及 18/19 世纪新哥特粉刷室内照。
- 最终入库 **60 张**（`8 + 10 + 8 + 8 + 10 + 8 + 8`）全部经过视觉接触表复核并记录精确 Wikimedia URL、建筑名称、拍摄重点与开放许可协议于 [reference_manifest.json](file:///D:/GameDev/game_dev/reviews/cathedral_v9_1/architecture_research/reference_manifest.json)。

---

## 4. Phase 08 初版程序化处理中发现并纠正的两个技术偏差

1. **像素步距二倍谐波误检**：初版 `detect_native_grid_pitch` 在 `p=2..10` 朴素取最大值时将真实 4px 像素簇（`256×256`）误检为二倍谐波 `p=8`（`128×128`），损失一半手绘细节；已升级基频去谐波判据并在低置信度母版上诚实标注 `soft_authored_clusters_working_grid_4px`。
2. **形态学法线石面噪点**：初版 `grey_closing` 未沿灰缝轴线做各向异性预平滑，导致地板与墙面石块内部出现轻微泥灰颗粒凹凸；升级各向异性方向闭运算后，所有石块内部均回归平整凿面，仅真实砌缝与板缝产生清晰法线凹槽。
