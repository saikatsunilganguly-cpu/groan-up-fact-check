# Pretraining config for the tiny bucketdad model.
# Starts from nanoGPT's config/train_shakespeare_char.py baseline (6 layers, 6 heads,
# 384 dimensions, block size 256) with our own data folder and vocabulary.
# Run from the nanoGPT folder:  python train.py config/train_bucketdad.py

out_dir = 'out-bucketdad'
dataset = 'bucketdad'            # reads data/bucketdad/{train,val}.bin and meta.pkl (vocab 8,000)

eval_interval = 250            # check the loss and save a checkpoint every 250 steps
eval_iters = 100
log_interval = 25
always_save_checkpoint = False # only keep the best checkpoint by validation loss

wandb_log = False              # set True (and add your W&B key as a Kaggle secret) for charts
wandb_project = 'groan-up-fact-check'
wandb_run_name = 'pretrain'

gradient_accumulation_steps = 1
batch_size = 64
block_size = 256

n_layer = 6
n_head = 6
n_embd = 384
dropout = 0.2

learning_rate = 1e-3
max_iters = 5000
lr_decay_iters = 5000
min_lr = 1e-4
beta2 = 0.99
warmup_iters = 100

compile = False                # torch.compile fails on older Kaggle GPUs; small model, small cost
