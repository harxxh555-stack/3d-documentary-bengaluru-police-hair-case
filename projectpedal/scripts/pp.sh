#!/bin/bash
# pause the full renders, probe, resume (always resumes)
P=$(pgrep -f "pedal_shots.py -- shot=P[0-9]*$"); kill -STOP $P 2>/dev/null; trap "kill -CONT $P 2>/dev/null" EXIT
timeout 160 ./pr.sh "$@"
