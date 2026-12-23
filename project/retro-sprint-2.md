# Sprint 2 retrospective (14 December 2026)

Done a week early, in one day.

## What went well
- The CPU smoke test caught pipeline bugs before any GPU time was spent.
- The evaluation did its job: it failed round 1 on the Surprise me split and showed the overfitting.
- Zero invented facts in both rounds. The "two sources, verified only" rule held all the way to the model.

## What didn't
- Round 1 instruction data used the 5,000-joke pool instead of the 430 hand-read jokes. Fixed with `--instruction-jokes` (defaults to `jokes_demo.csv`).
- Tuning saved every step, so the final model was the overfit one. Now only the best validation step is saved.
- Facts were asked about in only six ways, so new wordings were turned down. Now 20 phrasings and several names per category.
- The laptop lost its connection mid-run and the notebook page stopped updating, which looked like a failure. Training had in fact finished.
- Claude can't type into Kaggle's code cells, so cell edits needed Sai to paste.

## Changes for Sprint 3
- Keep the laptop awake during runs, and check the Output panel (`/kaggle/working`) before assuming a run failed.
- The demo's buttons pick from the verified list directly; the model is the labelled "voice" layer.
- Route health, money-advice and live-news questions to a fixed decline before the model.
- Upload checkpoints to Hugging Face in Sprint 4 (needs an `HF_TOKEN` secret).
