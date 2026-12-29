import sys; sys.path.insert(0,'/home/user/projectpedal/scripts')
from pedal_sets import *
s=setup_ch(res=0.5,spp=6,frame_end=1); s.render.resolution_x=1800; s.render.resolution_y=900; s.render.resolution_percentage=60; coll=s.collection
kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky',strength=0.9,rot=100); l=bpy.data.lights.new('sun','SUN'); l.energy=3.4; o=bpy.data.objects.new('sun',l); coll.objects.link(o); o.rotation_euler=(math.radians(50),0,math.radians(-30))
PHD='/home/user/assets_src/polyhaven/'
x=0
for i,sl in enumerate(['mountainside','rock_face_01','rock_face_02','namaqualand_cliff_02','boulder_01','rock_moss_set_01','shrub_03','shrub_04','island_tree_02','tree_small_02']):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PHD+'models/%s/%s.gltf'%(sl,sl)); n=[q for q in bpy.data.objects if q not in b]; bpy.context.view_layer.update()
    P_=[q.matrix_world@Vector(c) for q in n if q.type=='MESH' for c in q.bound_box]; lo=Vector([min(p[k] for p in P_) for k in range(3)]); hi=Vector([max(p[k] for p in P_) for k in range(3)]); d=hi-lo
    print('ASSET',sl,[round(v,2) for v in d],'polys',sum(len(q.data.polygons) for q in n if q.type=='MESH'),'objs',len(n),flush=True)
    k=2.0/max(d); e=new_empty('r'+sl,coll); 
    for q in n:
        if q.parent is None: q.parent=e
    e.scale=(k,k,k); c=(lo+hi)/2; e.location=(-(c.x)*k+(i%5)*2.3, -(c.y)*k+(0 if i<5 else -2.6), -lo.z*k)
C.box('g',(40,40,0.05),(0,0,-0.03),C.mat('g',(0.35,0.36,0.38),rough=0.9),coll)
cam=C.camera('Cam',lens=34); cam.location=(4.6,-10.5,5.2); t=Vector((4.6,-1.2,0.6)); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(t-cam.location).to_track_quat('-Z','Y'); s.camera=cam; s.render.use_motion_blur=False
s.render.image_settings.file_format='JPEG'; s.render.filepath='/home/user/projectfail/qc/assets.jpg'; bpy.ops.render.render(write_still=True)
