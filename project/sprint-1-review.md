# Sprint 1 review: Data (14 to 20 December 2026)

## Sprint goal

Repo skeleton, at least 30 verified facts (target 60), a cleaned joke pool with a hand-picked demo list, working `dadify` templates, and generated training text.

## Done by Claude

| Item | Where |
|---|---|
| Repo skeleton, MIT licence, `.gitignore` that blocks secrets | repo root |
| Charter and risk register | `project/charter.md`, `project/risks.md` |
| `ATTRIBUTIONS.md` started | repo root |
| Seven categories: five from the plan plus two fun ones (animal oddities, science and space) | `data/README.md` |
| 31 facts, each with two sources on different sites, status `sources_found` | `data/dad_facts.csv` |
| Fact checker (length, no questions, two independent sources, dates) | `data/scripts/validate_facts.py` |
| bucketdad voice lists: 12 openers, 10 closers, 8 nicknames, joke lead-ins, 5 "I don't know" lines | `data/scripts/voice.py` |
| `dadify` script; jokes keep setup and punchline on separate lines | `data/scripts/dadify.py` |
| Joke cleaner: length, blocklist, better-profanity, Reddit clutter, duplicates; writes review and candidate files | `data/scripts/clean_jokes.py`, `data/blocklist.txt` |
| Corpus and instruction builder: 60/40 stories to dad material, Fact / Joke / Surprise me prompts (Surprise me is a 50/50 coin flip), about 10 percent declines, verified facts only by default | `data/scripts/build_corpus.py` |

All scripts were run end to end on stand-in data. The validator passes on the 31 facts.

## Closing work (done 14 December, Claude)

| Item | Result |
|---|---|
| Source check | All 62 links opened and read. 6 replaced, 3 facts reworded, all 31 marked `verified` (2026-12-14). |
| Joke pool | Dataset pulled via browser (52,000 jokes); first-pass filter kept 35,678. Blocklist v2 adds 49 words. |
| Demo jokes | About 800 read; 430 picked and lightly edited into `data/jokes_demo.csv`. |
| Training text | `instructions.txt` built: 1,282 pairs, Surprise me split 52/48. |
| Retrospective | `project/retro-sprint-1.md` |

**Who checked the facts.** Claude opened and read each source on 14 December and marked a fact verified only when both sources supported it as worded. The launch criterion still needs a person: re-check these 20 facts before launch and note any problem in this file:
F001, F002, F003, F004, F005, F006, F009, F011, F014, F015, F017, F019, F020, F021, F022, F024, F025, F026, F029, F031.

**Still needs Kaggle (moved to the start of Sprint 2):** the 5,000-joke training pool (`clean_jokes.py`) and the TinyStories mix in `corpus.txt` (`build_corpus.py`). Hugging Face can't be reached from the build environment.

## Definition of done

- [x] Repo skeleton, charter and `ATTRIBUTIONS.md` committed
- [x] At least 30 verified facts, each with two sources (31)
- [x] Working `dadify` script
- [x] Hand-picked demo joke list (430)
- [x] Instruction file generated (1,282 pairs)
- [x] Sprint 1 retrospective written
- [ ] Cleaned 5,000-joke training pool (moved to Sprint 2, needs Kaggle)
- [ ] `corpus.txt` with TinyStories (moved to Sprint 2, needs Kaggle)
- [x] Human spot-check of 20 facts (done by Sai, 14 Dec 2026: no errors)

## Decisions made this sprint

- **Global facts.** Facts are worded to be true across countries. Where a rule comes from one country's agency (such as tire labels), the fact describes what is common practice rather than naming a law.
- **Two fun categories added:** animal oddities and science and space.
- **Verified facts only in training.** The model never learns a fact whose sources haven't been checked.
- **Generated data stays out of Git.** TinyStories is share-alike, so the scripts are published and the mixed corpus is not.
- **Strict joke filter.** It drops some innocent jokes; with about 52,000 to choose from, that costs nothing.

## Carried into Sprint 2

- Grow the facts list toward 60 (Sprint 1 target) and 150 (launch).
- Load `instructions.txt` by splitting on `<|end|>`, because joke answers span two lines.
