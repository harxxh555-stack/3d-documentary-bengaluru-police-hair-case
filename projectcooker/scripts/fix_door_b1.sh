#!/bin/bash
cd /home/user/projectcooker/scripts; export PYTHONHASHSEED=0
python3 patch_door.py -- shot=B1 res=.6 spp=12 win=46 > ../logs/pd_B1.log 2>&1
grep -q PATCHED ../logs/pd_B1.log && rm -r ../renders/sr/B1 && nice -n 19 bash sr_all.sh 1 B1; echo FIXB1-END $(ls ../renders/sr/B1 | wc -l)
