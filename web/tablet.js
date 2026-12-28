"use strict";
// Nova's own tablet, on the Ask Nova page. The game has Dad's television (demo/scene.js).
//   NovaTablet.mount(el, folder)  her waiting clip and still picture, plus the two buttons on the case
//   NovaTablet.say(url)           play a talking clip with its own sound, once; resolves when it ends
//   NovaTablet.caption(text)      her words along the bottom of the screen
//   NovaTablet.stamp(kind, text)  a stamp across the corner of the screen; no kind removes it
//   NovaTablet.expect(url)        get Dad's joke ready; call it from a tap, so phones allow his voice later
//   NovaTablet.dad()              Dad joins from the left and tells it; resolves when he is done
//   NovaTablet.react(mood)        Dad's side of the screen: laugh | grin
//   NovaTablet.leave()            Dad goes, and Nova has her screen back
//   NovaTablet.hold(on)           freeze on the still picture (the page's motion switch)
window.NovaTablet = (() => {
  const load = (key) => { try { return localStorage.getItem(key); } catch { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key, value); } catch { /* not remembered, still switches */ } };
  const video = (className) => {
    const v = document.createElement("video");
    v.className = className;
    v.playsInline = true;
    v.setAttribute("playsinline", "");
    v.tabIndex = -1;
    return v;
  };
  const LEN = 8, CLOSED = 0.3; // Dad's clips are 8 seconds, and he ends the talking one with his mouth shut
  let box, screen, idle, talker, voice, side = null, dads = {}, visit = 0, words = null, mark = null, held = false, said = 0;
  let sound = true; // never remembered: a silent Nova on arrival looks broken
  let subtitles = load("nova-subtitles") !== "off";

  function mount(el, folder) {
    box = el;
    screen = el.querySelector(".screen");
    idle = video("idle");
    idle.muted = true;
    idle.loop = true;
    idle.src = `${folder}idle.mp4`;
    idle.onplaying = () => idle.classList.toggle("on", !held);
    talker = video("talker"); // one element for every line: phones only allow sound from one that a tap started
    screen.append(idle, talker);
    voice = new Audio();
    el.querySelector('[data-key="sound"]').addEventListener("click", () => { sound = !sound; apply(); });
    el.querySelector('[data-key="subtitles"]').addEventListener("click", () => {
      subtitles = !subtitles;
      save("nova-subtitles", subtitles ? "on" : "off");
      apply();
    });
    apply();
    hold(false);
  }

  function apply() {
    talker.muted = voice.muted = !sound;
    box.classList.toggle("quiet", !sound);
    box.classList.toggle("nosubs", !subtitles);
    box.querySelector('[data-key="sound"]').setAttribute("aria-pressed", String(sound));
    box.querySelector('[data-key="subtitles"]').setAttribute("aria-pressed", String(subtitles));
  }

  function say(url) {
    const mine = ++said; // a newer line takes over from this one
    talker.muted = !sound; // also undoes a silent start
    talker.src = url;
    return new Promise((done) => {
      const end = () => { if (mine === said) talker.classList.remove("on"); done(); };
      talker.onplaying = () => { if (mine === said) talker.classList.toggle("on", !held); };
      talker.onended = talker.onerror = end;
      talker.play().catch(() => { // no sound allowed yet: she still moves, and the subtitle says it
        if (mine !== said) return done();
        talker.muted = true;
        talker.play().catch(end);
      });
    });
  }

  // The page announces her words and the stamp, so both are hidden from screen readers here.
  function put(old, className, text) {
    if (old) old.remove();
    if (!text) return null;
    const p = document.createElement("p");
    p.className = className;
    p.setAttribute("aria-hidden", "true");
    p.appendChild(document.createElement("span")).textContent = text;
    return screen.appendChild(p);
  }
  const caption = (text) => { words = put(words, "caption", text); };
  const stamp = (kind, text) => { mark = put(mark, `onscreen ${kind}`, kind && text); };

  function expect(url) {
    voice.src = url;
    voice.muted = true;
    voice.play().then(() => { voice.pause(); voice.currentTime = 0; }).catch(() => {});
    if (side) return;
    side = document.createElement("div");
    side.className = "dad";
    side.innerHTML = '<img src="/video/dad/still.webp" alt="" width="480" height="644">';
    for (const name of ["grin", "talk", "laugh"]) {
      dads[name] = side.appendChild(video("clip"));
      dads[name].muted = true;
      dads[name].preload = "auto";
      dads[name].src = `/video/dad/${name}.mp4`;
    }
    screen.appendChild(side);
  }

  function face(name, at = 0) {
    for (const [other, v] of Object.entries(dads)) {
      const on = other === name && !held;
      v.classList.toggle("on", on);
      if (!on) { v.pause(); continue; }
      v.loop = true;
      v.currentTime = at;
      v.play().catch(() => {});
    }
  }

  async function dad() {
    const mine = ++visit;
    const wait = (ms) => new Promise((done) => setTimeout(done, ms));
    side.offsetWidth; // so that he slides in the first time too
    screen.classList.add("with-dad");
    face("grin");
    await wait(450);
    if (mine !== visit) return;
    const seconds = Number.isFinite(voice.duration) ? voice.duration : 4;
    face("talk", Math.max(0, LEN - seconds - CLOSED)); // so his mouth closes as the line ends
    voice.currentTime = 0;
    voice.muted = !sound;
    const spoken = new Promise((done) => { voice.onended = done; voice.onerror = done; });
    voice.play().catch(() => {});
    await Promise.race([spoken, wait(seconds * 1000 + 1500)]); // never leaves the page waiting for him
    if (mine === visit) face("grin");
  }
  const react = (mood) => { if (screen.classList.contains("with-dad")) face(mood, mood === "laugh" ? 1 : 0); };
  function leave() {
    visit++;
    voice.pause();
    screen.classList.remove("with-dad");
    face(null);
  }

  function hold(on) {
    held = on;
    if (on) face(null); else if (screen.classList.contains("with-dad")) face("grin");
    if (on) { // the picture holds still, the voice carries on
      idle.pause();
      idle.classList.remove("on");
      talker.classList.remove("on");
    } else idle.play().catch(() => {});
  }

  return { mount, say, caption, stamp, expect, dad, react, leave, hold };
})();
