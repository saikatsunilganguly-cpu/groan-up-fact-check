"""Browser tests for the page's states and motion. Skipped without Playwright."""

import json
import os
import re
import socket
import threading
import time
from pathlib import Path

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
    expect(page.locator("#stamp")).to_have_text("File found")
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
    expect(page.locator("#stamp")).to_have_text("Not on file")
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
    expect(page.locator("#stamp")).to_have_text("File found")
    expect(page.locator("#motion")).to_have_text("Motion: off")
    assert page.evaluate("document.getAnimations().length") == 0


def test_motion_button_is_remembered(open_page, fake_client):
    page = open_page(fake_client())
    ask(page, "Do octopuses have hearts?")
    expect(page.locator("#searching")).to_be_visible()
    assert page.evaluate("document.getAnimations().length") > 0
    expect(page.locator("#stamp")).to_be_visible()
    page.click("#motion")
    assert page.evaluate("document.getAnimations().length") == 0
    page.reload()
    expect(page.locator("#motion")).to_have_text("Motion: off")


@pytest.mark.parametrize("width,height", [(360, 648), (375, 667), (390, 800), (1366, 768)])
@pytest.mark.parametrize("motion", ["no-preference", "reduce"])
def test_a_whole_game_plays_to_the_end(open_page, fake_client, motion, width, height):
    page = open_page(fake_client(), motion=motion, path="/")
    page.set_viewport_size({"width": width, "height": height})
    problems = []
    page.on("console", lambda m: m.type == "error" and problems.append(m.text))
    page.reload()
    # Speed the voices up so five rounds take seconds, not minutes.
    page.evaluate("""() => { const play = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function () { if (this.tagName === "AUDIO") this.playbackRate = 8; return play.call(this); }; }""")
    page.click("#start")
    kinds = []
    assert page.locator("#call button").count() == 2
    for i in range(5):
        expect(page.locator("#call")).to_be_visible(timeout=20000)
        expect(page.locator("#scene")).to_be_in_viewport(ratio=0.9)
        page.click('[data-pick="fib"]')
        expect(page.locator(".case .stamp")).to_be_visible()
        kinds.append(page.locator(".stamp").inner_text())
        if kinds[-1] == "Fib":
            expect(page.locator(".case .why s")).to_be_visible()
        assert page.locator(".sources a").count() >= 2
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        # The family and the way forward are both on screen at the reveal.
        expect(page.locator("#scene .onscreen")).to_have_text(kinds[-1])
        expect(page.locator("#scene")).to_be_in_viewport(ratio=0.9)
        expect(page.locator(".next")).to_be_in_viewport(ratio=0.9)
        page.wait_for_function("""() => { const top = document.querySelector('.next').getBoundingClientRect().top;
          return [...document.querySelectorAll('.case .sources, .case .on-file')].every((n) => n.getBoundingClientRect().bottom <= top); }""")
        page.click(".next")
        expect(page.locator("#scene .onscreen")).to_have_count(0)
        if i == 2:  # Dad's joke break: nothing to answer
            expect(page.locator(".next")).to_have_text("Back to the game", timeout=20000)
            expect(page.locator("#call")).to_be_hidden()
            expect(page.locator("#scene")).to_be_in_viewport(ratio=0.9)
            page.click(".next")
    fibs = kinds.count("Fib")
    assert fibs in (2, 3) and kinds.count("Fact") == 5 - fibs
    expect(page.locator(".final")).to_have_text(f"You {fibs}, Dad {5 - fibs}")
    page.evaluate("""() => {
        Object.defineProperty(navigator, 'share', { value: undefined, configurable: true });
        Object.defineProperty(navigator, 'clipboard', { value: { writeText: async (t) => { window.copied = t; } }, configurable: true });
    }""")
    expect(page.get_by_role("link", name="Ask Nova your own question")).to_have_attribute("href", "/check")
    page.click("text=Share my score")
    expect(page.locator("text=Copied. Paste it anywhere")).to_be_visible()
    assert f"{fibs} out of 5" in page.evaluate("window.copied")
    assert page.evaluate("document.fonts.check('800 20px \\'Bricolage Grotesque\\'')")
    assert not problems, problems


@pytest.mark.parametrize("width", [320, 390, 1280])
def test_no_sideways_scrolling(open_page, fake_client, width):
    page = open_page(fake_client(), width=width)
    ask(page, "x" * 200 + " octopus")
    expect(page.locator("#stamp")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def test_nova_stays_in_view_on_a_phone(open_page, fake_client):
    page = open_page(fake_client(), width=375)
    page.set_viewport_size({"width": 375, "height": 667})
    ask(page, "Do octopuses have hearts?")
    expect(page.locator("#stamp")).to_have_text("File found")
    expect(page.locator("#scene")).to_be_in_viewport(ratio=0.9)


@pytest.mark.parametrize("width,height", [(375, 667), (850, 860), (1024, 640), (1366, 768)])
def test_folded_newspaper_never_covers_play(open_page, fake_client, width, height):
    page = open_page(fake_client(), path="/")
    page.set_viewport_size({"width": width, "height": height})
    play = page.locator("#start").bounding_box()
    paper = page.locator("#pick-up").bounding_box()
    apart = (paper["y"] >= play["y"] + play["height"] or paper["y"] + paper["height"] <= play["y"]
             or paper["x"] >= play["x"] + play["width"] or paper["x"] + paper["width"] <= play["x"])
    assert apart



def test_the_set_scrolls_with_the_start_screen(open_page, fake_client):
    page = open_page(fake_client(), path="/")
    page.set_viewport_size({"width": 700, "height": 600})
    before = page.locator("#scene").bounding_box()["y"]
    page.evaluate("window.scrollBy(0, 200)")
    assert page.locator("#scene").bounding_box()["y"] < before - 150


@pytest.mark.parametrize("width,height", [(375, 667), (737, 747), (850, 860), (1024, 640), (1366, 768)])
def test_folded_newspaper_shows_without_scrolling(open_page, fake_client, width, height):
    page = open_page(fake_client(), path="/")
    page.set_viewport_size({"width": width, "height": height})
    paper = page.locator("#pick-up").bounding_box()
    assert paper["y"] + paper["height"] <= height



@pytest.mark.parametrize("width,height", [(607, 600), (737, 747), (850, 700)])
def test_the_set_never_covers_the_reveal(open_page, fake_client, width, height):
    page = open_page(fake_client(), path="/")
    page.set_viewport_size({"width": width, "height": height})
    page.click("#start")
    page.click('[data-pick="fib"]', timeout=20000)
    expect(page.locator(".case .stamp")).to_be_visible(timeout=20000)
    for y in (0, 150, 400, 2000):
        page.evaluate(f"window.scrollTo(0, {y})")
        scene = page.locator("#scene").bounding_box()
        case = page.locator(".case").bounding_box()
        assert case["x"] + case["width"] <= scene["x"]


@pytest.mark.parametrize("width", [390, 1366])
def test_the_tv_keys_really_switch_things(open_page, fake_client, width):
    page = open_page(fake_client(), path="/", width=width)
    expect(page.locator(".keys button")).to_have_count(3)
    expect(page.locator("#storm")).to_have_count(0)
    tv = page.locator("#scene")

    def key(name):
        return page.locator(f'.keys [data-key="{name}"]')

    key("power").click()
    expect(tv).to_have_class(re.compile(r"\boff\b"))
    key("power").click()
    expect(tv).not_to_have_class(re.compile(r"\boff\b"))
    key("lines").click()
    expect(tv).to_have_class(re.compile(r"\bnolines\b"))
    key("colour").click()
    expect(tv).to_have_class(re.compile(r"\btone-bw\b"))
    page.reload()  # choices are remembered, except power
    expect(tv).to_have_class(re.compile(r"\btone-bw\b"))
    expect(key("lines")).to_have_attribute("aria-pressed", "false")


def test_ask_nova_is_her_own_tablet_not_dads_television(open_page, fake_client):
    page = open_page(fake_client(), width=1366)
    expect(page.locator("#scene .tablet")).to_be_visible()
    expect(page.locator(".keys, .crt")).to_have_count(0)
    subtitles = page.get_by_role("button", name="Subtitles")
    subtitles.click()
    expect(page.locator("#scene .caption")).to_be_hidden()
    page.reload()  # remembered, unlike the sound
    expect(subtitles).to_have_attribute("aria-pressed", "false")
    expect(page.locator("#scene .caption")).to_be_hidden()
    subtitles.click()
    expect(page.locator("#scene .caption")).to_be_visible()


@pytest.mark.parametrize("width,height", [(360, 648), (375, 667), (412, 915)])
def test_a_phone_keeps_the_tv_controls_while_playing(open_page, fake_client, width, height):
    page = open_page(fake_client(), path="/")
    page.set_viewport_size({"width": width, "height": height})
    page.click("#start")
    key = page.locator('.keys [data-key="power"]')
    expect(key).to_be_in_viewport(ratio=1)
    expect(page.locator("footer")).to_be_hidden()
    key.click()  # nothing lies on top of it
    expect(page.locator("#scene")).to_have_class(re.compile(r"\boff\b"))


def test_nova_says_each_line_on_screen(open_page, fake_client):
    page = open_page(fake_client(), width=1366)
    caption = page.locator("#scene .caption")

    def saying(line):
        page.wait_for_function("""(line) => { const v = document.querySelector('.talker');
            return v && v.src.endsWith(`/video/nova/${line}.mp4`) && v.classList.contains('on') && v.currentTime > 0; }""", arg=line)

    expect(caption).to_have_text("Okay, try me. No file, no answer!")
    page.click("#question")
    saying("hello_1")
    ask(page, "Do octopuses have hearts?")
    saying("check_1")
    expect(caption).to_contain_text("Hang on!")
    expect(page.locator("#stamp")).to_have_text("File found")
    saying("verified_1")
    expect(caption).to_have_text("Got one! Read it before you celebrate.")
    page.click("#flip")
    saying("joke_1")
    page.click("#votes >> text=Laugh")
    saying("laugh_1")
    box, screen = caption.locator("span").bounding_box(), page.locator("#scene .screen").bounding_box()
    assert box["x"] >= screen["x"] and box["x"] + box["width"] <= screen["x"] + screen["width"]
    expect(page.locator(".talker.on")).to_have_count(0, timeout=8000)  # back to waiting when the line ends


def test_the_sound_button_silences_nova(open_page, fake_client):
    page = open_page(fake_client(), width=390)
    sound = page.get_by_role("button", name="Sound")
    sound.click()
    ask(page, "Do octopuses have hearts?")
    expect(page.locator("#stamp")).to_have_text("File found")
    assert page.evaluate("document.querySelector('.talker').muted")
    sound.click()  # still on screen, and nothing lies on top of it
    assert not page.evaluate("document.querySelector('.talker').muted")


def test_nova_holds_still_when_motion_is_off(open_page, fake_client):
    page = open_page(fake_client(), motion="reduce")
    ask(page, "Do octopuses have hearts?")
    expect(page.locator("#scene .caption")).to_have_text("Got one! Read it before you celebrate.")
    expect(page.locator("#scene video.on")).to_have_count(0)


def test_nova_never_says_a_question_was_right(open_page, fake_client):
    page = open_page(fake_client())
    lines = page.evaluate("Object.values(NOVA).flatMap((n) => n.lines).join(' ').toLowerCase()")
    assert "you're right" not in lines and "correct" not in lines


@pytest.mark.parametrize("width,height", [(320, 568), (375, 667), (850, 860), (1024, 640), (1366, 768), (1920, 1080)])
def test_novas_tablet_is_on_the_start_screen_and_covers_nothing(open_page, fake_client, width, height):
    page = open_page(fake_client(), path="/")
    page.set_viewport_size({"width": width, "height": height})
    door = page.locator(".nova-door")
    box = door.bounding_box()
    assert box["x"] >= 0 and box["x"] + box["width"] <= width
    for other in ("#start", "#pick-up"):
        o = page.locator(other).bounding_box()
        assert (box["x"] >= o["x"] + o["width"] - 6 or box["y"] >= o["y"] + o["height"] or box["y"] + box["height"] <= o["y"])
    door.click()
    expect(page.locator("h1")).to_have_text("Ask Nova")


def test_topic_names_read_like_words(open_page, fake_client):
    page = open_page(fake_client())
    expect(page.locator("#scope")).to_contain_text("AI at work")
    assert "_" not in page.locator("#scope").inner_text()


def test_dad_joins_nova_to_tell_his_own_joke(open_page, fake_client):
    page = open_page(fake_client(), width=1366)
    ask(page, "Do octopuses have hearts?")
    page.click("#flip")
    expect(page.locator("#joke")).to_be_hidden()  # Nova warns you first; the punchline waits for Dad
    expect(page.locator(".screen")).to_have_class(re.compile("with-dad"), timeout=8000)
    page.wait_for_selector('.dad video.on[src$="talk.mp4"]')
    expect(page.locator("#joke")).to_contain_text("half-hearted")
    expect(page.locator("#votes")).to_be_visible(timeout=9000)
    page.click("#votes >> text=Laugh")
    page.wait_for_selector('.dad video.on[src$="laugh.mp4"]')
    ask(page, "Are bananas berries?")
    expect(page.locator(".screen")).not_to_have_class(re.compile("with-dad"))


def test_a_new_question_stops_dad_mid_joke(open_page, fake_client):
    page = open_page(fake_client(), width=390)
    ask(page, "Do octopuses have hearts?")
    page.click("#flip")
    expect(page.locator(".screen")).to_have_class(re.compile("with-dad"), timeout=8000)
    ask(page, "Do octopuses have hearts?")
    expect(page.locator(".screen")).not_to_have_class(re.compile("with-dad"))
    page.wait_for_timeout(5500)
    expect(page.locator("#votes")).to_be_hidden()


@pytest.mark.parametrize("width,height", [(1000, 620), (1013, 757), (1100, 900), (1366, 768), (1920, 1080)])
def test_play_never_covers_the_television(open_page, fake_client, width, height):
    page = open_page(fake_client(), path="/")
    page.set_viewport_size({"width": width, "height": height})
    play = page.locator("#start").bounding_box()
    room = page.locator("#scene .room").bounding_box()
    assert play["x"] + play["width"] <= room["x"] + room["width"] * 0.497  # where the set starts in the picture


@pytest.mark.parametrize("width", [390, 1366])
def test_the_bunny_ears_change_the_channel(open_page, fake_client, width):
    rounds = json.loads((Path(__file__).resolve().parent.parent / "web/demo/data/rounds.json").read_text())["rounds"]
    lines = {s: {r["line"] for r in rounds if r["show"] == s} for s in ("shop", "home")}
    page = open_page(fake_client(), path="/", width=width)
    expect(page.locator("#scene .bug")).to_contain_text("AI AT WORK")
    assert "workshop" in page.locator("#scene").get_attribute("aria-label")
    expect(page.locator("#scene .picture img")).to_have_attribute("src", re.compile("video/shop/hub"))
    expect(page.locator("#smack")).to_have_text("Smack the TV to change the channel")
    page.click("#smack")
    expect(page.locator("#scene .bug")).to_contain_text("LIVING ROOM")
    expect(page.locator("#ears")).to_have_attribute("aria-label", re.compile("Ch 1, The living room"))
    page.click("#ears")
    expect(page.locator("#scene .bug")).to_contain_text("AI AT WORK")
    page.locator("#scene .screen").click()
    expect(page.locator("#scene .bug")).to_contain_text("LIVING ROOM")
    expect(page.locator("#scene .picture img")).to_have_attribute("src", re.compile("^video/hub"))
    page.click("#start")
    expect(page.locator(".say.dad").first).to_be_visible()
    assert page.locator(".say.dad .bubble").first.inner_text().split("Dad:", 1)[-1].strip() in lines["home"]
    if width > 1000:  # during a game the ears only fuzz the picture
        page.click("#ears")
        expect(page.locator("#scene .bug")).to_contain_text("LIVING ROOM")
