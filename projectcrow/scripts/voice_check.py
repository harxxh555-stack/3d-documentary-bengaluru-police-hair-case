"""voice level against ducked effects in the speech band (300-4000 Hz)"""
import soundfile as sf, numpy as np
from scipy.signal import butter, sosfilt
R='/home/user/projectcrow/audio/stems/'; v,sr=sf.read(R+'vo.wav'); f,_=sf.read(R+'fx.wav'); a,_=sf.read(R+'amb.wav'); n=min(map(len,(v,f,a)))
q=butter(4,[300,4000],'band',fs=sr,output='sos'); V=sosfilt(q,v[:n].mean(1)*2.4); B=sosfilt(q,(f[:n]*0.8+a[:n]*1.3).mean(1)); w=sr//4; D=[]
for i in range(0,n-w,w):
    r=np.sqrt((V[i:i+w]**2).mean())
    if r>0.03: D.append((i/sr,20*np.log10(r/(np.sqrt((B[i:i+w]**2).mean())+1e-9))))
print('median %.1f dB'%np.median([d for _,d in D]),'below 6 dB:',[(t,round(float(d),1)) for t,d in D if d<6])
