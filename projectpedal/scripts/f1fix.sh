#!/bin/bash
# clean first frame for the shots with a person; the old frame is kept in renders/old/f1/
cd /home/user/projectpedal/scripts; export PYTHONHASHSEED=0; R=/home/user/projectpedal/renders; mkdir -p $R/old/f1
for s in P15 P14 P13 P17 P3 P23 P10 P4 P8; do
  [ -s $R/f1fix/$s/0001.jpg ] || python3 pedal_shots.py -- shot=$s one out=$R/f1fix/ > ../qc/f1_$s.txt 2>&1
  [ -s $R/f1fix/$s/0001.jpg ] || { echo "FAIL $s"; continue; }
  mkdir -p $R/frames/$s; [ -f $R/frames/$s/0001.jpg ] && cp --update=none $R/frames/$s/0001.jpg $R/old/f1/$s.jpg
  cp $R/f1fix/$s/0001.jpg $R/frames/$s/0001.jpg
  for e in jpg png; do [ -f $R/sr/$s/0001.$e ] && mv $R/sr/$s/0001.$e $R/old/f1/${s}_sr.$e; done
  echo "$(date +%T) f1 $s"
done; echo F1DONE
