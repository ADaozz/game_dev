# Stage A Asset Provenance, Generation Prompts & Editable Sources（资产来源、提示词与可编辑源文件清册）

本文件完整登记 Stage A 全部视觉母版、像素选型精灵、技术蓝图与规范文档的真实生产来源、使用模型/工具、参考图输入链路、完整提示词路径、可编辑源文件及上游异常审计记录（零隐瞒、零伪造）。

---

## 1. 上游生图通道审计记录（诚实记录）

| 通道 / 模型 | 测试结果 | 原因与处置方式 |
|---|---|---|
| Antigravity 内置 `image-generator` (`gemini-3.1-flash-image`) | `HTTP 503 UNAVAILABLE`（服务端无可用容量） | 遵循容量错误不盲目重试策略，按用户后续指令转入本地 `codex` CLI。 |
| Windows `codex.exe` (`0.165.0-alpha.1.2`) & WSL `codex` (`0.147.0`) 指定 `-m gpt-6.2-sol` | `HTTP 400 invalid_request_error` (`model_not_in_accessible_catalog`) | 当前登录的 ChatGPT 账号目录不开放 `gpt-6.2-sol`（经 `models_cache.json` 核验 WSL 账号可用旗舰为 `gpt-5.6-sol`）。 |
| **WSL `codex` (`0.147.0`) `-m gpt-5.6-sol` + 内置 `image_gen` 技能** | **成功运行（主力概念与独立像素底稿生成通道）** | 全程通过 `-i` 锁图保持骑士本体与双剑形态高度统一。注：首次提交持握对照图时因传入带有中文“血槽/血液”字样的 SVG 蓝图触发上游输入审核，改用无文字的双剑写实概念图 `dual_weapons_painted_concept.png` 后一次通过。 |
| **本地可编辑矢量 SVG + Headless Chrome 渲染** | **成功运行（双剑精准工程蓝图与结构分析）** | 保留 100% 可编辑 `.svg` 源码与 Python 生成脚本，确保护柄长度、对称性、截面与动态接触区零畸变。 |
| **Python 3.14 + Pillow 13.0 分通道 HD-2D 像素簇精修引擎** | **成功运行（64/80/96px 精确整数站高与调色板锁定）** | 严格独立处理三份不同像素预算的原稿（绝非对单张高清图机械缩放），锁定 17 色暗黑哥特调色板（零 `#000000` 统一黑边）。 |

---

## 2. 全部 Stage A 视觉资产溯源表

| 交付资产 | 生产方式 / 工具 | 视觉参考锚点 (`-i`) | 完整提示词 / 脚本源文件 | 关键可编辑源文件 |
|---|---|---|---|---|
| [knight_art_master_hero.png](character/knight_art_master_hero.png) (`1122×1402`) | WSL `codex` (`gpt-5.6-sol`) 内置 `image_gen` | 无（原创首发，参考《剑风传奇》狂战士铠甲骨架与叠层语言，严禁复制角色/面罩/斩龙剑） | [prompt_knight_hero.txt](character/prompt_knight_hero.txt) | 同左提示词 + 母版 PNG |
| [knight_turnaround_4views.png](character/knight_turnaround_4views.png) (`1672×941`) | WSL `codex` (`gpt-5.6-sol`) 内置 `image_gen` | `knight_art_master_hero.png` | [prompt_knight_turnaround.txt](character/prompt_knight_turnaround.txt) | 同左提示词 + 4 视图 PNG |
| [knight_joint_rom_annotations.png](character/knight_joint_rom_annotations.png) (`1672×1258`) | Python + Pillow 工程标注合成 | `knight_turnaround_4views.png` | `scratch/build_stage_a_annotations.py`（已同步源码说明） | 原四视图 PNG + 可调坐标标注脚本 |
| [sword_a_penitent_arming_master.png](weapons/sword_a_penitent_arming_master.png) (`1920×1080`) | 可编辑矢量 SVG + Headless Chrome | 无（原创对称十字骑士直剑） | [build_weapon_masters.py](weapons/build_weapon_masters.py) | **[sword_a_penitent_arming_master.svg](weapons/sword_a_penitent_arming_master.svg)** |
| [sword_b_ecclesiastical_warsword_master.png](weapons/sword_b_ecclesiastical_warsword_master.png) (`1920×1080`) | 可编辑矢量 SVG + Headless Chrome | 无（原创修长微弧不对称护弓教会战剑） | [build_weapon_masters.py](weapons/build_weapon_masters.py) | **[sword_b_ecclesiastical_warsword_master.svg](weapons/sword_b_ecclesiastical_warsword_master.svg)** |
| [dual_weapons_structure_and_grip_analysis.png](weapons/dual_weapons_structure_and_grip_analysis.png) (`1920×1080`) | 可编辑矢量 SVG + Headless Chrome | 1:1 对齐于 `WeaponSocket` 单手握持原点 | [build_weapon_masters.py](weapons/build_weapon_masters.py) | **[dual_weapons_structure_and_grip_analysis.svg](weapons/dual_weapons_structure_and_grip_analysis.svg)** |
| [dual_weapons_painted_concept.png](weapons/dual_weapons_painted_concept.png) | WSL `codex` (`gpt-5.6-sol`) 内置 `image_gen` | `sword_a_penitent_arming_master.png` + `sword_b_ecclesiastical_warsword_master.png` | [prompt_dual_weapons_painted.txt](weapons/prompt_dual_weapons_painted.txt) | 矢量 `.svg` 结构源 + 写实概念 PNG |
| [knight_sword_a_vs_b_grip_comparison.png](combinations_and_poses/knight_sword_a_vs_b_grip_comparison.png) (`1672×941`) | WSL `codex` (`gpt-5.6-sol`) 内置 `image_gen` | `knight_art_master_hero.png` + `dual_weapons_painted_concept.png` | [prompt_grip_comparison_v2.txt](combinations_and_poses/prompt_grip_comparison_v2.txt) | 同左提示词 + 持握对比 PNG |
| [combat_key_poses_4state_comparison.png](combinations_and_poses/combat_key_poses_4state_comparison.png) (`1672×941`) | WSL `codex` (`gpt-5.6-sol`) 内置 `image_gen` | `knight_art_master_hero.png` + `sword_a` + `sword_b` | [prompt_key_poses.txt](combinations_and_poses/prompt_key_poses.txt) | 同左提示词 + 四态 PNG |
| [combat_key_poses_silhouette_check.png](combinations_and_poses/combat_key_poses_silhouette_check.png) (`1672×1177`) | Python + Pillow 纯剪影阈值检验 | `combat_key_poses_4state_comparison.png` | `build_stage_a_annotations.py` | 四态原图 + 纯剪影对照图 |
| [knight_64px_1x.png](pixel_scale_study/knight_64px_1x.png) / `_4x.png` | **独立 64px 预算像素绘制** (`codex image_gen`) + 分通道整数网格精修 | `knight_art_master_hero.png` + `sword_a` | [prompt_pixel_64px.txt](pixel_scale_study/sources/prompt_pixel_64px.txt) | [raw_knight_64px_independent.png](pixel_scale_study/sources/raw_knight_64px_independent.png) · [hd2d_palette.gpl](pixel_scale_study/sources/hd2d_palette.gpl) · [build_pixel_scale_study.py](pixel_scale_study/sources/build_pixel_scale_study.py) |
| [knight_80px_1x.png](pixel_scale_study/knight_80px_1x.png) / `_4x.png` | **独立 80px 预算像素绘制** (`codex image_gen`) + 分通道整数网格精修 | `knight_art_master_hero.png` + `dual_weapons_painted_concept.png` | [prompt_pixel_80px.txt](pixel_scale_study/sources/prompt_pixel_80px.txt) | [raw_knight_80px_independent.png](pixel_scale_study/sources/raw_knight_80px_independent.png) · [hd2d_palette.gpl](pixel_scale_study/sources/hd2d_palette.gpl) · [build_pixel_scale_study.py](pixel_scale_study/sources/build_pixel_scale_study.py) |
| [knight_96px_1x.png](pixel_scale_study/knight_96px_1x.png) / `_4x.png` | **独立 96px 预算像素绘制** (`codex image_gen`) + 分通道整数网格精修 | `knight_art_master_hero.png` + `dual_weapons_painted_concept.png` | [prompt_pixel_96px.txt](pixel_scale_study/sources/prompt_pixel_96px.txt) | [raw_knight_96px_independent.png](pixel_scale_study/sources/raw_knight_96px_independent.png) · [hd2d_palette.gpl](pixel_scale_study/sources/hd2d_palette.gpl) · [build_pixel_scale_study.py](pixel_scale_study/sources/build_pixel_scale_study.py) |
| [pixel_scale_comparison_64_80_96.png](pixel_scale_study/pixel_scale_comparison_64_80_96.png) (`1920×1520`) | Python + Pillow 整数缩放与对照板排版 | `knight_{64,80,96}px_1x.png` | [build_pixel_scale_study.py](pixel_scale_study/sources/build_pixel_scale_study.py) | [pixel_scale_metadata.json](pixel_scale_study/pixel_scale_metadata.json) · [hd2d_palette.json](pixel_scale_study/sources/hd2d_palette.json) |

---

## 3. 原创性与版权安全声明

- **角色设计**：严格遵照用户指示，以《剑风传奇》（*Berserk*）格斯身穿狂战士铠甲的**锐利叠层暗铁板甲、棱角尖翼战盔轮廓、修长强悍战士比例与破旧大披风动势**作为视觉灵感骨架，但所有造型细节均为 **100% 原创暗黑哥特苦行游侠骑士**——未复制格斯本人五官、未复制“狂犬/暗兽”狼齿面罩、未采用“斩龙剑”巨型双手剑，并引入原创教会三叶铁扣、暗酒红开衩战裙与面向单手剑高活动度的不对称叠层右肩甲设计。
- **武器设计**：Sword A（忏悔十字骑士直剑）与 Sword B（修长微弧不对称护弓教会战剑）均为原创中世纪暗黑哥特军械造型，未复制任何商业游戏成品武器资产。
