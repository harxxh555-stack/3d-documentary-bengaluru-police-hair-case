"""KOHRE MEIN HIGH BEAM (Part 4).  usage: PYTHONHASHSEED=0 python3 fog_shots.py -- shot=A1 [res=..] [spp=..] [probe] [pq=..] [out=..]"""
import sys
sys.path.insert(0, '/home/user/projectfog/scripts')
from fog_base import *
at = lambda t: (t - ST[SHOT]) * FPS + 1
DX = dict(body=(0.010, 0.17, 0.95), e=.62, a0=0.52, hot=2.2, gloss=1.0)
V_ = 16.0                                                                # about 58 km/h


def blue(**k):
    """the see-through 'normal' car on real tyres"""
    R = cool(solid(xray_car(coll, **dict(DX, **k)))); car_tyre(R, coll); return R


def bl_head(R, high=lambda f: 0.0, low=lambda f: 1.0, k=1.0, col=COOL, light=True):
    p = R['susp']
    for y in (-.56, .56):
        if high: beam_on(p, (2.00, y, .655), 'high', high, col, k=k, light=light)
        if low: beam_on(p, (2.00, y, .655), 'low', low, col, k=k, light=light)
        glow_on(p, (2.02, y, .655), (1, 0, 0), lambda f: .35 * (low(f) if low else 0) + 2.2 * (high(f) if high else 0), col, r=.05, name='head')
    m = bs(bpy.data.materials['xc_lamp']); keyed(m, 'Emission Strength', lambda f: 5 * (low(f) if low else 0) + 26 * (high(f) if high else 0))


def bl_tail(R, I=lambda f: 1.0, haz=None, k=1.0):
    p = R['susp']
    for y in (-.64, .64): glow_on(p, (-2.0, y, .655), (-1, 0, 0), I, REDL, r=.05, k=.14 * k, light=2.5, name='tail')
    m = bs(bpy.data.materials['xc_tail'])
    if haz:
        m.inputs['Base Color'].default_value = (.60, .16, .01, 1); keyed(m, 'Emission Color', lambda f: tuple(lerp(a, b, min(1, haz(f))) for a, b in zip((1.0, .010, .004), (1.0, .26, .004)))); keyed(m, 'Emission Strength', lambda f: .6 * I(f) + 16 * haz(f))
        for y in (-.64, .64): glow_on(p, (-2.03, y, .655), (-1, 0, 0), haz, AMBER, r=.05, k=2.6 * k, light=26, name='haz')
        for y in (-.70, .70): glow_on(p, (2.0, y, .60), (1, 0, 0), haz, AMBER, r=.05, k=1.6 * k, light=14, name='haz')
    else: keyed(m, 'Emission Strength', lambda f: 3.0 * I(f))


def gl_head(G, high=None, low=lambda f: 1.0, fogl=None, k=1.0):
    p = G['susp']
    for y in (-.70, .70):
        if high: beam_on(p, (2.42, y, .95), 'high', high, COOL, k=k)
        if low: beam_on(p, (2.42, y, .95), 'low', low, COOL, k=k)
        glow_on(p, (2.46, y, .95), (1, 0, 0), lambda f: .35 * (low(f) if low else 0) + 2.2 * (high(f) if high else 0), COOL, r=.05, name='head')
        if fogl: beam_on(p, (2.52, y * 1.10, .47), 'fog', fogl, WARM, k=k)


def gl_tail(G, I=lambda f: 1.0, haz=None, k=1.0):
    p = G['susp']; gls_lights(4.0)
    for y in (-.67, .67):
        glow_on(p, (-2.55, y, 1.15), (-1, 0, 0), I, REDL, r=.06, k=.14 * k, light=2.5, name='tail')
        if haz: glow_on(p, (-2.56, y, 1.10), (-1, 0, 0), haz, AMBER, r=.05, k=2.6 * k, light=26, name='haz'); glow_on(p, (2.50, y * 1.1, .97), (1, 0, 0), haz, AMBER, r=.05, k=1.8 * k, light=14, name='haz')


blink = lambda f, o=0, T=20: ss_((f + o) % T, T)
def ss_(x, T): return max(0.0, min(1.0, x / 2.0)) * (1 - max(0.0, min(1.0, (x - T * .55) / 3.0)))      # lamp swells and dies in a few frames


def truck(loc=(0, 0), I=lambda f: 1.0, par=None, tail=True):
    """the standing lorry (Part KS tipper) without its lettering; origin on the road under the middle"""
    T = kslib.sand_truck('lk', coll, body_col=(.62, .19, .035), cab_col=(.10, .22, .42))
    for o in [o for o in bpy.data.objects if o.type in ('FONT', 'CURVE') and o.name.startswith('lk_txt')] + [o for o in bpy.data.objects if o.name.startswith('lk_txt')]:
        try: bpy.data.objects.remove(o, do_unlink=True)
        except ReferenceError: pass
    T['root'].location = (loc[0], loc[1], 0); T['root'].parent = par
    keyed(bs(bpy.data.materials['tr_tail']) if any(n.type == 'BSDF_PRINCIPLED' for n in bpy.data.materials['tr_tail'].node_tree.nodes) else ecol(bpy.data.materials['tr_tail']), *(('Emission Strength',) if any(n.type == 'BSDF_PRINCIPLED' for n in bpy.data.materials['tr_tail'].node_tree.nodes) else (1,)), lambda f: 5.0 * I(f))
    if tail:
        for y in (-.95, .95): glow_on(T['root'], (-4.20, y, 1.18), (-1, 0, 0), I, REDL, r=.07, k=2.6, light=4, name='truck')
    return T


def bonnet():
    """the blue bonnet seen from the driver's seat (cabin coordinates: the car is 0.35 to the left)"""
    m = bs(bpy.data.materials['cb_body']); m.inputs['Roughness'].default_value = .22
    V = [[(x, .35 + y * w, z - .055 * abs(y) ** 3 - .02 * math.cos(y * 6) * (x < 1.7)) for y in np.linspace(-1, 1, 21)] for x, z, w in ((.93, .555, .74), (1.05, .575, .75), (1.25, .570, .755), (1.45, .545, .75), (1.62, .505, .74), (1.74, .455, .72), (1.80, .38, .70))]; grid_mesh('fb_hood', V, [bpy.data.materials['cb_body']], coll); C.box('fb_cowl', (.20, 1.46, .02), (.93, .35, .56), bpy.data.materials['cb_blk'], coll)
    for y in (-.02, .52): bar('fb_wip', (.96, y, .60), (.80, y + .50, .72), .014, bpy.data.materials['cb_blk'], coll, depth=.014)


def cab_head(high=None, low=None, k=1.0):
    """beams of the parked cabin's own car"""
    e = new_empty('ch', coll)
    for y in (-.21, .91):
        if high: beam_on(e, (1.86, y, .235), 'high', high, COOL, k=k)
        if low: beam_on(e, (1.86, y, .235), 'low', low, COOL, k=k)
    return e


def wall_light(I, col=(.92, .96, 1.0), k=1.0):
    """the white wall lights the cabin through the windscreen"""
    l = C.area('wall', (1.15, .30, 1.02), 1.0, 0.0, color=col, target=(-.2, .1, 1.0)); l.data.shape = 'RECTANGLE'; l.data.size = 1.5; l.data.size_y = .55; l.visible_camera = False; l.visible_glossy = False
    for f in range(0, F + 2): l.data.energy = 42 * k * I(f); l.data.keyframe_insert('energy', frame=f)
    return l


def cabin_light(k=1.0):
    """dim dawn inside the car: just enough to read the face"""
    C.area('cb_top', (.55, .35, 1.30), .6, 3.2 * k, color=(.62, .78, 1.0), target=(-.15, .1, .9)).visible_camera = False


def noscr(): [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith('cb_scr')]


if SHOT in ('A1', 'E5'):     # out of the grey comes the car... and the high beam hits you
    E5 = SHOT == 'E5'; dawn(sigma=.062); rd = fogway(-70, 90); R = blue(); off = -NCUT['E5'] if E5 else 0; S = lambda f: V_ / 30 * (f + off); drive_road(R, rd, F, S, lambda f: 0.0); h_ = round(at(WT['high'])) if not E5 else 999; hi = lambda f: .30 * sm((f - h_) / 4) * (1 + .9 * math.exp(-max(0, f - h_) / 5)) if f > h_ else 0.0
    bl_head(R, hi, lambda f: .75); bl_tail(R, lambda f: .6); FOG['flow'] = lambda f: (0, 0, 0); cam = cam_new(38); g = lambda f: f + off
    dist = lambda f: 6.0 - .05 * g(f) if g(f) < 0 else 6.0 - 3.6 * sm(g(f) / 40)
    cam_on(cam, lambda u: rd.p(S(fr(u)) + 2.0 + dist(fr(u)), 1.35 - .9 * sm(max(0, g(fr(u))) / 38), .62 + .10 * math.sin(g(fr(u)) / 22)), lambda u: rd.p(S(fr(u)) + 1.2, .12, .74), shake=.014, roll=lambda u: -5 + 5 * sm(max(0, g(fr(u))) / 36), hits=[(h_ + 1, .05)]); go(cam)

elif SHOT in ('A2', 'A4'):     # behind the wheel: the road drowns in white / something red behind it
    A4 = SHOT == 'A4'; hi = (lambda f: .10 + .90 * sm((f - 1) / 9)) if not A4 else (lambda f: .80); B = fogride(v=V_, s0=0 if not A4 else 40, sigma=.060, near=1.12); cab(); noscr(); bonnet(); h = driver(turn=lambda f: 2.5 * math.sin(f * .3)); no_head(h); cab_head(hi, lambda f: .6 * (1 - hi(f)), k=3.2); wall_light(lambda f: .25 + hi(f), k=1.0); FOG['z0'] = -.42; cam = cam_new(23)
    if A4:
        d = lambda f: 15.0 - 7.0 * f / F; T = truck((0, 0)); e = new_empty('tk', coll); T['root'].parent = e
        for f in range(-1, F + 3): e.location = (d(f) + 4.2, .35, -.42); e.keyframe_insert('location', frame=f)
        lin(e)
    cam_on(cam, lambda u: (-.10 + (.10 if not A4 else .34) * sm(u), .02 + .05 * u, 1.13 + .015 * math.sin(u * 5)), lambda u: (4.0, .12 + .18 * u, .92), shake=.006, roll=lambda u: (4 - 6 * u) if not A4 else (-3 + 4 * u)); go(cam)

elif SHOT == 'A3':     # blinded: the face in the white glare
    fogride(v=V_, s0=20, sigma=.055, near=2.5); cab(); noscr(); h = driver(turn=lambda f: 3 * math.sin(f * .35)); belt(h); cabin_light(); q = lambda f: .55 + .45 * sm(f / 7) + .06 * math.sin(f * 1.1); wall_light(q, k=3.0)
    h.face(1, 'shock', ramp=1); hu.act(h, 2, ramp=3, EyeSquint=.9, CheekSquint=.6, BrowDown=.8, NoseSneer=.5, MouthStretch=.5, JawOpen=.20); d_ = round(at(WT['deewar'])); hu.act(h, d_ - 1, ramp=4, EyeSquint=.1, EyeWide=.9, BrowInnerUp=1.0, BrowDown=0, JawOpen=.42, MouthStretch=.5); hu.look(h, 1, 0.0, 0.0, 1)
    rb.pose_add(h, 1, {'Head': (-4, 10, 4)}, ramp=1); rb.pose_add(h, d_, {'Head': (-15, -2, 0), 'Spine2': (7, 0, 0)}, ramp=7); cam = cam_new(44); zcam(cam, lambda u: (.50 - .12 * sm(u), .20 - .22 * u, 1.13 + .02 * u), lambda u: (-.14, .02, 1.075), .004, [(d_, .012)], roll=lambda u: 6 - 9 * sm(u)); go(cam)

elif SHOT == 'A5':     # TRUCK!
    dawn(sigma=.050); rd = fogway(-40, 60); T = truck((14.2, 0)); hd = new_empty('hd', coll); FOG['near'] = .2; dz = lambda f: 13.5 * (1 - max(0, min(1, f / (F * .92))) ** .80) ; X = lambda f: 10.0 - 2.7 - dz(f)
    for f in range(-1, F + 3): hd.location = (X(f) - .3, 0, .70); hd.keyframe_insert('location', frame=f)
    lin(hd); [beam_on(hd, (0, y, 0), 'high', lambda f: .20, COOL) for y in (-.6, .6)]; cam = cam_new(24); cam_on(cam, lambda u: (X(fr(u)), .35 - .30 * u, 1.05 + .15 * u), lambda u: (10.0, .0, 1.40), shake=.03, roll=lambda u: -7 + 11 * u, hits=[(1, .10), (F - 6, .12)]); go(cam)

elif SHOT == 'C1':     # the 3-crore Maybach pushes its own white wall
    dawn(sigma=.060); rd = fogway(-50, 90); G = gls_car(coll); S = lambda f: V_ / 30 * f; drive_road(G, rd, F, S, lambda f: 0.0); gls_driver(G); gl_head(G, lambda f: .55, None); gl_tail(G); k = track_keys({0.0: (3.9, 3.3, .62), .5: (5.6, 2.3, .80), 1.0: (6.3, .9, 1.0)}); t = track_keys({0.0: (1.4, .5, .80), .5: (1.7, .3, .92), 1.0: (2.0, .0, 1.0)}); q = lambda u: sm(u) * .6 + u * .4; cam = cam_new(28)
    cam_on(cam, lambda u: cpt(rd, S(fr(u)), 0, 0, k(q(u))), lambda u: cpt(rd, S(fr(u)), 0, 0, t(q(u))), shake=.012, roll=lambda u: -6 + 7 * sm(u)); go(cam)

elif SHOT in ('C2', 'C3'):     # ...or a normal car / both are blind
    C3 = SHOT == 'C3'; dawn(sigma=.060 if not C3 else .070); rd = fogway(-60, 90); G = gls_car(coll); R = blue(); v = V_ / 30; S = lambda f: v * (f + (NCUT['C2'] if C3 else 0)); drive_road(G, rd, F, S, lambda f: -.3); drive_road(R, rd, F, lambda f: S(f) + .8, lambda f: 3.35); gls_driver(G); hi = (lambda f: .5) if not C3 else (lambda f: .8 + .5 * sm(f / 8)); gl_head(G, hi, None); bl_head(R, hi, None); gl_tail(G); bl_tail(R); cam = cam_new(27)
    if not C3: cam_on(cam, lambda u: rd.p(S(fr(u)) + 7.6 - .9 * sm(u), 5.6 - 3.0 * sm(u), .75 + .25 * u), lambda u: rd.p(S(fr(u)) + 1.5, 2.6 - .6 * sm(u), .72), shake=.012, roll=lambda u: 7 - 7 * sm(u)); go(cam)
    else: cam_on(cam, lambda u: rd.p(S(fr(u)) - 7.2 + 1.2 * sm(u), 1.5, 3.4 + .8 * sm(u)), lambda u: rd.p(S(fr(u)) + 3.5, 1.5, .9), shake=.018, roll=lambda u: -6 + 8 * sm(u), hits=[(2, .04)]); go(cam)


# ---------------------------------------------------------------- wrong thing no. 2: hazard lamps while driving
def emk(prefix, col, E):
    """key colour + strength of every glowing material whose name starts with prefix"""
    for m in bpy.data.materials:
        if m.use_nodes and m.name.startswith(prefix):
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': keyed(n, 'Emission Color', col); keyed(n, 'Emission Strength', E)
                elif n.type == 'EMISSION': keyed(n, 0, col); keyed(n, 1, E)


def gls_blink(G, haz, k=1.0):
    gl_tail(G, lambda f: .55, haz, k); mixc = lambda f: tuple(lerp(a, b, min(1, haz(f) * 1.4)) for a, b in zip((1.0, .010, .004), (1.0, .26, .004))); emk('gls_rear', mixc, lambda f: 2.0 + 13 * haz(f)); emk('gls_sig', lambda f: (1.0, .26, .004), lambda f: 14 * haz(f))


def triangle_png():
    from PIL import Image, ImageDraw
    p = PF + '/assets/tri.png'
    if not os.path.exists(p):
        S = 1024; im = Image.new('RGB', (S, S), (0, 0, 0)); d = ImageDraw.Draw(im); T3 = lambda r, y=590: [(512 + r * math.sin(a), y - r * math.cos(a)) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3)]
        d.polygon(T3(500), fill=(255, 255, 255)); d.polygon(T3(390), fill=(0, 0, 0)); d.polygon(T3(270), fill=(255, 255, 255)); d.polygon(T3(160), fill=(0, 0, 0)); im.save(p)
    return p


def lead(par, X, haz=None, k=1.0):
    """tail of the car in front seen from the parked cabin: X(f) = metres ahead of the driver"""
    G = gls_car(coll, cabin=False, engine=False); drv = new_empty('ld', coll); G['root'].parent = drv
    for f in range(-1, F + 3): drv.location = (X(f) + 2.6, .35, -.42); drv.keyframe_insert('location', frame=f)
    lin(drv); gls_blink(G, haz, k) if haz else gl_tail(G, lambda f: 1.0, None, k); return G


if SHOT == 'D1':     # inside the Maybach: the finger goes for the red triangle
    FB.sym_png = triangle_png; FOG['inside'] = 1; G = gls_car(coll, inside=True); fogride(v=V_, s0=0, off=(0, 0, 0), near=2.6, e=1.5); OFF = Vector((0, 0, 0)); g1 = 9; hz = lambda f: blink(f, -g1 - 1) if f > g1 else 0.0; sw_ = pswitch(lambda f: sm((f - g1) / 3), hz); v_ = (Vector((0, 0, 1)) - PSN * PSN.z).normalized(); u_ = v_.cross(PSN); sw = lambda f: sw_(f) + u_ * .0165 - v_ * .008; f1, p1 = Vector((.90, .10, -.42)).normalized(), Vector((-.36, .16, -.92)).normalized(); J_ = [hu.noise(51 + i, 5.0) for i in range(3)]
    for n in bpy.data.materials['ps_sym'].node_tree.nodes:
        if n.type == 'EMISSION': keyed(n, 0, lambda f: (1.0, .035, .014)); keyed(n, 1, lambda f: 1.5 + 5.5 * hz(f))
    T = lambda f: sw(f) - f1 * .175 + OFF + (PSN * .045 + u_ * .060 - f1 * .05 + v_ * .01) * (1 - sm(f / g1)) + Vector([n(f) for n in J_]) * .0004; h = gls_person(G, rh=dict(T=T, FD=f1, PN=p1, ks={1: (1.00, .9)}, idx={1: .06}, el=(-.4, -.7, -1.0)), head=False, dx=.13); touch(h, 'R', sw, 15, OFF); C.area('in1', (.15, 0, 1.68), .7, 7, color=(.75, .86, 1), target=(.7, -.3, .95)); C.area('in2', (.40, -.45, 1.40), .22, 2.6, color=(1, .95, .88), target=PSW); lamp('hzl', tuple(PSW + PSN * .05), lambda f: .010 * hz(f), (1, .05, .02))
    cam = cam_new(38); zcam(cam, lambda u: tuple(PSW + PSN * (.172 - .030 * sm(u)) + u_ * (-.066 + .028 * u) + v_ * (.056 - .010 * u)), lambda u: tuple(PSW + v_ * .002 - u_ * .002), .0008, [(g1 + 2, .0025)], roll=lambda u: -9 + 9 * u); go(cam)

elif SHOT == 'D2':     # ...and it keeps driving, both sides blinking
    dawn(sigma=.052); rd = fogway(-60, 90); G = gls_car(coll); S = lambda f: V_ / 30 * f; drive_road(G, rd, F, S, lambda f: .3 * math.sin(f / 16)); gls_driver(G); gls_blink(G, lambda f: blink(f, 6)); gl_head(G, None, lambda f: 1.0); q = lambda u: sm(u) * .6 + u * .4; cam = cam_new(27)
    cam_on(cam, lambda u: rd.p(S(fr(u)) - 5.0 - 1.4 * q(u), 1.9 - 1.6 * q(u), .75 + .55 * q(u)), lambda u: rd.p(S(fr(u)) - 1.0, .1, 1.02), shake=.012, roll=lambda u: 6 - 7 * sm(u)); go(cam)

elif SHOT == 'H1':     # the driver behind sees two blinking lamps: "standing!"
    fogride(v=V_, s0=10, sigma=.056, near=1.12); cab(); noscr(); bonnet(); h = driver(turn=lambda f: 2 * math.sin(f * .3)); no_head(h); cab_head(None, lambda f: 1.0, k=.6); wall_light(lambda f: .22, k=1.0); FOG['z0'] = -.42; hz = lambda f: blink(f, 4); lead(None, lambda f: 15.0 - 8.2 * sm(f / F) ** 1.2, hz, 3.0); cam = cam_new(24)
    cam_on(cam, lambda u: (-.12 + .30 * sm(u), .02, 1.13), lambda u: (4.0, .18, .95), shake=.006, roll=lambda u: -4 + 5 * u); go(cam)

elif SHOT == 'H2':     # shock: wrench the wheel
    tw = lambda f: -62 * sm((f - 3) / 9); fogride(v=V_, s0=30, sigma=.055, near=2.5, yaw=lambda f: math.radians(-5) * sm((f - 6) / 12)); cab(); noscr(); h = driver(turn=tw); belt(h); cabin_light(); hz = lambda f: blink(f, 6); wall_light(lambda f: .25 + .9 * hz(f), col=(1.0, .55, .20), k=1.0); C.area('fx', (.55, -.5, 1.35), .5, 5, color=(.75, .88, 1), target=(-.15, 0, 1.08))
    h.face(1, 'shock', ramp=1); hu.act(h, 2, ramp=3, EyeWide=1.0, BrowInnerUp=.9, JawOpen=.45, MouthStretch=.7); hu.look(h, 1, 0, 0, 1); rb.pose_add(h, 1, {'Head': (-4, 0, 0)}, ramp=1); rb.pose_add(h, 5, {'Head': (-14, 6, 10), 'Spine2': (8, 0, 6)}, ramp=6); cam = cam_new(29); zcam(cam, lambda u: (.56 - .06 * sm(u), .22 - .10 * u, 1.12), lambda u: (-.10, .02 - .05 * sm(u), 1.02), .006, [(3, .02)], roll=lambda u: 5 - 17 * sm(u)); go(cam)

elif SHOT == 'H3':     # both sides blink: which way is it going?
    dawn(sigma=.040); rd = fogway(-50, 80); G = gls_car(coll); S = lambda f: V_ / 30 * f; drive_road(G, rd, F, S, lambda f: 0.0); gls_blink(G, lambda f: blink(f, 2, 14), .55); gl_head(G, None, lambda f: 1.0); cam = cam_new(27); q = lambda u: sm(u)
    cam_on(cam, lambda u: cpt(rd, S(fr(u)), 0, 0, (-4.15 + .25 * u, .95 - 1.9 * q(u), 1.22)), lambda u: cpt(rd, S(fr(u)), 0, 0, (-2.4, .55 - 1.1 * q(u), 1.08)), shake=.006, roll=lambda u: 6 - 12 * u); go(cam)

elif SHOT == 'H4':     # it changes lane... and nobody could tell
    dawn(sigma=.026); rd = fogway(-60, 90); G = gls_car(coll); R = blue(); S = lambda f: V_ / 30 * f; Vg = lambda f: 1.0 + 2.6 * sm((f + 2) / (F * 1.05)); drive_road(G, rd, F, lambda f: S(f) + 4.0, Vg); drive_road(R, rd, F, lambda f: S(f) - 3.6 + .06 * f, lambda f: 3.6, pitch=lambda f: -1.6 * sm(f / 6)); gls_blink(G, lambda f: blink(f, 3)); gl_head(G, None, lambda f: 1.0); bl_head(R, None, lambda f: 1.0); bl_tail(R, lambda f: 2.0); cam = cam_new(27)
    cam_on(cam, lambda u: rd.p(S(fr(u)) - 7.6 + .8 * u, 1.2 + .4 * u, 6.6 - .8 * sm(u)), lambda u: rd.p(S(fr(u)) + 1.4, 2.3, .6), shake=.012, roll=lambda u: -7 + 9 * u); go(cam)

# ---------------------------------------------------------------- what to do
elif SHOT == 'Q1':
    fogride(v=V_, s0=20, sigma=.055, near=2.5); cab(); noscr(); h = driver(turn=lambda f: 4 * math.sin(f * .4)); belt(h); cabin_light(); wall_light(lambda f: .60, k=1.0); C.area('fx', (.55, -.5, 1.35), .5, 5, color=(.8, .9, 1), target=(-.15, 0, 1.08)); q2 = round(at(WT['kya'])) - 2
    h.face(1, 'neutral', ramp=1); hu.act(h, 1, ramp=1, BrowInnerUp=.9, EyeWide=.5, JawOpen=.12); hu.act(h, q2, ramp=4, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=.16, MouthFrown=.7); hu.look(h, 1, .3, -.05, 1); hu.look(h, 7, -.02, .02); rb.pose_add(h, 1, {'Head': (-4, 0, 14)}, ramp=1); rb.pose_add(h, 7, {'Head': (0, 0, -2)}, ramp=6); rb.pose_add(h, max(9, q2), {'Head': (-6, 9, -3)}, ramp=6); cam = cam_new(40); zcam(cam, lambda u: (.48 - .18 * sm(u), -.12 + .09 * u, 1.06 + .05 * sm(u)), lambda u: (-.20, 0, 1.075 + .015 * u), .004, roll=lambda u: 7 - 9 * sm(u)); go(cam)

elif SHOT == 'L1':     # high beam drops to low beam: seen from the side
    dawn(sigma=.060, amb=tuple(c * .55 for c in AMB)); rd = fogway(-40, 80); R = blue(); S = lambda f: .30 * f; drive_road(R, rd, F, S, lambda f: 0.0); k_ = max(3, round(at(WT['low']))); hi = lambda f: 1 - sm((f - k_) / 3); bl_head(R, lambda f: 1.0 * hi(f), lambda f: 1 - hi(f), k=1.5); bl_tail(R); cam = cam_new(24)
    cam_on(cam, lambda u: rd.p(S(fr(u)) + 3.4 + .3 * u, 5.0 - .3 * u, .95 + .1 * u), lambda u: rd.p(S(fr(u)) + 2.5, 0, .74), shake=.008, roll=lambda u: 4 - 5 * u, hits=[(k_ + 1, .03)]); go(cam)

elif SHOT == 'L2':     # the fog lamps low in the bumper come on: wide, flat light on the road
    dawn(sigma=.048, amb=tuple(c * .65 for c in AMB)); rd = fogway(-50, 80); G = gls_car(coll); S = lambda f: V_ / 30 * .7 * f; drive_road(G, rd, F, S, lambda f: 0.0); gls_driver(G); k_ = max(4, round(at(WT['fog']))); fl = lambda f: sm((f - k_) / 4); gl_head(G, None, lambda f: .8, lambda f: 1.6 * fl(f)); gl_tail(G)
    lm = emit_mat('fgl', (1.0, .88, .66), 0.0); keyed(ecol(lm), 1, lambda f: .05 + 26 * fl(f))
    for y in (-.77, .77): d_ = C.box('fgl', (.03, .16, .055), (2.50, y, .47), lm, coll, bevel=.012); d_.parent = G['susp']; glow_on(G['susp'], (2.54, y, .47), (1, 0, 0), lambda f: 1.4 * fl(f), WARM, r=.05, name='fogl')
    cam = cam_new(26); cam_on(cam, lambda u: cpt(rd, S(fr(u)), 0, 0, (5.3 - .5 * sm(u), 1.7 - .9 * sm(u), .50 + .10 * u)), lambda u: cpt(rd, S(fr(u)), 0, 0, (2.3, .12, .72)), shake=.008, roll=lambda u: -6 + 7 * u, hits=[(k_, .02)]); go(cam)

elif SHOT == 'S1':     # the needle comes down
    dawn(.8, sigma=0.0); C.box('ip', (3, .05, 3), (0, .035, 0), C.mat('ip', (.020, .022, .028), rough=.85), coll, bevel=.01); speedo(coll, (0, 0, 0), .085, F, lambda f: 82 - 44 * sm((f + 1) / (F * .9)) + .5 * math.sin(f * 1.3)); speedo(coll, (.215, .004, -.012), .062, F, lambda f: 70 - 34 * sm((f + 2) / (F + 4))); torus('hood', .115, .012, (0, 0, 0), C.mat('ip2', (.05, .053, .06), rough=.5), coll, rot=(math.pi / 2, 0, 0))
    C.area('k', (-.45, -.35, .55), .35, 5, color=(.8, .9, 1), target=(0, 0, 0)); C.area('k2', (.5, -.25, -.25), .3, 2.2, color=(.12, 1, .35), target=(0, 0, 0)); cam = cam_new(36); zcam(cam, lambda u: (-.09 + .10 * sm(u), -.265 + .07 * sm(u), .05 - .05 * u), lambda u: (.004, 0, 0), .002, roll=lambda u: -10 + 11 * u); go(cam)

elif SHOT == 'S2':     # a long gap to the car in front
    dawn(sigma=.026); rd = fogway(-60, 110); G = gls_car(coll); R = blue(); S = lambda f: 10.5 / 30 * f; gap = lambda f: 7.5 + 12.5 * sm((f + 4) / (F * .95)); drive_road(R, rd, F, S, lambda f: 0.0); drive_road(G, rd, F, lambda f: S(f) + 5 + gap(f), lambda f: 0.0); gl_tail(G, lambda f: 1.2); gl_head(G, None, lambda f: 1.0); bl_head(R, None, lambda f: 1.0); bl_tail(R); cam = cam_new(25)
    cam_on(cam, lambda u: rd.p(S(fr(u)) - 5.4 - .8 * u, 3.4 - 1.2 * u, 2.6 + 2.0 * sm(u)), lambda u: rd.p(S(fr(u)) + 5.6 + 2.0 * sm(u), .1, .5), shake=.012, roll=lambda u: 6 - 7 * sm(u)); go(cam)

elif SHOT == 'S3':     # over the wheel: only its red lamps, far ahead
    fogride(v=10.5, s0=30, sigma=.046, near=1.12); cab(); noscr(); bonnet(); h = driver(turn=lambda f: 1.5 * math.sin(f * .25)); no_head(h); cab_head(None, lambda f: 1.0, k=2.0); wall_light(lambda f: .22, k=1.0); FOG['z0'] = -.42; lead(None, lambda f: 17 + 6 * sm(f / F), None, 2.2); cam = cam_new(27)
    cam_on(cam, lambda u: (-.02 + .20 * sm(u), .03, 1.13), lambda u: (4.0, .24, .94), shake=.005, roll=lambda u: 3 - 4 * u); go(cam)

# ---------------------------------------------------------------- nothing visible at all
elif SHOT == 'K1':
    fogride(v=5.0, s0=10, sigma=.200, near=1.3); cab(); noscr(); bonnet(); h = driver(turn=lambda f: 2 * math.sin(f * .3)); no_head(h); cab_head(None, lambda f: 1.0, k=.7); wall_light(lambda f: .34, k=1.0); FOG['z0'] = -.42; cam = cam_new(24)
    cam_on(cam, lambda u: (-.14 + .34 * sm(u), .01, 1.13 + .03 * u), lambda u: (4.0, .20, .93), shake=.006, roll=lambda u: -4 + 4 * u); go(cam)

elif SHOT == 'K2':     # never stop in the middle: lights grow behind you
    dawn(sigma=.046, amb=tuple(c * .8 for c in AMB)); rd = fogway(-70, 50); R = blue(); drive_road(R, rd, F, lambda f: 0.0, lambda f: 0.0); bl_tail(R, lambda f: 1.0); T = truck((0, 0), tail=False); e = new_empty('tk', coll); T['root'].parent = e; X = lambda f: -32.0 + 23.5 * (max(0, f) / F) ** 1.15
    for f in range(-1, F + 3): e.location = (X(f), 0, 0); e.keyframe_insert('location', frame=f)
    lin(e); w_ = lambda f: 1.0
    for y in (-.85, .85): beam_on(e, (3.32, y, 1.45), 'high', lambda f: .30, WARM); glow_on(e, (3.36, y, 1.45), (1, 0, 0), w_, WARM, r=.07, k=2.4, name='head')
    cam = cam_new(27); cam_on(cam, lambda u: rd.p(6.0 - .5 * sm(u), 2.9 - .3 * sm(u), 1.15 + .55 * sm(u)), lambda u: rd.p(-1.6, -.45, 1.05), shake=.010, roll=lambda u: -6 + 8 * u, hits=[(F - 8, .03)]); go(cam)

elif SHOT == 'K3':     # off the road, to a safe place at the side
    dawn(sigma=.030); rd = fogway(-50, 90); R = blue(); fs = F - 3; S = stop_path(11.0, 4.6, fs); Vv = lambda f: 2.6 + 4.6 * sm((f + 3) / (fs + 2)); dv = dive(fs, 1.0); drive_road(R, rd, F, S, Vv, yaw=lambda f: math.radians(12) * math.sin(math.pi * min(1, max(0, (f + 3) / (fs + 2)))), pitch=dv); bl_head(R, None, lambda f: 1.0); bl_tail(R, lambda f: 1.8); cam = cam_new(27)
    cam_on(cam, lambda u: rd.p(S(fr(u)) - 6.0 + .6 * u, 4.6 - .8 * u, 2.7 - .5 * sm(u)), lambda u: rd.p(S(fr(u)) + 1.6, Vv(fr(u)) - .15, .55), shake=.010, roll=lambda u: 6 - 7 * sm(u)); go(cam)

elif SHOT in ('K4', 'E2'):     # standing safely: NOW the hazard lamps
    E2 = SHOT == 'E2'; dawn(sigma=.048 if not E2 else .040); rd = fogway(-40, 60); R = blue(); drive_road(R, rd, F, lambda f: 0.0, lambda f: 7.2 if not E2 else 0.0); k_ = max(2, round(at(WT['on2']))) - 3 if not E2 else -9; hz = (lambda f: blink(f, -k_) if f > k_ else 0.0) if not E2 else (lambda f: blink(f, 2, 18)); bl_tail(R, lambda f: .8, hz, 1.0 if not E2 else .7); v0 = 7.2 if not E2 else 0.0; cam = cam_new(27)
    if not E2: cam_on(cam, lambda u: rd.p(-5.6 + .7 * sm(u), v0 - 1.9 + .5 * u, .85 + .1 * u), lambda u: rd.p(-.6, v0 - .05, .72), shake=.006, roll=lambda u: -5 + 6 * sm(u), hits=[(k_ + 1, .012)]); go(cam)
    else: cam_on(cam, lambda u: rd.p(-3.5 + .55 * sm(u), 1.35 - .5 * sm(u), .82 - .05 * u), lambda u: rd.p(-1.9, .42 - .3 * u, .68), shake=.004, roll=lambda u: 8 - 9 * sm(u)); go(cam)

# ---------------------------------------------------------------- end
elif SHOT == 'E1':     # "be honest"
    fogride(v=8, s0=0, sigma=.055, near=2.5); cab(); q = 5; TP = track_keys({0: (.10, .20, .90), q: (.125, .212, 1.020), F + 2: (.150, .202, 1.028)}); fd = Vector((.86, -.42, .28)).normalized(); pn = Vector((.30, .62, .12)); pn = -(pn - fd * pn.dot(fd)).normalized(); jab = lambda f: .022 * math.exp(-((f - q - 3) / 2.4) ** 2); AB = {'q': Quaternion()}
    h = driver(turn=lambda f: 2 * math.sin(f * .2), lh=dict(T=lambda f: Vector(TP(f)) + fd * jab(f), FD=lambda f: AB['q'] @ fd, PN=lambda f: AB['q'] @ pn, ks={1: (1.0, .8), q: (1.35, 1.1)}, idx={1: .4, q: -.16}, el=(-.5, .9, -1.0))); aim(h, 'L', lambda f: Vector((.54, -.03, 1.02)), min(q + 7, F), AB); belt(h); face_light(.45); wall_light(lambda f: .35, k=1.0)
    h.face(1, 'neutral', ramp=1); hu.act(h, 1, ramp=1, BrowOuterUpLeft=.7, BrowInnerUp=.3, MouthSmile=.3, EyeSquint=.3); hu.act(h, q, ramp=4, BrowOuterUpLeft=1.0, BrowInnerUp=.3, EyeSquint=.4, JawOpen=.12, MouthSmile=.4); hu.look(h, 1, 0, 0, 1); rb.pose_add(h, 1, {'Head': (-8, 0, 0)}, ramp=1); rb.pose_add(h, q + 1, {'Head': (-12, 7, -3), 'Spine2': (6, 0, 0)}, ramp=6); cam = cam_new(33); zcam(cam, lambda u: (.62 - .10 * sm(u), .01 + .02 * u, 1.10), lambda u: (-.15, .055, 1.065), .003, roll=lambda u: -5 + 7 * u); go(cam)

elif SHOT == 'E3':     # "YES or NO?"
    fogride(v=8, s0=10, sigma=.055, near=2.5); cab(); h = driver(turn=lambda f: 3 * math.sin(f * .25)); belt(h); face_light(.45); wall_light(lambda f: .35, k=1.0); fy, fn_ = round(at(WT['yes'])), round(at(WT['no']))
    h.face(1, 'neutral', ramp=1); hu.act(h, 1, ramp=1, BrowOuterUp=.7, BrowInnerUp=.7, EyeWide=.4, MouthSmile=.25, JawOpen=.10); hu.act(h, fy + 3, ramp=3, BrowOuterUpLeft=1.0, BrowInnerUp=.5, EyeWide=.5, MouthSmile=.45, JawOpen=.14); hu.act(h, fn_ + 2, ramp=3, BrowOuterUp=1.0, BrowInnerUp=1.0, EyeWide=.9, MouthSmile=.10, JawOpen=.30); hu.look(h, 1, 0, 0, 1)
    rb.pose_add(h, 1, {'Head': (-6, 0, 0)}, ramp=1); rb.pose_add(h, fy + 4, {'Head': (-9, 9, -3), 'Spine2': (4, 0, 0)}, ramp=5); rb.pose_add(h, fn_ + 3, {'Head': (-10, -9, 3), 'Spine2': (6, 0, 0)}, ramp=6); cam = cam_new(42); zcam(cam, lambda u: (.40 - .10 * sm(u), .055 - .035 * u, 1.115 - .01 * u), lambda u: (-.20, 0, 1.085), .003, [(fy + 1, .007), (fn_ + 1, .009)], roll=lambda u: 6 - 9 * sm(u)); go(cam)

elif SHOT == 'E4':     # the right way: calm, low beam + fog lamps
    dawn(sigma=.044); rd = fogway(-60, 90); G = gls_car(coll); S = lambda f: 10.0 / 30 * f; drive_road(G, rd, F, S, lambda f: 0.0); gls_driver(G); gl_head(G, None, lambda f: .8, lambda f: 1.2); gl_tail(G); cam = cam_new(27)
    cam_on(cam, lambda u: rd.p(S(fr(u)) + 6.6 - .9 * u, -3.6 + 1.2 * sm(u), 1.05 - .3 * u), lambda u: rd.p(S(fr(u)) + .8, 0, .85), shake=.010, roll=lambda u: 5 - 6 * u); go(cam)


# ---------------------------------------------------------------- why: the science
def studio(w=(.010, .034, .080)):
    C.color_world(w, 1.0); FOG['sigma'] = 0.0; FOG['bloom'] = .30; m = bpy.data.materials.new('backd'); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); em = nd.new('ShaderNodeEmission'); ot = nd.new('ShaderNodeOutputMaterial'); ln.new(em.outputs[0], ot.inputs[0]); tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); mp.inputs[1].default_value = (-.12, 0, -.06); mp.inputs[3].default_value = (.13, 0, .13); pw = nd.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.7; gr = nd.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.006, .020, .055, 1); mx.inputs[7].default_value = (.055, .20, .50, 1)
    ln.new(tc.outputs['Object'], mp.inputs[0]); ln.new(mp.outputs[0], gr.inputs[0]); ln.new(gr.outputs[0], pw.inputs[0]); ln.new(pw.outputs[0], mx.inputs[0]); ln.new(mx.outputs[2], em.inputs[0]); C.box('backd', (60, .02, 60), (0, 5.0, 0), m, coll)


def water():
    m = bpy.data.materials.get('drop')
    if not m: m = C.mat('drop', (.90, .96, 1.0), rough=.0); p = bs(m); p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['IOR'].default_value = 1.33; p.inputs['Emission Color'].default_value = (.35, .65, 1, 1); p.inputs['Emission Strength'].default_value = .05
    return m


def drops(n, box, r0, r1, seed, vel, par=None, keep=lambda p: True, wob=.02):
    """floating water droplets; the whole layer drifts, every drop also bobs a little on its own"""
    rn = random.Random(seed); me = bpy.data.meshes.get('dropm')
    if not me: bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0); me = bpy.data.meshes.new('dropm'); bm.to_mesh(me); bm.free(); [setattr(q, 'use_smooth', True) for q in me.polygons]; me.materials.append(water())
    e = new_empty('dl', coll); e.parent = par; out = []
    for f in range(-1, F + 3): e.location = Vector(vel) * f / 30; e.keyframe_insert('location', frame=f)
    lin(e)
    while len(out) < n:
        p = Vector([rn.uniform(a, b) for a, b in box])
        if not keep(p): continue
        o = bpy.data.objects.new('dr', me); coll.objects.link(o); o.parent = e; r = r0 * (r1 / r0) ** rn.random(); o.scale = (r, r, r * .97); a = [rn.uniform(0, 6.3) for _ in range(3)]; w = rn.uniform(.05, .11)
        for f in range(-1, F + 6, 4): o.location = p + Vector([math.sin(f * w + q) for q in a]) * wob; o.keyframe_insert('location', frame=f)
        out.append(o)
    return out


def streak(name, col, e, L, r):
    """a short piece of light flying along its own x axis"""
    m = bpy.data.materials.get('st_' + name)
    if not m: m = emit_mat('st_' + name, col, e)
    o = C.uv_sphere(name, 1.0, (0, 0, 0), m, coll) if hasattr(C, 'uv_sphere') else None
    if o is None: bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    o.scale = (L / 2, r, r); o.rotation_mode = 'QUATERNION'; o.visible_shadow = False; return o


def fly(o, P, D, on_, L, r):
    """P(f) position, D direction, on_(f) 0..1 size"""
    o.rotation_quaternion = Vector(D).to_track_quat('X', 'Z')
    for f in range(-1, F + 3): k = max(1e-4, on_(f)); o.location = P(f); o.scale = (L / 2 * k, r * min(1, k * 1.5), r * min(1, k * 1.5)); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    lin(o)


if SHOT == 'W1':     # the camera dives into the fog
    dawn(sigma=.090, patch=2.6, nscale=3.6); rd = fogway(-30, 90); S = lambda f: 1.0 * f + .022 * f * f; e = new_empty('hd', coll); FOG['near'] = .15
    for f in range(-1, F + 3): e.location = (S(f) - .6, 0, .75); e.keyframe_insert('location', frame=f)
    lin(e); [beam_on(e, (0, y, 0), 'high', lambda f: .16 + .30 * sm(f / F), COOL) for y in (-.6, .6)]; cam = cam_new(24)
    cam_on(cam, lambda u: rd.p(S(fr(u)), .5 - .5 * u, 1.5 - .55 * sm(u)), lambda u: rd.p(S(fr(u)) + 6, .1, 1.45 - .5 * u), shake=.02, roll=lambda u: -9 + 11 * u); go(cam)

elif SHOT == 'W2':     # it is full of tiny drops of water
    studio(); k = lambda p: abs(p.y) > .10 or abs(p.z) > .06; drops(150, ((-1.6, 1.6), (-.9, 1.5), (-1.3, 1.3)), .014, .055, 3, (.05, .02, .03), keep=k); drops(26, ((-.5, .5), (-1.45, -1.0), (-.8, .8)), .010, .022, 5, (.12, 0, .05)); C.area('bk', (1.4, 2.8, 1.6), 1.8, 260, color=(.55, .78, 1), target=(0, 0, 0)); C.area('kl', (-1.8, -1.0, 1.4), .7, 40, target=(0, 0, 0)); C.area('rm', (-1.5, 2.2, -1.2), .8, 90, color=(.3, .6, 1), target=(0, 0, 0)); cam = cam_new(32)
    cam_on(cam, lambda u: (-.30 + .35 * sm(u), -2.5 + 1.0 * sm(u), .10 - .10 * u), lambda u: (.05 * u, 0, .02), shake=.006, roll=lambda u: 8 - 10 * sm(u)); go(cam)

elif SHOT in ('W3', 'W4'):     # light meets the drops... and flies everywhere, most of all: back
    W4 = SHOT == 'W4'; studio(); C.area('bk', (.9, 2.6, 1.5), 1.6, 130, color=(.5, .76, 1), target=(0, 0, 0)); C.area('kl', (-2.4, -.6, .5), .5, 60, target=(0, 0, 0)); C.area('rm', (1.6, 1.8, -1.2), .7, 60, color=(.3, .6, 1), target=(0, 0, 0)); rn = random.Random(8); HOT = (1.0, .93, .74)
    BIG = [(.10, 0, .02, .17), (.48, .22, .36, .115), (.42, -.12, -.40, .13), (-.18, .30, -.52, .10), (-.10, .18, .56, .10), (.86, .10, -.06, .12), (.82, .35, .74, .09), (.70, .10, -.86, .10), (-.12, .15, 1.02, .085), (.05, .1, -1.0, .09)]
    ow = drops(1, ((9, 10),) * 3, .01, .02, 1, (0, 0, 0))[0]; dm_ = ow.data
    for i, (x, y, z, r) in enumerate(BIG):
        o = bpy.data.objects.new('bd', dm_); coll.objects.link(o); o.scale = (r,) * 3
        for f in range(-1, F + 6, 3): o.location = (x + .012 * math.sin(f * .10 + i), y, z + .014 * math.sin(f * .08 + 2 * i)); o.keyframe_insert('location', frame=f)
    drops(60, ((-1.2, 1.8), (.7, 2.0), (-1.6, 1.6)), .015, .05, 4, (.03, 0, .02)); spd = .20; t0_ = -14 if W4 else round(at(WT['takra']) if 'takra' in WT and 0 < at(WT['takra']) < F else F * .45) - 12
    n = 0
    for w in range(9 if W4 else 5):
        for i, (x, y, z, r) in enumerate(BIG):
            th = t0_ + 7 + w * 6.5 + (x + .2) / spd * .5 + rn.uniform(-1.5, 1.5); dy, dz = rn.uniform(-.35, .35) * r, rn.uniform(-.45, .45) * r; hit = Vector((x - r * .92, y + dy, z + dz)); o = streak('in', HOT, 9.0, .55, .0045); fly(o, lambda f, th=th, hit=hit: hit + Vector((min(0, (f - th) * spd) - .275 * (f < th), 0, 0)), (1, 0, 0), lambda f, th=th: 1.0 if f < th - 1 else max(0, 1 - (f - th + 1) / 2), .55, .0045)
            for j in range(5):
                a = math.pi + rn.uniform(-.55, .55) if j < 3 else rn.uniform(-1.9, 1.9); d = Vector((math.cos(a), rn.uniform(-.25, .25) - .10, math.sin(a))).normalized(); o = streak('out', HOT, 7.0, .26, .0036); fly(o, lambda f, th=th, d=d, x=x, y=y, z=z, r=r: Vector((x, y, z)) + d * (r + .13 + max(0, f - th) * spd * .75), d, lambda f, th=th: (sm((f - th) / 1.5) * (1 - sm((f - th - 3) / 7))) if f > th else 0.0, .26, .0036)
            if n < 24: lamp('hl', tuple(hit + Vector((-.05, -.05, 0))), lambda f, th=th: 1.6 * math.exp(-((f - th) / 1.6) ** 2), HOT, r=.02); n += 1
    cam = cam_new(34)
    if W4: cam_on(cam, lambda u: (-.42 + .22 * sm(u), -1.75 + .25 * sm(u), .28 - .20 * u), lambda u: (.12 - .10 * u, 0, .02), shake=.006, roll=lambda u: -8 + 10 * sm(u)); go(cam)
    else: cam_on(cam, lambda u: (.34 - .18 * sm(u), -1.10 + .22 * sm(u), .10 - .05 * u), lambda u: (.10, 0, .02), shake=.004, roll=lambda u: 10 - 8 * sm(u)); go(cam)

elif SHOT == 'W5':     # cut-away: straight back into your eyes
    X = lambda f: .30 * f; xspace(X, half=1.75, e=.8); R = cool(solid(xray_car(coll, **dict(DX, a0=.16)))); car_tyre(R, coll); C.area('st', (1.5, -3.5, 3.6), 2.5, 130, color=(.75, .88, 1), target=(0, 0, .8)); C.area('sb', (-2, 3, 2.5), 2.0, 60, color=(.4, .65, 1), target=(0, 0, .8)); [wheels(R, f, X(f) / R['r'], X(f) / R['r'], 0) for f in range(-1, F + 3)]
    ch = person(coll, 'pedhero', 'gdrv', (HX_, 0.0), 90, clip='m_sit_chair_idle_neutral_01', f_len=F, z=HZ_); ch.blinks(1, F, seed=8); chars.append(ch); bpy.context.view_layer.update(); DO = Vector((.12, -.34, .16)); ch.arm.matrix_world = Matrix.Translation(DO) @ Matrix.Translation((HX_, 0, .42)) @ Matrix.Rotation(math.radians(-LB), 4, 'Y') @ Matrix.Translation((-HX_, 0, -.42)) @ ch.arm.matrix_world; rb.pose_add(ch, 1, {'Head': (0, 0, 0)}, ramp=1)
    FOG.update(sigma=.055, amb=(.010, .032, .072), near=.2, patch=.9, nscale=6.0, flow=lambda f: (-X(f), 0, 0)); bl_head(R, lambda f: 1.0, None, k=.9); eye = DO + Vector((-.06, 0, 1.13)); rn = random.Random(3); HOT = (1.0, .90, .66)
    for i in range(46):
        th = -16 + i * 1.05 + rn.uniform(-.8, .8); p1 = Vector((rn.uniform(4.0, 6.4), rn.uniform(-1.0, .3), rn.uniform(.45, 1.7))); p0 = Vector((2.0, -.56, .655)); d0 = p1 - p0; T0 = d0.length / .62; d1 = eye + Vector((.10, 0, 0)) - p1; T1 = d1.length / .50
        o = streak('go', (.85, .94, 1.0), 5.0, .42, .010); fly(o, lambda f, th=th, d0=d0, T0=T0, p0=p0: p0 + d0 * max(0, min(1, (f - th) / T0)), d0, lambda f, th=th, T0=T0: 1.0 if 0 < f - th < T0 else 0.0, .42, .010)
        o = streak('bk', HOT, 9.0, .40, .013); fly(o, lambda f, th=th + T0, d1=d1, T1=T1, p1=p1: p1 + d1 * max(0, min(1, (f - th) / T1)), d1, lambda f, th=th + T0, T1=T1: 1.0 if 0 < f - th < T1 else 0.0, .40, .013)
    lamp('eg', tuple(eye + Vector((.32, -.05, 0))), lambda f: 9 * sm((f - 2) / 10) * (.8 + .2 * math.sin(f * 1.7)), HOT, r=.05); cam = cam_new(25)
    cam_on(cam, lambda u: (3.1 - 1.7 * sm(u), -5.3 + 1.9 * sm(u), 1.35 + .05 * u), lambda u: (2.5 - 1.6 * sm(u), -.2, 1.0 + .10 * u), shake=.010, roll=lambda u: -5 + 6 * sm(u)); go(cam)

elif SHOT == 'W6':     # the eye
    k_ = round(at(WT['wapas'])); fogride(v=V_, s0=20, sigma=.055, near=2.5); cab(); noscr(); h = driver(turn=lambda f: 2 * math.sin(f * .3)); belt(h); g_ = lambda f: .35 + .25 * sm(f / max(1, k_)) + 1.0 * sm((f - k_ + 1) / 4); wall_light(g_, k=2.0); h.face(1, 'neutral', ramp=1); hu.act(h, 1, ramp=1, EyeWide=.8, BrowInnerUp=.5); hu.act(h, k_ + 1, ramp=4, EyeWide=0, EyeSquint=1.0, CheekSquint=.8, BrowDown=1.0, NoseSneer=.4); hu.look(h, 1, 0, 0, 1); rb.pose_add(h, 1, {'Head': (-6, 0, 0)}, ramp=1); rb.pose_add(h, k_ + 1, {'Head': (-2, 4, 2)}, ramp=5)
    cam = cam_new(88); zcam(cam, lambda u: (.26 - .05 * sm(u), .060 - .05 * u, 1.140), lambda u: (-.10, .004 - .022 * sm(u), 1.134), .0010, [(k_, .004)], roll=lambda u: 8 - 11 * sm(u)); go(cam)
