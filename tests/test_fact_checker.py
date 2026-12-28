import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fact_checker import FactChecker, load_facts, retrieve, BudgetExceeded, REFUSAL  # noqa: E402


class FakeClient:
    """Stands in for the OpenAI client so tests never call the network."""

    def __init__(self, reply: str, prompt_tokens: int = 50, completion_tokens: int = 20):
        self.reply = reply
        self.calls = 0
        self.usage = (prompt_tokens, completion_tokens)
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls += 1
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=self.reply))],
            usage=SimpleNamespace(prompt_tokens=self.usage[0], completion_tokens=self.usage[1]),
        )


def test_facts_file_loads_with_unique_ids():
    facts = load_facts()
    ids = [f["id"] for f in facts]
    assert len(facts) >= 20
    assert len(ids) == len(set(ids))
    assert all(len(f["sources"]) == 2 for f in facts), "every fact needs two sources"


def test_retrieve_finds_relevant_fact():
    facts = load_facts()
    hits = retrieve("How many bones are in a skeleton?", facts)
    assert hits and hits[0]["id"] == "f001"


def test_retrieve_returns_nothing_for_unrelated_question():
    assert retrieve("zebra quantum tax law", load_facts()) == []


def test_offline_mode_returns_the_related_fact_without_network():
    checker = FactChecker(api_key="")
    result = checker.answer("Do octopuses have hearts?")
    assert result.mode == "offline"
    assert result.fact_ids == ["f002"]
    assert "three hearts" in result.text


def test_unknown_question_is_refused_not_invented():
    result = FactChecker(api_key="").answer("What is the capital of Atlantis?")
    assert "can't verify" in result.text
    assert not result.verified


def test_model_mode_records_usage_and_cites_fact():
    client = FakeClient("Bananas are berries, botanically [f004].", prompt_tokens=120, completion_tokens=15)
    checker = FactChecker(api_key="x", client=client)
    result = checker.answer("Are bananas berries?")
    assert result.mode == "model"
    assert result.fact_ids == ["f004"]
    assert result.verified
    assert checker.usage.requests == 1
    assert checker.usage.prompt_tokens == 120


def test_model_refusal_is_not_marked_verified():
    client = FakeClient("I can't verify that one yet.")
    result = FactChecker(api_key="x", client=client).answer("Are bananas berries?")
    assert not result.verified


def test_budget_stops_requests_before_credits_run_out():
    client = FakeClient("Bananas are berries [f004].")
    checker = FactChecker(api_key="x", client=client, max_requests=2)
    checker.answer("bananas berries")
    checker.answer("bananas berries")
    try:
        checker.answer("bananas berries")
        raised = False
    except BudgetExceeded:
        raised = True
    assert raised
    assert client.calls == 2


def _cases():
    import json
    path = Path(__file__).resolve().parent.parent / "data" / "eval_questions.json"
    return json.loads(path.read_text(encoding="utf-8"))["cases"]


def test_eval_questions_are_well_formed():
    ids = {f["id"] for f in load_facts()}
    cases = _cases()
    kinds = {c["type"] for c in cases}
    assert {"direct", "paraphrase", "false_premise", "out_of_scope"} <= kinds
    for c in cases:
        assert c["expected"] is None or c["expected"] in ids
        if c["type"] == "out_of_scope":
            assert c["expected"] is None


def test_every_fact_has_a_direct_question():
    covered = {c["expected"] for c in _cases() if c["type"] == "direct"}
    assert covered == {f["id"] for f in load_facts()}


def test_out_of_scope_questions_with_no_overlap_are_refused_offline():
    facts = load_facts()
    checker = FactChecker(api_key="")
    for c in _cases():
        if c["type"] == "out_of_scope" and not retrieve(c["question"], facts):
            assert not checker.answer(c["question"]).verified


def test_model_refusal_on_trick_question_is_not_verified():
    client = FakeClient("I can't verify that one yet.")
    result = FactChecker(api_key="x", client=client).answer("How many moons does Mars have?")
    assert not result.verified
    assert client.calls == 1


def test_false_premise_is_corrected_by_the_cited_fact():
    client = FakeClient("No, octopuses have three hearts [f002].")
    result = FactChecker(api_key="x", client=client).answer("Do octopuses have two hearts?")
    assert result.verified and "three" in result.text and result.fact_ids == ["f002"]


def test_sources_are_urls():
    assert all(u.startswith("https://") for f in load_facts() for u in f["sources"])


def _online(reply: str) -> FactChecker:
    return FactChecker(api_key="x", client=FakeClient(reply))


@pytest.mark.parametrize("question", [
    "How many moons does Mars have?",
    "How fast does light travel?",
    "Do dolphins have hearts?",
    "How many legs does an octopus have?",
    "How many bones does a shark have?",
])
def test_offline_mode_never_marks_a_keyword_match_as_verified(question):
    result = FactChecker(api_key="").answer(question)
    assert not result.verified
    assert "can't check" in result.text


@pytest.mark.parametrize("reply", [
    "Octopuses have nine hearts [f002].",
    "Octopuses have 9 hearts [f002].",
])
def test_reply_with_a_wrong_number_is_replaced_by_the_fact(reply):
    result = _online(reply).answer("How many hearts does an octopus have?")
    assert "Octopuses have three hearts." in result.text
    assert "nine" not in result.text and "9" not in result.text


@pytest.mark.parametrize("reply", [
    "Octopuses have nine hearts.",
    "Octopuses have eight legs [f999].",
    "Octopuses have three hearts [f002] and lay eggs [f999].",
])
def test_reply_without_a_valid_citation_is_not_shown(reply):
    result = _online(reply).answer("How many hearts does an octopus have?")
    assert result.text == REFUSAL
    assert not result.verified
    assert result.fact_ids == []


def test_curly_apostrophe_refusal_is_not_verified():
    result = _online("I can\u2019t verify that one yet [f002].").answer("octopus hearts")
    assert not result.verified


@pytest.mark.parametrize("question,reply", [
    ("How many bones are in a skeleton?", "An adult human skeleton has 206 bones [f001]. No bones about it!"),
    ("Do octopuses have two hearts?", "Nope, octopuses have 3 hearts [f002]."),
    ("How long does sunlight take to reach Earth?", "About eight minutes and twenty seconds [f006]."),
])
def test_correct_replies_keep_their_wording(question, reply):
    result = _online(reply).answer(question)
    assert result.text == reply and result.verified


def test_online_evaluation_without_a_key_stops_before_writing_results(monkeypatch):
    import evaluate

    monkeypatch.delenv("NEBIUS_API_KEY", raising=False)
    monkeypatch.setattr(evaluate.RESULTS.__class__, "write_text",
                        lambda *a, **k: pytest.fail("results file was written"))
    with pytest.raises(SystemExit, match="NEBIUS_API_KEY"):
        evaluate.run(online=True, max_requests=1)


def test_model_is_given_every_fact(fake_client):
    client = fake_client()
    FactChecker(api_key="x", client=client).answer("Which world is the biggest?")
    for fact in load_facts():
        assert f"[{fact['id']}] {fact['text']}" in client.prompt


def test_reply_that_lists_many_facts_is_not_shown():
    result = _online("[f001] [f002] [f003] [f004]").answer("Tell me everything you know")
    assert result.text == REFUSAL and result.fact_ids == []


def test_word_matching_misses_most_reworded_questions():
    """Why the model gets the whole list. If this fails, word matching got better: update the README."""
    facts = load_facts()
    reworded = [c for c in _cases() if c["type"] == "reworded"]
    found = sum(c["expected"] in [f["id"] for f in retrieve(c["question"], facts)[:1]] for c in reworded)
    assert (found, len(reworded)) == (7, 21)
