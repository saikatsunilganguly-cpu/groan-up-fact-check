# Groan-Up Fact Check

**Fact or fib?** Dad starts a sentence. A tiny AI finishes it. You make the call, then his
daughter Nova checks the files and shows the sources.

**[Play it](https://groan-up-fact-check-09pr.onrender.com)** (free hosting, so the first load after a quiet spell can take up to a minute).

[![A round of the game: Dad's line is stamped Fib, next to the true fact and its sources](docs/img/reveal.jpg)](https://groan-up-fact-check-09pr.onrender.com)

## What it shows

AI sounds just as sure when it is wrong. Here you can watch it happen, and see what catching it takes.

- **An AI that gets things wrong.** A 13.7-million-parameter model trained from scratch on 31 facts.
  Give it a sentence start it knows and it finishes it word for word. Give it one it doesn't and it
  puts a real fact on the wrong thing: *"The word homework comes from ... a Czech word for forced labour."*
- **An AI that is not allowed to guess.** A fact checker that answers only from a file of 43 facts, two
  sources each, or says it can't.
- **A person in between.** Every fib is reviewed as false and suitable for teens before it goes in.

Built with AI assistance; I own the decisions and review. Led by Saikat Sunil Ganguly as a delivery project: [decisions](project/decisions.md) ·
[risks](project/risks.md) · [test results](docs/eval_results_current.md) · [charter](project/charter.md)

## One loop, one cast

| Who | Job | What is behind it |
|---|---|---|
| Dad | Says the line | The tiny model's own words, underlined on screen |
| You and Leo | Call it: fact or fib | Nothing, that's you |
| Nova | Opens the file | A saved run of the fact checker, with its date |

Every line and verdict in the game is a saved real run. `tests/test_rounds.py` fails the build if a
verdict has no saved checker run, or a fib is not the model's own words. Nova also takes live questions at `/check`.

## What the runs showed (23 December 2026)

| Test | Result |
|---|---|
| Tiny model finishing the first four words of 24 facts, 4 tries each | 96 of 96 word for word |
| Tiny model asked 70 questions plainly, 5 tries each | "I don't know" 267 times out of 350 |
| Fact checker given 15 fibs | Backed none. 7 refused, 8 pulled a file that says otherwise |
| Fact checker given 15 joke questions | Refused all 15 |
| Fact checker given 24 true facts, first sentence only | Backed 22. Refused 2 whose files lacked a detail (left out of the game) |

These are small sets, run once. The saved answers are in `eval/tiny_model/` and `data/checker_runs.json`.

## How the fact checker works

1. It gives the model your question and every fact on the list. The list is short enough to send
   whole, so an unusual wording can't hide the right fact.
2. A hosted model (GLM-5.4 on [Nebius Token Factory](https://tokenfactory.nebius.com/)) picks the
   fact that answers, or refuses.
3. The reply is checked: it must cite one to three real facts, and it may not add a number.
4. The page shows the fact list's own wording, its sources and a punchline. The model's words are
   not shown on the web page.

Limits keep the bill small: a daily cap on model calls, a per-visitor rate limit and a cache of
repeat questions. They are held in memory and reset on restart.

It can still be wrong: the model can pick a fact that does not answer the question. Without a key,
practice mode falls back to word matching, which misses most rewordings.

## The tiny model

It is called **bucketdad**. No model runs in your browser: its answers are saved as they came out.
Code and notebook are in [model/](model/); the checkpoint and tokenizer are not in this repository.
`model/finish_sentences.py` makes new fibs.

## Fact checker test results

| Version | What was measured | Result |
|---|---|---|
| 20 facts | Live model, 40 questions ([details](docs/eval_results.md)) | 40/40 |
| 43 facts, up to three given to the model | Live model, 63 questions | 63/63 |
| 43 facts, up to three given to the model | 21 reworded questions: how often the right fact was among the three | 11/21 |
| 43 facts, all given to the model | Live model, 92 questions ([details](docs/eval_results_current.md)) | 90/92 |
| 43 facts, all given to the model | The 21 reworded questions within those 92 | 21/21 |

The first 63 questions mostly reused the facts' own words, so they hid a problem: shared words chose
which facts the model saw, and a question like "What's the biggest world orbiting our star?" shares
none with its fact. The model now reads the whole list.

That was not free. On the original 63 questions the score went from 63 to 61. The model missed "Which
fruit is botanically a berry, the banana or the strawberry?" and did not refuse "How fast does light
travel?", which the list does not answer. Each question also uses about five times as many prompt
tokens. All eight near misses, such as "What is the smallest planet?", were refused. These are small
test sets written by the project, each run once, so the scores are not a measure of accuracy in general.

## Run it

```bash
pip install -r requirements-dev.txt
uvicorn web:app --app-dir src          # then open http://127.0.0.1:8000
python data/scripts/build_rounds.py    # after changing facts, fibs or runs
python -m pytest -q tests              # no model calls; browser tests need: playwright install chromium
python src/evaluate.py                 # word matching only, free
```

Without a key, `/check` runs in practice mode and marks answers as unchecked. For live answers set
`NEBIUS_API_KEY` as an environment variable (see [.env.example](.env.example)). Never put a key in
a file that gets committed. `python src/evaluate.py --online` uses paid credits.

To deploy, create a Render Blueprint from this repository (`render.yaml` and `Dockerfile` are
included) and enter `NEBIUS_API_KEY` in the Render dashboard.

## What is where

```
web/demo/       the game: cartoon family, videos, voices, rounds
web/            Ask Nova page (Nova's tablet), served at /check
src/            fact checker, web server, evaluation
data/           fact lists, fibs, saved checker runs, jokes, test questions
model/  eval/   the tiny model and its tests
voice/          scripts that make the spoken clips
art/  video/    scripts and references for the pictures and clips
project/        charter, decisions, risks, sprint reviews and retrospectives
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
| Video clips and storm sound, made with Google Veo and Gemini Omni | Google's terms |
| Jokes, from shuttie/dadjokes | Apache 2.0 |
| Fonts | SIL Open Font License |

Full list in [ATTRIBUTIONS.md](ATTRIBUTIONS.md). Do not use the site or its media commercially
without replacing them.
