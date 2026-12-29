"""TYRE PHAT GAYA (Part 3).  usage: PYTHONHASHSEED=0 python3 tyre_shots.py -- shot=A1 [res=..] [spp=..] [probe] [pq=..] [out=..]"""
import sys
sys.path.insert(0, '/home/user/projecttyre/scripts')
from tyre_base import *
at = lambda t: (t - ST[SHOT]) * FPS + 1
DAYX = dict(body=(0.010, 0.17, 0.95), e=1.05, a0=0.52, hot=2.2, gloss=1.0)
SUN_L, SUN_F = (-48, 0, -32), (-47, 0, -66)

def hero(burst=None, **k):
    R = cool(solid(xray_car(coll, **dict(DAYX, **k)))); return R


def flat(R, i=1, d=.062):
    """wheel i stands on its rim: the wheel sinks and the body leans on that corner"""
    w = R['wheels'][i]; w.location.z = HR_ - d
    return dict(roll=math.degrees(.55 * d / .745) * (-1 if i % 2 else 1), pitch=-1.1 if i < 2 else 1.1)


def hot_rub(f0):
    """rubber that has just been cooked: glows orange in the cracks and cools down after frame f0"""
    if 'hot_rub' in bpy.data.materials: return bpy.data.materials['hot_rub']
    m = C.mat('hot_rub', (.022, .020, .020), rough=.7); nd, ln = m.node_tree.nodes, m.node_tree.links; p = bs(m); tc = nd.new('ShaderNodeTexCoord'); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 24; ns.inputs['Detail'].default_value = 5; ln.new(tc.outputs['Object'], ns.inputs[0]); cr = nd.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .47, (0, 0, 0, 1); e[1].position, e[1].color = .72, (1.0, .30, .03, 1); q = e.new(.56); q.color = (.75, .035, .003, 1); ln.new(ns.outputs[0], cr.inputs[0]); ln.new(cr.outputs[0], p.inputs['Emission Color'])
    keyed(p, 'Emission Strength', lambda f: .7 + 3.2 * math.exp(-max(0, f - f0) / 7)); return m


def wall_off():
    for o in [o for o in bpy.data.objects if o.name.startswith('fw_r') and not o.name.startswith(('fw_rib', 'fw_rubber'))]: bpy.data.objects.remove(o, do_unlink=True)


def tint(m, c, k=None):
    """emission colour (and strength) of a see-through material"""
    e = ecol(m); e.inputs[0].default_value = (*c, 1)
    if k is not None: e.inputs[1].default_value = k
    return e



def go(cam):
    import sys
    sc=bpy.context.scene
    for f in (1,10,18,19,20,25,30):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); c=cam.matrix_world.translation; L=[]
        for ins in dg.object_instances:
            o=ins.object
            if o.type!='MESH' or o.name.startswith(('cb_','hw_','cab','bl','rk')): continue
            m=ins.matrix_world; bb=[m@Vector(v) for v in o.bound_box]; lo=[min(b[i] for b in bb) for i in range(3)]; hi=[max(b[i] for b in bb) for i in range(3)]
            dd=math.sqrt(sum(max(lo[i]-c[i],0,c[i]-hi[i])**2 for i in range(3)))
            if dd<7 and max(hi[i]-lo[i] for i in range(3))>1.0: L.append((round(dd,1),o.name,[round(x,1) for x in lo],[round(x,1) for x in hi],o.parent.name if o.parent else None))
        print('DBG',f,sorted(L,key=str)[:12])
    sys.exit()

if SHOT in ('A1', 'A2', 'E4'):      # wheel-high beside the front left tyre at 100: it swells... and bursts on "phat gaya"
    B_ = SHOT == 'A2'; V_ = 27.0; day_m(0.95, 4.6, (-50, 0, 150));
    e = grab_new(lambda: hiway(coll, -60 - 60 * (SHOT == 'E4'), 150)); E_ = SHOT == 'E4'; o_ = -NCUT['E4'] if E_ else 0 if not B_ else NCUT['A1']; s0 = V_ * o_ / 30
    slo = lambda f: f if not B_ or f <= 3 else 3 + (f - 3) * .30
    for f in range(-1, F + 3): e.location = (-(s0 + V_ * slo(f) / 30), 0, 0); e.keyframe_insert('location', frame=f)
    lin(e); R = hero(); car_tyre(R, coll); c = Vector((HFA, HYW, HR_)); fb = 3; a = 0
    for f in range(-1, F + 3):
        g = f - fb if B_ else -1; R['susp'].rotation_euler = ((-.055 * (1 - math.exp(-max(0, g) / 3) * math.cos(max(0, g) * .7)), .035 * (1 - math.exp(-max(0, g) / 3) * math.cos(max(0, g) * .7)), 0) if g > 0 else (0.004 * math.sin((f + o_) * 1.3), 0.003 * math.sin((f + o_) * .9), 0)); R['susp'].location = (0, 0, .006 * math.sin((f + o_) * 1.9)); [R['susp'].keyframe_insert(k, frame=f) for k in ('rotation_euler', 'location')]; wheels(R, f, 1.073 * (slo(f) + o_), 1.073 * (slo(f) + o_), 0.0)
    lin(R['susp']); [lin(w) for w in R['wheels']]; cam = cam_new(27)
    if E_:
        w_ = lambda u: sm(min(1.0, (fr(u) - 1) / (NC - 1))); cam_on(cam, lambda u: (HFA + 1.05 - 7.6 * (1 - w_(u)), HYW + 1.02 + 2.6 * (1 - w_(u)) + 1.2 * math.sin(math.pi * w_(u)), .30 + 6.2 * (1 - w_(u)) ** 1.25), lambda u: (HFA - .10 - 1.0 * (1 - w_(u)) - 1.2 * math.sin(math.pi * w_(u)), HYW - .05 - .7 * (1 - w_(u)), .43 * w_(u) + .1 * (1 - w_(u))), shake=.014, roll=lambda u: 9 * (1 - w_(u)) - 7 * w_(u)); go(cam)
    elif not B_:
        cam_on(cam, lambda u: (HFA + 1.05 - 0.45 * sm(u), HYW + 1.02 - 0.34 * sm(u), .30 - .05 * u), lambda u: (HFA - .10 + .06 * u, HYW - .05, .43 - .03 * u), shake=.014, roll=lambda u: -7 + 5 * u); go(cam)
    else:
        w = R['wheels'][1]; old = [o for o in w.children if o.name.startswith('tt')][0]; show(old, fb, on=False); t = tyre_mesh('torn', coll, rubber(), warp=torn_warp()); t.parent = w; show(t, fb); w.keyframe_insert('location', frame=fb)
        for f in range(fb, F + 3): w.location = (HFA, HYW, HR_ - .062 * min(1, (f - fb) / 2)); w.keyframe_insert('location', frame=f)
        chunks(coll, F, c, fb, n=30, seed=3, v0=(2.5, 9.5), base=(-7.0, 0, 0), drag=.9, side=1, t_scale=.42); strips(coll, F, c, fb, seed=4, base=(-3.0, 0, 0), t_scale=.40, aim=Vector((.62, .72, .10))); dm = smoke_mat('bst', (0.86, 0.85, 0.83), (0.40, 0.40, 0.42))
        smoke(cam, lambda f: c + Vector((0, .10, .02)), fb - .5, fb + 3, per=9, vel=lambda f: Vector((-1.5, 2.6, .8)), s0=.16, s1=1.15, life=20, alpha=.72, seed=5, up=1.6, spread=2.6, mat=dm, drag=3.5); smoke(cam, lambda f: c + Vector((-.15, .02, -.20)), fb + 3, F, per=1.6, vel=lambda f: Vector((-9, .5, .4)), s0=.18, s1=1.1, life=16, alpha=.40, seed=9, up=.8, spread=.7)
        cam_on(cam, lambda u: (HFA + .60 + .22 * sm(u * 2), HYW + .68 + .42 * sm(u * 2), .25 + .07 * sm(u)), lambda u: (HFA - .04 - .08 * u, HYW - .05, .40 + .04 * u), shake=.016, roll=lambda u: -2 + 9 * u, hits=[(fb, .15), (fb + 9, .05)]); go(cam)

elif SHOT == 'A3':     # panic: the foot leaps from the accelerator and slams the brake
    H0 = round(at(WT['brake'])) - 4; pr = lambda f: 1.78 * pb(f, H0, 2.4, 0.05); fc = foot_set(press_b=pr, press_a=lambda f: 0.9 * (1 - sm((f - 1) / 4)), glow_b=lambda f: 0.15 + 2.6 * sm((f - H0 - 1) / 3) * (0.72 + 0.28 * math.cos((f - H0) * 0.9))); p0 = on(fc, 'acc', 0); hv = on(fc, 'brk', 0, off=0.105, dp=-9, yaw=0); d0 = on(fc, 'brk', H0, yaw=0)
    ps = lambda f: mix(p0, hv, sm((f - 1) / max(2, H0 - 5))) if f < H0 - 3 else mix(hv, d0, ((f - H0 + 3) / 3) ** 2) if f <= H0 else on(fc, 'brk', f, yaw=0)
    right_foot(coll, F, ps, knee=lambda f: (0.02 + 0.13 * pr(f) / 1.78, 0.06, 0.80 - 0.05 * pr(f) / 1.78)); lamp('gl', (0.80, YB, 0.10), lambda f: 1.3 * sm((f - H0 - 1) / 3), (1.0, 0.06, 0.02)); C.area('cl', (0.48, 0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.66, 0.09, 0.14))
    cam = cam_new(25); q = lambda u: sm(min(1, fr(u) / (H0 + 3))); zcam(cam, lambda u: (0.48 + 0.18 * q(u), 0.43, 0.235 - 0.105 * q(u)), lambda u: (0.545 + 0.125 * q(u), 0.05 + 0.03 * q(u), 0.165 - 0.030 * q(u)), 0.004, [(H0 + 2, 0.045)], roll=lambda u: -9 + 11 * sm(u)); go(cam)

elif SHOT == 'A4':     # the car spins across the expressway
    day_m(0.95, 4.6, (-47, 0, 30)); rd = hiway(coll, -60, 90); R = hero(); K = dict(s0=4.0, v0=17.0, a=9.0, y0=0.4, y1=3.6, turn=330.0, f0=1); car_tyre(R, coll, burst=1); flat(R); spin_car(R, rd, K); cam = cam_new(25); sp = lambda f: spin_path(f, K)
    for i, (x, sd) in enumerate(((HRA, -1), (HRA, 1), (HFA, 1))):
        pt = rear_pts(rd, sd, K, x=x); skid('sk%d' % i, pt, 1, 34, w=0.19, a=0.9); smoke(cam, rear_pts(rd, sd, K, x=x, h=0.12), 0, F - 1, per=2.0, s0=0.40, s1=2.2, life=24, alpha=0.58, seed=4 + i, up=0.7, spread=0.7)
    chunks(coll, F, (6.5, 1.4, .3), 1, n=16, seed=8, v0=(2, 7), base=(6, 0, 0), drag=.7)
    cam_on(cam, lambda u: rd.p(sp(fr(u) - 2)[0] - 4.9 + 1.2 * u, -1.4 + 1.5 * u, 2.5 + 0.7 * sm(u)), lambda u: rd.p(sp(fr(u))[0] + 0.45, sp(fr(u))[1] * 0.92, 0.25), shake=0.03, roll=lambda u: 7 - 13 * sm(u), hits=[(3, 0.06), (18, 0.05)]); go(cam)

elif SHOT == 'C1':     # the 3-crore Maybach glides past
    day_m(0.95, 4.6, SUN_F); rd = hiway(coll, -60, 120); G = gls_car(coll); v = 22 / 30; GS = lambda f: 2.0 + v * f; drive_road(G, rd, F, GS, lambda f: 0.0); gls_driver(G)
    k = track_keys({0.0: (1.05, 2.12, 0.50), 0.42: (3.55, 2.35, 0.60), 1.0: (5.30, 0.95, 0.80)}); t = track_keys({0.0: (1.68, 0.3, 0.60), 0.42: (1.75, 0.1, 0.86), 1.0: (2.0, 0.0, 0.98)}); q = lambda u: sm(u) * 0.6 + u * 0.4; cam = cam_new(25); cam_on(cam, lambda u: cpt(rd, GS(fr(u)), 0, 0, k(q(u))), lambda u: cpt(rd, GS(fr(u)), 0, 0, t(q(u))), shake=0.012, roll=lambda u: -7 + 8 * sm(u)); go(cam)

elif SHOT == 'C2':     # ...or a normal car: side by side
    day_m(0.95, 4.6, SUN_F); rd = hiway(coll, -80, 90); G = gls_car(coll); R = hero(); car_tyre(R, coll); v = 22 / 30; S = lambda f: 2 + v * f; drive_road(G, rd, F, S, lambda f: 0.3); drive_road(R, rd, F, lambda f: S(f) + 1.0 + .5 * sm(f / F), lambda f: 3.25); gls_driver(G); cam = cam_new(27)
    cam_on(cam, lambda u: rd.p(S(fr(u)) + 6.9 - .9 * sm(u), 4.7 - 2.7 * sm(u), .62 + .25 * u), lambda u: rd.p(S(fr(u)) + 1.6, 2.35 - .45 * sm(u), .72), shake=.012, roll=lambda u: 8 - 8 * sm(u)); go(cam)

elif SHOT == 'C3':     # the same mistake: both slide in step, seen from above
    day_m(0.95, 4.6, (-42, 0, 40)); rd = hiway(coll, -60, 90); G = gls_car(coll); R = hero(); car_tyre(R, coll, burst=1); flat(R); gls_driver(G); cam = cam_new(26); f0 = 2; te = 40; S = lambda f: 3 + 15 / 30 * f - .5 * 7.5 * (max(0, f - f0) / 30) ** 2; Y_ = lambda f: math.radians(76) * sm((f - f0) / 26); D_ = lambda f: 1.5 * sm((f - f0) / 26)
    for D, v0, ds in ((G, -3.3, 0.0), (R, 2.9, .3)):
        for f in range(-1, F + 3): pose(D, rd, f, S(f) + ds, v0 + D_(f), Y_(f), math.radians(-1.8), math.radians(-3.2 * sm((f - f0) / 5)), 0); wheels(D, f, .8 * min(f, f0), .8 * min(f, f0), 0)
        lin(D['root']); lin(D['susp']); [lin(w) for w in D['wheels']]; xf, xr, yy = (GF_, GR_, GY_) if D is G else (HFA, HRA, HYW)
        for i, (x, sd) in enumerate(((xr, -1), (xr, 1), (xf, 1), (xf, -1))):
            pt = lambda f, x=x, sd=sd, v0=v0, ds=ds, yy=yy, h=.008: cpt(rd, S(f) + ds, v0 + D_(f), Y_(f), (x, sd * yy, h)); skid('sk%d%d' % (i, D is G), pt, f0, F + 2, w=.21, a=.9)
            if i < 3: smoke(cam, lambda f, pt=pt: pt(f, h=.12), f0, F, per=1.3, s0=.4, s1=2.0, life=22, alpha=.50, seed=40 + i + 7 * (D is G), up=.6, spread=.6)
    cam_on(cam, lambda u: rd.p(S(fr(u)) * .9 - 5.4 + 1.2 * u, .3, 8.6 + 1.0 * sm(u)), lambda u: rd.p(S(fr(u)) + .5, .55, 0), shake=.02, roll=lambda u: -8 + 14 * sm(u)); go(cam)

elif SHOT in ('W1', 'W3'):     # why: the burst corner drags like an anchor / then the brake throws all the weight on it
    W3 = SHOT == 'W3'; Bf = round(at(WT['brake2'])) - 2 if W3 else 999; V_ = lambda f: .62 * (1 - .75 * sm((f - Bf) / 9)); X = [0.0]
    for f in range(0, F + 6): X.append(X[-1] + V_(f))
    x_ = lambda f: X[max(0, min(len(X) - 1, int(f) + 1))]; xspace(x_, e=1.15); R = cool(xray_car(coll, body=(0.05, 0.33, 1.0), e=0.85, a0=0.09, gloss=0.25)); a = 0
    hm, hp = glow_mat('hot_t', (0.55, 0.012, 0.006), 1.0, rough=0.5); bs(hm).inputs['Emission Color'].default_value = (1.0, .030, .006, 1); pu = lambda f: 1.9 + .7 * math.sin(f * .75); keyed(hp, 'Emission Strength', pu); w = R['wheels'][1]
    for o in list(w.children):
        if o.name.endswith('_ty') or '_ty' in o.name: bpy.data.objects.remove(o, do_unlink=True)
    t_ = tyre_mesh('torn', coll, hm, warp=torn_warp(gap=(.6, 1.7))); t_.parent = w; w.location.z = HR_ - .062; lk = R['front'] if W3 else None
    pull = lambda f: sm((f - 6) / (F - 8)) if not W3 else 1.0; dv = lambda f: sm((f - Bf) / 6) * (1 + .18 * math.exp(-max(0, f - Bf - 6) / 5) * math.sin((f - Bf) * .7)) if W3 else 0.0
    for f in range(-1, F + 3):
        a += V_(f) * (0 if W3 and f > Bf else 1) / HR_; wheels(R, f, a, a, math.radians(-3 * pull(f))); R['root'].location = (0, (1.55 if not W3 else .25) * pull(f) + (.55 * sm((f - Bf) / 20) if W3 else 0), 0); R['root'].rotation_euler = (0, 0, math.radians(9 * pull(f) + (9 * sm((f - Bf) / 18) if W3 else 0) + .5 * math.sin(f * 1.4))); R['susp'].rotation_euler = (math.radians(-2.6 - .4 * math.sin(f * 1.7) - 1.6 * dv(f)), math.radians(1.1 + 3.4 * dv(f)), 0); R['susp'].location = (0, 0, -.012 - .02 * dv(f)); [R['root'].keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler')]; [R['susp'].keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler')]
    [lin(q) for q in R['wheels'] + [R['root'], R['susp']]]; cam = cam_new(28); lamp('rl', (HFA + .15, 1.55, .25), lambda f: 9 * pu(f) / 2.6, (1.0, .06, .02), r=.1); C.area('k', (2, -3, 4), 2.0, 60, color=(.7, .87, 1), target=(0, 0, .5)); [setattr(o, 'visible_glossy', False) for o in bpy.data.objects if o.type == 'LIGHT' and (o.name.startswith('rl') or o.name.startswith('k'))]; print('LIGHTS', [(o.name, o.visible_glossy) for o in bpy.data.objects if o.type == 'LIGHT']); sm_ = smoke_mat('xsm', (.72, .60, .58), (.30, .16, .16), .55)
    wp = lambda f, h=.08: Vector((HFA - .15, HYW + (1.55 if not W3 else .25) * pull(f) + (.55 * sm((f - Bf) / 20) if W3 else 0) + .15 * pull(f), h)); smoke(cam, wp, 0, F, per=1.5, vel=lambda f: Vector((-9, 0, .3)) * (V_(f) / .62), s0=.15, s1=1.0, life=18, alpha=.36, seed=3, up=.6, spread=.5, mat=sm_)
    if not W3:
        cam_on(cam, lambda u: (HFA + 1.30 + 1.15 * sm(u), 2.15 + .30 * sm(u), .42 + .75 * sm(u)), lambda u: (HFA - .05 - .75 * sm(u), .80 + .25 * sm(u), .30 + .08 * u), shake=.010, roll=lambda u: -8 + 11 * sm(u)); go(cam)
    else:
        for i in (0, 2, 3):
            pass
        for m in (R['front'], R['hot']):
            e = ecol(m)
            for f in range(0, F + 2): g = sm((f - Bf) / 3); e.inputs[0].default_value = (*[lerp(a_, b_, g) for a_, b_ in zip((.08, .40, 1.0), (1.0, .05, .01))], 1); e.inputs[0].keyframe_insert('default_value', frame=f)
        for i, (xx, sd) in enumerate(((HFA, -1), (HRA, 1), (HRA, -1))): smoke(cam, lambda f, xx=xx, sd=sd: Vector((xx - .1, sd * HYW + .5, .08)), Bf, F, per=1.3, vel=lambda f: Vector((-4, 0, .3)), s0=.15, s1=1.0, life=16, alpha=.36, seed=13 + i, up=.7, spread=.5, mat=sm_)
        cam_on(cam, lambda u: (3.25 - .45 * sm(u), 2.45 - .4 * u, .34 + .12 * u), lambda u: (.62 + .10 * sm(u), .30, .56 - .05 * u), shake=.010, roll=lambda u: 6 - 10 * sm(u), hits=[(Bf + 2, .06)]); go(cam)

elif SHOT == 'W2':     # it PULLS: the wheel is torn towards the burst side
    ride(v=22, s0=4, yaw=lambda f: 0.10 * sm(f / F), vv=.4, span=(-60, 120)); cab(); tw = lambda f: 6 + 40 * sm((f - 2) / 7) - 14 * sm((f - 11) / 8) + 2.2 * math.sin(f * 1.9); h = driver(turn=tw, grip_k=1.15); belt(h); face_light(1.05); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith('cb_scr')]
    h.face(1, 'shock', ramp=1); hu.act(h, 3, ramp=2, BrowDown=1.0, NoseSneer=0.8, EyeSquint=0.5, MouthStretch=0.9, MouthUpperUp=0.7, MouthLowerDown=0.8, JawOpen=0.12, CheekSquint=0.7); hu.look(h, 1, 0.1, -0.05, 1)
    rb.pose_add(h, 1, {'Head': (-5, 0, 0), 'Spine2': (4, 0, 0)}, ramp=1); rb.pose_add(h, 11, {'Head': (-21, -12, 6), 'Spine2': (7, -9, 0), 'Spine1': (3, -4, 0)}, ramp=8); cam = cam_new(27); zcam(cam, lambda u: (0.56 - 0.07 * sm(u), 0.34 - 0.20 * u, 1.10 + 0.02 * u), lambda u: (0.0 - 0.04 * u, 0.01, 0.985 + 0.02 * u), 0.008, [(3, 0.03), (11, 0.018)], roll=lambda u: -10 + 17 * u); go(cam)

elif SHOT == 'W4':     # control gone: inside the spinning car
    yw = lambda f: math.radians(-10 + 235 * (max(0.0, f + 1) / (F + 1)) ** 0.92); ride(v=11, s0=2, yaw=yw, vv=-1.0, span=(-60, 100), sun=(-50, 0, -28)); su = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'][0]; r0 = su.rotation_euler.to_quaternion(); su.rotation_mode = 'QUATERNION'; lq = None
    for f in range(-1, F + 3):
        q = Quaternion((0, 0, 1), -(yw(f) - yw(8))) @ r0; q = -q if lq is not None and lq.dot(q) < 0 else q; lq = q.copy(); su.rotation_quaternion = q; su.keyframe_insert('rotation_quaternion', frame=f)
    lin(su); cab(); h = driver(turn=lambda f: -22 * math.sin(f * 0.30 + 0.6) + 4 * math.sin(f * 1.7)); belt(h); face_light(1.05)
    h.face(1, 'shock', ramp=1); hu.act(h, 1, ramp=1, BrowInnerUp=1.0, EyeWide=1.0, JawOpen=0.55, MouthStretch=0.8, NoseSneer=0.4, MouthLowerDown=0.5); hu.act(h, 8, ramp=4, BrowInnerUp=1.0, EyeWide=1.0, JawOpen=0.85, MouthStretch=0.9, NoseSneer=0.7, MouthLowerDown=0.7, MouthUpperUp=0.6); hu.act(h, 19, ramp=4, BrowDown=0.7, EyeSquint=0.8, JawOpen=0.55, MouthStretch=1.0, NoseSneer=0.9, MouthLowerDown=0.8, MouthUpperUp=0.7); hu.look(h, 1, -0.5, 0.0, 1); hu.look(h, 13, 0.5, 0.05)
    rb.pose_add(h, 1, {'Head': (-2, -8, -6), 'Spine2': (2, -5, 0)}, ramp=1); rb.pose_add(h, 9, {'Head': (-8, -20, -10), 'Spine2': (4, -11, 0), 'Spine1': (0, -6, 0)}, ramp=8); rb.pose_add(h, 22, {'Head': (-9, -12, -3), 'Spine2': (5, -9, 0), 'Spine1': (1, -6, 0)}, ramp=9)
    cam = cam_new(31); zcam(cam, lambda u: (0.46 - 0.08 * sm(u), 0.24 - 0.26 * u, 1.15 + 0.02 * u), lambda u: (-0.18, 0.06 - 0.04 * u, 1.055), 0.012, [(2, 0.03), (12, 0.024), (21, 0.02)], roll=lambda u: 15 - 27 * sm(u)); go(cam)

elif SHOT == 'Q1':     # "so what do you do?"
    ride(v=22, s0=-10, vv=3.4, span=(-60, 120)); cab(); h = driver(turn=lambda f: 7 * math.sin(f * 0.5)); belt(h); face_light(1.05); q2 = round(at(WT['kya'])) - 2
    h.face(1, 'shock', w=0.7, ramp=1); hu.act(h, 2, ramp=2, BrowInnerUp=1.0, EyeWide=0.9, JawOpen=0.35, MouthStretch=0.5); hu.act(h, q2, ramp=4, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=0.14, MouthFrown=0.7); hu.look(h, 1, 0.3, -0.05, 1); hu.look(h, 7, -0.02, 0.02)
    rb.pose_add(h, 1, {'Head': (-4, 0, 14)}, ramp=1); rb.pose_add(h, 7, {'Head': (0, 0, -2)}, ramp=6); rb.pose_add(h, q2 - 2, {'Head': (-6, 9, -3)}, ramp=6); cam = cam_new(42); zcam(cam, lambda u: (0.48 - 0.20 * sm(u), -0.12 + 0.09 * u, 1.06 + 0.05 * sm(u)), lambda u: (-0.20, 0.0, 1.075 + 0.015 * u), 0.004, [(3, 0.012)], roll=lambda u: 7 - 9 * sm(u)); go(cam)

elif SHOT in ('S1', 'S2'):     # both hands clamp the wheel / hold it, green
    k_ = round(at(WT['kaske'])) if SHOT == 'S1' else -9; ride(v=22, s0=-10 if SHOT == 'S1' else 14, vv=3.5, span=(-60, 140)); cab(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith('cb_scr')]; tw = (lambda f: 6 * math.sin(f * .55) * (1 - .9 * sm((f - k_) / 6))) if SHOT == 'S1' else (lambda f: 1.4 * math.sin(f * .3)); H_ = {}
    gap = lambda f: .13 * (1 - sm((f - k_ + 7) / 7)) if SHOT == 'S1' else 0.0
    for sd, sg in (('L', 1), ('R', -1)):
        fd = Vector((0.72, -0.18 * sg, 0.66)).normalized(); pn = Vector((0.62, -0.30 * sg, -0.72)); pn = (pn - fd * pn.dot(fd)).normalized(); H_[sd] = dict(T=lambda f, sg=sg, fd=fd, pn=pn: Vector(rim_pt(bpy.data.objects['wheel_root'], None, sg * 52 + tw(f))) - fd * (.090 + .3 * gap(f)) - pn * (.026 + gap(f)), FD=fd, PN=pn, ks={1: (.42, .15), k_ - 4: (.35, .1), k_ + 1: (1.10, 1.05)} if SHOT == 'S1' else {1: (1.08, 1.05)}, el=(-0.15, 0.55 * sg, -1.0))
    h = driver(turn=tw, lh=H_['L'], rh=H_['R']); belt(h); face_light(1.05); hm = bpy.data.materials['cb_leather'].copy(); hm.name = 'sw_g'; [o.data.materials.__setitem__(0, hm) for o in bpy.data.objects if o.name.startswith('sw_rim')]; m = bs(hm); m.inputs['Emission Color'].default_value = (.03, 1.0, .20, 1); keyed(m, 'Emission Strength', lambda f: .50 * sm((f - k_) / 5) * (.85 + .15 * math.sin(f * .4))); h.face(1, 'neutral', ramp=1)
    if SHOT == 'S1':
        hu.act(h, 2, ramp=2, BrowDown=.6, EyeSquint=.3); cam = cam_new(21); zcam(cam, lambda u: (0.0 + .04 * sm(u), 0.05 - .05 * u, 1.31 - .04 * sm(u)), lambda u: (0.44, 0.0, 0.875 + .02 * u), 0.004, [(k_, 0.022)], roll=lambda u: 5 - 6 * sm(u)); go(cam)
    else:
        hu.act(h, 1, ramp=1, BrowDown=.45, EyeSquint=.25, MouthPress=.3); hu.act(h, 14, ramp=6, BrowDown=.25, BrowOuterUp=.2, MouthSmile=.2); hu.look(h, 1, 0, 0, 1); rb.pose_add(h, 1, {'Head': (-13, 0, 0), 'Spine2': (3, 0, 0)}, ramp=1); cam = cam_new(27); zcam(cam, lambda u: (0.66 - 0.12 * sm(u), -0.30 + 0.30 * sm(u), 1.13 + 0.02 * u), lambda u: (0.02 - 0.04 * u, 0.0, 0.955 + 0.02 * u), 0.003, roll=lambda u: -7 + 7 * sm(u)); go(cam)

elif SHOT == 'S3':     # held straight: the car stops weaving and tracks its lane
    day_m(0.95, 4.6, (-48, 0, -28)); rd = hiway(coll, -50, 170); R = hero(); car_tyre(R, coll, burst=1); fl = flat(R); v = 23 / 30; S = lambda f: 4 + v * f; dc = lambda f: math.exp(-max(0, f) / 9) * (1 - sm((f - 18) / 10)); Vv = lambda f: 3.5 + .85 * math.sin(f * .42 + .4) * dc(f); drive_road(R, rd, F, S, Vv, yaw=lambda f: .10 * math.cos(f * .42 + .4) * dc(f), roll=lambda f: fl['roll'] + 1.4 * math.sin(f * .42) * dc(f), pitch=lambda f: fl['pitch']); cam = cam_new(24)
    smoke(cam, lambda f: cpt(rd, S(f), Vv(f), 0, (HFA - .2, HYW + .06, .06)), 0, F, per=1.2, s0=.15, s1=1.0, life=18, alpha=.30, seed=5, up=.6, spread=.5, mat=smoke_mat('dst', (.80, .78, .74), (.46, .44, .42)))
    cam_on(cam, lambda u: rd.p(S(fr(u)) - 5.1 + .7 * sm(u), 3.2 + 1.9 * (1 - sm(u)), 1.35 + .30 * sm(u)), lambda u: rd.p(S(fr(u)) + 1.6, 3.5, .60), shake=.018, roll=lambda u: -8 * (1 - sm(u * 1.3))); go(cam)

elif SHOT in ('F1', 'F2'):     # ease the foot off the accelerator, slowly
    F2_ = SHOT == 'F2'; pr = (lambda f: .92 + .05 * math.sin(f * .5) - .10 * sm((f - 30) / 12)) if not F2_ else (lambda f: .82 * (1 - sm((f - 1) / (F * .80)))); of = (lambda f: 0.0) if not F2_ else (lambda f: .070 * sm((f - F * .72) / (F * .28))); fc = foot_set(press_a=pr, glow_a=lambda f: (.55 + .35 * math.sin(f * .42) if not F2_ else .45 + 1.3 * sm(f / (F * .8)))); right_foot(coll, F, lambda f: on(fc, 'acc', f, off=of(f), dp=5 * sm(of(f) / .07)), knee=lambda f: (0.17 - .05 * (1 - pr(f)), -0.02, 0.56 + .05 * (1 - pr(f)))); lamp('gg', (0.74, YA - .06, 0.10), lambda f: .5 + (.7 * sm(f / (F * .8)) if F2_ else 0), (0.08, 1.0, 0.25)); C.area('cl', (0.44, -0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.62, 0.0, 0.14)); cam = cam_new(26); wall_off()
    if not F2_: zcam(cam, lambda u: (0.36 + .14 * sm(u), -0.52 + .08 * sm(u), 0.34 - .12 * sm(u)), lambda u: (0.565 + .05 * sm(u), 0.01, 0.165 - .02 * u), 0.003, roll=lambda u: 8 - 9 * sm(u))
    else: zcam(cam, lambda u: (0.72 - .13 * sm(u), -0.40 - .03 * u, 0.115 + .075 * sm(u)), lambda u: (0.610 - .02 * u, -0.01, 0.150 + .015 * u), 0.003, roll=lambda u: -7 + 9 * sm(u))
    cam.data.clip_start = .002; go(cam)

elif SHOT == 'F3':     # the car slows by itself: 100 -> 60
    day(0.25, 0.5); C.box('ip', (3, 0.05, 3), (0, 0.035, 0), C.mat('ip', (0.020, 0.022, 0.028), rough=0.85), coll, bevel=0.01); speedo(coll, (0, 0, 0), 0.085, F, lambda f: 100 - 48 * sm((f + 2) / (F + 6)) + .5 * math.sin(f * 1.3)); speedo(coll, (0.215, 0.004, -0.012), 0.062, F, lambda f: 92 - 46 * sm((f + 2) / (F + 4))); torus('hood', 0.115, 0.012, (0, 0.0, 0), C.mat('ip2', (0.05, 0.053, 0.06), rough=0.5), coll, rot=(math.pi / 2, 0, 0))
    C.area('k', (-0.45, -0.35, 0.55), 0.35, 5, target=(0, 0, 0)); C.area('k2', (0.5, -0.25, -0.25), 0.3, 2.2, color=(0.12, 1.0, 0.35), target=(0, 0, 0)); cam = cam_new(36); zcam(cam, lambda u: (0.09 - 0.10 * sm(u), -0.265 + 0.07 * sm(u), 0.05 - 0.05 * u), lambda u: (0.006, 0, 0.0), 0.002, roll=lambda u: 10 - 11 * u); go(cam)

elif SHOT == 'B1':     # rolling out: the torn tyre flaps, the car keeps losing speed
    day_m(0.95, 4.6, SUN_F); rd = hiway(coll, -60, 110); R = hero(); car_tyre(R, coll, burst=1); fl = flat(R); S = lambda f: 4 + 5.2 / 30 * f - .5 * 2.4 * (f / 30) ** 2; drive_road(R, rd, F, S, lambda f: 3.5, roll=lambda f: fl['roll'] + .7 * math.sin(f * 1.1), pitch=lambda f: fl['pitch'] + .3 * math.sin(f * 1.3)); cam = cam_new(26)
    smoke(cam, lambda f: cpt(rd, S(f), 3.5, 0, (HFA - .2, HYW + .06, .06)), 0, F, per=1.0, s0=.12, s1=.8, life=16, alpha=.26, seed=5, up=.5, spread=.4, mat=smoke_mat('dst', (.80, .78, .74), (.46, .44, .42)))
    cam_on(cam, lambda u: cpt(rd, S(fr(u)), 3.5, 0, (HFA + 1.05 + .55 * sm(u), 1.75 + .15 * u, .30 + .16 * sm(u))), lambda u: cpt(rd, S(fr(u)), 3.5, 0, (HFA - .15 - .30 * sm(u), .60, .42 + .06 * u)), shake=.012, roll=lambda u: -6 + 8 * sm(u)); go(cam)

elif SHOT == 'B2':     # only now: a light touch on the brake
    k_ = round(at(WT['halka'])); pr = lambda f: .62 * sm((f - k_ + 3) / 13); fc = foot_set(press_b=pr, glow_b=lambda f: .25 + 1.2 * sm((f - k_ + 2) / 9)); m = bs(bpy.data.materials['pd_brk']); m.inputs['Base Color'].default_value = (.02, .62, .09, 1); m.inputs['Emission Color'].default_value = (.02, .62, .09, 1); hv = on(fc, 'brk', 0, off=.050, dp=-5, yaw=0); d0 = on(fc, 'brk', k_ - 3, yaw=0)
    right_foot(coll, F, lambda f: mix(hv, d0, sm((f + 2) / (k_ - 1))) if f <= k_ - 3 else on(fc, 'brk', f, yaw=0), knee=lambda f: (0.02 + 0.05 * pr(f), 0.06, 0.80 - 0.03 * pr(f))); lamp('gg', (0.74, YB, 0.09), lambda f: 1.0 * sm((f - k_ + 2) / 9), (0.08, 1.0, 0.25)); C.area('cl', (0.44, 0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.62, 0.09, 0.14))
    cam = cam_new(25); zcam(cam, lambda u: (0.70 - 0.10 * sm(u), 0.425, 0.130 + 0.075 * sm(u)), lambda u: (0.640 - 0.02 * u, 0.08, 0.150), 0.003, roll=lambda u: 7 - 8 * sm(u)); cam.data.clip_start = .002; go(cam)

elif SHOT == 'B3':     # onto the hard shoulder, hazard lamps on, and stop
    day_m(0.95, 4.6, (-48, 0, -28)); rd = hiway(coll, -50, 110); R = hero(); car_tyre(R, coll, burst=1); fl = flat(R); fs = F - 3; S = stop_path(14.0, 7.5, fs); Vv = lambda f: 3.6 + 3.3 * sm((f + 5) / (fs + 3)); dv = dive(fs, 1.2); drive_road(R, rd, F, S, Vv, yaw=lambda f: math.radians(11) * math.sin(math.pi * min(1, max(0, (f + 5) / (fs + 3)))) , roll=lambda f: fl['roll'], pitch=lambda f: fl['pitch'] + dv(f)); cam = cam_new(26); bl = lambda f: 1.0 if (f + 4) % 14 < 8 else 0.0
    for nm in ('xc_tail', 'xc_lamp'):
        m = bs(bpy.data.materials[nm]); m.inputs['Emission Color'].default_value = (1.0, .26, .004, 1); m.inputs['Base Color'].default_value = (.60, .16, .01, 1); keyed(m, 'Emission Strength', lambda f: .15 + 9.0 * bl(f))
    cam_on(cam, lambda u: rd.p(S(fr(u)) - 4.5 + .4 * u, 4.0 - .5 * u, 1.75 - .25 * u), lambda u: rd.p(S(fr(u)) + .6, Vv(fr(u)) - .15, .55), shake=.010, roll=lambda u: 5 - 6 * sm(u)); go(cam)

elif SHOT == 'T1':     # the shredded tyre, up close
    day_m(0.95, 4.6, SUN_F); rd = hiway(coll, -40, 60); R = hero(); car_tyre(R, coll, burst=1); fl = flat(R); v0 = 5.9; pose(R, rd, 1, 0, v0, 0, math.radians(fl['pitch']), math.radians(fl['roll']), 0); wheels(R, 1, -1.05, 0, math.radians(14)); c = rd.p(HFA, v0 + HYW, .25); rn = random.Random(4); st_ = strips(coll, 2, (0, 0, 0), 0, n=6, seed=12, ground=None); ck = chunks(coll, 2, (0, 0, 0), 0, n=14, seed=9, ground=None); cam = cam_new(34)
    for i, o in enumerate(st_ + ck):
        o.animation_data_clear(); o.hide_render = False; bpy.context.view_layer.update(); a = rn.uniform(-2.3, 1.6); q = rn.uniform(.42, 1.1) if i < 6 else rn.uniform(.35, 1.5); o.location = (c.x + q * math.cos(a) + .1, c.y + .18 + abs(q * math.sin(a)) * .55, .030 if i < 6 else .014); o.rotation_euler = (rn.uniform(-.15, .15) + (math.pi if i % 2 else 0), rn.uniform(-.15, .15), rn.uniform(0, 6.3))
    smoke(cam, lambda f: c + Vector((rn.uniform(-.15, .15), .05, .05)), -20, F, per=.45, s0=.08, s1=.55, life=34, alpha=.20, seed=5, up=.35, spread=.10, mat=smoke_mat('dst', (.80, .80, .80), (.52, .52, .54)))
    cam_on(cam, lambda u: c + Vector((1.45 - .72 * sm(u), .98 - .36 * sm(u), .42 - .22 * sm(u))), lambda u: c + Vector((-.02, .02, .06 - .03 * u)), shake=.004, roll=lambda u: 10 - 13 * sm(u)); go(cam)

elif SHOT in ('T2', 'T3', 'T4', 'T5'):     # one tyre in the dark-blue studio: too full? / no: too EMPTY / it cooks from inside / BOOM
    V_ = .55; roll = SHOT in ('T4', 'T5'); X_ = (lambda f: V_ * f) if roll else (lambda f: 0.0); xspace(X_, half=1.05, e=1.0); bs(bpy.data.materials['xs_floor']).inputs['Roughness'].default_value = .30; bs(bpy.data.materials['xs_floor']).inputs['Coat Weight'].default_value = 0; rm_ = rim('rm', coll, 1 if SHOT == 'T4' else -1); al = C.mat('ty_alloy', (0.62, 0.64, 0.67)); lk = 1.0
    if SHOT == 'T2':
        kn = round(at(WT['nahi'])) - 3; I_ = lambda f: 1.55 * sm((f + 4) / (kn - 6)) * (1 - sm((f - kn) / 5)) + .10 * math.sin(f * 1.5) * sm((f - 8) / 8) * (f < kn); Hh = lambda f: HR_ + .020 * max(0, I_(f)) - .010 * (1 - min(1, max(0, I_(f)))); rot = lambda f: .9
    elif SHOT == 'T3':
        Hh = lambda f: HR_ - .010 - .062 * sm((f - 1) / 6) - .010 * math.exp(-max(0, f - 6) / 4) * math.sin(max(0, f - 6) * .9); I_ = lambda f: -.25 * sm(f / 6); rot = lambda f: .9
    else:
        sq = .058; Hh = lambda f: HR_ - sq - .004 * math.sin(f * 1.2); I_ = lambda f: 0.0; g0 = 0 if SHOT == 'T4' else NCUT['T4']; rot = lambda f: V_ * (f + g0) / HR_ * .55
    if roll:
        hm, hs, hg, hr = heat_mat(); u_ = (lambda f: .25 + .75 * sm(f / (F * .8))) if SHOT == 'T4' else (lambda f: 1.0); keyed_ = [(hs.__setattr__('default_value', 1.25 * u_(f)), hs.keyframe_insert('default_value', frame=f), hg.__setattr__('default_value', .45 + .40 * u_(f)), hg.keyframe_insert('default_value', frame=f), hr.inputs[1].__setattr__('default_value', .20 + (.10 if SHOT == 'T4' else .10 + .30 * sm(f / 16)) * u_(f)), hr.inputs[1].keyframe_insert('default_value', frame=f)) for f in range(0, F + 2)]
        m_ = hm
    else: m_ = None
    ty = dyn_tyre('dyn', coll, F, rot, Hh, I_, half=SHOT == 'T4', m=m_); C.area('k', (.9, -1.5, 1.5), .8, 44, color=(1, .96, .90), target=(0, 0, .3)); C.area('r', (-1.3, .6, 1.1), .5, 42, color=(.45, .75, 1), target=(0, 0, .3)); C.area('r2', (1.2, .9, .8), .5, 26, color=(.45, .75, 1), target=(0, 0, .3)); C.area('lo', (.2, -1.2, .15), .5, 7, color=(.8, .9, 1), target=(0, 0, .2))
    for f in range(-1, F + 3): rm_.location = (0, 0, Hh(f)); rm_.rotation_euler = (0, rot(f), 0); rm_.keyframe_insert('location', frame=f); rm_.keyframe_insert('rotation_euler', frame=f)
    lin(rm_); cam = cam_new(36)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA': o.visible_glossy = o.name.startswith('k')
    if SHOT == 'T4':                                                     # only the far half of the wheel: we look into the hollow of the tyre
        for o in list(rm_.children):
            if o.name.startswith(('rm_b', 'rm_d')): bpy.data.objects.remove(o, do_unlink=True)
        ri = HR_ * .70; b_ = lathe('rm_half', [(.0, ri - .014), (.062, ri - .014), (.080, ri - .004), (.086, ri + .010), (.092, ri + .010), (.092, ri - .006), (.074, ri - .024), (.0, ri - .026), (.0, ri - .014)], al, coll, 128); b_.parent = rm_
    if SHOT == 'T2': cam_on(cam, lambda u: (.62 - .22 * sm(u), -.80 + .10 * sm(u), .40 - .06 * u), lambda u: (0, 0, .325), shake=.003, roll=lambda u: -6 + 8 * sm(u)); go(cam)
    elif SHOT == 'T3': cam_on(cam, lambda u: (.24 - .12 * sm(u), -.72 + .16 * sm(u), .13 - .02 * u), lambda u: (.0, 0, .235 - .07 * sm(u)), shake=.003, roll=lambda u: 5 - 6 * sm(u), hits=[(6, .02)]); go(cam)
    elif SHOT == 'T4':
        lamp('in', (0, .03, .10), lambda f: 1.2 * u_(f), (1.0, .22, .03), r=.05); bpy.data.objects['in'].visible_glossy = False; air(coll, F, lambda f: V_ * f / HR_ * .55, Hh, u_); cam_on(cam, lambda u: (.46 - .40 * sm(u), -.84 + .34 * sm(u), .40 - .14 * sm(u)), lambda u: (0, .02, .29 - .13 * sm(u)), shake=.004, roll=lambda u: -8 + 9 * sm(u)); go(cam)
    else:
        fb = round(at(WT['boom'])); show(ty, fb, on=False); to = tyre_mesh('torn', coll, hot_rub(fb), warp=torn_warp(gap=(-.6, 1.6), sag=.84)); to.parent = rm_; to.rotation_euler = (0, -rot(fb) + .25, 0); show(to, fb); c = Vector((0, 0, Hh(fb)))
        chunks(coll, F, c, fb, n=40, seed=21, v0=(2.0, 8.0), base=(-1, 0, 0), drag=.8, side=-1, t_scale=.42, mat=hot_rub(fb)); strips(coll, F, c, fb, n=8, seed=22, t_scale=.40, aim=Vector((.35, -.9, .15)), mat=hot_rub(fb)); lamp('fl', (.1, -.35, .35), lambda f: (34 * math.exp(-max(0, f - fb) / 2.2) + 5) * (f >= fb), (1.0, .55, .25), r=.15); bpy.data.objects['fl'].visible_glossy = False; bpy.data.objects['fl'].visible_camera = False; dm = smoke_mat('bst', (0.80, 0.80, 0.82), (0.26, 0.28, 0.33), .8)
        smoke(cam, lambda f: c + Vector((.05, -.10, .05)), fb - .5, fb + 3, per=9, vel=lambda f: Vector((.2, 1.2, 1.2)), s0=.14, s1=1.0, life=18, alpha=.34, seed=5, up=1.4, spread=2.4, mat=dm, drag=3.5); jt = lambda u: .004 * sm(fr(u) / fb) * math.sin(fr(u) * 2.6) * (fr(u) < fb)
        cam_on(cam, lambda u: (.40 + jt(u) - .10 * sm(fr(u) / fb) + .14 * sm((fr(u) - fb) / 5), -.80 + .20 * sm(fr(u) / fb) - .34 * sm((fr(u) - fb) / 5), .28 + .04 * u), lambda u: (0, 0, .29 + jt(u)), shake=.004, roll=lambda u: 6 - 9 * sm(u), hits=[(fb, .10), (fb + 7, .03)]); go(cam)

elif SHOT == 'E1':     # "be honest": the finger comes at you
    ride(v=12, s0=-12, vv=3.4, span=(-60, 100)); cab(); q = 5; TP = track_keys({0: (0.10, 0.20, 0.90), q: (0.125, 0.212, 1.020), F + 2: (0.150, 0.202, 1.028)}); fd = Vector((0.86, -0.42, 0.28)).normalized(); pn = Vector((0.30, 0.62, 0.12)); pn = -(pn - fd * pn.dot(fd)).normalized(); jab = lambda f: 0.022 * math.exp(-((f - q - 3) / 2.4) ** 2); AB = {'q': Quaternion()}
    h = driver(turn=lambda f: 2 * math.sin(f * 0.2), lh=dict(T=lambda f: Vector(TP(f)) + fd * jab(f), FD=lambda f: AB['q'] @ fd, PN=lambda f: AB['q'] @ pn, ks={1: (1.0, 0.8), q: (1.35, 1.1)}, idx={1: 0.4, q: -0.16}, el=(-0.5, 0.9, -1.0))); aim(h, 'L', lambda f: Vector((0.54, -0.03, 1.02)), min(q + 7, F), AB); belt(h); face_light(1.05)
    h.face(1, 'neutral', ramp=1); hu.act(h, 1, ramp=1, BrowOuterUpLeft=0.7, BrowInnerUp=0.3, MouthSmile=0.3, EyeSquint=0.3); hu.act(h, q, ramp=4, BrowOuterUpLeft=1.0, BrowInnerUp=0.3, EyeSquint=0.4, JawOpen=0.12, MouthSmile=0.4); hu.look(h, 1, 0, 0, 1); rb.pose_add(h, 1, {'Head': (-8, 0, 0)}, ramp=1); rb.pose_add(h, q + 1, {'Head': (-12, 7, -3), 'Spine2': (6, 0, 0)}, ramp=6); cam = cam_new(33); zcam(cam, lambda u: (0.62 - 0.10 * sm(u), 0.01 + 0.02 * u, 1.10), lambda u: (-0.15, 0.055, 1.065), 0.003, roll=lambda u: -5 + 7 * u); go(cam)

elif SHOT == 'E2':     # "checked the air this month?"  the gauge on the valve stops in the red
    day_m(1.0, 4.4, (-46, 0, -62)); rd = hiway(coll, -30, 50); R = hero(); car_tyre(R, coll); v0 = 6.4; pose(R, rd, 1, 0, v0, 0, 0, math.radians(-1.0), 0); w = R['wheels'][1]; wheels(R, 1, 0, 0, 0); ha = round(at(WT['hawa'])); val = lambda f: 17.5 * sm((f - 5) / 8) * (1 + .10 * math.exp(-max(0, f - 12) / 5) * math.sin((f - 12) * 1.0)) if f > 5 else 0.0
    old = [o for o in w.children if o.name.startswith('tt')][0]; bpy.data.objects.remove(old, do_unlink=True); ty = dyn_tyre('dyn', coll, 2, lambda f: 0.0, lambda f: HR_ - .040, lambda f: -.1, m=rubber()); ty.parent = R['root']; ty.location = (HFA, HYW, 0); w.location.z = HR_ - .040; va = math.pi / 5; gx = gauge(coll, F, val); vp = rd.p(HFA + (HR_ * .7 - .030) * math.cos(-va), v0 + HYW + .10 * .80 + .012, HR_ - .040 + (HR_ * .7 - .030) * math.sin(va))
    fz = Vector((.50, .66, .42)).normalized(); ax = Vector((-.30, .92, -.10)); ax = (ax - fz * ax.dot(fz)).normalized(); xx = ax.cross(fz); bpy.data.objects['gg_face'].rotation_euler = (0, 0, math.atan2(ax.z, xx.z) - math.pi / 2); Mx = Matrix((xx, ax, fz)).transposed(); L_ = .038 * 1.10 + .050; k0 = lambda f: .10 * (1 - sm((f + 2) / 6))
    for f in range(-1, F + 3): gx.location = vp + ax * (L_ + k0(f)); gx.rotation_euler = Mx.to_euler(); gx.keyframe_insert('location', frame=f)
    gc = vp + ax * L_; cam = cam_new(40); C.area('gk', tuple(gc + Vector((.5, .5, .6))), .4, 3.0, target=tuple(gc)); cam_on(cam, lambda u: gc + (fz * (.46 - .24 * sm(u)) + Vector((.10, .06, -.02)) * (1 - sm(u))), lambda u: gc + ax * (-.05 + .045 * sm(u)), shake=.0015, roll=lambda u: 8 - 9 * sm(u)); cam.data.clip_start = .002; go(cam)

elif SHOT == 'E3':     # "YES or NO?"
    ride(v=12, s0=2, vv=3.4, span=(-60, 100)); cab(); h = driver(turn=lambda f: 3 * math.sin(f * 0.25)); belt(h); face_light(1.05); fy, fn_ = round(at(WT['yes'])), round(at(WT['no']))
    h.face(1, 'neutral', ramp=1); hu.act(h, 1, ramp=1, BrowOuterUp=0.7, BrowInnerUp=0.7, EyeWide=0.4, MouthSmile=0.25, JawOpen=0.10); hu.act(h, fy + 3, ramp=3, BrowOuterUpLeft=1.0, BrowInnerUp=0.5, EyeWide=0.5, MouthSmile=0.45, JawOpen=0.14); hu.act(h, fn_ + 2, ramp=3, BrowOuterUp=1.0, BrowInnerUp=1.0, EyeWide=0.9, MouthSmile=0.10, JawOpen=0.30); hu.look(h, 1, 0, 0, 1)
    rb.pose_add(h, 1, {'Head': (-6, 0, 0)}, ramp=1); rb.pose_add(h, fy + 4, {'Head': (-9, 9, -3), 'Spine2': (4, 0, 0)}, ramp=5); rb.pose_add(h, fn_ + 3, {'Head': (-10, -9, 3), 'Spine2': (6, 0, 0)}, ramp=6); cam = cam_new(42); zcam(cam, lambda u: (0.40 - 0.10 * sm(u), 0.055 - 0.035 * u, 1.115 - 0.01 * u), lambda u: (-0.20, 0.0, 1.085), 0.003, [(fy + 1, 0.007), (fn_ + 1, 0.009)], roll=lambda u: 6 - 9 * sm(u)); go(cam)
