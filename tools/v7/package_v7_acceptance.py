"""Package Cathedral HD-2D V7 review dossier, 1600x900 GPU renders, 5 independent art masters,
PBR textures, correlation audit, GPU telemetry & unlocked candidate spec into a verified ZIP.
"""

from __future__ import annotations

import pathlib
import zipfile

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
OUT_ZIP = ROOT / "reviews/cathedral_v7_acceptance_package.zip"


def collect_entries() -> list[tuple[pathlib.Path, str]]:
    entries: list[tuple[pathlib.Path, str]] = []

    # Root self-contained review report
    entries.append((ROOT / "reviews/V7_ACCEPTANCE_REPORT.md", "V7_ACCEPTANCE_REPORT.md"))

    # 01: All 10 V7 Acceptance Boards + 30fps WebP & 15fps GIF combat footage
    v7_acc = ROOT / "screenshots/v7_acceptance"
    for f in sorted(v7_acc.iterdir()):
        if f.is_file() and f.suffix.lower() in {".png", ".webp", ".gif"}:
            entries.append((f, f"01_V7_Acceptance_Boards/{f.name}"))

    # 02: All 24 full-resolution 1600x900 raw GPU renders
    v7_raw = v7_acc / "raw"
    for f in sorted(v7_raw.iterdir()):
        if f.is_file() and f.suffix.lower() == ".png":
            entries.append((f, f"02_V7_Raw_1600x900_Renders/{f.name}"))

    # 03: Exact same-camera V6 baseline reference renders for full-res A/B flicking
    v6_raw = ROOT / "screenshots/v6_acceptance/raw"
    for name in ("01_v6_beauty_scene_only.png", "02_v6_beauty_hero_boss.png"):
        p = v6_raw / name
        if p.exists():
            entries.append((p, f"03_V6_Baseline_Reference/{name}"))

    # 04: 5 Independent V7 Art Masters (raw 1024, refined 384, and Godot V7 PBR + retuned brass)
    raw_dir = ROOT / "art_sources/benchmark_v5/references/ai_art_masters"
    for f in sorted(raw_dir.glob("v7_*_sunburst_raw.png")):
        entries.append((f, f"04_V7_Independent_Art_Masters_and_PBR/raw_1024_sunburst/{f.name}"))

    edit_dir = ROOT / "art_sources/benchmark_v5/editable_masters"
    for f in sorted(edit_dir.glob("v7_*_384_refined.png")):
        entries.append((f, f"04_V7_Independent_Art_Masters_and_PBR/editable_384_masters/{f.name}"))

    tex_dir = ROOT / "godot/assets/textures/cathedral_v7"
    for f in sorted(tex_dir.iterdir()):
        if f.is_file() and f.suffix.lower() in {".png", ".json"}:
            entries.append((f, f"04_V7_Independent_Art_Masters_and_PBR/godot_v7_pbr_textures/{f.name}"))

    # 05: Unlocked V7 candidate spec, correlation audit JSON, RTX 4060 Ti telemetry JSON & prompts
    spec_files = [
        (ROOT / "docs/art/pixel_art_spec_v7_candidate.yaml", "05_Specs_Audits_and_Telemetry/pixel_art_spec_v7_candidate.yaml"),
        (ROOT / "reviews/benchmark_v7/v7_material_independence_audit.json", "05_Specs_Audits_and_Telemetry/v7_material_independence_audit.json"),
        (ROOT / "screenshots/v7_acceptance/raw/v7_perf_benchmark.json", "05_Specs_Audits_and_Telemetry/v7_perf_benchmark.json"),
        (ROOT / "art_sources/benchmark_v5/params/v7_independent_material_prompts.json", "05_Specs_Audits_and_Telemetry/v7_independent_material_prompts.json"),
    ]
    for src, dst in spec_files:
        if src.exists():
            entries.append((src, dst))

    return entries


def main() -> None:
    entries = collect_entries()
    missing = [str(src) for src, _ in entries if not src.exists()]
    if missing:
        raise FileNotFoundError(f"Missing files for V7 package: {missing}")

    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for src, arcname in entries:
            zf.write(src, arcname=arcname)

    # Strict CRC integrity verification
    with zipfile.ZipFile(OUT_ZIP, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP CRC verification failed on: {bad}")
        count = len(zf.namelist())
        total_raw = sum(info.file_size for info in zf.infolist())

    size_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    raw_mb = total_raw / (1024 * 1024)
    print(f"[V7 PACKAGE] OK -> {OUT_ZIP}")
    print(f"[V7 PACKAGE] Files: {count} | Uncompressed: {raw_mb:.2f} MB | ZIP: {size_mb:.2f} MB | CRC: CLEAN")


if __name__ == "__main__":
    main()
