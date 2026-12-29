#!/bin/bash
# pass 1: the frames the cut needs; pass 2 (after ALLDONE): spare frames for the voice cut. Finished frames are skipped.
cd /home/user/projectcrow/scripts; PY=/home/user/tools3d/venvs/hunyuan/bin/python; R=/home/user/projectcrow/renders
need(){ python3 -c "
from crow_edl import *
print(round((EN['$1']-ST['$1'])*30) if '$2'=='1' else NSRC['$1'])"; }
for pass in 1 2; do
 for s in K1 K2 K8 K14 K13 K11 K10 K9 K7 K6 K5 K4 K3 K12 K15; do
  n=$(need $s $pass); echo "START $s p$pass $(date +%T)" >> $R/queue.txt
  PYTHONHASHSEED=0 python3 crow_shots.py -- shot=$s n=$n > $R/logs/$s.log 2>&1
  NT=4 $PY /home/user/projectxray/short/scripts/sr.py $R/frames/$s $R/sr/$s 1 200 > $R/logs/sr_$s.log 2>&1
  echo "DONE $s need=$n $(ls $R/frames/$s | wc -l) $(ls $R/sr/$s | wc -l) $(date +%T)" >> $R/queue.txt
 done
 [ $pass = 1 ] && echo ALLDONE >> $R/queue.txt
done; echo SPARES >> $R/queue.txt
