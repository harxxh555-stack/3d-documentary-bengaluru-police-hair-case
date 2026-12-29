#!/bin/bash
# render queue for v2: each arg is "script [args...]" ; frames that exist are skipped
cd /home/user/projectks/v2/scripts
for job in "$@"; do
  echo "=== $job $(date -u +%T)"
  python3 $job 2>&1 | grep -E "Saved|Error|Traceback|DONE" | tail -n 3
done
echo "=== done $(date -u +%T)"
