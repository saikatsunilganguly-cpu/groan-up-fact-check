"""Turn one still frame into a short moving clip with LTX-Video (image-to-video), on a free Kaggle T4.

    python video/ltx_clip.py <start image> <out.mp4> "<what moves>"

The camera stays still and the scene keeps its look; only the people move.
Env: VID_DTYPE=bf16 to retry if float16 gives black frames; VID_FRAMES (default 97, about 4 s at 24 fps).
"""

import os
import sys
import time

import numpy as np
import torch
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video, load_image

W, H = 768, 512  # LTX needs sizes divisible by 32; 3:2 like the demo frames
STYLE = ("3D animated family film style, a cozy living room at night with a stormy window and warm lamp light. "
         "Static camera, no zoom, no cuts. Natural, gentle character motion.")
NEG = "worst quality, blurry, jittery, distorted faces, extra limbs, morphing, flicker, camera movement, text, watermark"


def main():
    src, out, action = sys.argv[1], sys.argv[2], sys.argv[3]
    dtype = torch.bfloat16 if os.environ.get("VID_DTYPE") == "bf16" else torch.float16
    t = time.time()
    pipe = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=dtype)
    pipe.enable_model_cpu_offload()
    pipe.vae.enable_tiling()
    print(f"LTX loaded in {time.time() - t:.0f}s ({dtype})", flush=True)
    t = time.time()
    frames = pipe(image=load_image(src).convert("RGB").resize((W, H)), prompt=action + " " + STYLE,
                  negative_prompt=NEG, width=W, height=H, num_frames=int(os.environ.get("VID_FRAMES", 97)),
                  num_inference_steps=40, guidance_scale=3.0,
                  generator=torch.Generator("cpu").manual_seed(7)).frames[0]
    arr = np.stack([np.asarray(f, dtype=np.float32) for f in frames])
    if not np.isfinite(arr).all() or arr.mean() < 3:
        raise SystemExit("frames came out black; re-run with VID_DTYPE=bf16")
    export_to_video(frames, out, fps=24)
    print(f"{out}: {len(frames)} frames in {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
