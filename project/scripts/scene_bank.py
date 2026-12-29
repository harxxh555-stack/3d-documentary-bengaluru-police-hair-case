"""Bank interior timeline: S03 ATM (1-204), S04 staff (205-414), S05 board (415-624), S06a call (625-708)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import common as C, sets as S, character as CH, props as P

C.reset()
s = C.setup_render(res_scale=0.5, samples=14, frame_start=1, frame_end=708)
s.view_settings.exposure = -0.55
coll, B = S.bank_interior()
cast = CH.CAST()
sonu = CH.Character(cast['sonu'])
emp = CH.Character(cast['employee'])

# ---------------------------------------------------------------- props
ph, _ = P.phone('sonu_phone')
CH.hold_prop(sonu, ph, 'L', offset=(0.0, -0.045, -0.02), rot=(math.radians(90), 0, 0))
C.vis(ph, [(1, 414)])
cd = P.card()
CH.hold_prop(sonu, cd, 'R', offset=(0.0, -0.01, -0.015), rot=(0, 0, 0))
C.vis(cd, [(1, 27)])
st = P.stone()
C.vis(st, [(440, 492)])
eph, _ = P.phone('emp_phone', screen='phone_off.jpg')
CH.hold_prop(emp, eph, 'L', offset=(0.0, -0.05, -0.01), rot=(math.radians(90), 0, 0))
C.vis(eph, [(625, 708)])
# ATM screens: frozen (0) / pin (1) / welcome (2)
scr = B['atm_screens']
C.vis(scr[2], [(1, 39)]); C.vis(scr[1], [(40, 89)]); C.vis(scr[0], [(90, 708)])
C.vis(B['board_ok'], [(1, 481)]); C.vis(B['board_broken'], [(482, 708)])

# ---------------------------------------------------------------- SONU
A = (-4.72, -1.15)
sonu.place(1, A, -90)
sonu.pose_hand('R', 1, 'rest'); sonu.pose_hand('L', 1, (0.05, -0.24, 0.98))
sonu.key('head_rot', 1, (14, 0, 0)); sonu.key('gaze', 1, (0, -12))
sonu.key('grip.L', 1, 0.7)
# first bake to know body transforms for world-space reaching
sonu.bake(1, 708, ground=0.0)
slot = (-5.25, -0.96, 1.18)
CH.key_world_hand(sonu, 'R', 10, (-4.95, -0.9, 1.12))
CH.key_world_hand(sonu, 'R', 24, (slot[0] + 0.03, slot[1], slot[2]))
CH.key_world_hand(sonu, 'R', 30, (slot[0] - 0.01, slot[1], slot[2]))
CH.key_world_hand(sonu, 'R', 40, (-5.0, -1.05, 1.17))
sonu.key('grip.R', 1, 0.8); sonu.key('grip.R', 36, 0.8); sonu.key('grip.R', 42, 0.55)
keys = [(-5.15, -1.25), (-5.12, -1.20), (-5.15, -1.30), (-5.10, -1.25), (-5.12, -1.08)]
f = 48
for kx, ky in keys:
    CH.key_world_hand(sonu, 'R', f - 3, (kx + 0.03, ky, 1.15))
    CH.key_world_hand(sonu, 'R', f, (kx, ky, 1.115), 'out')
    CH.key_world_hand(sonu, 'R', f + 3, (kx + 0.03, ky, 1.15))
    f += 8
CH.key_world_hand(sonu, 'R', 96, (-5.02, -1.05, 1.15))
sonu.pose_hand('R', 112, (-0.20, -0.08, 1.0))
sonu.key('head_rot', 88, (16, 0, 0)); sonu.key('head_rot', 96, (2, 0, 0))
sonu.key('brows', 88, 0.0); sonu.key('brows', 96, 0.9); sonu.key('lid', 96, -0.3); sonu.key('lid', 112, 0.0)
sonu.key('brows', 125, -0.9)
sonu.key('mouth', 94, 0.0); sonu.key('mouth', 98, 0.35); sonu.key('mouth', 110, 0.05)
sonu.key('spine_rot', 96, (-4, 0, 0)); sonu.key('spine_rot', 120, (3, 0, 0))
# looks at phone & shakes head
sonu.pose_hand('L', 150, (0.06, -0.28, 1.18)); sonu.key('head_rot', 150, (20, 8, 0))
for i, ff in enumerate(range(160, 200, 8)):
    sonu.key('head_rot', ff, (18, 8, 12 if i % 2 else -12))
sonu.key('head_rot', 204, (12, 0, 0))
sonu.key('talk', 170, 0.0); sonu.key('talk', 176, 0.4); sonu.key('talk', 196, 0.0)
# S04: turns toward employee, walks out to (-4.0, 0.35)
sonu.place(214, A, -90); sonu.place(232, A, 20)
sonu.key('head_rot', 214, (12, 0, 0)); sonu.key('head_rot', 226, (0, 0, 0))
sonu.walk_to(238, 290, [A, (-4.4, -0.3), (-4.0, 0.35)])
sonu.place(296, (-4.0, 0.35), CH.facing((-4.0, 0.35), (-3.05, 0.75)))
sonu.pose_hand('L', 240, (0.2, -0.02, 0.92))
sonu.key('brows', 300, -0.6)
# shouting
sonu.key('talk', 305, 0.0); sonu.key('talk', 312, 1.0); sonu.key('talk', 412, 1.0); sonu.key('talk', 418, 0.0)
sonu.key('brows', 312, -1.0)
gest = [(315, 'point', 'hip'), (334, 'gesture_wide', 'gesture_wide'), (352, 'up', 'gesture'), (372, 'point', 'chest'),
        (392, 'gesture_wide', 'gesture_wide'), (410, 'gesture', 'hip')]
for ff, r, l in gest:
    sonu.pose_hand('R', ff, r); sonu.pose_hand('L', ff + 3, l)
    sonu.key('spine_rot', ff, (9, 0, 6 if r == 'point' else -4))
    sonu.key('head_rot', ff + 2, (-6, 0, 5 if r == 'point' else -5))
sonu.key('grip.R', 315, 0.9); sonu.key('grip.R', 334, 0.1); sonu.key('grip.R', 372, 0.9); sonu.key('grip.R', 392, 0.1)
# S05: steps away, takes stone, throws at board
P_T = (-2.55, -1.15)
board = (1.55, 0.50, 2.18)
sonu.walk_to(418, 448, [(-4.0, 0.35), (-3.3, -0.6), P_T])
hb = CH.facing(P_T, board)
sonu.place(452, P_T, hb)
sonu.key('spine_rot', 418, (2, 0, 0))
sonu.pose_hand('R', 428, (-0.15, -0.02, 0.90)); sonu.pose_hand('R', 438, (-0.17, -0.06, 0.86))
sonu.key('grip.R', 436, 0.2); sonu.key('grip.R', 440, 0.85)
sonu.pose_hand('R', 450, (-0.22, -0.10, 1.05))
sonu.pose_hand('R', 460, 'throw_back', 'out'); sonu.key('spine_rot', 460, (-6, 0, 28)); sonu.key('pelvis_rot', 460, (0, 0, 12))
sonu.pose_hand('L', 460, 'gesture_wide')
sonu.pose_hand('R', 469, 'throw_fwd', 'in'); sonu.key('spine_rot', 469, (16, 0, -22)); sonu.key('pelvis_rot', 469, (0, 0, -10))
sonu.key('grip.R', 466, 0.85); sonu.key('grip.R', 469, 0.0)
sonu.pose_hand('L', 469, 'hip')
sonu.key('head_rot', 455, (-8, 0, 0)); sonu.key('head_rot', 480, (-10, 0, 0))
sonu.pose_hand('R', 495, 'hip'); sonu.key('spine_rot', 495, (2, 0, 0)); sonu.key('pelvis_rot', 495, (0, 0, 0))
sonu.key('talk', 470, 0.0); sonu.key('talk', 500, 0.8); sonu.key('talk', 560, 0.0)
sonu.key('brows', 470, -1.0)

# ---------------------------------------------------------------- EMPLOYEE
E0 = (-0.6, 2.2)
emp.place(1, E0, 180)
emp.pose_hand('L', 1, 'rest'); emp.pose_hand('R', 1, 'rest')
emp.key('head_rot', 1, (12, 0, 0))
emp.place(208, E0, 180); emp.place(216, E0, 230)
emp.walk_to(218, 300, [E0, (-2.2, 1.2), (-3.05, 0.75)])
emp.place(304, (-3.05, 0.75), CH.facing((-3.05, 0.75), (-4.0, 0.35)))
emp.key('talk', 300, 0.0); emp.key('talk', 304, 0.8); emp.key('talk', 340, 0.8); emp.key('talk', 346, 0.0)
emp.key('brows', 300, 0.4)
emp.pose_hand('R', 300, 'rest'); emp.pose_hand('L', 300, 'rest')
emp.pose_hand('R', 308, 'gesture'); emp.pose_hand('L', 310, 'gesture')
emp.key('grip.R', 306, 0.0); emp.key('grip.L', 306, 0.0)
emp.pose_hand('R', 326, (-0.24, -0.30, 1.30)); emp.pose_hand('L', 326, (0.24, -0.30, 1.30))   # "wait" palms
emp.pose_hand('R', 346, 'gesture'); emp.pose_hand('L', 346, 'rest')
# defensive step back
emp.walk_to(360, 384, [(-3.05, 0.75), (-2.75, 0.95)])
emp.place(388, (-2.75, 0.95), CH.facing((-2.75, 0.95), (-4.0, 0.35)))
emp.pose_hand('R', 362, 'chest'); emp.pose_hand('L', 364, 'chest')
emp.key('brows', 362, 0.9); emp.key('spine_rot', 362, (-6, 0, 0))
emp.key('grip.R', 362, 0.0); emp.key('grip.L', 362, 0.0)
# S05 ducks on throw
emp.place(420, (-2.75, 0.95), CH.facing((-2.75, 0.95), P_T))
emp.key('crouch', 468, 0.0); emp.key('crouch', 476, 0.22, 'out'); emp.key('crouch', 520, 0.22); emp.key('crouch', 545, 0.0)
emp.pose_hand('R', 468, 'chest'); emp.pose_hand('L', 468, 'chest')
emp.pose_hand('R', 476, 'head', 'out'); emp.pose_hand('L', 476, 'head', 'out')
emp.key('head_rot', 476, (25, 0, 0)); emp.key('head_rot', 530, (-15, 15, 0))
emp.pose_hand('R', 545, 'rest'); emp.pose_hand('L', 545, 'rest')
emp.key('brows', 480, 1.0); emp.key('mouth', 478, 0.6); emp.key('mouth', 520, 0.1)
# S06a: on the phone at counter
C6 = (-0.3, 2.05)
emp.place(624, (-2.75, 0.95), 0); emp.key('pos', 625, C6, 'linear'); emp.key('heading', 625, 0, 'linear')
emp.place(708, C6, 8)
emp.pose_hand('L', 625, 'ear'); emp.key('handrot.L', 625, (0, 0, 0))
emp.pose_hand('R', 625, 'gesture'); emp.pose_hand('R', 650, (-0.18, -0.30, 1.25)); emp.pose_hand('R', 680, 'gesture'); emp.pose_hand('R', 700, 'hip')
emp.key('talk', 625, 1.0); emp.key('talk', 708, 1.0)
emp.key('brows', 625, 0.8); emp.key('head_rot', 625, (0, 10, -6)); emp.key('head_rot', 680, (4, -10, 6))
emp.key('crouch', 625, 0.0)
emp.key('grip.L', 625, 0.8)

# ---------------------------------------------------------------- bakes (2nd pass)
sonu.bake(1, 708)
emp.bake(1, 708)

# stone: held via Child-Of (hand) until release at 468, then ballistic arc to the board
from mathutils import Matrix
con = st.constraints.new('CHILD_OF'); con.target = sonu.arm; con.subtarget = 'hand.R'
con.inverse_matrix = Matrix.Identity(4)
st.location = (0.0, 0.075, -0.025)
st.keyframe_insert('location', frame=440); st.keyframe_insert('location', frame=467)
con.influence = 1.0; con.keyframe_insert('influence', frame=467)
con.influence = 0.0; con.keyframe_insert('influence', frame=468)
s.frame_set(467)
rel = st.matrix_world.translation.copy()
for ff in range(468, 483):
    u = (ff - 468) / 14
    st.location = rel.lerp(Vector(board), u) + Vector((0, 0, 0.6 * math.sin(math.pi * u)))
    st.keyframe_insert('location', frame=ff)
for fc in C.fcurves(st):
    for k in fc.keyframe_points:
        if 'influence' in fc.data_path or k.co[0] == 467:
            k.interpolation = 'CONSTANT'

# glass shards falling from board
sh_m = C.mat('shard', (0.8, 0.9, 1.0), rough=0.05, transmission=0.9)
import random
rr = random.Random(4)
for i in range(14):
    sh = C.box('shard', (rr.uniform(0.03, 0.09), 0.004, rr.uniform(0.03, 0.08)), board, sh_m, rot=(rr.random() * 3, rr.random() * 3, rr.random() * 3))
    v = Vector((rr.uniform(-0.6, 0.6), rr.uniform(-1.4, -0.4), rr.uniform(0.0, 0.8)))
    for ff in range(482, 530):
        t = (ff - 482) / 30
        p = Vector(board) + v * t + Vector((0, 0, -4.9 * t * t))
        if p.z < 0.01:
            p.z = 0.01
        sh.location = p
        sh.rotation_euler = (t * 7 + i, t * 5, t * 3)
        sh.keyframe_insert('location', frame=ff); sh.keyframe_insert('rotation_euler', frame=ff)
    C.vis(sh, [(482, 708)])
# broken board flicker
bm = B['board_broken'].active_material.node_tree.nodes['Principled BSDF']
for ff in range(482, 709, 2):
    bm.inputs['Emission Strength'].default_value = 2.4 * (rr.choice([1, 1, 1, 0.4, 1.3, 0.1]) if ff < 560 else rr.choice([1, 0.7, 1]))
    bm.inputs['Emission Strength'].keyframe_insert('default_value', frame=ff)

# ---------------------------------------------------------------- cameras
camA = C.camera('camA', lens=30)
C.cam_path(camA, [(1, (-3.80, -0.55, 1.66), (-5.25, -1.18, 1.18)), (100, (-4.05, -0.78, 1.56), (-5.25, -1.18, 1.2))], f0=1, f1=100)
camB = C.camera('camB', lens=42)
C.cam_path(camB, [(101, (-4.75, -1.75, 1.47), (-5.26, -1.2, 1.32)), (150, (-4.92, -1.55, 1.42), (-5.26, -1.2, 1.32))], f0=101, f1=150)
camC = C.camera('camC', lens=48)
C.cam_path(camC, [(151, (-5.22, -0.95, 1.40), (-4.80, -1.16, 1.45)), (204, (-5.18, -0.98, 1.42), (-4.80, -1.16, 1.45))], f0=151, f1=204)
camD = C.camera('camD', lens=30)
keysD = []
for ff in range(205, 311, 15):
    s.frame_set(ff)
    hp = emp.arm.matrix_world.translation
    keysD.append((ff, (hp.x + 0.9, hp.y - 2.6, 1.55), (hp.x - 0.2, hp.y, 1.35)))
C.cam_path(camD, keysD, kind='smooth', f0=205, f1=310)
camE = C.camera('camE', lens=32)
C.cam_path(camE, [(311, (-2.35, -1.55, 1.6), (-3.5, 0.55, 1.35)), (414, (-2.6, -1.1, 1.55), (-3.5, 0.6, 1.35))], f0=311, f1=414)
camF = C.camera('camF', lens=28)
C.cam_path(camF, [(415, (-0.35, -2.75, 1.45), (-2.55, -0.8, 1.25)), (481, (-0.55, -2.55, 1.5), (-2.4, -0.6, 1.4))], f0=415, f1=481)
camG = C.camera('camG', lens=28)
C.cam_path(camG, [(476, (0.75, -1.7, 1.25), (1.6, 0.53, 2.12)), (624, (1.15, -0.75, 1.5), (1.6, 0.53, 2.15))], f0=476, f1=624)
camH = C.camera('camH', lens=30)
C.cam_path(camH, [(626, (-0.75, 0.75, 0.95), (-0.3, 2.05, 1.62)), (708, (-0.6, 0.95, 1.0), (-0.3, 2.05, 1.64))], f0=626, f1=708)
for cam, f in ((camA, 1), (camB, 101), (camC, 151), (camD, 205), (camE, 311), (camF, 415), (camG, 476), (camH, 626)):
    C.cut(cam, f)

C.run_segments([('s03a', 1, 100), ('s03b', 101, 150), ('s03c', 151, 204), ('s04a', 205, 310), ('s04b', 311, 414),
                ('s05a', 415, 475), ('s05b', 476, 624), ('s06a', 626, 708)],
               os.path.join(C.PROJECT, 'renders', 'frames'))
