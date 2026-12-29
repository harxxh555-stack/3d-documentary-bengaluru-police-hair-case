import sys; sys.path.insert(0, '/home/user/projectcoal/scripts')
from coal_lib import *
A = parse_args()
s = setup(res=float(A.get('res', 0.35)), spp=int(A.get('spp', 8)), frame_end=10)
coll = bpy.context.scene.collection
g = gallery(coll, L=40.0)
mine_tub('tub1', coll, 9.0)
m1 = worker(coll, 'byst1', 'm1', (0.5, 6.0), 200, 'miner')
m2 = worker(coll, 'guest', 'm2', (-0.6, 6.6), 150, 'super')
m3 = worker(coll, 'cop2', 'm3', (0.9, 7.6), 120, 'rescue')
for ch in (m1, m2, m3):
    rb.finalize(ch)
cam = C.camera('Cam', lens=24); cam.data.clip_start = 0.02
cam.location = (0.2, 3.9, 1.7); cam.rotation_euler = C.look_rot((0.2, 3.9, 1.7), (0.0, 7.0, 1.4)); cam.data.lens = 50
C.point('fill', (0.0, 3.0, 2.6), 30, color=(0.8, 0.85, 1.0), radius=0.3)
s.frame_set(5)
render_shot(s, cam, 'gt', 1, dict(A, out='/home/user/projectcoal/renders/frames'), f0=5)
