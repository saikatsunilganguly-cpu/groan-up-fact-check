"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const LIVE = "https://groan-up-fact-check-09pr.onrender.com";
  const NAMES = { dad: "Dad", nova: "Nova", leo: "Leo" };
  const STAMP = { fact: "Fact", fib: "Fib" };
  const WIDE = "(min-width: 62rem)"; // family and card side by side (same width in demo.css)
  const JOKE_AFTER = 3; // Dad interrupts with a joke after this many rounds
  const scene = window.GroanScene;
  const audio = new Audio(); // reused for every line: phones only allow sound from an element a tap started
  document.addEventListener("tv", (e) => { audio.muted = !e.detail.power; }); // a set that is switched off is quiet
  let rounds = [], checker = "", reactions = null;
  let show = "shop"; // the channel the TV is on: shop (the workshop, AI at work) or home (the living room)
  let hand = [], joke = null, at = 0, score = 0, run = 0, timer = null;
  const seen = new Set();

  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  };
  const host = (u) => new URL(u).hostname.replace(/^www\./, "");
  const pickOne = (list) => list[Math.floor(Math.random() * list.length)];
  const sleep = (ms) => new Promise((r) => { timer = setTimeout(r, ms); });
  const readMs = (t) => Math.max(1600, t.split(/\s+/).length * 330);
  const day = (iso) => new Date(iso).toLocaleDateString("en-CA", { year: "numeric", month: "long", day: "numeric", timeZone: "America/Toronto" });

  function stop() {
    run++;
    clearTimeout(timer);
    audio.onended = audio.onerror = audio.onplaying = null;
    audio.pause();
  }

  // Resolves when the line ends, or after a readable pause if there is no voice for it.
  function speak(src, text, onStart) {
    return new Promise((resolve) => {
      const me = run;
      let done = false, started = false;
      const start = (secs) => { if (!started && me === run) { started = true; if (onStart) onStart(secs); } };
      const finish = () => { if (!done) { done = true; resolve(); } };
      const silent = () => {
        if (started || done || me !== run) return;
        start(readMs(text) / 1000);
        timer = setTimeout(finish, readMs(text));
      };
      if (!src) { silent(); return; }
      audio.onended = finish;
      audio.onerror = silent;
      audio.onplaying = () => start(isFinite(audio.duration) && audio.duration > 0 ? audio.duration : readMs(text) / 1000);
      audio.src = src;
      audio.play().catch(silent);
    });
  }

  function say(who, ...parts) {
    const row = el("div", `say ${who === "dad" ? "dad" : "kid " + who}`);
    const img = Object.assign(el("img", "who"), { src: `img_${who}.webp`, alt: "", width: 48, height: 48 });
    const p = el("p", "bubble");
    p.append(el("span", "sr", NAMES[who] + ": "), ...parts);
    row.append(img, p);
    $("log").appendChild(row);
    return p;
  }

  // Dad's own words, then the tiny AI's words underlined.
  function dadLine(r) {
    const rest = r.line.slice(r.start.length);
    say("dad", r.start, el("span", "ai", rest));
  }

  function progress() {
    $("bar").hidden = false;
    $("count").textContent = `Round ${at + 1} of ${hand.length}. Score: ${score}`;
    [...$("pips").children].forEach((p, i) => p.classList.toggle("now", i === at));
  }

  // Clearing the last answer shortens the page, which can leave a phone scrolled past the family.
  function backToFamily() {
    const top = document.querySelector(".stage").getBoundingClientRect().top;
    if (top < 0) window.scrollBy({ top: top - 8, behavior: "instant" });
  }

  async function playRound() {
    stop();
    const me = run, r = hand[at];
    scene.stamp();
    $("log").replaceChildren();
    $("reveal").replaceChildren();
    $("call").hidden = true;
    backToFamily();
    progress();
    dadLine(r);
    await speak(r.audio, r.line, scene.answer); if (me !== run) return;
    scene.wait();
    $("call").hidden = false;
    $("call").querySelector("button").focus({ preventScroll: true });
    $("call").scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  // Nothing to answer here: Dad tells a joke, the kids suffer, the game goes on.
  async function jokeBreak() {
    stop();
    const me = run;
    scene.stamp();
    $("log").replaceChildren();
    $("reveal").replaceChildren();
    backToFamily();
    $("count").textContent = "Nobody asked, but Dad has a joke";
    say("dad", joke.setup);
    await speak(joke.setup_audio, joke.setup, scene.ask); if (me !== run) return;
    scene.wait();
    await sleep(1500); if (me !== run) return;
    say("dad", joke.line);
    const next = el("button", "big next", "Back to the game");
    next.type = "button";
    next.onclick = () => { at++; playRound(); };
    await speak(joke.audio, joke.line, scene.answer); if (me !== run) return;
    const mood = pickOne(["groan", "groan", "laugh"]);
    scene.react(mood);
    $("reveal").replaceChildren(next);
    next.scrollIntoView({ block: "nearest", behavior: "smooth" });
    await sleep(900); if (me !== run) return;
    const line = pickOne(reactions[mood]);
    say(line.kid, line.line);
    await speak(`audio/kids/${line.id}.mp3`, line.line);
  }

  function sourcesLine(urls) {
    const p = el("p", "sources", "Sources: ");
    urls.forEach((u, i) => {
      if (i) p.append(i === urls.length - 1 ? " and " : ", ");
      p.appendChild(Object.assign(el("a", "", host(u)), { href: u, target: "_blank", rel: "noopener noreferrer" }));
    });
    return p;
  }

  function checkLine(r) {
    const text = !r.check.found.length ? "found no file that backs it up"
      : r.kind === "fact" ? "found a file that backs it up" : "found a file, and it doesn't say what Dad said";
    return el("p", "log-line", `Saved check, ${day(r.check.at)}: Nova sent Dad's line to the fact checker (${checker}). It ${text}.`);
  }

  // A fib is never shown without its stamp, and the true fact has the last word.
  function caseCard(r, right) {
    const card = el("article", `case ${r.kind}`);
    const top = el("div", "case-top");
    // Sources sit beside the stamp, so a small screen never shows one without the other.
    const head = el("div");
    head.append(el("p", "verdict", right ? "You called it." : "Dad got you."), sourcesLine([...r.sources, ...(r.extra_sources || [])]));
    top.append(el("p", "stamp", STAMP[r.kind]), head);
    card.append(top);
    card.append(el("h3", "", "What's on file"), el("p", "on-file", r.file));
    if (r.kind === "fib") {
      const p = el("p", "why");
      p.append(el("s", "", r.line), " " + r.why);
      card.append(p);
    }
    card.append(checkLine(r));
    return card;
  }

  async function answer(pick) {
    stop();
    const me = run, r = hand[at], right = pick === r.kind;
    if (right) score++;
    $("call").hidden = true;
    // The bridge to the reveal: Leo asks, then Nova says she is checking while she reads her tablet.
    const ask = reactions.ask[pick];
    say("leo", ask.line);
    await speak(`audio/kids/${ask.id}.mp3`, ask.line); if (me !== run) return;
    const reply = pickOne(reactions.check);
    say("nova", reply.line);
    const looked = sleep(scene.check());
    await Promise.all([looked, speak(`audio/kids/${reply.id}.mp3`, reply.line)]); if (me !== run) return;

    const last = at === hand.length - 1;
    const next = el("button", "big next", last ? "See your score" : "Next round");
    next.type = "button";
    next.onclick = last ? finish : at + 1 === JOKE_AFTER ? jokeBreak : () => { at++; playRound(); };
    // The card and the stamp on the picture arrive together, so a fib is never up without its file.
    $("log").replaceChildren();
    $("reveal").replaceChildren(caseCard(r, right), next);
    scene.stamp(r.kind, STAMP[r.kind]);
    $("pips").children[at].classList.add(right ? "hit" : "miss");
    $("count").textContent = `Round ${at + 1} of ${hand.length}. Score: ${score}`;
    $("reveal").focus({ preventScroll: true });
    backToFamily();
    // On a narrow screen, bring the card up to just under the family.
    if (!matchMedia(WIDE).matches) $("bar").scrollIntoView({ block: "start", behavior: "smooth" });

    const fib = r.kind === "fib";
    const line = pickOne(fib ? [...reactions.cringe, ...reactions.groan.filter((x) => x.id === "nova_groan_2")] : reactions.fact);
    scene.react(fib ? "cringe" : "amazed");
    await sleep(700); if (me !== run) return;
    say(line.kid, line.line);
    await speak(`audio/kids/${line.id}.mp3`, line.line);
  }

  // The phone's own share sheet where there is one, otherwise copy the text. Nothing is sent by the game.
  async function shareScore(button, text) {
    const url = `${LIVE}/`;
    try {
      if (navigator.share) { await navigator.share({ text, url }); return; }
      await navigator.clipboard.writeText(`${text} ${url}`);
      button.textContent = "Copied. Paste it anywhere";
    } catch (e) {
      if (e.name !== "AbortError") button.textContent = "Couldn't share from this browser";
    }
  }

  function finish() {
    stop();
    scene.stamp();
    $("log").replaceChildren();
    $("reveal").replaceChildren();
    backToFamily();
    $("call").hidden = true;
    const fooled = hand.length - score;
    const words = score === 5 ? "Dad has nothing left." : score >= 3 ? "Dad demands a rematch." : "Dad is unbearable about this.";
    const box = el("div", "end");
    box.append(el("p", "final", `You ${score}, Dad ${fooled}`), el("p", "", words));
    const again = el("button", "big", "Play again");
    again.type = "button";
    again.onclick = start;
    const how = Object.assign(el("a", "ghost", "Why did Dad fib?"), { href: "#how" });
    const share = el("button", "ghost", "Share my score");
    share.type = "button";
    const topic = show === "shop" ? " about AI at work" : "";
    share.onclick = () => shareScore(share, `I scored ${score} out of ${hand.length} on Fact or Fib${topic}. Can you tell when a tiny AI is making things up?`);
    const nova = Object.assign(el("a", "ghost to-nova", "Ask Nova your own question"), { href: askNova });
    const other = show === "shop" ? "home" : "shop";
    const flip = el("button", "ghost", `Change channel: ${CHANNEL[other][1]}`);
    flip.type = "button";
    flip.onclick = () => { tune(other); start(); };
    box.append(again, flip, share, how, nova);
    $("reveal").replaceChildren(box);
    $("count").textContent = `Final score: ${score} of ${hand.length}`;
    [...$("pips").children].forEach((p) => p.classList.remove("now"));
    scene.react(score >= 3 ? "laugh" : "groan");
    $("reveal").focus({ preventScroll: true });
  }

  function start() {
    $("start").hidden = true;
    document.body.classList.add("playing");
    ({ hand, joke } = GroanDeck.deal(rounds, seen, Math.random, show));
    at = 0; score = 0;
    $("pips").replaceChildren(...hand.map(() => el("li")));
    playRound();
  }

  // The channel buttons change what the TV shows before the game starts.
  const CHANNEL = { shop: ["Ch 2", "The workshop: AI at work"], home: ["Ch 1", "The living room"] };
  function tune(name) {
    show = name;
    scene.channel(name, CHANNEL[name]);
  }

  scene.channel(show, CHANNEL[show]);
  scene.mount($("scene"));
  // The bunny ears on the TV change channel before a game. During one they only fuzz the picture.
  document.addEventListener("ears", () => {
    if (document.body.classList.contains("playing")) scene.static();
    else tune(show === "shop" ? "home" : "shop");
  });
  $("start").onclick = () => { Storm.play(); start(); };
  $("call").querySelectorAll("button").forEach((b) => { b.onclick = () => answer(b.dataset.pick); });
  // On a static host there is no fact checker behind /check, so link to the live one.
  const askNova = /(^|\.)onrender\.com$|^localhost$|^127\./.test(location.hostname) ? "/check" : `${LIVE}/check`;
  document.querySelectorAll('a[href="/check"]').forEach((a) => { a.href = askNova; });

  const load = (name) => fetch(`data/${name}.json`).then((r) => { if (!r.ok) throw new Error(name); return r.json(); });
  $("start").disabled = true;
  Promise.all([load("rounds"), load("reactions")]).then(([d, r]) => {
    rounds = d.rounds; checker = d.checker; reactions = r;
    $("start").disabled = false;
  }).catch(() => {
    say("dad", "The rounds didn't load. Refresh the page to try again.");
  });
})();
