"""V2 street (bank exterior). Same shot frames as v1 so the edit/audio stay in sync.
s02b 1-114 Sonu walks in | s06b 115-216 SUV + ASI arrive | s07a-d 217-686 confrontation
s01a 536-661 hook low angle | s01b 667-830 crane up.  Characters: Rocketbox (MIT) + mocap."""
import sys, os, math, random
sys.path.insert(0, '/home/user/project/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
import bpy
from mathutils import Vector
from lib import common as C, sets as S, props as P
import rb

C.reset()
END = 831
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=END)
s.view_settings.exposure = -0.25
s.render.use_motion_blur = False
S.street_bank('day')
g = S.M()
coll = C.collection('CAST')
FP = 0.18
O = 216

sonu = rb.Char('sonu', coll); nar = rb.Char('narayan', coll); kon = rb.Char('cop2', coll)
b1 = rb.Char('byst1', coll); b2 = rb.Char('byst2', coll)

# ------------------------------------------------------------ police SUV
suv = S.police_suv((30, 0.0, 0), -90, g, None)
for f in range(115, END + 1):
    u = min(1.0, (f - 115) / 32)
    x = 3.4 + (30 - 3.4) * (1 - u) ** 2.4
    suv.location = (x, 0.0, 0.0); suv.keyframe_insert('location', frame=f)
C.vis(suv, [(115, END)])
red = bpy.data.materials['lb_red'].node_tree.nodes['Principled BSDF']
blue = bpy.data.materials['lb_blue'].node_tree.nodes['Principled BSDF']
for f in range(1, END + 1, 3):
    on = (f // 6) % 2
    red.inputs['Emission Strength'].default_value = 14 if on else 1
    blue.inputs['Emission Strength'].default_value = 1 if on else 14
    red.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    blue.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)

SA = (-0.3, 2.7); NA = (0.45, 2.62); KA = (2.0, 1.9)

# ------------------------------------------------------------ SONU
sonu.place(1, (-4.4, 2.45), 90, z=FP)
sonu.play('f_walk_neutral_01', 1, 6)
sonu.walk([(-2.0, 2.55), (-0.4, 2.85)], 4)
sonu.play('f_idle_nervous_01', sonu.t, 60, blend=10)
sonu.face_dir(sonu.t, (0.5, 2.0), 14)
sonu.face(sonu.t, 'worried')
sonu.walk([SA], 150, blend=10)
sonu.face_dir(sonu.t, NA, 10)
sonu.play('f_idle_angry_01', sonu.t, O + 4 - sonu.t, blend=10)
sonu.face(200, 'angry')
# S07a: shouting at the ASI
sonu.play('f_gestic_talk_angry_02', O + 4, 140, blend=10); sonu.face(O + 6, 'shout'); sonu.talk(O + 8, O + 125, 0.7, seed=3)
# S07b: (police claim) she lunges at his hand; non-graphic, partly hidden by framing
rb.pose_add(sonu, O + 150, {'Spine1': (18, 0, -6), 'Neck': (14, 0, 0), 'Head': (12, 0, 0)}, ramp=10, hold=O + 168)
sonu.face(O + 150, 'angry')
sonu.play('f_gestic_talk_angry_01', O + 175, 120, blend=12); sonu.talk(O + 190, O + 300, 0.6, seed=5); sonu.face(O + 186, 'shout')
# S07d: grabbed by the hair (non-graphic): pulled sideways one step, hands up to head
GRAB, REL = O + 352, O + 455
sonu.play('f_idle_nervous_01', O + 330, 200, blend=10)
rb.pose_add(sonu, GRAB + 6, {'Spine1': (14, 12, 0), 'Neck': (10, 10, 0), 'Head': (8, 12, 0)}, ramp=8, hold=REL)
sonu.face(GRAB + 4, 'pain'); sonu.talk(GRAB + 6, REL, 0.5, seed=7)
for f, xy in ((GRAB, SA), (GRAB + 14, (-0.05, 2.62)), (GRAB + 60, (0.08, 2.55)), (REL, (0.1, 2.55)), (REL + 20, (-0.1, 2.6))):
    sonu.root.location = (xy[0], xy[1], FP); sonu.root.keyframe_insert('location', frame=f)
sonu.face(REL + 12, 'sad')
sonu.blinks(1, END)

# ------------------------------------------------------------ NARAYANAPPA
nar.place(1, (2.4, 0.35), 270, z=0.0)
C.vis(nar.arm, [(146, END)]); [C.vis(o, [(146, END)]) for o in nar.meshes]
nar.place(146, (2.4, 0.35), 0, z=0.0)
nar.play('m_idle_neutral_01', 1, 150)
nar.walk([(2.0, 0.9, 0.0), (1.6, 1.6, FP), NA], 148)
nar.face_dir(nar.t, SA, 10)
nar.play('m_idle_angry_01', nar.t, O + 40 - nar.t, blend=10); nar.face(nar.t, 'stern')
nar.play('m_gestic_listen_angry_01', O + 40, 100, blend=12)
# S07b: he holds out his right hand, then jerks it back and looks at it (police claim: bite)
rb.pose_add(nar, O + 140, {'R UpperArm': (-35, 0, -20), 'R Forearm': (0, 0, -25)}, ramp=10, hold=O + 160)
rb.pose_add(nar, O + 172, {'R UpperArm': (-10, 0, 30), 'R Forearm': (0, 0, -95), 'Head': (25, 0, -10), 'Neck': (12, 0, 0)}, ramp=6, hold=O + 200)
nar.face(O + 168, 'pain'); nar.face(O + 200, 'angry')
# S07c: turns to his colleague: "lady police bulao"
nar.face_dir(O + 206, KA, 12)
nar.play('m_gestic_talk_excited_01', O + 208, 95, blend=10); nar.talk(O + 214, O + 290, 0.6, seed=11)
# S07d: walks to Sonu and pulls her by the hair
nar.face_dir(O + 312, SA, 12)
nar.play('m_idle_angry_01', O + 305, 30, blend=8)
nar.walk([(0.42, 2.86)], O + 326, blend=8)
nar.play('m_idle_angry_01', nar.t, 240, blend=8); nar.face(O + 340, 'angry')
grab_t = rb.bone_empty(sonu, 'Bip01 Head', 'sonu_hair_grab')
grab_t.location = (8.0, -6.0, 0.0)     # head-bone space (cm): back/top of the head
rb.ik_hand(nar, 'L', grab_t, GRAB, REL, ramp=8)
rb.pose_add(nar, GRAB + 10, {'Spine1': (0, 0, -10), 'Spine': (0, -6, 0)}, ramp=10, hold=REL)
nar.blinks(1, END)

# ------------------------------------------------------------ constable
kon.place(1, (3.2, 0.4), 0, z=0.0)
C.vis(kon.arm, [(150, END)]); [C.vis(o, [(150, END)]) for o in kon.meshes]
kon.place(150, (3.2, 0.4), 0, z=0.0)
kon.play('m_idle_neutral_02', 1, 152)
kon.walk([(2.9, 1.1, 0.0), (2.5, 1.7, FP), KA], 152)
kon.face_dir(kon.t, NA, 10)
kon.play('m_idle_neutral_01', kon.t, O + 215 - kon.t)
kon.face_dir(O + 236, NA, 10)
kon.play('m_cell_phone_talk_01', O + 250, 200, blend=12)
kph, _ = P.phone('kon_phone', screen='phone_off.jpg')
rb.hold(kon, kph, 'R', offset=(0.0, 0.02, -0.03), rot=(90, 0, 0))
C.vis(kph, [(O + 250, END)])
kon.blinks(1, END)

# ------------------------------------------------------------ bystanders
BY1 = (-3.0, 2.0); BY2 = (-1.7, 3.2)
b1.place(1, (-9.0, 2.0), 90, z=FP); b1.walk([BY1], 30); b1.face_dir(b1.t, SA, 14)
b1.play('m_idle_look_around_01', b1.t, END - b1.t)
b2.place(1, BY2, 120, z=FP); b2.play('m_idle_neutral_02', 1, O + 190)
b2.face_dir(O + 180, SA, 12)
b2.play('m_cell_phone_talk_01', O + 195, END - O - 195, blend=12)
rb.pose_add(b2, O + 215, {'R UpperArm': (-70, 0, -15), 'R Forearm': (0, 0, -35)}, ramp=12)   # raises phone to film
bph, _ = P.phone('byst_phone', screen='phone_lock.jpg')
rb.hold(b2, bph, 'R', offset=(0.0, 0.02, -0.03), rot=(90, 0, 0))
C.vis(bph, [(O + 190, END)])
for c in (b1, b2):
    c.blinks(1, END)

for c in (sonu, nar, kon, b1, b2):
    rb.finalize(c)

# ------------------------------------------------------------ cameras
def mk(name, keys, lens, kind='inout'):
    c = C.camera(name, lens=lens)
    C.cam_path(c, keys, kind=kind)
    return c

camA = mk('st_A', [(1, (-4.8, 0.2, 1.45), (-3.9, 2.5, 1.2)), (60, (-2.9, 0.3, 1.45), (-1.9, 2.6, 1.2)),
                  (114, (-1.3, 0.55, 1.5), (-0.4, 2.9, 1.25))], 32, 'linear')
camB = mk('st_B', [(115, (-0.6, -2.4, 0.45), (3.0, 0.0, 1.0)), (150, (-0.5, -2.2, 0.5), (2.6, 0.3, 1.2)),
                  (216, (-0.4, -1.4, 0.6), (0.6, 2.4, 1.5))], 26)
camC = mk('st_C', [(O + 1, (1.55, 1.75, 1.62), (-0.3, 2.75, 1.42)), (O + 125, (1.4, 1.85, 1.6), (-0.3, 2.75, 1.42))], 42)
camD = mk('st_D', [(O + 126, (0.1, 1.0, 1.45), (0.1, 2.7, 1.3)), (O + 205, (0.1, 1.25, 1.42), (0.1, 2.7, 1.3))], 32)
camE = mk('st_E', [(O + 206, (1.45, 0.45, 1.6), (1.25, 2.3, 1.2)), (O + 315, (1.3, 0.65, 1.58), (1.15, 2.35, 1.2))], 28)
camF = mk('st_F', [(O + 316, (-1.6, 0.85, 1.5), (0.15, 2.7, 1.15)), (O + 470, (-1.15, 1.2, 1.45), (0.15, 2.7, 1.2))], 30)
camH1 = mk('st_H1', [(536, (1.35, 1.45, 0.55), (0.1, 2.7, 1.45)), (661, (-0.8, 1.35, 0.6), (0.1, 2.7, 1.4))], 26)
camH2 = mk('st_H2', [(667, (0.6, 1.0, 1.6), (0.1, 2.6, 1.3)), (720, (0.2, -2.5, 3.5), (0.3, 2.7, 1.2)),
                    (830, (-1.0, -5.0, 8.5), (0.0, 3.0, 2.5))], 26)

C.run_segments([('s02b', 1, 114, camA), ('s06b', 115, 216, camB), ('s07a', O + 1, O + 125, camC), ('s07b', O + 126, O + 205, camD),
                ('s07c', O + 206, O + 315, camE), ('s07d', O + 316, O + 470, camF), ('s01a', 536, 661, camH1), ('s01b', 667, 830, camH2)],
               C.args().get('out', '/home/user/project/renders_v2/frames'))
