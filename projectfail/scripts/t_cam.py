"""look at one frame of a shot from any cameras, no scenery.  t_cam.py SHOT FRAME "x,y,z>tx,ty,tz,lens" ... [full]"""
import sys
A_=sys.argv[1:]; full='full' in A_; A_=[a for a in A_ if a!='full']; sys.argv=['x','--','shot='+A_[0]]+([] if full else ['nos'])
import fail_base; from fail_base import *
def rr(s_,cam,*a,**k):
    f=int(A_[1]); s_.frame_set(f); s_.render.use_motion_blur=False; s_.render.resolution_percentage=30; s_.cycles.samples=10; s_.render.image_settings.file_format='JPEG'; c=C.camera('tc',lens=30); c.data.clip_start=0.008; c.data.clip_end=3000; c.data.dof.use_dof=False; c.rotation_mode='QUATERNION'; s_.camera=c
    for i,q in enumerate(A_[2:]):
        P,T_=q.split('>'); P=Vector([float(x) for x in P.split(',')]); T_=[float(x) for x in T_.split(',')]; c.data.lens=T_[3]; T_=Vector(T_[:3]); c.location=P; c.rotation_quaternion=(T_-P).to_track_quat('-Z','Y'); s_.render.filepath='/home/user/projectfail/renders/t/probe_cam_%s/%d.jpg'%(A_[0],i); bpy.ops.render.render(write_still=True)
fail_base.render_shot=rr
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fs','exec'),{'__name__':'x'})
