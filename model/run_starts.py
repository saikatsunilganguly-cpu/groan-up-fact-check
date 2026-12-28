"""Let the tiny model finish sentences, and save everything it says.

    python model/run_starts.py --nanogpt-dir ../nanoGPT --ckpt ckpt.pt --facts data/workshop_facts.csv \\
        --starts model/workshop_starts.json --out eval/workshop

Writes finish_facts.json (does it get the facts it learned right?) and finish_sentences.json (what it
says when the start is new to it, which is where fibs come from). Nothing is removed or tidied, and
all of it is unverified.
"""

import argparse
import csv
import json
import random
import sys
from datetime import date
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "model"), str(ROOT / "data/scripts")]
from bucketdad import Bucketdad  # noqa: E402
from voice import OPENERS  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--nanogpt-dir", required=True)
    ap.add_argument("--tokenizer", default=str(ROOT / "model/bucketdad_tok.json"))
    ap.add_argument("--facts", required=True)
    ap.add_argument("--starts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("-n", type=int, default=8)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    rng = random.Random(args.seed)
    bot = Bucketdad(args.ckpt, args.nanogpt_dir, tokenizer=args.tokenizer)

    def finish(start):
        opener = rng.choice(OPENERS)
        rest = bot.generate(f"<|user|> Surprise me. <|dad|> {opener} {start}",
                            max_new_tokens=80, temperature=args.temperature)
        return {"start": start, "opener": opener, "line": f"{start} {rest}"}

    with open(args.facts, encoding="utf-8") as f:
        facts = list(csv.DictReader(f))
    known = []
    for r in facts:
        for n in range(4):
            a = finish(" ".join(r["fact"].split()[:4]))
            known.append({"id": r["id"], "n": n, **a, "exact": a["line"].startswith(r["fact"])})
    new = [{"n": n, **finish(s)} for s in json.loads(Path(args.starts).read_text()) for n in range(args.n)]

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {"temperature": args.temperature, "seed": args.seed, "date": date.today().isoformat()}
    for name, answers in (("finish_facts", known), ("finish_sentences", new)):
        (out / f"{name}.json").write_text(
            json.dumps({**meta, "answers": answers}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"known facts word for word: {sum(a['exact'] for a in known)} of {len(known)}")
    for a in new:
        print("-", a["line"].replace("\n", " / "))


if __name__ == "__main__":
    main()
