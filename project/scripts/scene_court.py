"""S11 court (120 f): judge on the bench writes the order; Sonu in the dock with the lady constable; lawyer at the table.
Shot A 1-64 wide push from the gallery; shot B 65-120 the judge writing."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import common as C, sets as S, character as CH, props as P

C.reset()
N = 130
s = C.setup_render(frame_start=1, frame_end=N)
s.view_settings.exposure = -0.1
coll, _ = S.courtroom()
g = S.M()
cast = CH.CAST()
judge = CH.Character(cast['judge'])
sonu = CH.Character(cast['sonu'])
lady = CH.Character(cast['lady'])
law = CH.Character(cast['lawyer'])

# judge seated at the bench (dais top z=0.9, seat top z=1.40)
J = (0.0, 4.36)
judge.key('ground', 1, 0.9)
judge.place(1, J, 0)
judge.key('pelvis_off', 1, (0, 0.36, -0.31))
judge.key('spine_rot', 1, (14, 0, 0)); judge.key('head_rot', 1, (22, 0, 0)); judge.key('gaze', 1, (14, 0))
judge.pose_hand('L', 1, (0.20, -0.36, 0.88))
for f in range(1, N + 1, 6):
    k = (f // 6) % 4
    judge.pose_hand('R', f, (-0.10 + 0.025 * k, -0.44 + 0.01 * (k % 2), 0.885), 'inout')
judge.key('grip.R', 1, 0.75)
judge.key('head_rot', 70, (24, 0, -3)); judge.key('head_rot', 100, (18, 0, 4))
judge.key('brows', 1, -0.2)
pen = C.cyl('pen', 0.006, 0.14, (0, 0, 0), C.mat('pen_black', (0.02, 0.02, 0.03), rough=0.3, coat=0.5), None, verts=10)
CH.hold_prop(judge, pen, 'R', offset=(0.0, -0.04, -0.01), rot=(math.radians(70), 0, 0))
paper = C.box('order_paper', (0.21, 0.30, 0.002), (0.10, 3.88, 1.757), C.mat('paper', (0.95, 0.94, 0.9), rough=0.8), coll)

# Sonu in the dock, facing the bench; lady constable beside the dock
D = (3.2, 1.05)
sonu.key('ground', 1, 0.25)
sonu.place(1, D, CH.facing(D, J))
sonu.pose_hand('L', 1, 'front_low'); sonu.pose_hand('R', 1, 'front_low')
sonu.key('head_rot', 1, (14, 0, 0)); sonu.key('brows', 1, 0.7); sonu.key('lid', 1, 0.25)
sonu.key('head_rot', 60, (6, 0, -6)); sonu.key('head_rot', 110, (20, 0, 0))
LP = (2.15, 1.2)
lady.place(1, LP, CH.facing(LP, J))
lady.pose_hand('L', 1, 'rest'); lady.pose_hand('R', 1, 'front_low')
lady.key('head_rot', 1, (0, 0, 0)); lady.key('head_rot', 50, (0, 0, -30)); lady.key('head_rot', 80, (0, 0, 0))

# lawyer standing at the table, addressing the bench
LW = (1.25, 0.25)
law.place(1, LW, CH.facing(LW, J))
law.pose_hand('L', 1, (0.14, -0.30, 0.82)); law.pose_hand('R', 1, 'gesture')
law.pose_hand('R', 30, 'gesture_wide'); law.pose_hand('R', 55, 'gesture'); law.pose_hand('R', 80, 'rest')
law.key('talk', 1, 0.8); law.key('talk', 60, 0.8); law.key('talk', 70, 0.0)
law.key('head_rot', 1, (-6, 0, 0))

for ch in (judge, sonu, lady, law):
    ch.bake(1, N)

camA = C.camera('court_A', lens=38)
C.cam_path(camA, [(1, (4.25, -0.75, 2.15), (1.3, 4.0, 1.75)), (64, (3.95, -0.1, 2.05), (1.0, 4.1, 1.8))], kind='inout')
camB = C.camera('court_B', lens=40)
C.cam_path(camB, [(65, (0.85, 2.75, 2.35), (-0.05, 4.05, 1.9)), (130, (0.6, 3.0, 2.3), (-0.05, 4.05, 1.88))], kind='inout')
out = os.path.join(C.PROJECT, 'renders', 'frames')
C.run_segments([('s11a', 1, 64, camA), ('s11b', 65, N, camB)], out)
