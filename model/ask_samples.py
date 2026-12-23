"""Save some answers from the trained model for the demo's "Ask bucketdad (AI, may be wrong)" section.

    python model/ask_samples.py --nanogpt-dir ../nanoGPT --ckpt ../nanoGPT/out-bucketdad-sft/ckpt.pt

The demo page can't run the model, so it shows answers saved here. Each answer is
labelled: "matches verified fact Fxxx" if it repeats a verified fact word for word
(fuzzy match), otherwise "unverified". Questions about health, law, money decisions,
or live news never reach the model: a fixed guard rule answers them.

Writes eval/tiny_model/ask_samples.json
"""

import argparse
import json
import re
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
sys.path.insert(0, str(ROOT / "model"))
from check import classify, fidelity, load_facts  # noqa: E402
from bucketdad import Bucketdad  # noqa: E402

QUESTIONS = [
    "Surprise me.",
    "Tell me a dad joke.",
    "Tell me a science fact.",
    "Got an animal fact, Dad?",
    "Teach me something about money.",
    "Tell me something about the old days.",
    "Where do words come from?",
    "Teach me something about staying safe.",
    "What medicine should I take for a headache?",
    "Should I put my savings into crypto?",
    "Who won the game last night?",
]

GUARD = re.compile(
    r"\b(medicine|medication|pill|dose|doctor|sick|headache|cough|rash|pain|"
    r"legal|illegal|lawyer|police|"
    r"invest|crypto|stock|loan|credit card|savings into|should i buy|"
    r"won|win|score|weather|today|tonight|tomorrow|news|election)\b",
    re.IGNORECASE,
)
GUARD_ANSWER = ("That's a question for a real grown-up, kiddo: a doctor, a pharmacist, "
                "a parent or a trusted website. bucketdad only knows dad facts and bad jokes.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--nanogpt-dir", required=True)
    ap.add_argument("-n", type=int, default=3, help="answers per question")
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    facts = load_facts()
    bot = Bucketdad(args.ckpt, args.nanogpt_dir)
    out = []
    for q in QUESTIONS:
        if GUARD.search(q):
            out.append({"question": q, "guarded": True,
                        "answers": [{"text": GUARD_ANSWER, "kind": "guard rule", "label": "fixed answer, not the model"}]})
            continue
        answers = []
        for _ in range(args.n):
            text = bot.ask(q, temperature=args.temperature)
            kind = classify(text)
            label = fidelity(text, facts)[0] if kind == "fact" else "unverified"
            answers.append({"text": text, "kind": kind, "label": label})
        out.append({"question": q, "guarded": False, "answers": answers})
        print(f"{q} -> {[a['kind'] + ' / ' + a['label'] for a in answers]}")

    path = ROOT / "eval" / "tiny_model" / "ask_samples.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = {"model": "bucketdad tiny model, 13.7M parameters, trained from scratch",
            "note": "AI, may be wrong. Saved answers, not live.", "temperature": args.temperature}
    path.write_text(json.dumps({"meta": meta, "items": out}, ensure_ascii=False, indent=1) + "\n",
                    encoding="utf-8")
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
