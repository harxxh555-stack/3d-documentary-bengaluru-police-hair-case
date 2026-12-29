"""SIM reel: phone, SIM card, tray, circuit board, box, desk, tower, server room, scam desk.
Hand shots are life size (K = 1); everything else is built 10 x life size (K = 10).  Phone: front faces -y, top +z; lay() puts it on its back."""
import sys, os
S_ = '/home/user/projectsim/scripts'; R_ = '/home/user/projectsim'
for p in ('/home/user/projectgeyser/scripts', S_): sys.path.insert(0, p)
import sim_edl; sys.modules['gey_edl'] = sim_edl
if '--' not in sys.argv: sys.argv.append('--')
if not any(a.startswith('out=') for a in sys.argv): sys.argv.append('out=/home/user/projectsim/renders/frames')
from gey_base import *
import fail_base as FB
from sim_edl import AT, WT, ST, EN
R_ = '/home/user/projectsim'; S_ = R_ + '/scripts'; UI = R_ + '/renders/ui/'; at = lambda t: (t - ST.get(SHOT, 0)) * FPS + 1
PW, PH, PT, PR = .0716, .1500, .0082, .0118                  # phone width, height, thickness, corner radius
SLZ = .026                                                   # slot centre on the right side, above the middle
GRN, RED, BLU, GLD = (.03, .95, .22), (1, .03, .02), (.05, .42, 1.0), (1.0, .62, .18)
fbm_ = lambda p: mnoise.noise(Vector(p))


# ---------------------------------------------------------------- small mesh tools
def rrect(w, h, r, n=10, cut=0.0):
    """outline (x, z) of a rounded rectangle, counter-clockwise; cut = cut corner (top right) like on a SIM"""
    P_ = []
    for k, (sx, sz, a0) in enumerate(((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))):
        if k == 0 and cut: P_ += [(w / 2, h / 2 - cut), (w / 2 - cut, h / 2)]; continue
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); P_.append((sx * (w / 2 - r) + r * math.cos(a), sz * (h / 2 - r) + r * math.sin(a)))
    return P_


def inset(P_, d, w, h): return [(x * (1 - 2 * d / w), z * (1 - 2 * d / h)) for x, z in P_]


def plate(name, P_, prof, m, par=None, loc=(0, 0, 0), w=1.0, h=1.0, caps=(True, True), uv=False, es=35):
    """outline extruded along y.  prof = [(inset, y), ...] from front (-y) to back"""
    bm = bmesh.new(); L = [[bm.verts.new((x, y, z)) for x, z in inset(P_, d, w, h)] for d, y in prof]; n = len(P_)
    for a, b in zip(L, L[1:]):
        for i in range(n): f = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])); f.smooth = True
    if caps[0]: bm.faces.new(L[0])
    if caps[1]: bm.faces.new(L[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if uv:
        u_ = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            for l in f.loops: l[u_].uv = (l.vert.co.x / w + .5, l.vert.co.z / h + .5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc; o.parent = par
    if es: e_ = o.modifiers.new('es', 'EDGE_SPLIT'); e_.split_angle = math.radians(es)
    return o


def box(name, s_, p, m, par=None, bevel=.0002, rot=None):
    o = C.box(name, s_, p, m, coll, bevel=bevel); o.parent = par
    if rot: o.rotation_euler = rot
    return o


def cyl(name, r, h, p, m, par=None, rot=(0, 0, 0), verts=40):
    o = C.cyl(name, r, h, p, m, coll, verts=verts, rot=rot); o.parent = par; return o


# ---------------------------------------------------------------- materials
MM = {}
def mt():
    if MM: return MM
    MM.update(frame=C.mat('p_frame', (.30, .32, .36), rough=.24, metal=1.0), back=C.mat('p_back', (.035, .060, .110), rough=.30, coat=.9), black=C.mat('p_black', (.004, .004, .005), rough=.05, coat=1), steel=C.mat('p_steel', (.56, .58, .61), rough=.27, metal=1.0), dsteel=C.mat('p_dsteel', (.20, .21, .23), rough=.35, metal=.9), gold=C.mat('p_gold', (1.0, .60, .20), rough=.20, metal=1.0), pcb=C.mat('p_pcb', (.006, .085, .120), rough=.32, coat=.6), ic=C.mat('p_ic', (.012, .013, .015), rough=.42), batt=C.mat('p_batt', (.030, .032, .037), rough=.36, coat=.3), flex=C.mat('p_flex', (.55, .20, .04), rough=.35, metal=.4),
              white=C.mat('p_white', (.82, .83, .85), rough=.33, coat=.35), card=C.mat('p_card', (.80, .82, .86), rough=.30, coat=.5), dark=C.mat('p_dark', (.02, .022, .026), rough=.4), rub=C.mat('p_rub', (.015, .015, .017), rough=.75), box=C.mat('p_box', (.86, .86, .87), rough=.45, coat=.15), boxin=C.mat('p_boxin', (.60, .61, .64), rough=.6), lens=C.mat('p_lens', (.004, .006, .014), rough=.02, coat=1), copper=C.mat('p_cop', (.75, .30, .12), rough=.3, metal=1.0))
    return MM


def ui_mat(name, path, e=1.4, n=0, on=None, rough=.05):
    """screen: black glass that glows with a picture (or a numbered sequence of n pictures)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; p = bs(m); p.inputs['Base Color'].default_value = (.004, .004, .005, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = .6; p.inputs['Coat Roughness'].default_value = .02; t = nd.new('ShaderNodeTexImage'); t.extension = 'EXTEND'; im = bpy.data.images.load(path); t.image = im
    if n: im.source = 'SEQUENCE'; t.image_user.frame_duration = n; t.image_user.frame_start = 1; t.image_user.frame_offset = 0; t.image_user.use_auto_refresh = True
    ln.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e
    if on: keyed(p, 'Emission Strength', lambda f: e * on(f))
    return m


def fade_mat(m, k):
    """k(f) = how much of the material is there (1 = solid, 0 = gone)"""
    nd, ln = m.node_tree.nodes, m.node_tree.links; out = next(n for n in nd if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; mx = nd.new('ShaderNodeMixShader'); tr = nd.new('ShaderNodeBsdfTransparent'); v = nd.new('ShaderNodeValue'); ln.new(v.outputs[0], mx.inputs[0]); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(src, mx.inputs[2]); ln.new(mx.outputs[0], out.inputs[0])
    for f in range(0, F + 2): v.outputs[0].default_value = k(f); v.outputs[0].keyframe_insert('default_value', frame=f)
    return m


# ---------------------------------------------------------------- the phone
def phone(nm='ph', K=1.0, screen=None, inside=False, tray=True, col=None, old=False, front=True, back=True):
    """screen = material of the display.  returns root (scale K); root['tray'] is moved with tray_out()"""
    M = mt(); r = new_empty(nm, coll); r.scale = (K,) * 3; o_ = rrect(PW, PH, PR if not old else .008, 14); t = PT / 2; fm = M['frame'] if not old else C.mat('p_oldf', (.16, .16, .17), rough=.38, metal=.8)
    prof = [(.0010, -t), (.0004, -t + .0004), (0, -t + .0014), (0, t - .0014), (.0004, t - .0004), (.0010, t)]
    plate(nm + 'fr', o_, prof, fm, r, w=PW, h=PH, caps=(False, False))
    if back:
        plate(nm + 'bk', o_, [(.0010, t - .0003), (.0011, t), (.0016, t + .00015)], col or M['back'], r, w=PW, h=PH, caps=(False, True)); ci = rrect(.033, .035, .0085, 10); plate(nm + 'ci', ci, [(0, t), (0, t + .0012), (.0006, t + .0016)], col or M['back'], r, (-PW / 2 + .021, 0, PH / 2 - .022), w=.033, h=.035, caps=(False, True))
        for dx, dz in ((-.0075, .0078), (.0078, -.0002), (-.0075, -.0082)): p = (-PW / 2 + .021 + dx, t + .0020, PH / 2 - .022 + dz); cyl(nm + 'l1', .0068, .0022, p, fm, r, (math.pi / 2, 0, 0)); cyl(nm + 'l2', .0056, .0026, p, M['lens'], r, (math.pi / 2, 0, 0))
    if front:
        plate(nm + 'gl', o_, [(.0011, -t + .0003), (.0011, -t - .00012), (.0018, -t - .00030)], M['black'], r, w=PW, h=PH, caps=(True, False)); so = rrect(PW - .0052, PH - .0052, PR - .0030 if not old else .0025, 14); q = plate(nm + 'sc', so, [(0, -t - .00034)], screen or M['black'], r, w=PW - .0052, h=PH - .0052, caps=(True, False), uv=True, es=0); r['sc'] = q.name
    for z, h in ((.030, .012), (.012, .012), (.046, .006)): box(nm + 'bt', (.0010, .0026, h), (-PW / 2 - .0002, 0, z), fm, r, bevel=.0004)
    box(nm + 'usb', (.0090, .0030, .0010), (0, 0, -PH / 2 - .0001), M['dark'], r, bevel=.0004)
    if tray: r['tray'] = simtray(nm + 't', r).name
    return r


def lay(r, p, yaw=0.0, tilt=0.0):
    """on its back: screen up, top away from the camera (+y)"""
    r.rotation_euler = (Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(-90 + tilt), 3, 'X')).to_euler(); r.location = p


# ---------------------------------------------------------------- SIM + tray   (SIM lies in the x-z plane, chip towards -y)
SW, SH_, STK = .0123, .0088, .00070
def sim(nm='sim', par=None, K=1.0, chip=True, glow=None, col=None):
    """nano SIM; glow(f) = light coming out of the chip"""
    M = mt(); r = new_empty(nm, coll); r.scale = (K,) * 3; r.parent = par; P_ = rrect(SW, SH_, .0009, 8, cut=.0017); t = STK / 2
    plate(nm + 'c', P_, [(.00008, -t), (0, -t + .00008), (0, t - .00008), (.00008, t)], col or M['card'], r, w=SW, h=SH_)
    if chip:
        gm = C.mat(nm + '_gold', (1.0, .62, .22), rough=.19, metal=1.0); p = bs(gm); p.inputs['Emission Color'].default_value = (1.0, .52, .10, 1)
        if glow: keyed(p, 'Emission Strength', glow)
        cw, ch, cx = .0082, .0070, -.0006; plate(nm + 'b', rrect(cw, ch, .0011, 8), [(0, -t - .00002), (.00004, -t - .00005)], C.mat('p_chipbase', (.10, .055, .015), rough=.4, metal=.6), r, (cx, 0, 0), w=cw, h=ch, caps=(True, False)); g = .00022; y = -t - .00005
        def pad(x0, x1, z0, z1, i): w, h = x1 - x0 - g, z1 - z0 - g; plate(nm + 'p%d' % i, rrect(w, h, .00030, 5), [(.00007, y - .00006), (0, y), (0, y + .00004)], gm, r, (cx + (x0 + x1) / 2, 0, (z0 + z1) / 2), w=w, h=h, caps=(True, False))
        a, b = cw / 2, ch / 2; i = 0
        for sx in (-1, 1):
            for z0, z1 in ((-b, -b / 3 * 1), (-b / 3, b / 3), (b / 3, b)): x0, x1 = sorted((sx * a, sx * a * (.36 if abs(z0 + z1) > 1e-6 else .52))); pad(x0, x1, z0, z1, i); i += 1
        pad(-a * .36, a * .36, b / 3, b, 7); pad(-a * .36, a * .36, -b, -b / 3, 8); pad(-a * .52, a * .52, -b / 3, b / 3, 9)
        for sx in (-1, 1):
            for z in (-b * .66, 0, b * .66): box(nm + 'ln', (.0011, .00004, .00005), (cx + sx * a * .74, y - .00006, z), C.mat('p_ln', (.35, .19, .05), rough=.4, metal=.8), r, bevel=0)
    return r


def simtray(nm='tr', par=None, K=1.0, face=True, slot=True):
    """metal drawer that slides into the right side of the phone (+x); origin = its closed place"""
    M = mt(); r = new_empty(nm, coll, (PW / 2, 0, SLZ)); r.parent = par; r.scale = (K,) * 3; L = .0205; m = M['steel']; w = .0112; t = .0016
    plate(nm + 'f', rrect(.0030, .0150, .0014, 8), [(0, -.0000), (0, .0010)], M['frame'], r, (.0004, 0, 0), w=.0030, h=.0150).rotation_euler = (0, 0, math.pi / 2); cyl(nm + 'pin', .00045, .0011, (.00015, 0, -.0056), M['dark'], r, (0, math.pi / 2, 0), 24)
    for z in (-w / 2 + .0006, w / 2 - .0006): box(nm + 'r', (L, t, .0012), (-L / 2, 0, z), m, r, bevel=.00015)
    for x, d in ((-L + .0006, .0012), (-.0020, .0040), (-.0181, .0012)): box(nm + 'x', (d, t, w), (x, 0, 0), m, r, bevel=.00015)
    box(nm + 'fl', (L - .001, .0003, w - .001), (-L / 2, t / 2 - .00015, 0), M['dsteel'], r, bevel=0); return r


TS = (-.0108, -.00028, 0)                 # where the SIM rests in the tray
def slotline(par, K=1.0):
    M = mt(); return plate('slt', rrect(.0036, .0156, .0017, 8), [(0, 0), (0, .0002)], M['dark'], par, (PW / 2 + .00003, 0, SLZ), w=.0036, h=.0156)


# ---------------------------------------------------------------- what is behind the glass
def inside(r, glow=lambda f: .5, seed=3, sock=True, gcol=(1.0, .35, .08)):
    """battery, board, chips, shields, cables, and the SIM socket (a steel cage) at the right edge; seen from the front (-y)"""
    M = mt(); y = .0008; rr = random.Random(seed); plate('mid', rrect(PW - .003, PH - .003, PR - .002, 12), [(0, y + .0010), (0, y + .0016)], C.mat('p_mid', (.055, .062, .075), rough=.38, metal=.8), r, w=PW, h=PH)
    box('bat', (.034, .0030, .082), (-.0145, y - .0006, -.018), M['batt'], r, bevel=.0010); box('batl', (.026, .0001, .010), (-.0145, y - .00215, .010), C.mat('p_lab', (.30, .32, .36), rough=.5), r, bevel=0); box('bflex', (.010, .0004, .014), (-.006, y - .0016, .028), M['flex'], r, bevel=.0001)
    pc = M['pcb']; y1 = y + .0004
    for sx, sz, px, pz in ((.062, .038, 0, .050), (.026, .100, .0200, -.018)): box('pcb', (sx, .0010, sz), (px, y1, pz), pc, r, bevel=.0002)
    box('haptic', (.030, .0030, .012), (-.014, y - .0004, -.0665), M['steel'], r, bevel=.0006); cyl('spk', .0060, .0030, (.018, y - .0006, -.064), M['dsteel'], r, (math.pi / 2, 0, 0)); yt = y1 - .0005
    # shields and chips
    for sx, sz, px, pz, k in ((.017, .015, -.012, .054, 0), (.012, .012, .006, .057, 1), (.010, .009, .0155, .0665, 0), (.009, .013, .0265, .058, 0), (.012, .016, .016, -.012, 1), (.011, .010, .018, -.030, 0), (.014, .012, .0165, -.046, 1)):
        h = .0012 if k == 0 else .0009; box('shd', (sx, h, sz), (px, yt - h / 2, pz), M['steel'] if k == 0 else M['ic'], r, bevel=.00022)
        if k: box('mrk', (sx * .5, .00003, .0007), (px, yt - h - .00001, pz + sz * .22), M['dsteel'], r, bevel=0); box('mrk', (sx * .32, .00003, .0007), (px - sx * .09, yt - h - .00001, pz + sz * .08), M['dsteel'], r, bevel=0)
        else: [cyl('dim', .0005, .00005, (px + sx * .36 * a, yt - h, pz + sz * .36 * b), M['dsteel'], r, (math.pi / 2, 0, 0), 16) for a in (-1, 1) for b in (-1, 1)]
    for i in range(230):                    # tiny parts
        if i % 2: px, pz = rr.uniform(-.030, .030), rr.uniform(.032, .068)
        else: px, pz = rr.uniform(.008, .032), rr.uniform(-.066, .036)
        if abs(pz - SLZ) < .0085 and px > .010: continue
        a = rr.random() < .5; q = rr.choice((.0006, .0008, .0011)); s1 = (q * 1.9, .0005, q) if a else (q, .0005, q * 1.9); box('cp', s1, (px, yt - .00025, pz), M['ic'] if rr.random() < .45 else C.mat('p_cap', (.42, .30, .20), rough=.35), r, bevel=.00005)
        for sg in (-1, 1): d = s1[0] * .38 * sg if a else 0; e_ = s1[2] * .38 * sg if not a else 0; box('ct', (s1[0] * (.26 if a else 1.04), .00054, s1[2] * (1.04 if a else .26)), (px + d, yt - .00026, pz + e_), M['steel'], r, bevel=0)
    gl_ = C.mat('p_trace', (.55, .36, .10), rough=.3, metal=.9)
    for i in range(34): px = rr.uniform(-.028, .030); pz = rr.uniform(.034, .067); l = rr.uniform(.003, .010); box('trc', (l, .00002, .00012) if i % 2 else (.00012, .00002, l), (px, yt - .00001, pz), gl_, r, bevel=0)
    for x, z in ((-.029, .066), (.029, .066), (-.029, .034), (.0095, -.064), (.031, -.040)): cyl('scr', .0013, .0008, (x, yt - .0003, z), M['steel'], r, (math.pi / 2, 0, 0), 24); box('scs', (.0019, .0001, .0003), (x, yt - .00075, z), M['dark'], r, bevel=0)
    if sock: socket(r, glow, gcol)


def socket(r, glow, gcol=(1.0, .35, .08)):
    """SIM socket: steel cage open to the right, six gold springs, a glowing rim"""
    M = mt(); c = Vector((PW / 2 - .0122, -.0002, SLZ)); w, h = .0190, .0136; m = M['steel']; y0 = c.y + .0011
    box('skb', (w, .0004, h), (c.x, y0, c.z), M['ic'], r, bevel=.0001)
    for z in (-h / 2, h / 2): box('sks', (w, .0024, .0006), (c.x, c.y, c.z + z), m, r, bevel=.0001)
    box('skl', (.0006, .0024, h), (c.x - w / 2, c.y, c.z), m, r, bevel=.0001)
    for z in (-h / 2 + .0008, h / 2 - .0008): box('skt', (w, .0003, .0020), (c.x, c.y - .0012, c.z + z), m, r, bevel=.0001)
    for i in range(3):
        for sx in (-1, 1): x = c.x - .0006 + sx * .0032; z = c.z + (i - 1) * .0027; q = tube('spr', [(x - .0016, y0 - .0003, z), (x - .0004, y0 - .0005, z), (x + .0008, y0 - .0011, z), (x + .0016, y0 - .0006, z)], .00026, M['gold'], coll); q.parent = r
    g = em_mat('sk_glow', gcol, 1.0); keyed(bs(g), 'Emission Strength', lambda f: 9.0 * glow(f)); R_x, R_z = w / 2 - .0007, h / 2 - .0009
    for a, b in (((-R_x, -R_z), (R_x, -R_z)), ((-R_x, R_z), (R_x, R_z)), ((-R_x, -R_z), (-R_x, R_z))): d = (abs(a[0] - b[0]) + .0003, .0003, abs(a[1] - b[1]) + .0003); box('skg', d, (c.x + (a[0] + b[0]) / 2, c.y + .0006, c.z + (a[1] + b[1]) / 2), g, r, bevel=0)
    return c


# ---------------------------------------------------------------- icon, padlock, tick
def icon3d(K=1.0, par=None, nm='ic', s_=.016, e=.5):
    """the green chat icon as a solid tile, faces -y"""
    r = new_empty(nm, coll); r.scale = (K,) * 3; r.parent = par; P_ = rrect(s_, s_, s_ * .235, 14); t = s_ * .11; m = C.mat(nm + '_e', (.02, .42, .10), rough=.22, coat=.8); p = bs(m); p.inputs['Emission Color'].default_value = (.02, .55, .12, 1); p.inputs['Emission Strength'].default_value = e * .5
    plate(nm + 'b', P_, [(s_ * .035, -t), (s_ * .010, -t + s_ * .012), (0, -t + s_ * .035), (0, t - s_ * .035), (s_ * .035, t)], m, r, w=s_, h=s_, es=0); fm = img_mat(nm + '_f', UI + 'icon.png', emit=e, rough=.18, coat=1.0); w = s_ * .93; plate(nm + 'f', rrect(w, w, w * .215, 14), [(0, -t - s_ * .004)], fm, r, w=w, h=w, caps=(True, False), uv=True, es=0); return r


def padlock(K=1.0, nm='pl', close=lambda f: 1.0, col=(1.0, .60, .16)):
    """metal padlock; close = 1 when shut"""
    r = new_empty(nm, coll); r.scale = (K,) * 3; m = C.mat(nm + '_b', col, rough=.22, metal=1.0); w, h, t = .0135, .0110, .0050; plate(nm + 'b', rrect(w, h, .0020, 10), [(.0006, -t / 2), (0, -t / 2 + .0006), (0, t / 2 - .0006), (.0006, t / 2)], m, r, (0, 0, -.0035), w=w, h=h); d = mt()['dark']; cyl(nm + 'k', .0014, .0004, (0, -t / 2, -.0026), d, r, (math.pi / 2, 0, 0)); box(nm + 'k2', (.0011, .0004, .0034), (0, -t / 2, -.0048), d, r, bevel=.0002)
    a = .0040; pts = [(-a, 0, -.001), (-a, 0, .004)] + [(-a * math.cos(q), 0, .004 + a * math.sin(q)) for q in np.linspace(.3, math.pi - .3, 7)] + [(a, 0, .004), (a, 0, -.0005)]; sh = tube(nm + 's', pts, .0011, mt()['steel'], coll, res=6); sh.parent = r; ani(sh, lambda f: (0, 0, .0036 * (1 - close(f)))); return r


def tick(K=1.0, nm='tk', grow=lambda f: 1.0, col=GRN, e=1.6, cross=False):
    """green disc with a white tick (or a red one with a cross), faces -y"""
    r = new_empty(nm, coll); m = em_mat(nm + '_d', col, e, base=tuple(.02 + .5 * v for v in col), rough=.2, coat=1); w = em_mat(nm + '_w', (1, 1, 1), 2.4, rough=.3); lz(nm + 'd', [(.000004, -.0012), (.0100, -.0012), (.0108, -.0006), (.0108, .0006), (.0100, .0012), (.0005, .0012)], m, parent=r).rotation_euler = (math.pi / 2, 0, 0)
    P_ = [Vector((-.0050, -.0016, .0002)), Vector((-.0014, -.0016, -.0036)), Vector((.0054, -.0016, .0040))]; S = [(P_[0], P_[1]), (P_[1], P_[2])] if not cross else [(Vector((-.0045, -.0016, -.0045)), Vector((.0045, -.0016, .0045))), (Vector((-.0045, -.0016, .0045)), Vector((.0045, -.0016, -.0045)))]
    for a, b in S: d = b - a; o = box(nm + 't', (d.length + .0018, .0010, .0020), (a + b) / 2, w, r, bevel=.0004); o.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
    ani(r, None, sc=lambda f: max(1e-4, K * grow(f))); return r


def lamp(name, p, col, fn, radius=.1):
    """small lamp whose power follows fn(f)"""
    l = bpy.data.lights.new(name, 'POINT'); l.color = col; l.shadow_soft_size = radius; o = bpy.data.objects.new(name, l); coll.objects.link(o); o.location = p
    for f in range(0, F + 2): l.energy = fn(f); l.keyframe_insert('energy', frame=f)
    lin(l); o.visible_glossy = False; return o


# ---------------------------------------------------------------- light that travels
def beam(name, pts, r, col, head, tail=.35, e=14.0, base=.0, res=5):
    """a line of light along pts: head(f) = how far its front has come (0..1), tail = length of the bright part, base = what stays behind"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); em = nd.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); tr = nd.new('ShaderNodeBsdfTransparent'); mx = nd.new('ShaderNodeMixShader'); tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['UV'], sx.inputs[0]); hv = nd.new('ShaderNodeValue')
    su = nd.new('ShaderNodeMath'); su.operation = 'SUBTRACT'; ln.new(hv.outputs[0], su.inputs[0]); ln.new(sx.outputs[0], su.inputs[1]); mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = tail; mr.inputs[2].default_value = 0; mr.inputs[3].default_value = base; mr.inputs[4].default_value = e; ln.new(su.outputs[0], mr.inputs[0]); ln.new(mr.outputs[0], em.inputs[1]); gt = nd.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0; ln.new(su.outputs[0], gt.inputs[0])
    if base <= 0: g2 = nd.new('ShaderNodeMath'); g2.operation = 'LESS_THAN'; g2.inputs[1].default_value = tail; ln.new(su.outputs[0], g2.inputs[0]); mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; ln.new(gt.outputs[0], mu.inputs[0]); ln.new(g2.outputs[0], mu.inputs[1]); fac = mu
    else: fac = gt
    ln.new(fac.outputs[0], mx.inputs[0]); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2]); ln.new(mx.outputs[0], out.inputs[0])
    for f in range(0, F + 2): hv.outputs[0].default_value = head(f); hv.outputs[0].keyframe_insert('default_value', frame=f)
    P_ = [Vector(p) for p in pts]; V = []; up = Vector((0, 0, 1)); n = len(P_)
    for i, p in enumerate(P_):
        d = (P_[min(n - 1, i + 1)] - P_[max(0, i - 1)]).normalized(); a = d.cross(up if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); b = d.cross(a); V.append([tuple(p + (a * math.cos(q) + b * math.sin(q)) * (r(i / (n - 1)) if callable(r) else r)) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)])
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r_] for r_ in V]; uvl = bm.loops.layers.uv.new('UVMap')
    for i in range(n - 1):
        for j in range(8):
            f = bm.faces.new((vs[i][j], vs[i][(j + 1) % 8], vs[i + 1][(j + 1) % 8], vs[i + 1][j])); f.smooth = True
            for lp, a in zip(f.loops, (i, i, i + 1, i + 1)): lp[uvl].uv = (a / (n - 1), 0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); coll.objects.link(o); o.visible_shadow = False; return o


def bez(a, b, h, n=48):
    """arc from a to b with its middle lifted by the vector h"""
    a, b, h = Vector(a), Vector(b), Vector(h); return [a.lerp(b, u) + h * (4 * u * (1 - u)) for u in np.linspace(0, 1, n)]


def dust(c, size, n=60, r=.0006, seed=4, e=1.2, col=(1, .92, .80), v=.02):
    """specks floating in the light"""
    rr = random.Random(seed); m = emit_mat('p_dust', col, e); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(0, 0, -500)); b0 = bpy.context.object; b0.data.materials.append(m); b0.visible_shadow = False
    for i in range(n):
        o = b0.copy(); coll.objects.link(o); p = Vector(c) + Vector([rr.uniform(-.5, .5) * s_ for s_ in size]); d = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.uniform(.2, 1.2))) * v; k = rr.uniform(.4, 1.3); o.scale = (k,) * 3
        for f in (0, F + 1): o.location = p + d * f / 30; o.keyframe_insert('location', frame=f)
        lin(o)


# ---------------------------------------------------------------- camera with real focus
def lens_cam(P_, T_, mm=50, foc=None, fstop=4.0, **k):
    """moving camera; focus on foc(u) (default: the target).  fstop is for this world's scale"""
    cam = cam_new(mm); cam_on(cam, P_, T_, **k); g = foc or T_; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.aperture_blades = 0
    for f in range(0, F + 2): u = max(0, min(1, (f - 1) / max(1, F - 1))); s.frame_set(f); cam.data.dof.focus_distance = max(.004, (Vector(g(u)) - cam.location).length); cam.data.dof.keyframe_insert('focus_distance', frame=f)
    return cam


def sweep(K=1.0, z=0.0, col=(.075, .145, .230), rough=.38, back=1.1, coat=.2, light=1.0, glow=(.25, .55, 1.0)):
    """seamless studio floor + wall in one colour, with a soft pool of light on the wall"""
    m = C.mat('swp', col, rough=rough, coat=coat); B = back * K; pr = [(-2.2 * K, 0)] + [(B - .35 * K + .35 * K * math.sin(a), .35 * K - .35 * K * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)] + [(B, 2.6 * K)]
    grid_mesh('sweep', [[(x * K, y, z + h) for y, h in pr] for x in (-3, 0, 3)], [m], coll, sub=0); C.area('swg', (0, B - .45 * K, z + .25 * K), .5 * K, 11 * K * K * light, color=glow, target=(0, B, z + .55 * K))


def desk(K=1.0, z=0.0, kind='slate'):
    """desk top for the hand shots"""
    if kind == 'wood':
        m = coal_lib.plank_mat() if False else wood_mat()
    else: m = C.mat('dsk', (.060, .080, .105), rough=.42, coat=.25)
    C.box('desk', (2.4 * K, 1.5 * K, .04 * K), (0, .25 * K, z - .02 * K), m, coll, bevel=.004 * K)


def wood_mat():
    m = C.mat('dwood', (.30, .15, .07), rough=.36, coat=.35); p = bs(m); nd, ln = m.node_tree.nodes, m.node_tree.links; g = nd.new('ShaderNodeNewGeometry'); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.3, 16, 1.3); ln.new(g.outputs['Position'], mp.inputs[0]); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3.2; ns.inputs['Detail'].default_value = 7; ns.inputs['Distortion'].default_value = .6; ln.new(mp.outputs[0], ns.inputs[0]); cr = nd.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .30; cr.color_ramp.elements[0].color = (.10, .042, .016, 1); cr.color_ramp.elements[1].position = .72; cr.color_ramp.elements[1].color = (.42, .22, .10, 1); ln.new(ns.outputs[0], cr.inputs[0]); ln.new(cr.outputs[0], p.inputs['Base Color']); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .15; bp.inputs['Distance'].default_value = .001; ln.new(ns.outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal']); return m


def soft(K, c, key=1.0, rim=1.0, fill=1.0, kc=(1, .97, .93), rc=(.55, .78, 1.0)):
    """big soft key from the upper left, cool rim from behind, low fill; c = subject, distances in K units of 10 cm"""
    c = Vector(c); d = .1 * K; w = d * d * 100 * .50
    C.area('key', c + Vector((-2.6, -1.6, 4.2)) * d, 2.6 * d, 9.0 * w * key, color=kc, target=c); C.area('rim', c + Vector((3.0, 3.2, 2.4)) * d, 1.6 * d, 7.0 * w * rim, color=rc, target=c); C.area('fil', c + Vector((2.8, -3.0, 1.2)) * d, 2.4 * d, 2.0 * w * fill, color=(.85, .92, 1.0), target=c); env()


def env(top=(1.0, .98, .95), mid=(.16, .22, .30), low=(.02, .03, .045), e=.55):
    """soft-box sky that metal and glass can reflect (the camera itself sees only the sweep)"""
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nd, ln = w.node_tree.nodes, w.node_tree.links; nd.clear(); o = nd.new('ShaderNodeOutputWorld'); b = nd.new('ShaderNodeBackground'); b.inputs[1].default_value = e; ln.new(b.outputs[0], o.inputs[0]); tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sx.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; ln.new(sx.outputs[2], mr.inputs[0]); cr = nd.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = .30; E[0].color = (*low, 1); E[1].position = .92; E[1].color = (*top, 1); q = E.new(.55); q.color = (*mid, 1); q = E.new(.70); q.color = (*[a * .45 + b_ * .55 for a, b_ in zip(top, mid)], 1); ln.new(mr.outputs[0], cr.inputs[0]); ln.new(cr.outputs[0], b.inputs[0])


# ---------------------------------------------------------------- the box
BW, BD, BH = .0900, .1700, .0300
def giftbox(z=0.0, lid=lambda f: 0.0, tilt=lambda f: 0.0):
    """white box, long side along y; lid(f) = metres above its closed place"""
    M = mt(); r = new_empty('bx', coll, (0, 0, z)); t = .0022
    for x in (-BW / 2 + t / 2, BW / 2 - t / 2): box('bw', (t, BD, BH), (x, 0, BH / 2), M['box'], r, bevel=.0005)
    for y in (-BD / 2 + t / 2, BD / 2 - t / 2): box('bw', (BW - 2 * t, t, BH), (0, y, BH / 2), M['box'], r, bevel=.0005)
    box('bf', (BW - .004, BD - .004, .012), (0, 0, .006), M['boxin'], r, bevel=.001); l = new_empty('lid', coll); LH = .024; q = BW + .0016; d = BD + .0016
    box('lt', (q + 2 * t, d + 2 * t, t), (0, 0, LH), M['box'], l, bevel=.0008)
    for x in (-q / 2 - t / 2, q / 2 + t / 2): box('lw', (t, d + 2 * t, LH), (x, 0, LH / 2), M['box'], l, bevel=.0006)
    for y in (-d / 2 - t / 2, d / 2 + t / 2): box('lw', (q, t, LH), (0, y, LH / 2), M['box'], l, bevel=.0006)
    ani(l, lambda f: (0, 0, z + BH - LH + .0030 + lid(f)), rot=lambda f: (tilt(f), 0, 0)); return l


# ---------------------------------------------------------------- dusk town + mast
def wires(name, segs, r, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 1
    for a, b in segs: sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (*a, 1); sp.points[1].co = (*b, 1)
    o = bpy.data.objects.new(name, cu); coll.objects.link(o); cu.materials.append(m); return o


def dusk():
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nd, ln = w.node_tree.nodes, w.node_tree.links; nd.clear(); o = nd.new('ShaderNodeOutputWorld'); b = nd.new('ShaderNodeBackground'); b.inputs[1].default_value = .75; ln.new(b.outputs[0], o.inputs[0]); tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sx.inputs[0]); cr = nd.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = 0; E[0].color = (.95, .36, .12, 1); E[1].position = .55; E[1].color = (.018, .05, .16, 1)
    for p, c in ((.07, (.80, .30, .22, 1)), (.17, (.30, .20, .36, 1)), (.30, (.07, .12, .30, 1))): q = E.new(p); q.color = c
    ln.new(sx.outputs[2], cr.inputs[0]); ln.new(cr.outputs[0], b.inputs[0])


def town(seed=11):
    from PIL import Image as I_, ImageDraw as D_
    p = R_ + '/renders/ui/win_%s.png' % SHOT; rr = random.Random(seed); im = I_.new('RGB', (1024, 1024), (0, 0, 0)); d = D_.Draw(im)
    for i in range(16):
        for j in range(16):
            if rr.random() < .46: c = rr.choice(((255, 190, 105), (255, 214, 150), (255, 170, 80), (190, 220, 255))); k = rr.uniform(.35, 1); d.rectangle((i * 64 + 14, j * 64 + 14, i * 64 + 48, j * 64 + 46), fill=tuple(int(v * k) for v in c)); d.line((i * 64 + 31, j * 64 + 14, i * 64 + 31, j * 64 + 46), fill=(20, 16, 12), width=3)
    im.save(p); ms = []
    for k, c in enumerate(((.10, .085, .085), (.07, .08, .10), (.13, .10, .08))):
        m = C.mat('bld%d' % k, c, rough=.7); nd, ln = m.node_tree.nodes, m.node_tree.links; q = bs(m); g = nd.new('ShaderNodeNewGeometry'); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 48,) * 3; mp.inputs['Location'].default_value = (k * .3, k * .2, 0); t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.projection = 'BOX'; ln.new(g.outputs['Position'], mp.inputs[0]); ln.new(mp.outputs[0], t.inputs[0]); ln.new(t.outputs[0], q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value = 1.5; ms.append(m)
    C.box('gnd', (900, 900, .2), (0, 300, -.1), C.mat('gnd', (.02, .022, .028), rough=.8), coll); dk = C.mat('roof', (.05, .05, .055), rough=.9)
    for iy in range(12):
        for ix in range(-8, 9):
            x, y = ix * 17 + rr.uniform(-3, 3), 26 + iy * 20 + rr.uniform(-3, 3)
            if abs(x - 6) < 9 and abs(y - 70) < 12: continue
            h = rr.uniform(8, 19) + (rr.random() < .25) * rr.uniform(4, 12) + iy * .5; w, dd = rr.uniform(10, 14), rr.uniform(10, 14); C.box('b', (w, dd, h), (x, y, h / 2), rr.choice(ms), coll); C.box('rf', (w + .4, dd + .4, .5), (x, y, h + .2), dk, coll)
            if rr.random() < .5: C.cyl('tk', 1.1, 2.2, (x + rr.uniform(-3, 3), y + rr.uniform(-3, 3), h + 1.5), dk, coll, verts=16)


def mast(p, h=40.0):
    """lattice phone mast with sector antennas"""
    p = Vector(p); st = C.mat('mst', (.42, .43, .46), rough=.45, metal=.7); rd = C.mat('mrd', (.60, .05, .03), rough=.5); wh = C.mat('mwh', (.75, .76, .78), rough=.4); n = 14; a = lambda z: 2.6 * (1 - z / h) + .55; Q = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; pt = lambda i, k: p + Vector((Q[i % 4][0] * a(h * k / n), Q[i % 4][1] * a(h * k / n), h * k / n)); L = []; X = []
    for k in range(n):
        for i in range(4): L.append((pt(i, k), pt(i, k + 1))); X += [(pt(i, k), pt(i + 1, k + 1)), (pt(i + 1, k), pt(i, k + 1)), (pt(i, k + 1), pt(i + 1, k + 1))]
    wires('leg', [l for j, l in enumerate(L) if (j // 4) % 4 < 2], .13, st); wires('leg2', [l for j, l in enumerate(L) if (j // 4) % 4 >= 2], .13, rd); wires('brc', X, .055, st); tp = p + Vector((0, 0, h)); wires('rod', [(tp, tp + Vector((0, 0, 5)))], .08, st)
    for z in (-1.0, -5.0):
        wires('ring', [(tp + Vector((1.7 * math.cos(q), 1.7 * math.sin(q), z)), tp + Vector((1.7 * math.cos(q + .524), 1.7 * math.sin(q + .524), z))) for q in np.arange(0, 6.2, .524)], .07, st)
        for i in range(6): q = i * math.pi / 3 + .26; o = C.box('ant', (.42, .20, 2.4), tuple(tp + Vector((1.95 * math.cos(q), 1.95 * math.sin(q), z + .4))), wh, coll, bevel=.04); o.rotation_euler = (0, 0, q + math.pi / 2)
    for z, q in ((-8.5, -1.9), (-10.5, -1.0)): o = C.cyl('dsh', .75, .35, tuple(tp + Vector((1.4 * math.cos(q), 1.4 * math.sin(q), z))), wh, coll, verts=40); o.rotation_euler = (math.pi / 2, 0, q + math.pi / 2)
    rl = em_mat('mrl', (1, .05, .02), 40.0); C.sphere('ml', .22, tuple(tp + Vector((0, 0, 5.1))), rl, coll); return tp


# ---------------------------------------------------------------- server room
def servers(n=16):
    from PIL import Image as I_, ImageDraw as D_
    p = R_ + '/renders/ui/rack_%s.png' % SHOT; rr = random.Random(5); w, h = 768, 2560; im = I_.new('RGB', (w, h), (5, 6, 8)); d = D_.Draw(im); em = I_.new('RGB', (w, h), (0, 0, 0)); e = D_.Draw(em); y = 30
    while y < h - 90:
        u = rr.choice((50, 50, 100)); d.rounded_rectangle((26, y, w - 26, y + u - 8), 6, fill=(24, 27, 32), outline=(58, 64, 72), width=2)
        for x in range(60, w - 260, 15): d.line((x, y + 10, x, y + u - 20), fill=(8, 9, 11), width=7)
        for k in range(rr.randint(4, 9)): x = w - 235 + k * 20; c = rr.choice(((30, 255, 120), (30, 255, 120), (40, 160, 255), (40, 160, 255), (255, 150, 40))); e.rectangle((x, y + 14, x + 9, y + 22), fill=c)
        if u == 100: [e.rectangle((60 + k * 46, y + 74, 92 + k * 46, y + 79), fill=(30, 130, 255)) for k in range(10) if rr.random() < .7]
        y += u
    im.save(p); pe = p.replace('rack_', 'racke_'); em.save(pe); m = img_mat('rk', p, rough=.35, metal=.3, coat=.3); nd, ln = m.node_tree.nodes, m.node_tree.links; t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(pe); ln.new(t.outputs[0], bs(m).inputs['Emission Color']); bs(m).inputs['Emission Strength'].default_value = 7.0; dk = C.mat('rkb', (.018, .020, .024), rough=.35, metal=.6); W = .72; H_ = 2.4
    for i in range(n * 2):
        for sg in (-1, 1):
            y = -2.2 + i * W; x = sg * .95; C.box('rk', (.9, W - .02, H_), (x + sg * .47, y, H_ / 2), dk, coll, bevel=.006); o = C.plane('rf', W - .07, H_ - .08, (x + sg * .012, y, H_ / 2), m, coll); o.rotation_euler = (math.pi / 2, 0, math.pi / 2 if sg < 0 else -math.pi / 2)
    fm = C.mat('flr', (.045, .055, .070), rough=.10, coat=.8); C.box('fl', (2.4, 30, .04), (0, 10, -.02), fm, coll); C.box('cl', (3, 30, .04), (0, 10, 2.75), dk, coll); lm = em_mat('ledc', (.45, .75, 1.0), 7.0)
    for i in range(12): C.box('ll', (.30, 1.2, .02), (0, -1.5 + i * 2.2, 2.72), lm, coll); 
    C.color_world((.01, .02, .04), .6)


# ================================================================ people, table, room   (life size, K = 1; the person faces -y)
TZ = .955                       # table top
def seat(role='pedhero', name='man', offset=0, bend=(16, 0, 0), spine=(3, 0, 0), look_=-.35, face=None, x=0.0, y=0.0, clip='m_sit_chair_idle_neutral_01'):
    h = man((x, y), 0, clip=clip, name=name, role=role, offset=offset, hair=(role == 'pedhero')); rb.pose_add(h, 1, {'Head': bend, 'Spine2': spine}, ramp=1); hu.look(h, 1, 0, look_, 1)
    if face: h.face(1, *face) if isinstance(face, tuple) else h.face(1, face)
    return h


def table(kind='wood', w=1.5, d=.86, y=-.62):
    m = wood_mat() if kind == 'wood' else C.mat('tbl', (.085, .120, .165), rough=.50, coat=.08); C.box('tb', (w, d, .035), (0, y, TZ - .0175), m, coll, bevel=.004)


def room(kind='home'):
    """soft, blurred background behind the person"""
    if kind == 'home': wc, lc, pc = (.16, .30, .42), (1.0, .72, .42), (.30, .16, .08)
    elif kind == 'warm': wc, lc, pc = (.34, .22, .13), (1.0, .76, .48), (.22, .11, .05)
    else: wc, lc, pc = (.05, .065, .11), (.30, .45, 1.0), (.03, .03, .035)
    C.box('wl', (9, .05, 6), (0, 2.1, 2.9), C.mat('wall', wc, rough=.8), coll); C.box('flr', (7, 7, .04), (0, 0, -.02), C.mat('rfl', (.16, .11, .08) if kind != 'dark' else (.02, .02, .025), rough=.45), coll); w = C.mat('shf', pc, rough=.45, coat=.2); rr = random.Random(7)
    for z in (1.28, 1.72, 2.16):
        C.box('sh', (1.25, .26, .035), (-.95, 1.93, z), w, coll, bevel=.004); x = -1.5
        while x < -.45 and kind != 'dark': t = rr.uniform(.025, .055); hh = rr.uniform(.16, .27); C.box('bk', (t, .17, hh), (x, 1.92, z + .02 + hh / 2), C.mat('bk%d' % rr.randrange(5), rr.choice(((.45, .10, .06), (.08, .22, .34), (.55, .40, .16), (.10, .28, .18), (.50, .48, .44))), rough=.6), coll, bevel=.002); x += t + rr.choice((.003, .003, .10))
    e = em_mat('lmp', lc, 9.0 if kind != 'dark' else 5.0); 
    if kind != 'dark': C.sphere('lms', .13, (1.02, 1.55, 1.62), e, coll); C.cyl('lmp', .012, 1.5, (1.02, 1.55, .75), w, coll); lamp('lml', (1.02, 1.30, 1.62), lc, lambda f: 26, .13)
    else: C.box('led', (3.6, .02, .02), (0, 2.05, 2.62), e, coll); lamp('ledl', (0, 1.7, 2.2), lc, lambda f: 14, .3)
    if kind == 'home': pl = C.mat('leaf', (.05, .20, .06), rough=.45, coat=.3); [C.sphere('lf', .13, (.62 + .20 * math.cos(q * 1.3), 1.85 + .1 * math.sin(q * 2.1), 1.05 + .11 * q), pl, coll, scale=(1.0, .35, .55)).__setattr__('rotation_euler', (q, .5 * q, q * 1.1)) for q in range(6)]; C.cyl('pt', .14, .5, (.62, 1.85, .65), C.mat('pot', (.55, .28, .16), rough=.6), coll)


def folk_light(key=1.0, rim=1.0, fill=1.0, kc=(1.0, .93, .85), rc=(.50, .75, 1.0)):
    t = (0, -.25, 1.32); C.area('fk', (-1.35, -1.75, 2.25), 1.2, 46 * key, color=kc, target=t); C.area('fr', (1.15, .95, 2.05), .8, 40 * rim, color=rc, target=t); C.area('fr2', (-1.2, .9, 1.9), .7, 18 * rim, color=rc, target=t); C.area('ff', (1.6, -1.8, 1.2), 1.6, 11 * fill, color=(.8, .9, 1.0), target=t); env(e=.42); C.area('wsh', (-.2, .9, 2.9), 1.6, 34, color=(.75, .88, 1.0), target=(0, 2.1, 1.5)); [setattr(o, 'visible_glossy', False) for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith(('fr', 'wsh', 'ff'))]


def hand(h, side, T, fd, pn, el, curl=(.35, .35), idx=None, ks=None):
    """pose one hand; T may follow f.  fd = finger direction, pn = palm direction"""
    fd = Vector(fd).normalized(); pn = Vector(pn); pn = (pn - fd * pn.dot(fd)).normalized(); fingers(h, side, ks or {1: curl}, idx or None); arm_solve(coll, h, side, T, fd, pn, F, POST, elbow=el); RUN[h.name, side] = POST[-1]; return fd, pn


def rest(h, side, x, y=-.42):
    """forearm lying on the table"""
    sg = -1 if side == 'R' else 1; hand(h, side, lambda f: Vector((sg * x, y, TZ + .035)), (-sg * .55, -.83, -.05), (0, 0, -1), (sg * 1.0, .3, -.6), curl=(.22, .2))


BY = -.50                         # box / phone centre on the table
def hold_lid(h, lid):
    """both hands on the sides of the lid; lid(f) = height of the lid bottom"""
    for side, sg in (('R', -1), ('L', 1)): hand(h, side, lambda f, sg=sg: Vector((sg * .083, BY + .105, 0)) + Vector((0, 0, lid(f) + .012)) + Vector((0, DY[0](f), 0)), (-sg * .16, -.95, -.10), (-sg * 1, 0, -.05), (sg * 1.0, .25, -.55), curl=(.20, .30))


DY = [lambda f: 0.0]


def phone_up(nm, scr, **k):
    """phone for the person: on its back, its top away from them"""
    r = phone(nm, 1.0, screen=scr, **k); lay(r, (0, 0, 0), yaw=180); return r


def finger_tap(h, pt, f0, gap0=.075, hold=2, away=.10, f1=None):
    """right index finger comes down on pt at frame f0 and leaves again"""
    fd = Vector((.26, -.80, -.54)).normalized(); pn = Vector((.10, -.52, -.85)); pn = (pn - fd * pn.dot(fd)).normalized(); OFF = Vector((0, 0, 0)); p = Vector(pt); gap = lambda f: gap0 * (1 - sm((f - f0 + 10) / 10)) + away * sm((f - f0 - hold) / 9); T = lambda f: p - fd * (.178 + gap(f)) - pn * .008 + OFF + Vector((0, 0, .35 * gap(f))); fingers(h, 'R', {1: (1.05, .8)}, {1: .10}); arm_solve(coll, h, 'R', T, fd, pn, F, POST, elbow=(-1.0, .45, -.35)); RUN[h.name, 'R'] = POST[-1]; touch(h, 'R', lambda f: p, f0, OFF)


# ---------------------------------------------------------------- scam desk, chai
def laptop(scr, z=TZ, y=-.52, yaw=180, open_=108):
    """seen by the person at yaw 180 (screen turned towards +y)"""
    M = mt(); r = new_empty('lap', coll, (0, y, z)); r.rotation_euler = (0, 0, math.radians(yaw)); g = C.mat('lapb', (.20, .21, .23), rough=.32, metal=.9); W_, D_ = .345, .235; box('lb', (W_, D_, .012), (0, 0, .008), g, r, bevel=.003); box('kb', (W_ - .05, .105, .001), (0, .035, .0142), M['dark'], r, bevel=.0004); k = C.mat('key', (.035, .037, .042), rough=.5)
    for i in range(5):
        for j in range(14): box('k', (.0185, .0175, .0016), (-.1385 + j * .0213, .076 - i * .0205, .0155), k, r, bevel=.0008)
    box('pad', (.11, .065, .0006), (0, -.065, .0142), C.mat('padm', (.15, .16, .18), rough=.25, metal=.6), r, bevel=.0003); h = new_empty('hin', coll, (0, D_ / 2, .014)); h.parent = r; h.rotation_euler = (math.radians(-(open_ - 90)), 0, 0); H_ = .222; box('ll', (W_, .006, H_), (0, .003, H_ / 2), g, h, bevel=.002); p = plate('ls', rrect(W_ - .014, H_ - .016, .003, 4), [(0, -.0004)], scr, h, (0, 0, H_ / 2), w=W_ - .014, h=H_ - .016, caps=(True, False), uv=True, es=0); return r


def rackphones(P_, scr, K=1.0, yaw=0.0, tilt=-18):
    """phones standing in a row of little stands; scr(i) = screen material"""
    st = C.mat('stn', (.05, .052, .06), rough=.5); R = []
    for i, p in enumerate(P_):
        r = phone('r%d' % i, K, screen=scr(i), back=False, tray=False); r.location = Vector(p) + Vector((0, 0, .5 * PH * math.cos(math.radians(tilt)) + .010)); r.rotation_euler = (math.radians(tilt), 0, math.radians(yaw)); b = box('st', (.05, .06, .020), tuple(p), st); b.location = Vector(p) + Vector((0, 0, .008)); b.rotation_euler = (0, 0, math.radians(yaw)); R.append(r)
    return R


def chai(p):
    g = C.mat('chg', (.95, .97, .98), rough=.03, transmission=1.0); bs(g).inputs['IOR'].default_value = 1.45; t = C.mat('cht', (.80, .46, .22), rough=.25); bs(t).inputs['Emission Color'].default_value = (.62, .28, .10, 1); bs(t).inputs['Emission Strength'].default_value = .22; r = new_empty('chai', coll, p); lz('cg', [(.0001, .001), (.0215, .001), (.0225, .004), (.0215, .040), (.0265, .088), (.0252, .088), (.0202, .040), (.0205, .008), (.0001, .008)], g, parent=r); lz('ct', [(.0001, .0085), (.0200, .0085), (.0198, .040), (.0236, .074), (.0001, .074)], t, parent=r); return r
