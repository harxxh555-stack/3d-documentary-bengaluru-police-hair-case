#!/bin/bash
# sharpens every shot as soon as all its frames are rendered; ends when all are done
cd /home/user/projectfire/scripts; L=$(cat ../logs/list.txt)
while true; do left=0
  for a in $L; do s=${a%%:*}; n=${a#*:}; c=$(ls ../renders/frames/$s 2>/dev/null | grep -c 'jpg$'); d=$(ls ../renders/sr/$s 2>/dev/null | grep -c 'jpg$')
    [ $d -ge $n ] && continue; left=$((left+1)); [ $c -ge $n ] && ! pgrep -f "shot=$s res" >/dev/null && bash sr_all.sh 1 $s; done
  [ $left = 0 ] && { echo "ALL SHARPENED"; break; }; sleep 15; done
