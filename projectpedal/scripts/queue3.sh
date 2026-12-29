#!/bin/bash
# after queue2: redo P5 from the reveal onward (old frames kept in renders/old/P5_a)
cd /home/user/projectpedal/scripts; while pgrep -f "queue.sh P1 P5|queue2.sh|queue.sh P1 P3" >/dev/null; do sleep 5; done
./queue.sh P5
