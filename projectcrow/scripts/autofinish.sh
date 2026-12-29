#!/bin/bash
cd /home/user/projectcrow; until grep -q ALLDONE renders/queue.txt 2>/dev/null; do pgrep -f "scripts/queue_vo.sh" >/dev/null || { echo "QUEUE DIED" >> renders/queue.txt; exit 1; }; sleep 5; done
bash scripts/finish.sh > renders/logs/finish.log 2>&1 && echo "FINISHED $(date +%T)" >> renders/queue.txt || echo "FINISH FAILED" >> renders/queue.txt
