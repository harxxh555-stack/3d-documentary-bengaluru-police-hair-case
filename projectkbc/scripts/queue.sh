#!/bin/bash
# usage: queue.sh K1 K2 ...   renders full shots sequentially
cd /home/user/projectkbc/scripts
for k in "$@"; do
  echo "START $k $(date +%T)" >> ../renders/queue.txt
  python3 kbc_shots.py -- shot=$k > ../renders/log_$k.txt 2>&1
  echo "END $k $? $(date +%T) $(ls ../renders/frames/$k | wc -l)" >> ../renders/queue.txt
done
