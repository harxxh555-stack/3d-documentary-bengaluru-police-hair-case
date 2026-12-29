import cv2,numpy as np,glob,os,shutil
R='/home/user/projectchain/renders/'; os.makedirs(R+'old/C12_a',exist_ok=True); tiles=[]
for i,f in enumerate(sorted(glob.glob(R+'frames/C12/*.jpg'))):
    o=R+'old/C12_a/'+os.path.basename(f)
    if not os.path.exists(o): shutil.copy(f,o)
    im=cv2.imread(o); u=i/54; x0,x1,y0,y1=70,185,130,320                 # search window at the roof edge
    w=im[y0:y1,x0:x1].astype(int); m=((w.min(2)>150)&(w.max(2)-w.min(2)<60)).astype('uint8'); n,l,st,c=cv2.connectedComponentsWithStats(m)
    cand=[k for k in range(1,n) if 12<st[k,4]<500 and st[k,2]<30 and st[k,3]<30]
    out=im.copy()
    if cand:
        k=max(cand,key=lambda k:st[k,4]); x,y,ww,hh=st[k,:4]; X0,X1=x0+x-9,x0+x+ww+14; Y0,Y1=y0+y-5,y0+y+hh+11; H=Y1-Y0
        edge=lambda r:X0+int(np.argmax(cv2.GaussianBlur(np.diff(im[r-1:r+2,X0:X1].astype(float).mean(0).sum(1)).reshape(1,-1),(5,1),0)))      # sky -> coach step
        e0,e1=edge(Y0-3),edge(Y1+3); src=im[Y1+2:Y1+2+H].copy(); es=edge(Y1+2+H//2)
        for r in range(H):
            e=e0+(e1-e0)*r/H; sh=e-es; row=cv2.warpAffine(src[r:r+1],np.float32([[1,0,sh],[0,1,0]]),(im.shape[1],1),borderMode=cv2.BORDER_REPLICATE); out[Y0+r,X0:X1]=row[0,X0:X1]
        P=out[Y0:Y1,X0:X1].astype(float); O=im[Y0:Y1,X0:X1].astype(float); hh_,ww_=P.shape[:2]
        top=im[Y0-3:Y0,X0:X0+6].reshape(-1,3).mean(0); bot=im[Y1:Y1+3,X0:X0+6].reshape(-1,3).mean(0); t_=np.linspace(0,1,hh_)[:,None,None]; P+=(top*(1-t_)+bot*t_)-P[:,:6].reshape(-1,3).mean(0)
        yy,xx=np.mgrid[0:hh_,0:ww_]; al=np.clip(np.minimum(np.minimum(xx,ww_-1-xx),np.minimum(yy,hh_-1-yy))/4.0,0,1)[...,None]; out[Y0:Y1,X0:X1]=np.clip(P*al+O*(1-al),0,255)
    else: print('NO BLOCK FOUND',i)
    cv2.imwrite(f,out,[cv2.IMWRITE_JPEG_QUALITY,95])
    if i%9==0: tiles.append(np.vstack([im[130:330,60:260],out[130:330,60:260]])); print(i,[tuple(int(v) for v in st[k]) for k in cand])
cv2.imwrite('/home/user/projectchain/qc/c12fix.jpg',np.hstack(tiles))
