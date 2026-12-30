#!/bin/bash
# preview many shots in the background, two at a time; logs/prq.txt gets one line per finished shot
cd /home/user/projectgas/scripts; export PYTHONHASHSEED=0; T=/home/user/projectgas/renders/t; mkdir -p ../qc/p
for q in "$@"; do rm -rf $T/probe_$q; done
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c "python3 gas_shots.py -- shot={} probe pq=${PQ:-0.04,0.36,0.68,0.97} out=$T > ../logs/pr_{}.log 2>&1; python3 -I strip.py {}"
echo PRQ-END
