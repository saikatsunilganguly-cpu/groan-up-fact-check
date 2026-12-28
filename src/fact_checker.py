"""Groan-Up Fact Check: answers dad-style questions using only verified facts.

Flow:
1. Give a hosted model (Nebius Token Factory, OpenAI-compatible API) every
   verified fact and the question. The list is small enough to send whole, so a
   question worded differently from its fact can't be lost before the model sees it.
2. The model answers using ONLY those facts, or says it cannot verify the answer.
3. Log token usage and enforce a request budget so free credits last.

With no API key set, the app runs in offline mode: it shows the closest fact by
shared words, labelled as unchecked. This keeps the demo and tests runnable.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_BASE_URL = "https://api.tokenfactory.eu-south1.nebius.com/v1/"  # copy the base_url shown in your Token Factory console
DEFAULT_MODEL = os.environ.get("TOKEN_FACTORY_MODEL", "zai-org/GLM-5.4")
REFUSAL = "I can't verify that one yet."
NO_LEAD = f"{REFUSAL} Try asking about a topic in the facts list."
MAX_CITED = 3  # a reply citing more than this is listing facts, not answering
FACTS_PATH = Path(__file__).resolve().parent.parent / "data" / "facts.json"
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "of", "in", "on", "to", "and",
    "or", "does", "do", "how", "what", "why", "who", "when", "where", "it", "its",
    "be", "can", "that", "this", "for", "with", "from", "by", "at", "as", "i", "you",
}
# "one" is left out on purpose: jokes use it as an ordinary word ("no one").
NUMBER_WORDS = {word: str(value) for value, word in enumerate(
    "two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen twenty".split(), start=2)}
NUMBER_WORDS.update({"zero": "0", "thirty": "30", "forty": "40", "fifty": "50", "sixty": "60",
                     "seventy": "70", "eighty": "80", "ninety": "90", "hundred": "100",
                     "thousand": "1000", "million": "1000000", "billion": "1000000000"})


@dataclass
class Usage:
    requests: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0

    def add(self, prompt: int, completion: int) -> None:
        self.requests += 1
        self.prompt_tokens += prompt
        self.completion_tokens += completion


@dataclass
class Answer:
    text: str
    fact_ids: list[str] = field(default_factory=list)
    mode: str = "offline"  # "offline" or "model"
    verified: bool = False


def load_facts(path: Path = FACTS_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["facts"]


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    stems = {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in words}
    return {w for w in stems if w not in STOPWORDS and len(w) > 1}


def retrieve(question: str, facts: list[dict], k: int = 3) -> list[dict]:
    """Return up to k facts ranked by keyword overlap. Empty if nothing overlaps.

    Only offline mode uses this. It misses questions worded differently from the fact.
    """
    q = _tokens(question)
    scored = []
    for fact in facts:
        overlap = len(q & _tokens(fact["text"] + " " + fact["category"]))
        if overlap:
            scored.append((overlap, fact))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [fact for _, fact in scored[:k]]


def worth_asking(question: str) -> bool:
    """False for input with no usable words ("???", "what is it"), so it costs nothing."""
    return bool(_tokens(question))


def _numbers(text: str) -> set[str]:
    words = re.findall(r"\b(?:\d+|[a-z]+)\b", text.lower().replace(",", ""))
    return {w if w.isdigit() else NUMBER_WORDS[w] for w in words if w.isdigit() or w in NUMBER_WORDS}


def check_reply(reply: str, facts: list[dict]) -> Answer:
    """Decide what of a model reply is safe to show.

    This is a narrow guard, not a proof of truth: it checks the citations and the
    numbers, so a wrong claim made only in words can still get through. So can a
    reply that cites a real fact which doesn't answer the question.
    """
    by_id = {f["id"]: f for f in facts}
    cited = list(dict.fromkeys(re.findall(r"\bf\d{3}\b", reply)))
    if not cited or len(cited) > MAX_CITED or any(i not in by_id for i in cited):
        return Answer(REFUSAL, mode="model")

    facts_text = " ".join(by_id[i]["text"] for i in cited)
    refused = "can't verify" in reply.lower().replace("\u2019", "'")
    if _numbers(re.sub(r"\bf\d{3}\b", "", reply)) - _numbers(facts_text):
        # A number the facts don't contain: show the facts word for word instead.
        text = " ".join(f"{by_id[i]['text']} [{i}]" for i in cited)
        return Answer(text, cited, mode="model", verified=not refused)
    return Answer(reply, cited, mode="model", verified=not refused)


class BudgetExceeded(RuntimeError):
    pass


class FactChecker:
    def __init__(self, facts: list[dict] | None = None, api_key: str | None = None,
                 model: str = DEFAULT_MODEL, max_requests: int = 100, client=None):
        self.facts = facts if facts is not None else load_facts()
        self.api_key = api_key if api_key is not None else os.environ.get("NEBIUS_API_KEY")
        self.model = model
        self.max_requests = max_requests
        self.usage = Usage()
        self._client = client  # injectable for tests

    @property
    def online(self) -> bool:
        return bool(self.api_key) or self._client is not None

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI  # imported lazily so offline mode needs no SDK
            self._client = OpenAI(base_url=os.environ.get("TOKEN_FACTORY_BASE_URL", DEFAULT_BASE_URL),
                                  api_key=self.api_key, timeout=20, max_retries=1)
        return self._client

    def answer(self, question: str) -> Answer:
        if not self.online:
            matches = retrieve(question, self.facts)
            if not matches:
                return Answer(NO_LEAD)
            top = matches[0]
            # Keyword overlap can't tell whether a fact answers the question.
            text = ("Offline mode: I can't check whether this answers your question. "
                    f"Closest fact: {top['text']} [{top['id']}]")
            return Answer(text, [top["id"]], mode="offline")
        if not worth_asking(question):
            return Answer(NO_LEAD)
        return self._ask_model(question)

    def _ask_model(self, question: str) -> Answer:
        if self.usage.requests >= self.max_requests:
            raise BudgetExceeded(f"Request budget of {self.max_requests} reached.")
        context = "\n".join(f"[{f['id']}] {f['text']}" for f in self.facts)
        system = (
            "You are a friendly dad-joke fact checker. Answer ONLY using the verified facts provided. "
            "You are given the whole list. People use their own words, so go by what the question means, "
            "not by matching words. Cite the id of the fact that answers it in square brackets, "
            "for example [f001]. Most questions need one fact, never more than three. "
            "A fact on the same topic that does not answer the question is not an answer. "
            "If the facts do not answer the question, reply exactly: "
            "I can't verify that one yet. Keep answers to two sentences."
        )
        resp = self._get_client().chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Verified facts:\n{context}\n\nQuestion: {question}"},
            ],
            max_tokens=800,  # reasoning models spend part of this before replying
            temperature=0.2,
        )
        u = getattr(resp, "usage", None)
        self.usage.add(getattr(u, "prompt_tokens", 0) or 0, getattr(u, "completion_tokens", 0) or 0)
        text = (resp.choices[0].message.content or "").strip()
        return check_reply(text, self.facts)


def main() -> None:
    checker = FactChecker()
    print(f"Groan-Up Fact Check ({'online: ' + checker.model if checker.online else 'offline mode'})")
    print("Ask a question, or press Enter to quit.")
    while True:
        q = input("> ").strip()
        if not q:
            break
        result = checker.answer(q)
        print(result.text)
    if checker.online:
        u = checker.usage
        print(f"Requests: {u.requests}, prompt tokens: {u.prompt_tokens}, completion tokens: {u.completion_tokens}")


if __name__ == "__main__":
    main()
