// Rain and thunder for the storm in the window. Made in the browser, so there is no sound file to license.
// Quiet on purpose: the voices have to stay clear over it.
const Storm = (() => {
  const KEY = "storm-off";
  let ctx = null, master = null, timer = 0;
  let off = false;
  try { off = localStorage.getItem(KEY) === "1"; } catch (e) { /* storage blocked: start with sound on */ }

  // Looping noise. "brown" leans to the low end, which is what a rumble is made of.
  function noise(ac, seconds, brown) {
    const buf = ac.createBuffer(1, Math.ceil(ac.sampleRate * seconds), ac.sampleRate);
    const d = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < d.length; i++) {
      const white = Math.random() * 2 - 1;
      if (brown) { last = (last + 0.02 * white) / 1.02; d[i] = last * 3.5; }
      else d[i] = white;
    }
    const src = ac.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    return src;
  }

  function chain(...nodes) { nodes.reduce((a, b) => (a.connect(b), b)); }
  function make(ac, type, hz) { const f = ac.createBiquadFilter(); f.type = type; f.frequency.value = hz; return f; }
  function level(ac, v) { const g = ac.createGain(); g.gain.value = v; return g; }

  function rain(ac, out) {
    const src = noise(ac, 4);
    chain(src, make(ac, "highpass", 500), make(ac, "lowpass", 4500), level(ac, 0.035), out);
    src.start();
  }

  // One roll of thunder: a swell, a second smaller one, then a long fade.
  function thunder(ac, out, at) {
    const src = noise(ac, 6, true);
    const env = level(ac, 0);
    env.gain.setValueAtTime(0.0001, at);
    env.gain.exponentialRampToValueAtTime(0.5, at + 0.25);
    env.gain.exponentialRampToValueAtTime(0.16, at + 1.1);
    env.gain.exponentialRampToValueAtTime(0.34, at + 1.6);
    env.gain.exponentialRampToValueAtTime(0.0001, at + 5.5);
    chain(src, make(ac, "lowpass", 320), env, out); // 320 Hz so a phone speaker can still play it
    src.start(at);
    src.stop(at + 6);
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
      master = level(ctx, 1);
      master.connect(ctx.destination);
      rain(ctx, master);
      schedule(2500);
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

  return { play, toggle, isOff: () => off, rain, thunder };
})();
