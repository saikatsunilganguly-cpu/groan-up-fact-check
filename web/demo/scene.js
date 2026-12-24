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
//   GroanScene.hold(on)          freeze on the still picture (the page's motion switch)
(function (root) {
  const LEN = 8;        // every clip is 8 seconds
  const TAIL = 0.4;     // Dad's mouth is closed for the last 0.4 s of the talk clip
  const CHECK_RATE = 2.5; // the whole tablet clip, fast, so it still ends on the hub picture
  const PAUSE = 1100;   // the wait for Nova when there is no tablet clip
  const V = "?v=film2";
  // Clips that exist. Add a name here once web/demo/video/<name>.mp4 is in place.
  // "check" and "cringe" play 4 s forward and then backward, so they end on the hub picture.
  const CLIPS = ["idle", "talk", "wait", "amazed", "groan", "laugh", "check", "cringe"];

  const vids = {};
  let current = null, still = false, held = false, box = null, screen = null, mark = null;

  function mount(el) {
    box = el;
    still = root.matchMedia && root.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.classList.add("film", "crt");
    el.setAttribute("role", "img");
    el.setAttribute("aria-label", "Dad in a bucket hat and plaid shirt holds his World's Okayest Dad mug in the living room; Nova and Leo sit on the couch.");
    el.innerHTML = `<div class="screen"><img src="video/hub.webp${V}" alt="" width="1280" height="720">` +
      `<div class="static"></div><div class="tear"></div><div class="glass"></div></div>` +
      `<div class="chin" aria-hidden="true"><span class="grille"></span><span class="power"></span><span class="knob"></span><span class="knob"></span></div>`;
    screen = el.querySelector(".screen");
    if (!still) CLIPS.forEach((n) => {
      const v = document.createElement("video");
      v.muted = true; v.defaultMuted = true; v.playsInline = true;
      v.setAttribute("muted", ""); v.setAttribute("playsinline", "");
      v.preload = "auto"; v.tabIndex = -1; v.dataset.clip = n;
      v.src = `video/${n}.mp4${V}`;
      // A clip that finishes is already back on the hub picture, so fade to the still.
      v.addEventListener("ended", () => { if (current === n) idle(); });
      v.addEventListener("error", () => { delete vids[n]; if (current === n) idle(); });
      screen.insertBefore(v, screen.querySelector(".static"));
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
  function hold(on) {
    held = on;
    if (on) show(null); else idle();
  }

  root.GroanScene = { mount, idle, ask, answer, wait, react, check, stamp, hold, answerStart };
})(typeof window !== "undefined" ? window : globalThis);
