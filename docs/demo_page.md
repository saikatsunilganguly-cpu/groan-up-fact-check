# docs/

The demo website. GitHub Pages serves this folder (Settings, Pages, branch `main`, folder `/docs`).

| File | What it is |
|---|---|
| `index.html` | The page: the living-room scene with Surprise me, Pick a fact, Ask bucketdad (AI, may be wrong) |
| `scene.js` | The video scene: picks the clip for each moment and times Dad's talking to the voice file |
| `video/` | The clips (8 s, silent, Veo 3.1 Lite). Each starts and ends on `hub.webp`, so they join in any order |
| `data/reactions.json` | The kids' reaction lines; audio in `audio/kids/` |
| `draw.js` | The Surprise me coin flip, made in the page's own code. `node eval/draw_sim.js` checks it over 1,000 draws. |
| `data/facts.json`, `data/jokes.json` | Built by `voice/export_data.py` from the verified lists |
| `data/ask.json` | Saved model answers, built by `model/ask_samples.py`, each labelled |
| `audio/` | Per fact: the fact and Dad's question (`_q`); per joke: setup and punchline (`voice/make_audio.py`) |

To try it on your computer: `python -m http.server` inside this folder, then open http://localhost:8000. Opening the file directly won't load the data.
