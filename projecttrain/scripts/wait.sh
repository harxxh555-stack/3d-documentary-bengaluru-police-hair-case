#!/bin/bash
# returns when a new shot is done, the queue ends, or ~9 min pass
cd /home/user/projecttrain/renders; n=$(grep -c "DONE\|FINISH\|DIED" queue.txt); for i in $(seq 108); do [ $(grep -c "DONE\|FINISH\|DIED" queue.txt) -gt $n ] && break; sleep 5; done
tail -2 queue.txt; date +%T; s=$(grep START queue.txt | tail -1 | cut -d' ' -f2); echo "$s frames $(ls frames/$s 2>/dev/null | wc -l) sharp $(ls sr/$s 2>/dev/null | wc -l)"
