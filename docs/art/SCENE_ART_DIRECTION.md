# SCENE_ART_DIRECTION.md — 异神圣堂（Heretical Sanctuary）最终艺术方向

> **状态**：实验校准期（V3 视觉基线已归档于 Git tag `v3-visual-baseline` / `reviews/baseline_v3/`）  
> **终极原则**：让玩家置身于**由精致原生像素艺术构成的真实三维哥特世界**，而非贴图降采样的普通三维游戏。**即使关闭全部光照与后处理，资产本身仍具备明确的像素艺术辨识度。**

## 1. 固定视觉参考基准（不得降级）
- **核心构图、宗教意象与光影情绪**：[03/01_scene.png](file:///d:/GameDev/cathedral-demo/design/assets/03/01_scene.png) · [03/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/03/02_detail.png)
- **建筑纵深、开放双层侧廊花窗、四分肋架拱顶与盲花格祭坛**：[04/01_scene.png](file:///d:/GameDev/cathedral-demo/design/assets/04/01_scene.png) · [04/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/04/02_detail.png)
- **局部石缝鸢尾植物与窗花工艺**：[01/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/01/02_detail.png) · [02/02_detail.png](file:///d:/GameDev/cathedral-demo/design/assets/02/02_detail.png)

## 2. 公开 HD-2D 制作理念调研摘要（绝不虚构未公开内部参数）
- **参考资料**：Square Enix & Acquire 在 **Unreal Fest Europe 2019** 的公开讲座 *"The Fusion of Nostalgia and Novelty in the Development of Octopath Traveler"*（Masashi Takahashi / Mika Iizuka / Keisuke Miyauchi）及《歧路旅人 II》官方开发者访谈。
- **核心可复用结论**：
  1. **活体微缩模型（Living Diorama）**：真实三维建筑空间 + 精心绘制的像素材质与 2D 像素角色结合，借助长焦视角与克制的移轴景深突出视觉焦点。
  2. **动态光照是融合关键**：通过有明确来源的动态点光源（烛火/灯笼）、暖光与冷暗部对比、实时投影与间接光，让平坦像素表面在三维空间中获得真实体积感。
  3. **跨资产像素密度一致性**：3D 表面 UV 纹素密度必须与 2D 角色精灵颗粒度协调，否则会立刻产生“低清纸片贴在高清 3D 场景里”的割裂感。
  4. **远距采样控制**：需在保持近距像素格锐利（拒绝糊成一团的标准双线性）与远距运动抗闪烁（Mipmap / 各向异性 / 锐利过滤）之间通过实测取得平衡。
  - *注：Square Enix 未公开官方精确内部 `px/m` 或调色板数值，因此 `docs/art/pixel_art_spec.yaml` 中所有数值均标明为 `status: experimental`，须通过本项目的 `Pixel Material Lab` 实测锁定。*

## 3. V3 基线客观缺陷审计（9 项待收口）
1. 石材（`384×384 = 96 px/m`）经 `b_temp` / `f_macro` 连续浮点乘法与 Bayer 抖动后，唯一色值暴增，偏接近“风格化 PBR”而非严格受控的手绘像素艺术语言。
2. 金色柱头、浑天仪与烛台在连续高光下仍偏普通 3D 模型质感，缺少经过设计的阶梯式像素金属高光与氧化簇。
3. 石柱、地砖、墙面与 `96 px` 主角（约 `43 px/m`）之间缺乏统一纹素密度标准（V3 墙/地 `96 px/m` 约为角色密度的 `2.2×`）。
4. 三联彩窗绘画完整且无金属横杆，但仍有一定高清插画贴图感，需增强玻璃片光学通透度与像素艺术统一性。
5. 地面彩窗投影在 V3 过度柔化后图案辨识度偏弱，需在“锐利贴图感”与“过度模糊彩斑”之间找到清晰且自然扩散的平衡点。
6. 环境光照仍偏均匀，右侧前景柱冷蓝偏鲜，局部反弹光与明暗节奏需进一步精修。
7. 体积雾已具雏形，但远/中/近空气透视过渡需更细腻自然。
8. 主角与场景在像素密度、色阶组织、轮廓与暗部可读性上仍有轻微割裂。
9. 藤蔓、杂草、柱头与部分道具仍带程序化生成痕迹。
