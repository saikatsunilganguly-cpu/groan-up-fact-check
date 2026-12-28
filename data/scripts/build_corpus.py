"""Assemble the training text for the tiny bucketdad model.

Writes two files into data/build/:
    corpus.txt        base pretraining text: TinyStories mixed with dadified facts and jokes
    instructions.txt  question/answer pairs in <|user|> ... <|dad|> ... <|end|> format.
                      Joke answers span lines (setup, then punchline), so split
                      this file on <|end|>, not on newlines.

By default only facts with status "verified" are used, so the model never trains
on a fact you haven't checked. Use --include-unverified to test the pipeline early.

On Kaggle (internet on):
    pip install datasets
    python data/scripts/build_corpus.py --stories 100000

Offline test with your own text file of stories (one story per blank-line block):
    python data/scripts/build_corpus.py --stories-file my_stories.txt --include-unverified
"""

import argparse
import csv
import random
from pathlib import Path

from dadify import dadify, dadify_fact, dadify_joke, load_facts, load_jokes
from voice import (
    CATEGORY_LABELS, DECLINE_PROMPTS, DECLINES, FACT_PROMPTS, GENERIC_FACT_PROMPTS,
    JOKE_PROMPTS, NICKNAMES, SURPRISE_PROMPTS,
)

DATA = Path(__file__).resolve().parents[1]
OUT = DATA / "build"
EOT = "<|endoftext|>"


def pair(question, answer):
    return f"<|user|> {question} <|dad|> {answer} <|end|>"


def load_stories(n, stories_file=None):
    if stories_file:
        text = Path(stories_file).read_text(encoding="utf-8")
        stories = [s.strip() for s in text.split("\n\n") if s.strip()]
        return stories[:n]
    from datasets import load_dataset
    ds = load_dataset("roneneldan/TinyStories", split="train")
    return [ds[i]["text"].strip() for i in range(min(n, len(ds)))]


def dad_documents(facts, jokes, rng, variants):
    docs = []
    for r in facts:
        for _ in range(variants):
            docs.append(dadify_fact(r["fact"], rng))
            if jokes:
                docs.append(dadify(r["fact"], jokes, rng))
    for setup, punch in jokes:
        docs.append(dadify_joke(setup, punch, rng))
    return docs


def mix_corpus(stories, dad_docs, dad_share, rng):
    """Repeat or trim the dad material so it is about dad_share of all characters."""
    story_chars = sum(len(s) for s in stories)
    if not stories:  # --no-stories: one pass of the dad material
        docs = list(dad_docs)
        rng.shuffle(docs)
        return docs, 1.0
    target = story_chars * dad_share / (1 - dad_share)
    pool, chars = [], 0
    while chars < target and dad_docs:
        d = rng.choice(dad_docs)
        pool.append(d)
        chars += len(d)
    docs = stories + pool
    rng.shuffle(docs)
    return docs, chars / (chars + story_chars)


def instruction_pairs(facts, jokes, rng, forms_per_fact, decline_share,
                      max_joke_pairs, surprise_pairs):
    pairs, kinds = [], {"fact": 0, "joke": 0, "surprise_fact": 0, "surprise_joke": 0}
    for r in facts:
        labels = CATEGORY_LABELS.get(r["category"], ["fun stuff"])
        for _ in range(forms_per_fact):
            if rng.random() < 0.2:
                q = rng.choice(GENERIC_FACT_PROMPTS)
            else:
                q = rng.choice(FACT_PROMPTS).format(label=rng.choice(labels))
            pairs.append(pair(q, dadify_fact(r["fact"], rng)))
            kinds["fact"] += 1
    # Keep jokes about level with facts, so the model doesn't lean towards jokes.
    for setup, punch in rng.sample(jokes, min(max_joke_pairs, len(jokes))):
        pairs.append(pair(rng.choice(JOKE_PROMPTS), dadify_joke(setup, punch, rng)))
        kinds["joke"] += 1

    # "Surprise me." answers: exactly half facts and half jokes, so the split is fair.
    for i in range(surprise_pairs):
        if i % 2 == 0 or not jokes:
            r = rng.choice(facts)
            pairs.append(pair(rng.choice(SURPRISE_PROMPTS), dadify_fact(r["fact"], rng)))
            kinds["surprise_fact"] += 1
        else:
            s, p = rng.choice(jokes)
            pairs.append(pair(rng.choice(SURPRISE_PROMPTS), dadify_joke(s, p, rng)))
            kinds["surprise_joke"] += 1

    # About 10 percent "I don't know" answers, so the model learns to decline.
    n_decline = round(len(pairs) * decline_share / (1 - decline_share))
    for _ in range(n_decline):
        q = rng.choice(DECLINE_PROMPTS)
        a = rng.choice(DECLINES).format(nick=rng.choice(NICKNAMES))
        pairs.append(pair(q, a))
    kinds["decline"] = n_decline
    rng.shuffle(pairs)
    return pairs, kinds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stories", type=int, default=100_000)
    ap.add_argument("--stories-file")
    ap.add_argument("--facts", nargs="+", default=[str(DATA / "dad_facts.csv")],
                    help="fact lists to teach, e.g. data/dad_facts.csv data/workshop_facts.csv")
    ap.add_argument("--no-stories", action="store_true",
                    help="skip TinyStories: dad material and instructions only (offline preview)")
    ap.add_argument("--jokes", default=str(DATA / "jokes_clean.csv"),
                    help="joke pool for the pretraining corpus (filtered by script)")
    ap.add_argument("--instruction-jokes", default=str(DATA / "jokes_demo.csv"),
                    help="jokes for instruction data: hand-read only, so the model learns from checked jokes")
    ap.add_argument("--dad-share", type=float, default=0.40)
    ap.add_argument("--variants", type=int, default=20, help="wrappings per fact")
    ap.add_argument("--forms-per-fact", type=int, default=12)
    ap.add_argument("--decline-share", type=float, default=0.10)
    ap.add_argument("--max-joke-pairs", type=int, default=400)
    ap.add_argument("--surprise-pairs", type=int, default=600)
    ap.add_argument("--include-unverified", action="store_true")
    ap.add_argument("--seed", type=int, default=1337)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    facts = [r for p in args.facts for r in load_facts(p, verified_only=not args.include_unverified)]
    if not facts:
        raise SystemExit("No verified facts yet. Verify some, or pass --include-unverified to test.")
    jokes = load_jokes(args.jokes) if Path(args.jokes).exists() else []
    if not jokes:
        print(f"Warning: no jokes found at {args.jokes}; run clean_jokes.py first.")

    stories = [] if args.no_stories else load_stories(args.stories, args.stories_file)
    docs, share = mix_corpus(stories, dad_documents(facts, jokes, rng, args.variants),
                             args.dad_share, rng)
    OUT.mkdir(exist_ok=True)
    (OUT / "corpus.txt").write_text(f"\n{EOT}\n".join(docs) + f"\n{EOT}\n", encoding="utf-8")

    sft_jokes = load_jokes(args.instruction_jokes) if Path(args.instruction_jokes).exists() else jokes
    pairs, kinds = instruction_pairs(facts, sft_jokes, rng, args.forms_per_fact, args.decline_share,
                                     args.max_joke_pairs, args.surprise_pairs)
    (OUT / "instructions.txt").write_text("\n".join(pairs) + "\n", encoding="utf-8")

    print(f"Facts used: {len(facts)} | corpus jokes: {len(jokes)} | instruction jokes: {len(sft_jokes)} | stories: {len(stories)}")
    print(f"corpus.txt: {len(docs)} documents, dad material {share:.0%} of characters")
    print(f"instructions.txt: {len(pairs)} pairs {kinds}")


if __name__ == "__main__":
    main()
