#!/bin/bash
# resumable: queue.sh SHOTS...   one Blender per shot, two at a time
cd /home/user/projectpedal/scripts; export PYTHONHASHSEED=0
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'echo "$(date +%T) start {}"; python3 pedal_shots.py -- shot={} > ../qc/r_{}.txt 2>&1; echo "$(date +%T) end {} rc=$?"'
