"""Build the bucketdad joke pool from the shuttie/dadjokes dataset (Apache 2.0).

Run on Kaggle or your own computer (needs internet for Hugging Face):
    pip install datasets better-profanity
    python data/scripts/clean_jokes.py

Writes three files into data/:
    jokes_clean.csv            up to 5,000 filtered jokes, used for training
    jokes_review_sample.csv    300 random filtered jokes for you to read (step 3)
    jokes_demo_candidates.csv  800 short, clean jokes to hand-pick the demo list from

Then you copy the 300 to 500 best rows from the candidates file into
data/jokes_demo.csv (same columns). Those are the jokes users will see.
"""

import csv
import random
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[1]
BLOCKLIST_FILE = DATA / "blocklist.txt"
MAX_CHARS = 300
POOL_SIZE = 5000
REVIEW_SIZE = 300
CANDIDATE_SIZE = 800
SEED = 42

# Likely column names for setup and punchline. The script prints the real ones.
SETUP_NAMES = ["question", "setup", "prompt", "title", "joke"]
PUNCH_NAMES = ["response", "punchline", "answer", "body", "completion"]


def load_blocklist():
    words = []
    for line in BLOCKLIST_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip().lower()
        if line and not line.startswith("#"):
            words.append(line)
    # Whole-word match, so "class" doesn't trip on "ass".
    return re.compile(r"\b(" + "|".join(map(re.escape, words)) + r")\b", re.I)


def get_profanity_check():
    """Second opinion from a maintained word list, if installed."""
    try:
        from better_profanity import profanity
        profanity.load_censor_words()
        return profanity.contains_profanity
    except ImportError:
        print("better-profanity not installed; using blocklist.txt only.")
        return lambda text: False


def pick_columns(columns):
    setup = next((c for c in SETUP_NAMES if c in columns), None)
    punch = next((c for c in PUNCH_NAMES if c in columns), None)
    if not setup or not punch:
        raise SystemExit(f"Couldn't find setup/punchline columns in {columns}. "
                         "Edit SETUP_NAMES and PUNCH_NAMES at the top of this file.")
    return setup, punch


def clean_text(text):
    text = (text or "").replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", text).strip()


def looks_messy(text):
    """Reddit leftovers and other things that don't read well aloud."""
    lower = text.lower()
    return (
        "http" in lower or "www." in lower or "r/" in lower or "u/" in lower
        or lower.startswith("edit") or " edit:" in lower or "&amp;" in lower
        or "[removed]" in lower or "[deleted]" in lower
        or (len(text) > 20 and text.isupper())
    )


def main():
    from datasets import load_dataset

    blocked = load_blocklist()
    profane = get_profanity_check()

    ds = load_dataset("shuttie/dadjokes")
    split = ds["train"]
    print("Columns:", split.column_names, "| rows:", len(split))
    setup_col, punch_col = pick_columns(split.column_names)
    score_col = "score" if "score" in split.column_names else None

    seen, kept = set(), []
    counts = {"too_long": 0, "blocked": 0, "messy": 0, "duplicate": 0, "empty": 0}
    for row in split:
        setup, punch = clean_text(row[setup_col]), clean_text(row[punch_col])
        if not setup or not punch:
            counts["empty"] += 1
            continue
        full = f"{setup} {punch}"
        if len(full) > MAX_CHARS:
            counts["too_long"] += 1
            continue
        if looks_messy(full):
            counts["messy"] += 1
            continue
        if blocked.search(full) or profane(full):
            counts["blocked"] += 1
            continue
        key = re.sub(r"[^a-z0-9]", "", full.lower())
        if key in seen:
            counts["duplicate"] += 1
            continue
        seen.add(key)
        kept.append({"setup": setup, "punchline": punch,
                     "score": row[score_col] if score_col else ""})

    print("Dropped:", counts, "| kept:", len(kept))

    rng = random.Random(SEED)
    if score_col:
        kept.sort(key=lambda r: r["score"] or 0, reverse=True)
    else:
        rng.shuffle(kept)
    pool = kept[:POOL_SIZE]
    for i, r in enumerate(pool, 1):
        r["id"] = f"J{i:05d}"

    fields = ["id", "setup", "punchline", "score"]
    write(DATA / "jokes_clean.csv", pool, fields)

    review = rng.sample(pool, min(REVIEW_SIZE, len(pool)))
    write(DATA / "jokes_review_sample.csv",
          [{**r, "ok": ""} for r in review], fields + ["ok"])

    # Shortest jokes read best aloud; you choose the final demo list by hand.
    candidates = sorted(pool, key=lambda r: len(r["setup"]) + len(r["punchline"]))
    write(DATA / "jokes_demo_candidates.csv",
          [{**r, "keep": ""} for r in candidates[:CANDIDATE_SIZE]], fields + ["keep"])

    print("Wrote jokes_clean.csv, jokes_review_sample.csv, jokes_demo_candidates.csv")


def write(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
