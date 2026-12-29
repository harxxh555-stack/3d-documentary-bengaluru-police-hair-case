import cv2, numpy as np, os, shutil
D='/home/user/project/v2/assets/characters/pedhero/'
if not os.path.exists(D+'head_color_a.png'): shutil.copy(D+'head_color.png',D+'head_color_a.png')
a=cv2.imread(D+'head_color_a.png').astype(np.float32); cv2.imwrite(D+'head_color.png',np.clip(a*np.array([0.66,0.76,0.86]),0,255).astype(np.uint8))
p=open('pedal_lib.py').read(); p=p.replace("; [B('cb_vis', (0.16, 0.34, 0.014), (0.03, y, 1.372), lt, 0.006, rot=(0, math.radians(14), 0)) for y in (0.0, 0.72)]",""); open('pedal_lib.py','w').write(p)
s=open('pedal_shots.py').read()
s=s.replace("0.55, 26 * k","0.55, 15 * k").replace("0.7, 9 * k, color=(0.80","0.7, 5 * k, color=(0.80").replace("0.3, 16 * k, color=(0.60","0.3, 12 * k, color=(0.60")
s=s.replace("EXP = dict(P8=0.0,","EXP = dict(P3=0.1, P10=0.1, P15=0.1, P23=0.1, P16=-0.05, P20=-0.05, P8=0.0,")
s=s.replace("1.0, 45, target=(0.05","1.0, 26, target=(0.05").replace("0.6, 18, target=(0.10","0.6, 9, target=(0.10").replace("size=0.0011, length=0.020","size=0.0006, length=0.013")
s=s.replace("0.45 + 0.25 * u), lambda u: (X(1","0.85 + 0.35 * u), lambda u: (X(1").replace("0.05 + 0.12 * u, 0.24), lambda u: (WX + 0.15","-0.25 + 0.12 * u, 0.42 + 0.25 * u), lambda u: (WX + 0.15").replace("1.15, 0.62)","1.15, 0.85)")
s=s.replace("JawOpen=0.85, MouthStretch=0.8, MouthFrown=0.4, NoseSneer=0.5)","JawOpen=0.72, MouthStretch=0.7, MouthFrown=0.3, NoseSneer=0.6, MouthUpperUp=0.9, MouthLowerDown=0.8)")
# hold expressions bigger and earlier
s=s.replace("hu.act(h, 5, ramp=3, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=0.42, MouthStretch=0.35)","hu.act(h, 4, ramp=3, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=0.6, MouthStretch=0.45, MouthLowerDown=0.5)")
open('pedal_shots.py','w').write(s)
