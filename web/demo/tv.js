// The keys on the front of the TV. They sit over the painted controls in the room render,
// big enough to tap, and each one does something real. scene.js calls TvKeys.mount().
(function (root) {
  // The control panel between the speaker grilles in each render, in the render's own pixels, and its tilt.
  const PANEL = {
    "set/wide.webp": { x: 1256, y: 908, w: 284, h: 62, skew: 6.3 },
    "set/room.webp": { x: 320, y: 933, w: 420, h: 96, skew: 4.7 },
  };
  // Where the bunny ears stand on the TV's top, in the render's pixels: x is the middle, y the top edge, w their spread.
  const EARS = {
    "set/wide.webp": { x: 1490, y: 314, w: 420 },
    "set/room.webp": { x: 1070, y: 40, w: 290 },
  };
  // The post-it on the TV's side, in the render's pixels: its middle.
  const NOTE = {
    "set/wide.webp": { x: 1835, y: 540, w: 150 },
    "set/room.webp": { x: 1285, y: 470, w: 175 },
  };
  // How the rods lean on each channel, in degrees from upright: left rod, right rod.
  const LEAN = { shop: [-38, 30], home: [-22, 46] };
  const COLOURS = ["colour", "bw", "sepia"];
  const COLOUR_NAMES = { colour: "Colour", bw: "B & W", sepia: "Sepia" };
  const load = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const save = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* not remembered, still switches */ } };

  function mount(box, room) {
    const state = {
      power: true, // never remembered: a dark set on arrival looks broken
      lines: load("tv-lines") !== "off",
      colour: COLOURS.includes(load("tv-colour")) ? load("tv-colour") : "colour",
    };
    const panel = document.createElement("div");
    panel.className = "keys";
    panel.setAttribute("role", "group");
    panel.setAttribute("aria-label", "TV controls");
    const key = (id, text, press) => {
      const b = document.createElement("button");
      b.type = "button";
      b.dataset.key = id;
      b.innerHTML = `<i aria-hidden="true"></i><span></span>`;
      b.lastChild.textContent = text;
      b.addEventListener("click", press);
      panel.appendChild(b);
      return b;
    };
    const lit = (b, on) => b && b.setAttribute("aria-pressed", String(on));

    const power = key("power", "Power", () => { state.power = !state.power; apply(); });
    const colour = key("colour", "Colour", () => {
      state.colour = COLOURS[(COLOURS.indexOf(state.colour) + 1) % COLOURS.length];
      save("tv-colour", state.colour);
      apply();
    });
    const lines = key("lines", "Lines", () => { state.lines = !state.lines; save("tv-lines", state.lines ? "on" : "off"); apply(); });
    function apply() {
      box.classList.toggle("off", !state.power);
      box.classList.toggle("nolines", !state.lines);
      COLOURS.forEach((c) => box.classList.toggle(`tone-${c}`, c === state.colour));
      lit(power, state.power);
      lit(lines, state.lines);
      colour.setAttribute("aria-label", `Colour: ${COLOUR_NAMES[state.colour]}`);
      colour.title = COLOUR_NAMES[state.colour];
      document.dispatchEvent(new CustomEvent("tv", { detail: { ...state } }));
    }
    room.appendChild(panel);
    apply();

    // The bunny ears: a tap swings them, and before a game that changes the channel.
    // The page decides what a tap does (game.js listens for "ears"); here they only move.
    const ears = document.createElement("button");
    ears.type = "button";
    ears.className = "ears";
    ears.id = "ears";
    ears.innerHTML = `<svg viewBox="0 0 300 200" aria-hidden="true" focusable="false">
      <defs><linearGradient id="rod" gradientUnits="userSpaceOnUse" x1="144" y1="0" x2="156" y2="0"><stop offset="0" stop-color="#6d6f72"/><stop offset=".45" stop-color="#f1f2f3"/><stop offset="1" stop-color="#8a8c8f"/></linearGradient>
      <radialGradient id="dome" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#4a4743"/><stop offset="1" stop-color="#151413"/></radialGradient></defs>
      <g class="rod l"><line x1="150" y1="178" x2="150" y2="12" stroke="url(#rod)" stroke-width="6" stroke-linecap="round"/><line x1="150" y1="178" x2="150" y2="96" stroke="url(#rod)" stroke-width="9"/><circle cx="150" cy="10" r="8" fill="#d9dadb" stroke="#555" stroke-width="2"/></g>
      <g class="rod r"><line x1="150" y1="178" x2="150" y2="12" stroke="url(#rod)" stroke-width="6" stroke-linecap="round"/><line x1="150" y1="178" x2="150" y2="96" stroke="url(#rod)" stroke-width="9"/><circle cx="150" cy="10" r="8" fill="#d9dadb" stroke="#555" stroke-width="2"/></g>
      <path d="M104 200 Q104 166 150 162 Q196 166 196 200 Z" fill="url(#dome)"/><rect x="138" y="168" width="24" height="8" rx="4" fill="#c33"/>
    </svg>`;
    room.appendChild(ears);
    let lean = "shop", geo = null;
    const rods = ears.querySelectorAll(".rod");
    function setLean(name) {
      lean = name;
      ears.classList.toggle("home", name === "home");
      rods.forEach((g, i) => { g.style.transform = `rotate(${LEAN[name][i]}deg)`; });
    }
    // Smacking the TV (its cabinet, the post-it, or the ears) changes the channel: the set shakes and the ears swing.
    const note = document.createElement("button");
    note.type = "button";
    note.className = "smack";
    note.id = "smack";
    note.textContent = "Smack the TV to change the channel";
    room.appendChild(note);
    function smack() {
      ears.classList.remove("wiggle");
      room.classList.remove("smacked");
      void ears.offsetWidth; // restart the swing
      ears.classList.add("wiggle");
      room.classList.add("smacked");
      document.dispatchEvent(new CustomEvent("ears"));
    }
    ears.addEventListener("click", smack);
    note.addEventListener("click", smack);
    room.addEventListener("click", (e) => {
      if (!e.target.closest(".screen") || document.body.classList.contains("playing")) return;
      smack();
    });
    room.addEventListener("animationend", (e) => { if (e.target === room) room.classList.remove("smacked"); });
    ears.addEventListener("animationend", () => ears.classList.remove("wiggle"));
    setLean(lean);
    function placeEars() {
      if (!geo) return;
      const n = NOTE[geo.src];
      Object.assign(note.style, { left: `${(n.x / geo.w) * 100}%`, top: `${(n.y / geo.h) * 100}%`, width: `${(n.w / geo.w) * 100}%` });
      const e = EARS[geo.src];
      Object.assign(ears.style, {
        left: `${(e.x / geo.w) * 100}%`, top: `${(e.y / geo.h) * 100}%`, width: `${(e.w / geo.w) * 100}%`,
      });
    }
    return {
      place(src, w, h) {
        const p = PANEL[src.split("?")[0]];
        Object.assign(panel.style, {
          left: `${(p.x / w) * 100}%`, top: `${(p.y / h) * 100}%`,
          width: `${(p.w / w) * 100}%`, height: `${(p.h / h) * 100}%`,
          transform: `skewY(${p.skew}deg)`,
        });
        geo = { src: src.split("?")[0], w, h };
        placeEars();
      },
      // The channel the ears are tuned to, and the words on their tag.
      tune(name, number, title) {
        setLean(name);
        ears.setAttribute("aria-label", `Bunny ears: ${number}, ${title}. Change channel.`);
        note.setAttribute("aria-label", `Smack the TV to change the channel. Now on ${number}, ${title}.`);
      },
    };
  }

  root.TvKeys = { mount };
})(window);
