"""look test of the far hills only.  t_hills.py VARIANT"""
import sys
VAR=sys.argv[1]; sys.argv=['x','--','shot=H4']
import fail_sets
from fail_base import *
day_m(0.9,4.6,(-47,0,30)); rd=ghat(coll,s0=-30,s1=60,gap=(14.5,3.4))
s.render.use_motion_blur=False; s.render.resolution_percentage=40; s.cycles.samples=12; s.render.image_settings.file_format='JPEG'
cam=cam_new(31); cam.data.clip_end=6000; cam.rotation_mode='QUATERNION'; s.camera=cam
for i,(P,T_) in enumerate(((rd.p(6.0,-0.2,3.0),rd.p(14.0,2.2,0.3)),(rd.p(8,-3,3.9),rd.p(15,5.6,-1.0)))):
    cam.location=P; cam.rotation_quaternion=(Vector(T_)-Vector(P)).to_track_quat('-Z','Y'); s.render.filepath='/home/user/projectfail/renders/t/probe_hill_%s/%d.jpg'%(VAR,i); bpy.ops.render.render(write_still=True)
