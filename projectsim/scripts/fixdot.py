"""fill the pin-hole in the green badge of D3 (dark speck enclosed by bright green)"""
import numpy as np; from PIL import Image; from scipy import ndimage as nd
S='/home/user/projectsim/logs/D3_orig/%04d.jpg'; D='/home/user/projectsim/renders/frames/D3/%04d.jpg'
for k in range(1,60):
    a=np.asarray(Image.open(S%k).convert('RGB')).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]; gr=(g-r>30)&(g>150)&(g-b>12); gr[:520]=0
    l,n=nd.label(gr); 
    if not n: continue
    sz=nd.sum(gr,l,range(1,n+1)); j=int(np.argmax(sz))+1
    if sz[j-1]<8000: continue
    y,x=nd.find_objects(l)[j-1]; cx,cy=(x.start+x.stop)/2,(y.start+y.stop)/2; R=(x.stop-x.start)*.09; yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; d=np.hypot(xx-cx,yy-cy)
    ref=np.median(a[l==j],0); m=(d<R)&(g<ref[1]-10); c=int(m.sum())
    if 0<c<600:
        m=nd.binary_dilation(m,iterations=2); ok=(l==j)&~m; w=nd.gaussian_filter(ok.astype(float),6)+1e-6; o=a.astype(float).copy(); s=nd.gaussian_filter(m.astype(float),.7)
        for ch in range(3): f=nd.gaussian_filter(a[...,ch]*ok.astype(float),6)/w; o[...,ch]=a[...,ch]*(1-np.clip(s*1.4,0,1))+f*np.clip(s*1.4,0,1)
        Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(D%k,quality=96)
    print(k,(round(cx),round(cy)),c,end=' | ')
