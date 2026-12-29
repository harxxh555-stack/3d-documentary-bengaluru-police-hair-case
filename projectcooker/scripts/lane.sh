#!/bin/bash
# lane.sh SHOT:FRAMES ...   two lanes share one list (a shot is claimed with mkdir); finished frames are skipped
cd /home/user/projectcooker/scripts; export PYTHONHASHSEED=0; L=../logs/claims
for a in "$@"; do s=${a%%:*}; n=${a#*:}; mkdir $L/$s 2>/dev/null || continue; t0=$(date +%s)
  for k in 1 2 3; do c=$(ls ../renders/frames/$s 2>/dev/null | grep -c 'jpg$'); [ $c -ge $n ] && break
    until [ $(free -m | awk 'NR==2{print $7}') -gt 5000 ]; do sleep 5; done; python3 cook_shots.py -- shot=$s res=.6 spp=12 > ../logs/r_$s.log 2>&1 || echo "exit $? $s"; done
  echo "$(date +%T) $s $(ls ../renders/frames/$s | grep -c 'jpg$')/$n $(( $(date +%s)-t0 ))s"; done; echo LANE-END
