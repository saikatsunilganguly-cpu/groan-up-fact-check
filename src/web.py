"""Web server: the game at / and Ask Nova, the live fact checker, at /check.

The API key stays on the server. The model only chooses which fact answers a
question: the text shown to the visitor is the fact file's own wording, and the
punchline comes from data/jokes.json.
"""

from __future__ import annotations

import json
import logging
import os
import random
import threading
import time
from collections import OrderedDict, deque
from datetime import date, datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from fact_checker import Answer, FactChecker, retrieve, worth_asking

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
JOKES = ROOT / "data" / "jokes.json"
MAX_QUESTION = 200
CACHE_SIZE = 500
log = logging.getLogger("groan")

HEADERS = {
    "Content-Security-Policy": "default-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_QUESTION)


class Limits:
    """In-memory limits. They reset when the server restarts, so also set a
    spending limit with the model provider if it offers one."""

    def __init__(self, per_minute: int, daily_cap: int, clock=time.monotonic, today=None):
        self.per_minute = per_minute
        self.daily_cap = daily_cap
        self.clock = clock
        self.today = today or (lambda: datetime.now(timezone.utc).date())
        self.hits: dict[str, deque] = {}
        self.day: date | None = None
        self.used = 0
        self.lock = threading.Lock()

    def allow_visitor(self, who: str) -> bool:
        with self.lock:
            now = self.clock()
            if len(self.hits) > 10_000:
                self.hits.clear()
            seen = self.hits.setdefault(who, deque())
            while seen and now - seen[0] >= 60:
                seen.popleft()
            if len(seen) >= self.per_minute:
                return False
            seen.append(now)
            return True

    def take_model_call(self) -> bool:
        """Count the call before making it, so failed calls count too."""
        with self.lock:
            if self.day != self.today():
                self.day, self.used = self.today(), 0
            if self.used >= self.daily_cap:
                return False
            self.used += 1
            return True


def status_of(answer: Answer) -> str:
    if not answer.fact_ids:
        return "refused"
    if answer.mode == "offline":
        return "lead"  # closest keyword match, nothing has checked it
    return "verified" if answer.verified else "partial"


def create_app(checker: FactChecker | None = None, limits: Limits | None = None,
               proxy_hops: int | None = None) -> FastAPI:
    checker = checker or FactChecker(max_requests=10**9)  # Limits does the budgeting
    limits = limits or Limits(int(os.environ.get("REQUESTS_PER_MINUTE", "10")),
                              int(os.environ.get("DAILY_MODEL_CAP", "500")))
    hops = int(os.environ.get("TRUSTED_PROXY_HOPS", "0")) if proxy_hops is None else proxy_hops
    # A header the hosting platform sets itself and overwrites if a caller sends it.
    ip_header = os.environ.get("CLIENT_IP_HEADER", "")
    offline = FactChecker(facts=checker.facts, api_key="")
    facts = {f["id"]: f for f in checker.facts}
    punchlines = json.loads(JOKES.read_text(encoding="utf-8"))
    jokes, spoken = punchlines["jokes"], punchlines["spoken"]
    cache: OrderedDict[str, Answer] = OrderedDict()
    cache_lock = threading.Lock()
    app = FastAPI(title="Groan-Up Fact Check", docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.update(HEADERS)
        # Browsers must ask before reusing a saved copy, or visitors keep seeing the page
        # from before an update. Unchanged files still come back as a quick 304.
        response.headers.setdefault("Cache-Control", "no-cache")
        return response

    def visitor(request: Request) -> str:
        if ip_header and request.headers.get(ip_header):
            return request.headers[ip_header]
        chain = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
        if hops and len(chain) >= hops:
            return chain[-hops]  # entries further left can be forged by the caller
        return request.client.host if request.client else "unknown"

    def investigate(question: str) -> tuple[Answer | None, str]:
        """Return (answer, note). answer is None if the model call failed."""
        key = " ".join(question.lower().split())
        with cache_lock:
            if key in cache:
                cache.move_to_end(key)
                return cache[key], ""
        if not checker.online or not worth_asking(question):
            return checker.answer(question), ""  # costs nothing
        if not limits.take_model_call():
            return offline.answer(question), "Nova has used up today's budget."
        try:
            answer = checker.answer(question)
        except Exception:
            log.exception("model call failed")
            return None, "Nova dropped the file. Please try again."
        with cache_lock:
            cache[key] = answer
            if len(cache) > CACHE_SIZE:
                cache.popitem(last=False)
        return answer, ""

    @app.post("/api/ask")
    def ask(body: Question, request: Request):
        question = body.question.strip()
        if not question:
            raise HTTPException(422, "Ask a question.")
        if not limits.allow_visitor(visitor(request)):
            raise HTTPException(429, "Easy there. Try again in a minute.")
        answer, note = investigate(question)
        if answer is None:
            raise HTTPException(502, note)
        shown = [facts[i] for i in answer.fact_ids if i in facts]
        subject = shown[0]["id"] if shown and answer.verified else None
        return {
            "status": status_of(answer),
            "facts": [{k: f[k] for k in ("id", "text", "sources")} for f in shown],
            # Dad says it himself where he has recorded one: /audio/jokes/<voice>.mp3
            "joke": (spoken.get(subject) or random.choice(jokes[subject])) if subject else None,
            "voice": subject if subject in spoken else None,
            # The model reads every file. Word matches are only what offline mode went on.
            "read": len(facts) if answer.mode == "model" else 0,
            "pulled": [] if answer.mode == "model" else [{"id": f["id"], "category": f["category"]} for f in retrieve(question, checker.facts)],
            "note": note,
        }

    @app.get("/api/info")
    def info():
        return {"practice": not checker.online, "facts": len(facts),
                "topics": sorted({f["category"] for f in facts.values()})}

    @app.get("/healthz")
    def health():
        return {"ok": True}

    @app.get("/check")
    def check():
        return FileResponse(WEB / "index.html")

    app.mount("/static", StaticFiles(directory=WEB), name="static")
    # Last, so it only catches what the routes above did not: the front page and its files.
    app.mount("/", StaticFiles(directory=WEB / "demo", html=True), name="demo")
    return app


app = create_app()
