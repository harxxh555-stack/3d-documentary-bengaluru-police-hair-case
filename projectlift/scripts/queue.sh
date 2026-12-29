#!/bin/bash
cd /home/user/projectlift/scripts
for k in "$@"; do
  echo "START $k $(date +%T)" >> ../renders/queue.txt
  python3 lift_shots.py -- shot=$k spp=12 > ../renders/log_$k.txt 2>&1
  echo "END $k $? $(date +%T) $(ls ../renders/frames/$k | wc -l)" >> ../renders/queue.txt
done
