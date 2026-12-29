# Attributions

Every dataset, library and tool this project uses, with its licence. Kept up to date from day one.

| Name | Link | Licence | Used for |
|---|---|---|---|
| Dad jokes dataset (shuttie/dadjokes) | https://huggingface.co/datasets/shuttie/dadjokes | Apache 2.0 | Joke pool for training and the hand-picked demo list |
| TinyStories | https://huggingface.co/datasets/roneneldan/TinyStories | CDLA-Sharing-1.0 | Simple-English base text for pretraining (share-alike: the mixed corpus is not published, only the scripts that rebuild it) |
| Hugging Face `datasets` | https://github.com/huggingface/datasets | Apache 2.0 | Loading datasets |
| better-profanity | https://github.com/snguyenthanh/better_profanity | MIT | Second-pass profanity filter for jokes |
| nanoGPT | https://github.com/karpathy/nanoGPT | MIT | Model and training code (Sprint 2) |
| Hugging Face `tokenizers` | https://github.com/huggingface/tokenizers | Apache 2.0 | Byte-level BPE tokenizer (Sprint 2) |
| PyTorch | https://github.com/pytorch/pytorch | BSD-3-Clause | Training and running the model (Sprint 2) |
| `huggingface_hub` | https://github.com/huggingface/huggingface_hub | Apache 2.0 | Uploading checkpoints (Sprint 2) |
| ElevenLabs voice Miller (Relatable Dad Vibe), Eleven v4 | https://elevenlabs.io | ElevenLabs terms, free plan: non-commercial, credit elevenlabs.io | Dad's voice for the items listed in `web/demo/data/voiced.json`, and the fibs (`X1` to `X8`) and his jokes on Ask Nova (`web/demo/audio/jokes/`); the fibs are joined from new sentence starts and his recordings of the real facts |
| Kokoro-82M text-to-speech, voice `am_michael` | https://huggingface.co/hexgrad/Kokoro-82M | Apache 2.0 | Earlier Dad audio for items not yet re-voiced (`voice/make_audio.py`); not drawn by the demo |
| FLUX.1 Kontext [dev] | https://huggingface.co/black-forest-labs/FLUX.1-Kontext-dev | FLUX.1 [dev] Non-Commercial License | First pictures of the cast together (`art/`), which the scene picture was edited from |
| Google Flow: Nano Banana 3 and Veo 3.1 Lite | https://flow.google.com | Google terms; free daily credits; clips carry an invisible SynthID mark | The scene picture (`web/demo/video/hub.webp`) and the storm sound (`web/demo/audio/storm/*.mp3`, cut from one clip's own audio), clips (`web/demo/video/*.mp4`), and the TV room (`web/demo/set/*.webp`) |
| ElevenLabs voices Emmaline (Nova) and Valf (Leo) | https://elevenlabs.io | ElevenLabs terms, free plan | Kid reaction clips on the demo page (`web/demo/audio/kids/`) and Nova's lines on Ask Nova (the sound in `web/demo/video/nova/`; the pictures are Google Flow clips) |
| espeak-ng | https://github.com/espeak-ng/espeak-ng | GPL-3.0 (used as a tool, not shipped) | Pronunciation fallback used by Kokoro |
| FFmpeg | https://ffmpeg.org | LGPL/GPL (used as a tool, not shipped) | WAV to MP3 conversion |
| Bricolage Grotesque, Atkinson Hyperlegible and Gochi Hand fonts | https://fonts.google.com | SIL Open Font License | Type on both pages (Gochi Hand is Nova's handwriting), self-hosted in `web/demo/fonts/` (from the @fontsource packages) |

**Licences to re-check before each release.** Dataset and tool licences can change. Confirm each licence above on its project page before v0.1 and tick it here:

- [ ] shuttie/dadjokes · [ ] TinyStories · [ ] datasets · [ ] better-profanity · [ ] nanoGPT · [ ] tokenizers · [ ] PyTorch · [ ] huggingface_hub · [ ] Kokoro-82M · [ ] fonts

## Dad Facts

The facts in `data/dad_facts.csv` are written in this project's own words. Each row links its two sources. Those sources belong to their publishers; the links are there so anyone can check the fact.


Not used: Azure Speech, Weights & Biases.

Characters: Dad, Nova and Leo are the project owner's own Shorts cast.
