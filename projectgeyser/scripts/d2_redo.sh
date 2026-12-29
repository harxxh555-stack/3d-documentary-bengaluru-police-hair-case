#!/bin/bash
# render the better D2 once a lane is free, then sharpen it
cd /home/user/projectgeyser/scripts; export PYTHONHASHSEED=0
true
mkdir -p ../renders/old; mv ../renders/frames/D2 ../renders/old/D2_slow
for k in 1 2 3; do [ "$(ls ../renders/frames/D2 2>/dev/null | wc -l)" -ge 26 ] && break; python3 gey_d2.py -- shot=D2 res=.6 spp=12 > ../logs/r_D2b.log 2>&1; done
echo "$(date +%T) D2b $(ls ../renders/frames/D2 | wc -l)/26"; nice -n 19 bash sr_all.sh 1 D2; echo D2-END
