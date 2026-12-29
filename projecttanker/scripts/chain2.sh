#!/bin/bash
# re-render shots that showed the towel-only tman/twoman textures; old frames kept in backup_towel_frames
cd /home/user/projecttanker/scripts
while pgrep -f chain_th.sh >/dev/null; do sleep 20; done
mkdir -p ../backup_towel_frames
for k in "$@"; do
  mv ../renders/frames/$k ../backup_towel_frames/$k
done
./queue.sh "$@"
echo "ALLDONE $(date +%T)" >> ../renders/queue.txt
