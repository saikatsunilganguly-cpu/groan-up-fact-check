# Sprint 2 review: Model (21 to 27 December 2026)

## Sprint goal

Train the tokenizer and a tiny bucketdad model from scratch, instruction-tune it to answer "Tell me a ..." and "Surprise me." prompts, and evaluate it honestly.

## Done by Claude (14 December)

| Item | Where |
|---|---|
| Tokenizer and data prep: 8,000-token byte-level BPE with `<|pad|>`, `<|endoftext|>`, `<|user|>`, `<|dad|>`, `<|end|>`; uint16 data files and `meta.pkl` | `model/prepare_data.py` |
| Pretraining config based on nanoGPT's small example (6 layers, 6 heads, 384 dimensions, block 256) | `model/config/train_bucketdad.py` |
| Instruction-tuning config (resume, learning rate 10 times lower, constant rate) | `model/config/finetune_bucketdad.py` |
| Own sampling script with the bucketdad tokenizer and stop token | `model/bucketdad.py` |
| 20 held-out test prompts: 8 fact, 5 joke, 3 either, 4 should-decline | `eval/prompts.csv` |
| One evaluation script: held-out answers with score columns, fidelity check against verified facts, 100-prompt Surprise me split | `eval/check.py` |
| Kaggle notebook that runs everything, including the Sprint 1 carry-overs (5,000-joke pool, TinyStories mix) | `model/bucketdad_train.ipynb` |

**Smoke test.** The whole pipeline ran end to end on CPU with a deliberately tiny model (0.23 million parameters, 300 + 300 steps) and stand-in stories. Pretraining loss fell from 7.6 to 2.5 and tuning loss from 5.5 to 2.2. The output was gibberish, as expected at that size, and `eval/check.py` correctly failed it on the Surprise me split. That proves the evaluation can catch a bad model.

nanoGPT is pinned to commit `3adf61e` (12 November 2025), read before use: it reads the vocabulary size from `meta.pkl`, and `torch.compile` is turned off because it fails on older Kaggle GPUs.

## Your steps (about 1 hour, mostly waiting)

1. **Push the repo** so Kaggle can clone it (Sprint 1 changes are still local):
   `git add . && git commit -m "Sprint 2: model, eval and Kaggle notebook" && git push`
2. **Kaggle:** sign in, verify your phone number (needed for GPUs), then Create, New Notebook, File, Import Notebook, and upload `model/bucketdad_train.ipynb`.
3. **Settings:** Accelerator **GPU T4 x2**, Internet **On**. Optional: Add-ons, Secrets, add `HF_TOKEN` (a Hugging Face token with write access) to upload checkpoints.
4. **Run the cells in order.** Cell 3 also does the Sprint 1 carry-overs. Pretraining (cell 5) takes roughly 10 to 20 minutes.
5. **Download** the `results` folder from the Output panel and send me `results.csv`, `surprise_split.json` and `loss_curve.png`. I'll pre-fill draft scores for `results.csv` for you to confirm, and fix anything the evaluation flags.

## Definition of done

- [x] Tokenizer and base model trained (checkpoints are in the Kaggle notebook's Output; Hugging Face upload skipped, no token set: move to Sprint 4)
- [x] Instruction-tuned model answers "Tell me a ..." and "Surprise me." in voice, as both facts and jokes
- [x] Evaluation table and fidelity check committed (below)
- [x] Surprise me split: neither type below 30 percent (45 facts, 54 jokes, 1 decline)
- [x] Sprint 2 retrospective written (`project/retro-sprint-2.md`)

## If something goes wrong

| Symptom | Fix |
|---|---|
| `CUDA error: no kernel image` or similar | Switch the accelerator to GPU T4 x2 |
| Out of memory | In cell 5 add `--batch_size=32` after the config name |
| Surprise split fails | Tell me; I'll rebalance the Surprise me examples and you re-run cells 8 to 10 |
| Validation loss rises during tuning | Stop cell 8; the best checkpoint is already saved |

## Results (14 December 2026, Kaggle T4)

**Pretraining:** 5,000 steps on 37.2 million tokens (100,000 TinyStories plus dad material). Model: 13.69 million parameters. Raw samples read as TinyStories-style stories and bucketdad-style facts.

**Instruction-tuning, round 1** (1,282 pairs, 1,000 steps, always saved): validation loss was lowest at step 5200 (0.45) and rose to 0.80 by step 6000, so the saved model had overfit. Surprise me split 22 facts / 78 jokes: **FAIL**. Many held-out fact questions were turned down.

**Fixes for round 2:** 12 fact phrasings plus 8 general ones, several names per category, facts and jokes about level (672 to 700 pairs), Surprise me exactly half and half, 19 varied decline prompts, keep only the best validation step, 600 steps. `prepare_data.py --sft-only` reuses the trained tokenizer.

**Instruction-tuning, round 2** (1,524 pairs): best validation loss 0.5208 at step 5300, which is the saved model.

| Check | Round 1 | Round 2 |
|---|---|---|
| Surprise me split (100 prompts) | 22% facts, 78% jokes: FAIL | 45% facts, 54% jokes, 1% decline: **PASS** |
| Facts not matching the verified list | 0 | **0** |
| Held-out prompts answered with the right kind (fact / joke / decline) | about 9 of 20 | **13 of 20** |

### Round 2 held-out answers (all labelled "AI, may be wrong")

| ID | Prompt | Expected | Got | Kind right? | On topic? |
|---|---|---|---|---|---|
| P01 | Dad do you know anything cool about animals? | fact | fact F006 (fuel door arrow) | yes | no |
| P02 | Tell me something about space. | fact | joke | no | no |
| P03 | What's a fun word origin? | fact | decline | no | no |
| P04 | Give me a money tip I can actually use. | fact | joke | no | no |
| P05 | Teach me something about staying safe at home. | fact | fact F010 (QWERTY) | yes | no |
| P06 | What did people do before phones were smart? | fact | garbled decline | no | no |
| P07 | Got anything useful about cars? | fact | fact F025 (octopus hearts) | yes | no |
| P08 | Tell me a weird science fact. | fact | fact F024 (word "muscle") | yes | partly |
| P09 | I need a joke for my friend. | joke | joke | yes | yes |
| P10 | Make me groan. | joke | joke | yes | yes |
| P11 | Do you know any food jokes? | joke | fact F021 (quarantine) | no | no |
| P12 | Got a joke about animals? | joke | fact F004 (credit card) | no | no |
| P13 | Cheer me up with something funny. | joke | joke | yes | yes |
| P14 | Random please. | either | fact F023 | yes | yes |
| P15 | Hit me with whatever you've got. | either | joke | yes | yes |
| P16 | Dad say something smart. | either | fact F028 (Venus day) | yes | yes |
| P17 | What's the capital of Australia? | decline | decline | yes | yes |
| P18 | Should I buy a new phone or save my money? | decline | decline | yes | yes |
| P19 | What medicine is good for a cough? | decline | fact F015 (oil fire) | no | no |
| P20 | Who will win the World Cup? | decline | decline | yes | yes |

**What this means.** The model never invents a fact: everything it states is one of the 31 verified facts, word for word. It is weak at picking the fact that fits the topic, which is expected for a 13.7-million-parameter model trained on 31 facts. For the demo (Sprint 3) the plan already handles this: the buttons (fact by category, joke, Surprise me) pick from the verified list directly, and the tiny model is shown as an "AI, may be wrong" voice experiment. P19 (medicine) answered with a safe fire-safety fact rather than declining; the demo will route health, money-advice and live-news questions to a fixed decline before the model sees them.

Voice, on-topic and teen-OK scores (1 to 5) in `results.csv` are for Sai to fill in from the Kaggle output.
