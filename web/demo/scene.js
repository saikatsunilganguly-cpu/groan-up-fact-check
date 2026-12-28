// The living-room scene, in video. Every clip starts and ends on the same picture (hub.webp),
// so they join in any order without a visible jump. Sound comes from the page's own voice files;
// the clips themselves are silent.
//   GroanScene.idle()            the family waits (idle clip if there is one, else the still)
//   GroanScene.ask(seconds)      Dad talks from the start of his clip, for a question
//   GroanScene.answer(seconds)   Dad talks and finishes, mouth closed, as the line ends
//   GroanScene.wait()            the suspense: Dad smirks, the kids think
//   GroanScene.react(mood)       amazed | groan | cringe | laugh
//   GroanScene.check()           Nova looks it up; returns how long to wait, in ms
//   GroanScene.stamp(kind, text) a stamp over the window, clear of the kids; no kind removes it
//   GroanScene.say(url)          play a talking clip with its own sound, once; resolves when it ends
//   GroanScene.caption(text)     a subtitle along the bottom of the picture; no text removes it
//   GroanScene.hold(on)          freeze on the still picture (the page's motion switch)
(function (root) {
  const LEN = 8;        // every clip is 8 seconds
  const TAIL = 0.4;     // Dad's mouth is closed for the last 0.4 s of the talk clip
  const CHECK_RATE = 2.5; // the whole tablet clip, fast, so it still ends on the hub picture
  const PAUSE = 1100;   // the wait for Nova when there is no tablet clip
  const V = "?v=film2";
  // The television: a render with the glass cut out, and the tilt that lays the picture on it.
  // w/h are the render's size, vw/vh the flat screen that m (a CSS matrix3d) bends into place.
  const WIDE = {"w": 2200, "h": 1238, "vw": 1000, "vh": 806, "m": "0.38126735,-0.063042121,0,-0.00012590148,0.0076415463,0.56439085,0,5.5337249e-06,0,0,1,0,1136.3174,396.7113,0,1"};
  const SET = {"w": 1400, "h": 1156, "vw": 1000, "vh": 814, "m": "0.70454592,-0.079301608,0,-0.00017114341,0.0062602089,0.80181196,0,3.4133838e-06,0,0,1,0,143.80266,191.85405,0,1"};
  // Clips that exist. Add a name here once web/demo/video/<name>.mp4 is in place.
  // "check" and "cringe" play 4 s forward and then backward, so they end on the hub picture.
  const CLIPS = ["idle", "talk", "wait", "amazed", "groan", "laugh", "check", "cringe"];

  const vids = {};
  let current = null, still = false, held = false, box = null, screen = null, picture = null, room = null, mark = null, words = null, keys = null;

  // A big screen gets the whole room; a phone gets the close-up. Same TV, same picture.
  const roomy = () => (root.matchMedia && root.matchMedia("(min-width: 62rem) and (min-height: 38rem)").matches)
    ? { ...WIDE, src: "set/wide.webp?v=1" } : { ...SET, src: "set/room.webp?v=2" };
  let geo = null;

  // The set keeps its shape at any size.
  function fit() {
    const next = roomy();
    if (!geo || geo.src !== next.src) {
      geo = next;
      const set = room.querySelector(".set");
      set.src = geo.src; set.width = geo.w; set.height = geo.h;
      screen.style.width = `${geo.vw}px`;
      screen.style.height = `${geo.vh}px`;
      if (keys) keys.place(geo.src, geo.w, geo.h);
    }
    screen.style.transform = `scale(${room.clientWidth / geo.w}) matrix3d(${geo.m})`;
  }

  // Ask Nova passes its own still picture, clips and folder; the game uses the family's.
  function mount(el, { dir = "video/", clips = CLIPS } = {}) {
    box = el;
    still = root.matchMedia && root.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.classList.add("film", "crt");
    el.setAttribute("role", "group");
    el.setAttribute("aria-label", "Dad in a bucket hat and plaid shirt holds his World's Okayest Dad mug in the living room; Nova and Leo sit on the couch.");
    el.innerHTML = `<div class="room"><div class="screen"><div class="picture"><img src="${dir}hub.webp${V}" alt="" width="1280" height="720"></div>` +
      `<div class="static"></div><div class="tear"></div><div class="glass"></div></div>` +
      `<img class="set" alt=""></div>`;
    keys = null;
    room = el.querySelector(".room");
    screen = el.querySelector(".screen");
    picture = el.querySelector(".picture");
    geo = null;
    keys = root.TvKeys ? root.TvKeys.mount(el, room) : null;
    fit();
    if (root.ResizeObserver) new ResizeObserver(fit).observe(room); 
    root.addEventListener("resize", fit);
    if (!still) clips.forEach((n) => {
      const v = document.createElement("video");
      v.muted = true; v.defaultMuted = true; v.playsInline = true;
      v.setAttribute("muted", ""); v.setAttribute("playsinline", "");
      v.preload = "auto"; v.tabIndex = -1; v.dataset.clip = n;
      v.src = `${dir}${n}.mp4${V}`;
      // A clip that finishes is already back on the hub picture, so fade to the still.
      v.addEventListener("ended", () => { if (current === n) idle(); });
      v.addEventListener("error", () => { delete vids[n]; if (current === n) idle(); });
      picture.appendChild(v);
      vids[n] = v;
    });
    idle();
    if (!still) glitchLater(3000);
  }

  // The old set acts up now and then. Not while motion is switched off.
  function glitchLater(ms) {
    setTimeout(() => {
      if (!held) {
        box.classList.add("glitch");
        setTimeout(() => box.classList.remove("glitch"), 340);
      }
      glitchLater(7000 + Math.random() * 9000);
    }, ms);
  }

  function show(name, at = 0, loop = false) {
    const v = held ? null : vids[name];
    const old = current && vids[current];
    if (!v) { if (old) { old.classList.remove("on"); old.pause(); } current = null; return; }
    v.loop = loop;
    v.playbackRate = name === "check" ? CHECK_RATE : 1;
    try { v.currentTime = at; } catch (e) { /* not loaded yet: it starts from the beginning */ }
    v.style.zIndex = 2;
    v.classList.add("on");
    const p = v.play(); if (p) p.catch(() => {});
    if (old && old !== v) {
      old.style.zIndex = 1;
      setTimeout(() => { if (current !== old.dataset.clip) { old.classList.remove("on"); old.pause(); } }, 240);
    }
    current = name;
  }

  const idle = () => show("idle", 0, true);
  const wait = () => show("wait", 0.35);
  const ask = (seconds) => show("talk", 0, seconds > LEN);
  // Start part-way in so the clip runs out exactly when the line does. Long lines go round again.
  function answerStart(seconds) {
    const need = (seconds || 3) + TAIL;
    const rest = need % LEN;
    return { at: rest === 0 ? 0 : LEN - rest, loops: Math.floor(need / LEN) };
  }
  const answer = (seconds) => { const s = answerStart(seconds); show("talk", s.at, s.loops > 0); };
  function react(mood) {
    const clip = mood === "cringe" && !CLIPS.includes("cringe") ? "groan" : mood;
    if (CLIPS.includes(clip)) show(clip, 0.35); else idle();
  }

  function check() {
    if (!CLIPS.includes("check") || !vids.check || held) return PAUSE;
    show("check");
    return (LEN / CHECK_RATE) * 1000;
  }
  function stamp(kind, text) {
    if (mark) mark.remove();
    mark = null;
    if (!kind || !box) return;
    mark = document.createElement("p");
    mark.className = `onscreen ${kind}`;
    mark.textContent = text;
    mark.setAttribute("aria-hidden", "true"); // the card or the announcement says it too
    screen.appendChild(mark);
  }
  // One element for every line: phones only allow sound from an element that a tap started.
  let talker = null, said = 0;
  function say(url) {
    if (!talker) {
      talker = document.createElement("video");
      talker.className = "talker";
      talker.playsInline = true;
      talker.setAttribute("playsinline", "");
      talker.tabIndex = -1;
      document.addEventListener("tv", (e) => { talker.muted = !e.detail.power; }); // a set that is switched off is quiet
      picture.appendChild(talker);
    }
    const mine = ++said; // a newer line takes over from this one
    talker.muted = box.classList.contains("off"); // also undoes a silent start
    talker.src = url;
    return new Promise((done) => {
      const end = () => { if (mine === said) talker.classList.remove("on"); done(); };
      talker.onplaying = () => { if (mine === said) talker.classList.toggle("on", !held); };
      talker.onended = talker.onerror = end;
      talker.play().catch(() => { // no sound allowed yet: she still moves, and the caption says it
        if (mine !== said) return done();
        talker.muted = true;
        talker.play().catch(end);
      });
    });
  }
  function caption(text) {
    if (words) words.remove();
    words = null;
    if (!text || !box) return;
    words = document.createElement("p");
    words.className = "caption";
    words.appendChild(document.createElement("span")).textContent = text;
    words.setAttribute("aria-hidden", "true"); // the page announces it
    screen.appendChild(words);
  }
  function hold(on) {
    held = on;
    if (talker && on) talker.classList.remove("on"); // motion off: the picture holds still, the voice carries on
    if (on) show(null); else idle();
  }

  root.GroanScene = { mount, idle, ask, answer, wait, react, check, stamp, say, caption, hold, answerStart };
})(typeof window !== "undefined" ? window : globalThis);
