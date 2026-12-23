"""Speak every verified fact and demo joke once, and save them as small MP3 files.

    python voice/make_audio.py --only 2     # test: first fact and first joke
    python voice/make_audio.py              # everything (skips files that already exist)

Voice: Kokoro-82M (Apache 2.0, runs on a CPU, no account or key), voice am_michael.
Needs: pip install "kokoro>=0.9.2" soundfile ; apt-get install espeak-ng ffmpeg

Reads   web/demo/data/facts.json and web/demo/data/jokes.json (run voice/export_data.py first)
Writes  web/demo/audio/<fact id>.mp3 (the fact) and <fact id>_q.mp3 (Dad's question)
        web/demo/audio/<joke id>_setup.mp3 and web/demo/audio/<joke id>_punch.mp3
        (separate files so the page can pause before the punchline)
"""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "web" / "demo" / "data"
AUDIO = ROOT / "web" / "demo" / "audio"
RATE = 24_000


def speak(pipeline, text, voice, speed):
    chunks = [np.asarray(audio) for _, _, audio in pipeline(text, voice=voice, speed=speed)]
    return np.concatenate(chunks) if chunks else np.zeros(RATE // 4, dtype=np.float32)


def save_mp3(samples, path):
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        sf.write(tmp.name, samples, RATE)
        # Mono, 48 kbit/s: clear for speech and about 6 KB a second.
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name,
                        "-ac", "1", "-b:a", "48k", str(path)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="am_michael")
    ap.add_argument("--speed", type=float, default=0.95, help="a touch slower reads more like a dad")
    ap.add_argument("--only", type=int, help="make only this many items of each kind (for a test)")
    args = ap.parse_args()

    from kokoro import KPipeline
    pipeline = KPipeline(lang_code="a")  # American English

    facts = json.loads((DATA / "facts.json").read_text(encoding="utf-8"))
    jokes = json.loads((DATA / "jokes.json").read_text(encoding="utf-8"))
    if args.only:
        facts, jokes = facts[:args.only], jokes[:args.only]

    jobs = [(f["text"], AUDIO / f"{f['id']}.mp3") for f in facts]
    jobs += [(f["question"], AUDIO / f"{f['id']}_q.mp3") for f in facts]
    for j in jokes:
        jobs.append((j["setup"], AUDIO / f"{j['id']}_setup.mp3"))
        jobs.append((j["punchline"], AUDIO / f"{j['id']}_punch.mp3"))

    AUDIO.mkdir(parents=True, exist_ok=True)
    made = 0
    for i, (text, path) in enumerate(jobs, 1):
        if path.exists():
            continue
        save_mp3(speak(pipeline, text, args.voice, args.speed), path)
        made += 1
        if i % 50 == 0 or i == len(jobs):
            print(f"{i}/{len(jobs)} done")
    size = sum(p.stat().st_size for p in AUDIO.glob("*.mp3"))
    print(f"Made {made} new files; {len(list(AUDIO.glob('*.mp3')))} in web/demo/audio, {size / 1e6:.1f} MB")

    missing = [p.name for _, p in jobs if not p.exists()]
    if missing:
        raise SystemExit(f"Missing audio: {missing[:10]}")


if __name__ == "__main__":
    main()
