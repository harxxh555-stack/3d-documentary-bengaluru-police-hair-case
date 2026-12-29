#!/bin/bash
# The scripts use paths like /home/user/projectsim. Run this once after cloning to link those paths to this folder.
set -e; R="$(cd "$(dirname "$0")" && pwd)"; mkdir -p /home/user
for d in "$R"/project*/; do n=$(basename "$d"); [ -e "/home/user/$n" ] || ln -s "$R/$n" "/home/user/$n"; done; ls -d /home/user/project*
