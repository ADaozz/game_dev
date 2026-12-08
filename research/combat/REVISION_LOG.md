# P0 Gate R 调研修订日志（Revision Log — v2.0 → v2.1）

- **修订日期**：2026-12-08
- **修订触发**：Gate R 有条件通过审批意见（第 2 节 7 项方法论修正 + 第 6 节格挡/锻造机制解耦修正）
- **原始数据保留声明**：所有原始 1080p60 FFmpeg 抽帧图像（`contact_sheets/cs_01..cs_07*.png`、`contact_sheets/frames/*.png`）、原始 `ffprobe` 时间戳与 `RGB MAD` 观测数据（`contact_sheets/ffprobe_contact_sheets_metadata.json`）均 **100% 原样保留，未篡改任何一行原始观测记录**。本次修订仅修正口径归因、误差模型、对照维度与机制边界描述。

---

## 逐项修订清单（对应审批意见第 2 节 & 第 6 节）

| 编号 | 原 v2.0 报告存在的问题 | v2.1 修正后口径 | 受更新文件 |
|---|---|---|---|
| **R1** | 将战斗区相邻帧 `RGB MAD` 骤降直接等同于“数学实证游戏逻辑 Hitstop” | 明确将 `RGB MAD` 降为**“视觉变化与视觉停顿观察指标（Visual Change / Visual Pause Indicator）”**；声明在无引擎源码或帧级逻辑日志前提下，不得将画面像素低变化直接等同于游戏内部逻辑 Hitstop | `COMBAT_REFERENCE_STUDY.md`, `TIMING_AND_CADENCE_ANALYSIS.md`, `KINEMATIC_ANNOTATIONS.md`, `weapon_motion_comparison.md`, `CONTACT_SHEETS_INDEX.md`, `timing_data.json`, `references_manifest.json` |
| **R2** | 仅列出 60fps 视频时间量化精度（`±8.33 ms`），易与动作阶段人工标注边界误差混淆 | 显式拆分两层误差：（1）**视频流时间戳量化精度**（`±0.5f = ±8.33–8.34 ms`）；（2）**动作阶段人工判定实际误差**（因起势/收招边界存在主观可读性跨度，保守标为 `±1–3f = ±16.7–50.0 ms` 或按序列说明） | `TIMING_AND_CADENCE_ANALYSIS.md`, `CONTACT_SHEETS_INDEX.md`, `timing_data.json`, `references_manifest.json`, `COMBAT_REFERENCE_STUDY.md` |
| **R3** | 部分表述将视觉刀弧/涂抹（Smear）直接称为“等价于 Hitbox 空间边界”或“标定真实判定” | 严格三分：**视觉特效覆盖范围（Visual VFX Envelope）**、**武器实际运动范围（Physical Weapon Motion Sweep）**、**游戏内部碰撞判定范围（Internal Collision Hitbox）**；无内部引擎判定数据时明确标注“内部判定未直接验证，仅能观察视觉覆盖范围” | `COMBAT_REFERENCE_STUDY.md`, `weapon_motion_comparison.md`, `KINEMATIC_ANNOTATIONS.md`, `TIMING_AND_CADENCE_ANALYSIS.md` |
| **R4** | 将不同起始状态的动作直接对比（例如将待机起手的 Veredicto 蓄力与连招中段 Ruego Hit 2 直接做倍数比较） | 为所有实测序列补全 **`attack_context`（待机独立起手 / 连招中段 / 连招终结段 / 弹反派生）** 标签，严禁跨起始状态直接横向换算倍率；明确标注 Veredicto (`CS-05`) 为待机起手重击、Ruego (`CS-04A`) 为连招中段 Hit 2、`CS-04B` 为连招终结 Hit 3、Broadsword (`CS-01`) 为连招中段 Hit 2 | `TIMING_AND_CADENCE_ANALYSIS.md`, `weapon_motion_comparison.md`, `COMBAT_REFERENCE_STUDY.md`, `timing_data.json`, `CONTACT_SHEETS_INDEX.md` |
| **R5** | 将 *Blasphemous II* Veredicto 取消格挡的特定商业设计直接泛化为重型/头重武器的普遍物理禁令 | 明确区分**物理形态约束**（高转动惯量提升立刃耗时与惯性负担）与**商业游戏特定机制取舍**（Veredicto 无格挡是 *Blasphemous II* 的玩法取舍，不转化为本项目所有重武器不可格挡的硬限制） | `COMBAT_REFERENCE_STUDY.md`, `weapon_motion_comparison.md`, `KINEMATIC_ANNOTATIONS.md` |
| **R6** | 将 36-tick 候选时序中 `F00–F03` 的 `13 ticks (216.7 ms)` 笼统表述为完整攻击前摇，漏计 `F04` 重心加速过渡帧（`2 ticks`） | 修正口径：`F05` 开启有效攻击前总计 **`15 ticks = 250.0 ms`**（其中 `F00–F03` 蓄力蓄势 `13 ticks = 216.7 ms`，`F04` 重心转移与加速启动 `2 ticks = 33.3 ms`）；同时将 `600 ms / 36 ticks` 降级标明为 **Stage B 三节奏候选之一（`~500ms / 600ms / 700ms`）**，取消“仅限 ±1 tick 微调”的过早限制 | `TIMING_AND_CADENCE_ANALYSIS.md`, `COMBAT_REFERENCE_STUDY.md`, `KINEMATIC_ANNOTATIONS.md`, `timing_data.json` |
| **R7** | 部分描述对单手剑刃长差（`12%–18%`）、斜斩角度（`35°–45°`）及兼容级别语气偏锁定 | 所有未经 3D 模型与连续动作实测验证的重量、重心、转动惯量、攻击角度、刃长差与兼容等级统一标为 **`[候选 / 估算 / 待 Stage B 实测验证]`**，物理字段保持 `null`；同时同步引入 **第 6 节格挡与锻造解耦规则**（独立普通格挡/完美格挡窗口、禁止长按无限维持完美格挡、完美格挡与武器锻造分属两个独立战斗事件、接触点由实际碰撞提供而非写死剑刃中部） | `COMBAT_REFERENCE_STUDY.md`, `TIMING_AND_CADENCE_ANALYSIS.md`, `KINEMATIC_ANNOTATIONS.md`, `weapon_motion_comparison.md`, `timing_data.json` |
