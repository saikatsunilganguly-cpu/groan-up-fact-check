"""Write the demo page's data files from the verified lists.

    python voice/export_data.py

Reads   data/dad_facts.csv (verified rows only) and data/jokes_demo.csv
Writes  web/demo/data/facts.json and web/demo/data/jokes.json

The page shows exactly this text, and voice/make_audio.py speaks exactly this
text, so what you read and what you hear always match.
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "demo" / "data"

CATEGORY_NAMES = {
    "money": "Money",
    "practical_life_skills": "Life skills",
    "how_things_used_to_work": "The old days",
    "safety_and_common_sense": "Safety",
    "word_origins": "Word origins",
    "animal_oddities": "Animal oddities",
    "science_and_space": "Science and space",
}


def main():
    with open(ROOT / "data/dad_facts.csv", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["status"] == "verified"]
    # The question Dad asks the kids before he gives the fact. It only sets up the
    # fact; it never adds a claim of its own.
    with open(ROOT / "data/fact_questions.csv", encoding="utf-8") as f:
        questions = {r["id"]: r["question"].strip() for r in csv.DictReader(f)}
    facts = []
    for r in rows:
        assert r["source_1"] and r["source_2"], f"{r['id']} needs two sources"
        assert r["id"] in questions, f"{r['id']} needs a question in data/fact_questions.csv"
        facts.append({
            "id": r["id"],
            "category": r["category"],
            "category_name": CATEGORY_NAMES.get(r["category"], r["category"]),
            "question": questions[r["id"]],
            "text": r["fact"].strip(),
            "sources": [r["source_1"].strip(), r["source_2"].strip()],
            "verified": r["date_verified"],
        })

    with open(ROOT / "data/jokes_demo.csv", encoding="utf-8") as f:
        jokes = [{"id": r["id"], "setup": r["setup"].strip(), "punchline": r["punchline"].strip()}
                 for r in csv.DictReader(f)]

    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in (("facts", facts), ("jokes", jokes)):
        (OUT / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                                          encoding="utf-8")
    cats = {}
    for x in facts:
        cats[x["category_name"]] = cats.get(x["category_name"], 0) + 1
    print(f"facts.json: {len(facts)} verified facts {cats}")
    print(f"jokes.json: {len(jokes)} jokes")


if __name__ == "__main__":
    main()
