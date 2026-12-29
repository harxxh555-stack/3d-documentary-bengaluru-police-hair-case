#!/bin/bash
# waits for the render queue to finish, then builds full-frame shots from the every-2nd-frame renders
cd /home/user/projectcoal/scripts
until grep -q ALLDONE ../renders/queue.txt; do sleep 60; done
for p in K12:240 K10B:90 K10C:75 K11A:130 K3:210 K1B:100 K10A:90 K11B:110 K9B:96; do
  s=${p%%:*}; n=${p##*:}
  [ -d ../renders/frames/${s}_s2 ] && python3 fill_steps.py $s $n mi >> ../renders/queue.txt 2>&1
done
echo "FILLDONE $(date +%T)" >> ../renders/queue.txt
