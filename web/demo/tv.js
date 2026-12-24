// The keys on the front of the TV. They sit over the painted controls in the room render,
// big enough to tap, and each one does something real. scene.js calls TvKeys.mount().
(function (root) {
  // The control panel between the speaker grilles in each render, in the render's own pixels, and its tilt.
  const PANEL = {
    "set/wide.webp": { x: 1256, y: 908, w: 284, h: 62, skew: 6.3 },
    "set/room.webp": { x: 320, y: 933, w: 420, h: 96, skew: 4.7 },
  };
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
    return {
      place(src, w, h) {
        const p = PANEL[src.split("?")[0]];
        Object.assign(panel.style, {
          left: `${(p.x / w) * 100}%`, top: `${(p.y / h) * 100}%`,
          width: `${(p.w / w) * 100}%`, height: `${(p.h / h) * 100}%`,
          transform: `skewY(${p.skew}deg)`,
        });
      },
    };
  }

  root.TvKeys = { mount };
})(window);
