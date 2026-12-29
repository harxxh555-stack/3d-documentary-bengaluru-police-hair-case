#!/bin/bash
# Assemble: audio mix -> -14 LUFS -> composite frames -> H.264 -> mux to output/
# Usage: final_ks.sh [extra ksaudio args e.g. vo=../audio/vo.wav vo_offset=0.3]
set -e
cd /home/user/projectks/scripts
python3 ksaudio.py "$@"
ffmpeg -loglevel error -y -i ../audio/ks_mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 ../audio/ks_mix_final.wav
python3 ks_compose.py out=../renders/ks_noaudio.mp4
mkdir -p ../output
OUT=${OUT:-../output/3dhub_Khan_Sir_Accident_draft.mp4}
ffmpeg -loglevel error -y -i ../renders/ks_noaudio.mp4 -i ../audio/ks_mix_final.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $OUT
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels -show_entries format=duration,size $OUT
