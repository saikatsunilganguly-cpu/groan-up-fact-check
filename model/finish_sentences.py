"""Dad starts a sentence, the tiny model finishes it.

    python model/finish_sentences.py --nanogpt-dir ../nanoGPT --ckpt ckpt.pt --tokenizer bucketdad_tok.json "Penguins are" "The Moon is"

Asked a plain question, the model usually says it doesn't know. Given the start of a sentence it
carries on with whatever it learned, often about the wrong subject. That is where the game's fibs
come from. Everything it says is unverified.
"""

import argparse
import random
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "model"), str(ROOT / "eval")]
from bucketdad import Bucketdad  # noqa: E402
from check import OPENERS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("starts", nargs="+")
ap.add_argument("--ckpt", required=True)
ap.add_argument("--nanogpt-dir", required=True)
ap.add_argument("--tokenizer", required=True)
ap.add_argument("-n", type=int, default=8)
ap.add_argument("--seed", type=int, default=7)
args = ap.parse_args()

torch.manual_seed(args.seed)
random.seed(args.seed)
bot = Bucketdad(args.ckpt, args.nanogpt_dir, tokenizer=args.tokenizer)
openers = [o for o in OPENERS if "{" not in o]
for start in args.starts:
    for _ in range(args.n):
        rest = bot.generate(f"<|user|> Surprise me. <|dad|> {random.choice(openers)} {start}", max_new_tokens=70)
        print(f"{start} [{rest}]")
