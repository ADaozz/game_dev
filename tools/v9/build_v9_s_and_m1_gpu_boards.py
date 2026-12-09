# -*- coding: utf-8 -*-
"""Composes live RTX 4060 Ti Vulkan Forward+ GPU inspection boards for Gate V9-S and Gate M1."""
from __future__ import annotations

import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\GameDev\game_dev"
V9_DIR = os.path.join(ROOT, "reviews", "cathedral_v9", "runtime", "v9_s_preview")
M1_DIR = os.path.join(ROOT, "reviews", "cathedral_v9", "moss_m1", "runtime_preview")
USER_REF = os.path.join(ROOT, "assets", "environment", "cathedral_v9", "references", "user_target_hd2d_cathedral_ref.jpg")
V7_1_REF = os.path.join(ROOT, "reviews", "cathedral_v8", "runtime", "e1_1_art_lab", "01_cam_b_v7_1_original_pure_albedo.png")
E1_1_REF = os.path.join(ROOT, "reviews", "cathedral_v8", "runtime", "e1_1_art_lab", "03_cam_b_v8_e1_1_mixed_depth_nma.png")


def font(sz: int) -> ImageFont.FreeTypeFont:
    for p in (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def luma_str(path: str) -> str:
    im = Image.open(path).convert("L")
    g = np.asarray(im, dtype=np.float32)
    return f"Luma mean={g.mean():.1f} | p10={np.percentile(g, 10):.0f} | p90={np.percentile(g, 90):.0f}"


def compose_grid(out_path: str, title: str, subtitle: str, cards: list[tuple[str, str]], cols: int = 2, cell_w: int = 800, cell_h: int = 450) -> None:
    valid = [(lbl, p) for lbl, p in cards if os.path.exists(p)]
    if not valid:
        return
    rows = (len(valid) + cols - 1) // cols
    pad = 20
    hdr = 74
    label_h = 44
    W = pad * (cols + 1) + cols * cell_w
    H = hdr + pad * (rows + 1) + rows * (cell_h + label_h)
    canvas = Image.new("RGB", (W, H), (14, 15, 19))
    d = ImageDraw.Draw(canvas)
    f_t, f_h, f_s = font(22), font(15), font(12)

    d.text((pad, 14), title, fill=(238, 224, 194), font=f_t)
    d.text((pad, 44), subtitle, fill=(168, 176, 188), font=f_h)

    for idx, (lbl, p) in enumerate(valid):
        r, c = idx // cols, idx % cols
        x0 = pad + c * (cell_w + pad)
        y0 = hdr + pad + r * (cell_h + label_h + pad)
        d.rectangle([x0 - 1, y0 - 1, x0 + cell_w + 1, y0 + label_h + cell_h + 1], fill=(22, 24, 30), outline=(58, 62, 74))
        d.text((x0 + 10, y0 + 6), lbl, fill=(242, 226, 178), font=f_h)
        d.text((x0 + 10, y0 + 25), luma_str(p), fill=(166, 176, 188), font=f_s)
        im = Image.open(p).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0, y0 + label_h))

    canvas.save(out_path)
    print(f"Saved: {out_path}")


def main() -> None:
    compose_grid(
        os.path.join(V9_DIR, "v9_s_four_modes_board.png"),
        "GATE V9-S LIVE RTX 4060 Ti FORWARD+ — 4 RENDERING MODES (Preview w/ 12 Completed V9 Stone Masters)",
        "Same CAM_B_V7_1_FINAL framing + 128px Knight. Note: Altar Relief / Bronze / Banner / Glass still using temp preview fallback until Codex quota resumes.",
        [
            ("Mode A — Pure Albedo (Zero lighting, honest pixel-art value hierarchy)", os.path.join(V9_DIR, "v9_s_01_camb_mode_A.png")),
            ("Mode B — Neutral Lighting (Pure neutral Forward+ light, zero atmosphere)", os.path.join(V9_DIR, "v9_s_01_camb_mode_B.png")),
            ("Mode C — Artistic HD-2D Lighting (Localized lanterns/chandeliers, zero bloom/fog)", os.path.join(V9_DIR, "v9_s_01_camb_mode_C.png")),
            ("Mode D — Final Cathedral Atmosphere (Clerestory sunbeams + deep-apse depth)", os.path.join(V9_DIR, "v9_s_01_camb_mode_D.png")),
        ],
    )

    compose_grid(
        os.path.join(V9_DIR, "v9_s_baseline_vs_v9_comparison.png"),
        "GATE V9-S — SAME CAM_B PROGRESSION: V7.1 vs V8 E1.1 vs V9 VERTICAL SLICE vs TARGET REFERENCE",
        "Verifies sculptural Gothic pier separation (Plinth/Shaft/Capital/Arch), calm dark combat flagstones, localized chandelier/lantern depth & Knight unity.",
        [
            ("V7.1 Baseline (CAM B Pure Albedo)", V7_1_REF),
            ("V8 E1.1 Baseline (CAM B Pure Albedo — flat chalky L=122, camo piers)", E1_1_REF),
            ("V9 Vertical Slice Live GPU Mode D (Sculpted Piers + V9 Stone + M1 Moss)", os.path.join(V9_DIR, "v9_s_01_camb_mode_D.png")),
            ("User Target Visual Reference (HD-2D Quality Anchor)", USER_REF),
        ],
    )

    compose_grid(
        os.path.join(M1_DIR, "m1_candidates_and_debug_board.png"),
        "GATE M1 LIVE RTX 4060 Ti FORWARD+ — PROCEDURAL MOISTURE MOSS (No Moss / Cand A / B / C + Heatmap + Anchors)",
        "Deterministic fixed-seed 4-tier colony system (max single decal <= 1.92m, zero dark emission, asymmetric moisture). Preview uses 4 completed M1 velvet RGBA masters.",
        [
            ("No Moss Baseline (Same Camera / Lighting / Stone)", os.path.join(M1_DIR, "m1_01_camb_no_moss_mode_D.png")),
            ("Candidate A — Restrained Ancient Cathedral (Seed 10901)", os.path.join(M1_DIR, "m1_03_camb_candidate_A_mode_D.png")),
            ("Candidate B — Moisture-Driven Abandoned (PRIORITY, Seed 20907)", os.path.join(M1_DIR, "m1_03_camb_candidate_B_mode_D.png")),
            ("Candidate C — Nature Reclaiming Architecture (Seed 30919)", os.path.join(M1_DIR, "m1_03_camb_candidate_C_mode_D.png")),
            ("Deliverable #4 — In-Engine 3D GrowthSuitability Heatmap (Cand B)", os.path.join(M1_DIR, "m1_06_cand_B_3d_heatmap.png")),
            ("Deliverable #5 — In-Engine 11-Tag Architectural Semantic Anchors", os.path.join(M1_DIR, "m1_07_cand_B_3d_anchors.png")),
        ],
        cols=2,
        cell_w=760,
        cell_h=428,
    )

    # Print M1 telemetry summary if present
    tel_p = os.path.join(M1_DIR, "m1_capture_telemetry.json")
    if os.path.exists(tel_p):
        with open(tel_p, "r", encoding="utf-8") as f:
            tel = json.load(f)
        print("GPU:", tel.get("gpu"))
        for pk, st in tel.get("presets", {}).items():
            print(
                f"  Cand {pk}: seed={st['seed']} colonies={st['colony_count']} max_decal={st['max_single_decal_m']}m "
                f"total_moss={st['total_actual_moss_m2']}m2 gen={st['generation_time_ms']}ms frame={st['avg_gpu_frame_ms']}ms"
            )
            print("    coverage%:", st["regional_coverage_pct"])


if __name__ == "__main__":
    main()
