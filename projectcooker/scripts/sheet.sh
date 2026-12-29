#!/bin/bash
# sheet.sh SHOT... : 8-frame strip of finished full-quality frames
python3 -I - "$@" <<'P'
import sys,glob; from PIL import Image
R='/home/user/projectcooker/'; rows=[]
for s in sys.argv[1:]:
    f=sorted(glob.glob(R+'renders/frames/%s/*.jpg'%s)); n=min(8,len(f)); rows.append([Image.open(f[round(i*(len(f)-1)/max(1,n-1))]).resize((236,420)) for i in range(n)]) if f else None
W=Image.new('RGB',(236*8,420*len(rows))); [W.paste(i,(x*236,y*420)) for y,r in enumerate(rows) for x,i in enumerate(r)]; W.save(R+'qc/sheet.jpg',quality=90); print(W.size)
P
