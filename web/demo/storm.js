// Rain and thunder for the storm in the window, cut from the sound of one of the Google Flow (Veo) clips.
// Quiet on purpose: the voices have to stay clear over it.
const Storm = (() => {
  const KEY = "storm-off";
  let ctx = null, master = null, timer = 0;
  let off = false;
  try { off = localStorage.getItem(KEY) === "1"; } catch (e) { /* storage blocked: start with sound on */ }

  const FILES = { rain: "audio/storm/rain.mp3", thunder: "audio/storm/thunder.mp3" };
  const sounds = {};

  async function load(ac, name) {
    const data = await (await fetch(FILES[name])).arrayBuffer();
    return new Promise((done, fail) => ac.decodeAudioData(data, done, fail)); // older iPhones need callbacks
  }

  // Fold the end of the rain back over its start, so the loop has no click or gap.
  function seamless(ac, buf) {
    const edge = Math.floor(buf.sampleRate * 0.1); // MP3 files carry a little silence at both ends
    const src = buf.getChannelData(0).subarray(edge, buf.length - edge);
    const fade = Math.floor(buf.sampleRate * 1);
    const out = ac.createBuffer(1, src.length - fade, buf.sampleRate);
    const d = out.getChannelData(0);
    d.set(src.subarray(0, d.length));
    for (let i = 0; i < fade; i++) {
      const t = (i / fade) * Math.PI / 2;
      d[i] = src[i] * Math.sin(t) + src[d.length + i] * Math.cos(t);
    }
    return out;
  }

  function source(ac, buffer, out) {
    const src = ac.createBufferSource();
    src.buffer = buffer;
    src.connect(out);
    return src;
  }

  function rain(ac, out) {
    const src = source(ac, seamless(ac, sounds.rain), out);
    src.loop = true;
    src.start();
  }

  function thunder(ac, out, at) { source(ac, sounds.thunder, out).start(at); }

  async function begin() {
    try {
      [sounds.rain, sounds.thunder] = await Promise.all([load(ctx, "rain"), load(ctx, "thunder")]);
    } catch (e) { return; /* no storm sound; the game carries on */ }
    rain(ctx, master);
    schedule(2500);
  }

  function schedule(wait) {
    timer = setTimeout(() => {
      if (ctx.state === "running") thunder(ctx, master, ctx.currentTime);
      schedule(20000 + Math.random() * 25000);
    }, wait);
  }

  // Call from a tap: browsers only allow sound that a person started.
  function play() {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (off || !AC) return;
    if (!ctx) {
      ctx = new AC();
      master = ctx.createGain();
      master.connect(ctx.destination);
      begin();
    }
    ctx.resume();
  }

  function toggle() {
    off = !off;
    try { localStorage.setItem(KEY, off ? "1" : "0"); } catch (e) { /* not remembered, still switches */ }
    if (off) { if (ctx) ctx.suspend(); } else play();
    return off;
  }

  document.addEventListener("visibilitychange", () => {
    if (!ctx || off) return;
    if (document.hidden) ctx.suspend(); else ctx.resume();
  });

  return { play, toggle, isOff: () => off, started: () => !!ctx };
})();
