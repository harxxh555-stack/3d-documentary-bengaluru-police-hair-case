"""true camera motion blur on the last frame of a shot (its render has none): python3 lastblur.py SH SHOT..."""
import sys,os,numpy as np; from PIL import Image; from scipy.ndimage import map_coordinates, median_filter, binary_dilation
sh=float(sys.argv[1]); shots=sys.argv[2:]; sys.argv=['x']; import fogpass as F
N=dict(x.split(':') for x in open('../logs/list.txt').read().split())
for s in shots:
    n=int(N[s]); c,D,m=F.unpack('../renders/raw/%s/%04d.raw'%(s,n)); m0=F.unpack('../renders/raw/%s/%04d.raw'%(s,n-1))[2]
    p='../renders/frames/%s/%04d.jpg'%(s,n); b='../renders/lastorig/%s_%04d.jpg'%(s,n); os.makedirs('../renders/lastorig',exist_ok=True)
    if not os.path.exists(b): os.system('cp %s %s'%(p,b))
    im=np.asarray(Image.open(b).convert('RGB')).astype(np.float32)/255; lin=im**2.2; H,W=D.shape; tx,ty=m['tan'][:2]; tx0,ty0=m0['tan'][:2]; M,M0=[np.array(q['cam'],np.float64) for q in (m,m0)]
    U=((np.arange(W)+.5)/W*2-1)[None]*tx*np.ones((H,1)); V=(1-(np.arange(H)+.5)/H*2)[:,None]*ty*np.ones((1,W)); d=np.stack([U,V,-np.ones_like(U)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True)
    Dm=median_filter(D,3); P=(d*np.minimum(Dm,3000)[...,None])@M[:3,:3].T+M[:3,3]; Q=(P-M0[:3,3])@M0[:3,:3]; zz=np.minimum(Q[...,2],-.05); x0=(Q[...,0]/-zz/tx0+1)/2*W-.5; y0=(1-Q[...,1]/-zz/ty0)/2*H-.5
    yy,xx=np.mgrid[0:H,0:W].astype(np.float64); fx,fy=xx-x0,yy-y0; car=np.zeros((H,W),bool)
    if m.get('z') is not None: car=binary_dilation(m['z']>0,iterations=2); fx[car]=0; fy[car]=0
    L=np.hypot(fx,fy); k=np.minimum(1,160/np.maximum(L,1e-6)); fx*=k; fy*=k; K=33; acc=0; wt=0; cf=car.astype(np.float32)
    for t in (np.arange(K)+.5)/K-.5:
        co=[yy+fy*t*sh,xx+fx*t*sh]; w=np.where(car,1,1-map_coordinates(cf,co,order=1,mode='nearest'))[...,None]+1e-4; acc=acc+w*np.stack([map_coordinates(lin[...,i],co,order=1,mode='nearest') for i in range(3)],-1); wt=wt+w
    o=(acc/wt)**(1/2.2); Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(p,quality=96); print(s,'max flow %.0f px, median road %.0f'%(L.max(),np.median(L[800:])))
