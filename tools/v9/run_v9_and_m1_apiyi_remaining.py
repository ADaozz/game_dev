# -*- coding: utf-8 -*-
"""Cathedral HD-2D V9-P & Gate M1 — APIYI `gpt-image-2.6-sunburst` Runner for Remaining 25 Masters.

Uses `tools/v5/apiyi_image_adapter.py` (`ApiyiImageAdapter`, protocol=`openai_images`,
model=`gpt-image-2.6-sunburst`, size=`1024x1024`, quality=`high`, and `background=transparent`
for Gate M1 RGBA moss decals).

Security:
  - Reads `APIYI_API_KEY` exclusively from runtime environment (`os.environ["APIYI_API_KEY"]`).
  - NEVER hardcodes, logs, prints, or commits credentials.
  - Skips all 19 already-generated Codex CLI masters (`raw_masters/*_raw.png`) without overwriting.
"""
from __future__ import annotations

import os
import pathlib
import sys
import time

ROOT = pathlib.Path(r"D:\GameDev\game_dev")
sys.path.insert(0, str(ROOT / "tools" / "v5"))
import apiyi_image_adapter as apiyi  # noqa: E402

V9_P_PROMPTS = ROOT / "assets/environment/cathedral_v9/prompts/materials"
V9_P_RAW = ROOT / "assets/environment/cathedral_v9/raw_masters"

M1_PROMPTS = ROOT / "assets/environment/cathedral_v9/moss_m1/prompts"
M1_RAW = ROOT / "assets/environment/cathedral_v9/moss_m1/raw_masters"

APPROVED_REG = ROOT / "assets/environment/cathedral_v9/approved_masters.json"


def extract_clean_image_prompt(md_path: pathlib.Path, is_moss: bool) -> str:
    """Extracts the pure artistic prompt body (stripping WSL codex shell copy instructions)."""
    text = md_path.read_text(encoding="utf-8")
    marker = "MANDATORY IMAGE GENERATION MASTER PROMPT:" if is_moss else "UNIVERSAL V9 ARTISTIC DIRECTION (NON-NEGOTIABLE):"
    idx = text.find(marker)
    clean = text[idx:].strip() if idx >= 0 else text.strip()
    # Remove any 'Attached Image N' reference phrasing cleanly for text-to-image openai_images endpoint
    clean = clean.replace("attached 128px dark-fantasy Knight sprite", "mature 128px dark-fantasy Gothic pixel-art knight sprite")
    clean = clean.replace("supplied 128px knight sprite and existing cathedral stone material references", "mature 128px dark-fantasy Gothic pixel-art knight sprite and warm-ash/cool-slate weathered Gothic limestone ashlar masonry")
    return clean


def collect_missing_tasks(scope: str = "all") -> list[apiyi.ImageGenRequest]:
    tasks: list[apiyi.ImageGenRequest] = []

    if scope in ("all", "v9"):
        for md in sorted(V9_P_PROMPTS.glob("*.md")):
            tid = md.stem
            out_png = V9_P_RAW / f"{tid}_raw.png"
            if out_png.exists() and out_png.stat().st_size > 1024:
                continue
            tasks.append(
                apiyi.ImageGenRequest(
                    task_id=tid,
                    prompt=extract_clean_image_prompt(md, is_moss=False),
                    output_path=out_png,
                    openai_size="1024x1024",
                    openai_quality="high",
                    openai_output_format="png",
                    openai_background="opaque",
                    read_timeout_sec=300,
                    overwrite_unapproved=False,
                )
            )

    if scope in ("all", "m1"):
        for md in sorted(M1_PROMPTS.glob("*.md")):
            tid = md.stem
            out_png = M1_RAW / f"{tid}_raw.png"
            if out_png.exists() and out_png.stat().st_size > 1024:
                continue
            tasks.append(
                apiyi.ImageGenRequest(
                    task_id=tid,
                    prompt=extract_clean_image_prompt(md, is_moss=True),
                    output_path=out_png,
                    openai_size="1024x1024",
                    openai_quality="high",
                    openai_output_format="png",
                    openai_background="transparent",
                    read_timeout_sec=300,
                    overwrite_unapproved=False,
                )
            )

    return tasks


def main() -> int:
    scope = sys.argv[1] if len(sys.argv) > 1 else "all"
    dry_run = "--dry-run" in sys.argv

    # Check Windows User env fallback ONLY in-process if not inherited yet
    if not (os.environ.get("APIYI_API_KEY") or "").strip():
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as k:
                val, _ = winreg.QueryValueEx(k, "APIYI_API_KEY")
                if isinstance(val, str) and val.strip():
                    os.environ["APIYI_API_KEY"] = val.strip()
        except Exception:
            pass

    tasks = collect_missing_tasks(scope)
    print(f"[APIYI-V9] Scope={scope} | Pending tasks={len(tasks)} | Model=gpt-image-2.6-sunburst")
    for t in tasks:
        print(f"  - {t.task_id:44s} bg={t.openai_background:11s} -> {t.output_path.relative_to(ROOT)}")

    if dry_run:
        return 0

    if not (os.environ.get("APIYI_API_KEY") or "").strip():
        print("[ERROR] APIYI_API_KEY is not set in environment or HKCU\\Environment.", file=sys.stderr)
        return 2

    adapter = apiyi.ApiyiImageAdapter(
        model="gpt-image-2.6-sunburst",
        protocol="openai_images",
        approved_registry_path=APPROVED_REG,
        max_retries_429_503=3,
        base_backoff_sec=12.0,
    )

    ok, fail = 0, 0
    for idx, req in enumerate(tasks, start=1):
        print(f"[APIYI-V9] ({idx}/{len(tasks)}) Generating {req.task_id} (bg={req.openai_background})...", flush=True)
        try:
            res = adapter.generate(req)
            ok += 1
            print(f"  OK: {res.actual_resolution} in {res.elapsed_sec:.1f}s -> {req.output_path.name}", flush=True)
        except Exception as exc:
            fail += 1
            print(f"  FAIL: {req.task_id}: {exc}", file=sys.stderr, flush=True)
        if idx < len(tasks):
            time.sleep(1.5)

    print(f"[APIYI-V9] DONE: ok={ok}, fail={fail}")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
