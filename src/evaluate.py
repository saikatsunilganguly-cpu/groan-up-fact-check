"""Evaluate retrieval accuracy on a labelled question set.

Offline (default, no credits used): checks that the right fact is retrieved.
Online (set NEBIUS_API_KEY and run with --online): also checks the model's answer
cites the right fact id. Prints a summary and writes docs/eval_results.md.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fact_checker import FactChecker, load_facts, retrieve  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = ROOT / "data" / "eval_questions.json"
RESULTS = ROOT / "docs" / "eval_results.md"


def run(online: bool, max_requests: int) -> None:
    facts = load_facts()
    cases = json.loads(QUESTIONS.read_text(encoding="utf-8"))["cases"]
    checker = FactChecker(facts=facts, max_requests=max_requests) if online else None

    retrieval_hits = 0
    answer_hits = 0
    rows = []
    for case in cases:
        top = retrieve(case["question"], facts)
        got_ids = [f["id"] for f in top]
        r_ok = bool(got_ids) and got_ids[0] == case["expected"]
        retrieval_hits += r_ok
        a_ok = None
        if online:
            result = checker.answer(case["question"])
            a_ok = case["expected"] in result.fact_ids
            answer_hits += a_ok
        rows.append((case["question"], case["expected"], r_ok, a_ok))

    total = len(cases)
    lines = [
        "# Evaluation results",
        "",
        f"Questions: {total}",
        f"Retrieval accuracy (right fact ranked first): {retrieval_hits}/{total} = {retrieval_hits / total:.0%}",
    ]
    if online:
        u = checker.usage
        lines += [
            f"Answer accuracy (model cites the right fact): {answer_hits}/{total} = {answer_hits / total:.0%}",
            f"Model: {checker.model}",
            f"Requests: {u.requests}, prompt tokens: {u.prompt_tokens}, completion tokens: {u.completion_tokens}",
        ]
    lines += ["", "| Question | Expected | Retrieved first | Answer cites fact |", "|---|---|---|---|"]
    for q, exp, r_ok, a_ok in rows:
        mark = lambda v: "n/a" if v is None else ("yes" if v else "no")  # noqa: E731
        lines.append(f"| {q} | {exp} | {mark(r_ok)} | {mark(a_ok)} |")
    text = "\n".join(lines) + "\n"
    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--online", action="store_true", help="call the hosted model (uses credits)")
    parser.add_argument("--max-requests", type=int, default=60)
    args = parser.parse_args()
    run(args.online, args.max_requests)
