"""TRAIN KI CHAIN reel shots.  usage: python3 chain_shots.py -- shot=C1 [probe] [pq=..] [spp=..]"""
import sys
sys.path.insert(0, '/home/user/projectchain/scripts')
from chain_lib import *
from chain_edl import NSRC
import human as hu
A = parse_args(); A.setdefault('out', OUT); SHOT = A.get('shot', 'C1'); F = dict(NSRC, TH=1, CAST=1)[SHOT]
EXP = dict(C2=0.15, C3=0.1, C5=0.15, C6=0.1, C9=0.0, C14=0.1, C14B=0.1).get(SHOT, 0.15)
s = setup_ch(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 12)), frame_end=F, exp=float(A.get('exp', EXP)))
coll = s.collection; chars = []; POST = []; I = imats(); rnd = random.Random(7)
HERO = 'guest'; COP = 'narayan'; LED = set(); BREATH = dict(C1=1.3, C2=2.2, C10=1.4, C15=2.4).get(SHOT, 1.0)      # LED: eyes are hand-keyed


def cam_new(lens=35, dof=None, fstop=4.0):
    c = C.camera('Cam', lens=lens, dof_obj=dof, fstop=fstop); c.data.clip_start = 0.02; c.data.clip_end = 900; return c


def who(role, name, xy, yaw, clip='m_idle_neutral_01', z=0.0, offset=0):
    ch = person(coll, role, name, xy, yaw, clip=clip, f_len=F, z=z, offset=offset); ch.blinks(1, F, seed=len(chars) + 2); chars.append(ch); near = SHOT not in ('C14', 'C14B') or role == COP; hu.upgrade(ch, hair=near, sub=1 if near else 0, scalp=role not in (COP, 'byst1', 'lawyer', 'byst2', 'lady'), stubble=1.0 if role in (HERO, 'cop2') else 0.0); return ch


def fin():
    for i, ch in enumerate(chars):
        hu.alive(ch, F, seed=i + 3, breath=BREATH); hu.darts(ch, F, seed=i + 5) if ch.name not in LED else None; rb.finalize(ch); ad = ch.arm.animation_data; ika = bpy.data.actions.get(ch.arm.name + 'Action')
        if ad.action is None and ika is not None:
            ad.action = ika
            try:
                if ad.action_slot is None and len(ika.slots):
                    ad.action_slot = ika.slots[0]
            except Exception:
                pass


def go(cam):
    fin(); [fn() for fn in POST]; render_shot(s, cam, SHOT, F, A)


def fill(p, t, size=0.7, e=14, col=(1.0, 0.95, 0.88), n='fill'):
    return C.area(n, p, size, e, color=col, target=t)


def head(ch, f=10):
    return ch.bone_world('Bip01 Head', f)


def pull(root, f0, f1, d=0.075, hold=True):
    z = root.location.z

    def k(f):
        if f <= f0 - 5:
            return 0.0
        if f <= f0:
            return -0.10 * smooth((f - f0 + 5) / 5)                 # wind-up
        if f <= f1:
            u = (f - f0) / (f1 - f0); return -0.10 + 1.18 * u * u * (3 - 2 * u)
        g = f - f1; return (0.95 + 0.13 * math.exp(-g / 4.0) * math.cos(g * 1.15)) if hold else 1.08 * math.exp(-g / 5)
    for f in range(0, F + 2):
        root.location.z = z - d * k(f); root.keyframe_insert('location', index=2, frame=f)
    return lambda f: -d * k(f)


BAR = Vector((HX, WY + 0.10, HZ - 0.012)); EL = (0.55, 0.35, -1.0)          # handle bar; elbow hint
if SHOT in ('C1', 'TH'):      # HOOK: the hand yanks the red chain
    outside(coll, F, 17); r = interior(coll, I, bays=(-1, 0, 1), side=False, near_side=False); dz = pull(r, 8, 12, 0.085) if SHOT == 'C1' else (lambda f: 0)
    h = who(HERO, 'hero', (0.27, -0.94), 12); h.face(1, 'stern', ramp=1); base = r.location.copy(); curl(h, 'R')
    arm_solve(coll, h, 'R', lambda f: grip(BAR + Vector((0, 0, dz(f)))), GF, GP, F, POST, elbow=EL)
    fill((-0.25, -0.35, 1.95), (0, -1.4, 1.75), 0.5, 7); foc = C.focus_empty('fo', Vector((0, -1.38, 1.70))); cam = cam_new(33, dof=foc, fstop=5.6)
    path_cam(cam, 1, F, lambda u: (-0.17 + 0.03 * u, -0.66 - 0.14 * smooth(u), 1.62), lambda u: (0.02, -1.42, 1.775 - 0.06 * smooth(u)), shake=0.0025); go(cam)

elif SHOT == 'C2':      # the cell door slams in front of him
    conc = coal_lib.concrete_mat('cellc', tint=(0.42, 0.44, 0.43)); st = C.mat('bar_st', (0.10, 0.105, 0.11), rough=0.34, metal=0.85)
    C.box('cw', (4, 0.1, 3), (0, 1.9, 1.5), conc, coll); C.box('cf', (4, 6, 0.1), (0, 0, -0.05), conc, coll); [C.box('cs', (0.1, 4, 3), (sx * 1.35, 0, 1.5), conc, coll) for sx in (-1, 1)]
    g = new_empty('gate', coll); ob = [C.cyl('br', 0.0135, 2.5, (-1.3 + k * 0.145, 0, 1.25), st, coll, verts=16) for k in range(19)] + [C.box('brh', (2.7, 0.022, 0.055), (0, 0, z), st, coll, bevel=0.004) for z in (0.95, 1.98)]
    ob.append(C.box('lock', (0.13, 0.07, 0.19), (0.52, -0.02, 1.10), C.mat('lk', (0.55, 0.40, 0.12), rough=0.3, metal=1.0), coll, bevel=0.012))
    for o in ob:
        o.parent = g
    for f, x in ((1, 1.5), (9, 0.0), (11, 0.05), (13, 0.0)):
        key(g, f, loc=(x, 0, 0))
    h = who(HERO, 'hero', (0.078, 0.30), 0, clip='m_idle_nervous_01'); LED.add('hero'); h.face(1, 'worried', w=0.6, ramp=1); h.face(12, 'shock', w=1.0, ramp=3); h.face(34, 'worried', w=1.0, ramp=9); hu.look(h, 1, 0.0, 0.0, 1); hu.look(h, 7, -0.55, 0.0); hu.look(h, 13, 0.0, 0.0); hu.look(h, 28, 0.35, 0.0); hu.look(h, 38, -0.30, -0.05); hu.look(h, 47, 0.0, 0.05); rb.pose_add(h, 1, {'Head': (6, 0, 12)}, ramp=1); rb.pose_add(h, 9, {'Head': (8, 0, 10)}, ramp=3); rb.pose_add(h, 12, {'Head': (-16, 0, 0), 'Neck': (-6, 0, 0)}, ramp=2); rb.pose_add(h, 22, {'Head': (4, 0, -6), 'Neck': (2, 0, 0)}, ramp=6); rb.pose_add(h, 42, {'Head': (9, 3, 7)}, ramp=9)
    for sd, x, q in (('R', -0.140, 1), ('L', 0.295, -1)):
        fd, pn = Vector((0.93 * q, -0.10, 0.30)).normalized(), Vector((0, -1, 0)); curl(h, sd, 0.9)
        arm_solve(coll, h, sd, lambda f, x=x, fd=fd: (Vector((0.078 + (x - 0.078) * 0.95, 0.10, 1.16))).lerp(Vector((x, 0.030, 1.41)) - fd * 0.088, smooth((f - 9) / 7)), fd, pn, F, POST, elbow=(-q * 0.6, 0.4, -1))
    C.area('cl', (0.5, 0.9, 2.7), 0.5, 60, color=(1.0, 0.86, 0.62), target=(0, 0.4, 1.3)); fill((-1.0, -1.7, 2.1), (0, 0.3, 1.5), 0.9, 95, (0.86, 0.91, 1.0)); foc = C.focus_empty('fo', Vector((0.078, 0.22, 1.62))); cam = cam_new(42, dof=foc, fstop=4.0)
    path_cam(cam, 1, F, lambda u: (0.13 - 0.05 * u, -0.90 + 0.40 * smooth(u), 1.60), lambda u: (0.078, 0.2, 1.53 + 0.085 * smooth(u)), shake=0.004); go(cam)

elif SHOT == 'C3':      # the train thunders past
    daylight(0.85, rot=100, sun=3.6, sun_rot=(56, 0, -50)); M = mats(); track(coll, M, x0=-120, x1=80, stones=3800, near=(-6, 10)); fields(coll, trees=40, near_y=10, xr=(-120, 60)); ohe(coll, M, x0=-120, x1=80, first=-110, y=3.4)
    T = train(coll, M, n=5, tail_x=0.0, with_loco=True); L = 5 * PITCH; fx = L + 18.2
    lm = emit_mat('hl', (1.0, 0.93, 0.75), 30); [setattr(C.cyl('hl', 0.10, 0.04, (fx, y, z), lm, coll, verts=24, rot=(0, math.pi / 2, 0)), 'parent', T['root']) for y, z in ((0, 3.3), (-0.9, 1.75), (0.9, 1.75))]
    nose = [C.box('nb', (0.12, 2.9, 0.40), (fx - 0.05, 0, 1.75), painted('l_cream', (0.8, 0.72, 0.52)), coll, bevel=0.05), C.box('buf', (0.3, 2.6, 0.32), (fx, 0, 1.06), M['yel'], coll, bevel=0.03), C.box('cow', (0.12, 2.4, 0.42), (fx + 0.12, 0, 0.48), M['yel'], coll, bevel=0.05), C.box('wsd', (0.04, 0.08, 0.80), (fx + 0.02, 0, 2.75), M['wht'], coll)]
    for sy in (-1, 1):
        nose += [C.cyl('bfh', 0.20, 0.06, (fx + 0.42, sy * 0.95, 1.08), M['steel'], coll, verts=28, rot=(0, math.pi / 2, 0)), C.cyl('bfs', 0.08, 0.3, (fx + 0.25, sy * 0.95, 1.08), M['dark'], coll, verts=20, rot=(0, math.pi / 2, 0))]
    for o in nose:
        o.parent = T['root']
    roll(T['root'], 1, F, -fx - 21, -fx + 26); cam = cam_new(26)
    path_cam(cam, 1, F, lambda u: (4.6 + 0.3 * u, -3.7, 0.85 + 0.1 * u), lambda u: (-9 + 9 * smooth(u), -0.3, 1.9), shake=0.012); go(cam)

elif SHOT in ('C4', 'C4B', 'C6B'):      # under the coaches: the brake pipe
    daylight(0.9, rot=100, sun=3.4, sun_rot=(60, 0, -20)); M = mats(); V = 15.0
    def mk():
        track(coll, M, x0=-10, x1=110, stones=2600, near=(-6, 60)); fields(coll, trees=26, near_y=9, xr=(-10, 110))
    e = grab_new(mk); bpy.context.view_layer.update(); wd = [o for o in bpy.data.objects if 'shrub' in o.name and o.type == 'MESH' and any(-8.5 < (o.matrix_world @ Vector(c_)).y < 0 for c_ in o.bound_box)]; print('WEEDS', len(wd)); [bpy.data.objects.remove(o) for o in wd]      # keep the lens clear
    scroll(e, F, V if SHOT != 'C6B' else 11.0); T = train(coll, M, n=3, tail_x=0.0, show_x=False, detail_tail=False); PY, PZ_ = -1.33, 0.66
    segs = []
    for k in range(3):
        a = k * PITCH + 0.25; b = a + CL - 0.5; n = 16
        for i in range(n):
            segs.append((a + (b - a) * i / n, [(a + (b - a) * i / n, PY, PZ_), (a + (b - a) * (i + 1) / n, PY, PZ_)]))
        if k < 2:
            segs.append((b, [(b, PY, PZ_)] + hose_pts(b + 0.05, b + 0.05 + GAP + 0.35, PY, PZ_, 0.22) + [(b + 0.5 + GAP, PY, PZ_)]))
    fresh = glow_tube_mat('pipe', e=3.0, alpha=0.75 if SHOT != 'C4B' else 0.22)
    for i, (x, pts) in enumerate(segs):
        m = fresh
        if SHOT == 'C6B':
            m = glow_tube_mat('pipe%d' % i, e=3.0, alpha=0.75); em = m.node_tree.nodes['EM'].inputs[1]; f_ = 3 + (31.0 - x) * 0.85      # the light drains away from the open valve
            for f, v in ((f_ - 3, 3.2), (f_ + 3, 0.03)):
                em.default_value = v; em.keyframe_insert('default_value', frame=f)
        if 12 < x < 34:
            xpipe('pp%d' % i, coll, pts, 0.043 if SHOT != 'C4B' else 0.075, m)
    for k in range(3):
        for q in range(9):
            C.box('clp', (0.05, 0.13, 0.16), (k * PITCH + 1.4 + q * 2.28, PY + 0.03, PZ_ + 0.12), M['steel'], coll, bevel=0.008)
    if SHOT == 'C4B':
        bm_ = emit_mat('airb', (0.35, 0.85, 1.0), 12.0); mb = C.ico('ab', 0.010, (0, 0, -50), bm_, coll) if hasattr(C, 'ico') else C.cyl('ab', 0.008, 0.05, (0, 0, -50), bm_, coll, verts=8, rot=(0, math.pi / 2, 0))
        for i in range(190):
            o = bpy.data.objects.new('air%d' % i, mb.data); coll.objects.link(o); a, q = rnd.uniform(0, 6.283), 0.058 * math.sqrt(rnd.random()); x0 = rnd.uniform(12.6, 17.4); vv = rnd.uniform(1.1, 1.9); o.rotation_euler = mb.rotation_euler
            for f in (1, F):
                key(o, f, loc=(x0 + vv * (f - 1) / 30, PY + q * math.cos(a), PZ_ + q * math.sin(a)))
            lin(o)
    else:
        for i in range(46):                      # soft pulses of air running along the pipe
            pass
    fill((19.5, -3.4, 0.5) if SHOT != 'C4B' else (14.5, -3.0, 0.5), (20.8, -1.0, 0.8) if SHOT != 'C4B' else (15.2, -1.0, 0.8), 1.6, 60, n='f1'); fill((21.5, -2.0, 0.12), (21.5, -0.4, 1.0), 1.2, 34, (0.8, 0.9, 1.0), n='f2')
    if SHOT == 'C4':
        cam = cam_new(27); path_cam(cam, 1, F, lambda u: (16.7 + 1.9 * smooth(u), -3.15 + 0.45 * smooth(u), 0.62 - 0.14 * smooth(u)), lambda u: (20.4 + 0.8 * u, -0.9, 0.98 - 0.12 * u), shake=0.007)
    elif SHOT == 'C4B':
        cam = cam_new(40); path_cam(cam, 1, F, lambda u: (14.1 + 0.9 * u, -2.25 + 0.16 * u, 0.80), lambda u: (14.85 + 0.9 * u, PY, 0.70), shake=0.004)
    else:
        cam = cam_new(26); path_cam(cam, 1, F, lambda u: (22.6 - 1.5 * smooth(u), -3.3, 0.60), lambda u: (20.6 - 1.3 * smooth(u), -0.9, 0.95), shake=0.007)
    go(cam)

elif SHOT in ('C5', 'C6'):      # x-ray of the wall: handle -> wire -> valve -> brake pipe
    wall = C.mat('x_wall', (0.20, 0.22, 0.24), rough=0.5); I['wall2'] = C.mat('x_wall2', (0.10, 0.13, 0.15), rough=0.5); VX = -1.62; Z = 1.90; Y = WY + 0.10
    C.box('w1', (5, 0.05, 1.8), (-1, WY - 0.0, 1.75), wall, coll); C.box('w2', (5, 0.05, 1.0), (-1, WY, 0.35), I['wall2'], coll); C.box('w3', (5, 0.02, 0.05), (-1, WY + 0.03, 0.86), I['steel'], coll, bevel=0.004); C.box('w5', (0.06, 1.4, 3), (-2.45, -0.85, 1.4), wall, coll); C.box('w6', (5, 3, 0.05), (-1, 0, 2.62), I['ceil'], coll)
    r = alarm(coll, I, x=0.0, z=HZ); red = I['red']
    C.box('cd0', (1.52, 0.02, 0.15), (-0.86, WY + 0.036, Z), I['dark'], coll); C.box('cd1', (1.52, 0.10, 0.014), (-0.86, WY + 0.075, Z + 0.075), I['steel'], coll, bevel=0.003); C.box('cd2', (1.52, 0.10, 0.014), (-0.86, WY + 0.075, Z - 0.075), I['steel'], coll, bevel=0.003)
    for k in range(4):
        C.cyl('rol', 0.022, 0.03, (-0.28 - k * 0.38, WY + 0.075, Z - 0.026), I['brass'], coll, verts=24, rot=(math.pi / 2, 0, 0))
    P0 = 8 if SHOT == 'C5' else -30; dz = pull(r, P0, P0 + 4, 0.085); f_v = 32 if SHOT == 'C5' else -10                                   # valve opens
    for i in range(30):                                 # wire, lit by the travelling pull
        x0, x1 = -0.08 - i * 0.0492, -0.08 - (i + 1) * 0.0492; m = C.mat('wr%d' % i, (0.75, 0.75, 0.76), rough=0.25, metal=0.9); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (1.0, 0.55, 0.05, 1); es = p.inputs['Emission Strength']; f_ = P0 + 3 + i * 0.72
        for f, v in ((f_ - 2, 0.0), (f_ + 1, 9.0), (f_ + 9, 1.6)):
            es.default_value = v; es.keyframe_insert('default_value', frame=f)
        o = C.cyl('wr%d' % i, 0.0068, 0.0495, ((x0 + x1) / 2, WY + 0.075, Z), m, coll, verts=10, rot=(0, math.pi / 2, 0)); key(o, max(-40, f_ - 1), loc=o.location); key(o, f_ + 3, loc=o.location + Vector((0.035, 0, 0)))
    # valve: brass body, steel lever, exhaust nozzle, pipe down
    vb = [lathe('vb', [(-0.075, 0.0), (-0.075, 0.055), (-0.060, 0.072), (0.030, 0.072), (0.042, 0.060), (0.055, 0.060), (0.055, 0.0)], I['brass'], coll)]; [setattr(o, 'location', (VX, Y + 0.03, Z - 0.13)) for o in vb]
    for k in range(6):
        a = k * math.pi / 3; C.cyl('vbt', 0.0085, 0.012, (VX + 0.050 * math.cos(a), Y + 0.090, Z - 0.13 + 0.050 * math.sin(a)), I['steel'], coll, verts=6, rot=(math.pi / 2, 0, 0))
    lv = new_empty('lev', coll, (VX, Y + 0.105, Z - 0.13)); lo = [bar('lv1', (0, 0, 0), (0, 0, 0.145), 0.024, red, coll, depth=0.014), C.cyl('lvh', 0.024, 0.026, (0, 0, 0), I['steel'], coll, verts=24, rot=(math.pi / 2, 0, 0)), C.cyl('lvk', 0.017, 0.03, (0, 0, 0.145), I['steel'], coll, verts=20, rot=(math.pi / 2, 0, 0))]
    for o in lo:
        o.parent = lv
    for f, a in ((f_v - 4, -14), (f_v + 3, 52), (f_v + 6, 44), (f_v + 9, 48)):
        key(lv, f, rot=(0, math.radians(a), 0))
    nz = Vector((VX + 0.115, Y + 0.055, Z - 0.165)); nd_ = Vector((0.85, 0.75, -0.30)).normalized(); no = C.cyl('noz', 0.026, 0.11, nz - nd_ * 0.03, I['brass'], coll, verts=32); no.rotation_mode = 'QUATERNION'; no.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(nd_); no2 = C.cyl('nozd', 0.019, 0.004, nz + nd_ * 0.0255, I['dark'], coll, verts=28); no2.rotation_mode = 'QUATERNION'; no2.rotation_quaternion = no.rotation_quaternion
    n = 16; top, bot = Z - 0.20, -0.10
    for i in range(n):                                  # air column in the pipe: drains from the top once the valve is open
        z0, z1 = top + (bot - top) * i / n, top + (bot - top) * (i + 1) / n; m = glow_tube_mat('vp%d' % i, e=4.0, alpha=0.6); xpipe('vp%d' % i, coll, [(VX, Y + 0.02, z0), (VX, Y + 0.02, z1)], 0.036, m)
        if SHOT == 'C6':
            em = m.node_tree.nodes['EM'].inputs[1]; f_ = 10 + i * 2.1
            for f, v in ((f_ - 4, 4.0), (f_ + 5, 0.06)):
                em.default_value = v; em.keyframe_insert('default_value', frame=f)
    for z in (1.45, 0.95, 0.45):
        torus('vcl', 0.043, 0.008, (VX, Y + 0.02, z), I['steel'], coll); C.box('vcb', (0.03, 0.10, 0.03), (VX, WY + 0.05, z), I['steel'], coll)
    C.area('k1', (-0.9, 0.6, 2.35), 1.2, 60, color=(1.0, 0.94, 0.85), target=(-0.9, -1.5, 1.7)); fill((-2.0, -0.2, 1.2), (-1.6, -1.4, 1.7), 0.6, 12, (0.7, 0.88, 1.0)); cam = cam_new(33)
    if SHOT == 'C5':
        h = who(HERO, 'hero', (0.27, -0.94), 12); curl(h, 'R'); arm_solve(coll, h, 'R', lambda f: grip(BAR + Vector((0, 0, dz(f)))), GF, GP, F, POST, elbow=EL)
        jet(coll, cam, nz + nd_ * 0.04, nd_, f_v, F + 6, F, n=46, v=2.4, s0=0.05, s1=0.42, life=16, decay=False)
        path_cam(cam, 1, F, lambda u: (-0.22 - 1.18 * smooth((u - 0.12) / 0.55), -0.45 - 0.10 * smooth(u), 1.74), lambda u: (-0.02 - 1.62 * smooth((u - 0.10) / 0.52), -1.42, 1.80), shake=0.002)
    else:
        jet(coll, cam, nz + nd_ * 0.04, nd_, -16, F + 6, F, n=120, v=2.7, s0=0.05, s1=0.50, life=18, decay=True)
        path_cam(cam, 1, F, lambda u: (-1.52 + 0.02 * u, -0.62 + 0.18 * smooth(u), 1.72 - 0.10 * smooth(u)), lambda u: (VX + 0.10, -1.42, 1.74 - 0.26 * smooth(u)), shake=0.004)
    go(cam)

elif SHOT == 'C7':      # the block bites the wheel
    daylight(0.7, rot=100, sun=3.0, sun_rot=(58, 0, -30)); M = mats(); V = 9.0
    e = grab_new(lambda: (track(coll, M, x0=-20, x1=50, stones=2600, near=(-4, 5)), fields(coll, trees=14, near_y=9, xr=(-20, 60)))); scroll(e, F, V)
    w = wheel_hd(coll, I); HIT = 12; ang = 0
    for f in range(-2, F + 3):
        w.rotation_euler = (0, ang, 0); w.keyframe_insert('rotation_euler', frame=f); ang += V / R_W / 30 * (1 if f < HIT else max(0.35, 1 - (f - HIT) / 26))
    lin(w); bb, hp = brake_block(coll, I)
    for f, x in ((1, 0.085), (HIT - 6, 0.080), (HIT, 0.0), (HIT + 2, 0.006), (HIT + 4, 0.0)):
        key(bb, f, loc=(x, -0.80, R_W))
    for f, v in ((HIT, 0.0), (F, 5.0)):
        hp.inputs['Emission Strength'].default_value = v; hp.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    C.box('ug', (3.4, 0.13, 0.2), (0.3, -0.62, 1.06), M['under'], coll, bevel=0.03); C.box('ug2', (6, 2.4, 0.1), (0, 0, 1.32), M['under'], coll); C.box('axb', (0.24, 0.12, 0.24), (0, -0.62, R_W), M['under'], coll, bevel=0.03)
    for z, t in ((-0.16, 0), (0.0, 1), (0.16, 2)):
        spark_stream(coll, lambda f, z=z: (R_W * math.cos(math.asin(z / R_W)), -0.86, R_W + z), lambda f: (0.25, -0.55, -1.0), HIT, F, F, per=5, speed=4.6, life=11, seed=21 + t)
    pl = C.point('spl', (0.52, -1.0, 0.40), 0, color=(1.0, 0.45, 0.10), radius=0.05)
    for f in range(1, F + 1):
        pl.data.energy = 0 if f < HIT else 26 * rnd.uniform(0.6, 1.2); pl.data.keyframe_insert('energy', frame=f)
    fill((-0.3, -2.2, 1.1), (0.2, -0.8, 0.5), 0.9, 60); fill((1.6, -1.7, 0.3), (0.4, -0.8, 0.5), 0.5, 16, (0.75, 0.88, 1.0), n='f2'); cam = cam_new(33)
    path_cam(cam, 1, F, lambda u: (0.62 - 0.06 * u, -2.05 + 0.18 * smooth(u), 0.62), lambda u: (0.20 + 0.06 * u, -0.80, 0.52), shake=0.006); go(cam)

elif SHOT == 'C8':      # every wheel spits sparks, the train grinds to a halt
    daylight(0.6, rot=100, sun=2.6, sun_rot=(66, 0, -50), col=(1.0, 0.80, 0.58)); M = mats(); track(coll, M, x0=-90, x1=90, stones=4600, near=(-7, 14)); fields(coll, trees=34, near_y=9, xr=(-30, 90)); ohe(coll, M, x0=-90, x1=90, first=20, y=3.4)
    T = train(coll, M, n=5, tail_x=0.0, show_x=False, detail_tail=False); D = 19.0; ease = lambda u: 1 - (1 - min(1, u / 0.94)) ** 2; X = lambda f: -52.0 + D * ease((f - 1) / (F - 1))
    for f in range(1, F + 1):
        T['root'].location.x = X(f); T['root'].keyframe_insert('location', index=0, frame=f)
    lin(T['root']); vel = lambda f: max(0, 1 - (f - 1) / (F - 1) / 0.94); k_ = 0
    for c_ in range(5):
        for sx in (-1, 1):
            for dx in (-1.45, 1.45):
                wx = CL / 2 + c_ * PITCH + sx * (CL / 2 - 3.3) + dx; vis_ = [f for f in range(1, F + 1) if -1.5 < X(f) + wx < 13]
                if vis_ and vis_[-1] - vis_[0] > 4:
                    spark_stream(coll, lambda f, wx=wx: (X(f) + wx + 0.10, -0.83, 0.05), lambda f: (0.9, -0.55, 0.42), vis_[0], min(vis_[-1], F - 6), F, per=lambda f: 7.0 * vel(f), speed=5.2, life=12, seed=40 + k_, size=0.0045, length=0.07); k_ += 1
    fill((3.0, -3.4, 0.5), (4.5, -0.9, 0.7), 1.6, 70, (1.0, 0.85, 0.7)); cam = cam_new(27)
    path_cam(cam, 1, F, lambda u: (0.0 + 0.7 * smooth(u), -2.45, 0.40 + 0.10 * u), lambda u: (5.2, -0.55, 0.98), shake=0.006); go(cam)

elif SHOT == 'C9':      # the needle falls
    desk = C.mat('desk', (0.16, 0.19, 0.18), rough=0.38, coat=0.2); C.box('pan', (1.4, 0.05, 1.0), (0, 0.055, 0), desk, coll, bevel=0.01); r, n, put = gauge(coll, I, (0, 0, 0), R=0.125)
    for sx in (-1, 1):
        g2, n2, p2 = gauge(coll, I, (sx * 0.33, 0.004, 0.03 * sx), R=0.085); p2(5.0 if sx > 0 else 6.0, 1)
    for f in range(1, F + 1):
        u = smooth((f - 9) / 27); v = 5.0 - 3.3 * u + (0.10 * math.sin(f * 1.9) * (0.25 + u) if f > 7 else 0.02 * math.sin(f)); put(v, f)
    lin(n); rl = C.cyl('rl', 0.017, 0.02, (0, 0.022, 0.20), emit_mat('rlm', (1.0, 0.04, 0.02), 1.0), coll, verts=32, rot=(math.pi / 2, 0, 0)); em = [q for q in rl.data.materials[0].node_tree.nodes if q.type in ('EMISSION', 'BSDF_PRINCIPLED')][0]; es = em.inputs['Strength'] if em.type == 'EMISSION' else em.inputs['Emission Strength']; torus('rlb', 0.020, 0.004, (0, 0.012, 0.20), I['steel'], coll, rot=(math.pi / 2, 0, 0))
    lp = C.point('rlp', (0, -0.10, 0.20), 0, color=(1.0, 0.06, 0.03), radius=0.03)
    for f, v in ((1, 0.15), (19, 0.15), (21, 14.0), (F, 14.0)):
        es.default_value = v; es.keyframe_insert('default_value', frame=f); lp.data.energy = 0.25 * v; lp.data.keyframe_insert('energy', frame=f)
    for sx in (-1, 1):
        for sz in (-1, 1):
            C.cyl('scw', 0.007, 0.008, (sx * 0.17, 0.026, sz * 0.17), I['steel'], coll, verts=20, rot=(math.pi / 2, 0, 0))
    C.area('k', (-0.5, -0.8, 0.7), 0.5, 13, color=(1.0, 0.95, 0.86), target=(0, 0, 0)); C.area('k2', (0.7, -0.6, -0.2), 0.4, 3.5, color=(0.6, 0.8, 1.0), target=(0, 0, 0)); cam = cam_new(42)
    path_cam(cam, 1, F, lambda u: (0.11 - 0.09 * smooth(u), -0.62 + 0.13 * smooth(u), 0.05), lambda u: (0, 0, 0.022), shake=0.0008); go(cam)

elif SHOT == 'C10':     # the driver sees it
    daylight(1.0, rot=100, sun=3.2, sun_rot=(55, 0, -40)); M = mats(); e = grab_new(lambda: (track(coll, M, x0=-60, x1=160), fields(coll, trees=46, near_y=7, xr=(-50, 120)))); e.location.z = -1.5; scroll(e, F, 9.0)
    grn = C.mat('cab', (0.36, 0.46, 0.42), rough=0.5); dk = C.mat('desk', (0.14, 0.17, 0.16), rough=0.4, coat=0.2)
    C.box('cf', (2.4, 2.8, 0.06), (0, 0, -0.03), I['dark'], coll); C.box('cc', (2.4, 2.8, 0.06), (0, 0, 2.25), I['ceil'], coll); C.box('cb', (0.06, 2.8, 2.3), (-1.05, 0, 1.12), grn, coll); C.box('cbd', (0.03, 0.75, 1.9), (-1.0, 0.55, 0.97), C.mat('cabd', (0.28, 0.36, 0.34), rough=0.5), coll, bevel=0.01)
    for sy in (-1, 1):
        C.box('cs1', (2.4, 0.06, 1.02), (0, sy * 1.4, 0.51), grn, coll); C.box('cs2', (2.4, 0.06, 0.40), (0, sy * 1.4, 2.05), grn, coll)
        for x, w in ((-0.88, 0.62), (0.75, 0.90)):
            C.box('cs3', (w, 0.06, 0.85), (x, sy * 1.4, 1.44), grn, coll)
        for x in (-0.56, 0.29):
            C.box('csf', (0.04, 0.08, 0.86), (x, sy * 1.39, 1.44), I['steel'], coll, bevel=0.004)
        C.box('csh', (0.86, 0.09, 0.04), (-0.13, sy * 1.39, 1.02), I['steel'], coll, bevel=0.004)
    C.box('dk', (0.62, 2.7, 0.10), (0.92, 0, 0.95), dk, coll, bevel=0.02); h = who('cop2', 'driver', (0.12, 0.10), 90, clip='m_idle_neutral_01'); LED.add('driver'); h.face(1, 'neutral', ramp=1); h.face(12, 'worried', w=0.7, ramp=4); h.face(24, 'shock', w=1.0, ramp=4); hu.act(h, 30, BrowInnerUp=0.9, BrowOuterUp=0.7, EyeWide=0.8, JawOpen=0.30); hu.look(h, 1, 0, 0.05, 1); hu.look(h, 7, 0.10, -0.6); hu.look(h, 18, 0.1, -0.5); hu.look(h, 22, 0.0, 0.55); hu.look(h, 32, -0.35, 0.35); hu.look(h, 39, 0.1, 0.3); rb.pose_add(h, 1, {'Head': (2, 0, -8)}, ramp=1); rb.pose_add(h, 14, {'Head': (20, 0, 10)}, ramp=6); rb.pose_add(h, 21, {'Head': (23, 0, 11)}, ramp=5); rb.pose_add(h, 27, {'Head': (-16, 0, -8), 'Neck': (-5, 0, 0), 'Spine2': (-4, 0, 0)}, ramp=5); rb.pose_add(h, 40, {'Head': (-10, 4, 6)}, ramp=8)
    C.box('eb', (0.14, 0.42, 0.55), (-0.96, -0.55, 1.55), C.mat('eb', (0.45, 0.47, 0.45), rough=0.45), coll, bevel=0.015); [C.cyl('ebk', 0.018, 0.03, (-0.88, -0.68 + 0.13 * k, 1.68), [I['red'], M_('gk', (0.02, 0.35, 0.08)), I['dark']][k], coll, verts=20, rot=(0, math.pi / 2, 0)) for k in range(3)]
    C.cyl('fe', 0.065, 0.42, (-0.94, 0.02, 1.22), I['red'], coll, verts=32); C.cyl('fe2', 0.022, 0.07, (-0.94, 0.02, 1.46), I['iron'], coll, verts=20)
    hp = Vector((0.16, 0.10, 1.60)); C.area('ck', (1.15, -0.5, 2.0), 0.6, 24, color=(1.0, 0.95, 0.86), target=hp); C.area('crd', (0.85, -0.2, 1.05), 0.2, 1.0, color=(1.0, 0.12, 0.06), target=hp); foc = C.focus_empty('fo', hp); cam = cam_new(60, dof=foc, fstop=5.6)
    path_cam(cam, 1, F, lambda u: (1.04 - 0.36 * smooth((u - 0.15) / 0.6), -0.56 + 0.21 * smooth((u - 0.15) / 0.6), 1.58 + 0.01 * u), lambda u: (0.14, 0.06, 1.575 + 0.06 * smooth((u - 0.15) / 0.6)), shake=0.003); go(cam)

elif SHOT in ('C11', 'C13'):      # he sits there like nothing happened / the officer has found him
    outside(coll, F, 0.0); r = interior(coll, I, bays=(-1, 0, 1), side=False, near_side=False)
    for f in range(1, F + 1):
        a = (0.30 if SHOT == 'C11' else 0.0) * math.exp(-f / 26) * math.sin(f * 0.62); key(r, f, rot=(0.25 * a, a, 0))
    h = who(HERO, 'hero', (-0.60, -0.98), 90, clip='m_sit_chair_idle_neutral_01'); hp = Vector((-0.50, -0.98, 1.22))
    if SHOT == 'C11':
        LED.add('hero'); h.face(1, 'worried', w=0.5, ramp=1); h.face(24, 'smile', w=0.45, ramp=7); hu.look(h, 1, -0.5, 0.35, 1); hu.look(h, 12, 0.45, 0.1); hu.look(h, 24, 0.1, 0.45); hu.look(h, 33, -0.6, 0.3); hu.look(h, 38, 0.2, 0.3); rb.pose_add(h, 1, {'Head': (-14, 0, 25)}, ramp=1); rb.pose_add(h, 13, {'Head': (-10, 0, 27)}, ramp=5); rb.pose_add(h, 24, {'Head': (-15, 3, -32)}, ramp=9); rb.pose_add(h, 38, {'Head': (-11, 3, -28)}, ramp=8)
        fill((0.3, 0.1, 1.95), hp, 0.8, 30); cam = cam_new(35); path_cam(cam, 1, F, lambda u: (0.26 - 0.07 * u, 0.22 - 0.20 * smooth(u), 1.38), lambda u: (-0.27, -1.2, 1.40 - 0.04 * u), shake=0.003)
    else:
        LED.update(('hero', 'cop')); h.face(1, 'neutral', ramp=1); h.face(12, 'worried', w=1.0, ramp=5); hu.look(h, 1, 0, -0.3, 1); hu.look(h, 6, 0, 0.6); hu.look(h, 27, 0.35, -0.1); hu.look(h, 36, 0, 0.45); rb.pose_add(h, 1, {'Head': (6, 0, 0)}, ramp=1); rb.pose_add(h, 12, {'Head': (-22, 0, 4), 'Neck': (-4, 0, 0)}, ramp=6); rb.pose_add(h, 32, {'Head': (-15, 3, 8)}, ramp=9)
        c = who(COP, 'cop', (0.20, -0.92), -90, clip='m_idle_neutral_01'); c.face(1, 'stern', w=1.0, ramp=1); hu.look(c, 1, 0, -0.25, 1); hu.look(c, 24, 0, -0.4); rb.pose_add(c, 1, {'Head': (12, 0, 0)}, ramp=1); rb.pose_add(c, 11, {'Head': (20, 0, 0), 'Spine2': (4, 0, 0)}, ramp=8); rb.pose_add(c, 24, {'Head': (13, -5, 0), 'Spine2': (5, 0, 0)}, ramp=7)
        fill((0.05, 0.3, 2.05), (-0.2, -1, 1.3), 0.9, 36); cam = cam_new(36); path_cam(cam, 1, F, lambda u: (-0.04, 0.52 - 0.24 * smooth(u), 1.46), lambda u: (-0.15, -1.1, 1.42), shake=0.003)
    go(cam)

elif SHOT == 'C12':     # coach end: the indicator lever has swung out and stays out
    daylight(0.95, rot=100, sun=3.4, sun_rot=(52, 0, -62)); M = mats(); track(coll, M, x0=-40, x1=80, stones=900); fields(coll, trees=20, near_y=9, xr=(-10, 80)); T = train(coll, M, n=2, tail_x=0.0, show_x=False, detail_tail=False); add_buffers(T['root'], 0.0, -1, coll, M)
    LY, LZ = 1.02, 2.05; C.box('lp', (0.03, 0.40, 0.46), (-0.015, LY, LZ), M['wht'], coll, bevel=0.01); C.box('lpb', (0.07, 0.17, 0.17), (-0.05, LY, LZ), I['iron'], coll, bevel=0.012)
    for sy in (-1, 1):
        for sz in (-1, 1):
            C.cyl('lpc', 0.012, 0.012, (-0.034, LY + sy * 0.16, LZ + sz * 0.19), I['steel'], coll, verts=6, rot=(0, math.pi / 2, 0))
    xpipe('acp', coll, [(-0.04, LY, LZ - 0.09), (-0.04, LY, 1.0)], 0.026, M['dark']); lv = new_empty('lv', coll, (-0.10, LY, LZ)); red = emit_mat('lvred', (1.0, 0.03, 0.015), 0.5); rp = C.mat('lvp', (0.75, 0.012, 0.01), rough=0.3, coat=0.5)
    for o in (C.box('l1', (0.022, 0.050, 0.30), (0, 0, -0.14), rp, coll, bevel=0.006), C.cyl('l2', 0.040, 0.05, (0, 0, 0), I['steel'], coll, verts=28, rot=(0, math.pi / 2, 0)), C.cyl('l3', 0.062, 0.022, (0, 0, -0.32), rp, coll, verts=36, rot=(0, math.pi / 2, 0))):
        o.parent = lv
    for f, a in ((1, 0), (9, 0), (15, 104), (18, 82), (21, 94), (24, 90)):
        key(lv, f, rot=(math.radians(a), 0, 0))
    fill((-1.6, 1.9, 2.4), (0, LY, LZ), 0.7, 40); cam = cam_new(38)
    path_cam(cam, 1, F, lambda u: (-2.15 + 0.62 * smooth(u), 0.42 + 0.30 * smooth(u), 1.78 + 0.10 * u), lambda u: (0, LY - 0.06 + 0.06 * smooth(u), LZ - 0.10), shake=0.003); go(cam)

elif SHOT in ('C14', 'C14B'):      # caught: a sheepish line on the platform
    daylight(1.0, rot=100, sun=3.6, sun_rot=(56, 0, -48)); M = mats(); track(coll, M, x0=-60, x1=80); station(coll, M, canopy=(-34, 60), sign_x=None, benches=False); T = train(coll, M, n=3, tail_x=-30.0, show_x=False, detail_tail=False); roll(T['root'], 1, F, 0, 0); Y = PLAT_Y - 1.7
    roles = [HERO, 'byst1', 'lawyer', 'byst2', 'cop2', 'employee']
    for k, ro in enumerate(roles):
        p = who(ro, 'l%d' % k, (0.0 + k * 0.78, Y + (0.06 if k % 2 else 0)), 0 + (-6 if k % 2 else 5), clip=['m_idle_nervous_01', 'm_idle_neutral_01', 'm_idle_neutral_02'][k % 3], z=PLAT_Z, offset=k * 17); p.face(1, 'sad', w=1.0, ramp=1); rb.pose_add(p, 1, {'Head': (20, 0, 0), 'Neck': (12, 0, 0)}, ramp=1); q_ = 12 + (k * 13) % 34; rb.pose_add(p, q_, {'Head': (4 + 3 * (k % 3), 0, (-1) ** k * 16), 'Neck': (5, 0, 0)}, ramp=8); rb.pose_add(p, q_ + 18, {'Head': (22, 0, 3), 'Neck': (12, 0, 0)}, ramp=9)
    c = who(COP, 'cop', (-0.98, Y - 0.62), 180 - 52 if SHOT == 'C14' else 180 - 60, z=PLAT_Z); c.face(1, 'stern', w=1.0, ramp=1); [rb.pose_add(c, f_, {'Head': (6, 0, a_)}, ramp=9) for f_, a_ in ((2, -14), (24, 4), (44, 20), (64, 8))]
    fill((0.5, Y - 3.0, PLAT_Z + 2.6), (1.0, Y, PLAT_Z + 1.4), 1.6, 120)
    if SHOT == 'C14':
        cam = cam_new(34); path_cam(cam, 1, F, lambda u: (4.7 - 1.3 * smooth(u), Y - 1.75, PLAT_Z + 1.52), lambda u: (2.3 - 1.2 * smooth(u), Y, PLAT_Z + 1.36), shake=0.004)
    else:
        cam = cam_new(33); path_cam(cam, 1, F, lambda u: (-1.75 - 0.25 * smooth(u), Y - 1.70 - 0.2 * smooth(u), PLAT_Z + 1.62), lambda u: (0.25, Y + 0.1, PLAT_Z + 1.34), shake=0.004)
    go(cam)

elif SHOT == 'C15':     # a real emergency: this is what the chain is for
    outside(coll, F, 15.0); r = interior(coll, I, bays=(-1, 0, 1), side=False, near_side=False); PF = 30; dz = pull(r, PF, PF + 4, 0.085)
    w = who('lady', 'patient', (-0.54, -0.92), 90, clip='f_sit_chair_idle_neutral_01'); w.face(1, 'pain', w=1.0, ramp=1); [rb.pose_add(w, f_, {'Spine1': (12 + a_, 0, 0), 'Head': (16 - 1.4 * a_, 0, 10)}, ramp=8) for f_, a_ in ((2, 0), (14, 5), (25, -1), (37, 5), (48, 0), (59, 5))]; [hu.act(w, f_, 6, JawOpen=j_) for f_, j_ in ((2, 0.05), (14, 0.28), (25, 0.08), (37, 0.30), (48, 0.08), (59, 0.26))]; arm_solve(coll, w, 'R', lambda f: (-0.385, -0.985, 1.13), (-0.05, 1.0, 0.30), (-1, 0.1, 0), F, POST, elbow=(0.3, -0.7, -0.8)); curl(w, 'R', 0.35)
    h = who('byst1', 'helper', (0.27, -0.94), 12); h.face(1, 'worried', w=1.0, ramp=1); curl(h, 'R'); rb.pose_add(h, 1, {'Head': (14, 0, 26)}, ramp=1); rb.pose_add(h, 11, {'Head': (-10, 0, -4)}, ramp=7); rb.pose_add(h, 46, {'Head': (12, 0, 24)}, ramp=9)
    G = grip(BAR); up = lambda f: smooth((f - 4) / 15); arm_solve(coll, h, 'R', lambda f: Vector((0.10, -1.02, 1.18)).lerp(G, up(f)) + Vector((0, 0, dz(f))), GF, GP, F, POST, elbow=EL)
    fill((0.5, 0.1, 2.0), (-0.2, -1.0, 1.4), 0.8, 32); cam = cam_new(37)
    path_cam(cam, 1, F, lambda u: (0.04 - 0.08 * u, 0.42 - 0.20 * smooth(u), 1.48), lambda u: (-0.15, -1.25, 1.36 + 0.10 * smooth(u)), shake=0.004); go(cam)

elif SHOT == 'C16':     # samosas at the window, his hand creeps to the chain -> loops into C1
    outside(coll, F, 0.0, platform=True); r = interior(coll, I, bays=(-1, 0, 1), side=False, near_side=False)
    v = who('jeweller', 'vendor', (-0.12, -2.35), 180, z=-0.36); v.face(1, 'smile', w=1.0, ramp=1); pl = samosa_plate(coll, I, (-0.10, -1.40, 0.90))
    C.box('tbl', (0.62, 0.36, 0.025), (-0.10, -1.30, 0.885), I['steel'], coll, bevel=0.008)
    h = who(HERO, 'hero', (0.27, -0.94), 12 - 26); LED.add('hero'); h.face(1, 'smile', w=1.0, ramp=1); h.face(52, 'stern', w=0.9, ramp=12); hu.look(h, 1, 0, -0.4, 1); hu.look(h, 14, 0.15, -0.2); hu.look(h, 27, -0.1, 0.7); hu.look(h, 48, 0, 0.3); rb.pose_add(h, 1, {'Head': (24, 0, -20)}, ramp=1); rb.pose_add(h, 16, {'Head': (28, 0, -22)}, ramp=8); rb.pose_add(h, 44, {'Head': (-12, 0, -8)}, ramp=10); curl(h, 'R')
    G = grip(BAR); arm_solve(coll, h, 'R', lambda f: Vector((0.10, -1.08, 1.22)).lerp(G, smooth((f - 24) / 22)), GF, GP, F, POST, elbow=EL)
    st = puff_mat('steam', (1, 1, 1), 0.7); cam = cam_new(29); jet(coll, cam, (-0.10, -1.38, 0.97), (0, 0, 1), -20, F, F, n=26, v=0.32, spread=0.25, s0=0.05, s1=0.20, life=34, alpha=0.16, decay=False)
    fill((-0.3, -0.3, 1.9), (-0.05, -1.35, 1.1), 0.6, 16)
    path_cam(cam, 1, F, lambda u: (-0.24 + 0.03 * u, 0.02 - 0.52 * smooth((u - 0.35) / 0.65), 1.42 + 0.18 * smooth((u - 0.3) / 0.7)), lambda u: (0.02, -1.42, 1.22 + 0.54 * smooth((u - 0.30) / 0.6)), shake=0.0025); go(cam)
