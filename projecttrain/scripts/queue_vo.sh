#!/bin/bash
# renders every shot (finished frames are skipped), sharpening each shot to 1080p when it is done
cd /home/user/projecttrain/scripts; PY=/home/user/tools3d/venvs/hunyuan/bin/python; R=/home/user/projecttrain/renders
while pgrep -f "xray_true.py|true.sh|chain.sh" >/dev/null; do sleep 5; done
for s in T1 T9 T2 T2B T3 T3B T4 T5 T6 T7 T8 T8B T10; do
  echo "START $s $(date +%T)" >> $R/queue.txt
  PYTHONHASHSEED=0 python3 train_shots.py -- shot=$s > $R/logs/$s.log 2>&1
  NT=4 $PY /home/user/projectxray/short/scripts/sr.py $R/frames/$s $R/sr/$s 1 200 > $R/logs/sr_$s.log 2>&1
  echo "DONE $s $(ls $R/frames/$s | wc -l) $(ls $R/sr/$s | wc -l) $(date +%T)" >> $R/queue.txt
done; echo ALLDONE >> $R/queue.txt
