"""Real-ESRGAN general-x4v3 (BSD-3) on CPU: 648x1152 -> x4 -> 1080x1920.  sr.py in_dir out_dir f0 f1"""
import sys, os, glob, torch, torch.nn as nn, torch.nn.functional as F, numpy as np, time
from PIL import Image
torch.set_num_threads(int(os.environ.get('NT', '4')))
class Net(nn.Module):
    def __init__(s, nf=64, nc=32):
        super().__init__(); b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b.append(nn.Conv2d(nf,48,3,1,1)); s.body=nn.ModuleList(b); s.up=nn.PixelShuffle(4)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+F.interpolate(x,scale_factor=4,mode='nearest')
W='/home/user/tools3d/weights/sr/'
a=torch.load(W+'realesr-general-x4v3.pth',map_location='cpu',weights_only=True)['params']
b=torch.load(W+'realesr-general-wdn-x4v3.pth',map_location='cpu',weights_only=True)['params']
dn=float(os.environ.get('DN','0.5')); net=Net(); net.load_state_dict({k:a[k]*dn+b[k]*(1-dn) for k in a}); net.eval().to(memory_format=torch.channels_last)
i,o,f0,f1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(o,exist_ok=True)
mix=float(os.environ.get('MIX','0.8'))      # keep some of the original so skin/walls don't go plastic
for f in range(f0,f1+1):
    p=f'{i}/{f:04d}.jpg'; q=f'{o}/{f:04d}.jpg'
    if os.path.exists(q) or not os.path.exists(p): continue
    t=time.time(); im=Image.open(p).convert('RGB'); x=torch.from_numpy(np.asarray(im).copy()).permute(2,0,1)[None].float()/255
    with torch.inference_mode(), torch.autocast('cpu',dtype=torch.bfloat16): y=net(x.to(memory_format=torch.channels_last))
    y=Image.fromarray((y[0].float().clamp(0,1).permute(1,2,0).numpy()*255+.5).astype('uint8')).resize((1080,1920),Image.LANCZOS)
    Image.blend(im.resize((1080,1920),Image.LANCZOS),y,mix).save(q+'.tmp','JPEG',quality=95); os.replace(q+'.tmp',q); print(q,round(time.time()-t,1),flush=True)
