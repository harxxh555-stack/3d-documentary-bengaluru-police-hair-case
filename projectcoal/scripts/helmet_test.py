import sys; sys.path.insert(0, '/home/user/projectcoal/scripts')
from coal_lib import *
A = parse_args()
s = setup(res=0.5, spp=16, frame_end=40, exp=1.0)
coll = bpy.context.scene.collection
G = gallery(coll, L=20)
ch = [worker(coll, 'tmanc', 'a', (0.45, 6.0), 250, 'miner', clip='m_gestic_talk_excited_01', f_len=40),
      worker(coll, 'guest', 'b', (-0.5, 6.1), 100, 'super', clip='m_idle_neutral_01', f_len=40),
      worker(coll, 'cop2', 'c', (0.0, 7.2), 180, 'rescue', clip='m_idle_neutral_01', f_len=40)]
for c in ch: rb.finalize(c)
C.area('fill', (0.6, 4.0, 2.2), 1.5, 80, color=(1, 0.95, 0.9), target=(0, 6.2, 1.6))
cam = C.camera('Cam', lens=50); cam.location = (0.2, 3.6, 1.75); cam.rotation_euler = C.look_rot((0.2, 3.6, 1.75), (0.0, 6.4, 1.6))
s.camera = cam; s.frame_set(20); s.render.filepath = P + '/qc/helmet_test.jpg'; bpy.ops.render.render(write_still=True)
