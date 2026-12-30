"""PRESSURE COOKER reel.  usage: PYTHONHASHSEED=0 python3 cook_shots.py -- shot=A1 [res=..] [spp=..] [probe] [pq=..] [out=..]"""
import sys
sys.path.insert(0, '/home/user/projectcooker/scripts')
from cook_base import *
ck = lambda x, y, z: C0 + V((x, y, z))
TOP = C0 + V((0, 0, .20))
DOOR = (.47, 1.02)


def splat(c, n, R, seed=5, ax='y', m=None, k=(.008, .035)):
    """flat blobs of dal stuck on a wall / ceiling"""
    rr = random.Random(seed); m = m or km()['dal']
    for i in range(n):
        q = R * abs(rr.gauss(0, .5)); a = rr.uniform(0, 6.28); w = rr.uniform(*k) * (1.2 - .5 * min(1, q / R)); d = V((q * math.cos(a), 0, q * math.sin(a))) if ax == 'y' else V((q * math.cos(a), q * math.sin(a), 0)); st_ = 1 + rr.random() * .9
        C.sphere('spl', w, V(c) + d, m, coll, scale=(1, .16, st_) if ax == 'y' else (1, st_, .16))


def blast(cam, c, f0, n=60, v=6.0, s1=1.2, seed=9, per=10, up=.5, aim=(0, 0, 1), a=.75, s0=.10, life=22, jit=.05):
    rr = random.Random(seed); D = {}
    def vel(f):
        k = round(f, 3); D.setdefault(k, V(aim) + V((rr.gauss(0, .75), rr.gauss(0, .75), rr.gauss(0, .35)))); return D[k].normalized() * v * rr.uniform(.4, 1.15)
    smoke(cam, lambda f: V(c), f0, f0 + n / per, per=per, vel=vel, s0=s0, s1=s1, life=life, alpha=a, up=up, spread=.4, mat=WST(), seed=seed, drag=2.8, jit=jit)


def flash(c, f0, e, d=2.4, col=(1, .84, .62), size=.4, target=None):
    lt = C.area('flh', c, size, 0, color=col, target=target or tuple(V(c) + V((0, 0, -1))))
    for f in range(0, F + 2): lt.data.energy = e * ex(f, f0, d); lt.data.keyframe_insert('energy', frame=f)
    lin(lt.data)


def hide_until(o, f0, on=True):
    for q in [o] + list(o.children_recursive): q.hide_render = on; q.keyframe_insert('hide_render', frame=-2); q.hide_render = not on; q.keyframe_insert('hide_render', frame=f0)


def room_shot(cam_mm=30, light=1.0): kitchen(light=light); cook_light(k=.8 * light)


if SHOT in ('A1', 'I1'):      # HOOK: no whistle, the cooker trembles; she turns round at the door / LOOP back to the same picture
    kitchen(); cook_light(k=.9); loop = SHOT == 'I1'; k_ = (lambda f: .0004 + .0010 * sm(f / F)) if loop else (lambda f: .0014 + .0034 * sm(f / F)); r = cooker(shake=k_)
    h = maa(DOOR, 8 if loop else 0, offset=20, look_=-.15); C.area('mk', (.1, .5, 2.1), .6, 17, color=(1, .92, .84), target=(DOOR[0], DOOR[1], 1.4)); C.area('mr', (1.4, 2.0, 1.9), .3, 9, color=(1, .72, .42), target=(DOOR[0], DOOR[1], 1.4))
    if loop: rb.pose_add(h, 1, {'Head': (0, 0, 0)}, ramp=1); act(h, 1, ramp=1, MouthSmile=.6)
    else: rb.pose_add(h, 1, {'Head': (0, 0, 0)}, ramp=1); rb.pose_add(h, 16, {'Head': (8, 8, -16), 'Spine2': (7, 0, -6)}, ramp=10); rb.pose_add(h, 34, {'Head': (10, 11, -18), 'Spine2': (11, 0, -8)}, ramp=10); act(h, 1, ramp=1, MouthSmile=.3); act(h, 17, ramp=6, BrowDown=.4, BrowOuterUp=.6, BrowInnerUp=.5, MouthSmile=0, JawOpen=.10); hu.look(h, 14, -.45, -.35, 3)
    puff_ = puff(None, ck(0, 0, 0), 0, 0) if False else None
    P0, T0, P1, T1 = V((-.30, -1.18, 1.17)), V((.13, -.20, 1.185)), V((-.19, -1.02, 1.20)), V((.12, -.20, 1.180))
    if loop: cam = lens_cam(lambda u: V((.05, -.86, 1.30)).lerp(P0, sm(u)), lambda u: V((CX, CY, SZ + .215)).lerp(T0, sm(u)), 39, foc=lambda u: ck(0, 0, .17), fstop=4.0, shake=.002, roll=lambda u: 6 - 9 * sm(u))
    else: cam = lens_cam(lambda u: P0.lerp(P1, sm(u) * .5 + u * .5), lambda u: T0.lerp(T1, u), 39, foc=lambda u: ck(0, 0, .13) if u < .0 else V(ck(0, 0, .13)), fstop=5.6, shake=.004, hits=[(9, .006), (18, .009), (27, .013), (36, .016)], roll=lambda u: -3 + 5 * u)
    if not loop:
        for i in range(5): a = -2.6 + i * .55; puff(cam, ck(.121 * math.cos(a), .121 * math.sin(a), .150), -8, F, per=.45, v=(.5 * math.cos(a), .5 * math.sin(a), .05), s=(.006, .055), life=9, a=.42, spread=.05, up=.10, seed=20 + i)
    go(cam)

elif SHOT == 'A2':     # the kitchen goes up (nobody in it)
    kitchen(front=True); C.area('fk_', (.2, 1.2, 2.3), 1.0, 26, color=(1, .92, .82), target=(0, -.7, 1.1)); f0 = 2; r = cooker(shake=lambda f: .004 if f < f0 else .010 * ex(f, f0, 3)); L = bpy.data.objects[r['lid']]; L.parent = None; L.location = C0; cam = cam_new(21); fling(L, f0, (.25, .30, 6.4), (5.5, 3.0, 2.0), ts=.55, hide=False, drag=.1); rr = random.Random(4); M = km()
    blast(cam, ck(0, .05, .17), f0, n=105, v=8.0, s1=1.20, per=17, aim=(0, .45, .55), up=.6, a=.88, s0=.20, life=17); blast(cam, ck(0, 0, .15), f0, n=36, v=11.0, s1=1.0, per=18, aim=(0, .1, 1.8), seed=31, s0=.18, a=.95); drops(ck(0, 0, .17), (0, .40, .85), f0, f0 + 3, 240, v=6.2, spread=.55, size=(.008, .026), m=M['dal'], grav=6, life=28, seed=4); o0 = set(bpy.data.objects); splat((CX, YW + .003, 1.42), 70, .75, k=(.012, .050)); [hide_until(q, f0 + 3) for q in set(bpy.data.objects) - o0]
    for i in range(26):
        x = rr.uniform(-.9, 1.1); o = rr.choice((lambda: C.cyl('ob', .035, .08, (x, rr.uniform(-.84, -.45), rr.uniform(.95, 1.75)), M['steel'], coll), lambda: C.sphere('ob', .030, (x, rr.uniform(-.84, -.45), .95), C.mat('k_tom2', (.72, .045, .015), rough=.2, coat=.6), coll), lambda: C.cyl('ob', .09, .008, (x, -.80, rr.uniform(1.2, 1.8)), M['steel'], coll), lambda: C.box('ob', (.05, .04, .008), (x, -.88, rr.uniform(1.1, 1.8)), C.mat('k_tile', (.02, .20, .18), rough=.15, coat=.6), coll)))(); d = (o.location - ck(0, 0, .12)); d = d.normalized() if d.length > .01 else V((0, 0, 1)); fling(o, f0 + 1, d * rr.uniform(2.0, 4.6) + V((0, rr.uniform(.8, 3.2), rr.uniform(.8, 2.6))), [rr.uniform(-16, 16) for _ in range(3)], ts=.55, hide=True)
    flash(ck(0, .15, .35), f0, 230, 2.4, size=.5, target=(0, 1.0, 1.0)); lamp('fp', ck(0, .1, .35), (1, .78, .5), lambda f: 90 * ex(f, f0, 2.6), .12)
    cam_on(cam, lambda u: (.30 - .10 * u, .34 + .62 * sm(u * 1.4), 1.36 + .05 * u), lambda u: (.02, -.70, 1.20 + .30 * sm(u * 1.3)), shake=.018, hits=[(f0, .10), (f0 + 6, .06)], roll=lambda u: 4 - 12 * sm(u * 1.3)); go(cam)

elif SHOT == 'A3':     # the lid hits the ceiling
    kitchen(front=True, shelf=True, stv=True); M = km(); cam = cam_new(36); fh = 6; r = cooker(body=True); L = bpy.data.objects[r['lid']]; L.parent = None; c1 = V((CX + .02, CY + .06, CEIL - .055)); cb = c1 + V((0, 0, -.205))          # the lid's own origin is at the cooker's base, .2 below its top
    def lp(f): return C0.lerp(cb, min(1, (f + 8) / (fh + 8)) ** .8) if f <= fh else cb + V((.12 * (f - fh) / 30, .10 * (f - fh) / 30, -.5 * 7.0 * ((f - fh) / 30) ** 2 * .55 - .10 * (f - fh) / 30))
    ani(L, lp, rot=lambda f: (math.pi * .02 + (.20 if f <= fh else .20 + .085 * (f - fh)), .15 + (0 if f <= fh else -.05 * (f - fh)), f * .10)); cr = C.mat('k_crk', (.16, .13, .10), rough=1); rr = random.Random(6)
    for i in range(11):                      # cracks run out from the hit
        a = i * 6.28 / 11 + rr.uniform(-.2, .2); q = V((c1.x, c1.y, CEIL - .0015)); pts = [q]
        for j in range(6): a += rr.uniform(-.45, .45); q = q + V((math.cos(a), math.sin(a), 0)) * rr.uniform(.03, .075); pts.append(q)
        o = tube('crk', pts, .0022, cr, coll); hide_until(o, fh)
    o = C.sphere('dent', .075, (c1.x, c1.y, CEIL), cr, coll, scale=(1, 1, .08)); hide_until(o, fh); cl = bpy.data.materials['k_ceil']
    for i in range(34): o = C.box('pl', [rr.uniform(.008, .045) for _ in range(3)], (c1.x + rr.gauss(0, .06), c1.y + rr.gauss(0, .06), CEIL - .02), cl, coll, bevel=.002); fling(o, fh, (rr.gauss(0, 1.3), rr.gauss(0, 1.3), -rr.uniform(.2, 1.6)), [rr.uniform(-14, 14) for _ in range(3)], ts=.6)
    blast(cam, V((c1.x, c1.y, CEIL - .06)), fh - 1, n=34, v=2.6, s1=.55, per=14, aim=(0, 0, -.12), up=-.2, a=.55, s0=.05, seed=14); drops(V((c1.x, c1.y, CEIL - .06)), (0, 0, -.35), fh, fh + 3, 90, v=3.2, spread=.55, size=(.004, .012), m=M['dal'], grav=7, life=20, seed=4); o0 = set(bpy.data.objects); splat((c1.x, c1.y, CEIL - .003), 60, .62, ax='z'); [hide_until(q, fh) for q in set(bpy.data.objects) - o0]; smoke(cam, lambda f: ck(0, 0, .15), -20, F, per=.9, vel=lambda f: V((0, 0, 2.6)), s0=.10, s1=.64, life=20, alpha=.55, up=.5, spread=.25, mat=STM(), seed=7)
    C.area('up', (.25, .25, 1.7), .5, 20, color=(1, .86, .66), target=c1); cam_on(cam, lambda u: (.40 - .08 * u, .10 + .08 * u, 1.42 + .10 * u), lambda u: V((c1.x, c1.y, 2.30 + .16 * sm(u * 3) - .20 * sm(u * 1.6 - .6))), shake=.010, hits=[(fh, .12), (fh + 5, .04)], roll=lambda u: -10 + 12 * sm(u)); go(cam)

elif SHOT == 'B1':     # she looks round the door: safe, but look at the kitchen!
    kitchen(); r = cooker(lid=False); C.area('fk_', (-.4, -.4, 2.3), .9, 18, color=(1, .92, .84), target=(.6, 1.6, 1.4)); yx = (.70, 1.78); h = maa(yx, 6, offset=40, bend=(2, 0, 0)); act(h, 1, ramp=1, BrowInnerUp=1.0, BrowOuterUp=.9, EyeWide=.9, JawOpen=.42); act(h, 34, ramp=8, BrowInnerUp=1.0, BrowOuterUp=.4, EyeWide=.35, JawOpen=.16); hu.look(h, 2, -.35, -.25, 2); hu.look(h, 20, .25, .30, 3); hu.look(h, 36, -.3, -.35, 3)
    rb.pose_add(h, 1, {'Head': (3, 0, 0), 'Spine2': (5, 0, 0)}, ramp=1); rb.pose_add(h, 20, {'Head': (-6, 4, 7), 'Spine2': (3, 0, 3)}, ramp=9); rb.pose_add(h, 38, {'Head': (6, -4, -8), 'Spine2': (4, 0, -3)}, ramp=10); Y_ = yx[1]
    for side, sg in (('R', -1), ('L', 1)): hand(h, side, lambda f, sg=sg: V((yx[0] + sg * (.112 + .02 * (1 - sm(f / 8))), Y_ - .135, 1.318 - .10 * (1 - sm(f / 8)))), (-sg * .16, .16, .96), (-sg * .92, .32, .05), (sg * 1.0, -.45, -.55), curl=(.20, .18))
    C.area('mk', (.2, .5, 1.75), .5, 14, color=(1, .92, .84), target=(yx[0], Y_, 1.45)); cam = cam_new(74); smoke(cam, lambda f: V((.0 + .5 * math.sin(f), -.1 + .2 * math.cos(f * 1.7), 1.0)), -26, F, per=.55, vel=lambda f: V((.1, .1, .25)), s0=.25, s1=.8, life=34, alpha=.15, up=.3, spread=.10, mat=STM(), seed=4); splat((.12, 2.096, 1.45), 90, .45, k=(.005, .026)); splat((.12, 2.094, 1.30), 14, .3, k=(.02, .035))
    L = cooker(loc=(.62, .62, .012), body=False); L.rotation_euler = (0, 0, 1.0)
    for i in range(16): rr = random.Random(i); drops(V((rr.uniform(-.3, .9), rr.uniform(0, 1.0), 2.55)), (0, 0, -1), 2 + i * 2.4, 3 + i * 2.4, 1, v=.6, spread=.02, size=(.006, .010), m=km()['dal'], grav=7, life=20, seed=70 + i)
    cam_on(cam, lambda u: (.34 + .10 * u, -.10 + .30 * sm(u), 1.40 + .02 * u), lambda u: (yx[0] - .03, Y_, 1.355 + .015 * u), shake=.004, hits=[(1, .012)], roll=lambda u: -7 + 9 * sm(u)); go(cam)

elif SHOT == 'B2':     # it was this tiny hole: the whistle lifts off, dive into the vent
    kitchen(); cook_light(k=.85); fo = round(at(WT['chhote'])) - 7; r = cooker(lift=lambda f: .16 * sm((f - fo) / 12) ** 1.3); wd = bpy.data.objects[r['wt']]; ho = ck(0, 0, .2050); gl = em_mat('ringg', HOTR, 0, base=(.80, .50, .16), rough=.3, metal=1); fc_ = round(at(WT['chhed'])); keyed(bs(gl), 'Emission Strength', lambda f: 5.5 * sm((f - fc_ + 3) / 5) * (.75 + .25 * math.sin(f * .7))); lz('rg', [(.0031, .2056), (.0050, .2056), (.0048, .2063), (.0033, .2063), (.0031, .2056)], gl, parent=bpy.data.objects[r['lid']], n=48); C.area('vk', ho + V((-.10, -.12, .10)), .05, .30, color=(1, .95, .88), target=ho)
    k = track_keys({0.0: tuple(ck(-.26, -.40, .40)), .33: tuple(ck(-.09, -.19, .335)), .62: tuple(ck(-.012, -.060, .262)), .86: tuple(ck(-.003, -.020, .238)), 1.0: tuple(ck(0, -.003, .2145))}); t = track_keys({0.0: tuple(ck(0, 0, .15)), .33: tuple(ck(0, 0, .200)), .62: tuple(ho), 1.0: tuple(ho + V((0, 0, -.004)))}); cam = cam_new(32); cam_on(cam, k, t, shake=.0009, roll=lambda u: 9 - 14 * sm(u)); cam.data.clip_start = .0012; go(cam)

elif SHOT in ('C1', 'C2'):    # cut open: water boils and turns to steam / the steam hammers on the lid
    xset(); two = SHOT == 'C2'; WL = .088; fd = round(at(WT['dhakelti'])) if two else 0; hb = lambda f: sum(ex(f, q, 3.0) for q in range(fd, F, 7)) if two else 0
    r = xcooker(lidlift=(lambda f: .0022 * min(1.4, hb(f)) + .0010 * sm(f / F)) if two else None, lidglow=(lambda f: .02 + .55 * sm((f - fd + 8) / 14) + .5 * min(1, hb(f))) if two else None); hh = boil(WL, amp=(lambda f: .0050) if two else (lambda f: .0012 + .0042 * sm(f / 26))); bubbles(hh, n=150, rate=1.0 if two else .9)
    heat = (lambda f: .25 + .55 * sm(f / F)) if two else (lambda f: .02 + .20 * f / F); steam_balls(230 if two else 170, (lambda f: 2.0 + 3.6 * sm(f / F)) if two else (lambda f: .7 + 1.0 * f / F), heat, WL=WL, grow=(lambda f: 1.0) if two else (lambda f: .05 + .95 * sm((f - 12) / 30)))
    lamp('ins', (0, -.02, .125), (.8, .92, 1.0) if not two else (1, .72, .45), lambda f: .35 if not two else .35 + .5 * min(1, hb(f)), .03); cam = cam_new(36)
    puff(cam, lambda f: V((.08 * math.sin(f * 2.3), .03, WL)), -14, F, per=.8, v=(0, 0, .12), s=(.02, .055), life=16, a=.17, spread=.03, up=.10, seed=4)
    if not two: cam_on(cam, track_keys({0.0: (.08, -.20, .172), .45: (.03, -.315, .125), 1.0: (-.09, -.355, .108)}), track_keys({0.0: (0, 0, .12), .45: (0, 0, .075), 1.0: (0, 0, .070)}), shake=.0014, roll=lambda u: -8 + 10 * sm(u))
    else:
        m = emit_mat('x_ar', (1.0, .20, .015), 1.9)          # five fat arrows push up under the lid
        for i, x in enumerate((-.078, -.040, .040, .078)):
            e_ = new_empty('ar%d' % i, coll); b = C.cyl('ab', .0052, .026, (0, 0, -.030), m, coll, verts=24); bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=.0125, radius2=0, depth=.020, location=(0, 0, 0)); c = bpy.context.object; c.location = (0, 0, -.010); c.data.materials.append(m); b.parent = e_; c.parent = e_; b.visible_shadow = c.visible_shadow = False
            ani(e_, lambda f, x=x, i=i: (x, -.006, lidz(abs(x)) - .004 - .016 * (1 - min(1, hb(f - .6 * i))) - .05 * (1 - sm((f - 4 - 2 * i) / 9))), sc=lambda f, i=i: max(.0001, sm((f - 4 - 2 * i) / 9)))
        cam_on(cam, track_keys({0.0: (-.15, -.31, .080), .5: (-.05, -.255, .100), 1.0: (.08, -.285, .125)}), track_keys({0.0: (0, 0, .100), .5: (0, 0, .125), 1.0: (0, 0, .118)}), shake=.0016, hits=[(q, .005) for q in range(fd, F, 7)], roll=lambda u: 7 - 11 * sm(u))
    cam.data.clip_start = .006; go(cam)

elif SHOT == 'C3':     # three 100 kg weights: the lid still pushes them up
    xset(1.05); M = km(); WL = .080; ts = [round(at(WT[q])) + 1 for q in ('teen', 'sau', 'kilo')]; fz = round(at(WT['zor'])) + 2; up = lambda f: .030 * sm((f - fz) / 9) + (.0022 * math.sin(f * 2.3) + .0016 * math.sin(f * 3.7)) * sm((f - fz) / 5); dn = lambda f: -.0030 * sum(ex(f, q, 2.0) for q in ts)
    hv = lambda f: up(f) + dn(f); r = xcooker(weight=False, lidlift=hv, lidglow=lambda f: .10 + .55 * sm(f / F) + .4 * sm((f - fz) / 6)); hh = boil(WL, amp=lambda f: .0050); bubbles(hh, n=110); steam_balls(210, lambda f: 3.0 + 2.5 * sm(f / F), lambda f: .45 + .45 * sm(f / F), WL=WL, lift=hv); lamp('ins', (0, -.02, .125), (1, .62, .35), lambda f: .6, .03)
    H_ = .072; wp = [(.0001, 0), (.096, 0), (.104, .005), (.106, .010), (.106, .058), (.103, .064), (.094, .067), (.082, .0675), (.079, .0635), (.050, .0635), (.046, .0715), (.0001, .0715)]; g = C.mat('k_kg', (.13, .145, .17), rough=.40, metal=.8, coat=.2)
    for i, q in enumerate(ts):
        w = new_empty('kg%d' % i, coll); lz('kgb', wp, g, parent=w, n=96); lz('kgr', [(.1062, .024), (.1078, .026), (.1078, .042), (.1062, .044)], M['brass'], parent=w, n=96); z0 = .1895 + i * H_
        o_ = [bpy.data.objects.new('hdl', None)]; ani(w, lambda f, q=q, z0=z0, i=i: (.004 * math.sin(i * 2.1), 0, z0 + (hv(f) if f >= q else 0) + (0 if f >= q else 15.0 * ((q - f) / 30) ** 2 + .3 * (q - f) / 30) - .0015 * i * ex(f, q, 2)), rot=lambda f, i=i: (.010 * math.sin(f * 1.9 + i) * sm((f - fz) / 6), .012 * math.sin(f * 2.3 + i) * sm((f - fz) / 6), .4 * i))
        cam_d = None
    cam = cam_new(38)
    for i in range(8): a = math.pi + (i + .5) * math.pi / 8 if False else (i / 7) * math.pi; puff(cam, V((.124 * math.cos(a), .02 + .06 * math.sin(a), .146)), fz, F, per=.9, v=(1.5 * math.cos(a), -.3, .15), s=(.012, .12), life=12, a=.5, spread=.12, up=.15, seed=50 + i)
    for i, q in enumerate(ts): puff(cam, V((0, -.09, .192 + i * H_)), q, q + 2, per=5, v=lambda f: V((1.0 * math.cos(f * 9), -.2, .05)), s=(.01, .10), life=9, a=.35, spread=.5, up=.05, seed=80 + i)
    cam_on(cam, track_keys({0.0: (.12, -.40, .16), .30: (.06, -.46, .20), .62: (.0, -.56, .235), 1.0: (-.13, -.60, .230)}), track_keys({0.0: (0, 0, .150), .30: (0, 0, .175), .62: (0, 0, .190), 1.0: (0, 0, .190)}), shake=.002, hits=[(q, .013 + .003 * i) for i, q in enumerate(ts)] + [(fz, .010)], roll=lambda u: 5 - 8 * sm(u)); cam.data.clip_start = .006; go(cam)

elif SHOT == 'D1':     # the whistle at work: it hops and lets steam out
    kitchen(); cook_light(k=.95); per = 9; hop = lambda f: max(0, math.sin((f % per) / per * math.pi * 1.25)) ** .7 * (1 if (f % per) < per * .8 else 0); r = cooker(lift=lambda f: .0065 * hop(f) + .0005 * math.sin(f * 3), shake=lambda f: .0006); cam = cam_new(66); c = ck(0, 0, .205); C.area('vk', c + V((-.22, -.20, .12)), .12, 1.5, color=(1, .95, .88), target=c); C.area('vr', c + V((.20, .16, .14)), .10, 1.6, color=(.6, .84, 1), target=c)
    for i in range(7): a = i * 2 * math.pi / 7 + .2; puff(cam, c + V((.013 * math.cos(a), .013 * math.sin(a), -.008)), -10, F, per=1.1, v=lambda f, a=a: V((1.5 * math.cos(a), 1.5 * math.sin(a), .35)) * (.35 + hop(f)), s=(.006, .085), life=12, a=.75, spread=.12, up=.35, seed=30 + i)
    cam_on(cam, lambda u: c + V((-.135 + .07 * u, -.235 + .045 * sm(u), .060 - .025 * u)), lambda u: c + V((0, 0, -.004)), shake=.0012, hits=[(1, .002), (10, .003), (19, .003), (28, .003)], roll=lambda u: 8 - 10 * u); go(cam)

elif SHOT == 'D2':     # vent cut open, steam goes up the tube and out under the whistle
    K_ = .0; sweep(4.0, -1.2, col=(.035, .20, .25), light=1.5, back=.9, glow=(.45, .85, 1.0), rough=.9, coat=0); soft(4.0, (0, 0, .15), key=.75, rim=1.0, fill=.6); env(e=.42); lf = lambda f: .034 + .020 * abs(math.sin(f * .42)) + .004 * math.sin(f * 2.2); xvent(lf, wob=.02); vstream(300, lift=lf, heat=lambda f: .16, sp=1.25); cam = cam_new(40); lamp('vl_', (0, -.10, -.35), (.75, .9, 1), lambda f: 1.6, .1)
    for sg in (-1, 1): puff(cam, V((sg * .15, .02, .09)), -10, F, per=1.2, v=(sg * 2.2, -.2, .3), s=(.05, .42), life=14, a=.34, spread=.25, up=.4, seed=12 + sg)
    cam_on(cam, track_keys({0.0: (-.45, -.85, -.30), .5: (-.10, -1.02, .02), 1.0: (.32, -1.10, .22)}), track_keys({0.0: (0, 0, -.14), .5: (0, 0, .06), 1.0: (0, 0, .12)}), shake=.004, roll=lambda u: -9 + 12 * sm(u)); go(cam)

elif SHOT == 'E1':     # a single lentil jumps out of the boiling dal, up to the hole
    M = km(); K = 10.0; dm = wmat('e_dal', (.62, .27, .02), .18, (.95, .55, .08)); r = new_empty('kz', coll); env(e=.30, top=(1, .9, .7)); WL = .075
    alu = C.mat('e_alu', (.60, .60, .62), rough=.30, metal=1.0); lz('eld', [(.0028, .188)] + [(q, lidz(q) + .0010) for q in np.linspace(.0060, .120, 30)], alu, parent=r, n=128); lz('etu', [(.0062, .1895), (.0062, .1800), (.0050, .1790), (.0028, .1792), (.0026, .2055)], M['brass'], parent=r, n=64); lz('ewl', [(.1085, .06), (.1085, .160)], alu, parent=r, n=128); lz('elt', [(.0001, .2056), (.0026, .2056)], emit_mat('e_li', (1, .96, .85), 6.0), parent=r, n=32)
    n = 70; hh = lambda x, y, f: WL + .0050 * (mnoise.noise(V((x * 34, y * 34, f / 30 * 5.5))) * 1.5 + mnoise.noise(V((x * 80, y * 80, f / 30 * 9 + 7))) * .8); g_ = np.linspace(-.106, .106, n); co = lambda f: [(x, y, hh(x, y, f)) for x in g_ for y in g_]; me = bpy.data.meshes.new('dw'); me.from_pydata(co(0), [], [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]); me.materials.append(dm); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('dw', me); coll.objects.link(o); shape_keys(o, {f: co(f) for f in range(0, F + 2)})
    rr = random.Random(9); b = grain('g0', 1.0); b.location = (0, 0, -9)
    for i in range(150):                 # other lentils bob in the boil, some hop
        x, y = rr.uniform(-.09, .09), rr.uniform(-.09, .09); o = bpy.data.objects.new('gg', b.data); coll.objects.link(o); q = .0030 * rr.uniform(.8, 1.2); o.scale = (q, q * .92, q * .62); ph = rr.uniform(0, 30); hop = rr.random() < .35; T = rr.uniform(16, 26)
        ani(o, lambda f, x=x, y=y, ph=ph, hop=hop, T=T: (x + .006 * math.sin(f * .16 + ph), y + .006 * math.cos(f * .19 + ph), hh(x, y, f) + (max(0, math.sin(((f + ph) % T) / T * math.pi)) * .024 if hop else .0002)), rot=lambda f, ph=ph: (.4 * math.sin(f * .3 + ph), .4 * math.cos(f * .27 + ph), ph + f * .05))
    hero = grain('hero', .0030, glow=.35); p0 = V((.040, .020, WL + .002)); hp = lambda f: p0.lerp(V((0, 0, .176)), sm(f / (F - 2)) ** 1.25) + V((.012 * math.sin(f * .30) * (1 - f / F), .012 * math.cos(f * .30) * (1 - f / F), .0)); ani(hero, hp, rot=lambda f: (f * .22, f * .15, f * .1)); bub = ghost('e_bub', (1, .85, .5), 1.2, a0=.1, a1=.9, blend=.45); bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=(0, 0, -50)); b1 = bpy.context.object; b1.data.materials.append(bub); [setattr(p, 'use_smooth', True) for p in b1.data.polygons]
    for i in range(60): x, y = rr.uniform(-.09, .09), rr.uniform(-.09, .09); o = bpy.data.objects.new('eb', b1.data); coll.objects.link(o); T = rr.uniform(7, 14); ph = rr.uniform(0, 14); k = rr.uniform(.002, .007); ani(o, lambda f, x=x, y=y: (x, y, hh(x, y, f)), sc=lambda f, T=T, ph=ph, k=k: max(1e-5, k * sm(((f + ph) % T) / T * 1.4) * (1 if ((f + ph) % T) / T < .92 else 0)))
    lamp('l1', (-.05, -.05, .155), (1, .90, .72), lambda f: .55, .02); lamp('l2', (.06, .03, .150), (.75, .88, 1), lambda f: .30, .02); lamp('l3', (0, 0, .170), (1, .95, .8), lambda f: .10, .006); cam = cam_new(24); puff(cam, lambda f: V((.05 * math.sin(f * 2.1), .05 * math.cos(f * 3.3), WL + .004)), -14, F, per=1.0, v=(0, 0, .22), s=(.012, .045), life=14, a=.20, spread=.04, up=.15, seed=4)
    cam_on(cam, lambda u: V(hp(1 + u * (F - 1))) + V((-.024 + .014 * u, -.038 + .013 * sm(u), .006 - .020 * sm(u))), lambda u: V(hp(1 + u * (F - 1))) + V((0, 0, .010 * u)), shake=.0010, roll=lambda u: -14 + 18 * u); cam.data.clip_start = .003; go(cam)

elif SHOT in ('E2', 'E3'):    # it gets stuck in the tube / the way is shut: whistle drops, steam piles up red
    sweep(4.0, -1.2, col=(.035, .20, .25), light=1.5, back=.9, glow=(.45, .85, 1.0), rough=.9, coat=0); soft(4.0, (0, 0, .15), key=.75, rim=1.0, fill=.6); env(e=.42); lamp('vl_', (0, -.10, -.35), (1, .75, .5), lambda f: 1.6, .1); g = grain('hero', .0365, glow=.7, m=em_mat('k_hero', (1.0, .72, .05), .9, base=(1.0, .70, .06), rough=.35, coat=.5)); cam = cam_new(42); gz = .040; P2 = SHOT == 'E2'
    if P2:
        fs = round(at(WT['phas'])) + 4; lf = lambda f: (.034 + .018 * abs(math.sin(f * .42))) * (1 - .55 * sm((f - fs) / 4)); xvent(lf, wob=.02); vstream(240, lift=lf, heat=lambda f: .16 + .10 * sm((f - fs) / 6), sp=1.25, block=lambda f: .9 * sm((f - fs - 2) / 6)); gp = lambda f: V((.20 * (1 - sm(f / (fs * .75))), -.004, lerp(-.55, -.10, sm(f / (fs * .8))) if f < fs * .8 else lerp(-.10, gz, min(1, (f - fs * .8) / (fs * .2))) ** 1 if f < fs else gz)); ani(g, lambda f: tuple(gp(f)), rot=lambda f: ((f - fs) * .5 if f < fs else 0, 1.25 if f >= fs else 1.25 + (f - fs) * .3, 0)); cam_on(cam, lambda u: (.34 - .14 * u, -1.05 + .22 * sm(u), -.20 + .20 * sm(u)), lambda u: V((0, 0, -.16 + .21 * sm(u * 1.2))), shake=.003, hits=[(fs, .035)], roll=lambda u: 8 - 10 * u)
    else:
        fb = round(at(WT['band'])); rg = lambda f: .03 + .30 * sm(f / F) + .4 * ex(f, fb, 5); xvent(lambda f: .010 * (1 - sm(f / 7)) , rg=rg); vstream(620, lift=lambda f: 0, heat=lambda f: .28 + .70 * sm(f / (F * .8)), sp=1.2, block=lambda f: 1.0, r=.0085, e=1.7); jt = lambda f: .0012 * math.sin(f * 2.7) * sm(f / 10); ani(g, lambda f: (0, -.004, gz + jt(f)), rot=lambda f: (0, 1.25 + 3 * jt(f), 0)); lamp('rr', (0, -.25, -.22), (1, .16, .05), lambda f: 5.0 * sm(f / F) + 3 * ex(f, fb, 5), .08)
        cam_on(cam, track_keys({0.0: (.16, -.42, .05), .45: (.05, -.75, .02), 1.0: (-.22, -1.08, -.04)}), track_keys({0.0: (0, 0, .040), .45: (0, 0, .0), 1.0: (0, 0, -.02)}), shake=.004, hits=[(fb, .045), (fb + 8, .02)], roll=lambda u: -5 + 9 * sm(u))
    cam.data.clip_start = .02; go(cam)

elif SHOT == 'F1':     # only the little safety valve is left: it blows and lets the steam go
    kitchen(); cook_light(k=.85); fv = round(at(WT['valve'])) - 6; fk = lambda f: .10 + .9 * sm((f - fv + 26) / 24); r = cooker(shake=lambda f: .0008 + .0016 * sm(f / fv) if f < fv else .0016 * (1 - sm((f - fv) / 10)) + .0004, vglow=lambda f: (.9 * sm((f - fv + 24) / 22) * (.7 + .3 * math.sin(f * .9))) if f < fv else 0); sv = bpy.data.objects[r['sv']]; co_ = bpy.data.objects[sv['core']]; bpy.context.view_layer.update(); p = sv.matrix_world.translation.copy(); cp = co_.location.copy(); ani(co_, lambda f: tuple(cp) if f < fv else tuple(cp + V((.05 * (f - fv), -.03 * (f - fv), .14 * (f - fv))))); C.area('vk', p + V((-.16, -.18, .12)), .10, .8, color=(1, .95, .88), target=p); cam = cam_new(42)
    D = {}; smoke(cam, lambda f: p + V((.02 * (f % 3) * .1, 0, .012 + .02 * (f % 2))), fv, F, per=7, vel=lambda f: V((.10, -.12, 7.5)), s0=.020, s1=.26, life=16, alpha=.62, up=.4, spread=.30, mat=STM(), seed=5, drag=2.0); smoke(cam, lambda f: p + V((0, 0, .012)), fv, F, per=4, vel=lambda f: V((0, 0, 3.0)), s0=.010, s1=.07, life=8, alpha=.8, up=.2, spread=.10, mat=STM(), seed=6)
    ue = fv / F; k = track_keys({0.0: tuple(p + V((-.23, -.30, .22))), ue * .55: tuple(p + V((-.085, -.125, .075))), ue: tuple(p + V((-.050, -.100, .046))), min(.99, ue + .10): tuple(p + V((-.10, -.24, .085))), 1.0: tuple(p + V((-.15, -.33, .11)))}); t = track_keys({0.0: tuple(p + V((0, .02, 0))), ue * .55: tuple(p), ue: tuple(p + V((0, 0, .004))), 1.0: tuple(p + V((0, 0, .065)))}); cam_on(cam, k, t, shake=.0010, hits=[(fv, .014)], roll=lambda u: -9 + 12 * sm(u)); cam.data.clip_start = .004; go(cam)

elif SHOT == 'F2':     # and if that one is dead too: old crusted valve, lid swells, red heat
    kitchen(light=.75); fk = round(at(WT['kharab'])); hot = lambda f: sm(f / F); lm = em_mat('f_lid', HOTR, 0, base=(.66, .67, .69), rough=.24, metal=1.0); keyed(bs(lm), 'Emission Strength', lambda f: .0 + .13 * hot(f) ** 1.5 * (.8 + .2 * math.sin(f * .9))); r = cooker(shake=lambda f: .0012 + .0052 * hot(f) ** 1.3, crust=True, bulge=lambda f: .42 * hot(f) ** 1.4 + .05 * hot(f) * math.sin(f * 1.7), lidm=lm); cook_light(k=.75); p = C0 + VAL; C.area('vk', p + V((-.16, -.18, .12)), .10, .55, color=(1, .92, .82), target=p); lamp('rd', C0 + V((.10, -.34, .20)), (1, .10, .03), lambda f: 2.6 * hot(f), .06); cam = cam_new(36)
    for i in range(6): a = -2.9 + i * .52; puff(cam, ck(.122 * math.cos(a), .122 * math.sin(a), .148), 8, F, per=.8, v=(1.6 * math.cos(a), 1.6 * math.sin(a), .10), s=(.005, .07), life=8, a=.42, spread=.05, up=.10, seed=20 + i)
    k = track_keys({0.0: tuple(p + V((.070, -.085, .050))), .40: tuple(p + V((.040, -.120, .060))), 1.0: tuple(ck(-.14, -.52, .205))}); t = track_keys({0.0: tuple(p), .40: tuple(p), 1.0: tuple(ck(0, 0, .125))}); cam_on(cam, k, t, shake=.0014, hits=[(fk, .006), (fk + 9, .010), (fk + 18, .016)], roll=lambda u: 10 - 15 * sm(u)); cam.data.clip_start = .004; go(cam)

elif SHOT == 'G1':     # BOOM, close: the lid tears off
    kitchen(light=.8); cook_light(k=.8); M = km(); f0 = 2; r = cooker(shake=lambda f: .006 if f < f0 else .012 * ex(f, f0, 4)); L = bpy.data.objects[r['lid']]; L.parent = None; L.location = C0; cam = cam_new(22); fling(L, f0, (-.10, -.55, 3.7), (4.0, 1.3, 1.2), ts=.36, hide=False, drag=.25, grav=6)
    rr = random.Random(8); blast(cam, ck(0, .02, .16), f0, n=58, v=5.2, s1=1.02, per=7.2, aim=(0, .15, .85), up=.5, a=.88, s0=.14, life=21); [smoke(cam, lambda f, a=a: ck(.10 * math.cos(a), .10 * math.sin(a), .155), f0, f0 + 5, per=1.0, vel=lambda f, a=a: V((4.6 * math.cos(a), 4.6 * math.sin(a), .5)), s0=.04, s1=.42, life=16, alpha=.55, up=.3, spread=.25, mat=STM(), seed=60 + i, drag=2.6) for i, a in enumerate(np.arange(.2, 6.3, .5))]
    drops(ck(0, 0, .15), (0, -.10, 1.0), f0, f0 + 5, 260, v=4.2, spread=.45, size=(.005, .019), m=M['dal'], grav=4, life=30, seed=4); drops(ck(0, 0, .15), (0, -1, .55), f0, f0 + 3, 70, v=3.2, spread=.45, size=(.004, .012), m=M['dal'], grav=3, life=26, seed=14); w = bpy.data.objects[r['wt']]
    flash(ck(0, .05, .40), f0, 200, 2.6, size=.4, target=ck(0, .4, .2)); lamp('fp', ck(0, 0, .22), (1, .70, .40), lambda f: 46 * ex(f, f0, 3.0), .08)
    cam_on(cam, lambda u: (-.22 + .08 * u, -1.02 - .16 * sm(u * 2), 1.19 - .03 * sm(u)), lambda u: ck(0, 0, .13 + .24 * sm(u * 1.6)), shake=.012, hits=[(f0, .09), (f0 + 6, .05), (f0 + 13, .02)], roll=lambda u: -6 + 14 * sm(u * 1.2)); go(cam)

elif SHOT == 'H1':     # before you close it: hold the lid up to the light and look through the hole
    kitchen(); cook_light(k=.6); r = cooker(lid=False); C.area('mk', (-.7, -1.2, 1.9), .7, 24, color=(1, .93, .85), target=(0, -.1, 1.45)); C.area('mr', (.8, .8, 2.0), .5, 16, color=(.6, .82, 1), target=(0, 0, 1.4)); h = maa((0, 0), 0, offset=15, bend=(-3, 0, -13), look_=.12); act(h, 1, ramp=1, BrowDown=.25, BrowOuterUp=.3, EyeSquint=.35, JawOpen=.03); act(h, 26, ramp=8, BrowOuterUp=.4, EyeSquint=.4, MouthSmile=.35); hu.look(h, 1, -.25, .10, 1)
    q_ = cooker(loc=(0, 0, 0), body=False, valve=True); e = sm; HL = V((-.13, -.42, 1.50)); LL = new_empty('lh', coll); q_.parent = LL; q_.location = (0, 0, -.175); LL.rotation_mode = 'XYZ'; lp = lambda f: HL + V((0, 0, -.16 * (1 - sm(f / 13)))) + V((.003 * math.sin(f * .16), 0, .003 * math.sin(f * .21))); rx = lambda f: math.radians(76 + 26 * (1 - sm(f / 13)) + 3 * math.sin(f * .14)); ani(LL, lambda f: tuple(lp(f)), rot=lambda f: (rx(f), 0, 0))
    def rim(f, x, z=.0): m = Matrix.Rotation(rx(f), 3, 'X'); return lp(f) + m @ V((x, 0, -.030 + z))
    def rm(f, a): return lp(f) + Matrix.Rotation(rx(f), 3, 'X') @ V((.124 * math.cos(a), .124 * math.sin(a), -.030))
    hand(h, 'R', lambda f: rm(f, math.radians(200)) + V((-.030, .050, -.095)), (.16, -.30, .92), (.93, .10, -.10), (-1.0, .15, -.75), curl=(.45, .35)); hand(h, 'L', lambda f: rm(f, math.radians(-62)) + V((.055, .075, -.080)), (-.42, -.50, .72), (-.35, .15, .92), (1.0, .1, -.9), curl=(.42, .30))
    C.area('bh', (-.05, -1.4, 1.62), .30, 6, color=(1, .95, .85), target=HL); cam = lens_cam(lambda u: (.56 - .12 * u, -.98 + .08 * sm(u), 1.53 + .01 * u), lambda u: (-.055, -.21, 1.445), 46, foc=lambda u: V((0, -.12, 1.50)), fstop=4.0, shake=.003, roll=lambda u: 6 - 8 * u); go(cam)

elif SHOT == 'H2':     # the hole from inside: one lentil pops out, light comes through
    M = km(); fc = round(at(WT['check'])); kitchen(light=.9); hc = V((0, 0, 1.45)); LL = new_empty('lh', coll, hc); alu = C.mat('e_alu', (.60, .60, .62), rough=.26, metal=1.0); q = new_empty('li', coll, (0, 0, -.187)); q.parent = LL; LL.rotation_euler = (math.radians(-90), 0, 0); lz('eld', [(.0062, .1868)] + [(x, lidz(x) + .0010) for x in np.linspace(.0070, .1190, 40)] + [(.1225, .150), (.1225, .137), (.1250, .137)], alu, parent=q, n=160); lz('etu', [(.0112, .1866), (.0112, .1800), (.0062, .1798), (.0062, .1775), (.0046, .1768), (.0029, .1770), (.0026, .2056)], M['brass'], parent=q, n=64); lz('gsk', [(.105, .1610), (.117, .1540), (.1185, .1500), (.112, .1500), (.104, .1575)], M['rub'], parent=q, n=96)
    sk = emk('h_sky', (1, .97, .88), 1.0); em = [x for x in sk.node_tree.nodes if x.type == 'EMISSION'][0]; on = lambda f: sm((f - fc + 1) / 4)
    for f in range(0, F + 2): em.inputs[1].default_value = .10 + 26 * on(f); em.inputs[1].keyframe_insert('default_value', frame=f)
    dk = lz('hol', [(.0001, .2050), (.0027, .2050)], sk, parent=q, n=32); g = grain('hero', .0029, glow=.12); g.parent = q; gz = .1775; ani(g, lambda f: (0, 0, gz) if f < fc else (.0022 * (f - fc), -.0040 * (f - fc) ** 1.0 - .0007 * (f - fc) ** 2, gz - .0062 * (f - fc)), rot=lambda f: (.12 * math.sin(f * 1.4), .1, 0) if f < fc else (.5 * (f - fc), .3 * (f - fc), 0))
    hw = V((0, -.0095, 1.45)); C.area('hk', hw + V((-.10, -.16, .14)), .08, .62, color=(1, .94, .84), target=hw); C.area('hk2', hw + V((-.22, -.40, .25)), .30, 7.0, color=(1, .95, .87), target=hw); C.area('hr', hw + V((.14, -.05, .03)), .05, .35, color=(.6, .82, 1), target=hw); lamp('hl', hw + V((0, -.012, 0)), (1, .94, .80), lambda f: .30 * on(f), .003)
    ry = ghost('ray', (1, .93, .74), .8, a0=.075, a1=.0, blend=.5); o = lz('ry', [(.0026, 0), (.016, .22)], ry, n=40, loc=hw); o.rotation_euler = (math.radians(97), 0, math.radians(-14)); o.visible_shadow = False; ani(o, None, sc=lambda f: max(1e-4, on(f))); dust(hw + V((0, -.07, 0)), (.06, .10, .05), 40, .00022, v=.01, e=1.6)
    cam = cam_new(40); cam_on(cam, lambda u: hw + V((-.075 + .055 * sm(u * 1.15), -.270 + .185 * sm(u * 1.15), .050 - .036 * sm(u))), lambda u: hw + V((0, 0, -.002)), shake=.0009, hits=[(fc, .0025)], roll=lambda u: -8 + 11 * u); cam.data.clip_start = .004; go(cam)

elif SHOT == 'H3':     # never force it: her hand pulls, steam hisses, she lets go and shakes her head
    kitchen(); cook_light(k=.75); fm = round(at(WT['mat'])); fz = round(at(WT['zabardasti'])); pu = lambda f: sm((f - fz + 4) / 6) * (1 - sm((f - fm) / 4)); r = cooker(shake=lambda f: .0004 + .0016 * pu(f)); C.area('mk', (-.7, -1.2, 1.9), .7, 24, color=(1, .93, .85), target=(0, -.1, 1.45)); C.area('mr', (.8, .8, 2.0), .5, 16, color=(.6, .82, 1), target=(0, 0, 1.4)); h = maa((0, -.02), 0, offset=30, bend=(10, 0, 0), spine=(6, 0, 0), look_=-.35); cam = cam_new(40)
    act(h, 1, ramp=1, BrowDown=.3); act(h, fz, ramp=6, BrowDown=.8, EyeSquint=.5, JawOpen=.10); act(h, fm + 2, ramp=4, BrowDown=0, BrowInnerUp=.7, BrowOuterUp=.7, EyeWide=.5, EyeSquint=0, JawOpen=.14); hu.look(h, fm + 4, 0, -.05, 3)
    for f, y in ((1, 0), (fm - 1, 0), (fm + 5, 13), (fm + 10, -13), (fm + 15, 10)): rb.pose_add(h, f, {'Head': (10 if f < fm else 2, 0, y), 'Spine2': (6 if f < fm else 1, 0, 0)}, ramp=5 if f > 1 else 1)
    a = HA; hd = C0 + V((.235 * math.cos(a), .235 * math.sin(a), .158)); awy = lambda f: sm((f - fm) / 7); T = lambda f: hd + V((-.02, .085, .060)) + V((.004 * math.sin(f * 2.2) * pu(f), .016 * pu(f), .010 * pu(f))) + V((-.10, .10, .22)) * awy(f); hand(h, 'R', T, (.30, -.80, -.45), (.10, -.45, -.88), (-1.0, .35, -.5), curl=(.75, .55)); hand(h, 'L', lambda f: ck(.150, .090, .215) + V((.10, .06, .13)) * awy(f), (-.45, -.80, -.25), (-.15, -.25, -.95), (1.0, .3, -.5), curl=(.22, .2))
    for i in range(7): q = -3.0 + i * .5; smoke(cam, lambda f, q=q: ck(.122 * math.cos(q), .122 * math.sin(q), .150), fz - 2, F, per=.9, vel=lambda f, q=q: V((1.5 * math.cos(q), 1.5 * math.sin(q), .2)) * (.25 + pu(f)), s0=.008, s1=.10, life=11, alpha=.42, up=.2, spread=.08, mat=STM(), seed=30 + i)
    cam_on(cam, lambda u: (.40 - .16 * u, -1.42 + .10 * sm(u), 1.36 + .02 * u), lambda u: (-.02, -.20, 1.265 + .03 * sm(u)), shake=.003, hits=[(fz, .006), (fm, .008)], roll=lambda u: -5 + 7 * u); go(cam)
