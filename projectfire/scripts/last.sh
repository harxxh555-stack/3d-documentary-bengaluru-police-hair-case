#!/bin/bash
# waits for the ceiling shot, sharpens it, makes the missing parts, joins everything
cd /home/user/projectfire/scripts; P=$(realpath ../renders/parts)
until [ $(ls ../renders/frames/A3 | grep -c 'jpg$') -ge 22 ] && ! pgrep -f "shot=A3 res" >/dev/null; do sleep 4; done
n=0; until [ $(ls ../renders/sr/A3 2>/dev/null | wc -l) -ge 22 ]; do pgrep -f "frames/A3 renders/sr/A3" >/dev/null || bash sr_all.sh 1 A3; n=$((n+1)); [ $n -gt 90 ] && { echo "SHARPEN FAILED"; exit 1; }; sleep 4; done; sleep 3
python3 fire_compose.py f0=0 f1=235 out=$P/p1.mp4 > ../logs/comp1.log 2>&1
while pgrep -f "fire_compose.py f0=465" >/dev/null; do sleep 3; done
grep -h MISSING ../logs/comp?.log && echo "FRAMES MISSING"
printf "file 'p%d.mp4'\n" 1 2 3 4 > $P/list.txt; ffmpeg -v error -y -f concat -safe 0 -i $P/list.txt -c copy ../renders/fire_noaudio.mp4 || exit 1
python3 fire_audio.py vo=/home/user/projectfire/audio/vo.wav; bash mux.sh
V=../output/3dhub_BUILDINGFIRE_final.mp4; ls -la $V
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 $V
ffmpeg -hide_banner -i $V -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"
ffmpeg -hide_banner -i $V -vf blackdetect=d=0.05:pix_th=0.05 -an -f null - 2>&1 | grep black_start
python3 freeze.py $V; ls ../renders/sr/A3 | wc -l; date -u +%T
