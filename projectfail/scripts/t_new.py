"""still tests of the new cars on the mountain road.  t_new.py VIEW [spp]"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from cars import *
import time, resource
view=sys.argv[1]; t0=time.time()
s=setup_ch(res=float(sys.argv[3]) if len(sys.argv)>3 else 0.5,spp=int(sys.argv[2]) if len(sys.argv)>2 else 12,frame_end=2,exp=0.15); coll=s.collection; s.render.use_motion_blur=False
day_m(0.95,4.6,(-47,0,-66) if view in ('hero','grille') else (-50,0,-28)); rd=ghat(coll); cam=C.camera('Cam',lens=26); cam.data.clip_end=6000; cam.data.clip_start=0.02
if view.startswith('x'):
    X=xray_car(coll); drive_road(X,rd,1,lambda f:9.0+f*0.45,lambda f:1.2,yaw=lambda f:math.radians(-128))
else:
    G=gls_car(coll); M=maybach_car(coll,up=(0.012,0.012,0.014),lo=(0.40,0.41,0.43)); drive_road(G,rd,1,lambda f:9.0+f*0.45,lambda f:1.9); drive_road(M,rd,1,lambda f:4.4+f*0.45,lambda f:-1.75)
P0,T0,L={'front':(rd.p(16.2,0.9,1.05),rd.p(8,0.5,1.05),25),'rear':(rd.p(-0.8,0.6,1.9),rd.p(12,0.6,0.7),23),'hero':(rd.p(14.9,0.55,0.60),rd.p(9.8,1.15,1.22),25),'grille':(rd.p(14.3,3.35,0.60),rd.p(10.2,1.2,0.98),22),'x1':(rd.p(13.2,-2.2,1.35),rd.p(9.3,1.2,0.75),28),'x2':(rd.p(5.6,-1.6,3.6),rd.p(9.4,1.3,0.55),28)}[view]
cam.data.lens=L; cam.location=P0; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(T0-P0).to_track_quat('-Z','Y'); s.camera=cam; s.frame_set(1)
s.render.image_settings.file_format='JPEG'; s.render.filepath='/home/user/projectfail/qc/new_%s.jpg'%view; tb=time.time(); bpy.ops.render.render(write_still=True)
print('VIEW',view,'build %.0f render %.0f ram %.1f GB'%(tb-t0,time.time()-tb,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True)
