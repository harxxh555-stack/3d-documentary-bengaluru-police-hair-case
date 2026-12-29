import soundfile as sf, numpy as np
D='/home/user/projecttyre/audio/stems/'; A={k:sf.read(D+k+'.wav')[0] for k in('vo','amb','fx')}; sr=48000; r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
bad=[]
for i in range(0,33*2+1):
    s=slice(int(i*sr/2),int((i+1)*sr/2)); v=r(A['vo'][s]*2.4); e=r(A['amb'][s]*1.3+A['fx'][s]*.8); print('%.1f:%d/%d'%(i/2,v,e),end='  '); 
    if v>-40 and v-e<6: bad.append((i/2,round(v-e,1)))
print('\nvoice less than 6 dB above effects:',bad)
