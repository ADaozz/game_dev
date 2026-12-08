# Primary Sources & Open-Source Pipeline References（一手来源与质量审计清单）

本文件汇总 P0 强制前置调研阶段直接访问核验的一手开发者文章、官方演示录像、原生 `1080p60` FFmpeg 实测视频来源、游戏机制文档、开源 3D→2D 像素动画生产工具参考，以及完整的低质视频拒收与访问受限审计记录。

---

## 1. 核心研究对象一手来源（已全文直读 / FFmpeg 1080p60 实测）

### 1.1 Dead Cells（死亡细胞）
1. **Thomas Vasseur (2018-01-25)** — *Art Design Deep Dive: Using a 3D pipeline for 2D animation in Dead Cells* (Game Developer / Gamasutra)
   - URL: https://www.gamedeveloper.com/production/art-design-deep-dive-using-a-3d-pipeline-for-2d-animation-in-i-dead-cells-i-
   - 状态：**全文直读 + 7 张正文管线与关键帧图示视觉核验**（3DS Max 低模骨骼 `~50 px` 角色、自研 `FBX Cruncher GUI` `150×150` 画布与 `dx=-75, dy=-71` 接地锚点、pose-to-pose“绝不在关键帧正中间插值”原则、PNG + 法线贴图 + Toon Shader、3DS Max 时间轴快速返工、3D 降采样像素闪烁局限性）。
2. **Joel Couture (2017-07-07)** — *Designing each of the 50 weapons in Dead Cells to feel distinctive* (Game Developer，访谈 Steve Filby、引述 Sébastien Bénard 与 Thomas Vasseur)
   - URL: https://www.gamedeveloper.com/design/designing-each-of-the-50-weapons-in-i-dead-cells-i-to-feel-distinctive
   - 状态：**全文直读**（暴击 1 帧冻结 + 数十分之一秒减速 Hitstop 公式、后拉停顿 `+0.2s` 增重法、30–60 分钟 3D 返工对比 3–4 天纯手绘；3 张旧 `static.dead-cells.com` 外链 GIF 已失效，见第 4 节）。
3. **Dead Cells Official Wiki (`deadcells.wiki.gg`)** — 武器时序、破防（Breach）、僵直（Stagger）与盾牌数值
   - Rusty Sword: https://deadcells.wiki.gg/wiki/Rusty_Sword
   - Balanced Blade: https://deadcells.wiki.gg/wiki/Balanced_Blade
   - Broadsword: https://deadcells.wiki.gg/wiki/Broadsword
   - War Spear: https://deadcells.wiki.gg/wiki/War_Spear
   - Shields / Front Line Shield / Parry Shield / Cudgel: https://deadcells.wiki.gg/wiki/Shields | https://deadcells.wiki.gg/wiki/Front_Line_Shield | https://deadcells.wiki.gg/wiki/Parry_Shield | https://deadcells.wiki.gg/wiki/Cudgel
   - Mechanics / Melee Weapons: https://deadcells.wiki.gg/wiki/Mechanics | https://deadcells.wiki.gg/wiki/Melee_weapons
   - 状态：**全部 HTTP 200 直读提取精确数值**。
4. **原生 1080p60 FFmpeg 实测 — Broadsword 重剑 Hit 2（`CS-01`）**
   - URL: https://www.youtube.com/watch?v=lK0oNt-1M-E (*ALWAYS A GOOD CHOICE! - Dead Cells Broadsword Showcase - Ps5 Live*, `Daniel SaN`)
   - `ffprobe` 核验：`1920×1080 @ 59.94 fps` (`h264`, `0:53–0:56`, `f=070..118`)。
5. **原生 1080p60 FFmpeg 实测 — Ice Shield 盾反与遮挡反例（`CS-02`）**
   - URL: https://www.youtube.com/watch?v=rTZYjQ5rXP8 (*Dead Cells Complete Shields Guide*, `Disappointed Giant`)
   - `ffprobe` 核验：`1920×1080 @ 59.94 fps` (`h264`, `2:11–2:15`, `f=149..194`)。
6. **原生 1080p60 辅助勘察片段 — Balanced Blade**
   - URL: https://www.youtube.com/watch?v=FAVsYLn7A18 (`DocFirebird`, `ffprobe` 核验 `1920×1080 @ 60.00 fps`, `h264`, `0:25–0:31`)。

### 1.2 Hades（哈迪斯）
1. **原生 1080p60 FFmpeg 实测 — Standard 1H vs. Aspect of Arthur 2H（`CS-03`）**
   - URL: https://www.youtube.com/watch?v=k-pFhv3ucmg (*Hades: Stygian Blade Tutorial and Tips*, `Wyrds`)
   - `ffprobe` 核验：`1920×1080 @ 60.00 fps` (`h264`)，Courtyard Skelly 靶场清晰等距地砖网格；采样片段 `1:24–1:28`（Standard 1H `f=108..128`）与 `10:53–10:57`（Arthur Swing 1 全周期 `f=000..032` + Swing 3 `f=164..180`）。
2. **原生 1080p60 辅助勘察片段 — Aspect of Arthur 实战地牢核验**
   - URL: https://www.youtube.com/watch?v=cpnOOhSftGc (*YOU MAY BE USING THE SWORD WRONG... | Hades v1.37*, `sleet gaming`, `ffprobe` 核验 `1920×1080 @ 60.00 fps`, `h264`, `8:57–9:01`)。

### 1.3 Blasphemous / Blasphemous II（神之亵渎）
1. **Team17 官方 1080p60 实测 — Ruego al Alba 均衡单手剑（`CS-04`）**
   - URL: https://www.youtube.com/watch?v=DOfB48tK7qk (*Blasphemous II Weapon Showcase | Ruego Al Alba | The Praying Blade*)
   - `ffprobe` 核验：`1920×1080 @ 60.00 fps` (`h264`, `0:23–0:26`, Hit 2 `f=068..094` + Hit 3 全收招 `f=102..134`)。
2. **Team17 官方 1080p60 实测 — Veredicto 重型战香炉（`CS-05`）**
   - URL: https://www.youtube.com/watch?v=ZbgVW7wGHP8 (*Blasphemous II Weapon Showcase | Veredicto | The War Censer*)
   - `ffprobe` 核验：`1920×1080 @ 60.00 fps` (`h264`, `0:34–0:37`, `f=064..108`，预告于 `f=116` 切镜)。
3. **GameTrailers 官方 1080p60 实测 — Sarmiento & Centella 双持刺剑匕首（`CS-06`）**
   - URL: https://www.youtube.com/watch?v=yh_rt-Fky0Y (*Blasphemous 2 - Official Weapon Showcase Trailer (Sarmiento & Centella)*)
   - `ffprobe` 核验：`1920×1080 @ 60.00 fps` (`h264`, `0:38–0:42`, `f=094..178`)。
4. **原生 1080p60 实测 — Ruego al Alba 剑身精准格挡与后滑（`CS-07A`）**
   - URL: https://www.youtube.com/watch?v=V4qydQrgbu8 (*Parry Mechanics | Blasphemous 2*, `lowhound1`)
   - `ffprobe` 核验：`1920×1080 @ 60.00 fps` (`h264`, `3:28–3:32`, `f=075..141`)。

---

## 2. 补充研究对象（1080p60 实测 + 文献参考）

1. **Hollow Knight（Team Cherry）— 已升级为原生 1080p60 FFmpeg 实测（`CS-07B`）**
   - URL: https://www.youtube.com/watch?v=QuNjs4bMO9I (*Hitless Pure Vessel Parry Damage Only*, `Suscat`)
   - `ffprobe` 核验：`1920×1080 @ 60.00 fps` (`h264`, `0:14–0:20`, `f=277..322`)，直接实证骨钉对撞 `MAD=0.0` 冻结、纯白涂抹弧即 Hitbox 边界，以及极锐利接触点纯白 X 叉闪光。
2. **Sébastien Bénard (Deepnight)** — GDC 2019 演讲 *Dead Cells: What the F\*n!?* 与开源 Game Feel 演示库 `github.com/deepnight/gamefeel`。
3. **Blasphemous II Official Dev Diaries（Team17 / The Game Kitchen）** — EP05 *Designing Evil* & EP07 *Bringing the Pixel to Life*（阐述三武器形态差异与防御能力绑定决策）。
4. **Salt and Sanctuary（Ska Studios）** `[文献参考]` — 2D 类魂耐力承诺、单/双手武器权重分级及无盾立刃弹反体系（3 条低质视频被门禁剔除；`tiACokeiUeQ` 4K60 备选已探通但本轮未额外展开抽帧）。
5. **The Last Faith（Kumi Souls Games）** `[文献参考]` — 暗黑哥特像素动作武器轮廓可读性与血色反馈参考。
6. **Octopath Traveler II（Square Enix / Acquire）** `[仅作 HD-2D 美术融合参考]` — Unreal Engine 官方访谈（Masashi Takahashi / Keisuke Miyauchi）：角色头身比微调以提升动作表达、清晰像素色簇与低饱和 3D 环境点光源融合规范。

---

## 3. 开源动画生产工具与动作数据结构参考（满足第 1.2 节第 6 项）

| 工具 / 标准 | 适用环节 | 核心能力与数据结构借鉴价值 |
|---|---|---|
| **Blender + Rigify / Auto-Rig / Python Batch Exporter** | Stage B / E（统一动作母版与同步分层渲染） | 开源可控的 FK/IK 骨骼、足部接触约束、武器空物体挂点（`weapon_grip / blade_root / blade_tip / blade_edge / center_of_mass`）及多通道同步输出（Diffuse / Depth Occlusion / UV Mask / Normal Map / 3D 世界与局部姿态 JSON）。 |
| **Aseprite CLI + JSON Sprite Sheet Schema** | Stage F / I（像素精修与图集元数据） | 行业事实标准 JSON 格式（`frames[i].frame`, `spriteSourceSize`, `sourceSize`, `duration` 毫秒非均匀帧长、`meta.frameTags` 阶段标记、`meta.slices` 挂点/受击盒锚点），直接映射为本项目 `COMBAT_ANIMATION_SCHEMA.json` 上游输入。 |
| **Godot 4 `AnimationPlayer` + Single-Timeline Track / `Sprite3D` + `ShaderMaterial`** | Stage I / J（运行时单时间轴同步与遮罩着色） | 用单一 `AnimationPlayer`（或确定性 Fixed-Tick 状态机）同时驱动 `body` 帧索引、`weapon_front/back` 帧索引、武器 UV 遮罩与局部 3D `Area3D/ShapeCast3D` Hitbox 关键帧，根治多 `AnimatedSprite3D` 异步漂移。 |
| **FFmpeg / FFprobe + Python Pillow 自动化参考分析流水线** | P0 及后续新动作族扩展调研 | 本轮已落地验证的零 UI 1080p60 质量门禁 + `pts_time` + `RGB MAD` 顿帧自动检测脚本，后续扩展双手巨剑、长柄枪等动作族时可直接复用。 |

---

## 4. 低质视频拒收与访问受限审计表

### 4.1 自动拒绝的 `<1080p` / `<60fps` 候选视频（共 9 条，零下载零解析）
- `xqxHzr6SS0E`（*Dead Cells* Balanced Blade，`720p @ 30fps`）
- `Ffo2CQo3vCI`（*Dead Cells* Balanced Blade，`720p @ 59fps`）
- `kBBMN_V7RKI`（*Hades* Aspect of Arthur，`1080p @ 30fps`）
- `YHHba7tDwaY`（*Hades* Aspect of Arthur Switch，`720p @ 30fps`）
- `pb-pQb_NJmA`（*Hades* Aspect of Arthur，`720p @ 60fps`）
- `2m_j6Ziz3vQ`（*Hollow Knight* Pure Vessel，`1080p @ 30fps`）
- `kHFN7pJ9iyk`（*Salt and Sanctuary* Parry，`720p @ 30fps`）
- `y-jd81oTHhc`（*Salt and Sanctuary* Parry，`1080p @ 30fps`）
- `pxYeE_2LrTU`（*Salt and Sanctuary* Parry，`720p @ 30fps`）

### 4.2 访问受限与源站失效记录
| 目标资源 | URL | 状态 | 处理方式 |
|---|---|---|---|
| Hades Wiki (Fandom) | `https://hades.fandom.com/wiki/Stygian_Blade` | `HTTP 403` Cloudflare Turnstile 人机验证 | 遵守安全规范立即停止且未绕过；改以 `CS-03` 原生 1080p60 FFmpeg 逐帧实测替代。 |
| Dead Cells Article 2 外链 GIF ×3 | `https://static.dead-cells.com/data/presskit/gif/{IceBomb,0c5238ae_8368070,boss}.gif` | 源站图片失效（`0×0`） | 如实登记，未臆造画面。 |
| 现有 Cathedral V7 / CAM B / Mode C 本地文件 | 尚未绑定工作区路径 | 无活动工作区 | 留待 Gate R 后由人工或下一阶段接入项目工作区核验。 |
