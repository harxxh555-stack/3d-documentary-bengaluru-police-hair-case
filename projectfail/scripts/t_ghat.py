import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from fail_sets import *
import time, resource
view=sys.argv[-1]; t0=time.time()
s=setup_ch(res=0.32,spp=8,frame_end=2,exp=0.15); coll=s.collection; s.render.use_motion_blur=False
day_m(); rd=ghat(coll); D=car(coll); S=lambda f: 4.0; drive_road(D,rd,1,S)
cam=C.camera('Cam',lens=24); cam.data.clip_end=6000
P0,T0={'chase':(rd.p(-8,2.2,5.6),rd.p(12,2.6,0.0)),'front':(rd.p(15,-2.2,1.2),rd.p(3,0.2,1.6)),'valley':(rd.p(8,17,4.0),rd.p(3.5,0,0.6)),'top':(rd.p(6,3.0,16),rd.p(6.2,1.8,0))}[view]
cam.location=P0; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(T0-P0).to_track_quat('-Z','Y'); s.camera=cam
s.render.image_settings.file_format='JPEG'; s.render.filepath='/home/user/projectfail/qc/g_%s.jpg'%view; tb=time.time(); bpy.ops.render.render(write_still=True)
print('VIEW',view,'build %.0f render %.0f ram %.1f GB'%(tb-t0,time.time()-tb,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True)
