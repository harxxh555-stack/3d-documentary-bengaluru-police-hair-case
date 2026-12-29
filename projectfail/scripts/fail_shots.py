"""PAHAAD PAR BRAKE FAIL: Maybach GLS 600 + Maybach sedan vs the see-through normal car.
usage: PYTHONHASHSEED=0 python3 fail_shots.py -- shot=H1 [res=..] [spp=..] [probe] [pq=..] [out=..]"""
import sys
sys.path.insert(0, '/home/user/projectfail/scripts')
from fail_base import *

UP2, LO2 = (0.012, 0.012, 0.014), (0.40, 0.41, 0.43)                    # sedan two-tone: black over silver
at = lambda t: (t - ST[SHOT]) * FPS + 1                                    # reel time -> frame of this shot
DAYX = dict(body=(0.010, 0.17, 0.95), e=1.05, a0=0.52, hot=2.2, gloss=1.0)      # see-through car in daylight: deeper blue, less clear
SUN_B, SUN_F = (-46, 0, 48), (-47, 0, -66)                                # sun for views from behind / from the front

if SHOT in ('H1', 'E3'):      # both Maybachs plunge towards the bend, brake lights on, nothing happens  (E3 = drone, ends exactly on H1's first frame)
    E_ = SHOT == 'E3'; day_m(0.95, 4.4, SUN_B); rd = ghat(coll, s0=-70 if E_ else -24, s1=110); G = gls_car(coll, cabin=True); M = maybach_car(coll, up=UP2, lo=LO2); gls_lights(13.0); v = 25 / 30; o_ = (NC if E_ else 1); g = lambda f: f - o_ + (1 if not E_ else 0)
    GS, MS = (lambda f: 6.0 + v * g(f)), (lambda f: 9.6 + v * 1.02 * g(f)); GV = lambda f: 1.95 + 0.10 * math.sin(g(f) * 0.22)
    drive_road(G, rd, F, GS, GV, pitch=lambda f: -0.8, roll=lambda f: 1.3 * math.sin(g(f) * 0.35)); drive_road(M, rd, F, MS, lambda f: -1.55 - 0.08 * math.sin(g(f) * 0.2 + 1), pitch=lambda f: -0.6, roll=lambda f: 0.8 * math.sin(g(f) * 0.3 + 2)); cam = cam_new(26)
    P1 = lambda f, u: (GS(f) - 5.5 - 0.5 * u, 0.40 - 0.35 * u, 2.45 + 1.05 * sm(u)); T1 = lambda f, u: (GS(f) + 3.4 + 2.6 * u, 1.05 - 0.25 * u, 0.10 - 0.55 * u)
    if not E_:
        cam_on(cam, lambda u: rd.p(*P1(fr(u), u)), lambda u: rd.p(*T1(fr(u), u)), shake=0.03, roll=lambda u: -5 + 7 * u); go(cam)
    else:                                                                    # w = 1 at the cut frame: identical to H1 frame 1
        w = lambda u: sm(min(1.0, (fr(u) - 1) / (NC - 1))); a_ = lambda u: tuple(x + d * (1 - w(u)) for x, d in zip(P1(fr(u), 0), (-8.0, 5.9, 7.8))); b_ = lambda u: tuple(x + d * (1 - w(u)) for x, d in zip(T1(fr(u), 0), (-5.0, 0, 0)))
        cam_on(cam, lambda u: rd.p(*a_(u)), lambda u: rd.p(*b_(u)), shake=0.03, roll=lambda u: 6 - 11 * w(u)); go(cam)

elif SHOT == 'H4':     # the normal car spins towards the edge: high chase camera from behind
    day_m(0.9, 4.6, (-47, 0, 30)); es = spin_path(999)[0]; rd = ghat(coll, s0=-60, s1=80, gap=(es, 3.4)); R = solid(xray_car(coll, **DAYX)); R['lever'].rotation_euler = (0, -math.radians(42), 0); spin_car(R, rd); cam = cam_new(24); sp = lambda f: spin_path(f)
    for sd in (-1, 1):
        skid('sk%d' % sd, rear_pts(rd, sd), 2, 46, w=0.20, a=0.95); smoke(cam, rear_pts(rd, sd, h=0.12), 1, F - 1, per=2.2, s0=0.45, s1=2.3, life=26, alpha=0.62, seed=4 + sd, up=0.7, spread=0.7)
    lag = lambda f: sp(f - 2)[0] * 0.65 + (6.0 + 9.2 * min(1.0, f / 40)) * 0.35
    cam_on(cam, lambda u: rd.p(lag(fr(u)) - 3.9 + 0.8 * u, -0.6 + 0.8 * u, 2.7 + 0.6 * sm(u)), lambda u: rd.p(sp(fr(u))[0] + 0.35, sp(fr(u))[1] * 0.92, 0.30), shake=0.03, roll=lambda u: 6 - 12 * sm(u), hits=[(5, 0.06), (24, 0.05)]); go(cam)

elif SHOT == 'M1':     # the GLS glides in: chrome wheel -> grille
    day_m(0.95, 4.6, SUN_F); rd = ghat(coll, s0=-60, s1=110); G = gls_car(coll); v = 17 / 30; GS = lambda f: 2.0 + v * f; drive_road(G, rd, F, GS, lambda f: 1.55); d_ = gls_driver(G)
    k = track_keys({0.0: (1.05, 2.12, 0.52), 0.40: (3.45, 2.22, 0.62), 1.0: (4.85, 0.90, 0.84)}); t = track_keys({0.0: (1.68, 0.3, 0.56), 0.40: (1.75, 0.1, 0.78), 1.0: (2.0, 0.0, 0.93)}); q = lambda u: sm(u) * 0.6 + u * 0.4; cam = cam_new(26); cam_on(cam, lambda u: cpt(rd, GS(fr(u)), 1.55, 0, k(q(u))), lambda u: cpt(rd, GS(fr(u)), 1.55, 0, t(q(u))), shake=0.012, roll=lambda u: -7 + 7 * sm(u)); go(cam)

elif SHOT == 'M2':     # ...and stops dead straight at the edge of the bend; the sedan stops just as straight behind it
    day_m(0.95, 4.6, SUN_F); rd = ghat(coll, s0=-60, s1=70, gap=(34.5, 3.4)); G = gls_car(coll); M = maybach_car(coll, up=UP2, lo=LO2); fs = 17; GS = stop_path(29.3, 9.5, fs); MS = stop_path(23.2, 9.0, fs + 5); drive_road(G, rd, F, GS, lambda f: 1.75, yaw=lambda f: 0.0, pitch=dive(fs, 2.9)); drive_road(M, rd, F, MS, lambda f: -1.60, yaw=lambda f: 0.0, pitch=dive(fs + 5, 2.4)); gls_driver(G); cam = cam_new(30)
    for sd in (-1, 1):                                                          # a little dust, no smoke: nothing is locked
        smoke(cam, lambda f, sd=sd: cpt(rd, GS(f), 1.75, 0, (1.5, sd * 0.85, 0.06)), -2, fs, per=0.7, s0=0.25, s1=1.3, life=18, alpha=0.20, seed=8 + sd, up=0.5, spread=0.4, mat=smoke_mat('dst', (0.78, 0.70, 0.60), (0.50, 0.44, 0.38)))
    ce = 29.3 + 2.6; cam_on(cam, lambda u: rd.p(ce + 3.3 - 1.0 * sm(u), 1.05 - 0.75 * u, 0.62 + 0.22 * u), lambda u: rd.p(ce - 1.0, lerp(1.35, 1.22, u), 0.80), shake=0.008, roll=lambda u: 4 - 4 * u, hits=[(fs, 0.04)]); go(cam)

elif SHOT == 'R1':     # why: lever -> cable -> ONLY the rear wheels
    v = 9 / 30; g1, g2 = at(WT['hb2'] + .08), at(WT['pichhle']); xspace(lambda f: v * f); R = xray_car(coll, body=(0.05, 0.33, 1.0), e=0.85, a0=0.09, gloss=0.25); sp = [0, 0]; blu, red = (0.10, 0.44, 1.0), (1.0, 0.020, 0.004); lg = lambda f: sm((f - g1 + 2) / 4)
    for f in range(-1, F + 3):
        sp[0] += v / R['r']; sp[1] += v / R['r'] * max(0, 1 - max(0, f - g2) / 4); wheels(R, f, sp[0], sp[1]); a = 8 + 40 * pb(f, g1 - 2, 4, 0.2); R['lever'].rotation_euler = (0, -math.radians(a), 0); R['lever'].keyframe_insert('rotation_euler', frame=f); R['susp'].rotation_euler = (0, math.radians(1.3) * sm((f - g2) / 5), 0); R['susp'].keyframe_insert('rotation_euler', frame=f)
    [lin(w) for w in R['wheels']]; h2 = bpy.data.materials['xc_hot2']; h2c = (1.0, .16, .03)
    for m, c1, e0, e1 in ((R['hot'], red, 1.25, 2.1), (h2, h2c, 1.55, 2.4)):
        c0 = blu if m is R['hot'] else (0.70, 0.93, 1.0); n = ecol(m); keyed(n, 0, lambda f: tuple(lerp(a, b, sm((f - g2) / 5)) for a, b in zip(c0, c1))); keyed(n, 1, lambda f: lerp(e0, e1, sm((f - g2) / 5)) * (1 + 0.30 * math.sin((f - g2) * 0.55) * sm((f - g2) / 5)))
    ecol(bpy.data.materials['xc_tail']).inputs[1].default_value = 0.30; cn = ecol(R['cable']); keyed(cn, 1, lambda f: 1.3 + 2.2 * lg(f) * (0.75 + 0.25 * math.sin(f * 0.6)))
    bl = lathe('pul', [(-.018, 0), (-.018, .030), (0, .036), (.018, .030), (.018, 0)], emit_mat('pul', (1.0, .62, .12), 5.5), coll); cp = track_keys({0.0: (-.13, 0, .45), .25: (-.55, 0, .285), .55: (-.88, .05, .285), .78: (-1.16, .44, .30), 1.0: (HRA, .62, HR_)}); bl2 = bl.copy(); coll.objects.link(bl2)          # the pull runs down the cable
    for f in range(0, F + 2):
        u = (f - g1) / max(1, g2 - g1); p = cp(max(0, min(1, u))); vis = 0 < u < 1.05
        for o, s_ in ((bl, 1), (bl2, -1)):
            o.location = (p[0], p[1] * s_, p[2]); o.scale = (1, 1, 1) if vis else (0, 0, 0); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    a, b = g1 / F, g2 / F; k = track_keys({0.0: (0.22, -1.62, 1.42), a: (0.10, -1.48, 1.30), b * 0.80: (-0.95, -1.78, 1.12), min(.9, b + .16): (-2.75, -1.70, 0.98), 1.0: (-3.15, -1.72, 0.90)}); t = track_keys({0.0: (-0.12, 0.0, 0.49), a: (-0.16, 0.0, 0.47), b * 0.80: (-0.92, 0.02, 0.32), min(.9, b + .16): (-1.05, -0.08, 0.40), 1.0: (-0.80, -0.05, 0.46)}); lz = track_keys({0.0: (42, 0, 0), a: (42, 0, 0), b * 0.80: (32, 0, 0), 1.0: (27, 0, 0)})
    cam = cam_new(30); cam_on(cam, k, t, shake=0.006, hits=[(g1 + 2, 0.02), (g2 + 2, 0.035)], roll=lambda u: -6 + 9 * u, lens=lambda u: lz(u)[0]); go(cam)

elif SHOT == 'R2':     # "woh JAAM": the rear wheel locks and smokes
    day_m(0.95, 4.4, (-46, 0, 20)); rd = ghat(coll, s0=-60, s1=90); R = solid(xray_car(coll, **DAYX)); R['lever'].rotation_euler = (0, -math.radians(46), 0); v = 13 / 30; S = lambda f: 2 + v * f - 0.0016 * f * f; a = b = 0; H0 = 5
    for f in range(-1, F + 3):
        ds = S(f + 1) - S(f); a += ds / R['r']; b += ds / R['r'] * max(0, 1 - max(0, f - H0) / 1.6); pose(R, rd, f, S(f), 1.75, math.radians(2.2 * sm((f - H0) / 14)), math.radians(1.4 * sm((f - H0) / 5)), 0.0, 0.006 * math.sin(f * 2.1)); wheels(R, f, a, b)
    lin(R['root']); lin(R['susp']); [lin(w) for w in R['wheels']]; cam = cam_new(23); keyed(bs(R['hot']), 'Emission Strength', lambda f: 0.25 + 1.5 * sm((f - H0) / 3) * (0.8 + 0.2 * math.sin(f * 0.9)))
    for sd in (-1, 1):
        pt = lambda f, sd=sd: cpt(rd, S(f), 1.75, math.radians(2.2 * sm((f - H0) / 14)), (HRA, sd * HYW, 0.008)); skid('sk%d' % sd, pt, H0, F + 1, w=0.19); smoke(cam, lambda f, pt=pt: pt(f) + Vector((-0.1, 0, 0.05)), H0 - 0.5, F, per=3.2, vel=lambda f: rd.frame(S(f)) @ Vector((5.0, 0, 0.3)), s0=0.16, s1=1.25, life=20, alpha=0.55, seed=24 + sd, up=0.8, spread=0.6)
    cam_on(cam, lambda u: cpt(rd, S(fr(u)), 1.75, 0, (HRA - 0.98 + 0.16 * u, 1.50 - 0.06 * u, 0.30 + 0.06 * u)), lambda u: cpt(rd, S(fr(u)), 1.75, 0, (HRA + 0.02 - 0.10 * u, 0.70, 0.30)), shake=0.012, roll=lambda u: 6 - 5 * u, hits=[(H0 + 1, 0.06)]); go(cam)

elif SHOT == 'R3':     # out of control: nose first to the edge of the drop
    K3 = dict(s0=2.0, v0=13.5, a=9.4, y0=1.85, y1=2.55, turn=-270.0, f0=3); es = spin_path(999, K3)[0]; day_m(1.0, 4.4); rd = ghat(coll, s0=-60, s1=90, gap=(es, 3.4)); R = solid(xray_car(coll, **DAYX)); R['lever'].rotation_euler = (0, -math.radians(46), 0); a = 0; fe = 17
    SL = lambda f: 1.60 + 1.62 * (1 - (1 - min(1, max(0, (f + 6) / (fe + 6)))) ** 2); YW = lambda f: math.radians(-270 + 38 * (1 - min(1, max(0, (f + 6) / (fe + 6)))) ** 1.6)
    for f in range(-1, F + 3):
        a += (SL(f + 1) - SL(f)) / R['r']; g = f - fe; pose(R, rd, f, es, SL(f), YW(f), math.radians(-3.2 * sm((f + 4) / 5) if g < 0 else -3.2 * math.exp(-g / 4) * math.cos(g * 0.6)), 0.0); wheels(R, f, a, 0.0)
    lin(R['root']); lin(R['susp']); [lin(w) for w in R['wheels']]; cam = cam_new(29)
    for sd in (-1, 1):
        pt = lambda f, sd=sd: cpt(rd, es, SL(f), YW(f), (HRA, sd * HYW, 0.008)); g_ = lambda f: max(0.0, -6 - f) / 40; p2 = lambda f, sd=sd: cpt(rd, es - 10.5 * g_(f) ** 2, SL(f) - 5.63 * g_(f) * (1 - g_(f)) ** 2, YW(f) + math.radians(105.7 * g_(f) + 126.3 * g_(f) ** 2), (HRA, sd * HYW, 0.008)); skid('sk%d' % sd, p2, -46, fe + 1, w=0.18, fade=0.22); smoke(cam, lambda f, pt=pt: pt(f) + Vector((0, 0, 0.12)), -8, fe + 2, per=1.0, s0=0.4, s1=2.0, life=24, alpha=0.36, seed=14 + sd)
    gm = coal_lib.pbr('gh_gv', 'gravel_stones', scale=0.7, tint=(1.05, 0.90, 0.72), bump=0.8); rr = random.Random(3)
    for i in range(26):                                      # stones pushed over the edge
        q = C.box('st%d' % i, (1, 1, 1), (0, 0, -900), gm, coll, bevel=0.2); z = rr.uniform(0.06, 0.17); f0 = rr.uniform(3, 18); p = cpt(rd, es + rr.uniform(-0.9, 0.9), 4.95, 0, (0, 0, 0.05)); vv = Vector((rr.uniform(-.5, .5), rr.uniform(1.0, 2.6), rr.uniform(0.4, 1.4)))
        for f in range(0, F + 2):
            tt = max(0, f - f0) / 30; q.location = p + vv * tt + Vector((0, 0, -4.9 * tt * tt)); q.rotation_euler = (tt * 9, tt * 7, i); q.scale = (z, z * 0.8, z * 0.7); [q.keyframe_insert(c, frame=f) for c in ('location', 'rotation_euler')]
        q.keyframe_insert('scale', frame=1); lin(q)
    cam_on(cam, lambda u: rd.p(es - 1.9 + 0.8 * u, -3.0 + 1.7 * sm(u), 3.9 + 0.7 * u), lambda u: rd.p(es + 0.45, 5.6 + 0.9 * u, -1.0 - 1.3 * u), shake=0.015, roll=lambda u: -8 + 9 * u, hits=[(fe, 0.05)]); go(cam)

elif SHOT == 'H2':     # the foot slams the brake flat to the floor: nothing
    H0, H1_ = 5, 18.5; pr = lambda f: 1.78 * (pb(f, H0, 2.4, 0.05) if f < 14.5 else 1 - 0.60 * sm((f - 14.5) / 3.0) if f < H1_ else 0.40 + 0.60 * pb(f, H1_, 2.0, 0.05)); fc = foot_set(press_b=pr, glow_b=lambda f: 0.15 + 2.6 * sm((f - H0 - 1) / 3) * (0.72 + 0.28 * math.cos((f - H0) * 0.9))); hv = on(fc, 'brk', 0, off=0.085, dp=-9, yaw=0); d0 = on(fc, 'brk', H0, yaw=0)
    right_foot(coll, F, lambda f: mix(hv, d0, min(1, max(0, (f + 1) / (H0 + 1))) ** 2) if f <= H0 else on(fc, 'brk', f, yaw=0), knee=lambda f: (0.02 + 0.13 * pr(f) / 1.78, 0.06, 0.80 - 0.05 * pr(f) / 1.78)); lamp('gl', (0.80, YB, 0.10), lambda f: 1.3 * sm((f - H0 - 1) / 3), (1.0, 0.06, 0.02)); C.area('cl', (0.48, 0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.66, 0.09, 0.14))
    cam = cam_new(25); zcam(cam, lambda u: (0.50 + 0.17 * sm(u * 1.7), 0.425, 0.205 - 0.075 * sm(u * 1.7)), lambda u: (0.560 + 0.125 * sm(u * 1.7), 0.08, 0.150 - 0.015 * sm(u * 1.7)), 0.004, [(H0 + 2, 0.042), (H1_ + 2, 0.030)], roll=lambda u: 9 - 8 * sm(u)); go(cam)

elif SHOT == 'P1':     # pump, pump, pump, pump: the pedal comes back a little higher every time
    n = 4; T0, dt = 0.8, 14.1; dep = [1.76, 1.45, 1.10, 0.75]; 
    def pr(f):
        x = (f - T0) / dt; i = min(n - 1, max(0, int(x))); q = x - i
        if x < 0:
            return 0.0
        if i == n - 1 and q > 0.40:
            return dep[i]
        return dep[i] * (sm(q / 0.40) if q < 0.40 else 1 - sm((q - 0.52) / 0.46) if q > 0.52 else 1.0)
    G_ = lambda f: sm((f - T0 - 1.6 * dt) / (1.8 * dt)); fc = foot_set(press_b=pr, glow_b=lambda f: 0.35 + 1.7 * min(1, pr(f) / 0.9) * (0.75 + 0.25 * G_(f))); m = bs(bpy.data.materials['pd_brk']); cc = lambda f: tuple(lerp(a, b, G_(f)) for a, b in zip(RED, (0.02, 0.62, 0.09))); keyed(m, 'Base Color', cc); keyed(m, 'Emission Color', cc)
    right_foot(coll, F, lambda f: on(fc, 'brk', f, off=0.004 + 0.012 * max(0, 0.3 - pr(f)), yaw=0), knee=lambda f: (0.02 + 0.13 * pr(f) / 1.78, 0.06, 0.80 - 0.05 * pr(f) / 1.78)); C.area('cl', (0.44, 0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.62, 0.09, 0.14)); lamp('gr', (0.72, YB, 0.09), lambda f: 1.1 * (1 - G_(f)) * min(1, pr(f)), (1.0, 0.06, 0.02)); lamp('gg', (0.72, YB, 0.09), lambda f: 1.1 * G_(f) * min(1, pr(f)), (0.08, 1.0, 0.25))
    cam = cam_new(25); zcam(cam, lambda u: (0.74 - 0.14 * sm(u), 0.425, 0.120 + 0.10 * sm(u)), lambda u: (0.645 - 0.02 * u, 0.08, 0.150), 0.004, [(T0 + dt * (i + 0.38), 0.022 - 0.003 * i) for i in range(n)], roll=lambda u: -7 + 9 * u); cam.data.clip_start = 0.002; go(cam)

elif SHOT in ('H3', 'S1', 'E2'):      # the handbrake: yanked in panic / pulled slowly / "would you?"
    ride(v=15 if SHOT == 'H3' else 11, s0=-4 if SHOT == 'H3' else -8, span=(-45, 70))
    if SHOT == 'H3':
        h0 = round(at(WT['kheencha'])) - 2; ang = lambda f: 9 + 45 * pb(f, h0, 3.2, 0.22); glow = lambda f: 0.85 * sm((f - h0 - 1) / 3) * (0.75 + 0.25 * math.cos(f * 0.8)); col = (1.0, 0.07, 0.008); hov = lambda f: 0.085 * (1 - sm((f - 1) / 8)); ks = {1: (0.30, 0.12), 8: (0.52, 0.30), 13: (1.02, 0.9)}
    elif SHOT == 'S1':
        st = lambda f: sum(sm((f - 7 - i * 9) / 3.0) for i in range(3)) / 5; ang = lambda f: 9 + 27 * st(f); glow = lambda f: 0.12 + 0.75 * st(f); col = (0.04, 0.85, 0.16); hov = lambda f: 0.0; ks = {1: (1.02, 0.8)}
    else:
        ang = lambda f: 9; glow = lambda f: 0.8 * (0.5 + 0.5 * math.sin(f * 0.42 - 1.2)); col = (1.0, 0.07, 0.008); hov = lambda f: 0.105 - 0.062 * sm(f / 16) + 0.020 * sm((f - 18) / 8); ks = {1: (0.30, 0.1), 14: (0.52, 0.3), 24: (0.36, 0.1)}
    c = cab(hb=ang, hbg=glow, hbc=col); T, FD, PN, el = lever_hand(c['hb'], hov=hov, jit=dict(H3=0.0022, S1=0.0006, E2=0.0040)[SHOT]); h = driver(turn=lambda f: 5 * math.sin(f * 0.35), lh=dict(T=T, FD=FD, PN=PN, ks=ks, el=el)); belt(h); face_light(); lp = lambda f: tuple(c['hb'](f, 0.25)[0]); C.area('hl', (0.30, 0.95, 1.05), 0.30, 9, color=(1, 0.95, 0.88), target=(-0.08, 0.37, 0.58)); C.area('hr', (-0.55, 0.75, 0.80), 0.22, 5, color=(0.55, 0.78, 1.0), target=(-0.08, 0.37, 0.58))
    if SHOT == 'H3':
        h.face(1, 'neutral', ramp=1); hu.act(h, 2, ramp=2, BrowInnerUp=1.0, BrowOuterUp=0.8, EyeWide=0.9, JawOpen=0.35, MouthStretch=0.5); hu.act(h, h0 + 4, ramp=3, BrowInnerUp=1.0, EyeWide=1.0, JawOpen=0.75, MouthStretch=0.8, NoseSneer=0.7, MouthLowerDown=0.6, MouthUpperUp=0.6); hu.look(h, 1, 0.75, -0.7, 1); hu.look(h, h0 + 5, 0.1, 0.0); rb.pose_add(h, 1, {'Head': (12, 0, 24), 'Neck': (4, 0, 6)}, ramp=1); rb.pose_add(h, h0 + 6, {'Head': (-10, 0, 6), 'Spine2': (6, 0, 0)}, ramp=5)
        cam = cam_new(26); zcam(cam, lambda u: (0.27 - 0.13 * sm(u * 1.3), 0.76 - 0.08 * sm(u), 0.86 - 0.02 * sm(u)), lambda u: (-0.105, 0.32, 0.655 + 0.035 * sm(u * 1.5)), 0.004, [(h0 + 3, 0.030)], roll=lambda u: -7 + 10 * sm(u)); go(cam)
    elif SHOT == 'S1':
        h.face(1, 'worried', w=0.6, ramp=1); hu.look(h, 1, 0.3, -0.3, 1); rb.pose_add(h, 1, {'Head': (6, 0, 12)}, ramp=1); cam = cam_new(27); zcam(cam, lambda u: (0.27 - 0.05 * u, 0.80 - 0.10 * sm(u), 0.74 + 0.05 * u), lambda u: (-0.075, 0.355, 0.590 + 0.080 * u), 0.002, [(7 + i * 9 + 2, 0.007) for i in range(3)], roll=lambda u: 5 - 6 * u); go(cam)
    else:
        h.face(1, 'worried', ramp=1); hu.act(h, 3, ramp=2, BrowInnerUp=1.0, EyeWide=0.7, JawOpen=0.2); hu.look(h, 1, 0.75, -0.7, 1); rb.pose_add(h, 1, {'Head': (14, 0, 22)}, ramp=1); cam = cam_new(27); zcam(cam, lambda u: (0.40 - 0.10 * sm(u), 0.72 - 0.05 * sm(u), 0.74 - 0.02 * sm(u)), lambda u: (-0.115, 0.255, 0.790 - 0.045 * sm(u)), 0.004, roll=lambda u: 5 - 8 * u); go(cam)

elif SHOT == 'G1':     # one gear down at a time: 4 -> 3 -> 2
    ride(v=12, s0=-8, span=(-45, 70)); g1, g2 = 6, 18; xy = track_keys({0: (-.042, 0.0), g1: (-.042, 0.0), g1 + 5: (.042, 0.0), g2: (.042, 0.0), g2 + 3: (0.0, .016), g2 + 7: (-.042, .036), F + 2: (-.042, .036)}); c = cab(gp=xy, gg=lambda f: 1.2 * max(math.exp(-max(0, f - g1 - 5) / 5) * (f >= g1 + 4), math.exp(-max(0, f - g2 - 7) / 5) * (f >= g2 + 6))); kn = c['gs']; fd = Vector((0.90, 0.10, -0.42)).normalized(); pn = Vector((-0.40, 0.0, -0.92)).normalized()
    hov = lambda f: 0.07 * (1 - sm((f + 1) / 5)); h = driver(turn=lambda f: 4 * math.sin(f * 0.3), lh=dict(T=lambda f: kn(f) - fd * 0.075 - pn * (0.040 + hov(f)), FD=fd, PN=pn, ks={1: (0.25, 0.1), 5: (0.66, 0.55)}, el=(-1.0, 0.5, -0.5))); belt(h); face_light(); C.area('hl', (0.55, 0.90, 1.05), 0.30, 9, color=(1, 0.95, 0.88), target=(0.10, 0.37, 0.60)); C.area('hr', (-0.35, 0.85, 0.85), 0.22, 5, color=(0.55, 0.78, 1.0), target=(0.10, 0.37, 0.60))
    h.face(1, 'worried', w=0.7, ramp=1); hu.look(h, 1, 0.5, -0.5, 1); rb.pose_add(h, 1, {'Head': (9, 0, 14)}, ramp=1); cam = cam_new(26); zcam(cam, lambda u: (0.31 - 0.05 * sm(u), 0.78 - 0.07 * u, 0.86 + 0.02 * u), lambda u: (0.065, 0.350, 0.640 + 0.065 * sm(u)), 0.003, [(g1 + 5, 0.014), (g2 + 7, 0.016)], roll=lambda u: -6 + 8 * u); go(cam)

elif SHOT == 'D1':     # "but your car is a normal one... so?"
    ride(v=16, s0=-10, span=(-45, 80)); cab(lever=True); h = driver(turn=lambda f: 7 * math.sin(f * 0.5)); belt(h); face_light(1.05); q, q2 = 10, round(at(WT['toh'])) - 3
    h.face(1, 'shock', w=0.7, ramp=1); hu.act(h, 2, ramp=2, BrowInnerUp=1.0, EyeWide=0.9, JawOpen=0.30, MouthStretch=0.5); hu.act(h, q + 3, ramp=5, BrowInnerUp=1.0, BrowOuterUp=0.9, EyeWide=0.8, JawOpen=0.10, MouthFrown=0.8, MouthStretch=0.2); hu.act(h, q2, ramp=4, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=0.30, MouthFrown=0.6); hu.look(h, 1, 0.35, -0.05, 1); hu.look(h, q, -0.02, 0.02)
    rb.pose_add(h, 1, {'Head': (-4, 0, 16)}, ramp=1); rb.pose_add(h, q, {'Head': (0, 0, -2)}, ramp=6); rb.pose_add(h, q2 - 2, {'Head': (-6, 9, -3)}, ramp=6); cam = cam_new(42); zcam(cam, lambda u: (0.50 - 0.20 * sm(u), -0.12 + 0.09 * u, 1.06 + 0.05 * sm(u)), lambda u: (-0.20, 0.0, 1.075 + 0.015 * u), 0.004, [(3, 0.012)], roll=lambda u: 7 - 9 * sm(u)); go(cam)

elif SHOT == 'K1':     # "and do NOT switch the engine off": the key turns back, everything dies
    ride(v=13, s0=0, span=(-45, 70)); cab(); g1 = 12; th = lambda f: -58 * pb(f, g1, 4, 0.12); lit = lambda f: 1 - sm((f - g1 - 3) / 3); hd, side, n = ignition(th, lit, swing=lambda f: 0.10 * math.sin(f * 0.35) + 0.55 * math.exp(-max(0, f - g1 - 3) / 9) * math.sin((f - g1 - 3) * 0.55) * (f > g1 + 3)); OFF = Vector((0, 0, 0))
    roll_ = lambda f: Matrix.Rotation(math.radians(th(f)), 3, n); FD0 = (-n * 0.90 + Vector((0.10, 0.30, -0.10))).normalized(); PN0 = Vector((0.15, 0.80, -0.58)); PN0 = (PN0 - FD0 * PN0.dot(FD0)).normalized(); FD = lambda f: roll_(f) @ FD0; PN = lambda f: roll_(f) @ PN0; pt = lambda f: hd(f, .0555) - side(f) * 0.0115; T = lambda f: hd(f) + roll_(f) @ OFF - FD(f) * 0.115 - PN(f) * 0.030
    h = driver(turn=lambda f: 3 * math.sin(f * 0.4), rh=dict(T=T, FD=FD, PN=PN, ks={1: (1.28, 0.53)}, idx={1: 0.44}, el=(-0.6, -0.6, -1.0))); touch(h, 'R', pt, 3, OFF); C.area('kl', (0.10, -0.42, 1.02), 0.16, 3.0, color=(1, 0.95, 0.88), target=IGP); C.area('kr', (0.10, 0.05, 0.62), 0.12, 0.7, color=(0.55, 0.78, 1.0), target=IGP)
    cam = cam_new(36); zcam(cam, lambda u: (0.36 - 0.03 * sm(u), -0.37 + 0.03 * sm(u), 0.88 - 0.02 * u), lambda u: (0.258, -0.168, 0.752), 0.002, [(g1 + 4, 0.008)], roll=lambda u: -7 + 10 * u); go(cam)

elif SHOT == 'K2':     # engine off: the steering turns to stone
    ride(v=15, s0=6, yaw=lambda f: 0.05 * sm(f / F), vv=1.9, span=(-55, 75)); cab(); tw = lambda f: 3 + 11 * sm((f - 6) / 34) + 1.1 * math.sin(f * 1.9) * (0.4 + 0.6 * sm(f / 10)); h = driver(turn=tw, grip_k=1.15); belt(h); face_light(1.05); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith('cb_scr')]; hm = bpy.data.materials['cb_leather'].copy(); hm.name = 'sw_hot'; [o.data.materials.__setitem__(0, hm) for o in bpy.data.objects if o.name.startswith('sw_rim')]; m = bs(hm); m.inputs['Emission Color'].default_value = (1.0, 0.030, 0.006, 1); keyed(m, 'Emission Strength', lambda f: 0.42 * sm((f - 3) / 5) * (0.70 + 0.30 * math.sin(f * 0.45)))
    h.face(1, 'neutral', ramp=1); hu.act(h, 3, ramp=2, BrowDown=1.0, NoseSneer=0.8, EyeSquint=0.6, MouthStretch=0.8, MouthUpperUp=0.7, MouthLowerDown=0.8, JawOpen=0.08, CheekSquint=0.7); hu.act(h, 24, ramp=6, BrowInnerUp=0.9, EyeWide=0.8, JawOpen=0.42, MouthStretch=0.8, NoseSneer=0.6, MouthLowerDown=0.7); hu.look(h, 1, 0.1, -0.1, 1); hu.look(h, 20, 0.4, 0.0)
    rb.pose_add(h, 1, {'Head': (8, 0, 0), 'Spine2': (6, 0, 0)}, ramp=1); rb.pose_add(h, 22, {'Head': (-6, 9, 8), 'Spine2': (10, 5, 0), 'Spine1': (4, 0, 0)}, ramp=20); cam = cam_new(29); zcam(cam, lambda u: (0.58 - 0.07 * sm(u), 0.44 - 0.12 * u, 1.03 + 0.03 * u), lambda u: (0.05 - 0.04 * u, 0.01, 0.945 + 0.02 * u), 0.006, [(4, 0.02), (24, 0.015)], roll=lambda u: 9 - 14 * u); go(cam)

elif SHOT == 'E1':     # "be honest: would you pull it too?"  leans in, looks at you, points at you
    ride(v=9, s0=-12, span=(-45, 80)); cab(); q = 14; TP = track_keys({0: (0.10, 0.20, 0.84), q: (0.125, 0.212, 1.020), F + 2: (0.150, 0.202, 1.028)}); fd = Vector((0.86, -0.42, 0.28)).normalized(); pn = Vector((0.30, 0.62, 0.12)); pn = -(pn - fd * pn.dot(fd)).normalized(); jab = lambda f: 0.022 * sum(math.exp(-((f - g) / 2.4) ** 2) for g in (q + 4, q + 15, q + 30)); AB = {'q': Quaternion()}
    h = driver(turn=lambda f: 2 * math.sin(f * 0.2), lh=dict(T=lambda f: Vector(TP(f)) + fd * jab(f), FD=lambda f: AB['q'] @ fd, PN=lambda f: AB['q'] @ pn, ks={1: (0.8, 0.7), q: (1.35, 1.1)}, idx={1: 0.6, q: -0.16}, el=(-0.5, 0.9, -1.0))); aim(h, 'L', lambda f: Vector((0.54, -0.03, 1.02)), min(q + 9, F), AB); belt(h); face_light(1.05)
    h.face(1, 'neutral', ramp=1); hu.act(h, 8, ramp=6, BrowOuterUpLeft=0.95, BrowInnerUp=0.3, MouthSmile=0.35, EyeSquint=0.35, JawOpen=0.05); hu.act(h, 17, ramp=4, BrowOuterUp=0.9, BrowInnerUp=0.9, EyeWide=0.7, JawOpen=0.22, MouthSmile=0.2); hu.look(h, 1, 0, 0, 1)
    rb.pose_add(h, 1, {'Head': (-8, 0, 0)}, ramp=1); rb.pose_add(h, 10, {'Head': (-12, 7, -3), 'Spine2': (5, 0, 0)}, ramp=8); rb.pose_add(h, 32, {'Head': (-13, -6, 2), 'Spine2': (7, 0, 0)}, ramp=18); cam = cam_new(33); zcam(cam, lambda u: (0.62 - 0.12 * sm(u), 0.01 + 0.02 * u, 1.10), lambda u: (-0.15, 0.055, 1.065), 0.003, roll=lambda u: -5 + 7 * u); go(cam)

elif SHOT == 'E4':     # "YES ya NO?"  hands back on the wheel, straight into the lens: head tips one way on YES, the other way on NO
    ride(v=9, s0=2, span=(-45, 80)); cab(); h = driver(turn=lambda f: 3 * math.sin(f * 0.25)); belt(h); face_light(1.05); fy, fn_ = round(at(WT['yes'])), round(at(WT['no']))
    h.face(1, 'neutral', ramp=1); hu.act(h, 1, ramp=1, BrowOuterUp=0.7, BrowInnerUp=0.7, EyeWide=0.4, MouthSmile=0.25, JawOpen=0.10); hu.act(h, fy + 3, ramp=3, BrowOuterUpLeft=1.0, BrowInnerUp=0.5, EyeWide=0.5, MouthSmile=0.45, JawOpen=0.14); hu.act(h, fn_ + 2, ramp=3, BrowOuterUp=1.0, BrowInnerUp=1.0, EyeWide=0.9, MouthSmile=0.10, JawOpen=0.30); hu.look(h, 1, 0, 0, 1)
    rb.pose_add(h, 1, {'Head': (-6, 0, 0)}, ramp=1); rb.pose_add(h, fy + 4, {'Head': (-9, 9, -3), 'Spine2': (4, 0, 0)}, ramp=5); rb.pose_add(h, fn_ + 3, {'Head': (-10, -9, 3), 'Spine2': (6, 0, 0)}, ramp=6); cam = cam_new(42); zcam(cam, lambda u: (0.40 - 0.10 * sm(u), 0.055 - 0.035 * u, 1.115 - 0.01 * u), lambda u: (-0.20, 0.0, 1.085), 0.003, [(fy + 1, 0.007), (fn_ + 1, 0.009)], roll=lambda u: 6 - 9 * sm(u)); go(cam)

elif SHOT == 'D2':     # "aur gaadi control se...": inside the spinning car, the whole mountain whips past the windows
    yw = lambda f: math.radians(25 - 215 * (max(0.0, f + 1) / (F + 1)) ** 0.92); ride(v=8, s0=2, yaw=yw, span=(-45, 80)); su = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'][0]; r0 = su.rotation_euler.to_quaternion(); su.rotation_mode = 'QUATERNION'; lq = None
    for f in range(-1, F + 3):                               # the light swings round with the world
        q = Quaternion((0, 0, 1), -(yw(f) - yw(8))) @ r0; q = -q if lq is not None and lq.dot(q) < 0 else q; lq = q.copy(); su.rotation_quaternion = q; su.keyframe_insert('rotation_quaternion', frame=f)
    lin(su); cab(hb=lambda f: 54); h = driver(turn=lambda f: 20 * math.sin(f * 0.30 + 0.6) + 4 * math.sin(f * 1.7)); belt(h); face_light(1.05)
    h.face(1, 'shock', ramp=1); hu.act(h, 1, ramp=1, BrowInnerUp=1.0, EyeWide=1.0, JawOpen=0.55, MouthStretch=0.8, NoseSneer=0.4, MouthLowerDown=0.5); hu.act(h, 9, ramp=4, BrowInnerUp=1.0, EyeWide=1.0, JawOpen=0.85, MouthStretch=0.9, NoseSneer=0.7, MouthLowerDown=0.7, MouthUpperUp=0.6); hu.act(h, 21, ramp=4, BrowDown=0.7, EyeSquint=0.8, JawOpen=0.55, MouthStretch=1.0, NoseSneer=0.9, MouthLowerDown=0.8, MouthUpperUp=0.7); hu.look(h, 1, 0.5, 0.0, 1); hu.look(h, 14, -0.5, 0.05)
    rb.pose_add(h, 1, {'Head': (-2, 8, 6), 'Spine2': (2, 5, 0)}, ramp=1); rb.pose_add(h, 10, {'Head': (-8, 20, 10), 'Spine2': (4, 11, 0), 'Spine1': (0, 6, 0)}, ramp=8); rb.pose_add(h, 24, {'Head': (-9, 12, 3), 'Spine2': (5, 9, 0), 'Spine1': (1, 6, 0)}, ramp=9)
    cam = cam_new(31); zcam(cam, lambda u: (0.46 - 0.08 * sm(u), -0.16 + 0.24 * u, 1.15 + 0.02 * u), lambda u: (-0.18, -0.07 + 0.03 * u, 1.055), 0.012, [(2, 0.03), (12, 0.024), (21, 0.02)], roll=lambda u: -15 + 27 * sm(u)); go(cam)

elif SHOT == 'S2':     # "dheere dheere": the same lever, pulled click by click: the rear wheels glow green, nothing locks, the car rolls to a stop
    vs = lambda f: 8.5 / 30 * (1 - sm((f - 2) / 25)); X = [0.0]
    for f in range(0, F + 6):
        X.append(X[-1] + vs(f))
    xspace(lambda f: X[max(0, min(len(X) - 1, int(f) + 1))]); R = xray_car(coll, body=(0.05, 0.33, 1.0), e=0.85, a0=0.09, gloss=0.25); blu, grn = (0.10, 0.44, 1.0), (0.02, 1.0, 0.22); ck = lambda f: 0.5 * sm((f - 4) / 3.5) + 0.5 * sm((f - 15) / 3.5); G_ = lambda f: 0.45 * sm((f - 5) / 5) + 0.55 * sm((f - 16) / 5); a = 0.0
    for f in range(-1, F + 3):
        a += vs(f) / R['r']; wheels(R, f, a, a); R['lever'].rotation_euler = (0, -math.radians(25 + 13 * ck(f)), 0); R['lever'].keyframe_insert('rotation_euler', frame=f); R['susp'].rotation_euler = (0, math.radians(0.9) * sm((f - 6) / 10) * (1 - sm((f - 24) / 5)), 0); R['susp'].keyframe_insert('rotation_euler', frame=f)
    [lin(w) for w in R['wheels']]; h2 = bpy.data.materials['xc_hot2']
    for m, c1, e0, e1 in ((R['hot'], grn, 1.0, 1.9), (h2, (0.10, 1.0, 0.36), 1.2, 2.2)):
        c0 = blu if m is R['hot'] else (0.70, 0.93, 1.0); n = ecol(m); keyed(n, 0, lambda f: tuple(lerp(a_, b_, G_(f)) for a_, b_ in zip(c0, c1))); keyed(n, 1, lambda f: lerp(e0, e1, G_(f)) * (1 + 0.12 * math.sin(f * 0.5) * G_(f)))
    ecol(bpy.data.materials['xc_tail']).inputs[1].default_value = 0.30; cn = ecol(R['cable']); cn.inputs[0].default_value = (0.03, 1.0, 0.20, 1); keyed(cn, 1, lambda f: 3.4 + 1.2 * G_(f) * (0.8 + 0.2 * math.sin(f * 0.5)))
    cam = cam_new(30); q_ = lambda u: sm((u - 0.30) / 0.52); cam_on(cam, lambda u: tuple(lerp(a_, b_, q_(u)) for a_, b_ in zip((0.12, -1.50, 1.30), (-2.72, -1.45, 1.28))), lambda u: tuple(lerp(a_, b_, q_(u)) for a_, b_ in zip((-0.16, 0.0, 0.50), (-0.78, 0.0, 0.42))), shake=0.005, lens=lambda u: lerp(62, 29, q_(u)), hits=[(7, 0.008), (18, 0.008)], roll=lambda u: 5 - 7 * u); go(cam)

elif SHOT == 'TH':     # thumbnail: the see-through car sideways with red wheels, the GLS standing straight in front of the drop
    day_m(1.0, 4.8, SUN_F); rd = ghat(coll, s0=-40, s1=90, gap=(27.0, 3.0)); G = gls_car(coll); drive_road(G, rd, F, lambda f: 30.2, lambda f: 1.55, pitch=lambda f: -0.8); gls_driver(G); R = solid(xray_car(coll, **DAYX)); R['lever'].rotation_euler = (0, -math.radians(50), 0); yy = math.radians(124); a = 0; cam = cam_new(43)
    for f in range(-1, F + 3):
        pose(R, rd, f, 26.4, -2.05, yy, math.radians(-2.6), math.radians(1.2)); wheels(R, f, 0.4, 0.0)
    keyed(bs(R['hot']), 'Emission Strength', lambda f: 1.9)
    for sd in (-1, 1):
        p2 = lambda f, sd=sd: cpt(rd, 26.4 - 9.5 * (max(0, -f) / 40) ** 1.5, -2.05 + 2.6 * (max(0, -f) / 40), yy - math.radians(118) * (max(0, -f) / 40), (HRA, sd * HYW, 0.008)); skid('sk%d' % sd, p2, -40, 1, w=0.20, fade=0.15, a=0.95); smoke(cam, lambda f, p2=p2: p2(f) + Vector((0, 0, 0.12)), -26, 0, per=1.5, s0=0.45, s1=2.2, life=34, alpha=0.85, seed=40 + sd, up=0.8, spread=0.7)
    cam_on(cam, lambda u: rd.p(38.6, 0.30, 0.95), lambda u: rd.p(29.6, 0.15, 2.75), shake=0.0, roll=lambda u: 0); go(cam)

elif SHOT == 'B1':     # inside the Maybach: no lever, just a button
    G = gls_car(coll, inside=True); ride_gls(v=16, s0=-14, span=(-40, 95)); OFF = Vector((0, 0, 0)); g0, g1 = 7, NC - 6; sw_ = pswitch(lambda f: sm((f - g1) / 3), lambda f: sm((f - g1 - 2) / 2)); v_ = (Vector((0, 0, 1)) - PSN * PSN.z).normalized(); u_ = v_.cross(PSN); sw = lambda f: sw_(f) + u_ * 0.0115 - v_ * 0.004
    f0, p0 = Vector((0.66, 0.18, 0.72)).normalized(), Vector((0.70, 0.30, -0.62)); f1, p1 = Vector((0.90, 0.10, -0.42)).normalized(), Vector((-0.36, 0.16, -0.92)); R0 = gls_rim(78) - f0 * 0.090 - p0.normalized() * 0.026; w = lambda f: sm((f - g0) / (g1 - g0 - 1))
    FD = lambda f: f0.lerp(f1, sm((f - g0) / 12)).normalized(); PN = lambda f: p0.lerp(p1, sm((f - g0) / 12)).normalized(); T = lambda f: R0.lerp(sw(f) - f1 * 0.175 + OFF, w(f)) + Vector((-0.05, -0.012, 0.045)) * math.sin(math.pi * w(f)); h = gls_person(G, rh=dict(T=T, FD=FD, PN=PN, ks={1: (1.05, 0.6), 18: (1.00, 0.9)}, idx={1: 1.05, 18: 0.06}, el=(-0.4, -0.7, -1.0)), head=False, dx=0.13); touch(h, 'R', sw, F - 6, OFF)
    C.area('in1', (0.15, 0.0, 1.68), 0.7, 14, color=(1, 0.95, 0.88), target=(0.7, -0.3, 0.95)); C.area('in2', (0.20, -0.55, 1.62), 0.25, 5, color=(1, 0.95, 0.88), target=PSW); C.area('in3', (0.40, -0.10, 1.30), 0.2, 2.2, color=(0.6, 0.8, 1.0), target=PSW)
    k = track_keys({0.0: (0.10, -0.43, 1.52), 0.20: (0.14, -0.44, 1.52), 0.72: (0.485, -0.560, 1.215), 1.0: (0.535, -0.572, 1.150)}); t = track_keys({0.0: (1.6, -0.36, 1.30), 0.20: (1.4, -0.38, 1.26), 0.60: tuple(PSW + Vector((-.02, 0, .01))), 1.0: tuple(PSW)}); cam = cam_new(22); zcam(cam, k, t, 0.003, [(g1 + 2, 0.006)], roll=lambda u: -5 * math.sin(u * 3.14)); go(cam)

elif SHOT == 'B2':     # press ... and HOLD: the lamp turns red
    G = gls_car(coll, inside=True); ride_gls(v=16, s0=-6, span=(-40, 80)); OFF = Vector((0, 0, 0)); g1 = 3; sw_ = pswitch(lambda f: 0.25 + 0.75 * sm((f - g1) / 3), lambda f: sm((f - g1 - 2) / 2) * (0.82 + 0.18 * math.sin(f * 0.55))); v_ = (Vector((0, 0, 1)) - PSN * PSN.z).normalized(); u_ = v_.cross(PSN); sw = lambda f: sw_(f) + u_ * 0.0115 - v_ * 0.004; f1, p1 = Vector((0.90, 0.10, -0.42)).normalized(), Vector((-0.36, 0.16, -0.92)).normalized(); J_ = [hu.noise(51 + i, 5.0) for i in range(3)]
    T = lambda f: sw(f) - f1 * 0.175 + OFF + PSN * 0.012 * (1 - sm(f / g1)) + Vector([n(f) for n in J_]) * 0.0004; h = gls_person(G, rh=dict(T=T, FD=f1, PN=p1, ks={1: (1.00, 0.9)}, idx={1: 0.06}, el=(-0.4, -0.7, -1.0)), head=False, dx=0.13); touch(h, 'R', sw, 12, OFF); C.area('in1', (0.15, 0.0, 1.68), 0.7, 14, color=(1, 0.95, 0.88), target=(0.7, -0.3, 0.95)); C.area('in2', (0.40, -0.45, 1.40), 0.22, 3.2, color=(1, 0.95, 0.88), target=PSW); C.area('in3', (0.55, -0.68, 1.20), 0.10, 0.6, color=(0.6, 0.8, 1.0), target=PSW)
    cam = cam_new(40); zcam(cam, lambda u: tuple(PSW + PSN * (0.175 - 0.035 * sm(u)) + u_ * (-0.085 + 0.045 * u) + v_ * (0.060 - 0.015 * u)), lambda u: tuple(PSW + v_ * 0.002 - u_ * 0.002), 0.0008, [(g1 + 3, 0.0022)], roll=lambda u: -7 + 7 * u); go(cam)

elif SHOT == 'B3':     # see-through GLS: button -> computer -> all four wheels
    ta, tb, tc = 3, 14, round(at(WT['chaaron'])); v0 = 12 / 30; sp = lambda f: v0 * (1 - sm((f - tc) / 24)); X = [0.0]
    for f in range(0, F + 6):
        X.append(X[-1] + sp(f))
    xspace(lambda f: X[max(0, min(len(X) - 1, int(f) + 1))]); G = gls_car(coll, cabin=False, engine=False); a = 0
    for f in range(-1, F + 3):
        a += sp(f) / GW_; wheels(G, f, a, a); dv = -2.2 * sm((f - tc) / 6) * (1 - sm((f - tc - 22) / 5)); G['susp'].rotation_euler = (0, math.radians(-dv), 0); G['susp'].keyframe_insert('rotation_euler', frame=f)
    [lin(w) for w in G['wheels']]; gx_ = xmat('gx_body', (0.10, 0.48, 1.0), 0.95, 0.045, 0.85, 0.30, 0.18); gg = xmat('gx_gl', (0.45, 0.80, 1.0), 0.6, 0.02, 0.45, 0.25, 0.1); gt = xmat('gx_ty', (0.10, 0.44, 1.0), 0.9, 0.10, 0.85, 0.40); gm = xmat('gx_me', (0.30, 0.66, 1.0), 0.7, 0.10, 0.75, 0.40)
    for k_, mt in (('body', gx_), ('glass', gg), ('w', gt), ('mech', gm)):
        for o in G['parts'].get(k_, []):
            [o.data.materials.__setitem__(i, mt) for i in range(len(o.data.materials))]
    dm, dp = glow_mat('gx_disc', (0.45, 0.55, 0.70), 0.0, rough=0.35, metal=0.2); GO = lambda f: sm((f - tc) / 5); gt_ = ecol(gt); keyed(gt_, 0, lambda f: tuple(lerp(a, b, GO(f)) for a, b in zip((0.10, 0.44, 1.0), (0.02, 1.0, 0.24)))); keyed(gt_, 1, lambda f: lerp(0.9, 1.9, GO(f)) * (1 + 0.18 * GO(f) * math.sin(f * 0.7))); keyed(dp, 'Base Color', lambda f: tuple(lerp(a, b, GO(f)) for a, b in zip((0.45, 0.55, 0.70), (0.02, 0.55, 0.14)))); dp.inputs['Emission Color'].default_value = (0.03, 1.0, 0.26, 1); keyed(dp, 'Emission Strength', lambda f: 0.05 + 3.4 * GO(f) * (0.85 + 0.15 * math.sin(f * 0.8))); cm, cp_ = glow_mat('gx_cal', (0.95, 0.42, 0.02), 0.6, rough=0.3)
    [o.data.materials.__setitem__(i, dm) for o in G['parts'].get('d', []) for i in range(len(o.data.materials))]; [o.data.materials.__setitem__(i, cm) for o in G['parts'].get('c', []) for i in range(len(o.data.materials))]
    EC = Vector((1.02, 0.30, 0.86)); em, ep = glow_mat('gx_ecu', (0.10, 0.85, 0.45), 0.4, rough=0.3); keyed(ep, 'Emission Strength', lambda f: 0.5 + 3.5 * sm((f - tb + 2) / 3) * (0.8 + 0.2 * math.sin(f * 0.9))); eb = [C.box('ecu', (.26, .34, .085), EC, em, coll, bevel=.018)] + [C.box('ecu_f', (.012, .30, .022), EC + Vector((-.095 + .038 * k, 0, .050)), em, coll, bevel=.003) for k in range(6)]; bt = C.box('btn', (.05, .11, .075), PSW, emit_mat('gx_btn', (1.0, .05, .02), 5.0), coll, bevel=.012)
    m1, o1, r1 = pulse_mat('gx_p1', (1.0, 0.30, 0.03), 1.0, 16.0, 1.0, 0.20); keyin(o1, m1.node_tree, lambda f: (f - ta) / (tb - ta) - 0.5); L1 = tube('gx_l1', [PSW, (0.95, -0.60, 0.90), (1.02, -0.30, 0.90), (1.02, 0.05, 0.88), EC], .012, m1, coll); m2, o2, r2 = pulse_mat('gx_p2', (0.20, 1.0, 0.42), 0.35, 14.0, 2.0, 0.22); keyin(o2, m2.node_tree, lambda f: 0.085 * (f - tb)); keyin(r2.inputs[4], m2.node_tree, lambda f: 0.35 + 13 * sm((f - tb) / 3)); keyin(r2.inputs[3], m2.node_tree, lambda f: 0.10 + 1.1 * sm((f - tb) / 5))
    for sd in (-1, 1):
        ob = [tube('gx_f%d' % sd, [EC, (1.25, 0.18 + sd * .20, 0.80), (1.52, sd * .42, 0.70), (GF_, sd * .62, 0.56)], .012, m2, coll), tube('gx_r%d' % sd, [EC, (0.72, 0.12, 0.62), (0.30, sd * .10, 0.36), (-0.70, sd * .10, 0.34), (-1.22, sd * .34, 0.42), (GR_, sd * .62, 0.54)], .012, m2, coll)]
    k = track_keys({0.0: (3.15, -2.35, 1.95), 0.40: (3.70, -2.55, 2.25), 1.0: (3.75, 2.85, 2.60)}); k = lambda u: ((lambda an, r, z: (0.05 + r * math.cos(an), r * math.sin(an), z))(math.radians(lerp(-50, 33, sm(u * 0.55 + 0.45 * u * u))), lerp(3.05, 4.55, sm(u * 1.3)), lerp(1.95, 2.45, sm(u)))); cam = cam_new(32); cam_on(cam, k, lambda u: (lerp(0.90, 0.22, sm(u * 1.5)), lerp(-0.30, 0.0, sm(u * 1.5)), lerp(0.80, 0.62, u)), shake=0.006, hits=[(tc + 1, 0.03)], roll=lambda u: -5 + 8 * u); go(cam)

elif SHOT == 'P2':     # where the pressure comes back: pump cylinder -> pipe -> brake pads
    studio(); n = 2; T0 = 2; dt = 9.5; bite = T0 + n * dt - 2; pr = lambda f: max(sm((f - T0 - i * dt) / (dt * .42)) * (1 - 0.9 * sm((f - T0 - (i + .55) * dt) / (dt * .42)) * (i < n - 1)) for i in range(n)); sp = [0.0]
    for f in range(0, F + 3):
        sp.append(sp[-1] + 0.50 * (1 if f < bite else max(0.0, 1 - (f - bite) / 12)))
    brake_corner(coll, F, spin=lambda f: sp[max(0, min(len(sp) - 1, int(f)))], clamp=lambda f: 0.15 * pr(f) * (f < bite) + sm((f - bite + 1) / 3) * (f >= bite - 1), hot=lambda f: 0.95 * sm((f - bite) / 6), tyre=False); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith('cl_h')]
    CX, CZ, CY = -0.020, 0.252, -0.055; gl = ghost('p2_gl', (0.62, 0.86, 1.0), 0.75, 0.05, 0.80, 0.42); st = C.mat('p2_st', (0.72, 0.73, 0.75), rough=0.16, metal=1.0); rb_ = C.mat('p2_rb', (0.02, 0.02, 0.022), rough=0.6); am, ap = glow_mat('p2_am', (0.86, 0.21, 0.004), 0.5, rough=0.12, coat=1.0); keyed(ap, 'Emission Strength', lambda f: 0.12 + 0.55 * pr(f)); fp = bs(bpy.data.materials['bd_face']); ht = lambda f: sm((f - bite) / 6); keyed(fp, 'Base Color', lambda f: tuple(lerp(a, b, ht(f)) for a, b in zip((0.66, 0.66, 0.67), (0.30, 0.035, 0.006)))); ax = lambda o: (setattr(o, 'rotation_euler', (0, 0, -math.pi / 2)), o)[1]
    cy = ax(lathe('p2_cy', [(-.105, .033), (.080, .033), (.088, .027), (.092, .010)], gl, coll)); cy.location = (CX, CY, CZ); fl = [ax(lathe('p2_f%d' % i, [(x0, .026), (x0, .040), (x0 + .012, .040), (x0 + .012, .026)], st, coll)) for i, x0 in enumerate((-.112, .076))]; [setattr(o, 'location', (CX, CY, CZ)) for o in fl]
    pi_ = new_empty('p2_pi', coll); parts = [ax(lathe('p2_p1', [(-.012, 0), (-.012, .0285), (.0, .0300), (.012, .0285), (.012, 0)], st, coll)), ax(lathe('p2_p2', [(.012, .010), (.012, .0318), (.020, .0322), (.024, .026), (.024, 0)], rb_, coll)), ax(lathe('p2_rd', [(-.19, 0), (-.19, .0085), (-.012, .0085), (-.012, 0)], st, coll)), ax(lathe('p2_kn', [(-.205, 0), (-.205, .020), (-.19, .022), (-.183, .016), (-.183, 0)], C.mat('p2_red', RED, rough=0.3, coat=0.8), coll))]; [setattr(o, 'parent', pi_) for o in parts]; fd_ = ax(lathe('p2_fl', [(0, 0), (0, .0295), (1, .0295), (1, 0)], am, coll))
    for f in range(0, F + 2):
        x = CX - .078 + .092 * pr(f); pi_.location = (x, CY, CZ); pi_.keyframe_insert('location', frame=f); fd_.location = (x + .024, CY, CZ); fd_.scale = (1, max(.01, CX + .084 - x - .024), 1); fd_.keyframe_insert('location', frame=f); fd_.keyframe_insert('scale', frame=f)
    m1, o1, r1 = pulse_mat('p2_pu', (1.0, 0.26, 0.006), 0.45, 4.2, 2.0, 0.26); keyin(o1, m1.node_tree, lambda f: 0.075 * f); ends = [(CX + .090, CY, CZ), (CX + .130, CY, CZ), (CX + .170, CY - .003, CZ - .010), (.166, -.062, .205), (.140, -.066, .172), (.112, -.064, .158), (.106, -.064, .146)]; tube('p2_in', ends, .0048, m1, coll, 4); tube('p2_out', ends, .0092, gl, coll, 4); C.cyl('p2_nt', .013, .016, (.106, -.064, .146), st, coll, verts=6)
    C.area('k', (0.35, -0.8, 0.6), 0.4, 15, target=(0.0, -0.05, 0.15)); C.area('r', (-0.5, -0.4, 0.6), 0.3, 9, color=(0.55, 0.78, 1), target=(0.05, 0, 0.1)); C.area('b', (0.05, 0.3, 0.55), 0.25, 7, color=(1, 0.85, 0.7), target=(-0.1, 0, 0.2)); k = track_keys({0.0: (-0.150, -0.44, 0.355), 0.36: (-0.055, -0.45, 0.340), 0.66: (0.250, -0.33, 0.285), 1.0: (0.320, -0.215, 0.255)}); t = track_keys({0.0: (-0.040, -0.055, 0.205), 0.36: (0.000, -0.055, 0.185), 0.66: (0.085, -0.02, 0.095), 1.0: (0.100, -0.004, 0.075)})
    cam = cam_new(44); zcam(cam, k, t, 0.0015, [(bite + 1, 0.005)], roll=lambda u: -7 + 10 * u); go(cam)

elif SHOT == 'G2':     # a lower gear bites: teeth in teeth, the engine holds the car back
    studio(); g1 = 5; st = C.mat('g2_st', (0.60, 0.61, 0.64), rough=0.24, metal=1.0); dk = C.mat('g2_dk', (0.20, 0.21, 0.23), rough=0.35, metal=1.0); og, op = glow_mat('g2_or', (0.95, 0.30, 0.015), 0.0, rough=0.28, coat=0.6, metal=0.2); keyed(op, 'Emission Strength', lambda f: 0.06 + 0.42 * sm((f - g1) / 4) * (0.8 + 0.2 * math.sin(f * 0.8))); na, nb = 17, 31; ra, rb_ = .051, .093; d = ra + rb_ - .0004; ph = math.radians(62); A_ = Vector((-.060, 0, -.050)); B_ = A_ + Vector((math.cos(ph) * d, 0, math.sin(ph) * d)); hx = .26
    a = spur('g2_a', na, ra, .040, og, coll, helix=hx, bore=.012); b = spur('g2_b', nb, rb_, .036, st, coll, helix=-hx * na / nb, bore=.016); c_ = spur('g2_c', 25, .075, .026, dk, coll, helix=.2, bore=.012); w = 0.0; Q = []
    for f in range(-1, F + 3):
        Q.append(w); w += 0.36 * (1 - 0.72 * sm((f - g1) / 12))
    for f in range(-1, F + 3):
        qb = Q[f + 1]; y = -.062 * (1 - sm((f + 1) / (g1 + 1))); a.location = A_ + Vector((0, y, 0)); c_.location = A_ + Vector((0, y + .052, 0)); b.location = B_; qa = -qb * nb / na; b.rotation_euler = (0, -(ph + math.pi + math.pi / nb) - qb, 0); a.rotation_euler = (0, -ph - qa - (0.10 * (1 - sm((f + 1) / g1))), 0); c_.rotation_euler = a.rotation_euler
        for o in (a, b, c_):
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    [lin(o) for o in (a, b, c_)]; C.cyl('g2_s1', .012, .37, A_ + Vector((0, .080, 0)), dk, coll, verts=40, rot=(math.pi / 2, 0, 0)); C.cyl('g2_s2', .016, .30, B_ + Vector((0, .115, 0)), dk, coll, verts=40, rot=(math.pi / 2, 0, 0)); mp = A_ + (B_ - A_) * (ra / d)
    C.area('k', (0.35, -0.7, 0.55), 0.4, 13, target=mp); C.area('r', (-0.5, -0.2, 0.4), 0.3, 9, color=(0.55, 0.78, 1), target=mp); cam = cam_new(42); zcam(cam, lambda u: tuple(mp + Vector((-0.135 + 0.075 * sm(u), -0.200 + 0.012 * u, 0.085 - 0.045 * sm(u)))), lambda u: tuple(mp + Vector((0.010, 0.004, 0.010))), 0.0010, [(g1 + 1, 0.006)], roll=lambda u: -10 + 9 * u); go(cam)

elif SHOT == 'G3':     # the speed comes down
    day(0.25, 0.5); C.box('ip', (3, 0.05, 3), (0, 0.035, 0), C.mat('ip', (0.020, 0.022, 0.028), rough=0.85), coll, bevel=0.01); v = lambda f: 112 - 38 * sm((f - 1) / 11) - 32 * sm((f - 15) / (NC - 17)) + 1.6 * math.sin(f * 1.9); speedo(coll, (0, 0, 0), 0.085, F, v); speedo(coll, (0.215, 0.004, -0.012), 0.062, F, lambda f: 60 + 55 * sm((f - 1) / 4) - 45 * sm((f - 6) / 10) + 42 * sm((f - 15) / 4) - 50 * sm((f - 20) / 14)); torus('hood', 0.115, 0.012, (0, 0.0, 0), C.mat('ip2', (0.05, 0.053, 0.06), rough=0.5), coll, rot=(math.pi / 2, 0, 0))
    C.area('k', (-0.45, -0.35, 0.55), 0.35, 5, target=(0, 0, 0)); C.area('k2', (0.5, -0.25, -0.25), 0.3, 2.2, color=(0.12, 1.0, 0.35), target=(0, 0, 0)); cam = cam_new(36); zcam(cam, lambda u: (0.09 - 0.10 * sm(u), -0.255 + 0.07 * sm(u), 0.05 - 0.05 * u), lambda u: (0.006, 0, 0.0), 0.003, [(2, 0.006), (16, 0.005)], roll=lambda u: 12 - 13 * u); go(cam)
