#!/bin/bash
cd /home/user/projectxray/short/scripts
while pgrep -f finish.sh >/dev/null; do sleep 2; done
for s in X19 X8 X22 X14 X15; do PYTHONHASHSEED=0 python3 xray_true.py -- shot=$s > ../logs/$s.log 2>&1; echo "DONE $s $(date +%T)" >> ../logs/true.txt; done
