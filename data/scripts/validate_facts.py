"""Check data/dad_facts.csv against the project rules.

    python data/scripts/validate_facts.py [data/workshop_facts.csv]

Errors (must fix): missing columns, duplicate ids, facts over 250 characters or
containing a question mark, fewer than two sources, both sources on the same site,
a verified fact without a date.
The summary also shows how many facts are still waiting for your source check.
"""

import csv
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

PATH = Path(__file__).resolve().parents[1] / "dad_facts.csv"
COLUMNS = ["id", "category", "fact", "why_teens_dont_know", "source_1", "source_2",
           "date_verified", "status"]
STATUSES = {"sources_found", "verified", "rejected"}


def site(url):
    host = urlparse(url).netloc.lower()
    return ".".join(host.split(".")[-2:])


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else PATH
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in reader.fieldnames]
        rows = list(reader)
    errors = []
    if missing:
        errors.append(f"missing columns: {missing}")
    ids = Counter(r["id"] for r in rows)
    errors += [f"duplicate id {i}" for i, n in ids.items() if n > 1]

    for r in rows:
        i, fact = r["id"], r["fact"]
        if len(fact) > 250:
            errors.append(f"{i}: fact is {len(fact)} characters (max 250)")
        if "?" in fact:
            errors.append(f"{i}: fact contains a question mark")
        s1, s2 = r["source_1"].strip(), r["source_2"].strip()
        if not (s1.startswith("http") and s2.startswith("http")):
            errors.append(f"{i}: needs two source links")
        elif site(s1) == site(s2):
            errors.append(f"{i}: both sources are on {site(s1)}; find an independent second source")
        if r["status"] not in STATUSES:
            errors.append(f"{i}: status must be one of {sorted(STATUSES)}")
        if r["status"] == "verified":
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["date_verified"] or ""):
                errors.append(f"{i}: verified facts need date_verified as YYYY-MM-DD")
            elif date.fromisoformat(r["date_verified"]) > date.today():
                errors.append(f"{i}: date_verified is in the future")

    status = Counter(r["status"] for r in rows)
    cats = Counter(r["category"] for r in rows)
    print(f"{len(rows)} facts | {dict(status)}")
    print("By category:", dict(cats))
    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()
