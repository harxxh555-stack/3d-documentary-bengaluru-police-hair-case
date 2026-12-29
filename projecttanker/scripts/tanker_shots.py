"""Tanker spill explainer shots.  usage: python3 tanker_shots.py -- shot=T1 [probe] [spp=..] [res=..]"""
import sys
sys.path.insert(0, '/home/user/projecttanker/scripts')
from tanker_lib import *

A = parse_args()
SHOT = A.get('shot', 'T1')
NF = dict(T1B=75, T1=120, T2=105, T4=170, T6A=50, T6B=50, T6C=50, T7=140, T10=160, T11=100, TH=60)
_ovr = T + '/renders/spp_override'
if os.path.exists(_ovr) and 'probe' not in A and SHOT != 'TH':
    A['spp'] = open(_ovr).read().strip()
F = NF[SHOT]
s = setup(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 10)), frame_end=F)
coll = bpy.context.scene.collection
SAFE = SHOT in ('T10', 'T11')
XRAY = SHOT in ('T4', 'T6B')
FIRE = SHOT in ('T7', 'TH')


def cam_new(lens=30, dof=None, fstop=2.8):
    c = C.camera('Cam', lens=lens, dof_obj=dof, fstop=fstop)
    c.data.clip_start = 0.02; c.data.clip_end = 600
    return c


# ------------------------------------------------------------------ base set
highway(coll, length=320.0, x0=-200.0, lamps=(-40, 40, 20), trees=True)
C.spot('headl', (-26.0, -1.8, 1.0), (0.0, 0.0, 0.4), 6000, size_deg=35, blend=0.5, color=(1.0, 0.92, 0.8))
C.spot('headl2', (-26.0, 0.4, 1.0), (0.0, 1.0, 0.4), 6000, size_deg=35, blend=0.5, color=(1.0, 0.92, 0.8))
tk = tanker('tk', coll)
overturn(tk, loc=(0.0, 1.55, 1.08), roll=-84.0, yaw=8.0)
blink_hazards(bpy.data.materials['tk_haz'], 1, F + 5)
pool('pool', coll, r=5.5, grow=(1, 120, 0.9) if SHOT in ('T1', 'T2') else None)
leak_stream(coll, (-4.9, 2.95, 0.7), (-5.4, 2.4, 0.02), F=F + 5, r=0.07)
C.point('haz_glow', (4.2, 1.2, 0.6), 25, color=(1.0, 0.5, 0.05), radius=0.3).visible_camera = False
C.sun(energy=0.12, rot=(40, 0, 210), color=(0.6, 0.7, 1.0), angle=3.0)
bk1 = bike('bk1', coll, (IGN.x - 0.4, IGN.y - 0.3, 0.0), yaw=20, lit=True)
bk2 = bike('bk2', coll, (9.0, -5.6, 0.0), yaw=160, lit=False)
C.spot('bk1_beam', (IGN.x + 0.3, IGN.y - 0.05, 0.93), (IGN.x + 6, IGN.y + 2.5, 0.0), 120, size_deg=40, color=(1, 0.95, 0.85))

crowd = []
if not SAFE:
    spots = [('byst1', (-4.0, -2.4), 175, 'bucket', 0), ('byst2', (-1.5, -3.0), 168, 'bucket2', 30),
             ('guest', (1.4, -2.6), 192, 'can', 60), ('tmanc', (3.6, -1.9), 205, None, 15),
             ('jeweller', (-6.6, -1.2), 228, 'bucket3', 45), ('cop2', (5.9, -0.6), 140, 'can2', 75),
             ('judge', (-2.9, 0.3), 182, 'bucket4', 20), ('twomanc', (0.4, -0.6), 172, 'bucket5', 50)]
    cols = dict(bucket=(0.1, 0.35, 0.8), bucket2=(0.75, 0.08, 0.06), bucket3=(0.1, 0.55, 0.2), bucket4=(0.85, 0.6, 0.05),
                bucket5=(0.1, 0.35, 0.8))
    for i, (role, xy, yaw, pr, off) in enumerate(spots):
        prop = None
        if pr and pr.startswith('bucket'):
            prop = bucket('pr_' + pr, coll, col=cols[pr])
        elif pr:
            prop = jerrycan('pr_' + pr, coll)
        ch = person(coll, role, 'c%d' % i, xy, yaw, clip='m_idle_look_around_01' if i % 2 else 'm_idle_neutral_01',
                    f_len=F, prop=prop, offset=off)
        if role in ('judge', 'twomanc'):
            rb.pose_add(ch, 20, {'Spine': (28, 0, 0), 'Spine1': (14, 0, 0)}, ramp=14)
        crowd.append(ch)
    if SHOT in ('T2', 'T1', 'TH', 'T7'):
        runs = [('byst2', (-19.0, -3.0), (-6.0, -3.3), 'rb1'), ('guest', (-20.5, -0.8), (-5.2, 0.4), 'rb2'),
                ('tmanc', (-18.0, -1.9), (-8.2, -2.3), 'rb3')]
        st0 = 1 if SHOT == 'T2' else (-40 if SHOT != 'T7' else -200)
        for j, (role, p0, p1, pr) in enumerate(runs):
            prop = bucket('pr_' + pr, coll, col=((0.75, 0.08, 0.06), (0.1, 0.35, 0.8), (0.85, 0.6, 0.05))[j])
            ch = rb.Char(role, coll, name='r%d' % j)
            if st0 > 0:
                ch.place(1, p0, yaw_deg=-90)
                ch.walk([p1], 1 + j * 6, clip='m_run_fast_01', ease=8)
            else:
                ch.place(1, p1, yaw_deg=180 + 10 * j)
                ch.play('m_idle_look_around_01', 1, F + 10, blend=1, offset=20 * j)
            rb.hold(ch, prop, 'R', offset=(0.0, 0.02, -0.12), rot=(0, 0, 90))
            crowd.append(ch)
for ch in crowd:
    rb.finalize(ch)
    if FIRE:
        silhouette(ch.name)

# ------------------------------------------------------------------ shots
if 'debug' in A:
    C.sun(energy=3.0, rot=(50, 0, 30))
if SHOT == 'T1B':   # petrol close-up: gushing from the torn rear cap, ripples, sheen, lamp reflections
    for o in bpy.data.objects:
        if o.name.startswith('dash') and abs(o.location.x + 5.0) < 6:
            o.hide_render = True
    foc = C.focus_empty('focus', (-5.15, 2.6, 0.35))
    C.point('t1b_rim', (-4.6, 3.9, 1.4), 80, color=(1.0, 0.8, 0.55), radius=0.2)
    C.point('t1b_kick', (-6.0, 0.6, 1.2), 20, color=(0.8, 0.85, 1.0), radius=0.2)
    for nm in ('t1b_rim', 't1b_kick'):
        bpy.data.objects[nm].visible_glossy = False
    cv = [float(v) for v in A.get('cam', '-7.0,-0.1,0.45').split(',')]
    cam = cam_new(float(A.get('lens', 32)), dof=foc, fstop=2.8)
    path_cam(cam, 1, F, lambda u: (cv[0] + 0.25 * u, cv[1] + 0.2 * u, cv[2] - 0.05 * u), lambda u: (-5.0, 2.7, 0.45))
    render_shot(s, cam, SHOT, F, A)
elif SHOT == 'T1':
    cam = cam_new(32)
    path_cam(cam, 1, F, lambda u: (-9.0 + 2.5 * u, -11.5 + 3.0 * u, 6.0 - 2.4 * u), lambda u: (-0.5, 0.8, 0.8))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T2':
    cam = cam_new(26)
    path_cam(cam, 1, F, lambda u: (-15.5 + 1.5 * u, -2.6 + 0.2 * u, 0.6 + 0.2 * u), lambda u: (-1.0, 0.4, 1.3))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T4':
    lamps_scale(0.35)
    vapour('vap', coll, center=POOL_C + Vector((-2.0, -1.0, 0)), size=(34, 20, 1.5), grow=(1, 150, 0.32), emit=0.55, density=0.55,
           col=(1.0, 0.38, 0.05))
    cam = cam_new(24)
    path_cam(cam, 1, F, lambda u: (-13.8 + 2.3 * u, -3.0 + 0.4 * u, 0.95 - 0.3 * u), lambda u: (-1.5, 0.0, 0.45 + 0.25 * (1 - u)))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T6A':   # matchstick strike on the bike seat, tanker bokeh behind
    seat = Vector((IGN.x - 0.7, IGN.y - 0.3, 0.86))
    box_m = C.mat('mbox', (0.8, 0.55, 0.1), rough=0.6)
    strk = C.mat('mstrike', (0.25, 0.12, 0.08), rough=0.95)
    mb = C.box('mbox', (0.05, 0.035, 0.015), seat, box_m, coll)
    C.box('mstr', (0.05, 0.002, 0.012), seat + Vector((0, -0.0185, 0)), strk, coll)
    stick = C.box('mstick', (0.045, 0.0025, 0.0025), (0, 0, 0), C.mat('wood', (0.85, 0.7, 0.45), rough=0.7), coll)
    head = C.sphere('mhead', 0.0035, (0.0235, 0, 0), C.mat('mhd', (0.5, 0.05, 0.03), rough=0.6), coll, seg=10, rings=6)
    head.parent = stick
    flame_m = emit_mat('mflame', (1.0, 0.55, 0.15), 0.0)
    fl = C.sphere('mflame', 0.006, (0.03, 0, 0.004), flame_m, coll, scale=(1, 1, 2.4), seg=12, rings=8); fl.parent = stick
    lt = C.point('mlight', (0, 0, 0), 0.0, color=(1, 0.6, 0.25), radius=0.01); lt.parent = stick; lt.location = (0.03, 0, 0.01)
    for f in range(1, F + 1):
        u = min(1, max(0, (f - 6) / 12))
        stick.location = seat + Vector((0.035 - 0.07 * u, -0.024, 0.0 + 0.004 * math.sin(u * math.pi)))
        stick.rotation_euler = (0, 0, math.radians(-8))
        if f >= 18:
            stick.location = seat + Vector((-0.035 - 0.02 * min(1, (f - 18) / 10), -0.05 - 0.03 * min(1, (f - 18) / 10), 0.03 * min(1, (f - 18) / 10)))
            stick.rotation_euler = (0, math.radians(-25 * min(1, (f - 18) / 10)), math.radians(-8))
        stick.keyframe_insert('location', frame=f); stick.keyframe_insert('rotation_euler', frame=f)
    st = flame_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in ((1, 0), (16, 0), (18, 60), (22, 25), (F, 22)):
        st.default_value = v; st.keyframe_insert('default_value', frame=f)
        lt.data.energy = v * 0.04; lt.data.keyframe_insert('energy', frame=f)
    for f in range(22, F + 1, 3):
        fl.scale = (1, 1, 2.4 + 0.4 * math.sin(f * 1.7)); fl.keyframe_insert('scale', frame=f)
    spark_burst(coll, seat + Vector((-0.02, -0.03, 0.002)), (-1, -0.3, 0.4), 16, n=16, speed=0.004, life=8, seed=61,
                col=(1, 0.65, 0.25), size=0.0006, length=0.006, grav=0.0002)
    foc = C.focus_empty('focus', seat + Vector((-0.02, -0.03, 0.01)))
    cam = cam_new(70, dof=foc, fstop=2.0)
    path_cam(cam, 1, F, lambda u: (IGN.x - 0.9 - 0.02 * u, IGN.y - 0.62 + 0.03 * u, 0.93), lambda u: tuple(seat + Vector((-0.01, -0.03, 0.005))))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T6B':   # hot exhaust: vapour creeping to the glowing pipe
    lamps_scale(0.5)
    ex = bpy.data.objects['bk1_exh']
    tip = ex.matrix_world @ Vector((0, 0, -0.375))
    hot = emit_mat('exhot', (1.0, 0.3, 0.03), 0.0)
    cap = C.cyl('exhcap', 0.047, 0.06, tip, hot, coll, verts=16, rot=(0, math.pi / 2 - 0.12, math.radians(20)))
    st = hot.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in ((1, 0.5), (25, 3.0), (40, 10.0), (F, 14.0)):
        st.default_value = v; st.keyframe_insert('default_value', frame=f)
    vapour('vap', coll, center=Vector((tip.x + 2.5, tip.y + 1.5, 0)), size=(8, 6, 0.9), grow=(1, 45, 0.25), emit=0.6, density=0.9,
           col=(1.0, 0.38, 0.05))
    spark_burst(coll, tip + Vector((-0.08, 0, 0)), (-1, -0.4, 0.2), 42, n=10, speed=0.012, life=10, seed=62, size=0.0012, length=0.012)
    foc = C.focus_empty('focus', tip)
    cam = cam_new(75, dof=foc, fstop=2.0)
    path_cam(cam, 1, F, lambda u: (tip.x - 0.75 + 0.08 * u, tip.y - 0.85 + 0.08 * u, 0.36), lambda u: tuple(tip + Vector((0.1, 0.15, -0.02))))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T6C':   # metal bucket dropped, scrapes, sparks
    b = bucket('mbk', coll, metal=True)
    p0 = Vector((-11.4, -2.4, 0.0))
    for f in range(1, F + 1):
        if f <= 10:
            z = 0.9 - 0.9 * (f / 10) ** 2; x = 0; ang = 0
        else:
            u = min(1, (f - 10) / 22); x = 0.55 * (1 - (1 - u) ** 2); z = 0.0; ang = 70
        b.location = p0 + Vector((x, 0.1 * x, z + 0.15)); b.rotation_euler = (math.radians(min(ang, (f - 8) * 12) if f > 8 else 0), 0, 0.3)
        b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
    for k, f in enumerate((11, 15, 19, 24)):
        spark_burst(coll, p0 + Vector((0.55 * (1 - (1 - (f - 10) / 22) ** 2) - 0.12, 0.0, 0.01)), (-1, 0.2, 0.5), f, n=22, speed=0.03,
                    life=12, seed=70 + k, size=0.0025, length=0.03, grav=0.002)
    foc = C.focus_empty('focus', p0 + Vector((0.3, 0, 0.1)))
    cam = cam_new(40, dof=foc, fstop=2.2)
    path_cam(cam, 1, F, lambda u: (p0.x - 1.7 + 0.1 * u, p0.y - 0.9, 0.3), lambda u: tuple(p0 + Vector((0.45, 0.2, 0.12))))
    render_shot(s, cam, SHOT, F, A)

elif SHOT in ('T7', 'TH'):
    for o in bpy.data.objects:
        if o.name.startswith(('head-20', 'pole-20', 'arm-20', 'lamp-20')):
            o.hide_render = True
    FI = 30 if SHOT == 'T7' else -30          # ignition frame (TH: frozen mid-fireball)
    fire_cloud('fire', coll, center=POOL_C + Vector((-2.0, -1.0, 0)), size=(34, 20, 4.0), f0=FI, f_full=FI + 24)
    fireball('fb', coll, (POOL_C.x, POOL_C.y + 1.0, 0.5), FI + 18, FI + 140, r0=2.0, r1=10.0, rise=11.0)
    fl = C.point('firelight', (POOL_C.x, POOL_C.y, 2.0), 0.0, color=(1.0, 0.45, 0.12), radius=3.0)
    fl2 = C.point('firelight2', tuple(IGN + Vector((0, 0, 1.0))), 0.0, color=(1.0, 0.5, 0.15), radius=1.0)
    for f, e1, e2 in ((1, 0, 0), (FI, 0, 0), (FI + 2, 0, 3500), (FI + 12, 12000, 8000), (FI + 26, 60000, 12000), (FI + 60, 45000, 8000), (FI + 150, 30000, 6000)):
        if f < 1:
            continue
        fl.data.energy = e1; fl.data.keyframe_insert('energy', frame=f)
        fl2.data.energy = e2; fl2.data.keyframe_insert('energy', frame=f)
    if SHOT == 'TH':
        for f, e1 in ((1, 120000),):
            fl.data.energy = 45000; fl.data.keyframe_insert('energy', frame=1)
    cam = cam_new(26)
    if SHOT == 'T7':
        path_cam(cam, 1, F, lambda u: (-19.0 - 4 * u, -9.5 - 2.5 * u, 2.6 + 3.0 * u), lambda u: (-2.5, 0.0, 1.6 + 3.5 * u))
    else:
        path_cam(cam, 1, F, lambda u: (-19.0, -9.5, 2.4), lambda u: (-2.5, 0.0, 3.0))
        render_shot(s, cam, 'TH', 1, A, f0=20)
        raise SystemExit
    render_shot(s, cam, SHOT, F, A)

elif SHOT in ('T10', 'T11'):
    for nm in ('headl', 'headl2'):
        bpy.data.objects[nm].data.energy = 0.0
    amb = kslib.ambulance('amb', coll)
    amb['root'].location = (-14.0, -6.0, 0.01); amb['root'].rotation_euler = (0, 0, math.radians(15))
    kslib.flash_lightbar(amb, 1, F + 5)
    # 100 m marker (generic roadside stone)
    stone = C.box('ms', (0.2, 0.45, 0.75), (-100.0, 5.6, 0.37), C.mat('ms_w', (0.9, 0.9, 0.86), rough=0.7), coll)
    C.box('ms_top', (0.21, 0.46, 0.22), (-100.0, 5.6, 0.66), C.mat('ms_y', (0.95, 0.75, 0.1), rough=0.6), coll)
    C.text3d('ms_t', '100 m', (-100.11, 5.6, 0.4), size=0.13, m=C.mat('ms_k', (0.02, 0.02, 0.02), rough=0.6), coll=coll,
             rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.003, font=kslib.FONT_B)
    if SHOT == 'T10':
        fam = [('byst1', (-94.5, 4.2), 'm'), ('lady', (-93.8, 4.9), 'f'), ('cust', (-95.2, 5.2), 'f')]
        for j, (role, p, sx) in enumerate(fam):
            ch = rb.Char(role, coll, name='fam%d' % j)
            ch.place(1, p, yaw_deg=90)
            ch.walk([(-104.5 + j * 0.6, p[1] + 0.1)], 1 + j * 4, ease=8)
            rb.finalize(ch)
        C.area('fill', (-104, -2, 6), 6, 600, color=(0.75, 0.82, 1.0), target=(-95, 4.5, 1.0))
        foc = C.focus_empty('focus', (-92.0, 4.8, 1.2))
        cam = cam_new(42, dof=foc, fstop=4.0)
        path_cam(cam, 1, F, lambda u: (-107.5 + 0.8 * u, 1.4, 1.45), lambda u: (-90.0, 4.2, 1.2))
        for f in range(1, F + 1):
            foc.location = (-94.8 - 8.5 * f / F, 4.8, 1.2); foc.keyframe_insert('location', frame=f)
    else:
        b = bucket('lone', coll, col=(0.1, 0.35, 0.8))
        b.location = (-20.0, -1.4, 0.15); b.rotation_euler = (math.radians(90), 0, math.radians(-53))
        C.point('bfill', (-21.0, -2.6, 1.0), 6, color=(0.8, 0.85, 1.0), radius=0.5)
        foc = C.focus_empty('focus', (-20.0, -1.4, 0.15))
        cam = cam_new(45, dof=foc, fstop=2.0)
        path_cam(cam, 1, F, lambda u: (-22.6 + 0.25 * u, -2.0 + 0.05 * u, 0.3 + 0.04 * u), lambda u: (-17.0, -0.9, 0.4))
    render_shot(s, cam, SHOT, F, A)
