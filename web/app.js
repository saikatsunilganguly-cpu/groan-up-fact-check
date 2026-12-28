"use strict";
const $ = (id) => document.getElementById(id);
const STAMPS = {
  verified: "File found",
  partial: "Part of it found",
  lead: "Unchecked lead",
  refused: "Not on file",
};
const SEARCH_MS = 900; // long enough for the card shuffle to read as a search
// What Nova says. Each line is a clip of her saying it: /video/nova/<mood>_<number>.mp4.
// She never says "you're right": a file on the topic can also prove you wrong.
const NOVA = {
  hello: { lines: ["Okay, try me. No file, no answer!"] },
  check: { lines: ["Ooh, good one! Hang on!", "Let me look. Nobody touch my tablet."] },
  verified: { lines: ["Got one! Read it before you celebrate.", "Ha! It's in here! Two sources and everything!"] },
  partial: { lines: ["I've got half of that. Half!"] },
  lead: { lines: ["Something turned up, but nobody's checked it."] },
  refused: { lines: ["Nope. Not in my files. And I don't guess. That's Dad's job.", "Nothing. Zip. Ask me something weirder!"] },
  joke: { lines: ["Dad wrote this next bit. I am so sorry."] },
  groan: { lines: ["Ugh! Don't encourage him!"] },
  laugh: { lines: ["Okay, fine! That one got me!"] },
  error: { lines: ["My tablet froze. Try that again?"] },
};
const MAX_LINE_MS = 4500;
const TIMEOUT_MS = 30000;

const scene = window.NovaTablet;
scene.mount($("scene"), "/video/nova/");
const system = window.matchMedia("(prefers-reduced-motion: reduce)");
let choice = null; // the visitor's own on/off choice, if they made one
try { choice = localStorage.getItem("motion"); } catch { /* storage blocked */ }
const calm = () => (choice ? choice === "off" : system.matches);

function applyMotion() {
  document.body.classList.toggle("calm", calm());
  scene.hold(calm());
  $("motion").textContent = calm() ? "Motion: off" : "Motion: on";
  $("motion").setAttribute("aria-pressed", String(calm()));
}
$("motion").addEventListener("click", () => {
  choice = calm() ? "on" : "off";
  try { localStorage.setItem("motion", choice); } catch { /* storage blocked */ }
  applyMotion();
});
system.addEventListener("change", applyMotion);
applyMotion();

const said = {};
let spoken = Promise.resolve(); // settles when she finishes her line
function nova(mood, aloud = true) {
  const { lines } = NOVA[mood];
  const i = (said[mood] ?? -1) + 1 < lines.length ? (said[mood] ?? -1) + 1 : 0; // the other one next time
  said[mood] = i;
  scene.caption(lines[i]);
  if (aloud) spoken = scene.say(`/video/nova/${mood}_${i + 1}.mp4`);
  return lines[i];
}
nova("hello", false); // nobody asked for sound yet, so she says it when they tap the question box
$("question").addEventListener("click", () => nova("hello"), { once: true });

const wait = (ms) => new Promise((done) => setTimeout(done, ms));
const el = (tag, text) => Object.assign(document.createElement(tag), { textContent: text });

function show(node, visible = true) {
  node.hidden = !visible;
  node.classList.toggle("rise", visible);
}

async function type(node, text) {
  if (calm()) { node.textContent = text; return; }
  for (let i = 1; i <= text.length; i++) {
    if (calm()) break;
    node.textContent = text.slice(0, i);
    await wait(14);
  }
  node.textContent = text;
}

function busy(on) {
  document.body.classList.toggle("searching", on);
  document.querySelectorAll("#go, .samples button").forEach((b) => { b.disabled = on; });
}

let joke = "", voice = null, asked = 0;
function reset() {
  asked++;
  scene.leave();
  ["asked", "searching", "result", "flip", "joke", "votes", "stamp"].forEach((id) => show($(id), false));
  ["facts", "pulled", "vote-reply", "announce"].forEach((id) => { $(id).replaceChildren(); });
  joke = "";
  scene.stamp();
}

async function fetchAnswer(question) {
  const response = await fetch("/api/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Something went wrong. Please try again.");
  }
  return data;
}

async function render(data) {
  show($("result"));
  const spoken = [];
  $("compare").hidden = true;
  if (!data.facts.length) {
    const line = data.read ? `I read all ${data.read} files. None of them answers that.` : "Nothing in my files matches that.";
    spoken.push(line);
    const p = $("facts").appendChild(el("p", ""));
    await type(p, line);
  }
  for (const fact of data.facts) {
    spoken.push(fact.text);
    const p = $("facts").appendChild(el("p", ""));
    await type(p, fact.text);
    const sources = $("facts").appendChild(el("small", `File ${fact.id}, sources: `));
    fact.sources.forEach((url, i) => {
      if (i) sources.append(" and ");
      const link = sources.appendChild(el("a", new URL(url).hostname.replace(/^www\./, "")));
      link.href = url;
      link.rel = "noopener noreferrer";
      link.target = "_blank";
    });
  }
  // The typed copy is hidden from screen readers; the links must not be.
  $("facts").removeAttribute("aria-hidden");
  if (data.read) {
    $("pulled").textContent = `Files read: all ${data.read}`;
  } else if (data.pulled.length) {
    $("pulled").textContent = "Files pulled: " + data.pulled.map((f) => `${f.id} (${f.category})`).join(", ");
  }
  $("stamp").className = data.status;
  $("stamp").textContent = STAMPS[data.status];
  $("stamp").hidden = false;
  scene.stamp(data.status, STAMPS[data.status]);
  const says = nova(data.status);
  $("compare").hidden = !data.facts.length;
  $("announce").textContent = [STAMPS[data.status].toLowerCase(), says, ...spoken, data.note].filter(Boolean).join(". ");
  if (data.note) $("vote-reply").textContent = data.note;
  joke = data.joke || "";
  voice = data.voice;
  show($("flip"), Boolean(joke));
}

let working = false;
async function investigate(question) {
  if (working || !question) return;
  working = true;
  reset();
  busy(true);
  $("facts").setAttribute("aria-hidden", "true");
  $("asked").textContent = `You asked: ${question}`;
  show($("asked"));
  show($("searching"));
  $("announce").textContent = `${nova("check")} Checking the files`;
  $("asked").scrollIntoView({ behavior: calm() ? "auto" : "smooth", block: "start" });
  try {
    // Let her finish "Ooh, good one!" before the answer, but never hold it up for long.
    const looking = calm() ? 0 : Promise.all([wait(SEARCH_MS), Promise.race([spoken, wait(MAX_LINE_MS)])]);
    const [data] = await Promise.all([fetchAnswer(question), looking]);
    show($("searching"), false);
    await render(data);
  } catch (error) {
    show($("searching"), false);
    const text = error.name === "Error" ? error.message : "Nova could not reach the files. Please try again.";
    $("vote-reply").textContent = text;
    nova("error");
  } finally {
    busy(false);
    working = false;
  }
}

$("ask").addEventListener("submit", (event) => {
  event.preventDefault();
  investigate($("question").value.trim());
});
document.querySelectorAll(".samples button").forEach((button) => {
  button.addEventListener("click", () => {
    $("question").value = button.textContent;
    investigate(button.textContent);
  });
});
$("flip").addEventListener("click", async () => {
  show($("flip"), false);
  const mine = asked;
  if (voice) { // Nova warns you, then Dad turns up and tells it himself
    scene.expect(`/audio/jokes/${voice}.mp3`);
    $("announce").textContent = nova("joke");
    await Promise.race([spoken, wait(MAX_LINE_MS)]);
    if (mine !== asked) return;
    scene.caption();
  }
  $("joke").textContent = joke;
  $("joke").hidden = false;
  $("joke").scrollIntoView({ behavior: calm() ? "auto" : "smooth", block: "nearest" });
  $("announce").textContent = voice ? joke : `${nova("joke")} ${joke}`;
  if (voice) await scene.dad();
  if (mine !== asked) return;
  show($("votes"));
  $("votes").querySelector("button").focus();
});
$("votes").addEventListener("click", (event) => {
  if (!event.target.dataset.reply) return;
  $("vote-reply").textContent = event.target.dataset.reply;
  nova(event.target.dataset.mood);
  scene.react(event.target.dataset.mood === "laugh" ? "laugh" : "grin");
});

fetch("/api/info").then((r) => r.json()).then((info) => {
  $("practice").hidden = !info.practice;
  $("scope").textContent = `${info.facts} facts on file: ${info.topics.join(", ")}.`;
}).catch(() => {});
