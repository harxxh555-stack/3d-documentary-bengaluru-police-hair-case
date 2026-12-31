#!/bin/bash
# tests only: never rebuilds or changes the video
cd /home/user/projectfire/scripts; V=../output/3dhub_BUILDINGFIRE_final.mp4; N=$(python3 -c "from fire_edl import *; print(round(EDL[-1][2]*FPS))"); ls -la $V
C=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $V); [ "$C" = "$N" ] && echo "FRAME COUNT OK $C" || echo "FRAME COUNT WRONG $C, should be $N"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -of csv=p=0 $V
ffmpeg -hide_banner -nostats -i $V -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +I:|Peak:"
ffmpeg -hide_banner -nostats -i $V -vf blackdetect=d=0.05:pix_th=0.05 -an -f null - 2>&1 | grep black_start
python3 freeze.py $V
