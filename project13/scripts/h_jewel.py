"""h09 (local 1-219): Indian jewellery shop on Dhanteras. Macro on diyas and marigolds (1-60), rack to the glass counter
where a gold coin slides onto red velvet and glints (60-130); wide two-shot: the customer cheers, the jeweller claps
(130-219). Side-on camera, nobody addresses the lens."""
import sys, math, random
sys.path.insert(0, '/home/user/project13/scripts')
from h13lib import *
from h13lib import C
import rb

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=219)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.4
s.view_settings.exposure = 0.2
coll = C.collection('SET_jewel'); cast = C.collection('CAST')
C.color_world((0.02, 0.012, 0.008), 1.0)
rng = random.Random(9)
gold = C.mat('jw_gold', (1.0, 0.76, 0.33), metal=1.0, rough=0.12)
velvet = C.mat('jw_velvet', (0.22, 0.01, 0.02), rough=0.95, sheen=0.3, kind='knit', bump=0.2)
glass = C.mat('jw_glass', (0.9, 0.95, 0.95), rough=0.02, transmission=1.0, alpha=1.0)
teak = C.mat('jw_teak', (0.32, 0.15, 0.06), rough=0.3, coat=0.5, kind='weave', bump=0.05)
wall = C.mat('jw_wall', (0.30, 0.07, 0.06), rough=0.7, kind='weave', bump=0.05)
floor = C.mat('jw_floor', (0.75, 0.70, 0.62), rough=0.2, coat=0.5)
brass = C.mat('brass', (0.86, 0.66, 0.30), metal=1.0, rough=0.22)
clay = C.mat('jw_clay', (0.55, 0.22, 0.08), rough=0.8)
flame_m = emit_mat('jw_flame', (1.0, 0.6, 0.22), 30)
mari = [C.mat('jw_mari_o', (1.0, 0.45, 0.02), rough=0.8, kind='knit', bump=0.5), C.mat('jw_mari_y', (1.0, 0.75, 0.05), rough=0.8, kind='knit', bump=0.5)]
C.box('jw_floor', (10, 10, 0.05), (0, 0, -0.025), floor, coll)
C.box('jw_backwall', (10, 0.1, 4), (0, 1.9, 2), wall, coll)
C.box('jw_sidewall', (0.1, 10, 4), (-3.2, 0, 2), wall, coll)
C.box('jw_ceil', (10, 10, 0.05), (0, 0, 3.4), C.mat('jw_ceil', (0.9, 0.85, 0.75), rough=0.8), coll)
# back shelves with gold necklaces (torus) and bangles
for r in range(3):
    C.box('jw_shelf%d' % r, (3.4, 0.35, 0.04), (0, 1.7, 1.1 + r * 0.55), teak, coll)
    C.box('jw_shelfglow%d' % r, (3.3, 0.02, 0.02), (0, 1.55, 1.08 + r * 0.55), emit_mat('jw_led', (1.0, 0.85, 0.6), 8), coll)
    for j in range(9):
        x = -1.5 + j * 0.375
        if (r + j) % 2:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.012, location=(x, 1.62, 1.25 + r * 0.55), rotation=(math.radians(90), 0, 0))
        else:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.008, location=(x, 1.62, 1.18 + r * 0.55), rotation=(math.radians(75), 0, 0))
        o = bpy.context.active_object
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o); C.assign(o, gold)
        C.box('jw_stand%d%d' % (r, j), (0.14, 0.1, 0.02), (x, 1.62, 1.13 + r * 0.55), velvet, coll)
# glass counter: teak base + glass top, front at y=0 (customer side y<0), jeweller side y>0
C.box('jw_counter', (2.6, 0.7, 0.85), (0, 0.35, 0.425), teak, coll, bevel=0.01)
C.box('jw_counter_glass', (2.6, 0.7, 0.012), (0, 0.35, 0.86), glass, coll)
C.box('jw_counter_inside', (2.5, 0.6, 0.01), (0, 0.35, 0.80), velvet, coll)
for j in range(10):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.04, minor_radius=0.007, location=(-1.0 + j * 0.22, 0.3, 0.812), rotation=(0, 0, 0))
    o = bpy.context.active_object
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o); C.assign(o, gold)
TOP = 0.866
tray = C.box('jw_tray', (0.36, 0.26, 0.02), (0.05, 0.2, TOP + 0.01), velvet, coll, bevel=0.005)
# the gold coin (with an embossed '13'? no: a plain Lakshmi-style coin face is simplified to a ring + rim)
cb = C.cyl('jw_coin_b', 0.028, 0.004, (0, 0, 0), gold, coll, verts=48)
cr = C.cyl('jw_coin_r', 0.022, 0.0045, (0, 0, 0.0002), C.mat('jw_gold2', (1.0, 0.70, 0.28), metal=1.0, rough=0.3), coll, verts=48)
cr.parent = cb
coin = cb
# slide in (pushed by the jeweller), then flicked up spinning and released: real rigid-body fall, bounce and wobble-settle
k(coin, 1, loc=(0.38, 0.45, TOP + 0.022)); k(coin, 66, loc=(0.38, 0.45, TOP + 0.022))
k(coin, 84, loc=(0.05, 0.2, TOP + 0.022), rot=(0, 0, 0)); k(coin, 94, loc=(0.05, 0.2, TOP + 0.022), rot=(0, 0, 0))
k(coin, 98, loc=(0.05, 0.2, TOP + 0.085), rot=(55, 10, 300))
k(coin, 100, loc=(0.052, 0.198, TOP + 0.10), rot=(70, 15, 350))
bpy.ops.rigidbody.world_add()
_w = bpy.context.scene.rigidbody_world; _w.substeps_per_frame = 60; _w.solver_iterations = 40
_w.point_cache.frame_start = 1; _w.point_cache.frame_end = 219
_rbc = bpy.data.collections.new('RigidBodyWorld'); _w.collection = _rbc
_rbc.objects.link(coin); _r = coin.rigid_body
_r.type = 'ACTIVE'; _r.collision_shape = 'CONVEX_HULL'; _r.mass = 0.008; _r.friction = 0.8; _r.restitution = 0.35
_r.use_margin = True; _r.collision_margin = 0.0004; _r.angular_damping = 0.35; _r.linear_damping = 0.02
_r.kinematic = True; _r.keyframe_insert('kinematic', frame=1); _r.keyframe_insert('kinematic', frame=100)
_r.kinematic = False; _r.keyframe_insert('kinematic', frame=101)
_rbc.objects.link(tray); tray.rigid_body.type = 'PASSIVE'; tray.rigid_body.collision_shape = 'BOX'
tray.rigid_body.friction = 0.9; tray.rigid_body.restitution = 0.2
bpy.ops.ptcache.bake_all(bake=True)
_trace = []
for _f in range(100, 220, 4):
    bpy.context.scene.frame_set(_f); _m = coin.matrix_world
    _trace.append((_f, round(_m.translation.z - TOP, 3), round(math.degrees((_m.to_3x3() @ Vector((0, 0, 1))).angle(Vector((0, 0, 1)))), 0)))
print('coin trace', _trace)
bpy.context.scene.frame_set(1)
# glint: a tiny star flare that pops at 104-116
flare = C.sphere('jw_flare', 0.006, (0.06, 0.18, TOP + 0.085), emit_mat('jw_flare', (1, 0.95, 0.8), 120), coll)
bpy.context.scene.frame_set(124); _cp = coin.matrix_world.translation.copy(); bpy.context.scene.frame_set(1)
flare.location = (_cp.x + 0.01, _cp.y - 0.01, _cp.z + 0.03)      # glint follows where the coin really ended up
k(flare, 118, scale=(0.01, 0.01, 0.01)); k(flare, 124, scale=(1.4, 1.4, 1.4)); k(flare, 132, scale=(0.01, 0.01, 0.01))
# diyas + marigolds along the counter front edge and the floor rangoli
diya_lights = []
for i in range(7):
    x = -1.15 + i * 0.38
    for side, y, z in (('c', -0.04, TOP), ):
        C.cyl('jw_diya%d' % i, 0.04, 0.025, (x, y + 0.08, z + 0.0125), clay, coll, verts=16, r2=0.025)
        fl = C.sphere('jw_df%d' % i, 0.009, (x, y + 0.08, z + 0.04), flame_m, coll, scale=(1, 1, 2.2), seg=10, rings=6)
        L = bpy.data.lights.new('jw_dl%d' % i, 'POINT'); L.energy = 6; L.color = (1.0, 0.6, 0.25); L.shadow_soft_size = 0.02
        lo = bpy.data.objects.new('jw_dl%d' % i, L); lo.location = (x, y + 0.08, z + 0.06); coll.objects.link(lo)
        for f in range(1, 220, 3):
            L.energy = 6 * (0.75 + 0.5 * rng.random()); L.keyframe_insert('energy', frame=f)
            k(fl, f, scale=(1, 1, 2.0 + 0.5 * rng.random()))
# marigold garland swags along the back wall top
for g in range(3):
    for j in range(24):
        t = j / 23
        x = -1.6 + g * 1.1 + t * 1.1
        z = 2.95 - 0.35 * math.sin(math.pi * t)
        C.sphere('jw_mg%d_%d' % (g, j), 0.045, (x, 1.82, z), mari[(j + g) % 2], coll, seg=10, rings=6)
C.area('jw_key', (1.6, -1.6, 2.6), 1.6, 220, (1.0, 0.85, 0.65), target=(0, 0.3, 1.1))
C.area('jw_fill', (-2.0, -1.8, 2.2), 2.0, 110, (1.0, 0.75, 0.55), target=(0, 0.3, 1.2))
C.area('jw_top', (0, 0.3, 3.3), 1.6, 160, (1.0, 0.9, 0.75), target=(0, 0.3, 0.9))
# ------------------------------------------------------------------ cast
jw = rb.Char('jeweller', cast)
jw.place(1, (0.15, 0.95), 0)
jw.play('m_idle_neutral_01', 1, 60, blend=1)
jw.play('m_gestic_talk_neutral_02', 60, 70, blend=8)
jw.play('m_claphands_01', 138, 50, blend=8)
jw.play('m_idle_neutral_02', 186, 34, blend=8)
jw.face(1, 'smile', 0.6); jw.face(138, 'smile', 1.0, ramp=6); jw.blinks(1, 219, seed=31)
cu = rb.Char('cust', cast, name='customer')
cu.place(1, (0.05, -0.42), 180)
cu.play('f_idle_neutral_02', 1, 100, blend=1)
cu.play('f_gestic_talk_excited_01', 100, 36, blend=8)
cu.play('f_cheer_01', 136, 60, blend=8)
cu.play('f_idle_neutral_01', 194, 26, blend=8)
cu.face(1, 'neutral'); cu.face(104, 'smile', 0.9, ramp=6); cu.blinks(1, 219, seed=32)
rb.finalize(jw); rb.finalize(cu)
# ------------------------------------------------------------------ cameras
foc = empty('jw_focus', (-0.4, 0.04, TOP + 0.04), coll)
k(foc, 1, loc=(-0.4, 0.04, TOP + 0.04)); k(foc, 50, loc=(-0.4, 0.04, TOP + 0.04)); k(foc, 72, loc=(0.1, 0.25, TOP + 0.03)); k(foc, 125, loc=(0.06, 0.2, TOP + 0.04))
k(foc, 140, loc=(0.05, 0.25, 1.35))
cA = C.camera('h09_cam', lens=50, dof_obj=foc, fstop=2.2)
C.cam_path(cA, [(1, (-0.95, -0.45, TOP + 0.12), (-0.3, 0.05, TOP + 0.05), 60),
                (50, (-0.75, -0.4, TOP + 0.16), (-0.1, 0.1, TOP + 0.05), 60),
                (75, (0.45, -0.32, TOP + 0.25), (0.06, 0.22, TOP + 0.02), 60),
                (125, (0.38, -0.28, TOP + 0.22), (0.05, 0.2, TOP + 0.03), 70),
                (140, (1.6, -1.2, 1.55), (0.05, 0.25, 1.25), 32),
                (219, (1.75, -1.35, 1.58), (0.05, 0.25, 1.25), 30)], kind='smooth')
a = C.args()
C.run_segments([('h09', 1, 219, cA)], a.get('out', OUT))
