#!/bin/bash
# sequential native render queue (resumable: run_segments skips existing frames)
cd /home/user/project/v2/scripts
L=/home/user/project/renders_v2/logs
for sc in ${@:-street bank arrest home court station}; do
  echo "== $sc $(date -u +%T)" >> $L/queue.log
  python3 v2_$sc.py -- res=0.6667 spp=${SPP:-8} > $L/$sc.log 2>&1
  echo "== $sc done $(date -u +%T) rc=$?" >> $L/queue.log
done
