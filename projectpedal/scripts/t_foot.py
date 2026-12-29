import sys; sys.path.insert(0,'/home/user/projectpedal/scripts')
from pedal_lib import *
s=setup_ch(res=0.5,spp=16,frame_end=4,exp=0.2); coll=s.collection; w=s.world
kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky',strength=0.5,rot=100)
footwell(coll); pr=lambda f:[0,0,1,1,1,1][min(5,int(f))]*1.0; fc=pedals(coll,3,press_a=pr)
def pose(f):
    A,p=ball_on(fc['acc'],f); return A,p,-4,0
right_foot(coll,3,pose)
foot_light()
s.render.use_motion_blur=False; s.view_settings.look='AgX - Medium High Contrast' if False else s.view_settings.look
for i,(c,t,l,f) in enumerate([((0.02,-0.30,0.30),(0.55,0.0,0.15),32,1),((0.62,-0.33,0.10),(0.50,0.0,0.12),24,2),((0.50,0.10,0.62),(0.56,0.02,0.10),30,1)]):
    cam=C.camera('c%d'%i,lens=l); cam.data.clip_start=0.01; cam.location=c; cam.rotation_euler=(Vector(t)-Vector(c)).to_track_quat('-Z','Y').to_euler(); s.camera=cam; s.frame_set(f); s.render.filepath='/home/user/projectpedal/qc/foot%d.jpg'%i; s.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
