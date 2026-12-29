#!/bin/bash
# sheet.sh out shots...  : probe contact sheet
cd /home/user/projectcrow/renders/frames; O=$1; shift; A=(); for s in "$@"; do for f in probe_$s/*.jpg; do A+=(-label "$s $(basename $f .jpg)" "$f"); done; done; montage "${A[@]}" -tile 9x -geometry 210x+3+3 $O
