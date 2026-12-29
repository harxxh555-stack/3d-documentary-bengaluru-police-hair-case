import sys,glob,os
from PIL import Image,ImageDraw
shots=sys.argv[1].split(','); out=sys.argv[2]; pre=sys.argv[3] if len(sys.argv)>3 else 'probe_'
rows=[]
for k in shots:
    fs=sorted(glob.glob(f'/home/user/projecttanker/renders/frames/{pre}{k}/*.jpg'))
    if pre=='': fs=[fs[int(len(fs)*q)] for q in (0.05,0.35,0.65,0.95)] if fs else []
    rows.append((k,[Image.open(f) for f in fs]))
w=max(sum(i.width for i in r[1]) for r in rows if r[1]); h=max(r[1][0].height for r in rows if r[1])
c=Image.new('RGB',(w+60,h*len(rows)),'black'); d=ImageDraw.Draw(c)
for j,(k,ims) in enumerate(rows):
    x=60; d.text((5,j*h+5),k,fill='white')
    for i in ims: c.paste(i,(x,j*h)); x+=i.width
c.save(out)
