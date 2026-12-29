"""S12 police station (198 f): ASI walks in, sits at his desk and opens a file (reports: back on duty).
s12a 1-118 follow from the side; s12b 119-198 frontal push while he sits and opens the file."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import common as C, sets as S, character as CH, props as P

C.reset()
N = 290
s = C.setup_render(frame_start=1, frame_end=N)
s.view_settings.exposure = -0.1
coll, _ = S.police_station()
g = S.M()
# declutter the ASI's desk: drop the file stack, nudge the monitor right
for o in list(coll.objects):
    if o.name.split('.')[0] == 'file' and 0.3 < o.location.x < 0.8 and 1.5 < o.location.y < 1.95:
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.name.split('.')[0] == 'monitor' and abs(o.location.x - 1.3) < 0.05 and abs(o.location.y - 1.75) < 0.05:
        o.location.x = 1.5
# daylight outside the door (bright courtyard backdrop instead of a black void)
C.plane('outside_glow', 8, 4, (0, -7.5, 2.0), C.mat('outside_glow', (0.95, 0.93, 0.86), emit=(0.95, 0.93, 0.86), emit_strength=2.2), coll, rot=(math.pi / 2, 0, 0))
C.box('outside_ground', (8, 3, 0.1), (0, -6.0, -0.05), S.M()['paver'] if 'paver' in S.M() else S.M()['curb'], coll)
cast = CH.CAST()
nar = CH.Character(cast['narayan'])
kon = CH.Character(cast['cop2'])

# ASI walks in from the door, around the desk, to his chair
SEAT = (1.0, 2.07)
nar.place(1, (0.0, -5.3), CH.facing((0.0, -5.3), (1.2, -1.0)))
nar.walk_to(4, 104, [(0.0, -5.3), (1.2, -1.0), (2.35, 0.9), (2.3, 2.25), (1.45, 2.2)])
nar.walk_to(106, 118, [(1.45, 2.2), SEAT])
nar.place(124, SEAT, 0)
nar.key('pelvis_off', 124, (0, 0, 0))
nar.key('pelvis_off', 142, (0, 0.33, -0.33))
nar.key('spine_rot', 124, (0, 0, 0)); nar.key('spine_rot', 132, (16, 0, 0)); nar.key('spine_rot', 146, (8, 0, 0))
nar.key('head_rot', 1, (0, 0, 0)); nar.key('head_rot', 60, (0, 0, -18)); nar.key('head_rot', 90, (0, 0, 0))
nar.key('head_rot', 146, (10, 0, 0)); nar.key('head_rot', 160, (24, 0, 0)); nar.key('gaze', 160, (14, 0))
nar.pose_hand('L', 124, 'rest'); nar.pose_hand('R', 124, 'rest')
nar.pose_hand('L', 138, (0.22, -0.12, 0.66)); nar.pose_hand('R', 138, (-0.22, -0.12, 0.66))
# opens the file
FILE = Vector((0.90, 1.76, 0.79))
fl = FILE - Vector((SEAT[0], SEAT[1], 0))
nar.pose_hand('L', 150, (fl.x + 0.12, fl.y + 0.05, 0.86)); nar.pose_hand('R', 150, (fl.x - 0.15, fl.y + 0.02, 0.84))
nar.pose_hand('R', 160, (fl.x - 0.22, fl.y + 0.0, 0.98)); nar.key('grip.R', 156, 0.6)
nar.pose_hand('R', 170, (fl.x - 0.30, fl.y + 0.04, 0.88)); nar.key('grip.R', 172, 0.1)
nar.pose_hand('R', 185, (fl.x + 0.02, fl.y + 0.06, 0.84))
nar.key('brows', 1, 0.0); nar.key('brows', 175, 0.2)
nar.bake(1, N)

fold = S.M()['file_brown']
base = C.box('asi_file_base', (0.24, 0.32, 0.012), (FILE.x, FILE.y, FILE.z + 0.006), fold, coll)
paper = C.box('asi_file_paper', (0.21, 0.29, 0.006), (FILE.x, FILE.y, FILE.z + 0.015), C.mat('paper2', (0.95, 0.94, 0.9), rough=0.8), coll)
hinge = bpy.data.objects.new('file_hinge', None); coll.objects.link(hinge)
hinge.location = (FILE.x - 0.12, FILE.y, FILE.z + 0.02)
cover = C.box('asi_file_cover', (0.24, 0.32, 0.008), (0.12, 0, 0.0), S.M()['file_red'], coll)
cover.parent = hinge
for f, a in ((1, 0), (155, 0), (168, 172), (N, 172)):
    hinge.rotation_euler = (0, -math.radians(a), 0)
    hinge.keyframe_insert('rotation_euler', frame=f)

# constable in the background, reading a register by the almirahs
K = (-3.4, 3.2)
kon.place(1, K, CH.facing(K, (-1.0, 0.0)))
kon.pose_hand('L', 1, (0.10, -0.26, 1.08)); kon.pose_hand('R', 1, (-0.12, -0.26, 1.06))
kon.key('head_rot', 1, (22, 0, 0)); kon.key('head_rot', 90, (8, 0, -40)); kon.key('head_rot', 120, (22, 0, 0))
reg = C.box('register', (0.22, 0.3, 0.025), (0, 0, 0), S.M()['file_brown'], None)
CH.hold_prop(kon, reg, 'L', offset=(-0.08, -0.05, 0.0), rot=(math.radians(70), 0, 0))
kon.bake(1, N)

# cameras
keys = []
for ff in list(range(1, 119, 9)) + [118]:
    s.frame_set(ff)
    p = nar.arm.matrix_world.translation
    u = (ff - 1) / 117
    keys.append((ff, (-2.6 + 1.0 * u, -0.9 + 0.9 * u, 1.65), (p.x, p.y, 1.3)))
camA = C.camera('ps_A', lens=28)
C.cam_path(camA, keys, kind='smooth', handheld=0.5)
camB = C.camera('ps_B', lens=34)
C.cam_path(camB, [(119, (0.35, -0.9, 1.6), (0.95, 2.1, 1.2)), (290, (0.65, 0.45, 1.46), (0.95, 2.0, 1.05))], kind='inout')
out = os.path.join(C.PROJECT, 'renders', 'frames')
C.run_segments([('s12a', 1, 118, camA), ('s12b', 119, N, camB)], out)
