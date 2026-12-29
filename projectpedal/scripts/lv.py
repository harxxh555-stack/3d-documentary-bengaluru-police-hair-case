import soundfile as sf,numpy as np
R='/home/user/projectpedal/audio/stems/'; v=sf.read(R+'vo.wav')[0].mean(1)*2.4; a=sf.read(R+'amb.wav')[0].mean(1)*1.3; f=sf.read(R+'fx.wav')[0].mean(1)*0.8; n=min(map(len,(v,a,f))); b=a[:n]+f[:n]
d=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-6)
print([ (t, round(d(v[t*48000:(t+1)*48000])-d(b[t*48000:(t+1)*48000]))) for t in range(n//48000)])
