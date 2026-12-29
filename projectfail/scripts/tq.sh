#!/bin/bash
# test queue: tq.sh "SHOT:pq" "SHOT:pq" ...   two at a time, writes renders/t/probe_SHOT, prints errors, builds qc/pr_NAME.jpg (NAME=$OUTN)
cd /home/user/projectfail/scripts; export PYTHONHASHSEED=0; T=/home/user/projectfail/renders/t; S=()
for a in "$@"; do q=${a%%:*}; S+=($q); rm -rf $T/probe_$q; done
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'a={}; q=${a%%:*}; p=${a#*:}; t0=$(date +%s); python3 fail_shots.py -- shot=$q probe pq=$p out=/home/user/projectfail/renders/t > ../logs/pr_$q.log 2>&1 || echo FAIL $q; echo $q $(( $(date +%s)-t0 ))s'
for q in "${S[@]}"; do grep -hE "Error|line [0-9]+, in <mod|short by 0\.0*[1-9]|TOUCH|MISSING" ../logs/pr_$q.log | grep -v CUEW | cut -c1-220 | sed "s/^/$q: /"; done
python3 -I shw.py ${H:-640} "${S[@]}"; cp ../qc/pr.jpg ../qc/pr_${OUTN:-last}.jpg
