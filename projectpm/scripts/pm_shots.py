"""PM car video shots. python3 pm_shots.py -- shot=S1 [probe] [pq=..]"""
import sys; sys.path.insert(0, '/home/user/projectpm/scripts')
from pm_base import *
from pm_people import *
from mathutils import Euler, Quaternion
A = C.args()
SHOT = A.get('shot', 'S1')


def whistle_sway(r, f0, f1, bpm=112, seed=3):
    """relaxed head bob / look-around on top of the walk clip (NLA COMBINE track)"""
    rnd = random.Random(seed)
    ad = r.arm.animation_data
    act = bpy.data.actions.new(r.name + '_sway'); ad.action = act
    hb = r.pb('Head'); nb = r.pb('Neck')
    beat = 60.0 / bpm * FPS
    for f in range(f0, f1 + 1, 3):
        ph = (f - f0) / beat * math.pi
        roll = 4.5 * math.sin(ph)                      # side-to-side bob to the tune
        nod = 3.0 * abs(math.sin(ph)) - 1.5
        yaw = 10 * math.sin((f - f0) / 70.0 * 2 * math.pi + 0.6)   # slow casual look around
        hb.rotation_quaternion = Euler((math.radians(nod - 4), math.radians(yaw * 0.6), math.radians(roll))).to_quaternion()
        nb.rotation_quaternion = Euler((0, math.radians(yaw * 0.4), math.radians(roll * 0.3))).to_quaternion()
        hb.keyframe_insert('rotation_quaternion', frame=f); nb.keyframe_insert('rotation_quaternion', frame=f)
    ad.action = None
    tr = ad.nla_tracks.new(); st = tr.strips.new('sway', f0, act); st.blend_type = 'COMBINE'
    return st


def S1():
    """PM strolls (whistling) to the parked Maybach. 0-3.5 s"""
    s, car, _ = base()
    P_ = C.collection('PEOPLE')
    pm = pm_walker(P_)
    N = 108; spd = 0.8; dist = 0.043 * spd * N
    end = Vector((-0.55, 1.75, 0)); d = Vector((-1.0, 0.06, 0)).normalized()
    start = end + d * dist
    walk_cycle(pm, 1, N, tuple(start), tuple(end), speed=spd)
    from pm_dance import dance_ik
    dance_ik(pm, 1, 62)                 # dances while humming; hum cuts at f63 -> freeze + double-take
    cam = C.camera('cam', lens=34)
    path_cam(cam, 1, N, lambda u: tuple(start.lerp(end, u) + Vector((3.3 - 0.5 * u, 0.75, 1.2))),
             lambda u: tuple(start.lerp(end, u) + Vector((0, -0.25, 1.0))), step=4, shake=0.003)
    render_shot(s, cam, 'S1', N, A)


def S2():
    """hero orbit of the parked Maybach. 3.5-7.1 s"""
    s, car, _ = base()
    N = 108
    cam = C.camera('cam', lens=26)
    def pos(u):
        a = math.radians(18 + 62 * smooth(u)); R = 6.9 - 0.9 * u
        return (0.3 + R * math.cos(a), R * math.sin(a), 0.65 + 0.35 * u)
    path_cam(cam, 1, N, pos, lambda u: (0.3, 0, 0.8), step=4)
    render_shot(s, cam, 'S2', N, A)



from pm_fx import *


def drive_in(car, f_stop, x0=-7.0):
    drive(car['root'], car['wheels'], car['r'], [(1, x0, 0, 0), (f_stop, 0, 0, 0)])
    for w in car['wheels']:
        w.rotation_mode = 'XYZ'


def attackers(P_):
    a1 = attacker(P_, 'att1', (-2.4, 4.6, 0), target=(-0.7, 0, 0))
    a2 = attacker(P_, 'att2', (1.2, 5.3, 0), target=(0.5, 0, 0))
    return a1, a2


def volley(a, P_, f0, f1, every, tgts, seed0):
    """fire from a's muzzle every `every` frames at targets (cycled with jitter)"""
    rnd = random.Random(seed0); frames = list(range(f0, f1, every))
    fire(a, P_, frames)
    for i, f in enumerate(frames):
        bpy.context.scene.frame_set(f)
        mz = a['muzzle'].matrix_world.translation.copy()
        t = Vector(tgts[i % len(tgts)]) + Vector((rnd.uniform(-0.35, 0.35), 0, rnd.uniform(-0.12, 0.12)))
        gun_hit(P_, mz, t, f, seed0 + i, sparks=9)


def passenger(coll, f_end):
    import importlib; sys.path.insert(0, '/home/user/project/v2/scripts'); import rb
    ch = rb.Char('lawyer', coll, 'vip')
    ch.place(1, (-0.95, 0.42), 90, z=-0.25)
    ch.play('m_sit_chair_idle_neutral_01', 1, f_end, blend=1)
    rb.finalize(ch)
    dr = rb.Char('employee', coll, 'driver')
    dr.place(1, (0.45, -0.42), 90, z=-0.25)
    dr.play('m_sit_chair_idle_neutral_01', 1, f_end, blend=1)
    rb.finalize(dr)
    return ch, dr


def S3():
    """ambush: car halts, two gunmen open fire on its left side. 7.1-9.2 s (63 f); shots from f37 ('goliyan')"""
    s, car, _ = base()
    N = 64
    drive_in(car, 30)
    P_ = C.collection('PEOPLE')
    a1, a2 = attackers(P_)
    s.frame_set(31)
    volley(a1, P_, 37, N + 1, 3, [(-1.6, 0, 0.75), (-0.6, 0, 0.6), (0.4, 0, 0.8)], 100)
    volley(a2, P_, 38, N + 1, 3, [(0.9, 0, 0.7), (-0.2, 0, 0.62), (1.6, 0, 0.75)], 200)
    cam = C.camera('cam', lens=30)
    cam.data.lens = 24
    path_cam(cam, 1, N, lambda u: (-3.2 + 0.5 * u, 7.9 - 0.6 * u, 1.25),
             lambda u: (-0.5, 1.2, 1.0), step=4, shake=0.004)
    for f in range(37, N + 1, 3):     # firing shake
        pass
    render_shot(s, cam, 'S3', N, A)


def S4():
    """window close-up: rounds hit the rear-left glass, cracks spread, nothing goes through. 9.2-11.4 s (66 f)"""
    s, car, _ = base()
    N = 66
    P_ = C.collection('PEOPLE')
    passenger(P_, N)
    hits = [(3, -0.85, 1.25, 11), (14, -0.45, 1.18, 12), (25, -1.15, 1.33, 13)]
    window_cracks(car, P_, hits)
    for f, x, z, sd in hits:
        o = Vector((x - 1.5, 7.0, 1.45)); tr_end = Vector((x, 0.88, z))
        tracer(P_, 'trw%d' % sd, o, tr_end, f - 2, f - 1)
        spark_burst(P_, tr_end + Vector((0, 0.02, 0)), (0, 1, 0), f, n=14, speed=0.05, life=7, seed=sd, size=0.003, length=0.03, col=(1.0, 0.9, 0.7))
        puff(P_, 'pf%d' % sd, tr_end + Vector((0, 0.06, 0)), f, life=18, r0=0.02, r1=0.18, col=(0.9, 0.9, 0.9), dens=1.2, rise=0.05)
    for k, (f, x, z) in enumerate([(8, -1.0, 0.75), (19, -0.3, 0.62), (31, 0.2, 0.8), (40, -0.7, 0.9), (50, -1.3, 0.7)]):
        gun_hit(P_, Vector((x - 1.0, 7.0, 1.4)), Vector((x, 0, z)), f, 300 + k, sparks=10)
    cam = C.camera('cam', lens=38)
    path_cam(cam, 1, N, lambda u: (0.9 - 0.4 * u, 3.4 - 0.6 * u, 1.35),
             lambda u: (-0.75, 0.85, 1.12), step=3, shake=0.003)
    render_shot(s, cam, 'S4', N, A)


def S5():
    """inside: passenger sits calm behind the cracked glass. 11.4-12.6 s (38 f)"""
    s, car, _ = base()
    N = 38
    P_ = C.collection('PEOPLE')
    passenger(P_, N)
    window_cracks(car, P_, [(-50, -0.85, 1.25, 11), (-50, -0.45, 1.18, 12), (-50, -1.15, 1.33, 13)])
    li = C.point('cabin', (-0.5, 0.1, 1.3), 30, color=(1.0, 0.92, 0.82), radius=0.2)
    li2 = C.point('cabin2', (-1.5, 0.3, 1.25), 15, color=(1.0, 0.92, 0.82), radius=0.2)
    cam = C.camera('cam', lens=30)
    path_cam(cam, 1, N, lambda u: (-0.25 - 0.1 * u, 1.75 - 0.2 * u, 1.28),
             lambda u: (-1.0, 0.4, 1.12), step=3)
    render_shot(s, cam, 'S5', N, A)



def S6():
    """X-ray cutaway of the armoured door: paint skin / steel plate / aramid / multi-layer glass; a round stops in the steel. 12.7-17.9 s (157 f)"""
    C.reset()
    s = C.setup_render(res_scale=float(A.get('res', 0.6)), samples=10, frame_start=1, frame_end=200)
    s.render.fps = FPS; s.view_settings.exposure = -0.3
    C.color_world((0.035, 0.06, 0.11), 1.0)
    L_ = C.collection('XR'); N = 157
    rim = C.area('k1', (2.5, 3, 3), 3, 600, color=(0.75, 0.85, 1.0), target=(0, 0, 0.6))
    C.area('k2', (-3, 2.5, 2), 3, 300, color=(1.0, 0.9, 0.8), target=(0, 0, 0.6))
    C.area('k3', (-1.2, -2.8, 1.6), 3, 1400, color=(0.9, 0.95, 1.0), target=(0, 0.3, 0.6))
    paint_m = C.mat('xpaint', (0.03, 0.03, 0.035), rough=0.2, coat=1.0)
    steel_m = C.mat('xsteel', (0.6, 0.62, 0.65), metal=1.0, rough=0.45)
    aram_m = C.mat('xaramid', (0.85, 0.62, 0.12), rough=0.6)
    trim_m = C.mat('xtrim', (0.18, 0.15, 0.12), rough=0.8)
    glass_m = C.mat('xglass', (0.75, 0.9, 0.85), rough=0.02)
    try:
        pg = glass_m.node_tree.nodes['Principled BSDF']; pg.inputs['Transmission Weight'].default_value = 0.6; pg.inputs['IOR'].default_value = 1.5
        pg.inputs['Emission Color'].default_value = (0.4, 0.9, 0.8, 1); pg.inputs['Emission Strength'].default_value = 0.25
    except Exception:
        pass
    # weave bump on the aramid
    nd, ln = aram_m.node_tree.nodes, aram_m.node_tree.links
    wv = nd.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 40; bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4
    ln.new(wv.outputs['Fac'], bp.inputs['Height']); ln.new(bp.outputs['Normal'], nd['Principled BSDF'].inputs['Normal'])
    W, H = 0.7, 1.0
    layers = [('paint', paint_m, 0.012, 0.0), ('steel', steel_m, 0.03, 0.30), ('aramid', aram_m, 0.05, 0.62), ('trim', trim_m, 0.03, 0.92)]
    objs = []
    for i, (nm, m, th, off) in enumerate(layers):
        o = C.box('L_' + nm, (W, th, H), (0, 0, 0.5), m, L_, bevel=0.004)
        objs.append((o, off, 30 + i * 14))
    # glass block above (multi-layer laminate)
    gl = []
    for i in range(5):
        o = C.box('G%d' % i, (W, 0.012, 0.42), (0, 0, 1.3), glass_m if i % 2 == 0 else C.mat('xpoly', (0.6, 0.85, 0.8), rough=0.05, alpha=0.5) if False else glass_m, L_, bevel=0.002)
        gl.append(o)
    for (o, off, f_s), y0 in zip(objs, (0.0, 0.021, 0.061, 0.10)):
        o.location.y = y0; o.keyframe_insert('location', frame=1); o.keyframe_insert('location', frame=f_s)
        o.location.y = off * 0.8; o.location.x = off * 0.95; o.keyframe_insert('location', frame=f_s + 18)
    for i, o in enumerate(gl):
        o.location = (0, 0.0, 5.0); o.keyframe_insert('location', frame=1); o.keyframe_insert('location', frame=88)
        o.location = (0.05 + i * 0.07, i * 0.05, 1.3); o.keyframe_insert('location', frame=104 + i * 2)
    # the round: flies in along +y, stops flattened in the steel plate (f6-12), mark on the paint skin
    b = C.cyl('round', 0.0045, 0.03, (0.1, -3, 0.6), C.mat('brass', (0.8, 0.55, 0.25), metal=1, rough=0.3), L_, verts=12, rot=(math.pi / 2, 0, 0))
    b.keyframe_insert('location', frame=4)
    b.location.y = 0.008; b.keyframe_insert('location', frame=9)
    b.scale = (1, 1, 1); b.keyframe_insert('scale', frame=9)
    b.scale = (3.2, 3.2, 0.25); b.keyframe_insert('scale', frame=11)
    # after impact the slug rides with the steel plate
    stl = objs[1][0]
    b.keyframe_insert('location', frame=30)
    b.location.y = 0.24 - 0.017; b.location.x = 0.1 + 0.285; b.keyframe_insert('location', frame=48)
    hole = C.cyl('hole', 0.012, 0.016, (0.1, -0.003, 0.6), C.mat('holem', (0.6, 0.6, 0.62), metal=1, rough=0.4), L_, verts=16, rot=(math.pi / 2, 0, 0))
    hole.parent = objs[0][0]; hole.matrix_parent_inverse = objs[0][0].matrix_world.inverted()
    hole.scale = (0, 0, 0); hole.keyframe_insert('scale', frame=8); hole.scale = (1, 1, 1); hole.keyframe_insert('scale', frame=9)
    spark_burst(L_, (0.1, -0.02, 0.6), (0, -1, 0), 9, n=24, speed=0.04, life=10, seed=61)
    cam = C.camera('cam', lens=32)
    def pos(u):
        a = math.radians(-118 + 12 * u); R = 2.15 - 0.25 * u
        return (0.3 + R * math.cos(a), 0.4 + R * math.sin(a), 0.9 + 0.3 * u)
    path_cam(cam, 1, N, pos, lambda u: (0.05 + 0.38 * smooth(u * 2), 0.4, 0.68 + 0.3 * smooth((u - 0.5) * 2.5)), step=4)
    render_shot(s, cam, 'S6', N, A)


def S7():
    """2 m roadside blast: fireball, dust, debris; car rocks and stays upright. 17.9-23.2 s (159 f); blast at f39"""
    s, car, _ = base()
    N = 159; FB = 39; P_ = C.collection('FX')
    bomb = (-0.4, 3.05, 0)
    C.box('bag', (0.45, 0.28, 0.3), (bomb[0], bomb[1], 0.15), C.mat('bagm', (0.15, 0.17, 0.12), rough=0.9), P_)
    bpy.data.objects['bag'].scale = (1, 1, 1); bpy.data.objects['bag'].keyframe_insert('scale', frame=FB - 1)
    bpy.data.objects['bag'].scale = (0, 0, 0); bpy.data.objects['bag'].keyframe_insert('scale', frame=FB)
    fireball(P_, 'fb', bomb, FB, life=70, r1=2.0)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        o, m_, pv = puff(P_, 'dust%d' % k, (bomb[0] + 0.3 * math.cos(a), bomb[1] + 0.3 * math.sin(a), 0.25), FB + 1, life=90, r0=0.2, r1=1.6, col=(0.55, 0.5, 0.44), dens=1.2, rise=0.8)
        for f in range(FB + 1, FB + 92, 3):
            u = (f - FB) / 90; e = 1 - (1 - u) ** 3
            o.location = (bomb[0] + (0.3 + 4.5 * e) * math.cos(a), bomb[1] + (0.3 + 4.5 * e) * math.sin(a), 0.25 + 0.8 * e); o.keyframe_insert('location', frame=f)
    debris(P_, bomb, FB, n=30)
    fl = C.point('flash', (bomb[0], bomb[1], 1.0), 0, color=(1.0, 0.6, 0.25), radius=0.6)
    for f, e in ((FB - 1, 0), (FB, 150000), (FB + 3, 90000), (FB + 8, 30000), (FB + 16, 15000), (FB + 30, 0)):
        fl.data.energy = e; fl.data.keyframe_insert('energy', frame=f)
    r = car['root']
    for f in range(1, N + 1):
        t = f - FB
        th = 0 if t < 0 else math.radians(4.5) * math.exp(-t / 9.0) * math.sin(t / 3.2 + 0.35) / math.sin(0.35 + 0.3) * 0.6
        r.rotation_euler = (th, 0, 0); r.location = (0, -0.06 * (1 - math.exp(-max(0, t) / 3.0)), 0)
        r.keyframe_insert('rotation_euler', frame=f); r.keyframe_insert('location', frame=f)
    # 2 m marker (ground arrow) after the dust
    am = emit_mat('arrow_m', (1.0, 0.83, 0.0), 6.0)
    ar = C.box('arrow', (0.06, 2.0, 0.01), (bomb[0], bomb[1] - 1.05, 0.02), am, P_)
    ar.scale = (1, 0, 1); ar.keyframe_insert('scale', frame=95); ar.scale = (1, 1, 1); ar.keyframe_insert('scale', frame=110)
    cam = C.camera('cam', lens=24)
    path_cam(cam, 1, N, lambda u: (3.9 - 0.6 * u, 6.0 - 0.5 * u, 1.3 + 0.4 * u),
             lambda u: (-0.5, 1.0, 1.0 + 0.4 * u), step=2)
    rnd = random.Random(7)
    for f in range(FB, FB + 30):
        amp = 0.09 * math.exp(-(f - FB) / 7.0)
        cam.keyframe_insert('location', frame=f)
        cam.location = cam.location + Vector((rnd.gauss(0, amp), rnd.gauss(0, amp), rnd.gauss(0, amp)))
        cam.keyframe_insert('location', frame=f)
    render_shot(s, cam, 'S7', N, A)


def S8():
    """spike strip: front-left tyre bursts, the car keeps driving on run-flats. 23.2-28.4 s (156 f); burst f48"""
    s, car, _ = base()
    N = 156; FB = 48; P_ = C.collection('FX')
    v = 0.30   # m per frame (9 m/s)
    xs = MB_FA + v * FB   # strip under front axle at FB -> car root x(FB)=0 ... set so the front wheel reaches strip at FB
    def cx(f):
        return -v * FB + v * (f - 1) if f < FB else -v * FB + v * (FB - 1) + (f - FB) * v * 0.92
    keys = [(f, cx(f), 0, 0) for f in range(1, N + 1, 4)]
    drive(car['root'], car['wheels'], car['r'], keys)
    strip_x = cx(FB) + MB_FA
    sm = C.mat('spike', (0.25, 0.25, 0.27), metal=1, rough=0.4); bm_ = C.mat('stripb', (0.9, 0.75, 0.05), rough=0.6)
    C.box('strip', (0.12, 4.5, 0.025), (strip_x, 0, 0.0125), bm_, P_)
    for k in range(30):
        C.cyl('spk%d' % k, 0.012, 0.07, (strip_x, -2.1 + k * 0.145, 0.06), sm, P_, verts=6, r2=0.0)
    # burst: dust/air puff + rubber shreds at the FL contact patch, car corner drops a little (run-flat insert takes the load)
    def wheel_pos(f):
        return Vector((cx(f) + MB_FA, 0.88, 0.05))
    puff(P_, 'burst', wheel_pos(FB) + Vector((0, 0.2, 0.2)), FB, life=30, r0=0.1, r1=0.9, col=(0.35, 0.33, 0.31), dens=6.0, rise=0.35)
    puff(P_, 'burst2', wheel_pos(FB) + Vector((-0.4, 0.3, 0.1)), FB + 2, life=36, r0=0.1, r1=1.1, col=(0.55, 0.5, 0.45), dens=3.0, rise=0.5)
    m_r = C.mat('rubber', (0.02, 0.02, 0.02), rough=0.9)
    rnd = random.Random(3)
    for i in range(30):
        o = C.box('shred%d' % i, (0.11, 0.04, 0.012), wheel_pos(FB), m_r, P_)
        p = wheel_pos(FB) + Vector((0, 0.1, 0.1)); vv = Vector((rnd.uniform(-0.05, 0.08), rnd.uniform(0.02, 0.09), rnd.uniform(0.04, 0.12)))
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=FB - 1); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=FB)
        for f in range(FB, FB + 40):
            o.location = p; o.rotation_euler = (f * 0.4, f * 0.3, 0); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            p = p + vv; vv.z -= 0.01
            if p.z < 0.01:
                p.z = 0.01; vv *= 0.3
    r = car['root']
    for f in range(1, N + 1, 2):
        t = f - FB
        dz = 0 if t < 0 else -0.05 * (1 - math.exp(-t / 3.0))
        roll = 0 if t < 0 else -math.radians(1.6) * (1 - math.exp(-t / 3.0)) + math.radians(0.6) * math.exp(-t / 5.0) * math.sin(t / 2.0)
        r.rotation_euler = (roll, 0, 0); r.keyframe_insert('rotation_euler', frame=f)
        r.location = (cx(f), 0, dz); r.keyframe_insert('location', frame=f)
    cam = C.camera('cam', lens=26)
    def cpos(u):
        f = 1 + u * (N - 1); x = cx(f)
        w = smooth((f - 70) / 80.0)
        return (x + 3.6 + 1.5 * w, 2.4 + 2.0 * w, 0.42 + 0.8 * w)
    def ctgt(u):
        f = 1 + u * (N - 1); x = cx(f)
        return (x + MB_FA - 0.5 * smooth((f - 70) / 80.0) * 2, 0.6, 0.35 + 0.3 * smooth((f - 70) / 80.0))
    path_cam(cam, 1, N, cpos, ctgt, step=2)
    render_shot(s, cam, 'S8', N, A)


def S9():
    """toxic gas: canisters land, green gas engulfs the car; cabin seals (blue seam glow), own oxygen inside. 28.4-33.6 s (156 f)"""
    s, car, _ = base()
    N = 156; P_ = C.collection('FX')
    cm = C.mat('can', (0.25, 0.3, 0.2), metal=0.6, rough=0.4)
    for k, (x, y) in enumerate(((-1.2, 2.6), (1.4, 2.3))):
        o = C.cyl('can%d' % k, 0.06, 0.24, (x, y + 3, 1.6), cm, P_, verts=12, rot=(0, math.pi / 2, 0))
        o.keyframe_insert('location', frame=1)
        o.location = (x, y, 0.06); o.keyframe_insert('location', frame=12)
        puff(P_, 'jet%d' % k, (x, y, 0.15), 12, life=40, r0=0.05, r1=0.8, col=(0.4, 0.9, 0.3), dens=2.0, rise=0.4)
    gas_cloud(P_, 'gas', (0, 0.6, 1.6), 14, 80)
    # cabin seal: windows + seams glow blue from f78, then an inner blue oxygen glow
    gm = bpy.data.materials.get('Glass')
    if gm:
        p = gm.node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value = (0.2, 0.55, 1.0, 1)
        for f, e in ((1, 0.0), (76, 0.0), (84, 3.0), (100, 1.0), (N, 1.0)):
            p.inputs['Emission Strength'].default_value = e; p.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    ox = C.point('oxy', (-0.4, 0, 1.15), 0, color=(0.3, 0.6, 1.0), radius=0.4)
    for f, e in ((1, 0), (98, 0), (115, 60), (N, 60)):
        ox.data.energy = e; ox.data.keyframe_insert('energy', frame=f)
    cam = C.camera('cam', lens=26)
    def pos(u):
        a = math.radians(60 + 40 * u); R = 7.8 - 1.2 * u
        return (R * math.cos(a), R * math.sin(a), 1.6 + 0.6 * u)
    path_cam(cam, 1, N, pos, lambda u: (0, 0, 0.8), step=4)
    render_shot(s, cam, 'S9', N, A)


def S10():
    """'Sab fail': the Maybach drives off down the boulevard (low chase, pulls away). 36.2-40.3 s (124 f)"""
    s, car, _ = base()
    N = 124
    keys = [(f, 0.004 * (f - 1) ** 2 + 0.05 * (f - 1), 0, 0) for f in range(1, N + 1, 3)]
    drive(car['root'], car['wheels'], car['r'], keys)
    cam = C.camera('cam', lens=28)
    path_cam(cam, 1, N, lambda u: (-6.2 + 7.5 * u, -1.6 + 0.6 * u, 0.55 + 0.4 * u),
             lambda u: (0.004 * (u * 123) ** 2 * 0.6 + 2.0, 0, 0.8), step=3, shake=0.002)
    render_shot(s, cam, 'S10', N, A)


globals()[SHOT]()
