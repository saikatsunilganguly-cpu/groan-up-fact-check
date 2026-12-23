"""Train the bucketdad tokenizer and turn the training text into nanoGPT data files.

    python model/prepare_data.py --nanogpt-dir ../nanoGPT

Reads   data/build/corpus.txt and data/build/instructions.txt (from build_corpus.py)
Writes  model/bucketdad_tok.json                     the tokenizer (8,000-token byte-level BPE)
        <nanogpt>/data/bucketdad/{train,val}.bin       pretraining tokens, uint16
        <nanogpt>/data/bucketdad_sft/{train,val}.bin   instruction-tuning tokens, uint16
        meta.pkl in both folders                     tells nanoGPT the vocabulary size

The special tokens are fixed now because the vocabulary can't change later
without retraining the model from scratch.
"""

import argparse
import pickle
import random
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

ROOT = Path(__file__).resolve().parents[1]
SPECIAL = ["<|pad|>", "<|endoftext|>", "<|user|>", "<|dad|>", "<|end|>"]
EOT = "<|endoftext|>"


def train_tokenizer(corpus_path, vocab_size, out_path):
    tok = Tokenizer(models.BPE())
    tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tok.decoder = decoders.ByteLevel()
    trainer = trainers.BpeTrainer(
        vocab_size=vocab_size,
        special_tokens=SPECIAL,
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
        show_progress=False,
    )
    tok.train([str(corpus_path)], trainer)
    tok.save(str(out_path))
    return tok


def encode_docs(tok, docs, batch=2000):
    ids = []
    for i in range(0, len(docs), batch):
        for enc in tok.encode_batch(docs[i:i + batch]):
            ids.extend(enc.ids)
    return ids


def write_split(name, ids_train, ids_val, vocab_size, nanogpt_dir):
    out = Path(nanogpt_dir) / "data" / name
    out.mkdir(parents=True, exist_ok=True)
    np.array(ids_train, dtype=np.uint16).tofile(out / "train.bin")
    np.array(ids_val, dtype=np.uint16).tofile(out / "val.bin")
    with open(out / "meta.pkl", "wb") as f:
        pickle.dump({"vocab_size": vocab_size}, f)
    print(f"{name}: {len(ids_train):,} train tokens, {len(ids_val):,} val tokens -> {out}")


def split_docs(docs, val_share, rng):
    docs = list(docs)
    rng.shuffle(docs)
    n_val = max(1, int(len(docs) * val_share))
    return docs[n_val:], docs[:n_val]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nanogpt-dir", required=True)
    ap.add_argument("--corpus", default=str(ROOT / "data/build/corpus.txt"))
    ap.add_argument("--instructions", default=str(ROOT / "data/build/instructions.txt"))
    ap.add_argument("--vocab-size", type=int, default=8000)
    ap.add_argument("--val-share", type=float, default=0.01)
    ap.add_argument("--sft-val-share", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=1337)
    ap.add_argument("--sft-only", action="store_true",
                    help="reuse the saved tokenizer and rebuild only the instruction data "
                         "(use after pretraining: a new tokenizer would break the trained model)")
    args = ap.parse_args()
    assert args.vocab_size < 65536, "uint16 needs a vocabulary under 65,536"
    rng = random.Random(args.seed)

    tok_path = ROOT / "model" / "bucketdad_tok.json"
    if args.sft_only:
        tok = Tokenizer.from_file(str(tok_path))
    else:
        tok = train_tokenizer(args.corpus, args.vocab_size, tok_path)
    vocab = tok.get_vocab_size()
    print(f"tokenizer: {vocab} tokens -> {tok_path}")
    for s in SPECIAL:
        assert tok.token_to_id(s) is not None, f"missing special token {s}"

    # Pretraining text: documents separated by <|endoftext|>.
    if not args.sft_only:
        text = Path(args.corpus).read_text(encoding="utf-8")
        docs = [d.strip() + EOT for d in text.split(EOT) if d.strip()]
        train, val = split_docs(docs, args.val_share, rng)
        write_split("bucketdad", encode_docs(tok, train), encode_docs(tok, val), vocab, args.nanogpt_dir)

    # Instruction pairs end with <|end|>; jokes span lines, so split on the token.
    text = Path(args.instructions).read_text(encoding="utf-8")
    pairs = [p.strip() + " <|end|>\n" for p in text.split("<|end|>") if p.strip()]
    train, val = split_docs(pairs, args.sft_val_share, rng)
    write_split("bucketdad_sft", encode_docs(tok, train), encode_docs(tok, val), vocab, args.nanogpt_dir)


if __name__ == "__main__":
    main()
