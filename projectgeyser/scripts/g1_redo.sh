#!/bin/bash
# render the better D2 once a lane is free, then sharpen it
cd /home/user/projectgeyser/scripts; export PYTHONHASHSEED=0
true
mkdir -p ../renders/old; mv ../renders/frames/G1 ../renders/old/G1; mv ../renders/sr/G1 ../renders/old/G1_sr
for k in 1 2 3; do [ "$(ls ../renders/frames/G1 2>/dev/null | wc -l)" -ge 24 ] && break; python3 gey_g1.py -- shot=G1 res=.6 spp=12 > ../logs/r_G1b.log 2>&1; done
echo "$(date +%T) G1b $(ls ../renders/frames/G1 | wc -l)/24"; nice -n 19 bash sr_all.sh 1 G1; echo G1-END
