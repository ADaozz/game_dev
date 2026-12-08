"""Low-VRAM sequential Hunyuan3D-2mv auxiliary high-poly sculpt generator.

Generates auxiliary 3D reference/detail sculptures strictly inside tools/.local/hy3d_out/
for our hybrid modular character production pipeline (CC0 Blender human anatomy base +
Hunyuan3D complex organic/ornamental sculpts + precision Blender hard-surface & cloth).
"""
import gc
import os
import sys
import time

REPO_DIR = r"d:\GameDev\cathedral-demo\tools\.local\Hunyuan3D-2"
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import torch
from PIL import Image
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline

REF_DIR = r"d:\GameDev\cathedral-demo\tools\.local\ref_crops"
OUT_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hy3d_out"
os.makedirs(OUT_DIR, exist_ok=True)


def run_job(pipe, name, image_input, steps=45, octree=360, chunks=8000, seed=42):
    out_path = os.path.join(OUT_DIR, f"{name}.glb")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 50000:
        print(f"[hy3d] SKIP existing {out_path} ({os.path.getsize(out_path)} bytes)")
        return
    print(f"[hy3d] === Generating {name} (steps={steps}, octree={octree}, chunks={chunks}) ===", flush=True)
    t0 = time.time()
    torch.cuda.empty_cache()
    gc.collect()
    mesh = pipe(
        image=image_input,
        num_inference_steps=steps,
        octree_resolution=octree,
        num_chunks=chunks,
        guidance_scale=5.5,
        generator=torch.manual_seed(seed),
        output_type="trimesh",
    )[0]
    mesh.export(out_path)
    dt = time.time() - t0
    print(f"[hy3d] DONE {name}: verts={len(mesh.vertices)} faces={len(mesh.faces)} time={dt:.1f}s -> {out_path}", flush=True)
    del mesh
    torch.cuda.empty_cache()
    gc.collect()


def main():
    print("[hy3d] Loading tencent/Hunyuan3D-2mv (hunyuan3d-dit-v2-mv, fp16) on CUDA...", flush=True)
    pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
        "tencent/Hunyuan3D-2mv",
        subfolder="hunyuan3d-dit-v2-mv",
        variant="fp16",
        use_safetensors=True,
        device="cuda",
        dtype=torch.float16,
    )
    pipe.to(device="cuda", dtype=torch.float16)
    alloc_gb = torch.cuda.memory_allocated() / (1024 ** 3)
    print(f"[hy3d] Loaded on CUDA fp16! VRAM allocated = {alloc_gb:.2f} GB", flush=True)

    # Check supported view keys on conditioner
    cond = getattr(pipe, "conditioner", None)
    print(f"[hy3d] Conditioner type: {type(cond).__name__}", flush=True)

    # 1. Full Warrior Multi-View Auxiliary Sculpt (Front + Right + Consistent Back!)
    img_front = Image.open(os.path.join(REF_DIR, "warrior_front_rgba.png")).convert("RGBA")
    img_right = Image.open(os.path.join(REF_DIR, "warrior_right_rgba.png")).convert("RGBA")
    img_back = Image.open(os.path.join(REF_DIR, "warrior_back_consistent_rgba.png")).convert("RGBA")

    run_job(
        pipe,
        "warrior_mv_ref",
        {"front": img_front, "right": img_right, "back": img_back},
        steps=45,
        octree=360,
        chunks=8000,
        seed=2026,
    )

    # 2. Broken Greatsword Full Sculpt (single front view using consistent mv pipeline)
    img_sword = Image.open(os.path.join(REF_DIR, "warrior_sword_rgba.png")).convert("RGBA")
    run_job(
        pipe,
        "warrior_sword_mv",
        {"front": img_sword, "back": img_sword.transpose(Image.FLIP_LEFT_RIGHT)},
        steps=40,
        octree=360,
        chunks=8000,
        seed=108,
    )

    # 3. High-Detail Gothic Crossguard Closeup Sculpt (symmetric front/back!)
    img_guard = Image.open(os.path.join(REF_DIR, "part_guard_rgba.png")).convert("RGBA")
    run_job(
        pipe,
        "part_guard_sculpt",
        {"front": img_guard, "back": img_guard.transpose(Image.FLIP_LEFT_RIGHT)},
        steps=40,
        octree=320,
        chunks=8000,
        seed=77,
    )

    # 4. High-Detail Sacred Star Pommel Closeup Sculpt (symmetric front/back!)
    img_pommel = Image.open(os.path.join(REF_DIR, "part_pommel_rgba.png")).convert("RGBA")
    run_job(
        pipe,
        "part_pommel_sculpt",
        {"front": img_pommel, "back": img_pommel.transpose(Image.FLIP_LEFT_RIGHT)},
        steps=40,
        octree=300,
        chunks=8000,
        seed=88,
    )

    print("[hy3d] ALL AUXILIARY SCULPTS COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
