#!/bin/bash
# sharpen every shot as soon as it is finished
cd /home/user/projectgeyser/scripts; for s in A1 A2 A3 B1 B2 B3 B4 C1 C2 C3 D1 D2 E1 E2 F1 F2 G1 G2 G3 H1 H2 I1 I2 I3 I4 I5 J1 J2 K1 K2; do until grep -q " $s [0-9]*/" ../logs/lane1.log ../logs/lane2.log; do sleep 15; done; nice -n 19 bash sr_all.sh 1 $s; done; echo SRF-END
