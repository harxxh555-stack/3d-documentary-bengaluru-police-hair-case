"""shared helpers for the PAHAAD PAR BRAKE FAIL reel (camera, driver, foot tools copied from Part 1; mountain rides, skid marks, smoke are new)"""
import sys
sys.path.insert(0, '/home/user/projectfail/scripts')
from cars import *
from cars import _set, _bsdf
from fail_edl import NSRC, NCUT, ST, EN, FPS, WT
from mathutils import Quaternion, Matrix
A = parse_args(); A.setdefault('out', OUT); SHOT = A.get('shot', 'H1'); F = dict(NSRC, TH=1)[SHOT]; NC = dict(NCUT, TH=1)[SHOT]
EXP = dict(H2=0.25, P1=0.25, P2=-0.05, R1=0.0, B3=0.0, G3=0.0, G2=0.0, B1=0.1, B2=0.1, K1=0.1, S1=0.15).get(SHOT, 0.35 if SHOT in ('H1', 'H4', 'M1', 'M2', 'R2', 'R3', 'E3') else 0.15)
s = setup_ch(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 12)), frame_end=F, exp=float(A.get('exp', EXP)))
s.render.motion_blur_shutter = 0.45; coll = s.collection; chars = []; POST = []; rnd = random.Random(7); LED = set(); BREATH = dict(D1=1.5, K2=1.7).get(SHOT, 1.2)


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
    vis = [(o, o.hide_viewport) for o in bpy.data.objects if o.type not in ('ARMATURE', 'EMPTY')] if 'slowsolve' not in A else []      # the solvers only read bones: skip evaluating every mesh on every frame
    for o, _ in vis:
        o.hide_viewport = True
    [fn() for fn in POST]
    for o, v_ in vis:
        o.hide_viewport = v_
    [fn() for fn in POST2]
    s.render.use_persistent_data = True; s.cycles.use_light_tree = SHOT in ('R1', 'S2', 'B3', 'P1', 'P2', 'G2', 'G3', 'H2', 'B1', 'B2')      # everything lit by the sun: same picture without it, faster (compared side by side)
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


def driver(turn=lambda f: 0.0, foot=None, hands=True, hair=True, lean=lambda f: 0.0, ghosted=False, lh=None, rh=None, role='pedhero', grip_k=1.05):
    """lh / rh = dict(T wrist(f), FD finger direction, PN palm normal, ks finger curl keys, idx index finger keys, el elbow hint) replaces the hand on the wheel"""
    ch = person(coll, role, 'hero', (HX_, 0.0), 90, clip='m_sit_chair_idle_neutral_01', f_len=F, z=HZ_); ch.blinks(1, F, seed=4); chars.append(ch); LED.add('hero'); big_face(ch)
    R_ = Matrix.Translation((HX_, 0, 0.42)) @ Matrix.Rotation(math.radians(-LB), 4, 'Y') @ Matrix.Translation((-HX_, 0, -0.42)); bpy.context.view_layer.update(); ch.arm.matrix_world = R_ @ ch.arm.matrix_world; rb.pose_add(ch, 1, {'Head': (0, 0, 0)}, ramp=1)
    if not ghosted:
        hu.upgrade(ch, hair=hair, sub=1, scalp=True, stubble=0.0, col=(0.012, 0.009, 0.008))
    r, e = steering(coll, F, turn) if hands is not None else (None, None); bpy.context.view_layer.update()
    if hands:
        for sd, sg in (('L', 1), ('R', -1)):
            hx = lh if sd == 'L' else rh
            if hx:
                fingers(ch, sd, hx['ks'], hx.get('idx')); arm_solve(coll, ch, sd, hx['T'], hx['FD'], hx['PN'], F, POST, elbow=hx['el']); RUN[ch.name, sd] = POST[-1]; continue
            curl(ch, sd, grip_k); fd = Vector((0.72, -0.18 * sg, 0.66)).normalized(); pn = Vector((0.62, -0.30 * sg, -0.72)); pn = (pn - fd * pn.dot(fd)).normalized()
            arm_solve(coll, ch, sd, (lambda f, sg=sg, fd=fd, pn=pn: Vector(rim_pt(r, e, sg * 52 + turn(f))) - fd * 0.090 - pn * 0.026), fd, pn, F, POST, elbow=(-0.15, 0.55 * sg, -1.0))
    if foot is not False:
        ft = foot or (lambda f: (0.43, YA, 0.105)); leg_solve(coll, ch, 'R', ft, lambda f: (0.80, -0.06, 0.45), F, POST, hint=(0.7, -0.10, 1.0)); leg_solve(coll, ch, 'L', lambda f: (0.46, 0.30, 0.12), lambda f: (0.80, 0.05, 0.45), F, POST, hint=(0.7, 0.18, 1.0))
    return ch


RUN = {}                                                # solver of every specially posed arm
HEAD = Vector((-0.17, 0.0, 1.13))                       # refined after the first probe
def face_light(k=1.0, h=None):
    h = h or HEAD; C.area('fk', h + Vector((0.75, -0.75, 0.35)), 0.55, 18 * k, color=(1, 0.95, 0.88), target=h); C.area('ff', h + Vector((0.8, 0.7, -0.1)), 0.7, 5 * k, color=(0.80, 0.90, 1.0), target=h); rl = C.area('fr', h + Vector((-0.40, 0.46, 0.17)), 0.22, (0.9 if SHOT in ('H3', 'S1', 'E2', 'G1', 'K2') else 9) * k, color=(0.60, 0.82, 1.0), target=h + Vector((0, 0, -0.02))); rl.data.spread = math.radians(75); rl.visible_camera = False; fm = C.area('fm', (0.16, -0.06, 1.13), 0.16, 1.4 * k, color=(1, 0.93, 0.85), target=h + Vector((0, 0, 0.02))); fm.visible_glossy = False      # its white square used to sit in the middle of both pupils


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




# ---------------------------------------------------------------- mountain helpers
def cam_on(cam, P_, T_, **k):
    k.setdefault('shake', 0.01); zcam(cam, P_, T_, **k); cam.data.clip_end = 6000


def fr(u):
    return 1 + u * (F - 1)


def cpt(rd, s_, v, yaw, p):
    """point p of a car standing at (s, v, yaw) -> world"""
    return rd.p(s_, v) + rd.frame(s_, yaw) @ Vector(p)


def smoke_mat(name='smk', lit=(0.93, 0.93, 0.92), dark=(0.50, 0.53, 0.58), e=0.95):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = puff_mat(name, lit, e); nd, ln = m.node_tree.nodes, m.node_tree.links; em = [n for n in nd if n.type == 'EMISSION'][0]; tc = [n for n in nd if n.type == 'TEX_COORD'][0]; ns = [n for n in nd if n.type == 'TEX_NOISE'][0]
    sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['UV'], sx.inputs[0]); ad = nd.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.9; ln.new(ns.outputs[0], ad.inputs[0]); ln.new(sx.outputs[1], ad.inputs[2]); mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = 0.55; mr.inputs[2].default_value = 1.25; ln.new(ad.outputs[0], mr.inputs[0]); mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*dark, 1); mx.inputs[7].default_value = (*lit, 1); ln.new(mr.outputs[0], mx.inputs[0]); ln.new(mx.outputs[2], em.inputs[0]); return m


def smoke(cam, pos, f0, f1, per=2.0, vel=lambda f: Vector((0, 0, 0)), up=0.9, spread=0.8, s0=0.35, s1=2.2, life=26, alpha=0.55, seed=1, mat=None, drag=1.6):
    """tyre smoke / dust billboards born at pos(f)"""
    r = random.Random(seed); m = mat or smoke_mat(); n = int((f1 - f0) * per)
    for i in range(n):
        f_ = f0 + i / per; q = C.plane('sm%d_%d' % (seed, i), 1, 1, (0, 0, -900), m, coll); c = q.constraints.new('COPY_ROTATION'); c.target = cam; q.visible_shadow = False; p0 = Vector(pos(f_)) + Vector([r.uniform(-.12, .12) for _ in range(3)]); dv = Vector(vel(f_)) + Vector((r.gauss(0, spread), r.gauss(0, spread), up * r.uniform(0.3, 1.5))); k = r.uniform(0.75, 1.25); a_ = alpha * r.uniform(0.7, 1.1)
        for j in range(0, life + 1, 3):
            t = j / 30; u = j / life; f = f_ + j; q.location = p0 + dv * (t / (1 + drag * t)); q.keyframe_insert('location', frame=f); z = k * (s0 + (s1 - s0) * u ** 0.7); q.scale = (z, z, z); q.keyframe_insert('scale', frame=f); q.color = (1, 1, 1, a_ * min(1, j / 3 + 0.35) * (1 - u) ** 1.1); q.keyframe_insert('color', frame=f)
        if f_ >= 1:
            q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) - 1)
        q.hide_render = False; q.keyframe_insert('hide_render', frame=int(math.ceil(f_))); q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) + life + 1); lin(q)


def skid(name, pos, f0, f1, w=0.21, grow=True, a=0.86, fade=0.10):
    """black rubber strip drawn on the road behind a locked tyre.  pos(f) = contact point"""
    n = max(3, int((f1 - f0) * 2)); P_ = [Vector(pos(f0 + (f1 - f0) * i / n)) for i in range(n + 1)]; V = []
    for i, p in enumerate(P_):
        d = P_[min(n, i + 1)] - P_[max(0, i - 1)]; d = d.normalized() if d.length > 1e-4 else Vector((1, 0, 0)); sd = Vector((0, 0, 1)).cross(d).normalized() * w / 2; V.append((p - sd, p + sd))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); vs = [[bm.verts.new(q) for q in r] for r in V]
    for i in range(n):
        fc = bm.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
        for lp, uv in zip(fc.loops, ((0, i), (1, i), (1, i + 1), (0, i + 1))):
            lp[uvl].uv = (uv[0], uv[1] / n)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll.objects.link(o); m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); mix = nd.new('ShaderNodeMixShader'); tr = nd.new('ShaderNodeBsdfTransparent'); df = nd.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (0.006, 0.006, 0.007, 1); tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['UV'], sx.inputs[0])
    ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 14; ns.inputs['Detail'].default_value = 6; mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1); ln.new(tc.outputs['Object'], mp.inputs[0]); ln.new(mp.outputs[0], ns.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.28; mr.inputs[2].default_value = 0.55; mr.inputs[3].default_value = 0.35; ln.new(ns.outputs[0], mr.inputs[0]); th = nd.new('ShaderNodeMath'); th.operation = 'LESS_THAN'; th.inputs[1].default_value = 1.0; ln.new(sx.outputs[1], th.inputs[0]); ml = nd.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ln.new(mr.outputs[0], ml.inputs[0]); ln.new(th.outputs[0], ml.inputs[1]); m2 = nd.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = a; fd = nd.new('ShaderNodeMapRange'); fd.interpolation_type = 'SMOOTHSTEP'; fd.inputs[2].default_value = fade; ln.new(sx.outputs[1], fd.inputs[0]); m0 = nd.new('ShaderNodeMath'); m0.operation = 'MULTIPLY'; ln.new(ml.outputs[0], m0.inputs[0]); ln.new(fd.outputs[0], m0.inputs[1]); ln.new(m0.outputs[0], m2.inputs[0]); ln.new(m2.outputs[0], mix.inputs[0]); ln.new(tr.outputs[0], mix.inputs[1]); ln.new(df.outputs[0], mix.inputs[2]); ln.new(mix.outputs[0], out.inputs[0]); me.materials.append(m); o.visible_shadow = False
    if grow:
        for f in range(0, F + 2):
            th.inputs[1].default_value = max(0, min(1, (f - f0) / (f1 - f0))); th.inputs[1].keyframe_insert('default_value', frame=f)
        lin(m.node_tree)
    return o


def brake_lights(D, on=lambda f: 1.0, e=26.0):
    """red car + Maybach tail lamps"""
    for nm in ('f_tail',):
        m = bpy.data.materials.get(nm)
        if m:
            em = [n for n in m.node_tree.nodes if n.type == 'EMISSION' or n.type == 'BSDF_PRINCIPLED'][0]; k = em.inputs['Strength'] if 'Strength' in em.inputs else em.inputs['Emission Strength']; k.default_value = e
    for m in bpy.data.materials:
        if m.name.startswith('Red_car_lights_glass') and m.use_nodes:
            p = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; p.inputs['Emission Color'].default_value = (1.0, 0.02, 0.01, 1); p.inputs['Emission Strength'].default_value = e * 0.35


SPIN = dict(s0=5.0, v0=13.5, a=9.4, y0=1.85, y1=2.75, turn=-270.0, f0=3)
def spin_path(f, k=SPIN):
    """(s, v, yaw) of the red car while it spins; stops by itself"""
    t = max(0, f - k['f0']) / 30; te = k['v0'] / k['a']; tt = min(t, te); s_ = k['s0'] + k['v0'] * min(f, k['f0']) / 30 + k['v0'] * tt - 0.5 * k['a'] * tt * tt; u = tt / te; q = u * u * (3 - 2 * u) * 0.55 + (1 - (1 - u) ** 2) * 0.45; return s_, lerp(k['y0'], k['y1'], sm(u)), math.radians(k['turn']) * q


def spin_car(R, rd, k=SPIN, off=0, hold=False):
    """keys the red car on spin_path; rear wheels locked, front wheels roll"""
    a = 0.0; ps = None
    for f in range(-1, F + 3):
        s_, v, y = spin_path(1000 if hold else f + off, k); s2, v2, y2 = spin_path(1000 if hold else f + off + 1, k); mv = rd.p(s2, v2) - rd.p(s_, v); hd = rd.frame(s_, y) @ Vector((1, 0, 0)); a += mv.dot(hd) / R['r']; sp = mv.length * 30; rate = (y2 - y) * 30
        pose(R, rd, f, s_, v, y, 0.0, math.radians(max(-5.5, min(5.5, -rate * sp * 0.10))), 0.0); wheels(R, f, a, 0.0, 0.0)
    lin(R['root']); lin(R['susp']); [lin(w) for w in R['wheels']]


def rear_pts(rd, sd, k=SPIN, off=0, x=HRA, y=HYW, h=0.008):
    return lambda f: cpt(rd, *spin_path(f + off, k), (x, sd * y, h))


def stop_path(s_end, a, f_stop):
    """distance along the road for a car that brakes with a and stands still at frame f_stop"""
    return lambda f: s_end - 0.5 * a * (max(0, f_stop - f) / 30) ** 2


def dive(f_stop, deg=2.6):
    """nose down while braking, rocks back once when it stops"""
    return lambda f: -deg * sm((f + 6) / 7) if f < f_stop else -deg * math.exp(-(f - f_stop) / 4.5) * math.cos((f - f_stop) * 0.62)


# ================================================================ new helpers (GLS version)
HOVER = ((0.375, YA + 0.01, 0.215), 40, -4, 2)
def clean_floor():
    """fine dark carpet instead of the coarse one; no foot rest in front of the lens"""
    for o in [o for o in bpy.data.objects if o.name.startswith(('fw_dead', 'fw_dr'))]:
        bpy.data.objects.remove(o, do_unlink=True)
    m = bpy.data.materials.get('fw_carpet'); nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); p = nd.new('ShaderNodeBsdfPrincipled'); ln.new(p.outputs[0], out.inputs[0]); tc = nd.new('ShaderNodeTexCoord'); n = nd.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 2; ln.new(tc.outputs['Object'], n.inputs[0]); mr = nd.new('ShaderNodeMix'); mr.data_type = 'RGBA'; mr.inputs[6].default_value = (0.010, 0.011, 0.014, 1); mr.inputs[7].default_value = (0.040, 0.042, 0.050, 1); ln.new(n.outputs[0], mr.inputs[0]); ln.new(mr.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.95; p.inputs['Sheen Weight'].default_value = 0.06; p.inputs['Specular IOR Level'].default_value = 0.15; bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.60; bp.inputs['Distance'].default_value = 0.0012; ln.new(n.outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal'])


def foot_set(press_a=lambda f: 0.0, press_b=lambda f: 0.0, glow_a=lambda f: 0.0, glow_b=lambda f: 0.0):
    day(0.7, 2.0); footwell(coll); foot_light(); pl = C.mat('fw_plast2', (0.60, 0.55, 0.48), rough=0.6); C.box('fw_back', (0.05, 1.6, 1.8), (-1.18, 0.05, 0.7), pl, coll); C.box('fw_top', (0.9, 1.0, 0.04), (-0.75, 0.05, 1.25), pl, coll); clean_floor(); C.box('fw_under', (1.1, 1.2, 0.03), (-0.02, 0.05, 0.93), C.mat('fw_plast', (0.11, 0.12, 0.135), rough=0.5), coll); return pedals(coll, F, press_b, press_a, glow_b, glow_a)


def mix(p, q, u):
    return tuple(lerp(a, b, u) for a, b in zip(p[0], q[0])), lerp(p[1], q[1], u), lerp(p[2], q[2], u), lerp(p[3], q[3], u)


def on(fc, nm, f, off=0.0, dp=0.0, dy=0.0, yaw=-4, roll=0):
    a, p = ball_on(fc[nm], f, off, dy, dp); return tuple(a), p, yaw, roll


def keyed(p, name, fn, step=1):
    """key a shader input over the shot"""
    for f in range(0, F + 2, step):
        v = fn(f); p.inputs[name].default_value = (*v, 1) if isinstance(v, tuple) else v; p.inputs[name].keyframe_insert('default_value', frame=f)


def bs(m):
    return [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]


def lamp(name, loc, e, col, r=0.04):
    """point light with keyed energy"""
    l = C.point(name, loc, 0.0, color=col, radius=r)
    for f in range(0, F + 2):
        l.data.energy = e(f); l.data.keyframe_insert('energy', frame=f)
    return l


def gls_lights(e=9.0):
    """GLS + sedan brake lamps"""
    for m in bpy.data.materials:
        if m.use_nodes and m.name.startswith(('gls_run', 'gls_stop', 'gls_rear')):
            _set(m, em=(1.0, 0.010, 0.004), e=e * (0.55 if m.name.startswith('gls_rear') else 1.0))
        if m.use_nodes and m.name.startswith('Red_car_lights_glass'):
            p = bs(m); p.inputs['Emission Color'].default_value = (1.0, 0.012, 0.005, 1); p.inputs['Emission Strength'].default_value = e * 0.7


# ---------------------------------------------------------------- the normal car's cabin on the mountain road
def ride(v=16.0, s0=4.0, vv=1.85, yaw=lambda f: 0.0, sun=(-50, 0, -28), st=0.95, e_sun=4.0, bob=0.004, span=(-50, 105)):
    """the mountain rushes past the parked cabin (cabin floor 0.42 above the road, driver 0.35 right of the centre line)"""
    box = {}
    if 'nos' in A:                                                   # quick test without the mountain
        day(st, e_sun, sun); return None
    def mk():
        box['rd'] = ghat(coll, s0=s0 + span[0], s1=s0 + span[1])
    day_m(st, e_sun, sun); e = grab_new(mk); rd = box['rd']; e.rotation_mode = 'QUATERNION'; lq = None; N = hu.noise(11, 2.4)
    for f in range(-1, F + 3):
        s_ = s0 + v * f / 30; M = (Matrix.Translation(rd.p(s_, vv)) @ rd.frame(s_, yaw(f), 0.006 * N(f), 0.010 * N(f + 40)).to_4x4() @ Matrix.Translation((0, -0.35, 0.42 + bob * N(f * 1.7)))).inverted(); l, q, _ = M.decompose()
        if lq is not None and lq.dot(q) < 0:
            q.negate()
        lq = q.copy(); e.location = l; e.rotation_quaternion = q; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)
    lin(e); return rd


def slab(name, q4, dy, m, bev=0.012):
    """solid plate: four corners (bottom front, bottom back, top back, top front) and a thickness along y"""
    me = bpy.data.meshes.new(name); v = [tuple(p) for p in q4] + [(p[0], p[1] + dy, p[2]) for p in q4]; me.from_pydata(v, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); me.materials.append(m); me.update(); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); k = o.modifiers.new('b', 'BEVEL'); k.width = bev; k.segments = 3; [setattr(f, 'use_smooth', True) for f in me.polygons]; return o


def rear():
    """the back half of the normal car's cabin: rear doors, pillars, bench with headrests, parcel shelf, rear window, tailgate"""
    M = bpy.data.materials; lt, body, dk, crm, blk = [M[n] for n in ('cb_lt', 'cb_body', 'cb_dash', 'cb_cream', 'cb_blk')]; Yn, Yf = -0.42, 1.12; YC = 0.35; W_ = Yf - Yn
    B = lambda n, s, l, m, bev=0.0, **k: C.box(n, s, l, m, coll, bevel=bev, **k)
    for y in (Yn - 0.03, Yf + 0.03):
        q = 1 if y > 0 else -1
        B('cr_door', (0.94, 0.07, 0.62), (-1.18, y, 0.55), lt, 0.03); B('cr_do', (1.46, 0.03, 0.66), (-1.42, y + q * 0.05, 0.55), body, 0.01); B('cr_sill', (0.94, 0.09, 0.045), (-1.18, y, 0.872), dk, 0.015); B('cr_arm', (0.44, 0.08, 0.05), (-1.06, y - q * 0.05, 0.62), dk, 0.02); B('cr_pock', (0.50, 0.03, 0.13), (-1.10, y - q * 0.045, 0.40), dk, 0.02)
        slab('cr_C', [(-1.62, y - q * 0.01, 0.84), (-2.02, y - q * 0.01, 0.84), (-1.78, y - q * 0.11, 1.39), (-1.52, y - q * 0.11, 1.39)], q * 0.035, lt); slab('cr_Co', [(-1.64, y + q * 0.035, 0.84), (-2.12, y + q * 0.035, 0.84), (-1.84, y - q * 0.065, 1.41), (-1.54, y - q * 0.065, 1.41)], q * 0.02, body, 0.008); B('cr_rock', (3.1, 0.10, 0.34), (-0.52, y + q * 0.01, 0.10), dk, 0.02); bar('cr_div', (-1.50, y, 0.88), (-1.45, y - q * 0.09, 1.36), 0.030, blk, coll, depth=0.03)
        B('cr_rail', (0.46, 0.06, 0.06), (-1.46, y - q * 0.10, 1.368), lt, 0.02); B('cr_q', (0.52, 0.12, 0.64), (-1.90, y, 0.56), lt, 0.03); C.cyl('cr_h', 0.010, 0.20, (-1.10, y - q * 0.115, 1.325), lt, coll, verts=16, rot=(0, math.pi / 2, 0))
    ys = np.linspace(-0.74, 0.74, 41); dish = lambda y, k: k * (math.exp(-((abs(y) - 0.40) / 0.17) ** 2)) - 0.045 * max(0, (abs(y) - 0.60) / 0.14) ** 2
    grid_mesh('cr_cu', [[(x, YC + y, z - dish(y, d)) for y in ys] for x, z, d in ((-0.93, 0.20, 0.0), (-0.905, 0.29, 0.005), (-0.96, 0.345, 0.015), (-1.15, 0.345, 0.030), (-1.36, 0.315, 0.030), (-1.45, 0.33, 0.01))], [crm], coll)
    grid_mesh('cr_bk', [[(x - dish(y, d), YC + y, z - 0.03 * max(0, (abs(y) - 0.60) / 0.14) ** 2) for y in ys] for x, z, d in ((-1.38, 0.30, 0.0), (-1.395, 0.42, 0.020), (-1.43, 0.60, 0.030), (-1.48, 0.80, 0.030), (-1.525, 0.92, 0.015), (-1.56, 0.955, 0.0), (-1.62, 0.955, 0.0))], [crm], coll)
    for y in (-0.41, 0.0, 0.41):
        B('cr_hr', (0.09, 0.25 if y else 0.19, 0.135 if y else 0.10), (-1.60, YC + y, 1.065 if y else 1.035), crm, 0.042, rot=(0, math.radians(-10), 0)); [C.cyl('cr_hp', 0.005, 0.08, (-1.595, YC + y + q, 0.975), M['cb_slv'], coll, verts=12) for q in (-0.055, 0.055)]
    B('cr_shelf', (0.46, W_ + 0.02, 0.03), (-1.86, YC, 0.925), dk, 0.012); B('cr_tg', (0.06, W_ + 0.06, 0.74), (-2.13, YC, 0.56), lt, 0.02); B('cr_tgo', (0.03, W_ + 0.14, 0.76), (-2.17, YC, 0.56), body, 0.01); B('cr_wb', (0.05, W_, 0.05), (-2.10, YC, 0.945), blk, 0.015); B('cr_wt', (0.10, W_ - 0.16, 0.05), (-1.68, YC, 1.372), lt, 0.018); B('cr_fl', (1.2, W_ + 0.1, 0.04), (-1.70, YC, -0.02), M['cb_fl'], 0.0)
    for y, q in ((Yn + 0.05, -1), (Yf - 0.05, 1)):
        bar('cr_ws', (-2.09, y, 0.93), (-1.68, y - q * 0.09, 1.38), 0.05, blk, coll, depth=0.05)
    grid_mesh('cr_roof', [[(x, y, z - 0.05 * (abs(y - YC) / (W_ / 2)) ** 3) for y in np.linspace(Yn + 0.06, Yf - 0.06, 9)] for x, z in ((-1.42, 1.405), (-1.55, 1.395), (-1.70, 1.375))], [lt], coll)


BLUE = (0.012, 0.085, 0.42)
def cab(stick=True, lever=True, floor=True, hb=None, hbg=None, hbc=(1.0, 0.13, 0.012), gp=None, gg=None, **k):
    """Part 1's cabin in blue (= the see-through blue car), with a real handbrake and gear lever"""
    b4 = set(bpy.data.objects); cabin(coll, **k); bs(bpy.data.materials['cb_body']).inputs['Base Color'].default_value = (*BLUE, 1)
    for o in set(bpy.data.objects) - b4:
        if o.name.startswith(('cb_gs', 'cb_gk')):
            bpy.data.objects.remove(o, do_unlink=True)
    if floor:
        fl = C.mat('cab_floor', (0.030, 0.030, 0.034), rough=0.95); C.box('cab_floor', (2.4, 2.7, 0.02), (-0.25, 0.45, -0.05), fl, coll); C.box('cab_wall', (0.02, 2.7, 0.72), (0.94, 0.45, 0.34), fl, coll)
    rear(); out = {}
    if lever:
        out['hb'] = hbrake(hb or (lambda f: 10.0), hbg or (lambda f: 0.0), hbc)
    if stick:
        out['gs'] = gear(gp or (lambda f: (0.0, 0.0)), gg or (lambda f: 0.0))
    return out


HBP = Vector((-0.27, 0.37, 0.505))
def hbrake(ang, glow=lambda f: 0.0, col=(1.0, 0.13, 0.012)):
    """handbrake lever: chrome stem, ribbed grip, thumb button, leather boot.  returns (point on the lever, its up vector, its direction) at frame f"""
    slv = C.mat('hb_chr', (0.72, 0.73, 0.75), rough=0.14, metal=1.0); lea = coal_lib.pbr('hb_boot', 'fabric_leather_01', scale=6.0, tint=(0.16, 0.16, 0.18), bump=0.8); m, p = glow_mat('hb_grip', (0.045, 0.045, 0.050), 0.0, rough=0.42, coat=0.35); p.inputs['Emission Color'].default_value = (*col, 1); r = new_empty('hb', coll, HBP); ob = []
    ob.append(lathe('hb_s', [(-0.03, 0), (-0.03, .0120), (0.074, .0120), (0.078, .0150), (0.086, .0150), (0.086, 0)], slv, coll))
    pr_ = [(0.084, 0), (0.084, .0150), (0.092, .0185)] + [(0.092 + .0032 * i, .0200 + .0016 * math.sin(math.pi * i / 44) - (.0011 if i % 4 in (0, 1) and 5 < i < 40 else 0)) for i in range(1, 45)] + [(0.238, .0180), (0.244, .0140), (0.245, 0)]; ob.append(lathe('hb_g', pr_, m, coll))
    ob.append(lathe('hb_r', [(0.240, .0100), (0.240, .0150), (0.247, .0150), (0.249, .0125), (0.249, .0095)], slv, coll)); ob.append(lathe('hb_b', [(0.240, 0), (0.240, .0088), (0.262, .0088), (0.2655, .0066), (0.267, 0)], slv, coll))
    for o in ob:
        o.rotation_euler = (0, 0, -math.pi / 2); o.parent = r
    V = []
    for i in range(15):                                                         # leather boot: folds from a rounded slot up to the stem
        t = i / 14; w = 0.0040 * math.sin(t * 25) * (1 - t * .6); V.append([(lerp(0.105 * _cs(a, .7) - .01, 0.016 * math.cos(a) + .062, t ** .8) + w * math.cos(a), lerp(0.046 * _cs(a - math.pi / 2, .7), 0.0155 * math.sin(a), t ** .7) + w * math.sin(a), lerp(-0.006, 0.030, t) + .012 * math.sin(math.pi * t)) for a in [2 * math.pi * j / 40 for j in range(40)]])
    bt = grid_mesh('hb_boot', V, [lea], coll, closed_u=True); be = new_empty('hb_be', coll, HBP); bt.parent = be; fr0 = [(HBP.x + 0.118 * _cs(a, .6) - .01, HBP.y + 0.057 * _cs(a - math.pi / 2, .6), HBP.z - 0.004) for a in [2 * math.pi * j / 48 for j in range(48)]]; tube('hb_frm', fr0, 0.0036, slv, coll, 3, cyc=True)
    for f in range(0, F + 2):
        a = math.radians(ang(f)); r.rotation_euler = (0, -a, 0); r.keyframe_insert('rotation_euler', frame=f); be.rotation_euler = (0, -a * 0.75 + math.radians(5), 0); be.keyframe_insert('rotation_euler', frame=f)
    keyed(p, 'Emission Strength', glow)

    def at_(f, d=0.165):
        a = math.radians(ang(f)); dr = Vector((math.cos(a), 0, math.sin(a))); up = Vector((-math.sin(a), 0, math.cos(a))); return HBP + dr * d, up, dr
    return at_


def _cs(a, e):
    c = math.cos(a); return abs(c) ** e * (1 if c > 0 else -1)


def knob_png():
    from PIL import Image, ImageDraw, ImageFont
    p = AS + 'knob.png'
    if os.path.exists(p):
        return p
    S = 1024; im = Image.new('RGB', (S, S), (6, 6, 7)); d = ImageDraw.Draw(im); ft = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 170); w = (235, 238, 242); xs, y0, y1 = (300, 512, 724), 372, 652
    for x in xs:
        d.line((x, y0, x, y1), fill=w, width=26)
    d.line((xs[0], 512, xs[2], 512), fill=w, width=26)
    for x, y, t in ((xs[0], y0 - 110, '1'), (xs[1], y0 - 110, '3'), (xs[2], y0 - 110, '5'), (xs[0], y1 + 110, '2'), (xs[1], y1 + 110, '4'), (xs[2], y1 + 110, 'R')):
        d.text((x, y), t, font=ft, fill=w, anchor='mm')
    im.save(p); return p


GSP = Vector((0.12, 0.37, 0.44))
def gear(pos, glow=lambda f: 0.0, col=(0.05, 0.75, 0.16)):
    """gear lever; pos(f) = knob offset (forward, left) in metres.  returns knob centre at frame f"""
    slv = C.mat('hb_chr', (0.72, 0.73, 0.75), rough=0.14, metal=1.0); lea = coal_lib.pbr('hb_boot', 'fabric_leather_01', scale=6.0, tint=(0.16, 0.16, 0.18), bump=0.8); m, p = glow_mat('gs_knob', (0.022, 0.022, 0.025), 0.0, rough=0.16, coat=1.0); p.inputs['Emission Color'].default_value = (*col, 1); r = new_empty('gs', coll, GSP); H = 0.185; ob = []
    ob.append(lathe('gs_st', [(0.0, 0), (0.0, .0070), (0.150, .0070), (0.150, 0)], slv, coll)); ob.append(lathe('gs_rg', [(0.146, .008), (0.146, .0135), (0.153, .0145), (0.158, .0135), (0.158, .008)], slv, coll))
    ob.append(lathe('gs_kn', [(0.156, 0), (0.156, .0120), (0.162, .0165), (0.170, .0225), (0.180, .0262), (0.190, .0270), (0.199, .0255), (0.2055, .0215), (0.2075, .0190), (0.2075, 0)], m, coll))
    for o in ob:
        o.rotation_euler = (math.pi / 2, 0, 0); o.parent = r
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); fc = bm.faces.new([bm.verts.new((.0186 * math.cos(2 * math.pi * k / 64), .0186 * math.sin(2 * math.pi * k / 64), 0.2080)) for k in range(64)])
    for l in fc.loops:                                                          # picture up = car forward (+X), picture right = driver's right (-Y)
        l[uvl].uv = (0.5 - l.vert.co.y / .0372, 0.5 + l.vert.co.x / .0372)
    me = bpy.data.meshes.new('gs_cap'); bm.to_mesh(me); bm.free(); me.materials.append(img_mat('gs_cap', knob_png(), emit=0.25, rough=0.2)); q = bpy.data.objects.new('gs_cap', me); coll.objects.link(q); q.parent = r
    V = [[((lerp(.062, .012, t ** .75) + .0042 * math.sin(t * 27) * (1 - .5 * t)) * math.cos(a) * 1.05, (lerp(.055, .012, t ** .75) + .0042 * math.sin(t * 27) * (1 - .5 * t)) * math.sin(a), lerp(.048, .128, t)) for a in [2 * math.pi * j / 40 for j in range(40)]] for t in [i / 18 for i in range(19)]]; bt = grid_mesh('gs_boot', V, [lea], coll, closed_u=True); bt.parent = r; tube('gs_frm', [(GSP.x + .070 * _cs(a, .7), GSP.y + .062 * _cs(a - math.pi / 2, .7), GSP.z + .052) for a in [2 * math.pi * j / 48 for j in range(48)]], .0036, slv, coll, 3, cyc=True)
    for f in range(0, F + 2):
        x, y = pos(f); r.rotation_euler = (-math.asin(y / H), math.asin(x / H), 0); r.keyframe_insert('rotation_euler', frame=f)
    keyed(p, 'Emission Strength', glow); return lambda f: GSP + Vector((pos(f)[0], pos(f)[1], math.sqrt(max(0, H * H - pos(f)[0] ** 2 - pos(f)[1] ** 2))))


# ---------------------------------------------------------------- dark-blue x-ray space with a moving road
def xspace(X, w=(0.022, 0.105, 0.21), half=1.75, z=0.0, e=1.0):
    """X(f) = metres driven; lane marks slide backwards under a parked car"""
    C.color_world(w, 1.0); fm = C.mat('xs_floor', (0.012, 0.050, 0.110), rough=0.16, coat=0.3); C.box('xs_f', (160, 160, .02), (0, 0, z - .012), fm, coll); lm = emit_mat('xs_l', (0.30, 0.72, 1.0), 0.9 * e); r = new_empty('xs', coll)
    for k in range(-14, 26):
        for y in (-half, half):
            o = C.box('xs_d', (1.9, .10, .004), (k * 3.6, y, z + .002), lm, coll); o.parent = r
    for f in range(-1, F + 3):
        r.location = (-X(f), 0, 0); r.keyframe_insert('location', frame=f)
    lin(r)


def ecol(m):
    """emission node of a material; a principled glow is swapped for a plain emission node first, so inputs 0 / 1 are always colour / strength"""
    e = [n for n in m.node_tree.nodes if n.type == 'EMISSION']
    if not e:
        nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]; c, k = tuple(p.inputs['Emission Color'].default_value), p.inputs['Emission Strength'].default_value; out = [n for n in nd if n.type == 'OUTPUT_MATERIAL'][0]; e = [nd.new('ShaderNodeEmission')]; e[0].inputs[0].default_value = c; e[0].inputs[1].default_value = k; ln.new(e[0].outputs[0], out.inputs[0])
    return e[0]


# ---------------------------------------------------------------- hands
def fingers(ch, side, ks, idx=None):
    """finger curl keyed at exact frames.  ks {frame: (curl, thumb)}; idx {frame: curl of the index finger} (else like the others)"""
    if not hasattr(ch, '_add'):
        ch._add = {}
    for a in '01234':
        for b in ('', '1', '2'):
            n = 'Bip01 %s Finger%s%s' % (side, a, b)
            if n not in ch.arm.pose.bones:
                continue
            src = idx if (idx and a == '1') else ks; d = ch._add.setdefault(n, {})
            for f, v in src.items():
                k = v if not isinstance(v, tuple) else (v[1] if a == '0' else v[0]); lag = {'1': 0, '2': 1, '3': 2, '4': 3, '0': 1}[a] if f > 1 else 0          # little finger closes last
                g = (25 if a == '0' else (62 if b == '' else 70 if b == '1' else 45)) * k; d[f + lag] = Euler([0, 0, math.radians(g)]).to_quaternion()


def lever_hand(at_, d=0.158, hov=lambda f: 0.0, jit=0.0, fd=(0.0, 0.93, -0.36), elbow=(-1.0, 0.55, -0.35), lift=0.031, reach=0.058):
    """left hand wrapped over the handbrake (palm down on it, thumb at the button); hov(f) = metres above the grip"""
    N = [hu.noise(31 + i, 6.0) for i in range(3)]

    def FD(f):
        _, up, dr = at_(f); return (Vector((0, 1, 0)) * fd[1] + up * fd[2] + dr * fd[0]).normalized()

    def T(f):
        p, up, dr = at_(f, d); return p + up * (lift + hov(f)) - FD(f) * reach + Vector((N[0](f), N[1](f), N[2](f))) * jit
    return T, FD, lambda f: -at_(f)[1], elbow


def tip_local(ch, side, finger):
    """real finger tip in the space of the last finger bone, read from the skin (the bone's own tail is 3 cm off in this rig)"""
    if not hasattr(ch, '_tip'):
        ch._tip = {}
    if (side, finger) not in ch._tip:
        n = 'Bip01 %s Finger%s2' % (side, finger); body = max(ch.meshes, key=lambda m: len(m.data.vertices)); gi = body.vertex_groups[n].index; Mi = ch.arm.data.bones[n].matrix_local.inverted() @ ch.arm.matrix_world.inverted() @ body.matrix_world
        P = [Mi @ v.co for v in body.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)]; m = max(p.x for p in P); k = 1 / ch.arm.matrix_world.to_scale().x; q = [p for p in P if p.x > m - 0.006 * k]; ch._tip[side, finger] = sum(q, Vector()) / len(q)
    return ch._tip[side, finger]


def tipof(ch, side, finger, f):
    """world position of the real finger tip (after everything is solved)"""
    bpy.context.scene.frame_set(f); return ch.arm.matrix_world @ (ch.arm.pose.bones['Bip01 %s Finger%s2' % (side, finger)].matrix @ tip_local(ch, side, finger))


# ---------------------------------------------------------------- somebody sits in the GLS
GDO = Vector((0.40, -0.41, 0.42))                       # cabin coordinates of Part 1 -> GLS car space (right-hand seat)
def gls_driver(G, role='employee', pose_=True):
    """seated driver in a suit, rides with the body (no hand solving: seen through the windscreen only)"""
    ch = person(coll, role, 'gdrv', (HX_, 0.0), 90, clip='m_sit_chair_idle_neutral_01', f_len=F, z=HZ_); ch.blinks(1, F, seed=8); chars.append(ch); bpy.context.view_layer.update()
    R_ = Matrix.Translation(GDO) @ Matrix.Translation((HX_, 0, 0.42)) @ Matrix.Rotation(math.radians(-LB), 4, 'Y') @ Matrix.Translation((-HX_, 0, -0.42)); M = R_ @ ch.arm.matrix_world; ch.arm.parent = G['susp']; ch.arm.matrix_parent_inverse = Matrix.Identity(4); ch.arm.matrix_world = G['susp'].matrix_world @ M
    return ch


def solid(R=None):
    """daylight version of the x-ray car's wheels and lamps: shaded, softly glowing instead of flat light"""
    for nm, c, em, e, r in (('xc_hot', (0.42, 0.010, 0.006), (1.0, 0.022, 0.006), 1.0, 0.50), ('xc_hot2', (0.62, 0.10, 0.05), (1.0, 0.05, 0.012), 0.9, 0.22), ('xc_front', (0.016, 0.085, 0.34), (0.02, 0.20, 0.9), 0.30, 0.55), ('xc_tail', (0.50, 0.004, 0.004), (1.0, 0.010, 0.004), 0.22, 0.12), ('xc_lamp', (0.85, 0.93, 1.0), (0.80, 0.93, 1.0), 1.0, 0.10)):
        m = bpy.data.materials.get(nm)
        if m:
            nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); p = nd.new('ShaderNodeBsdfPrincipled'); ln.new(p.outputs[0], out.inputs[0]); p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Emission Color'].default_value = (*em, 1); p.inputs['Emission Strength'].default_value = e; p.inputs['Roughness'].default_value = r; p.inputs['Coat Weight'].default_value = 0.5 if r < 0.3 else 0.0
    ecol(bpy.data.materials['xc_line']).inputs[0].default_value = (0.45, 0.80, 1.0, 1); ecol(bpy.data.materials['xc_line']).inputs[1].default_value = 0.95; return R


# ---------------------------------------------------------------- inside the GLS
def ride_gls(v=16.0, s0=-6.0, vv=1.85, yaw=lambda f: 0.0, sun=(-50, 0, -28), st=0.95, e_sun=4.2, span=(-45, 90)):
    """mountain rushing past the parked GLS (its origin = road surface under the middle of the car)"""
    box = {}
    if 'nos' in A:
        day(st, e_sun, sun); return None
    def mk():
        box['rd'] = ghat(coll, s0=s0 + span[0], s1=s0 + span[1])
    day_m(st, e_sun, sun); e = grab_new(mk); rd = box['rd']; e.rotation_mode = 'QUATERNION'; lq = None; N = hu.noise(12, 2.0)
    for f in range(-1, F + 3):
        s_ = s0 + v * f / 30; M = (Matrix.Translation(rd.p(s_, vv)) @ rd.frame(s_, yaw(f), 0.004 * N(f), 0.007 * N(f + 40)).to_4x4()).inverted(); l, q, _ = M.decompose()
        if lq is not None and lq.dot(q) < 0:
            q.negate()
        lq = q.copy(); e.location = l; e.rotation_quaternion = q; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)
    lin(e); return rd


def sym_png():
    from PIL import Image, ImageDraw, ImageFont
    p = AS + 'psym.png'
    if not os.path.exists(p):
        S = 1024; im = Image.new('RGB', (S, S), (0, 0, 0)); d = ImageDraw.Draw(im); w = (255, 255, 255); d.ellipse((190, 190, 834, 834), outline=w, width=58); d.text((516, 512), 'P', font=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 480), fill=w, anchor='mm'); d.arc((60, 60, 964, 964), 125, 235, fill=w, width=54); d.arc((60, 60, 964, 964), -55, 55, fill=w, width=54); im.save(p)
    return p


PSW, PSN = Vector((0.757, -0.622, 0.957)), Vector((-0.80, 0.05, 0.60)).normalized()     # P button: middle and facing direction (GLS car space)
def pswitch(press, on_, loc=PSW, n=PSN, k=1.0):
    """parking-brake button: black pod, chrome frame, silver rocker with the lit (P) sign and a red lamp"""
    n = Vector(n); v = (Vector((0, 0, 1)) - n * n.z).normalized(); u = v.cross(n); r = new_empty('psw', coll); r.matrix_world = Matrix.Translation(loc) @ Matrix((u, v, n)).transposed().to_4x4() @ Matrix.Diagonal((k, k, k, 1)); rk = new_empty('psw_r', coll); rk.parent = r
    blk = C.mat('ps_blk', (0.008, 0.008, 0.010), rough=0.12, coat=1.0); chr_ = C.mat('ps_chr', (0.80, 0.81, 0.83), rough=0.10, metal=1.0); slv = C.mat('ps_slv', (0.42, 0.43, 0.45), rough=0.32, metal=1.0); fc = C.mat('ps_fc', (0.012, 0.012, 0.014), rough=0.20, coat=0.7)
    def B(nm, s_, l, m, b, par):
        o = C.box(nm, s_, l, m, coll, bevel=b); o.parent = par; md = o.modifiers.get('Bevel'); [setattr(pl, 'use_smooth', True) for pl in o.data.polygons]; return o
    B('ps_base', (.082, .054, .040), (0, 0, -.0185), blk, .009, r); fr_ = tube('ps_fr', [(.040 * _cs(a, .45), .026 * _cs(a - math.pi / 2, .45), .0020) for a in [2 * math.pi * j / 64 for j in range(64)]], .0021, chr_, coll, 4, cyc=True); fr_.parent = r
    B('ps_rk', (.056, .032, .012), (0, -.0035, .0055), slv, .0040, rk); B('ps_rf', (.049, .0255, .004), (0, -.0035, .0105), fc, .0018, rk)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); f_ = bm.faces.new([bm.verts.new(q) for q in ((-.0105, -.014, .01265), (.0105, -.014, .01265), (.0105, .007, .01265), (-.0105, .007, .01265))])
    for lp, uv in zip(f_.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uvl].uv = uv
    me = bpy.data.meshes.new('ps_sy'); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new('ps_sy', me); coll.objects.link(q); q.parent = rk
    m = bpy.data.materials.new('ps_sym'); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); mx = nd.new('ShaderNodeMixShader'); tr = nd.new('ShaderNodeBsdfTransparent'); em = nd.new('ShaderNodeEmission'); im = nd.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(sym_png(), check_existing=True); im.image.colorspace_settings.name = 'Non-Color'; ln.new(im.outputs[0], mx.inputs[0]); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2]); ln.new(mx.outputs[0], out.inputs[0]); me.materials.append(m)
    led = emit_mat('ps_led', (1.0, 0.02, 0.008), 0.0); le = ecol(led); B('ps_l', (.020, .0034, .003), (0, .0180, .0020), led, .0012, r)
    keyed(em, 0, lambda f: tuple(lerp(a, b, on_(f)) for a, b in zip((0.80, 0.86, 0.95), (1.0, 0.025, 0.010)))); keyed(em, 1, lambda f: lerp(0.8, 2.6, on_(f))); keyed(le, 1, lambda f: 0.02 + 5.0 * on_(f))
    for f in range(0, F + 2):
        rk.location = (0, 0, -.0042 * press(f)); rk.rotation_euler = (math.radians(3.0) * press(f), 0, 0); rk.keyframe_insert('location', frame=f); rk.keyframe_insert('rotation_euler', frame=f)
    lp_ = C.point('ps_pl', tuple(Vector(loc) + n * .035 + v * .02), 0.0, color=(1, 0.05, 0.02), radius=0.01)
    for f in range(0, F + 2):
        lp_.data.energy = 0.10 * k * k * on_(f); lp_.data.keyframe_insert('energy', frame=f)
    return lambda f: Vector(loc) + n * (.0128 - .0042 * press(f)) * k - v * .0035 * k


def touch(ch, side, target, f_ref, OFF):
    """after the arm is solved: shift the wrist so that the index finger tip really lands on target(f_ref), then solve again"""
    run = RUN[ch.name, side]

    def fix():
        for _ in range(2):
            d = Vector(target(f_ref)) - tipof(ch, side, '1', f_ref); OFF[:] = [a + b for a, b in zip(OFF, d)]; run()
        print('TOUCH', ch.name, 'off', [round(x, 3) for x in OFF], 'left', [round(x, 4) for x in Vector(target(f_ref)) - tipof(ch, side, '1', f_ref)], 'thumb-index', [round(x, 4) for x in tipof(ch, side, '0', f_ref) - tipof(ch, side, '1', f_ref)])
    POST.append(fix)


def aim(ch, side, point, f_ref, box):
    """after the arm is solved: turn the hand until the straight index finger points exactly at point(f_ref).  box = {'q': Quaternion} used by FD / PN"""
    run = RUN[ch.name, side]; bn = lambda k: ch.arm.pose.bones['Bip01 %s Finger1%s' % (side, k)]; W = lambda v: ch.arm.matrix_world @ v

    def fix():
        for _ in range(4):
            b = tipof(ch, side, '1', f_ref); a = W(bn('').head); d = (b - a).normalized(); w = (Vector(point(f_ref)) - a).normalized(); box['q'] = d.rotation_difference(w) @ box['q']; run()
        b = tipof(ch, side, '1', f_ref); a = W(bn('').head); H_ = [a, W(bn('1').head), W(bn('2').head), b]; v = [(H_[i + 1] - H_[i]).normalized() for i in range(3)]
        print('TOUCH AIM', ch.name, 'off by deg', round(math.degrees((b - a).angle(Vector(point(f_ref)) - a)), 2), 'finger bends', [round(math.degrees(v[i].angle(v[i + 1])), 1) for i in (0, 1)], 'knuckle', [round(x, 3) for x in a], 'tip', [round(x, 3) for x in b])
    POST.append(fix)


GWC, GWR = Vector((0.598, -0.400, 1.185)), 0.186                                          # GLS steering wheel (right-hand drive), leaning 17 degrees
def gls_rim(a):
    """point on the rim, a = degrees clockwise from the top as the driver sees it"""
    q = math.radians(a); t = math.radians(17); return GWC + Vector((math.sin(t) * math.cos(q), 0, math.cos(t) * math.cos(q))) * GWR + Vector((0, -math.sin(q), 0)) * GWR


def no_head(ch, torso=True):
    """first-person view: hide head, neck and hair, keep shoulders, arms and legs"""
    for m in ch.meshes:
        if 'hair' in m.name.lower() and 'opacity' not in m.name.lower():
            m.hide_render = True; continue
        ix = {g.index for g in m.vertex_groups if g.name.startswith('Bip01') and any(q in g.name for q in ('Head', 'Neck', 'Jaw', 'Eye', 'Lip', 'Brow', 'Tongue', 'Cheek', 'Mouth', 'Nose', 'Ponytail', 'Face') + (('Spine', 'Clavicle') if torso else ()))}; vg = m.vertex_groups.new(name='nohead'); vg.add([v.index for v in m.data.vertices if sum(g.weight for g in v.groups if g.group in ix) > 0.35], 1.0, 'REPLACE'); md = m.modifiers.new('nh', 'MASK'); md.vertex_group = 'nohead'; md.invert_vertex_group = True
        for ps in [x for x in m.modifiers if x.type == 'PARTICLE_SYSTEM']:
            ps.show_render = False


def gls_person(G, role='employee', rh=None, lh=None, head=True, dx=0.0):
    """driver in a suit in the parked GLS, both hands solved"""
    ch = person(coll, role, 'gdrv', (HX_, 0.0), 90, clip='m_sit_chair_idle_neutral_01', f_len=F, z=HZ_); chars.append(ch); bpy.context.view_layer.update()
    ch.arm.matrix_world = Matrix.Translation(GDO + Vector((dx, 0, 0))) @ Matrix.Translation((HX_, 0, 0.42)) @ Matrix.Rotation(math.radians(-LB), 4, 'Y') @ Matrix.Translation((-HX_, 0, -0.42)) @ ch.arm.matrix_world; rb.pose_add(ch, 1, {'Head': (0, 0, 0)}, ramp=1); bpy.context.view_layer.update()
    for sd, sg, hx in (('L', 1, lh), ('R', -1, rh)):
        if hx is None:
            curl(ch, sd, 1.05); fd = Vector((0.66, -0.18 * sg, 0.72)).normalized(); pn = Vector((0.70, -0.30 * sg, -0.62)); pn = (pn - fd * pn.dot(fd)).normalized(); arm_solve(coll, ch, sd, (lambda f, sg=sg, fd=fd, pn=pn: gls_rim(-sg * 62) - fd * 0.090 - pn * 0.026), fd, pn, F, POST, elbow=(-0.2, 0.6 * sg, -1.0))
        else:
            fingers(ch, sd, hx['ks'], hx.get('idx')); arm_solve(coll, ch, sd, hx['T'], hx['FD'], hx['PN'], F, POST, elbow=hx['el']); RUN[ch.name, sd] = POST[-1]
    if not head:
        no_head(ch)
    return ch


# ---------------------------------------------------------------- cutaway parts
def pulse_mat(name, col, base=0.6, peak=14.0, n=2.0, w=0.16):
    """light pulses running along a tube (uv u = along); returns (material, offset input)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, lk = m.node_tree.nodes, m.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); em = nd.new('ShaderNodeEmission'); lk.new(em.outputs[0], out.inputs[0]); tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); lk.new(tc.outputs['UV'], sx.inputs[0]); mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = n; lk.new(sx.outputs[0], mu.inputs[0]); sb = nd.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; lk.new(mu.outputs[0], sb.inputs[0]); fr_ = nd.new('ShaderNodeMath'); fr_.operation = 'FRACT'; lk.new(sb.outputs[0], fr_.inputs[0]); pp = nd.new('ShaderNodeMath'); pp.operation = 'SUBTRACT'; pp.inputs[1].default_value = 0.5; lk.new(fr_.outputs[0], pp.inputs[0]); ab = nd.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; lk.new(pp.outputs[0], ab.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = w; mr.inputs[2].default_value = 0.0; mr.inputs[3].default_value = base; mr.inputs[4].default_value = peak; lk.new(ab.outputs[0], mr.inputs[0]); lk.new(mr.outputs[0], em.inputs[1]); em.inputs[0].default_value = (*col, 1); return m, sb.inputs[1], mr


def keyin(sock, nt, fn):
    for f in range(0, F + 2):
        sock.default_value = fn(f); sock.keyframe_insert('default_value', frame=f)
    lin(nt)


def spur(name, n, r, w, mt, coll_, helix=0.18, bore=0.012, web=True):
    """helical gear around y with real teeth"""
    bm = bmesh.new(); J = 6; prof = ((-.27, -.0068), (-.155, .0062), (.155, .0062), (.27, -.0068)); rg = []
    for j in range(J + 1):
        y = -w / 2 + w * j / J; e_ = .0012 if j in (0, J) else 0; rg.append([bm.verts.new(((r + dr - e_) * math.cos(q), y, (r + dr - e_) * math.sin(q))) for k in range(n) for da, dr in prof for q in [2 * math.pi * (k + da) / n + helix * (j / J - .5)]])
    N = len(rg[0])
    for a, b in zip(rg, rg[1:]):
        for k in range(N):
            f = bm.faces.new((a[k], a[(k + 1) % N], b[(k + 1) % N], b[k]))
    for row, sg in ((rg[0], -1), (rg[-1], 1)):
        y0 = sg * w / 2; prev = row; hx = helix * (0 if sg < 0 else 1) - helix * .5
        for rr, dy in ((r - .0125, 0), (r - .0150, -sg * .006 if web else 0), (bore + .020, -sg * .006 if web else 0), (bore + .017, sg * .003), (bore, sg * .003)):
            cur = [bm.verts.new((max(rr, .001) * math.cos(2 * math.pi * k / N + hx), y0 + dy, max(rr, .001) * math.sin(2 * math.pi * k / N + hx))) for k in range(N)]
            for k in range(N):
                bm.faces.new((prev[k], prev[(k + 1) % N], cur[(k + 1) % N], cur[k]))
            prev = cur
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mt); o = bpy.data.objects.new(name, me); coll_.objects.link(o); [setattr(pl, 'use_smooth', True) for pl in me.polygons]; md = o.modifiers.new('b', 'BEVEL'); md.width = .0007; md.segments = 2; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(40); md = o.modifiers.new('es', 'EDGE_SPLIT'); md.split_angle = math.radians(32); return o


# ---------------------------------------------------------------- ignition key
IGP, IGN = Vector((0.292, -0.140, 0.742)), Vector((-0.80, -0.52, 0.30)).normalized()
def ignition(th, lit, loc=IGP, n=IGN, swing=lambda f: 0.0):
    """column shroud, lock with a glowing ring and a key.  th(f) = key angle in degrees (0 = running), lit(f) = 1 engine on ... 0 off.
    returns (centre of the key head(f), side direction of the key(f), out direction)"""
    n = Vector(n); v = (Vector((0, 0, 1)) - n * n.z).normalized(); u = v.cross(n); pl = C.mat('ig_pl', (0.030, 0.032, 0.036), rough=0.42, coat=0.2); chr_ = C.mat('ps_chr', (0.80, 0.81, 0.83), rough=0.10, metal=1.0); blk = C.mat('ig_blk', (0.012, 0.012, 0.014), rough=0.28, coat=0.7); lea = coal_lib.pbr('ig_tag', 'fabric_leather_01', scale=14.0, tint=(1.1, 0.30, 0.16), bump=0.6)
    C.box('ig_sh', (0.235, 0.135, 0.125), (0.395, 0.0, 0.700), pl, coll, bevel=0.034, rot=(0, math.radians(28), 0)); base = Matrix((u, v, n)).transposed().to_4x4(); r = new_empty('ig', coll); r.matrix_world = Matrix.Translation(loc) @ base; k = new_empty('ig_k', coll); k.parent = r
    b = lathe('ig_b', [(-.110, .0265), (-.012, .0265), (-.004, .0255), (.0, .0235), (.0, .0215)], pl, coll); cr = lathe('ig_c', [(-.001, .0160), (.0022, .0160), (.0030, .0145), (.0030, .0125), (.0010, .0115), (.0010, 0)], chr_, coll); fc = lathe('ig_f', [(.0012, .0112), (.0024, .0106), (.0024, 0)], blk, coll)
    for o in (b, cr, fc):                                               # lathe turns around y: put its axis on the lock axis
        o.rotation_euler = (math.radians(90), 0, 0); o.parent = r
    em = emit_mat('ig_ring', (0.10, 1.0, 0.35), 2.0); e_ = ecol(em); keyed(e_, 0, lambda f: tuple(lerp(a, b, lit(f)) for a, b in zip((1.0, 0.020, 0.006), (0.08, 1.0, 0.32)))); keyed(e_, 1, lambda f: 2.3 + 2.4 * (1 - lit(f)) * (0.75 + 0.25 * math.sin(f * 0.6))); rg = torus('ig_rg', .0188, .0021, (0, 0, .0004), em, coll); rg.parent = r
    ob = [C.box('ig_bl', (.0026, .0095, .0260), (0, 0, .0120), chr_, coll, bevel=.0006), C.box('ig_h', (.0100, .0330, .0380), (0, 0, .0430), blk, coll, bevel=.0044), C.box('ig_hc', (.0106, .0210, .0060), (0, 0, .0262), chr_, coll, bevel=.0015)]
    for o in ob:
        o.parent = k
    for f in range(0, F + 2):
        k.rotation_euler = (0, 0, math.radians(th(f))); k.keyframe_insert('rotation_euler', frame=f)
    hd = lambda f, z=.0480: Vector(loc) + n * z; t_ = new_empty('ig_t', coll, hd(1, .062)); rr = torus('ig_kr', .0120, .0010, (0, 0, -.0105), chr_, coll); rr.rotation_euler = (math.radians(90), 0, math.radians(35)); tg = C.box('ig_tag', (.0042, .0240, .0480), (0, 0, -.0465), lea, coll, bevel=.0040); tg.rotation_euler = (0, 0, math.radians(35))
    for o in (rr, tg):
        o.parent = t_
    for f in range(0, F + 2):
        t_.rotation_euler = (swing(f), swing(f - 2) * 0.6, 0); t_.keyframe_insert('rotation_euler', frame=f)
    l = C.point('ig_l', tuple(Vector(loc) + n * .03 + v * .03), 0.0, color=(1, 0.05, 0.02), radius=0.012)
    for f in range(0, F + 2):
        l.data.energy = 0.22 * (1 - lit(f)); l.data.keyframe_insert('energy', frame=f)
    side = lambda f: (base.to_3x3() @ (Matrix.Rotation(math.radians(th(f)), 3, 'Z') @ Vector((1, 0, 0)))).normalized()
    return hd, side, n


# ---------------------------------------------------------------- seat belt
POST2 = []
def belt(ch, pts=None, w=0.047, col=(0.030, 0.031, 0.034), anchor=(-0.628, -0.330, 1.115), buckle=(-0.20, 0.235, 0.47)):
    """three-point belt lying on the evaluated body at frame 1, then skinned to the same bones (follows breathing and leaning)"""
    def build():
        sc = bpy.context.scene; sc.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); arm = ch.arm; body = max(ch.meshes, key=lambda m: len(m.data.vertices)); ev = body.evaluated_get(dg); me = ev.to_mesh(); W_ = ev.matrix_world; from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
        co = [W_ @ v.co for v in me.vertices]; bvh = BVHTree.FromPolygons(co, [tuple(p.vertices) for p in me.polygons]); S = arm.matrix_world @ arm.pose.bones['Bip01 R UpperArm'].head; SL = arm.matrix_world @ arm.pose.bones['Bip01 L UpperArm'].head; H_ = arm.matrix_world @ arm.pose.bones['Bip01 Pelvis'].head; print('BELT', body.name, len(co), 'shoulder', [round(x, 3) for x in S], [round(x, 3) for x in SL], 'pelvis', [round(x, 3) for x in H_], flush=True)
        bone = arm.pose.bones; Mi = {b.name: arm.matrix_world @ b.matrix @ b.bone.matrix_local.inverted() @ arm.matrix_world.inverted() for b in bone}
        kd = KDTree(len(body.data.vertices)); dgv = {}; ob2 = body.data.vertices
        # posed position of every original vertex from its own weights
        gn = {g.index: g.name for g in body.vertex_groups}; WT = []
        for v in ob2:
            ws = [(gn[g.group], g.weight) for g in v.groups if gn.get(g.group) in Mi and g.weight > 0]; t = sum(x for _, x in ws) or 1; ws = [(b, x / t) for b, x in ws]; WT.append(ws); p0 = body.matrix_world @ v.co; p = Vector((0, 0, 0))
            for b, x in ws:
                p += (Mi[b] @ p0) * x
            kd.insert(p if ws else p0, v.index)
        kd.balance(); path = []
        cy = (S.y + SL.y) / 2; a0 = Vector((0, S.y * 0.82 + cy * 0.18, S.z + 0.085)); a1 = Vector((0, cy + 0.150, H_.z + 0.045)); N_ = 40
        for i in range(N_ + 1):                                          # chest part: rays from the front
            u = i / N_; q = a0.lerp(a1, u); q.y += 0.018 * math.sin(math.pi * u); path.append(q)
        rows = []; dr = (a1 - a0).normalized(); sd = Vector((0, dr.z, -dr.y)).normalized(); path = [q for q in path if q.z < S.z + 0.035]
        for a_ in range(152, 24, -8):                                    # over the shoulder, back to front
            t_ = (152 - a_) / 128; lat = Vector((0, -1, 0)).lerp(sd, t_ ** 2).normalized(); row = []
            for j in range(5):
                k = (j / 4 - 0.5) * w; c_ = Vector((S.x - 0.012, path[0].y - 0.022 * (1 - t_), S.z + 0.002)) + lat * k; d_ = Vector((math.cos(math.radians(a_)), 0, math.sin(math.radians(a_)))); h = bvh.ray_cast(c_ + d_ * 0.145, -d_, 0.20); row.append(h[0] + d_ * 0.0045 if h[0] is not None else None)
            rows.append(row)
        nsh = len([r for r in rows if all(p is not None for p in r)])
        for q in path:
            row = []
            for j in range(5):
                k = (j / 4 - 0.5) * w; o = Vector((0.75, 0, 0)) + Vector((0, q.y, q.z)) + sd * k; h = bvh.ray_cast(o, Vector((-1, 0, 0)), 2.0); row.append(h[0])
            rows.append(row)
        good = [r for r in rows if all(p is not None for p in r)]; good = good[:nsh] + [r for r in good[nsh:] if max(p.x for p in r) < 0.16]; print('BELT rows', len(rows), len(good), 'x', round(good[0][2].x, 3), round(good[-1][2].x, 3), flush=True)
        for it in range(3):                                              # a belt is stretched: it bridges the folds of the shirt
            for i in range(nsh + 1, len(good) - 1):
                for j in range(5):
                    m_ = (good[i - 1][j].x + good[i + 1][j].x) / 2
                    if m_ > good[i][j].x:
                        good[i][j].x = lerp(good[i][j].x, m_, 0.8)
        for r in good[nsh:]:
            m_ = max(p.x for p in r)
            for p in r:
                p.x = lerp(p.x, m_, 0.6) + 0.0045
        th_ = 0.0022; m = bpy.data.materials.new('belt'); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = 0.62; p.inputs['Sheen Weight'].default_value = 0.25; tc = nd.new('ShaderNodeTexCoord'); wv = nd.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 26; ln.new(tc.outputs['UV'], wv.inputs[0]); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.0008; ln.new(wv.outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal'])

        def strip(name, R_, skin):
            bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); vs = [[bm.verts.new(p) for p in r] for r in R_]
            for i in range(len(vs) - 1):
                for j in range(4):
                    f_ = bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j])); f_.smooth = True
                    for lp, uv in zip(f_.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))):
                        lp[uvl].uv = (uv[0] / 4 * 0.35, uv[1] / 4 * 0.5)
            me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free(); me_.materials.append(m); o = bpy.data.objects.new(name, me_); coll.objects.link(o)
            if skin:
                gr = {}
                for v in me_.vertices:
                    q = v.co.copy(); acc = {}
                    for _, ix, d in kd.find_n(q, 6):
                        for b, x in WT[ix]:
                            acc[b] = acc.get(b, 0) + x / (d + 0.004)
                    acc = {b: x for b, x in acc.items() if not any(z in b for z in ('Arm', 'Hand', 'Finger', 'Forearm', 'Calf'))} or acc; t = sum(acc.values()); M_ = None
                    for b, x in acc.items():
                        M_ = Mi[b] * (x / t) if M_ is None else M_ + Mi[b] * (x / t); g = gr.get(b) or gr.setdefault(b, o.vertex_groups.new(name=b)); g.add([v.index], x / t, 'REPLACE')
                    v.co = M_.inverted() @ q
                md = o.modifiers.new('arm', 'ARMATURE'); md.object = arm
            md = o.modifiers.new('so', 'SOLIDIFY'); md.thickness = th_; md.offset = 1.0; md = o.modifiers.new('ss', 'SUBSURF'); md.levels = 1; md.render_levels = 1; return o
        strip('belt_c', good, True); top, bot = good[0], good[-1]; an, bk = Vector(anchor), Vector(buckle)
        def link(a_row, b_c, b_dir, n_=14, sag=0.0):                     # free piece from the body to a fixed point
            R_ = []
            for i in range(n_ + 1):
                u = i / n_; R_.append([a_row[j].lerp(b_c + b_dir * ((j / 4 - .5) * w), u) + Vector((0, 0, sag * math.sin(math.pi * u))) for j in range(5)])
            return R_
        sl = Vector((0.80, 0, 0.60)); bi = Vector((0.60, 0, -0.80)); strip('belt_u', link(top, an, sl), False); strip('belt_d', [[an.lerp(Vector((-0.60, -0.383, 0.868)), u) + sl.lerp(Vector((1, 0, 0)), min(1, u * 2)).normalized() * ((j / 4 - .5) * w) + Vector((0, -0.004, 0)) for j in range(5)] for u in [i / 10 for i in range(11)]], False); strip('belt_b', link(bot, bk, sd, 8), False)
        lap = []
        for i in range(25):                                              # lap strap in the crease of the hips
            y = lerp(cy + 0.185, cy - 0.190, i / 24); row = []
            for j in range(5):
                a_ = math.radians(38 + 17 * (j / 4 - .5) * 2); c_ = Vector((H_.x + 0.02, y, H_.z + 0.035)); d_ = Vector((math.cos(a_), 0, math.sin(a_))); h = bvh.ray_cast(c_ + d_ * 0.40, -d_, 0.45); row.append(h[0] + d_ * 0.005 if h[0] is not None else None)
            if all(p is not None for p in row):
                lap.append(row)
        print('BELT lap', len(lap), flush=True)
        if len(lap) > 6:
            strip('belt_l', lap, True); strip('belt_m', link(lap[0], bk, Vector((0.55, 0, 0.84)), 6), False)
        bkm = C.mat('belt_bkm', (.02, .02, .022), rough=.4); tube('belt_dr', [tuple(an + Vector((0, -.001, 0)) + sl * (.031 * math.copysign(abs(math.cos(g)) ** .45, math.cos(g))) + bi * (.012 * math.copysign(abs(math.sin(g)) ** .45, math.sin(g)))) for g in np.linspace(0, 2 * math.pi, 28, endpoint=False)], .0050, bkm, coll, cyc=True); C.cyl('belt_db', .019, .026, tuple(an - bi * .032 + Vector((0, -.010, 0))), bkm, coll, verts=32, rot=(math.pi / 2, 0, 0)); C.box('belt_bk', (.030, .022, .070), bk + Vector((0, .004, -.02)), C.mat('belt_bkm', (.02, .02, .022), rough=.4), coll, bevel=.005); C.box('belt_br', (.020, .012, .010), bk + Vector((0, -.004, .017)), C.mat('belt_brm', (.55, .012, .01), rough=.4), coll, bevel=.002); ev.to_mesh_clear()
    POST2.append(build)
