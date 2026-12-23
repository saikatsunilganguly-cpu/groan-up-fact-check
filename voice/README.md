# voice/

Turns the verified facts and demo jokes into speech, once, so the demo page needs no keys and sounds the same everywhere.

| Script | What it does |
|---|---|
| `export_data.py` | Writes `web/demo/data/facts.json` (verified facts only, with sources and dates) and `web/demo/data/jokes.json`. The page shows this text and the audio speaks the same text. |
| `make_audio.py` | Speaks each item with Kokoro-82M (Apache 2.0, voice `am_michael`, no account) and saves `web/demo/audio/<id>.mp3`. Jokes get two files, `_setup` and `_punch`, so the page can pause before the punchline. Skips files that already exist. |

Run on Kaggle (the notebook's Sprint 3 cell) or any machine with internet:

```
pip install "kokoro>=0.9.2" soundfile
apt-get install espeak-ng ffmpeg
python voice/export_data.py
python voice/make_audio.py --only 2   # listen to these first
python voice/make_audio.py
```

No keys are used anywhere in this folder.
