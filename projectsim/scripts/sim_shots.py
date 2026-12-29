"""shots of the SIM reel.  python3 sim_shots.py -- shot=A1 [probe pq=..]"""
import sys
sys.path.insert(0, '/home/user/projectsim/scripts')
from sim_base import *
K = 10.0; s.cycles.transparent_max_bounces = 32

if SHOT == 'C1':      # the SIM card, very close, turning: its gold chip lights up
    sweep(K, z=-.30 * K, light=1.0); r = sim('sm', None, 36.0, glow=lambda f: .32 * sm((f - 18) / 22)); soft(K, (0, 0, 0), .8, 1.0, .6)
    ani(r, lambda f: (0, 0, 0), rot=lambda f: (math.radians(-14 + 8 * f / F), 0, math.radians(-46 + 66 * (.6 * f / F + .4 * sm(f / F))))); dust((0, -.2, 0), (1.2, 1.0, 1.0), 60, .0012)
    cam = lens_cam(lambda u: (-.10 + .16 * u, -1.05 + .42 * sm(u), .12 - .10 * u), lambda u: (0, 0, 0), 50, fstop=.9, shake=.002, roll=lambda u: 6 - 9 * u); go(cam)

elif SHOT == 'B2':     # the SIM socket is empty
    r = phone('ph', K, front=False, tray=False); inside(r, glow=lambda f: .15 + .45 * (.5 + .5 * math.sin(f * .42 - 1))); c = Vector((PW / 2 - .0122, -.0002, SLZ)) * K; soft(K * .5, c, .8, 1.0, .5); env(e=.8); sweep(K, z=-2.2, back=.5); dust(c + Vector((0, -.1, 0)), (.5, .3, .5), 50, .0008)
    cam = lens_cam(lambda u: c + Vector((-.16 + .14 * u, -.42 + .14 * sm(u), -.16 + .10 * u)), lambda u: c + Vector((-.01, 0, 0)), 45, fstop=.8, shake=.0015, roll=lambda u: -9 + 11 * u); go(cam)

elif SHOT == 'B1':     # into the phone: past the red screen, down to the board
    ot = 4; g = lambda f: 1 - sm((f - ot) / 7); sm_ = fade_mat(ui_mat('scr', UI + 'err.png', 1.5), g); r = phone('ph', K, screen=sm_, tray=False)
    gl = bpy.data.objects['phgl']; gm = C.mat('p_gl2', (.004, .004, .005), rough=.05, coat=1); gl.data.materials[0] = fade_mat(gm, g); inside(r, glow=lambda f: .1 + .5 * sm((f - 12) / 10)); c = Vector((PW / 2 - .0122, -.0002, SLZ)) * K; sweep(K, z=-1.8, back=.7); soft(K, (0, 0, 0), .8, 1.0, .7)
    k = track_keys({0.0: (.10, -1.95, .10), .30: (.03, -1.60, .04), 1.0: tuple(c + Vector((-.16, -.44, -.17)))}); tt = track_keys({0.0: (0, 0, .02), .30: (.03, 0, .05), 1.0: tuple(c + Vector((-.02, 0, 0)))}); dust((0, -.8, .1), (1.2, 1.2, 1.4), 60, .0015)
    cam = lens_cam(k, tt, 42, fstop=.8, shake=.002, roll=lambda u: 5 - 14 * sm(u)); go(cam)

elif SHOT == 'B3':     # SIM and icon snap together like two magnets
    sweep(K, z=-2.6, back=1.0); tc = at(WT['chipak']) + 5; u = lambda f: (lambda x: x ** 3)(max(0, min(1, (f - tc + 9) / 9))); hit = lambda f: math.exp(-max(0, f - tc) / 4.0) if f >= tc else 0
    a = sim('sm', None, 50.0, glow=lambda f: .15 + 1.4 * hit(f)); b = icon3d(34.0, e=.75); soft(K, (0, 0, 0), .85, 1.1, .7)
    ani(a, lambda f: (0, .03, -.235 - .42 * (1 - u(f)) - .03 * hit(f)), rot=lambda f: (math.radians(-22 * (1 - u(f)) + 4), 0, math.radians(-8 + 10 * f / F))); ani(b, lambda f: (0, 0, .272 + .42 * (1 - u(f)) + .03 * hit(f)), rot=lambda f: (math.radians(24 * (1 - u(f)) + 4), 0, math.radians(-8 + 10 * f / F)))
    gl = em_mat('sn', (.25, 1.0, .45), 1.0); keyed(bs(gl), 'Emission Strength', lambda f: 30 * hit(f)); o = box('snl', (.50, .10, .014), (0, .02, 0), gl, None, bevel=0); ani(o, None, sc=lambda f: max(1e-4, hit(f))); p_ = lamp('snp', (0, -.35, 0), (.3, 1, .5), lambda f: 26 * hit(f))
    dust((0, -.2, 0), (1.2, .9, 1.8), 50, .0014); cam = lens_cam(lambda u_: (.16 - .22 * u_, -2.05 + .30 * sm(u_), .10 - .06 * u_), lambda u_: (0, 0, .02), 50, fstop=1.2, shake=.002, roll=lambda u_: -5 + 7 * u_); go(cam)

elif SHOT == 'C2':     # the SIM drops into the metal tray
    sweep(K, z=-.9, back=1.2); q = new_empty('q', coll); q.rotation_euler = (math.radians(-62), 0, 0); t = simtray('t', q, 40.0); t.location = (.43, 0, 0); tl = 9; dz = lambda f: (.62 * (1 - max(0, min(1, f / tl)) ** 2) if f < tl else .02 * abs(math.sin((f - tl) * .9)) * math.exp(-(f - tl) / 2.5))
    r = sim('sm', q, 40.0, glow=lambda f: .10 + .5 * math.exp(-abs(f - tl) / 3.0)); ani(r, lambda f: (.43 + TS[0] * 40, TS[1] * 40 - dz(f), 0), rot=lambda f: (math.radians(16 * min(1, dz(f) / .5)), 0, math.radians(-10 * min(1, dz(f) / .5)))); soft(K, (0, 0, 0), .8, 1.2, .6); dust((0, -.4, .2), (1.2, .8, .8), 40, .0011)
    cam = lens_cam(lambda u: (-.42 + .10 * u, -.95 + .10 * sm(u), .78 - .06 * u), lambda u: (0, 0, .02), 50, foc=lambda u: (0, 0, .03), fstop=1.0, shake=.002, roll=lambda u: 4 - 5 * u); go(cam)

elif SHOT == 'C3':     # the tray slides into the phone and clicks shut
    sweep(K, z=-.06, back=1.6); r = phone('ph', K, screen=ui_mat('scr', UI + 'wall.png', .9)); lay(r, (0, 0, 0)); tc = max(20, min(F - 11, round(at(WT['phone'])) + 1)); print('click', tc); t = bpy.data.objects[r['tray']]; X = lambda f: .034 * (1 - sm((f - 4) / (tc - 4)) ** 1.5) + (.0006 * math.exp(-(f - tc) / 2) if f >= tc else 0); ani(t, lambda f: (PW / 2 + X(f), 0, SLZ)); q = sim('sm', t, 1.0, glow=lambda f: .22); q.location = TS; slotline(r)
    c = Vector((PW / 2 * K, SLZ * K, .03)); soft(K, c, .8, 1.3, .7); lp = em_mat('edge', GRN, 0.0, base=(.02, .022, .026)); 
    k = lambda f: math.exp(-(f - tc) / 7) if f >= tc else 0
    e_ = plate('eg', rrect(.0046, .0172, .0022, 8), [(0, 0), (0, .00015)], lp, r, (PW / 2 + .00002, 0, SLZ), w=.0046, h=.0172); e_.rotation_euler = (0, 0, math.pi / 2); keyed(bs(lp), 'Emission Strength', lambda f: 16 * k(f)); dust(c + Vector((.2, 0, .3)), (1.0, 1.0, .7), 40, .0009)
    cam = lens_cam(lambda u: (1.10 - .14 * u, -.52 + .10 * u, .44 - .06 * u), lambda u: c + Vector((.10 - .12 * sm(u), 0, 0)), 60, fstop=1.0, shake=.0015, roll=lambda u: -5 + 5 * u); go(cam)

elif SHOT == 'C4':     # same phone: light runs from the SIM to the icon, the padlock shuts
    r = phone('ph', K, front=False, tray=False); inside(r, glow=lambda f: .35, gcol=(.05, 1, .3)); c = Vector((PW / 2 - .0122, -.0011, SLZ)) * K; q = sim('sm', r, 1.0, glow=lambda f: .5); q.location = c / K; sweep(K, z=-2.0, back=.7); soft(K, (0, 0, 0), .8, 1.1, .6); tl = max(12, min(F - 12, round(at(WT['zaroori']) + 2))); print('lock', tl)
    ic = icon3d(22.0, e=.7); I_ = Vector((-.15, -.34, .06)); ani(ic, lambda f: tuple(I_ + Vector((0, 0, .008 * math.sin(f * .2)))), rot=lambda f: (math.radians(-6), 0, math.radians(-8 + 8 * f / F))); hd = lambda f: 1.02 * sm((f - 1) / (tl - 6)); a_ = c + Vector((0, -.02, 0)); beam('bm', bez(a_, I_ + Vector((.15, -.02, .03)), (.03, -.16, .035)), .0065, (.10, 1.0, .35), hd, tail=.5, e=16, base=5.0)
    pl = padlock(22.0, close=lambda f: sm((f - tl + 3) / 3)); L_ = Vector((-.06, -.56, -.27)); ani(pl, lambda f: tuple(L_), rot=lambda f: (0, math.radians(5 * math.exp(-(f - tl) / 3) * math.sin((f - tl) * 1.5)) if f >= tl else 0, math.radians(-16 + 14 * f / F)), sc=lambda f: 22.0 * sm((f + 6) / 9) * (1 + .10 * (math.exp(-(f - tl) / 3) if f >= tl else 0))); lamp('gp', tuple(I_ + Vector((0, -.4, -.1))), (.2, 1, .45), lambda f: 14 * (math.exp(-(f - tl) / 6) if f >= tl else 0)); dust((0, -.6, 0), (1.2, .9, 1.6), 50, .0010)
    cam = lens_cam(lambda u: (-.36 + .30 * u, -1.62 + .30 * sm(u), -.10 + .10 * u), lambda u: (.02, -.15, .02), 50, foc=lambda u: (0, -.33, 0), fstop=1.6, shake=.002, roll=lambda u: 6 - 8 * u); go(cam)

elif SHOT == 'D1':     # the check leaves the phone as a line of light, over the town to the mast
    dusk(); town(); tw = mast((4.5, 48, 0)); top = Vector((4.5, 47.0, 40.5)); C.sun(1.1, (62, 0, 150), (1.0, .62, .42), angle=6); C.sun(.55, (55, 0, -15), (.45, .60, 1.0), angle=20); r = phone('ph', 14.0, screen=ui_mat('scr', UI + 'chats.png', 1.0)); r.location = (.0, 5.2, 30.2); r.rotation_euler = (math.radians(-58), 0, math.radians(8)); st_ = Vector((.1, 5.0, 30.4)); hd = lambda f: 1.03 * sm(f / (F * .80)); beam('bm', bez(st_, top, (-1.6, 0, 3.2), 80), lambda v: .016 + .20 * v, (.12, .85, 1.0), hd, tail=.30, e=18, base=1.6)
    lamp('tl', tuple(top + Vector((0, -2.5, 0))), (.2, .8, 1), lambda f: 9000 * sm((f - F * .74) / 5) * (.6 + .4 * math.exp(-max(0, f - F * .8) / 5))); C.area('pk', (-2.5, 2.6, 33.5), 2.0, 160, color=(1, .85, .7), target=(0, 5.2, 30.2))
    cam = lens_cam(lambda u: (-1.1 + .8 * sm(u), .5 + .9 * u, 31.9 + .2 * u), track_keys({0.0: (.2, 9, 31.2), 1.0: (2.6, 40, 36.8)}), 30, foc=lambda u: (0, 5.2 + 60 * sm(max(0, u - .2) * 1.6), 31), fstop=.5, shake=.01, roll=lambda u: 5 - 6 * u); go(cam)

elif SHOT == 'D2':     # server room: the line of light shoots down the aisle
    servers(); hd = lambda f: .04 + 1.0 * (f / F) ** 1.0; beam('bm', [(.10 * math.sin(v * 5), -1.0 + 26 * v, 1.50 + .10 * math.sin(v * 7)) for v in np.linspace(0, 1, 120)], .014, (.12, .85, 1.0), hd, tail=.30, e=20, base=1.2)
    for i in range(1): l_ = lamp('ru', (0, 0, 1.4), (.2, .8, 1), lambda f: 60); ani(l_, lambda f: (.0, -1.0 + 26 * hd(f), 1.45))
    cam = lens_cam(lambda u: (.42 - .30 * u, -1.6 + 3.6 * u, 1.30 + .10 * u), lambda u: (0, 7 + 3 * u, 1.35), 24, foc=lambda u: (0, 5 + 3 * u, 1.4), fstop=1.4, shake=.006, roll=lambda u: -8 + 10 * u); go(cam)

elif SHOT == 'D3':     # is the SIM really inside?  this one yes, that one no
    sweep(K, z=-2.0, back=.8); soft(K, (0, 0, 0), .8, 1.1, .6); X1, X2 = 0.0, 1.55; a = phone('pa', K, front=False, tray=False); inside(a, glow=lambda f: .3, gcol=(.05, 1, .3)); q = sim('sm', a, 1.0, glow=lambda f: .45); q.location = (PW / 2 - .0122, -.0011, SLZ); b = phone('pb', K, front=False, tray=False); b.location = (X2, 0, 0); inside(b, glow=lambda f: .4, gcol=(1.0, .06, .03)); ty = round(at(WT['hai'])) - 3; tn = round(at(WT['nahi2'])) - 2; print('yes', ty, 'no', tn)
    pop = lambda f, t: 0 if f < t - 2 else sm((f - t + 2) / 4) * (1 + .25 * math.exp(-max(0, f - t) / 3) * math.cos((f - t) * .8)); tk = tick(17.0, 'tk', lambda f: pop(f, ty)); tk.location = (-.02, -.42, -.12); cx = tick(17.0, 'cx', lambda f: pop(f, tn), col=RED, cross=True); cx.location = (X2 - .02, -.42, -.12)
    sc_ = em_mat('scan', (.15, .85, 1.0), 9.0)
    for x, t0, t1 in ((X1, 2, ty - 2), (X2, tn - 12, tn - 2)): o = box('sc', (.80, .012, .010), (x, -.05, 0), sc_, None, bevel=0); ani(o, lambda f, x=x, t0=t0, t1=t1: (x, -.05, .72 - 1.0 * max(0, min(1, (f - t0) / (t1 - t0)))), sc=lambda f, t0=t0, t1=t1: 1.0 if t0 <= f <= t1 else 1e-4)
    lamp('ly', (X1 - .6, -.7, -.5), (.2, 1, .4), lambda f: 40 * pop(f, ty)); lamp('ln', (X2 - .6, -.7, -.5), (1, .1, .05), lambda f: 60 * pop(f, tn)); dust((.7, -.6, 0), (3, .9, 1.8), 70, .0012); g = lambda u: sm((u * F - (tn - 15)) / 11); cam = lens_cam(lambda u: (-.16 + .2 * u + X2 * g(u), -1.95 + .30 * u, .10), lambda u: (X2 * g(u), 0, .02), 48, foc=lambda u: (X2 * g(u), -.2, 0), fstop=1.6, shake=.002, roll=lambda u: 4 - 6 * u); go(cam)

elif SHOT == 'A1':     # HOOK: he lifts the lid, the new phone lights up
    room(); table(); folk_light(1.35, 1, 1.4); C.area('bnc', (-.1, -1.25, 1.02), .5, 5.0, color=(1, .92, .82), target=(0, -.25, 1.5)); bpy.data.objects['bnc'].visible_glossy = False; lid = lambda f: TZ + BH - .024 + .0045 + .19 * sm((f - 5) / 20) ** 1.2; dy_ = lambda f: .02 * sm((f - 5) / 20); DY[0] = dy_; h = seat(offset=35, face=('smile', .45)); L_ = giftbox(TZ, lambda f: lid(f) - TZ - BH + .024 - .0030, tilt=lambda f: math.radians(-9 * sm((f - 8) / 16))); bpy.data.objects['bx'].location = (0, BY, TZ)
    ani(L_, lambda f: (0, BY + dy_(f), lid(f)), rot=lambda f: (math.radians(-9 * sm((f - 8) / 16)), 0, 0)); on = lambda f: sm((f - 21) / 5); r = phone_up('ph', ui_mat('scr', UI + 'home.png', 1.5, on=on)); r.location = (0, BY, TZ + .0165)
    lamp('pl', (0, BY, TZ + .06), (.75, .55, 1.0), lambda f: 1.1 * on(f), .05); hold_lid(h, lid); act(h, 27, ramp=6, BrowOuterUp=.5, BrowInnerUp=.1, EyeWide=.2, MouthSmile=1.7, CheekSquint=.8, MouthUpperUp=.3, JawOpen=.08); dust((0, -.6, 1.2), (.8, .6, .6), 40, .0009, v=.02)
    cam = lens_cam(lambda u: (-.34 + .22 * u, -1.30 + .20 * sm(u), 1.40 + .16 * sm(u)), lambda u: (0, -.37 - .09 * sm(u), 1.200 - .085 * sm(u)), 42, foc=lambda u: (0, -.42 - .06 * u, 1.12 - .10 * u), fstop=2.6, shake=.003, roll=lambda u: -4 + 5 * u); go(cam)

elif SHOT in ('A2', 'G2'):     # over his shoulder: the finger taps the green icon
    room(); table(); folk_light(.8, .8, .8); h = seat(bend=(18, 0, 0), offset=30 if SHOT == 'A2' else 60); r = phone_up('ph', ui_mat('scr', UI + SHOT + '/0001.png', 1.25, n=F + 2)); PZ = TZ + (.030 if SHOT == 'A2' else .030); lay(r, (0, BY, PZ), yaw=180, tilt=14); box('std', (.05, .05, .022), (0, BY, TZ + .011), mt()['boxin'])
    bpy.context.view_layer.update(); sw, sh_ = PW - .0052, PH - .0052; wl = lambda px, py: r.matrix_world @ Vector(((px / 648 - .5) * sw, -PT / 2 - .0005, (.5 - py / 1404) * sh_)); ip = wl(94 + 2 * 153, 250 + 2 * 172); print('ICON', ip[:])
    if SHOT == 'A2': finger_tap(h, ip, 15, .07, 2, .10)
    else: finger_tap(h, ip, 2, .02, 1, .16); lamp('gg', (0, BY - .02, PZ + .10), (.2, 1, .45), lambda f: 1.0 * sm((f - 6) / 6), .05)
    rest(h, 'L', .24); c = wl(324, 640 if SHOT == 'A2' else 720)
    cam = lens_cam(lambda u: (.05 - .03 * u, c.y + .20 - .02 * u, c.z + .225 - (.045 if SHOT == 'A2' else .03) * sm(u)), lambda u: c + Vector((.004, 0, 0)), 70, foc=lambda u: c, fstop=5.6, shake=.0010, roll=lambda u: -7 + 7 * u); go(cam)

elif SHOT == 'A3':     # the app freezes: red error
    room(); table(); folk_light(.8, .8, .8); r = phone_up('ph', ui_mat('scr', UI + 'A3/0001.png', 1.25, n=F + 2)); PZ = TZ + .030; te = 41; lay(r, (0, BY, PZ), yaw=180, tilt=14); box('std', (.05, .05, .022), (0, BY, TZ + .011), mt()['boxin']); 
    sh_ = lambda f: .0016 * math.exp(-(f - te) / 5) * math.sin((f - te) * 2.4) if f >= te else 0; b0 = r.location.copy(); ani(r, lambda f: tuple(b0 + Vector((sh_(f), 0, 0)))); lamp('rl', (0, BY - .02, PZ + .10), (1, .04, .03), lambda f: 1.6 * sm((f - te + 1) / 3), .05); c = Vector((0, BY, PZ + .004)); ue = te / F
    z = lambda u: .225 - .035 * sm(u / ue) - .040 * sm((u - ue) / .09) - .012 * max(0, u - ue); cam = lens_cam(lambda u: (.02 - .02 * u, c.y + z(u) * .88, c.z + z(u)), lambda u: c + Vector((0, 0, 0)), 62, foc=lambda u: c, fstop=5.6, shake=.0010, hits=[(te, .004)], roll=lambda u: 0 + 5 * sm(u / ue) - 8 * sm((u - ue) / .12)); go(cam)

elif SHOT in ('B0', 'G3'):     # his face: shocked at the red error / happy when it opens
    good = SHOT == 'G3'; room(); table(); folk_light(.75, 1.1, .8); h = seat(bend=(5, 0, 0) if good else (6, 0, 0), spine=(0, 0, 0), offset=60, look_=-.30, face=('smile', .5) if good else ('worried', .8)); col = (.75, 1, .72) if good else (1, .20, .13)
    ph = lambda f: Vector((.0, -.47, 1.265 + .008 * math.sin(f * .12))); fw = Vector((0, .80, .60)); r = phone('ph', 1.0, screen=ui_mat('scr', UI + ('chats.png' if good else 'err.png'), 1.4)); r.rotation_euler = (math.radians(-32), 0, math.pi); ani(r, lambda f: tuple(ph(f))); C.area('fl_', (-.02, -.50, 1.36), .12, 1.2 if good else 1.9, color=col, target=(0, -.28, 1.56)); bpy.data.objects['fl_'].visible_glossy = False
    for side, sg in (('R', -1), ('L', 1)): hand(h, side, lambda f, sg=sg: ph(f) + Vector((sg * .052, .055, -.105)), (-sg * .10, -.35, .93), (-sg * .80, .45, .10), (sg * .9, .2, -.8), curl=(.42, .55))
    if good: act(h, 1, ramp=1, MouthSmile=.6, BrowInnerUp=0); act(h, 9, ramp=6, MouthSmile=1.15, CheekSquint=1.0, MouthUpperUp=0, BrowInnerUp=0, BrowOuterUp=.30, JawOpen=0, EyeSquint=.30); rb.pose_add(h, 14, {'Head': (0, 6, 0), 'Spine2': (-4, 0, 0)}, ramp=10)
    else: act(h, 1, ramp=1, BrowInnerUp=.4, JawOpen=.05); act(h, 5, ramp=3, BrowOuterUp=1, BrowInnerUp=.9, EyeWide=1.0, JawOpen=.50); rb.pose_add(h, 7, {'Head': (0, 0, 0), 'Spine2': (-8, 0, 0)}, ramp=5)
    cam = lens_cam(lambda u: (-.24 + .12 * u, -1.20 + .16 * sm(u), 1.46 + .02 * u), lambda u: (0, -.28, 1.445), 72, foc=lambda u: (0, -.29, 1.53), fstop=2.0, shake=.003, hits=[] if good else [(3, .012)], roll=lambda u: (4 - 6 * u) if good else (-7 + 7 * u)); go(cam)

elif SHOT == 'G1':     # he pushes the SIM tray into the new phone
    room(); table(); folk_light(1.0, 1.1, .8); h = seat(bend=(22, 0, 0), spine=(5, 0, 0), offset=20, face=('smile', .25)); r = phone_up('ph', ui_mat('scr', UI + 'home.png', .9)); PZ = TZ + .030; r.location = (0, BY, PZ); box('std', (.03, .09, .024), (.01, BY, TZ + .012), mt()['ic']); tc = 33; t = bpy.data.objects[r['tray']]; X = lambda f: .021 * (1 - sm((f - 6) / (tc - 6))); ani(t, lambda f: (PW / 2 + X(f), 0, SLZ)); q = sim('sm', t, 1.0, glow=lambda f: .18); q.location = TS; slotline(r); bpy.context.view_layer.update()
    ty = BY - SLZ; fd = Vector((.90, -.30, -.30)).normalized(); pn = Vector((-.20, .30, -.93)); pn = (pn - fd * pn.dot(fd)).normalized(); OFF = Vector((0, 0, 0)); P0 = lambda f: Vector((-PW / 2 - .0012 - X(f) - .05 * sm((f - tc - 4) / 9) - .012 * (1 - sm(f / 6)), ty, PZ + .001 + .015 * sm((f - tc - 4) / 9))); T = lambda f: P0(f) - fd * .178 - pn * .008 + OFF; fingers(h, 'R', {1: (1.10, .9)}, {1: .06}); arm_solve(coll, h, 'R', T, fd, pn, F, POST, elbow=(-1, .5, -.2)); RUN[h.name, 'R'] = POST[-1]; touch(h, 'R', lambda f: P0(f), tc, OFF)
    hand(h, 'L', lambda f: Vector((PW / 2 + .055, BY + .085, PZ + .030)), (-.42, -.88, -.22), (-.45, .10, -.89), (1.0, .3, -.4), curl=(.30, .25)); k = lambda f: math.exp(-(f - tc) / 8) if f >= tc else 0; lp = em_mat('edge', GRN, 0.0, base=(.02, .022, .026)); e_ = plate('eg', rrect(.0046, .0172, .0022, 8), [(0, 0), (0, .00015)], lp, r, (PW / 2 + .00002, 0, SLZ), w=.0046, h=.0172); e_.rotation_euler = (0, 0, math.pi / 2); keyed(bs(lp), 'Emission Strength', lambda f: 14 * k(f)); lamp('gk', (-.07, ty - .02, PZ + .02), (.2, 1, .4), lambda f: .10 * k(f), .02)
    c = Vector((-.045, ty, PZ)); cam = lens_cam(lambda u: c + Vector((-.10 + .05 * u, -.23 + .03 * sm(u), .115 - .015 * u)), lambda u: c + Vector((.026, .014, .004)), 64, foc=lambda u: c, fstop=5.6, shake=.0010, hits=[(tc, .002)], roll=lambda u: 5 - 6 * u); go(cam)

elif SHOT == 'H1':     # LOOP: back to the closed box with his hands on the lid (ends where A1 begins)
    room(); table(); folk_light(1.35, 1, 1.4); C.area('bnc', (-.1, -1.25, 1.02), .5, 5.0, color=(1, .92, .82), target=(0, -.25, 1.5)); bpy.data.objects['bnc'].visible_glossy = False; z0 = TZ + BH - .024 + .0045; h = seat(offset=0, face=('smile', .45)); L_ = giftbox(TZ); bpy.data.objects['bx'].location = (0, BY, TZ); ani(L_, lambda f: (0, BY, z0)); r = phone_up('ph', None); r.location = (0, BY, TZ + .0165); hold_lid(h, lambda f: z0); dust((0, -.6, 1.2), (.8, .6, .6), 40, .0009, v=.02)
    P1, T1 = Vector((-.34, -1.30, 1.40)), Vector((0, -.37, 1.200)); cam = lens_cam(lambda u: tuple(Vector((-.06, -.93, 1.20)).lerp(P1, sm(u))), lambda u: tuple(Vector((0, BY + .02, 1.0)).lerp(T1, sm(u))), 42, foc=lambda u: tuple(Vector((0, BY, .99)).lerp(Vector((0, -.42, 1.12)), sm(u))), fstop=2.6, shake=.003, roll=lambda u: 5 - 9 * sm(u)); go(cam)

elif SHOT == 'E1':     # the scammer's desk: one laptop, fifty accounts, phones everywhere
    room('dark'); table('slate', w=1.9); t_ = (0, -.4, 1.2); C.area('ek', (-1.3, -1.0, 2.1), .9, 26, color=(.35, .5, 1), target=t_); C.area('er', (1.3, .7, 2.0), .6, 26, color=(1, .16, .10), target=t_); C.area('er2', (-1.2, .9, 1.9), .6, 16, color=(.2, .45, 1), target=t_); env(e=.22); m = ui_mat('grid', UI + 'E1/0001.png', 1.5); laptop(m); h = seat('tmanc', bend=(8, 0, 0), spine=(4, 0, 0), offset=15)
    ws = img_mat('wsc', UI + 'bubble.png', emit=.0); sm_ = ui_mat('ps', UI + 'chats.png', .9); P_ = [(-.62 + i * .098, -.84 + .06 * abs(i - 6) / 6 * 2, TZ + .19) for i in range(13)]; C.box('shl', (1.5, .16, .02), (0, -.82, TZ + .18), mt()['dsteel'], coll, bevel=.003); [C.box('shp', (.02, .12, .18), (x, -.84, TZ + .09), mt()['dsteel'], coll) for x in (-.7, .7)]; rackphones(P_, lambda i: sm_, yaw=180, tilt=-14); rackphones([(sg * (.36 + .10 * i), -.60 + .02 * i, TZ) for sg in (-1, 1) for i in range(3)], lambda i: sm_, yaw=180, tilt=-14); C.area('scl', (0, -.55, 1.12), .28, 1.8, color=(.35, 1, .55), target=(0, -.2, 1.4))
    for side, sg in (('R', -1), ('L', 1)): hand(h, side, lambda f, sg=sg: Vector((sg * .085, -.36 + .003 * math.sin(f * .9 + sg), TZ + .055 + .004 * math.sin(f * 1.3 + sg * 2))), (-sg * .12, -.97, -.18), (0, -.1, -1), (sg * 1.0, .3, -.5), curl=(.38, .25))
    [C.box('ch', (.50, .05, .55), (0, .27, 1.02), C.mat('chr', (.03, .03, .035), rough=.6), coll, bevel=.02)]; cam = lens_cam(lambda u: (-.40 + .07 * u, .04 - .05 * sm(u), 1.55 - .03 * u), lambda u: (-.03, -.62, 1.10), 36, foc=lambda u: (0, -.60, 1.08), fstop=3.2, shake=.004, roll=lambda u: 6 - 7 * u); go(cam)

elif SHOT == 'E2':     # the numbers turn red, one after the other
    m = ui_mat('grid', UI + 'E2/0001.png', 1.6, n=F + 2, rough=.12); p = plate('ls', rrect(12.8, 8.0, .02, 3), [(0, 0)], m, None, w=12.8, h=8.0, caps=(True, False), uv=True, es=0); env(e=.05); lamp('rr', (0, -3, 0), (1, .1, .06), lambda f: 100)
    cam = lens_cam(lambda u: (-2.6 + 2.2 * u, -3.9 - .5 * sm(u), -1.1 + .7 * u), lambda u: (-1.0 + .9 * u, 0, .25 - .05 * u), 40, fstop=.12, shake=.012, roll=lambda u: -9 + 9 * u); go(cam)

elif SHOT == 'E3':     # his phones die one by one; he panics
    room('dark'); table('slate', w=1.9); t_ = (0, -.35, 1.4); C.area('ek', (-1.2, -1.3, 2.1), .9, 34, color=(.55, .68, 1), target=t_); C.area('er2', (-1.1, .9, 1.9), .6, 24, color=(.2, .45, 1), target=t_); C.area('er', (1.2, .9, 1.9), .6, 18, color=(1, .2, .12), target=t_); env(e=.24); n = 9; od = [4, 2, 6, 1, 7, 3, 5, 0, 8]; tk_ = {i: 5 + 4.6 * k for k, i in enumerate(od)}; nx = lambda f: sum(1 - sm((f - tk_[i]) / 3) for i in range(n)) / n
    h = seat('tmanc', bend=(7, 0, 0), spine=(0, 0, 0), offset=15, look_=-.45, face=('worried', .9)); act(h, 1, ramp=1, BrowInnerUp=.5, JawOpen=.06); act(h, 14, ramp=6, BrowOuterUp=.9, BrowInnerUp=.9, EyeWide=.9, JawOpen=.35)
    for f, y_ in ((8, .5), (16, -.6), (24, .6), (33, -.3), (41, .5)): hu.look(h, f, y_, -.45, 2); rb.pose_add(h, f, {'Head': (6, 0, 7 * y_)}, ramp=5)
    rackphones([((i - 4) * .080, -.66 - .05 * (1 - abs(i - 4) / 4), TZ) for i in range(n)], lambda i: ui_mat('e%d' % i, UI + 'err.png', 1.5, on=lambda f, i=i: (1 - sm((f - tk_[i]) / 2.5)) * (1 + .8 * math.exp(-abs(f - tk_[i]) / 1.2))), yaw=0, tilt=-14)
    lamp('rd', (0, -.62, 1.16), (1, .12, .08), lambda f: 3.4 * nx(f), .12)
    for side, sg in (('R', -1), ('L', 1)): hand(h, side, lambda f, sg=sg: Vector((sg * (.105 + .01 * sm(f / 20)), -.20, 1.545 + .02 * sm(f / 20))), (-sg * .25, .28, .92), (-sg * .95, .05, .25), (sg * 1.0, -.35, -.35), curl=(.22, .2))
    cam = lens_cam(lambda u: (-.22 + .22 * u, -1.60 + .14 * sm(u), 1.30 + .02 * u), lambda u: (0, -.45, 1.285), 56, foc=lambda u: (0, -.72 + .42 * sm(max(0, u - .25) * 2.2), 1.10 + .35 * sm(max(0, u - .25) * 2.2)), fstop=2.4, shake=.004, roll=lambda u: 5 - 7 * u); go(cam)

elif SHOT == 'F1':     # an old account on an old phone: he scrolls and smiles, nothing changes
    room('warm'); table('wood'); folk_light(1.0, .8, 1.0, kc=(1, .86, .68), rc=(1.0, .80, .55)); h = seat('judge', bend=(0, 0, 0), spine=(-3, 0, 0), offset=10, look_=-.40, face=None); act(h, 1, ramp=1, MouthSmile=1.3, BrowInnerUp=.1, BrowOuterUp=.15, CheekSquint=.4); act(h, 26, ramp=14, MouthSmile=1.8, BrowInnerUp=.12, CheekSquint=.8, BrowOuterUp=.35, EyeSquint=.3); rb.pose_add(h, 34, {'Head': (3, 5, 0)}, ramp=20); chai((.19, -.46, TZ))
    ph = lambda f: Vector((.0, -.47, 1.235 + .006 * math.sin(f * .10))); r = phone('ph', 1.0, screen=ui_mat('scr', UI + 'F1/0001.png', 1.3, n=F + 2), old=True, col=C.mat('oldb', (.16, .16, .17), rough=.5)); r.rotation_euler = (math.radians(-32), 0, math.pi); ani(r, lambda f: tuple(ph(f))); C.area('fl_', (-.02, -.50, 1.33), .12, .8, color=(.80, 1, .82), target=(0, -.28, 1.56)); bpy.data.objects['fl_'].visible_glossy = False
    for side, sg in (('R', -1), ('L', 1)): hand(h, side, lambda f, sg=sg: ph(f) + Vector((sg * .052, .055, -.105)), (-sg * .10, -.35, .93), (-sg * .80, .45, .10), (sg * .9, .2, -.8), curl=(.42, .55))
    cam = lens_cam(lambda u: (.36 - .20 * u, -1.32 + .18 * sm(u), 1.44 + .02 * u), lambda u: (.01, -.33, 1.345 + .03 * u), 58, foc=lambda u: (0, -.30, 1.50), fstop=2.6, shake=.003, roll=lambda u: 4 - 5 * u); go(cam)

elif SHOT == 'F2':     # the old phone next to the chai: messages keep coming
    room('warm'); table('wood'); folk_light(1.1, .8, 1.0, kc=(1, .86, .68), rc=(1.0, .80, .55)); r = phone_up('ph', ui_mat('scr', UI + 'F2/0001.png', 1.25, n=F + 2), old=True); PZ = TZ + .030; lay(r, (0, BY, PZ), yaw=180, tilt=14); box('std', (.05, .05, .022), (0, BY, TZ + .011), mt()['ic']); chai((.075, BY - .095, TZ)); sc_ = C.mat('scr_', (.5, .5, .52), rough=.3); [box('sc', (.00012, .00003, l), (x, -PT / 2 - .00048, z), sc_, r, bevel=0, rot=(0, a, 0)) for x, z, l, a in ((.018, .040, .020, .5), (.012, .034, .012, 1.2), (-.02, -.05, .016, -.7))]
    c = Vector((.012, BY - .012, PZ + .010)); lamp('gg', (0, BY - .02, PZ + .12), (.6, 1, .7), lambda f: .35, .05); cam = lens_cam(lambda u: (-.13 + .07 * u, c.y + .235 - .03 * sm(u), c.z + .20 - .02 * u), lambda u: c, 56, foc=lambda u: Vector((0, BY, PZ)), fstop=4.5, shake=.0012, roll=lambda u: 6 - 7 * u); go(cam)
