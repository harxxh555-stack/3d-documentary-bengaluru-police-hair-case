"""S10 arrest (108 f): 5 December, morning. Lady constable + constable escort Sonu along the footpath to the police SUV."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import common as C, sets as S, character as CH, props as P

C.reset()
N = 120
s = C.setup_render(frame_start=1, frame_end=N)
s.view_settings.exposure = -0.15
S.street_bank('day')
g = S.M()
cast = CH.CAST()
sonu = CH.Character(cast['sonu'])
lady = CH.Character(cast['lady'])
kon = CH.Character(cast['cop2'])
FP = 0.18

# remove the parked hatchback at x=-14 (would block the escort shot)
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

Y0 = 2.45
X0, X1 = -18.2, -13.2
for ch, dy, delay in ((sonu, 0.0, 0), (lady, 0.52, 2), (kon, -0.52, 4)):
    ch.key('ground', 1, FP)
    ch.place(1, (X0 + (0.15 if ch is sonu else 0), Y0 + dy), 90)
    ch.walk_to(3 + delay, 84 + delay // 2, [(X0 + (0.15 if ch is sonu else 0), Y0 + dy), (X1 + (0.15 if ch is sonu else 0), Y0 + dy)])
# turn toward the SUV at the curb
END_S = (-12.85, 1.75)
sonu.walk_to(88, 106, [(X1 + 0.15, Y0), END_S])
lady.walk_to(90, 106, [(X1, Y0 + 0.52), (-13.2, 2.25)])
kon.walk_to(87, 104, [(X1, Y0 - 0.52), (-12.15, 1.55)])
kon.place(108, (-12.15, 1.55), 225)
lady.place(108, (-13.2, 2.25), 150)
sonu.place(108, END_S, 165)

# Sonu: hands behind back, head down
sonu.pose_hand('L', 1, 'behind'); sonu.pose_hand('R', 1, 'behind')
sonu.key('head_rot', 1, (18, 0, 0)); sonu.key('head_rot', 50, (14, 0, -16)); sonu.key('head_rot', 80, (20, 0, 0))
sonu.key('brows', 1, 0.6); sonu.key('lid', 1, 0.3); sonu.key('gaze', 1, (12, 0))
sonu.bake(1, N)
lady.bake(1, N); kon.bake(1, N)  # first bake: body placement for world->local

# escorts hold her upper arms (follow every 2nd frame)
s.frame_set(1)
for ff in range(1, N + 1, 2):
    s.frame_set(ff)
    pb = sonu.arm.pose.bones
    mw = sonu.arm.matrix_world
    aL = mw @ ((pb['upperarm.L'].head + pb['upperarm.L'].tail) * 0.5)
    aR = mw @ ((pb['upperarm.R'].head + pb['upperarm.R'].tail) * 0.5)
    near_l, near_k = (aL, aR) if (aL.y > aR.y) else (aR, aL)
    CH.key_world_hand(lady, 'R', ff, tuple(near_l + Vector((0, 0.05, 0.0))), 'linear')
    CH.key_world_hand(kon, 'L', ff, tuple(near_k + Vector((0, -0.05, 0.0))), 'linear')
lady.key('grip.R', 1, 0.8); kon.key('grip.L', 1, 0.8)
kon.pose_hand('R', 1, 'rest'); lady.pose_hand('L', 1, 'rest')
kon.key('head_rot', 1, (0, 0, 0)); kon.key('head_rot', 70, (0, 0, -25)); kon.key('head_rot', 90, (0, 0, 0))
lady.key('head_rot', 1, (0, 0, 10)); lady.key('brows', 1, -0.4); kon.key('brows', 1, -0.3)
lady.bake(1, N); kon.bake(1, N)

# camera: tracking from the road side, slightly ahead of the group, low, then settle on the SUV/curb
keys = []
for ff in list(range(1, N + 1, 9)) + [N]:
    s.frame_set(ff)
    p = sonu.arm.matrix_world.translation
    u = ff / N
    keys.append((ff, (p.x + 2.7 - 0.4 * u, 2.35 + 0.25 * u, 1.35), (p.x - 0.4 * u, p.y - 0.15 * u, 1.12)))
cam = C.camera('arrest_cam', lens=30)
C.cam_path(cam, keys, kind='smooth', handheld=0.6)
C.run_segments([('s10', 1, N, cam)], os.path.join(C.PROJECT, 'renders', 'frames'))
