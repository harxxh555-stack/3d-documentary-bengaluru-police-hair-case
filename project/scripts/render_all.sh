#!/bin/bash
# resumable: every scene script skips frames that already exist
cd /home/user/project/scripts
./render_queue.sh scene_bank.py scene_street.py scene_map.py scene_home.py scene_arrest.py scene_court.py scene_station.py
