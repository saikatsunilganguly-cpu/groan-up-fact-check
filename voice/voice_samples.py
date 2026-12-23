"""Make short Dad voice samples with several Kokoro voices, to pick a livelier one.

    python voice/voice_samples.py        # writes samples/voice/<voice>_<speed>.mp3

Each sample: one fact question, a short pause, the answer, a pause, then a joke setup and punchline.
"""

import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("/kaggle/working/voice_samples") if Path("/kaggle").exists() else ROOT / "samples" / "voice"
RATE = 24_000
VOICES = [("am_michael", 0.95), ("am_michael", 1.1), ("am_puck", 1.1), ("am_fenrir", 1.1),
          ("am_eric", 1.1), ("am_liam", 1.1), ("am_onyx", 1.05), ("bm_george", 1.1), ("bm_lewis", 1.05)]


def main():
    from kokoro import KPipeline
    facts = json.loads((ROOT / "web/demo/data/facts.json").read_text(encoding="utf-8"))
    jokes = json.loads((ROOT / "web/demo/data/jokes.json").read_text(encoding="utf-8"))
    fact = next(f for f in facts if f["id"] == "F003") if any(f["id"] == "F003" for f in facts) else facts[0]
    joke = jokes[0]
    lines = [fact["question"], fact["text"], joke["setup"], joke["punchline"]]
    gaps = [0.7, 1.0, 1.2, 0.0]
    OUT.mkdir(parents=True, exist_ok=True)
    pipes = {}
    for voice, speed in VOICES:
        lang = voice[0]  # 'a' American, 'b' British
        pipe = pipes.setdefault(lang, KPipeline(lang_code=lang))
        parts = []
        for text, gap in zip(lines, gaps):
            parts += [np.asarray(a) for _, _, a in pipe(text, voice=voice, speed=speed)]
            parts.append(np.zeros(int(RATE * gap), dtype=np.float32))
        path = OUT / f"{voice}_{speed}.mp3"
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            sf.write(tmp.name, np.concatenate(parts), RATE)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-ac", "1", "-b:a", "64k", str(path)], check=True)
        print("made", path.name)
    (OUT / "script.txt").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
