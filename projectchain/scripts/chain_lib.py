"""3dhub 'train ki chain' reel: sleeper-coach interior, alarm chain, brake pipe, valve, brake block, cab, samosas.
Generic Indian-style coach, no real branding.  Interior space: x along the train, floor z=0, window wall y=-1.5, aisle y 0.35..0.95."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projecttrain/scripts')
from train_lib import *
import train_lib
from atm_lib import img_mat, quad
import numpy as np
P = '/home/user/projectchain'; OUT = P + '/renders/frames'; AS = P + '/assets/'
CYAN = (0.02, 0.36, 1.0); BAY = 1.86; WY = -1.5; HX, HZ = 0.0, 1.66          # handle centre
CH = 2.52                                                                     # ceiling height


def setup_ch(res=0.6, spp=12, exp=0.0, frame_end=300):
    s = setup_t(res=res, spp=spp, exp=exp, frame_end=frame_end); s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 24
    s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.35
    return s


def new_empty(name, coll, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); coll.objects.link(e); e.location = loc; return e


def key(o, f, loc=None, rot=None, sc=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if sc is not None:
        o.scale = sc; o.keyframe_insert('scale', frame=f)


def lin(o):
    set_interp(o, 'LINEAR')


def grab_new(fn):
    """run fn() and parent every new top-level object to one empty -> movable scenery"""
    old = set(bpy.data.objects); fn(); coll = bpy.context.scene.collection
    e = new_empty('mover', coll)
    for o in [o for o in bpy.data.objects if o not in old and o is not e and o.parent is None and o.type != 'LIGHT']:
        o.parent = e
    return e


def scroll(e, F, v, z=None):
    """scenery moves backwards at v m/s"""
    for f in (1, F):
        e.location.x = -v * (f - 1) / 30; e.keyframe_insert('location', index=0, frame=f)
    lin(e)


def imats():
    return dict(wall=C.mat('i_wall', (0.66, 0.60, 0.47), rough=0.42), wall2=C.mat('i_wall2', (0.42, 0.50, 0.52), rough=0.42), ceil=C.mat('i_ceil', (0.78, 0.77, 0.72), rough=0.5),
                floor=pbr_floor(), blue=C.mat('i_berth', (0.018, 0.075, 0.27), rough=0.42, coat=0.15), steel=C.mat('i_steel', (0.52, 0.52, 0.53), rough=0.3, metal=0.95),
                red=C.mat('i_red', (0.66, 0.015, 0.012), rough=0.32, coat=0.4), dark=C.mat('i_dark', (0.03, 0.03, 0.032), rough=0.6), brass=C.mat('i_brass', (0.72, 0.46, 0.14), rough=0.28, metal=1.0),
                iron=C.mat('i_iron', (0.10, 0.10, 0.105), rough=0.5, metal=0.7), light=emit_mat('i_tube', (1.0, 0.95, 0.86), 5.0))


def pbr_floor():
    try:
        return coal_lib.pbr('i_floor', 'metal_plate', scale=1.2, tint=(0.55, 0.42, 0.34), bump=0.25)
    except Exception as e:
        print('FLOOR', e); return C.mat('i_floor', (0.20, 0.15, 0.12), rough=0.55)


def plate_png():
    """the notice that sits over the chain"""
    from PIL import Image, ImageDraw, ImageFont
    p = AS + 'notice.png'
    if os.path.exists(p):
        return p
    import glob
    ft = lambda n, s: ImageFont.truetype('/usr/share/fonts/opentype/inter/' + n, s)
    im = Image.new('RGB', (1200, 520), (176, 14, 12)); d = ImageDraw.Draw(im); d.rectangle((16, 16, 1183, 503), outline=(250, 245, 235), width=9)
    d.text((600, 92), 'ALARM CHAIN', font=ft('InterDisplay-Black.otf', 108), fill=(255, 255, 250), anchor='mm')
    d.text((600, 208), 'TO STOP TRAIN  PULL CHAIN', font=ft('InterDisplay-Black.otf', 72), fill=(255, 226, 60), anchor='mm')
    d.line((60, 268, 1140, 268), fill=(250, 245, 235), width=5)
    for k, t in enumerate(('MISUSE: FINE UP TO RS 1000', 'AND / OR JAIL UP TO 1 YEAR')):
        d.text((600, 328 + k * 88), t, font=ft('InterDisplay-Black.otf', 66), fill=(255, 255, 250), anchor='mm')
    im.save(p); return p


def alarm(coll, I, x=HX, y=WY + 0.10, z=HZ, notice=True):
    """steel box, short chain and red pull handle.  Returns the handle root (drop its z to pull)."""
    C.box('al_back', (0.30, 0.02, 0.17), (x, WY + 0.045, z + 0.205), I['steel'], coll, bevel=0.006); C.box('al_box', (0.17, 0.10, 0.12), (x, WY + 0.09, z + 0.205), I['red'], coll, bevel=0.012)
    for sx in (-1, 1):
        for sz in (-1, 1):
            C.cyl('al_b', 0.007, 0.01, (x + sx * 0.13, WY + 0.058, z + 0.205 + sz * 0.065), I['iron'], coll, verts=12, rot=(math.pi / 2, 0, 0))
    C.cyl('al_col', 0.021, 0.03, (x, y, z + 0.135), I['steel'], coll, verts=20)
    r = new_empty('al_root', coll, (x, y, z)); ob = []
    for k in range(7):
        ob.append(torus('al_l%d' % k, 0.0125, 0.0034, (0, 0, 0.060 + k * 0.0205), I['steel'], coll, rot=(math.pi / 2, 0, math.pi / 2 * (k % 2)), sc=(0.8, 1.2, 1)))
    ob.append(torus('al_eye', 0.017, 0.006, (0, 0, 0.040), I['red'], coll, rot=(math.pi / 2, 0, 0)))
    ob.append(bar('al_a1', (-0.066, 0, -0.006), (-0.010, 0, 0.028), 0.0125, I['red'], coll)); ob.append(bar('al_a2', (0.066, 0, -0.006), (0.010, 0, 0.028), 0.0125, I['red'], coll))
    ob.append(C.cyl('al_h', 0.0125, 0.150, (0, 0, -0.012), I['red'], coll, verts=24, rot=(0, math.pi / 2, 0)))
    for o in ob:
        o.parent = r
    if notice:
        C.box('al_nb', (0.47, 0.010, 0.212), (x, WY + 0.032, z + 0.405), I['steel'], coll, bevel=0.004)
        quad('al_n', 0.455, 0.197, (x, WY + 0.0385, z + 0.405), img_mat('notice', plate_png(), rough=0.35, coat=0.3), coll, rot=(math.pi / 2, 0, math.pi))
    return r


def interior(coll, I, bays=(-1, 0, 1), side=True, lights=True, handle=True, near_side=True):
    """open sleeper bays; bay k is centred on x = k*BAY.  window wall y=-1.5, facing benches along y"""
    X0, X1 = (min(bays) - 0.5) * BAY, (max(bays) + 0.5) * BAY; L = X1 - X0; cx = (X0 + X1) / 2; b = lambda n, s, l, m, bev=0.0, **k: C.box(n, s, l, m, coll, bevel=bev, **k)
    b('fl', (L, 3.0, 0.05), (cx, 0, -0.025), I['floor']); b('ce', (L, 2.4, 0.04), (cx, 0, CH + 0.02), I['ceil'])
    for sy in (-1, 1):
        o = b('cov', (L, 0.46, 0.03), (cx, sy * 1.36, CH - 0.12), I['ceil']); o.rotation_euler = (-sy * math.radians(38), 0, 0)
    for k in bays:
        x = k * BAY
        for sy, w in ((-1, 0.98), (1, 0.98)):                 # window walls: panel below, above and between
            if sy == 1 and not near_side:
                continue
            y = sy * 1.52
            b('wb', (BAY, 0.05, 0.82), (x, y, 0.41), I['wall2']); b('wt', (BAY, 0.05, 0.92), (x, y, 1.86), I['wall'])
            for sx in (-1, 1):
                b('wm', ((BAY - w) / 2, 0.05, 0.60), (x + sx * (BAY + w) / 4, y, 1.11), I['wall'])
                b('wfv', (0.035, 0.07, 0.62), (x + sx * w / 2, y, 1.11), I['steel'], 0.004)
            b('wfh', (w, 0.08, 0.035), (x, y, 0.815), I['steel'], 0.004); b('wfh', (w, 0.07, 0.035), (x, y, 1.405), I['steel'], 0.004)
            for q in range(4):
                C.cyl('wbar', 0.006, w, (x, y - sy * 0.0 + sy * 0.03, 0.93 + q * 0.12), I['steel'], coll, verts=8, rot=(0, math.pi / 2, 0))
        for sx in (-1, 1):                                    # partition + facing berths
            px = x + sx * BAY / 2
            if sx == 1 or k == min(bays):
                b('pt', (0.03, 1.86, CH), (px, -0.57, CH / 2), I['wall'], 0.004); C.cyl('pole', 0.017, CH, (px, 0.38, CH / 2), I['steel'], coll, verts=16)
            s_ = px - sx * 0.30
            b('b1', (0.56, 1.80, 0.09), (s_, -0.58, 0.43), I['blue'], 0.03); b('b1f', (0.56, 1.82, 0.025), (s_, -0.58, 0.372), I['steel'], 0.004); b('bk', (0.06, 1.78, 0.52), (px - sx * 0.05, -0.58, 0.80), I['blue'], 0.028)
            b('b3', (0.56, 1.80, 0.07), (s_, -0.58, 1.78), I['blue'], 0.026); b('b3f', (0.57, 1.82, 0.022), (s_, -0.58, 1.735), I['steel'], 0.004)
            for yy in (-1.30, 0.20):
                bar('bch', (px - sx * 0.55, yy, 1.76), (px - sx * 0.05, yy, 2.26), 0.012, I['steel'], coll)
        if side:
            b('sb1', (BAY - 0.1, 0.50, 0.09), (x, 1.24, 0.43), I['blue'], 0.03); b('sb3', (BAY - 0.1, 0.50, 0.07), (x, 1.24, 1.72), I['blue'], 0.026)
        fan = C.cyl('fanm', 0.045, 0.10, (x, -0.15, CH - 0.06), I['iron'], coll, verts=20)
        for q in range(3):
            fb = b('fanb', (0.17, 0.05, 0.004), (0, 0, 0), I['steel']); fb.location = (x + 0.10 * math.cos(q * 2.094), -0.15 + 0.10 * math.sin(q * 2.094), CH - 0.12); fb.rotation_euler = (0.3, 0, q * 2.094)
        torus('fang', 0.20, 0.005, (x, -0.15, CH - 0.12), I['steel'], coll)
        if lights:
            b('tube', (0.62, 0.05, 0.03), (x, 0.62, CH - 0.02), I['light'], 0.01); C.area('tl%d' % k, (x, 0.60, CH - 0.06), 0.7, 26, color=(1.0, 0.94, 0.85), target=(x, 0.2, 0))
    return alarm(coll, I) if handle else None


def outside(coll, F, v=16.0, platform=False):
    """daylight + scenery passing outside the window (coach floor sits 1.2 m above the rail)"""
    daylight(1.0, rot=100, sun=3.4, sun_rot=(50, 0, -30))
    M = mats()
    def mk():
        if platform:
            C.box('pf', (40, 7, 1.0), (0, -5.6, -0.86), coal_lib.concrete_mat('pfc'), coll); C.box('pfy', (40, 0.16, 0.012), (0, -2.35, -0.355), M['yel'], coll)
        else:
            fields(coll, trees=30, near_y=8, both=True, grass=False, xr=(-30, 70))
    e = grab_new(mk)
    if not platform:
        e.location.z = -1.2; scroll(e, F, v)
    return e


# ---------------------------------------------------------------- hands
FING = [('Finger%s%s' % (a, b)) for a in '01234' for b in ('', '1', '2')]
def curl(ch, side, k=1.0, f=1, ramp=1, thumb=0.6):
    """close the fingers into a grip (rotation about the finger's own bend axis)"""
    r = {}
    for a in '01234':
        for b in ('', '1', '2'):
            n = '%s Finger%s%s' % (side, a, b)
            if 'Bip01 ' + n in ch.arm.pose.bones:
                g = (thumb * 25 if a == '0' else (62 if b == '' else 70 if b == '1' else 45)) * k; r[n] = (0, 0, g)
    rb.pose_add(ch, f, r, ramp=ramp); return list(r)


def _basis(f, n):
    """rotation whose columns are finger direction, palm normal and their cross product"""
    f = Vector(f).normalized(); n = Vector(n); n = (n - f * n.dot(f)).normalized(); c = f.cross(n); return Matrix((f, n, c)).transposed()


def arm_solve(coll, ch, side, T, FD=(0, -0.30, 0.95), PN=(0, -0.95, -0.30), F=1, POST=None, elbow=None, twist=0.5):
    """Exact two-bone arm: wrist on T(f), fingers along FD, palm facing PN (constants or functions of the frame).
    World rotations go to three empties; Copy Rotation constraints put them on top of the mocap."""
    call = lambda v, f: Vector(v(f) if callable(v) else v); arm = ch.arm; N = ['Bip01 %s %s' % (side, b) for b in ('UpperArm', 'Forearm', 'Hand')]; pb = [arm.pose.bones[n] for n in N]; db = [arm.data.bones[n] for n in N]
    loc = lambda i, bone: (db[i].matrix_local.inverted() @ arm.data.bones['Bip01 %s %s' % (side, bone)].head_local)
    dl = [loc(0, 'Forearm'), loc(1, 'Hand')]; k1, k4, k2, th = [loc(2, b) for b in ('Finger1', 'Finger4', 'Finger2', 'Finger01')]; fl = (k1 + k4 + k2) / 3; nl = fl.cross(k4 - k1); nl = nl if nl.dot(th) > 0 else -nl; HB = _basis(fl, nl)
    em = [new_empty('as_%s_%s%d' % (ch.name, side, i), coll) for i in range(3)]; cs = []
    for p, e in zip(pb, em):
        e.rotation_mode = 'QUATERNION'; c = p.constraints.new('COPY_ROTATION'); c.target = e; c.target_space = 'WORLD'; c.owner_space = 'WORLD'; cs.append(c)

    def run():
        sc = bpy.context.scene; W_ = arm.matrix_world; worst = 0; last = [None] * 3
        for c in cs:
            c.mute = True
        dat = []
        for f in range(1, F + 1):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ae = arm.evaluated_get(dg); mw = [ae.matrix_world @ ae.pose.bones[n].matrix for n in N]; dat.append([m.copy() for m in mw])
        a = (dat[0][1].translation - dat[0][0].translation).length; b = (dat[0][2].translation - dat[0][1].translation).length
        for f, mw in enumerate(dat, 1):
            S = mw[0].translation; t = call(T, f); v = t - S; d = v.length
            if d > (a + b) * 0.995:
                worst = max(worst, d - (a + b) * 0.995); d = (a + b) * 0.995; t = S + v.normalized() * d
            u = (t - S).normalized(); x = (a * a - b * b + d * d) / (2 * d); h = math.sqrt(max(0, a * a - x * x)); hint = call(elbow, f) if elbow is not None else Vector((0, 0, -1)); hint = hint - u * hint.dot(u); E = S + u * x + hint.normalized() * h
            q = [m.to_quaternion() for m in mw]; r0 = (q[0] @ dl[0]).rotation_difference(E - S) @ q[0]; r1 = r0 @ (q[0].inverted() @ q[1]); r1 = (r1 @ dl[1]).rotation_difference(t - E) @ r1
            r2 = (_basis(call(FD, f), call(PN, f)) @ HB.inverted()).to_quaternion(); rel = r2 @ (r1 @ (q[1].inverted() @ q[2])).inverted(); ax = (t - E).normalized(); w = 2 * math.atan2(Vector((rel.x, rel.y, rel.z)).dot(ax), rel.w); w = (w + math.pi) % (2 * math.pi) - math.pi      # share the wrist twist with the forearm
            r1 = Matrix.Rotation(w * twist, 3, ax).to_quaternion() @ r1
            for i, r in enumerate((r0, r1, r2)):
                if last[i] is not None and last[i].dot(r) < 0:
                    r.negate()
                last[i] = r.copy(); em[i].rotation_quaternion = r; em[i].keyframe_insert('rotation_quaternion', frame=f)
        for c in cs:
            c.mute = False
        [lin(e) for e in em]; f = max(1, F // 2); sc.frame_set(f); e_ = ch.bone_world('Bip01 %s Hand' % side, f) - call(T, f); print('ARM', ch.name, side, 'len', round(a + b, 3), 'short by', round(worst, 3), 'err', [round(x, 3) for x in e_])
    POST.append(run); return em


GF, GP = Vector((0.0, -0.26, 0.97)).normalized(), Vector((0.0, -0.97, -0.26)).normalized()      # overhead grip: fingers up and over the bar, palm to the wall
def grip(p):
    """wrist position that puts a bar at p into the closed hand"""
    return Vector(p) - GF * 0.088 - GP * 0.024


# ---------------------------------------------------------------- air
def puff_mat(name='puff', col=(0.62, 0.90, 1.0), e=2.2):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear()
    out = nd.new('ShaderNodeOutputMaterial'); mix = nd.new('ShaderNodeMixShader'); tr = nd.new('ShaderNodeBsdfTransparent'); em = nd.new('ShaderNodeEmission'); em.inputs[0].default_value = tuple(col) + (1,); em.inputs[1].default_value = e
    tc = nd.new('ShaderNodeTexCoord'); vl = nd.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'; sb = nd.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = (0.5, 0.5, 0)
    ln.new(tc.outputs['UV'], sb.inputs[0]); ln.new(sb.outputs[0], vl.inputs[0])
    fa = nd.new('ShaderNodeMapRange'); fa.interpolation_type = 'SMOOTHSTEP'; fa.inputs[1].default_value = 0.5; fa.inputs[2].default_value = 0.0; ln.new(vl.outputs['Value'], fa.inputs[0])
    oi = nd.new('ShaderNodeObjectInfo'); ns = nd.new('ShaderNodeTexNoise'); ns.noise_dimensions = '4D'; ns.inputs['Scale'].default_value = 3.2; ns.inputs['Detail'].default_value = 5; ln.new(tc.outputs['UV'], ns.inputs['Vector'])
    w = nd.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = 40; ln.new(oi.outputs['Random'], w.inputs[0]); ln.new(w.outputs[0], ns.inputs['W'])
    nr = nd.new('ShaderNodeMapRange'); nr.inputs[1].default_value = 0.35; nr.inputs[2].default_value = 0.70; ln.new(ns.outputs[0], nr.inputs[0])
    a = nd.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; ln.new(fa.outputs[0], a.inputs[0]); ln.new(nr.outputs[0], a.inputs[1]); b = nd.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; b.use_clamp = True; ln.new(a.outputs[0], b.inputs[0]); ln.new(oi.outputs['Alpha'], b.inputs[1])
    ln.new(b.outputs[0], mix.inputs[0]); ln.new(tr.outputs[0], mix.inputs[1]); ln.new(em.outputs[0], mix.inputs[2]); ln.new(mix.outputs[0], out.inputs[0]); return m


def jet(coll, cam, p0, d, f0, f1, F, n=70, v=2.6, spread=0.22, s0=0.05, s1=0.55, life=20, alpha=0.75, seed=2, decay=True):
    """billboard air jet from p0 along d"""
    rnd = random.Random(seed); m = puff_mat(); d = Vector(d).normalized()
    for i in range(n):
        f_ = f0 + (f1 - f0) * i / n; q = C.plane('pf%d_%d' % (seed, i), 1, 1, (0, 0, -40), m, coll); c = q.constraints.new('COPY_ROTATION'); c.target = cam
        q.visible_shadow = False; k = 1 - 0.55 * (i / n) if decay else 1.0
        dv = (d + Vector([rnd.uniform(-1, 1) * spread for _ in range(3)])).normalized() * v * k * rnd.uniform(0.7, 1.25)
        for j in range(0, life + 1, 2):
            t = j / 30; u = j / life; f = f_ + j
            q.location = Vector(p0) + dv * (t / (1 + 1.2 * t)) + Vector((0, 0, 0.18 * t * t)); q.keyframe_insert('location', frame=f)
            z = s0 + (s1 - s0) * u ** 0.75; q.scale = (z, z, z); q.keyframe_insert('scale', frame=f)
            q.color = (1, 1, 1, alpha * k * min(1, j / 2 + 0.4) * (1 - u) ** 1.2); q.keyframe_insert('color', frame=f)
        if f_ >= 1:
            q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) - 1)
        q.hide_render = False; q.keyframe_insert('hide_render', frame=int(math.ceil(f_))); q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) + life + 1)
        lin(q)


def glow_tube_mat(name, col=CYAN, e=3.0, alpha=0.35):
    """x-ray pipe skin: bright rim, see-through centre"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear()
    out = nd.new('ShaderNodeOutputMaterial'); mix = nd.new('ShaderNodeMixShader'); tr = nd.new('ShaderNodeBsdfTransparent'); em = nd.new('ShaderNodeEmission'); em.name = 'EM'; em.inputs[0].default_value = tuple(col) + (1,); em.inputs[1].default_value = e
    lw = nd.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.45; mr = nd.new('ShaderNodeMapRange'); mr.inputs[3].default_value = alpha; mr.inputs[4].default_value = 1.0; ln.new(lw.outputs['Facing'], mr.inputs[0])
    ln.new(mr.outputs[0], mix.inputs[0]); ln.new(tr.outputs[0], mix.inputs[1]); ln.new(em.outputs[0], mix.inputs[2]); ln.new(mix.outputs[0], out.inputs[0]); return m


def xpipe(name, coll, pts, r, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = tuple(p) + (1,)
    cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True; o = bpy.data.objects.new(name, cu); o.data.materials.append(m); coll.objects.link(o); return o


def hose_pts(x0, x1, y, z, sag=0.30, n=14):
    return [(x0 + (x1 - x0) * i / n, y, z - sag * math.sin(math.pi * i / n) ** 0.8) for i in range(n + 1)]


# ---------------------------------------------------------------- wheel + brake block
def lathe(name, prof, m, coll, n=96):
    """prof: (axial y, radius) -> solid of revolution about y"""
    bm = bmesh.new(); rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / n), y, r * math.sin(2 * math.pi * k / n))) for k in range(n)] for y, r in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            f = bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])); f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    md = o.modifiers.new('es', 'EDGE_SPLIT'); md.split_angle = math.radians(38); return o


R_W = 0.4575
def wheel_hd(coll, I, x=0.0, y=-0.80):
    st = C.mat('w_steel', (0.30, 0.29, 0.28), rough=0.42, metal=0.9); tr = C.mat('w_tread', (0.72, 0.71, 0.70), rough=0.16, metal=1.0); r = new_empty('wh', coll, (x, y, R_W))
    # outer face toward -y; flange toward +y (inside of the track)
    ob = [lathe('w_rim', [(-0.065, 0.395), (-0.065, R_W - 0.004), (-0.060, R_W)], st, coll), lathe('w_tr', [(-0.060, R_W), (0.040, R_W + 0.003)], tr, coll), lathe('w_fl', [(0.040, R_W + 0.003), (0.052, 0.484), (0.066, 0.486), (0.072, 0.476), (0.072, 0.395)], st, coll),
          lathe('w_web', [(-0.065, 0.395), (-0.030, 0.375), (-0.004, 0.30), (-0.006, 0.20), (-0.060, 0.135), (-0.085, 0.130), (-0.085, 0.085), (-0.10, 0.08), (-0.10, 0.0)], st, coll)]
    for k in range(8):
        a = k * math.pi / 4; ob.append(C.cyl('w_bolt', 0.016, 0.03, (0.105 * math.cos(a), -0.092, 0.105 * math.sin(a)), I['steel'], coll, verts=6, rot=(math.pi / 2, 0, 0)))
    for k in range(3):
        a = k * 2.094 + 0.3; ob.append(C.cyl('w_hole', 0.036, 0.02, (0.255 * math.cos(a), -0.012, 0.255 * math.sin(a)), I['dark'], coll, verts=28, rot=(math.pi / 2, 0, 0)))
    ob.append(C.box('w_mark', (0.012, 0.004, 0.07), (0, -0.067, 0.425), M_('w_y', (0.9, 0.7, 0.05)), coll))
    for o in ob:
        o.parent = r
    return r


def M_(n, c, rough=0.5):
    return C.mat(n, c, rough=rough)


def brake_block(coll, I, x=0.0, y=-0.80, side=1, a0=-24, a1=26):
    """curved cast block + head + hanger, contact radius = wheel tread.  Root x offset 0 = touching."""
    r = new_empty('bb', coll, (x, y, R_W)); bm = bmesh.new(); n = 18; hot = C.mat('bb_hot', (0.16, 0.10, 0.08), rough=0.6); hp = hot.node_tree.nodes['Principled BSDF']; hp.inputs['Emission Color'].default_value = (1.0, 0.22, 0.02, 1); hp.inputs['Emission Strength'].default_value = 0.0
    for nm, r0, r1, m, w in (('bb_shoe', R_W + 0.002, R_W + 0.022, hot, 0.082), ('bb_body', R_W + 0.022, R_W + 0.062, I['iron'], 0.078)):
        bm = bmesh.new(); V = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n); V.append([bm.verts.new((side * q * math.cos(a), yy, q * math.sin(a))) for q, yy in ((r0, -w / 2), (r1, -w / 2), (r1, w / 2), (r0, w / 2))])
        for a, b in zip(V, V[1:]):
            for k in range(4):
                bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
        bm.faces.new(V[0]); bm.faces.new(list(reversed(V[-1]))); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(nm, me); coll.objects.link(o); o.parent = r
    paint_ = C.mat('bb_yel', (0.75, 0.42, 0.03), rough=0.45)
    for o in (C.box('bb_head', (0.085, 0.095, 0.20), (side * (R_W + 0.10), 0, 0.0), paint_, coll, bevel=0.018), bar('bb_hang', (side * (R_W + 0.115), -0.02, 0.05), (side * (R_W + 0.16), -0.02, 0.62), 0.036, I['iron'], coll),
              C.cyl('bb_rod', 0.026, 0.62, (side * (R_W + 0.43), 0, 0.0), I['steel'], coll, verts=20, rot=(0, math.pi / 2, 0)), C.cyl('bb_pin', 0.02, 0.13, (side * (R_W + 0.115), 0, 0.05), I['steel'], coll, verts=16, rot=(math.pi / 2, 0, 0))):
        o.parent = r
    r['hot'] = 1; return r, hp


def spark_stream(coll, posfn, dirfn, f0, f1, F, per=5, speed=5.0, life=11, seed=1, size=0.0035, length=0.055, floor=0.0, spread=0.35, col=(1.0, 0.50, 0.12), e=60.0):
    """continuous sparks from a moving contact point (posfn(f), dirfn(f))"""
    rnd = random.Random(seed); m = emit_mat('sps%d' % seed, col, e); base = C.cyl('sps_m%d' % seed, size, length, (0, 0, -60), m, coll, verts=4); base.hide_render = True; k = 0
    for f_ in range(f0, f1 + 1):
        pr = per(f_) if callable(per) else per
        for _ in range(int(pr) + (rnd.random() < pr % 1)):
            o = bpy.data.objects.new('sp%d_%d' % (seed, k), base.data); coll.objects.link(o); k += 1; o.rotation_mode = 'QUATERNION'
            p = Vector(posfn(f_)) + Vector((rnd.uniform(-.01, .01), rnd.uniform(-.03, .03), rnd.uniform(-.01, .01))); v = (Vector(dirfn(f_)).normalized() + Vector([rnd.gauss(0, spread) for _ in range(3)])) * speed * rnd.uniform(0.35, 1.2); L = max(3, int(life * rnd.uniform(0.5, 1.2)))
            o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f_ - 1)
            for j in range(L + 1):
                q = 1 - j / (L + 1); o.location = p; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v.normalized()) if v.length > 1e-5 else o.rotation_quaternion; o.scale = (q, q, 0.5 + 0.35 * v.length) if j < L else (0, 0, 0)
                for dp in ('location', 'rotation_quaternion', 'scale'):
                    o.keyframe_insert(dp, frame=f_ + j)
                p = p + v / 30; v.z -= 9.8 / 30
                if p.z < floor + 0.01:
                    p.z = floor + 0.01; v.z = abs(v.z) * 0.35; v.x *= 0.7; v.y *= 0.7
            lin(o)
    print('SPARKS', k)


# ---------------------------------------------------------------- gauge
def gauge_png():
    from PIL import Image, ImageDraw, ImageFont
    import glob
    p = AS + 'gauge.png'
    if os.path.exists(p):
        return p
    ft = lambda n, s: ImageFont.truetype('/usr/share/fonts/opentype/inter/' + n, s)
    S = 1400; im = Image.new('RGB', (S, S), (238, 236, 226)); d = ImageDraw.Draw(im); c = S / 2
    ang = lambda v: math.radians(225 - 270 * v / 10)
    d.arc((90, 90, S - 90, S - 90), 135, 135 + 270 * 0.35, fill=(208, 26, 20), width=58); d.arc((90, 90, S - 90, S - 90), 135 + 270 * 0.46, 135 + 270 * 0.54, fill=(24, 150, 66), width=58)
    for i in range(0, 101, 2):
        a = ang(i / 10); r1 = 540; r0 = 540 - (95 if i % 10 == 0 else 45); d.line((c + r0 * math.cos(a), c - r0 * math.sin(a), c + r1 * math.cos(a), c - r1 * math.sin(a)), fill=(18, 18, 18), width=14 if i % 10 == 0 else 6)
        if i % 10 == 0:
            d.text((c + 375 * math.cos(a), c - 375 * math.sin(a)), str(i // 10), font=ft('InterDisplay-Black.otf', 104), fill=(18, 18, 18), anchor='mm')
    d.text((c, c - 190), 'BRAKE PIPE', font=ft('InterDisplay-Black.otf', 74), fill=(18, 18, 18), anchor='mm'); d.text((c, c + 395), 'kg/cm²', font=ft('InterDisplay-Black.otf', 84), fill=(18, 18, 18), anchor='mm')
    im.save(p); return p


def gauge(coll, I, loc, R=0.10, rot=(math.pi / 2, 0, 0)):
    """dial facing -y (rot default).  returns (root, needle, setter(value, frame))"""
    r = new_empty('gg', coll, loc); r.rotation_euler = rot; f = C.cyl('gg_f', R * 0.98, 0.002, (0, 0, 0.0), M_('gg_w', (0.85, 0.84, 0.8)), coll, verts=96); q = quad('gg_d', 2 * R * 0.93, 2 * R * 0.93, (0, 0, 0.002), img_mat('gauge', gauge_png(), rough=0.5), coll)
    # round dial: trim the square texture with a disc mesh
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); vs = [bm.verts.new((R * 0.95 * math.cos(2 * math.pi * k / 96), R * 0.95 * math.sin(2 * math.pi * k / 96), 0)) for k in range(96)]; fc = bm.faces.new(vs)
    for l in fc.loops:
        l[uvl].uv = (0.5 + l.vert.co.x / (2 * R * 0.95), 0.5 + l.vert.co.y / (2 * R * 0.95))
    me = bpy.data.meshes.new('gg_disc'); bm.to_mesh(me); bm.free(); me.materials.append(q.data.materials[0]); q.data = me
    bz = torus('gg_bz', R, R * 0.085, (0, 0, 0.006), I['brass'], coll); bk = C.cyl('gg_bk', R * 1.04, 0.05, (0, 0, -0.026), I['iron'], coll, verts=64)
    n = new_empty('gg_n', coll, (0, 0, 0.007)); nb = bar('gg_nb', (-R * 0.18, 0, 0), (R * 0.70, 0, 0), R * 0.045, M_('gg_red', (0.75, 0.02, 0.015), 0.35), coll, depth=0.002); nb.parent = n; cp = C.cyl('gg_cp', R * 0.075, 0.006, (0, 0, 0.008), I['iron'], coll, verts=32)
    for o in (f, q, bz, bk, n, cp):
        o.parent = r
    def put(v, fr):
        n.rotation_euler = (0, 0, math.radians(225 - 270 * v / 10)); n.keyframe_insert('rotation_euler', frame=fr)
    return r, n, put


# ---------------------------------------------------------------- samosa
def samosa(name, coll, loc, yaw=0.0, s=1.0, tilt=0.0, seed=0):
    m = bpy.data.materials.get('samosa')
    if m is None:
        m = C.mat('samosa', (0.66, 0.34, 0.09), rough=0.42, coat=0.25); nd, ln = m.node_tree.nodes, m.node_tree.links; p = nd['Principled BSDF']; tc = nd.new('ShaderNodeTexCoord'); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 32; ns.inputs['Detail'].default_value = 8; ln.new(tc.outputs['Object'], ns.inputs['Vector'])
        rp = nd.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = 0.34; rp.color_ramp.elements[0].color = (0.30, 0.10, 0.018, 1); rp.color_ramp.elements[1].position = 0.62; rp.color_ramp.elements[1].color = (0.80, 0.44, 0.12, 1); ln.new(ns.outputs[0], rp.inputs[0]); ln.new(rp.outputs[0], p.inputs['Base Color'])
        bp_ = nd.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 0.5; bp_.inputs['Distance'].default_value = 0.002; ln.new(ns.outputs[0], bp_.inputs['Height']); ln.new(bp_.outputs[0], p.inputs['Normal'])
    rnd = random.Random(seed); a = 0.046 * s; bm = bmesh.new(); base = [bm.verts.new((a * math.cos(t), a * 0.80 * math.sin(t), 0)) for t in (math.pi / 2, math.pi / 2 + 2.0944, math.pi / 2 + 4.1888)]; top = bm.verts.new((0, 0.002, 0.066 * s))
    CO = [v.co.copy() for v in base + [top]]; bm.faces.new(base); [bm.faces.new((base[i], base[(i + 1) % 3], top)) for i in range(3)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=5, use_grid_fill=True)
    for v in bm.verts:                                   # stuffed: bulge the faces, keep crisp corners
        d = min((v.co - q).length for q in CO); c = Vector((0, 0, 0.022 * s)); n_ = (v.co - c)
        v.co += n_.normalized() * (min(1, d / (0.035 * s)) * 0.010 * s + rnd.uniform(-1, 1) * 0.0007)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me); coll.objects.link(o); md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 1; o.location = loc; o.rotation_euler = (tilt, 0, yaw); return o


def samosa_plate(coll, I, loc, n=6, seed=3):
    r = new_empty('splate', coll, loc); p = lathe('sp_pl', [(0.0, 0.001), (0.0, 0.095), (0.012, 0.115), (0.014, 0.117), (0.010, 0.117), (-0.003, 0.097), (-0.003, 0.001)], I['steel'], coll, n=64); p.rotation_euler = (math.pi / 2, 0, 0); p.parent = r
    rnd = random.Random(seed); sp = [(-0.045, -0.02), (0.045, -0.025), (0.0, 0.045), (-0.055, 0.045), (0.058, 0.04)]
    for i in range(n):
        q = samosa('sam%d' % i, coll, (sp[i][0], sp[i][1], 0.004) if i < 5 else (0.0, 0.005, 0.052), yaw=rnd.uniform(0, 6), tilt=rnd.uniform(-0.15, 0.15), seed=i); q.parent = r
    return r
