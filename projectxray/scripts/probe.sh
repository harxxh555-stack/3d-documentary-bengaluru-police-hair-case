#!/bin/bash
cd /home/user/projectxray/scripts
for s in "$@"; do
  python3 xray_shots.py -- shot=$s probe > ../renders/logs/probe_$s.log 2>&1 && echo "OK $s" || { echo "FAIL $s"; grep -E "Error|Traceback" -A3 ../renders/logs/probe_$s.log | tail -6; }
done
