# model/

| File | What it does |
|---|---|
| `bucketdad_train.ipynb` | The Kaggle notebook: runs all of Sprint 2 top to bottom. Start here. |
| `prepare_data.py` | Trains the 8,000-token tokenizer and writes nanoGPT's `train.bin`, `val.bin` and `meta.pkl`. |
| `config/train_bucketdad.py` | Pretraining: 6 layers, 6 heads, 384 dimensions, block size 256, 5,000 steps. |
| `config/finetune_bucketdad.py` | Instruction-tuning: resumes from the base model, learning rate 10 times lower, up to 1,000 steps. |
| `bucketdad.py` | Loads a checkpoint and asks it things (replaces nanoGPT's `sample.py`, which assumes the GPT-2 tokenizer). |

Checkpoints go to Hugging Face, not Git. The tokenizer file is created on Kaggle and downloaded with the results.
