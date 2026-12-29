#!/bin/bash
# quick look: pr.sh SHOTS...  (3 low-res frames of each, two at a time) -> qc/pr_d2.jpg
cd /home/user/projectgeyser/scripts; export PYTHONHASHSEED=0; T=/home/user/projectgeyser/renders/t; for q in "$@"; do rm -rf $T/probe_$q; done
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c "python3 gey_d2.py -- shot={} probe pq=${PQ:-0.04,0.42,0.72} out=$T > ../logs/pr_{}.log 2>&1 || echo FAIL {}"
grep -hE "Error|line [0-9]+, in <mod|ARM|LEG |FAIL" $(printf '../logs/pr_%s.log ' "$@") | grep -v CUEW | cut -c1-240
python3 -I - "$@" <<'P'
import sys,glob; from PIL import Image
R='/home/user/projectgeyser/'; rows=[[Image.open(f) for f in sorted(glob.glob(R+'renders/t/probe_%s/*.jpg'%s))] for s in sys.argv[1:]]; rows=[r for r in rows if r]
if rows:
    w,h=rows[0][0].size; n=max(map(len,rows)); per=2 if len(rows)>1 and n<=3 else 1; W=Image.new('RGB',((w+6)*n*per,(h+6)*((len(rows)+per-1)//per)),(255,0,200))
    for i,r in enumerate(rows):
        for j,im in enumerate(r): W.paste(im,((w+6)*(j+n*(i%per)),(h+6)*(i//per)))
    W.save(R+'qc/pr_d2.jpg',quality=90); print(W.size)
P
