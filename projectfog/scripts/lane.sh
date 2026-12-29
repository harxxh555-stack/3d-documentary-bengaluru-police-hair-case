#!/bin/bash
# lane.sh SHOT:FRAMES ...   two lanes share one list (a shot is claimed with mkdir); resumes: finished frames are skipped
cd /home/user/projectfog/scripts; export PYTHONHASHSEED=0; L=../logs/claims
for a in "$@"; do s=${a%%:*}; n=${a#*:}; mkdir $L/$s 2>/dev/null || continue; t0=$(date +%s)
  for k in 1 2 3; do c=$(ls ../renders/raw/$s 2>/dev/null | grep -c 'raw$'); [ $c -ge $n ] && break
    until [ $(free -m | awk 'NR==2{print $7}') -gt 5000 ]; do sleep 5; done; python3 fog_shots.py -- shot=$s > ../logs/r_$s.log 2>&1 || echo "exit $? $s"; done
  python3 fogpass.py $s > ../logs/f_$s.log 2>&1 || echo "FOGFAIL $s"
  echo "$(date +%T) $s $(ls ../renders/raw/$s | grep -c 'raw$')/$n $(( $(date +%s)-t0 ))s"; done; echo LANE-END
