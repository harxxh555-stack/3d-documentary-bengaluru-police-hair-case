"""daytime expressway + tyres: road tyre, burst tyre, cut-away tyre, rubber pieces, pressure gauge"""
import sys
sys.path.insert(0, '/home/user/projectfail/scripts')
from fail_sets import *
from fail_sets import _SRC
from cars import *
from mathutils import Matrix, Quaternion, Vector
import bmesh
LANE = 3.6                                                               # lane centres at v = +3.6 (left, slow), 0, -3.6 (fast)


class HRoad(Road):
    def __init__(self):
        super().__init__(bend=1e9, R=1e6, ang=0.0, gr=0.0)


STRAY = []


def clear_road():
    """some tree models sit far from their own origin: take away every plant that stands on a carriageway"""
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type == 'EMPTY' and o.instance_collection and o.instance_collection.name.startswith(('src_island_tree', 'src_tree_small', 'src_shrub_0'))]:
        off = Matrix.Translation(-o.instance_collection.instance_offset); bb = [o.matrix_world @ off @ q.matrix_world @ Vector(v) for q in o.instance_collection.all_objects if q.type == 'MESH' for v in q.bound_box]
        if not bb: continue
        y0, y1, x0, x1 = min(b.y for b in bb), max(b.y for b in bb), min(b.x for b in bb), max(b.x for b in bb); m = .15 * (y1 - y0); y0 += m; y1 -= m
        if (y0 < 7.6 and y1 > -6.2) or (y0 < -12.2 and y1 > -21.4): STRAY.append((o.instance_collection.name[4:], round(x0, 1), round(x1, 1), round(y0, 1), round(y1, 1))); (None if KEEP_STRAY else bpy.data.objects.remove(o, do_unlink=True))
    print('STRAY', len(STRAY), STRAY)


KEEP_STRAY = False


def hiway(coll, s0=-70.0, s1=130.0, seed=5, trees=True, poles=True):
    """three lanes our side (India: we drive on the left), paved shoulder and W-beam rail on the left, green median and the other carriageway on the right"""
    rd = HRoad(); rn = random.Random(seed); a0, a1 = s0 - 160, s1 + 420
    asp = coal_lib.pbr('hw_asp', 'asphalt_02', scale=0.30, tint=(0.66, 0.67, 0.72), bump=0.35); wh = C.mat('hw_wh', (0.82, 0.82, 0.80), rough=0.55); gv = coal_lib.pbr('hw_gv', 'gravel_stones', scale=0.7, tint=(1.0, 0.88, 0.70), bump=0.6); con = C.mat('hw_con', (0.52, 0.51, 0.48), rough=0.85); st = C.mat('hw_st', (0.62, 0.64, 0.66), rough=0.38, metal=0.85); yl = C.mat('hw_yl', (0.90, 0.60, 0.04), rough=0.6)
    strip(coll, rd, 'hw_road', a0, a1, -6.7, 8.45, 0.0, asp, ds=6); strip(coll, rd, 'hw_road2', a0, a1, -22.6, -11.2, 0.0, asp, ds=6); strip(coll, rd, 'hw_gv', a0, a1, 8.45, 10.2, -0.03, gv, ds=6)
    [strip(coll, rd, 'hw_el', a0, a1, v - .075, v + .075, 0.005, m, ds=6) for v, m in ((5.55, wh), (-5.55, yl), (-12.0, yl), (-21.9, wh))]
    for k in range(int((s0 - 60) / 9), int((s1 + 260) / 9)):              # dashed lane lines
        for v in (-1.8, 1.8) + ((-15.2, -18.6) if k % 1 == 0 else ()):
            strip(coll, rd, 'hw_ds', k * 9.0, k * 9.0 + 3.0, v - .07, v + .07, 0.005, wh, ds=3)
    for v0, v1 in ((-6.95, -6.70), (-11.2, -10.95)): strip(coll, rd, 'hw_kb', a0, a1, v0, v1, 0.16, con, ds=6)
    for v, h0, h1 in ((-6.70, 0, .16), (-11.2, .16, 0)): grid_mesh('hw_kf', [[tuple(rd.p(x, v, h)) for h in (h0, h1)] for x in np.arange(a0, a1, 12)], [con], coll, sub=0)
    # ground: one sheet, flat under the road, soft fields beside it
    ss = np.concatenate([np.arange(a0 - 60, a1 + 60, 7.0)]); vv = [-900, -640, -440, -300, -210, -150, -110, -80, -60, -46, -36, -30, -26, -23.4, -22.6, -22.3, -20, -14, -11.5, -11.22, -11.12, -11.0, -10.0, -9.0, -8.0, -7.0, -6.9, -6.78, -6.68, -6.4, -3, 2, 7, 8.3, 8.6, 10.2, 11.0, 12.4, 14.5, 18, 23, 30, 40, 54, 74, 100, 140, 200, 290, 420, 620, 900]; V = []
    def gz(s, v):
        if -11.0 <= v <= -6.9: return 0.10 + 0.10 * math.sin((v + 11) / 4.1 * math.pi)
        if -22.7 <= v <= 8.7: return -0.30 if not (-11.15 <= v <= -6.75) else 0.02
        d = (v - 10.2) if v > 0 else (-22.6 - v); q = max(0.0, d); return -0.07 - 1.15 * sm(q / 7) + (1.3 * fbm(s / 34, v / 34, 2.0, 3) + 0.25 * fbm(s / 6, v / 6, 4.0, 2)) * sm(q / 26) + 9.0 * sm((q - 170) / 600) * (0.6 + fbm(s / 260, v / 260, 7.0, 2))
    V = [[(float(x), v, gz(x, v)) for v in vv] for x in ss]; grid_mesh('hw_land', V, [ground_mat('hw_ground', sc=0.10, gsc=0.16, steep=0.05, hz=2600.0)], coll, sub=1)
    # far hills, low and blue
    rows = []; c0 = rd.p(20, 0)
    for i in range(46):
        r = 620 * (5200 / 620) ** (i / 45); row = []
        for j in range(241):
            a = 2 * math.pi * (j % 240) / 240; x, y = r * math.cos(a), r * math.sin(a); k = sm((r - 900) / 1700); rid = max(0.0, 1 - 1.5 * abs(fbm(x / 1100 + 3, y / 1100, 1.7, 3))); row.append((c0.x + x, y, -14 + k * (12 + 260 * rid ** 1.4)))
        rows.append(row)
    grid_mesh('hw_far', rows, [ground_mat('gh_farm', sc=0.010, gsc=0.0070, steep=0.40, hz=3400.0, far=True)], coll, sub=1)
    # W-beam rail on the left
    pr = [(0.0, .52), (.030, .545), (.030, .595), (-.028, .635), (-.028, .665), (.030, .705), (.030, .755), (0.0, .78)]; grid_mesh('hw_rail', [[(float(x), 8.86 - dy, z) for dy, z in pr] for x in np.arange(s0 - 90, s1 + 200, 4.0)], [st], coll, sub=0)
    pm = C.box('hw_post', (.11, .16, .86), (0, 0, -900), st, coll, bevel=.01).data
    def dup(me, n, loc):
        o = bpy.data.objects.new(n, me); coll.objects.link(o); o.location = loc; return o
    [dup(pm, 'hw_post', (float(x), 9.02, .36)) for x in np.arange(s0 - 40, s1 + 90, 3.8)]
    rr, rw = C.box('hw_rf', (.02, .06, .09), (0, 0, -900), emit_mat('hw_rfm', (1.0, .30, .02), 0.8), coll).data, None
    [dup(rr, 'hw_rf', (float(x) - .06, 8.80, .84)) for x in np.arange(s0 - 40, s1 + 90, 15.2)]
    if poles:                                                             # double lamp posts in the median: they sell the speed
        tb = [(0, 0, 0), (0, 0, 4.4), (0, 0, 8.6)]; po = tube('hw_pole', tb, .085, st, coll, 4); arm = tube('hw_arm', [(0, -2.3, 9.35), (0, -1.0, 9.15), (0, 0, 8.6), (0, 1.0, 9.15), (0, 2.3, 9.35)], .05, st, coll, 4); hd = C.box('hw_hd', (.24, .75, .10), (0, 0, 0), st, coll, bevel=.03); [setattr(o, 'location', (0, 0, -900)) for o in (po, arm, hd)]
        for x in np.arange(s0 - 50, s1 + 330, 27.0):
            dup(po.data, 'hw_pole', (float(x), -8.95, .15)); dup(arm.data, 'hw_arm', (float(x), -8.95, .15)); [dup(hd.data, 'hw_hd', (float(x), -8.95 + y, 9.5)) for y in (-2.6, 2.6)]
    if trees:
        for x in np.arange(s0 - 20, s1 + 60, 1.9):                         # flowering-size bushes in the median
            put(rn.choice(('shrub_03', 'shrub_04')), coll, Vector((float(x) + rn.uniform(-.5, .5), -8.95 + rn.uniform(-.9, .9), .12)), rn.uniform(0, 6.3), rn.uniform(1.3, 2.3))
        for i in range(120):
            x = rn.uniform(s0 - 60, s1 + 260); v = rn.uniform(13.5, 60) if rn.random() < .62 else -rn.uniform(26, 70); put(rn.choice(('tree_small_02', 'island_tree_02')), coll, Vector((x, v, gz(x, v) - .15)), rn.uniform(0, 6.3), rn.uniform(1.0, 2.0))
        for i in range(90):
            x = rn.uniform(s0 - 20, s1 + 60); v = rn.uniform(10.3, 13.0); put(rn.choice(('shrub_03', 'shrub_04')), coll, Vector((x, v, gz(x, v))), rn.uniform(0, 6.3), rn.uniform(.8, 1.7))
        clear_road()
    return rd


# ================================================================ tyres
def rubber(name='ty_rub', dust=0.35, wear=0.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = C.mat(name, (0.020, 0.020, 0.022), rough=0.72); nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]; tc = nd.new('ShaderNodeTexCoord'); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 11; ns.inputs['Detail'].default_value = 7; ln.new(tc.outputs['Object'], ns.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.44; mr.inputs[2].default_value = 0.76; mr.inputs[4].default_value = dust; ln.new(ns.outputs[0], mr.inputs[0]); mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0.017, 0.017, 0.019, 1); mx.inputs[7].default_value = (0.16, 0.135, 0.105, 1); ln.new(mr.outputs[0], mx.inputs[0]); ln.new(mx.outputs[2], p.inputs['Base Color'])
    n2 = nd.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 420; ln.new(tc.outputs['Object'], n2.inputs[0]); b = nd.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.25; b.inputs['Distance'].default_value = 0.0006; ln.new(n2.outputs[0], b.inputs['Height']); ln.new(b.outputs[0], p.inputs['Normal']); return m


def tprof(r, h, rin):
    """outer profile from bead to bead: (y, radius, tread weight 0..1, sidewall weight)"""
    P_ = [(-h * .74, rin, 0, 0), (-h * .84, rin + .006, 0, 0), (-h * .95, lerp(rin, r, .24), 0, .4), (-h * 1.0, lerp(rin, r, .46), 0, 1), (-h * .985, lerp(rin, r, .66), 0, 1), (-h * .94, lerp(rin, r, .82), 0, .5), (-h * .87, lerp(rin, r, .925), .5, 0)]
    ys = [-.80, -.70, -.60, -.52, -.505, -.44, -.425, -.33, -.22, -.115, -.10, -.03, .03, .10, .115, .22, .33, .425, .44, .505, .52, .60, .70, .80]; T = [(y * h, r - .010 * abs(y) ** 3.2, 1.0, 0) for y in ys]
    return P_ + T + [(-a, b, c, d) for a, b, c, d in reversed(P_)]


def tyre_pt(r, h, rin, N=54):
    pf = tprof(r, h, rin)
    def g(j, a):
        y, q, t, sw = pf[j]; u = y / h
        if t >= 1.0:
            if .425 <= abs(u) <= .505 and (abs(abs(u) - .4725) < .034): q -= .0085                                     # two wide grooves
            if abs(u) <= .10 and abs(u) > .0 and abs(abs(u) - .065) < .036: q -= .0085                                    # centre grooves
            ph = (a / (2 * math.pi) * N + (.55 * abs(u) if abs(u) < .43 else .20 + .35 * abs(u))) % 1.0
            if ph < (.16 if abs(u) > .5 else .11) and not abs(u) < .03: q -= .0070 if abs(u) > .5 else .0055             # cross grooves
        elif t > 0:
            if (a / (2 * math.pi) * N + .395) % 1.0 < .30: q -= .0045
        elif sw > .3:
            y += math.copysign(.0011, y) * (1 if (a / (2 * math.pi) * 150) % 1.0 < .5 else 0) * (1 if sw > .9 and j in (3, len(pf) - 4) else 0)
        return y, q
    return pf, g


def tyre_mesh(name, coll, m, r=HR_, w=.20, rin=None, nseg=486, a0=0.0, a1=2 * math.pi, warp=None, mats=None):
    """tyre about the y axis; warp(y, radius, angle, j) -> (y, radius) bends it"""
    h = w / 2; rin = rin or r * .70; pf, g = tyre_pt(r, h, rin); full = abs(a1 - a0 - 2 * math.pi) < 1e-6; n = max(2, int(nseg * (a1 - a0) / (2 * math.pi))); bm = bmesh.new(); R_ = []
    for i in range(n if full else n + 1):
        a = a0 + (a1 - a0) * i / n; row = []
        for j in range(len(pf)):
            y, q = g(j, a)
            if warp: y, q = warp(y, q, a, j)
            row.append(bm.verts.new((q * math.cos(a), y, q * math.sin(a))) if q is not None else None)
        R_.append(row)
    for i in range(n):
        A_, B_ = R_[i], R_[(i + 1) % len(R_)]
        for j in range(len(pf) - 1):
            v = (A_[j], A_[j + 1], B_[j + 1], B_[j])
            if None not in v:
                f = bm.faces.new(v); f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS'); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    sd = o.modifiers.new('so', 'SOLIDIFY'); sd.thickness = .007; sd.offset = -1; md = o.modifiers.new('es', 'EDGE_SPLIT'); md.split_angle = math.radians(32); return o


def rim(name, coll, side, r=HR_, w=.20, n=5, m=None, dark=None):
    """alloy wheel: barrel, lip, twin spokes, hub, bolts, valve, brake disc behind"""
    m = m or C.mat('ty_alloy', (0.62, 0.64, 0.67), rough=0.22, metal=0.95); dk = dark or C.mat('ty_dk', (0.05, 0.05, 0.055), rough=0.5, metal=0.6); e = new_empty(name, coll); h = w / 2; ri = r * .70; y = side * h; ob = [lathe(name + '_b', [(-y * .80, ri + .008), (-y * .84, ri - .002), (-y * .60, ri - .014), (y * .62, ri - .016), (y * .80, ri - .006), (y * .86, ri + .010), (y * .90, ri + .010), (y * .90, ri - .004), (y * .74, ri - .024), (y * .60, ri - .026)], m, coll, 128)]
    for k in range(n):
        a = k * 2 * math.pi / n
        for d in (-.20, .20):
            V = []
            for u in np.linspace(0, 1, 7):
                q = lerp(r * .12, ri - .012, u); aa = a + d * (.55 + .45 * u); c = Vector((q * math.cos(aa), y * lerp(.50, .76, u ** .8), q * math.sin(aa))); tn = Vector((-math.sin(aa), 0, math.cos(aa))); wd = lerp(.019, .013, u); V.append([tuple(c + tn * wd * x + Vector((0, side * z, 0))) for x, z in ((-1, -.016), (-1, .000), (-.72, .006), (.72, .006), (1, .000), (1, -.016))])
            ob.append(grid_mesh(name + '_s', V, [m], coll, sub=1))
    ob.append(lathe(name + '_h', [(y * .30, 0), (y * .30, r * .155), (y * .58, r * .150), (y * .64, r * .120), (y * .64, r * .075), (y * .70, r * .068), (y * .71, 0)], m, coll, 64))
    for k in range(5):
        a = (k + .5) * 2 * math.pi / 5; ob.append(C.cyl(name + '_n', .0085, .016, (r * .112 * math.cos(a), y * .655, r * .112 * math.sin(a)), dk, coll, verts=6, rot=(math.pi / 2, 0, 0)))
    ob.append(lathe(name + '_d', [(-y * .05, r * .14), (-y * .05, r * .56), (y * .10, r * .56), (y * .10, r * .14)], C.mat('ty_disc', (0.45, 0.45, 0.46), rough=0.3, metal=0.9), coll, 96)); ob.append(lathe(name + '_dr', [(-y * .30, 0), (-y * .30, r * .60), (-y * .28, r * .60), (-y * .28, 0)], dk, coll, 48))
    va = 2 * math.pi / n * .5; ob.append(C.cyl(name + '_v', .0045, .034, ((ri - .030) * math.cos(va), y * .80, (ri - .030) * math.sin(va)), dk, coll, verts=16, rot=(math.pi / 2, 0, 0)))
    for o in ob: o.parent = e
    return e


def torn_warp(seed=2, gap=(0.10, 2.55), sag=.80):
    """burst: a big hole blown in the crown, the rest hangs loose and wavy"""
    n = lambda a, j, k: mnoise.noise(Vector((math.cos(a) * k + seed, math.sin(a) * k, j * .16)))
    def wf(y, q, a, j):
        g0, g1 = gap; c = abs(j - 18.5) / 18.5; edge = .30 * n(a, j, 3.3) + .10 * n(a, j * 2.7, 11.0); mid = (g0 + g1) / 2; hw = (g1 - g0) / 2; d = abs(a - mid) - hw * (1 - .55 * max(0, c - .52) ** .8) + edge
        if d < 0 and c < .95 - .10 * n(a, 7, 4.0): return 0, None
        near = math.exp(-max(0, d) / .32); k = max(0.0, 1 - c * 1.05); lo = lerp(1.0, sag, k); q = q * (lo + .030 * n(a, j, 6.0) * k) + near * k * .060 * (1 + n(a, 3, 2.0)); y = y * (1 + .22 * (1 - k) * (1 - c)) + .016 * n(a, j, 5.0) + near * .020 * n(a, j + 40, 7.0); return y, q
    return wf


def car_tyre(R, coll, burst=None, w=.20):
    """real rubber and alloys on the see-through car.  burst = wheel index that is torn (0 front right, 1 front left, 2 rear right, 3 rear left)"""
    ru = rubber(); out = []
    for i, e in enumerate(R['wheels']):
        for o in list(e.children): bpy.data.objects.remove(o, do_unlink=True)
        sd = -1 if i in (0, 2) else 1; rm = rim('ry%d' % i, coll, sd, w=w); rm.parent = e
        if i == burst:
            t = tyre_mesh('tt%d' % i, coll, ru, w=w, warp=torn_warp()); t.parent = e; fl = []
            for k, (a, L) in enumerate(((2.35, .42), (3.6, .30), (5.0, .36), (.15, .26))):                     # loose tread strips that whip round
                V = [[((HR_ * .93 + .10 * u ** 1.5 * L / .4) * math.cos(a - u * L / HR_ * .9), (x * .5 + .1 * math.sin(k + u * 3)) * w * (1 - .55 * u), (HR_ * .93 + .10 * u ** 1.5 * L / .4) * math.sin(a - u * L / HR_ * .9)) for x in np.linspace(-.5, .5, 5)] for u in np.linspace(0, 1, 10)]; o = grid_mesh('fl%d' % k, V, [ru], coll, sub=1); o.modifiers.new('so', 'SOLIDIFY').thickness = .009; o.parent = e; fl.append(o)
            out.append((t, fl))
        else:
            t = tyre_mesh('tt%d' % i, coll, ru, w=w, nseg=486); t.parent = e; out.append(t)
    return out


def lean(R, i, d=.062):
    """rest pose of a car standing on the bare rim of wheel i: (roll, pitch) in radians for the body, wheel lowered"""
    x, y = R['wheels'][i].location.x, R['wheels'][i].location.y; R['wheels'][i].location.z = HR_ - d; return (-1 if y > 0 else 1) * d * .55 / 1.49, (1 if x > 0 else -1) * d * .5 / 2.53


def chunks(coll, F, c, f0, n=34, seed=1, r=HR_, w=.20, v0=(2.0, 8.0), base=(0, 0, 0), drag=0.6, ground=0.0, side=1, scale=1.0, mat=None, arc=(-.2, 3.4), t_scale=1.0, grav=9.8):
    """pieces of tread and cord thrown out of the tyre at frame f0; c = wheel centre; base = velocity shared by all of them"""
    rn = random.Random(seed); ru = mat or rubber(); out = []
    for i in range(n):
        a = rn.uniform(*arc); da = rn.choice((.05, .08, .12, .18, .30)) * rn.uniform(.8, 1.3); j0 = rn.randrange(7, 24); jn = rn.randrange(4, 14); h = w / 2; pf, g = tyre_pt(r, h, r * .70); V = []; ns = max(4, int(da / (2 * math.pi) * 486)); j1 = min(len(pf) - 7, j0 + jn); pc = Vector((r * math.cos(a + da / 2), (pf[j0][0] + pf[j1][0]) / 2, r * math.sin(a + da / 2)))
        for k in range(ns + 1):
            row = []
            for j in range(j0, j1 + 1):
                y, q = g(j, a + da * k / ns); jj = .010 * mnoise.noise(Vector((k * .5, j * .5, i))); row.append(tuple((Vector((q * math.cos(a + da * k / ns + jj * .8), y + jj, q * math.sin(a + da * k / ns + jj * .8))) - pc) * scale))
            V.append(row)
        o = grid_mesh('ck%d_%d' % (seed, i), V, [ru], coll, sub=0); so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = .011 * scale; so.offset = -1; es = o.modifiers.new('es', 'EDGE_SPLIT'); es.split_angle = math.radians(35)
        p0 = Vector(c) + pc * scale; d = Vector((math.cos(a), side * rn.uniform(.05, 1.0), math.sin(a) * .9)).normalized(); v = d * rn.uniform(*v0) + Vector((rn.gauss(0, .5), rn.gauss(0, .5), rn.uniform(0, 1.6))); wx = Vector((rn.uniform(-14, 14), rn.uniform(-22, 22), rn.uniform(-14, 14))); o.rotation_mode = 'XYZ'; p, q = p0.copy(), Vector((0, 0, 0)); vv = v.copy(); gr = 0
        for f in range(-1, F + 3):
            if f > f0:
                for _ in range(4):
                    dt = t_scale / 120; vv += Vector((0, 0, -grav)) * dt; vv -= (vv - Vector(base)) * drag * dt; p += vv * dt; q += wx * dt
                    if ground is not None and p.z < ground + .015 and vv.z < 0: p.z = ground + .015; vv.z *= -.38; vv.x = lerp(vv.x, base[0], .35); vv.y *= .7; wx *= .7
            o.location = p; o.rotation_euler = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); on_ = f >= f0; o.hide_render = not on_; o.keyframe_insert('hide_render', frame=f)
        lin(o); out.append(o)
    return out


def strips(coll, F, c, f0, n=7, seed=4, r=HR_, w=.20, base=(0, 0, 0), t_scale=.5, aim=Vector((.6, .75, .1)), spread=.42, v0=(3.0, 7.5), grav=9.8, ground=0.0, mat=None):
    """long curled bands of tread, thrown along aim (= towards the lens), turning over as they fly"""
    rn = random.Random(seed); ru = mat or rubber(); out = []; pf, g = tyre_pt(r, w / 2, r * .70); jl = len(pf)
    for i in range(n):
        a = rn.uniform(-.3, 2.6); da = rn.uniform(.45, 1.15); j0 = rn.randrange(6, 14); j1 = min(jl - 7, j0 + rn.randrange(9, 18)); open_ = rn.uniform(.25, .85); tw = rn.uniform(-.9, .9); ns = int(da / (2 * math.pi) * 486); V = []; R1 = r / (1 - open_ * .75)
        for k in range(ns + 1):
            x = (k / ns - .5) * da * r; th = x / R1; row = []; q0, q1 = k / ns, 1 - k / ns; fray = lambda j, e: max(0.0, .10 - e) * 2.2 * (1 + mnoise.noise(Vector((j * .7, i, 5.0))) * 1.6)
            for j in range(j0, j1 + 1):
                y, q = g(j, a + da * k / ns); y -= (pf[j0][0] + pf[j1][0]) / 2; dz = q - r + .012 * mnoise.noise(Vector((k * .05, j * .3, i))); p = Vector(((R1 + dz) * math.sin(th) + .05 * mnoise.noise(Vector((j * .8, i, k > ns / 2))) * (1 if min(q0, q1) < .06 else 0), y, (R1 + dz) * math.cos(th) - R1)); p = Matrix.Rotation(tw * (k / ns - .5), 3, 'X') @ p; row.append(tuple(p))
            V.append(row)
        o = grid_mesh('st%d_%d' % (seed, i), V, [ru], coll, sub=0); so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = .010; so.offset = -1; es = o.modifiers.new('es', 'EDGE_SPLIT'); es.split_angle = math.radians(35)
        p = Vector(c) + Vector((r * .8 * math.cos(a), .06, r * .8 * math.sin(a))); d = (Vector(aim).normalized() + Vector([rn.gauss(0, spread) for _ in range(3)]) + Vector((0, 0, .25))).normalized(); vv = d * rn.uniform(*v0); wx = Vector((rn.uniform(-9, 9), rn.uniform(-15, 15), rn.uniform(-9, 9))); q = Vector((0, a, 0)); o.rotation_mode = 'XYZ'
        for f in range(-1, F + 3):
            if f > f0:
                for _ in range(4):
                    dt = t_scale / 120; vv += Vector((0, 0, -grav)) * dt; vv -= (vv - Vector(base)) * .5 * dt; p = p + vv * dt; q = q + wx * dt
                    if ground is not None and p.z < ground + .03 and vv.z < 0: p.z = ground + .03; vv.z *= -.35; wx *= .7
            o.location = p; o.rotation_euler = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.hide_render = f < f0; o.keyframe_insert('hide_render', frame=f)
        lin(o); out.append(o)
    return out


def show(o, f0, on=True, F=200):
    """visible from frame f0 (on=True) or until f0"""
    for q in ([o] + list(o.children_recursive)):
        q.hide_render = on; q.keyframe_insert('hide_render', frame=-2); q.hide_render = not on; q.keyframe_insert('hide_render', frame=f0)


# ================================================================ rolling, squashing tyre (every frame is a shape key, so motion blur stays right)
def dyn_tyre(name, coll, F, rot, H, infl=lambda f: 0.0, r=HR_, w=.20, half=False, m=None, nseg=324, x0=0.0):
    """rot(f) rolled angle, H(f) height of the wheel centre above the floor z = 0 (< r squashes the tyre), infl(f) -1..1.5 over-inflation.  half = only the far half (y > 0), to look inside"""
    h = w / 2; rin = r * .70; pf, g = tyre_pt(r, h, rin, N=54); js = [j for j in range(len(pf)) if not half or pf[j][0] > 0]; Y, Q, TH = [], [], []
    for i in range(nseg):
        a = 2 * math.pi * i / nseg
        for j in js:
            y, q = g(j, a); Y.append(y); Q.append(q); TH.append(a)
    Y, Q, TH = map(np.array, (Y, Q, TH)); SW = np.clip((r - .012 - Q) / (r - .012 - rin), 0, 1); sg = np.sign(Y); nj = len(js)
    def shape(f):
        aw = TH - rot(f); dn = -np.sin(aw); Hf = H(f); k = infl(f); qm = np.where(dn > .15, Hf / np.maximum(dn, .15), 9.0); q = Q + k * .020 * (1 - (Y / h) ** 2 * .8) * (1 - SW) ; y = Y + sg * k * .016 * np.sin(np.pi * SW); d = np.clip(q - qm, 0, None) * (1 - SW) ** .8; q = q - d; dm = max(0.0, r - Hf); wa = np.exp(-((np.mod(aw + np.pi / 2 + np.pi, 2 * np.pi) - np.pi) / .62) ** 2); y = y + sg * dm * .62 * wa * np.sin(np.pi * np.clip(SW * .9 + .06, 0, 1)); y = y + sg * dm * .15 * wa * (1 - SW); return np.stack([x0 + q * np.cos(aw), y, Hf + q * np.sin(aw)], 1)
    V0 = shape(0); fc = [(i * nj + j, i * nj + j + 1, ((i + 1) % nseg) * nj + j + 1, ((i + 1) % nseg) * nj + j) for i in range(nseg) for j in range(nj - 1)]; me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V0], [], fc); me.polygons.foreach_set('use_smooth', [True] * len(fc)); me.materials.append(m or rubber('ty_clean', dust=0.0)); o = bpy.data.objects.new(name, me); coll.objects.link(o); o.shape_key_add(name='b'); me.shape_keys.use_relative = True
    for f in range(-1, F + 3):
        k = o.shape_key_add(name='f%d' % f, from_mix=False); k.data.foreach_set('co', shape(f).astype(np.float32).ravel())
        for g_, v in ((f - 1, 0), (f, 1), (f + 1, 0)): k.value = v; k.keyframe_insert('value', frame=g_)
    lin(me.shape_keys); sd = o.modifiers.new('so', 'SOLIDIFY'); sd.thickness = .010; sd.offset = -1; sd.use_even_offset = False
    if half:
        sd.thickness = .013; me.materials.append(C.mat('ty_cut', (.62, .64, .68), rough=.55)); sd.material_offset_rim = 1; sd.use_rim = True
    if not half:
        md = o.modifiers.new('es', 'EDGE_SPLIT'); md.split_angle = math.radians(32)
    return o


def heat_mat(name='ty_heat', col=(0.020, 0.020, 0.022), rough=0.6):
    """dark rubber that glows low down in the world (where it is squeezed); returns (material, strength socket, height-range node)"""
    m = C.mat(name, col, rough=rough); nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]; ge = nd.new('ShaderNodeNewGeometry'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(ge.outputs['Position'], sx.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .30; mr.inputs[2].default_value = .015; ln.new(sx.outputs[2], mr.inputs[0]); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 9; ln.new(ge.outputs['Position'], ns.inputs[0]); ml = nd.new('ShaderNodeMath'); ml.operation = 'MULTIPLY_ADD'; ml.inputs[1].default_value = .5; ml.inputs[2].default_value = -.25; ln.new(ns.outputs[0], ml.inputs[0]); ad = nd.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.use_clamp = True; ln.new(mr.outputs[0], ad.inputs[0]); ln.new(ml.outputs[0], ad.inputs[1])
    cr = nd.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = 0.05, (0, 0, 0, 1); e[1].position, e[1].color = 1.0, (1.0, .42, .06, 1)
    for ps, c in ((.35, (.35, .008, .001, 1)), (.68, (1.0, .10, .006, 1))): q = e.new(ps); q.color = c
    gn = nd.new('ShaderNodeMath'); gn.operation = 'MULTIPLY'; gn.inputs[1].default_value = 1.0; ln.new(ad.outputs[0], gn.inputs[0]); ln.new(gn.outputs[0], cr.inputs[0]); ln.new(cr.outputs[0], p.inputs['Emission Color'])
    if name == 'ty_heat':                                                # hottest in the flexing side wall, cooler under the tread
        my = nd.new('ShaderNodeMapRange'); my.interpolation_type = 'SMOOTHSTEP'; my.inputs[1].default_value = .015; my.inputs[2].default_value = .098; my.inputs[3].default_value = .30; ab = nd.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; ln.new(sx.outputs[1], ab.inputs[0]); ln.new(ab.outputs[0], my.inputs[0]); m2 = nd.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; ln.new(gn.outputs[0], m2.inputs[0]); ln.new(my.outputs[0], m2.inputs[1]); ln.new(m2.outputs[0], cr.inputs[0])
    return m, p.inputs['Emission Strength'], gn.inputs[1], mr


def dial_png(path='/home/user/projecttyre/assets/dial.png'):
    from PIL import Image, ImageDraw, ImageFont
    S = 1024; im = Image.new('RGB', (S, S), (244, 244, 240)); d = ImageDraw.Draw(im); c = S / 2; ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 74); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 58); A_ = lambda v: math.radians(225 - 270 * v / 60)
    for v0, v1, col in ((0, 26, (214, 32, 24)), (26, 30, (240, 170, 20)), (30, 37, (30, 160, 60)), (37, 60, (240, 170, 20))):
        for i in range(200):
            a, b = A_(lerp(v0, v1, i / 200)), A_(lerp(v0, v1, (i + 1.3) / 200)); d.polygon([(c + q * math.cos(t), c - q * math.sin(t)) for q, t in ((470, a), (470, b), (415, b), (415, a))], fill=col)
    for v in range(0, 61, 2):
        a = A_(v); q = 345 if v % 10 == 0 else 375; d.line([(c + q * math.cos(a), c - q * math.sin(a)), (c + 408 * math.cos(a), c - 408 * math.sin(a))], fill=(20, 20, 22), width=12 if v % 10 == 0 else 6)
        if v % 10 == 0: d.text((c + 285 * math.cos(a), c - 285 * math.sin(a)), str(v), font=ft, fill=(20, 20, 22), anchor='mm')
    d.text((c, c + 190), 'PSI', font=f2, fill=(20, 20, 22), anchor='mm'); im.save(path); return path


def gauge(coll, F, val, R=.038):
    """round tyre-pressure gauge, face towards -Z' ... returns root empty: dial in the local XY plane looking along +Z, brass stem along -Y"""
    from pedal_sets import img_mat
    root = new_empty('gg', coll); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); vs = [bm.verts.new((R * math.cos(2 * math.pi * k / 96), R * math.sin(2 * math.pi * k / 96), .012)) for k in range(96)]; fc = bm.faces.new(vs)
    for l in fc.loops: l[uvl].uv = (.5 + l.vert.co.x / (2 * R), .5 + l.vert.co.y / (2 * R))
    me = bpy.data.meshes.new('gg_d'); bm.to_mesh(me); bm.free(); me.materials.append(img_mat('gg_dial', dial_png(), emit=0.35, rough=0.4)); dl = bpy.data.objects.new('gg_d', me); coll.objects.link(dl)
    red, chrome, brass, blk = C.mat('gg_red', (0.62, 0.018, 0.012), rough=0.35, coat=0.6), C.mat('gg_ch', (0.75, 0.76, 0.78), rough=0.12, metal=1.0), C.mat('gg_br', (0.72, 0.50, 0.18), rough=0.25, metal=1.0), C.mat('gg_bk', (0.02, 0.02, 0.022), rough=0.6); ob = [dl, C.cyl('gg_body', R * 1.10, .026, (0, 0, -.003), red, coll, verts=96), torus('gg_bz', R * 1.05, R * .075, (0, 0, .012), chrome, coll), torus('gg_bt', R * 1.13, R * .10, (0, 0, -.006), blk, coll)]
    n = new_empty('gg_n', coll, (0, 0, .0150)); nb = bar('gg_nb', (-R * .18, 0, 0), (R * .80, 0, 0), R * .045, C.mat('gg_nm', (0.03, 0.03, 0.03), rough=0.4), coll, depth=.0010); nb.parent = n; ob += [n, C.cyl('gg_cp', R * .10, .004, (0, 0, .0155), chrome, coll, verts=40)]
    ob += [C.cyl('gg_st', .0055, .030, (0, -R * 1.10 - .012, -.003), brass, coll, verts=6, rot=(math.pi / 2, 0, 0)), C.cyl('gg_nt', .0080, .012, (0, -R * 1.10 - .010, -.003), brass, coll, verts=6, rot=(math.pi / 2, 0, 0)), C.cyl('gg_ck', .0085, .022, (0, -R * 1.10 - .036, -.003), brass, coll, verts=48, rot=(math.pi / 2, 0, 0)), C.cyl('gg_rb', .0100, .008, (0, -R * 1.10 - .046, -.003), blk, coll, verts=48, rot=(math.pi / 2, 0, 0))]
    fa = new_empty('gg_face', coll); fa.parent = root
    for o in ob: o.parent = fa if o.name.startswith(('gg_d', 'gg_n', 'gg_cp')) and not o.name.startswith(('gg_nt', 'gg_nb')) else n if o.name.startswith('gg_nb') else root
    for f in range(0, F + 2): n.rotation_euler = (0, 0, math.radians(225 - 270 * val(f) / 60)); n.keyframe_insert('rotation_euler', frame=f)
    return root


def cool(R):
    """this reel is about tyres: the see-through car's handbrake parts turn quiet blue"""
    for nm, c, k in (('xc_hot', (0.05, 0.26, 0.85), .5), ('xc_hot2', (0.25, 0.60, 1.0), .6), ('xc_cable', (0.10, 0.36, 0.95), .4)):
        m = bpy.data.materials.get(nm)
        if not m: continue
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION': n.inputs[0].default_value = (*c, 1); n.inputs[1].default_value *= k
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Base Color'].default_value = (*[x * .5 for x in c], 1); n.inputs['Emission Color'].default_value = (*c, 1); n.inputs['Emission Strength'].default_value *= k
    return R


def air(coll, F, rot, H, u, n=95, seed=3, r=HR_):
    """hot air in the hollow of the cut tyre: little glowing beads that race round, faster and redder with the heat u(f)"""
    rn = random.Random(seed); m, p = glow_mat_('air_b'); me = C.cyl('air', .0, .0, (0, 0, -900), m, coll, verts=3) if False else None
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.0036); mm = bpy.data.meshes.new('air'); bm.to_mesh(mm); bm.free(); mm.materials.append(m); [setattr(q, 'use_smooth', True) for q in mm.polygons]
    for f in range(0, F + 2): p[0].default_value = (1.0, lerp(.42, .16, u(f)), lerp(.10, .02, u(f)), 1); p[0].keyframe_insert('default_value', frame=f); p[1].default_value = 2.0 + 5.0 * u(f); p[1].keyframe_insert('default_value', frame=f)
    for i in range(n):
        o = bpy.data.objects.new('air%d' % i, mm); coll.objects.link(o); a0 = rn.uniform(0, 6.283); q0 = rn.uniform(.245, .287); y0 = rn.uniform(.012, .070); w = rn.uniform(.7, 1.15); a = a0; k = rn.uniform(.6, 1.3); o.scale = (k, k, k)
        for f in range(-1, F + 3):
            a -= (rot(f + 1) - rot(f)) * w; j = .25 + 1.0 * u(f); aw = a + .05 * j * math.sin(f * (.9 + w) + i); q = q0 + .010 * j * math.sin(f * 1.3 * w + i * 2.1); dn = -math.sin(aw)
            if dn > .2: q = min(q, H(f) / dn - .020)
            o.location = (q * math.cos(aw), y0 + .010 * j * math.sin(f * 1.1 + i * 1.7), H(f) + q * math.sin(aw)); o.keyframe_insert('location', frame=f)
        lin(o)


def glow_mat_(name):
    m = emit_mat(name, (1, .3, .05), 3.0); from fail_base import ecol; return m, ecol(m).inputs
