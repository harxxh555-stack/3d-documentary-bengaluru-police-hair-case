"""GAS LEAK reel.  usage: PYTHONHASHSEED=0 python3 gas_shots.py -- shot=A1 [res=..] [spp=..] [probe] [pq=..] [out=..]"""
import sys
sys.path.insert(0, '/home/user/projectgas/scripts')
from gas_base import *
G, M = gm(), km()
wf = lambda k: at(WT[k])
WHO = (1.36, 1.56)                                            # she stands here at the switch, facing the back wall
HOLE = CYL + V((.215, -.055, .518))                           # crack in the hose
ROOM = lambda z0=.1, z1=1.1: ((-1.7, 1.6), (.0, 1.9), (z0, z1))
def hose_hole(p=None): return HOLE


def split(k=1.0):
    """the crack in the hose: a dark slit along the hose with raised lips round it"""
    x = HT_; z = HN; y = z.cross(x); e = new_empty('crk', coll, tuple(HP + HN * .0096)); mt_ = Matrix((x, y, z)).transposed(); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = mt_.to_quaternion(); dk = C.mat('g_slit', (.006, .004, .003), rough=.9); lp_ = C.mat('g_lip', (.70, .15, .01), rough=.6)
    for i in range(11): u = (i - 5) / 5; w = .0062 * math.sqrt(max(.02, 1 - u * u)) * k; o = C.box('sl', (.0040 * k, w, .0016), (u * .015 * k, .0010 * math.sin(i * 2.1) * k, .0002 - .0016 * abs(0)), dk, coll); o.parent = e
    for sg in (-1, 1): t = tube('lip', [(-.018 * k, 0, 0), (-.010 * k, sg * .0036 * k, .0008), (0, sg * .0046 * k, .0010), (.010 * k, sg * .0038 * k, .0008), (.018 * k, 0, 0)], .0015 * k, lp_, coll); t.parent = e
    return e


def girl_switch(f0, on=None, clip='f_idle_neutral_01', offset=20, look_=0.0, **k):
    r, pt = swboard(on or (lambda f: sm((f - f0) / 2.0))); h = maa(WHO, 176, clip=clip, offset=offset, look_=look_); press(h, pt, f0, **k); return h, pt


def nose(h, f=1):
    s.frame_set(f); b = h.arm.pose.bones['Bip01 Head']; return h.arm.matrix_world @ b.head


if SHOT in ('A1', 'J1'):      # HOOK: dark kitchen full of gas, her finger on the switch / LOOP: the same picture again
    loop = SHOT == 'J1'; night(.62, moon=.8); f0 = 200 if loop else round(wf('switch')) - 1; lpg(hose=kit_hose()); h, pt = girl_switch(f0, gap0=.20, offset=62 if not loop else 63 - F, fref=F if loop else None); T0 = 1 - F if loop else 0
    act(h, 1, ramp=1, BrowInnerUp=.25, JawOpen=.05, MouthSmile=.15); rb.pose_add(h, 1, {'Head': (4, 0, 6)}, ramp=1)
    C.area('kf', (.55, 1.0, 1.95), .5, 9, color=(.62, .78, 1.0), target=(1.32, 1.65, 1.45)); C.area('kr', (1.68, 1.05, 1.9), .3, 8, color=(.75, 1.0, .35), target=(1.36, 1.5, 1.4)); lamp('gg', (1.0, 1.4, .35), (.72, 1.0, .20), lambda f: 9, .3); C.area('swl', (1.0, 1.75, 1.75), .25, 3.2, color=(.85, .92, 1.0), target=tuple(SW))
    cam = cam_new(27); P1, T1 = V((.50, 1.18, 1.36)), V((1.40, 1.86, 1.335)); P2, T2 = V((.98, 1.52, 1.385)), V((1.42, 2.07, 1.335))
    fog(cam, 40, ((.55, 1.65), (.9, 1.95), (.10, 1.12)), size=(.45, .85), a=.30, seed=3, drift=.07, e=1.0, t0=T0); fog(cam, 14, ((.70, 1.3), (1.35, 1.8), (.85, 1.32)), size=(.30, .5), a=.17, seed=8, drift=.06, e=1.0, t0=T0)
    if loop: cam_on(cam, lambda u: V((.30, .30, .95)).lerp(P1, sm(u)), lambda u: V((1.30, 1.75, 1.02)).lerp(T1, sm(u)), shake=.002, roll=lambda u: -7 + 4 * sm(u))
    else: cam_on(cam, lambda u: P1.lerp(P2, sm(u * 1.05) ** 1.2), lambda u: T1.lerp(T2, sm(u * 1.05)), shake=.003, hits=[(f0, .008)], roll=lambda u: -3 + 8 * sm(u))
    cam.data.clip_start = .02; go(cam)

elif SHOT == 'A2':     # click ... the spark in the switch ... everything goes white
    night(1.0); r, pt = swboard(lambda f: sm((f - 1) / 2.0)); cam = cam_new(48); fs = 8; h = maa(WHO, 176, offset=45); press(h, pt, 2, gap0=.012, hold=1, away=.05); C.area('swl', (1.0, 1.75, 1.75), .25, 3.4, color=(.85, .92, 1.0), target=tuple(SW)); fog(cam, 16, ((1.2, 1.7), (1.85, 2.05), (1.05, 1.5)), size=(.16, .34), a=.20, seed=4, drift=.03)
    c = V(pt) + V((0, .004, .006)); arc(c + V((-.016, -.012, .030)), c + V((.020, -.014, .034)), fs, fs + 3, n=6, amp=.010, r=.0011); arc(c + V((.018, -.012, .03)), c + V((.045, -.02, .07)), fs + 1, fs + 5, n=5, amp=.012, r=.0011, seed=9); lamp('sp', tuple(c + V((0, -.05, .03))), (.65, .82, 1.0), lambda f: 1.6 if fs <= f <= fs + 4 else 0, .01); embers(c, fs, 34, v=1.3, size=(.0010, .0024), aim=(0, -1, .3), spread=.7, grav=2, life=9, col=(1, .75, .35), e=14)
    fire(cam, c + V((0, -.03, .02)), fs + 4, 60, v=(0, -1, .1), sp=2.6, spread=.9, s=(.03, .75), life=16, per=9, cool=2.0, up=.2, jit=.01, hot=1.0); flashl(tuple(c + V((0, -.25, .05))), fs + 4, 26, 9.0, r=.08)
    cam_on(cam, lambda u: (1.18 + .05 * u, 1.70 + .06 * sm(u), 1.43 - .02 * u), lambda u: V(pt) + V((.03, 0, .012)), shake=.0016, hits=[(2, .003), (fs, .004), (fs + 5, .012)], roll=lambda u: 6 - 6 * u); cam.data.clip_start = .02; go(cam)

elif SHOT == 'A3':     # the house from outside: windows burst, then the roof goes up
    sky(); f1, f2 = 3, round(wf('ud')) - 2; D = house(blow=(f1, f2)); cam = cam_new(40); C.area('mn', (-9, -12, 14), 5, 2600, color=(.45, .62, 1.0), target=(0, 0, 1.5)); C.area('st', (5.5, -6, 4.5), .8, 230, color=(1, .70, .40), target=(1, 0, 1)); C.area('mn2', (9, 9, 9), 3, 900, color=(.45, .62, 1.0), target=(0, 2, 3)); rr = random.Random(3)
    lamp('in1', (0, 2.0, 1.5), (1, .52, .16), lambda f: 0 if f < f1 - 1 else 1500 * ex(f, f1 - 1, 5) + 700 + (5200 * ex(f, f2, 7) + 900 if f >= f2 else 0) + 160 * math.sin(f * 2.2), .5); lamp('out', (0, -2.6, 3.0), (1, .55, .20), lambda f: 900 * ex(f, f1, 4) + 7500 * ex(f, f2, 8), 1.0)
    for i, (x, z) in enumerate(((-1.75, 1.5), (1.75, 1.5), (0, 1.1))): fire(cam, (x, -.05, z), f1 - 1, 30, v=(.12 * x, -1, .30), sp=8.0, spread=.26, s=(.35, 1.8), life=26, per=10, cool=.95, drag=2.6, up=2.5, jit=.22, seed=10 + i); fire(cam, (x, .10, z), f1 + 4, 20, v=(0, -.6, 1), sp=2.8, spread=.3, s=(.4, 1.3), life=20, per=1.0, cool=1.0, up=2.2, jit=.25, seed=20 + i, a=.85)
    fire(cam, lambda r: (r.uniform(-2.2, 2.2), r.uniform(.8, 4), 2.4), f2, 90, v=lambda p, r: (p.x * .55, (p.y - 2.3) * .4 - .35, 2.2), sp=9.0, spread=.42, s=(.9, 3.6), life=40, per=26, cool=1.05, drag=2.1, up=3.2, jit=.3, seed=31); fire(cam, lambda r: (r.uniform(-2.6, 2.6), r.uniform(0, 1.5), r.uniform(.6, 2.2)), f2, 46, v=(0, -1, .45), sp=7.5, spread=.55, s=(.7, 2.7), life=36, per=20, cool=.95, drag=2.4, up=2.4, jit=.2, seed=37)
    fire(cam, lambda r: (r.uniform(-2.2, 2.2), r.uniform(.5, 4), .6), f1 + 6, 50, v=(0, 0, 1), sp=2.6, spread=.4, s=(.5, 1.9), life=22, per=1.7, cool=1.0, up=2.4, jit=.3, seed=41, tail=.05)
    embers((0, 0, 1.6), f1, 60, v=9, size=(.012, .035), aim=(0, -1, .45), spread=.55, grav=4, life=34, seed=5); embers((0, 2, 3), f2, 130, v=12, size=(.015, .045), aim=(0, -.35, 1), spread=.6, grav=4, life=30, seed=6)
    smoke(cam, lambda f: V((rr.uniform(-5, 5), -1.2 + rr.uniform(-1, .6), .25)), f1, f1 + 5, per=6, vel=lambda f: V((0, -5, .2)), s0=.6, s1=2.8, life=40, alpha=.34, up=.4, spread=1.6, mat=smoke_mat('dst', lit=(.40, .27, .18), dark=(.16, .11, .10), e=.8), seed=9, jit=.4)
    k = track_keys({0.0: (-2.7, -8.0, 1.35), .5: (-2.4, -8.6, 1.25), 1.0: (-1.7, -12.4, 1.15)}); cam_on(cam, k, lambda u: (.05, 0, 1.95 + 1.9 * sm((u - .48) * 2.4)), shake=.02, hits=[(f1, .22), (f2, .55), (f2 + 7, .20)], roll=lambda u: -4 + 8 * sm(u)); go(cam)

elif SHOT == 'B1':     # she is outside and safe; the house smokes behind her
    sky(); sh = V((.45, -4.6, 0)); D = house(); [setattr(o, 'hide_render', True) for o in D['roof'] if o.location.z > 3 and random.Random(o.name).random() < .75]; D['tank'].location = (3.6, -.9, .55); D['tank'].rotation_euler = (1.45, 0, .5); D['door'].location = (-1.9, -1.8, .10); D['door'].rotation_euler = (1.50, 0, .7); ani(D['door'], lambda f: (-1.9, -1.8, .10), rot=lambda f: (1.50, .02, .7)); rr = random.Random(6); D['win'][0].hide_render = True; wl = bpy.data.materials['h_wall']
    for e in D['win']: [setattr(o, 'hide_render', True) for o in e.children if o.get('glass') or 'wb' in o.name]
    for o in D['cells']:
        if o.location.z > 2.2 and o.location.y < 2 and rr.random() < .55 and 'chj' not in o.name: o.hide_render = True
    ch_ = C.mat('h_char', (.018, .015, .014), rough=1)
    for i in range(70): q = rr.uniform(.06, .32); o = C.box('rb', (q, q * rr.uniform(.5, 1), q * rr.uniform(.3, .7)), (rr.uniform(-4, 4), -rr.uniform(.3, 3.2), q * .2), rr.choice((wl, bpy.data.materials['h_roof'], ch_)), coll); o.rotation_euler = [rr.uniform(-.6, .6) for _ in range(3)]
    h = maa((sh.x, sh.y), 2, offset=30); act(h, 1, ramp=1, BrowInnerUp=1.0, BrowOuterUp=.7, EyeWide=.75, JawOpen=.30); act(h, round(wf('nahi')) + 2, ramp=6, BrowInnerUp=1.0, BrowOuterUp=.3, EyeWide=.3, JawOpen=.10, MouthFrown=.5); hu.look(h, 1, -.2, -.1, 1); hu.look(h, 14, .3, .05, 3); hu.look(h, 28, 0, -.2, 3); [rb.pose_add(h, f, {'Head': (2, 0, y), 'Spine2': (3, 0, y * .2)}, ramp=r_) for f, y, r_ in ((1, -4, 1), (12, 8, 6), (wf('nahi') - 1, -11, 5), (wf('nahi') + 4, 10, 5), (wf('nahi') + 9, 0, 5))]
    cam = cam_new(70); lamp('fr', (0, 1.6, 1.6), (1, .42, .10), lambda f: 900 + 170 * math.sin(f * 1.9) + 120 * math.sin(f * 3.3), .5); C.area('ky', (sh.x - 1.1, sh.y - 1.5, 2.2), .8, 80, color=(.72, .84, 1.0), target=tuple(sh + V((0, 0, 1.5)))); C.area('rm', (sh.x + 1.0, sh.y + 1.5, 2.0), .6, 52, color=(1, .45, .14), target=tuple(sh + V((0, 0, 1.4)))); C.area('mn', (-9, -12, 14), 5, 1500, color=(.45, .62, 1.0), target=(0, 0, 1.5))
    fire(cam, lambda r: (r.uniform(-2.0, 2.0), r.uniform(.6, 3), .5), -22, 64, v=(0, 0, 1), sp=2.2, spread=.25, s=(.5, 1.5), life=24, per=1.05, cool=.75, up=2.2, jit=.2, seed=3, a=.9); fire(cam, lambda r: (r.uniform(-1.8, 1.8), r.uniform(1, 3), 2.6), -50, 46, v=(.12, 0, 1), sp=2.4, spread=.16, s=(.9, 3.4), life=56, per=.55, cool=.12, hot=.3, up=.9, jit=.3, seed=5, a=.75, drag=.8); embers((0, 1.5, 1.5), -20, 26, v=3, size=(.010, .020), aim=(0, 0, 1), spread=.6, grav=-1.0, life=60, seed=9)
    for sx, sz in ((-.09, 1.60), (.10, 1.52), (-.02, 1.72)): smoke(cam, lambda f, sx=sx, sz=sz: sh + V((sx, .05, sz)), -18, F, per=.45, vel=lambda f: V((.04, .02, .22)), s0=.03, s1=.20, life=22, alpha=.26, up=.12, spread=.03, mat=smoke_mat('wsp', lit=(.75, .78, .85), dark=(.40, .42, .48), e=.55), seed=int(60 + sx * 100))
    cam_on(cam, lambda u: (sh.x - .50 + .12 * u, sh.y - 1.50 + .26 * sm(u), 1.50 - .03 * u), lambda u: (sh.x - .05, sh.y, 1.44), shake=.004, hits=[(1, .012)], roll=lambda u: 5 - 7 * sm(u)); go(cam)

elif SHOT == 'B2':     # all night long: the cracked hose
    night(1.0, front=True, shelf=False); r, p0 = lpg(hose=kit_hose()); cam = cam_new(35); hp = HP; split(); C.area('kc', (.95, .55, 1.25), .35, 5.0, color=(.70, .84, 1.0), target=(1.24, .0, .55)); C.area('rc', (1.65, -.05, 1.1), .2, 3.4, color=(.80, 1.0, .40), target=(1.25, .0, .55)); lamp('gg', (1.35, .25, .16), (.72, 1.0, .20), lambda f: 1.8, .15)
    leak(cam, tuple(HP + HN * .011), tuple(HN + V((.25, .35, 0))), -40, F, per=2.4, v=1.15, grav=2.4, s=(.006, .17), life=26, a=.50, seed=5, spread=.09); fog(cam, 22, ((.3, 1.7), (-.1, 1.5), (.03, .16)), size=(.35, .7), a=.20, seed=6, drift=.06)
    cam_on(cam, track_keys({0.0: (.10, 1.35, .95), .35: (.62, .80, .86), .62: (1.20, .42, .80), 1.0: (1.325, .200, .705)}), track_keys({0.0: (1.16, .02, .44), .35: (1.22, .02, .52), .62: tuple(hp + V((-.03, 0, -.01))), 1.0: tuple(hp + V((0, 0, .012)))}), shake=.0016, roll=lambda u: -8 + 13 * sm(u)); cam.data.clip_start = .01; go(cam)

elif SHOT == 'C1':     # same box of air, same box of gas: which one is heavier?
    xset(1.0, col=(.04, .16, .30)); fd = round(wf('bhaari')) - 1; ph = lambda f: 0 if f < fd else .30 * (1 - math.exp(-(f - fd) / 4.0) * math.cos((f - fd) * .62)); wb = lambda f: .010 * math.sin(f * .33); AX = V((0, 0, .235)); L_ = .135; st = M['steel']; br = M['brass']
    lz('bs', [(.0001, -.075), (.075, -.075), (.078, -.070), (.070, -.060), (.020, -.050), (.010, -.036), (.0075, .10), (.0075, .225), (.0001, .225)], br, n=96); C.sphere('bt', .015, tuple(AX), br, coll); e = new_empty('bm', coll, tuple(AX)); b = loft('bm_', [(-L_ - .012, .004, .004, 0), (-L_, .006, .006, 0), (-.03, .008, .010, .002), (0, .010, .014, .003), (.03, .008, .010, .002), (L_, .006, .006, 0), (L_ + .012, .004, .004, 0)], br, e); an = lambda f: ph(f) + wb(f) * (1 if f < fd else .2); ani(e, None, rot=lambda f: (0, an(f), 0))
    for sg, col, nm in ((-1, BLUE, 'a'), (1, YEL, 'g')):
        end = lambda f, sg=sg: AX + V((sg * L_ * math.cos(an(f)), 0, -sg * L_ * math.sin(an(f)))); q = new_empty('pn' + nm, coll); ani(q, end, rot=lambda f, sg=sg: (0, .10 * ex(f, fd, 8) * math.sin((f - fd) * .5), 0)); S_b = .092; zb = -.165; gl = ghost('jr' + nm, (.55, .85, 1.0) if sg < 0 else (.85, 1.0, .45), 1.1, a0=.05, a1=.75, blend=.35)
        bx = box('gx', (S_b, S_b, S_b), (0, 0, zb + S_b / 2 + .006), gl, q, bevel=.004); bx.visible_shadow = False; lz('pd', [(.0001, 0), (.070, 0), (.074, .005), (.071, .005), (.0001, .003)], br, parent=q, loc=(0, 0, zb), n=72)
        for a_ in range(3): t = 2.1 * a_ + .5; w = tube('wr', [(0, 0, 0), (.036 * math.cos(t), .036 * math.sin(t), zb * .5), (.071 * math.cos(t), .071 * math.sin(t), zb + .004)], .0011, st, coll); w.parent = q
        h_ = S_b / 2 - .009; n = 46 if sg < 0 else 46; rb_ = .0052 if sg < 0 else .0082
        balls(n, lambda i, f, q_, zb=zb, sg=sg: bounce(q_, f / 30, (-h_, -h_, zb + .014), (h_, h_, zb + S_b - (.004 if sg < 0 else .004)), 1.5 if sg < 0 else .8), lambda i, f, q_, col=col: col, r=rb_, seed=5 + sg, parent=q, name='b' + nm, e=.7)
    puff(None, (0, 0, 0), 0, 0); cam = cam_new(38); cam_on(cam, track_keys({0.0: (-.15, -.40, .165), .55: (-.02, -.465, .140), .8: (.06, -.455, .115), 1.0: (.08, -.43, .105)}), track_keys({0.0: (-.06, 0, .130), .45: (.0, 0, .125), .8: (.015, 0, .110), 1.0: (.02, 0, .105)}), shake=.0015, hits=[(fd + 3, .010)], roll=lambda u: -7 + 10 * sm(u)); cam.data.clip_start = .01; go(cam)

elif SHOT == 'C2':     # floor level: the gas falls and creeps over the tiles
    night(.85, front=True, shelf=False); r, p0 = lpg(hose=kit_hose()); hp = HP; cam = cam_new(29); leak(cam, tuple(HP + HN * .011), (-.45, .62, .35), -40, F, per=2.6, v=.75, grav=2.6, s=(.02, .34), life=44, a=.48, seed=5, spread=.12, out=.95); lamp('gg', (.9, .7, .25), (.72, 1.0, .20), lambda f: 4.5, .3); C.area('kc', (.4, .9, 1.4), .5, 9, color=(.62, .80, 1.0), target=(1.2, .0, .3))
    fr_ = lambda f: lerp(.45, 1.95, sm((f + 8) / (F + 2))); rr = random.Random(5); m = GSM(.8, 'gsf')          # the front of the layer comes towards the camera
    for i in range(95):
        q = C.plane('cr%d' % i, 1, 1, (0, 0, -9), m, coll); c = q.constraints.new('COPY_ROTATION'); c.target = cam; q.visible_shadow = False; a_ = rr.uniform(1.75, 4.25); d0 = rr.uniform(.12, 1.0) ** .7; w = rr.uniform(.26, .50); w0 = rr.uniform(0, 6)
        for f in range(-1, F + 4, 2): d = d0 * fr_(f); q.location = (1.15 + d * math.cos(a_) * 1.05 + .03 * math.sin(w0 + f * .1), .15 + d * abs(math.sin(a_)) * .95 + .03 * math.cos(w0 + f * .12), .055 + .05 * d0 + .025 * math.sin(w0 + f * .13)); z = w * (.8 + .25 * d); q.scale = (z, z * .52, z); q.color = (1, 1, 1, .50 * min(1, .72 + 1.1 * (1 - d0))); [q.keyframe_insert(v, frame=f) for v in ('location', 'scale', 'color')]
        lin(q)
    cam_on(cam, track_keys({0.0: (.70, 1.10, .50), .45: (.52, 1.32, .22), 1.0: (.56, 1.34, .17)}), track_keys({0.0: (1.22, .04, .40), .45: (1.15, .06, .27), 1.0: (1.02, .10, .25)}), shake=.0025, roll=lambda u: 6 - 9 * sm(u)); go(cam)

elif SHOT == 'D1':     # quietly ... the whole kitchen fills up
    night(1.25, moon=1.2, ceil=False, front=False, door=True); bpy.data.objects.remove(bpy.data.objects['hcl']); lpg(hose=kit_hose()); swboard(); cam = cam_new(25); C.area('top', (.2, .6, 4.2), 2.2, 62, color=(.45, .62, 1.0), target=(0, .8, 0)); lv = lambda f: .10 + 1.14 * sm((f - 4) / (F * .86)); sheets(lv, n=8, a=.17, amp=.035, e=.85, scale=1.8); fog(cam, 46, ROOM(.08, 1.0), size=(.55, 1.05), a=.17, seed=5, drift=.10, zk=lambda f: lv(f) / 1.24, k=lambda f: .45 + .55 * sm(f / F)); lamp('gg', (.3, .9, .4), (.72, 1.0, .20), lambda f: 3 + 9 * sm(f / F), .5)
    h_ = None; cam_on(cam, track_keys({0.0: (-1.00, -1.45, 2.85), .5: (-.40, -1.15, 2.55), 1.0: (.45, -.45, 2.02)}), track_keys({0.0: (.12, .80, .50), .5: (.35, 1.05, .65), 1.0: (1.05, 1.75, 1.05)}), shake=.003, roll=lambda u: -9 + 12 * sm(u)); go(cam)

elif SHOT == 'E1':     # the gas has reached the switch: dive into it
    night(1.0); swboard(); cam = cam_new(34); fog(cam, 30, ((.7, 1.72), (1.1, 2.05), (.55, 1.35)), size=(.35, .7), a=.22, seed=3, drift=.08); fog(cam, 26, ((1.15, 1.66), (1.80, 2.0), (1.10, 1.50)), size=(.14, .30), a=.26, seed=9, drift=.03); C.area('swl', (1.0, 1.70, 1.80), .25, 3.2, color=(.85, .92, 1.0), target=tuple(SW)); lamp('gg', (1.1, 1.7, .8), (.72, 1.0, .20), lambda f: 1.6, .2)
    pt = SW + V((-.065, -.022, -.004)); cam_on(cam, track_keys({0.0: (.30, .55, 1.62), .45: (.98, 1.45, 1.44), .8: (1.34, 1.93, 1.355), 1.0: (1.372, 2.045, 1.338)}), track_keys({0.0: (1.30, 2.0, 1.30), .45: tuple(SW), .8: tuple(pt), 1.0: tuple(pt)}), shake=.0014, roll=lambda u: 10 - 14 * sm(u)); cam.data.clip_start = .008; go(cam)

elif SHOT == 'E2':     # inside the switch: the contacts come together, a tiny spark, the gas lights up
    sweep(1.6, -.36, col=(.035, .10, .19), light=1.4, glow=(.45, .85, 1.0), back=.75, rough=.9, coat=0); soft(1.6, (0, 0, .02), key=.75, rim=1.0, fill=.8); env(e=.40); C.area('ek', (-.25, -.75, .30), .3, 2.6, color=(.95, .97, 1.0), target=(0, 0, -.03)); fa = round(wf('ching')) - 1; fi = fa + 9; on = lambda f: .82 * sm((f - fa + 13) / 12) + .18 * sm((f - fa - 2) / 5); c = xswitch(on); cam = cam_new(42); near = lambda p: (V(p) - c).length
    def pos(i, f, q): return bounce(q, f / 30, (-.115, -.090, -.128), (.140, .110, .128), 1.0)
    bl = balls(95, pos, lambda i, f, q: (YEL if (d_ := near(pos(i, f, q))) > (f - fi) * .020 or f < fi else ((1, .85, .5) if d_ > (f - fi) * .020 - .06 else (1.0, .22, .02))), r=.0058, seed=4, name='g', e=1.0, colk=True)
    arc(c + V((-.012, 0, 0)), c + V((.014, 0, 0)), fa, fi + 3, n=7, amp=.007, r=.0011, e=45); arc(c + V((-.005, 0, .01)), c + V((.012, -.01, .026)), fa + 1, fi, n=3, amp=.009, r=.0009, seed=8, e=45); lamp('sp', tuple(c + V((0, -.045, .01))), (.60, .80, 1.0), lambda f: (.42 + .22 * math.sin(f * 2.7)) if fa <= f <= fi + 2 else 0, .012); embers(c, fa, 42, v=.55, size=(.0009, .0022), aim=(0, -.6, .5), spread=.8, grav=1.0, life=12, col=(1, .8, .45), e=16, seed=4)
    fire(cam, tuple(c), fi, 70, v=lambda p, r: (r.gauss(0, 1), -.4, r.gauss(.3, 1)), sp=.55, spread=.5, s=(.012, .26), life=20, per=9, cool=2.0, drag=2.0, up=.05, jit=.004, hot=1.0, seed=6); lamp('fl', tuple(c + V((0, -.06, .03))), (1, .55, .18), lambda f: 1.6 * sm((f - fi) / 7), .03)
    cam_on(cam, track_keys({0.0: (-.30, -.52, .11), .5: (-.10, -.40, .02), .75: (-.035, -.27, -.045), 1.0: (-.03, -.33, -.03)}), track_keys({0.0: (-.02, 0, .02), .5: (0, 0, -.045), .75: tuple(c), 1.0: tuple(c + V((0, 0, .03)))}), shake=.0009, hits=[(fa, .003), (fi + 1, .005)], roll=lambda u: -8 + 12 * sm(u)); cam.data.clip_start = .006; go(cam)

elif SHOT == 'G1':     # BOOM: the flame front runs through the empty kitchen
    night(1.0, front=False); lpg(hose=kit_hose()); swboard(lambda f: 1.0); f0 = 1; cam = cam_new(20); c0 = V((SW.x - .06, 2.02, 1.30)); rr = random.Random(7)
    def pp(r): u = r.random() ** .6; return (lerp(c0.x, r.uniform(-1.7, 1.6), u), lerp(1.95, r.uniform(-.1, 1.7), u), lerp(1.2, r.uniform(.15, 1.6), u))
    n_ = 150; Pn = sorted([V(pp(rr)) for _ in range(n_)], key=lambda p: (p - c0).length)
    for i, p in enumerate(Pn): f_ = f0 + (p - c0).length * 4.2; d = (p - c0); fire(cam, tuple(p), f_, 1, v=tuple(d + V((0, -.8, .5))), sp=2.6, spread=.3, s=(.24, 1.45), life=36, per=1, cool=1.05, drag=2.2, up=1.8, jit=.02, seed=100 + i)
    lamp('b0', tuple(c0 + V((-.3, -.4, .1))), (1, .66, .30), lambda f: 170 * ex(f, f0, 6) + (50 if f > f0 else 0) + 25 * math.sin(f * 2), .2); lamp('b1', (-.2, .6, 1.2), (1, .50, .16), lambda f: 170 * sm((f - f0 - 4) / 5) * (1 - .4 * sm((f - 14) / 16)) + 18 * math.sin(f * 2.4), .4)
    fire(cam, lambda r: (r.uniform(-1.5, 1.4), r.uniform(-.05, 1.3), r.uniform(.4, 1.8)), f0 + 8, 80, v=(-.1, -1, .35), sp=2.4, spread=.5, s=(.5, 1.5), life=34, per=3, cool=.92, drag=2.0, up=1.0, jit=.1, seed=77, a=.7)
    embers(tuple(c0), f0, 60, v=7, size=(.006, .018), aim=(-.5, -1, .3), spread=.6, grav=3, life=26, seed=3)
    for i in range(34):
        x, z = rr.uniform(-.5, 1.5), rr.uniform(.9, 1.7); o = rr.choice((lambda: C.cyl('ob', .04, .10, (x, 1.9, z), M['steel'], coll), lambda: C.cyl('ob', .09, .008, (x, 1.9, z), M['steel'], coll), lambda: C.box('ob', (.12, .03, .07), (x, 2.0, z), M['door'], coll), lambda: C.box('ob', (.07, .02, .06), (x, 2.05, z), M['wall'], coll)))(); fling(o, f0 + 1 + abs(x - c0.x) * 3, (rr.gauss(-.3, 1.4), -rr.uniform(2.5, 6.0), rr.uniform(.2, 3.0)), [rr.uniform(-15, 15) for _ in range(3)], ts=.55, hide=True)
    cam_on(cam, lambda u: (-.55 + .10 * u, -.78 - .10 * sm(u * 1.6), 1.40 + .04 * u), lambda u: (.62 - .35 * sm(u * 1.4), 1.8, 1.24), shake=.016, hits=[(f0 + 1, .10), (f0 + 8, .16)], roll=lambda u: -8 + 13 * sm(u * 1.3)); go(cam)

elif SHOT in ('F1', 'F4'):    # daylight: what is that smell? / the smell reaches her nose in time
    day(); last = SHOT == 'F4'; xy = (.15, .10); h = maa(xy, 0, offset=30 if not last else 70); cam = cam_new(76); N_ = V((xy[0], xy[1] - .13, 1.475)); C.area('mk', (-.35, -.80, 2.0), .5, 13, color=(1, .95, .88), target=(xy[0], xy[1], 1.45)); C.area('mr', (1.0, .9, 1.9), .3, 12, color=(.85, 1.0, .75), target=(xy[0], xy[1], 1.4))
    m = smoke_mat('sml', lit=(.95, .92, .16), dark=(.55, .62, .06), e=1.0)
    for i, (dx, sd) in enumerate(((.30, 1), (-.26, 2), (.05, 3))):          # yellow wisps that wind up to her nose
        rr = random.Random(sd); st = V((xy[0] + dx, xy[1] - .34 - .05 * i, 1.02)); n = 16
        for j in range(n):
            q = C.plane('ws%d_%d' % (i, j), 1, 1, (0, 0, -9), m, coll); cc = q.constraints.new('COPY_ROTATION'); cc.target = cam; q.visible_shadow = False
            for f in range(-1, F + 4, 2): u = ((f / 30 * (.55 if not last else .75) + j / n + i * .33) % 1.0); p = st.lerp(N_ + V((0, -.02, 0)), sm(u)) + V((math.sin(u * 9 + i * 2 + f * .06) * .035 * (1 - u), 0, .02 * math.sin(u * 7))); w = lerp(.17, .045, u); q.location = p; q.scale = (w,) * 3; q.color = (1, 1, 1, .52 * math.sin(math.pi * min(1, u * 1.02)) ** .7); [q.keyframe_insert(v, frame=f) for v in ('location', 'scale', 'color')]
    if not last:
        act(h, 1, ramp=1, BrowDown=.15, BrowInnerUp=.3); act(h, 8, ramp=5, BrowDown=.6, NoseSneer=.8, EyeSquint=.35, MouthUpperUp=.2); act(h, 20, ramp=6, BrowDown=.75, NoseSneer=1.0, EyeSquint=.7, MouthUpperUp=.45, MouthFrown=.5); rb.pose_add(h, 1, {'Head': (4, 0, 0)}, ramp=1); rb.pose_add(h, 9, {'Head': (-7, 0, 5), 'Spine2': (-3, 0, 0)}, ramp=6); rb.pose_add(h, 15, {'Head': (-3, 0, 6)}, ramp=4); rb.pose_add(h, 25, {'Head': (6, 7, -9), 'Spine2': (4, 0, 0)}, ramp=8); hu.look(h, 12, .25, -.3, 3)
        cam_on(cam, lambda u: (xy[0] - .30 + .16 * u, xy[1] - .98 + .16 * sm(u), 1.50 - .02 * u), lambda u: (xy[0], xy[1], 1.475), shake=.003, hits=[(9, .004)], roll=lambda u: -6 + 9 * sm(u))
    else:
        fb = round(wf('bach')); act(h, 1, ramp=1, BrowDown=.7, NoseSneer=.9, EyeSquint=.5); act(h, fb, ramp=6, BrowInnerUp=.9, BrowOuterUp=.9, EyeWide=.9, JawOpen=.22); act(h, fb + 16, ramp=6, BrowOuterUp=.5, EyeWide=.3, MouthSmile=.55, JawOpen=.10); rb.pose_add(h, 1, {'Head': (5, 5, -7)}, ramp=1); rb.pose_add(h, fb, {'Head': (-5, 0, 4), 'Spine2': (-4, 0, 0)}, ramp=6); rb.pose_add(h, fb + 14, {'Head': (3, -4, 0)}, ramp=8); hu.look(h, 1, .3, -.35, 1); hu.look(h, fb - 2, 0, 0, 3)
        cam_on(cam, lambda u: (xy[0] + .34 - .22 * sm(u), xy[1] - .86 + .06 * u, 1.47 + .03 * u), lambda u: (xy[0], xy[1], 1.485), shake=.003, hits=[(fb - 1, .008)], roll=lambda u: 7 - 9 * sm(u))
    go(cam)

elif SHOT in ('F2', 'F3'):    # inside the cylinder: the gas has no smell / a few yellow drops are mixed in
    two = SHOT == 'F3'; sweep(3.0, 0, col=(.04, .15, .28), light=1.5, glow=(.45, .85, 1.0), back=.75, rough=.9, coat=0); soft(3.0, (0, 0, .33), key=.75, rim=1.0, fill=.6); env(e=.42); r, p_ = lpg((0, 0, 0), cut=True, reg=False); LQ = .20; hz = lambda x, y, f: LQ + .004 * mnoise.noise(V((x * 14, y * 14, f / 30 * 1.6))); fm = round(wf('milayi')) + 1 if two else 999; mixv = lambda f: sm((f - fm + 10) / 22) if two else 0
    lq = C.mat('lq', (.10, .32, .55), rough=.06, coat=1); q = bs(lq); q.inputs['Emission Color'].default_value = (.10, .40, .75, 1); q.inputs['Emission Strength'].default_value = .22
    if two: keyed(q, 'Emission Color', lambda f: tuple(lerp(a, b, mixv(f)) for a, b in zip((.10, .40, .75), (.62, .80, .06)))); keyed(q, 'Base Color', lambda f: tuple(lerp(a, b, mixv(f)) for a, b in zip((.10, .32, .55), (.45, .55, .05))))
    P_ = [(.0001, .0625)] + [(a, .285 + b) for a, b in rnd_prof(.1455, .2225, .105, 12) if .285 + b < LQ and a > .001] + [(.1455, LQ), (.0001, LQ)]; lz('lqd', P_, lq, a0=0, a1=math.pi, n=72, cap=lq, parent=r)
    def rmax(z): d = max(0, z - .403); return .138 * math.sqrt(max(.05, 1 - (d / .118) ** 2))
    def pos(i, f, q):
        z = LQ + .012 + (.285) * tri(2 * q[2] + f / 30 * (.35 + .5 * q[5])); R = rmax(z); x = (2 * tri(2 * q[0] + f / 30 * (.3 + .4 * q[3])) - 1) * R; y = .004 + tri(2 * q[1] + f / 30 * .4) * math.sqrt(max(0, R * R - x * x)) * .95; return V((x, y, z))
    yz = lambda i: ((i * 37) % 100) / 100
    def col(i, f, q): u = sm((f - fm - (.49 - pos(i, f, q).z) * 55 - 5 * yz(i)) / 7) if two else 0; return tuple(lerp(a, b, u) for a, b in zip(CLR, YEL))
    balls(120, pos, col, r=.0078, seed=6, name='g', e=.65, colk=two); lamp('ins', (0, -.06, .36), (.85, .93, 1.0), lambda f: .9, .05); cam = cam_new(40)
    if two:          # glass dropper with the yellow smell
        e = new_empty('dr', coll); gs = ghost('dgl', (.7, .9, 1.0), 1.0, a0=.06, a1=.7); t = lz('dg', [(.0045, 0), (.0060, .004), (.0160, .050), (.0170, .060), (.0170, .175), (.0150, .180)], gs, parent=e, n=48); t.visible_shadow = False; oy = em_mat('oy', (1.0, .45, .01), .35, base=(.95, .42, .01), rough=.1, coat=1); fill = lz('dq', [(.0001, .002), (.0045, .003), (.0145, .050), (.0155, .060), (.0155, .150), (.0001, .150)], oy, parent=e, n=40); lz('db', [(.0175, .172), (.0195, .176), (.0195, .190), (.0170, .196), (.0215, .215), (.0225, .240), (.0165, .268), (.0001, .276)], C.mat('dbb', (.55, .03, .02), rough=.45, coat=.3), parent=e, n=48)
        ani(e, lambda f: (0, 0, .600 + .20 * (1 - sm((f + 4) / 12)) - .004 * sum(ex(f, d_, 3) for d_ in (fm - 16, fm - 10, fm - 4))))
        for i, d_ in enumerate((fm - 16, fm - 10, fm - 4, fm + 4, fm + 12)):
            o = C.sphere('od', 1, (0, 0, -5), oy, coll)
            for f in range(-1, F + 3): g = f - d_; z = .597 - .5 * 5.5 * (max(0, g) / 30) ** 2 * 2.0; o.location = (0, -.006, max(LQ, z)); o.scale = (.0072 * min(1, max(.001, (g + 5) / 5)) * (1 if z > LQ else .001),) * 2 + (.0088 * min(1, max(.001, (g + 5) / 5)) * (1 if z > LQ else .001),); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
            lin(o)
        fog(cam, 24, ((-.08, .08), (-.01, .04), (.24, .50)), size=(.06, .13), a=.34, seed=5, drift=.02, mat=smoke_mat('odm', lit=(1, .85, .10), dark=(.80, .60, .02), e=1.1), k=lambda f: sm((f - fm + 6) / 9) * (1 - .55 * sm((f - fm - 8) / 14)))
        cam_on(cam, track_keys({0.0: (.10, -.42, .76), .4: (.05, -.46, .62), 1.0: (-.07, -.53, .42)}), track_keys({0.0: (0, 0, .68), .4: (0, 0, .55), .7: (0, 0, .40), 1.0: (0, 0, .365)}), shake=.0016, roll=lambda u: 7 - 11 * sm(u))
    else: cam_on(cam, track_keys({0.0: (-.24, -.66, .50), .6: (-.07, -.52, .42), 1.0: (-.02, -.47, .41)}), track_keys({0.0: (0, 0, .335), 1.0: (0, 0, .355)}), shake=.0018, roll=lambda u: -8 + 10 * sm(u))
    cam.data.clip_start = .01; go(cam)

elif SHOT == 'H1':     # do NOT touch the switch: her hand stops
    day(); fs = round(wf('haath')); r, pt = swboard(); h = maa(WHO, 176, offset=20); f1 = fs - 2; fb = round(wf('mat')) - 1; sg = 1; fd = V((-.12, .96, -.10)).normalized(); pn = V((-.25, -.10, -.96)); pn = (pn - fd * pn.dot(fd)).normalized(); OFF = V((0, 0, 0)); gap = lambda f: .32 - .20 * sm((f - f1 + 20) / 20) + .27 * sm((f - fb) / 7); T = lambda f: V(pt) - fd * (.178 + gap(f)) + OFF + V((.02 * sm((f - fb) / 7), 0, -.30 * (gap(f) - .055) + .006 * math.sin(f * 2.4) * sm((f - f1) / 3) * (1 - sm((f - fb) / 5))))
    fingers(h, 'R', {1: (1.0, .75), fb - 1: (1.0, .75), fb + 6: (.10, .10)}, {1: .07}); arm_solve(coll, h, 'R', T, fd, pn, F, POST, elbow=(.8, -.25, -.70)); RUN[h.name, 'R'] = POST[-1]; touch(h, 'R', lambda f: V(pt) - fd * gap(f), f1, OFF)
    act(h, 1, ramp=1, BrowInnerUp=.3, NoseSneer=.5, BrowDown=.3); act(h, fb + 2, ramp=4, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=.35); rb.pose_add(h, 1, {'Head': (4, 0, 8)}, ramp=1); rb.pose_add(h, fb + 5, {'Head': (-4, 0, 20), 'Spine2': (-9, 0, 5)}, ramp=6); cam = cam_new(27); C.area('mk', (.45, .95, 1.95), .5, 17, color=(1, .95, .88), target=(1.32, 1.65, 1.45)); C.area('swl', (1.0, 1.70, 1.80), .25, 2.2, color=(1, .97, .92), target=tuple(SW)); fog(cam, 22, ((.55, 1.7), (.9, 2.0), (.10, .95)), size=(.45, .85), a=.17, seed=3, drift=.07, e=.95)
    cam_on(cam, track_keys({0.0: (.50, 1.12, 1.52), .55: (.74, 1.50, 1.44), .72: (.76, 1.52, 1.44), 1.0: (.60, 1.30, 1.47)}), track_keys({0.0: (1.38, 1.80, 1.36), .55: (1.40, 1.95, 1.35), .72: (1.40, 1.93, 1.35), 1.0: (1.38, 1.74, 1.38)}), shake=.003, hits=[(fb, .010)], roll=lambda u: -6 + 9 * sm(u)); cam.data.clip_start = .02; go(cam)

elif SHOT == 'H2':     # not ON, not OFF: she shakes her head, both hands up, next to the switch
    day(); swboard(); xy = (1.12, 1.62); h = maa(xy, -12, offset=55); hu.look(h, 1, 0, 0, 1); a1, a2, a3, a4 = (round(wf(q)) for q in ('na', 'on', 'na2', 'off')); act(h, 1, ramp=1, BrowDown=.45, JawOpen=.18); act(h, a2, ramp=4, BrowDown=.6, BrowOuterUp=.4, JawOpen=.34); act(h, a3, ramp=4, BrowDown=.5, JawOpen=.10); act(h, a4, ramp=4, BrowDown=.65, BrowOuterUp=.4, JawOpen=.36); act(h, a4 + 10, ramp=5, BrowDown=.6, MouthPress=.5, JawOpen=0)
    [rb.pose_add(h, f, {'Head': (3, 0, y)}, ramp=r_) for f, y, r_ in ((1, 6, 1), (a1 + 6, -15, 5), (a2 + 3, 14, 6), (a3 + 3, -15, 6), (a4 + 2, 14, 6), (a4 + 9, -8, 6), (a4 + 14, 0, 5))]; up = lambda f: sm((f + 3) / 9)
    wg = lambda f: .030 * math.sin((f - 1) * .52); hand(h, 'R', lambda f: V((xy[0] - .20 + wg(f), xy[1] - .33, lerp(1.10, 1.30, up(f)))), (.10, -.05, .99), (.10, -.98, -.05), (-.8, .10, -.70), curl=(.95, .7), idx={1: .03})
    C.area('mk', (.55, .75, 1.95), .5, 15, color=(1, .95, .88), target=(xy[0], xy[1], 1.45)); C.area('mr', (1.7, 1.2, 2.2), .3, 9, color=(.85, .93, 1.0), target=(xy[0], xy[1], 1.4)); C.area('swl', (1.2, 1.40, 1.80), .25, 2.2, color=(1, .97, .92), target=tuple(SW)); cam = cam_new(52); cam_on(cam, lambda u: (.90 + .07 * u, .56 + .10 * sm(u), 1.46 + .02 * u), lambda u: (xy[0] + .06, xy[1], 1.43), shake=.003, hits=[(a2, .007), (a4, .010)], roll=lambda u: 5 - 7 * sm(u)); go(cam)

elif SHOT == 'I1':     # turn the regulator off: the hissing stops
    day(); fo = round(wf('band')); kn = lambda f: math.radians(-88) * sm((f - fo + 9) / 10) + math.radians(70); r, p0 = lpg(knob=kn, hose=kit_hose()); hp = HP; split(); cam = cam_new(62); K_ = CYL + V((0, 0, .637)); h = maa((.88, .36), 46, offset=30, spine=(18, 0, 0)); h.root.location.z -= .56; [setattr(kp, 'co', (kp.co[0], kp.co[1] - .56)) for fc in (C.fcurves(h.root) if h.root.animation_data and h.root.animation_data.action else []) if fc.data_path == 'location' and fc.array_index == 2 for kp in fc.keyframe_points]; act(h, 1, ramp=1, BrowDown=.4)
    ax = lambda f: math.radians(48) + kn(f) - math.radians(70); fdv = lambda f: V((math.cos(-1.05 + (ax(f) - .84) * .45) * .80, math.sin(-1.05 + (ax(f) - .84) * .45) * .80, -.62)); pnv = lambda f: (lambda d, q: (q - d * q.dot(d)).normalized())(fdv(f).normalized(), V((.25, .30, -.92))); fingers(h, 'R', {1: (.62, .60)}); arm_solve(coll, h, 'R', lambda f: K_ + V((0, 0, .022)) - fdv(f).normalized() * .112 + V((0, 0, .030)), lambda f: fdv(f).normalized(), pnv, F, POST, elbow=(-.5, -.5, .15)); RUN[h.name, 'R'] = POST[-1]
    leak(cam, tuple(HP + HN * .011), tuple(HN + V((.25, .10, 0))), -30, fo - 1, per=2.0, v=1.1, grav=2.4, s=(.006, .15), life=20, a=.50, seed=5, spread=.09, e=1.0); C.area('kc', (.75, .25, 1.35), .35, 7, color=(1, .96, .90), target=tuple(K_)); C.area('rc', (1.65, -.10, 1.1), .2, 4, color=(.75, .90, 1.0), target=tuple(K_)); cam_on(cam, track_keys({0.0: (.86, -.235, 1.02), 1.0: (.98, -.225, .90)}), lambda u: K_ + V((.028, 0, -.015)), shake=.002, hits=[(fo + 1, .006)], roll=lambda u: -7 + 9 * sm(u)); cam.data.clip_start = .02; go(cam)

elif SHOT == 'I2':     # window open: the gas goes out into the daylight
    day(); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('wng') or (o.name.startswith('wn') and abs(o.location.y - .35) < .01 and abs(o.location.z - 1.55) < .01) or o.name.startswith('wl')]; X0 = -1.95; fo = 4
    for y0, y1, z0, z1 in ((YW, -.12, 0, CEIL), (.82, 2.10, 0, CEIL), (-.12, .82, 0, 1.10), (-.12, .82, 2.0, CEIL)): C.box('wlx', (.10, y1 - y0, z1 - z0), (X0 - .05, (y0 + y1) / 2, (z0 + z1) / 2), M['wall'], coll)
    C.box('skyp', (.02, 9, 7), (-6.5, .5, 1.6), emit_mat('skyd', (.50, .74, 1.0), 1.5), coll); [C.sphere('bsh', q, (-4.4 + .2 * i, -1.8 + i * .75, .75 + .15 * (i % 3)), C.mat('bshm', (.05, .22, .05), rough=.8), coll, scale=(1, 1, .9)) for i, q in enumerate((.7, .55, .8, .6, .75, .6, .7))]; C.area('sun', (-4.2, -.4, 4.2), .5, 420, color=(1, .90, .70), target=(-1.0, .5, .9))
    for sg, y in ((1, -.10), (-1, .80)):          # two shutters swing outwards
        e = new_empty('shu', coll, (X0 - .06, y, 1.55)); an = lambda f, sg=sg: (0, 0, sg * math.radians(84) * sm((f - fo) / 9) * (1 + .05 * math.sin(max(0, f - fo - 9) * .8) * ex(f, fo + 9, 4)))
        for sz, p in (((.035, .06, .84), (0, sg * .03, 0)), ((.035, .06, .84), (0, sg * .415, 0)), ((.035, .44, .06), (0, sg * .222, .39)), ((.035, .44, .06), (0, sg * .222, -.39))): o = C.box('sf', sz, p, M['white'], coll, bevel=.004); o.parent = e
        g = C.box('sg', (.008, .36, .74), (0, sg * .222, 0), ghost('sgl', (.6, .8, 1), .5, a0=.10, a1=.5), coll); g.parent = e; g.visible_shadow = False; ani(e, None, rot=an)
    cam = cam_new(26); smoke(cam, lambda f: V((-.9 + .7 * math.sin(f * 2.3), .35 + .45 * math.sin(f * 1.7), 1.0 + .5 * math.sin(f * 1.1))), -10, F, per=2.4, vel=lambda f: V((-3.6 * sm((f - fo) / 6) - .1, 0, .28)), s0=.30, s1=.75, life=20, alpha=.34, up=.1, spread=.16, mat=GSM(1.0, 'gsd'), seed=4, jit=.12, drag=.5)
    xy = (-1.36, .98); h = maa(xy, -62, offset=30); act(h, 1, ramp=1, BrowInnerUp=.4, MouthSmile=.2); act(h, fo + 9, ramp=5, MouthSmile=.6); sw = lambda f: sm((f - fo) / 8); hand(h, 'L', lambda f: V((lerp(X0 + .18, X0 + .02, sw(f)), lerp(.56, .66, sw(f)), 1.46)), (-.95, -.22, .16), (-.35, .15, -.90), (.25, -.6, -.70), curl=(.30, .3)); cam = cam; cam.data.lens = 36; C.area('mk', (-.9, -.1, 2.0), .5, 12, color=(1, .95, .88), target=(xy[0], xy[1], 1.45)); cam_on(cam, lambda u: (-.20 - .16 * sm(u), -.10 + .06 * u, 1.46 + .02 * u), lambda u: (-1.75, .56, 1.44), shake=.003, hits=[(fo + 8, .008)], roll=lambda u: 6 - 8 * sm(u)); go(cam)

elif SHOT == 'I3':     # and OUT: she leaves the house (day)
    sky(True); D = house(True, door=lambda f: math.radians(100)); C.area('sun', (-7, -9, 11), 1.2, 5200, color=(1, .90, .74), target=(0, 0, 1)); lamp('in', (0, 2, 2), (1, .85, .6), lambda f: 40, .4); h = man((.05, .55), 0, name='maa', role='maa', offset=0, hair=False); xy = [(.05, .55), (.0, -5.2)]; h.walk(xy[1:], -8, clip='f_walk_neutral_01', ease=1); act(h, 1, ramp=1, BrowInnerUp=.6, JawOpen=.15); act(h, 24, ramp=8, MouthSmile=.6, BrowOuterUp=.3, JawOpen=.12); C.area('mk', (-1.2, -4.5, 2.8), 1.0, 60, color=(1, .95, .88), target=(0, -1.0, 1.4)); cam = cam_new(46); C.area('fs', (1.8, -5.5, 2.4), 1.0, 70, color=(1, .96, .90), target=(0, -1.0, 1.3)); fog(cam, 14, ((-.40, .40), (.1, .8), (.10, .9)), size=(.4, .8), a=.20, seed=3, drift=.08, e=1.1)
    cam_on(cam, lambda u: (-.95 + .30 * u, -4.30 - .55 * sm(u), 1.42), lambda u: (.02, -.6 - .7 * u, 1.30 + .08 * u), shake=.012, roll=lambda u: -5 + 6 * sm(u)); go(cam)
