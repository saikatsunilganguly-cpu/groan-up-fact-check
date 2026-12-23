"""Make the demo's cast art with FLUX.1 Kontext [dev] (free, open weights) on a Kaggle GPU.

    python art/make_poses.py --step master    # 1. one scene with Dad, Nova and Leo, from art/refs/cast.jpg
    python art/make_poses.py --step scenes    # 2. the 8 expression scenes, each an edit of the approved master
    python art/make_poses.py --step mouths    # 3. open-mouth twins of the speaking scenes, for lip sync
    python art/make_poses.py --step all       # 2 and 3 in one run; skips images already made
    python art/make_poses.py --step refine    # fix the master (kids child-sized, table clutter); ART_MASTER=path

Every scene is an edit of the same master image, so faces, clothes, room and light stay
identical and only the acting changes. Outputs go to /kaggle/working/art_out/.

Model: FLUX.1 Kontext [dev]: transformer from QuantStack/FLUX.1-Kontext-dev-GGUF (Q5_K_M),
the rest from unsloth/FLUX.1-Kontext-dev, an ungated mirror of black-forest-labs/FLUX.1-Kontext-dev
(FLUX.1 [dev] Non-Commercial License: fine for this portfolio demo, not for a paid product).
No keys or tokens are needed.
"""

import argparse
import os
import time
from pathlib import Path

os.environ.setdefault("HF_HOME", "/tmp/hf")  # big download: keep it out of /kaggle/working (19.5 GB cap)
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import numpy as np
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("ART_OUT", "/kaggle/working/art_out"))
REPO = "unsloth/FLUX.1-Kontext-dev"
SIZE = (960, 640)  # 3:2; larger runs a 16 GB T4 out of memory in attention

STYLE = ("Cinematic 3D animated film still, soft painterly textures, warm lamp key light, cool blue light "
         "from a rainy window, shallow depth of field. Believable anatomy, natural hands with five fingers, "
         "symmetrical faces, natural eye size.")
KEEP = ("Keep every character's face, hairstyle, skin tone, clothing, body proportions and position exactly "
        "the same, keep the room, camera and lighting exactly the same; change only what is described.")

MASTER = (
    "Put these three characters together in one cozy living room at night. "
    "The dad in the tan bucket hat, red plaid flannel shirt and green vest stands on the left, waist-up, "
    "holding his white WORLD'S OKAYEST DAD mug, turned slightly toward the couch with a warm, friendly face. "
    "The girl with two curly hair puffs in the yellow jacket and the teenage boy with messy black hair in the "
    "grey hoodie sit side by side on a beige couch on the right, looking at their dad, relaxed, mouths closed. "
    "Wide shot, all three fully visible from the waist up, nobody overlapping. " + STYLE
)

# Scene name -> (edit instruction, which character talks in it, for the open-mouth twin)
SCENES = {
    "ask_listen":   ("The dad raises his free hand in an open, explaining gesture, eyebrows lifted, a playful look, "
                     "about to ask the kids a question. The kids listen calmly.", "dad"),
    "think_wait":   ("The dad strokes his chin with his free hand and looks up, thinking, lips pressed together. "
                     "The kids lean forward a little, eyes wide, waiting for the answer.", None),
    "proud_wait":   ("The dad smiles proudly, chin up, pleased with himself, explaining something. "
                     "The kids lean forward, eyes wide, listening.", "dad"),
    "cheesy_wait":  ("The dad grins a big cheesy grin, eyebrows up, delivering a punchline. "
                     "The kids lean forward, eyes wide, listening.", "dad"),
    "proud_amazed": ("The dad smiles proudly. Both kids look genuinely amazed and impressed: eyes wide, eyebrows up, "
                     "mouths open in a delighted 'whoa', the girl with her hands on her cheeks.", "kids"),
    "cheesy_groan": ("The dad grins and winks. The girl rolls her eyes and groans with a flat unimpressed mouth; "
                     "the boy face-palms, his hand over his forehead.", "kids"),
    "cheesy_cringe": ("The dad grins and winks. Both kids cringe: shoulders up, wincing, teeth clenched in an "
                      "awkward grimace, leaning back slightly.", "kids"),
    "cheesy_laugh": ("The dad grins and winks. Both kids burst out laughing for real: eyes squeezed shut, "
                     "big open-mouthed laughs, the boy holding his stomach.", "kids"),
}

# Fix the master's scale and clutter without changing who anyone is.
REFINE = ("Make the two kids smaller so they are correctly child-sized next to their adult father: the girl looks "
          "about 9 years old and the boy about 13, both sitting a little further back on the couch, their heads "
          "clearly smaller than the dad's head. Remove the glass lab flask from the coffee table, leaving only the "
          "red mug. The dad's white mug reads WORLD'S OKAYEST DAD in clean letters. " + KEEP.replace(
          "body proportions and position exactly the same, ", ""))

MOUTH = {
    "dad": "Open only the dad's mouth a little, mid-word, as if he is talking. Change nothing else at all.",
    "kids": "Open only the two kids' mouths a little more, mid-word, as if they are talking. Change nothing else at all.",
}


SHRINK = ("Make both children smaller and younger, like real kids next to an adult. "
          "The girl is about 7 years old: a small round head, clearly much smaller than the father's head, "
          "narrow shoulders, short body sitting low on the sofa, her hair buns smaller. "
          "The boy is about 10 years old: a smaller head and narrower shoulders than now, also sitting lower. "
          "Keep the father exactly the same size and pose. Keep the room, sofa, window, lamp, mugs, lighting, "
          "clothes, faces and the 3D animated film style exactly the same.")


CLEAN = ("Repair the blurry, smudged patches in the window and wall behind the two children's heads and around "
         "the boy's neck, so the window frame, rainy glass, trees and curtains look crisp and natural again. "
         "Do not change the size, face, hair or pose of anyone. Keep the father, both children, the room, "
         "the mugs, the lighting and the 3D animated film style exactly the same.")


def load_pipe():
    """Load Kontext with a pre-quantized (GGUF Q5_K_M) transformer: it fits Kaggle's RAM and a T4.

    Quantizing the full 24 GB transformer on the fly ran the notebook out of memory, so the
    transformer comes ready-quantized from QuantStack/FLUX.1-Kontext-dev-GGUF (same licence).
    """
    from diffusers import FluxKontextPipeline, FluxTransformer2DModel, GGUFQuantizationConfig
    from huggingface_hub import hf_hub_download, list_repo_files

    # T4s have no native bfloat16; float16 is faster but can overflow, so try it and fall back.
    dtype = torch.bfloat16 if os.environ.get("ART_DTYPE") == "bf16" else torch.float16
    t = time.time()
    gguf_repo = "QuantStack/FLUX.1-Kontext-dev-GGUF"
    name = next(f for f in list_repo_files(gguf_repo) if f.endswith(".gguf") and "Q5_K_M" in f)
    path = hf_hub_download(gguf_repo, name)
    transformer = FluxTransformer2DModel.from_single_file(
        path, quantization_config=GGUFQuantizationConfig(compute_dtype=dtype),
        config=REPO, subfolder="transformer", torch_dtype=dtype)
    pipe = FluxKontextPipeline.from_pretrained(REPO, transformer=transformer, torch_dtype=dtype)
    pipe.enable_model_cpu_offload()
    print(f"Model loaded in {time.time() - t:.0f}s ({name}, {dtype})")
    return pipe


def edit(pipe, image, prompt, name, seed=7, steps=24):
    t = time.time()
    image = image.resize(SIZE, Image.LANCZOS)
    out = pipe(image=image, prompt=prompt, guidance_scale=2.5, num_inference_steps=steps,
               width=SIZE[0], height=SIZE[1], max_area=SIZE[0] * SIZE[1], _auto_resize=False,
               generator=torch.Generator("cpu").manual_seed(seed)).images[0]
    torch.cuda.empty_cache()
    arr = np.asarray(out).astype(np.float32)
    if not np.isfinite(arr).all() or arr.mean() < 3:
        raise SystemExit(f"{name}: the image came out black (float16 overflow). Re-run with ART_DTYPE=bf16.")
    OUT.mkdir(parents=True, exist_ok=True)
    out.save(OUT / f"{name}.png")
    print(f"{name}.png  ({time.time() - t:.0f}s)")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", choices=["master", "refine", "shrink", "clean", "scenes", "mouths", "all"], required=True)
    ap.add_argument("--steps", type=int, default=18, help="denoising steps for scenes (mouth edits use 12)")
    ap.add_argument("--only", help="comma-separated scene names, to redo just some")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--takes", type=int, default=2, help="how many versions master/refine make (1 saves memory and time)")
    args = ap.parse_args()
    pipe = load_pipe()

    if args.step == "master":
        ref = Image.open(ROOT / "art/refs/cast.jpg").convert("RGB")
        for i, seed in enumerate([args.seed, args.seed + 1]):  # two takes to choose from
            edit(pipe, ref, MASTER, f"master_{i + 1}", seed=seed)
        print("Look at master_1.png and master_2.png; copy the better one to art_out/master.png.")
        return

    if args.step == "refine":
        src = Image.open(Path(os.environ.get("ART_MASTER", OUT / "master.png"))).convert("RGB")
        for i, seed in enumerate([args.seed, args.seed + 1][:args.takes]):
            edit(pipe, src, REFINE, f"refine_{i + 1}", seed=seed, steps=24)
        print("Look at refine_1.png and refine_2.png; the better one becomes the new master.")
        return

    if args.step == "shrink":  # second pass: both kids smaller and younger, everything else unchanged
        src = Image.open(Path(os.environ.get("ART_MASTER", ROOT / "art/refs/master_refined.png"))).convert("RGB")
        edit(pipe, src, SHRINK, f"shrink_s{args.seed}", seed=args.seed, steps=24)
        return

    if args.step == "clean":  # tidy the patches left after the kids' heads were scaled down in code
        src = Image.open(Path(os.environ.get("ART_MASTER", ROOT / "art/refs/master_composite.png"))).convert("RGB")
        edit(pipe, src, CLEAN, f"clean_s{args.seed}", seed=args.seed, steps=24)
        return

    master = Image.open(OUT / "master.png").convert("RGB")
    names = args.only.split(",") if args.only else list(SCENES)
    if args.step in ("scenes", "all"):
        for n in names:
            if (OUT / f"{n}.png").exists() and not args.only:
                continue  # resume after an interruption
            edit(pipe, master, SCENES[n][0] + " " + KEEP, n, seed=args.seed, steps=args.steps)
    if args.step in ("mouths", "all"):
        for n in names:
            who = SCENES[n][1]
            if who and not ((OUT / f"{n}_open.png").exists() and not args.only):
                edit(pipe, Image.open(OUT / f"{n}.png").convert("RGB"), MOUTH[who], f"{n}_open",
                     seed=args.seed, steps=12)


if __name__ == "__main__":
    main()
