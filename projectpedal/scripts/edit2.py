import cv2, numpy as np
D='/home/user/project/v2/assets/characters/pedhero/'; a=cv2.imread(D+'body_color_a.png'); o=cv2.imread(D+'body_color.png'); y=int(a.shape[0]*0.69); o[y:]=a[y:]; cv2.imwrite(D+'body_color.png',o)
s=open('pedal_shots.py').read()
s=s.replace("seed=3, dx=0.0):","seed=3, dx=0.0, tx=None):").replace("Vector(T_(u)) + Vector((dx, 0, 0)); d","Vector(T_(u)) + Vector((dx if tx is None else tx, 0, 0)); d")
for sh,v in (('P3',0.02),('P10',0.11),('P15',0.07),('P23',0.03)):
    i=s.index("elif SHOT == '%s'"%sh); j=s.index("dx=0.20)",i); s=s[:j]+"dx=%.2f, tx=0.20)"%v+s[j+8:]
s=s.replace("(0.24 - 0.10 * sm(u), 0.20 - 0.10 * u, 0.80 + 0.14 * sm(u))","(0.27 - 0.14 * sm(u), 0.24 - 0.16 * u, 0.98 + 0.08 * sm(u))")
s=s.replace("C.color_world((0.16, 0.42, 0.62), 1.0); C.box('bgd', (0.1, 6, 6), (-2.2, 0, 0), C.mat('bgd', (0.10, 0.36, 0.58), rough=0.9), coll, rot=(0, math.radians(-25), 0))","C.color_world((0.20, 0.50, 0.72), 1.15); C.area('st1', (0.1, -1.3, 1.1), 1.0, 45, target=(0.05, 0, 0.03)); C.area('st2', (1.0, 0.1, 0.9), 0.6, 18, target=(0.10, 0, 0.05))")
s=s.replace("k = track_keys({0.0: (-0.10, -0.66, 0.16)","k = track_keys({0.0: (0.02, -0.46, 0.16)").replace("t = track_keys({0.0: (0.02, 0, 0.0), 0.45","t = track_keys({0.0: (0.045, 0, 0.02), 0.45")
open('pedal_shots.py','w').write(s)
q=open('pedal_sets.py').read()
q=q.replace("C.mat('bd_face', (0.46, 0.45, 0.44), rough=0.20, metal=1.0)","C.mat('bd_face', (0.66, 0.66, 0.67), rough=0.34, metal=0.65)").replace("C.mat('bd_iron', (0.42, 0.41, 0.40), rough=0.22, metal=1.0)","C.mat('bd_iron', (0.50, 0.50, 0.51), rough=0.4, metal=0.5)").replace("C.mat('bd_hat', (0.10, 0.10, 0.11)","C.mat('bd_hat', (0.17, 0.18, 0.20)")
open('pedal_sets.py','w').write(q)
