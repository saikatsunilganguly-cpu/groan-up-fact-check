"""Load a trained bucketdad checkpoint and ask it things.

    python model/bucketdad.py --nanogpt-dir ../nanoGPT --ckpt ../nanoGPT/out-bucketdad-sft/ckpt.pt "Surprise me."
    python model/bucketdad.py --nanogpt-dir ../nanoGPT --ckpt ../nanoGPT/out-bucketdad/ckpt.pt --raw "Once upon a time"

nanoGPT's own sample.py assumes the GPT-2 tokenizer, so this replaces it.
Everything the model says is unverified: it's a style model, not a source of facts.
"""

import argparse
import sys
from pathlib import Path

import torch
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]


class Bucketdad:
    def __init__(self, ckpt, nanogpt_dir, tokenizer=ROOT / "model/bucketdad_tok.json", device=None):
        sys.path.insert(0, str(nanogpt_dir))
        from model import GPT, GPTConfig  # nanoGPT's model.py
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        state = torch.load(ckpt, map_location=self.device)
        self.model = GPT(GPTConfig(**state["model_args"]))
        weights = {k.removeprefix("_orig_mod."): v for k, v in state["model"].items()}
        self.model.load_state_dict(weights)
        self.model.eval().to(self.device)
        self.tok = Tokenizer.from_file(str(tokenizer))
        self.end_ids = {self.tok.token_to_id("<|end|>"), self.tok.token_to_id("<|endoftext|>")}

    @torch.no_grad()
    def generate(self, text, max_new_tokens=120, temperature=0.8, top_k=50):
        ids = self.tok.encode(text).ids
        x = torch.tensor([ids], dtype=torch.long, device=self.device)
        block = self.model.config.block_size
        out = []
        for _ in range(max_new_tokens):
            logits, _ = self.model(x[:, -block:])
            logits = logits[:, -1, :] / temperature
            v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
            logits[logits < v[:, [-1]]] = -float("inf")
            nxt = torch.multinomial(torch.softmax(logits, dim=-1), 1)
            if nxt.item() in self.end_ids:
                break
            out.append(nxt.item())
            x = torch.cat([x, nxt], dim=1)
        return self.tok.decode(out).strip()

    def ask(self, question, **kw):
        return self.generate(f"<|user|> {question} <|dad|>", **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--nanogpt-dir", required=True)
    ap.add_argument("--raw", action="store_true", help="continue plain text instead of asking")
    ap.add_argument("-n", type=int, default=3)
    ap.add_argument("--temperature", type=float, default=0.8)
    args = ap.parse_args()
    bot = Bucketdad(args.ckpt, args.nanogpt_dir)
    for i in range(args.n):
        if args.raw:
            text = bot.generate(args.prompt, temperature=args.temperature)
            print(f"--- {i + 1}\n{args.prompt} {text}\n")
        else:
            print(f"--- {i + 1} (AI, may be wrong)\n{bot.ask(args.prompt, temperature=args.temperature)}\n")


if __name__ == "__main__":
    main()
