import sys, math, time
sys.path.insert(0, '/home/user/projectks/v2/scripts')
from ks2lib import *
C.reset()
s = C.setup_render(res_scale=0.5, samples=10, frame_start=1, frame_end=10)
C.sky_world(sun_elev=35, sun_rot=150, strength=0.6)
coll = C.collection('SET')
C.plane('ground', 60, 60, (0, 0, 0), C.mat('g', (0.3, 0.3, 0.3), rough=0.8), coll)
a = fortuner('suvA', C.collection('A')); a['root'].location = (0, 2.2, 0)
b = fortuner('suvB', C.collection('B')); b['root'].location = (0, -2.2, 0)
crumple2_static(b, 0.62)
s.render.resolution_x = 1600; s.render.resolution_y = 900
cam = C.camera('cam', lens=35); s.camera = cam
for nm, p, t in (('front34', (8.5, -5.5, 2.0), (0.5, 0, 0.8)), ('side', (0.5, -13, 1.3), (0.2, 0, 0.9)), ('crushclose', (5.0, -4.6, 1.6), (1.8, -2.2, 0.9))):
    cam.location = p; cam.rotation_euler = look_euler(Vector(p), Vector(t))
    s.render.filepath = '/home/user/projectks/v2/qc/car_%s.jpg' % nm
    bpy.ops.render.render(write_still=True)
