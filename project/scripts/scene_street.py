"""Street timeline (bank exterior, footpath top z=0.18).
segA S02b 1-114: Sonu walks to the bank.   segB S06b 115-216: police SUV arrives, ASI walks in.
segC S07 217-666: confrontation (7a-7d).   Hook S01: 536-661 (cam E) + 667-795 (cam F)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import common as C, sets as S, character as CH, props as P

C.reset()
END = 831
s = C.setup_render(res_scale=0.5, samples=14, frame_start=1, frame_end=END)
s.view_settings.exposure = -0.25
S.street_bank('day')
g = S.M()
cast = CH.CAST()
sonu = CH.Character(cast['sonu'])
nar = CH.Character(cast['narayan'])
kon = CH.Character(cast['cop2'])
b1 = CH.Character(cast['byst1'])
b2 = CH.Character(cast['byst2'])
FP = 0.18  # footpath height
O = 216     # S07 offset

# ------------------------------------------------------------ police SUV arrival
suv = S.police_suv((30, 0.0, 0), -90, g, None)
for f in range(115, END + 1):
    u = min(1.0, (f - 115) / 45)
    x = 3.2 + (30 - 3.2) * (1 - u) ** 2.2
    suv.location = (x, 0.0, 0.0)
    suv.keyframe_insert('location', frame=f)
C.vis(suv, [(115, END)])
red = bpy.data.materials['lb_red'].node_tree.nodes['Principled BSDF']
blue = bpy.data.materials['lb_blue'].node_tree.nodes['Principled BSDF']
for f in range(1, END + 1, 3):
    on = (f // 6) % 2
    red.inputs['Emission Strength'].default_value = 14 if on else 1
    blue.inputs['Emission Strength'].default_value = 1 if on else 14
    red.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    blue.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)

# ------------------------------------------------------------ SONU
SA = (-0.3, 2.7)
sonu.key('ground', 1, FP)
sonu.place(1, (-8.0, 2.45), 90)
sonu.walk_to(4, 108, [(-8.0, 2.45), (-2.0, 2.55), (-0.4, 3.0)])
sonu.place(114, (-0.4, 3.0), 175)
sonu.pose_hand('L', 1, (0.06, -0.22, 0.98)); sonu.key('grip.L', 1, 0.7)
ph, _ = P.phone('sonu_phone_st')
CH.hold_prop(sonu, ph, 'L', offset=(0.0, -0.045, -0.02), rot=(math.radians(90), 0, 0))
C.vis(ph, [(1, 114)])
sonu.key('head_rot', 1, (8, 0, 0)); sonu.key('head_rot', 80, (-4, 0, 10)); sonu.key('head_rot', 100, (-6, 0, 0))
sonu.pose_hand('L', 112, 'rest')
# segB: outside, agitated near steps
sonu.place(115, SA, 60); sonu.place(216, SA, 90)
sonu.pose_hand('R', 115, 'cross'); sonu.pose_hand('L', 115, (-0.03, -0.17, 1.17))
sonu.key('brows', 115, -0.8)
sonu.key('head_rot', 150, (0, 0, -20)); sonu.key('head_rot', 190, (0, 0, 15))
# S07a shouting at the ASI
sonu.pose_hand('R', O + 2, 'cross'); sonu.pose_hand('L', O + 2, (-0.03, -0.17, 1.17))
sonu.key('talk', O + 4, 0.0); sonu.key('talk', O + 8, 1.0); sonu.key('talk', O + 125, 1.0); sonu.key('talk', O + 135, 0.2)
sonu.key('brows', O + 5, -1.0)
for ff, r, l in [(O + 10, 'point', 'hip'), (O + 32, 'gesture_wide', 'gesture'), (O + 52, 'point', 'chest'), (O + 74, 'up', 'gesture_wide'),
                 (O + 96, 'point', 'hip'), (O + 118, 'gesture', 'gesture')]:
    sonu.pose_hand('R', ff, r); sonu.pose_hand('L', ff + 4, l)
    sonu.key('spine_rot', ff, (10, 0, 7 if r == 'point' else -5)); sonu.key('head_rot', ff + 2, (-8, 0, 6 if r == 'point' else -4))
sonu.key('grip.R', O + 10, 0.9); sonu.key('grip.R', O + 32, 0.1); sonu.key('grip.R', O + 52, 0.9); sonu.key('grip.R', O + 74, 0.1)

# ------------------------------------------------------------ ASI NARAYANAPPA
NA = (0.55, 2.62)
nar.key('ground', 1, 0.0)
nar.place(1, (3.1, -1.05), 0)
C.vis(nar.arm, [(166, END)])
nar.place(166, (3.1, -1.05), 0)
nar.walk_to(168, 212, [(3.1, -1.05), (1.75, -0.95), (1.55, 0.9), (1.3, 2.0), NA])
nar.key('ground', 194, 0.0); nar.key('ground', 200, FP)
nar.place(216, NA, -90)
nar.pose_hand('L', 1, 'rest'); nar.pose_hand('R', 1, 'rest')
nar.pose_hand('L', 214, 'hip'); nar.pose_hand('R', 216, 'hip')
nar.key('brows', 200, -0.3)
for ff in range(O + 20, O + 120, 24):
    nar.key('head_rot', ff, (0, 0, 10)); nar.key('head_rot', ff + 12, (0, 0, -10))
nar.key('talk', O + 60, 0.0); nar.key('talk', O + 66, 0.6); nar.key('talk', O + 90, 0.0)

# ------------------------------------------------------------ CONSTABLE + bystanders
KA = (2.2, 1.85)
kon.key('ground', 1, 0.0)
nar_fwd = 0
kon.place(1, (3.8, -1.05), 0)
C.vis(kon.arm, [(170, END)])
kon.place(170, (3.8, -1.05), 0)
kon.walk_to(172, 214, [(3.8, -1.05), (4.6, -0.6), (4.7, 0.8), (3.2, 1.5), KA])
kon.key('ground', 196, 0.0); kon.key('ground', 204, FP)
kon.place(218, KA, CH.facing(KA, NA))
kon.pose_hand('L', 1, 'rest'); kon.pose_hand('R', 1, 'rest')
kon.pose_hand('L', 220, 'behind'); kon.pose_hand('R', 220, 'behind')
b1.key('ground', 1, FP); b2.key('ground', 1, FP)
BY1 = (-3.6, 2.2); BY2 = (-2.7, 1.75)
b1.place(1, (-14, 2.2), 90); b1.walk_to(1, 200, [(-14, 2.2), BY1])
b1.place(216, BY1, CH.facing(BY1, SA))
b2.place(1, BY2, 150); b2.place(216, BY2, CH.facing(BY2, SA))
b1.pose_hand('L', 1, 'rest'); b1.pose_hand('R', 1, 'rest'); b2.pose_hand('L', 1, 'rest'); b2.pose_hand('R', 1, 'rest')
bph, _ = P.phone('byst_phone', screen='phone_lock.jpg')
CH.hold_prop(b2, bph, 'R', offset=(0.0, -0.045, -0.02), rot=(math.radians(90), 0, 0))
C.vis(bph, [(O + 200, END)])
b2.pose_hand('R', O + 195, 'rest'); b2.pose_hand('R', O + 210, (-0.10, -0.38, 1.50))  # filming
b2.key('grip.R', O + 205, 0.8)
b2.pose_hand('L', O + 30, 'cross'); b1.pose_hand('R', O + 40, 'hip')
b1.key('head_rot', O + 340, (0, 0, -8))

# ------------------------------------------------------------ first bake (for world-space contacts)
for ch in (sonu, nar, kon, b1, b2):
    ch.bake(1, END, ground=0.0)

# 7b: ASI grabs her arm, she bites his hand
s.frame_set(O + 140)
arm_pt = sonu.arm.matrix_world @ Vector((0.17, -0.02, 1.22 * 1.6 / 1.7))
CH.key_world_hand(nar, 'R', O + 126, CH.to_local(nar, nar.arm.matrix_world @ Vector(nar.hand_pose('R', 'hip')), O + 126) and (nar.arm.matrix_world @ Vector(nar.hand_pose('R', 'hip'))))
CH.key_world_hand(nar, 'R', O + 140, tuple(arm_pt))
CH.key_world_hand(nar, 'R', O + 172, tuple(arm_pt + Vector((0, 0, 0.02))))
nar.key('grip.R', O + 138, 0.2); nar.key('grip.R', O + 142, 0.85); nar.key('grip.R', O + 172, 0.85)
nar.key('brows', O + 130, -0.8)
# her hands grab his hand/wrist, head goes down to it
CH.key_world_hand(sonu, 'L', O + 150, tuple(arm_pt + Vector((0.12, -0.02, -0.03))))
CH.key_world_hand(sonu, 'R', O + 152, tuple(arm_pt + Vector((0.14, -0.10, -0.06))))
sonu.key('spine_rot', O + 145, (6, 0, 0)); sonu.key('spine_rot', O + 160, (34, 0, -18), 'out'); sonu.key('spine_rot', O + 174, (34, 0, -18))
sonu.key('neck_rot', O + 160, (18, 0, -10)); sonu.key('neck_rot', O + 176, (0, 0, 0))
sonu.key('head_rot', O + 160, (10, 0, -20))
sonu.key('spine_rot', O + 186, (4, 0, 0)); sonu.key('head_rot', O + 186, (-6, 0, 0))
sonu.key('talk', O + 140, 0.0); sonu.key('talk', O + 190, 0.0); sonu.key('talk', O + 196, 0.9)
sonu.pose_hand('L', O + 182, 'hip'); sonu.pose_hand('R', O + 184, 'point')
# he jerks hand back, shakes it
nar.pose_hand('R', O + 178, 'chest', 'out')
for i, ff in enumerate(range(O + 182, O + 204, 4)):
    nar.pose_hand('R', ff, (-0.12 + (0.05 if i % 2 else -0.05), -0.30, 1.18 + (0.04 if i % 2 else 0)))
nar.key('brows', O + 176, -1.0); nar.key('mouth', O + 176, 0.7); nar.key('mouth', O + 200, 0.2); nar.key('lid', O + 176, 0.4); nar.key('lid', O + 196, 0.0)
nar.key('spine_rot', O + 176, (-8, 0, 10)); nar.key('spine_rot', O + 205, (0, 0, 0))
# 7c: turns to constable, points
nar.place(O + 206, NA, -90); nar.place(O + 222, NA, CH.facing(NA, KA))
nar.pose_hand('L', O + 222, 'point'); nar.key('grip.L', O + 222, 0.9)
nar.pose_hand('R', O + 222, 'hip')
nar.key('talk', O + 220, 0.0); nar.key('talk', O + 226, 1.0); nar.key('talk', O + 290, 1.0); nar.key('talk', O + 296, 0.0)
nar.pose_hand('L', O + 270, 'gesture'); nar.pose_hand('L', O + 300, 'hip')
kon.key('head_rot', O + 230, (14, 0, 0)); kon.key('head_rot', O + 238, (-4, 0, 0)); kon.key('head_rot', O + 246, (10, 0, 0)); kon.key('head_rot', O + 256, (0, 0, 0))
kph, _ = P.phone('kon_phone', screen='phone_off.jpg')
CH.hold_prop(kon, kph, 'R', offset=(0.0, -0.05, -0.01), rot=(math.radians(90), 0, 0))
C.vis(kph, [(O + 250, END)])
kon.pose_hand('R', O + 248, 'chest'); kon.pose_hand('R', O + 262, 'ear'); kon.key('grip.R', O + 250, 0.8)
kon.key('talk', O + 268, 0.6); kon.key('talk', O + 330, 0.6); kon.key('talk', O + 336, 0.0)
kon.place(O + 255, KA, CH.facing(KA, NA) + 70)
sonu.key('talk', O + 290, 0.7)
sonu.pose_hand('R', O + 240, 'gesture_wide'); sonu.pose_hand('L', O + 244, 'gesture_wide'); sonu.pose_hand('R', O + 270, 'point'); sonu.pose_hand('L', O + 275, 'hip')
# 7d: she advances, he turns and grabs her hair
SB = (0.05, 2.72)
sonu.walk_to(O + 312, O + 334, [SA, SB])
sonu.place(O + 338, SB, 90)
nar.place(O + 320, NA, CH.facing(NA, KA)); nar.place(O + 332, NA, -90)
NB = (0.42, 2.92)
nar.walk_to(O + 336, O + 348, [NA, NB])
nar.place(O + 352, NB, -110)
sonu.key('brows', O + 350, 0.6); sonu.key('lid', O + 352, -0.3)
sonu.key('crouch', O + 352, 0.0); sonu.key('crouch', O + 368, 0.14); sonu.key('crouch', O + 440, 0.14); sonu.key('crouch', O + 470, 0.0)
sonu.key('spine_rot', O + 352, (4, 0, 0)); sonu.key('spine_rot', O + 372, (32, 0, 14)); sonu.key('spine_rot', O + 400, (26, 0, -10));
sonu.key('spine_rot', O + 425, (34, 0, 12)); sonu.key('spine_rot', O + 450, (28, 0, 0)); sonu.key('spine_rot', O + 480, (6, 0, 0))
sonu.key('head_rot', O + 372, (12, 0, 10)); sonu.key('head_rot', O + 480, (-4, 0, 0))
sonu.pose_hand('R', O + 360, 'head'); sonu.pose_hand('L', O + 362, 'head')
sonu.key('grip.R', O + 360, 0.4); sonu.key('grip.L', O + 362, 0.4)
sonu.key('mouth', O + 360, 0.6); sonu.key('mouth', O + 440, 0.4); sonu.key('mouth', O + 470, 0.1)
sonu.walk_to(O + 372, O + 420, [SB, (0.25, 2.55)])
sonu.place(O + 424, (0.25, 2.55), 75)
sonu.pose_hand('R', O + 480, (-0.08, -0.05, 1.55)); sonu.pose_hand('L', O + 480, 'rest')
nar.key('brows', O + 340, -1.0); nar.key('talk', O + 350, 0.6); nar.key('talk', O + 450, 0.0)
nar.key('spine_rot', O + 352, (6, 0, 0)); nar.key('spine_rot', O + 400, (-4, 0, -12)); nar.key('spine_rot', O + 440, (2, 0, 8))
kon.walk_to(O + 400, O + 440, [KA, (1.2, 2.3)])
kon.place(O + 446, (1.2, 2.3), CH.facing((1.2, 2.3), (0.3, 2.6)))
kon.pose_hand('R', O + 430, 'rest'); kon.pose_hand('R', O + 446, 'gesture'); kon.pose_hand('L', O + 446, 'gesture')
kon.key('grip.R', O + 440, 0.1)
# second bake (her motion), then attach his hand to her hair bun every frame
sonu.bake(1, END)
for ff in range(O + 352, O + 456):
    s.frame_set(ff)
    bun = sonu.face['bun'].matrix_world.translation.copy()
    CH.key_world_hand(nar, 'L', ff, tuple(bun + Vector((0.03, 0.0, 0.02))), 'linear')
nar.key('grip.L', O + 350, 0.1); nar.key('grip.L', O + 356, 0.9); nar.key('grip.L', O + 456, 0.9); nar.key('grip.L', O + 462, 0.2)
nar.pose_hand('L', O + 470, 'hip'); nar.pose_hand('R', O + 470, 'hip')
nar.walk_to(O + 470, O + 500, [NB, (0.9, 2.9)])
nar.place(O + 505, (0.9, 2.9), -100)
for ch in (nar, kon, b1, b2):
    ch.bake(1, END)

# ------------------------------------------------------------ cameras (one per segment)
cams = {}
def mk(name, keys, lens, kind='inout'):
    c = C.camera(name, lens=lens)
    C.cam_path(c, keys, kind=kind)
    cams[name] = c
    return c
camA = mk('st_A', [(1, (-1.5, -4.5, 13.0), (-2.5, 3.0, 3.0), 22), (60, (-3.5, -3.0, 3.2), (-3.2, 2.5, 1.4), 24),
                   (114, (-1.2, -1.6, 1.7), (-0.3, 3.4, 2.4), 24)], 24)
keysB = [(115, (-1.6, 0.4, 1.4), (6.0, 0.0, 1.0)), (165, (-1.4, 0.5, 1.45), (3.2, 0.0, 1.0))]
for ff in range(170, 217, 12):
    s.frame_set(ff); p = nar.arm.matrix_world.translation
    keysB.append((ff, (-1.4 + (ff - 170) * 0.005, 0.5, 1.45), (p.x, p.y, 1.3)))
camB = mk('st_B', keysB, 30, 'smooth')
camC = mk('st_C', [(O + 1, (0.10, 0.75, 1.15), (0.12, 2.66, 1.32)), (O + 125, (0.12, 1.15, 1.2), (0.12, 2.66, 1.32))], 38)
camD = mk('st_D', [(O + 126, (-0.55, 1.75, 1.40), (0.28, 2.72, 1.22)), (O + 205, (-0.45, 1.85, 1.38), (0.28, 2.72, 1.2))], 36)
camE = mk('st_E', [(O + 206, (5.4, 2.35, 1.75), (0.9, 2.45, 1.25)), (O + 315, (4.9, 2.2, 1.7), (0.9, 2.5, 1.25))], 30)
camF = mk('st_F', [(O + 316, (-1.7, 0.3, 3.3), (0.25, 2.7, 1.0)), (O + 450, (-1.1, 0.9, 2.8), (0.25, 2.7, 1.0))], 32)
camH1 = mk('st_H1', [(536, (1.5, 1.55, 0.55), (0.25, 2.75, 1.45)), (661, (-0.9, 1.45, 0.6), (0.25, 2.75, 1.4))], 26)
camH2 = mk('st_H2', [(667, (0.6, 1.0, 1.6), (0.3, 2.6, 1.3)), (720, (0.2, -2.5, 3.5), (0.3, 2.7, 1.2)), (830, (-1.0, -5.0, 8.5), (0.0, 3.0, 2.5))], 26)

C.run_segments([('s02b', 1, 114, camA), ('s06b', 115, 216, camB), ('s07a', O + 1, O + 125, camC), ('s07b', O + 126, O + 205, camD),
                ('s07c', O + 206, O + 315, camE), ('s07d', O + 316, O + 470, camF), ('s01a', 536, 661, camH1), ('s01b', 667, 830, camH2)],
               os.path.join(C.PROJECT, 'renders', 'frames'))
