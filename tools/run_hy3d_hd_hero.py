"""HD Modular Auxiliary Sculpt Generator using official design/character_references/hero/.

Strictly follows design/character_references/资产说明.md:
- Neural foreground segmentation (rembg u2net), NEVER naive white RGB thresholding.
- Uses hero_front.png (1086x1448) as canonical visual anchor.
- Generates independent high-octree auxiliary meshes for each modular sub-asset
  so face/hair, upper armor/cowl, belt/pouch, back cloak, and broken greatsword
  each receive dedicated full 3D octree resolution instead of sharing one coarse volume!
"""
import gc
import os
import sys
import time

REPO_DIR = r"d:\GameDev\cathedral-demo\tools\.local\Hunyuan3D-2"
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import numpy as np
import torch
from PIL import Image
from rembg import remove, new_session
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline

HERO_REF = r"d:\GameDev\cathedral-demo\design\character_references\hero"
MATTE_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hd_mattes"
OUT_DIR = r"d:\GameDev\cathedral-demo\tools\.local\hy3d_hd"
os.makedirs(MATTE_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)


def segment_pad(img_pil: Image.Image, sess, save_name: str, pad_size: int = 768, margin: float = 0.88) -> Image.Image:
    out_p = os.path.join(MATTE_DIR, f"{save_name}.png")
    if os.path.exists(out_p):
        return Image.open(out_p).convert("RGBA")
    cut = remove(img_pil.convert("RGB"), session=sess)
    arr = np.array(cut)
    a = arr[:, :, 3]
    ys, xs = np.where(a > 96)
    if len(ys) == 0:
        raise RuntimeError(f"Empty rembg mask for {save_name}")
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = arr[y0:y1, x0:x1]
    sh, sw = sub.shape[:2]
    sc = (pad_size * margin) / max(sh, sw)
    nw, nh = max(1, int(round(sw * sc))), max(1, int(round(sh * sc)))
    sub_r = np.array(Image.fromarray(sub).resize((nw, nh), Image.LANCZOS))
    canvas = np.zeros((pad_size, pad_size, 4), dtype=np.uint8)
    ox, oy = (pad_size - nw) // 2, (pad_size - nh) // 2
    canvas[oy:oy + nh, ox:ox + nw] = sub_r
    res = Image.fromarray(canvas)
    res.save(out_p)
    print(f"[matte] {save_name}: {img_pil.size} -> crop {sw}x{sh} -> {nw}x{nh} in {pad_size}^2", flush=True)
    return res


def prepare_all_mattes():
    print("[matte] Preparing neural rembg RGBA mattes from HD hero references...", flush=True)
    sess = new_session("u2net")
    m = {}
    im_front = Image.open(os.path.join(HERO_REF, "hero_front.png")).convert("RGB")
    im_side = Image.open(os.path.join(HERO_REF, "hero_side.png")).convert("RGB")
    im_back = Image.open(os.path.join(HERO_REF, "hero_back.png")).convert("RGB")
    im_face = Image.open(os.path.join(HERO_REF, "hero_face_closeup.png")).convert("RGB")
    im_armor = Image.open(os.path.join(HERO_REF, "hero_shoulder_chest_armor_closeup.png")).convert("RGB")
    im_belt = Image.open(os.path.join(HERO_REF, "hero_belt_equipment_closeup.png")).convert("RGB")
    im_cloak = Image.open(os.path.join(HERO_REF, "hero_cloak_fabric_emblem_closeup.png")).convert("RGB")
    im_sword = Image.open(os.path.join(HERO_REF, "hero_weapon_broken_greatsword.png")).convert("RGB")

    m["front"] = segment_pad(im_front, sess, "hd_hero_front", 768, 0.88)
    m["side"] = segment_pad(im_side, sess, "hd_hero_side", 768, 0.88)
    m["back"] = segment_pad(im_back, sess, "hd_hero_back", 768, 0.88)

    # Head/hair side crop from HD hero_side.png (1086x1448) + back head crop from hero_back.png!
    m["face_front"] = segment_pad(im_face, sess, "hd_face_front", 768, 0.84)
    m["face_right"] = segment_pad(im_side.crop((390, 0, 710, 245)), sess, "hd_face_right", 768, 0.82)
    m["face_back"] = segment_pad(im_back.crop((410, 0, 680, 225)), sess, "hd_face_back", 768, 0.82)

    m["armor"] = segment_pad(im_armor, sess, "hd_upper_armor", 768, 0.86)
    m["belt"] = segment_pad(im_belt, sess, "hd_belt_gear", 768, 0.86)
    m["cloak"] = segment_pad(im_cloak, sess, "hd_cloak_mantle", 768, 0.86)

    # Weapon full + zoomed HD pommel & crossguard crops straight from 2172x724!
    m["sword_full"] = segment_pad(im_sword, sess, "hd_sword_full", 768, 0.92)
    m["sword_guard"] = segment_pad(im_sword.crop((395, 50, 960, 675)), sess, "hd_sword_guard", 768, 0.86)
    m["sword_pommel"] = segment_pad(im_sword.crop((0, 210, 240, 515)), sess, "hd_sword_pommel", 768, 0.82)

    del sess
    gc.collect()
    return m


def run_job(pipe, name, image_input, steps=38, octree=340, chunks=8000, seed=42):
    out_path = os.path.join(OUT_DIR, f"{name}.glb")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 50000:
        print(f"[hy3d-hd] SKIP existing {name}.glb", flush=True)
        return
    print(f"[hy3d-hd] === {name} (steps={steps}, octree={octree}) ===", flush=True)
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
    print(f"[hy3d-hd] DONE {name}: verts={len(mesh.vertices)} faces={len(mesh.faces)} ({time.time()-t0:.1f}s)", flush=True)
    del mesh
    torch.cuda.empty_cache()
    gc.collect()


def main():
    mattes = prepare_all_mattes()

    print("[hy3d-hd] Loading Hunyuan3D-2mv fp16 on CUDA...", flush=True)
    pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
        "tencent/Hunyuan3D-2mv",
        subfolder="hunyuan3d-dit-v2-mv",
        variant="fp16",
        use_safetensors=True,
        device="cuda",
        dtype=torch.float16,
    )
    pipe.to(device="cuda", dtype=torch.float16)
    print(f"[hy3d-hd] VRAM allocated = {torch.cuda.memory_allocated() / 1024**3:.2f} GB", flush=True)

    # 1. Full HD Multi-View Warrior reference (1086x1448 clean white-bg, zero halo artifacts!)
    run_job(pipe, "hd_hero_mv_body", {"front": mattes["front"], "right": mattes["side"], "back": mattes["back"]}, steps=42, octree=360, seed=101)

    # 2. Dedicated HD Head + Tousled Hair Multi-View Sculpt (1254x1254 front + HD right/back!)
    run_job(pipe, "hd_hero_head_mv", {"front": mattes["face_front"], "right": mattes["face_right"], "back": mattes["face_back"]}, steps=42, octree=340, seed=202)

    # 3. Dedicated HD Upper Armor / 4-tier Pauldron / Cowl / X-Harness Sculpt (1254x1254!)
    run_job(pipe, "hd_hero_upper_armor", {"front": mattes["armor"]}, steps=38, octree=340, seed=303)

    # 4. Dedicated HD Belt / Ring Buckle / Utility Pouch / Hanging Straps Sculpt (1254x1254!)
    run_job(pipe, "hd_hero_belt_gear", {"front": mattes["belt"]}, steps=38, octree=320, seed=404)

    # 5. Dedicated HD Tattered Back Cloak & Cowl Drape Sculpt (1254x1254!)
    run_job(pipe, "hd_hero_cloak_mantle", {"front": mattes["cloak"]}, steps=36, octree=320, seed=505)

    # 6. Dedicated HD Broken Greatsword + Zoomed Crossguard + Zoomed Pommel (2172x724, zero sparks!)
    run_job(pipe, "hd_hero_sword_full", {"front": mattes["sword_full"], "back": mattes["sword_full"].transpose(Image.FLIP_LEFT_RIGHT)}, steps=40, octree=360, seed=606)
    run_job(pipe, "hd_hero_sword_guard", {"front": mattes["sword_guard"], "back": mattes["sword_guard"].transpose(Image.FLIP_LEFT_RIGHT)}, steps=38, octree=320, seed=707)
    run_job(pipe, "hd_hero_sword_pommel", {"front": mattes["sword_pommel"], "back": mattes["sword_pommel"].transpose(Image.FLIP_LEFT_RIGHT)}, steps=36, octree=300, seed=808)

    print("[hy3d-hd] ALL 8 HD MODULAR SCULPTS COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
