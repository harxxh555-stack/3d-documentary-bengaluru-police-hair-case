#!/bin/bash
# Final assembly: soundtrack -> loudnorm -14 LUFS / -1 dBTP AAC; mux with composed H.264 video.
set -e
cd /home/user/project/scripts
python3 edl.py
python3 check_frames.py | tee /dev/stderr | grep -q "missing 0 corrupt(deleted) 0" || { echo "frames incomplete"; exit 1; }
python3 audio_build.py
python3 compose.py out=../renders/final_video_noaudio.mp4
ffmpeg -loglevel error -y -i ../audio/mix_raw.wav -af loudnorm=I=-14:TP=-1.0:LRA=9,aresample=48000 -c:a pcm_s16le ../audio/mix_final.wav
mkdir -p ../output
ffmpeg -loglevel error -y -i ../renders/final_video_noaudio.mp4 -i ../audio/mix_final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart ../output/3dhub_Bengaluru_Police_Hair_Case.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels -show_entries format=duration ../output/3dhub_Bengaluru_Police_Hair_Case.mp4
