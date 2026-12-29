"""Lift rope-snap explainer shots L1..L13.  usage: python3 lift_shots.py -- shot=L1 [probe] [spp=..] [res=..]"""
import sys
sys.path.insert(0, '/home/user/projectlift/scripts')
from lift_lib import *

A = parse_args()
SHOT = A.get('shot', 'L1')
NF = dict(L1=80, L2=56, L3=50, L5=220, L6=136, L7=196, L8=76, L9=105, L10=105, L10B=90, L11=105, L12=200, L13=195, TH=40)
_ovr = '/home/user/projectlift/renders/spp_override'
if os.path.exists(_ovr) and 'probe' not in A and SHOT != 'TH':
    A['spp'] = open(_ovr).read().strip()
s = setup(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 10)), frame_end=NF[SHOT])
coll = bpy.context.scene.collection
M = mats()
F = NF[SHOT]


def cam_new(lens=28, dof=None, fstop=2.8):
    c = C.camera('Cam', lens=lens, dof_obj=dof, fstop=fstop)
    c.data.clip_start = 0.02
    return c


def passenger(clip, f_len, face=None, yaw=None, loc=(0.25, 0.35), blink=True):
    p = rb.Char('employee', coll, name='pax')
    p.place(1, (loc[0], loc[1]), yaw_deg=(yaw if yaw is not None else float(A.get('yaw', -25))), z=Z12)
    p.play(clip, 1, f_len + 10, blend=1)
    if blink:
        p.blinks(1, f_len)
    for f, e, w in (face or []):
        p.face(f, e, w)
    return p


def static(z):
    return lambda f: z


def cam_parent_shake(cam, f0, f1, amp=0.02, seed=3, decay=12.0):
    rnd = random.Random(seed)
    base = {f: cam.matrix_world.copy() for f in []}
    for f in range(f0, f1 + 1):
        s.frame_set(f)
        k = amp * math.exp(-(f - f0) / decay)
        cam.delta_location = (rnd.uniform(-k, k), rnd.uniform(-k, k), rnd.uniform(-k, k))
        cam.delta_rotation_euler = (rnd.uniform(-k, k) * 2, rnd.uniform(-k, k) * 2, rnd.uniform(-k, k) * 2)
        cam.keyframe_insert('delta_location', frame=f); cam.keyframe_insert('delta_rotation_euler', frame=f)


# =================================================================== interior shots
if SHOT in ('L1', 'L3', 'L13', 'TH'):
    shaft(coll, M, z0=Z12 - 4, z1=Z12 + 6, cut=(), floors=False, lights=False)
    P = car(coll, M, interior=True)
    if SHOT == 'L1':
        pax = passenger('m_idle_waiting_01', F, face=[(1, 'smile', 0.3)])
        rb.finalize(pax)
        cam = cam_new(20)
        path_cam(cam, 1, F, lambda u: (-0.5 + 0.08 * u, -0.6 + 0.12 * u, Z12 + 1.6), lambda u: (0.45, 0.4, Z12 + 1.4))
    elif SHOT == 'L3':
        pax = passenger('m_idle_nervous_01', F, face=[(1, 'worried', 1.0), (6, 'shout', 0.9)])
        rb.finalize(pax)
        flicker(P['ceil_m'], 4, F, base=2.2, lamp=P['cab_light'], lamp_base=140)
        cam = cam_new(18)
        path_cam(cam, 1, F, lambda u: (-0.45, -0.55, Z12 + 1.55 - 0.05 * u), lambda u: (0.3, 0.4, Z12 + 1.45))
        cam_parent_shake(cam, 4, F, amp=0.035, decay=20)
        C.point('emerg', (0.6, -0.5, Z12 + 2.2), 15, (1.0, 0.1, 0.05), 0.05)
    elif SHOT == 'TH':
        pax = passenger('m_idle_nervous_01', F, face=[(1, 'shout', 1.0)], yaw=-30, loc=(0.2, 0.3), blink=False)
        rb.finalize(pax)
        P['ceil_m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.15
        P['cab_light'].data.energy = 12
        C.point('emergTH', (0.5, -0.3, Z12 + 2.25), 60, (1.0, 0.08, 0.04), 0.05)
        C.area('rimTH', (-0.6, 0.6, Z12 + 2.2), 0.4, 25, (0.4, 0.6, 1.0), target=(0.2, 0.3, Z12 + 1.6))
        cam = cam_new(30)
        path_cam(cam, 1, F, lambda u: (-0.3, -0.5, Z12 + 1.3), lambda u: (0.2, 0.3, Z12 + 1.62))
        render_shot(s, cam, 'TH', 1, A, f0=24)
        raise SystemExit
    else:  # L13 calm, doors open at f70
        pax = passenger('m_idle_neutral_01', F, face=[(1, 'smile', 0.8)], yaw=0, loc=(0.0, -0.05))
        rb.finalize(pax)
        for sx in (-1, 1):
            d = P['door%d' % sx]; x = d.location.x
            d.keyframe_insert('location', frame=70); d.location.x = x + sx * 0.5; d.keyframe_insert('location', frame=110)
            ld = bpy.data.objects.get('ldoor12_%d' % sx)
            if ld:
                lx = ld.location.x
                ld.keyframe_insert('location', frame=70); ld.location.x = lx + sx * 0.5; ld.keyframe_insert('location', frame=110)
        C.area('corridor', (0, -2.6, Z12 + 2.6), 2.0, 600, (1.0, 0.93, 0.82), target=(0, -2.0, Z12))
        C.area('landing', (0, -2.2, Z12 + 1.4), 1.5, 900, (1.0, 0.93, 0.82), target=(0, 0, Z12 + 1.2))
        C.box('landing_floor', (3, 2, 0.05), (0, -2.0, Z12 - 0.03), C.mat('lfloor', (0.5, 0.48, 0.45), rough=0.4), coll)
        C.box('landing_wall', (3, 0.1, 3), (0, -3.2, Z12 + 1.5), C.mat('lwall', (0.75, 0.72, 0.66), rough=0.7), coll)
        C.box('plant_pot', (0.35, 0.35, 0.45), (0.9, -2.8, Z12 + 0.22), C.mat('pot', (0.15, 0.15, 0.16), rough=0.4), coll)
        C.sphere('plant', 0.4, (0.9, -2.8, Z12 + 0.85), C.mat('leaf', (0.08, 0.3, 0.08), rough=0.6), coll)
        cam = cam_new(20)
        path_cam(cam, 1, F, lambda u: (-0.55, 0.6 - 0.1 * u, Z12 + 1.6), lambda u: (0.15, -0.75, Z12 + 1.25))
    render_shot(s, cam, SHOT, F, A)

# =================================================================== L2: rope strand snaps at the sheave
elif SHOT == 'L2':
    shaft(coll, M, z0=Z12, z1=ZMR, cut=('front', 'left'), floors=False)
    sh, G = machine_room(coll, M)
    P = car(coll, M)
    hoist_ropes(coll, M, P, static(Z12), 1, F, snap=(28, [2], 0), cut_frac=0.975)
    spark_burst(coll, (ROPE_X[2], 0.0, SHC.z - 0.25), (0, -1, 0.3), 28, n=26, speed=0.03, life=12, seed=2)
    cam = cam_new(32)
    path_cam(cam, 1, F, lambda u: (0.38 - 0.06 * u, -0.8 + 0.06 * u, ZMR + 0.45), lambda u: (-0.05, 0.05, ZMR + 0.8))
    cam_parent_shake(cam, 28, F, amp=0.012, decay=10)
    C.area('l2_key', (1.0, -1.5, SHC.z + 0.5), 1.0, 160, (1.0, 0.85, 0.7), target=(0, 0, SHC.z - 0.4))
    render_shot(s, cam, SHOT, F, A)

# =================================================================== L5: x-ray shaft, 6 ropes -> 1 rope holds all
elif SHOT == 'L5':
    gm = ghost_mat('ghost_wall', (0.25, 0.6, 1.0), 1.2, 0.0)
    shaft(coll, M, z0=Z12 - 4, z1=ZMR, cut=('front', 'left', 'right'), floors=False, lights=False)
    for o in bpy.data.objects:
        if o.name.startswith('wall_back'):
            o.data.materials[0] = gm
    sh, G = machine_room(coll, M, gov_detail=False)
    P = car(coll, M, ghost=ghost_mat('ghost_cab', (0.3, 0.8, 1.0), 2.5, 0.02))
    rope_or = [emit('rope_or%d' % i, (1.0, 0.45, 0.08), 6.0) for i in range(NROPE)]
    ropes = hoist_ropes(coll, M, P, static(Z12), 1, F, mats=rope_or)
    for r in ropes:
        r.scale.x = r.scale.y = 2.2
    counterweight(coll, M, static(Z12), 1, F)
    # from f130: all but rope 3 fade, rope 3 turns green and thick
    for i, mm in enumerate(rope_or):
        em = mm.node_tree.nodes['Emission'] if 'Emission' in mm.node_tree.nodes else mm.node_tree.nodes['Principled BSDF']
        inp = em.inputs['Strength'] if 'Strength' in em.inputs else em.inputs['Emission Strength']
        col = em.inputs['Color'] if 'Color' in em.inputs else em.inputs['Emission Color']
        inp.keyframe_insert('default_value', frame=125)
        if i == 3:
            col.keyframe_insert('default_value', frame=125)
            col.default_value = (0.2, 1.0, 0.35, 1); col.keyframe_insert('default_value', frame=135)
            inp.default_value = 12; inp.keyframe_insert('default_value', frame=135)
        else:
            inp.default_value = 0.4; inp.keyframe_insert('default_value', frame=135)
    C.area('x_key', (-3, -4, Z12 + 6), 4, 300, (0.6, 0.8, 1.0), target=(0, 0, Z12 + 4))
    bpy.data.objects['mr_back'].hide_render = True
    cam = cam_new(40)
    path_cam(cam, 1, F, lambda u: (-5.5 + 2.0 * u, -10.5 + 1.0 * u, Z12 + 4.6), lambda u: (0, 0.3, Z12 + 4.6))
    render_shot(s, cam, SHOT, F, A)

# =================================================================== L6: all ropes snap, car falls
elif SHOT == 'L6':
    FS = 18; g = 3.2

    def zc(f):
        t = max(0, f - FS) / 30.0
        return Z12 - 0.5 * g * t * t
    shaft(coll, M, z0=zc(F) - 4, z1=ZMR, cut=('front', 'left'), floors=True)
    P = car(coll, M)
    drive_car(P, zc, 1, F)
    hoist_ropes(coll, M, P, zc, 1, F, snap=(FS, list(range(NROPE)), 1), cut_frac=0.7)
    counterweight(coll, M, zc, 1, F, hold_after=FS)
    follow_lights(P['root'])
    s.view_settings.exposure = 0.3
    C.point('red_alarm', (1.1, -0.6, Z12 + 1), 40, (1.0, 0.1, 0.05), 0.1)
    cam = cam_new(24)
    # camera follows the car with lag (looks slightly up at it), floors whizz by
    path_cam(cam, 1, F, lambda u: (-3.2, -4.6, zc(1 + u * (F - 1)) + 1.2 + 1.5 * u),
             lambda u: (0, 0, zc(1 + u * (F - 1)) + 1.6))
    render_shot(s, cam, SHOT, F, A)

# =================================================================== L7/L8: governor
elif SHOT in ('L7', 'L8'):
    shaft(coll, M, z0=ZMR - 6, z1=ZMR, cut=('front', 'left'), floors=False)
    sh, G = machine_room(coll, M)
    gov_rope(coll, M, static(Z12), 1, F)
    # moving markers on the car strand: show rope speed
    mk = emit('mk', (1.0, 0.8, 0.1), 4.0)
    if SHOT == 'L7':
        spd = lambda f: 0.05 + 0.45 * (f / F) ** 1.6      # rad/frame
        trip = None
    else:
        spd = lambda f: 0.55
        trip = 24
    gov_spin(G, 1, F, spd, trip=trip)
    marks = []
    for k in range(10):
        o = C.cyl('mark%d' % k, 0.008, 0.03, (GX1, GY, GOV.z - 0.2 - k * 0.25), mk, coll, verts=10)
        marks.append(o)
    pos = 0.0
    for f in range(1, F + 1):
        v = (spd(f) if (trip is None or f < trip) else 0.0) * GR
        pos += v
        for k, o in enumerate(marks):
            z = GOV.z - 0.2 - ((k * 0.25 + pos) % 2.5)
            o.location.z = z; o.keyframe_insert('location', frame=f)
    for o in marks:
        set_interp(o, 'LINEAR')
    if trip:
        spark_burst(coll, (GX1 + 0.02, GY - 0.04, GOV.z - 0.32), (0, -1, 0.4), trip, n=30, speed=0.02, life=12, seed=5)
        spark_burst(coll, (GOV.x + GR + 0.03, GY - 0.06, GOV.z + 0.1), (0.3, -1, 0.5), trip, n=18, speed=0.015, life=10, seed=6)
    cam = cam_new(40 if SHOT == 'L7' else 50, )
    if SHOT == 'L7':
        path_cam(cam, 1, F, lambda u: (GOV.x + 0.55 - 0.15 * u, GOV.y - 1.15 + 0.3 * u, GOV.z + 0.05), lambda u: (GOV.x + 0.05, GOV.y, GOV.z - 0.12))
    else:
        path_cam(cam, 1, F, lambda u: (GOV.x + 0.42, GOV.y - 0.62, GOV.z - 0.05), lambda u: (GOV.x + 0.08, GOV.y, GOV.z - 0.18))
        cam_parent_shake(cam, trip, F, amp=0.01, decay=8)
    C.area('gov_key', (GOV.x + 0.6, GOV.y - 1.0, GOV.z + 0.6), 0.6, 60, (1.0, 0.9, 0.8), target=GOV)
    render_shot(s, cam, SHOT, F, A)

# =================================================================== L9/L10/L10B: safety gear engages, car stops
elif SHOT in ('L9', 'L10', 'L10B'):
    FE = 30 if SHOT != 'L10B' else 24        # engage frame
    v0 = 0.12                                 # m/frame (falling)
    dec = 30 if SHOT != 'L10B' else 35        # frames to stop

    def zc(f):
        if f <= FE:
            return Z12 - v0 * (f - 1)
        u = min(f - FE, dec)
        return Z12 - v0 * (FE - 1) - (v0 * u - 0.5 * v0 / dec * u * u)
    zs = zc(F)
    shaft(coll, M, z0=zs - 3, z1=Z12 + 6, cut=('front', 'left'), floors=True)
    P = car(coll, M)
    drive_car(P, zc, 1, F)
    engage_gear(P, FE, dur=3)
    gov_rope(coll, M, zc, 1, F)
    root = P['root']
    if SHOT == 'L10B':
        follow_lights(root); s.view_settings.exposure = 0.3
    if SHOT == 'L9':
        # view top-left of car: lever + rod lifting as governor rope holds
        cam = cam_new(26)
        cam.parent = root
        path_cam(cam, 1, F, lambda u: (-0.2, -1.0, 3.35), lambda u: (-0.75, -0.2, 2.9))
        C.area('l9k', (0.3, -1.2, 4.0), 0.8, 260, (1.0, 0.9, 0.8), target=(-0.7, 0, 2.9)).parent = root
    elif SHOT == 'L10':
        cam = cam_new(42)
        cam.parent = root
        path_cam(cam, 1, F, lambda u: (-0.62, -0.55, -0.12), lambda u: (-0.99, 0.0, -0.36))
        for k in range(dec // 3):
            spark_burst(coll, (-RX, -0.05, zc(FE + 3 * k) - 0.42), (0.4, -1, -0.6), FE + 3 * k, n=14, speed=0.04, life=10, seed=20 + k)
        C.area('l10k', (-0.3, -0.9, -0.1), 0.5, 40, (1.0, 0.85, 0.7), target=(-1, 0, -0.35)).parent = root
    else:
        cam = cam_new(24)
        path_cam(cam, 1, F, lambda u: (-3.0, -4.4, zs + 1.6), lambda u: (0, 0, zs + 1.3))
        for k in range(dec // 4):
            for sx in (-1, 1):
                spark_burst(coll, (sx * RX, -0.06, zc(FE + 4 * k) - 0.42), (0, -1, -0.5), FE + 4 * k, n=10, speed=0.05, life=10, seed=60 + k * 2 + sx)
    render_shot(s, cam, SHOT, F, A)

# =================================================================== L11: pit buffers
elif SHOT == 'L11':
    shaft(coll, M, z0=ZPIT, z1=8, cut=('front', 'left'), floors=True)
    buffers(coll, M)
    P = car(coll, M); P['root'].location.z = 4.2
    gov_rope(coll, M, static(4.2), 1, F)
    C.area('pitk', (0.5, -1.8, ZPIT + 2.2), 1.2, 160, (1.0, 0.85, 0.65), target=(0, 0.3, ZPIT + 0.6))
    C.area('pitr', (-1.2, 1.2, ZPIT + 1.6), 0.8, 60, (0.4, 0.6, 1.0), target=(0, 0, ZPIT + 0.5))
    cam = cam_new(22)
    path_cam(cam, 1, F, lambda u: (0.9 - 0.3 * u, -2.3 + 0.3 * u, ZPIT + 1.1 + 0.5 * u), lambda u: (0, 0.3, ZPIT + 0.55 + 0.2 * u))
    render_shot(s, cam, SHOT, F, A)

# =================================================================== L12: 1854 demo (stylised, sepia in compose)
elif SHOT == 'L12':
    wood = C.mat('wood', (0.35, 0.22, 0.12), rough=0.7, bump=0.4, noise_var=0.3)
    iron = C.mat('iron', (0.12, 0.11, 0.1), rough=0.5, metal=0.8)
    C.box('ground', (30, 30, 0.1), (0, 0, -0.05), C.mat('gnd', (0.35, 0.3, 0.24), rough=0.9), coll)
    for sx in (-1, 1):
        C.box('post%d' % sx, (0.25, 0.25, 9.0), (sx * 1.6, 0, 4.5), wood, coll)
        # ratchet teeth on inner face of each post
        for k in range(40):
            C.box('tooth%d_%d' % (sx, k), (0.06, 0.2, 0.08), (sx * 1.46, 0, 0.6 + k * 0.2), iron, coll, rot=(0, sx * 0.5, 0))
    C.box('beam_top', (3.6, 0.3, 0.3), (0, 0, 9.1), wood, coll)
    C.cyl('pulley_top', 0.25, 0.12, (0, 0, 8.75), iron, coll, verts=32, rot=(math.pi / 2, 0, 0))
    plat = empty('PLAT', (0, 0, 4.5), coll)
    pl = C.box('platform', (2.8, 1.8, 0.12), (0, 0, 0), wood, coll); pl.parent = plat
    for sx in (-1, 1):
        C.box('pl_post%d' % sx, (0.1, 0.1, 1.4), (sx * 1.3, 0, 0.7), wood, coll).parent = plat
    C.box('pl_top', (2.8, 0.12, 0.12), (0, 0, 1.45), wood, coll).parent = plat
    # wagon spring (arched bar) with pawls at ends
    sp = C.cyl('wagon_spring', 0.05, 2.6, (0, 0, 1.62), iron, coll, verts=12, rot=(0, math.pi / 2, 0)); sp.parent = plat
    pawls = []
    for sx in (-1, 1):
        pv = empty('pawlp%d' % sx, (sx * 1.3, 0, 1.6), coll); pv.parent = plat
        C.box('pawl%d' % sx, (0.18, 0.1, 0.06), (sx * 0.09, 0, 0), iron, coll).parent = pv
        pawls.append((pv, sx))
    for k, (x, y) in enumerate(((-0.6, 0.3), (0.5, -0.2), (0.9, 0.4))):
        C.box('crate%d' % k, (0.5, 0.5, 0.45), (x, y, 0.29), wood, coll).parent = plat
    rope = C.cyl('rope12', 0.025, 1.0, (0, 0, 8.75), C.mat('hemp', (0.5, 0.4, 0.25), rough=0.9), coll, verts=8)
    for v in rope.data.vertices:
        v.co.z -= 0.5
    man = rb.Char('judge', coll, name='man1854')
    man.place(1, (-0.25, -0.2), yaw_deg=float(A.get('yaw', -90)), z=4.56)
    man.play('m_idle_neutral_01', 1, F + 10, blend=1)
    rb.finalize(man)
    sil = C.mat('silhouette', (0.02, 0.018, 0.015), rough=0.8)
    for o in bpy.data.objects:
        if o.name.startswith('man1854') or (o.parent and o.parent.name.startswith('man1854')):
            if o.type == 'MESH':
                for i in range(len(o.material_slots)):
                    o.material_slots[i].material = sil
    man_root = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith('man1854')]
    FC = 110

    def zp(f):
        if f < FC:
            return 4.5
        u = f - FC
        return 4.5 - min(0.22, 0.5 * 0.01 * u * u) if u < 8 else 4.5 - 0.22 + 0.03 * math.exp(-(u - 8) / 4) * math.sin(u)
    key_fn(plat, 1, F, lambda f: setattr(plat, 'location', (0, 0, zp(f))))
    for ma in man_root:
        z0 = ma.location.z
        for f in range(1, F + 1):
            ma.location.z = z0 + (zp(f) - 4.5); ma.keyframe_insert('location', index=2, frame=f)
    for f in range(1, F + 1):
        top = 8.75; bot = zp(f) + 1.62
        if f < FC:
            rope.scale = (1, 1, top - bot)
        else:
            rope.scale = (1, 1, max(0.3, (top - bot) * 0.5 * math.exp(-(f - FC) / 6)))
        rope.keyframe_insert('scale', frame=f)
    for pv, sx in pawls:
        pv.keyframe_insert('rotation_euler', frame=FC)
        pv.rotation_euler = (0, -sx * 0.6, 0); pv.keyframe_insert('rotation_euler', frame=FC + 3)
    spark_burst(coll, (-1.42, -0.05, 4.5 - 0.22 + 1.6), (0, -1, 0.3), FC + 4, n=14, speed=0.03, seed=40, col=(1, 0.7, 0.3))
    spark_burst(coll, (1.42, -0.05, 4.5 - 0.22 + 1.6), (0, -1, 0.3), FC + 4, n=14, speed=0.03, seed=41, col=(1, 0.7, 0.3))
    C.sun(energy=3.0, rot=(55, 0, 30), color=(1.0, 0.85, 0.65), angle=2.0)
    s.world.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.2, 0.15, 1)
    cam = cam_new(32)
    path_cam(cam, 1, F, lambda u: (1.4 - 0.5 * u, -7.2 + 1.2 * u, 4.4), lambda u: (0, 0, 5.4))
    render_shot(s, cam, SHOT, F, A)
