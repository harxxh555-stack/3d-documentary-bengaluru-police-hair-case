#!/bin/bash
# voice cut: render exactly the frames each source shot needs (crow_edl.NEED), sharpen, log. Finished frames are skipped.
cd /home/user/projectcrow/scripts; PY=/home/user/tools3d/venvs/hunyuan/bin/python; R=/home/user/projectcrow/renders
while pgrep -f "crow_shots.py -- shot=K2 n=51" >/dev/null; do sleep 1; done
for s in K2 K1 K8 K14 K13 K11 K10 K9 K7 K6 K5 K4 K3 K12 K15; do
  read a b <<< $(python3 -c "from crow_edl import NEED; print(*NEED['$s'])")
  echo "START $s $a-$b $(date +%T)" >> $R/queue.txt
  PYTHONHASHSEED=0 python3 crow_shots.py -- shot=$s f0=$a n=$b > $R/logs/$s.log 2>&1
  NT=4 $PY /home/user/projectxray/short/scripts/sr.py $R/frames/$s $R/sr/$s 1 200 > $R/logs/sr_$s.log 2>&1
  echo "DONE $s need=$((b-a+1)) $(ls $R/frames/$s | wc -l) $(ls $R/sr/$s | wc -l) $(date +%T)" >> $R/queue.txt
done
echo ALLDONE >> $R/queue.txt
