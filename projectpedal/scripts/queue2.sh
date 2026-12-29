#!/bin/bash
# waits for the first queue, then renders the rest
cd /home/user/projectpedal/scripts; while pgrep -f "queue.sh P1 P5" >/dev/null; do sleep 5; done; ./queue.sh P1 P3 P23 P2 P10 P15 P21 P4 P9 P14 P13 P17
