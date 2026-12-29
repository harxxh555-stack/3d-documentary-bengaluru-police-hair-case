#!/bin/bash
cd /home/user/projectchain/scripts
for s in C16 C15 C3 C4 C4B C5 C6 C6B C7 C8 C9 C12 C14 C14B; do
  for t in 1 2; do python3 chain_shots.py -- shot=$s > ../qc/r_$s.txt 2>&1; grep -q "^DONE" ../qc/r_$s.txt && break; done
  echo "$(date +%T) $s $(ls ../renders/frames/$s | wc -l)" >> ../qc/queue.txt
done
echo ALLDONE >> ../qc/queue.txt
