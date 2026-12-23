# The game page

Files are in `web/demo/`.

| File | What it is |
|---|---|
| `index.html`, `game.js`, `demo.css` | The game |
| `deck.js` | Deals five rounds: 2 facts, 2 fibs, 1 joke, never two on the same topic |
| `scene.js`, `video/` | The family. Each 8-second clip starts and ends on `hub.webp`, so they join in any order |
| `data/rounds.json` | Every line and verdict. Built by `data/scripts/build_rounds.py`; don't edit it by hand |
| `data/reactions.json`, `audio/kids/` | The kids' reactions |
| `audio/` | Dad's lines |

The game needs no server, so it also runs from any static host. Only Ask Nova needs one.
