#!/bin/bash
cd /home/user/projectice/scripts; export PYTHONHASHSEED=0; until grep -q FULL-END ../logs/after1.log; do sleep 10; done; python3 thumb3d.py -- shot=A1 pct=100 spp=40 > ../logs/thumb.log 2>&1; python3 thumb2.py 100; echo THUMB-END
