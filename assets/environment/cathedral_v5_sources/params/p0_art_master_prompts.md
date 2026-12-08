# Cathedral HD-2D Benchmark V5 — P0 Art Master Candidate Prompts（修订版 v4 · 全 6 组候选完整归档）

> **当前优先测试模型（暂未永久锁定）**：`APIYI / gpt-image-2.6-sunburst`（`/v1/images/generations`，`1024×1024`，`quality: high`，`output_format: png`）  
> **物理尺度与目标网格（6 组完全统一，确保公平横向对比）**：`4.0 × 4.0 m` · **`384 × 384`（`96 px/m`）**  
> **状态**：
> - `Wall C v2`：有条件通过标杆验证，冻结为当前墙面候选基线（保留原图不覆写）
> - `Floor A v2`：保留为地面候选（保留原图不覆写）
> - 本轮串行生成剩余 4 组差异化候选：**Floor B（优先）→ Wall A → Wall B → Floor C**

---

## 本轮新增 4 组差异化候选（全部前置开篇艺术总纲 + HD-2D 强化词 + 专项强化词 + 统一负面约束）

### 1. [PRIORITY] Floor Candidate B — 规整庄严的仪典石板与克制几何镶边 (`v5_floor_cand_B_ceremonial`)
- **艺术定位**：教堂主通道与祭坛区域候选核心基准——庄严、静谧而克制精致的宗教建筑石工（`quietly luxurious ecclesiastical stonework`），大块平展磨平的仪典石灰岩石板与克制窄条框石/角石形成清晰可读的俯视/高角度斜视角建筑铺装秩序，彻底区分于竖向石墙。

```text
Prioritize artistic authorship over physical realism.
The objective is not to reproduce a photograph of medieval stone, but to deliberately reinterpret medieval stone through the refined pixel-art visual language of a premium Japanese HD-2D RPG.
The material must retain its artistic identity at both normal gameplay distance and close inspection. Detail density alone is not quality. Visual hierarchy, intentional pixel clusters, material identity, architectural craftsmanship and coherent color relationships are the primary quality criteria.

ART DIRECTION — PREMIUM HD-2D ENVIRONMENT:
- Octopath Traveler II environment art direction, Japanese HD-2D RPG craftsmanship.
- Deliberately authored pixel-art surfaces, not downsampled photorealistic PBR textures.
- Painterly stylization with controlled realism and architectural believability.
- Intentional pixel clusters with clean silhouettes and meaningful color transitions.
- Selective pixel-level highlights and carefully placed shadow accents.
- Subtle hue-shifting between mineral colors, rather than monochromatic brightness variation.
- Strong macro readability, handcrafted meso details, restrained micro texture.
- Visually rich but not visually noisy.
- Preserve quiet surface areas to establish contrast with detailed weathered regions.
- Every pixel cluster should communicate material, structure, age or craftsmanship.
- Designed for an elevated three-quarter-view HD-2D gameplay camera, not merely for close-up texture inspection.
- Premium handcrafted JRPG environment asset quality, with a coherent visual language across architecture and props.

MATERIAL & FLOOR SPECIALIZATION:
- Centuries-old ceremonial cathedral pavement, shaped by generations of human foot traffic.
- Broad, flattened and gently worn stone surfaces with understated mineral variation.
- Smooth worn centers contrasted with localized chipped edges and accumulated dust in joints.
- Subtle abrasion patterns and softened stone contours instead of wall-like exfoliation.
- Deliberate medieval architectural paving rhythm and restrained geometric elegance.
- Low-contrast neighboring slabs with rich internal pixel-cluster variation.
- Readable large-scale paving structure under an elevated gameplay camera.
- Clearly distinguishable from vertical masonry textures.
- Solemn, aged and quietly luxurious ecclesiastical stonework.

PAVING STRUCTURE (4m x 4m physical coverage @ 96 px/m, 384x384 native grid):
- Formal Gothic cathedral ceremonial paving combining broad square and large rectangular dressed limestone flagstones framed by narrower recessed stone border strips and subtle architectural corner keystones.
- Coherent, dignified geometric symmetry and paving cadence suitable for a grand nave walkway and sanctuary floor.
- Recessed dusty muted grey-brown floor joints with settled dust and fine grit; softened worn slab edges shaped by centuries of footfall.
- Controlled variation so no single flashy signature stone creates obvious periodic tiling spots across a 20m expanse.

COLOR AND VALUE:
- Solemn medium-dark neutral cathedral limestone with refined cool slate-grey, neutral mineral grey, and subtle muted warm stone hue-shifting across slabs and border trim.
- Harmonious low luminance jump between neighboring slabs while keeping clear crisp readability of the architectural framing bands.
- Strictly neutral-cool ecclesiastical stonework: NO dominant purple tint, NO muddy brown wash, NO bright white or pale sandy ivory.

LIGHTING AND OUTPUT:
- Pure base-color orthographic top-down horizontal floor material reference.
- Uniform neutral diffuse exposure across all four quadrants.
- Seamless periodic tiling across all four boundaries, square full-bleed texture only.

STRICT NEGATIVE CONSTRAINTS:
No photorealistic texture downsampling, generic realistic PBR appearance, plastic surfaces, ceramic tiles, rubber-like edges, muddy oil painting, palette-knife smears, repetitive wavy erosion, camouflage patches, random procedural noise, excessive dithering, artificial sharpening, uniform micro-details, continuous bright bevel outlines, thick black mortar lines, exaggerated cracks, checkerboard color distribution, repetitive signature stones, monochromatic muddy grey, excessive purple tint, mobile-game texture appearance, generic procedural dungeon assets, Minecraft-like blocks, or simplistic retro 16-bit tilesets.
No baked directional lighting, baked specular reflections, exaggerated ambient occlusion, perspective distortion, cinematic effects, or post-processing.
No objects, text, borders, labels or presentation boards.
```

---

### 2. Wall Candidate A — 平整厚重的沉积层理砌石 (`v5_wall_cand_A_sedimentary`)
- **艺术定位**：厚重沉稳的高哥特规整方石，核心视觉语言为**相对平整的大块石面 + 清晰水平的地质沉积层理色带 + 冷青灰/中性矿石微色相偏移**，彻底消除波浪形油画刮刀感。

```text
Prioritize artistic authorship over physical realism.
The objective is not to reproduce a photograph of medieval stone, but to deliberately reinterpret medieval stone through the refined pixel-art visual language of a premium Japanese HD-2D RPG.
The material must retain its artistic identity at both normal gameplay distance and close inspection. Detail density alone is not quality. Visual hierarchy, intentional pixel clusters, material identity, architectural craftsmanship and coherent color relationships are the primary quality criteria.

ART DIRECTION — PREMIUM HD-2D ENVIRONMENT:
- Octopath Traveler II environment art direction, Japanese HD-2D RPG craftsmanship.
- Deliberately authored pixel-art surfaces, not downsampled photorealistic PBR textures.
- Painterly stylization with controlled realism and architectural believability.
- Intentional pixel clusters with clean silhouettes and meaningful color transitions.
- Selective pixel-level highlights and carefully placed shadow accents.
- Subtle hue-shifting between mineral colors, rather than monochromatic brightness variation.
- Strong macro readability, handcrafted meso details, restrained micro texture.
- Visually rich but not visually noisy.
- Preserve quiet surface areas to establish contrast with detailed weathered regions.
- Every pixel cluster should communicate material, structure, age or craftsmanship.
- Designed for an elevated three-quarter-view HD-2D gameplay camera, not merely for close-up texture inspection.
- Premium handcrafted JRPG environment asset quality, with a coherent visual language across architecture and props.

MATERIAL & WALL SPECIALIZATION:
- Monumental medieval ecclesiastical masonry with a sense of architectural weight and centuries of accumulated history.
- Broad, confident pixel clusters describing flat, heavy dressed sedimentary limestone surfaces.
- Selective stepped mineral contours and localized weathering, rather than uniform wavy erosion.
- Natural horizontal sedimentary bedding strata and quiet mineral layering as the defining meso structure, interrupted only subtly by restrained stonecraft marks.
- Visually distinct intact smooth blocks, lightly layered blocks, and selectively weathered stones — keep majority of faces planar, heavy and calm rather than heavily chipped everywhere.
- Broken, discontinuous edge accents instead of continuous outlines.
- Subtle cool slate-grey, blue-grey mineral stone, neutral limestone grey and muted earthy undertones.
- Mortar integrated naturally into the masonry rather than outlined as a dark grid.
- Large-scale architectural rhythm with understated individual stone variation.

MASONRY STRUCTURE (4m x 4m physical coverage @ 96 px/m, 384x384 native grid):
- Classic staggered running bond of 7-8 coherent horizontal masonry courses with moderately sized rectangular blocks and naturally varied block lengths.
- Never use vertically aligned stacked grid joints.
- Crisp angular dressed stone corners with only localized subtle edge chips on selected blocks.
- Controlled variation so no single oversized signature block stands out repetitively when tiled 5x5.

COLOR AND VALUE:
- Solemn medium-dark Gothic sedimentary limestone.
- Restrained cool slate-grey and cool mineral grey balanced with neutral warm-grey sedimentary streaks (NO muddy warm-brown bias, NO dominant purple tint, NO pale bright ivory).
- Organic non-repeating mineral hue distribution across blocks; never checkerboard alternation.

LIGHTING AND OUTPUT:
- Pure base-color orthographic front-facing vertical wall material reference.
- Uniform neutral diffuse exposure across all four quadrants.
- Seamless periodic tiling across all four boundaries, square full-bleed texture only.

STRICT NEGATIVE CONSTRAINTS:
No photorealistic texture downsampling, generic realistic PBR appearance, plastic surfaces, ceramic tiles, rubber-like edges, muddy oil painting, palette-knife smears, repetitive wavy erosion, camouflage patches, random procedural noise, excessive dithering, artificial sharpening, uniform micro-details, continuous bright bevel outlines, thick black mortar lines, exaggerated cracks, checkerboard color distribution, repetitive signature stones, monochromatic muddy grey, excessive purple tint, mobile-game texture appearance, generic procedural dungeon assets, Minecraft-like blocks, or simplistic retro 16-bit tilesets.
No baked directional lighting, baked specular reflections, exaggerated ambient occlusion, perspective distortion, cinematic effects, or post-processing.
No objects, text, borders, labels or presentation boards.
```

---

### 3. Wall Candidate B — 古修道院手工凿面与局部侵蚀 (`v5_wall_cand_B_abbey_chiseled`)
- **艺术定位**：更具中世纪古修道院手工石工雕刻痕迹——明显的石匠点凿/斜凿几何平面色簇、局部风化剥落与风蚀凹坑（严格局部聚集，与完整石块形成清晰对比）、有机变化的行高与冷暖矿石色相偏移。

```text
Prioritize artistic authorship over physical realism.
The objective is not to reproduce a photograph of medieval stone, but to deliberately reinterpret medieval stone through the refined pixel-art visual language of a premium Japanese HD-2D RPG.
The material must retain its artistic identity at both normal gameplay distance and close inspection. Detail density alone is not quality. Visual hierarchy, intentional pixel clusters, material identity, architectural craftsmanship and coherent color relationships are the primary quality criteria.

ART DIRECTION — PREMIUM HD-2D ENVIRONMENT:
- Octopath Traveler II environment art direction, Japanese HD-2D RPG craftsmanship.
- Deliberately authored pixel-art surfaces, not downsampled photorealistic PBR textures.
- Painterly stylization with controlled realism and architectural believability.
- Intentional pixel clusters with clean silhouettes and meaningful color transitions.
- Selective pixel-level highlights and carefully placed shadow accents.
- Subtle hue-shifting between mineral colors, rather than monochromatic brightness variation.
- Strong macro readability, handcrafted meso details, restrained micro texture.
- Visually rich but not visually noisy.
- Preserve quiet surface areas to establish contrast with detailed weathered regions.
- Every pixel cluster should communicate material, structure, age or craftsmanship.
- Designed for an elevated three-quarter-view HD-2D gameplay camera, not merely for close-up texture inspection.
- Premium handcrafted JRPG environment asset quality, with a coherent visual language across architecture and props.

MATERIAL & WALL SPECIALIZATION:
- Monumental medieval abbey masonry with tangible medieval hand-craftsmanship and centuries of weathered character.
- Broad, confident pixel clusters capturing hand-hewn chiseled stone facets, dressed margin borders, and localized stone erosion.
- Selective stepped mineral contours and concentrated localized weathering (chipped corners, weathered spalling ledges, tiny erosion hollows on selected aged blocks) contrasted deliberately against calmer intact blocks.
- Natural stone structure interrupted by restrained hand-chisel tool marks rather than wavy smears.
- Broken, discontinuous selective edge highlights instead of continuous bright outlines.
- Subtle cool slate-grey, cool-neutral mineral grey, muted warm weathered taupe-stone and restrained earthy mortar undertones.
- Mortar integrated organically into weathered masonry joints with subtle recessed pockets rather than a dark uniform grid.
- Large-scale architectural rhythm with understated organic variation in course height and stone width.

MASONRY STRUCTURE (4m x 4m physical coverage @ 96 px/m, 384x384 native grid):
- Classic staggered running bond of 6-7 hand-dressed abbey stone courses with moderate organic variation in block width and subtle course height variation.
- Never use vertically aligned stacked grid joints.
- Clean chiseled stone profiles (NOT cartoonish rounded pillows) with selective localized corner damage.
- No prominent repeating landmark stone that betrays 5x5 tiling.

COLOR AND VALUE:
- Solemn medium-dark medieval abbey limestone.
- Crisp cool-grey and mineral slate tones balanced organically with subtle weathered warm limestone pockets (NO muddy brown wash, NO dominant purple cast, NO bright pastel tones).
- Coherent value range across neighboring blocks with non-repeating organic mineral color shifts.

LIGHTING AND OUTPUT:
- Pure base-color orthographic front-facing vertical wall material reference.
- Uniform neutral diffuse exposure across all four quadrants.
- Seamless periodic tiling across all four boundaries, square full-bleed texture only.

STRICT NEGATIVE CONSTRAINTS:
No photorealistic texture downsampling, generic realistic PBR appearance, plastic surfaces, ceramic tiles, rubber-like edges, muddy oil painting, palette-knife smears, repetitive wavy erosion, camouflage patches, random procedural noise, excessive dithering, artificial sharpening, uniform micro-details, continuous bright bevel outlines, thick black mortar lines, exaggerated cracks, checkerboard color distribution, repetitive signature stones, monochromatic muddy grey, excessive purple tint, mobile-game texture appearance, generic procedural dungeon assets, Minecraft-like blocks, or simplistic retro 16-bit tilesets.
No baked directional lighting, baked specular reflections, exaggerated ambient occlusion, perspective distortion, cinematic effects, or post-processing.
No objects, text, borders, labels or presentation boards.
```

---

### 4. Floor Candidate C — 冷青灰变质板岩与细腻层状矿物结构 (`v5_floor_cand_C_blue_slate`)
- **艺术定位**：完全区别于石灰岩（Floor A/B）的真实冷青灰变质板岩铺地——大片平展耐磨的深冷青灰/铁灰板岩石板、细腻层状劈理矿物色带、极克制的石英微丝脉络、长期行走磨平的柔和表面与深暗积尘缝隙，零紫色偏色。

```text
Prioritize artistic authorship over physical realism.
The objective is not to reproduce a photograph of medieval stone, but to deliberately reinterpret medieval stone through the refined pixel-art visual language of a premium Japanese HD-2D RPG.
The material must retain its artistic identity at both normal gameplay distance and close inspection. Detail density alone is not quality. Visual hierarchy, intentional pixel clusters, material identity, architectural craftsmanship and coherent color relationships are the primary quality criteria.

ART DIRECTION — PREMIUM HD-2D ENVIRONMENT:
- Octopath Traveler II environment art direction, Japanese HD-2D RPG craftsmanship.
- Deliberately authored pixel-art surfaces, not downsampled photorealistic PBR textures.
- Painterly stylization with controlled realism and architectural believability.
- Intentional pixel clusters with clean silhouettes and meaningful color transitions.
- Selective pixel-level highlights and carefully placed shadow accents.
- Subtle hue-shifting between mineral colors, rather than monochromatic brightness variation.
- Strong macro readability, handcrafted meso details, restrained micro texture.
- Visually rich but not visually noisy.
- Preserve quiet surface areas to establish contrast with detailed weathered regions.
- Every pixel cluster should communicate material, structure, age or craftsmanship.
- Designed for an elevated three-quarter-view HD-2D gameplay camera, not merely for close-up texture inspection.
- Premium handcrafted JRPG environment asset quality, with a coherent visual language across architecture and props.

MATERIAL & FLOOR SPECIALIZATION:
- Centuries-old sanctuary pavement crafted from genuine metamorphic blue-grey slate flagstones — geologically and visually distinct from limestone floors (NOT a recolor of Floor A).
- Broad, flattened, smooth foot-worn slate surfaces featuring delicate laminated mineral cleavage layers, subtle planar stepped slate ledges smoothed down by generations of footsteps, and occasional fine pale mineral veins.
- Smooth worn centers contrasted with localized finely splintered slate edges and dark compacted dust in recessed joints.
- Subtle abrasion patterns and softened slate contours instead of chunky wall-like limestone exfoliation.
- Deliberate medieval architectural paving rhythm with solemn, quiet tonal restraint.
- Low-contrast neighboring slate slabs with rich internal cool-mineral pixel-cluster variation.
- Readable large-scale paving structure under an elevated gameplay camera.
- Clearly distinguishable from vertical masonry textures.
- Solemn, ancient, cool-toned ecclesiastical stonework.

PAVING STRUCTURE (4m x 4m physical coverage @ 96 px/m, 384x384 native grid):
- Broad staggered rectangular metamorphic slate flagstones arranged in dignified cathedral paving courses (large architectural proportions with secondary rectangular slabs — never stacked grids, never tiny puzzle squares, never a rotated wall).
- Tight recessed charcoal-slate dusty joints with subtle natural grit and softened worn edges.
- Balanced slab variety without any overly distinctive single slab causing visible 5x5 tiling periodicity.

COLOR AND VALUE:
- Solemn medium-dark cool blue-grey metamorphic slate.
- Nuanced hue-shifting across deep cool blue-charcoal crevices, cool iron-slate midtones, muted pewter-cyan mineral strata, and rare restrained warm-olive or iron-rust mineral traces (STRICTLY NO dominant purple/violet tint, NO muddy brown wash, NO bright chalky grey).
- Cohesive low-contrast tonal family across adjacent slabs so characters and stained-glass lighting pop cleanly on top.

LIGHTING AND OUTPUT:
- Pure base-color orthographic top-down horizontal floor material reference.
- Uniform neutral diffuse exposure across all four quadrants.
- Seamless periodic tiling across all four boundaries, square full-bleed texture only.

STRICT NEGATIVE CONSTRAINTS:
No photorealistic texture downsampling, generic realistic PBR appearance, plastic surfaces, ceramic tiles, rubber-like edges, muddy oil painting, palette-knife smears, repetitive wavy erosion, camouflage patches, random procedural noise, excessive dithering, artificial sharpening, uniform micro-details, continuous bright bevel outlines, thick black mortar lines, exaggerated cracks, checkerboard color distribution, repetitive signature stones, monochromatic muddy grey, excessive purple tint, mobile-game texture appearance, generic procedural dungeon assets, Minecraft-like blocks, or simplistic retro 16-bit tilesets.
No baked directional lighting, baked specular reflections, exaggerated ambient occlusion, perspective distortion, cinematic effects, or post-processing.
No objects, text, borders, labels or presentation boards.
```

---

## 独立环境叙事资产草案（待本轮 6 组墙地选型完成后再审阅/生成）：独立多尺度苔藓图集 (`v5_moss_colony_atlas`)

> **工程架构原则**：不把大型苔藓直接烘焙进 `4×4 m` 基础石墙贴图（防止每 4m 周期性重复），而是制作**独立透明底（或掩码可分离）的多尺度苔藓群落图集**，在引擎中通过 **独立 Decal 贴花 + World-Space 共享灰缝遮罩** 按建筑环境逻辑控制位置、尺寸与湿度渐变。
>
> **初始 5 级物理尺度候选**（最终依据实机游戏镜头调整）：
> - 微型苔藓（`2–8 cm`）：近景石缝细节
> - 小型苔藓簇（`15–30 cm`）：普通墙砖边缘
> - 中型苔藓簇（`40–80 cm`）：正常游戏镜头下的主要可读细节
> - 大型苔藓群落（`1–2 m`）：墙角、墙根、潮湿毛细区
> - 垂直生长带（`2–3 m`）：窗台下方、水渍流痕区、废弃角落

```text
Prioritize artistic authorship over physical realism.
The objective is not to reproduce a photograph of medieval moss, but to deliberately reinterpret weathered cathedral moss through the refined pixel-art visual language of a premium Japanese HD-2D RPG (Octopath Traveler II benchmark).

MOSS AND ENVIRONMENTAL STORYTELLING (Dedicated Multi-Scale Moss Colony Decal Atlas):
- Large, readable organic moss colonies growing naturally across weathered limestone masonry.
- Clearly visible moss silhouettes at normal HD-2D gameplay camera distance.
- Multi-scale moss clusters organized cleanly as reusable non-overlapping decal colonies on a flat uniform neutral dark-grey extraction background: small edge clusters (15-30 cm), dominant medium patches (40-80 cm), large damp wall-base colonies (1-2 m), and vertical dripping moisture-trail moss bands (2-3 m).
- Natural irregular growth shapes suited to recessed mortar joints, damp corners, chipped stone edges and vertical moisture trails.
- Handcrafted pixel-art moss clusters with distinct dark olive-green cores, muted forest-green midtones and restrained yellow-green growth tips.
- Strong organic cluster silhouettes instead of scattered individual green pixels.
- Asymmetrical, non-repeating moss clusters with deliberate pixel-art massing and subtle moisture staining halos.
- Designed to harmonize with neutral cool-slate limestone walls, deep purple ecclesiastical banners, and antique oxidized brass.

STRICT NEGATIVE CONSTRAINTS:
Avoid tiny scattered moss speckles, uniform green noise, repetitive moss placement, neon-green colors, artificial camouflage patterns, excessive vegetation coverage, photographic blur, baked directional lighting, text, borders, or 3D previews.
```
