#!/bin/bash
# four parts at once -> one picture track -> sound -> output/3dhub_GASLEAK_final.mp4
set -e; cd /home/user/projectgas/scripts; P=../renders/parts; mkdir -p $P; i=0
for r in "0 226" "226 451" "451 676" "676 902"; do set -- $r; i=$((i+1)); python3 gas_compose.py f0=$1 f1=$2 out=$(realpath $P)/p$i.mp4 > ../logs/comp$i.log 2>&1 & done; wait
grep -h MISSING ../logs/comp?.log && echo "FRAMES MISSING"
printf "file 'p%d.mp4'\n" 1 2 3 4 > $P/list.txt; ffmpeg -v error -y -f concat -safe 0 -i $P/list.txt -c copy ../renders/gas_noaudio.mp4
python3 gas_audio.py vo=/home/user/projectgas/audio/vo.wav; bash mux.sh; ls -la ../output
