"""GALAT PEDAL reel shots.  usage: PYTHONHASHSEED=0 python3 pedal_shots.py -- shot=P1 [probe] [pq=..] [spp=..]"""
import sys
sys.path.insert(0, '/home/user/projectpedal/scripts')
from pedal_sets import *
from pedal_edl import NSRC, W, ST, FPS
A = parse_args(); A.setdefault('out', OUT); SHOT = A.get('shot', 'P1'); F = dict(NSRC, TH=1)[SHOT]
EXP = dict(P3=0.12, P10=0.05, P15=0.12, P23=0.12, P4=0.12, P16=-0.05, P20=-0.05, P8=0.0, P12=0.0, P14=0.05).get(SHOT, 0.25)
s = setup_ch(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 12)), frame_end=F, exp=float(A.get('exp', EXP)))
s.render.motion_blur_shutter = 0.45; coll = s.collection; chars = []; POST = []; rnd = random.Random(7); LED = set(); BREATH = dict(P10=0.6, P3=1.6, P17=1.6).get(SHOT, 1.2)
at = lambda src: max(1, round((W(src) - ST[SHOT]) * FPS) + 1)              # source second of the voice -> frame of this shot


def cam_new(lens=35, foc=None, fstop=4.0):
    c = C.camera('Cam', lens=lens, dof_obj=foc, fstop=fstop); c.data.clip_start = 0.008; c.data.clip_end = 900; return c


def zcam(cam, P_, T_, shake=0.002, hits=(), roll=lambda u: 0.0, lens=None, seed=3, dx=0.0, tx=None):
    """never-still camera: path + hand-held drift + decaying impact kicks.  hits: (frame, metres)"""
    N = [hu.noise(seed + i, 0.9) for i in range(6)]
    for f in range(0, F + 2):
        u = max(0, min(1, (f - 1) / max(1, F - 1))); p, t = Vector(P_(u)) + Vector((dx, 0, 0)), Vector(T_(u)) + Vector((dx if tx is None else tx, 0, 0)); d = (t - p).length; k = shake; p += Vector((N[0](f), N[1](f), N[2](f))) * k; t += Vector((N[3](f), N[4](f), N[5](f))) * k * 1.2
        for hf, a in hits:
            if f >= hf:
                g = f - hf; e = a * math.exp(-g / 3.2); t += Vector((0.35 * math.sin(g * 2.3), 0.5 * math.sin(g * 2.9 + 1), math.cos(g * 2.5))) * e; p += Vector((0, 0, math.cos(g * 2.5))) * e * 0.5
        q = (t - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll(u))); cam.rotation_mode = 'QUATERNION'
        if f > 0 and cam.rotation_quaternion.dot(q) < 0:
            q.negate()
        cam.location = p; cam.rotation_quaternion = q; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        if lens:
            cam.data.lens = lens(u); cam.data.keyframe_insert('lens', frame=f)
    lin(cam)


from mathutils import Quaternion, Matrix
V3 = lambda ks: (lambda g: (lambda u: g(u)))(track_keys(ks))


def go(cam):
    for i, ch in enumerate(chars):
        hu.alive(ch, F, seed=i + 3, breath=BREATH); hu.darts(ch, F, seed=i + 5) if ch.name not in LED else None; rb.finalize(ch); ad = ch.arm.animation_data; ika = bpy.data.actions.get(ch.arm.name + 'Action')
        if ad.action is None and ika is not None:
            ad.action = ika
            try:
                if ad.action_slot is None and len(ika.slots):
                    ad.action_slot = ika.slots[0]
            except Exception:
                pass
    [fn() for fn in POST]
    if 'one' in A: s.render.motion_blur_position = 'START'      # clean first frame: the shutter opens on the pose instead of before it
    render_shot(s, cam, SHOT, 1 if 'one' in A else F, A)


def day(st=0.9, sun=3.6, rot=(48, 0, -35)):
    kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky', strength=st, rot=100); l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = 0.02; l.color = (1.0, 0.93, 0.82); o = bpy.data.objects.new('sun', l); coll.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]


# ------------------------------------------------ the driver in the seat
HX_, HZ_, LB = -0.24, -0.435, 16
_pa = rb.pose_add
def _pa2(ch, f, rots, **k):
    r = dict(rots)
    if ch.name == 'hero' and 'Head' in r:
        r['Head'] = (r['Head'][0] + 9, r['Head'][1], r['Head'][2])
    _pa(ch, f, r, **k)
rb.pose_add = _pa2


_act = hu.act
def _act2(ch, f, ramp=5, **k):
    if ch.name in ('hero', 'uncle'):               # bigger, cartoon-size reactions
        k = {a: v * (2.3 if a.startswith('EyeWide') else 1.9 if a.startswith('BrowOuterUp') else 1.6 if a in ('BrowInnerUp', 'MouthSmile') else 1.0) for a, v in k.items()}
    _act(ch, f, ramp=ramp, **k)
hu.act = _act2


def big_face(ch):
    for kb in ch.face_mesh.data.shape_keys.key_blocks:
        if any(q in kb.name for q in ('EyeWide', 'BrowOuterUp', 'BrowInnerUp', 'MouthSmile')):
            kb.slider_max = 3.0


def no_legs(ch, sides='R'):
    """hide the body mesh below the knee (the hero sneaker and jeans replace it)"""
    for m in ch.meshes:
        ix = {g.index for g in m.vertex_groups if any(g.name.startswith('Bip01 %s %s' % (q, b)) for q in sides for b in ('Calf', 'Foot', 'Toe'))}; vg = m.vertex_groups.new(name='nolegs'); vg.add([v.index for v in m.data.vertices if sum(g.weight for g in v.groups if g.group in ix) > 0.5], 1.0, 'REPLACE'); md = m.modifiers.new('nl', 'MASK'); md.vertex_group = 'nolegs'; md.invert_vertex_group = True
def both_legs(h, right):
    """matching trousers (shin, knee, thigh) and sneakers on both sides, joined at the hero's own knees and hips"""
    no_legs(h, 'LR'); left = lambda f: ((0.46, 0.30, 0.125), 14, 3, 0)

    def build():
        bpy.context.scene.frame_set(1); bpy.context.view_layer.update(); M = h.arm.matrix_world
        for sd, side, pose in (('R', -1, right), ('L', 1, left)):
            hip = M @ h.arm.pose.bones['Bip01 %s Thigh' % sd].head; kn = M @ h.arm.pose.bones['Bip01 %s Calf' % sd].head; print('LEGPOS', sd, [round(v, 3) for v in hip], [round(v, 3) for v in kn], flush=True)
            kn = kn + Vector((0, 0, -0.012)); q = shoe(coll, 'shoe' + sd, side)
            for f in range(0, F + 2):
                a, p_, y, r = pose(f); q.location = a; q.rotation_euler = Euler((math.radians(r), -math.radians(p_), math.radians(y)), 'XYZ'); q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_euler', frame=f)
            jeans(coll, lambda f, pose=pose: Vector(pose(f)[0]) + Vector((-0.004, 0, 0.012)), lambda f, kn=kn: kn, name='shin' + sd, F=F, r1=0.080); dr = (hip - kn).normalized()
            jeans(coll, lambda f, kn=kn, dr=dr: kn + dr * 0.03, lambda f, hip=hip: hip, name='thigh' + sd, F=F, r0=0.081, r1=0.100, seed=5)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.0835, location=kn); b = bpy.context.object; b.name = 'knee' + sd; b.data.materials.append(bpy.data.materials['denim']); [setattr(pl, 'use_smooth', True) for pl in b.data.polygons]
    POST.append(build)


def driver(turn=lambda f: 0.0, foot=None, hands=True, hair=True, lean=lambda f: 0.0, ghosted=False):
    ch = person(coll, 'pedhero', 'hero', (HX_, 0.0), 90, clip='m_sit_chair_idle_neutral_01', f_len=F, z=HZ_); ch.blinks(1, F, seed=4); chars.append(ch); LED.add('hero'); big_face(ch)
    R_ = Matrix.Translation((HX_, 0, 0.42)) @ Matrix.Rotation(math.radians(-LB), 4, 'Y') @ Matrix.Translation((-HX_, 0, -0.42)); bpy.context.view_layer.update(); ch.arm.matrix_world = R_ @ ch.arm.matrix_world; rb.pose_add(ch, 1, {'Head': (0, 0, 0)}, ramp=1)
    if not ghosted:
        hu.upgrade(ch, hair=hair, sub=1, scalp=True, stubble=0.0, col=(0.012, 0.009, 0.008))
    r, e = steering(coll, F, turn) if hands is not None else (None, None); bpy.context.view_layer.update()
    if hands:
        for sd, sg in (('L', 1), ('R', -1)):
            curl(ch, sd, 1.05); fd = Vector((0.72, -0.18 * sg, 0.66)).normalized(); pn = Vector((0.62, -0.30 * sg, -0.72)); pn = (pn - fd * pn.dot(fd)).normalized()
            arm_solve(coll, ch, sd, (lambda f, sg=sg, fd=fd, pn=pn: Vector(rim_pt(r, e, sg * 52 + turn(f))) - fd * 0.090 - pn * 0.026), fd, pn, F, POST, elbow=(-0.15, 0.55 * sg, -1.0))
    if foot is not False:
        ft = foot or (lambda f: (0.43, YA, 0.105)); leg_solve(coll, ch, 'R', ft, lambda f: (0.80, -0.06, 0.45), F, POST, hint=(0.7, -0.10, 1.0)); leg_solve(coll, ch, 'L', lambda f: (0.46, 0.30, 0.12), lambda f: (0.80, 0.05, 0.45), F, POST, hint=(0.7, 0.18, 1.0))
    return ch


HEAD = Vector((-0.17, 0.0, 1.13))                       # refined after the first probe
def face_light(k=1.0, h=None):
    h = h or HEAD; C.area('fk', h + Vector((0.75, -0.75, 0.35)), 0.55, 18 * k, color=(1, 0.95, 0.88), target=h); C.area('ff', h + Vector((0.8, 0.7, -0.1)), 0.7, 5 * k, color=(0.80, 0.90, 1.0), target=h); C.area('fr', h + Vector((-0.45, 0.55, 0.35)), 0.3, 12 * k, color=(0.60, 0.82, 1.0), target=h); C.area('fm', (0.16, -0.06, 1.13), 0.16, 1.4 * k, color=(1, 0.93, 0.85), target=h + Vector((0, 0, 0.02)))


def scenery(v=16.0):
    """town sliding past outside the windows"""
    day(1.0, 3.4); e = grab_new(lambda: street(coll, x0=-40, x1=120, lamps=False, detail=False)); e.location.z = -0.42; e.location.y = 1.6
    for f in (0, F + 1):
        e.location.x = -v * f / 30; e.keyframe_insert('location', index=0, frame=f)
    lin(e); return e


def studio():
    """clean sky-blue backdrop for the cutaway parts"""
    C.color_world((0.20, 0.50, 0.72), 1.15); C.area('st1', (0.1, -1.3, 1.1), 1.0, 26, target=(0.05, 0, 0.03)); C.area('st2', (1.0, 0.1, 0.9), 0.6, 9, target=(0.10, 0, 0.05))


def pb(f, f0, d=2.2, os=0.10):
    """0 -> 1 press with a hard stop, squash and settle"""
    if f <= f0:
        return 0.0
    if f <= f0 + d:
        return ((f - f0) / d) ** 1.4
    g = f - f0 - d; return 1.0 + os * math.exp(-g / 2.5) * math.sin(g * 1.5) * -0.6


# hero-foot scenes share one start pose so the reel loops
HOVER = ((0.375, YA + 0.01, 0.215), 40, -4, 2)
def foot_set(press_a=lambda f: 0.0, press_b=lambda f: 0.0, glow_a=lambda f: 0.0, glow_b=lambda f: 0.0):
    day(0.7, 2.0); footwell(coll); foot_light(); C.box('fw_back', (0.05, 1.6, 1.8), (-1.18, 0.05, 0.7), C.mat('fw_plast2', (0.60, 0.55, 0.48), rough=0.6), coll); C.box('fw_top', (0.9, 1.0, 0.04), (-0.75, 0.05, 1.25), C.mat('fw_plast2', (0.60, 0.55, 0.48), rough=0.6), coll); SHOT in ('P1', 'P11', 'P18', 'P24', 'TH') and C.area('cf', (0.42, -0.31, 0.40), 0.12, 3.2, color=(1, 0.95, 0.88), target=(0.50, -0.05, 0.13)); return pedals(coll, F, press_b, press_a, glow_b, glow_a)


def mix(p, q, u):
    return tuple(lerp(a, b, u) for a, b in zip(p[0], q[0])), lerp(p[1], q[1], u), lerp(p[2], q[2], u), lerp(p[3], q[3], u)


def on(fc, nm, f, off=0.0, dp=0.0, dy=0.0, yaw=-4, roll=0):
    a, p = ball_on(fc[nm], f, off, dy, dp); return tuple(a), p, yaw, roll


if SHOT in ('P1', 'TH'):       # HOOK: the foot slams down
    H0 = 5; pr = lambda f: pb(f, H0, 2.0); fc = foot_set(pr, glow_a=lambda f: 0.0)
    pose = lambda f: mix(HOVER, on(fc, 'acc', H0), min(1, max(0, (f + 1) / (H0 + 1))) ** 2) if f <= H0 else on(fc, 'acc', f)
    right_foot(coll, F, pose); cam = cam_new(24); zcam(cam, lambda u: (0.63 - 0.05 * sm(u), -0.315, 0.115 - 0.03 * sm(u)), lambda u: (0.515 + 0.075 * sm(u * 2.2), 0.0, 0.150 - 0.02 * sm(u * 2)), 0.002, [(H0 + 2, 0.030)], roll=lambda u: -5 + 5 * sm(u)); go(cam)

elif SHOT == 'P2':     # the car leaps forward and roars past the lens
    day(1.0, 3.8, (50, 0, 25)); street(coll, x0=-50, x1=110); D = car(coll); v0, a = 2.0, 17.0; X = lambda f: -5.6 + v0 * f / 30 + 0.5 * a * max(0, f) ** 2 / 900; drive(D, F, X, lambda f: 1.9, pitch=lambda f: 4.2 * sm(f / 5) - 0.8 * math.sin(f * 0.9) * math.exp(-f / 9), slip=lambda f: 1.9 if f < 16 else 1.1)
    cam = cam_new(26); 
    for sy in (-1, 1):
        for q in range(3):
            jet(coll, cam, (X(q * 5) - 1.45, 1.9 + sy * 0.8, 0.12), (-1.0, sy * 0.25, 0.35), q * 5 - 4, q * 5 + 8, F, n=16, v=3.0, spread=0.35, s0=0.35, s1=2.0, life=24, alpha=0.42, seed=10 + q * 2 + sy, decay=False)
    pm_ = bpy.data.materials.get('puff'); [setattr(n.inputs[0], 'default_value', (0.80, 0.80, 0.82, 1)) or setattr(n.inputs[1], 'default_value', 0.9) for n in pm_.node_tree.nodes if n.type == 'EMISSION']
    zcam(cam, lambda u: (-0.6 + 3.2 * sm(u), 0.35 - 0.75 * sm(u * 2), 0.85 + 0.35 * u), lambda u: (X(1 + u * (F - 1)) + 0.9 * (1 - u), 1.75, 1.15), 0.02, [(17, 0.10)], roll=lambda u: 5 * math.sin(u * 3.1)); go(cam)

elif SHOT == 'P3':     # "Brake fail?"  shock
    scenery(18); cabin(coll); h = driver(turn=lambda f: 5 * math.sin(f * 0.5)); face_light()
    h.face(1, 'neutral', ramp=1); hu.act(h, 4, ramp=3, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=0.6, MouthStretch=0.45, MouthLowerDown=0.5); hu.act(h, 14, ramp=4, JawOpen=0.22, BrowInnerUp=1.0, BrowOuterUp=0.55, EyeWide=0.85, MouthFrown=0.6); hu.look(h, 1, 0, 0, 1); hu.look(h, 9, 0.1, -0.2); hu.look(h, 13, -0.1, -0.85)
    rb.pose_add(h, 1, {'Head': (0, 0, 0)}, ramp=1); rb.pose_add(h, 5, {'Head': (-9, 0, 0), 'Spine2': (-3, 0, 0)}, ramp=3); rb.pose_add(h, 15, {'Head': (17, 0, 4), 'Neck': (6, 0, 0)}, ramp=6)
    cam = cam_new(32); zcam(cam, lambda u: (0.52 - 0.30 * sm(u), -0.16 + 0.06 * u, 1.10), lambda u: (-0.36, 0.0, 1.13 - 0.02 * u), 0.003, [(4, 0.02)], roll=lambda u: 4 - 6 * u, dx=0.02, tx=0.20); go(cam)

elif SHOT == 'P4':     # "Nahi!"  the camera drops from his face to his feet
    scenery(18); cabin(coll, near=True); h = driver(); face_light(); foot_light(0.6); fc = pedals(coll, F, press_a=lambda f: 1.0); both_legs(h, lambda f: on(fc, 'acc', f)); footwell(coll, dash=False, left_wall=False, right_wall=False)
    h.face(1, 'worried', w=1.0, ramp=1); hu.act(h, 2, ramp=1, BrowInnerUp=1.0, EyeWide=0.8, JawOpen=0.2); hu.look(h, 1, 0, -0.8, 1); rb.pose_add(h, 1, {'Head': (17, 0, 4)}, ramp=1)
    k = track_keys({0.0: (0.36, -0.14, 1.12), 0.30: (0.33, -0.17, 1.04), 0.62: (0.22, -0.26, 0.74), 1.0: (0.16, 0.10, 0.60)}); t = track_keys({0.0: (-0.16, 0, 1.12), 0.30: (-0.10, 0, 1.03), 0.62: (0.32, 0.0, 0.45), 1.0: (0.60, 0.02, 0.08)}); cam = cam_new(26); zcam(cam, k, t, 0.002, roll=lambda u: 10 * math.sin(3.14 * u)); go(cam)

elif SHOT == 'P5':     # "Pair hi GALAT pedal par tha!"
    g = at(5.55); fc = foot_set(lambda f: 1.0 + 0.04 * math.sin(f * 0.8), glow_b=lambda f: 0.0 if f < g + 10 else 1.4 * abs(math.sin((f - g - 10) * 0.21)), glow_a=lambda f: 2.2 * sm((f - g) / 4) * (0.75 + 0.25 * math.sin(f * 0.5)))
    right_foot(coll, F, lambda f: on(fc, 'acc', f)); L_ = C.point('gl', (0.60, YA, 0.055), 0.0, color=(0.08, 1.0, 0.25), radius=0.04)
    for f in range(0, F + 2):
        L_.data.energy = 1.2 * sm((f - g) / 4) * (0.75 + 0.25 * math.sin(f * 0.5)); L_.data.keyframe_insert('energy', frame=f)
    k = track_keys({0.0: (0.13, 0.18, 0.60), 0.22: (0.20, 0.24, 0.43), 1.0: (0.36, 0.265, 0.275)}); t = track_keys({0.0: (0.60, 0.02, 0.05), 0.22: (0.62, 0.02, 0.14), 1.0: (0.635, 0.018, 0.150)}); cam = cam_new(27); zcam(cam, k, t, 0.002, [(g, 0.010)], roll=lambda u: 6 * (1 - sm(u * 3))); go(cam)

elif SHOT == 'P6':     # "Hadbadi mein pair brake ki jagah..."  hurried foot goes for the brake, wavers
    g = at(7.80); fc = foot_set(glow_b=lambda f: 1.7 * sm((f - g) / 5) * (0.7 + 0.3 * math.sin(f * 0.45)))
    REST = ((0.33, 0.02, 0.108), 6, -3, 0); b0 = on(fc, 'brk', 0, off=0.045, dp=-4, yaw=0); UP = ((0.36, 0.03, 0.20), 34, 0, 0); mid = ((0.400, 0.035, 0.188), 44, -5, -5); jit = hu.noise(5, 3.0)
    ks = [(1, REST), (9, UP), (23, b0), (36, (b0[0], b0[1] + 5, 2, 3)), (47, mid), (F + 1, ((0.415, -0.012, 0.185), 46, -7, -6))]
    def pose(f):
        for (a, p), (b, q) in zip(ks, ks[1:]):
            if f <= b:
                r = mix(p, q, sm((f - a) / (b - a))); j = 0.0035 * jit(f) * sm(f / 8); return (r[0][0], r[0][1] + j, r[0][2] + j * 0.6), r[1] + 160 * j, r[2], r[3] + 200 * j
        return ks[-1][1]
    right_foot(coll, F, pose); cam = cam_new(25); zcam(cam, lambda u: (0.225 + 0.10 * sm(u), 0.30 - 0.10 * sm(u), 0.60 - 0.09 * sm(u)), lambda u: (0.53 + 0.05 * u, 0.035 - 0.03 * u, 0.115), 0.003, roll=lambda u: -7 + 7 * u); go(cam)

elif SHOT == 'P7':     # "accelerator par chala jaata hai."  lands on the wrong one
    H0 = 9; g = H0 + 2; pr = lambda f: 0.75 * pb(f, H0, 3.0); fc = foot_set(pr, glow_a=lambda f: 3.0 * sm((f - g) / 3) * (0.72 + 0.28 * math.cos((f - g) * 0.4)))
    st = ((0.415, -0.012, 0.185), 46, -7, -6); right_foot(coll, F, lambda f: mix(st, on(fc, 'acc', H0), sm(f / H0) ** 1.5) if f <= H0 else on(fc, 'acc', f)); L_ = C.point('gl', (0.60, YA, 0.055), 0.0, color=(0.08, 1.0, 0.25), radius=0.04)
    for f in range(0, F + 2):
        L_.data.energy = 1.1 * sm((f - g) / 3) * (0.72 + 0.28 * math.cos((f - g) * 0.4)); L_.data.keyframe_insert('energy', frame=f)
    cam = cam_new(26); zcam(cam, lambda u: (0.44 + 0.06 * sm(u), 0.345 - 0.045 * u, 0.155 + 0.05 * sm(u)), lambda u: (0.585, -0.02, 0.150), 0.002, [(H0 + 1, 0.016)], roll=lambda u: 4 - 5 * u); go(cam)

elif SHOT == 'P8':     # see-through body: the brain says BRAKE, the signal runs down to the wrong pedal
    w = C.color_world((0.022, 0.105, 0.21), 1.0); gb = ghost('g_body', (0.12, 0.50, 1.0), 1.15, 0.05, 0.95, 0.40); gs = ghost('g_set', (0.10, 0.35, 0.75), 0.55, 0.012, 0.55, 0.25)
    before = set(bpy.data.objects); cabin(coll, near=False, far=False, roof=False, passenger=False); fc = pedals(coll, F, press_a=lambda f: 1.0 if f > 50 else 0.35 + 0.65 * sm((f - 44) / 5), glow_a=lambda f: 3.0 * sm((f - 47) / 4), glow_b=lambda f: 0.15); h = driver(turn=lambda f: 4 * math.sin(f * 0.2), foot=lambda f: tuple(Vector(ball_on(fc['acc'], f)[0])), ghosted=True)
    for o in set(bpy.data.objects) - before:
        if o.type in ('MESH', 'CURVE') and o.name.startswith(('cb_', 'sw_')):
            [o.data.materials.__setitem__(i, gs) for i in range(len(o.data.materials))]
    for m_ in h.meshes:
        for i, sl in enumerate(m_.material_slots):
            nm = sl.material.name; sl.material = gb if ('body' in nm or 'head' in nm) else ghost('g_none', (0, 0, 0), 0, 0, 0.0)
    bpy.context.view_layer.update(); bw = lambda n: Vector(h.bone_world('Bip01 ' + n, 5)); hd = bw('Head') + Vector((0.030, 0, 0.098)); br, bp_ = brain(coll, hd, 0.86); A0 = Vector(ball_on(fc['acc'], 1)[0]); print('HD', hd, bw('R Thigh')); off_ = Vector((-0.03, 0, 0)); th = bw('R Thigh'); kn = Vector((0.135, -0.080, 0.365))
    pts = [hd + Vector((-0.036, 0, -0.082)), bw('Neck') + off_, bw('Spine2') + off_, bw('Spine1') + off_, bw('Spine') + off_, bw('Pelvis') + Vector((-0.02, 0, 0.0)), th, th.lerp(kn, 0.5), kn, kn.lerp(A0, 0.5), (A0.x + .01, YA, A0.z - 0.02), (A0.x + .13, YA, A0.z + 0.045)]
    ln_ = tube('nerve', pts, 0.0052, None or C.mat('nv0', (1, 1, 1)), coll, 3); nm = bpy.data.materials.new('nerve'); nm.use_nodes = True; nd, lk = nm.node_tree.nodes, nm.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); em = nd.new('ShaderNodeEmission'); lk.new(em.outputs[0], out.inputs[0]); tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); lk.new(tc.outputs['UV'], sx.inputs[0]); cr = nd.new('ShaderNodeMath'); cr.operation = 'SUBTRACT'; lk.new(sx.outputs[0], cr.inputs[0]); fr = nd.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 0.11; lk.new(cr.outputs[0], fr.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = 0.045; mr.inputs[2].default_value = 0.0; mr.inputs[3].default_value = 0.9; mr.inputs[4].default_value = 30.0; lk.new(fr.outputs[0], mr.inputs[0]); lk.new(mr.outputs[0], em.inputs[1]); em.inputs[0].default_value = (1.0, 0.42, 0.06, 1); ln_.data.materials[0] = nm
    for f in (0, F + 1):
        cr.inputs[1].default_value = f * 0.030; cr.inputs[1].keyframe_insert('default_value', frame=f)
    lin(nm.node_tree)
    for f in range(0, F + 2):
        bp_.inputs['Emission Strength'].default_value = 0.35 + 0.9 * max(0, math.sin(f * 0.55)) ** 2 * (1 if f < 46 else 0.4); bp_.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    C.area('bk', hd + Vector((0.4, -0.7, 0.5)), 0.4, 12, target=hd); C.area('pk', (0.2, -0.7, 0.6), 0.4, 14, target=(0.6, 0, 0.15)); sh = shoe(coll, 'gsh', -1)
    for f in range(0, F + 2):
        a, p = ball_on(fc['acc'], f); sh.location = a; sh.rotation_euler = (0, -math.radians(p), 0); sh.keyframe_insert('location', frame=f); sh.keyframe_insert('rotation_euler', frame=f)
    q = at(12.45) / F; k = track_keys({0.0: (0.16, -0.60, 1.20), q * 0.75: (0.02, -0.47, 1.17), q * 0.75 + 0.30: (0.05, -1.02, 0.62), 1.0: (0.36, -0.60, 0.20)}); t = track_keys({0.0: tuple(hd + Vector((0.02, 0, -0.03))), q * 0.75: tuple(hd + Vector((0, 0, -0.01))), q * 0.75 + 0.30: (0.06, -0.05, 0.50), 1.0: (0.575, -0.06, 0.150)}); cam = cam_new(34); zcam(cam, k, t, 0.003, [(50, 0.012)], roll=lambda u: 5 - 8 * u); go(cam)

elif SHOT == 'P9':     # "Gaadi bhaagi..."  rear wheel lights up
    day(1.0, 3.8, (52, 0, 40)); street(coll, x0=-40, x1=120, lamps=False); D = car(coll); X = lambda f: 0.0 if f < 7 else 0.5 * 13 * ((f - 7) / 30) ** 2; drive(D, F, X, lambda f: 1.9, pitch=lambda f: 4.5 * sm((f - 5) / 4)); a = 0
    for f in range(-1, F + 3):
        a += 0.95
        for w in D['wheels'][2:]:
            w.rotation_euler = (w.rotation_euler.x, a, w.rotation_euler.z); w.keyframe_insert('rotation_euler', frame=f)
    cam = cam_new(24); WX = -1.42
    for i, z in enumerate((0.05, 0.12)):
        jet(coll, cam, (WX - 0.25, 1.06, z), (-1.0, -0.22, 0.42), -10, F - 6, F, n=42, v=4.6, spread=0.30, s0=0.16, s1=1.5, life=20, alpha=0.62, seed=20 + i, decay=False)
    pm_ = bpy.data.materials.get('puff'); [setattr(n.inputs[0], 'default_value', (0.82, 0.82, 0.84, 1)) or setattr(n.inputs[1], 'default_value', 0.95) for n in pm_.node_tree.nodes if n.type == 'EMISSION']
    zcam(cam, lambda u: (WX - 0.75 + X(1 + u * (F - 1)) * 0.75, -0.25 + 0.12 * u, 0.42 + 0.25 * u), lambda u: (WX + 0.15 + X(1 + u * (F - 1)), 1.15, 0.85), 0.012, [(7, 0.04)], roll=lambda u: -6 + 4 * u); go(cam)

elif SHOT == 'P10':    # "toh darr ke..."  full panic
    scenery(30); cabin(coll); h = driver(turn=lambda f: 14 * math.sin(f * 0.75)); face_light(1.1)
    h.face(1, 'shock', ramp=1); hu.act(h, 1, ramp=1, BrowInnerUp=1.0, BrowOuterUp=0.9, EyeWide=1.0, JawOpen=0.35); hu.act(h, 8, ramp=4, BrowInnerUp=1.0, BrowOuterUp=0.7, EyeWide=1.0, JawOpen=0.72, MouthStretch=0.7, MouthFrown=0.3, NoseSneer=0.6, MouthUpperUp=0.9, MouthLowerDown=0.8); hu.look(h, 1, 0, 0.1, 1); hu.look(h, 12, 0.25, 0); hu.look(h, 18, -0.2, 0.1)
    rb.pose_add(h, 1, {'Head': (2, 0, 0)}, ramp=1); rb.pose_add(h, 8, {'Head': (-15, 3, 4), 'Spine2': (-5, 0, 0)}, ramp=5); rb.pose_add(h, 18, {'Head': (-10, -5, -7)}, ramp=6)
    cam = cam_new(21); zcam(cam, lambda u: (0.20 - 0.24 * sm(u), 0.05, 1.05 + 0.03 * u), lambda u: (-0.36, 0.0, 1.125), 0.009, [(7, 0.02)], roll=lambda u: -8 + 14 * u, dx=0.11, tx=0.20); go(cam)

elif SHOT == 'P11':    # "...ZOR se dabaya"  stamped to the floor
    H0 = 6; pr = lambda f: 0.55 + 0.62 * pb(f, H0, 1.8); fc = foot_set(pr, glow_a=lambda f: 1.2 + 2.4 * sm((f - H0) / 2)); right_foot(coll, F, lambda f: on(fc, 'acc', f, off=0.03 * sm((f) / 4) * (1 - sm((f - 4) / 3)), dp=5 * sm(f / 4) * (1 - sm((f - 4) / 3))), knee=lambda f: (0.07 + 0.03 * sm((f - H0) / 2), -0.02, 0.66 - 0.02 * sm((f - H0) / 2)))
    C.point('gl', (0.72, YA, 0.055), 1.2, color=(0.08, 1.0, 0.25), radius=0.04); cam = cam_new(23); zcam(cam, lambda u: (0.80 - 0.03 * u, -0.30 + 0.05 * sm(u), 0.25 - 0.05 * sm(u)), lambda u: (0.57 + 0.04 * u, -0.045, 0.135), 0.004, [(H0 + 1, 0.045)], roll=lambda u: 7 - 5 * u); go(cam)

elif SHOT == 'P12':    # "aur gaadi AUR..."  speedometer climbs
    day(0.25, 0.5); C.box('ip', (3, 0.05, 3), (0, 0.035, 0), C.mat('ip', (0.028, 0.03, 0.036), rough=0.45, coat=0.3), coll, bevel=0.01); v = lambda f: 58 + 104 * sm((f + 2) / (F + 3)) + 2.0 * math.sin(f * 2.1); speedo(coll, (0, 0, 0), 0.085, F, v); speedo(coll, (0.215, 0.004, -0.012), 0.062, F, lambda f: 60 + 100 * sm((f + 3) / F)); torus('hood', 0.115, 0.012, (0, 0.0, 0), C.mat('ip2', (0.05, 0.053, 0.06), rough=0.5), coll, rot=(math.pi / 2, 0, 0))
    C.area('k', (-0.3, -0.5, 0.5), 0.35, 5, target=(0, 0, 0)); C.area('k2', (0.4, -0.4, -0.2), 0.3, 3, color=(1, 0.2, 0.12), target=(0, 0, 0)); cam = cam_new(30); zcam(cam, lambda u: (-0.09 + 0.08 * sm(u), -0.27 + 0.07 * sm(u), -0.05 + 0.04 * u), lambda u: (0.012, 0, 0.0), 0.004, roll=lambda u: -14 + 12 * u); go(cam)

elif SHOT == 'P13':    # "...tez!"  through the windscreen
    e = scenery(34); cabin(coll); fl = C.mat('cab_floor', (0.030, 0.030, 0.034), rough=0.95); C.box('cab_floor', (2.4, 2.7, 0.02), (-0.25, 0.45, -0.02), fl, coll); C.box('cab_wall', (0.02, 2.7, 0.72), (0.94, 0.45, 0.34), fl, coll); h = driver(turn=lambda f: 16 * math.sin(f * 0.62)); C.area('dl', (-0.2, 0.3, 1.33), 0.4, 6, target=(0.4, 0, 0.8)); g = bpy.context.scene.collection
    for i, (x, y, c_) in enumerate(((22, 0.2, (0.85, 0.85, 0.87)), (30, 3.4, (0.03, 0.16, 0.45)))):
        D = car(coll, 'tr%d' % i, c_, 'suv'); 
        for f in (0, F + 1):
            D['root'].location = (x - (22 if i == 0 else 40) * f / 30, 1.6 + y - 1.4, -0.42); D['root'].rotation_euler = (0, 0, 0 if i == 0 else math.pi); D['root'].keyframe_insert('location', frame=f)
        lin(D['root'])
    [setattr(m_, 'hide_render', False) for m_ in h.meshes]; cam = cam_new(19); zcam(cam, lambda u: (-0.52 + 0.16 * sm(u), 0.22 - 0.05 * u, 1.24), lambda u: (2.0, 0.24 + 0.10 * math.sin(u * 5), 0.98), 0.010, [(3, 0.03)], roll=lambda u: 7 * math.sin(u * 4.5)); go(cam)

elif SHOT == 'P14':    # "Sabse khatarnak baat?"  time slows, camera orbits
    scenery(3.0); cabin(coll, far=False); [setattr(o.data, 'energy', o.data.energy * 0.35) for o in bpy.data.objects if o.type == 'LIGHT']; h = driver(turn=lambda f: 3); hh = HEAD; C.area('ok', hh + Vector((0.55, 0.75, 0.25)), 0.4, 20, color=(1.0, 0.86, 0.70), target=hh); C.area('or', hh + Vector((-0.2, -0.8, 0.3)), 0.35, 24, color=(0.35, 0.62, 1.0), target=hh)
    h.face(1, 'shock', w=1.0, ramp=1); hu.act(h, 1, ramp=1, BrowInnerUp=1.0, EyeWide=0.9, JawOpen=0.30); hu.act(h, F, ramp=F - 2, JawOpen=0.12, EyeWide=0.6, BrowInnerUp=0.9); hu.look(h, 1, 0, 0, 1); hu.look(h, 22, 0.55, -0.1, 4); rb.pose_add(h, 1, {'Head': (-6, 0, 0)}, ramp=1); rb.pose_add(h, F, {'Head': (3, 0, 9)}, ramp=F - 2)
    an = lambda u: math.radians(72 - 40 * sm(u)); rr = lambda u: 0.86 - 0.28 * sm(u); cam = cam_new(36); zcam(cam, lambda u: (hh.x + 0.03 + rr(u) * math.cos(an(u)), rr(u) * math.sin(an(u)), 1.17 - 0.05 * u), lambda u: (hh.x + 0.02, 0, 1.115), 0.0015, roll=lambda u: -3 + 3 * u); go(cam)

elif SHOT == 'P15':    # "Driver ko pata hi nahi chalta..."  baffled, looks at his foot
    scenery(16); cabin(coll); h = driver(turn=lambda f: 5 * math.sin(f * 0.3)); face_light(0.9); C.area('up', (0.35, -0.25, 0.62), 0.3, 7, target=HEAD)
    h.face(1, 'neutral', ramp=1); hu.act(h, 9, ramp=5, BrowInnerUp=0.5, BrowDownLeft=0.0, EyeSquint=0.25, MouthFrown=0.5, MouthPucker=0.25); hu.act(h, 22, ramp=5, BrowInnerUp=1.0, BrowOuterUp=0.9, JawOpen=0.16, EyeWide=0.5, MouthShrugLower=0.7); hu.look(h, 1, 0, -0.1, 1); hu.look(h, 6, -0.05, -0.75); hu.look(h, 20, 0.5, 0.15); hu.look(h, 30, -0.45, 0.1)
    rb.pose_add(h, 1, {'Head': (4, 0, 0)}, ramp=1); rb.pose_add(h, 9, {'Head': (19, 0, -3), 'Neck': (5, 0, 0)}, ramp=6); rb.pose_add(h, 23, {'Head': (-3, 9, 10)}, ramp=7); rb.pose_add(h, 35, {'Head': (-2, -8, -9)}, ramp=7)
    cam = cam_new(27); zcam(cam, lambda u: (0.27 - 0.14 * sm(u), 0.24 - 0.16 * u, 0.98 + 0.08 * sm(u)), lambda u: (-0.35, 0.0, 1.06 + 0.03 * u), 0.003, roll=lambda u: 6 - 8 * u, dx=0.07, tx=0.20); go(cam)

elif SHOT == 'P16':    # "usse lagta hai brake FAIL ho gaya!"  the brake was never even touched
    studio(); brake_corner(coll, F, spin=lambda f: f * 0.62, tyre=False); C.area('k', (0.4, -0.7, 0.5), 0.4, 14, target=(0.08, 0, 0.05)); C.area('r', (-0.4, -0.3, 0.5), 0.3, 9, color=(0.55, 0.78, 1), target=(0.08, 0, 0.05)); C.area('b', (0.35, 0.05, 0.42), 0.15, 3.5, color=(1, 0.8, 0.6), target=(0.10, 0, 0.06))
    k = track_keys({0.0: (0.02, -0.46, 0.16), 0.45: (0.27, -0.27, 0.30), 1.0: (0.262, -0.045, 0.205)}); t = track_keys({0.0: (0.045, 0, 0.02), 0.45: (0.085, 0, 0.055), 1.0: (0.112, 0, 0.070)}); cam = cam_new(32); zcam(cam, k, t, 0.0012, roll=lambda u: 8 - 8 * u); go(cam)

elif SHOT == 'P17':    # "Aisa ho, toh yaad rakhna:"  drone behind the weaving car
    day(1.0, 3.8, (46, 0, 30)); street(coll, x0=-30, x1=130); D = car(coll); vx = 21.0; X = lambda f: vx * f / 30; Y = lambda f: 1.7 - 2.4 * sm((f - 3) / 11) + 2.5 * sm((f - 14) / 11); drive(D, F, X, Y, roll=lambda f: 5.0 * math.sin((f - 5) * 0.21), pitch=lambda f: 1.0)
    for i, (x, y, c_, v, yw) in enumerate(((33, 1.9, (0.86, 0.86, 0.88), 9, 0), (29, -2.1, (0.02, 0.20, 0.50), -9, math.pi), (56, 1.9, (0.90, 0.62, 0.02), 9, 0))):
        T = car(coll, 'tf%d' % i, c_, 'suv'); drive(T, F, lambda f, x=x, v=v: x + v * f / 30, lambda f, y=y: y) if v > 0 else [(setattr(T['root'], 'location', (x + v * f / 30, y, 0)), setattr(T['root'], 'rotation_euler', (0, 0, yw)), T['root'].keyframe_insert('location', frame=f)) for f in (0, F + 1)]
        if v < 0:
            lin(T['root'])
    cam = cam_new(24); zcam(cam, lambda u: (X(1 + u * (F - 1)) - 8.2 + 2.4 * sm(u), 0.2, 4.6 - 1.3 * sm(u)), lambda u: (X(1 + u * (F - 1)) + 4.5, Y(1 + u * (F - 1)) * 0.55 + 0.2, 0.7), 0.03, roll=lambda u: 7 * math.sin(u * 5.2)); go(cam)

elif SHOT == 'P18':    # "pehle pair UTHAO..."
    g = at(25.86); pr = lambda f: 1.0 if f < g else math.exp(-(f - g) / 1.6) * math.cos((f - g) * 0.9) * 1.0; fc = foot_set(lambda f: pr(f), glow_a=lambda f: 2.4 * (1 - sm((f - g) / 5))); top = ((0.372, YA + 0.012, 0.245), 33, -3, 2)
    base = on(fc, 'acc', 0); right_foot(coll, F, lambda f: base if f < g else mix(base, top, 1 - (1 - min(1, (f - g) / 9)) ** 3), knee=lambda f: (0.17, -0.02, 0.56 + 0.05 * sm((f - g) / 8))); cam = cam_new(26); zcam(cam, lambda u: (0.665 - 0.06 * sm(u), -0.315, 0.115 + 0.07 * sm(u)), lambda u: (0.555 - 0.04 * sm(u), -0.03, 0.12 + 0.07 * sm(u)), 0.002, [(g + 1, 0.007)], roll=lambda u: -5 + 6 * u); go(cam)

elif SHOT == 'P19':    # "phir brake dhoondo... aur poora..."  slides across, finds the wide pedal, presses
    g1, g2 = at(27.35), at(28.10); pr = lambda f: 0.10 * sm((f - g1) / 3) + 0.95 * pb(f, g2, 3.0, 0.08); fc = foot_set(press_b=pr, glow_b=lambda f: 0.9 * sm((f - 4) / 8) * (0.7 + 0.3 * math.sin(f * 0.5)) + 1.6 * sm((f - g2) / 3)); top = ((0.372, YA + 0.012, 0.245), 33, -3, 2); ov = on(fc, 'brk', 0, off=0.05, dp=-6, yaw=0)
    def pose(f):
        if f <= g1 - 5:
            return mix(top, ov, sm((f - 1) / (g1 - 7)))
        if f <= g1:
            return mix(ov, on(fc, 'brk', f, yaw=0), sm((f - g1 + 5) / 5))
        return on(fc, 'brk', f, yaw=0)
    right_foot(coll, F, pose, knee=lambda f: (0.17, 0.02 + 0.03 * sm(f / 15), 0.59 - 0.02 * sm(f / 20))); L_ = C.point('gl', (0.62, YB, 0.06), 0.0, color=(1.0, 0.10, 0.05), radius=0.04)
    for f in range(0, F + 2):
        L_.data.energy = 1.0 * sm((f - g2) / 3); L_.data.keyframe_insert('energy', frame=f)
    cam = cam_new(26); zcam(cam, lambda u: (0.27 + 0.13 * sm(u), 0.355 - 0.02 * u, 0.50 - 0.27 * sm(u)), lambda u: (0.55 + 0.045 * u, 0.01 + 0.08 * sm(u), 0.150), 0.002, [(g2 + 2, 0.018)], roll=lambda u: 6 - 6 * u); go(cam)

elif SHOT == 'P20':    # "...dabao!"  pads bite, disc glows
    studio(); H0 = 3; sp = [0.0]
    for f in range(0, F + 3):
        sp.append(sp[-1] + 0.62 * (1 if f < H0 else max(0.0, 1 - (f - H0) / 9)))
    brake_corner(coll, F, spin=lambda f: sp[max(0, min(len(sp) - 1, int(f)))], clamp=lambda f: sm((f - H0 + 2) / 2), hot=lambda f: 1.6 * sm((f - H0) / 5), tyre=False); C.area('k', (0.4, -0.7, 0.5), 0.4, 14, target=(0.08, 0, 0.05)); C.area('r', (-0.4, -0.3, 0.5), 0.3, 9, color=(0.55, 0.78, 1), target=(0.08, 0, 0.05))
    spark_stream(coll, lambda f: (0.060, -0.02, 0.125), lambda f: (-0.75, -0.55, 0.40), H0, F, F, per=7, speed=2.6, life=9, seed=5, size=0.0006, length=0.013, floor=-0.35); cam = cam_new(28); zcam(cam, lambda u: (0.275 - 0.02 * u, -0.10 + 0.05 * sm(u), 0.225), lambda u: (0.108, 0, 0.068), 0.002, [(H0, 0.010)], roll=lambda u: -8 + 6 * u); go(cam)

elif SHOT == 'P21':    # stops a hand's width from the zebra crossing; "Kabhi galat pedal dabaya hai?"
    day(1.0, 3.8, (50, 0, 35)); ZX = 6.0; street(coll, x0=-60, x1=70, zebra=ZX); D = car(coll); xe = ZX - 3.35; Ts = 13; X = lambda f: xe - 0.5 * 11.0 * (max(0, Ts - f) / 30) ** 2 * 3.0; pit = lambda f: -4.2 * sm((f + 3) / 5) if f < Ts else 3.4 * math.exp(-(f - Ts) / 5.5) * math.sin((f - Ts) * 0.62 - 1.2) ; drive(D, F, X, lambda f: 1.9, pitch=pit)
    u_ = person(coll, 'judge', 'uncle', (ZX - 0.55, 1.75), -90, clip='m_idle_neutral_01', f_len=F, z=0.0); chars.append(u_); LED.add('uncle'); big_face(u_); hu.upgrade(u_, hair=True, sub=1, scalp=False); u_.face(1, 'shock', ramp=1); hu.act(u_, 4, ramp=3, BrowInnerUp=1.0, BrowOuterUp=1.0, EyeWide=1.0, JawOpen=0.7, MouthStretch=0.5); hu.act(u_, 26, ramp=7, JawOpen=0.42, BrowInnerUp=1.0, EyeWide=0.9, BrowOuterUp=0.9, MouthFrown=0.3); hu.look(u_, 1, 0, -0.2, 1); hu.look(u_, 22, 0, -0.7)
    rb.pose_add(u_, 1, {'Head': (0, 0, 0)}, ramp=1); rb.pose_add(u_, 6, {'Head': (-13, 0, 0), 'Spine2': (-9, 0, 0), 'Spine1': (-5, 0, 0)}, ramp=5); rb.pose_add(u_, 28, {'Head': (12, 0, 0), 'Spine2': (-3, 0, 0), 'Spine1': (0, 0, 0)}, ramp=9)
    for sd, sg in (('L', 1), ('R', -1)):
        T_ = track_keys({1: (ZX - 0.72, 1.75 - sg * 0.24, 1.05), 7: (ZX - 1.02, 1.75 - sg * 0.17, 1.28), 20: (ZX - 0.98, 1.75 - sg * 0.17, 1.24), F: (ZX - 0.93, 1.75 - sg * 0.17, 1.20)}); arm_solve(coll, u_, sd, T_, (-0.25, 0, 0.97), (-0.96, 0, -0.27), F, POST, elbow=(0.3, -sg * 0.6, -1))
    C.area('uk', (ZX - 2.0, 0.2, 2.3), 0.8, 40, target=(ZX - 0.5, 1.75, 1.5)); cam = cam_new(27); k = track_keys({0.0: (ZX - 0.9, -1.9, 0.75), 0.35: (ZX - 1.3, -1.0, 1.05), 1.0: (ZX - 1.75, 0.12, 1.50)}); t = track_keys({0.0: (ZX - 2.3, 1.8, 0.85), 0.35: (ZX - 1.2, 1.8, 1.05), 1.0: (ZX - 0.62, 1.74, 1.46)}); zcam(cam, k, t, 0.006, [(Ts, 0.05)], roll=lambda u: -4 + 4 * u, lens=lambda u: 27 + 25 * sm((u - 0.3) / 0.7)); go(cam)

elif SHOT == 'P22':    # "YES ya NO?"  the foot hovers, brake ... accelerator
    g = at(31.35); fc = foot_set(glow_b=lambda f: 2.0 * sm((f - 1) / 3) * (1 - sm((f - g + 2) / 4)), glow_a=lambda f: 2.4 * sm((f - g) / 3)); L = ((0.395, YB - 0.01, 0.190), 45, 3, 2); R_ = ((0.395, YA + 0.005, 0.190), 45, -5, -3); right_foot(coll, F, lambda f: mix(L, R_, sm((f - g + 4) / 7)), knee=lambda f: (0.00, 0.03 - 0.05 * sm((f - g + 4) / 7), 0.52)); cam = cam_new(23); zcam(cam, lambda u: (0.315 + 0.03 * sm(u), 0.015, 0.565 - 0.03 * u), lambda u: (0.585, 0.015, 0.125), 0.003, roll=lambda u: 5 * math.cos(u * 3.14)); go(cam)

elif SHOT == 'P23':    # "Sach bolna... warna..."  he wipes the panic off and grins
    scenery(9); cabin(coll); h = driver(turn=lambda f: 2 * math.sin(f * 0.2)); face_light(); h.face(1, 'neutral', ramp=1); hu.act(h, 9, ramp=6, BrowOuterUpLeft=0.95, BrowInnerUp=0.25, MouthSmile=0.75, EyeSquint=0.45, CheekSquint=0.5); hu.act(h, 28, ramp=6, BrowOuterUpLeft=0.4, BrowInnerUp=0.8, MouthSmile=0.45, EyeSquint=0.1, EyeWide=0.3, JawOpen=0.10); hu.look(h, 1, 0, 0, 1); hu.look(h, 6, -0.35, 0.0); hu.look(h, 26, 0.0, -0.1); hu.look(h, 32, 0.0, -0.8)
    rb.pose_add(h, 1, {'Head': (2, 0, 0)}, ramp=1); rb.pose_add(h, 9, {'Head': (3, 7, -13)}, ramp=6); rb.pose_add(h, 24, {'Head': (0, 4, -9)}, ramp=6); rb.pose_add(h, 36, {'Head': (16, 0, 2), 'Neck': (4, 0, 0)}, ramp=8)
    cam = cam_new(34); zcam(cam, lambda u: (0.40 - 0.24 * sm(u), -0.26 + 0.10 * u, 1.13), lambda u: (-0.36, 0.0, 1.12), 0.003, roll=lambda u: -4 + 6 * u, dx=0.03, tx=0.20); go(cam)

elif SHOT == 'P24':    # "ek din tum bhi bologe..."  the foot rises over the wrong pedal again -> loops into P1
    fc = foot_set(glow_a=lambda f: 1.4 * sm((f - 6) / 10) * (1 - sm((f - F + 12) / 9)) * (0.7 + 0.3 * math.sin(f * 0.4))); st = ((0.33, 0.02, 0.108), 6, -3, 0); right_foot(coll, F, lambda f: mix(st, HOVER, sm((f - 3) / (F - 10)))); cam = cam_new(24)
    k = track_keys({0.0: (0.24, -0.27, 0.50), 0.5: (0.50, -0.315, 0.27), 1.0: (0.63, -0.315, 0.115)}); zcam(cam, lambda u: k(sm(u) * 0.35 + u * 0.65), lambda u: (0.52 - 0.005 * u, 0.02 - 0.02 * u, 0.115 + 0.035 * u), 0.002, roll=lambda u: 5 - 10 * u); go(cam)
