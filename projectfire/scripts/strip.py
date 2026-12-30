import sys,glob; from PIL import Image
R='/home/user/projectfire/'; s=sys.argv[1]; r=[Image.open(f) for f in sorted(glob.glob(R+'renders/t/probe_%s/*.jpg'%s))]
if r:
    w,h=r[0].size; W=Image.new('RGB',((w+6)*len(r),h)); [W.paste(i,(k*(w+6),0)) for k,i in enumerate(r)]; W.save(R+'qc/p/%s.jpg'%s,quality=90)
t=open(R+'logs/pr_%s.log'%s,errors='ignore').read(); e=[l for l in t.splitlines() if ('Error' in l and 'CUEW' not in l) or 'in <mod' in l]
print(s,len(r),' | '.join(e)[-260:],flush=True)
