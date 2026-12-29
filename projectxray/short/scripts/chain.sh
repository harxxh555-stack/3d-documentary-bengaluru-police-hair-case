#!/bin/bash
# waits for the real frames, sharpens every frame the cut uses, then builds the 1080p final
cd /home/user/projectxray/short/scripts; PY=/home/user/tools3d/venvs/hunyuan/bin/python; S=/home/user/projectxray/renders/frames
while pgrep -f "true.sh" >/dev/null; do sleep 5; done
sr(){ NT=2 $PY sr.py "$1" ../renders/sr/$2 $3 $4 > ../logs/sr_$2.log 2>&1; }
( sr $S/X1 X1 1 35; sr $S/X2 X2 1 30; sr $S/X3 X3 1 35; sr $S/X9 X9 1 65; sr $S/X10 X10 1 60; sr $S/X11 X11 20 58; sr $S/X12 X12 10 57; sr $S/X13 X13 16 80; sr ../renders/ft/X19 X19 1 56 ) &
( sr $S/X17 X17 1 122; sr $S/X21 X21 18 82; sr ../renders/ft/X8 X8 1 98; sr ../renders/ft/X14 X14 1 56; sr ../renders/ft/X15 X15 1 41; sr ../renders/ft/X22 X22 1 56 ) &
wait; echo "SRDONE $(date +%T)" >> ../logs/true.txt
