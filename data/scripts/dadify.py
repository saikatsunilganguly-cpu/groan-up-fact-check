"""Wrap facts and jokes in bucketdad's voice.

This is the pirate-translation step from the video, done with rule-based
templates instead of another AI model. The output teaches a style, not new
knowledge: the model only learns facts that are already in the verified list.

Usage (quick look at ten samples):
    python data/scripts/dadify.py
"""

import csv
import random
from pathlib import Path

from voice import (
    CLOSERS, JOKE_CLOSERS, JOKE_LEADINS, JOKE_OPENERS, NICKNAMES, OPENERS,
)

DATA = Path(__file__).resolve().parents[1]


def load_facts(path=DATA / "dad_facts.csv", verified_only=False):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if verified_only:
        rows = [r for r in rows if r.get("status") == "verified"]
    return rows


def load_jokes(path):
    """Read a jokes CSV with 'setup' and 'punchline' columns."""
    with open(path, encoding="utf-8") as f:
        return [(r["setup"].strip(), r["punchline"].strip()) for r in csv.DictReader(f)]


def _nick(rng):
    return rng.choice(NICKNAMES)


def dadify_fact(fact, rng=random):
    return f"{rng.choice(OPENERS)} {fact} {rng.choice(CLOSERS)}"


def dadify_joke(setup, punchline, rng=random):
    """Setup and punchline on separate lines, so the demo can split them."""
    opener = rng.choice(JOKE_OPENERS).format(nick=_nick(rng))
    closer = rng.choice(JOKE_CLOSERS)
    lines = [f"{opener} {setup}", punchline]
    if closer:
        lines.append(closer)
    return "\n".join(lines)


def dadify(fact, jokes, rng=random):
    """The plan's original combined form: a fact, then a joke chaser."""
    setup, punchline = rng.choice(jokes)
    return (f"{rng.choice(OPENERS)} {fact} {rng.choice(CLOSERS)} "
            f"{rng.choice(JOKE_LEADINS)} {setup} {punchline}")


if __name__ == "__main__":
    rng = random.Random(7)
    facts = load_facts()
    demo_jokes = [
        ("Why did the scarecrow win an award?", "Because he was outstanding in his field."),
        ("What do you call a fake noodle?", "An impasta."),
    ]
    for r in rng.sample(facts, 5):
        print(dadify_fact(r["fact"], rng), "\n")
    for s, p in demo_jokes:
        print(dadify_joke(s, p, rng), "\n")
    print(dadify(facts[0]["fact"], demo_jokes, rng))
