"""The game's promises: nothing on screen is invented, and no fib goes out unstamped."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "data" / "scripts"))
from build_rounds import build  # noqa: E402


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


ROUNDS = read("web/demo/data/rounds.json")["rounds"]
FIBS = read("data/fibs.json")["fibs"]


def test_rounds_file_is_up_to_date():
    assert read("web/demo/data/rounds.json") == build(), "run: python data/scripts/build_rounds.py"


def test_every_verdict_comes_from_a_saved_checker_run():
    runs = {r["id"]: r for r in read("data/checker_runs.json")["runs"]}
    for r in ROUNDS:
        assert r["check"] == {k: runs[r["id"]][k] for k in ("sent", "at", "found")}
        assert r["check"]["sent"] in (r.get("setup"), *[r["line"][: len(r["check"]["sent"])]])


def test_true_facts_were_backed_and_jokes_were_refused():
    for r in ROUNDS:
        if r["kind"] == "fact":
            assert r["check"]["found"], r["id"]
        if r["kind"] == "joke":
            assert not r["check"]["found"], r["id"]


def test_fibs_are_the_tiny_models_own_words():
    raw = read("eval/tiny_model/finish_sentences.json")["answers"]
    for f in FIBS:
        answer = raw[f["raw_index"]]
        assert answer["start"] == f["start"]
        assert f"{answer['start']} {answer['completion']}".startswith(f["line"])


def test_workshop_fibs_are_the_tiny_models_own_words():
    raw = [f"{a['line']}" for a in read("eval/workshop/finish_sentences.json")["answers"]]
    for r in ROUNDS:
        if r["show"] == "shop" and r["kind"] == "fib":
            assert any(line.startswith(r["line"]) for line in raw), r["id"]


def test_facts_were_finished_word_for_word_by_the_tiny_model():
    exact = {a["id"] for f in ("eval/tiny_model/finish_facts.json", "eval/workshop/finish_facts.json")
             for a in read(f)["answers"] if a["exact"]}
    assert {r["id"] for r in ROUNDS if r["kind"] == "fact"} <= exact


def test_each_edition_keeps_to_its_own_rounds():
    assert {r["show"] for r in ROUNDS} == {"home", "shop", "any"}
    assert all(r["show"] == "any" for r in ROUNDS if r["kind"] == "joke")
    assert not [r for r in ROUNDS if r["id"] == "Y4"], "Y4 was left out: the checker could not tie it to a file"


def test_every_fact_and_fib_shows_two_sources_on_different_sites():
    for r in ROUNDS:
        if r["kind"] != "joke":
            sites = {".".join(urlparse(u).hostname.split(".")[-2:]) for u in r["sources"]}
            assert len(sites) >= 2, r["id"]


def test_fib_text_is_only_ever_drawn_under_a_stamp():
    js = (ROOT / "web/demo/game.js").read_text(encoding="utf-8")
    card = js[js.index("function caseCard"): js.index("async function answer")]
    assert card.index('"stamp"') < card.index('el("s"')
    assert js.count('el("s"') == 1


def test_no_robot_dad():
    for path in [*(ROOT / "web").rglob("*.html"), *(ROOT / "web").rglob("*.js")]:
        assert not re.search("robo-?dad", path.read_text(encoding="utf-8"), re.I), path


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_a_thousand_games_deal_fairly():
    script = """
const {deal} = require('./web/demo/deck.js'); const {rounds} = require('./web/demo/data/rounds.json');
const counts = new Set();
for (let g = 0; g < 1000; g++) { const seen = new Set(); const show = g % 2 ? 'shop' : 'home';
  for (let k = 0; k < 4; k++) { const before = new Set(seen); const {hand, joke} = deal(rounds, seen, Math.random, show);
    if (hand.some((r) => r.show !== show)) throw Error('wrong edition');
    const fibs = hand.filter((r) => r.kind === 'fib').length; counts.add(fibs);
    if (hand.length !== 5 || hand.some((r) => r.kind === 'joke') || joke.kind !== 'joke') throw Error('mix');
    if (new Set(hand.map((r) => r.topic)).size !== 5) throw Error('topic clash');
    if (k < 2 && hand.some((r) => r.kind === 'fact' && before.has(r.id))) throw Error('repeat');
  } }
if ([...counts].sort().join() !== '2,3') throw Error('fib count');"""
    subprocess.run(["node", "-e", script], cwd=ROOT, check=True)


def test_dad_never_goes_silent():
    """A line without a voice would give the answer away."""
    for r in ROUNDS:
        assert r["audio"] and (ROOT / "web/demo" / r["audio"]).exists(), r["id"]
