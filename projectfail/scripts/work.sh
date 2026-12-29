#!/bin/bash
# full-quality render worker: work.sh SHOT SHOT ...   (existing frames are skipped, so it can be restarted at any time)
cd /home/user/projectfail/scripts; export PYTHONHASHSEED=0
for q in "$@"; do t0=$(date +%s); for k in 1 2; do python3 fail_shots.py -- shot=$q > ../logs/r_$q.log 2>&1 && break; echo "RETRY $q"; done; echo "$q done $(( $(date +%s)-t0 ))s errors: $(grep -cE 'Traceback|Error:' ../logs/r_$q.log)"; done
