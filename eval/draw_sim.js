// Check the demo's Surprise me draw: 1,000 draws must land between 45 and 55 percent facts.
//   node eval/draw_sim.js
const fs = require("fs");
const path = require("path");
const { draw } = require("../web/demo/draw.js");

const data = (name) => JSON.parse(fs.readFileSync(path.join(__dirname, "../web/demo/data", name), "utf8"));
const facts = data("facts.json");
const jokes = data("jokes.json");

const N = 1000;
let factCount = 0;
let repeats = 0;
let last = null;
for (let i = 0; i < N; i++) {
  const { kind, item } = draw(facts, jokes, Math.random, last && last.id);
  if (kind === "fact") factCount++;
  if (last && last.id === item.id) repeats++;
  last = item;
}
const share = factCount / N;
const pass = share >= 0.45 && share <= 0.55 && repeats === 0;
const result = { draws: N, facts: factCount, jokes: N - factCount, fact_share: share, back_to_back_repeats: repeats, pass };
fs.writeFileSync(path.join(__dirname, "draw_sim.json"), JSON.stringify(result, null, 1) + "\n");
console.log(result);
console.log(pass ? "PASS" : "FAIL");
process.exit(pass ? 0 : 1);
