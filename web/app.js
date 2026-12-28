"use strict";
const $ = (id) => document.getElementById(id);
const STAMPS = {
  verified: "File found",
  partial: "Part of it found",
  lead: "Unchecked lead",
  refused: "Not on file",
};
const SEARCH_MS = 900; // long enough for the card shuffle to read as a search
const TIMEOUT_MS = 30000;

const scene = window.GroanScene;
scene.mount($("scene"));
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

let joke = "";
function reset() {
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
    const line = "I can\u2019t verify that one yet.";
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
  $("compare").hidden = !data.facts.length;
  $("announce").textContent = [STAMPS[data.status].toLowerCase(), ...spoken, data.note].filter(Boolean).join(". ");
  if (data.note) $("vote-reply").textContent = data.note;
  joke = data.joke || "";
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
  $("announce").textContent = "Checking the files";
  $("asked").scrollIntoView({ behavior: calm() ? "auto" : "smooth", block: "start" });
  try {
    const looking = calm() ? 0 : Math.max(SEARCH_MS, scene.check());
    const [data] = await Promise.all([fetchAnswer(question), wait(looking)]);
    show($("searching"), false);
    await render(data);
  } catch (error) {
    show($("searching"), false);
    const text = error.name === "Error" ? error.message : "Nova could not reach the files. Please try again.";
    $("vote-reply").textContent = text;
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
$("flip").addEventListener("click", () => {
  show($("flip"), false);
  $("joke").textContent = joke;
  $("joke").hidden = false;
  $("announce").textContent = joke;
  show($("votes"));
  $("votes").querySelector("button").focus();
});
$("votes").addEventListener("click", (event) => {
  if (event.target.dataset.reply) $("vote-reply").textContent = event.target.dataset.reply;
});

fetch("/api/info").then((r) => r.json()).then((info) => {
  $("practice").hidden = !info.practice;
  $("scope").textContent = `${info.facts} facts on file: ${info.topics.join(", ")}.`;
}).catch(() => {});
