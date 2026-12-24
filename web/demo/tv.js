// The keys on the front of the TV. They sit over the painted controls in the room render,
// big enough to tap, and each one does something real. scene.js calls TvKeys.mount().
(function (root) {
  // Where the front panel is in each render, in the render's own pixels, and its tilt.
  const PANEL = {
    "set/wide.webp": { x: 1096, y: 889, w: 668, h: 68, skew: 6.3 },
    "set/room.webp": { x: 86, y: 908, w: 994, h: 104, skew: 4.7 },
  };
  const COLOURS = ["colour", "bw", "sepia"];
  const COLOUR_NAMES = { colour: "Colour", bw: "B & W", sepia: "Sepia" };
  const load = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const save = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* not remembered, still switches */ } };

  function mount(box, room) {
    const state = {
      power: true, // never remembered: a dark set on arrival looks broken
      voice: load("tv-voice") !== "off",
      lines: load("tv-lines") !== "off",
      colour: COLOURS.includes(load("tv-colour")) ? load("tv-colour") : "colour",
    };
    const panel = document.createElement("div");
    panel.className = "keys";
    panel.setAttribute("role", "group");
    panel.setAttribute("aria-label", "TV controls");
    const storm = typeof Storm !== "undefined" ? Storm : null;
    const sound = !!storm; // the game page has sound; Ask Nova does not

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
    const rain = storm && key("rain", "Rain", () => {
      // Before a game the storm is switched on but not started: the first press starts it.
      if (!storm.isOff() && !storm.started()) storm.play();
      else document.getElementById("storm").click();
      apply();
    });
    const voice = sound && key("voice", "Voice", () => { state.voice = !state.voice; save("tv-voice", state.voice ? "on" : "off"); apply(); });
    const lines = key("lines", "Lines", () => { state.lines = !state.lines; save("tv-lines", state.lines ? "on" : "off"); apply(); });
    const colour = key("colour", "Colour", () => {
      state.colour = COLOURS[(COLOURS.indexOf(state.colour) + 1) % COLOURS.length];
      save("tv-colour", state.colour);
      apply();
    });

    function apply() {
      box.classList.toggle("off", !state.power);
      box.classList.toggle("nolines", !state.lines);
      COLOURS.forEach((c) => box.classList.toggle(`tone-${c}`, c === state.colour));
      lit(power, state.power);
      lit(rain, !!storm && !storm.isOff() && storm.started());
      lit(voice, state.voice);
      lit(lines, state.lines);
      colour.lastChild.textContent = COLOUR_NAMES[state.colour];
      document.dispatchEvent(new CustomEvent("tv", { detail: { ...state } }));
    }
    // Play, and the page's own rain button, change the storm too.
    document.addEventListener("click", () => lit(rain, !!storm && !storm.isOff() && storm.started()));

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
