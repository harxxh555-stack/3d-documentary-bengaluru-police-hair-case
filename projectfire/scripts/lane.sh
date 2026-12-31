#!/bin/bash
# lane.sh SHOT:FRAMES ...   two lanes share one list (a shot is claimed with mkdir); finished frames are skipped; a shot stops as soon as it has FRAMES frames
cd /home/user/projectfire/scripts; export PYTHONHASHSEED=0; L=../logs/claims
for a in "$@"; do s=${a%%:*}; n=${a#*:}; cnt(){ ls ../renders/frames/$s 2>/dev/null | grep -c 'jpg$'; }; [ $(cnt) -ge $n ] && continue; mkdir $L/$s 2>/dev/null || continue; t0=$(date +%s)
  for k in 1 2 3; do [ $(cnt) -ge $n ] && break
    until [ $(free -m | awk 'NR==2{print $7}') -gt 5000 ]; do sleep 5; done; python3 fire_shots.py -- shot=$s res=.6 spp=12 > ../logs/r_$s.log 2>&1 & p=$!
    while kill -0 $p 2>/dev/null; do sleep 3; [ $(cnt) -ge $n ] && { sleep 6; kill $p 2>/dev/null; }; done; wait $p; done
  echo "$(date +%T) $s $(cnt)/$n $(( $(date +%s)-t0 ))s"; done; echo LANE-END
