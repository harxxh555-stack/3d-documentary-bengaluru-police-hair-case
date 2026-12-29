import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from cars import *
import time, resource
view,tone=sys.argv[1:3]; t0=time.time()
s=setup_ch(res=0.42,spp=10,frame_end=2,exp=0.15); coll=s.collection; s.render.use_motion_blur=False
day_m(); rd=ghat(coll); R=red_car(coll); M=maybach_car(coll,lo={'black':None,'gold':(0.46,0.36,0.23),'silver':(0.42,0.43,0.45)}[tone]); tc=time.time()
drive_road(R,rd,1,lambda f:9.0+f*0.45,lambda f:1.85); drive_road(M,rd,1,lambda f:8.2+f*0.45,lambda f:-1.75)
cam=C.camera('Cam',lens=30); cam.data.clip_end=6000
P0,T0,L={'front':(rd.p(17.5,0.4,1.15),rd.p(8,0.1,1.15),26),'mayf':(rd.p(14.2,-3.0,0.75),rd.p(9.0,-1.4,0.95),26),'side':(rd.p(8.6,-3.0,1.25)+Vector((0,-1.9,0.35)),rd.p(8.1,1.5,0.75),20),'rear':(rd.p(-0.5,-0.4,2.3),rd.p(12,0.3,0.4),24)}[view]
cam.data.lens=L; cam.location=P0; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(T0-P0).to_track_quat('-Z','Y'); s.camera=cam; s.frame_set(1)
s.render.image_settings.file_format='JPEG'; s.render.filepath='/home/user/projectfail/qc/two_%s_%s.jpg'%(view,tone); tb=time.time(); bpy.ops.render.render(write_still=True)
print('VIEW',view,tone,'build %.0f render %.0f ram %.1f GB'%(tb-t0,time.time()-tb,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True)
