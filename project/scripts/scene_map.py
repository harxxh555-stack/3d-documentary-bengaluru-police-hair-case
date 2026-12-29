"""S02a map (72 f): 3D India map, camera dives to a red Bengaluru pin."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import common as C, sets as S

C.reset()
N = 110
s = C.setup_render(frame_start=1, frame_end=N)
s.view_settings.exposure = -0.2
coll, D = S.india_map()
B = D['bengaluru']
C.color_world((0.05, 0.07, 0.11), 0.6)
C.sun(3.5, (38, 10, -35), (1.0, 0.96, 0.9))
fill = C.area('map_fill', (B.x - 4, B.y - 6, 8), 6, 1500, (0.7, 0.8, 1.0), target=(B.x, B.y, 0))
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'AREA':
        o.visible_camera = False; o.visible_glossy = False
sea = bpy.data.materials['map_sea'].node_tree.nodes['Principled BSDF']
sea.inputs['Roughness'].default_value = 0.75
if 'Coat Weight' in sea.inputs: sea.inputs['Coat Weight'].default_value = 0.0

red = C.mat('pin_red', (0.85, 0.06, 0.05), rough=0.25, coat=0.6, emit=(0.9, 0.05, 0.04), emit_strength=0.6)
white = C.mat('pin_white', (0.95, 0.95, 0.95), rough=0.3)
pin = bpy.data.objects.new('pin', None); coll.objects.link(pin)
head = C.sphere('pin_head', 0.16, (0, 0, 0.55), red, coll)
cone = C.cyl('pin_cone', 0.13, 0.42, (0, 0, 0.27), red, coll, verts=24, r2=0.005)
dot = C.sphere('pin_dot', 0.06, (0, -0.13, 0.58), white, coll)
for o in (head, cone, dot):
    o.parent = pin
cone.rotation_euler = (math.pi, 0, 0)
for f, z in ((1, 6.0), (28, 6.0), (38, B.z), (41, B.z + 0.12), (44, B.z)):
    pin.location = (B.x, B.y, z)
    pin.keyframe_insert('location', frame=f)
C.vis(pin, [(28, N)])
# pulse rings on landing
for i, f0 in enumerate((38, 50)):
    ring = C.cyl('pulse%d' % i, 0.5, 0.01, (B.x, B.y, B.z + 0.01), C.mat('pulse%d' % i, (1, 0.15, 0.1), emit=(1, 0.15, 0.1), emit_strength=4, alpha=0.8), coll, verts=48)
    for f, sc in ((f0, 0.2), (f0 + 18, 2.4)):
        ring.scale = (sc, sc, 1)
        ring.keyframe_insert('scale', frame=f)
    C.vis(ring, [(f0, f0 + 18)])
# camera: high top-down over India, dive & tilt to the pin
cam = C.camera('map_cam', lens=30)
C.cam_path(cam, [(1, (-0.3, -2.4, 19.0), (-0.4, -0.6, 0.0)), (30, (B.x + 0.2, B.y - 3.0, 9.0), (B.x, B.y, 0.3)),
                 (110, (B.x + 0.4, B.y - 1.7, 3.7), (B.x, B.y, 0.5))], kind='smooth')
C.run_segments([('s02a', 1, N, cam)], os.path.join(C.PROJECT, 'renders', 'frames'))
