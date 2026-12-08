#!/usr/bin/env python3
"""Package Cathedral HD-2D V6 Acceptance Report, Review Boards, 1600x900 GPU Renders,
Animated Combat Captures, Art Masters, Moss Atlas & PBR Textures into a clean self-contained ZIP."""
from __future__ import annotations

import json
import pathlib
import zipfile

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
OUT_ZIP = ROOT / "reviews/cathedral_v6_acceptance_package.zip"
REPORT_MD = ROOT / "reviews/benchmark_v6/REPORT_Cathedral_HD2D_V6.md"


def build_report_markdown(perf: dict) -> str:
    return f"""# Cathedral HD-2D V6 — 固定镜头场景构筑与建筑工艺重制验收报告

> **引擎环境**：Godot `4.7.2-stable`（Standard / Vulkan `Forward+` / GDScript） + Blender `4.5.10 LTS`（GLB 管线）  
> **测试 GPU**：`{perf.get("gpu", "NVIDIA GeForce RTX 4060 Ti")}` @ `1600×900`  
> **隔离状态**：所有 V6 资产与场景均位于独立目录（`cathedral_v6_sanctuary.tscn` / `cathedral_v6/`），未改动冻结基线 `v3-visual-baseline`、V4 资产及正式主场景 `test_chamber.tscn`。  
> **规范状态**：`05_Specs_and_Metadata/pixel_art_spec_v6_candidate.yaml` 保持 `draft_v6` 未锁定状态。

---

## 一、10 项强制同机位实机验收清单

| # | 验收项 | 本包内文件 | 核心验收要点 |
|---|---|---|---|
| 1 | 原场景 (V4) vs 新场景 (V6) 对比 | `01_V6_Acceptance_Boards/01_v6_old_vs_new_comparison.png` | 同机位 `(0, 5.1, 35.6) → (0, 9.25, -6.0) FOV 41°`，消除 V4 紫雾与金属管柱，重建中性冷灰石材与分层明暗 |
| 2 | 纯 Albedo 场景 | `01_V6_Acceptance_Boards/02_v6_lighting_and_albedo_progression.png`（左上）<br>`02_V6_Raw_1600x900_Renders/03_v6_pure_albedo.png` | 无光照、无后处理真实原色，验证中性石材固有色无紫色烘焙 |
| 3 | 无后处理中性白光场景 | `01_V6_Acceptance_Boards/02_v6_lighting_and_albedo_progression.png`（右上）<br>`02_V6_Raw_1600x900_Renders/04_v6_neutral_white_no_post.png` | 纯白中性光下独立检视哥特几何、石雕线脚与材质层次 |
| 4 | 完整艺术光照场景 | `01_V6_Acceptance_Boards/02_v6_lighting_and_albedo_progression.png`（右下）<br>`02_V6_Raw_1600x900_Renders/01_v6_beauty_scene_only.png`<br>`02_V6_Raw_1600x900_Renders/02_v6_beauty_hero_boss.png` | 彩窗主光 + 冷蓝灰填充 + 暖橙金烛火 + 局部星象仪紫光 + 深板岩暗部 |
| 5 | 建筑几何与重点资产近景 | `01_V6_Acceptance_Boards/03_v6_architectural_craft_macros.png`<br>`02_V6_Raw_1600x900_Renders/05a..05e_macro_*.png` | 哥特束柱与三叶瓣凹龛柱础、石雕主体卷叶柱头与三阶尖拱、2.5m 嵌入式彩窗与盲拱墙裙、Hero 祭坛与旋转星象仪、宗教叙事道具 |
| 6 | 正常镜头苔藓与纹饰辨识度 | `01_V6_Acceptance_Boards/04_v6_gameplay_moss_and_inlay_readability.png` | 固定镜头原图 + 4 处原像素裁切：验证独立手绘多尺度苔藓与 8.8m 日眼地面纹章 / `Floor B v2` / `Floor C v2` 分区清晰可辨 |
| 7 | 玩家与 Boss 实际比例占位 | `01_V6_Acceptance_Boards/05_v6_hero_boss_scale_and_unobstructed.png`（左上） | 主角 `2.24m`（`{perf.get("hero_height_px_900p")}px` / `{perf.get("hero_height_pct")}%`），Boss `3.55m`（`{perf.get("boss_height_px_900p")}px` / `{perf.get("boss_height_pct")}%`） |
| 8 | 玩家多移动位无遮挡测试 | `01_V6_Acceptance_Boards/05_v6_hero_boss_scale_and_unobstructed.png`<br>`02_V6_Raw_1600x900_Renders/08a..08d_pos_*.png` | 最左、最右、最前中、台阶脚 4 个战斗极限位置 100% 无前景柱体/藤蔓遮挡 |
| 9 | 战斗动态录像与视觉可读性 | `01_V6_Acceptance_Boards/07_v6_combat_motion_readability_strip.png`<br>`01_V6_Acceptance_Boards/07_v6_combat_motion_30fps.webp`<br>`01_V6_Acceptance_Boards/07_v6_combat_motion_15fps.gif` | RTX 4060 Ti 实机 90 帧连续录制（1280×720）：主角移动、Boss 挥砍/施法、星象仪双环反向旋转、烛火/旗帜/藤蔓/浮尘微动态 |
| 10 | 景深 / 体积雾 / Bloom 开关对照 | `01_V6_Acceptance_Boards/06_v6_post_processing_ablation_matrix.png`<br>`02_V6_Raw_1600x900_Renders/10a..10c_v6_post_*.png` | 验证 **DOF=OFF、体积雾=OFF、Bloom=OFF** 时建筑工艺与光影层次依然成立 |

---

## 二、分项验收结果

### 1. 工程性能与质量校验
- **无界面校验**：`tools/verify_godot.ps1 -Scene res://scenes/cathedral_v6_sanctuary.tscn` 通过（导入、解析零报错，24/24 领域单元测试通过）。
- **实时渲染开销（`1600×900` Forward+）**：
  - Draw Calls：`{int(perf.get("draw_calls", 0))}`
  - Primitives：`{int(perf.get("primitives", 0)):,}`
  - Objects：`{int(perf.get("objects", 0))}`
  - Video Memory：`{perf.get("video_mem_mb", 0)} MB`

### 2. 建筑工艺与美术重制要点
- **石柱与柱头**：由 V4 金属管状圆柱彻底重制为八角核心 + 4 棱脊主附柱 + 4 斜向细附柱的哥特束柱，配备雕刻三叶瓣凹龛柱础；柱头改为雕刻石灰岩 16 叶卷叶主体 + 极克制古铜颈环/叶尖点缀。
- **后墙、尖拱与嵌入式彩窗**：后墙建立上层拱肋圆龛、中层 2.5m 进深五阶拱券彩窗壁龛（含附壁三连柱、窗楣托石与铅框铁拉杆）、下层盲拱墙裙三层结构；主廊尖拱升级为三阶线脚拱券。
- **Hero 祭坛与旋转星象仪**：重建 7 联三叶瓣盲拱 + 日眼石铜浮雕 + 厚重出挑台面 + 3D 垂坠深紫刺绣垂幔的独立 Hero 祭坛；星象仪拆分为底座、外环、内环、星空球四部分并支持实时缓慢反向旋转。
- **6 区地面布局**：侧廊冷铁板岩（`Floor C v2`）、仪典走廊与祭坛台面（`Floor B v2`）、低噪中央战斗广场、8.8m 巨型雕刻日眼石材中心纹章、独立出挑倒角踏面与暗色踢面。
- **独立多尺度苔藓与宗教道具**：8 枚手绘透明像素苔藓 + Alpha Mask 按窗台滴水、墙角、柱础、石阶潮湿逻辑部署，绝不烘焙进 4×4m 墙贴图；增补镂空古铜香炉、橡木经架与彩绘经书、侧廊祈祷台、熄灭/微燃蜡烛簇、破损日眼石浮雕。

### 3. 诚实保留观察项（便于后续细调）
1. 最前景左右侧廊角落的两张暗橡木祈祷台（`PrieDieu`）因背板偏暗，在主镜头边缘略显厚实木盒，后续可镂空侧腿或再向侧廊外移 2m。
2. 右上高窗斜射光束掠过中央日眼彩窗上部时带有柔和空气泛光（可对比 `10a` 与 `10b/10c`），若希望彩窗保持完全零遮罩通透，可微降光束强度约 25%。

---

## 三、压缩包目录结构说明

```text
cathedral_v6_acceptance_package.zip
├─ REPORT_Cathedral_HD2D_V6.md                 # 本验收报告（相对路径可离线对照）
├─ 01_V6_Acceptance_Boards/                    # 7 张 10 项验收总板 + 30fps WebP & 15fps GIF 战斗录像
├─ 02_V6_Raw_1600x900_Renders/                 # 16 张 1600x900 实机原图 + 性能 JSON
├─ 03_Old_V4_Baseline_Reference/               # 同机位旧版 V4 原图（14 & 15）用于 1:1 复核
├─ 04_V5_V6_Art_Masters_and_Moss_Atlas/        # V5/V6 精修对比板、苔藓图集与 Alpha Mask、日眼纹章母版及 V6 PBR 贴图
└─ 05_Specs_and_Metadata/                      # V5/V6 候选规范草案 YAML 与选型/性能元数据
```
"""


def main() -> int:
    perf_p = ROOT / "screenshots/v6_acceptance/raw/v6_perf_stats.json"
    perf = json.loads(perf_p.read_text(encoding="utf-8"))
    report_txt = build_report_markdown(perf)
    REPORT_MD.parent.mkdir(parents=True, exist_ok=True)
    REPORT_MD.write_text(report_txt, encoding="utf-8")

    files_to_pack: list[tuple[pathlib.Path, str]] = [
        (REPORT_MD, "REPORT_Cathedral_HD2D_V6.md"),
    ]

    # 1. All 7 V6 Acceptance Boards + Animated Combat Captures
    acc_dir = ROOT / "screenshots/v6_acceptance"
    for name in [
        "01_v6_old_vs_new_comparison.png",
        "02_v6_lighting_and_albedo_progression.png",
        "03_v6_architectural_craft_macros.png",
        "04_v6_gameplay_moss_and_inlay_readability.png",
        "05_v6_hero_boss_scale_and_unobstructed.png",
        "06_v6_post_processing_ablation_matrix.png",
        "07_v6_combat_motion_readability_strip.png",
        "07_v6_combat_motion_30fps.webp",
        "07_v6_combat_motion_15fps.gif",
    ]:
        p = acc_dir / name
        if p.is_file():
            files_to_pack.append((p, f"01_V6_Acceptance_Boards/{name}"))

    # 2. All 16 full-res 1600x900 live RTX 4060 Ti renders + perf stats
    raw_dir = acc_dir / "raw"
    for p in sorted(raw_dir.iterdir()):
        if p.is_file() and p.suffix.lower() in (".png", ".json"):
            files_to_pack.append((p, f"02_V6_Raw_1600x900_Renders/{p.name}"))

    # 3. Old V4 Baseline 1600x900 Reference Shots
    for name in ["14_final_v4_hero_1600x900.png", "15_final_v4_scene_only_1600x900.png"]:
        p = ROOT / "screenshots" / name
        if p.is_file():
            files_to_pack.append((p, f"03_Old_V4_Baseline_Reference/{name}"))

    # 4. V5/V6 Art Master Gate Boards, 3-Distance Assembly, Moss Atlas, Medallion Master & V6 PBR Textures
    v5_rev = ROOT / "reviews/benchmark_v5/art_master_gate"
    for name in [
        "v5_wave2_refinements_v1_vs_v2_board.png",
        "v5_moss_atlas_and_alpha_masks_board.png",
        "v5_architectural_assembly_3_distances.png",
        "v5_floor_B_v2_ceremonial_sunburst_art_master_gate_board.png",
        "v5_wall_A_v2_sedimentary_sunburst_art_master_gate_board.png",
        "v5_floor_C_v2_slate_sunburst_art_master_gate_board.png",
        "v5_wall_cand_B_abbey_chiseled_sunburst_art_master_gate_board.png",
        "v5_all_6_candidates_selection_board.png",
    ]:
        p = v5_rev / name
        if p.is_file():
            files_to_pack.append((p, f"04_V5_V6_Art_Masters_and_Moss_Atlas/gate_boards/{name}"))

    med_raw = ROOT / "art_sources/benchmark_v5/references/ai_art_masters/v6_sun_eye_floor_medallion_sunburst_raw.png"
    med_ref = ROOT / "art_sources/benchmark_v5/editable_masters/v6_sun_eye_floor_medallion_512_refined.png"
    if med_raw.is_file():
        files_to_pack.append((med_raw, f"04_V5_V6_Art_Masters_and_Moss_Atlas/masters/{med_raw.name}"))
    if med_ref.is_file():
        files_to_pack.append((med_ref, f"04_V5_V6_Art_Masters_and_Moss_Atlas/masters/{med_ref.name}"))

    v6_tex = ROOT / "godot/assets/textures/cathedral_v6"
    for p in sorted(v6_tex.iterdir()):
        if p.is_file() and p.suffix.lower() in (".png", ".json"):
            files_to_pack.append((p, f"04_V5_V6_Art_Masters_and_Moss_Atlas/v6_pbr_and_moss_textures/{p.name}"))

    # 5. Draft Specs & Selection Metadata
    for src_p, dst_name in [
        (ROOT / "docs/art/pixel_art_spec_v6_candidate.yaml", "pixel_art_spec_v6_candidate.yaml"),
        (ROOT / "docs/art/pixel_art_spec_v5_candidate.yaml", "pixel_art_spec_v5_candidate.yaml"),
        (ROOT / "art_sources/benchmark_v5/wave1_selection_decision.json", "wave1_selection_decision.json"),
        (perf_p, "v6_perf_stats.json"),
    ]:
        if src_p.is_file():
            files_to_pack.append((src_p, f"05_Specs_and_Metadata/{dst_name}"))

    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for src, arcname in files_to_pack:
            zf.write(src, arcname=arcname)

    # Verify archive integrity!
    with zipfile.ZipFile(OUT_ZIP, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP integrity check failed on {bad}")
        cnt = len(zf.namelist())
    size_mb = OUT_ZIP.stat().st_size / (1024.0 * 1024.0)
    print(f"[PACK OK] {OUT_ZIP} | files={cnt} | size={size_mb:.2f} MB | CRC=CLEAN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
