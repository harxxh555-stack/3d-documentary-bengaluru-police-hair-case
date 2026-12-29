"""Airport X-ray TIP reel shots.  usage: python3 xray_shots.py -- shot=X1 [probe] [spp=..] [res=..]"""
import sys
sys.path.insert(0, '/home/user/projectxray/scripts')
from xray_lib import *
from atm_lib import look_euler
from pm_base import smooth

A = parse_args()
SHOT = A.get('shot', 'X1')
NF = dict(X1=60, X2=45, X3=60, X4=60, X5=75, X6=60, X7=75, X8=105, X9=90, X10=60, X11=75, X12=60, X13=80,
          X14=60, X15=60, X17=150, X19=60, X20=75, X21=90, X22=75)
F = NF[SHOT]
# only the frames the edit uses get rendered (saved from 0001 = scene frame r0)
RNG = dict(X1=(1, 40), X2=(6, 40), X3=(6, 46), X4=(1, 32), X5=(30, 66), X6=(15, 46), X9=(10, 74), X15=(1, 52), X21=(1, 82))
_render_shot = render_shot


def render_shot(s, cam, name, n, args, step=1, f0=1):
    n = min(n, USE.get(name, n))
    r = RNG.get(name)
    if r:
        return _render_shot(s, cam, name, min(n, r[1] - r[0] + 1), args, step, r[0])
    return _render_shot(s, cam, name, n, args, step, f0)
A.setdefault('out', P + '/short/renders/ft')
USE = dict(X8=97, X14=55, X15=40, X19=55, X22=55)      # frames the short uses
_st = P + '/renders/step2'
s = setup_x(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 12)), frame_end=F, exp=float(A.get('exp', 0.0)))
s.render.use_motion_blur = SHOT in ('X2', 'X5', 'X9', 'X17', 'X4')
coll = bpy.context.scene.collection

SEQ = dict(X1=('hook', 60), X2=('hook', 60), X3=('hook', 60), X4=('hook', 60), X7=('normal', 60), X10=('tip', 60),
           X11=('tip', 60), X12=('test', 60), X13=('miss', 60), X14=('normal', 60), X17=('many', 90), X19=('tip', 60),
           X20=('normal', 60), X21=('real', 90))
seq, sn = SEQ.get(SHOT, ('normal', 60))

terminal(coll, lanes=SHOT not in ('X1', 'X10', 'X12', 'X13'))
lights(coll)
M = xray_machine(coll)
D = desk(coll, seq, sn, f0=1)
chars = []


def cam_new(lens=30, dof=None, fstop=2.8):
    c = C.camera('Cam', lens=lens, dof_obj=dof, fstop=fstop)
    c.data.clip_start = 0.01; c.data.clip_end = 300
    return c


def static_cam(cam, loc, tgt):
    cam.location = loc; cam.rotation_euler = look_euler(Vector(loc), Vector(tgt), cam.rotation_euler.copy())


POST = []


def fin():
    for ch in chars:
        rb.finalize(ch)
        ad = ch.arm.animation_data; ika = bpy.data.actions.get(ch.arm.name + 'Action')
        if ad.action is None and ika is not None:      # keep IK influence keys alive after finalize
            ad.action = ika
            try:
                if ad.action_slot is None and len(ika.slots):
                    ad.action_slot = ika.slots[0]
            except Exception:
                pass
    for fn in POST:
        fn()


def ik_fix(ch, tg, side='R', bone='Finger1', tail=False):
    """Fit each IK target key (Nelder-Mead) so the hand really lands where the key says
    (the rig's forearm tail is not the wrist).  Measured point: base of the middle finger by default."""
    def run():
        from scipy.optimize import minimize
        import numpy as _np
        # rb.finalize() leaves the armature with no active action: re-attach the one holding the IK influence keys
        ad = ch.arm.animation_data
        ika = bpy.data.actions.get(ch.arm.name + 'Action')
        if ad.action is None and ika is not None:
            ad.action = ika
            try:
                if ad.action_slot is None and len(ika.slots):
                    ad.action_slot = ika.slots[0]
            except Exception:
                pass
        ad.action_blend_type = 'REPLACE'
        frames = sorted(set(TGKEYS[tg.name]))
        want = {}
        for f in frames:
            s.frame_set(f); want[f] = tg.matrix_world.translation.copy()
        def put(f, x):
            tg.location = Vector(x); tg.keyframe_insert('location', frame=f)
        ikc = [c for pb in ch.arm.pose.bones for c in pb.constraints if c.type == 'IK' and c.target == tg]
        for f in frames:
            w = want[f]
            s.frame_set(f)
            if ikc and ikc[0].influence < 0.95:
                continue                      # IK still ramping in: leave this key as authored
            def err(x, f=f, w=w):
                put(f, x); s.frame_set(f); bpy.context.view_layer.update()
                pb = ch.arm.pose.bones['Bip01 %s %s' % (side, bone)]
                pt = ch.arm.matrix_world @ (pb.tail if tail else pb.head)
                return (pt - w).length + 0.02 * (Vector(x) - w).length
            best = None
            for st in (_np.array(w), _np.array(w) + _np.array((0.0, -0.2, 0.15)), _np.array(w) + _np.array((0.1, 0.1, -0.1))):
                r = minimize(err, st, method='Nelder-Mead', options=dict(xatol=0.002, fatol=0.002, maxiter=160))
                if best is None or r.fun < best.fun:
                    best = r
            put(f, best.x); print('IKFIT', f, round(best.fun, 3))
    POST.append(run)


TGKEYS = {}


def head(ch, f=30):
    return ch.bone_world('Bip01 Head', f)


BDIR = (Vector((BTN.x, BTN.y, 0)) - Vector((0.2, -2.02, 0))).normalized()


def slam_target(keys):
    """Wrist target: keys of (frame, back, up) metres relative to the button (back = toward the officer).
    The wrist sits ~7 cm behind the button centre so the fist/palm lands on it."""
    tg = bpy.data.objects.new('slam_tg', None); coll.objects.link(tg)
    for f, back, up in keys:
        tg.location = Vector((BTN.x, BTN.y, 0.875)) - BDIR * (0.0 + back) + Vector((0, 0, up))
        tg.keyframe_insert('location', frame=f); TGKEYS.setdefault(tg.name, []).append(f)
    return tg


def btn_flash(f):
    bs = D['btn'].active_material.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = (1.0, 0.02, 0.01, 1)
    st = bs.inputs['Emission Strength']
    for ff, v in ((1, 0.5), (f - 1, 0.5), (f, 4.0), (f + 14, 2.0), (f + 40, 2.5)):
        st.default_value = v; st.keyframe_insert('default_value', frame=ff)
    gl = C.point('btn_glow', (BTN.x, BTN.y, 0.9), 0, color=(1, 0.08, 0.04), radius=0.05)
    for ff, v in ((1, 0), (f - 1, 0), (f, 5), (f + 40, 3)):
        gl.data.energy = v; gl.data.keyframe_insert('energy', frame=ff)


def red_alarm(f0, f1, period=8):
    lamp_strobe(M['lamp'], f0, f1, period=period)
    pl = C.point('alarm_l', (0.8, -0.9, 2.2), 0, color=(1.0, 0.04, 0.02), radius=0.4)
    if f0 > 1:
        pl.data.energy = 0; pl.data.keyframe_insert('energy', frame=f0 - 1)
    for f in range(f0, f1 + 1, period // 2):
        on = ((f - f0) // (period // 2)) % 2 == 0
        pl.data.energy = 1600 if on else 0; pl.data.keyframe_insert('energy', frame=f)
    for fc in pl.data.animation_data.action.fcurves if hasattr(pl.data.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    return pl


def screen_cam(f_push, d0, d1, xoff=0.0, roll=0.0, lens=40):
    """Close on the monitor, push from distance d0 to d1 (metres in front of the screen)."""
    cam = cam_new(lens)
    tgt = lambda u: (MON.x + 0.03, MON.y, MON.z - 0.01)
    path_cam(cam, 1, F, lambda u: (MON.x + xoff * (1 - u), MON.y - (d0 + (d1 - d0) * smooth(u)), MON.z + 0.02),
             tgt, step=1, shake=0.0015)
    if roll:
        for f in range(1, F + 1):
            cam.rotation_mode = 'XYZ'
    return cam


# ================================================================== shots
if SHOT == 'X1':        # HOOK: X-ray screen, a gun in the bag with a flashing red box. Slow aggressive push-in.
    C.area('x1_rim', (MON.x - 0.6, MON.y - 0.4, 1.6), 0.6, 30, color=(1.0, 0.3, 0.2), target=MON)
    cam = screen_cam(F, 0.46, 0.27, xoff=0.04)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X2':      # hand SLAMS the red button (from across the desk, the fist comes down at us)
    off = officer(coll, clip='m_sit_table_idle_neutral_01', f_len=F); chars.append(off)
    off.face(6, 'stern', w=1.0, ramp=4)
    rb.pose_add(off, 16, {'Spine1': (12, 0, 0), 'Head': (6, 0, 0)}, ramp=8)
    tg = slam_target(((1, 0.18, 0.2), (12, 0.06, 0.07), (17, 0.0, 0.0), (40, 0.0, 0.0), (45, 0.02, 0.04)))
    rb.ik_hand(off, 'R', tg, 4, F + 5, ramp=4, wrist=False); ik_fix(off, tg)
    press(D['btn'], 17, depth=0.015)
    btn_flash(17)
    red_alarm(17, F, period=8)
    foc = C.focus_empty('f2', (BTN.x, BTN.y, 0.84))
    cam = cam_new(30, dof=foc, fstop=2.8)
    path_cam(cam, 1, F, lambda u: (BTN.x + 0.30 - 0.05 * u, BTN.y + 0.40 - 0.06 * u, 0.93 + 0.02 * u), lambda u: (BTN.x - 0.06, BTN.y - 0.08, 0.9),
             shake=0.002)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X3':      # passenger shock close-up (it's HIS bag)
    off = officer(coll, f_len=F); chars.append(off)
    p = passenger(coll, 'byst2', 'pax', (2.55, -1.05), 25, clip='m_idle_nervous_01', f_len=F); chars.append(p)
    p.face(1, 'neutral', ramp=1); p.face(12, 'shock', w=1.35, ramp=4)
    rb.pose_add(p, 14, {'Head': (-3, 0, 0), 'Spine1': (-5, 0, 0)}, ramp=5)
    rl = C.point('x3_red', (2.1, -1.75, 1.75), 0, color=(1.0, 0.05, 0.03), radius=0.2)
    for f in range(1, F + 1, 4):
        rl.data.energy = 45 if (f // 4) % 2 == 0 else 3; rl.data.keyframe_insert('energy', frame=f)
    suitcase('bag_on_rollers', coll, col=(0.55, 0.06, 0.08), loc=(1.9, 0, BELT_Z))
    red_alarm(1, F, period=8)
    hp = head(p, 20)
    foc = C.focus_empty('f3', hp + Vector((0, 0, 0.05)))
    cam = cam_new(55, dof=foc, fstop=2.0)
    fwd = Vector((math.sin(math.radians(25)) * -1, -math.cos(math.radians(25)), 0))     # character faces yaw 25
    fwd = Vector((-math.sin(math.radians(25)), -math.cos(math.radians(25)), 0))
    c0 = hp + fwd * 1.05 + Vector((0.12, 0, 0.0)); c1 = hp + fwd * 0.72 + Vector((0.06, 0, 0.02))
    C.area('x3_key', tuple(hp + fwd * 0.9 + Vector((-0.6, 0, 0.4))), 0.8, 45, color=(1.0, 0.95, 0.9), target=tuple(hp))
    path_cam(cam, 1, F, lambda u: c0.lerp(c1, smooth(min(1, u * 1.6))), lambda u: hp + Vector((0, 0, 0.02)), shake=0.002)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X4':      # wide: alarm strobing over the machine, fast arc
    off = officer(coll, f_len=F); chars.append(off)
    p = passenger(coll, 'byst2', 'pax', (2.55, -1.05), 25, clip='m_idle_nervous_01', f_len=F); chars.append(p)
    p.face(1, 'shock', ramp=1)
    suitcase('bag_on_rollers', coll, col=(0.55, 0.06, 0.08), loc=(1.9, 0, BELT_Z))
    for k, (role, xy, yaw) in enumerate((('byst1', (-2.6, -1.0), 20), ('lady', (-3.4, -1.3), 10), ('employee', (-4.3, -1.1), 0))):
        q = passenger(coll, role, 'q%d' % k, xy, yaw, clip='m_idle_look_around_01', f_len=F, offset=k * 20); chars.append(q)
        q.face(1, 'worried', ramp=1)
    red_alarm(1, F, period=8)
    for o in bpy.data.objects:
        if o.name.startswith('ceil_a'):
            o.data.energy *= 0.55
    cam = cam_new(24)
    path_cam(cam, 1, F, lambda u: (-2.6 + 1.2 * u, -3.4 + 0.3 * u, 1.9 - 0.3 * u), lambda u: (0.5, -0.5, 1.2), shake=0.004)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X5':      # suitcase gliding on the entry belt toward the tunnel (tracking, belt level)
    off = officer(coll, f_len=F); chars.append(off)
    b = suitcase('bag', coll, col=(0.05, 0.38, 0.42), loc=(-3.2, 0, BELT_Z))
    move(b, 1, F, (-3.3, 0, BELT_Z), (-1.3, 0, BELT_Z), ease=False)
    backpack('bp', coll, loc=(-3.4, 0, BELT_Z)); move(bpy.data.objects['bp'], 1, F, (-4.2, 0, BELT_Z), (-2.2, 0, BELT_Z), ease=False)
    curtain_flap(M['strips'], -1, 70)
    cam = cam_new(30)
    path_cam(cam, 1, F, lambda u: (-3.7 + 2.0 * u, -1.05, 1.0), lambda u: (-2.7 + 2.0 * u, 0.0, 0.85), shake=0.002)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X6':      # low angle: bag swallowed by the tunnel, curtains flap
    b = suitcase('bag', coll, col=(0.05, 0.38, 0.42), loc=(-2.6, 0, BELT_Z))
    move(b, 1, F, (-2.7, 0, BELT_Z), (-0.4, 0, BELT_Z), ease=False)
    curtain_flap(M['strips'], -1, 22, dur=26)
    C.area('x6_fill', (-2.0, -1.2, 1.4), 1.0, 60, color=(1.0, 0.95, 0.9), target=(-1.2, 0, 0.9))
    cam = cam_new(22)
    path_cam(cam, 1, F, lambda u: (-3.2 + 0.4 * u, -0.28, 1.22 - 0.06 * u), lambda u: (-1.1, 0.0, 0.98), shake=0.0015)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X7':      # over the shoulder: the screener and the screen (normal bag scrolling in)
    off = officer(coll, f_len=F); chars.append(off)
    foc = C.focus_empty('f7', MON)
    cam = cam_new(32, dof=foc, fstop=3.2)
    path_cam(cam, 1, F, lambda u: (0.98 - 0.1 * u, -2.6 + 0.3 * u, 1.78 - 0.05 * u), lambda u: (MON.x + 0.02, MON.y, MON.z - 0.02), shake=0.0015)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT in ('X8', 'X9'):   # hologram: thousands of FAKE threat images live inside the machine
    off = officer(coll, f_len=F); chars.append(off)
    H = hologram(coll, red_at=(4, 1), cols=7, rows=5, tile=0.44, gap=0.07, center=(0.0, 0.0, 3.25),
                 f_in=1 if SHOT == 'X8' else -60, stagger=2)
    for o in bpy.data.objects:
        if o.name.startswith('ceil_a'):
            o.data.energy *= 0.25
        if o.name in ('sign', 'sign_t', 'board', 'board_s'):
            o.hide_render = True
    bpy.data.materials['strip_m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.5
    bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
    if SHOT == 'X8':
        cam = cam_new(24)
        path_cam(cam, 1, F, lambda u: (-1.3 + 1.9 * smooth(u), -3.6 + 0.5 * u, 1.45 + 0.7 * smooth(u)), lambda u: (0.0, 0.0, 2.95), shake=0.002)
    else:
        red = H['red']; p0 = red.location.copy()
        for f, loc, sc in ((1, p0, 1.0), (20, p0 + Vector((0, -0.6, 0)), 1.5), (50, Vector((0.0, -0.2, 1.4)), 0.8), (62, Vector((0.0, 0.0, 1.05)), 0.25)):
            red.location = loc; red.scale = (sc, sc, sc); red.keyframe_insert('location', frame=f); red.keyframe_insert('scale', frame=f)
        v = red.active_material.node_tree.nodes['vis']
        for f, a in ((60, 1.0), (64, 0.0)):
            v.outputs[0].default_value = a; v.outputs[0].keyframe_insert('default_value', frame=f)
        for t in H['tiles']:            # the rest of the grid dims
            if t is red:
                continue
            vv = t.active_material.node_tree.nodes['vis']
            for f, a in ((14, 1.0), (30, 0.18)):
                vv.outputs[0].default_value = a; vv.outputs[0].keyframe_insert('default_value', frame=f)
        b = suitcase('bag', coll, col=(0.05, 0.38, 0.42), loc=(-0.2, 0, BELT_Z))
        fl = C.point('tun_flash', (0, -0.1, 1.05), 0, color=(1.0, 0.15, 0.1), radius=0.3)
        for f, e in ((61, 0), (63, 600), (75, 60), (90, 0)):
            fl.data.energy = e; fl.data.keyframe_insert('energy', frame=f)
        cam = cam_new(26)
        path_cam(cam, 1, F, lambda u: (0.9 - 0.5 * u, -3.4 + 0.6 * smooth(u), 2.5 - 0.8 * smooth(u)), lambda u: (0.1, 0.0, 3.2 - 2.0 * smooth(u)), shake=0.002)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT in ('X10', 'X12', 'X13'):   # screen close-ups: TIP gun appears / TEST passed / MISSED logged
    if SHOT == 'X10':
        cam = screen_cam(F, 0.42, 0.3, xoff=-0.05)
    elif SHOT == 'X12':
        cam = cam_new(36)
        path_cam(cam, 1, F, lambda u: (MON.x - 0.16 + 0.08 * u, MON.y - 0.36, MON.z + 0.04), lambda u: (MON.x, MON.y, MON.z), shake=0.0015)
    else:
        cam = screen_cam(F, 0.28, 0.44, xoff=0.03)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X11':     # screener spots it and presses the button (side, face lit by the screen)
    off = officer(coll, f_len=F); chars.append(off)
    off.face(10, 'stern', w=0.8)
    rb.pose_add(off, 18, {'Spine1': (10, 0, 0), 'Head': (6, 0, 0)}, ramp=10)
    tg = slam_target(((24, 0.2, 0.18), (36, 0.05, 0.06), (40, 0.0, 0.0), (75, 0.0, 0.0)))
    rb.ik_hand(off, 'R', tg, 30, F + 5, ramp=8, wrist=False); ik_fix(off, tg)
    press(D['btn'], 40)
    btn_flash(40)
    hp = head(off, 30)
    foc = C.focus_empty('f11', hp)
    cam = cam_new(40, dof=foc, fstop=2.8)
    path_cam(cam, 1, F, lambda u: (1.55 - 0.2 * u, -1.25 + 0.05 * u, 1.3), lambda u: (0.38, -1.85, 1.05), shake=0.0015)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X14':     # complacency: the screener yawns
    off = officer(coll, clip='m_sit_chair_idle_yawn', f_len=F); chars.append(off)
    off.face(1, 'sleep', w=0.5, ramp=1)
    hp = head(off, 30)
    foc = C.focus_empty('f14', hp)
    cam = cam_new(45, dof=foc, fstop=2.4)
    path_cam(cam, 1, F, lambda u: (MON.x - 0.42, MON.y - 0.08 - 0.06 * u, 1.3), lambda u: hp + Vector((0, 0, -0.03)), shake=0.0012)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X15':     # the queue: hundreds of bags every hour
    roles = ['byst1', 'lady', 'employee', 'cust', 'lawyer', 'twoman', 'tman', 'recep', 'jeweller']
    rnd = random.Random(15)
    for k in range(9):
        row = k % 2; x = -3.0 - 1.0 * (k // 2) - 0.4 * row; y = -2.9 + (0.35 if row else -0.35)
        q = passenger(coll, roles[k], 'q%d' % k, (x, y), 90 + rnd.uniform(-20, 20), clip=rnd.choice(['m_idle_neutral_01', 'm_idle_look_around_01', 'm_idle_waiting_01', 'm_idle_neutral_02']), f_len=F, offset=rnd.randint(0, 60))
        chars.append(q)
        if k % 3 == 0:
            backpack('qbp%d' % k, coll, col=(rnd.random() * 0.4, 0.1, 0.3), loc=(x + 0.25, y - 0.3, 0.0), yaw=rnd.uniform(0, 90))
        elif k % 3 == 1:
            sc = suitcase('qsc%d' % k, coll, col=(rnd.random() * 0.6, 0.2, rnd.random() * 0.5), loc=(x + 0.3, y + 0.3, 0.32))
            sc.rotation_euler = (math.pi / 2, 0, math.radians(90))
    for k, xx in enumerate((-2.2, -1.5)):
        b = suitcase('belt%d' % k, coll, col=(0.05, 0.38, 0.42) if k else (0.55, 0.06, 0.08), loc=(xx, 0, BELT_Z))
        move(b, 1, F, (xx, 0, BELT_Z), (xx + 0.9, 0, BELT_Z), ease=False)
    cam = cam_new(28)
    path_cam(cam, 1, F, lambda u: (-8.8 + 2.0 * u, -5.2, 1.7), lambda u: (-4.6 + 1.8 * u, -2.6, 1.2), shake=0.002)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X17':     # bags racing through (time-lapse feel)
    off = officer(coll, f_len=F); chars.append(off)
    rnd = random.Random(17)
    cols = [(0.55, 0.06, 0.08), (0.05, 0.38, 0.42), (0.1, 0.1, 0.12), (0.7, 0.5, 0.08), (0.2, 0.25, 0.5), (0.45, 0.45, 0.47)]
    for k in range(12):
        f0 = 1 + k * 7 - 10
        if k % 3 == 2:
            o = backpack('rb%d' % k, coll, col=cols[k % len(cols)], loc=(-3.6, 0, BELT_Z))
        else:
            o = suitcase('rs%d' % k, coll, col=cols[k % len(cols)], loc=(-3.6, 0, BELT_Z), yaw=rnd.uniform(-8, 8))
        p0 = Vector((-3.6, rnd.uniform(-0.05, 0.05), BELT_Z)); p1 = Vector((3.1, p0.y, BELT_Z))
        for f in range(max(1, f0), F + 1, 1):
            u = (f - f0) / 45.0
            o.location = p0.lerp(p1, max(0, min(1, u))); o.keyframe_insert('location', frame=f)
        if f0 > 1:
            o.location = p0; o.keyframe_insert('location', frame=1)
    for side in (-1, 1):
        for k in range(10):
            curtain_flap(M['strips'], side, 4 + k * 7, dur=10, amp=25)
    cam = cam_new(20)
    path_cam(cam, 1, F, lambda u: (-2.5 + 1.0 * u, -2.6, 3.3 - 0.2 * u), lambda u: (-0.2 + 0.4 * u, 0.0, 0.9), shake=0.002)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X19':     # extreme close-up of the screener's eyes, screen glow
    off = officer(coll, f_len=F); chars.append(off)
    off.face(14, 'stern', w=0.9, ramp=10)
    eye = (off.bone_world('Bip01 REye', 30) + off.bone_world('Bip01 LEye', 30)) / 2 + Vector((0, 0.018, 0))
    foc = C.focus_empty('f19', eye)
    cam = cam_new(60, dof=foc, fstop=3.2)
    # 3/4 front from just past the monitor's right edge; slow creep in
    path_cam(cam, 1, F, lambda u: eye + Vector((0.21 - 0.03 * u, 0.24 - 0.04 * u, -0.015)), lambda u: eye + Vector((0.0, 0.0, -0.01)), shake=0.0006)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X20':     # alert again: leans in close to the screen
    off = officer(coll, f_len=F); chars.append(off)
    off.face(8, 'stern', w=1.0)
    rb.pose_add(off, 22, {'Spine1': (8, 0, 0), 'Spine2': (3, 0, 0), 'Head': (-12, 0, 0)}, ramp=14)
    cam = cam_new(30)
    path_cam(cam, 1, F, lambda u: (MON.x - 0.85 + 0.25 * u, MON.y - 0.55, 1.25), lambda u: (MON.x, -1.85, 1.15), shake=0.0015)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X21':     # a REAL gun: bag stopped, alarm
    off = officer(coll, f_len=F); chars.append(off)
    off.face(50, 'shock', w=0.8, ramp=4)
    rb.pose_add(off, 54, {'Spine1': (12, 0, 0), 'Head': (6, 0, 0)}, ramp=6)
    red_alarm(52, F, period=8)
    foc = C.focus_empty('f21', MON)
    cam = cam_new(30, dof=foc, fstop=3.2)
    path_cam(cam, 1, F, lambda u: (0.68 - 0.15 * smooth(u), -2.7 + 0.55 * smooth(u), 1.6 - 0.1 * u), lambda u: (MON.x, MON.y, MON.z - 0.02), shake=0.002)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'X22':     # all clear: passenger takes the bag, smiles
    off = officer(coll, f_len=F); chars.append(off)
    p = passenger(coll, 'byst2', 'pax', (2.62, -0.45), 180 + 10, clip='m_idle_neutral_01', f_len=F); chars.append(p)
    p.face(1, 'neutral', ramp=1); p.face(22, 'smile', w=1.2, ramp=10)
    b = suitcase('bag', coll, col=(0.55, 0.06, 0.08), loc=(1.4, 0, BELT_Z))
    move(b, 1, 30, (1.5, 0, BELT_Z), (2.35, 0, BELT_Z), ease=True)
    rb.pose_add(p, 30, {'Head': (-6, 0, 8)}, ramp=10)          # glances down at his bag, relieved
    hp = head(p, 30)
    foc = C.focus_empty('f22', hp)
    cam = cam_new(40, dof=foc, fstop=2.8)
    path_cam(cam, 1, F, lambda u: (3.05 - 0.15 * u, 0.95 - 0.12 * u, 1.5), lambda u: hp + Vector((-0.12, 0.05, -0.22)), shake=0.0015)
    fin(); render_shot(s, cam, SHOT, F, A)
