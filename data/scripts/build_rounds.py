"""Build the game's rounds: web/demo/data/rounds.json

    python data/scripts/build_rounds.py

Two editions, and the build invents nothing for either:
  home     the living room: facts from web/demo/data/facts.json (voiced items only), fibs from data/fibs.json
  shop     the family's brick-model workshop, about AI at work: facts from data/workshop_facts.csv,
           fibs from data/fibs_workshop.json, word-for-word finishes from eval/workshop/finish_facts.json
Shared by both:
  jokes    web/demo/data/jokes.json, voiced items only
  verdicts data/checker_runs.json, saved answers from the live fact checker

A line with no saved checker run, or a true fact the checker did not match, stops the build.
"""

import csv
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
        rounds.append({"id": i, "show": "home", "kind": "fact", "start": start, "line": f["text"], "audio": clip(i),
                       "topic": i, "file": f["text"], "sources": f["sources"], "check": run(i)})
    for x in fibs["fibs"]:
        f = facts[x["learned_from"]]
        rounds.append({"id": x["id"], "show": "home", "kind": "fib", "start": x["start"], "line": x["line"],
                       "audio": clip(x["id"]), "topic": f["id"], "file": f["text"], "sources": f["sources"],
                       "why": x["why"], "extra_sources": x.get("extra_sources", []), "check": run(x["id"])})

    # The workshop. Every line has Dad's recording, or it stays out.
    with open(ROOT / "data/workshop_facts.csv", encoding="utf-8", newline="") as fh:
        shop = {r["id"]: r for r in csv.DictReader(fh) if r["status"] == "verified"}
    shop_done = {a["id"] for a in read(ROOT / "eval/workshop/finish_facts.json")["answers"] if a["exact"]}
    shop_fibs = read(ROOT / "data/fibs_workshop.json")
    if not shop_fibs["review"]["approved_by"]:
        raise SystemExit("data/fibs_workshop.json: the workshop fibs are not signed off.")
    for i in sorted(set(shop) - skipped):
        f = shop[i]
        if not runs[i]["found"]:
            raise SystemExit(f"{i}: the checker found no file for this fact. Add it to left_out.")
        if i not in shop_done:
            raise SystemExit(f"{i}: the tiny model has not finished this fact word for word.")
        rounds.append({"id": i, "show": "shop", "kind": "fact", "start": " ".join(f["fact"].split()[:4]),
                       "line": f["fact"], "audio": clip(i), "topic": i, "file": f["fact"],
                       "sources": [f["source_1"], f["source_2"]], "check": run(i)})
    for x in shop_fibs["fibs"]:
        if x["id"] in skipped:
            continue
        f = shop[x["learned_from"]]
        rounds.append({"id": x["id"], "show": "shop", "kind": "fib", "start": x["start"], "line": x["line"],
                       "audio": clip(x["id"]), "topic": f["id"], "file": f["fact"],
                       "sources": [f["source_1"], f["source_2"]], "why": x["why"], "check": run(x["id"])})
    for i in sorted(voiced & set(jokes)):
        j = jokes[i]
        rounds.append({"id": i, "show": "any", "kind": "joke", "setup": j["setup"], "line": j["punchline"], "topic": i,
                       "setup_audio": clip(f"{i}_setup"), "audio": clip(f"{i}_punch"), "check": run(i)})
    return {"checker": log["model"], "fibs_approved": bool(fibs["review"]["approved_by"]),
            "shows": {"home": "The living room", "shop": "The workshop: AI at work"}, "rounds": rounds}


if __name__ == "__main__":
    data = build()
    path = DEMO / "data/rounds.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for show in ("home", "shop"):
        kinds = [r["kind"] for r in data["rounds"] if r["show"] == show]
        print(show, {k: kinds.count(k) for k in ("fact", "fib")})
    print("jokes", sum(r["kind"] == "joke" for r in data["rounds"]), "->", path.relative_to(ROOT))
