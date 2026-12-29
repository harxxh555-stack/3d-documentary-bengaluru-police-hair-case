"""Crash sequence (dramatised reconstruction, generic vehicles): a white SUV on a night highway runs into the rear of a
slow sand-laden tipper truck. Internal timeline runs at 120 fps so the slow-motion shot has real sub-frame motion.
Physics: 1-D momentum exchange (SUV 2.7 t, loaded truck 25 t, restitution 0.1) over a 0.13 s crush pulse; crush depth
integrated from relative velocity; SUV pitch from a damped spring driven by deceleration; sand, windscreen glass and
plastic debris are Newtonian particles (gravity, collisions with road, bodies, sand heap).
Shots: k01 aerial, k02 tracking, k03 approach, k04 wide impact (real time), k05 slow motion, k04b settle."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectks/scripts')
from kslib import *

FPS = 120
C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=int(12.0 * FPS))
s.render.fps = FPS
s.view_settings.exposure = 0.3
hdri_world('rogland_clear_night', 0.03, rot=200)
coll = C.collection('SET')
highway(coll, length=420, x0=-270, lamps=(-225, 135, 45))
nh_sign(coll, -95)
side_lamp(coll, 3)
side_lamp(coll, -120)
LANE = 1.9
car = suv('suv', C.collection('CAR'))
tr = sand_truck('truck', C.collection('TRUCK'))
R = car['root']; T = tr['root']
NOSE = 2.48
TI = 9.0                      # impact time (s)
F = lambda t: int(round(t * FPS)) + 1

# ------------------------------------------------------------------ 1-D dynamics
m1, m2 = 2700.0, 25000.0
v1, v2 = 16.7, 5.56          # 60 km/h vs 20 km/h
e = 0.1
vc = (m1 * v1 + m2 * v2) / (m1 + m2)
v1p = vc - e * (v1 - v2) * m2 / (m1 + m2)
v2p = vc + e * (v1 - v2) * m1 / (m1 + m2)
PULSE = 0.13
dt = 1.0 / FPS
N = F(12.0) + 2
xs = [0.0] * N; xt = [0.0] * N; vs = [0.0] * N; crush = [0.0] * N; vt_ = [0.0] * N
xt0 = 4.1 + v2 * (0 - TI)     # truck root x at t=0 (rear at 0 when t=TI)
xs0 = -NOSE + v1 * (0 - TI)
x1, x2, c = xs0, xt0, 0.0
for i in range(N):
    t = i * dt
    if t < TI:
        a1 = 0.0; a2 = 0.0; u1 = v1; u2 = v2
    elif t < TI + PULSE:
        q = (t - TI) / PULSE
        u1 = v1 + (v1p - v1) * q; u2 = v2 + (v2p - v2) * q
    else:
        tt = t - TI - PULSE
        u1 = max(0.0, v1p - 5.0 * tt)
        u2 = v2p if tt < 0.8 else max(0.0, v2p - 3.0 * (tt - 0.8))
    if i:
        x1 += u1 * dt; x2 += u2 * dt
    xs[i], xt[i], vs[i], vt_[i] = x1, x2, u1, u2
    gap = (x2 - 4.1) - (x1 + NOSE)
    c = max(c, -gap)
    crush[i] = c
CRUSH = max(crush)
print('crush depth %.2f m, v1p %.2f, v2p %.2f' % (CRUSH, v1p, v2p))

# pitch: damped spring driven by deceleration
w0, z0, G = 2 * math.pi * 1.6, 0.32, 0.055
th = [0.0] * N; thd = 0.0; thv = 0.0
yaw = [0.0] * N; ydr = [0.0] * N
for i in range(1, N):
    acc = -(vs[i] - vs[i - 1]) / dt
    thdd = -w0 * w0 * thv - 2 * z0 * w0 * thd + G * acc
    thd += thdd * dt; thv += thd * dt
    th[i] = max(-0.12, min(0.12, thv))
    t = i * dt
    if t > TI:
        u = min(1.0, (t - TI) / 0.9)
        yaw[i] = math.radians(-4.0) * (1 - (1 - u) ** 3)
        ydr[i] = -0.22 * (1 - (1 - u) ** 2)

# keyframes (every frame near impact, every 2 otherwise)
roll = 0.0; rollt = 0.0
for i in range(N):
    t = i * dt
    if i:
        roll += vs[i] * dt / SUV_WR; rollt += vt_[i] * dt / 0.53
    near = TI - 0.3 < t < TI + 1.5
    if not near and i % 2:
        continue
    f = i + 1
    R.location = (xs[i], LANE + ydr[i], 0.012 + abs(math.sin(th[i])) * 0.9)
    R.rotation_euler = (0, th[i], yaw[i])
    R.keyframe_insert('location', frame=f); R.keyframe_insert('rotation_euler', frame=f)
    T.location = (xt[i], LANE, 0)
    T.rotation_euler = (0, -0.25 * th[i], 0)
    T.keyframe_insert('location', frame=f); T.keyframe_insert('rotation_euler', frame=f)
    for w in car['wheels']:
        w.rotation_euler = (0, roll, 0); w.keyframe_insert('rotation_euler', frame=f)
    for w in tr['wheels']:
        w.rotation_euler = (0, rollt, 0); w.keyframe_insert('rotation_euler', frame=f)
for o in (R, T, *car['wheels'], *tr['wheels']):
    set_interp(o, 'LINEAR')

# crumple shape key driven by integrated crush
body = car['body']
crumple_keys(car, F(TI), frames=4, depth=CRUSH, seed=5, fascia=False)
sk = body.data.shape_keys.key_blocks['crash']
body.data.shape_keys.animation_data_clear()
for i in range(F(TI) - 2, F(TI + PULSE) + 3):
    sk.value = min(1.0, crush[i] / CRUSH); sk.keyframe_insert('value', frame=i + 1)
# fascia pieces follow the crush curve instead of a fixed 4-frame ramp
rnd = random.Random(11)
for o in car['front']:
    o.animation_data_clear()
    x0, z0_ = o.location.x, o.location.z
    rx, ry, rz = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.35, 0.35), rnd.uniform(-0.3, 0.3)
    dz = rnd.uniform(-0.04, 0.08)
    for i in range(F(TI) - 2, F(TI + PULSE) + 3):
        u = min(1.0, crush[i] / CRUSH)
        o.location = (x0 - CRUSH * 0.95 * u, o.location.y, z0_ + dz * u)
        o.rotation_euler = (rx * u, ry * u, rz * u)
        o.keyframe_insert('location', frame=i + 1); o.keyframe_insert('rotation_euler', frame=i + 1)

# ------------------------------------------------------------------ lights: beams, brake, hazards
bl, br = car['beams'][1], car['beams'][0]          # +y (left) beam breaks
for f, en in ((F(TI), 2600), (F(TI) + 2, 300), (F(TI) + 3, 2400), (F(TI) + 5, 0), (F(TI) + 9, 900), (F(TI) + 11, 0)):
    bl.data.energy = en; bl.data.keyframe_insert('energy', frame=f)
for f, en in ((F(TI), 2600), (F(TI) + 4, 1700)):
    br.data.energy = en; br.data.keyframe_insert('energy', frame=f)
for fc in C.fcurves(bl.data) + C.fcurves(br.data):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'
bulb = bpy.data.objects['suv_hlbulb1']
C.vis(bulb, [(0, F(TI) + 4)])
amber = emit_mat('hazard', (1.0, 0.45, 0.02), 0.0)
amb_node = amber.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for j in range(int((12.0 - TI - 1.2) * 1.5)):
    f_on = F(TI + 1.2 + j / 1.5)
    amb_node.default_value = 18.0; amb_node.keyframe_insert('default_value', frame=f_on)
    amb_node.default_value = 0.0; amb_node.keyframe_insert('default_value', frame=f_on + int(FPS / 3))
for fc in C.fcurves(amber.node_tree):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'
for nm, loc in (('hz_fl', (2.1, 0.86, 1.0)), ('hz_fr', (2.1, -0.86, 1.0)), ('hz_rl', (-2.42, 0.8, 1.18)), ('hz_rr', (-2.42, -0.8, 1.18))):
    hz = C.box(nm, (0.06, 0.08, 0.05), loc, amber, C.collection('CAR')); hz.parent = R

# ------------------------------------------------------------------ cracked windscreen overlay + airbags
ws_m = bpy.data.materials.new('ws_crack'); ws_m.use_nodes = True
nd, ln = ws_m.node_tree.nodes, ws_m.node_tree.links
p = nd['Principled BSDF']
vor = nd.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 9.0
tc = nd.new('ShaderNodeTexCoord'); ln.new(tc.outputs['Object'], vor.inputs['Vector'])
rmp = nd.new('ShaderNodeMapRange'); rmp.inputs['From Min'].default_value = 0.0; rmp.inputs['From Max'].default_value = 0.035
rmp.inputs['To Min'].default_value = 1.0; rmp.inputs['To Max'].default_value = 0.0
ln.new(vor.outputs['Distance'], rmp.inputs['Value'])
p.inputs['Base Color'].default_value = (0.9, 0.92, 0.95, 1); p.inputs['Roughness'].default_value = 0.2
ln.new(rmp.outputs['Result'], p.inputs['Alpha'])
p.inputs['Emission Color'].default_value = (0.8, 0.85, 0.9, 1); p.inputs['Emission Strength'].default_value = 0.15
ws_center = Vector(((0.95 + 0.05) / 2 - 0.02, 0, (1.13 + 1.80) / 2 + 0.02))
ang = math.atan2(1.80 - 1.13, 0.95 - 0.05)
ws = C.plane('ws_crack', 1.12, 1.45, ws_center, ws_m, C.collection('CAR'), rot=(0, ang, 0))
ws.parent = R
C.vis(ws, [(F(TI) + 3, N + 10)])
bag_m = C.mat('airbag', (0.92, 0.92, 0.9), rough=0.7, sheen=0.4)
bags = []
for s_ in (-1, 1):
    b = C.sphere('airbag%d' % s_, 0.3, (0.42, s_ * 0.42, 1.28), bag_m, C.collection('CAR'), scale=(0.8, 1, 0.9), seg=20, rings=12)
    b.parent = R
    k(b, F(TI) + 3, scale=0.01); k(b, F(TI) + 7, scale=(0.85, 1.05, 0.95)); k(b, F(TI) + 9, scale=(0.78, 1.0, 0.9))
    k(b, F(TI + 1.2), scale=(0.6, 0.85, 0.75))
    C.vis(b, [(F(TI) + 3, N + 10)])
    bags.append(b)

# ------------------------------------------------------------------ particles (Newtonian)
def collider(o, damp=0.6, fric=0.5, outer=0.02):
    md = o.modifiers.new('coll', 'COLLISION')
    o.collision.damping_factor = damp; o.collision.friction_factor = fric
    o.collision.thickness_outer = outer
    return md

road = bpy.data.objects['road']
collider(road, damp=0.7, fric=0.8, outer=0.01)
collider(body, damp=0.5, fric=0.6)
collider(tr['sand'], damp=0.9, fric=0.9)
collider(bpy.data.objects['truck_gate'], damp=0.6)
collider(bpy.data.objects['truck_floor'], damp=0.8)


def grain(name, m, r, kind='ico'):
    if kind == 'ico':
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r); bm.to_mesh(me); bm.free()
    else:   # flat shard
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0), (r, r * 0.2, 0), (r * 0.3, r * 0.9, 0.002)], [], [(0, 1, 2)])
    o = C.new_obj(name, me, C.collection('PROTO'))
    C.assign(o, m); o.location = (0, 0, -50)
    return o


def emitter(name, size, loc, rot, parent_o, count, f0, f1, inst, vel_n=1.0, obj_vel=1.0, align=(0, 0, 0), rand=0.5,
            size_rand=0.6, rot_dyn=True, life=3000, seed=0, scale=1.0):
    em = C.plane(name, size[0], size[1], loc, None, C.collection('FX'), rot=rot)
    em.parent = parent_o
    ps = em.modifiers.new(name + '_ps', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.count = count; st.frame_start = f0; st.frame_end = f1; st.lifetime = life
    st.emit_from = 'FACE'; st.use_emit_random = True
    st.normal_factor = vel_n; st.object_factor = obj_vel; st.factor_random = rand
    st.object_align_factor = align
    st.physics_type = 'NEWTON'; st.mass = 0.01
    st.render_type = 'OBJECT'; st.instance_object = inst
    st.particle_size = scale; st.size_random = size_rand
    st.use_rotations = True; st.rotation_mode = 'VEL'; st.rotation_factor_random = 1.0
    st.use_dynamic_rotation = rot_dyn; st.angular_velocity_mode = 'RAND'; st.angular_velocity_factor = 6.0
    st.use_die_on_collision = False
    st.show_unborn = False; st.use_dead = True
    ps.seed = seed
    ps.point_cache.frame_start = 1; ps.point_cache.frame_end = N + 5
    em.show_instancer_for_render = False
    return em


sand_m = bpy.data.materials['sand']
g_sand = grain('g_sand', sand_m, 0.011)
glass_m = C.mat('shard', (0.85, 0.9, 0.95), rough=0.02, coat=1.0, spec=1.0, emit=(0.6, 0.7, 0.8), emit_strength=0.15)
g_glass = grain('g_glass', glass_m, 0.03, kind='shard')
g_plast = grain('g_plast', C.mat('suv_plastic', (0.03, 0.03, 0.032), rough=0.7), 0.05, kind='shard')
g_hl = grain('g_hl', C.mat('hl_glass', (0.9, 0.92, 0.95), rough=0.05, coat=1), 0.04, kind='shard')
fi = F(TI)
# sand slops backwards over the tailgate as the truck is jolted forward
emitter('em_sand', (0.9, 2.1), (-3.5, 0, 2.95), (0, 0, 0), T, 9000, fi + 1, fi + 70, g_sand,
        vel_n=0.5, obj_vel=1.0, align=(-1.4, 0, 0), rand=0.35, seed=2, scale=1.3)
emitter('em_sand2', (0.25, 2.2), (-4.0, 0, 2.62), (0, math.radians(-60), 0), T, 4000, fi + 2, fi + 60, g_sand,
        vel_n=0.6, obj_vel=1.0, align=(-1.0, 0, 0), rand=0.5, seed=3, scale=1.1)
# windscreen glass bursts (inherits the car's motion, so it carries on forward as the SUV stops)
emitter('em_glass', (0.9, 1.3), ws_center + Vector((0.05, 0, 0)), (0, ang, 0), R, 700, fi + 3, fi + 10, g_glass,
        vel_n=1.6, obj_vel=1.0, rand=1.0, seed=4, scale=1.0)
emitter('em_hl', (0.15, 1.6), (2.5, 0, 0.9), (0, math.pi / 2, 0), R, 160, fi + 1, fi + 5, g_hl,
        vel_n=2.5, obj_vel=1.0, rand=1.2, seed=5, scale=1.0)
emitter('em_plast', (0.15, 1.7), (2.45, 0, 0.55), (0, math.pi / 2, 0), R, 90, fi + 1, fi + 6, g_plast,
        vel_n=3.0, obj_vel=1.0, rand=1.3, seed=6, scale=1.2)

# ------------------------------------------------------------------ cameras
def follow(cam, f0, f1, off, look_off, obj=R, shake=0.0, step=2, seed=1):
    rnd_ = random.Random(seed)
    for f in range(f0, f1 + 1, step):
        s.frame_set(f)
        M = obj.matrix_world.copy()
        base = Vector((obj.location.x, obj.location.y, 0))
        p_ = base + Vector(off(f)) + Vector((rnd_.gauss(0, shake), rnd_.gauss(0, shake), rnd_.gauss(0, shake)))
        tgt = base + Vector(look_off(f))
        cam.location = p_; cam.rotation_euler = look_euler(p_, tgt, cam.rotation_euler.copy())
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    set_interp(cam, 'BEZIER')

cams = {}
# k01 aerial: drone glides above and behind, the SUV's lights run ahead
c1 = C.camera('k01_cam', lens=24); cams['k01'] = c1
follow(c1, F(0.0), F(4.2), lambda f: (-14 + 0.9 * (f / FPS), -9.0, 21 - 1.2 * (f / FPS)), lambda f: (16, 1.5, 0), step=8)
# k02 tracking: low, left-front of the car (shoulder side), slight handheld
c2 = C.camera('k02_cam', lens=32); cams['k02'] = c2
follow(c2, F(4.0), F(7.5), lambda f: (6.5 - 0.8 * ((f / FPS) - 4), 2.6 + 0.5 * ((f / FPS) - 4) / 3.5, 0.7),
       lambda f: (0.6, 0, 0.85), shake=0.006, step=2, seed=2)
# k03 behind and above the SUV: the truck's tail lights grow out of the dark
c3 = C.camera('k03_cam', lens=35); cams['k03'] = c3
follow(c3, F(7.4), F(9.0), lambda f: (-7.0, 0.7, 2.4), lambda f: (10, 0, 1.2), shake=0.004, step=2, seed=3)
# k04 wide side, static on the shoulder with a camera jolt at impact
c4 = C.camera('k04_cam', lens=26); cams['k04'] = c4
p4 = Vector((-3.0, 9.0, 1.4)); t4 = Vector((-0.5, LANE, 1.0))
for f in range(F(8.4), F(12.0) + 1, 2):
    t = (f - 1) / FPS
    j = 0.0
    if t > TI:
        j = 0.05 * math.exp(-(t - TI) / 0.25) * math.sin((t - TI) * 60)
    pan = Vector((min(3.5, max(0, (t - TI)) * 3.0), 0, 0))
    c4.location = p4 + Vector((0, 0, j)); c4.rotation_euler = look_euler(c4.location, t4 + pan, c4.rotation_euler.copy())
    c4.keyframe_insert('location', frame=f); c4.keyframe_insert('rotation_euler', frame=f)
# k05 slow motion: low front-left 3/4 close on the point of impact
c5 = C.camera('k05_cam', lens=32); cams['k05'] = c5
for f in range(F(TI - 0.06), F(TI + 0.75) + 1, 2):
    t = (f - 1) / FPS
    q = (t - (TI - 0.06)) / 0.81
    p5 = Vector((0.2 + 0.5 * q, LANE + 5.2 - 0.5 * q, 1.0 + 0.1 * q))
    c5.location = p5; c5.rotation_euler = look_euler(p5, compat=c5.rotation_euler.copy(), tgt= Vector((0.2 + 0.7 * q, LANE, 1.05)))
    c5.keyframe_insert('location', frame=f); c5.keyframe_insert('rotation_euler', frame=f)
for c_ in (c4, c5):
    set_interp(c_, 'BEZIER')
for c_ in (c1, c2, c3, c4, c5):
    unwrap_rot(c_)
dof5 = c5.data.dof; dof5.use_dof = True; dof5.aperture_fstop = 4.0; dof5.focus_distance = 5.0

for o in [ob for ob in bpy.data.objects if ob.name.startswith('pole') or ob.name.startswith('trunk')]:
    pass

# ------------------------------------------------------------------ bake + render
if 'dbg' in C.args():
    for ff in range(F(TI) + 4, F(TI) + 13):
        s.frame_set(ff)
        print('CAMF', ff - F(TI), tuple(round(v, 2) for v in c5.matrix_world.translation), tuple(round(math.degrees(v), 1) for v in c5.rotation_euler))
    s.frame_set(F(TI) + 8)
    cp = c5.matrix_world.translation
    dg = bpy.context.evaluated_depsgraph_get()
    for inst in dg.object_instances:
        ob = inst.object
        if ob.type not in ('MESH', 'CURVE', 'FONT'):
            continue
        M = inst.matrix_world
        bb = [M @ Vector(c) for c in ob.bound_box]
        cen = sum(bb, Vector()) / 8
        rad = max((v - cen).length for v in bb)
        if (cen - cp).length - rad < 2.5:
            print('NEAR', ob.name, inst.is_instance, tuple(round(v, 2) for v in cen), round(rad, 2))
    raise SystemExit
print('baking particles ...')
bpy.ops.ptcache.bake_all(bake=True)
a = C.args()
SEG = [('k01', 0.0, 4.0, 4, c1), ('k02', 4.0, 7.3, 4, c2), ('k03', 7.4, TI - 0.02, 4, c3),
       ('k04', 8.6, 11.6, 4, c4), ('k05', TI - 0.05, TI + 0.70, 1, c5)]
only = a.get('only')
if 'probe' in a:
    s.render.resolution_percentage = 30; s.cycles.samples = 8
else:
    s.render.resolution_percentage = int(float(a.get('res', 0.6667)) * 100); s.cycles.samples = int(a.get('spp', 12))
for name, t0, t1, step, cam in SEG:
    if only and name not in only.split(','):
        continue
    s.camera = cam
    s.render.motion_blur_shutter = 0.45 * step
    d = os.path.join(a.get('out', OUT), ('probe_' if 'probe' in a else '') + name)
    os.makedirs(d, exist_ok=True)
    frames = list(range(F(t0), F(t1) + 1, step))
    if 'probe' in a:
        frames = [frames[int(len(frames) * q)] for q in (0.2, 0.5, 0.85)]
    if 'fl' in a:
        frames = [F(TI) + int(x) for x in a['fl'].split(',')]
    for n_, f in enumerate(frames):
        pth = os.path.join(d, '%04d.jpg' % (n_ + 1 if 'probe' not in a else frames.index(f) + 1))
        if os.path.exists(pth):
            continue
        s.frame_set(f)
        s.render.filepath = pth
        bpy.ops.render.render(write_still=True)
