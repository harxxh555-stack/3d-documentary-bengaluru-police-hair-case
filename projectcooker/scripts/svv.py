"""loudness of the voice and of everything else under each caption (dB rms, both from the raw mix stems)"""
import sys,numpy as np,soundfile as sf; sys.argv=['x']
import cook_compose as g
S='../audio/stems/'; import glob
D={p.split('/')[-1][:-4]:sf.read(p) for p in glob.glob(S+'*.wav')}
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-6); mono=lambda x:x.mean(1) if x.ndim>1 else x
from scipy.signal import butter,sosfilt
GN=dict(vo=2.4,fx=.8,amb=1.3); hp=butter(2,150,'hp',fs=48000,output='sos'); D={k:(sosfilt(hp,mono(x))*GN[k],sr) for k,(x,sr) in D.items()}; print({k:round(rms(x),1) for k,(x,sr) in D.items()})
for a,b,t in g.CW:
    v={k:rms(x[int(a*sr):int(b*sr)]) for k,(x,sr) in D.items()}; o=10*np.log10(sum(10**(v[k]/10) for k in v if k not in('vo','voice'))); q=v.get('vo',v.get('voice')); print('%5.2f %-20s vo %.1f  sfx %.1f  diff %.1f %s'%(a,t,q,o,q-o,'<<<' if q-o<3 else ''))
