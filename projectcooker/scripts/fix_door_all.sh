#!/bin/bash
# repairs the door corners in A1 and B1 (rendered with the old model), then makes their sharpened frames again
cd /home/user/projectcooker/scripts; export PYTHONHASHSEED=0
nice -n 5 python3 patch_door.py -- shot=A1 res=.6 spp=12 win=26 > ../logs/pd_A1.log 2>&1
until [ $(ls ../renders/frames/B1 | grep -c 'jpg$') -ge 48 ] && grep -q ' B1 ' ../logs/lane1.log ../logs/lane2.log; do sleep 10; done
nice -n 5 python3 patch_door.py -- shot=B1 res=.6 spp=12 win=46 > ../logs/pd_B1.log 2>&1
until [ $(ls ../renders/sr/B1 2>/dev/null | grep -c 'jpg$') -ge 48 ]; do sleep 15; done; sleep 20
for s in A1 B1; do grep -q PATCHED ../logs/pd_$s.log || { echo "NOT PATCHED $s"; continue; }; rm -r ../renders/sr/$s; nice -n 19 bash sr_all.sh 1 $s; done; echo FIX-END
