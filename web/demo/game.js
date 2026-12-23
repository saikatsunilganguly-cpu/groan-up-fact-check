"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const LIVE = "https://groan-up-fact-check-09pr.onrender.com";
  const NAMES = { dad: "Dad", nova: "Nova", leo: "Leo" };
  const STAMP = { fact: "Fact", joke: "Joke", fib: "Fib" };
  const scene = window.GroanScene;
  const audio = new Audio(); // reused for every line: phones only allow sound from an element a tap started
  let rounds = [], checker = "", reactions = null;
  let hand = [], at = 0, score = 0, run = 0, timer = null;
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

  async function playRound() {
    stop();
    const me = run, r = hand[at];
    $("log").replaceChildren();
    $("reveal").replaceChildren();
    $("call").hidden = true;
    progress();
    if (r.kind === "joke") {
      say("dad", r.setup);
      await speak(r.setup_audio, r.setup, scene.ask); if (me !== run) return;
      scene.idle();
      await sleep(900); if (me !== run) return;
      say("dad", r.line);
    } else {
      dadLine(r);
    }
    await speak(r.audio, r.line, scene.answer); if (me !== run) return;
    scene.wait();
    $("call").hidden = false;
    $("call").querySelector("button").focus({ preventScroll: true });
    $("call").scrollIntoView({ block: "nearest", behavior: "smooth" });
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
    const sent = r.kind === "joke" ? "the question" : "Dad's line";
    const found = r.check.found.length;
    const same = r.kind === "fact" ? "a file that backs it up"
      : "a file, and it doesn't say what Dad said";
    const text = found ? `found ${same}` : r.kind === "joke" ? "found no file, because it isn't a fact" : "found no file that backs it up";
    return el("p", "log-line", `Saved check, ${day(r.check.at)}: Nova sent ${sent} to the fact checker (${checker}). It ${text}.`);
  }

  // A fib is never shown without its stamp, and the true fact has the last word.
  function caseCard(r, right) {
    const card = el("article", `case ${r.kind}`);
    const top = el("div", "case-top");
    top.append(el("p", "stamp", STAMP[r.kind]), el("p", "verdict", right ? "You called it." : "Dad got you."));
    card.append(top);
    if (r.kind === "joke") {
      card.append(el("p", "on-file", "No file for this one. It was only ever a joke."));
    } else {
      card.append(el("h3", "", "What's on file"), el("p", "on-file", r.file));
      if (r.kind === "fib") {
        const p = el("p", "why");
        p.append(el("s", "", r.line), " " + r.why);
        card.append(p);
      }
      card.append(sourcesLine([...r.sources, ...(r.extra_sources || [])]));
    }
    card.append(checkLine(r));
    return card;
  }

  async function answer(pick) {
    stop();
    const me = run, r = hand[at], right = pick === r.kind;
    if (right) score++;
    $("call").hidden = true;
    say("leo", `${STAMP[pick]}. Check it, Nova.`);
    await sleep(1100); if (me !== run) return;

    const last = at === hand.length - 1;
    const next = el("button", "big next", last ? "See your score" : "Next round");
    next.type = "button";
    next.onclick = last ? finish : () => { at++; playRound(); };
    $("reveal").replaceChildren(caseCard(r, right), next);
    $("pips").children[at].classList.add(right ? "hit" : "miss");
    $("count").textContent = `Round ${at + 1} of ${hand.length}. Score: ${score}`;
    $("reveal").focus({ preventScroll: true });
    $("reveal").scrollIntoView({ block: matchMedia("(max-width: 46rem)").matches ? "start" : "nearest", behavior: "smooth" });

    const mood = r.kind === "fact" ? "fact" : r.kind === "fib" ? "cringe" : pickOne(["groan", "laugh"]);
    const line = pickOne(r.kind === "fib" ? [...reactions.cringe, ...reactions.groan.filter((x) => x.id === "nova_groan_2")] : reactions[mood]);
    scene.react(r.kind === "fact" ? "amazed" : mood);
    await sleep(700); if (me !== run) return;
    say(line.kid, line.line);
    await speak(`audio/kids/${line.id}.mp3`, line.line);
  }

  function finish() {
    stop();
    $("log").replaceChildren();
    $("call").hidden = true;
    const fooled = hand.length - score;
    const words = score === 5 ? "Dad has nothing left." : score >= 3 ? "Dad demands a rematch." : "Dad is unbearable about this.";
    const box = el("div", "end");
    box.append(el("p", "final", `You ${score}, Dad ${fooled}`), el("p", "", words));
    const again = el("button", "big", "Play again");
    again.type = "button";
    again.onclick = start;
    const how = Object.assign(el("a", "ghost", "Why did Dad fib?"), { href: "#how" });
    box.append(again, how);
    $("reveal").replaceChildren(box);
    $("count").textContent = `Final score: ${score} of ${hand.length}`;
    [...$("pips").children].forEach((p) => p.classList.remove("now"));
    scene.react(score >= 3 ? "laugh" : "groan");
    $("reveal").focus({ preventScroll: true });
  }

  function start() {
    $("start").hidden = true;
    hand = GroanDeck.deal(rounds, seen, Math.random);
    at = 0; score = 0;
    $("pips").replaceChildren(...hand.map(() => el("li")));
    playRound();
  }

  scene.mount($("scene"));
  $("start").onclick = start;
  $("call").querySelectorAll("button").forEach((b) => { b.onclick = () => answer(b.dataset.pick); });
  // On a static host there is no fact checker behind /check, so link to the live one.
  if (!/(^|\.)onrender\.com$|^localhost$|^127\./.test(location.hostname)) $("ask-nova").href = `${LIVE}/check`;

  const load = (name) => fetch(`data/${name}.json`).then((r) => { if (!r.ok) throw new Error(name); return r.json(); });
  $("start").disabled = true;
  Promise.all([load("rounds"), load("reactions")]).then(([d, r]) => {
    rounds = d.rounds; checker = d.checker; reactions = r;
    $("start").disabled = false;
  }).catch(() => {
    say("dad", "The rounds didn't load. Refresh the page to try again.");
  });
})();
