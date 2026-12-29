#!/bin/bash
# ws.sh SHOT: wait (max 570 s) for DONE SHOT, then a 7-frame sheet qc/s_SHOT.jpg
cd /home/user/projectcrow; for i in $(seq 114); do grep -q "DONE $1 \|DIED\|FAILED" renders/queue.txt && break; sleep 5; done
if grep -q "DONE $1 " renders/queue.txt; then n=$(ls renders/sr/$1/*.jpg | wc -l); L=""; for k in 0 1 2 3 4 5 6; do L="$L renders/sr/$1/$(printf %04d $((1 + k*(n-1)/6))).jpg"; done; montage $L -tile 7x -geometry 270x+3+3 qc/s_$1.jpg; fi
tail -2 renders/queue.txt; for s in $(grep START renders/queue.txt | tail -1 | cut -d' ' -f2); do echo "$s frames $(ls renders/frames/$s | wc -l)"; done; date +%T
