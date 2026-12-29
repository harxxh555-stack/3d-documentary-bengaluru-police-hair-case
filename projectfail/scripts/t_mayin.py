import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from cars import *
view=sys.argv[1]
s=setup_ch(res=0.42,spp=16,frame_end=2,exp=0.4); coll=s.collection; s.render.use_motion_blur=False
kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky', strength=1.0, rot=100)
M=maybach_car(coll)
if view=='probe':
    for o in M['obs']:
        if o.type!='MESH': continue
        b=[(round(min(v.co[k] for v in o.data.vertices),2),round(max(v.co[k] for v in o.data.vertices),2)) for k in range(3)]; print('OB',o.name,o.get('grp'),b,len(o.data.polygons),[ (m.material.name[:26] if m.material else None) for m in o.material_slots])
    sys.exit()
cam=C.camera('Cam',lens=22); cam.data.clip_start=0.01; P0,T0,L={'in1':((-0.55,0.0,1.22),(1.2,0.0,0.80),18),'in2':((-0.10,-0.42,1.20),(0.9,0.42,0.72),20),'hi':((4.2,3.2,3.4),(0,0,0.6),40),'side':((0.4,7.2,1.25),(0,0,0.7),44)}[view]
cam.location=P0; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(Vector(T0)-Vector(P0)).to_track_quat('-Z','Y'); s.camera=cam; cam.data.lens=L
if view in('hi','side'): C.box('g',(40,40,0.05),(0,0,-0.025),C.mat('g',(0.35,0.36,0.38),rough=0.9),coll)
s.render.image_settings.file_format='JPEG'; s.render.filepath='/home/user/projectfail/qc/mi_%s.jpg'%view; bpy.ops.render.render(write_still=True)
