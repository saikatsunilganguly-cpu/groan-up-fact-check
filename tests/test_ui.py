"""Browser tests for the page's states and motion. Skipped without Playwright."""

import os
import socket
import threading
import time

import pytest
import uvicorn

from fact_checker import FactChecker
from web import Limits, create_app

sync_api = pytest.importorskip("playwright.sync_api")


def start(client):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    checker = FactChecker(api_key="x", client=client, max_requests=10**9)
    server = uvicorn.Server(uvicorn.Config(create_app(checker, Limits(1000, 1000)), port=port, log_level="critical"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.02)
    return server, thread, f"http://127.0.0.1:{port}"


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as pw:
        try:
            chromium = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        except sync_api.Error as error:
            pytest.skip(f"no browser: {error}")
        yield chromium
        chromium.close()


@pytest.fixture
def open_page(browser):
    opened = []

    def open_(client, motion="no-preference", width=390, path="/check"):
        server, thread, url = start(client)
        context = browser.new_context(reduced_motion=motion, viewport={"width": width, "height": 800})
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url + path)
        opened.append((server, thread, context, errors))
        return page

    yield open_
    for server, thread, context, errors in opened:
        context.close()
        server.should_exit = True
        thread.join(timeout=5)
        assert not errors


expect = sync_api.expect


def ask(page, text):
    page.fill("#question", text)
    page.click("#go")


def test_search_then_stamp_then_punchline(open_page, fake_client):
    page = open_page(fake_client())
    ask(page, "Do octopuses have hearts?")
    expect(page.locator("#searching")).to_be_visible()
    expect(page.locator("#go")).to_be_disabled()
    expect(page.locator("#stamp")).to_have_text("IN THE FILES")
    expect(page.locator("#facts p")).to_have_text("Octopuses have three hearts.")
    expect(page.locator("#searching")).to_be_hidden()
    expect(page.locator("#joke")).to_be_hidden()
    page.click("#flip")
    expect(page.locator("#joke")).not_to_be_empty()
    page.click("#votes >> text=Groan")
    expect(page.locator("#vote-reply")).to_contain_text("Groan noted")


def test_refusal_offers_no_punchline(open_page, fake_client):
    page = open_page(fake_client("I can't verify that one yet."))
    ask(page, "How many moons does Mars have?")
    expect(page.locator("#stamp")).to_have_text("NOT IN MY FILES")
    expect(page.locator("#flip")).to_be_hidden()


def test_failure_shows_a_message_and_recovers(open_page, fake_client):
    page = open_page(fake_client(error=RuntimeError("boom")))
    ask(page, "Do octopuses have hearts?")
    expect(page.locator("#vote-reply")).to_contain_text("dropped the file")
    expect(page.locator("#go")).to_be_enabled()
    expect(page.locator("#result")).to_be_hidden()


def test_reduced_motion_stops_every_animation(open_page, fake_client):
    page = open_page(fake_client(), motion="reduce")
    ask(page, "Do octopuses have hearts?")
    expect(page.locator("#stamp")).to_have_text("IN THE FILES")
    expect(page.locator("#motion")).to_have_text("Motion: off")
    assert page.evaluate("document.getAnimations().length") == 0


def test_motion_button_is_remembered(open_page, fake_client):
    page = open_page(fake_client())
    assert page.evaluate("document.getAnimations().length") > 0
    page.click("#motion")
    assert page.evaluate("document.getAnimations().length") == 0
    page.reload()
    expect(page.locator("#motion")).to_have_text("Motion: off")


@pytest.mark.parametrize("motion", ["no-preference", "reduce"])
def test_front_page_draws_without_blocked_content(open_page, fake_client, motion):
    page = open_page(fake_client(), motion=motion, path="/")
    problems = []
    page.on("console", lambda m: m.type == "error" and problems.append(m.text))
    page.reload()
    page.click("#surprise")
    expect(page.locator("#log .say.dad").first).to_be_visible()
    expect(page.locator("#cats .chip").first).to_be_visible()
    page.locator("#questions .chip").first.click()
    expect(page.locator("#askcard .answers li").first).to_be_visible()
    assert page.evaluate("document.fonts.check('800 20px \\'Bricolage Grotesque\\'')")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert not problems, problems


@pytest.mark.parametrize("width", [320, 390, 1280])
def test_no_sideways_scrolling(open_page, fake_client, width):
    page = open_page(fake_client(), width=width)
    ask(page, "x" * 200 + " octopus")
    expect(page.locator("#stamp")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
