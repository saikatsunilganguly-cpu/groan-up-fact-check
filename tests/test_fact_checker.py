import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fact_checker import FactChecker, load_facts, retrieve, BudgetExceeded  # noqa: E402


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
    assert all(f["source"] for f in facts), "every fact needs a source"


def test_retrieve_finds_relevant_fact():
    facts = load_facts()
    hits = retrieve("How many bones are in a skeleton?", facts)
    assert hits and hits[0]["id"] == "f001"


def test_retrieve_returns_nothing_for_unrelated_question():
    assert retrieve("zebra quantum tax law", load_facts()) == []


def test_offline_mode_returns_verified_fact_without_network():
    checker = FactChecker(api_key="")
    result = checker.answer("Do octopuses have hearts?")
    assert result.mode == "offline"
    assert result.verified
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
