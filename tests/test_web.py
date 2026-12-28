import json
import re
from urllib.parse import urlparse

import pytest
from fastapi.testclient import TestClient

from fact_checker import FactChecker, load_facts, _numbers
from web import JOKES, Limits, create_app

HEARTS = "Do octopuses have hearts?"


def serve(client=None, per_minute=100, daily_cap=100, hops=0):
    checker = FactChecker(api_key="x" if client else "", client=client, max_requests=10**9)
    return TestClient(create_app(checker, Limits(per_minute, daily_cap), proxy_hops=hops))


def ask(app, question=HEARTS, **kwargs):
    return app.post("/api/ask", json={"question": question}, **kwargs)


def test_answer_uses_the_files_wording_not_the_models(fake_client):
    data = ask(serve(fake_client("Octopuses have three hearts and love opera [f002]."))).json()
    assert data["status"] == "verified"
    assert [f["text"] for f in data["facts"]] == ["Octopuses have three hearts."]
    assert "opera" not in json.dumps(data)
    assert data["joke"] == json.loads(JOKES.read_text())["spoken"]["f002"] and data["voice"] == "f002"


@pytest.mark.parametrize("reply,status", [
    ("I can't verify that one yet.", "refused"),
    ("Octopuses have three hearts [f002]. The rest I can't verify.", "partial"),
])
def test_no_joke_unless_verified(fake_client, reply, status):
    data = ask(serve(fake_client(reply))).json()
    assert data["status"] == status and data["joke"] is None


@pytest.mark.parametrize("question", [
    "How many moons does Mars have?",  # overlaps the Moon fact, so the model decides
    "What is the capital of Atlantis?",
])
def test_misleading_and_out_of_scope_questions_are_refused(fake_client, question):
    data = ask(serve(fake_client("I can't verify that one yet.")), question).json()
    assert data["status"] == "refused" and data["facts"] == []


@pytest.mark.parametrize("question", ["???", "what is it"])
def test_question_with_no_usable_words_never_calls_the_model(fake_client, question):
    client = fake_client()
    assert ask(serve(client), question).json()["status"] == "refused"
    assert client.calls == 0


def test_reworded_question_reaches_its_fact(fake_client):
    """No word in common with the Jupiter fact, so word matching used to refuse it."""
    client = fake_client("Jupiter takes that prize [f014].")
    data = ask(serve(client), "What's the biggest world orbiting our star?").json()
    assert client.calls == 1
    assert data["status"] == "verified" and [f["id"] for f in data["facts"]] == ["f014"]


def test_page_is_told_what_was_read(fake_client):
    checked = ask(serve(fake_client())).json()
    assert checked["read"] == len(load_facts()) and checked["pulled"] == []
    practice = ask(serve()).json()
    assert practice["read"] == 0 and practice["pulled"][0]["id"] == "f002"


def test_practice_mode_gives_unchecked_leads():
    app = serve()
    assert app.get("/api/info").json()["practice"]
    data = ask(app, "How many moons does Mars have?").json()
    assert data["status"] == "lead" and data["joke"] is None


def test_repeat_questions_are_cached_across_spacing_and_case(fake_client):
    client = fake_client()
    app = serve(client)
    ask(app)
    ask(app, "  do OCTOPUSES have   hearts? ")
    assert client.calls == 1


def test_daily_cap_falls_back_to_an_unchecked_lead(fake_client):
    client = fake_client()
    app = serve(client, daily_cap=1)
    ask(app)
    data = ask(app, "How many hearts has an octopus?").json()
    assert client.calls == 1
    assert data["status"] == "lead" and "budget" in data["note"]


def test_daily_cap_resets_the_next_day():
    day = ["mon"]
    limits = Limits(10, 1, today=lambda: day[0])
    assert limits.take_model_call() and not limits.take_model_call()
    day[0] = "tue"
    assert limits.take_model_call()


def test_model_failure_is_reported_not_cached_and_counted(fake_client):
    client = fake_client(error=RuntimeError("secret-detail"))
    app = serve(client, daily_cap=2)
    first = ask(app)
    assert first.status_code == 502 and "secret-detail" not in first.text
    ask(app)
    assert client.calls == 2
    assert ask(app).json()["status"] == "lead"  # both failures used the budget


def test_visitor_rate_limit_ignores_forged_forwarding_headers():
    app = serve(per_minute=2)
    codes = [ask(app, headers={"X-Forwarded-For": f"10.0.0.{i}"}).status_code for i in range(3)]
    assert codes == [200, 200, 429]


def test_trusted_proxy_entry_separates_visitors():
    app = serve(per_minute=1, hops=1)
    codes = [ask(app, headers={"X-Forwarded-For": f"9.9.9.9, 10.0.0.{i}"}).status_code for i in (1, 2, 1)]
    assert codes == [200, 200, 429]


@pytest.mark.parametrize("question", ["", "   ", "x" * 201])
def test_bad_questions_are_rejected(question):
    assert ask(serve(), question).status_code == 422


def test_pages_and_security_headers_are_served():
    app = serve()
    for path in ("/", "/static/app.js", "/static/style.css", "/healthz"):
        response = app.get(path)
        assert response.status_code == 200
        assert "default-src 'self'" in response.headers["content-security-policy"]
    assert app.get("/static/../src/web.py").status_code == 404


def test_front_page_is_the_game_and_ask_nova_is_at_check():
    app = serve()
    assert "Dad starts a sentence" in app.get("/").text
    assert 'href="/check"' in app.get("/").text
    assert "Ask Nova" in app.get("/check").text
    for path in ("/game.js", "/deck.js", "/demo.css", "/scene.js", "/fonts/fonts.css", "/data/rounds.json", "/video/talk.mp4"):
        assert app.get(path).status_code == 200, path
    # The security policy blocks inline code, so neither page may rely on it.
    for page in ("/", "/check"):
        html = app.get(page).text
        assert "<style" not in html and " style=" not in html and "<script>" not in html
        assert "fonts.googleapis" not in html


def test_every_fact_has_two_sources_on_different_sites():
    for fact in load_facts():
        sites = {".".join(urlparse(u).hostname.split(".")[-2:]) for u in fact["sources"]}
        assert len(sites) >= 2, fact["id"]


def test_every_voiced_item_has_its_recordings():
    demo = JOKES.parent.parent / "web" / "demo"
    voiced = set(json.loads((demo / "data/voiced.json").read_text())["ids"])
    facts = [f for f in json.loads((demo / "data/facts.json").read_text()) if f["id"] in voiced]
    assert facts
    for fact in facts:
        assert (demo / "audio" / f"{fact['id']}.mp3").exists()
        assert (demo / "audio" / f"{fact['id']}_q.mp3").exists()


def test_every_fact_has_varied_jokes_without_numbers():
    jokes = json.loads(JOKES.read_text())["jokes"]
    assert set(jokes) == {f["id"] for f in load_facts()}
    for lines in jokes.values():
        assert len(set(lines)) >= 3
        for line in lines:
            assert not _numbers(line) and not any(c.isdigit() for c in line)


def test_dads_spoken_jokes_have_recordings_and_no_new_numbers():
    spoken = json.loads(JOKES.read_text(encoding="utf-8"))["spoken"]
    demo = JOKES.parent.parent / "web/demo"
    assert set(spoken) == {f["id"] for f in load_facts()}  # Dad has a joke for every fact
    assert {p.stem for p in (demo / "audio/jokes").glob("*.mp3")} == set(spoken)
    facts = {f["id"]: f["text"] for f in load_facts()}
    for fact, line in spoken.items():  # a number beside a checked fact would look checked too
        assert _numbers(line) <= _numbers(facts[fact]), fact
    assert {p.name for p in (demo / "video/dad").iterdir()} == {"talk.mp4", "laugh.mp4", "grin.mp4", "still.webp"}


def test_platform_header_identifies_visitors_behind_changing_proxies(monkeypatch):
    monkeypatch.setenv("CLIENT_IP_HEADER", "CF-Connecting-IP")
    app = serve(per_minute=2, hops=1)

    def hit(visitor, proxy):
        headers = {"CF-Connecting-IP": visitor, "X-Forwarded-For": f"{visitor}, 172.68.0.{proxy}"}
        return ask(app, headers=headers).status_code

    assert [hit("203.0.113.7", i) for i in range(3)] == [200, 200, 429]
    assert hit("198.51.100.9", 1) == 200


def test_browsers_check_for_updates_before_using_a_saved_copy():
    app = serve()
    for path in ("/", "/check", "/game.js", "/data/rounds.json"):
        response = app.get(path)
        assert response.headers["cache-control"] == "no-cache", path
        again = app.get(path, headers={"If-None-Match": response.headers["etag"]})
        assert again.status_code in (200, 304)


def test_a_shared_link_has_a_preview_picture_that_exists():
    client = serve()
    page = client.get("/").text
    image = re.search(r'property="og:image" content="https://[^/"]+(/[^"]+)"', page).group(1)
    reply = client.get(image)
    assert reply.status_code == 200 and reply.headers["content-type"] == "image/jpeg"


def test_every_nova_line_has_its_clip():
    web = JOKES.parent.parent / "web"
    script = (web / "app.js").read_text(encoding="utf-8")
    script = script[script.index("const NOVA"):script.index("};", script.index("const NOVA"))]
    expected = set()
    for mood, lines in re.findall(r"^  (\w+): \{.*?lines: \[(.*?)\] \}", script, re.M):
        expected |= {f"{mood}_{n}.mp4" for n in range(1, len(re.findall(r'"[^"]+"', lines)) + 1)}
    assert len(expected) == 13
    assert {p.name for p in (web / "demo/video/nova").glob("*_*.mp4")} == expected
    assert (web / "demo/video/nova/idle.mp4").exists() and (web / "demo/video/nova/hub.webp").exists()
