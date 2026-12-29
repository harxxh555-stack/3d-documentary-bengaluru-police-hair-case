#!/bin/bash
# full.sh SHOT:N ... : render every missing frame of these shots
for a in "$@"; do s=${a%%:*}; n=${a#*:}; for k in 1 2 3; do [ $(ls ../renders/frames/$s | grep -c 'jpg$') -ge $n ] && break; python3 ice_shots.py -- shot=$s res=.6 spp=12 > ../logs/r_$s.log 2>&1; done; echo "$s $(ls ../renders/frames/$s | grep -c 'jpg$')/$n"; done; echo FULL-END
