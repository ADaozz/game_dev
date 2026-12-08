# Contact Sheets Index & Verification Log（纯视频 1080p60 FFmpeg 逐帧版）

本目录汇总 **P0 强制前置调研（Gate R）** 中通过 **原生 FFmpeg + FFprobe 逐帧解码与自动化质量门禁** 产出的全部纯净游戏画面 Contact Sheet（**零浏览器 / YouTube 播放器界面、零低清或低帧率片源**）。

---

## 1. 视频质量门禁与 FFmpeg 抽帧方法说明

1. **严格质量门禁（执行用户硬约束）**：
   - 在任何下载与抽帧前，使用 `yt-dlp` 预探测所有候选视频流的分辨率与帧率。
   - **准入门槛**：仅接受原生 `height >= 1080` 且 `fps >= 59.5` 的 H.264（`avc1`）纯视频流；**自动拒绝全部 `<1080p` 或 `<60fps` 的候选视频**（本轮共筛查并自动剔除 **9 条不达标视频**，完整记录见第 3 节与 [references_manifest.json](../references_manifest.json)）。
2. **原生逐帧提取与精确时间戳测量**：
   - 工具链：`Gyan.FFmpeg 9.1`（`ffmpeg.exe` / `ffprobe.exe`）+ `yt-dlp 2026.12.6` + `Python 3.14` / `Pillow 13.0`。
   - 仅截取 2–6 秒纯动作关键片段（共验证 13 条原生 `1920×1080 @ 59.94–60.00 fps` 片段），使用 `ffprobe -show_frames` 读取每一帧精确的 `best_effort_timestamp_time`（`pts_time`），再通过 `ffmpeg -fps_mode passthrough` 无插帧无丢帧提取单帧 PNG（11 个精细动作窗口）。
   - 对每个窗口内的战斗核心裁剪区逐帧计算相邻帧 **RGB 平均绝对差（MAD）**，**仅作为画面视觉变化与视觉停顿的观察指标**（不直接等同于游戏内部逻辑 Hitstop），同时辅助识别 UP 主人为解说定格帧（`MAD = 0.0`）。
   - 所有 7 张静态 PNG Contact Sheet 均由本代理通过多模态 `read_file` **逐张目视复核构图、裁剪完整性与角色/武器剪影可读性**（并已对 `CS-07` 完成二次裁剪校准，确保 *Blasphemous II* 后滑与 *Hollow Knight* 拼刀主体 100% 居中无裁切）。
3. **两层测量误差与观测边界声明（v2.1 修订，见 [REVISION_LOG.md](../REVISION_LOG.md)）**：
   - **视频流时间戳量化精度**：原生 59.94/60.00 fps 逐帧 `pts_time` 的半帧量化精度为 **`±0.5f = ±8.33–8.34 ms`**。
   - **动作阶段人工判定实际误差**：因动作起势、连招衔接与收招停止存在视觉过渡带，人工标注相界的实际误差保守估计为 **`±1–3f = ±16.7–50.0 ms`**，严禁将流时间量化精度直接等同于阶段标注误差。
   - **三范围与起始状态区分**：本表记录的弧线与闪光仅属**视觉特效/可见轮廓覆盖范围**（无法验证游戏内部碰撞 Hitbox），且各序列已标注所属起始状态（待机独立起手 / 连招中段 / 连招终结段 / 弹反派生），不跨起始状态直接横向换算倍率。
   - 对存在预告片剪辑切镜或解说定格的尾部区间（如 *Blasphemous II* Veredicto `f=116` 切镜、*Hades* Arthur Hit 3 `f=182` 定格），严格标注为未测得，绝不外推编造。

---

## 2. 7 组纯视频 1080p60 PNG Contact Sheet 清单（总计 74 帧）

机器可读精确帧级元数据（含每格 `frame`、`pts_s`、`delta_ms_pts`、`crop_mad` 与独立裁切帧路径）：[ffprobe_contact_sheets_metadata.json](ffprobe_contact_sheets_metadata.json)  
74 张独立纯净裁切关键帧便携目录：`research/combat/contact_sheets/frames/`

| ID | PNG Contact Sheet 文件 | 游戏与研究内容 | 来源视频（`ffprobe` 实测规格） | 面板数 | 尺寸 (px) | 关键实测亮点 |
|---|---|---|---|---:|---|---|
| **CS-01** | [cs_01_dead_cells_broadsword_1080p60.png](cs_01_dead_cells_broadsword_1080p60.png) | *Dead Cells* — Broadsword 重型双手剑 **Hit 2（连招中段）** | `lK0oNt-1M-E` (`0:53–0:56`)<br>`1920×1080 @ 59.94 fps` (`h264`) | 8 | `1988×824` | 贴地深蹲 (`+300.3ms`) → 暴击金弧 (`+400.4ms`, `MAD=21.5`) → 视觉停顿低谷 (`+450.5ms`, `MAD=2.8`，不直接等同逻辑 Hitstop) → 甩过左肩随动 → 收招（量级吻合 Wiki `0.75s`） |
| **CS-02** | [cs_02_dead_cells_shield_parry_1080p60.png](cs_02_dead_cells_shield_parry_1080p60.png) | *Dead Cells* — Ice Shield **盾反反应**与剪影遮挡反例 | `rTZYjQ5rXP8` (`2:11–2:15`)<br>`1920×1080 @ 59.94 fps` (`h264`) | 8 | `1988×824` | `f=149` 起为实机 60fps；`f=158` 证无提前闪光；`f=161–167`（约 `100ms`）视觉冰穹完全吞没玩家剪影（Stage H 避坑警告） |
| **CS-03** | [cs_03_hades_stygian_vs_arthur_1080p60.png](cs_03_hades_stygian_vs_arthur_1080p60.png) | *Hades* — 固定斜视角同槽位对比：Std 1H（首击）vs. Arthur 2H（Swing 1 命中后段 + Swing 3 终结段） | `k-pFhv3ucmg` (`1:24–1:28`, `10:53–10:57`)<br>`1920×1080 @ 60.00 fps` (`h264`) | 18 | `2192×1057` | Std 1H（视觉弧宽 `~1.3` 地砖）vs. Arthur Swing 1 完整收招 `533.3ms` + 墨黑→纯白反色视觉停顿（`f=014`, `MAD=0.1`）vs. Swing 3 视觉弧宽 `~2.8` 地砖（内部判定未直接验证） |
| **CS-04** | [cs_04_blasphemous2_ruego_al_alba_1080p60.png](cs_04_blasphemous2_ruego_al_alba_1080p60.png) | *Blasphemous II* — Ruego al Alba 均衡哥特单手剑（**Hit 2 连招中段** + **Hit 3 终结段**） | `DOfB48tK7qk` (`0:23–0:26`, Team17 官方)<br>`1920×1080 @ 60.00 fps` (`h264`) | 12 | `1988×1238` | Hit 2（连招中段）肩后平架 `133.4ms` → 命中闪白 `200.0ms` → 视觉低变化停顿 `6–8f`（`MAD 0.69→0.10`，仅作视觉观察指标）；Hit 3 完整直立收招 `533.3ms` |
| **CS-05** | [cs_05_blasphemous2_veredicto_heavy_1080p60.png](cs_05_blasphemous2_veredicto_heavy_1080p60.png) | *Blasphemous II* — Veredicto 头重战香炉（**待机独立重攻击**） | `ZbgVW7wGHP8` (`0:34–0:37`, Team17 官方)<br>`1920×1080 @ 60.00 fps` (`h264`) | 8 | `1988×824` | 待机起手双手宽握 → 下坠起摆 → `433.3ms` 单脚尖反弓峰值（不与连招中段 CS-04A 直接做倍率换算）→ `500ms` 过顶砸地 → `733ms+` 贴地重拖（`f=116` 预告切镜） |
| **CS-06** | [cs_06_blasphemous2_sarmiento_rapier_1080p60.png](cs_06_blasphemous2_sarmiento_rapier_1080p60.png) | *Blasphemous II* — Sarmiento & Centella（**弹反派生穿刺**） | `yh_rt-Fky0Y` (`0:38–0:42`, GameTrailers 官方)<br>`1920×1080 @ 60.00 fps` (`h264`) | 8 | `1988×824` | 双刃青十字弹反 (`+50ms`) → 交叉过顶架开 → 穿身残影 → 零月牙弧的纯水平视觉穿刺射线 (`+700ms`) → 锁肘弓步 |
| **CS-07** | [cs_07_parry_and_clash_gold_standard_1080p60.png](cs_07_parry_and_clash_gold_standard_1080p60.png) | **格挡与武器对撞双正例**：*Blasphemous II* 剑身格挡 vs. *Hollow Knight* 骨钉拼刀 | `V4qydQrgbu8` (`3:28–3:32`) & `QuNjs4bMO9I` (`0:14–0:20`)<br>均 `1920×1080 @ 60.00 fps` (`h264`) | 12 | `1988×1238` | B2：`100ms` 立刃 `50°` → `150ms` 刃前局部视觉光盾（主体 100% 清晰）→ `~14px` 后滑；HK：`MAD=0.0` 视觉停顿 + 锐利纯白接触 X 叉线（主体零遮挡，内部判定未验证） |

> **说明**：此前基于浏览器截屏的 6 份旧版 `cs_*.html` 已从本目录清除，确保 `contact_sheets/` 仅包含 **零界面、原生 1080p60 FFmpeg PNG** 成品；*Dead Cells* 两篇强制必读开发者文章（Thomas Vasseur 2018 / Joel Couture 2017）的官方管线图示已完整目视核验并归档记录于 [PRIMARY_SOURCES.md](../source_links/PRIMARY_SOURCES.md) 与 [references_manifest.json](../references_manifest.json)。

---

## 3. 自动拒绝的低分辨率 / 低帧率候选视频审计表（严格执行质量门禁）

以下 9 条候选视频经 `yt-dlp` 预探测后因最高视频流不满足 `>=1080p` 且 `>=60fps`（`>=59.5 fps`）而被**直接跳过，未下载、未抽帧、未参与任何时序分析**：

| YouTube ID | 所属游戏 | 标题 | 探测到的最高流规格 | 拒收原因 |
|---|---|---|---|---|
| `xqxHzr6SS0E` | *Dead Cells* | Dead Cells v34 - Balanced Blade Showcase! (5BC) | `720p @ 30 fps` | 分辨率与帧率均不达标 |
| `Ffo2CQo3vCI` | *Dead Cells* | 300% damage Balanced Blade Win (5BC) | `720p @ 59 fps` | 分辨率低于 `1080p` |
| `kBBMN_V7RKI` | *Hades* | Hades - Highlights from first run with Aspect of Arthur | `1080p @ 30 fps` | 帧率低于 `60 fps` |
| `YHHba7tDwaY` | *Hades* | Hades Gameplay 100% Escape (Aspect of Arthur, Switch) | `720p @ 30 fps` | 分辨率与帧率均不达标 |
| `pb-pQb_NJmA` | *Hades* | Hades (2018) - Aspect of Arthur Sword Gameplay | `720p @ 60 fps` | 分辨率低于 `1080p` |
| `2m_j6Ziz3vQ` | *Hollow Knight* | Hollow Knight - Pure Vessel (Radiant, Nail Only) | `1080p @ 30 fps` | 帧率低于 `60 fps` |
| `kHFN7pJ9iyk` | *Salt and Sanctuary* | Salt and Sanctuary: Parry | `720p @ 30 fps` | 分辨率与帧率均不达标 |
| `y-jd81oTHhc` | *Salt and Sanctuary* | Salt and Sanctuary - Episode 2 - Parry Paradise | `1080p @ 30 fps` | 帧率低于 `60 fps` |
| `pxYeE_2LrTU` | *Salt and Sanctuary* | Salt and Sanctuary – Experimenting with parries | `720p @ 30 fps` | 分辨率与帧率均不达标 |

---

## 4. 明确记录的剩余缺失项（零伪造声明）

1. **`hades.fandom.com/wiki/Stygian_Blade`**：访问时触发 HTTP 403 Cloudflare Turnstile 人机验证，按安全准则立即停止且未绕过；*Hades* 武器形态差异已由 `CS-03` 原生 1080p60 FFmpeg 逐帧分析完整实证（含 Standard 1H、Arthur Swing 1 全周期与 Arthur Swing 3）。
2. ***Dead Cells* Article 2 中 3 张 `static.dead-cells.com` 外链 GIF**：原网页加载失效（`0×0`），已登记未臆造。
3. **局部官方剪辑/解说截断**：*Blasphemous II* Veredicto 预告片在 `f=116` 处切换镜头，*Hades* Arthur Swing 3 在 `f=182` 处被 UP 主定格解说（均经 `MAD` 核实）；但 Arthur Swing 1 已在 `CS-03` 中排除了定格干扰并完整测得 `533.3 ms` 全周期收招。
4. **未抽帧补充作品**：*Hollow Knight* 已完成 1080p60 FFmpeg 实测并纳入 `CS-07`；*Salt and Sanctuary*（`tiACokeiUeQ` 通过 4K60 门禁但本轮优先聚焦核心三作与拼刀对照）、*The Last Faith*、*Octopath Traveler II* 保持为公开资料/文献参考，不编造逐帧数值。
5. **现有 Cathedral V7 / CAM B / Mode C 本地工程**：尚未绑定活动工作区，镜头精确投影与 `64px / 80px / 96px` 实机比对留待后续接入项目目录后在 Stage A 验证。
