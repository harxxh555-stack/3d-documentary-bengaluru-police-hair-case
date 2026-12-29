#!/bin/bash
# lane.sh OLDPID SHOT:FRAMES ...   two lanes share one list (a shot is claimed with mkdir). Waits for the old worker first, makes the clean first frame, renders, checks the frame count.
cd /home/user/projectfail/scripts; export PYTHONHASHSEED=0; L=../logs/claims; old=$1; shift
while kill -0 $old 2>/dev/null; do sleep 4; done
for a in "$@"; do s=${a%%:*}; n=${a#*:}; mkdir $L/$s 2>/dev/null || continue; t0=$(date +%s)
  ./f1fix.sh $s | grep -v F1DONE
  for k in 1 2 3; do c=$(ls ../renders/frames/$s 2>/dev/null | grep -c jpg); [ $c -ge $n ] && break
    until [ $(free -m | awk 'NR==2{print $7}') -gt 5600 ]; do sleep 5; done; python3 fail_shots.py -- shot=$s > ../logs/r_$s.log 2>&1 || echo "exit $? $s"; done
  echo "$(date +%T) $s $(ls ../renders/frames/$s | grep -c jpg)/$n $(( $(date +%s)-t0 ))s"; done; echo LANE-END
