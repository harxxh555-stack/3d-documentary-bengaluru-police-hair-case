"""h06 (local 1-231): survey diorama on a conference-room table. 100 wooden figurines on a hotel floor-plan board;
13 of them turn red one by one and tremble; then 9 of those pick up tiny suitcases and march off the board;
the last one topples off the table edge."""
import sys, math, random
sys.path.insert(0, '/home/user/project13/scripts')
from h13lib import *
from h13lib import C
from mathutils import Matrix

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=231)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.4
s.view_settings.exposure = 0.0
coll = C.collection('SET_survey')
C.color_world((0.015, 0.013, 0.012), 1.0)
wood = C.mat('sv_table', (0.30, 0.16, 0.07), rough=0.3, coat=0.5, kind='weave', bump=0.04)
board_m = C.mat('sv_board', (0.88, 0.85, 0.78), rough=0.6)
line_m = C.mat('sv_line', (0.35, 0.32, 0.28), rough=0.6)
white = C.mat('sv_pawn_w', (0.86, 0.80, 0.68), rough=0.45, coat=0.3, kind='weave', bump=0.02)
red = C.mat('sv_pawn_r', (0.80, 0.06, 0.05), rough=0.35, coat=0.5)
case_m = C.mat('sv_case', (0.12, 0.10, 0.09), rough=0.4)
# table, board (a printed hotel floor plan), wall + chairs blurred behind
_tab = C.box('sv_table', (2.2, 1.6, 0.06), (0, 0, 0.75), wood, coll, bevel=0.01)
for sx in (-1, 1):
    for sy in (-1, 1):
        C.box('sv_leg%d%d' % (sx, sy), (0.07, 0.07, 0.75), (sx * 1.0, sy * 0.7, 0.375), wood, coll)
_flr = C.box('sv_floor', (12, 12, 0.05), (0, 0, -0.025), C.mat('sv_carpet', (0.18, 0.12, 0.10), rough=0.95, kind='knit', bump=0.3), coll)
C.box('sv_wall', (12, 0.1, 4), (0, 2.5, 2), C.mat('sv_wall', (0.42, 0.38, 0.33), rough=0.8), coll)
for i in range(4):
    C.box('sv_window%d' % i, (0.9, 0.04, 1.6), (-2.4 + i * 1.6, 2.44, 1.8), emit_mat('sv_win', (0.55, 0.68, 0.95), 0.18), coll)
TZ = 0.78
B = 0.9                                         # board size
_brd = C.box('sv_board', (B, B, 0.008), (0, 0, TZ + 0.004), board_m, coll)
for i in range(11):
    t = -B / 2 + 0.05 + i * (B - 0.1) / 10
    C.box('sv_gx%d' % i, (0.002, B - 0.1, 0.001), (t, 0, TZ + 0.0085), line_m, coll)
    C.box('sv_gy%d' % i, (B - 0.1, 0.002, 0.001), (0, t, TZ + 0.0085), line_m, coll)
title = C.text3d('sv_title', 'USA HOTEL SURVEY', (0, -B / 2 - 0.06, TZ + 0.009), size=0.045, m=C.mat('sv_ink', (0.1, 0.1, 0.1), rough=0.6),
                 coll=coll, rot=(0, 0, 0), extrude=0.0005, font=FONT_B)
# props: coffee cup, notepad, pen
C.cyl('sv_cup', 0.045, 0.1, (-0.75, 0.45, TZ + 0.05), C.mat('sv_cup', (0.95, 0.95, 0.95), rough=0.15, coat=1.0), coll, verts=24)
C.cyl('sv_coffee', 0.04, 0.002, (-0.75, 0.45, TZ + 0.095), C.mat('sv_coffee', (0.12, 0.06, 0.03), rough=0.1), coll, verts=24)
C.box('sv_pad', (0.22, 0.3, 0.012), (-0.78, -0.25, TZ + 0.006), C.mat('sv_paper', (0.95, 0.94, 0.88), rough=0.7), coll, rot=(0, 0, 0.15))
C.cyl('sv_pen', 0.006, 0.16, (-0.72, -0.25, TZ + 0.018), C.mat('sv_pen', (0.05, 0.1, 0.35), rough=0.3), coll, rot=(math.radians(90), 0, 0.4))
# ---- conference-room detail: chairs, laptop, water glasses, a printed bar chart
_chair = C.mat('sv_chair', (0.08, 0.08, 0.09), rough=0.5)
for _i, (_cx, _cy, _rz) in enumerate(((-0.6, 1.15, 180), (0.3, 1.15, 180), (1.25, 1.1, 200), (-1.35, 0.3, 90))):
    C.box('sv_ch_seat%d' % _i, (0.5, 0.5, 0.08), (_cx, _cy, 0.48), _chair, coll, bevel=0.03, rot=(0, 0, math.radians(_rz)))
    _bx = _cx + 0.22 * math.sin(math.radians(_rz)); _by = _cy - 0.22 * math.cos(math.radians(_rz))
    C.box('sv_ch_back%d' % _i, (0.5, 0.07, 0.6), (_cx - (_bx - _cx), _cy - (_by - _cy), 0.85), _chair, coll, bevel=0.03, rot=(0, 0, math.radians(_rz)))
    C.cyl('sv_ch_post%d' % _i, 0.025, 0.45, (_cx, _cy, 0.225), _steel if '_steel' in dir() else _chair, coll, verts=10)
_lap = C.mat('sv_lap', (0.55, 0.56, 0.58), metal=0.8, rough=0.3)
C.box('sv_lap_base', (0.34, 0.24, 0.012), (0.75, 0.5, TZ + 0.006), _lap, coll, bevel=0.004, rot=(0, 0, math.radians(-20)))
C.box('sv_lap_scr', (0.34, 0.01, 0.22), (0.79, 0.61, TZ + 0.11), _lap, coll, bevel=0.004, rot=(math.radians(-15), 0, math.radians(-20)))
C.box('sv_lap_glow', (0.31, 0.005, 0.19), (0.787, 0.603, TZ + 0.11), emit_mat('sv_scr', (0.35, 0.5, 0.8), 0.45), coll, rot=(math.radians(-15), 0, math.radians(-20)))
for _i, _p in enumerate(((-0.55, 0.6), (-0.62, -0.62))):
    C.cyl('sv_glass%d' % _i, 0.035, 0.11, (_p[0], _p[1], TZ + 0.055), C.mat('sv_glass', (0.9, 0.95, 0.95), rough=0.02, transmission=1.0), coll, verts=20)
    C.cyl('sv_water%d' % _i, 0.032, 0.07, (_p[0], _p[1], TZ + 0.04), C.mat('sv_water', (0.8, 0.9, 0.95), rough=0.0, transmission=1.0), coll, verts=20)
for _i, _hgt in enumerate((0.25, 0.4, 0.13, 0.55)):    # printed survey chart pinned on the wall
    C.box('sv_bar%d' % _i, (0.12, 0.02, _hgt), (-1.9 + _i * 0.18, 2.43, 1.1 + _hgt / 2), C.mat('sv_bar%d' % _i, (0.75, 0.08, 0.06) if _i == 2 else (0.3, 0.35, 0.45), rough=0.6), coll)
C.box('sv_chart_bg', (0.85, 0.01, 0.8), (-1.63, 2.445, 1.42), C.mat('sv_chartbg', (0.92, 0.91, 0.87), rough=0.7), coll)
# lights
C.area('sv_lamp', (0, -0.2, 2.2), 1.2, 260, (1.0, 0.86, 0.68), target=(0, 0, TZ))
C.area('sv_rim', (1.8, 2.0, 1.6), 1.5, 160, (0.7, 0.8, 1.0), target=(0, 0, TZ))
C.area('sv_fill', (-2.0, -2.2, 1.8), 2.0, 90, (1.0, 0.92, 0.85), target=(0, 0, TZ))

# ---------------- rigid-body physics helpers
import bmesh
bpy.ops.rigidbody.world_add()
RBW = bpy.context.scene.rigidbody_world
RBW.substeps_per_frame = 30; RBW.solver_iterations = 30
RBW.point_cache.frame_start = 1; RBW.point_cache.frame_end = 231
RBC = bpy.data.collections.new('RigidBodyWorld'); RBW.collection = RBC

def rb_add(o, kind='ACTIVE', mass=0.02, fric=0.6, bounce=0.25, shape='CONVEX_HULL', sleep=False):
    RBC.objects.link(o)
    r = o.rigid_body; r.type = kind; r.collision_shape = shape; r.mass = mass
    r.friction = fric; r.restitution = bounce; r.use_margin = True; r.collision_margin = 0.0008
    r.linear_damping = 0.1; r.angular_damping = 0.15
    if sleep:
        r.use_deactivation = True; r.use_start_deactivated = True
        r.deactivate_linear_velocity = 0.02; r.deactivate_angular_velocity = 0.05
    return r

def pawn_mesh(name, loc, m, coll, s):
    """One solid figurine (base cone + head) with its origin at the base: a single rigid body."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=s * 0.45, radius2=s * 0.3, depth=s,
                          matrix=Matrix.Translation((0, 0, s * 0.5)))
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=s * 0.32, matrix=Matrix.Translation((0, 0, s * 1.25)))
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = C.new_obj(name, me, coll); o.location = loc; C.assign(o, m)
    return o

def kin(o, f, on):
    o.rigid_body.kinematic = on; o.rigid_body.keyframe_insert('kinematic', frame=f)
# ------------------------------------------------------------------ 100 figurines
S = 0.05
step = (B - 0.1) / 10
rng = random.Random(13)
ids = list(range(100))
red_ids = sorted(rng.sample(ids, 13), key=lambda i: (i // 10, i % 10))
leave_ids = red_ids[:9]
pos = {}
for i in ids:
    r, c = divmod(i, 10)
    p = Vector((-B / 2 + 0.05 + step * (c + 0.5), -B / 2 + 0.05 + step * (r + 0.5), TZ + 0.009))
    pos[i] = p
    if i in red_ids:
        n = red_ids.index(i)
        fr = 30 + n * 4                                   # turns red one by one (30..78)
        wr = pawn_mesh('pw%d' % i, p, white, coll, S)
        rr = pawn_mesh('pr%d' % i, p, red, coll, S)
        C.vis(wr, [(1, fr)]); C.vis(rr, [(fr + 1, 999)])
        rb_add(rr, mass=0.02); kin(rr, 1, True)        # animated (kinematic) while it acts; pushes the others
        # pop + tremble
        k(rr, fr, scale=(1, 1, 1)); k(rr, fr + 3, scale=(1.15, 1.15, 1.15)); k(rr, fr + 6, scale=(1, 1, 1))
        for f in range(fr + 6, 108, 2):
            k(rr, f, rot=(0, (3 if (f // 2 + n) % 2 else -3), 0))
        k(rr, 108, rot=(0, 0, 0))
        if i in leave_ids:
            # suitcase appears, then marches off towards the +x edge of the table in single file
            cs = C.box('case%d' % i, (0.022, 0.012, 0.017), (0.022, 0, 0.012), case_m, coll, bevel=0.002)
            cs.parent = rr
            C.vis(cs, [(112 + n * 3, 999)])
            m = leave_ids.index(i)
            f0 = 110 + m * 5
            exit_pt = Vector((B / 2 + 0.12, -0.02 + (m % 3 - 1) * 0.06, p.z - 0.009 + 0.0))
            k(rr, f0, loc=p, rot=(0, 0, 0))
            k(rr, f0 + 4, rot=(0, 0, math.atan2(exit_pt.y - p.y, exit_pt.x - p.x) - math.pi / 2 + math.pi / 2))
            d = (exit_pt - p).length
            nf = int(d / 0.025) + 6
            for j in range(0, nf + 1, 2):
                t = j / nf
                q = p.lerp(exit_pt, t)
                k(rr, f0 + 4 + j, loc=(q.x, q.y, q.z + (0.008 if (j // 2) % 2 else 0.0)))
            end = f0 + 4 + nf
            if m == 8:
                # the last one walks too far: wobbles at the table edge and topples off
                edge = Vector((1.1, exit_pt.y, TZ + 0.009))
                k(rr, end + 2, loc=exit_pt)
                for j in range(0, 14, 2):
                    q = exit_pt.lerp(edge, j / 14)
                    k(rr, end + 4 + j, loc=(q.x, q.y, q.z + (0.008 if (j // 2) % 2 else 0)))
                e2 = end + 18
                # one step past the edge, then physics takes over: gravity tips it off; it hits the floor and bounces
                k(rr, e2, loc=(edge.x + 0.012, edge.y, edge.z), rot=(0, 0, 0))
                kin(rr, e2, True); kin(rr, e2 + 1, False)
                print('falls at', e2)
    else:
        o = pawn_mesh('pw%d' % i, p, white, coll, S)
        rb_add(o, mass=0.02, sleep=True)                # real bodies: get shoved and topple when marched into
for _o, _sh in ((_tab, 'BOX'), (_flr, 'BOX'), (_brd, 'BOX')):
    rb_add(_o, kind='PASSIVE', shape=_sh, fric=0.7, bounce=0.35)
import time as _t; _t0 = _t.time()
bpy.ops.ptcache.bake_all(bake=True)
print('rigid bodies baked in %.0fs' % (_t.time() - _t0))
# ------------------------------------------------------------------ cameras
foc = empty('sv_focus', (0, 0, TZ), coll)
k(foc, 1, loc=(0, 0, TZ)); k(foc, 100, loc=(0.05, 0.05, TZ)); k(foc, 150, loc=(0.45, 0.0, TZ)); k(foc, 200, loc=(0.9, 0.0, TZ)); k(foc, 208, loc=(1.1, 0.04, TZ)); k(foc, 222, loc=(1.18, 0.05, 0.25)); k(foc, 231, loc=(1.2, 0.05, 0.05))
cA = C.camera('h06_cam', lens=35, dof_obj=foc, fstop=2.0)
C.cam_path(cA, [(1, (-0.55, -1.35, 1.75), (0.0, 0.0, TZ)),
                (90, (-0.25, -1.1, 1.45), (0.05, 0.05, TZ), 40),
                (140, (0.2, -0.95, 1.22), (0.45, 0.0, TZ), 40),
                (195, (0.6, -0.8, 1.1), (0.95, 0.0, TZ + 0.02), 40),
                (209, (0.72, -0.8, 1.02), (1.1, 0.04, TZ), 36),
                (231, (0.95, -1.05, 0.75), (1.22, 0.05, 0.12), 28)], kind='smooth')   # follow the fall down to the floor
a = C.args()
C.run_segments([('h06', 1, 231, cA)], a.get('out', OUT))
