"""V2 bank interior: S03 ATM (1-204), S04 staff (205-414), S05 board (415-624), S06a call (625-708).
Same frame ranges as v1. Rocketbox characters (MIT) + mocap; non-graphic."""
import sys, os, math, random
sys.path.insert(0, '/home/user/project/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
import bpy
from mathutils import Vector, Matrix
from lib import common as C, sets as S, props as P
import rb

C.reset()
END = 708
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=END)
s.view_settings.exposure = -0.75
s.render.use_motion_blur = False
coll, B = S.bank_interior()
for o in [o for o in bpy.data.objects if o.name.split('.')[0] == 'atm_part']:
    bpy.data.objects.remove(o, do_unlink=True)     # v2: open ATM bay (partition blocked staging + cameras)
cast = C.collection('CAST')
sonu = rb.Char('sonu', cast); emp = rb.Char('employee', cast)
c1 = rb.Char('byst1', cast); c2 = rb.Char('byst2', cast)

# ---------------------------------------------------------------- set states
scr = B['atm_screens']
C.vis(scr[2], [(1, 39)]); C.vis(scr[1], [(40, 89)]); C.vis(scr[0], [(90, END)])
C.vis(B['board_ok'], [(1, 481)]); C.vis(B['board_broken'], [(482, END)])

# ---------------------------------------------------------------- SONU
A = (-4.85, -1.15)
sonu.place(1, A, -90)
sonu.play('f_idle_neutral_02', 1, 95)
ph, _ = P.phone('sonu_phone')
rb.hold(sonu, ph, 'L', offset=(0.0, 0.03, -0.02), rot=(90, 0, 0))
C.vis(ph, [(1, 414)])
# card + keypad presses (IK to animated target)
key_t = bpy.data.objects.new('atm_key_t', None); cast.objects.link(key_t)
pts = [(1, (-5.05, -0.95, 1.15)), (18, (-5.3, -0.96, 1.2)), (30, (-5.28, -0.96, 1.2)), (40, (-5.18, -1.12, 1.15))]
f = 46
for kx, ky in [(-5.25, -1.25), (-5.22, -1.2), (-5.25, -1.3), (-5.2, -1.25), (-5.22, -1.08)]:
    pts += [(f - 3, (kx + 0.04, ky, 1.17)), (f, (kx, ky, 1.13)), (f + 3, (kx + 0.04, ky, 1.17))]
    f += 8
pts += [(96, (-5.15, -1.05, 1.16))]
for ff, p in pts:
    key_t.location = p; key_t.keyframe_insert('location', frame=ff)
rb.ik_hand(sonu, 'R', key_t, 6, 98, ramp=8)
cd = P.card(); rb.hold(sonu, cd, 'R', offset=(0.0, 0.02, -0.01)); C.vis(cd, [(1, 27)])
sonu.face(1, 'neutral'); sonu.face(92, 'shock', ramp=6); sonu.face(118, 'worried')
# frozen screen: looks at phone, shakes head (debit SMS)
sonu.play('f_idle_nervous_01', 96, 120, blend=10)
rb.pose_add(sonu, 150, {'L UpperArm': (-30, 0, 15), 'L Forearm': (0, 0, -80), 'Head': (18, 0, 0)}, ramp=12, hold=200)
for i, ff in enumerate(range(160, 200, 8)):
    rb.pose_add(sonu, ff, {'Neck': (0, 0, 10 if i % 2 else -10)}, ramp=4)
rb.pose_add(sonu, 204, {'Neck': (0, 0, 0)}, ramp=4)
sonu.talk(170, 196, 0.35, seed=2)
# S04: turns to the staff member, walks over, argues
sonu.face_dir(214, (-3.0, 0.75), 16)
sonu.play('f_walk_neutral_01', 232, 4)
sonu.walk([(-4.5, -0.3), (-4.0, 0.3)], 236)
sonu.face_dir(sonu.t, (-3.05, 0.75), 10)
sonu.play('f_gestic_talk_excited_01', sonu.t, 300 - sonu.t, blend=10)
sonu.play('f_gestic_talk_angry_02', 300, 118, blend=10)
sonu.face(300, 'angry'); sonu.face(312, 'shout'); sonu.talk(305, 412, 0.75, seed=9)
# S05: walks off, grabs a stone from the planter, throws at the board (pose layers)
P_T = (-2.55, -1.15); board = Vector((1.55, 0.50, 2.18))
sonu.walk([(-3.3, -0.6), P_T], 418, blend=8)
hb = math.degrees(math.atan2(board.y - P_T[1], board.x - P_T[0]))
sonu.face_dir(sonu.t, board.xy, 8)
sonu.play('f_idle_angry_01', sonu.t, 120, blend=8)
rb.pose_add(sonu, 436, {'Spine1': (25, 0, 0), 'R UpperArm': (-30, 0, 20), 'R Forearm': (0, 0, -20)}, ramp=8)   # reach down
rb.pose_add(sonu, 450, {'Spine1': (0, 0, 0), 'R UpperArm': (-20, 0, 0), 'R Forearm': (0, 0, -60)}, ramp=8)
rb.pose_add(sonu, 461, {'Spine1': (-8, 0, 30), 'Pelvis': (0, 0, 12), 'R UpperArm': (-80, 40, 60), 'R Forearm': (0, 0, -90)}, ramp=9)  # wind up
rb.pose_add(sonu, 469, {'Spine1': (18, 0, -24), 'Pelvis': (0, 0, -10), 'R UpperArm': (-95, -10, -30), 'R Forearm': (0, 0, -10)}, ramp=6)  # release
rb.pose_add(sonu, 495, {'Spine1': (0, 0, 0), 'Pelvis': (0, 0, 0), 'R UpperArm': (0, 0, 0), 'R Forearm': (0, 0, 0)}, ramp=20)
sonu.play('f_gestic_talk_angry_01', 498, 130, blend=14)
sonu.face(470, 'shout'); sonu.talk(472, 560, 0.7, seed=4)
sonu.blinks(1, END)

# ---------------------------------------------------------------- EMPLOYEE
E0 = (-0.6, 3.75)
emp.place(1, (-0.6, 2.2), -20)
emp.play('m_idle_neutral_03', 1, 214, blend=1)
emp.face_dir(208, (-3.0, 0.8), 12)
emp.play('m_walk_neutral_01', 214, 4)
emp.walk([(-2.2, 1.25), (-3.05, 0.75)], 218)
emp.face_dir(emp.t, (-4.0, 0.3), 10)
emp.play('m_gestic_talk_nervous_01', emp.t, 356 - emp.t, blend=10); emp.talk(emp.t + 4, 346, 0.5, seed=21)
emp.face(300, 'worried')
emp.play('m_gestic_listen_deny_01', 356, 70, blend=10)
for f, xy in ((360, (-3.05, 0.75)), (384, (-2.75, 0.95))):
    emp.root.location = (xy[0], xy[1], 0); emp.root.keyframe_insert('location', frame=f)
emp.loc = Vector((-2.75, 0.95, 0)); emp.face_dir(420, P_T, 10)
emp.play('m_idle_nervous_01', 426, 200, blend=10)
# ducks when the stone flies
rb.pose_add(emp, 468, {'Spine1': (0, 0, 0)}, ramp=1)
rb.pose_add(emp, 476, {'Spine': (25, 0, 0), 'Spine1': (20, 0, 0), 'Head': (15, 0, 0),
                       'L UpperArm': (-70, 0, -40), 'R UpperArm': (-70, 0, 40), 'L Forearm': (0, 0, -90), 'R Forearm': (0, 0, -90)},
            ramp=7, hold=520)
rb.pose_add(emp, 548, {'Spine': (0, 0, 0), 'Spine1': (0, 0, 0), 'Head': (0, 0, 0), 'L UpperArm': (0, 0, 0), 'R UpperArm': (0, 0, 0),
                       'L Forearm': (0, 0, 0), 'R Forearm': (0, 0, 0)}, ramp=20)
emp.face(476, 'shock'); emp.face(560, 'worried')
# S06a: on the phone to the police, at the counter
C6 = (-0.3, 2.05)
emp.place(624, (-2.75, 0.95))
emp.place(625, C6, -15)
emp.play('m_cell_phone_talk_01', 625, 90, blend=1)
eph, _ = P.phone('emp_phone', screen='phone_off.jpg')
rb.hold(emp, eph, 'L', offset=(0.0, 0.02, -0.03), rot=(90, 0, 0)); C.vis(eph, [(625, END)])
emp.talk(630, END, 0.6, seed=23); emp.face(625, 'worried')
emp.blinks(1, END)

# ---------------------------------------------------------------- background customers
c1.place(1, (2.25, 2.25), 180); c1.play('m_idle_waiting_01', 1, END)
c2.place(1, (2.7, -0.5), 20)
c2.play('m_idle_neutral_02', 1, END)
c2.face_dir(470, P_T, 14)
for c in (c1, c2):
    c.blinks(1, END, seed=hash(c.name) % 50)
c1.face_dir(300, (-3.5, 0.5), 20); c1.face(476, 'shock')

for c in (sonu, emp, c1, c2):
    rb.finalize(c)

# ---------------------------------------------------------------- stone + shards
st = P.stone(); rb.hold(sonu, st, 'R', offset=(0.0, 0.03, -0.02)); C.vis(st, [(440, 467)])
s.frame_set(467)
rel = st.matrix_world.translation.copy()
st2 = P.stone(); st2.name = 'stone_fly'
for ff in range(467, 483):
    u = (ff - 467) / 15
    st2.location = rel.lerp(board, u) + Vector((0, 0, 0.5 * math.sin(math.pi * u)))
    st2.rotation_euler = (u * 9, u * 4, 0)
    st2.keyframe_insert('location', frame=ff); st2.keyframe_insert('rotation_euler', frame=ff)
C.vis(st2, [(468, 482)])
sh_m = C.mat('shard', (0.8, 0.9, 1.0), rough=0.05, transmission=0.9)
rr = random.Random(4)
for i in range(16):
    sh = C.box('shard', (rr.uniform(0.03, 0.09), 0.004, rr.uniform(0.03, 0.08)), tuple(board), sh_m, rot=(rr.random() * 3, rr.random() * 3, rr.random() * 3))
    v = Vector((rr.uniform(-0.6, 0.6), rr.uniform(-1.4, -0.4), rr.uniform(0.0, 0.8)))
    for ff in range(482, 530, 2):
        t = (ff - 482) / 30
        p = board + v * t + Vector((0, 0, -4.9 * t * t)); p.z = max(p.z, 0.01)
        sh.location = p; sh.rotation_euler = (t * 7 + i, t * 5, t * 3)
        sh.keyframe_insert('location', frame=ff); sh.keyframe_insert('rotation_euler', frame=ff)
    C.vis(sh, [(482, END)])
bm = B['board_broken'].active_material.node_tree.nodes['Principled BSDF']
for ff in range(482, END + 1, 2):
    bm.inputs['Emission Strength'].default_value = 2.4 * (rr.choice([1, 1, 1, 0.4, 1.3, 0.1]) if ff < 560 else rr.choice([1, 0.7, 1]))
    bm.inputs['Emission Strength'].keyframe_insert('default_value', frame=ff)


# ---------------------------------------------------------------- cameras
def mk(name, keys, lens, kind='inout'):
    c = C.camera(name, lens=lens); C.cam_path(c, keys, kind=kind); return c


camA = mk('bk_A', [(1, (-3.8, -0.45, 1.62), (-5.2, -1.18, 1.25)), (100, (-4.05, -0.7, 1.55), (-5.2, -1.18, 1.25))], 30)
camB = mk('bk_B', [(101, (-4.6, -1.95, 1.5), (-5.25, -1.2, 1.3)), (150, (-4.8, -1.75, 1.45), (-5.25, -1.2, 1.3))], 40)
camC = mk('bk_C', [(151, (-5.15, -1.95, 1.45), (-4.85, -1.1, 1.5)), (204, (-5.12, -1.85, 1.47), (-4.85, -1.1, 1.52))], 38)
camD = mk('bk_D', [(205, (-1.6, -1.8, 1.55), (-4.6, -0.6, 1.3)), (260, (-1.9, -1.3, 1.55), (-3.6, 0.6, 1.35)),
                  (310, (-2.1, -1.1, 1.55), (-3.5, 0.55, 1.35))], 30)
camE = mk('bk_E', [(311, (-2.35, -1.55, 1.6), (-3.5, 0.55, 1.35)), (414, (-2.6, -1.1, 1.55), (-3.5, 0.6, 1.35))], 32)
camF = mk('bk_F', [(415, (-0.35, -2.75, 1.45), (-2.55, -0.9, 1.25)), (481, (-0.55, -2.55, 1.5), (-2.3, -0.6, 1.45))], 28)
camG = mk('bk_G', [(476, (0.75, -1.7, 1.25), (1.6, 0.53, 2.12)), (624, (1.15, -0.75, 1.5), (1.6, 0.53, 2.15))], 28)
camH = mk('bk_H', [(626, (-0.85, 0.7, 1.4), (-0.3, 2.05, 1.6)), (708, (-0.7, 0.9, 1.4), (-0.3, 2.05, 1.62))], 32)

C.run_segments([('s03a', 1, 100, camA), ('s03b', 101, 150, camB), ('s03c', 151, 204, camC), ('s04a', 205, 310, camD),
                ('s04b', 311, 414, camE), ('s05a', 415, 475, camF), ('s05b', 476, 624, camG), ('s06a', 626, 708, camH)],
               C.args().get('out', '/home/user/project/renders_v2/frames'))
