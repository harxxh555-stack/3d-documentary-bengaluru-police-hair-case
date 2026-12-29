#!/bin/bash
# usage: probe.sh SHOT [SHOT...]  (env PQ=0.1,0.5,0.9)
cd /home/user/projectcoal/scripts
for k in "$@"; do
  rm -rf ../renders/frames/probe_$k
  python3 coal_shots.py -- shot=$k probe pq=${PQ:-0.1,0.5,0.9} > ../renders/logs/probe_$k.txt 2>&1
  echo "PROBE $k rc=$? n=$(ls ../renders/frames/probe_$k 2>/dev/null | wc -l) $(grep -m1 -E "Traceback|Error:" ../renders/logs/probe_$k.txt)"
done
