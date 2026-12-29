import cv2, numpy as np
D='/home/user/project/v2/assets/characters/pedhero/'; o=cv2.imread(D+'head_color.png').astype(np.float32); a=cv2.imread(D+'head_color_a.png').astype(np.float32); r=(slice(1500,1840),slice(0,290)); q=a[r]; g=q.max(2,keepdims=True); k=np.clip((g-70)/40,0,1); k=cv2.GaussianBlur(k,(0,0),1.5)[...,None]; w=np.clip(g*1.9,0,245)*np.array([0.90,0.96,1.0]); o[r]=q*(1-k)+w*k; cv2.imwrite(D+'head_color.png',o.astype(np.uint8))
s=open('pedal_shots.py').read()
s=s.replace("C.area('fm', (0.10, -0.05, 0.92), 0.16, 2.2, color=(1, 0.93, 0.85), target=HEAD); ","")
s=s.replace("0.3, 12 * k, color=(0.60, 0.82, 1.0), target=h)","0.3, 12 * k, color=(0.60, 0.82, 1.0), target=h); C.area('fm', (0.10, -0.05, 0.94), 0.16, 1.5 * k, color=(1, 0.93, 0.85), target=h + Vector((0, 0, 0.02)))")
s=s.replace("P3=0.1, P10=0.1, P15=0.1, P23=0.1","P3=0.2, P10=0.08, P15=0.2, P23=0.2, P4=0.2")
open('pedal_shots.py','w').write(s)
