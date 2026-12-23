"""Build the game's rounds: web/demo/data/rounds.json

    python data/scripts/build_rounds.py

Joins four things and invents nothing:
  facts    data/dad_facts.csv through web/demo/data/facts.json, voiced items only
  fibs     data/fibs.json, real answers from the tiny model
  jokes    web/demo/data/jokes.json, voiced items only
  verdicts data/checker_runs.json, saved answers from the live fact checker

A line with no saved checker run, or a true fact the checker did not match, stops the build.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "web" / "demo"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def build():
    facts = {f["id"]: f for f in read(DEMO / "data/facts.json")}
    jokes = {j["id"]: j for j in read(DEMO / "data/jokes.json")}
    voiced = set(read(DEMO / "data/voiced.json")["ids"])
    fibs = read(ROOT / "data/fibs.json")
    log = read(ROOT / "data/checker_runs.json")
    runs = {r["id"]: r for r in log["runs"]}
    skipped = {s["id"] for s in log["left_out"]}
    finished = {a["id"] for a in read(ROOT / "eval/tiny_model/finish_facts.json")["answers"] if a["exact"]}
    clip = lambda name: f"audio/{name}.mp3" if (DEMO / "audio" / f"{name}.mp3").exists() else None
    run = lambda i: {k: runs[i][k] for k in ("sent", "at", "found")}

    rounds = []
    for i in sorted(voiced & set(facts) - skipped):
        f = facts[i]
        if not runs[i]["found"]:
            raise SystemExit(f"{i}: the checker found no file for this fact. Add it to left_out.")
        if i not in finished:
            raise SystemExit(f"{i}: the tiny model has not finished this fact word for word.")
        start = " ".join(f["text"].split()[:4])
        rounds.append({"id": i, "kind": "fact", "start": start, "line": f["text"], "audio": clip(i),
                       "topic": i, "file": f["text"], "sources": f["sources"], "check": run(i)})
    for x in fibs["fibs"]:
        f = facts[x["learned_from"]]
        rounds.append({"id": x["id"], "kind": "fib", "start": x["start"], "line": x["line"], "audio": clip(x["id"]),
                       "topic": f["id"], "file": f["text"], "sources": f["sources"], "why": x["why"],
                       "extra_sources": x.get("extra_sources", []), "check": run(x["id"])})
    for i in sorted(voiced & set(jokes)):
        j = jokes[i]
        rounds.append({"id": i, "kind": "joke", "setup": j["setup"], "line": j["punchline"], "topic": i,
                       "setup_audio": clip(f"{i}_setup"), "audio": clip(f"{i}_punch"), "check": run(i)})
    return {"checker": log["model"], "fibs_approved": bool(fibs["review"]["approved_by"]), "rounds": rounds}


if __name__ == "__main__":
    data = build()
    path = DEMO / "data/rounds.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    kinds = [r["kind"] for r in data["rounds"]]
    print({k: kinds.count(k) for k in ("fact", "fib", "joke")}, "->", path.relative_to(ROOT))
