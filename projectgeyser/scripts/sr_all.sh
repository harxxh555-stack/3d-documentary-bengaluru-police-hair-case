#!/bin/bash
# sharpen every finished frame to 1080x1920 (skips those already done); usage: sr_all.sh NT SHOTS...
cd /home/user/projectgeyser; NTH=$1; shift
for s in "$@"; do NT=$NTH /home/user/tools3d/venvs/hunyuan/bin/python /home/user/projectxray/short/scripts/sr.py renders/frames/$s renders/sr/$s 1 200 > qc/sr_$s.log 2>&1; echo "$(date +%T) SR $s $(ls renders/sr/$s | wc -l)" >> qc/sr.txt; done
