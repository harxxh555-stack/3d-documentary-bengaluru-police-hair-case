#!/bin/bash
# waits for worker b / c to finish, then renders the remaining shots.  queue.sh b|c SHOTS...
cd /home/user/projectfail/scripts; w=$1; last=$2; shift 2
until grep -q "^$last done" ../logs/work_$w.log; do pgrep -f "work.sh" >/dev/null || break; sleep 5; done
./work.sh "$@" >> ../logs/work_$w.log 2>&1; tail -20 ../logs/work_$w.log
