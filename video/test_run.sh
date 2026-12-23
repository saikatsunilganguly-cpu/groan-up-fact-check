#!/bin/bash
# Video test for Groan-Up Fact Check (run on Kaggle, GPU T4, internet on). Each part runs even if another fails.
# Outputs in /kaggle/working/video_test: kids_listen.mp4, kids_groan.mp4, dad_face_sync.mp4, dad_scene_sync.mp4
OUT=/kaggle/working/video_test; mkdir -p $OUT
export HF_HOME=/tmp/hf PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd /tmp/repo
apt-get -qq install -y ffmpeg > /dev/null 2>&1

echo "=== 1. Kids moving (LTX-Video image-to-video)"
pip install -q -U diffusers transformers accelerate sentencepiece imageio imageio-ffmpeg
python video/ltx_clip.py ${VID_MASTER:-art/refs/master_refined.png} $OUT/kids_listen.mp4 \
  "The two children on the sofa listen to their father with curiosity: they blink, lean forward a little and glance at each other. The father stands smiling, holding his mug, and gestures slightly with his free hand." \
  || VID_DTYPE=bf16 python video/ltx_clip.py ${VID_MASTER:-art/refs/master_refined.png} $OUT/kids_listen.mp4 "The two children on the sofa listen to their father with curiosity: they blink, lean forward a little and glance at each other. The father stands smiling, holding his mug."
python -c "from PIL import Image; Image.open('art/frames/cheesy_groan.webp').convert('RGB').save('/tmp/groan.png')"
python video/ltx_clip.py /tmp/groan.png $OUT/kids_groan.mp4 \
  "The boy groans at his father's bad joke, covering his face with his hands and shaking his head; the girl rolls her eyes and slumps back on the sofa. The father grins proudly." \
  || echo "kids_groan failed"

echo "=== 2. Dad lip sync (LatentSync 1.5, own Python 3.10 environment)"
pip install -q uv
uv venv -q -p 3.10 /tmp/ls
git clone -q https://github.com/bytedance/LatentSync /tmp/LatentSync
cd /tmp/LatentSync
uv pip install -q -p /tmp/ls/bin/python -r requirements.txt huggingface_hub
/tmp/ls/bin/python -c "from huggingface_hub import snapshot_download as s; s('ByteDance/LatentSync-1.5', local_dir='checkpoints')"
# Dad's face, cropped square from the demo frame (face near x=269, y=143 at 960x640), held still for the length of the line
cd /tmp/repo
python - <<'PY'
from PIL import Image
import os
im = Image.open(os.environ.get("VID_MASTER", "art/refs/master_refined.png")).convert("RGB").resize((960, 640))
im.crop((139, 33, 399, 293)).resize((512, 512), Image.LANCZOS).save("/tmp/dad_face.png")
PY
LEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 web/demo/audio/F003_q.mp3)
ffmpeg -loglevel error -y -loop 1 -i /tmp/dad_face.png -t $LEN -r 25 -pix_fmt yuv420p /tmp/dad_face.mp4
cd /tmp/LatentSync
/tmp/ls/bin/python -m scripts.inference --unet_config_path configs/unet/stage2.yaml \
  --inference_ckpt_path checkpoints/latentsync_unet.pt --inference_steps 20 --guidance_scale 1.5 \
  --video_path /tmp/dad_face.mp4 --audio_path /tmp/repo/web/demo/audio/F003_q.mp3 --video_out_path $OUT/dad_face_sync.mp4 \
  || echo "LatentSync failed"
# Put the talking face back into the whole scene, to judge it in place
if [ -f $OUT/dad_face_sync.mp4 ]; then
  cd /tmp/repo
  python -c "from PIL import Image; Image.open(__import__('os').environ.get('VID_MASTER','art/refs/master_refined.png')).convert('RGB').resize((960,640)).save('/tmp/scene.png')"
  ffmpeg -loglevel error -y -loop 1 -i /tmp/scene.png -i $OUT/dad_face_sync.mp4 \
    -filter_complex "[1:v]scale=260:260[f];[0:v][f]overlay=139:33:shortest=1" -map 1:a? -c:v libx264 -pix_fmt yuv420p -c:a aac $OUT/dad_scene_sync.mp4
fi
ls -la $OUT
