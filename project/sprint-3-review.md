# Sprint 3 review: Voice and demo (28 December 2026 to 3 January 2027)

## Sprint goal

Every verified fact and demo joke spoken aloud in one voice, on a public demo page with a Surprise me button that draws a fact or a joke at random.

## Decisions

- **Voice route: Kokoro-82M**, voice `am_michael` (the best-rated American male voice on the model's voice list). Apache 2.0, no account, no key, so nothing secret goes near the repo. Azure is not used.
- **Audio made once, shipped as MP3 files.** The page needs no keys, costs nothing per visit and sounds the same on every phone. Jokes are two files (setup, punchline) so the page pauses for a beat before the punchline.
- **The page's own code makes the Surprise me draw**, not the model (`docs/draw.js`). The model appears only in the "Ask bucketdad (AI, may be wrong)" section, as saved answers, each labelled "matches verified fact" or "unverified". Health, legal, money-decision and live-news questions get a fixed safety answer and never reach the model (Sprint 2 retro action).
- **What you read is what you hear.** The page shows exactly the text the audio speaks.

## Done by Claude

| Item | Where |
|---|---|
| Export of verified facts (with both sources and the date checked) and demo jokes for the page | `voice/export_data.py` → `docs/data/facts.json`, `docs/data/jokes.json` |
| Audio script: one MP3 per fact, two per joke, skips files already made | `voice/make_audio.py` |
| Saved model answers with a guard rule and a fidelity label on each | `model/ask_samples.py` → `docs/data/ask.json` |
| Demo page: Surprise me, Pick a fact (7 topics), Ask bucketdad (AI, may be wrong), About note; phone-first, dark mode, keyboard focus, reduced motion, text visible with sound off, works if audio is missing | `docs/index.html`, `docs/draw.js` |
| 1,000-draw simulation: **493 facts, 507 jokes (49.3%), no back-to-back repeats: PASS** | `eval/draw_sim.js` → `eval/draw_sim.json` |
| Attributions for Kokoro, espeak-ng, FFmpeg and the fonts | `ATTRIBUTIONS.md` |

**Tests run.** The audio script was run end to end with a stand-in voice (Kokoro's weights can't be downloaded from Claude's workspace) and produced valid MP3s. The saved-answers script was run against the Sprint 2 toy model, and the guard rule caught the "who won" question. The page was screenshotted on a 390-pixel phone screen in light and dark mode with no script errors.

## Your steps (about 30 minutes)

1. **Push** in PyCharm (Git → Push).
2. **Kaggle:** at the bottom of the notebook click **+ Code**, paste the cell below, and run it (Run current cell). About 5 to 15 minutes.
3. In the **Output** panel, find `demo_assets.zip` under `/kaggle/working`, open its menu and **Download**.
4. **Unzip it into** `C:\Users\saika\PycharmProjects\groan-up-fact-check\docs` (right-click, Extract All, pick that folder). You should get a `docs\audio` folder with 891 MP3 files and `docs\data\ask.json`. Tell Claude, and Claude checks every file and commits them.
5. **GitHub Pages:** on the repo page, Settings, Pages, Source "Deploy from a branch", Branch `main`, folder `/docs`, Save. After a minute or two the address is `https://groan-up-fact-check-09pr.onrender.com/`.
6. **Phone test:** open that address on your phone, sound on and then off. Tap Surprise me ten times; try two topics and one Ask bucketdad question.

```
# 13. Sprint 3: speak every fact and joke, save some model answers, zip them
%cd /kaggle/working/groan-up-fact-check
!git pull -q
!apt-get -qq install -y espeak-ng > /dev/null
!pip install -q "kokoro>=0.9.2" soundfile
!python voice/export_data.py
!python voice/make_audio.py
import os
ckpt = "/kaggle/working/nanoGPT/out-bucketdad-sft/ckpt.pt"
if os.path.exists(ckpt):
    !python model/ask_samples.py --nanogpt-dir /kaggle/working/nanoGPT --ckpt {ckpt}
else:
    print("No trained model in this session: skipping saved answers (the page hides that section).")
!cd docs && zip -qr /kaggle/working/demo_assets.zip audio data/ask.json; ls -la /kaggle/working/demo_assets.zip
```

## Definition of done

- [x] Audio generated for every verified fact and demo joke in at least one voice (891 files, 18 MB, all present, lengths match their text)
- [ ] Demo live at a public URL (live 14 Dec: https://groan-up-fact-check-09pr.onrender.com/, data and audio load) and tested on a phone (Sai)
- [x] Surprise me draws at random, and a 1,000-draw simulation lands between 45 and 55 percent facts (49.3%)
- [x] No keys or tokens in the repo (whole git history searched 14 Dec: none)
- [ ] Sprint 3 retrospective written

## To decide before launch

- F009 (hang up a phone) still cites Wikipedia as its second source. Allowed by our rule, but a primary source reads stronger on LinkedIn. Claude can look for a replacement in Sprint 4.
- Spot-listen to ten audio files for odd pronunciations (for example "Theseus", "musculus"). Claude can respell a word for the voice only, while the page text stays the same.

## Notes from the run

- Kaggle now runs Python 3.13 and Kokoro supports up to 3.12, so the notebook gives Kokoro its own Python 3.12 environment (uv). See cell 13 in `model/bucketdad_train.ipynb` once copied in Sprint 4.
