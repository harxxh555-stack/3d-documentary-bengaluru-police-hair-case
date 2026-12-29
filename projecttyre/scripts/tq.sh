#!/bin/bash
# tq.sh "SHOT:pq" ... : test pictures, two at a time -> qc/pr.jpg   (pq = fractions of the shot)
cd /home/user/projecttyre/scripts; export PYTHONHASHSEED=0; T=/home/user/projecttyre/renders/t; S=(); for a in "$@"; do q=${a%%:*}; S+=($q); mkdir -p $T/old; [ -d $T/probe_$q ] && mv $T/probe_$q $T/old/$q.$(date +%s); done
printf '%s\n' "$@" | xargs -P ${N:-2} -I{} bash -c 'a={}; q=${a%%:*}; p=${a#*:}; t0=$(date +%s); python3 tyre_shots.py -- shot=$q probe pq=$p '"$X"' out=/home/user/projecttyre/renders/t > ../logs/pr_$q.log 2>&1 || echo FAIL $q; echo $q $(( $(date +%s)-t0 ))s'
for q in "${S[@]}"; do grep -hE "Error|line [0-9]+, in|short by 0\.0*[1-9]|TOUCH|MISSING" ../logs/pr_$q.log | grep -v CUEW | tail -5 | cut -c1-220 | sed "s/^/$q: /"; done; python3 -I shw.py ${H:-640} "${S[@]}"
