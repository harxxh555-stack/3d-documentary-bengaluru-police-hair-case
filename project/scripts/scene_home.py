"""S09 home (204 f): Sonu on the sofa, two FIRs on the table, switches her phone off, holds her head."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import common as C, sets as S, character as CH, props as P

C.reset()
N = 265
s = C.setup_render(frame_start=1, frame_end=N)
s.view_settings.exposure = -0.2
coll, H = S.home()
sonu = CH.Character(CH.CAST()['sonu'])
ROOT = (0.1, 1.45)
sonu.place(1, ROOT, 0)
SIT = (0, 0.36, -0.30)
sonu.key('pelvis_off', 1, SIT)
sonu.key('spine_rot', 1, (-6, 0, 0)); sonu.key('chest_rot', 1, (4, 0, 0))
# initial: looking at FIR papers, phone in lap
sonu.pose_hand('L', 1, (0.10, 0.02, 0.70)); sonu.pose_hand('R', 1, (-0.14, 0.10, 0.68))
sonu.key('head_rot', 1, (30, 0, 12)); sonu.key('gaze', 1, (6, -14)); sonu.key('brows', 1, 0.5)
sonu.key('spine_rot', 30, (8, 0, 0)); sonu.key('head_rot', 30, (34, 0, 10))
# raises phone, looks at it (missed calls)
sonu.pose_hand('L', 62, (0.05, -0.18, 0.98)); sonu.key('head_rot', 62, (26, 0, -4)); sonu.key('spine_rot', 62, (2, 0, 0))
sonu.key('brows', 70, 0.8)
sonu.pose_hand('R', 100, (-0.06, -0.20, 0.97)); sonu.key('grip.R', 100, 0.5)
sonu.pose_hand('R', 112, (-0.02, -0.19, 1.00)); sonu.pose_hand('R', 122, (-0.03, -0.19, 0.99))
# phone off at 120: screen swap
ph, scr_on = P.phone('home_phone', screen='phone_lock.jpg')
ph2, scr_off = P.phone('home_phone_off', screen='phone_off.jpg')
for p_ in (ph, ph2):
    CH.hold_prop(sonu, p_, 'L', offset=(0.0, -0.045, -0.02), rot=(math.radians(90), 0, 0))
C.vis(ph, [(1, 119)]); C.vis(ph2, [(120, N)])
sonu.key('lid', 120, 0.0); sonu.key('lid', 128, 0.35)
# drops phone to lap, holds head with both hands
sonu.pose_hand('L', 140, (0.12, -0.05, 0.72)); sonu.pose_hand('R', 140, (-0.12, -0.02, 0.75))
sonu.pose_hand('R', 162, (-0.075, -0.16, 1.06)); sonu.pose_hand('L', 168, (0.075, -0.16, 1.06))
sonu.key('grip.R', 160, 0.3); sonu.key('grip.L', 166, 0.3)
sonu.key('spine_rot', 140, (6, 0, 0)); sonu.key('spine_rot', 175, (26, 0, 0)); sonu.key('head_rot', 175, (30, 0, 0))
sonu.key('brows', 175, 1.0); sonu.key('lid', 180, 0.6)
sonu.bake(1, N)
# ceiling fan spin
fan = H['fan']
for ch_ in fan.children:
    ch_.location = (ch_.location.x - 0.3, ch_.location.y - 0.7, ch_.location.z)
fan.location = (0.3, 0.7, 0)
for f in (1, N):
    fan.rotation_euler = (0, 0, -f * 0.35)
    fan.keyframe_insert('rotation_euler', frame=f)
for fc in C.fcurves(fan):
    for k in fc.keyframe_points:
        k.interpolation = 'LINEAR'
# camera: start low on the FIR papers, crane up/orbit to reveal her
cam = C.camera('home_cam', lens=30)
C.cam_path(cam, [(1, (0.55, 0.0, 0.75), (0.1, 0.75, 0.45)), (60, (0.95, -0.2, 1.25), (0.1, 1.2, 0.7)),
                 (130, (0.75, 0.05, 1.35), (0.1, 1.6, 0.95)), (265, (0.3, 0.55, 1.22), (0.1, 1.75, 0.98))], kind='smooth')
C.run_segments([('s09', 1, N, cam)], os.path.join(C.PROJECT, 'renders', 'frames'))
