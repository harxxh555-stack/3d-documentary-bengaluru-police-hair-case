"""remove the road line that passes right beside the lens at the end of R1: only the bright line pixels; originals in renders/old/r1line"""
import os,shutil,numpy as np
from PIL import Image,ImageFilter
P='/home/user/projectfail/renders/'
for n in range(56,80):
    f=P+'frames/R1/%04d.jpg'%n; o=P+'old/r1line/%04d.jpg'%n
    if not os.path.exists(o): shutil.copy2(f,o)
    a=np.asarray(Image.open(o).convert('RGB')).astype(float); H,W,_=a.shape; m=np.zeros((H,W)); y0,x0=int(H*.62),int(W*.80)
    m[y0:,x0:]=(a[y0:,x0:,2]>105); t=f+'.tmp'
    if m.sum()==0: shutil.copy2(o,t); os.replace(t,f); print(n,'untouched'); continue
    d=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(25)))>0; b=a.copy()
    for y in np.where(d.any(1))[0]:
        x=np.where(d[y])[0]; l=x.min(); v=np.median(a[y,max(0,l-14):l-1],axis=0); b[y,l:]=v
    s=np.asarray(Image.fromarray(b.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(5))).astype(float); w=np.asarray(Image.fromarray((d*255).astype('uint8')).filter(ImageFilter.GaussianBlur(3))).astype(float)[...,None]/255
    b=b*(1-w)+s*w; Image.fromarray(b.clip(0,255).astype('uint8')).save(t,'JPEG',quality=97,subsampling=0); os.replace(t,f); print(n,'fixed; brightest left',int(b[y0:,x0:,2].max()))
