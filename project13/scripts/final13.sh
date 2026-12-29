#!/bin/bash
# Assemble: composite frames -> H.264, mux with the -14 LUFS mix -> output/
set -e
cd /home/user/project13/scripts
python3 audio13.py
ffmpeg -loglevel error -y -i ../audio/mix13_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 ../audio/mix13_final.wav
python3 compose13.py out=../renders/final_noaudio.mp4
mkdir -p ../output
OUT=../output/3dhub_Why_No_13th_Floor_in_Hotels.mp4
ffmpeg -loglevel error -y -i ../renders/final_noaudio.mp4 -i ../audio/mix13_final.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $OUT
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels -show_entries format=duration,size $OUT
