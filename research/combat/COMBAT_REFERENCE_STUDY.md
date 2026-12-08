# Combat Reference Study — P0 强制前置调研总报告（v2.1 Gate R 审批修订版）

- **项目阶段**：Combat Art Benchmark 01 — **P0 强制前置调研（Gate R 有条件通过 · v2.1 修订归档）**
- **修订说明**：本版已全面落实 Gate R 审批意见第 2 节全部 7 项方法论修正及第 6 节格挡/锻造机制解耦要求，原始抽帧图像与 `ffprobe`/`MAD` 观测数据 100% 原样保留，详见 [REVISION_LOG.md](REVISION_LOG.md)。
- **文档索引**：
  - 调研修订日志（v2.0→v2.1）：[REVISION_LOG.md](REVISION_LOG.md)
  - 7 组纯视频 1080p60 PNG Contact Sheet 索引：[CONTACT_SHEETS_INDEX.md](contact_sheets/CONTACT_SHEETS_INDEX.md) | 帧级原始数据：[ffprobe_contact_sheets_metadata.json](contact_sheets/ffprobe_contact_sheets_metadata.json)
  - 来源与质量门禁清单：[references_manifest.json](references_manifest.json) | [PRIMARY_SOURCES.md](source_links/PRIMARY_SOURCES.md)
  - 跨游戏五类武器 16 维度对比分析：[weapon_motion_comparison.md](weapon_motion_comparison.md)
  - 16 维度逐帧运动学标注与候选蓝图：[KINEMATIC_ANNOTATIONS.md](motion_annotations/KINEMATIC_ANNOTATIONS.md)
  - 定量时序与 Stage B 候选假设：[TIMING_AND_CADENCE_ANALYSIS.md](timing_analysis/TIMING_AND_CADENCE_ANALYSIS.md) | [timing_data.json](timing_analysis/timing_data.json)

---

## 1. 方法论边界与 v2.1 关键修正摘要

1. **RGB MAD 观察边界（R1）**：战斗区相邻帧 `RGB MAD` 仅作**画面视觉变化与视觉停顿观察指标**，在无法读取游戏逻辑日志或源码的前提下，绝不直接等同于游戏内部逻辑 Hitstop。
2. **两层时间误差分离（R2）**：原生 59.94/60.00 fps 的视频流时间戳量化精度（`±0.5f = ±8.33–8.34 ms`）不等同于人工阶段边界判断误差（保守估为 `±1–3f = ±16.7–50.0 ms`）。
3. **三范围严格区分（R3）**：明确区分**视觉特效覆盖范围**、**武器实际物理运动范围**与**游戏内部碰撞判定范围**；视频帧无法直接验证商业游戏内部碰撞 Hitbox，故不宣称三者一致。
4. **起始状态独立归类（R4）**：明确区分**待机独立起手**（如 Veredicto `CS-05`）、**连招中段**（如 Broadsword Hit 2 `CS-01`、Ruego Hit 2 `CS-04A`）、**连招终结段**（如 Ruego Hit 3 `CS-04B`、Arthur Swing 3 `CS-03C`）与**弹反派生**（Sarmiento `CS-06`），严禁跨起始状态直接换算倍率。
5. **形态约束 vs. 商业机制取舍（R5）**：武器形态约束如何操作武器，但不绝对决定玩法机制；*Blasphemous II* 为 Veredicto 移除格挡属特定商业设计，**不得转化为本项目所有重武器不可格挡的普遍限制**。
6. **36-tick 候选前摇口径修正（R6）**：在 `600 ms / 36 ticks` 候选帧表中，`F05` 开启有效攻击前包含 `F00–F03` 蓄势（`13 ticks = 216.7 ms`）+ `F04` 重心加速（`2 ticks = 33.3 ms`），**合计 `15 ticks = 250.0 ms`**；且 `600 ms` 仅作为 Stage B 平行测试 `~500 ms / 600 ms / 700 ms` 的候选之一，不提前锁定。
7. **候选与估算标记原则（R7）**：一切未经 3D 模型与连续动作实测验证的质量、重心、转动惯量、攻击角度、刃长差与兼容等级，均严格标记为**候选/估算/null**。

---

## 2. 核心与补充研究对象实证摘要（保留全部原始观察）

- **Dead Cells（必读双文 + Wiki + `CS-01`/`CS-02`）**：3DS Max 低模骨骼 + `FBX Cruncher` 统一画布与接地原点 + 法线贴图；pose-to-pose“绝不在关键帧正中间插值”原则；Broadsword Hit 2（连招中段 `CS-01`）呈现贴地深蹲 → 前踏大弧 → `MAD=2.8` 视觉停顿低谷 → 甩过左肩惯性随动；Ice Shield（`CS-02`）证实接触前零提前闪光，同时暴露全屏冰穹遮挡主体剪影的反面教训。
- **Hades（`CS-03`）**：固定斜视角下同 Stygian Blade 槽位对比——Standard 1H（首击，视觉弧宽 `~1.3` 地砖）vs. Aspect of Arthur 2H（Swing 1 完整 `533.3 ms` 命中后段收招 + 墨黑涂抹→纯白反色视觉停顿帧；Swing 3 终结段视觉弧宽 `~2.8` 地砖），直接印证形态越界必须重构独立动作族。
- **Blasphemous II（`CS-04`/`CS-05`/`CS-06`/`CS-07A`）**：Ruego al Alba（均衡单手剑，`CS-04A` 连招中段观察到 `6–8f` 视觉低变化停顿，`CS-04B` 终结段 `533.3 ms` 直立收招）、Veredicto（待机独立重击，`CS-05` 呈双手宽握 + 重力起摆 + `433.3 ms` 单脚尖反弓 + 贴地重拖）、Sarmiento & Centella（弹反派生，`CS-06` 呈双刃交叉过顶架开 + 零月牙弧纯水平穿刺射线）以及 Ruego 剑身格挡（`CS-07A` 刃前局部视觉光盾 + `~14 px` 足部后滑，人物剪影 100% 清晰）。
- **Hollow Knight（`CS-07B` 1080p60 实测）**：Radiant Pure Vessel 拼刀呈 `MAD=0.0` 视觉停顿与极锐利纯白对角 X 叉接触闪光，主角剪影零遮挡（视觉涂抹覆盖清晰，内部碰撞 Hitbox 未直接验证）。
- **文献/美术补充**：*Salt and Sanctuary*（2D 类魂耐力与无盾招架）、*The Last Faith*（哥特暗调高光层次）、*Octopath Traveler II*（仅作 HD-2D 色簇、非 Q 版高辨识比例与 3D 环境融合参考）。

---

## 3. 五个强制核心问题精要回答（v2.1 校准版）

1. **什么决定武器如何被使用？** 五大物理与结构约束：质量分布与转动惯量（含不同转轴）、可用握柄长度与双/单手杠杆结构、主切削刃/穿刺尖几何、总长与全轨迹空间避让需求、护手结构与合法格挡接触区（同时承认玩法机制可在物理合理范围内做出差异化设计取舍）。
2. **为何不同武器不能简单共享动画或仅改播速？** 改变播速无法生成深蹲配重、双手杠杆、过肩惯性随动或线性刺击发力链，且会导致握持脱柄、腕部骨折与刃口方向违背。
3. **哪些结构可在同类武器间复用？** 同一物理兼容动作族（如 `sword_1h_balanced`）的人体核心运动链骨架、宏观阶段框架与单时间轴事件驱动管线。
4. **哪些变化触发动作调整（三级兼容体系）？** 建立 **A 级（完全复用人物帧与时序，仅重导武器资产）/ B 级（共享动作母版但需局部姿态、时序或人物帧适配）/ C 级（必须新建独立动作族）** 三级实测分级（详规见 Stage A 交付文档 `WEAPON_ANIMATION_FAMILY_SPEC.md`）。
5. **固定镜头 HD-2D 最优表现方式？** 3D 统一骨骼母版保证解剖/手剑贴合/深度遮挡/UV 遮罩，叠加主动像素簇精修消除闪烁；动作自身建立清晰的剪影与重心因果，**严禁依靠剑气、镜头抖动、Bloom 与 Hitstop 掩盖动作缺陷**；防御与锻造保持局部接触、动态接触点与零剪影遮挡。

---

## 4. Gate R 已批准概念方向与后续执行衔接

- **已获批概念方向（未锁定最终参数）**：Sword A（忏悔十字骑士直剑）、Sword B（修长微弧不对称护弓教会战剑，刃长增加 `12%–18%` 仅作候选）、基础动作族 `sword_1h_balanced`、候选 A 高位至低位单手斜斩、12 张正式攻击美术帧、8 张三段事件驱动完美格挡候选帧（独立普通/完美窗口、双事件解耦、动态接触点）。
- **已进入 Stage A 执行**：原创哥特骑士母版（参考《剑风传奇》格斯狂战士铠甲之视觉骨架、锐利叠层板甲与暗黑斗篷语言，保持原创与单手剑合理 ROM）+ `64px / 80px / 96px` 独立像素绘制对照 + 双单手剑艺术母版与扩展 Weapon Profile + 三级兼容规范 + Stage B 运动实验预案，完成至 **Gate A** 停止等待人工验收。
