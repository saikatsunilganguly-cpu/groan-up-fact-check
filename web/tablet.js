"use strict";
// Nova's own tablet, on the Ask Nova page. The game has Dad's television (demo/scene.js).
//   NovaTablet.mount(el, folder)  her waiting clip and still picture, plus the two buttons on the case
//   NovaTablet.say(url)           play a talking clip with its own sound, once; resolves when it ends
//   NovaTablet.caption(text)      her words along the bottom of the screen
//   NovaTablet.stamp(kind, text)  a stamp across the corner of the screen; no kind removes it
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
  let box, screen, idle, talker, words = null, mark = null, held = false, said = 0;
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
    talker.muted = !sound;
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

  function hold(on) {
    held = on;
    if (on) { // the picture holds still, the voice carries on
      idle.pause();
      idle.classList.remove("on");
      talker.classList.remove("on");
    } else idle.play().catch(() => {});
  }

  return { mount, say, caption, stamp, hold };
})();
