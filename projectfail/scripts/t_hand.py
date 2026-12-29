"""close look at a hand on a control, no scenery.  t_hand.py lever|gear|key|point FRAME"""
import sys
W_=sys.argv[1]; FR=int(sys.argv[2]); sys.argv=['x','--','shot=H3']
from fail_base import *
day(0.9,3.0); s.render.use_motion_blur=False
if W_=='lever':
    ang=lambda f: 9 if f<8 else 50; c=cab(hb=ang); T,FD,PN,el=lever_hand(c['hb']); h=driver(lh=dict(T=T,FD=FD,PN=PN,ks={1:(1.02,0.9)},el=el)); q=lambda: c['hb'](FR)[0]
face_light(); 
for i,ch in enumerate(chars): hu.alive(ch,F,seed=i+3); rb.finalize(ch); ad=ch.arm.animation_data; ad.action=ad.action or bpy.data.actions.get(ch.arm.name+'Action')
[fn() for fn in POST]
s.frame_set(FR); bpy.context.view_layer.update(); p,up,dr=c['hb'](FR); a=h.arm
for n in ('Hand','Finger1','Finger11','Finger12','Finger2','Finger21','Finger22','Finger4','Finger41','Finger0','Finger01','Finger02'):
    b=a.pose.bones['Bip01 L '+n]; w=a.matrix_world@b.head; r=w-HBP; al=r.dot(dr); perp=r-dr*al; print('J',n,'along %.3f'%al,'up %.3f'%perp.dot(up),'left %.3f'%perp.y)
VW=[((0.02,0.72,0.72),26),((-0.05,0.37,1.05),30),((0.22,0.45,0.66),28)]; C.area('hl',(0.1,0.7,1.05),0.3,8,target=p)
s.render.resolution_percentage=28; s.cycles.samples=10; s.render.image_settings.file_format='JPEG'
cam=C.camera('tc',lens=30); cam.data.clip_start=0.01; cam.data.dof.use_dof=False; cam.rotation_mode='QUATERNION'; s.camera=cam
for i,(P,l) in enumerate(VW):
    cam.data.lens=l; cam.location=P; cam.rotation_quaternion=(p-Vector(P)).to_track_quat('-Z','Y'); s.render.filepath='/home/user/projectfail/renders/t/probe_hand_%s/%d.jpg'%(W_,i); bpy.ops.render.render(write_still=True)
