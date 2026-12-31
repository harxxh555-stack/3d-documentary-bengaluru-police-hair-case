#!/bin/bash
# four parts at once -> one picture track -> sound -> output/3dhub_BUILDINGFIRE_final.mp4
set -e; cd /home/user/projectfire/scripts; P=../renders/parts; mkdir -p $P; i=0
for r in $(python3 -c "from fire_edl import TOTAL_S as T;n=round(T*30);print(*[f'{n*i//4}:{n*(i+1)//4}' for i in range(4)])"); do set -- ${r%:*} ${r#*:}; i=$((i+1)); python3 fire_compose.py f0=$1 f1=$2 out=$(realpath $P)/p$i.mp4 > ../logs/comp$i.log 2>&1 & done; wait
grep -h MISSING ../logs/comp?.log && echo "FRAMES MISSING"
printf "file 'p%d.mp4'\n" 1 2 3 4 > $P/list.txt; ffmpeg -v error -y -f concat -safe 0 -i $P/list.txt -c copy ../renders/fire_noaudio.mp4
python3 fire_audio.py vo=/home/user/projectfire/audio/vo.wav; bash mux.sh; ls -la ../output
