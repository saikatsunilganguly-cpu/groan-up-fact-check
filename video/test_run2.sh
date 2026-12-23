#!/bin/bash
# Video test, round 2 (Kaggle, GPU T4, internet on): fixed group picture -> groan + amazed frames ->
# 2.5 s reaction clips, and Dad's lip sync on one line. Each part runs even if another fails.
OUT=/kaggle/working/video_test2; mkdir -p $OUT /kaggle/working/frames
export HF_HOME=/tmp/hf PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd /tmp/repo
apt-get -qq install -y ffmpeg > /dev/null 2>&1
pip install -q -U diffusers transformers accelerate sentencepiece protobuf "gguf>=0.10.0" imageio imageio-ffmpeg

echo "=== 1. Fixed group picture (same seed as the one approved) and two reaction frames"
python art/make_poses.py --step clean --seed 7 && cp /kaggle/working/art_out/clean_s7.png /kaggle/working/frames/master.png
ART_OUT=/kaggle/working/frames python art/make_poses.py --step scenes --only cheesy_groan,proud_amazed
rm -rf /tmp/hf/hub/models--QuantStack* /tmp/hf/hub/models--unsloth*

echo "=== 2. Short reaction clips (61 frames, about 2.5 s)"
export VID_FRAMES=61
python video/ltx_clip.py /kaggle/working/frames/cheesy_groan.png $OUT/groan.mp4 \
  "The boy groans at his father's bad joke and puts his hands on his head; the girl covers her face with both hands. The father grins proudly." || echo "groan failed"
python video/ltx_clip.py /kaggle/working/frames/proud_amazed.png $OUT/amazed.mp4 \
  "Both children gasp in amazement with wide eyes; the girl presses her hands to her cheeks and the boy leans forward, impressed. The father smiles proudly." || echo "amazed failed"
rm -rf /tmp/hf/hub/models--Lightricks*

echo "=== 3. Dad lip sync (LatentSync 1.5 in its own Python 3.10 environment)"
pip install -q uv
uv venv -q -p 3.10 /tmp/ls
git clone -q https://github.com/bytedance/LatentSync /tmp/LatentSync
cd /tmp/LatentSync
sed -i -E 's/^(mediapipe)==.*/\1/' requirements.txt
uv pip install -q -p /tmp/ls/bin/python --index-strategy unsafe-best-match -r requirements.txt huggingface_hub omegaconf
/tmp/ls/bin/python -c "from huggingface_hub import snapshot_download as s; s('ByteDance/LatentSync-1.5', local_dir='checkpoints')"
cd /tmp/repo
python - <<'PY'
from PIL import Image
im = Image.open("/kaggle/working/frames/master.png").convert("RGB").resize((960, 640))
im.crop((139, 33, 399, 293)).resize((512, 512), Image.LANCZOS).save("/tmp/dad_face.png")
im.save("/tmp/scene.png")
PY
LEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 web/demo/audio/F003_q.mp3)
ffmpeg -loglevel error -y -loop 1 -i /tmp/dad_face.png -t $LEN -r 25 -pix_fmt yuv420p /tmp/dad_face.mp4
cd /tmp/LatentSync
/tmp/ls/bin/python -m scripts.inference --unet_config_path configs/unet/stage2.yaml \
  --inference_ckpt_path checkpoints/latentsync_unet.pt --inference_steps 20 --guidance_scale 1.5 \
  --video_path /tmp/dad_face.mp4 --audio_path /tmp/repo/web/demo/audio/F003_q.mp3 --video_out_path $OUT/dad_face_sync.mp4 \
  || echo "LatentSync failed"
if [ -f $OUT/dad_face_sync.mp4 ]; then
  ffmpeg -loglevel error -y -loop 1 -i /tmp/scene.png -i $OUT/dad_face_sync.mp4 \
    -filter_complex "[1:v]scale=260:260[f];[0:v][f]overlay=139:33:shortest=1" -map 1:a? -c:v libx264 -pix_fmt yuv420p -c:a aac $OUT/dad_scene_sync.mp4
fi
cp /kaggle/working/frames/*.png $OUT/
ls -la $OUT
