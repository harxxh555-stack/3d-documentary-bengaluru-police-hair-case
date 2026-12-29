#!/bin/bash
# full XRAY render queue + in-between fill; safe to re-run (finished frames are skipped)
cd /home/user/projectxray/scripts
Q=../renders/queue.txt
for s in "$@"; do
  echo "START $s $(date +%T)" >> $Q
  python3 xray_shots.py -- shot=$s > ../renders/logs/$s.log 2>&1 && echo "DONE $s $(date +%T)" >> $Q || echo "FAIL $s $(date +%T)" >> $Q
done
for p in X7:75 X8:105 X14:60 X15:52 X19:60 X20:75 X22:75; do
  s=${p%%:*}; n=${p##*:}
  [ -d ../renders/frames/${s}_s2 ] && python3 fill_steps.py $s $n blend >> $Q 2>&1
done
echo "FILLDONE $(date +%T)" >> $Q
