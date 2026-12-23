"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  let facts = [], jokes = [], ask = null, lastId = null;
  let known = new Set();  // every fact on file, voiced or not
  const audio = new Audio();  // reused for every line: phones only allow sound from an element a tap started
  let timer = null;

  const esc = (s) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const host = (u) => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return u; } };
  const dateText = (d) => new Date(d + "T12:00:00").toLocaleDateString("en-CA", { year: "numeric", month: "long", day: "numeric" });

  function stop() {
    run++;
    clearTimeout(timer);
    audio.pause();
    audio.onended = audio.onerror = audio.onplaying = null;
  }

  // Play a file; if it can't play (missing or blocked), call onDone after a readable pause.
  function play(src, onDone, fallbackMs) {
    audio.onplaying = null;
    let done = false;
    const finish = () => { if (!done) { done = true; onDone && onDone(); } };
    audio.onended = finish;
    audio.onerror = () => { timer = setTimeout(finish, fallbackMs); };
    audio.src = src;
    audio.play().catch(() => { timer = setTimeout(finish, fallbackMs); });
  }

  function factHTML(f, tagText) {
    const links = f.sources.map((u) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(host(u))}</a>`).join(" and ");
    return `<span class="tape fact">${tagText}</span>
      <p class="text">${esc(f.text)}</p>
      <p class="meta">${esc(f.category_name)}. Sources: ${links}. Checked ${dateText(f.verified)}.</p>
      <div class="row"><button class="play" type="button" data-src="audio/${f.id}.mp3">Play again</button></div>`;
  }

  function showFact(card, f, tagText) {
    card.innerHTML = factHTML(f, tagText);
    card.querySelector(".play").onclick = (e) => { stop(); play(e.target.dataset.src); };
    play(`audio/${f.id}.mp3`);
  }

  // ---------- The scene: Dad asks, a pause, Dad answers, the kids react ----------
  let reactions = null, run = 0;
  const NAMES = { dad: "Dad", nova: "Nova", leo: "Leo" };
  const sleep = (ms) => new Promise((r) => { timer = setTimeout(r, ms); });
  const readMs = (t) => Math.max(1400, t.split(/\s+/).length * 380);  // fallback when audio can't play
  const pickOne = (list) => list[Math.floor(Math.random() * list.length)];

  // Resolves when the line ends, or after a readable pause if it can't play.
  // onStart(seconds) runs once, when the voice really starts, so the picture moves with it.
  function speak(src, text, onStart) {
    return new Promise((resolve) => {
      const me = run;
      let done = false, started = false;
      const start = (secs) => { if (!started && me === run) { started = true; onStart && onStart(secs); } };
      const finish = () => { if (!done) { done = true; resolve(); } };
      const fallback = () => {
        if (started || done || me !== run) return;
        start(readMs(text) / 1000);
        timer = setTimeout(finish, readMs(text));
      };
      audio.onended = finish;
      audio.onerror = fallback;
      audio.onplaying = () => start(isFinite(audio.duration) && audio.duration > 0 ? audio.duration : readMs(text) / 1000);
      audio.src = src;
      audio.play().catch(fallback);
    });
  }

  function say(who, html, extra = "") {
    const row = document.createElement("div");
    const kid = who !== "dad";
    row.className = `say ${kid ? "kid " + who : "dad"}`;
    row.innerHTML = `<span class="who ${who}" aria-hidden="true">${NAMES[who]}</span><p class="bubble ${extra}"><span class="sr">${NAMES[who]}: </span>${html}</p>`;
    $("log").appendChild(row);
    return row.querySelector(".bubble");
  }

  function jokeMood() {
    const r = Math.random();
    return r < 0.45 ? "groan" : r < 0.75 ? "cringe" : "laugh";
  }

  async function perform(kind, item) {
    const me = ++run;
    const live = () => me === run;
    const scene = GroanScene;
    $("log").innerHTML = "";
    $("result").innerHTML = "";

    const isFact = kind === "fact";
    const question = isFact ? item.question : item.setup;
    const answer = isFact ? item.text : item.punchline;
    const qSrc = isFact ? `audio/${item.id}_q.mp3` : `audio/${item.id}_setup.mp3`;
    const aSrc = isFact ? `audio/${item.id}.mp3` : `audio/${item.id}_punch.mp3`;

    say("dad", esc(question));
    await speak(qSrc, question, scene.ask); if (!live()) return;

    scene.wait();
    const pause = say("dad", `<span class="dots"><span>.</span><span>.</span><span>.</span></span>`);
    await sleep(2600); if (!live()) return;

    pause.classList.add("answer");
    pause.innerHTML = `<span class="sr">Dad: </span>${esc(answer)}`;
    await speak(aSrc, answer, scene.answer); if (!live()) return;

    const mood = isFact ? "fact" : jokeMood();
    const r = pickOne(reactions[mood]);
    scene.react(isFact ? "amazed" : mood);
    showResult(kind, item);
    await sleep(isFact ? 700 : 1500); if (!live()) return;  // the kids move first, then speak
    say(r.kid, esc(r.line));
    await speak(`audio/kids/${r.id}.mp3`, r.line);
  }

  function showResult(kind, item) {
    const box = $("result");
    if (kind === "fact") {
      const links = item.sources.map((u) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(host(u))}</a>`).join(" and ");
      box.innerHTML = `<span class="tape fact">Dad fact (verified)</span>
        <p class="meta on-wall">${esc(item.category_name)}. Sources: ${links}. Checked ${dateText(item.verified)}.</p>`;
    } else {
      box.innerHTML = `<span class="tape">Dad joke</span>`;
    }
    const again = document.createElement("button");
    again.className = "chip"; again.type = "button"; again.textContent = "Play it again";
    again.classList.add("again");
    again.onclick = () => { stop(); perform(kind, item); };
    box.appendChild(again);
  }

  $("surprise").onclick = () => {
    stop();
    const { kind, item } = GroanDraw.draw(facts, jokes, Math.random, lastId);
    lastId = item.id;
    perform(kind, item);
  };

  function buildCategories() {
    const names = [...new Set(facts.map((f) => f.category_name))];
    const box = $("cats");
    const last = {};
    names.forEach((n) => {
      const b = document.createElement("button");
      b.className = "chip"; b.type = "button"; b.textContent = n; b.setAttribute("aria-pressed", "false");
      b.onclick = () => {
        stop();
        box.querySelectorAll(".chip").forEach((c) => c.setAttribute("aria-pressed", String(c === b)));
        const pool = facts.filter((f) => f.category_name === n);
        const f = GroanDraw.pickItem(pool, Math.random, last[n]);
        last[n] = f.id;
        $("factcard").hidden = false;
        showFact($("factcard"), f, "Dad fact (verified)");
      };
      box.appendChild(b);
    });
  }

  function buildAsk() {
    const box = $("questions");
    ask.items.forEach((it) => {
      const b = document.createElement("button");
      b.className = "chip q"; b.type = "button"; b.textContent = it.question; b.setAttribute("aria-pressed", "false");
      b.onclick = () => {
        stop();
        box.querySelectorAll(".chip").forEach((c) => c.setAttribute("aria-pressed", String(c === b)));
        const items = it.answers.map((a) => {
          const ok = a.label.startsWith("matches") && known.has(a.label.slice(8));  // only facts still on file
          const label = it.guarded ? "Fixed safety answer. Questions like this never reach the model."
            : ok ? `Repeats verified fact ${a.label.slice(8)} word for word.`
            : a.kind === "joke" ? "A joke from the model. Not checked." : "Unverified. The model may be wrong.";
          return `<li>${esc(a.text)}<span class="label${ok ? " ok" : ""}">${label}</span></li>`;
        }).join("");
        const card = $("askcard");
        card.hidden = false;
        card.innerHTML = `<span class="tape mystery">${it.guarded ? "Guard rule" : "AI, may be wrong"}</span>
          <p class="meta">You asked: ${esc(it.question)}</p><ul class="answers spaced">${items}</ul>`;
      };
      box.appendChild(b);
    });
  }

  const load = (name) => fetch(`data/${name}.json`).then((r) => { if (!r.ok) throw new Error(name); return r.json(); });
  GroanScene.mount($("scene"));
  Promise.all([load("facts"), load("jokes"), load("reactions"), load("voiced").catch(() => null)]).then(([f, j, r, v]) => {
    // Only draw items Dad has a recorded voice for (see data/voiced.json).
    const has = v ? new Set(v.ids) : null;
    facts = has ? f.filter((x) => has.has(x.id)) : f;
    jokes = has ? j.filter((x) => has.has(x.id)) : j;
    reactions = r;
    known = new Set(f.map((x) => x.id));
    buildCategories();
    load("ask").then((a) => { ask = a; buildAsk(); })
      .catch(() => { document.querySelector(".ask").hidden = true; });
  }).catch(() => {
    $("surprise").disabled = true;
    $("log").innerHTML = `<p class="bubble">The facts didn't load. Refresh the page to try again.</p>`;
  });
})();
