"""Package concise Cathedral HD-2D V7.1 Scene Polish & Gameplay Integration review ZIP.
Strictly focused on V7.1 deliverables (NO redundant material boards, NO raw video frames, NO .import junk).
"""

from __future__ import annotations

import pathlib
import zipfile

ROOT = pathlib.Path(r"d:\GameDev\cathedral-demo")
OUT_ZIP = ROOT / "reviews/cathedral_v7_1_acceptance_package.zip"


def collect_entries() -> list[tuple[pathlib.Path, str]]:
    entries: list[tuple[pathlib.Path, str]] = []

    # Root concise V7.1 review report
    entries.append((ROOT / "reviews/V7_1_ACCEPTANCE_REPORT.md", "V7_1_ACCEPTANCE_REPORT.md"))

    # 01: Concise V7.1 review boards + real playable combat WebP & GIF
    v71_dir = ROOT / "screenshots/v7_1_acceptance"
    for f in sorted(v71_dir.iterdir()):
        if f.is_file() and f.suffix.lower() in {".png", ".webp", ".gif"}:
            entries.append((f, f"01_V7_1_Review_Boards_and_Combat_Video/{f.name}"))

    # 02: Full-resolution 1600x900 V7.1 raw renders + 1 exact V7 CAM B Mode C reference for 1:1 A/B flicking
    v7_ref = ROOT / "screenshots/v7_acceptance/raw/08c_render_cand_C_hd2d_diorama.png"
    if v7_ref.exists():
        entries.append((v7_ref, "02_V7_1_Raw_1600x900_Renders/00_v7_before_cam_b_mode_c.png"))
    v71_raw = v71_dir / "raw"
    for f in sorted(v71_raw.iterdir()):
        if f.is_file() and f.suffix.lower() == ".png":
            entries.append((f, f"02_V7_1_Raw_1600x900_Renders/{f.name}"))

    # 03: >= 60-second real-combat telemetry JSON & unlocked candidate spec
    spec_files = [
        (v71_raw / "v7_1_real_combat_perf_60s.json", "03_Telemetry_and_Candidate_Spec/v7_1_real_combat_perf_60s.json"),
        (ROOT / "docs/art/pixel_art_spec_v7_candidate.yaml", "03_Telemetry_and_Candidate_Spec/pixel_art_spec_v7_candidate.yaml"),
    ]
    for src, dst in spec_files:
        if src.exists():
            entries.append((src, dst))

    return entries


def main() -> None:
    entries = collect_entries()
    missing = [str(src) for src, _ in entries if not src.exists()]
    if missing:
        raise FileNotFoundError(f"Missing files for V7.1 package: {missing}")

    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for src, arcname in entries:
            zf.write(src, arcname=arcname)

    with zipfile.ZipFile(OUT_ZIP, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP CRC verification failed on: {bad}")
        count = len(zf.namelist())
        total_raw = sum(info.file_size for info in zf.infolist())

    size_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    raw_mb = total_raw / (1024 * 1024)
    print(f"[V7.1 PACKAGE] OK -> {OUT_ZIP}")
    print(f"[V7.1 PACKAGE] Files: {count} | Uncompressed: {raw_mb:.2f} MB | ZIP: {size_mb:.2f} MB | CRC: CLEAN")


if __name__ == "__main__":
    main()
