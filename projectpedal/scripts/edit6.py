import cv2, numpy as np
D='/home/user/project/v2/assets/characters/pedhero/'; a=cv2.imread(D+'head_color_a.png').astype(np.float32); h=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2HSV); m=((h[...,1]<95)&(h[...,2]>105)).astype(np.float32); n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); print([tuple(x) for x in st if x[4]>1500][:12]); 
v=(a*0.45).astype(np.uint8); v[m>0]=(255,255,255); cv2.imwrite('../qc/tex.jpg',cv2.resize(np.hstack([a.astype(np.uint8),v]),(1200,600)))
s=open('pedal_shots.py').read()
s=s.replace("def no_legs(","_act = hu.act\ndef _act2(ch, f, ramp=5, **k):\n    if ch.name == 'hero':                         # bigger, cartoon-size reactions\n        k = {a: v * (2.3 if a.startswith('EyeWide') else 1.9 if a.startswith('BrowOuterUp') else 1.6 if a == 'BrowInnerUp' else 1.0) for a, v in k.items()}\n    _act(ch, f, ramp=ramp, **k)\nhu.act = _act2\n\n\ndef big_face(ch):\n    for kb in ch.face_mesh.data.shape_keys.key_blocks:\n        if any(q in kb.name for q in ('EyeWide', 'BrowOuterUp', 'BrowInnerUp')):\n            kb.slider_max = 3.0\n\n\ndef no_legs(",1)
s=s.replace("chars.append(ch); LED.add('hero')","chars.append(ch); LED.add('hero'); big_face(ch)",1)
open('pedal_shots.py','w').write(s)
