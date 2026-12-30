#!/bin/bash
# four parts at once -> one picture track -> sound -> output/3dhub_COOKER_final.mp4
set -e; cd /home/user/projectcooker/scripts; P=../renders/parts; mkdir -p $P; i=0
for r in "0 235" "235 465" "465 695" "695 925"; do set -- $r; i=$((i+1)); python3 cook_compose.py f0=$1 f1=$2 out=$(realpath $P)/p$i.mp4 > ../logs/comp$i.log 2>&1 & done; wait
grep -h MISSING ../logs/comp?.log && echo "FRAMES MISSING"
printf "file 'p%d.mp4'\n" 1 2 3 4 > $P/list.txt; ffmpeg -v error -y -f concat -safe 0 -i $P/list.txt -c copy ../renders/cook_noaudio.mp4
python3 cook_audio.py vo=/home/user/projectcooker/audio/vo.wav; bash mux.sh; ls -la ../output
