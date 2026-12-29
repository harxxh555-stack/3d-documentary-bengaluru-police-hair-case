#!/bin/bash
# sharpen every shot as soon as it is finished
cd /home/user/projectsim/scripts; for s in A1 A2 A3 B0 B1 B2 B3 C1 C2 C3 C4 D1 D2 D3 E1 E2 E3 F1 F2 G1 G2 G3 H1; do until grep -q " $s [0-9]*/" ../logs/lane1.log ../logs/lane2.log; do sleep 15; done; nice -n 19 bash sr_all.sh 1 $s; done; echo SRF-END
