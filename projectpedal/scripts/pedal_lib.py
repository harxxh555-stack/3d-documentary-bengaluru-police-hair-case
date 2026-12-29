"""GALAT PEDAL reel: sneaker + jeans leg, pedals and footwell, cabin, brake disc, speedometer, see-through body, street.
Car space: +X forward, +Y left, driver (right-hand drive) sits around y=0, floor z=0.  Pedals near x=0.62."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectchain/scripts')
from chain_lib import *
import chain_lib, train_lib, coal_lib
import human as hu
import rb
import numpy as np
P = '/home/user/projectpedal'; OUT = P + '/renders/frames'; AS = P + '/assets/'
rb.SRC['pedhero'] = rb.SRC['tman']; rb.BUILD['pedhero'] = (1.76, 1.0); rb.GROUND['pedhero'] = rb.GROUND['tman']
RED = (0.80, 0.018, 0.012); GRN = (0.02, 0.50, 0.075); YB, YA = 0.105, -0.075          # pedal colours, brake / accelerator y
PX, PZ = 0.60, 0.155                                                              # pad centre (rest)


def sm(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def track_keys(ks):
    """ks: {frame: value or tuple}; smooth interpolation, returns f -> value"""
    K = sorted(ks)

    def g(f):
        if f <= K[0]:
            return ks[K[0]]
        for a, b in zip(K, K[1:]):
            if f <= b:
                u = sm((f - a) / (b - a)); A, B = ks[a], ks[b]; return tuple(lerp(x, y, u) for x, y in zip(A, B)) if isinstance(A, tuple) else lerp(A, B, u)
        return ks[K[-1]]
    return g


def glow_mat(name, col, e0=0.0, rough=0.32, coat=0.5, metal=0.0):
    """coloured, slightly glossy; emission can be keyed (returns mat, principled)"""
    m = C.mat(name, col, rough=rough, coat=coat, metal=metal); p = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = e0; return m, p


def grid_mesh(name, V, mats, coll, closed_u=False, matfn=None, sub=2):
    """V[i][j] points -> smooth surface"""
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in V]; n = len(V); k = len(V[0]); uvl = bm.loops.layers.uv.new('UVMap')
    for i in range(n - 1):
        for j in range(k if closed_u else k - 1):
            j2 = (j + 1) % k; f = bm.faces.new((vs[i][j], vs[i][j2], vs[i + 1][j2], vs[i + 1][j])); f.smooth = True
            if matfn:
                f.material_index = matfn(i, j)
            for lp, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                lp[uvl].uv = (b / k, a / n)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll.objects.link(o); [me.materials.append(m) for m in mats]
    if sub:
        md = o.modifiers.new('s', 'SUBSURF'); md.levels = 1; md.render_levels = sub
    return o


def tube(name, pts, r, m, coll, res=3, cyc=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.resolution_u = 6; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 4; sp.use_cyclic_u = cyc
    for q, p in zip(sp.points, pts):
        q.co = (*p, 1)
    o = bpy.data.objects.new(name, cu); coll.objects.link(o); cu.materials.append(m); return o


# ---------------------------------------------------------------- sneaker (local: +X toe, origin = ankle joint, sole bottom z=-0.095)
SL, SH = 0.292, 0.095
def _half(x):
    """outer / inner half widths of the sole at x (0 heel .. 1 toe)"""
    t = [(0, .0), (.02, .017), (.07, .028), (.18, .034), (.35, .033), (.5, .037), (.68, .047), (.8, .048), (.9, .039), (.965, .023), (1, .0)]; u = [(0, .0), (.02, .017), (.07, .027), (.18, .032), (.35, .027), (.5, .031), (.68, .043), (.8, .046), (.9, .038), (.965, .022), (1, .0)]
    ip = lambda T: float(np.interp(x, *zip(*T))); return ip(t), ip(u)


def _top(x):
    return float(np.interp(x, (0, .03, .09, .2, .30, .42, .55, .68, .80, .90, .96, 1), (.050, .088, .104, .108, .110, .100, .084, .068, .057, .050, .040, .026)))


def stripe(m, col):
    """two slanted colour stripes on the shoe side, drawn from the UVs"""
    if m.get('st'):
        return
    m['st'] = 1; nd, ln = m.node_tree.nodes, m.node_tree.links; p = nd['Principled BSDF']; uv = nd.new('ShaderNodeUVMap'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(uv.outputs[0], sx.inputs[0])

    def M(op, a, b=0.0):
        n = nd.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                ln.new(v, n.inputs[i])
        return n.outputs[0]
    a = sx.outputs[0]; v = sx.outputs[1]; side = M('MINIMUM', a, M('SUBTRACT', 0.955, a)); d = M('SUBTRACT', M('SUBTRACT', v, 0.515), M('MULTIPLY', M('SUBTRACT', side, 0.19), 0.62)); band = None
    for off in (-0.036, 0.022):
        q = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', d, off)), 0.0185); band = q if band is None else M('MAXIMUM', band, q)
    k = M('MULTIPLY', M('MULTIPLY', band, M('GREATER_THAN', side, 0.055)), M('LESS_THAN', side, 0.345)); mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ln.new(k, mx.inputs[0]); ln.new(p.inputs['Base Color'].links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); ln.new(mx.outputs[2], p.inputs['Base Color'])


def shoe(coll, name='shoe', side=-1, accent=(0.95, 0.60, 0.04)):
    """side -1 = right foot (outer side = -Y)"""
    root = new_empty(name, coll); wht = coal_lib.pbr('sh_leather', 'leather_white', scale=7.0, tint=(1.45, 1.45, 1.42), bump=0.35); sole = C.mat('sh_sole', (0.80, 0.79, 0.76), rough=0.55); gry = C.mat('sh_grey', (0.17, 0.18, 0.20), rough=0.75); lace = C.mat('sh_lace', (0.86, 0.86, 0.84), rough=0.85); acc = C.mat('sh_acc_%.2f' % accent[0], accent, rough=0.38, coat=0.25); rub = C.mat('sh_rub', (0.05, 0.05, 0.055), rough=0.7)
    n = 46; xs = [0.5 - 0.5 * math.cos(math.pi * i / (n - 1)) for i in range(n)]; X = lambda u: (u - 0.235) * SL; k = 21; spring = lambda u: 0.012 * max(0, (u - 0.72) / 0.28) ** 2
    zb = lambda u: -SH + 0.024 + 0.010 * (1 - sm(u / 0.55)); V = []
    for u in xs:
        o_, i_ = _half(u); zt = -SH + _top(u); r = []
        for j in range(k):
            a = math.pi * j / (k - 1); c, s_ = math.cos(a), math.sin(a); w = (o_ if c < 0 else i_) * 0.985; e = 0.62 if 0.1 < u < 0.6 else 0.72
            y = -side * w * abs(c) ** e * (1 if c > 0 else -1); z = zb(u) - 0.004 + (zt - zb(u) + spring(u)) * s_ ** (0.80 if u < .55 else .66); r.append((X(u), y, z))
        V.append(r)

    def mf(i, j):
        u = xs[i]; a = j / (k - 1)
        if u < 0.115 and (a < 0.42 or a > 0.58) or u > 0.90 and 0.16 < a < 0.84 and False:
            return 1
        if 0.30 < u < 0.74 and 0.41 < a < 0.59:
            return 1                                                             # tongue / throat
        return 0
    stripe(wht, accent)
    ob = [grid_mesh(name + '_up', V, [wht, gry, acc], coll, matfn=mf)]
    # midsole: outline loops
    L = []; m = 64; ang = [2 * math.pi * i / m for i in range(m)]
    def ring(off, z0, z1):
        r = []
        for i in range(m):
            t = i / m; up = t < 0.5; u = (0.5 - 0.5 * math.cos(2 * math.pi * t)); o_, i_ = _half(u); w = (o_ if up else -i_); nx = math.cos(math.pi + 2 * math.pi * t); y = side * w * 1.0; ny = 1 if abs(w) > 0.004 else 0
            r.append((X(u) + off * nx * (1 - min(1, abs(w) / 0.03)), y + side * off * (1 if up else -1) * min(1, abs(w) / 0.012), lerp(z0, z1, 1 - sm(u / 0.55)) + spring(u)))
        return r
    b = -SH; R = [ring(-0.012, b, b), ring(0.0015, b, b), ring(0.0045, b + .004, b + .004), ring(0.0045, b + .011, b + .013), ring(0.0025, b + .0125, b + .0145), ring(0.0045, b + .014, b + .016), ring(0.0040, b + .024, b + .034), ring(0.0005, b + .0265, b + .0365), ring(-0.006, b + .026, b + .036)]
    ob.append(grid_mesh(name + '_sole', R, [sole, rub], coll, closed_u=True, matfn=lambda i, j: 1 if i < 2 else 0)); bot = [ring(-0.012, b, b), [(X(0.45), 0, b)] * m]; ob.append(grid_mesh(name + '_bot', bot, [rub], coll, closed_u=True, sub=0))
    # eyestays + laces
    for sy in (-1, 1):
        pts = []
        for i in range(9):
            u = lerp(0.31, 0.715, i / 8); o_, i_ = _half(u); w = (o_ + i_) / 2; q = 0.36 if i < 8 else 0.2; y = sy * w * q; z = -SH + _top(u) - 0.0035 - 0.002 * (i / 8); pts.append((X(u), y, z))
        ob.append(tube(name + '_st%d' % sy, pts, 0.0032, wht, coll))
    for q in range(6):
        u = 0.36 + q * 0.062; u2 = u + 0.034; w = (sum(_half(u)) / 2) * 0.42; w2 = (sum(_half(u2)) / 2) * 0.42; z, z2 = -SH + _top(u) + 0.0012, -SH + _top(u2) + 0.0012
        for sy in (-1, 1):
            ob.append(tube(name + '_l%d%d' % (q, sy), [(X(u), sy * w, z - .004), (X(u) + .001, sy * w * .7, z + .001), (X((u + u2) / 2), 0, (z + z2) / 2 + .0035 + .0014 * sy), (X(u2) - .001, -sy * w2 * .7, z2 + .001), (X(u2), -sy * w2, z2 - .004)], 0.0024, lace, coll, 2))
    for sy in (-1, 1):                                                          # bow
        z = -SH + _top(0.35) + 0.004; x = X(0.345); ob.append(tube(name + '_bw%d' % sy, [(x, 0, z), (x + .008, sy * .014, z + .009), (x + .016, sy * .030, z + .002), (x + .006, sy * .033, z - .004), (x - .002, sy * .016, z + .002), (x, 0, z)], 0.0021, lace, coll, 2))
        ob.append(tube(name + '_be%d' % sy, [(x, 0, z), (x + .012, sy * .010, z + .004), (x + .026, sy * .024, z - .006), (x + .034, sy * .034, z - .018)], 0.0019, lace, coll, 2))
    # toe-cap and heel seams
    for uc, bow_ in ((0.80, 0.05), (0.835, 0.05)):
        pts = []
        for j in range(3, 18):
            a = math.pi * j / 20; u = uc - bow_ * math.cos(a) ** 2 * 1.2; o_, i_ = _half(u); c, s_ = math.cos(a), math.sin(a); w = (o_ if c < 0 else i_) * 0.985; pts.append((X(u), -side * w * abs(c) ** .72 * (1 if c > 0 else -1), zb(u) - .004 + (-SH + _top(u) - zb(u) + spring(u)) * s_ ** .66 + 0.0002))
        ob.append(tube(name + '_seam%.2f' % uc, pts, 0.0009, gry if uc < .81 else sole, coll, 1))
    for o in ob:
        o.parent = root
    return root


def jeans(coll, ankle, knee, name='jean', F=1, r0=0.064, r1=0.082, seed=2):
    """denim tube from the ankle (function of frame) up to the knee; follows as one object, wrinkles stack at the hem"""
    den = coal_lib.pbr('denim', 'denim_fabric', scale=3.2, tint=(0.42, 0.55, 0.85), bump=0.9); st = C.mat('stitch', (0.60, 0.33, 0.09), rough=0.8); A0, K0 = Vector(ankle(1)), Vector(knee(1)); L = (K0 - A0).length; rn = random.Random(seed); ph = [rn.uniform(0, 6.28) for _ in range(6)]
    n, k = 54, 48; V = []

    def R(t, a):
        s = t * L; hem = math.exp(-((s - 0.055) / 0.055) ** 2); w = 0.0055 * hem * math.sin(s * 150 + 1.5 * math.sin(a + ph[0]) + ph[1]) + 0.0030 * math.sin(s * 62 + 2.2 * math.sin(a * 1 + ph[2]) + ph[3]) * (0.4 + hem) + 0.0022 * math.sin(3 * a + s * 21 + ph[4])
        return lerp(r0, r1, sm(t * 1.1)) + w
    for i in range(n):
        t = i / (n - 1); z = -0.045 + t * (L + 0.05); V.append([(R(t, a) * math.cos(a) * 1.06, R(t, a) * math.sin(a), z) for a in [2 * math.pi * j / k for j in range(k)]])
    inn = [[(p[0] * q, p[1] * q, p[2] + dz) for p in V[0]] for q, dz in ((0.90, 0.05), (0.90, 0.004), (0.965, -0.001))]; o = grid_mesh(name, inn + V, [den], coll, closed_u=True); root = new_empty(name + '_r', coll); o.parent = root
    for dz in (0.012,):
        i = max(1, int((dz + 0.0) / (L + .05) * n)); s_ = tube(name + '_st', [(p[0] * 1.008, p[1] * 1.008, p[2] + .010) for p in V[i]], 0.0008, st, coll, 1, cyc=True); s_.parent = root
    for sg in (0.10, -0.10):
        a = -math.pi / 2 + sg * 0.35; s_ = tube(name + '_ss', [(R(i / (n - 1), a) * 1.06 * math.cos(a) * 1.004, R(i / (n - 1), a) * math.sin(a) * 1.006, V[i][0][2]) for i in range(0, n, 1)], 0.0007, st, coll, 1); s_.parent = root
    root.rotation_mode = 'QUATERNION'
    for f in range(0, F + 2):
        a, b = Vector(ankle(f)), Vector(knee(f)); d = b - a; q = d.to_track_quat('Z', 'Y'); root.location = a; root.rotation_quaternion = q; root.scale = (1, 1, d.length / L); [root.keyframe_insert(p, frame=f) for p in ('location', 'rotation_quaternion', 'scale')]
    return root


# ---------------------------------------------------------------- pedals
def pedals(coll, F=1, press_b=lambda f: 0.0, press_a=lambda f: 0.0, glow_b=lambda f: 0.0, glow_a=lambda f: 0.0):
    """both hang from pivots under the dash.  press 0..1.  Returns pad-centre functions."""
    st = C.mat('pd_steel', (0.50, 0.51, 0.53), rough=0.28, metal=1.0); rub = C.mat('pd_rub', (0.022, 0.022, 0.024), rough=0.72); out = {}
    for nm, y, col, w, h, press, glow, trav in (('brk', YB, RED, 0.108, 0.068, press_b, glow_b, 16), ('acc', YA, GRN, 0.060, 0.150, press_a, glow_a, 17)):
        m, p = glow_mat('pd_' + nm, col, 0.0, rough=0.30, coat=0.7); H = 0.33; tl = lambda q: math.radians(40 + 12 * q); root = new_empty('pd_%s' % nm, coll, (PX + 0.10, y, PZ + H)); pad = new_empty('pd_%s_pad' % nm, coll, (-0.10, 0, -H)); pad.parent = root
        def B(n, s, l, mt, bev=0.004):
            o = C.box(n, s, l, mt, coll, bevel=bev); o.parent = pad; return o
        B(nm + '_pl', (0.010, w, h), (0.006, 0, 0), m, 0.012); B(nm + '_bk', (0.006, w * .8, h * .8), (0.014, 0, 0), st)
        if nm == 'brk':
            for k in range(5):
                B(nm + '_rb', (0.006, w * 0.80, 0.0062), (-0.0010, 0, -0.024 + k * 0.012), rub, 0.0025)
        else:
            for k in range(9):
                B(nm + '_rb', (0.006, w * 0.74, 0.0062), (-0.0010, 0, -0.058 + k * 0.0145), rub, 0.0025)
        arm = tube(nm + '_arm', [(-0.10 + 0.018, 0, -H), (-0.055, 0, -H + 0.045), (-0.020, 0, -H * 0.62), (-0.004, 0, -H * 0.30), (0, 0, 0)], 0.0085, st, coll, 4); arm.parent = root; pv = C.cyl(nm + '_pv', 0.016, 0.07, (0, 0, 0), st, coll, verts=28, rot=(math.pi / 2, 0, 0)); pv.parent = root
        for f in range(0, F + 2):
            root.rotation_euler = (0, -math.radians(trav) * press(f), 0); root.keyframe_insert('rotation_euler', frame=f); pad.rotation_euler = (0, tl(press(f)) + math.radians(trav) * press(f), 0); pad.keyframe_insert('rotation_euler', frame=f); p.inputs['Emission Strength'].default_value = glow(f); p.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)

        def face(f, off=0.0, y=y, H=H, trav=trav, press=press, tl=tl):
            """point on the pad face (off metres along its outward normal), pitch of a foot lying flat on it, normal"""
            q = press(f); a = -math.radians(trav) * q; t = tl(q); n = Vector((-math.cos(t), 0, math.sin(t))); return Vector((PX + 0.10, y, PZ + H)) + Matrix.Rotation(a, 3, 'Y') @ Vector((-0.10, 0, -H)) + n * (off + 0.0045), 90 - math.degrees(t), n
        bk = C.box(nm + '_brk', (0.05, 0.05, 0.16), (PX + 0.115, y, PZ + H + 0.075), C.mat('pd_black', (0.03, 0.03, 0.033), rough=0.5), coll, bevel=0.006); out[nm] = face
    return out


def footwell(coll, dash=True, left_wall=True, right_wall=True, key=1.0):
    car = coal_lib.pbr('fw_carpet', 'dirty_carpet', scale=2.6, tint=(1.25, 1.45, 1.75), bump=0.9); pl = C.mat('fw_plast', (0.11, 0.12, 0.135), rough=0.5); pl2 = C.mat('fw_plast2', (0.60, 0.55, 0.47), rough=0.55); al = C.mat('fw_al', (0.6, 0.6, 0.62), rough=0.3, metal=1.0)
    V = [[(x, y, z) for y in np.linspace(-0.34, 0.46, 15)] for x, z in [(-1.1, 0), (-0.6, 0), (-0.2, 0), (0.2, 0), (0.45, 0.0), (0.58, 0.012), (0.68, 0.06), (0.78, 0.15), (0.86, 0.26), (0.90, 0.42), (0.90, 0.72)]]; grid_mesh('fw_floor', V, [car], coll)
    C.box('fw_mat', (0.62, 0.44, 0.012), (0.17, 0.02, 0.008), C.mat('fw_rubber', (0.055, 0.057, 0.062), rough=0.7), coll, bevel=0.005); [C.box('fw_rib', (0.012, 0.36, 0.006), (-0.08 + 0.042 * k, 0.02, 0.0155), C.mat('fw_rubber', (0.055, 0.057, 0.062), rough=0.7), coll, bevel=0.002) for k in range(13)]
    if left_wall:
        C.box('fw_l', (2.0, 0.03, 1.1), (0.0, 0.46, 0.50), pl2, coll, bevel=0.01); C.box('fw_l2', (0.9, 0.05, 0.16), (0.20, 0.445, 0.42), pl, coll, bevel=0.02)
    if right_wall:
        C.box('fw_r', (2.0, 0.03, 1.1), (0.0, -0.34, 0.50), pl2, coll, bevel=0.01); C.box('fw_r2', (0.55, 0.05, 0.10), (0.1, -0.325, 0.12), pl, coll, bevel=0.02)
    if dash:
        C.box('fw_d', (0.42, 0.82, 0.12), (0.74, 0.06, 0.63), pl, coll, bevel=0.03); C.box('fw_col', (0.30, 0.13, 0.13), (0.46, 0.02, 0.63), pl, coll, bevel=0.03)
    # dead pedal
    C.box('fw_dead', (0.02, 0.085, 0.22), (0.66, 0.335, 0.14), al, coll, bevel=0.006, rot=(0, math.radians(38), 0)); [C.box('fw_dr', (0.006, 0.07, 0.008), (0.646 + (k - 3) * 0.0165, 0.335, 0.151 + (k - 3) * 0.021), pl, coll, bevel=0.002, rot=(0, math.radians(38), 0)) for k in range(7)]


def right_foot(coll, F, pose, knee=lambda f: (0.17, -0.02, 0.56), accent=(0.95, 0.60, 0.04)):
    """pose(f) -> (ankle xyz, pitch deg (+ = toe up), yaw deg, roll deg)"""
    s = shoe(coll, 'rshoe', -1, accent)
    for f in range(0, F + 2):
        a, p, y, r = pose(f); s.location = a; s.rotation_euler = Euler((math.radians(r), -math.radians(p), math.radians(y)), 'XYZ'); s.keyframe_insert('location', frame=f); s.keyframe_insert('rotation_euler', frame=f)
    jeans(coll, lambda f: Vector(pose(f)[0]) + Vector((-0.004, 0, 0.012)), knee, F=F); return s


def ball_on(face, f, off=0.0, dy=0.0, dp=0.0):
    """ankle position + pitch so that the ball of the shoe rests flat on the pad"""
    c, pit, n = face(f, off); pit += dp; t = math.radians(pit); ux = Vector((math.cos(t), 0, math.sin(t))); uz = Vector((-math.sin(t), 0, math.cos(t))); A = c - (ux * (0.70 - 0.235) * SL - uz * SH); A.y += dy; return A, pit


def foot_light(k=1.0):
    """bright, soft key from the open door side, cool rim, warm bounce"""
    C.area('k', (0.05, -0.75, 0.95), 0.55, 46 * k, color=(1, 0.95, 0.87), target=(0.52, 0, 0.12)); C.area('r', (0.62, 0.40, 0.50), 0.22, 9 * k, color=(0.55, 0.78, 1.0), target=(0.45, -0.05, 0.12)); C.area('f', (-0.55, 0.15, 0.75), 0.6, 20 * k, color=(1, 0.97, 0.92), target=(0.55, 0.02, 0.10)); C.area('g', (0.25, 0.05, 0.56), 0.30, 7 * k, target=(0.6, 0.02, 0.1))


# ---------------------------------------------------------------- cabin around the seated driver (seat reference: hips at x=-0.42, z=0.36)
def steering(coll, F=1, turn=lambda f: 0.0, c=(0.235, 0.0, 0.79), tilt=26):
    blk = C.mat('cb_leather', (0.028, 0.028, 0.031), rough=0.48, coat=0.1); slv = C.mat('cb_slv', (0.55, 0.56, 0.58), rough=0.25, metal=1.0); r = new_empty('wheel_root', coll, c); r.rotation_euler = (0, math.radians(-(90 - tilt) + 90 - 90), 0); e = new_empty('wheel_turn', coll); e.parent = r; ob = []
    ob.append(torus('sw_rim', 0.185, 0.0155, (0, 0, 0), blk, coll)); ob.append(C.cyl('sw_hub', 0.070, 0.045, (0, 0, -0.012), blk, coll, verts=48)); ob.append(torus('sw_hubr', 0.030, 0.0022, (0, 0, 0.0115), slv, coll))
    for a in (0, 180, 270):
        q = math.radians(a + 90); v = Vector((math.cos(q), math.sin(q), 0)); ob.append(bar('sw_sp%d' % a, v * 0.055 + Vector((0, 0, -0.006)), v * 0.180, 0.034, blk, coll, depth=0.014)); ob.append(bar('sw_sq%d' % a, v * 0.085 + Vector((0, 0, 0.004)), v * 0.165, 0.009, slv, coll, depth=0.010))
    for o in ob:
        o.parent = e
    for f in range(0, F + 2):
        e.rotation_euler = (0, 0, math.radians(turn(f))); e.keyframe_insert('rotation_euler', frame=f)
    C.cyl('sw_col', 0.045, 0.32, (c[0] + 0.15, 0, c[2] - 0.085), blk, coll, verts=32, rot=(0, math.radians(90 + 28), 0)); r.rotation_euler = (0, math.radians(-64), 0); return r, e


def rim_pt(root, turn_e, ang, r=0.185):
    """world position on the rim at ang degrees (0 = top, + = driver's left)"""
    a = math.radians(ang); return Vector((0, 0, 0)) + root.matrix_world @ Vector((math.cos(a) * r, math.sin(a) * r, 0))


def cabin(coll, near=True, far=True, roof=True, seat=True, passenger=True, dash=True, screen=True):
    """near = driver's door side (-Y)"""
    dk = C.mat('cb_dash', (0.060, 0.064, 0.072), rough=0.55); crm = coal_lib.pbr('cb_cream', 'fabric_leather_01', scale=3.0, tint=(1.55, 1.25, 0.95), bump=0.5); lt = C.mat('cb_lt', (0.66, 0.62, 0.55), rough=0.6); slv = C.mat('cb_slv', (0.55, 0.56, 0.58), rough=0.25, metal=1.0); red = C.mat('cb_body', (0.72, 0.016, 0.012), rough=0.25, coat=1.0); blk = C.mat('cb_blk', (0.015, 0.015, 0.017), rough=0.3, coat=0.4)
    B = lambda n, s, l, m, bev=0.0, **k: C.box(n, s, l, m, coll, bevel=bev, **k); Yn, Yf = -0.42, 1.12; YC = (Yn + Yf) / 2; W_ = Yf - Yn
    if dash:
        prof = [(0.42, 0.60), (0.40, 0.70), (0.43, 0.80), (0.50, 0.865), (0.60, 0.885), (0.95, 0.875)]; V = [[(x, y, z) for y in np.linspace(Yn, Yf, 9)] for x, z in prof]; grid_mesh('cb_dashs', V, [dk], coll); B('cb_trim', (0.012, W_ * 0.96, 0.022), (0.402, YC, 0.735), slv, 0.004); V = [[(x + 0.02, y, z + 0.055 * math.sin(math.pi * k / 10) ** 0.6) for k, y in enumerate(np.linspace(-0.19, 0.19, 11))] for x, z in ((0.40, 0.84), (0.45, 0.868), (0.58, 0.87))]; grid_mesh('cb_hood', V, [dk], coll)
        B('cb_scr', (0.02, 0.24, 0.14), (0.425, 0.42, 0.86), blk, 0.01); B('cb_scr2', (0.004, 0.215, 0.118), (0.414, 0.42, 0.86), emit_mat('cb_scr', (0.05, 0.28, 0.55), 1.2), 0.004)
        for y in (0.42 - 0.075, 0.42 + 0.075, 0.96, -0.33):
            B('cb_vent', (0.02, 0.12, 0.055), (0.415, y, 0.765 if abs(y) < 0.6 and y > 0 else 0.80), blk, 0.008); [B('cb_vs', (0.012, 0.11, 0.004), (0.404, y, (0.765 if abs(y) < 0.6 and y > 0 else 0.80) - 0.016 + 0.011 * k), slv) for k in range(4)]
        B('cb_con', (0.75, 0.20, 0.22), (0.02, 0.37, 0.38), dk, 0.03); C.cyl('cb_gs', 0.011, 0.13, (0.10, 0.37, 0.54), slv, coll, verts=20); C.uv_sphere('cb_gk', 0.026, (0.10, 0.37, 0.615), blk, coll) if hasattr(C, 'uv_sphere') else B('cb_gk', (0.05, 0.045, 0.05), (0.10, 0.37, 0.615), blk, 0.02)
    if seat:
        b4 = set(coll.objects)
        for y in ([0.0, 0.72] if passenger else [0.0]):
            V = []
            for t, (x, z, w, d) in enumerate([(-0.02, 0.24, .22, .06), (0.0, 0.31, .245, .07), (-0.18, 0.325, .25, .08), (-0.40, 0.29, .25, .08), (-0.50, 0.33, .245, .09)]):
                V.append([(x, y + w * math.sin(a) , z + 0.045 * abs(math.sin(a)) ** 3) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)])
            grid_mesh('cb_cush', V, [crm], coll); B('cb_cb', (0.50, 0.50, 0.20), (-0.25, y, 0.18), dk, 0.05); V = []
            for z, x, w in ((0.32, -0.60, .22), (0.45, -0.615, .245), (0.62, -0.645, .25), (0.80, -0.69, .245), (0.95, -0.735, .215), (1.03, -0.765, .16), (1.04, -0.80, .13)):
                V.append([(x + 0.055 * abs(math.sin(a)) ** 3, y + w * math.sin(a), z) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)])
            grid_mesh('cb_back', V, [crm], coll); B('cb_bb', (0.10, 0.46, 0.66), (-0.755, y, 0.66), dk, 0.05, rot=(0, math.radians(-13), 0)); B('cb_hr', (0.10, 0.25, 0.17), (-0.80, y, 1.165), crm, 0.045, rot=(0, math.radians(-10), 0)); [C.cyl('cb_hp', 0.006, 0.10, (-0.79, y + q, 1.06), slv, coll, verts=12) for q in (-0.06, 0.06)]
    if seat:
        for o in set(coll.objects) - b4:
            o.location.x += 0.20; o.location.z += 0.0
    xA0, zA0, xA1, zA1 = 0.98, 0.90, 0.10, 1.36; pil = []
    for y in ([Yn - 0.03] if near else []) + ([Yf + 0.03] if far else []):
        s_ = 1 if y > 0 else -1; bar('cb_A', (xA0, y, zA0), (xA1, y - s_ * 0.10, zA1), 0.075, lt, coll, depth=0.05); bar('cb_Ao', (xA0, y + s_ * 0.05, zA0), (xA1, y - s_ * 0.05, zA1), 0.08, red, coll, depth=0.03); bar('cb_B', (-0.62, y, 0.85), (-0.66, y - s_ * 0.10, 1.36), 0.11, lt, coll, depth=0.05); B('cb_door', (1.7, 0.07, 0.62), (0.15, y, 0.55), lt, 0.03); B('cb_do', (1.7, 0.03, 0.66), (0.15, y + s_ * 0.05, 0.55), red, 0.01); B('cb_sill', (1.62, 0.09, 0.045), (0.16, y, 0.872), dk, 0.015); B('cb_arm', (0.55, 0.09, 0.05), (-0.05, y - s_ * 0.05, 0.62), dk, 0.02); B('cb_rail', (1.5, 0.06, 0.06), (-0.60, y - s_ * 0.10, 1.375), lt, 0.02)
        B('cb_mir', (0.10, 0.19, 0.13), (0.72, y + s_ * 0.18, 0.96), red, 0.035); B('cb_mirg', (0.006, 0.165, 0.105), (0.667, y + s_ * 0.18, 0.96), C.mat('cb_mg', (0.9, 0.92, 0.95), rough=0.02, metal=1.0), 0.002)
    if roof:
        V = [[(x, y, z - 0.05 * (abs(y - YC) / (W_ / 2)) ** 3) for y in np.linspace(Yn + 0.06, Yf - 0.06, 9)] for x, z in ((0.10, 1.38), (-0.10, 1.415), (-0.6, 1.43), (-1.5, 1.40))]; grid_mesh('cb_roof', V, [lt], coll); B('cb_rm', (0.02, 0.23, 0.065), (0.16, 0.36, 1.30), blk, 0.015); B('cb_rmg', (0.004, 0.21, 0.05), (0.149, 0.36, 1.30), C.mat('cb_mg', (0.9, 0.92, 0.95), rough=0.02, metal=1.0), 0.002)
    B('cb_floor', (2.4, W_ + 0.1, 0.04), (-0.4, YC, -0.02), C.mat('cb_fl', (0.10, 0.11, 0.13), rough=0.9))


def leg_solve(coll, ch, side, A, FT=None, F=1, POST=None, hint=(0.6, 0.0, 1.0)):
    """two-bone leg: ankle on A(f); FT(f) = toe direction"""
    arm = ch.arm; N = ['Bip01 %s %s' % (side, b) for b in ('Thigh', 'Calf', 'Foot')]; pb = [arm.pose.bones[n] for n in N]; db = [arm.data.bones[n] for n in N]; loc = lambda i, bone: db[i].matrix_local.inverted() @ arm.data.bones['Bip01 %s %s' % (side, bone)].head_local; dl = [loc(0, 'Calf'), loc(1, 'Foot')]; toe = loc(2, 'Toe0'); em = [new_empty('ls_%s_%s%d' % (ch.name, side, i), coll) for i in range(3)]; cs = []
    for p, e in zip(pb, em):
        e.rotation_mode = 'QUATERNION'; c = p.constraints.new('COPY_ROTATION'); c.target = e; c.target_space = 'WORLD'; c.owner_space = 'WORLD'; cs.append(c)

    def run():
        sc = bpy.context.scene
        for c in cs:
            c.mute = True
        dat = []
        for f in range(1, F + 1):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ae = arm.evaluated_get(dg); dat.append([(ae.matrix_world @ ae.pose.bones[n].matrix).copy() for n in N])
        a = (dat[0][1].translation - dat[0][0].translation).length; b = (dat[0][2].translation - dat[0][1].translation).length; w = 0
        for f, mw in enumerate(dat, 1):
            S = mw[0].translation; t = Vector(A(f)); v = t - S; d = v.length
            if d > (a + b) * 0.995:
                w = max(w, d - (a + b) * .995); d = (a + b) * 0.995; t = S + v.normalized() * d
            u = (t - S).normalized(); x = (a * a - b * b + d * d) / (2 * d); h = math.sqrt(max(0, a * a - x * x)); hv = Vector(hint); hv = hv - u * hv.dot(u); E = S + u * x + hv.normalized() * h; q = [m.to_quaternion() for m in mw]
            r0 = (q[0] @ dl[0]).rotation_difference(E - S) @ q[0]; r1 = r0 @ (q[0].inverted() @ q[1]); r1 = (r1 @ dl[1]).rotation_difference(t - E) @ r1; r2 = r1 @ (q[1].inverted() @ q[2])
            if FT is not None:
                r2 = (r2 @ toe).rotation_difference(Vector(FT(f))) @ r2
            for e, r in zip(em, (r0, r1, r2)):
                e.rotation_quaternion = r; e.keyframe_insert('rotation_quaternion', frame=f)
        for c in cs:
            c.mute = False
        print('LEG', side, 'overreach %.3f' % w)
    POST.append(run)
