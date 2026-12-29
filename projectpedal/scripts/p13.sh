#!/bin/bash
cd /home/user/projectpedal/scripts; export PYTHONHASHSEED=0
python3 pedal_shots.py -- shot=P13 one out=/home/user/projectpedal/renders/f1fix/ > ../qc/f1_P13.txt 2>&1; cp ../renders/f1fix/P13/0001.jpg ../renders/frames/P13/
python3 pedal_shots.py -- shot=P13 > ../qc/r_P13.txt 2>&1
until [ $(ls ../renders/frames/P17 | wc -l) = 45 ] && ! pgrep -f "shot=P17$" >/dev/null; do sleep 3; done
printf 'P13\nP17\n' | xargs -P 2 -I{} ./sr_all.sh 2 {}
echo LASTSR >> ../qc/sr.txt
