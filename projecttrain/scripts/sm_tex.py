"""Plain white station-master uniform from the generic uniformed character: khaki -> white, badges/patches painted out."""
import numpy as np, os, shutil
from PIL import Image, ImageFilter
D='/home/user/project/v2/assets/characters/'; S=D+'narayan/'; T=D+'narayan_sm/'
os.makedirs(T,exist_ok=True)
for f in os.listdir(S): shutil.copy(S+f,T+f)
def white(im, region, patches=()):
    a=np.asarray(im.convert('RGBA')).astype(np.float64)/255; rgb=a[...,:3].copy(); h,w=rgb.shape[:2]
    for x0,y0,x1,y1 in patches:                                  # fill badge boxes with the cloth right above them
        X0,Y0,X1,Y1=[int(v*w) for v in (x0,y0,x1,y1)]; n=Y1-Y0
        rgb[Y0:Y1,X0:X1]=rgb[Y0-n:Y0,X0:X1][::-1]
    mx=rgb.max(-1); mn=rgb.min(-1); sat=(mx-mn)/(mx+1e-6); L=rgb@np.array([.3,.59,.11])
    khaki=(rgb[...,0]>rgb[...,2]*1.12)&(L>0.13)&region(w,h)&((rgb[...,1]-rgb[...,2])>0.95*(rgb[...,0]-rgb[...,1]))   # khaki hue, never skin orange
    k=np.asarray(Image.fromarray((khaki*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)))/255.
    m=np.median(L[khaki]); W=np.clip(0.74*(L/m)**0.85,0,0.93)[...,None]*np.array([1.0,0.995,0.97])
    out=rgb*(1-k[...,None])+W*k[...,None]
    return Image.fromarray((np.dstack([out,a[...,3]])*255).astype('uint8'))
def body_r(w,h):
    y,x=np.mgrid[0:h,0:w]/w
    hands=((y>0.842)&((x<0.25)|(x>0.752)))
    return ~hands
def head_r(w,h):
    y,x=np.mgrid[0:h,0:w]/w
    return ((x>0.125)&(y>0.565)&(x<0.345)&(y<0.86))|((x>0.315)&(y>0.70))|((x>0.70)&(y>0.545))|((x>0.86)&(y>0.545))
b=white(Image.open(S+'body_color.png'),body_r,[(0.11,0.50,0.18,0.548),(0.815,0.495,0.885,0.56)]); b.save(T+'body_color.png')
g=white(Image.open(S+'head_color.png'),head_r); g.save(T+'head_color.png')
c=Image.new('RGB',(1200,600),(90,90,90)); 
for i,q in enumerate((g,b)): q=q.resize((600,600)); c.paste(q.convert('RGB'),(i*600,0))
c.save('../qc/hb.jpg')
