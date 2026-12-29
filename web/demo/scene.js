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
//   GroanScene.channel(name, [number, title])  home (the living room) or shop (the brick workshop): its own clips
//                                and picture; the bunny ears on the TV lean for it and wear its tag
//   GroanScene.static()          a flicker of static (the ears wiggled during a game)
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
  // Each channel's clips. Add a name once <dir><name>.mp4 is in place; a missing one falls back to the still.
  // "check" and "cringe" play 4 s forward and then backward, so they end on the hub picture.
  const CHANNELS = {
    home: { dir: "video/", clips: ["idle", "talk", "wait", "amazed", "groan", "laugh", "check", "cringe"],
      label: "Dad in a bucket hat and plaid shirt holds his World's Okayest Dad mug in the living room; Nova and Leo sit on the couch." },
    shop: { dir: "video/shop/", clips: ["talk", "amazed", "wait", "cringe", "check"],
      label: "Dad holds his World's Okayest Dad mug in the family's brick-model workshop; Leo works on a laptop and Nova holds a tablet beside a model lighthouse." },
  };
  let tuned = "home", tag = null;
  const CLIPS = [];

  const vids = {};
  let current = null, still = false, held = false, box = null, screen = null, picture = null, room = null, mark = null, keys = null;

  // A big screen gets the whole room; a phone gets the close-up. Same TV, same picture.
  const roomy = () => (root.matchMedia && root.matchMedia("(min-width: 62rem) and (min-height: 38rem) and (min-aspect-ratio: 6/5)").matches)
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

  function mount(el) {
    box = el;
    still = root.matchMedia && root.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.classList.add("film", "crt");
    el.setAttribute("role", "group");
    el.innerHTML = `<div class="room"><div class="screen"><div class="picture"><img alt="" width="1280" height="720"></div>` +
      `<div class="osd" aria-hidden="true"><b></b></div><div class="bug" aria-hidden="true"></div>` +
      `<div class="static"></div><div class="tear"></div><div class="glass"></div></div>` +
      `<img class="set" alt=""></div>`;
    keys = null;
    room = el.querySelector(".room");
    screen = el.querySelector(".screen");
    picture = el.querySelector(".picture");
    geo = null;
    keys = root.TvKeys ? root.TvKeys.mount(el, room) : null;
    if (keys && tag) keys.tune(tuned, ...tag);
    osd();
    fit();
    if (root.ResizeObserver) new ResizeObserver(fit).observe(room); 
    root.addEventListener("resize", fit);
    load();
    if (!still) glitchLater(3000);
  }

  // Puts the channel's picture and clips on the set.
  function load() {
    const ch = CHANNELS[tuned];
    box.setAttribute("aria-label", ch.label);
    picture.querySelector("img").src = `${ch.dir}hub.webp${V}`;
    show(null);
    Object.keys(vids).forEach((n) => { vids[n].remove(); delete vids[n]; });
    CLIPS.length = 0;
    CLIPS.push(...ch.clips);
    if (!still) CLIPS.forEach((n) => {
      const v = document.createElement("video");
      v.muted = true; v.defaultMuted = true; v.playsInline = true;
      v.setAttribute("muted", ""); v.setAttribute("playsinline", "");
      v.preload = "auto"; v.tabIndex = -1; v.dataset.clip = n;
      v.src = `${ch.dir}${n}.mp4${V}`;
      // A clip that finishes is already back on the hub picture, so fade to the still.
      v.addEventListener("ended", () => { if (current === n) idle(); });
      v.addEventListener("error", () => { if (vids[n] === v) delete vids[n]; if (current === n) idle(); });
      picture.appendChild(v);
      vids[n] = v;
    });
    idle();
  }

  // Changing channel: a flicker of static, then the other show.
  // label is [number, title] for the bunny ears' tag.
  function channel(name, label) {
    if (label) tag = label;
    if (keys && tag && CHANNELS[name]) keys.tune(name, ...tag);
    if (!CHANNELS[name] || name === tuned) { osd(); return; }
    tuned = name;
    osd();
    if (!box) return;
    flicker();
    load();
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
    if (CLIPS.includes(clip) && vids[clip]) show(clip, 0.35); else idle();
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
  // Each channel's logo, the see-through "bug" a 90s station kept in a corner of the picture.
  const BUGS = {
    // A brick, studs on top, with a heavy W punched out of its face.
    shop: `<svg viewBox="0 0 160 130"><defs><mask id="bug-shop" maskUnits="userSpaceOnUse"><rect width="160" height="130" fill="#fff"/>` +
      `<text x="80" y="92" text-anchor="middle" class="mono" fill="#000">W</text></mask></defs>` +
      `<g mask="url(#bug-shop)"><rect x="22" y="4" width="26" height="14" rx="4"/><rect x="67" y="4" width="26" height="14" rx="4"/><rect x="112" y="4" width="26" height="14" rx="4"/>` +
      `<rect x="8" y="16" width="144" height="86" rx="8"/></g>` +
      `<text x="80" y="126" text-anchor="middle" class="cap">AI AT WORK</text></svg>`,
    // A little house with LR punched out of it.
    home: `<svg viewBox="0 0 160 130"><defs><mask id="bug-home" maskUnits="userSpaceOnUse"><rect width="160" height="130" fill="#fff"/>` +
      `<text x="80" y="94" text-anchor="middle" class="mono" fill="#000">LR</text></mask></defs>` +
      `<path mask="url(#bug-home)" d="M80 2 L156 46 V102 H4 V46 Z"/>` +
      `<text x="80" y="126" text-anchor="middle" class="cap">LIVING ROOM</text></svg>`,
  };
  // The channel number in green on the screen's top-right corner, like an old set's on-screen display,
  // and the station's logo in the bottom-left.
  function osd() {
    const o = box && box.querySelector(".osd");
    if (!o || !tag) return;
    o.querySelector("b").textContent = tag[0].toUpperCase();
    box.querySelector(".bug").innerHTML = BUGS[tuned] || "";
  }
  function flicker() {
    if (!box) return;
    box.classList.add("glitch");
    setTimeout(() => box.classList.remove("glitch"), 340);
  }
  function hold(on) {
    held = on;
    if (on) show(null); else idle();
  }

  root.GroanScene = { mount, idle, ask, answer, wait, react, check, stamp, hold, channel, static: flicker, answerStart };
})(typeof window !== "undefined" ? window : globalThis);
