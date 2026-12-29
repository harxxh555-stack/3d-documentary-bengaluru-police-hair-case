#!/bin/bash
# last pass once everything is rendered: drop any sharpened file older than its render, then sharpen what is missing
cd /home/user/projectpedal/scripts; until grep -q ALLSR ../qc/sr.txt && [ $(ls ../renders/frames/P4/*.jpg | wc -l) = 23 ] && ! pgrep -f "shot=P4$" >/dev/null; do sleep 5; done
mkdir -p ../renders/old/stale
for i in $(seq 1 24); do for f in ../renders/frames/P$i/*.jpg; do s=../renders/sr/P$i/$(basename $f); [ -f $s ] && [ $f -nt $s ] && mv $s ../renders/old/stale/P${i}_$(basename $f); done; done
printf 'P%d\n' $(seq 1 24) | xargs -P 2 -I{} ./sr_all.sh 2 {}
echo FINALSR >> ../qc/sr.txt
