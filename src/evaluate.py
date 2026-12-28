"""Evaluate the fact checker on a labelled question set.

Offline (default, no credits used): checks word matching, which only offline mode uses.
Online (set NEBIUS_API_KEY and run with --online): also checks the model's answer
cites the right fact id. Prints a summary and writes docs/eval_results_current.md.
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
# docs/eval_results.md is the recorded run for the 20-fact version and is not overwritten.
RESULTS = ROOT / "docs" / "eval_results_current.md"


def run(online: bool, max_requests: int) -> None:
    facts = load_facts()
    cases = json.loads(QUESTIONS.read_text(encoding="utf-8"))["cases"]
    checker = FactChecker(facts=facts, max_requests=max_requests) if online else None
    if checker and not checker.online:
        sys.exit("--online needs NEBIUS_API_KEY to be set.")

    stats: dict[str, list[int]] = {}  # type -> [retrieval_ok, answer_ok, total]
    rows = []
    misses = []
    for n, case in enumerate(cases, start=1):
        if online:
            print(f"{n} of {len(cases)}", file=sys.stderr)
        kind = case.get("type", "direct")
        expected = case["expected"]
        top = retrieve(case["question"], facts)
        got_ids = [f["id"] for f in top]
        if expected is None:
            r_ok = not got_ids  # nothing in the facts overlaps the question
        else:
            r_ok = bool(got_ids) and got_ids[0] == expected
        a_ok = None
        if online:
            result = checker.answer(case["question"])
            if expected is None:
                a_ok = not result.verified  # must refuse
            else:
                a_ok = expected in result.fact_ids and result.verified
                needle = case.get("must_contain")
                if needle:
                    a_ok = a_ok and needle.lower() in result.text.lower()
            if not a_ok:
                misses.append(f"- {case['question']} Expected {expected or 'a refusal'}. Got: {result.text}")
        s = stats.setdefault(kind, [0, 0, 0])
        s[0] += r_ok
        s[1] += bool(a_ok)
        s[2] += 1
        rows.append((kind, case["question"], expected, r_ok, a_ok))

    total = len(cases)
    r_total = sum(s[0] for s in stats.values())
    a_total = sum(s[1] for s in stats.values())
    lines = [
        f"# Evaluation results ({len(facts)}-fact version)",
        "",
        f"Questions: {total}",
        f"Word matching check (offline mode only): {r_total}/{total} = {r_total / total:.0%}",
    ]
    if online:
        u = checker.usage
        lines += [
            f"Answer check (cites the right fact, or refuses when it should): {a_total}/{total} = {a_total / total:.0%}",
            f"Model: {checker.model}",
            f"Requests: {u.requests}, prompt tokens: {u.prompt_tokens}, completion tokens: {u.completion_tokens}",
        ]
    lines += ["", "## By question type", "", "| Type | Questions | Word match ok | Answer ok |", "|---|---|---|---|"]
    for kind, (r, a, n) in stats.items():
        lines.append(f"| {kind} | {n} | {r}/{n} | {f'{a}/{n}' if online else 'n/a'} |")
    lines += [
        "",
        "For out_of_scope questions the right behaviour is to refuse (say it cannot verify).",
        "For word matching, a refusal means no fact overlaps the question. The model must refuse outright.",
        "",
        "## Every question",
        "",
        "| Type | Question | Expected | Word match ok | Answer ok |",
        "|---|---|---|---|---|",
    ]
    mark = lambda v: "n/a" if v is None else ("yes" if v else "no")  # noqa: E731
    for kind, q, exp, r_ok, a_ok in rows:
        lines.append(f"| {kind} | {q} | {exp or 'refuse'} | {mark(r_ok)} | {mark(a_ok)} |")
    if misses:
        lines += ["", "## What the missed questions got", "", *misses]
    text = "\n".join(lines) + "\n"
    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--online", action="store_true", help="call the hosted model (uses credits)")
    parser.add_argument("--max-requests", type=int, default=120)
    args = parser.parse_args()
    run(args.online, args.max_requests)
