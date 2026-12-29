#!/bin/bash
# waits up to 9 min for the next DONE/FINISH line
Q=/home/user/projectcrow/renders/queue.txt; a=$(grep -c "DONE\|FINISH" $Q); for i in $(seq 108); do b=$(grep -c "DONE\|FINISH" $Q); [ "$b" != "$a" ] && break; sleep 5; done; tail -2 $Q; date +%T; for s in $(grep START $Q | tail -1 | cut -d' ' -f2); do echo "$s frames $(ls /home/user/projectcrow/renders/frames/$s 2>/dev/null | wc -l)"; done
