#!/bin/bash
# probe several shots, two at a time, then a strip: pr.sh out.jpg "pq" SHOTS...
cd /home/user/projectpedal/scripts; export PYTHONHASHSEED=0; O=$1; Q=$2; shift 2; rm -rf $(for s in "$@"; do echo ../renders/frames/probe_$s; done)
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c "timeout 400 python3 pedal_shots.py -- shot={} probe pq=$Q > ../qc/pr_{}.txt 2>&1; grep -E 'Error|error:|Traceback|LEG|ARM' ../qc/pr_{}.txt | grep -v CUEW | sed 's/^/{} /' | head -6"
python3 -I - "$O" "$@" <<'P'
import sys,glob
from PIL import Image,ImageDraw
T=[]
for s in sys.argv[2:]:
    for p in sorted(glob.glob('/home/user/projectpedal/renders/frames/probe_%s/*.jpg'%s)): T.append((s,Image.open(p).convert('RGB').resize((216,384))))
n=8; W=Image.new('RGB',(216*min(n,max(1,len(T))),384*((len(T)+n-1)//n)))
for i,(s,im) in enumerate(T): ImageDraw.Draw(im).text((5,5),s,fill='yellow'); W.paste(im,((i%n)*216,(i//n)*384))
W.save('/home/user/projectpedal/qc/'+sys.argv[1],quality=88); print(len(T))
P
