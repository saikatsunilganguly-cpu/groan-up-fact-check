# Groan-Up Fact Check

A cartoon dad tells his kids things. Some are real facts and some are dad jokes, and nobody knows
which until he says it. Behind him is a fact checker that only answers from a list of checked facts.

**[Try it](https://groan-up-fact-check-09pr.onrender.com)** (free hosting, so the first load after a quiet spell can take up to a minute).

## What you can do

| Page | What it is |
|---|---|
| `/` | Dad, Nova and Leo. Tap **Surprise me** for a fact or a joke with video and voices, pick a fact by topic, or read saved answers from the tiny model. |
| `/check` | **Check it yourself.** Type a question and the Case File inspector answers from the fact list, or says it cannot. |

## Where the facts come from

The checker has 43 facts. Each has two sources on different websites, and both links are shown.
[docs/source_check.md](docs/source_check.md) lists every one, what was left out, and which sources
could not be read. The front page draws only facts that have a recorded voice, which is 24 of them today. Dad uses the
longer wording in `data/dad_facts.csv`.

## How the fact checker works

1. It finds up to three facts that share words with your question. If none do, it says no without
   calling a model.
2. A hosted model (GLM-5.4 on [Nebius Token Factory](https://tokenfactory.nebius.com/)) picks the
   fact that answers, or refuses.
3. The reply is checked: it must cite one of those facts, and it may not add a number.
4. The page shows the fact list's own wording, its sources and a punchline. The model's words are
   not shown on the web page.

Limits keep the bill small: a daily cap on model calls, a per-visitor rate limit and a cache of
repeat questions. They are held in memory and reset on restart.

It can still be wrong. The model can pick a fact that does not answer the question, and word
matching misses rewordings.

## The tiny model

Separate from the checker, there is a 13.7-million-parameter language model called **bucketdad**,
trained from scratch to talk like a dad. It can only repeat things, so the site shows answers it
gave earlier, saved as they came out, each labelled as matching a fact on file or not. No model
runs when you click them. Code and notebook are in [model/](model/); the checkpoint and tokenizer
files are not in this repository. `eval/draw_sim.json` records 505 facts and 495 jokes over 1,000
draws, while `project/sprint-3-review.md` says 493 and 507. Both are left as written.

## Test results

| Version | What was measured | Result |
|---|---|---|
| 20 facts | Live model, 40 questions ([details](docs/eval_results.md)) | 40/40 |
| 43 facts | Live model, 63 questions ([details](docs/eval_results_current.md)) | 63/63 |
| 43 facts | Word matching only, same questions | 56/63 |

Word matching misses 7 questions on its own, all ones the facts cannot answer: it finds a related
fact, and the model then refuses. These are small test sets written by the project, run once, so a
full score is not a measure of accuracy in general.

## Run it

```bash
pip install -r requirements-dev.txt
uvicorn web:app --app-dir src          # then open http://127.0.0.1:8000
python -m pytest -q tests              # no model calls; browser tests need: playwright install chromium
python src/evaluate.py                 # word matching only, free
```

Without a key, `/check` runs in practice mode and marks answers as unchecked. For live answers set
`NEBIUS_API_KEY` as an environment variable (see [.env.example](.env.example)). Never put a key in
a file that gets committed. `python src/evaluate.py --online --max-requests 70` uses paid credits.

To deploy, create a Render Blueprint from this repository (`render.yaml` and `Dockerfile` are
included) and enter `NEBIUS_API_KEY` in the Render dashboard.

## What is where

```
web/demo/       front page: cartoon family, videos, voices, fonts
web/            Case File page, served at /check
src/            fact checker, web server, evaluation
data/           fact lists, jokes, test questions
model/  eval/   the tiny model and its tests
voice/          scripts that make the spoken clips
art/  video/    scripts and references for the pictures and clips
project/        charter, risks, sprint reviews and retrospectives
docs/           source check, test results, notes
tests/          automated tests
```

The `project/` notes and `docs/demo_page.md` were written before the two repositories were merged,
so some folder names in them are the old ones.

## Licences

The **code** is MIT: see [LICENSE](LICENSE). That licence does **not** cover everything here.

| What | Terms |
|---|---|
| Voices (`web/demo/audio/`), made with ElevenLabs (elevenlabs.io) on the free plan | Non-commercial use only, with credit |
| Pictures made with FLUX.1 Kontext [dev] (`art/`, and the scene edited from them) | FLUX.1 [dev] Non-Commercial License |
| Video clips, made with Google Veo | Google's terms |
| Jokes, from shuttie/dadjokes | Apache 2.0 |
| Fonts | SIL Open Font License |

Full list in [ATTRIBUTIONS.md](ATTRIBUTIONS.md). Do not use the site or its media commercially
without replacing them.
