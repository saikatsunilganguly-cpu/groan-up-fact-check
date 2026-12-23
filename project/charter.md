# Project charter: Groan-Up Fact Check

**Sponsor and delivery lead:** Saikat (Sai) Ganguly
**Start:** Monday 14 December 2026 · **Target launch:** Sunday 10 January 2027

## Purpose

Show end-to-end delivery of a small AI project: data, model, voice, demo and documentation, run with the same discipline as a real programme.

## Audience

Recruiters, hiring managers and peers on LinkedIn and GitHub. Secondary: curious teens and parents.

## Deliverables

- Verified facts dataset (150 or more facts, two sources each)
- Hand-picked, teen-appropriate dad jokes list
- Mystery mode: a "Surprise me" button that serves a random fact or joke on every tap
- Tokenizer and trained model checkpoints
- Spoken demo page
- Public GitHub repo with README
- Hugging Face dataset and model cards
- Three LinkedIn posts and a 60 to 90 second demo video

## Out of scope

- The bucketdad app itself; this project is separate
- Any claim that model output is factual
- Medical, legal or financial advice
- User accounts or data collection

## Constraints

- Budget: $0, free tiers only
- Effort: about 1 to 2 hours a day, five days a week, for four weeks
- Teen-appropriate content only
- Every fact has two real sources, checked by a person
- No personal data; no keys or tokens in the repo

## Success criteria

- [ ] 150 or more facts, each with sources; a spot-check of 20 random facts finds no errors
- [ ] The model trains end to end and sounds like bucketdad on at least 15 of 20 test prompts
- [ ] A public demo page works on a phone
- [ ] A stranger can reproduce training from the README in under an hour on Kaggle
- [ ] Repo pinned on GitHub; at least one LinkedIn post with the demo video published
- [ ] Over 1,000 simulated Surprise me draws, the app serves 45 to 55 percent facts, and every card is labelled after the reveal
- [ ] Over 100 "Surprise me." prompts, the model produces both facts and jokes, neither below 30 percent

## Sprints

| Sprint | Dates | Focus | Minimum win |
|---|---|---|---|
| 1 | 14 to 20 Dec | Data | 30 verified facts and the repo skeleton |
| 2 | 21 to 27 Dec | Model | Tokenizer trained and a short run where the loss falls |
| 3 | 28 Dec to 3 Jan | Voice and demo | One fact and one joke spoken aloud |
| 4 | 4 to 10 Jan | Package and launch | README done and one LinkedIn post published |

## Rhythm

Plan on Mondays, build Tuesday to Thursday, review and publish on Fridays. A 10-minute review and retrospective every Sunday, saved as `project/retro-sprint-N.md`.
