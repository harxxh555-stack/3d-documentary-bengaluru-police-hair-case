"""KAUWA ATM reel shots.  usage: python3 crow_shots.py -- shot=K1 [probe] [pq=..] [spp=..]"""
import sys
sys.path.insert(0, '/home/user/projectcrow/scripts')
from crow_lib import *
from crowrig import kf, reach, bend, calib, SRC, load
from crow_edl import NSRC
A = parse_args(); A.setdefault('out', OUT); SHOT = A.get('shot', 'K1'); F = dict(NSRC, TH=1)[SHOT]
s = setup_c(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 12)), frame_end=F, exp=float(A.get('exp', 0.1)))
coll = s.collection; chars = []; POST = []; LT = PZ + BH + 0.016       # lid top
REST = lambda f: 150 + (f % 10)                                # calm standing
rnd = random.Random(11)


def boy(xy, yaw, clip='m_idle_neutral_01'):
    ch = person(coll, 'byst2', 'boy', xy, yaw, clip=clip, f_len=F, z=0.0); ch.blinks(1, F, seed=3); chars.append(ch); return ch


def fin():
    for ch in chars:
        rb.finalize(ch); ad = ch.arm.animation_data; ika = bpy.data.actions.get(ch.arm.name + 'Action')
        if ad.action is None and ika is not None:
            ad.action = ika
            try:
                if ad.action_slot is None and len(ika.slots):
                    ad.action_slot = ika.slots[0]
            except Exception:
                pass


def go(cam):
    fin(); [fn() for fn in POST]; render_shot(s, cam, SHOT, int(A.get('n', F)) - int(A.get('f0', 1)) + 1, A, f0=int(A.get('f0', 1)))      # n = last frame, f0 = first


def standard(city_on=True, heap=26, props=True):
    daylight(); terrace(coll, props=props)
    if city_on:
        city(coll)
    b = atm_box(coll)
    if heap:
        coins_heap(coll, (-0.12, -0.06), heap, r=0.085, z0=PZ + 0.016, hmax=0.05)
        C.area('winl', (-0.12, -0.05, PZ + 0.17), 0.10, 0.9, color=(1, 0.9, 0.7), target=(-0.12, -0.04, PZ))
    return b


def fill(p, t, size=0.8, e=14):
    C.area('fill', p, size, e, color=(1.0, 0.95, 0.88), target=t)


def world_at(o, f):
    s.frame_set(f); return o.matrix_world.copy()


def fly_src(a, b, hz=4.6):
    """wing-beat loop: ping-pong between raised (174) and lowered (190) wing frames"""
    return lambda f: 182 - 8 * math.cos(2 * math.pi * hz * f / 30)


if SHOT in ('K1', 'K12', 'TH'):       # crow posts the coin (K12: a strip of newspaper) into the slot
    standard(); pap = SHOT == 'K12'; R = 22 if SHOT == 'K1' else 17
    k1, root = reach(coll, SLOT + Vector((-0.004, 0, 0.040 if not pap else 0.066)), LT, 90)
    cr = Crow('crow', coll); cr.place(root, 90)
    kc = kf([(1, 0.30 if not pap else 0.42), (R - 7, k1), (R + 2, k1), (R + 14, 0.12), (F, 0.05)])
    cr.animate(F, REST, bend(kc, neck=kf([(R + 6, (0, 0, 0)), (R + 14, (0, -26, 0)), (F, (0, -30, 0))]), head=kf([(1, (0, 0, 0)), (R + 12, (0, 0, 0)), (R + 18, (16, -14, 0))]), jaw=kf([(R - 1, 5.0), (R + 1, 17.0), (R + 9, 0.0)])))
    e = cr.beak_empty(coll, F)
    if not pap:
        c1 = coin('held', coll); follow(c1, e, coll, (0, -0.013, 0), (0, math.pi / 2, 0)); c2 = coin('free', coll)
    else:
        c1 = paper('held', coll, 0.052, 0.085, seed=3, crumple=0.0035); follow(c1, e, coll, (0, -0.040, 0), (math.pi / 2, math.pi / 2, math.pi / 2)); c2 = paper('free', coll, 0.052, 0.085, seed=3, crumple=0.0035)
    M = world_at(c1, R); vis(c1, None, R); vis(c2, R); loc, q, _ = M.decompose(); e0 = q.to_euler(); c2.rotation_mode = 'QUATERNION'
    tgt = (Euler((math.pi / 2, 0, 0)).to_quaternion() if not pap else q)
    if tgt.dot(q) < 0:
        tgt.negate()
    for f in range(R, F + 1):
        t = (f - R) / 30; u = min(1, t / 0.06); c2.location = (loc.x + (SLOT.x - loc.x) * u, loc.y + (SLOT.y - loc.y) * u, loc.z - 0.5 * (9.81 if not pap else 3.2) * t * t * 1.0 - (0.0 if not pap else 0.3 * t)); c2.rotation_quaternion = q.slerp(tgt, u); c2.keyframe_insert('location', frame=f); c2.keyframe_insert('rotation_quaternion', frame=f)
    set_interp(c2, 'LINEAR')
    fill((0.7, -1.3, 1.9), (0, 0, 1.35), 0.8, 10); hp = Vector((0.02, 0.0, LT + 0.10)); foc = C.focus_empty('fo', SLOT + Vector((-0.02, 0, 0.05))); cam = cam_new(56, dof=foc, fstop=5.0)
    path_cam(cam, 1, F, lambda u: (0.40 - 0.10 * smooth(u) if not pap else -0.10 + 0.12 * u, -0.86 + 0.13 * smooth(u), LT + 0.17 + 0.02 * u), lambda u: (0.035, 0.0, LT + 0.020), shake=0.0016); go(cam)

elif SHOT == 'K2':      # peanuts tumble into the tray, the beak snatches one
    standard(heap=26); tz = PZ + 0.022
    ks = []
    for i, (x, y, f0) in enumerate(((0.085, -0.225, 1), (0.150, -0.205, 3), (0.120, -0.240, 5), (0.172, -0.235, 8), (0.060, -0.215, 10))):
        n = peanut('n%d' % i, coll, sc=1.15, v=i); drop(n, f0 - 6, (0.12 + 0.02 * (i - 2), -0.10, PZ + 0.13), (x, y, tz + 0.009), (0.2 * i, 0.1, 0.9 * i), F=F, slow=0.9, spin=(8, 5, 7)); ks.append(n)
    grab = ks[1]; gp = Vector((0.150, -0.205, tz + 0.012)); G = 27
    k1, root = reach(coll, gp + Vector((0, 0, 0.006)), PZ, 78); cr = Crow('crow', coll); cr.place(root, 78)
    cr.animate(F, REST, bend(kf([(1, 0.35), (12, 0.30), (G - 1, k1), (G + 2, k1), (G + 13, 0.0), (F, 0.0)]), neck=kf([(G + 4, (0, 0, 0)), (G + 14, (0, -18, -8)), (F, (0, -22, -8))]), head=kf([(1, (12, 0, 0)), (G - 6, (0, 0, 0)), (G + 12, (0, 0, 0)), (G + 17, (18, 0, 0))]), jaw=kf([(G - 9, 0.0), (G - 3, 20.0), (G + 1, 7.0)])))
    e = cr.beak_empty(coll, F); h = peanut('held', coll, sc=1.15, v=1); follow(h, e, coll, (0, 0.002, 0), (0, 0, 0.2)); vis(grab, None, G); vis(h, G)
    fill((0.9, -1.2, 1.7), (0.1, -0.2, 1.0), 0.8, 9); foc = C.focus_empty('fo', Vector((0.12, -0.23, tz + 0.02))); cam = cam_new(56, dof=foc, fstop=5.6)
    path_cam(cam, 1, F, lambda u: (0.50 - 0.10 * smooth(u), -0.88 + 0.05 * u, PZ + 0.29 + 0.03 * u), lambda u: (0.075, -0.20, PZ + 0.105 + 0.030 * smooth(max(0, (u - 0.45) / 0.55))), shake=0.0016); go(cam)

elif SHOT == 'K3':      # the boy drops free peanuts into the tray
    standard(heap=0); ch = boy((0.20, -0.74), 180); ch.face(1, 'smile', w=0.8, ramp=1); rb.pose_add(ch, 1, {'Head': (22, 0, 0)}, ramp=1)
    tg = bpy.data.objects.new('tg', None); coll.objects.link(tg)
    for f in range(1, F + 1, 2):
        tg.location = (0.13 + 0.012 * math.sin(f * 0.8), -0.30 + 0.01 * math.cos(f * 0.8), PZ + 0.25); tg.keyframe_insert('location', frame=f)
    rb.ik_hand(ch, 'R', tg, -8, F + 5, ramp=2, wrist=True)
    off = [Vector((0, 0, 0))]

    def aim():
        want = Vector((0.15, -0.315, PZ + 0.235))
        for it in range(9):
            err = ch.bone_world('Bip01 R Hand', 20) - want; print('HAND', it, [round(x, 3) for x in err]); off[0] -= err * 0.8
            for f in range(1, F + 1, 2):
                tg.location = want + off[0] + Vector((0.012 * math.sin(f * 0.8), 0.01 * math.cos(f * 0.8), 0.012 * math.sin(f * 1.1))); tg.keyframe_insert('location', frame=f)
    POST.append(aim)
    for i in range(14):
        n = peanut('n%d' % i, coll, sc=1.1, v=i); x, y = 0.12 + rnd.uniform(-0.072, 0.072), -0.222 + rnd.uniform(-0.038, 0.038)
        L = drop(n, 2 + i * 2.4, (0.13 + rnd.uniform(-0.012, 0.012), -0.255, PZ + 0.185), (x, y, PZ + 0.031 + 0.010 * (i // 6)), (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.2), rnd.uniform(0, 6)), F=F); vis(n, max(1, int(2 + i * 2.4)))
    fill((-1.4, -0.7, 2.2), (0.1, -0.5, 1.3), 1.2, 32); cam = cam_new(36)
    path_cam(cam, 1, F, lambda u: (-0.80 + 0.12 * smooth(u), -0.58 + 0.02 * u, 1.44), lambda u: (0.13, -0.40, 1.20 - 0.05 * u), shake=0.004); go(cam)

elif SHOT == 'K4':      # the crow lands and eats for free
    standard(heap=0); nuts = nuts_heap(coll, (0.12, -0.222, PZ + 0.022), 14, 0.07, 0.036, seed=3); gp = Vector((0.12, -0.215, PZ + 0.052)); L, G = 12, 25
    k1, root = reach(coll, gp, PZ, 80); cr = Crow('crow', coll); p0 = root + Vector((-0.95, -0.25, 0.55))
    for f in range(1, F + 1):
        u = min(1, (f - 1) / (L - 1)); v = 1 - (1 - u) ** 1.8; p = p0.lerp(root, v); p.z = p0.z + (root.z - p0.z) * smooth(u) ; cr.place(p, 80, pitch=-22 * math.sin(math.pi * min(1, u)) , f=f)
    sf = fly_src(0, 0); cr.animate(F, lambda f: sf(f) if f <= L - 2 else min(252, 243 + (f - L + 2) * 1.6) if f < L + 6 else REST(f), bend(kf([(L, 0.0), (G - 1, k1), (G + 1, k1), (G + 9, 0.0)]), jaw=kf([(G - 7, 0.0), (G - 2, 20.0), (G + 1, 7.0)])))
    e = cr.beak_empty(coll, F); h = peanut('held', coll, sc=1.1, v=1); follow(h, e, coll, (0, 0.002, 0), (0, 0, 0.3)); vis(h, G)
    fill((0.9, -1.2, 1.7), (0.1, -0.2, 1.0), 0.8, 9); foc = C.focus_empty('fo', Vector((0.0, -0.22, PZ + 0.12))); cam = cam_new(46, dof=foc, fstop=6.3)
    path_cam(cam, 1, F, lambda u: (0.42, -1.02 + 0.10 * u, PZ + 0.30), lambda u: (-0.01 + 0.04 * u, -0.18, PZ + 0.09 - 0.02 * u), shake=0.003); go(cam)

elif SHOT == 'K5':      # lid slams shut, coins rain down beside the slot
    b = standard(heap=0); lid = b['lid']; nuts_heap(coll, (0.12, 0.0, PZ + 0.03), 10, 0.09, 0.09, seed=4)
    for f in range(1, F + 1):
        u = (f - 1) / 15; a = -108 * (1 - min(1, u) ** 2.2)
        if u > 1:
            a = -7 * abs(math.sin((f - 16) * 0.55)) * math.exp(-(f - 16) / 3.5)
        lid.rotation_euler = (math.radians(a), 0, 0); lid.keyframe_insert('rotation_euler', frame=f)
    for i, (x, y) in enumerate(((0.02, -0.07), (0.145, -0.085), (-0.06, 0.0), (0.075, -0.115), (0.19, -0.02), (-0.13, -0.10), (0.03, -0.015))):
        c = coin('c%d' % i, coll); f0 = 22 + i * 4.6; drop(c, f0, (x + rnd.uniform(-0.05, 0.05), y - 0.03, LT + 0.42), (x, y, LT + 0.0012), (0, 0, rnd.uniform(0, 6)), F=F, spin=(rnd.uniform(8, 16), rnd.uniform(-9, 9), 5), bounces=((0.42, 0), (0.20, 0), (0.08, 0))); vis(c, max(1, int(f0)))
    fill((0.7, -1.3, 1.9), (0, 0, 1.35), 0.8, 10); foc = C.focus_empty('fo', Vector((0.03, -0.09, LT))); cam = cam_new(50, dof=foc, fstop=6.3)
    path_cam(cam, 1, F, lambda u: (-0.42 + 0.22 * smooth(u), -0.98 + 0.16 * smooth(u), LT + 0.26), lambda u: (0.02, -0.02, LT - 0.07 + 0.05 * smooth(u)), shake=0.0025); go(cam)

elif SHOT == 'K6':      # curious peck: the coin skids and tips into the slot by accident
    standard(); P0 = Vector((SLOT.x - 0.052, SLOT.y + 0.002, LT + 0.0012)); H = 20
    for i, (x, y) in enumerate(((0.145, -0.085), (0.02, -0.10), (0.19, -0.02), (-0.13, -0.10), (0.075, -0.125))):
        coin('c%d' % i, coll, (x, y, LT + 0.0012), (0, 0, i * 1.3))
    k1, root = reach(coll, P0 + Vector((-0.017, 0, 0.004)), LT, 88); cr = Crow('crow', coll); cr.place(root, 88)
    for f in range(1, F + 1):
        q = kf([(H - 3, 0.0), (H + 3, 0.022), (H + 12, 0.0)])(f); cr.place(root + Vector((q, 0, 0)), 88, f=f)
    cr.animate(F, REST, bend(kf([(1, 0.45), (8, 0.40), (H - 2, k1), (H + 4, k1 - 0.02), (H + 14, 0.25), (F, 0.2)]), neck=kf([(H + 8, (0, 0, 0)), (H + 14, (24, 0, 0)), (F, (30, 0, 0))]), head=kf([(1, (22, 0, 0)), (H - 7, (22, 0, 0)), (H - 2, (0, 0, 0)), (H + 14, (0, 0, 0)), (H + 18, (22, 0, 0))])))
    c = coin('hero', coll); q0 = Quaternion((1, 0, 0, 0)); q1 = Euler((math.pi / 2, 0, 0)).to_quaternion(); c.rotation_mode = 'QUATERNION'
    for f in range(1, F + 1):
        t = f - H
        if t <= 0:
            p, q = P0, q0
        elif t <= 5:
            u = t / 5; p = P0.lerp(Vector((SLOT.x, SLOT.y, LT + 0.0014)), 1 - (1 - u) ** 1.6); q = q0
        elif t <= 9:
            u = (t - 5) / 4; p = Vector((SLOT.x, SLOT.y, LT + 0.0014 + 0.0165 * math.sin(math.pi / 2 * u))); q = q0.slerp(q1, u)
        else:
            tt = (t - 9) / 30; p = Vector((SLOT.x, SLOT.y, LT + 0.018 - 0.35 * tt - 4.9 * tt * tt)); q = q1
        c.location = p; c.rotation_quaternion = q; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f)
    set_interp(c, 'LINEAR')
    fill((0.7, -1.3, 1.9), (0, 0, 1.35), 0.8, 10); foc = C.focus_empty('fo', SLOT + Vector((-0.03, 0, 0.02))); cam = cam_new(58, dof=foc, fstop=5.6)
    path_cam(cam, 1, F, lambda u: (0.36 - 0.08 * smooth(u), -0.74 + 0.10 * smooth(u), LT + 0.24), lambda u: (0.045, 0.0, LT + 0.005), shake=0.0016); go(cam)

elif SHOT == 'K7':      # cut-away: how the box works
    daylight(0.55); terrace(coll, props=False); atm_box(coll, front=False, sign=False); w = wood('mech', (0.80, 0.62, 0.42)); br = C.mat('brass', (0.80, 0.55, 0.20), rough=0.28, metal=1.0); dk = wood('bwood2', (0.62, 0.42, 0.26))
    for o in list(bpy.data.objects):
        if o.name.startswith('divider'):
            bpy.data.objects.remove(o)
    C.box('dv', (0.012, 0.28, 0.10), (-0.012, 0, PZ + 0.064), dk, coll, bevel=0.002)
    HIT, OPEN = 12, 14; pv = Vector((0.115, 0.03, PZ + 0.165))
    lev = bpy.data.objects.new('lev', None); coll.objects.link(lev); lev.location = pv
    o = C.box('pad', (0.085, 0.07, 0.006), (-0.030, 0, 0), w, coll, bevel=0.001); o.parent = lev; o = C.box('rod', (0.05, 0.010, 0.006), (0.030, 0, 0), br, coll, bevel=0.001); o.parent = lev
    o = C.cyl('piv', 0.008, 0.10, pv, br, coll, verts=24, rot=(math.pi / 2, 0, 0))
    gate = C.box('gate', (0.088, 0.006, 0.075), (0.188, -0.028, PZ + 0.198), br, coll, bevel=0.001)
    C.box('hop_l', (0.006, 0.15, 0.10), (0.142, 0.05, PZ + 0.222), w, coll, bevel=0.001); C.box('hop_b', (0.090, 0.17, 0.006), (0.188, 0.055, PZ + 0.190), w, coll, bevel=0.001, rot=(math.radians(22), 0, 0))
    C.box('ramp', (0.20, 0.27, 0.006), (0.125, -0.030, PZ + 0.068), w, coll, bevel=0.001, rot=(math.radians(20), 0, 0))
    for f in range(1, F + 1):
        k = 0 if f < HIT else min(1, (f - HIT) / 3); back = max(0, min(1, (f - HIT - 24) / 8)); a = k * (1 - back); a += 0.12 * math.sin((f - HIT) * 1.1) * math.exp(-(f - HIT) / 6) if f > HIT + 3 else 0
        lev.rotation_euler = (0, math.radians(-26 * a), 0); lev.keyframe_insert('rotation_euler', frame=f); gate.location.z = PZ + 0.198 + 0.040 * max(0, min(1, a)); gate.keyframe_insert('location', frame=f)
    hero = coin('hero', coll, r=0.0185); q = Euler((math.pi / 2, 0, 0)); bank = Vector((-0.115, -0.05, PZ + 0.062))
    for f in range(1, F + 1):
        if f <= HIT:
            u = f / HIT; key(hero, f, (0.095 - 0.005 * u, 0.02, PZ + BH + 0.03 + (0.190 - BH - 0.03) * u ** 1.7), (math.pi / 2, 0.8 * u, 0))
        elif f <= HIT + 7:
            u = (f - HIT) / 7; key(hero, f, (0.090 - 0.085 * u ** 1.6, 0.01 - 0.02 * u, PZ + 0.190 - 0.030 * u), (math.pi / 2 * (1 - u) , -0.45 * u + 0.8 * (1 - u), 0))
        else:
            break
    st = Vector((0.005, -0.01, PZ + 0.160)); h2 = drop(hero, HIT + 7, st, bank, (0.12, 0.2, 1), F=F, arc=0.25, spin=(3, 9, 2)); print('LAND', h2)
    coins_heap(coll, (-0.125, 0.0), 46, r=0.095, z0=PZ + 0.016, hmax=0.045)
    for i in range(16):                                       # peanuts: hopper -> ramp -> tray
        n = peanut('n%d' % i, coll, sc=1.05, v=i); go_ = i < 8; h = Vector((0.160 + 0.056 * rnd.random(), 0.0 + 0.10 * rnd.random() if not go_ else -0.012 + 0.010 * i * 0.9, PZ + 0.205 + 0.016 * (i % 4))); r0 = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6)))
        if not go_:
            key(n, 1, h, r0); continue
        S0 = OPEN + 1 + i * 1.3; rx = 0.075 + 0.10 * rnd.random(); tr = Vector((rx, -0.222 + rnd.uniform(-0.035, 0.035), PZ + 0.032 + 0.008 * (i // 5)))
        for f in range(1, F + 1):
            t = f - S0
            if t <= 0:
                p = h; a = 0
            elif t <= 6:
                u = t / 6; p = h.lerp(Vector((h.x - 0.02, -0.055, PZ + 0.080)), u); p.z = h.z + (PZ + 0.080 - h.z) * u ** 1.8; a = u * 3
            elif t <= 14:
                u = (t - 6) / 8; p = Vector((h.x - 0.02, -0.055, PZ + 0.080)).lerp(tr, u); p.z = PZ + 0.080 + (tr.z - PZ - 0.080) * u ** 1.1 + 0.012 * abs(math.sin(u * 6.28)) * (1 - u); a = 3 + u * 4
            else:
                p = tr; a = 7
            key(n, f, p, r0 + Vector((a * 1.2, a * 0.2, a * 0.35)))
        set_interp(n, 'LINEAR')
    for p, e_, sz in (((0.0, -0.75, PZ + 0.42), 7, 0.5), ((-0.12, -0.02, PZ + 0.26), 0.8, 0.1), ((0.06, -0.10, PZ + 0.27), 0.8, 0.08)):
        C.area('in', p, sz, e_, color=(1, 0.92, 0.78), target=(0.03, 0, PZ + 0.10))
    cam = cam_new(58); path_cam(cam, 1, F, lambda u: (0.10 - 0.06 * smooth(u), -1.02 + 0.13 * smooth(u), PZ + 0.27 - 0.03 * u), lambda u: (0.02, -0.02, PZ + 0.125 - 0.030 * smooth(u)), shake=0.0012); go(cam)

elif SHOT == 'K8':      # close portrait: it has understood
    standard(heap=0); cr = Crow('crow', coll, subdiv=2); cr.place((-0.03, 0.0, LT), 38)
    N_ = kf([(1, (0, -8, 0)), (10, (0, -8, 0)), (13, (34, -2, 0)), (30, (34, -2, 0)), (33, (-30, 6, -4)), (49, (-30, 6, -4)), (52, (0, 4, -10)), (F, (0, 2, -8))])
    cr.animate(F, REST, bend(kf([(1, 0.05), (F, 0.05)]), neck=N_, head=kf([(10, (0, 0, 0)), (13, (10, 0, 0)), (30, (10, 0, 0)), (33, (-8, 0, 0)), (49, (-8, 0, 0)), (52, (0, 0, -6))]), jaw=kf([(54, 0.0), (58, 24.0), (63, 4.0), (66, 22.0), (72, 0.0)])))
    hp = cr.headp(5); fill(hp + Vector((0.5, -0.9, 0.25)), hp, 0.5, 13); foc = C.focus_empty('fo', hp + Vector((0.03, -0.04, 0))); cam = cam_new(95, dof=foc, fstop=4.5)
    path_cam(cam, 1, F, lambda u: hp + Vector((0.10 - 0.05 * u, -0.92 + 0.20 * smooth(u), 0.05)), lambda u: hp + Vector((0.030, 0, -0.030 + 0.01 * u)), shake=0.0012); go(cam)

elif SHOT == 'K9':      # street level: it finds a coin on the road by itself
    daylight(0.85, sun_rot=(50, 0, -25)); C.plane('rd', 80, 80, (0, 0, 0), pbr('road2', 'asphalt_02', scale=0.8, tint=(0.95, 0.9, 0.84), bump=0.8), coll)
    C.box('kerb', (60, 0.22, 0.16), (0, 2.6, 0.08), pbr('kerb', 'dirty_concrete', scale=0.8, bump=0.6), coll, bevel=0.015); C.box('pave', (60, 1.8, 0.14), (0, 3.6, 0.07), pbr('pv', 'concrete_floor_worn_001', scale=0.5), coll)
    C.box('w1', (60, 0.3, 4.4), (0, 4.7, 2.2), plaster(2), coll); C.box('w1d', (60, 0.34, 1.0), (0, 4.69, 0.5), plaster(1), coll)
    for i in range(4):
        x = -4.6 + i * 3.1; C.box('sh%d' % i, (2.3, 0.1, 2.4), (x, 4.53, 1.25), C.mat('shut%d' % i, ((0.12, 0.30, 0.42), (0.45, 0.10, 0.08), (0.16, 0.36, 0.20), (0.5, 0.36, 0.08))[i], rough=0.5), coll)
        for q in range(14):
            C.box('sl', (2.3, 0.02, 0.02), (x, 4.47, 0.2 + q * 0.165), C.mat('shl', (0.05, 0.05, 0.05)), coll)
    scatter('wooden_crate_01', coll, [(1.25, 3.2, 0.14, 1.0, 0.3), (1.35, 3.25, 0.62, 0.9, 0.9), (-1.7, 3.3, 0.14, 1.0, 1.2)]); scatter('old_tyre', coll, [(0.35, 3.3, 0.14, 1.0, 0.5)]); scatter('shrub_02', coll, [(-0.7, 4.2, 0.14, 0.9, 1.0), (2.4, 4.1, 0.14, 1.2, 2.0)])
    from mathutils import noise as nz
    for i in range(60):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0.2, 3); scatter_r = rnd.uniform(0.003, 0.009); o = C.sphere('peb', scatter_r, (r * math.cos(a), r * math.sin(a), scatter_r * 0.3), pbr('road2', 'asphalt_02'), coll)
    cp = Vector((0.0, -0.05, 0.0022)); ck = coin('ck', coll, cp, (0.05, 0.03, 0.4), r=0.0175); H1 = [(1, 0.62), (12, 0.30), (24, 0.0)]; G = 36
    k1, root = reach(coll, cp + Vector((0.0, 0.012, 0.004)), 0.0, 12); cr = Crow('crow', coll, subdiv=2); d = Euler((0, 0, math.radians(12))).to_matrix() @ Vector((0, 1, 0))
    for f in range(1, F + 1):
        if f <= 24:
            h = (f - 1) / 11.5; i = min(1, int(h)); u = min(1, (h - i) / 0.62); dd = 0.62 - 0.31 * (i + smooth(u)); z = 0.075 * math.sin(math.pi * u)
        else:
            dd, z = 0, 0
        cr.place(root + d * dd + Vector((0, 0, z)), 12, pitch=6 * (z / 0.075), f=f)
    cr.animate(F, REST, bend(kf([(1, 0.15), (23, 0.15), (G - 1, k1), (G + 2, k1), (G + 12, 0.0), (F, 0.0)]), neck=kf([(G + 6, (0, 0, 0)), (G + 13, (0, 24, -6)), (F, (0, 26, -6))]), head=kf([(1, (0, 0, 0)), (24, (0, 0, 0)), (27, (24, 0, 0)), (31, (0, 0, 0))]), jaw=kf([(G - 7, 0.0), (G - 2, 18.0), (G + 1, 6.0)])))
    e = cr.beak_empty(coll, F); h = coin('held', coll, r=0.0175); follow(h, e, coll, (0, -0.012, 0), (0, math.pi / 2, 0)); vis(ck, None, G); vis(h, G)
    fill((-0.7, -1.0, 0.8), (0, 0.1, 0.12), 0.7, 5); foc = C.focus_empty('fo', Vector((0, 0.02, 0.06))); cam = cam_new(56, dof=foc, fstop=5.0)
    path_cam(cam, 1, F, lambda u: (-0.20 + 0.06 * u, -0.60 - 0.02 * u, 0.075 + 0.05 * u), lambda u: (0.01, 0.10, 0.060), shake=0.002); go(cam)

elif SHOT == 'K10':     # flying home over the roofs, coin in the beak
    daylight(0.85); city(coll, rows=5, xr=(-46, 60), y0=13); cr = Crow('crow', coll, subdiv=2); V = 7.5
    for f in range(1, F + 1):
        t = (f - 1) / 30; cr.place((-4 + V * t, 6.0, 1.6 + 0.05 * math.sin(2 * math.pi * 3.8 * t + 2) - 0.5 * t), 90, pitch=2, roll=5 * math.sin(2.2 * t), f=f)
    cr.animate(F, fly_src(0, 0, 3.8), bend(lambda f: 0.0)); e = cr.beak_empty(coll, F); h = coin('held', coll, r=0.019); follow(h, e, coll, (0, -0.013, 0), (0, math.pi / 2, 0))
    foc = bpy.data.objects.new('fo', None); coll.objects.link(foc); foc.parent = cr.root; cam = cam_new(38, dof=foc, fstop=8)
    p = lambda u: Vector((-4 + V * u * (F - 1) / 30, 6.0, 1.6 - 0.2 * u * (F - 1) / 30))
    path_cam(cam, 1, F, lambda u: p(u) + Vector((0.95 - 0.35 * u, -1.05, 0.30 - 0.12 * u)), lambda u: p(u) + Vector((0.03, 0, 0.06)), shake=0.012); go(cam)

elif SHOT == 'K11':     # the whole gang lines up
    standard(heap=40); nuts_heap(coll, (0.12, -0.222, PZ + 0.022), 6, 0.07, 0.036, seed=5); wire = C.mat('wirem', (0.02, 0.02, 0.02), rough=0.6); wz = PZ + 0.80
    bar('w1', (-9, 0.75, wz), (9, 0.75, wz), 0.014, wire, coll); bar('w2', (-9, 1.15, wz + 0.36), (9, 1.15, wz + 0.36), 0.014, wire, coll)
    pos = [((-0.04, 0.0, LT), 25), ((-0.62, -0.08, PZ), 30), ((-0.98, -0.02, PZ), 20), ((0.50, -0.08, PZ), -20), ((0.86, 0.0, PZ), -32), ((-1.36, -0.06, PZ), 40), ((1.24, -0.05, PZ), -38)] + [((x, 0.75, wz + 0.006), rnd.uniform(-35, 35)) for x in (-1.05, -0.62, -0.2, 0.36, 0.78, 1.2)] + [((x, 1.15, wz + 0.366), rnd.uniform(-35, 35)) for x in (-1.25, -0.5, 0.12, 0.65, 1.35)]
    B_ = 20
    for i, (p, y) in enumerate(pos):
        cr = Crow('g%d' % i, coll, subdiv=1 if i < 5 else 0); cr.place(p, y + rnd.uniform(-10, 10)); a, b2 = rnd.uniform(-35, 35), rnd.uniform(-20, 20); t0 = B_ + rnd.randint(0, 4); off = rnd.randint(0, 9)
        s2 = 28 * rnd.choice((-1, 1)); cr.animate(F, lambda f, off=off: REST(f + off), bend(kf([(1, rnd.uniform(0, 0.3)), (t0, rnd.uniform(0, 0.2)), (t0 + 4, 0.02)]), neck=kf([(1, (0, a, 0)), (8 + i % 5, (0, a, 0)), (11 + i % 5, (b2, a * 0.4, 0)), (t0, (b2, a * 0.4, 0)), (t0 + 4, (0, -y * 0.75, 0)), (t0 + 16, (0, -y * 0.75, 0)), (t0 + 20, (s2, -y * 0.75, 0))]))); 
        if i < 9:
            e = cr.beak_empty(coll, F); h = coin('h%d' % i, coll, r=0.0175); follow(h, e, coll, (0, -0.012, 0), (0, math.pi / 2, 0))
    fill((0.5, -2.2, 2.2), (0, 0, 1.4), 1.4, 26); cam = cam_new(33); path_cam(cam, 1, F, lambda u: (0.10 - 0.10 * smooth(u), -1.05 - 0.62 * smooth(min(1, u * 1.25)), 1.42 + 0.05 * u), lambda u: (0.0, 0.2, 1.26 + 0.18 * smooth(min(1, u * 1.25))), shake=0.004); go(cam)

elif SHOT == 'K13':     # the boy opens the lid: nothing but newspaper
    b = standard(heap=0); lid = b['lid']; ch = boy((0.02, -0.62), 180, clip='m_idle_neutral_01'); ch.face(1, 'smile', w=0.6, ramp=1); ch.face(16, 'shock', w=1.0, ramp=5); rb.pose_add(ch, 1, {'Head': (24, 0, 0)}, ramp=1); rb.pose_add(ch, 24, {'Head': (24, 0, 0)}, ramp=1); rb.pose_add(ch, 32, {'Head': (2, 0, -10)}, ramp=1)
    for f in range(1, F + 1):
        u = min(1, (f - 1) / 12); lid.rotation_euler = (math.radians(-22 - 138 * (1 - (1 - u) ** 2)), 0, 0); lid.keyframe_insert('rotation_euler', frame=f)
    from mathutils import noise as nz
    for i in range(46):
        q = i / 46; p = paper('p%d' % i, coll, rnd.uniform(0.06, 0.12), rnd.uniform(0.05, 0.09), seed=i, crumple=0.010, uvr=(lambda a, b: (a, b, a + 0.45, b + 0.3))(rnd.uniform(0, 0.5), rnd.uniform(0, 0.65)))
        p.location = (rnd.uniform(-0.19, 0.19), rnd.uniform(-0.11, 0.11), PZ + 0.17 + 0.115 * q); p.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6.28))
    for i in range(3):
        p = paper('fp%d' % i, coll, 0.09, 0.06, seed=60 + i, crumple=0.010); drop(p, 10 + i * 3, (-0.1 + 0.1 * i, 0.05, LT + 0.02), (-0.36 + 0.06 * i, -0.12 + 0.05 * i, PZ + 0.012), (0.1, 0.1, i), F=F, slow=0.42, arc=1.3 + 0.2 * i, spin=(4, 3, 3), bounces=((0.05, 0),)); vis(p, 10 + i * 3)
    hp = ch.bone_world('Bip01 Head', 20); fill((-0.9, 0.9, 2.3), hp, 1.0, 34); cam = cam_new(46)
    path_cam(cam, 1, F, lambda u: (-0.46 + 0.08 * smooth(u), 0.98 - 0.06 * u, 1.90 + 0.02 * u), lambda u: (0.01, -0.36, 1.37 + 0.06 * u), shake=0.004); go(cam)

elif SHOT == 'K14':     # 2018 study illustration: a crow tears card to size, posts it into a machine
    kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky', strength=0.22, rot=20); wl = C.mat('labw', (0.42, 0.50, 0.52), rough=0.8)
    C.box('tb', (3, 1.6, 0.05), (0, 0.2, -0.025), pbr('labt', 'plywood', scale=1.2, tint=(0.98, 0.92, 0.84), bump=0.15), coll, bevel=0.004); C.box('bk', (8, 0.1, 5), (0, 2.6, 1.0), wl, coll); C.box('fl', (8, 8, 0.1), (0, 0, -0.95), wl, coll)
    C.area('k', (-1.1, -1.2, 1.7), 0.9, 46, color=(1, 0.95, 0.88), target=(0, 0, 0.1)); C.area('r', (1.5, 1.1, 1.4), 0.7, 30, color=(0.75, 0.86, 1), target=(0, 0, 0.1)); C.area('bg', (0, 1.4, 1.9), 1.6, 40, target=(0, 2.6, 0.7))
    mw = C.mat('mwh', (0.85, 0.86, 0.86), rough=0.35); mb = C.mat('mbl', (0.03, 0.03, 0.035), rough=0.5); X0 = 0.30     # simple white machine with a slot and a food cup
    C.box('m1', (0.22, 0.20, 0.24), (X0 + 0.11, 0.06, 0.12), mw, coll, bevel=0.012); C.box('m2', (0.024, 0.075, 0.010), (X0 - 0.0045, 0.02, 0.115), mb, coll); C.box('m2b', (0.020, 0.095, 0.034), (X0 - 0.004, 0.02, 0.115), C.mat('mor', (0.9, 0.42, 0.05), rough=0.4), coll, bevel=0.001); C.cyl('cup', 0.035, 0.016, (X0 - 0.05, -0.075, 0.008), mw, coll, verts=40)
    T0, T1, RL, PO = 12, 52, 58, 88                                  # tear start, tear end, turn, post
    cw = C.mat('card', (0.88, 0.86, 0.80), rough=0.8); W0, H0, SW = 0.17, 0.125, 0.042; O = Vector((-0.02, -0.03, 0.0012)); 
    yaw = 90; k1, root = reach(coll, O + Vector((-W0 / 2 + 0.012, H0 / 2 - SW / 2 - 0.0, 0.006)), 0.0, 90); root0 = root.copy()
    cr = Crow('crow', coll, subdiv=2)
    # crow stands left of the card, bends, grips the near corner and pulls back/up in jerks; then turns up and posts the strip
    pull = lambda f: 0 if f < T0 else min(1, (f - T0) / (T1 - T0) + 0.03 * math.sin((f - T0) * 0.75))
    k2, root2 = reach(coll, Vector((X0 - 0.030, 0.02, 0.118)), 0.0, 90)
    KC = kf([(1, k1), (T0, k1), (T1, k1 - 0.52), (RL, 0.12), (PO - 12, k2), (PO + 4, k2), (PO + 14, 0.0), (F, 0.0)])
    for f in range(1, F + 1):
        back = 0.075 * smooth(max(0, min(1, pull(f)))); u = smooth(max(0, min(1, (f - RL) / (PO - 8 - RL)))); p = (root0 - Vector((back, 0, 0))).lerp(root2, u); hop = abs(math.sin(u * math.pi * 3)) * 0.022 if 0 < u < 1 else 0; cr.place(p + Vector((0, 0, hop)), 90, pitch=-5 * math.sin(math.pi * max(0, min(1, pull(f)))), f=f)
    cr.animate(F, REST, bend(KC, neck=lambda f: (0, 3.0 * math.sin(f * 0.8) if T0 < f < T1 else 0, 0), head=kf([(RL - 2, (0, 0, 0)), (RL + 3, (18, 0, 0)), (RL + 12, (18, 0, 0)), (PO - 14, (0, 0, 0)), (PO + 12, (0, 0, 0)), (PO + 17, (22, -10, 0))]), jaw=kf([(1, 5.0), (PO, 5.0), (PO + 3, 18.0), (PO + 12, 0.0)])))
    e = cr.beak_empty(coll, F, back=0.006)
    bm = bmesh.new(); rows = 40                                     # main sheet with a ragged upper edge
    rag = lambda x: 0.0011 * math.sin(x * 900) + 0.0009 * math.sin(x * 2300 + 1); ys = H0 / 2 - SW
    a = [(bm.verts.new((-W0 / 2 + W0 * i / rows, -H0 / 2, 0)), bm.verts.new((-W0 / 2 + W0 * i / rows, ys + rag(W0 * i / rows), 0))) for i in range(rows + 1)]
    for p, q in zip(a, a[1:]):
        bm.faces.new((p[0], q[0], q[1], p[1]))
    sh = mesh_obj('sheet', bm, [cw], coll); sh.location = O; sh.modifiers.new('t', 'SOLIDIFY').thickness = 0.0007
    N, M_ = 40, 4; bm = bmesh.new(); V = [[bm.verts.new((-W0 / 2 + W0 * i / N, ys + rag(W0 * i / N) * (1 if j == 0 else 0) + SW * j / M_, 0)) for j in range(M_ + 1)] for i in range(N + 1)]
    for i in range(N):
        for j in range(M_):
            bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
    st = mesh_obj('strip', bm, [cw], coll, True); st.modifiers.new('t', 'SOLIDIFY').thickness = 0.0007; base = [v.co.copy() for v in st.data.vertices]; st.shape_key_add(name='Basis')
    ym = ys + SW / 2; prev = None
    for f in range(1, F + 1):                                       # strip bends along a quadratic curve from the beak to the moving tear point
        s.frame_set(f); g = e.matrix_world.translation.copy(); u = max(0, min(1, pull(f))); xt = -W0 / 2 + W0 * u; tp = O + Vector((xt, ym, 0)); free = W0 * u; sk = st.shape_key_add(name='f%d' % f)
        done = f >= T1; dirb = (e.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        for i, co in enumerate(base):
            x = co.x + W0 / 2; dy = co.y - ym
            if not done:
                if x >= free or free < 0.004:
                    sk.data[i].co = O + co; continue
                w1 = x / free; P0, P2 = g, tp; mid = (P0 + P2) / 2; chord = (P2 - P0).length; bulge = math.sqrt(max(0.0, free ** 2 - chord ** 2)) * 0.45; P1 = mid + Vector((0.01, 0, bulge + 0.004)); pt = P0 * (1 - w1) ** 2 + P1 * 2 * w1 * (1 - w1) + P2 * w1 ** 2; sk.data[i].co = pt + Vector((0, dy, 0))
            else:
                r = min(1, (f - T1) / 8); L_ = x * (1 - 0.0); d = dirb.lerp(Vector((0, 0, -1)), 0.0); fold = min(x, W0 - x) if False else x
                sag = Vector((0.10, 0, -1)).normalized(); hang = g + (dirb * (1 - math.exp(-x * 14)) / 14 * 1.0 + sag * (x - (1 - math.exp(-x * 14)) / 14)) ; hang.x += 0.006 * math.sin(f * 0.6) * (x / W0); pst = g + dirb * x
                m2 = smooth(max(0, min(1, (f - (PO - 16)) / 10))); tgt = hang.lerp(g + Vector((1, 0, 0)) * x * 0.62 + Vector((0, 0, -0.10 * x)), m2); w1 = x / W0
                P0, P2 = g, O + Vector((W0 / 2, ym, 0.0)); mid = (P0 + P2) / 2; chord = (P2 - P0).length; bulge = math.sqrt(max(0.0, W0 ** 2 - chord ** 2)) * 0.45; P1 = mid + Vector((0.01, 0, bulge + 0.004)); old = P0 * (1 - w1) ** 2 + P1 * 2 * w1 * (1 - w1) + P2 * w1 ** 2
                q_ = old.lerp(tgt, smooth(r)); q_.z = max(q_.z, 0.002)
                if f > PO:
                    q_ += Vector((min(0.24, (f - PO) * 0.022), 0, 0)) + (gpo - g)
                sk.data[i].co = q_ + Vector((0, dy, 0))
        if f == PO:
            gpo = g.copy()
        for ff, vv in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
            sk.value = vv; sk.keyframe_insert('value', frame=ff)
    for i in range(4):
        n = peanut('tr%d' % i, coll, sc=0.6, v=i); f0 = PO + 10 + i * 2; drop(n, f0, (X0 - 0.01, -0.07, 0.085), (X0 - 0.052 + 0.016 * math.cos(i * 1.7), -0.076 + 0.016 * math.sin(i * 1.7), 0.022), (0, 0.1, i), F=F, spin=(5, 5, 3)); vis(n, f0)
    C.box('chu', (0.03, 0.03, 0.02), (X0 + 0.005, -0.045, 0.095), mw, coll, bevel=0.003)
    foc = bpy.data.objects.new('fo', None); coll.objects.link(foc); fo = kf([(1, (-0.05, 0.0, 0.05)), (RL, (-0.04, 0.0, 0.08)), (PO - 6, (0.2, 0.0, 0.12)), (F, (0.2, 0, 0.12))])
    for f in range(1, F + 1, 3):
        foc.location = fo(f); foc.keyframe_insert('location', frame=f)
    cam = cam_new(58, dof=foc, fstop=8.0); cx = kf([(1, 0.0), (RL - 4, 0.02), (PO - 8, 0.17), (F, 0.19)])
    path_cam(cam, 1, F, lambda u: (cx(1 + u * (F - 1)) - 0.10 - 0.10 * u, -0.98 + 0.05 * u, 0.36 - 0.05 * u), lambda u: (cx(1 + u * (F - 1)) - 0.045, 0.0, 0.060 + 0.02 * u), shake=0.0014); go(cam)

elif SHOT == 'K15':     # nose to nose with the camera, coin in the beak, then back to the slot (loop)
    standard(heap=26); cr = Crow('crow', coll, subdiv=2); R0 = Vector((-0.03, -0.02, LT)); cr.place(R0, 24)
    cr.animate(F, REST, bend(kf([(1, 0.25), (12, 0.10), (F - 22, 0.10), (F - 10, 0.16)]), neck=kf([(1, (0, 0, 0)), (14, (0, 0, -4)), (17, (36, 0, -4)), (36, (36, 0, -4)), (40, (-34, 0, -4)), (58, (-34, 0, -4)), (62, (0, 6, 0)), (F, (0, 10, 0))]), head=kf([(14, (0, 0, 0)), (17, (12, 0, 0)), (36, (12, 0, 0)), (40, (-12, 0, 0)), (58, (-12, 0, 0)), (62, (0, 0, 0))])))
    for f in range(1, F + 1):
        cr.place(R0 + Vector((0, -0.055 * kf([(1, 0.0), (13, 1.0), (F - 18, 1.0), (F - 8, 0.2)])(f), 0)), 24, pitch=6 * kf([(1, 0.0), (13, 1.0), (F - 18, 1.0), (F - 8, 0.0)])(f), f=f)
    e = cr.beak_empty(coll, F); h = coin('held', coll); follow(h, e, coll, (0, -0.013, 0), (0, math.pi / 2, 0)); hp = cr.headp(20)
    fill(hp + Vector((0.4, -0.9, 0.3)), hp, 0.5, 13); foc = C.focus_empty('fo', hp + Vector((0, -0.05, 0))); cam = cam_new(74, dof=foc, fstop=6.3)
    path_cam(cam, 1, F, lambda u: hp + Vector((0.05, -0.62 + 0.10 * smooth(u), 0.01)), lambda u: hp + Vector((0.030, 0, -0.045)), shake=0.0014); go(cam)
