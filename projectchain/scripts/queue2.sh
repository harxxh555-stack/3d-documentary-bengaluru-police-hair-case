#!/bin/bash
# waits for the main queue, then redoes the repaired frames
cd /home/user/projectchain/scripts
until grep -q ALLDONE ../qc/queue.txt; do sleep 5; done
mkdir -p ../renders/old/C6_a; [ -e ../renders/old/C6_a/0001.jpg ] || for i in $(seq -f %04g 1 18); do mv ../renders/frames/C6/$i.jpg ../renders/old/C6_a/; done
for s in C4 C6; do python3 chain_shots.py -- shot=$s > ../qc/r2_$s.txt 2>&1; echo "$(date +%T) redo $s $(ls ../renders/frames/$s | wc -l)" >> ../qc/queue.txt; done; echo REDONE >> ../qc/queue.txt
