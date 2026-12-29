#!/bin/bash
# Sequential final renders (one Cycles process at a time).
cd /home/user/project/scripts
for sc in "$@"; do
  echo "=== $sc $(date)" >> ../renders/queue.log
  python3 $sc -- res=0.45 spp=8 >> ../renders/render_$(basename $sc .py).log 2>&1
  echo "=== done $sc $(date)" >> ../renders/queue.log
done
