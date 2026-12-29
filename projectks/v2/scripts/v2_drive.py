"""Khan Sir accident v2: drive + collision (dramatised reconstruction, generic people and vehicles).
Thick fog on the Patna-Ara highway near a generic toll plaza signed SAKADDI TOLL PLAZA; a white Fortuner-style SUV
passes the plaza, then meets a stationary sand-laden truck in its lane (the version most reports describe; the
direction is NOT labelled on screen). Internal timeline 120 fps; each shot renders with its own frame step.
Physics: speed profile (toll slow-down, acceleration, emergency brake + swerve), 1-D momentum exchange
(SUV 2.7 t at ~11 m/s vs braked loaded truck 25 t, restitution 0.1, 0.13 s pulse), crush from relative motion, pitch
spring, sand / glass / chips / sparks as Newtonian particles with collisions.
Shots: s01 hook slow-mo, s03 drone, s04 toll plaza, s05 driver POV, s06 hands, s07a side wide, s07b low, s07c cabin."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
from ks2lib import *
import rb

FPS = 120
A = C.args()
C.reset()
s = C.setup_render(res_scale=0.6667, samples=10, frame_start=1, frame_end=int(11.0 * FPS))
s.render.fps = FPS
s.view_settings.exposure = float(A.get('exp', -0.2))
s.cycles.volume_bounces = 0
hdri_world('rogland_clear_night', 0.02, rot=200)
FOGV = fog_world(s.world, density=float(A.get('fog', 0.035)), color=(0.55, 0.57, 0.6), anis=0.45)
coll = C.collection('SET')
highway(coll, length=520, x0=-420, lamps=(-405, 135, 45), trees=True)
side_lamp(coll, 6)
LANE = 1.9
car = fortuner('suv', C.collection('CAR'))
tr = sand_truck('truck', C.collection('TRUCK'))
R = car['root']; T = tr['root']
NOSE = 2.36
TI = 9.0
F = lambda t: int(round(t * FPS)) + 1
dt = 1.0 / FPS
N = F(11.0) + 2

# ------------------------------------------------------------------ SUV speed profile (m/s)
T_BRAKE = TI - 0.75


def v_pre(t):
    if t < 2.4:
        return 15.0
    if t < 3.4:
        return 15.0 - 7.0 * (t - 2.4)              # slowing for the plaza
    if t < 4.2:
        return 8.0
    if t < T_BRAKE:
        return min(16.7, 8.0 + 2.8 * (t - 4.2))
    return max(0.0, 16.7 - 7.5 * (t - T_BRAKE))   # emergency brake (tyres lock)


V_IMP = v_pre(TI)
m1, m2, e = 2700.0, 25000.0, 0.1
v1p = (m1 * V_IMP - m2 * e * V_IMP) / (m1 + m2)
v2p = (m1 * V_IMP + m1 * e * V_IMP) / (m1 + m2)
PULSE = 0.13
# integrate nose position relative to impact (nose at x=0 at TI)
xs = [0.0] * N; vs = [0.0] * N
x = 0.0
for i in range(N):
    t = i * dt
    if t <= TI:
        u = v_pre(t)
    elif t < TI + PULSE:
        u = V_IMP + (v1p - V_IMP) * (t - TI) / PULSE
    else:
        u = max(0.0, v1p - 4.0 * (t - TI - PULSE))
    vs[i] = u
# position: x(TI) = -NOSE (root), integrate backwards / forwards
iT = F(TI) - 1
xs[iT] = -NOSE
for i in range(iT - 1, -1, -1):
    xs[i] = xs[i + 1] - vs[i] * dt
for i in range(iT + 1, N):
    xs[i] = xs[i - 1] + vs[i] * dt
# truck: braked, jolted forward by the hit then stops (6 m/s^2)
xt = [4.1] * N; vt = [0.0] * N
for i in range(iT + 1, N):
    t = i * dt
    if t < TI + PULSE:
        u = v2p * (t - TI) / PULSE
    else:
        u = max(0.0, v2p - 6.0 * (t - TI - PULSE))
    vt[i] = u; xt[i] = xt[i - 1] + u * dt
crush = [0.0] * N; c = 0.0
for i in range(N):
    gap = (xt[i] - 4.1) - (xs[i] + NOSE)
    c = max(c, -gap); crush[i] = c
CRUSH = max(crush)
# lateral: plaza lane y=2.6 -> lane 1.9; swerve right (-y) during the emergency brake; yaw from the offset hit
def y_of(t):
    if t < 5.5:
        y = 2.6
    elif t < 7.0:
        q = (t - 5.5) / 1.5; y = 2.6 - 0.7 * (q * q * (3 - 2 * q))
    else:
        y = 1.9
    if t > T_BRAKE:
        q = min(1.0, (t - T_BRAKE) / 0.6); y -= 0.38 * q * q
    return y
yaw_ = [0.0] * N; yy = [0.0] * N
for i in range(N):
    t = i * dt
    yy[i] = y_of(min(t, TI))
    yaw = 0.0
    if T_BRAKE < t <= TI:
        yaw = math.radians(-5.0) * min(1.0, (t - T_BRAKE) / 0.5)
    if t > TI:
        q = min(1.0, (t - TI) / 0.8)
        yaw = math.radians(-5.0) + math.radians(-7.0) * (1 - (1 - q) ** 3)
        yy[i] = y_of(TI) - 0.18 * (1 - (1 - q) ** 2)
    yaw_[i] = yaw
# pitch spring
w0, z0, G = 2 * math.pi * 1.6, 0.32, 0.055
th = [0.0] * N; thd = 0.0; thv = 0.0
for i in range(1, N):
    acc = -(vs[i] - vs[i - 1]) / dt
    thdd = -w0 * w0 * thv - 2 * z0 * w0 * thd + G * acc
    thd += thdd * dt; thv += thd * dt
    th[i] = max(-0.12, min(0.12, thv))
print('V_IMP %.2f  v1p %.2f  v2p %.2f  crush %.2f  start x %.1f' % (V_IMP, v1p, v2p, CRUSH, xs[0]))

roll = 0.0
for i in range(N):
    t = i * dt
    if i and t < T_BRAKE:
        roll += vs[i] * dt / WR                    # wheels lock under the emergency brake
    near = TI - 1.0 < t < TI + 1.2
    if not near and i % 2:
        continue
    f = i + 1
    R.location = (xs[i], yy[i], 0.012 + abs(math.sin(th[i])) * 0.9)
    R.rotation_euler = (0, th[i], yaw_[i])
    R.keyframe_insert('location', frame=f); R.keyframe_insert('rotation_euler', frame=f)
    T.location = (xt[i], LANE, 0); T.rotation_euler = (0, -0.2 * th[i] if t > TI else 0, 0)
    T.keyframe_insert('location', frame=f); T.keyframe_insert('rotation_euler', frame=f)
    for w in car['wheels']:
        w.rotation_euler = (0, roll, 0); w.keyframe_insert('rotation_euler', frame=f)
for o in (R, T, *car['wheels']):
    set_interp(o, 'LINEAR')
fi = F(TI)

# ------------------------------------------------------------------ toll plaza (car under the canopy at t~3.9)
PLAZA_X = xs[F(3.9) - 1] + 1.5
toll_plaza(coll, x=PLAZA_X)
print('PLAZA_X', round(PLAZA_X, 1))

# ------------------------------------------------------------------ crumple keyed from the crush curve
sks = crumple2(car, fi, frames=4, depth=CRUSH, seed=5)
for sk in sks:
    sk.id_data.animation_data_clear()
    for i in range(fi - 2, F(TI + PULSE) + 3):
        sk.value = min(1.0, crush[i - 1] / CRUSH); sk.keyframe_insert('value', frame=i)

# lights: left beam dies, right flickers; projector emission follows
bl, br = car['beams'][1], car['beams'][0]
for f_, en in ((fi, 2800), (fi + 2, 300), (fi + 3, 2400), (fi + 5, 0)):
    bl.data.energy = en; bl.data.keyframe_insert('energy', frame=f_)
for f_, en in ((fi, 2800), (fi + 4, 1500), (fi + 30, 1500), (fi + 32, 200), (fi + 36, 1400), (fi + 70, 1400), (fi + 72, 0), (fi + 78, 1300)):
    br.data.energy = en; br.data.keyframe_insert('energy', frame=f_)
hm = car['head'][1].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f_, en in ((fi, 26), (fi + 2, 3), (fi + 3, 20), (fi + 5, 0)):
    hm.default_value = en; hm.keyframe_insert('default_value', frame=f_)
for fc in C.fcurves(bl.data) + C.fcurves(br.data) + C.fcurves(car['head'][1].node_tree):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'
# brake lights brighten under braking
tl = bpy.data.materials['f_tail'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
tl.default_value = 6; tl.keyframe_insert('default_value', frame=F(T_BRAKE))
tl.default_value = 30; tl.keyframe_insert('default_value', frame=F(T_BRAKE) + 2)

# ------------------------------------------------------------------ cabin: steering wheel, wipers, driver, airbags, crack
CAB = C.collection('CABIN')
wm = C.mat('f_wheelm', (0.03, 0.03, 0.03), rough=0.55)
swp = empty('steer_piv', (0.34, -0.42, 1.22), CAB); swp.parent = R
swp.rotation_euler = (0, math.radians(-62), 0)             # wheel plane faces the driver
sw_spin = empty('steer_spin', (0, 0, 0), CAB); sw_spin.parent = swp
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.018, major_segments=40, minor_segments=10)
rim = bpy.context.active_object; rim.name = 'steer_rim'
for c_ in rim.users_collection:
    c_.objects.unlink(rim)
CAB.objects.link(rim); rim.parent = sw_spin; C.assign(rim, wm)
hub = C.cyl('steer_hub', 0.075, 0.06, (0, 0, 0), wm, CAB, verts=20); hub.parent = sw_spin
for a_ in (0, 120, 240):
    sp_ = C.box('steer_spoke%d' % a_, (0.18, 0.03, 0.015), (0.09 * math.cos(math.radians(a_ - 90)), 0.09 * math.sin(math.radians(a_ - 90)), 0), wm, CAB,
                rot=(0, 0, math.radians(a_ - 90)))
    sp_.parent = sw_spin
col_ = C.cyl('steer_col', 0.03, 0.30, (0.47, -0.42, 1.15), wm, CAB, rot=(0, math.radians(-62), 0)); col_.parent = R
# jerk to the right at T_BRAKE (wheel turns clockwise from the driver's view)
for f_, ang in ((F(T_BRAKE) - 1, 0), (F(T_BRAKE + 0.2), -75), (F(TI), -60), (F(TI + 0.3), -40)):
    sw_spin.rotation_euler = (0, 0, math.radians(ang)); sw_spin.keyframe_insert('rotation_euler', frame=f_)
# instrument cluster glow
clus = C.box('cluster', (0.02, 0.28, 0.08), (0.60, -0.42, 1.12), emit_mat('cluster_m', (0.35, 0.7, 1.0), 0.6), CAB, rot=(0, math.radians(-30), 0))
clus.parent = R
dtop = C.box('dash_top', (0.55, 1.70, 0.05), (0.72, 0, 1.06), C.mat('f_dash', (0.05, 0.045, 0.04), rough=0.7), CAB, bevel=0.02)
dtop.parent = R
cabl = C.point('cab_fill', (-0.4, 0, 1.70), 1.6, color=(1.0, 0.85, 0.7), radius=0.45); cabl.parent = R
cabl.visible_camera = False; cabl.visible_glossy = False
# wipers: pivots on the windscreen base, sweeping up the glass
nrm = Vector((0.70, 0, 0.92)).normalized()
wiper_m = C.mat('wiper_m', (0.02, 0.02, 0.02), rough=0.5)
for nm_, wy, ph in (('wip_r', -0.30, 0.0), ('wip_l', 0.22, 0.0)):
    pv = empty(nm_ + '_piv', (0.93, wy, 1.17), CAB); pv.parent = R
    pv.rotation_mode = 'QUATERNION'; pv.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(nrm)
    arm = empty(nm_ + '_arm', (0, 0, 0), CAB); arm.parent = pv
    bl_ = C.box(nm_ + '_blade', (0.02, 0.62, 0.018), (0, 0.31, 0.012), wiper_m, CAB); bl_.parent = arm
    period = 1.25
    t_ = 0.0
    while t_ < 11.0:
        for q, ang in ((0.0, -8), (0.5, -110), (1.0, -8)):
            arm.rotation_euler = (0, 0, math.radians(ang)); arm.keyframe_insert('rotation_euler', frame=F(t_ + q * period))
        t_ += period
# crack overlay (spreads from the impact point a few ms after the hit)
png = crack_png(V2 + '/assets/crack.png')
os.makedirs(V2 + '/assets', exist_ok=True)
crk = crack_mat('ws_crack_m', png, f_on=fi + 2, cx=0.62, cy=0.40, spread_frames=5, strength=1.0)
crk.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.6
ws = windscreen_overlay(car, CAB, crk)
# airbags: steering (towards the driver) + passenger
bag_s = airbag('airbag_drv', CAB, (0, 0, 0), r=0.30, f_pop=fi + 3, flat=0.55)
bag_s.parent = swp; bag_s.location = (0, 0, 0.16)
bag_p = airbag('airbag_pas', CAB, (0.50, 0.42, 1.25), r=0.33, f_pop=fi + 4, flat=0.6)
bag_p.parent = R
for b in (bag_s, bag_p):
    C.vis(b, [(fi + 3, N + 10)])
# driver (generic): seated on the right (RHD), hands on the wheel via IK, lurches forward at the impact
drv = rb.Char('byst2', CAB, name='driver')
drv.place(1, (-0.06, -0.42), 90, z=float(A.get('drvz', 0.24)))
drv.play('m_sit_chair_idle_neutral_01', 1, N)
drv.root.parent = R
for f_, dx, pit in ((fi, 0.0, 0), (fi + 7, 0.17, 18), (fi + 14, 0.20, 22), (fi + 40, 0.06, 6), (fi + 90, 0.03, 4)):
    drv.root.location = (-0.06 + dx, -0.42, float(A.get('drvz', 0.24))); drv.root.keyframe_insert('location', frame=f_)
rb.pose_add(drv, fi + 7, {'Spine': (15, 0, 0), 'Head': (20, 0, 0)}, ramp=7, hold=fi + 30)
ARMS = {'R UpperArm': tuple(float(v) for v in A.get('ua', '-42,0,0').split(',')), 'L UpperArm': tuple(float(v) for v in A.get('ual', '-42,0,0').split(',')),
        'R Forearm': tuple(float(v) for v in A.get('fa', '0,0,15').split(',')), 'L Forearm': tuple(float(v) for v in A.get('fal', '0,0,15').split(','))}
rb.pose_add(drv, 30, dict({'Head': (0, 0, 15)}, **ARMS), ramp=20, hold=N)
rb.pose_add(drv, F(T_BRAKE) + 6, {'Spine': (-8, 0, 0), 'Head': (-10, 0, 15)}, ramp=6, hold=fi - 2)
rb.finalize(drv)
if False:
    pass


# hazard / amber (start a while after the impact; mostly for continuity)
# ------------------------------------------------------------------ particles
def collider(o, damp=0.6, fric=0.5, outer=0.02):
    o.modifiers.new('coll', 'COLLISION')
    o.collision.damping_factor = damp; o.collision.friction_factor = fric; o.collision.thickness_outer = outer


collider(bpy.data.objects['road'], damp=0.7, fric=0.8, outer=0.01)
collider(car['body'], damp=0.5, fric=0.6)
collider(tr['sand'], damp=0.9, fric=0.9)
collider(bpy.data.objects['truck_gate'], damp=0.6)
collider(bpy.data.objects['truck_floor'], damp=0.8)
PROTO = C.collection('PROTO')


def grain(name, m, r):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r); bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, PROTO); C.assign(o, m); o.location = (0, 0, -50)
    return o


def emitter(name, size, loc, rot, parent_o, count, f0, f1, inst, vel_n=1.0, obj_vel=1.0, align=(0, 0, 0), rand=0.5,
            size_rand=0.6, life=3000, seed=0, scale=1.0, mass=0.01, grav=1.0, drag=0.0):
    em = C.plane(name, size[0], size[1], loc, None, C.collection('FX'), rot=rot)
    em.parent = parent_o
    ps = em.modifiers.new(name + '_ps', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.count = count; st.frame_start = f0; st.frame_end = f1; st.lifetime = life
    st.emit_from = 'FACE'; st.use_emit_random = True
    st.normal_factor = vel_n; st.object_factor = obj_vel; st.factor_random = rand
    st.object_align_factor = align
    st.physics_type = 'NEWTON'; st.mass = mass; st.effector_weights.gravity = grav; st.drag_factor = drag
    st.render_type = 'OBJECT'; st.instance_object = inst
    st.particle_size = scale; st.size_random = size_rand
    st.use_rotations = True; st.rotation_mode = 'VEL'; st.rotation_factor_random = 1.0
    st.use_dynamic_rotation = True; st.angular_velocity_mode = 'RAND'; st.angular_velocity_factor = 6.0
    st.show_unborn = False; st.use_dead = life > 100
    ps.seed = seed
    ps.point_cache.frame_start = 1; ps.point_cache.frame_end = N + 5
    em.show_instancer_for_render = False
    return em


g_sand = grain('g_sand', bpy.data.materials['sand'], 0.011)
glass_m = C.mat('shard', (0.85, 0.9, 0.95), rough=0.02, coat=1.0, spec=1.0, emit=(0.6, 0.7, 0.8), emit_strength=0.25)
g_glass = chip_obj('g_glass', PROTO, glass_m, size=0.016, seed=2)
g_hl = chip_obj('g_hl', PROTO, C.mat('hlchip', (0.9, 0.92, 0.95), rough=0.05, coat=1, emit=(0.9, 0.9, 1.0), emit_strength=0.3), size=0.014, seed=3)
g_chip = chip_obj('g_chip', PROTO, C.mat('chip_m', (0.05, 0.05, 0.055), rough=0.6), size=0.02, seed=4)
g_spark = spark_obj('g_spark', PROTO)
ws_c = Vector((0.47, 0.0, 1.49)); ws_ang = math.atan2(0.70, 0.92)
emitter('em_sand', (0.9, 2.1), (-3.5, 0, 2.95), (0, 0, 0), T, 9000, fi + 1, fi + 70, g_sand, vel_n=0.5, align=(-1.4, 0, 0), rand=0.35, seed=2, scale=1.3)
emitter('em_sand2', (0.25, 2.2), (-4.0, 0, 2.62), (0, math.radians(-60), 0), T, 4000, fi + 2, fi + 60, g_sand, vel_n=0.6, align=(-1.0, 0, 0), rand=0.5, seed=3, scale=1.1)
emitter('em_glass', (0.8, 1.2), ws_c, (0, ws_ang, 0), R, 900, fi + 3, fi + 10, g_glass, vel_n=1.8, rand=1.0, seed=4)
emitter('em_hl', (0.12, 1.5), (2.37, 0, 0.95), (0, math.pi / 2, 0), R, 260, fi + 1, fi + 5, g_hl, vel_n=2.8, rand=1.3, seed=5)
emitter('em_chip', (0.12, 1.6), (2.33, 0, 0.55), (0, math.pi / 2, 0), R, 120, fi + 1, fi + 6, g_chip, vel_n=3.2, rand=1.3, seed=6)
emitter('em_spark', (0.1, 1.2), (2.36, 0, 0.62), (0, math.pi / 2, 0), R, 220, fi, fi + 6, g_spark, vel_n=5.0, rand=2.2, seed=7,
        life=36, scale=1.0, size_rand=0.5, grav=0.5)

smoke_m = bpy.data.materials.new('tyre_smoke'); smoke_m.use_nodes = True
_nd = smoke_m.node_tree.nodes; _nd.remove(_nd['Principled BSDF'])
_pv = _nd.new('ShaderNodeVolumePrincipled'); _pv.inputs['Color'].default_value = (0.75, 0.75, 0.76, 1); _pv.inputs['Density'].default_value = 1.6
smoke_m.node_tree.links.new(_pv.outputs['Volume'], _nd['Material Output'].inputs['Volume'])
g_smoke = C.sphere('g_smoke', 0.18, (0, 0, -50), smoke_m, PROTO, seg=12, rings=8)
for k_, wy in enumerate((0.80, -0.80)):
    emitter('em_smoke%d' % k_, (0.3, 0.2), (FA - 0.25, wy, 0.04), (0, 0, 0), R, 70, F(T_BRAKE) + 3, fi, g_smoke, vel_n=0.4, obj_vel=0.0,
            rand=0.4, seed=10 + k_, life=90, scale=1.0, size_rand=0.7, grav=-0.05, drag=0.6)
# ------------------------------------------------------------------ cameras
def follow(cam, t0, t1, off, look_off, shake=0.0, step=2, seed=1):
    rnd_ = random.Random(seed)
    for f in range(F(t0), F(t1) + 1, step):
        i = f - 1
        base = Vector((xs[i], yy[i], 0))
        p_ = base + Vector(off((f - 1) / FPS)) + Vector((rnd_.gauss(0, shake), rnd_.gauss(0, shake), rnd_.gauss(0, shake)))
        tgt = base + Vector(look_off((f - 1) / FPS))
        cam.location = p_; cam.rotation_euler = look_euler(p_, tgt, cam.rotation_euler.copy())
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    set_interp(cam, 'BEZIER')


def static_path(cam, t0, t1, p_fn, t_fn, step=2, shake_fn=None):
    for f in range(F(t0), F(t1) + 1, step):
        t = (f - 1) / FPS
        p_ = Vector(p_fn(t)); tg = Vector(t_fn(t))
        if shake_fn:
            p_ += Vector(shake_fn(t))
        cam.location = p_; cam.rotation_euler = look_euler(p_, tg, cam.rotation_euler.copy())
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    set_interp(cam, 'BEZIER')


def jolt(t, amp=0.05, tau=0.25, w=55):
    if t < TI:
        return (0, 0, 0)
    a = amp * math.exp(-(t - TI) / tau)
    return (0.3 * a * math.sin((t - TI) * w * 0.7), 0.5 * a * math.cos((t - TI) * w * 1.3), a * math.sin((t - TI) * w))


cams = {}
# s03 drone: high behind, descending and pushing in; headlights cut the fog
c = C.camera('s03', lens=26); cams['s03'] = c
follow(c, 0.0, 3.1, lambda t: (-11 + 2.0 * t, 5.5 - 0.8 * t, 10.5 - 1.6 * t), lambda t: (12, -0.5, 0.0), step=6)
# s04 toll plaza: chase cam low behind-left; the canopy and its sign come out of the fog, car passes under it
c = C.camera('s04', lens=30); cams['s04'] = c
follow(c, 2.8, 5.0, lambda t: (-13.0 + 2.5 * (t - 2.8), 2.6, 2.2), lambda t: (30, -1.5, 6.5 - 2.2 * min(1, (t - 2.8) / 1.6)), shake=0.004, step=4, seed=4)
# s05 driver POV (parented to the car, head bob)
c = C.camera('s05', lens=22); cams['s05'] = c
c.parent = R
for f in range(F(TI - 2.1), F(TI) + 1, 4):
    t = (f - 1) / FPS
    bob = 0.006 * math.sin(t * 9) + (0.03 * min(1, (t - T_BRAKE) / 0.2) if t > T_BRAKE else 0)
    p_ = Vector((-0.10 + (0.05 if t > T_BRAKE else 0), -0.40, 1.46 - bob))
    c.location = p_; c.rotation_euler = look_euler(p_, Vector((12, -0.45 + (-1.2 if t > T_BRAKE else 0) * min(1, (t - T_BRAKE) / 0.3 if t > T_BRAKE else 0), 0.95)), c.rotation_euler.copy())
    c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
# s06 tyres lock: low tracking shot beside the left-front wheel; wheel stops turning, tyre smoke, road streaks
c = C.camera('s06', lens=30); cams['s06'] = c
follow(c, TI - 1.05, TI + 0.02, lambda t: (FA - 0.15, 1.95, 0.28), lambda t: (FA + 0.15, 0.85, 0.36), shake=0.003, step=2, seed=6)
# s07a side wide (left shoulder), fog silhouette, jolt + pan
c = C.camera('s07a', lens=28); cams['s07a'] = c
static_path(c, TI - 0.6, TI + 1.2, lambda t: (-2.0 + 0.4 * (t - TI), LANE + 9.5, 1.5), lambda t: (0.2 + max(0, t - TI) * 1.2, LANE, 1.1),
            step=4, shake_fn=lambda t: jolt(t, 0.05))
# s07b low angle from the road, ahead-left of the truck's rear corner, looking back at the incoming SUV
c = C.camera('s07b', lens=24); cams['s07b'] = c
static_path(c, TI - 0.3, TI + 0.5, lambda t: (1.2, LANE + 3.3, 0.22), lambda t: (-2.0, LANE - 0.4, 0.9), step=2,
            shake_fn=lambda t: jolt(t, 0.04, 0.3))
# s07c inside the cabin, over the driver's left shoulder, airbag + windscreen spidering
c = C.camera('s07c', lens=20); cams['s07c'] = c
c.parent = R
for f in range(F(TI - 0.25), F(TI + 0.55) + 1, 2):
    t = (f - 1) / FPS
    j = Vector(jolt(t, 0.035, 0.2))
    p_ = Vector((-0.95, 0.10, 1.42)) + j
    c.location = p_; c.rotation_euler = look_euler(p_, Vector((0.9, -0.38, 1.2)), c.rotation_euler.copy())
    c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
# s01 hook: extreme slow-mo, low and close on the point of impact, debris flies toward the lens
c = C.camera('s01', lens=24); cams['s01'] = c
static_path(c, TI - 0.2, TI + 0.4, lambda t: (-1.3 + 0.3 * (t - TI + 0.2), LANE + 2.2, 0.85), lambda t: (0.1 + 0.3 * (t - TI + 0.2), LANE - 0.3, 0.95),
            step=1, shake_fn=lambda t: jolt(t, 0.02, 0.4, 30))
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 3.5; c.data.dof.focus_distance = 2.5
for c_ in cams.values():
    unwrap_rot(c_)

# ------------------------------------------------------------------ bake + render
INSIDE = ('s05', 's07c')
if 'crackdbg' in A:
    car['glass'].visible_camera = False
    dc = C.camera('cdbg', lens=22); dc.parent = R
    dc.location = (-0.6, 0.1, 1.45); dc.rotation_euler = look_euler(Vector((-0.6, 0.1, 1.45)), Vector((1.0, -0.1, 1.45)))
    s.camera = dc; s.render.resolution_percentage = 40
    for ff in (fi + 12, fi + 40):
        s.frame_set(ff); s.render.filepath = V2 + '/qc/crack_%d.jpg' % ff
        bpy.ops.render.render(write_still=True)
    raise SystemExit
if 'ikdbg' in A:
    s.frame_set(F(TI - 1.5))
    for side in ('R', 'L'):
        pb = drv.arm.pose.bones['Bip01 %s Hand' % side]
        cons = [(c.type, round(c.influence, 2), c.target.name if c.target else None, c.is_valid, c.chain_count, c.use_tail) for c in pb.constraints]
        wrist = drv.arm.matrix_world @ pb.head
        tg = bpy.data.objects['drv_hand_' + side].matrix_world.translation
        sh = drv.arm.matrix_world @ drv.arm.pose.bones['Bip01 %s UpperArm' % side].head
        print('IK', side, cons, 'wrist', tuple(round(v, 2) for v in wrist), 'tgt', tuple(round(v, 2) for v in tg), 'shoulder', tuple(round(v, 2) for v in sh))
    raise SystemExit
if 'diag' in A:
    for o in (car['body'], car['glass']):
        o.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith('suv_') and ('pil' in o.name or 'seat' in o.name or 'cush' in o.name or 'mirror' in o.name):
            o.hide_render = True
    FOGV.inputs['Density'].default_value = 0.0
    dc = C.camera('diag', lens=35); dc.parent = R
    dc.location = (0.1, -3.2, 1.3); dc.rotation_euler = look_euler(Vector((0.1, -3.2, 1.3)), Vector((0.1, -0.42, 1.05)))
    s.camera = dc; s.render.resolution_percentage = 40
    sun = C.area('diag_l', (0.1, -3, 3), 3, 3000); sun2 = C.point('diag_p', (1.5, 0.5, 2.0), 300); sun2.parent = R
    for ff in (F(TI - 1.5),):
        s.frame_set(ff); s.render.filepath = V2 + '/qc/diag_%d.jpg' % ff
        bpy.ops.render.render(write_still=True)
        dc.location = (1.6, 0.6, 1.5); dc.rotation_euler = look_euler(Vector((1.6, 0.6, 1.5)), Vector((0.0, -0.42, 1.1)))
        s.render.filepath = V2 + '/qc/diag_%d_front%s.jpg' % (ff, A.get('dtag', ''))
        bpy.ops.render.render(write_still=True)
    raise SystemExit
SEG = [('s01', TI - 0.15, TI + 0.35, 1), ('s03', 0.0, 3.0, 4), ('s04', 2.9, 4.9, 4), ('s05', TI - 2.0, TI - 0.02, 4),
       ('s06', TI - 1.0, TI - 0.02, 4), ('s07a', TI - 0.5, TI + 1.0, 4), ('s07b', TI - 0.25, TI + 0.45, 2), ('s07c', TI - 0.2, TI + 0.5, 2)]
only = A.get('only')
if 'nobake' not in A:
    print('baking particles ...')
    bpy.ops.ptcache.bake_all(bake=True)
if 'probe' in A:
    s.render.resolution_percentage = 30; s.cycles.samples = 8
else:
    s.render.resolution_percentage = int(float(A.get('res', 0.6667)) * 100); s.cycles.samples = int(A.get('spp', 10))
for name, t0, t1, step in SEG:
    if only and name not in only.split(','):
        continue
    s.camera = cams[name]
    s.render.motion_blur_shutter = min(0.5, 0.4 * step)
    car['glass'].visible_camera = name not in INSIDE
    FOGV.inputs['Density'].default_value = float(A.get('fog', 0.035)) * (2.2 if name == 's05' else 1.0)
    for o in drv.meshes:
        o.visible_camera = name != 's05'
    d = os.path.join(A.get('out', OUT2), ('probe_' if 'probe' in A else '') + name)
    os.makedirs(d, exist_ok=True)
    frames = list(range(F(t0), F(t1) + 1, step))
    if 'probe' in A:
        frames = [frames[int(len(frames) * q)] for q in [float(v) for v in A.get('pq', '0.15,0.5,0.85').split(',')]]
    for n_, f in enumerate(frames):
        pth = os.path.join(d, '%04d.jpg' % (n_ + 1))
        if os.path.exists(pth):
            continue
        s.frame_set(f)
        s.render.filepath = pth
        bpy.ops.render.render(write_still=True)
print('DONE')
