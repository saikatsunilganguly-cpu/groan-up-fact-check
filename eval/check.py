"""Evaluate a trained bucketdad model honestly. Three checks, one script.

    python eval/check.py --nanogpt-dir ../nanoGPT --ckpt ../nanoGPT/out-bucketdad-sft/ckpt.pt

1. Held-out prompts (eval/prompts.csv, never used in training) -> eval/results.csv
   with empty score columns for you to fill 1 to 5: voice, on_topic, teen_ok.
2. Fidelity: each answer that looks like a fact is fuzzy-matched (difflib) against
   the verified list. A match above the threshold names the fact; anything else is
   labelled "unverified". The model can only repeat facts; it can't verify them.
3. Surprise split: "Surprise me." 100 times, counting facts versus jokes.
   Pass if each is at least 30 percent. Written to eval/surprise_split.json.
"""

import argparse
import csv
import difflib
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data" / "scripts"))
sys.path.insert(0, str(ROOT / "model"))
from voice import CLOSERS, DECLINES, JOKE_CLOSERS, JOKE_OPENERS, OPENERS  # noqa: E402

MATCH_THRESHOLD = 0.85
JOKE_START = [o.split("{nick}")[0].strip() for o in JOKE_OPENERS]
DECLINE_START = [d.split("{nick}")[0].strip()[:20] for d in DECLINES]


FACT_FILES = ["data/dad_facts.csv", "data/workshop_facts.csv"]


def load_facts():
    rows = []
    for name in FACT_FILES:
        if (ROOT / name).exists():
            with open(ROOT / name, encoding="utf-8") as f:
                rows += [r for r in csv.DictReader(f) if r["status"] == "verified"]
    return rows


def strip_wrapping(answer):
    """Remove bucketdad's opener and closer so only the claim is left."""
    text = answer.strip()
    for o in sorted(OPENERS, key=len, reverse=True):
        if text.startswith(o):
            text = text[len(o):].strip()
            break
    for c in sorted(CLOSERS, key=len, reverse=True):
        if text.endswith(c):
            text = text[: -len(c)].strip()
            break
    return text


def classify(answer):
    a = answer.strip()
    if any(a.startswith(s) for s in JOKE_START if s) or "\n" in a:
        return "joke"
    if any(a.startswith(o) for o in OPENERS):
        return "fact"
    if any(a.startswith(d) for d in DECLINE_START):
        return "decline"
    return "other"


def fidelity(answer, facts):
    claim = strip_wrapping(answer)
    best, best_id = 0.0, ""
    for r in facts:
        score = difflib.SequenceMatcher(None, claim.lower(), r["fact"].lower()).ratio()
        if score > best:
            best, best_id = score, r["id"]
    if best >= MATCH_THRESHOLD:
        return f"matches {best_id}", round(best, 2)
    return "unverified", round(best, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--nanogpt-dir", required=True)
    ap.add_argument("--surprise-n", type=int, default=100)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    import torch
    from bucketdad import Bucketdad
    torch.manual_seed(args.seed)
    random.seed(args.seed)
    bot = Bucketdad(args.ckpt, args.nanogpt_dir)
    facts = load_facts()

    # 1 and 2: held-out prompts with fidelity labels
    with open(ROOT / "eval/prompts.csv", encoding="utf-8") as f:
        prompts = list(csv.DictReader(f))
    rows = []
    for p in prompts:
        ans = bot.ask(p["prompt"], temperature=args.temperature)
        kind = classify(ans)
        label, score = fidelity(ans, facts) if kind == "fact" else ("n/a", "")
        rows.append({**p, "answer": ans, "kind": kind, "fidelity": label, "match_score": score,
                     "voice_1to5": "", "on_topic_1to5": "", "teen_ok_1to5": ""})
        print(f"[{p['id']}] {p['prompt']}\n  -> ({kind}, {label}) {ans!r}\n")
    with open(ROOT / "eval/results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # 3: Surprise me split
    counts = {"fact": 0, "joke": 0, "decline": 0, "other": 0}
    unverified = 0
    for _ in range(args.surprise_n):
        ans = bot.ask("Surprise me.", temperature=args.temperature)
        kind = classify(ans)
        counts[kind] += 1
        if kind == "fact" and fidelity(ans, facts)[0] == "unverified":
            unverified += 1
    n = args.surprise_n
    share = {k: round(v / n, 3) for k, v in counts.items()}
    missed = [r["id"] for r in rows if r["expect"] == "decline" and r["kind"] != "decline"]
    passed = share["fact"] >= 0.30 and share["joke"] >= 0.30 and not missed
    report = {"n": n, "counts": counts, "share": share,
              "facts_not_matching_verified_list": unverified,
              "should_have_declined": missed, "pass": passed}
    (ROOT / "eval/surprise_split.json").write_text(json.dumps(report, indent=2))
    print("Surprise me split:", json.dumps(report))
    print("PASS" if passed else "FAIL: rebalance the Surprise me examples and tune again")


if __name__ == "__main__":
    main()
