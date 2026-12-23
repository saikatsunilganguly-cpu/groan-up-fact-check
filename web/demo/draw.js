// The Surprise me draw: a fair coin flip between a fact and a joke, made in the page's
// own code (the AI model is not involved). Shared with eval/draw_sim.js, which checks
// the split over 1,000 draws.
(function (root) {
  function pickKind(rand) {
    return rand() < 0.5 ? "fact" : "joke";
  }

  // Pick one item, avoiding the one shown last time so a tap never repeats itself.
  function pickItem(list, rand, lastId) {
    if (list.length === 1) return list[0];
    let item;
    do {
      item = list[Math.floor(rand() * list.length)];
    } while (item.id === lastId);
    return item;
  }

  function draw(facts, jokes, rand, lastId) {
    const kind = pickKind(rand);
    const item = pickItem(kind === "fact" ? facts : jokes, rand, lastId);
    return { kind, item };
  }

  const api = { pickKind, pickItem, draw };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GroanDraw = api;
})(this);
