import sys, math, time
sys.path.insert(0, '/home/user/projectks/v2/scripts')
from ks2lib import *
C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=10)
s.view_settings.exposure = 0.3
w = hdri_world('rogland_clear_night', 0.03, rot=200)
fog_world(bpy.context.scene.world, density=float(C.args().get('fog', 0.02)))
coll = C.collection('SET')
highway(coll, length=200, x0=-100, lamps=(-90, 90, 45), trees=False)
side_lamp(coll, 3)
a = fortuner('suvA', C.collection('A')); a['root'].location = (0, 1.9, 0)
b = fortuner('suvB', C.collection('B')); b['root'].location = (-7, 1.9, 0)
crumple2_static(b, 0.62)
cam = C.camera('cam', lens=30)
p = Vector((6.5, -2.5, 1.4)); cam.location = p; cam.rotation_euler = look_euler(p, Vector((-2.5, 1.9, 0.8)))
s.camera = cam
s.frame_set(5)
t = time.time()
s.render.filepath = '/home/user/projectks/v2/qc/t_car.jpg'
bpy.ops.render.render(write_still=True)
print('TIME', time.time() - t)
