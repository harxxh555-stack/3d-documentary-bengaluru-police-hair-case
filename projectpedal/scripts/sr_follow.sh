#!/bin/bash
# sharpen the remaining shots, each as soon as its render has ended
cd /home/user/projectpedal/scripts; ./sr_all.sh 1 P10 P15 P21
for s in P4 P9 P14 P13 P17; do until grep -q "end $s rc=0" ../qc/queue2.log; do sleep 5; done; ./sr_all.sh 1 $s; done
until grep -q "end P5 rc=0" ../qc/queue3.log; do sleep 5; done; ./sr_all.sh 2 P5
echo ALLSR >> ../qc/sr.txt
