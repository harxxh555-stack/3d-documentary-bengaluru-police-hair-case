#!/bin/bash
# V2 assembly: native 720x1280 Cycles frames -> 1080x1920 composite (captions/graphics) -> mux with the existing v1 mix (same timeline).
set -e
cd /home/user/project/v2/scripts
python3 compose_v2.py out=/home/user/project/renders_v2/final_video_noaudio.mp4
mkdir -p /home/user/project/output
ffmpeg -loglevel error -y -i /home/user/project/renders_v2/final_video_noaudio.mp4 -i /home/user/project/audio/mix_final.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart /home/user/project/output/3dhub_Bengaluru_Police_Hair_Case_V2.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels -show_entries format=duration /home/user/project/output/3dhub_Bengaluru_Police_Hair_Case_V2.mp4
