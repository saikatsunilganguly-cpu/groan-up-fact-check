# Instruction-tuning config: resume from the pretrained checkpoint, train on
# <|user|> ... <|dad|> ... <|end|> pairs at a learning rate 10 times lower.
# Before running, copy out-bucketdad/ckpt.pt into out-bucketdad-sft/ (the notebook does this).
# Run from the nanoGPT folder:  python train.py config/finetune_bucketdad.py

out_dir = 'out-bucketdad-sft'
init_from = 'resume'           # loads out-bucketdad-sft/ckpt.pt (the copied base model)
dataset = 'bucketdad_sft'

eval_interval = 50
eval_iters = 50
log_interval = 10
always_save_checkpoint = False # keep only the step with the lowest validation loss (run 1 overfit
                               # after ~200 steps). The notebook resets best_val_loss before tuning.

wandb_log = False
wandb_project = 'groan-up-fact-check'
wandb_run_name = 'instruction-tune'

gradient_accumulation_steps = 1
batch_size = 32
block_size = 256
dropout = 0.1

# Resuming keeps the step counter, so max_iters is base steps + tuning steps.
# Stop early when samples look good: small data overfits fast.
max_iters = 5600               # 5,000 pretraining steps + 600 tuning steps
learning_rate = 1e-4           # about 10 times lower than pretraining
decay_lr = False               # constant rate for a short tuning run

compile = False
