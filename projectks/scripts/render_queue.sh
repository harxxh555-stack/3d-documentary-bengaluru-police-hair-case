#!/bin/bash
# sequential final renders (720x1280, 12 spp + OIDN). Existing frames are skipped by run_segments.
cd /home/user/projectks/scripts
for sc in "$@"; do
  echo "=== $sc $(date -u +%T)"
  python3 $sc -- res=0.6667 spp=12 2>&1 | grep -E "Saved|Error|Traceback" | tail -n 3
done
echo "=== done $(date -u +%T)"
