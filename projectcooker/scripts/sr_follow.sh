#!/bin/bash
# sharpen every shot as soon as it is finished
cd /home/user/projectcooker/scripts; for s in $LIST; do until grep -q " $s [0-9]*/" ../logs/lane1.log ../logs/lane2.log; do sleep 15; done; nice -n 19 bash sr_all.sh 1 $s; done; echo SRF-END
