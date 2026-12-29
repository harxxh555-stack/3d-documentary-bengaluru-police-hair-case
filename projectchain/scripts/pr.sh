#!/bin/bash
# probe shots one after another; usage: pr.sh "C1 C2" [pq]
cd /home/user/projectchain/scripts
for s in $1; do rm -rf ../renders/frames/probe_$s; python3 chain_shots.py -- shot=$s probe pq=${2:-0.1,0.5,0.95} > ../qc/log_$s.txt 2>&1 || true; grep -E "Error|error:|HAND|SPARKS" ../qc/log_$s.txt | tail -4 | sed "s/^/$s /"; done
