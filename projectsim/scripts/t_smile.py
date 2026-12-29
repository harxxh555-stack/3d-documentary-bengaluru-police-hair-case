import sys; sys.path.insert(0,'/home/user/projectsim/scripts')
from sim_base import *
role=A.get('role','pedhero'); room(); folk_light(); h=seat(role,bend=(4,0,0),look_=-.1); kb=h.face_mesh.data.shape_keys.key_blocks
if role=='pedhero': print([k.name for k in kb if 'Mouth' in k.name or 'Cheek' in k.name or 'smile' in k.name.lower()]); print('sl',[ (k.name,k.slider_max) for k in kb if 'Smile' in k.name])
V=[(0,0,0,0),(1.8,.8,.35,.06),(2.6,1,.6,.12),(1.0,.8,.2,.10)]
for i,(sm_,ck,up,jo) in enumerate(V): hu.act(h,1+i*12,ramp=8 if i else 1,MouthSmile=sm_,CheekSquint=ck,MouthUpperUp=up,JawOpen=jo,EyeSquint=ck*.4)
for f,v in ((1,0),(30,0),(38,1.0)): kb['HB_07_MouthSmile'].value=v; kb['HB_07_MouthSmile'].keyframe_insert('value',frame=f)
cam=cam_new(100); cam_on(cam,lambda u:(-.15,-1.3,1.5),lambda u:(0,-.28,1.50)); go(cam)
