# Stage A — Gate A 验收总报告（原创骑士与双单手剑艺术母版）

- **项目阶段**：Combat Art Benchmark 01 — **Gate R 修订完成 + Stage A 艺术母版与规范交付（Gate A 验收）**
- **范围严守声明**：本轮严格停止于 **Gate A**，等待人工角色及武器美术验收；**未进入**完整 12 帧攻击绘制、未制作完整角色动作库、未增加其他武器族、未覆盖正式场景。
- **核心执行原则**：`Research before design` · `Weapon morphology before animation` · `Grip compatibility before asset reuse` · `Motion correctness before pixel rendering` · `Animation quality before combat VFX` · `Gameplay readability before visual spectacle`.

---

## 1. Gate R 七项审批修订完成核验（前置清理）

全部 7 项方法论修正与第 6 节机制纠正已完整落盘至 `research/combat/`，且 **100% 原样保留所有原始 1080p60 FFmpeg PNG 与 `ffprobe`/`MAD` 数据**，修改记录详见 [REVISION_LOG.md](../research/combat/REVISION_LOG.md)：
1. `RGB MAD` 降级定性为**画面视觉变化/视觉停顿观察指标**，不再等同于游戏内部逻辑 Hitstop；
2. 明确拆分**视频流时间量化精度（`±8.33 ms`）**与**动作阶段人工标注误差（`±16.7–50.0 ms`）**；
3. 严格三分**视觉特效覆盖范围**、**武器实际物理运动范围**与**游戏内部碰撞判定范围**；
4. 为全部 11 组实测序列标注起始状态（待机独立起手 / 连招中段 / 连招终结段 / 弹反派生），禁止跨状态直接换算倍率；
5. 纠正重武器防御泛化：*Blasphemous II* Veredicto 无格挡仅属特定商业玩法设计，不转化为本项目所有重武器的禁格挡规则；
6. 修正 36-tick 候选口径：`F05` 开启有效攻击前总计 **`15 ticks = 250.0 ms`**（含 `F00–F03` 蓄势 `13t` + `F04` 重心加速 `2t`），且 600 ms 仅作为 Stage B 三节奏候选（`~500/600/700 ms`）之一；
7. 所有未经 3D 模型与连续动作实测验证的物理参数、角度、刃长差与兼容等级均标为候选/估算/`null`。

---

## 2. Stage A 交付成果总览（A1–A5 + 第 5–7 节全覆）

### A1. 原创暗黑哥特骑士艺术母版与四视图（参考狂战士铠甲视觉骨架）
- **角色英雄艺术母版**：[knight_art_master_hero.png](character/knight_art_master_hero.png)
- **正面 / 侧面 / 背面 / 固定游戏镜头（3/4 斜俯）四视图**：[knight_turnaround_4views.png](character/knight_turnaround_4views.png)
- **板甲关节活动度（ROM）专项标注图**：[knight_joint_rom_annotations.png](character/knight_joint_rom_annotations.png)
- **美术核验结论**：
  - 成功融合《剑风传奇》狂战士铠甲的**锐利叠层锻铁板甲、棱角掠翼战盔、高挑精悍成人比例（~7.5–8 头身，严禁 Q 版）与残破垂坠大披风剪影**，同时保持 100% 原创哥特苦行骑士视觉身份（零复制狼齿面罩与斩龙巨剑）。
  - **材质与色彩严格达标**：哑光风化古旧锻铁（Weathered Gunmetal）+ 选择性冷银棱边高光 + 低饱和暗酒红（Muted Burgundy）残破披风与开衩战裙 + 极克制的古铜三叶胸扣，**零塑料反光、零浮夸巴洛克堆砌、零全身统一黑边**。
  - **动作活动度（ROM）结构内建**：右持剑臂采用紧凑 4 片缩进式叠层护肩（高举蓄力不穿盔），左肩高翼不对称护肩+暗红披风后摆不干涉挥臂，腋下/内肘/腕部/髋部/膝后均清晰留出深色柔韧锁甲活动槽，保障单手斜斩与 50° 胸前立刃的解剖合理性。

### A2. 64px / 80px / 96px 独立像素绘制对照与 Cathedral V7 阻塞说明
- **三档独立像素对照总板**：[pixel_scale_comparison_64_80_96.png](pixel_scale_study/pixel_scale_comparison_64_80_96.png)
- **原生 `1×` 透明像素图（严格零机械缩放，各档独立绘制并精确校准站立有效高度）**：
  - [knight_64px_1x.png](pixel_scale_study/knight_64px_1x.png)（精确有效站高 `64px`，`56×64` 有效像素，12 色，无纯黑描边）| [4× 审图版](pixel_scale_study/knight_64px_4x.png)
  - [knight_80px_1x.png](pixel_scale_study/knight_80px_1x.png)（精确有效站高 `80px`，`71×80` 有效像素，12 色，无纯黑描边）| [4× 审图版](pixel_scale_study/knight_80px_4x.png)
  - [knight_96px_1x.png](pixel_scale_study/knight_96px_1x.png)（精确有效站高 `96px`，`81×96` 有效像素，12 色，无纯黑描边）| [4× 审图版](pixel_scale_study/knight_96px_4x.png)
- **可编辑调色板与元数据**：[hd2d_palette.gpl](pixel_scale_study/sources/hd2d_palette.gpl) · [hd2d_palette.json](pixel_scale_study/sources/hd2d_palette.json) · [pixel_scale_metadata.json](pixel_scale_study/pixel_scale_metadata.json) · [build_pixel_scale_study.py](pixel_scale_study/sources/build_pixel_scale_study.py)
- **初步选型分析（仅基于当前工作室与模拟光照对照，非最终冻结）**：
  - `64px`：轮廓极利落且单帧工时最低，但手掌仅 `~5×5px`、剑刃仅 `2px`，难以支撑本轮 Sword A vs. Sword B 护弓空腔、血槽遮罩与锻造热传导的核心验证目标。
  - **`80px`（当前初步推荐候选）**：手掌 `~7×7px`、剑刃 `3px`，在“4 层倒 V 叠甲 + 清晰胸扣/锁甲关节 + 清晰单手握柄与双剑区分 + 合理逐帧精修工时”之间达到最佳 HD-2D 平衡点。
  - `96px`：视觉精细度直逼 *Blasphemous II*（5 层叠甲、锯齿盔翼、4px 双刃），血液与锻造视觉空间最充裕，但后续全动作库像素精修成本最高，且在固定镜头下是否略显偏大须由实机比例实拍决定。

> [!WARNING]
> **Cathedral V7 / CAM B / Mode C 实机比例验证阻塞说明（严格零伪造）**：
> 已在本地 C 盘常规目录及整个 D 盘完成遍历核查，均未发现现有的 `Cathedral V7` Godot 工程（`project.godot` / `*cathedral*` 无命中）。严格遵循审批指令，**绝不伪造实机场景截图**；对照板第 03 栏仅为明确标注的“非实机模拟暗哥特环境光预览”。**`64px / 80px / 96px` 的最终像素规格冻结必须等待挂载真实 Cathedral V7 工作区后，在 CAM B / Mode C 实机画面中完成最终比对确认。**

### A3. 双原创单手剑艺术母版、结构分析与持握/关键姿态组合
- **Sword A（忏悔十字骑士直剑）技术母版**：[sword_a_penitent_arming_master.png](weapons/sword_a_penitent_arming_master.png) | 可编辑源码：[sword_a_penitent_arming_master.svg](weapons/sword_a_penitent_arming_master.svg)
- **Sword B（修长微弧不对称护弓教会战剑）技术母版**：[sword_b_ecclesiastical_warsword_master.png](weapons/sword_b_ecclesiastical_warsword_master.png) | 可编辑源码：[sword_b_ecclesiastical_warsword_master.svg](weapons/sword_b_ecclesiastical_warsword_master.svg)
- **双剑写实概念同框对照（无文字材质母版）**：[dual_weapons_painted_concept.png](weapons/dual_weapons_painted_concept.png)
- **双武器 1:1 握持对齐结构、动态格挡接触区与血液/锻造分析图**：[dual_weapons_structure_and_grip_analysis.png](weapons/dual_weapons_structure_and_grip_analysis.png) | 可编辑源码：[dual_weapons_structure_and_grip_analysis.svg](weapons/dual_weapons_structure_and_grip_analysis.svg)
- **双武器与骑士实际持握组合图（含 1:1 站姿对比 + 右板甲手套特写）**：[knight_sword_a_vs_b_grip_comparison.png](combinations_and_poses/knight_sword_a_vs_b_grip_comparison.png)
- **待机 / 蓄力 / 斜下挥砍 / 格挡 四关键姿态对比与纯剪影检验**：
  - [combat_key_poses_4state_comparison.png](combinations_and_poses/combat_key_poses_4state_comparison.png)
  - [combat_key_poses_silhouette_check.png](combinations_and_poses/combat_key_poses_silhouette_check.png)
- **诚实审图检出项（移交 Stage B Blender Rig 重点校核）**：
  - 在 `combat_key_poses_4state_comparison.png` 下排 `2. WINDUP` 概念草图中，Sword B 护弓朝向略偏上后方；进入 Stage B 三维装配后，须在 `WeaponSocket` 严格锁定 Sword B **外弧单侧主切削刃全程对准斜斩切线方向**，并重点校验不对称护弓在 `F02–F03` 蓄力及 `P01–P05` 格挡帧中与右护腕/指节的零穿模间隙。

### A4 / A5 / 第 5–6 节：扩展 Weapon Profile、三级兼容规范、Stage B 实验预案与格挡/锻造机制
- **扩展候选 Weapon Profile（所有未建模物理字段严格保持 `null`）**：
  - [weapon_profile_sword_a.yaml](specs/weapon_profile_sword_a.yaml)
  - [weapon_profile_sword_b.yaml](specs/weapon_profile_sword_b.yaml)
- **三级动作兼容性规范（A / B / C 分级与诚实降级红线）**：[WEAPON_ANIMATION_FAMILY_SPEC.md](specs/WEAPON_ANIMATION_FAMILY_SPEC.md)
- **Stage B Blender 动作实验预案（`~500/600/700 ms`、四态独立验证、全连续轨迹地面净空、不预限局部适配幅度、先连续底稿后抽 12 帧）**：[STAGE_B_MOTION_EXPERIMENT_PLAN.md](specs/STAGE_B_MOTION_EXPERIMENT_PLAN.md)
- **完美格挡与武器锻造事件解耦规范（双窗口独立、禁长按无限完美格挡、双事件解耦、动态碰撞接触点、不擅定正式平衡数值）**：[PARRY_AND_FORGING_MECHANICS_SPEC.md](specs/PARRY_AND_FORGING_MECHANICS_SPEC.md)
- **资产来源、提示词与可编辑源文件清册**：[ASSET_PROVENANCE_AND_PROMPTS.md](ASSET_PROVENANCE_AND_PROMPTS.md)

---

## 3. Gate A 人工验收决策清单（本轮停止，等待人工审批）

请审阅上述全部视觉母版、像素选型对照与工程规范后，确认以下 5 项 Gate A 验收决策：

1. **原创哥特骑士设计审批（A1）**：是否批准当前以狂战士铠甲骨架为灵感、具备双翼尖盔、叠层锻铁板甲、不对称左高肩甲+暗酒红残破披风及清晰锁甲关节活动槽的原创骑士造型与四视图？
2. **双单手剑设计审批（A3）**：是否批准 **Sword A（对称十字骑士直剑）** 与 **Sword B（修长微弧不对称护弓教会战剑，候选 `+12%–18%` 刃长以 Stage B 单手操控合理性为准）** 的外观、护手与持握方案？
3. **像素规格方向与工作区挂载（A2）**：在当前 `64px / 80px / 96px` 独立绘制对照中，是否倾向以 **`80px`（或 `96px`）** 作为主候选，并提供 **Cathedral V7** Godot 项目目录路径以解除 CAM B / Mode C 实机比例验证阻塞？
4. **三级兼容与 Stage B 实验预案审批（A4 / 第 5 节）**：是否批准按 `STAGE_B_MOTION_EXPERIMENT_PLAN.md` 在 Stage B 开展 `~500ms / 600ms / 700ms` 平行测试、全连续轨迹地面避让检查与诚实 A/B 级定级？
5. **下一步放行指令**：获得 Gate A 批准及 Cathedral V7 场景路径后，方可进入 Stage B 三维模型与连续动作实验阶段（在此之前不制作正式 12 帧攻击贴图与批量武器帧）。
