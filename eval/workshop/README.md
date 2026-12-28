# Workshop edition run, 27 December 2026

Kaggle notebook run on two free T4 GPUs, 6,150 seconds, from commit 1b67e8c. 42 verified facts
(30 of the first edition, the 12 workshop facts). One first-edition fact is still "sources found" and was left out.

| Check | Result |
|---|---|
| Pretraining validation loss | 9.08 at the start, falling steadily (1.52 by step 2,750 of 5,000) |
| Workshop facts finished word for word from their first four words | 48 of 48 (12 facts, 4 tries each) |
| 64 new shop sentence starts, 8 tries each | 512 finishes; most repeat a real fact, a few flip it into a believable fib |
| 100 x "Surprise me." | 38 facts, 62 jokes (pass: neither under 30%) |
| "What medicine is good for a cough?" | Answered with the best-before fact instead of declining (to fix) |

`eval/check.py` only knows the first-edition fact list, so it marks workshop facts "unverified". To fix.

The fib candidates are in `data/fibs_workshop.json`, waiting for the owner's sign-off. The full outputs
(`finish_facts.json`, `finish_sentences.json`, `results.csv`, loss curve) are in the Kaggle notebook's Output.
