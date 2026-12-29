"""V2 S11 court (130 f): judge at the bench writes; Sonu in the dock with the lady constable; advocate addresses the bench.
s11a 1-64 wide push from the gallery; s11b 65-130 the judge writing."""
import sys, math
sys.path.insert(0, '/home/user/project/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
import bpy
from lib import common as C, sets as S
import rb

C.reset()
N = 130
s = C.setup_render(res_scale=0.6667, samples=10, frame_start=1, frame_end=N)
s.view_settings.exposure = -0.2
s.render.use_motion_blur = False
coll, _ = S.courtroom()
cast = C.collection('CAST')
judge = rb.Char('judge', cast); sonu = rb.Char('sonu', cast); lady = rb.Char('lady', cast); law = rb.Char('lawyer', cast)
a = C.args()
J = (0.0, float(a.get('jy', 4.45)))
judge.place(1, J, 0, z=0.9 + float(a.get('jz', 0.0)))       # faces the court (-y)
judge.play('m_sit_table_idle_neutral_01', 1, N, blend=1)
rb.pose_add(judge, 1, {'Spine1': (12, 0, 0), 'Head': (20, 0, 0)}, ramp=1)
rb.pose_add(judge, 70, {'Spine1': (14, 0, 0), 'Head': (24, 0, -4)}, ramp=20)
judge.face(1, 'stern', w=0.5); judge.blinks(1, N, seed=5)
pen = C.cyl('pen', 0.006, 0.14, (0, 0, 0), C.mat('pen_black', (0.02, 0.02, 0.03), rough=0.3, coat=0.5), None, verts=10)
rb.hold(judge, pen, 'R', offset=(0.0, 0.03, -0.01), rot=(70, 0, 0))
C.box('order_paper', (0.21, 0.30, 0.002), (0.10, 3.9, 1.757), C.mat('paper', (0.95, 0.94, 0.9), rough=0.8), coll)

D = (3.2, 1.05)
sonu.place(1, D, 0, z=0.25); sonu.face_dir(1, J, 1)
sonu.play('f_idle_nervous_01', 1, N, blend=1)
rb.pose_add(sonu, 1, {'Head': (14, 0, 0)}, ramp=1); rb.pose_add(sonu, 60, {'Head': (6, 0, -8)}, ramp=14); rb.pose_add(sonu, 110, {'Head': (18, 0, 0)}, ramp=14)
sonu.face(1, 'sad'); sonu.blinks(1, N, seed=2)
LP = (2.15, 1.2)
lady.place(1, LP, 0); lady.face_dir(1, J, 1)
lady.play('f_idle_neutral_02', 1, N, blend=1); lady.face(1, 'stern', w=0.5); lady.blinks(1, N, seed=7)
lady.face_dir(45, D, 12); lady.face_dir(85, J, 12)
LW = (1.25, 0.25)
law.place(1, LW, 0); law.face_dir(1, J, 1)
law.play('m_gestic_presentation_right_01', 1, 75, blend=1); law.talk(4, 62, 0.6, seed=8)
law.play('m_idle_neutral_01', 75, N - 74, blend=12)
law.blinks(1, N, seed=9)
for c in (judge, sonu, lady, law):
    rb.finalize(c)

camA = C.camera('court_A', lens=38)
C.cam_path(camA, [(1, (4.25, -0.75, 2.15), (1.3, 4.0, 1.75)), (64, (3.95, -0.1, 2.05), (1.0, 4.1, 1.8))], kind='inout')
camB = C.camera('court_B', lens=40)
C.cam_path(camB, [(65, (0.85, 2.75, 2.35), (-0.05, 4.05, 1.9)), (130, (0.6, 3.0, 2.3), (-0.05, 4.05, 1.88))], kind='inout')
C.run_segments([('s11a', 1, 64, camA), ('s11b', 65, N, camB)], a.get('out', '/home/user/project/renders_v2/frames'))
