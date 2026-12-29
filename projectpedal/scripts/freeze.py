"""per-frame motion of a video, ignoring the caption band: python3 freeze.py video"""
import sys, subprocess, numpy as np
from pedal_edl import EDL, FPS
v=sys.argv[1]; w,h=216,384
raw=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',v,'-vf','scale=%d:%d'%(w,h),'-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.uint8).reshape(-1,h,w).astype(np.float32); a[:,int(h*.70):int(h*.83)]=0
d=np.r_[99,np.abs(np.diff(a,axis=0)).mean((1,2))]; print('frames',len(a))
for nm,s,e,*_ in EDL:
    i,j=round(s*FPS),round(e*FPS); x=d[i+1:j]; fz=[k+2 for k in range(len(x)) if x[k]<0.35]
    print('%-4s %5.2f-%5.2f med %5.2f min %5.2f still frames %d/%d %s'%(nm,s,e,np.median(x),x.min(),len(fz),j-i,fz if len(fz)<16 else str(fz[:6])+'...'))
