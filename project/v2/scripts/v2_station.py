"""V2 S12 police station (290 f): ASI walks in, sits at his desk and opens a file (reports: back on duty).
s12a 1-118 follow; s12b 119-290 frontal push while he sits and opens the file."""
import sys, math
sys.path.insert(0, '/home/user/project/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
import bpy
from mathutils import Vector
from lib import common as C, sets as S
import rb

C.reset()
N = 290
s = C.setup_render(res_scale=0.6667, samples=10, frame_start=1, frame_end=N)
s.view_settings.exposure = -0.2
s.render.use_motion_blur = False
coll, _ = S.police_station()
g = S.M()
for o in list(coll.objects):
    if o.name.split('.')[0] == 'file' and 0.3 < o.location.x < 0.8 and 1.5 < o.location.y < 1.95:
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.name.split('.')[0] == 'monitor' and abs(o.location.x - 1.3) < 0.05 and abs(o.location.y - 1.75) < 0.05:
        o.location.x = 1.5
C.plane('outside_glow', 8, 4, (0, -7.5, 2.0), C.mat('outside_glow', (0.95, 0.93, 0.86), emit=(0.95, 0.93, 0.86), emit_strength=2.2), coll, rot=(math.pi / 2, 0, 0))
cast = C.collection('CAST')
nar = rb.Char('narayan', cast); kon = rb.Char('cop2', cast); vis = rb.Char('byst2', cast)
# v2 set dressing: right wall window light, bench, planter, wall map; complainant at the side desk
C.box('win_frame', (0.06, 1.6, 1.3), (4.98, -1.2, 1.75), g['black_plastic'], coll)
C.plane('win_glow', 1.5, 1.2, (4.95, -1.2, 1.75), C.mat('win_glow', (0.95, 0.95, 0.9), emit=(0.95, 0.94, 0.88), emit_strength=3.0), coll, rot=(math.pi / 2, 0, -math.pi / 2))
for k in range(3):
    C.box('win_bar', (0.03, 0.02, 1.2), (4.93, -1.65 + k * 0.45, 1.75), g['metal'], coll)
C.box('bench_seat', (0.45, 2.0, 0.06), (4.7, 1.3, 0.45), g['wood'], coll, bevel=0.01)
for yy in (0.4, 2.2):
    C.box('bench_leg', (0.4, 0.05, 0.45), (4.7, yy, 0.22), g['metal'], coll)
C.box('wall_map', (0.03, 1.4, 1.0), (4.98, 2.0, 1.85), C.mat('map_paper', (0.85, 0.82, 0.68), rough=0.8), coll)
C.box('planter', (0.4, 0.4, 0.45), (4.6, -3.9, 0.22), C.mat('planter', (0.45, 0.25, 0.15), rough=0.8), coll)
C.sphere('plant', 0.45, (4.6, -3.9, 0.85), C.mat('leaf', (0.12, 0.35, 0.1), rough=0.6, bump=0.6, bump_scale=80), coll, scale=(1, 1, 1.3))
a = C.args()
SEAT = (1.0, float(a.get('sy', 2.3)))
nar.place(1, (1.75, -1.6), 0)
nar.play('m_walk_neutral_01', 1, 4)
nar.walk([(2.3, 0.6), (2.2, 2.3), (1.45, 2.45)], 2)
nar.face_dir(nar.t, (1.0, 0.0), 12)
nar.root.location = (SEAT[0], SEAT[1], float(a.get('sz', 0.0))); nar.root.keyframe_insert('location', frame=nar.t + 14)
t_sit = nar.t + 8
nar.play('m_sit_down_chair_01', t_sit, None, blend=8)
t_idle = nar.t - 6
nar.play('m_sit_table_idle_neutral_01', t_idle, N - t_idle + 2, blend=14)
FILE = Vector((0.90, 1.76, 0.79))
rb.pose_add(nar, t_idle + 30, {'Spine1': (10, 0, 0), 'Head': (18, 0, 0)}, ramp=14)
nar.face(1, 'neutral'); nar.blinks(1, N, seed=4)
print('SIT', t_sit, t_idle)

fold = g['file_brown']
C.box('asi_file_base', (0.24, 0.32, 0.012), (FILE.x, FILE.y, FILE.z + 0.006), fold, coll)
C.box('asi_file_paper', (0.21, 0.29, 0.006), (FILE.x, FILE.y, FILE.z + 0.015), C.mat('paper2', (0.95, 0.94, 0.9), rough=0.8), coll)
hinge = bpy.data.objects.new('file_hinge', None); coll.objects.link(hinge)
hinge.location = (FILE.x - 0.12, FILE.y, FILE.z + 0.02)
cover = C.box('asi_file_cover', (0.24, 0.32, 0.008), (0.12, 0, 0.0), g['file_red'], coll); cover.parent = hinge
fo = t_idle + 40
for f, ang in ((1, 0), (fo, 0), (fo + 12, 172), (N, 172)):
    hinge.rotation_euler = (0, -math.radians(ang), 0); hinge.keyframe_insert('rotation_euler', frame=f)
# right hand turns the cover (IK to a target that follows the cover edge)
edge = bpy.data.objects.new('cover_edge', None); coll.objects.link(edge); edge.parent = hinge; edge.location = (0.2, 0.0, 0.03)
rb.ik_hand(nar, 'L', edge, fo - 6, fo + 16, ramp=6)

K = (-3.4, 3.2)
kon.place(1, K, 0); kon.face_dir(1, (-1.0, 0.0), 1)
kon.play('m_idle_neutral_03', 1, N, blend=1)
rb.pose_add(kon, 1, {'Head': (22, 0, 0)}, ramp=1); rb.pose_add(kon, 90, {'Head': (8, 0, -35)}, ramp=14); rb.pose_add(kon, 125, {'Head': (22, 0, 0)}, ramp=14)
kon.blinks(1, N, seed=6)
vis.place(1, (-2.6, float(a.get('vy', 0.32))), 180, z=float(a.get('vz', 0.0)))
vis.play('m_sit_chair_idle_neutral_01', 1, N, blend=1); vis.blinks(1, N, seed=8)
rb.pose_add(vis, 1, {'Head': (8, 0, 0)}, ramp=1); rb.pose_add(vis, 60, {'Head': (5, 0, 30)}, ramp=14); rb.pose_add(vis, 100, {'Head': (8, 0, 0)}, ramp=14)
for c in (nar, kon, vis):
    rb.finalize(c)

keys = []
for ff in list(range(1, 119, 9)) + [118]:
    s.frame_set(ff)
    p = nar.root.matrix_world.translation
    u = (ff - 1) / 117
    keys.append((ff, (-2.6 + 1.0 * u, -0.9 + 0.9 * u, 1.65), (p.x, p.y, 1.3)))
camA = C.camera('ps_A', lens=28)
C.cam_path(camA, keys, kind='smooth', handheld=0.5)
camB = C.camera('ps_B', lens=34)
C.cam_path(camB, [(119, (0.35, -0.9, 1.6), (0.95, 2.1, 1.2)), (290, (0.65, 0.45, 1.46), (0.95, 2.0, 1.05))], kind='inout')
C.run_segments([('s12a', 1, 118, camA), ('s12b', 119, N, camB)], a.get('out', '/home/user/project/renders_v2/frames'))
