# Sprint 1 retrospective: Data

**Sprint:** 14 to 20 December 2026 · **Written:** 14 December 2026 (sprint goal met early) · **Format:** what shipped, what went well, what didn't, what changes

## What shipped

| Item | Result |
|---|---|
| Repo, charter, risk register, attributions, MIT licence | Live at github.com/saikatsunilganguly-cpu/groan-up-fact-check |
| Verified facts | **31** across 7 categories (target 30, stretch 60) |
| Sources checked | **62** links opened and read against the fact as worded |
| Demo jokes | **430** hand-picked from about 800 read (target 300 to 500) |
| Instruction data | **1,282** pairs: 124 fact, 430 joke, 600 "Surprise me", 128 polite refusals |
| "Surprise me" split | 311 facts / 289 jokes (**52 / 48**), inside the 45 to 55 band |

## What went well

- **The two-source rule earned its keep.** Checking every link changed 9 of 31 facts:
  - Two Investor.gov glossary pages turned out to be empty shells. Both were replaced with an FDIC page and a university page.
  - Three pages didn't support the claim as written: a city fire page showed only navigation, and a UK food page redirected to an overview. The lightning fact cited two NOAA sites, which aren't independent. All three were replaced.
  - Three facts were reworded to match their sources. "Robot" now says the play was *written* in 1920 (it premiered in 1921). "Muscle" no longer credits the Romans alone. The carbon monoxide fact no longer says an alarm is the *only* way to know.
- **Pipeline-first paid off.** The scripts were tested on stand-in data before any real data arrived, so the real run worked first time.
- **Verified-only training.** The build script refuses to run until facts are marked verified, so an unchecked fact can't leak into the model.

## What didn't go well

- **The first joke blocklist was too thin.** In the first 400 jokes read, about 1 in 10 was crude, toilet humour, a drug reference or a stereotype the list missed. 49 words were added. The lesson: a word list catches words, not intent. Reading every demo joke stays non-negotiable.
- **The dataset is Reddit-shaped.** Setups have no question marks, and some jokes cram setup and answer into one line. Demo jokes needed a light edit for punctuation, spelling and readability aloud.
- **Hugging Face isn't reachable from the build environment.** The dataset was pulled through a browser instead. The full 5,000-joke training pool and the TinyStories mix still need Kaggle.

## Risks that actually happened

| Risk | What happened | Response |
|---|---|---|
| R2 Wrong or weak source | 6 sources failed the check | Replaced; validator now blocks same-site pairs |
| R5 Crude jokes | Got past blocklist v1 | Blocklist v2; every demo joke read by hand |
| R9 Busy week | Exam on 18 Dec, job search | Sprint closed early, on day 1 |

## What changes for Sprint 2

1. **Kaggle setup cell first:** run `clean_jokes.py` (5,000-joke pool) and `build_corpus.py` (TinyStories mix) before training.
2. **Instruction-tune on hand-read jokes only.** The 430 demo jokes feed instruction data; the 5,000 filtered pool goes only into pretraining text.
3. **Grow facts toward 60** in batches of ten, in parallel with model work, aiming for 150 by launch.
4. **Human spot-check outstanding:** the launch criterion needs a person to re-check 20 random facts (see the review page for the list).

## One line for LinkedIn

> Every fact needed two sources. Checking them changed 9 of my first 31 facts: dead pages, sources that didn't actually say it, and two "independent" sources from the same agency.
