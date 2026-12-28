// Deals a game: five calls to make, and one dad joke for the break. Shared with tests/test_rounds.py.
//   2 or 3 of the five are fibs, so counting doesn't help.
//   No two rounds share a topic, so a fact never gives away a fib made from it.
(function (root) {
  function shuffle(list, rand) {
    const a = list.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  // seen is a Set of round ids from earlier games; they come back only when a pile runs out.
  // show picks the edition (home or shop) for the facts and fibs; Dad's jokes work in either.
  function deal(rounds, seen, rand, show) {
    const topics = new Set();
    const mine = (r) => r.kind === "joke" || !show || r.show === show;
    const draw = (kind) => {
      const pile = shuffle(rounds.filter((r) => r.kind === kind && mine(r) && !topics.has(r.topic)), rand);
      let pick = pile.find((r) => !seen.has(r.id));
      if (!pick) {
        rounds.forEach((r) => { if (r.kind === kind && mine(r)) seen.delete(r.id); });
        pick = pile[0];
      }
      topics.add(pick.topic);
      seen.add(pick.id);
      return pick;
    };
    const fibs = rand() < 0.5 ? 2 : 3;
    // Fibs first: there are fewer of them, so they get first pick of the topics.
    const kinds = Array.from({ length: 5 }, (_, i) => (i < fibs ? "fib" : "fact"));
    return { hand: shuffle(kinds.map(draw), rand), joke: draw("joke") };
  }

  const api = { deal };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GroanDeck = api;
})(this);
