#!/bin/bash
# tq.sh "SHOT:pq" ... : test pictures, N at a time -> qc/pr.jpg   (pq = fractions of the shot).  FOGONLY=1: only the fog step again
cd /home/user/projectfog/scripts; export PYTHONHASHSEED=0; T=/home/user/projectfog/renders/t; RT=/home/user/projectfog/renders/traw; S=()
for a in "$@"; do q=${a%%:*}; S+=($q); mkdir -p $T/old $RT/old; k=$(date +%s); [ -d $T/probe_$q ] && mv $T/probe_$q $T/old/$q.$k; [ -z "$FOGONLY" ] && [ -d $RT/probe_$q ] && mv $RT/probe_$q $RT/old/$q.$k; done
printf '%s\n' "$@" | xargs -P ${N:-2} -I{} bash -c 'a={}; q=${a%%:*}; p=${a#*:}; t0=$(date +%s); [ -z "$FOGONLY" ] && { python3 fog_shots.py -- shot=$q probe pq=$p '"$X"' out=/home/user/projectfog/renders/traw > ../logs/pr_$q.log 2>&1 || echo FAIL $q; }; python3 fogpass.py $q pre=probe_ raw=/home/user/projectfog/renders/traw out=/home/user/projectfog/renders/t >> ../logs/pr_$q.log 2>&1 || echo FAILFOG $q; echo $q $(( $(date +%s)-t0 ))s'
for q in "${S[@]}"; do grep -hE "Error|line [0-9]+, in|short by 0\.0*[1-9]|TOUCH|MISSING" ../logs/pr_$q.log | grep -v CUEW | tail -5 | cut -c1-220 | sed "s/^/$q: /"; done; python3 -I shw.py ${H:-640} "${S[@]}"
