import sys, math
sys.path.insert(0, '/home/user/projectks/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
from kslib import *
import rb
C.reset()
s = C.setup_render(res_scale=0.5, samples=16, frame_start=1, frame_end=60)
C.sky_world(sun_elev=30, sun_rot=160, strength=0.6)
coll = C.collection('CAST')
roles = ['byst2', 'guest', 'tman', 'jeweller', 'employee', 'cop2']
for i, r in enumerate(roles):
    ch = rb.Char(r, coll, name=r + 'x'); ch.place(1, ((i - 2.5) * 0.9, 0), 0)
    ch.play('m_idle_neutral_01', 1, 60)
cam = C.camera('cam', lens=35)
cam.location = (0, -8.5, 1.3); cam.rotation_euler = look_euler(Vector((0, -8.5, 1.3)), Vector((0, 0, 1.0)))
s.camera = cam
s.render.resolution_x = 1600; s.render.resolution_y = 900; s.render.resolution_percentage = 60
s.frame_set(20); s.render.filepath = '/home/user/projectks/v2/qc/cast.jpg'
bpy.ops.render.render(write_still=True)
