#!/bin/bash
cd /home/user/projectxray/short; until grep -q SRDONE logs/true.txt 2>/dev/null; do sleep 5; done
cp -n output/3dhub_XRAY_short_28s.mp4 output/3dhub_XRAY_short_28s_firstpass.mp4
bash scripts/finish.sh > logs/finish.log 2>&1 && echo "FINISHED $(date +%T)" >> logs/true.txt || echo "FINISH FAILED" >> logs/true.txt
