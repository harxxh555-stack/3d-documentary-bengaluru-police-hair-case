#!/bin/bash
cd /home/user/projectatm/scripts
for job in "$@"; do
  f=${job%%:*}; sh=${job##*:}
  echo "START $f $sh $(date +%T)"
  python3 $f -- shot=$sh > /home/user/projectatm/renders/log_$sh.txt 2>&1
  echo "END $f $sh $(date +%T) $(ls /home/user/projectatm/renders/frames/$sh 2>/dev/null | wc -l)"
done
