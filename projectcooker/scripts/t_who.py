"""who looks right as the cook: three women, head and shoulders"""
import sys
sys.argv=['x','--','shot=E1','out=/home/user/projectcooker/renders/t']
sys.path.insert(0,'/home/user/projectsim/scripts')
from sim_base import *
room('home'); folk_light(1,1,1); cam=cam_new(50)
for i,r in enumerate(['lady','recep','twoman']):
    try: h=man(((i-1)*.62,0),0,clip='f_idle_neutral_01',name='w%d'%i,role=r,hair=False); print('OK',r,h.arm.dimensions)
    except Exception as e: print('ERR',r,repr(e)[:200])
cam.location=(0,-2.5,1.45); cam.rotation_euler=(Vector((0,0,1.32))-cam.location).to_track_quat('-Z','Y').to_euler(); s.camera=cam
s.render.resolution_x=1000; s.render.resolution_y=640; s.render.resolution_percentage=100; s.cycles.samples=16; s.frame_set(4)
for f in list(POST): 
    f()
s.render.filepath='/home/user/projectcooker/qc/who.jpg'; s.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
