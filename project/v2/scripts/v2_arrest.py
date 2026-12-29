"""V2 S10 arrest (120 f): 5 December. Lady constable + constable escort Sonu along the footpath to the police SUV."""
import sys, math
sys.path.insert(0, '/home/user/project/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
import bpy
from mathutils import Vector
from lib import common as C, sets as S
import rb

C.reset()
N = 120
s = C.setup_render(res_scale=0.6667, samples=10, frame_start=1, frame_end=N)
s.view_settings.exposure = -0.25
s.render.use_motion_blur = False
S.street_bank('day')
g = S.M()
for e in [o for o in bpy.data.objects if o.name.split('.')[0] == 'car' and o.location.x < -10]:
    for c in list(e.children_recursive):
        bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.objects.remove(e, do_unlink=True)
suv = S.police_suv((-10.6, -0.1, 0), -90, g, None)
red = bpy.data.materials['lb_red'].node_tree.nodes['Principled BSDF']
blue = bpy.data.materials['lb_blue'].node_tree.nodes['Principled BSDF']
for f in range(1, N + 1, 3):
    on = (f // 6) % 2
    red.inputs['Emission Strength'].default_value = 14 if on else 1
    blue.inputs['Emission Strength'].default_value = 1 if on else 14
    red.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    blue.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)

cast = C.collection('CAST')
sonu = rb.Char('sonu', cast); lady = rb.Char('lady', cast); kon = rb.Char('cop2', cast)
FP = 0.18; Y0 = 2.45
for ch, dy, x0 in ((sonu, 0.0, -18.0), (lady, 0.5, -18.15), (kon, -0.5, -18.2)):
    ch.place(1, (x0, Y0 + dy), 90, z=FP)
    ch.play(('f_' if ch.sex == 'f' else 'm_') + 'walk_neutral_01', 1, 4)
sonu.walk([(-13.6, Y0), (-12.9, 1.85)], 3, clip='f_walk_slow_01')
dur = sonu.t - 3
vs = rb.speed('f_walk_slow_01') or 1.0
for ch, off in ((lady, Vector((-0.1, 0.5, 0))), (kon, Vector((-0.15, -0.5, 0)))):
    clip = ('f_' if ch.sex == 'f' else 'm_') + 'walk_neutral_01'
    ch.play(clip, 3, dur, blend=8, speed_mul=vs / (rb.speed(clip) or 1.2))
    for ff in range(3, sonu.t + 1):
        s.frame_set(ff)
        ch.root.location = sonu.root.location + off; ch.root.rotation_euler = sonu.root.rotation_euler
        ch.root.keyframe_insert('location', frame=ff); ch.root.keyframe_insert('rotation_euler', frame=ff)
    ch.loc = sonu.loc + off; ch.yaw = sonu.yaw; ch.t = sonu.t
for ch in (sonu, lady, kon):
    ch.play(('f_' if ch.sex == 'f' else 'm_') + 'idle_neutral_01', ch.t, N - ch.t + 2, blend=10)
sonu.face_dir(sonu.t, (-10.6, -0.1), 14); lady.face_dir(lady.t, (-12.9, 1.85), 12); kon.face_dir(kon.t, (-10.6, -0.1), 12)
# Sonu: head down; escorts' near hands on her upper arms
rb.pose_add(sonu, 1, {'Head': (20, 0, 0), 'Neck': (8, 0, 0), 'L UpperArm': (12, 0, 0), 'R UpperArm': (12, 0, 0)}, ramp=1)
rb.pose_add(sonu, 50, {'Head': (16, 0, -14), 'Neck': (8, 0, 0)}, ramp=12)
rb.pose_add(sonu, 80, {'Head': (22, 0, 0), 'Neck': (8, 0, 0)}, ramp=12)
sonu.face(1, 'sad')
armL = rb.bone_empty(sonu, 'Bip01 L UpperArm', 'sonu_armL_t'); armL.location = (14.0, 0.0, 0.0)
armR = rb.bone_empty(sonu, 'Bip01 R UpperArm', 'sonu_armR_t'); armR.location = (14.0, 0.0, 0.0)
rb.ik_hand(lady, 'R', armL, 1, N + 1, ramp=1)
rb.ik_hand(kon, 'L', armR, 1, N + 1, ramp=1)
lady.face(1, 'stern'); kon.face(1, 'stern')
for c in (sonu, lady, kon):
    c.blinks(1, N, seed=len(c.name)); rb.finalize(c)

keys = []
for ff in list(range(1, N + 1, 9)) + [N]:
    s.frame_set(ff)
    p = sonu.root.matrix_world.translation
    u = ff / N
    keys.append((ff, (p.x + 2.7 - 0.5 * u, 1.55 + 0.25 * u, 1.45), (p.x - 0.3 * u, p.y + 0.05, 1.2)))
cam = C.camera('arrest_cam', lens=30)
C.cam_path(cam, keys, kind='smooth', handheld=0.6)
C.run_segments([('s10', 1, N, cam)], C.args().get('out', '/home/user/project/renders_v2/frames'))
