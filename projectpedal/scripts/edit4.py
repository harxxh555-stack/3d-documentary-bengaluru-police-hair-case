import cv2, numpy as np, glob, os
D='/home/user/project/v2/assets/characters/pedhero/'; o=cv2.imread(D+'body_color.png'); h=cv2.cvtColor(o,cv2.COLOR_BGR2HSV); m=((h[...,0]<18)&(h[...,1]>70)&(h[...,1]<200)).astype(np.float32); Y=int(o.shape[0]*.70); m[:Y]=0; m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15))),(0,0),2)[...,None]; o=(o*(1-m)+o*np.array([0.62,0.66,0.72])*m).astype(np.uint8); cv2.imwrite(D+'body_color.png',o); cv2.imwrite('../qc/tex.jpg',cv2.resize(o,(500,500)))
for p in glob.glob('/home/user/projectchain/assets/**/pedhero_skin.png',recursive=True): os.rename(p,p.replace('.png','_a.png_old'))
s=open('pedal_shots.py').read()
s=s.replace("hu.upgrade(ch, hair=hair, sub=1, scalp=False, stubble=0.0)","hu.upgrade(ch, hair=hair, sub=1, scalp=True, stubble=0.0, col=(0.012, 0.009, 0.008))")
s=s.replace("0.55, 15 * k","0.55, 18 * k").replace("cam = cam_new(21); zcam(cam, lambda u: (0.20","C.area('fm', (0.10, -0.05, 0.92), 0.16, 2.2, color=(1, 0.93, 0.85), target=HEAD); cam = cam_new(21); zcam(cam, lambda u: (0.20")
s=s.replace("zcam(cam, k, t, 0.006, [(Ts, 0.05)], roll=lambda u: -4 + 4 * u)","zcam(cam, k, t, 0.006, [(Ts, 0.05)], roll=lambda u: -4 + 4 * u, lens=lambda u: 27 + 25 * sm((u - 0.3) / 0.7))")
open('pedal_shots.py','w').write(s)
q=open('pedal_sets.py').read(); q=q.replace("    body = new_empty(name + '_susp', coll)","    for o in list(D['root'].children) + list(coll.objects):\n        if o.name.startswith(name + '_headliner'):\n            o.hide_render = True\n    body = new_empty(name + '_susp', coll)").replace("C.mat('sh_in', (0.05, 0.045, 0.04), rough=0.5)","C.mat('sh_in', (0.20, 0.155, 0.11), rough=0.5)"); open('pedal_sets.py','w').write(q)
