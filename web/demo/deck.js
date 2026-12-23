// Deals the five rounds of a game. Shared with tests/deck.test.js.
//   2 facts, 2 fibs, 1 joke, shuffled. The first round always has Dad's voice.
//   No two rounds share a topic, so a fact never gives away a fib made from it.
(function (root) {
  const MIX = ["fact", "fact", "fib", "fib", "joke"];

  function shuffle(list, rand) {
    const a = list.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  // seen is a Set of round ids from earlier games; they come back only when a pile runs out.
  function deal(rounds, seen, rand) {
    const topics = new Set();
    const hand = shuffle(MIX, rand).map((kind) => {
      const pile = shuffle(rounds.filter((r) => r.kind === kind && !topics.has(r.topic)), rand);
      let pick = pile.find((r) => !seen.has(r.id));
      if (!pick) {
        rounds.forEach((r) => { if (r.kind === kind) seen.delete(r.id); });
        pick = pile[0];
      }
      topics.add(pick.topic);
      seen.add(pick.id);
      return pick;
    });
    const voiced = hand.findIndex((r) => r.audio);
    if (voiced > 0) hand.unshift(hand.splice(voiced, 1)[0]);
    return hand;
  }

  const api = { deal, MIX };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GroanDeck = api;
})(this);
