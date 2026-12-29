#!/bin/bash
# redo_last.sh SHOT:N ... : keep the old last frame in renders/old, render it again with backward shutter
cd /home/user/projectice/scripts; export PYTHONHASHSEED=0; mkdir -p ../renders/old
for a in "$@"; do s=${a%%:*}; n=${a#*:}; f=$(printf %04d $n); mv ../renders/frames/$s/$f.jpg ../renders/old/${s}_$f.jpg; python3 ice_shots.py -- shot=$s res=.6 spp=12 > ../logs/l_$s.log 2>&1; ls ../renders/frames/$s | wc -l; done; echo REDO-END
