"""look at the GLS from several sides, raw colours"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from fail_sets import *
A=parse_args(); V=A.get('v','0,1,2').split(',')
s=setup_ch(res=0.5,spp=int(A.get('spp',10)),frame_end=1,exp=0.0); s.render.resolution_x=1080; s.render.resolution_y=1080; coll=s.collection
with bpy.data.libraries.load(AS+'gls_ready.blend',link=False) as (a,b): b.objects=list(a.objects)
obs=[o for o in b.objects if o]; [coll.objects.link(o) for o in obs]; day_m(0.9,4.0,(-48,0,60)); g=C.box('fl',(60,60,0.02),(0,0,-0.011),C.mat('fl',(0.25,0.26,0.28),rough=0.7),coll)
VW=dict(f34=((5.2,-3.6,1.5),(0.3,0,0.8),40),r34=((-5.6,3.4,1.7),(-0.3,0,0.8),40),side=((0,-9,1.2),(0,0,0.85),50),eye=((-0.42,0.36,1.33),(1.2,0.25,0.95),20),mid=((-0.75,0.0,1.45),(1.0,0.0,0.85),17),under=((3.8,-3.0,2.6),(0,0,0.5),36))
import os
for v in V:
    if v=='under':
        for o in obs:
            if o['grp'] in ('body','glass','cabin'): o.hide_render=True
    if v in ('eye','mid'):
        C.area('in',(0.2,0,1.5),0.6,12,target=(0.6,0,0.9))
    p,t,l=VW[v]; cam=C.camera('c_'+v,lens=l,dof_obj=None,fstop=8); cam.location=p; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); cam.data.clip_start=0.01; s.camera=cam; s.render.filepath='/home/user/projectfail/renders/t/gls/%s.jpg'%v; s.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True); print('OK',v,flush=True)
