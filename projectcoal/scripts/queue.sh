#!/bin/bash
cd /home/user/projectcoal/scripts
for k in "$@"; do
  echo "START $k $(date +%T)" >> ../renders/queue.txt
  python3 coal_shots.py -- shot=$k spp=10 > ../renders/logs/log_$k.txt 2>&1
  echo "END $k $? $(date +%T) $(ls ../renders/frames/$k 2>/dev/null | wc -l)" >> ../renders/queue.txt
done
echo "ALLDONE $(date +%T)" >> ../renders/queue.txt
