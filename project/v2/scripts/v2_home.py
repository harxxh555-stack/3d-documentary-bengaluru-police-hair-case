"""V2 S09 home (265 f): Sonu on the sofa, FIR copies on the table, switches her phone off, holds her head."""
import sys, math
sys.path.insert(0, '/home/user/project/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
import bpy
from lib import common as C, sets as S, props as P
import rb

C.reset()
N = 265
s = C.setup_render(res_scale=0.6667, samples=10, frame_start=1, frame_end=N)
s.view_settings.exposure = -0.3
s.render.use_motion_blur = False
coll, H = S.home()
cast = C.collection('CAST')
sonu = rb.Char('sonu', cast)
SEAT = (0.1, float(C.args().get('sity', 1.72)))
sonu.place(1, SEAT, 0, z=float(C.args().get('sitz', -0.04)))
sonu.play('f_sit_chair_idle_neutral_01', 1, N, blend=1)
ph, _ = P.phone('home_phone', screen='phone_lock.jpg')
ph2, _ = P.phone('home_phone_off', screen='phone_off.jpg')
for p_ in (ph, ph2):
    rb.hold(sonu, p_, 'L', offset=(0.0, 0.03, -0.02), rot=(90, 0, 0))
C.vis(ph, [(1, 119)]); C.vis(ph2, [(120, N)])
# looks down at the FIR copies, then lifts the phone (missed calls), switches it off
rb.pose_add(sonu, 1, {'Spine1': (0, 10, 0), 'Head': (0, 22, 0)}, ramp=1)
rb.pose_add(sonu, 40, {'Spine1': (0, 12, 0), 'Head': (0, 26, 0)}, ramp=20)
rb.pose_add(sonu, 62, {'Spine1': (0, 2, 0), 'Head': (0, 18, 0), 'L UpperArm': (-22, 0, 8), 'L Forearm': (0, 0, -72)}, ramp=14, hold=128)
rb.pose_add(sonu, 100, {'R UpperArm': (-25, 0, -10), 'R Forearm': (0, 0, -85)}, ramp=10, hold=124)
rb.pose_add(sonu, 142, {'L UpperArm': (0, 0, 0), 'L Forearm': (0, 0, -20), 'R UpperArm': (0, 0, 0), 'R Forearm': (0, 0, -20)}, ramp=14)
# head bowed in distress (hands-to-head additive removed: it deformed the neck)
_hv = C.args().get('hv', 'B')
_HB = {'A': {}, 'B': {'Spine1': (0, 26, 0), 'Neck': (0, 10, 0), 'Head': (0, 20, 0)}, 'C': {'Spine1': (0, -20, 0), 'Neck': (0, -8, 0), 'Head': (0, -16, 0)}}[_hv]
if _HB: rb.pose_add(sonu, 172, _HB, ramp=24, hold=N)
sonu.face(1, 'worried'); sonu.face(70, 'sad'); sonu.face(176, 'pain', w=0.6)
sonu.blinks(1, N, seed=3)
rb.finalize(sonu)

fan = H['fan']
for ch_ in fan.children:
    ch_.location = (ch_.location.x - 0.3, ch_.location.y - 0.7, ch_.location.z)
fan.location = (0.3, 0.7, 0)
for f in (1, N):
    fan.rotation_euler = (0, 0, -f * 0.35); fan.keyframe_insert('rotation_euler', frame=f)
for fc in C.fcurves(fan):
    for k in fc.keyframe_points:
        k.interpolation = 'LINEAR'

cam = C.camera('home_cam', lens=30)
C.cam_path(cam, [(1, (0.55, 0.0, 0.75), (0.1, 0.75, 0.45)), (60, (0.95, -0.2, 1.25), (0.1, 1.2, 0.7)),
                 (130, (0.75, 0.05, 1.35), (0.1, 1.6, 0.95)), (265, (0.35, 0.6, 1.25), (0.1, 1.85, 0.95))], kind='smooth')
C.run_segments([('s09', 1, N, cam)], C.args().get('out', '/home/user/project/renders_v2/frames'))
