"""one- or two-frame flashes: a frame far from both sides while the sides agree with each other"""
import sys,os,glob,numpy as np; from PIL import Image
R='/home/user/projectgeyser/renders/%s/'%(sys.argv[1] if len(sys.argv)>1 else 'frames')
for s in sorted(os.listdir(R)):
    F=sorted(glob.glob(R+s+'/*.jpg')); 
    if len(F)<6: continue
    a=np.stack([np.asarray(Image.open(f).convert('RGB').resize((18,32),Image.BOX),float) for f in F]); d=lambda x,y: np.abs(x-y).mean(); L=[]
    for i in range(1,len(a)-1):
        for w in (1,2):
            if i+w<len(a):
                side=d(a[i-1],a[i+w]); dv=min(d(a[i],a[i-1]),d(a[i+w-1],a[i+w])); r=dv/(side+1.5)
                if r>1.1 and dv>3: L.append((i+1,w,round(dv,1),round(side,1)))
    print(s,len(F),L or 'ok')
