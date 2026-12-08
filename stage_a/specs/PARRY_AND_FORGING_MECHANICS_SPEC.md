# Perfect Parry & Weapon Forging Event Architecture（完美格挡与武器锻造机制纠正规范 — 第 6 节专项交付）

- **文档定位**：本文件严格落实 Gate R 审批意见第 6 节的全部 7 条机制纠正，作为后续战斗状态机、Shader/VFX 管线与美术帧锚点设计的硬性接口契约。
- **平衡数值边界**：本规范**仅定义事件解耦架构与视觉因果契约，严禁擅自定义或覆盖正式玩法平衡数值**（具体普通格挡减伤率、耐力消耗、完美格挡有效窗口毫秒数、血液/材料门槛与锻造增益数值一律标注为 `DEFERRED_TO_GAMEPLAY_DESIGN`）。

---

## 1. 窗口分离规范：普通格挡窗口 vs. 完美格挡窗口

1. **双窗口严格独立**：
   - `active_guard_window`（有效普通格挡窗口）与 `perfect_parry_window`（有效完美格挡窗口）为状态机中两个**相互独立的判定旗标**。
   - 玩家按下防御进入 `P00`（抬臂，均未生效）→ 到达 `P01`（胸前立刃到位）时开启防御逻辑；其中 `perfect_parry_window` 仅在玩法配置规定的有限时窗内开启，**到期立即关闭**。
2. **禁止长按无限维持完美格挡**：
   - 持续按住防御键进入并循环停留于 `P02`（`guard_hold_loop`）时，角色仅处于**普通格挡状态**（`active_guard_window == true` 且 `perfect_parry_window == false`）。
   - 若要重新获取完美格挡窗口，必须遵循玩法层规定的松键/冷却/再触发逻辑，严禁通过长按防御无限保持完美格挡。

---

## 2. 事件解耦规范：完美格挡成功 vs. 武器锻造成功

系统必须将两类结果拆分为**两个独立、可分别触发的战斗事件**：

```text
[Incoming Enemy Attack Collides with Legal Guard Region]
        │
        ├── (active_guard_window == true, perfect_parry_window == false)
        │        └─► Event: on_standard_guard_hit(contact_pos_local, impact_dir, ...)
        │              • Visual: 短促克制金属火星 + 轻微持剑震动（停留/微偏于 P02，零锻造变化）
        │
        └── (perfect_parry_window == true)
                 └─► Event 1: on_perfect_parry_success(contact_pos_local, blade_uv_u, impact_dir, ...)
                       • Animation: 跳转 P03 -> P04 -> P05 -> P06 -> P07
                       • Visual: 自动态 contact_pos_local 爆发局部高对比金属火星 + 极紧凑纯白接触瞬闪
                                 + 身体受力后坐/微滑（零剪影遮挡，绝不全屏光穹）
                       │
                       └── [Gameplay Forging Gate Check]
                           是否同时满足：
                           (a) 既有武器血液附着条件达标
                           (b) 所需锻造材料条件达标
                           (c) 当前武器状态允许锻造
                           (d) 其他既有正式玩法锻造前置条件达标
                                  │
                                  ├── False ─► 仅执行完美格挡反馈，绝不播放武器锻造炽热/形态变化
                                  └── True  ─► Event 2: on_weapon_forging_triggered(
                                                  contact_pos_local,
                                                  blade_uv_origin,
                                                  weapon_id,
                                                  blood_mask_state,
                                                  forging_tier_result
                                               )
                                               • Visual: 从实际碰撞点 blade_uv_origin 起燃炽红高温核心，
                                                 沿当前武器几何形态与血液遮罩双向热传导、激发锻造火星余烬，
                                                 并在 P06-P07 后保留同步更新的武器锻造外观状态
```

---

## 3. 动态接触点规范（严禁写死在剑刃中部）

1. **实时碰撞坐标驱动**：
   - 完美格挡接触点 `(contact_world_pos, contact_blade_local_pos, normalized_blade_t)` **必须由战斗碰撞检测系统在击中帧实时计算并传入**，合法落点覆盖武器 Profile 中声明的 `legal_parry_contact_regions`（例如近护手强刃区、中段或前段合法区），**绝不允许在动画资源或特效挂点中写死为固定剑刃中点 `t = 0.5`**。
2. **美术与 Shader 接口要求**：
   - 美术帧 `P03–P07` 本身**不烘烤任何静态火花或固定位置的炽红热斑**，只负责精确绘制骑士受力姿态、武器本体分层与连续 UV 坐标通道。
   - 金属接触火花粒子发射器动态绑定至碰撞点 `contact_world_pos`；武器锻造热传导 Shader 接收 uniform `u_forging_origin_uv`（由真实碰撞点映射至武器 UV 空间），结合当前武器 `blood_attachment_mask` 纹理实现“血液在高温接触点率先蒸发/焦化/炽化并向剑刃两端蔓延”的真实因果表现。
3. **跨武器同步性**：
   - 当骑士切换 `Sword A`（直刃对称十字护手）与 `Sword B`（微弧不对称护弓）时，由于两把剑拥有各自独立的 3D 碰撞体、`legal_parry_contact_regions`、`forging_permitted_contact_regions` 与 UV 血液遮罩，完美格挡接触点与锻造热传导自然贴合各自真实刃面形态，不会出现错位浮空。
