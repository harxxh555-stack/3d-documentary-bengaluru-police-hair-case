"""GLS cabin, right-hand drive, lit.  t_glsin.py VIEW"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from cars import *
import time
view=sys.argv[1]; s=setup_ch(res=0.5,spp=12,frame_end=2,exp=0.2); coll=s.collection; s.render.use_motion_blur=False; s.cycles.max_bounces=6
day_m(1.0,4.2,(-47,0,-66)); G=gls_car(coll); g=C.box('fl',(80,80,0.02),(0,0,-0.011),C.mat('fl',(0.12,0.14,0.10),rough=0.9),coll)
C.area('in1',(0.15,0.0,1.62),0.7,16,color=(1,0.95,0.88),target=(0.7,-0.2,0.9)); C.area('in2',(0.1,-0.62,1.45),0.3,5,color=(1,0.95,0.88),target=(0.8,-0.5,0.95))
VW={'eye':((-0.05,-0.40,1.33),(0.9,-0.34,1.06),19),'pass':((0.12,0.30,1.36),(0.85,-0.42,1.0),21),'door':((0.42,-0.30,1.18),(0.85,-0.66,0.92),26),'low':((0.45,-0.42,0.98),(0.85,-0.60,0.90),24)}
p,t,l=VW[view]; cam=C.camera('Cam',lens=l); cam.data.clip_start=0.01; cam.data.clip_end=6000; cam.data.dof.use_dof=False; cam.location=p; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); s.camera=cam; s.frame_set(1)
s.render.image_settings.file_format='JPEG'; s.render.filepath='/home/user/projectfail/qc/gin_%s.jpg'%view; t0=time.time(); bpy.ops.render.render(write_still=True); print('VIEW',view,round(time.time()-t0))
