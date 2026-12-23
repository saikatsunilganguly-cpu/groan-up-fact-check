// The living-room scene, in video. Every clip starts and ends on the same picture (hub.webp),
// so they join in any order without a visible jump. Sound comes from the page's own voice files;
// the clips themselves are silent.
//   GroanScene.idle()            the family waits (idle clip if there is one, else the still)
//   GroanScene.ask(seconds)      Dad talks from the start of his clip, for a question
//   GroanScene.answer(seconds)   Dad talks and finishes, mouth closed, as the line ends
//   GroanScene.wait()            the suspense: Dad smirks, the kids think
//   GroanScene.react(mood)       amazed | groan | cringe | laugh
(function (root) {
  const LEN = 8;        // every clip is 8 seconds
  const TAIL = 0.4;     // Dad's mouth is closed for the last 0.4 s of the talk clip
  const V = "?v=film2";
  // Clips that exist. Add a name here once web/demo/video/<name>.mp4 is in place.
  const CLIPS = ["idle", "talk", "wait", "amazed", "groan", "laugh"];

  const vids = {};
  let current = null, still = false;

  function mount(el) {
    still = root.matchMedia && root.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.classList.add("film");
    el.setAttribute("role", "img");
    el.setAttribute("aria-label", "Dad in a bucket hat and plaid shirt holds his World's Okayest Dad mug in the living room; Nova and Leo sit on the couch.");
    el.innerHTML = `<img src="video/hub.webp${V}" alt="" width="1280" height="720">`;
    if (!still) CLIPS.forEach((n) => {
      const v = document.createElement("video");
      v.muted = true; v.defaultMuted = true; v.playsInline = true;
      v.setAttribute("muted", ""); v.setAttribute("playsinline", "");
      v.preload = "auto"; v.tabIndex = -1; v.dataset.clip = n;
      v.src = `video/${n}.mp4${V}`;
      // A clip that finishes is already back on the hub picture, so fade to the still.
      v.addEventListener("ended", () => { if (current === n) idle(); });
      v.addEventListener("error", () => { delete vids[n]; if (current === n) idle(); });
      el.appendChild(v);
      vids[n] = v;
    });
    idle();
  }

  function show(name, at = 0, loop = false) {
    const v = vids[name];
    const old = current && vids[current];
    if (!v) { if (old) { old.classList.remove("on"); old.pause(); } current = null; return; }
    v.loop = loop;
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
    const clip = mood === "cringe" ? "groan" : mood; // a cringe uses the groan clip
    if (CLIPS.includes(clip)) show(clip, 0.35); else idle();
  }

  root.GroanScene = { mount, idle, ask, answer, wait, react, answerStart };
})(typeof window !== "undefined" ? window : globalThis);
