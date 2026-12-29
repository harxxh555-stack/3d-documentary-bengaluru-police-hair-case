#!/bin/bash
cd /home/user/projecttanker/scripts
while kill -0 $(cat ../renders/queue.pid) 2>/dev/null; do sleep 20; done
echo "START TH $(date +%T)" >> ../renders/queue.txt
python3 tanker_shots.py -- shot=TH res=1.0 spp=24 > ../renders/log_TH.txt 2>&1
echo "END TH $? $(date +%T)" >> ../renders/queue.txt
