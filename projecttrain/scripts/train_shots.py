"""Last-coach X reel shots.  usage: python3 train_shots.py -- shot=T1 [probe] [pq=..] [spp=..] [res=..]"""
import sys
sys.path.insert(0, '/home/user/projecttrain/scripts')
from train_lib import *

A = parse_args(); A.setdefault('out', OUT)
SHOT = A.get('shot', 'T1')
from train_edl import NSRC
NF = dict(NSRC, TH=1)
F = NF[SHOT]
NIGHT = SHOT in ('T8', 'T8B')
s = setup_t(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 12)), frame_end=F, exp=float(A.get('exp', 0.12 if SHOT in ('T3', 'T3B', 'T4', 'T7', 'T9', 'T10') else 0.0)))
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.35
coll = bpy.context.scene.collection
M = mats(); chars = []; POST = []


def cam_new(lens=30, dof=None, fstop=2.8):
    c = C.camera('Cam', lens=lens, dof_obj=dof, fstop=fstop); c.data.clip_start = 0.02; c.data.clip_end = 900
    return c


def fin():
    for ch in chars:
        rb.finalize(ch)
        ad = ch.arm.animation_data; ika = bpy.data.actions.get(ch.arm.name + 'Action')
        if ad.action is None and ika is not None:
            ad.action = ika
            try:
                if ad.action_slot is None and len(ika.slots):
                    ad.action_slot = ika.slots[0]
            except Exception:
                pass
    for fn in POST:
        fn()


def smaster(xy, yaw, clip='m_idle_neutral_01', cap=True):
    """Station master: white uniform (generic), peaked cap."""
    register_role('narayan', 'narayan_sm')
    C.area('sm_key', (xy[0] + 1.6, xy[1] + 1.7, PLAT_Z + 2.7) if SHOT in ('T3', 'T3B') else (xy[0] - 2.2, xy[1] - 2.6, PLAT_Z + 3.0), 1.4, 70, color=(1.0, 0.95, 0.87), target=(xy[0], xy[1], PLAT_Z + 1.2))
    ch = rb.Char('narayan_sm', coll, name='smaster'); ch.place(1, xy, yaw_deg=yaw, z=PLAT_Z); ch.play(clip, 1, F + 10, blend=1); ch.blinks(1, F); chars.append(ch)
    import bmesh                                                # no holster / pistol on a station master: remove that geometry
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            continue
        bad = {i for i, m in enumerate(o.data.materials) if m and m.name.startswith('narayan_sm_') and any(k in m.name for k in ('equip', 'pistol'))}
        if bad:
            bm = bmesh.new(); bm.from_mesh(o.data); fs = [f for f in bm.faces if f.material_index in bad]
            print('HOLSTER', o.name, len(fs), 'of', len(bm.faces)); bmesh.ops.delete(bm, geom=fs, context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update()
    return ch


def pax(role, name, xy, yaw, clip='m_idle_neutral_01', offset=0):
    ch = person(coll, role, name, xy, yaw, clip=clip, f_len=F, z=PLAT_Z, offset=offset); ch.blinks(1, F, seed=len(chars)); chars.append(ch)
    return ch


def head(ch, f=20):
    return ch.bone_world('Bip01 Head', f)


def crowd(n, x0, x1, seed=4, y0=-4.0, y1=-7.5):
    rnd = random.Random(seed); roles = ['byst1', 'lady', 'cust', 'employee', 'jeweller', 'twoman', 'tman', 'cop2', 'sonu', 'lawyer']
    for k in range(n):
        pax(roles[k % len(roles)], 'p%d' % k, (rnd.uniform(x0, x1), rnd.uniform(y1, y0)), rnd.uniform(150, 210),
            clip=rnd.choice(['m_idle_neutral_01', 'm_idle_look_around_01', 'm_idle_waiting_01', 'm_idle_neutral_02']), offset=rnd.randint(0, 60))


def raise_flag(ch, fl, side, target, f_on, wave=0.10, hz=1.5):
    """IK the hand to a raised target that waves; flag stands up from the fist."""
    tg = bpy.data.objects.new('ftg', None); coll.objects.link(tg)
    for f in range(1, F + 1, 2):
        a = min(1, max(0, (f - f_on) / 8))
        tg.location = Vector(target) + Vector((wave * a * math.sin(2 * math.pi * hz * f / 30), 0, 0.03 * a * math.sin(4 * math.pi * hz * f / 30))); tg.keyframe_insert('location', frame=f)
    rb.ik_hand(ch, side, tg, f_on, F + 5, ramp=8)
    hd = ch.arm.pose.bones['Bip01 %s Hand' % side]
    fl.rotation_mode = 'QUATERNION'

    def run():
        for f in range(1, F + 1):
            s.frame_set(f); p = ch.arm.matrix_world @ ((hd.head + hd.tail) / 2)
            fl.location = p; tilt = 0.32 * math.sin(2 * math.pi * hz * f / 30 + 0.5)
            fl.rotation_quaternion = Euler((0.0, tilt + 0.12, fl.get('yaw', 0.0))).to_quaternion()
            fl.keyframe_insert('location', frame=f); fl.keyframe_insert('rotation_quaternion', frame=f)
    POST.append(run)


def green_glow(T, f0):
    for x in T['X']:
        pass


# ================================================================== shots
if SHOT in ('T1', 'TH'):        # HOOK: low between the rails, the huge X pulls away; dust and speed
    daylight(0.75, rot=100, sun=3.6, sun_rot=(58, 0, -62))
    track(coll, M, x0=-60, x1=260, stones=5200, near=(-7, 9)); fields(coll, trees=34, near_y=11, xr=(-10, 190)); ohe(coll, M, x0=-60, x1=260, first=-4, y=3.4)
    T = train(coll, M, n=6, tail_x=0.0)
    if SHOT == 'TH':
        cam = cam_new(26); static = (-4.3, -0.75, 0.55)
        cam.location = static; cam.rotation_euler = look_euler(Vector(static), Vector((0, 0.05, 2.15)), cam.rotation_euler.copy())
        fin(); render_shot(s, cam, SHOT, F, A)
    else:
        roll(T['root'], 1, F, 0.0, 8.5, ease=lambda u: 0.35 * u + 0.65 * u * u)
        cam = cam_new(25)
        path_cam(cam, 1, F, lambda u: (-3.6 + 6.6 * smooth(u) ** 1.2, -0.35 + 0.25 * u, 0.42 + 0.10 * u), lambda u: (0.5 + 8.5 * (0.35 * u + 0.65 * u * u), 0.0, 2.10), shake=0.006)
        fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T2':      # tight on the X paint, lamp and LV board: track across
    daylight(0.8, rot=100, sun=3.6, sun_rot=(58, 0, -62))
    track(coll, M, x0=-40, x1=80, stones=500); fields(coll, trees=8, grass=False)
    T = train(coll, M, n=2, tail_x=0.0)
    roll(T['root'], 1, F, 0.0, 0.0)
    cam = cam_new(29)
    path_cam(cam, 1, F, lambda u: (-2.9 + 0.75 * smooth(u), 1.35 - 1.1 * smooth(u), 2.0 + 0.2 * u), lambda u: (0, 0.45 - 0.45 * smooth(u), 2.25), shake=0.004)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T2B':     # macro: tail lamp -> LV board
    daylight(0.8, rot=100, sun=3.6, sun_rot=(58, 0, -62))
    track(coll, M, x0=-40, x1=80, stones=500); fields(coll, trees=8, grass=False)
    T = train(coll, M, n=2, tail_x=0.0); la, lv = T['lamp_loc'], T['lv_loc']; print('LOCS', la, lv)
    roll(T['root'], 1, F, 0.0, 0.0)
    cam = cam_new(35)
    path_cam(cam, 1, F, lambda u: (-1.55 + 0.35 * smooth(u), la.y + 0.15 + (lv.y - la.y) * smooth(u), 1.42 + 0.14 * smooth(u)), lambda u: Vector((0, la.y, la.z)).lerp(Vector((0, lv.y + 0.05, lv.z)), smooth(min(1, u * 1.25))), shake=0.003)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T3B':     # station master's eyes follow the coaches
    daylight(1.0, rot=100, sun=3.6, sun_rot=(56, 0, -48))
    track(coll, M, x0=-80, x1=120); station(coll, M, canopy=(-34, 60), sign_x=-4.6); ohe(coll, M, first=-65)
    T = train(coll, M, n=6, tail_x=-70.0, detail_tail=False)
    roll(T['root'], 1, F, 12.0, 38.0)
    sm = smaster((0.0, PLAT_Y - 1.5), 180); sm.face(1, 'stern', w=0.6, ramp=1)
    rb.pose_add(sm, 1, {'Head': (0, 0, -16)}, ramp=1); rb.pose_add(sm, 16, {'Head': (0, 0, 34)}, ramp=34)
    crowd(5, -17, -5, seed=6, y0=-5.2, y1=-8.0)
    hp = head(sm, 20); foc = C.focus_empty('f3b', hp); cam = cam_new(52, dof=foc, fstop=2.8)
    C.area('fill3b', hp + Vector((0.9, 1.1, 0.35)), 0.8, 16, color=(1.0, 0.95, 0.88), target=hp)
    path_cam(cam, 1, F, lambda u: hp + Vector((0.42 - 0.14 * smooth(u), 0.92 - 0.16 * smooth(u), 0.02)), lambda u: hp + Vector((0.0, 0, 0.02)), shake=0.004)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T3':      # station: train thunders past the station master holding a green flag
    daylight(1.0, rot=100, sun=3.6, sun_rot=(56, 0, -48))
    track(coll, M, x0=-80, x1=120); station(coll, M, canopy=(-34, 60), sign_x=-4.6); fields(coll, trees=22, near_y=9, both=False, grass=False, ground=True, xr=(-60, 60)); ohe(coll, M, first=-65)
    T = train(coll, M, n=6, tail_x=-70.0, detail_tail=False)
    roll(T['root'], 1, F, -8.0, 11.0)
    sm = smaster((0.0, PLAT_Y - 1.5), 180); sm.face(1, 'stern', w=0.5, ramp=1)
    fl = flag('gflag', coll, (0.02, 0.60, 0.11)); fl['yaw'] = 0.0
    raise_flag(sm, fl, 'R', (0.50, PLAT_Y - 1.10, PLAT_Z + 1.62), 1)
    crowd(6, -17, -5, seed=6, y0=-5.2, y1=-8.0)
    cam = cam_new(37)
    path_cam(cam, 1, F, lambda u: (2.55 - 0.35 * u, PLAT_Y - 0.42 - 0.05 * u, PLAT_Z + 1.42), lambda u: (0.0, PLAT_Y - 1.20, PLAT_Z + 1.50), shake=0.006)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT in ('T4', 'T7'):      # over the shoulder: the last coach goes by.  T4 with the X, T7 WITHOUT it
    daylight(1.0, rot=100, sun=3.6, sun_rot=(56, 0, -48))
    track(coll, M, x0=-80, x1=160); station(coll, M, canopy=(-34, 60), sign_x=None, benches=False); fields(coll, trees=22, near_y=9, both=False, grass=False); ohe(coll, M, first=-20)
    show = SHOT == 'T4'
    T = train(coll, M, n=3, tail_x=0.0, show_x=show)
    if not show:
        for o in T['lv'] + [T['lamp']]:
            o.hide_render = True
    if show:
        roll(T['root'], 1, F, -2.2, 9.0, ease=lambda u: 1 - (1 - u) ** 1.35)
    else:
        roll(T['root'], 1, F, -13.0, 9.0, ease=lambda u: 1 - (1 - u) ** 1.35)
    sm = smaster((0.0, PLAT_Y - 1.75), 90 + 40)
    cam = cam_new(27)
    path_cam(cam, 1, F, lambda u: (-2.5 + 0.35 * u, PLAT_Y - 1.95 + 0.15 * u, PLAT_Z + 1.70), lambda u: (3.2 + 2.2 * smooth(u), -0.25, PLAT_Z + 1.35), shake=0.004)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T5':      # coupling snaps: macro between two coaches
    daylight(0.9, rot=100, sun=3.6, sun_rot=(52, 0, 25))
    track(coll, M, x0=-60, x1=80, stones=2200, near=(-5, 5)); fields(coll, trees=16, near_y=10)
    A1 = train(coll, M, n=2, tail_x=GAP / 2 + 0.0, detail_tail=False, name='front'); B1 = train(coll, M, n=2, tail_x=-GAP / 2 - CL - PITCH, detail_tail=False, name='rear')
    add_buffers(A1['root'], GAP / 2, -1, coll, M, hook=False); add_buffers(B1['root'], -GAP / 2, 1, coll, M, hook=False)
    for o in coupling(coll, M, GAP / 2, -1, hang=False):
        o.parent = A1['root']
    for o in coupling(coll, M, -GAP / 2, 1, hang=False):
        o.parent = B1['root']
    # chain links between hooks: burst at frame 26
    SN = 32; links = []
    for k in range(5):
        l = torus('cl%d' % k, 0.085, 0.022, (-0.20 + k * 0.10, 0, 1.0 - 0.03 * (2 - abs(k - 2))), M['steel'], coll, rot=(math.pi / 2 * (k % 2), 0, 0), sc=(1.25, 0.8, 1)); links.append(l)
    rnd = random.Random(5)
    for k, l in enumerate(links):
        p0 = l.location.copy(); r0 = Vector(l.rotation_euler); v = Vector((rnd.uniform(-1.6, 1.6), rnd.uniform(-1.4, -0.3), rnd.uniform(0.6, 2.4))); w = Vector([rnd.uniform(-14, 14) for _ in range(3)])
        for f in range(1, F + 1):
            t = max(0, (f - SN) / 30); z = p0.z + v.z * t - 4.9 * t * t
            jit = 0.004 * math.sin(f * 2.1 + k) if f < SN else 0
            l.location = (p0.x + v.x * t, p0.y + v.y * t, max(-0.18, z) + jit); l.rotation_euler = r0 + w * t * (1 if z > -0.18 else 0.4)
            l.keyframe_insert('location', frame=f); l.keyframe_insert('rotation_euler', frame=f)
    roll(A1['root'], 1, F, 0, 1.7, ease=lambda u: max(0, (u * (F - 1) - (SN - 1)) / (F - SN)) ** 1.6)
    roll(B1['root'], 1, F, 0, -0.35, ease=lambda u: max(0, (u * (F - 1) - (SN - 1)) / (F - SN)))
    try:
        spark_burst(coll, (0, -0.05, 1.0), (0, -1, 0.4), SN, n=70, speed=0.09)
    except Exception as e:
        print('SPARK', e)
    C.area('fill5', (0.0, -1.9, 0.1), 1.2, 45, color=(1.0, 0.95, 0.88), target=(0, 0, 1.0))
    C.area('fill5b', (0.0, -0.9, 0.0), 0.7, 14, color=(1.0, 0.93, 0.84), target=(0, 0, 1.0))
    cam = cam_new(25)
    path_cam(cam, 1, F, lambda u: (-0.06 + 0.12 * u, -0.86 - 0.10 * smooth(u), 0.50), lambda u: (0.02 * u, 0, 1.03), shake=0.005)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T6':      # aerial: front half runs away, the rear coaches are left behind
    daylight(0.85, rot=100, sun=3.6, sun_rot=(50, 0, 30))
    track(coll, M, x0=-140, x1=260); fields(coll, trees=60, near_y=17, xr=(-110, 200)); ohe(coll, M, x0=-140, x1=260, first=-130)
    A1 = train(coll, M, n=3, tail_x=GAP / 2, detail_tail=False, name='front', with_loco=True, buffers_rear=True)
    B1 = train(coll, M, n=2, tail_x=-GAP / 2 - CL - PITCH, name='rear')
    add_buffers(B1['root'], -GAP / 2, 1, coll, M)
    roll(A1['root'], 1, F, 0.6, 27, ease=lambda u: u ** 1.15)
    roll(B1['root'], 1, F, 0, 4.0, ease=lambda u: 1 - (1 - u) ** 2)
    cam = cam_new(24)
    path_cam(cam, 1, F, lambda u: (-9.5 + 6 * u, -13.5 + 1.0 * u, 8.6 + 1.6 * u), lambda u: (2.2 + 5.5 * u, 0, 1.6), shake=0.01)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T8':      # night: only the red tail lamp, leaving into the dark (blinks)
    night(0.17)
    track(coll, M, x0=-60, x1=260, stones=3600, near=(-6, 8)); fields(coll, trees=30, near_y=10, xr=(-5, 160)); ohe(coll, M, x0=-60, x1=260, first=30)
    T = train(coll, M, n=5, tail_x=0.0)
    roll(T['root'], 1, F, 0.0, 4.0, ease=lambda u: 0.3 * u + 0.7 * u * u)
    st = T['lamp_m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    pl = C.point('tl_l', T['lamp_loc'] + Vector((-0.10, 0, 0)), 0, color=(1.0, 0.03, 0.02), radius=0.07); pl.parent = T['root']
    for f in range(1, F + 1):
        on = 0.5 - 0.5 * math.cos(2 * math.pi * f / 30.0); on = 0.10 + 0.90 * smooth(on * 1.4 - 0.2)
        st.default_value = 13 * on; st.keyframe_insert('default_value', frame=f); pl.data.energy = 110 * on; pl.data.keyframe_insert('energy', frame=f)
    C.area('moon', (-14, -10, 14), 6, 520, color=(0.55, 0.68, 1.0), target=(3, 0, 1.5))
    cam = cam_new(27)
    path_cam(cam, 1, F, lambda u: (-3.7 + 1.6 * u, -0.55, 0.62 + 0.06 * u), lambda u: (0.3 + 4 * (0.3 * u + 0.7 * u * u), 0, 1.80), shake=0.004)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T8B':     # night macro on the red lamp, then it slips away into the dark
    night(0.17)
    track(coll, M, x0=-60, x1=260, stones=3600, near=(-6, 8)); fields(coll, trees=30, near_y=10, xr=(-5, 160)); ohe(coll, M, x0=-60, x1=260, first=30)
    T = train(coll, M, n=5, tail_x=0.0); la = T['lamp_loc']
    go = lambda u: 8.5 * max(0, (u - 0.18) / 0.82) ** 1.9
    roll(T['root'], 1, F, 0.0, 1.0, ease=go)
    st = T['lamp_m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    pl = C.point('tl_l', la + Vector((-0.10, 0, 0)), 0, color=(1.0, 0.03, 0.02), radius=0.07); pl.parent = T['root']
    for f in range(1, F + 1):
        on = 0.5 - 0.5 * math.cos(2 * math.pi * f / 30.0); on = 0.12 + 0.88 * smooth(on * 1.4 - 0.2)
        st.default_value = (3.5 + 9 * smooth(f / F)) * on; st.keyframe_insert('default_value', frame=f); pl.data.energy = 95 * on; pl.data.keyframe_insert('energy', frame=f)
    C.area('moon', (-14, -10, 14), 6, 520, color=(0.55, 0.68, 1.0), target=(3, 0, 1.5))
    cam = cam_new(30)
    path_cam(cam, 1, F, lambda u: (-1.35 - 0.75 * smooth(u) + 0.35 * go(u), -0.32, 1.02 - 0.12 * u), lambda u: (go(u), la.y, la.z + 0.12 + 0.35 * smooth(u)), shake=0.004)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T9':      # station master's shock, red flag up
    daylight(1.0, rot=100, sun=3.6, sun_rot=(56, 0, -48))
    track(coll, M, x0=-60, x1=80); station(coll, M, canopy=(-34, 60), sign_x=5.0, benches=False); ohe(coll, M, first=-65)
    sm = smaster((0.0, PLAT_Y - 1.5), 180 + 25, clip='m_idle_nervous_01'); sm.face(1, 'neutral', ramp=1); sm.face(10, 'shock', w=1.0, ramp=5)
    fl = flag('rflag', coll, (0.80, 0.015, 0.012)); fl['yaw'] = 0.15
    raise_flag(sm, fl, 'R', (0.33, PLAT_Y - 1.32, PLAT_Z + 1.93), 26, wave=0.16, hz=2.0)
    crowd(4, 3, 14, seed=9, y0=-5.0, y1=-8.0)
    hp = head(sm, 20)
    C.area('fill9', (hp.x - 1.4, hp.y + 1.9, hp.z + 0.5), 1.2, 55, color=(1.0, 0.95, 0.88), target=hp)
    foc = C.focus_empty('f9', hp); cam = cam_new(48, dof=foc, fstop=2.8)
    path_cam(cam, 1, F, lambda u: hp + Vector((-0.45 - 0.10 * smooth(u), 1.15 + 0.75 * smooth(u), 0.02)), lambda u: hp + Vector((0.02 + 0.13 * smooth(u), 0, -0.02 + 0.10 * smooth(u))), shake=0.005)
    fin(); render_shot(s, cam, SHOT, F, A)

elif SHOT == 'T10':     # a boy on the platform leans to look at the leaving train; X shrinking -> loops into T1
    daylight(1.0, rot=100, sun=3.6, sun_rot=(56, 0, -48))
    track(coll, M, x0=-80, x1=260); station(coll, M, canopy=(-34, 60), sign_x=None); fields(coll, trees=26, near_y=9, both=False, xr=(20, 200), grass=False); ohe(coll, M, x1=260, first=20)
    T = train(coll, M, n=5, tail_x=0.0)
    roll(T['root'], 1, F, 2.6, 11.0, ease=lambda u: 0.55 * u + 0.45 * u * u)
    p = pax('byst2', 'boy', (0.0, PLAT_Y - 1.62), 90 - 22); p.face(1, 'smile', w=0.8, ramp=1); rb.pose_add(p, 14, {'Head': (2, 0, 12)}, ramp=10)
    crowd(5, 6, 26, seed=12, y0=-4.6, y1=-7.5)
    hp = head(p, 20)
    cam = cam_new(29)
    path_cam(cam, 1, F, lambda u: (-2.0 + 0.75 * smooth(u), hp.y - 0.10 + 0.55 * smooth(u), hp.z + 0.06), lambda u: (5.0 + 6 * u, -0.35 + 0.15 * u, 2.05), shake=0.004)
    fin(); render_shot(s, cam, SHOT, F, A)
