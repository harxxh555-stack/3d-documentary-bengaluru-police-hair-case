#!/bin/bash
# sharpen every shot of the main lanes as soon as it is finished (A1-A4, B2 come later, after their re-renders)
cd /home/user/projectice/scripts; for s in D1 D2 D3 E1 E2 E3 E4 F1 F2 F3 F4 F5 G1 G2 H1 H2 H3 H4; do until grep -q " $s [0-9]*/" ../logs/lane1.log ../logs/lane2.log; do sleep 15; done; nice -n 19 bash sr_all.sh 1 $s; done; echo SRF-END
