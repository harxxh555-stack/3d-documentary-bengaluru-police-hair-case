import soundfile as sf,numpy as np,glob,os
for f in sorted(glob.glob('/home/user/projectcrow/audio/es/*.wav')):
    x,sr=sf.read(f); m=np.abs(x).mean(1); h=480; e=np.array([m[i:i+h].mean() for i in range(0,len(m)-h,h)]); pk=e.max(); th=pk*0.18; on=[]; last=-99
    for i in range(1,len(e)):
        if e[i]>th and e[max(0,i-4):i].mean()<th*0.5 and i-last>12: on.append((round(i/100,2),round(float(e[i:i+15].max()/pk),2))); last=i
    print(os.path.basename(f),'%.2fs'%(len(x)/sr),'peak at %.2f'%(e.argmax()/100),on[:16])
