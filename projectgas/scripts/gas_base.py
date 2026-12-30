"""GAS LEAK reel: night kitchen, red gas cylinder with regulator and hose, coloured gas, switch (outside + cut open), scale, odorant, the little house that blows up.
Metres; the kitchen and the woman come from the PRESSURE COOKER reel (stove wall y = -.90, back wall y = 2.10, door x .42 .. 1.22)."""
import sys, os
S_ = '/home/user/projectgas/scripts'
for p in ('/home/user/projectcooker/scripts', S_): sys.path.insert(0, p)
import gas_edl; sys.modules['cook_edl'] = gas_edl
if '--' not in sys.argv: sys.argv.append('--')
if not any(a.startswith('out=') for a in sys.argv): sys.argv.append('out=/home/user/projectgas/renders/frames')
from cook_base import *
import cook_base as CB
from gas_edl import AT, WT, ST, EN
from mathutils import noise as mnoise
R_ = '/home/user/projectgas'; S_ = R_ + '/scripts'
GASL, GASD = (.80, 1.0, .22), (.22, .46, .05)                # the gas is tinted so that it can be seen
SW = V((1.44, 2.099, 1.34))                                  # switch board on the back wall, right of the door
CYL = V((1.20, .06, 0))                                      # the gas cylinder on the floor
GM = {}
def gm():
    if GM: return GM
    GM.update(cyl=C.mat('g_cyl', (.60, .022, .016), rough=.33, coat=.55), cyl2=C.mat('g_cyl2', (.42, .015, .012), rough=.45, coat=.3), hose=C.mat('g_hose', (.90, .26, .02), rough=.42, coat=.25), reg=C.mat('g_reg', (.10, .16, .27), rough=.35, coat=.4), knob=C.mat('g_knob', (.03, .03, .035), rough=.35, coat=.5), plate=C.mat('g_plate', (.80, .80, .77), rough=.22, coat=.5), plate2=C.mat('g_plate2', (.60, .60, .57), rough=.35), cop=C.mat('g_cop', (.95, .46, .20), rough=.25, metal=1.0), sil=C.mat('g_sil', (.85, .86, .88), rough=.18, metal=1.0), pvc=C.mat('g_pvc', (.62, .63, .62), rough=.45, coat=.2), cutr=C.mat('g_cutr', (.98, .55, .42), rough=.5))
    return GM


# ---------------------------------------------------------------- coloured gas
def gas_mat(name='gasm', a=.5, scale=2.2, lit=GASL, dark=GASD, e=.8, lo=.38, hi=.68, speed=(.10, .04, 0)):
    """flat drifting mist for big level sheets: noise in world space; object colour alpha = strength"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); mx = nd.new('ShaderNodeMixShader'); tr = nd.new('ShaderNodeBsdfTransparent'); em = nd.new('ShaderNodeEmission'); em.inputs[1].default_value = e; g = nd.new('ShaderNodeNewGeometry'); mp = nd.new('ShaderNodeMapping'); ln.new(g.outputs['Position'], mp.inputs[0]); ns = nd.new('ShaderNodeTexNoise'); ns.noise_dimensions = '4D'; ns.inputs['Scale'].default_value = scale; ns.inputs['Detail'].default_value = 4; ns.inputs['Distortion'].default_value = .7; ln.new(mp.outputs[0], ns.inputs['Vector']); oi = nd.new('ShaderNodeObjectInfo')
    mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi; ln.new(ns.outputs[0], mr.inputs[0]); mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; ln.new(mr.outputs[0], mu.inputs[0]); m2 = nd.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = a; ln.new(oi.outputs['Alpha'], m2.inputs[0]); ln.new(m2.outputs[0], mu.inputs[1]); mc = nd.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.inputs[6].default_value = (*dark, 1); mc.inputs[7].default_value = (*lit, 1); ln.new(mr.outputs[0], mc.inputs[0]); ln.new(mc.outputs[2], em.inputs[0]); ln.new(mu.outputs[0], mx.inputs[0]); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2]); ln.new(mx.outputs[0], out.inputs[0])
    for f in (0, F + 1): mp.inputs['Location'].default_value = tuple(v * f / 30 for v in speed); mp.inputs['Location'].keyframe_insert('default_value', frame=f); ns.inputs['W'].default_value = .5 * f / 30; ns.inputs['W'].keyframe_insert('default_value', frame=f)
    return m


def sheets(level, n=6, a=.30, x=(-1.94, 1.74), y=(-.27, 2.09), z0=.02, e=.8, scale=2.2, amp=.02):
    """gas lying in the room: n level sheets between the floor and level(f)"""
    for i in range(n):
        m = gas_mat('gsh%d' % i, a=a, scale=scale * (1 + .10 * i), e=e, speed=(.10 + .03 * i, .05 - .02 * i, 3.7 * i)); g = grid_mesh('gs%d' % i, [[(lerp(*x, u), lerp(*y, w), amp * (mnoise.noise(V((u * 5, w * 4, i * 3.1))))) for w in np.linspace(0, 1, 14)] for u in np.linspace(0, 1, 18)], [m], coll, sub=0); g.visible_shadow = False
        for f in range(-1, F + 3): L = level(f); z = z0 + (L - z0) * (i + .6) / n; g.location = (0, 0, max(.004, z)); g.color = (1, 1, 1, min(1, max(0, (L - .01) / .06))); g.keyframe_insert('location', frame=f); g.keyframe_insert('color', frame=f)
        lin(g)
def soft_walls(m, w=.22, fl=.07):
    """billboards fade out where they come close to the kitchen walls and the floor (no hard cut lines)"""
    if m.get('soft'): return m
    m['soft'] = 1; nd, ln = m.node_tree.nodes, m.node_tree.links; mx = [n for n in nd if n.type == 'MIX_SHADER'][0]; src = mx.inputs[0].links[0].from_socket; g = nd.new('ShaderNodeNewGeometry'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(g.outputs['Position'], sx.inputs[0]); cur = src
    for ax, a0, a1 in ((1, 2.10, 2.10 - w), (0, 1.75, 1.75 - w), (0, -1.95, -1.95 + w), (1, -.27, -.27 + w), (2, 0, fl)):
        if ax == 1 and a0 < 0: continue
        mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = a0; mr.inputs[2].default_value = a1; ln.new(sx.outputs[ax], mr.inputs[0]); mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; ln.new(cur, mu.inputs[0]); ln.new(mr.outputs[0], mu.inputs[1]); cur = mu.outputs[0]
    ln.new(cur, mx.inputs[0]); return m
ROOMY = SHOT in ('A1', 'J1', 'A2', 'B2', 'C2', 'D1', 'E1', 'H1', 'G1')
def GSM(e=.75, name='gsm'): m = smoke_mat(name, lit=GASL, dark=GASD, e=e); return soft_walls(m, w=.05 if SHOT in ('A2',) else .22) if ROOMY else m


def fog(cam, n, box_, size=(.5, .9), a=.22, seed=3, e=.75, drift=.10, k=lambda f: 1.0, zk=None, mat=None, t0=0):
    """n soft puffs that stay in the picture and drift; box_ = ((x0, x1), (y0, y1), (z0, z1)); zk(f) scales the height"""
    rr = random.Random(seed); m = mat or GSM(e)
    for i in range(n):
        q = C.plane('fg%d_%d' % (seed, i), 1, 1, (0, 0, -90), m, coll); c = q.constraints.new('COPY_ROTATION'); c.target = cam; q.visible_shadow = False; p = V([rr.uniform(*b) for b in box_]); w = rr.uniform(*size); ph = [rr.uniform(0, 6.28) for _ in range(3)]; al = a * rr.uniform(.6, 1.2)
        for f in list(range(-1, F + 3, 2)) + [F + 3]:
            t = (f + t0) / 30; d = V((math.sin(ph[0] + t * .9), math.sin(ph[1] + t * .7), .35 * math.sin(ph[2] + t * 1.1))) * drift; z = p.z * (zk(f) if zk else 1); q.location = (p.x + d.x, p.y + d.y, z + d.z); q.scale = (w * (1 + .08 * math.sin(ph[0] + t)),) * 3; q.color = (1, 1, 1, al * k(f)); q.keyframe_insert('location', frame=f); q.keyframe_insert('scale', frame=f); q.keyframe_insert('color', frame=f)
        lin(q)


def leak(cam, p, d, f0, f1, per=2.0, v=.9, grav=1.6, s=(.015, .22), life=30, a=.42, seed=5, floor=.05, spread=.10, e=.85, out=.55):
    """gas puffs that shoot out of the crack, fall like water and run out over the floor"""
    rr = random.Random(seed); m = GSM(e, 'gsl')
    for i in range(int((f1 - f0) * per)):
        f_ = f0 + i / per
        if f_ + life < 0: continue
        q = C.plane('lk%d_%d' % (seed, i), 1, 1, (0, 0, -90), m, coll); c = q.constraints.new('COPY_ROTATION'); c.target = cam; q.visible_shadow = False; x = V(p); w = V(d).normalized() * v * rr.uniform(.7, 1.2) + V([rr.gauss(0, spread * v) for _ in range(3)]); k = rr.uniform(.8, 1.25); an = rr.uniform(0, 6.28); hit = False
        for j in range(0, life + 1):
            f = f_ + j; u = j / life
            if j:
                w = w * .955 + V((0, 0, -grav / 30)); x = x + w / 30; r = .30 * k * lerp(s[0], s[1], u ** .7)
                if x.z < floor + r: x.z = floor + r; (w.__setitem__(slice(None), V((w.x * .6 + math.cos(an) * out, w.y * .6 + math.sin(an) * out, 0))) if not hit else None); hit = True
            if j % 2 == 0 or j == life: z = k * lerp(s[0], s[1], u ** .7); q.location = x; q.scale = (z,) * 3; q.color = (1, 1, 1, a * min(1, j / 3 + .3) * (1 - u) ** .8); q.keyframe_insert('location', frame=f); q.keyframe_insert('scale', frame=f); q.keyframe_insert('color', frame=f)
        if f_ >= 1: q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) - 1)
        q.hide_render = False; q.keyframe_insert('hide_render', frame=int(math.ceil(f_))); q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) + life + 1); lin(q)


# ---------------------------------------------------------------- fire billboards: object colour red channel = heat (1 white-yellow .. 0 dark smoke)
def fire_mat(name='firem', k=1.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = CB.smoke_mat(name + '_', e=1.0); m.name = name; nd, ln = m.node_tree.nodes, m.node_tree.links; em = [n for n in nd if n.type == 'EMISSION'][0]; ns = [n for n in nd if n.type == 'TEX_NOISE'][0]; ns.inputs['Detail'].default_value = 6; oi = nd.new('ShaderNodeObjectInfo'); sc = nd.new('ShaderNodeSeparateColor'); ln.new(oi.outputs['Color'], sc.inputs[0]); ad = nd.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 1.1; ad.inputs[2].default_value = -.55; ln.new(ns.outputs[0], ad.inputs[0]); a2 = nd.new('ShaderNodeMath'); a2.operation = 'ADD'; a2.use_clamp = True; ln.new(ad.outputs[0], a2.inputs[0]); ln.new(sc.outputs[0], a2.inputs[1])
    cr = nd.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = 0; E[0].color = (.030, .024, .022, 1); E[1].position = 1; E[1].color = (1.0, .74, .34, 1)
    for p, c in ((.22, (.075, .050, .042, 1)), (.38, (.42, .055, .010, 1)), (.60, (1.0, .22, .020, 1)), (.82, (1.0, .46, .085, 1))): q = E.new(p); q.color = c
    st = nd.new('ShaderNodeValToRGB'); E = st.color_ramp.elements; E[0].position = .20; E[0].color = (.10,) * 3 + (1,); E[1].position = 1; E[1].color = (1,) * 3 + (1,); q = E.new(.60); q.color = (.42,) * 3 + (1,); mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 7.0 * k; ln.new(a2.outputs[0], cr.inputs[0]); ln.new(a2.outputs[0], st.inputs[0]); ln.new(st.outputs[0], mu.inputs[0])
    for l in list(em.inputs[0].links): ln.remove(l)
    ln.new(cr.outputs[0], em.inputs[0]); ln.new(mu.outputs[0], em.inputs[1]); return soft_walls(m, .30, .20) if SHOT == 'G1' else m


def fire(cam, pos, f0, n, v=(0, 0, 1), sp=4.0, spread=.6, s=(.2, 1.6), life=24, per=20, cool=.55, drag=2.4, up=1.5, a=.95, seed=1, jit=.1, hot=1.0, k=1.0, tail=.0):
    """burst of n fire puffs from pos; cool = part of the life after which they are smoke"""
    rr = random.Random(seed); m = fire_mat(k=k) if k == 1 else fire_mat('firem%g' % k, k)
    for i in range(n):
        f_ = f0 + i / per; q = C.plane('fi%d_%d' % (seed, i), 1, 1, (0, 0, -900), m, coll); c = q.constraints.new('COPY_ROTATION'); c.target = cam; q.visible_shadow = False; p = V(pos(rr) if callable(pos) else pos) + V([rr.uniform(-jit, jit) for _ in range(3)]); d = V(v(p, rr) if callable(v) else v).normalized() + V([rr.gauss(0, spread) for _ in range(3)]); w = d * sp * rr.uniform(.35, 1.1); z0 = rr.uniform(.7, 1.3); L = int(life * rr.uniform(.8, 1.25)); h0 = hot * rr.uniform(.85, 1.1)
        for j in sorted(set(list(range(0, L + 1, 2)) + [1, L])):
            t = j / 30; u = j / L; f = f_ + j; q.location = p + w * (t / (1 + drag * t)) + V((0, 0, up * t * t * .6 + up * .25 * t)); q.scale = (z0 * lerp(s[0], s[1], 1 - (1 - u) ** 2.2),) * 3; h = h0 * max(tail, 1 - (u / cool) ** 1.1) if u < cool else tail; q.color = (h, 0, 0, a * min(1, j / 1.5 + .5) * (1 - u ** 2.2)); q.keyframe_insert('location', frame=f); q.keyframe_insert('scale', frame=f); q.keyframe_insert('color', frame=f)
        if f_ >= 1: q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) - 1)
        q.hide_render = False; q.keyframe_insert('hide_render', frame=int(math.ceil(f_))); q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) + L + 1); lin(q)


def embers(p, f0, n, v=7.0, size=(.008, .022), aim=(0, 0, 1), spread=.6, grav=5, life=40, seed=2, col=(1, .35, .04), e=9.0, ground=None): drops(p, aim, f0, f0 + 3, n, v=v, spread=spread, size=size, m=emk('emb%d' % seed, col, e), grav=grav, life=life, seed=seed, ground=ground)


def flashl(c, f0, e, d=2.4, col=(1, .72, .40), r=.3, floor=0.0): return lamp('flp', c, col, lambda f: e * (ex(f, f0, d) + (floor if f >= f0 else 0) * (1 + .25 * math.sin(f * 2.1) + .2 * math.sin(f * 3.7))), r)


# ---------------------------------------------------------------- light
def set_em(name, col, e):
    m = bpy.data.materials.get(name)
    for n in m.node_tree.nodes:
        if n.type == 'EMISSION': n.inputs[0].default_value = (*col, 1); n.inputs[1].default_value = e
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Color'].default_value = (*col, 1); n.inputs['Emission Strength'].default_value = e


def night(k=1.0, moon=1.0, **kw):
    """the kitchen at night: only blue light through the window"""
    kw.setdefault('lit', False); kitchen(light=.015, **kw); C.box('hcl', (3.6, 2.0, .05), (.8, 2.10 + .98, 2.68), C.mat('k_hcl', (.30, .22, .16), rough=.9), coll); set_em('k_sky', (.10, .22, .55), .9); C.area('moon', (-1.80, .35, 1.75), .9, 40 * moon * k, color=(.42, .62, 1.0), target=(.9, .7, .3)); C.area('mfil', (.2, 1.2, CEIL - .06), 1.6, 7 * k, color=(.40, .58, 1.0), target=(.2, .8, 0)); env(top=(.22, .34, .62), mid=(.10, .16, .30), low=(.02, .03, .05), e=.30 * k)


def day(**kw): kitchen(light=1.0, **kw); C.box('hcl', (3.6, 2.0, .05), (.8, 2.10 + .98, 2.68), C.mat('k_hcl', (.55, .40, .28), rough=.9), coll); C.area('fday', (-.2, -.5, 2.2), 1.0, 14, color=(1, .95, .88), target=(.6, 1.2, 1.1))


# ---------------------------------------------------------------- gas cylinder (unbranded), regulator, rubber hose
def lpg(loc=CYL, knob=lambda f: 0.0, hose=None, crack=None, yaw=0.0, cut=False, reg=True, hosem=None):
    """root at the floor; returns (root, outlet point in the world).  hose = list of world points after the outlet"""
    M, G = km(), gm(); r = new_empty('lpg', coll, loc); r.rotation_euler = (0, 0, yaw); A_ = dict(a0=0, a1=math.pi, n=72) if cut else dict(n=96)
    if cut:
        o_ = rnd_prof(.158, .235, .115, 12); i_ = rnd_prof(.146, .223, .105, 12); lz('gb', o_ + i_[::-1], G['cyl'], cap=G['cutr'], loc=(0, 0, .285), parent=r, **A_)
    else: lz('gb', rnd_prof(.158, .235, .115, 12), G['cyl'], loc=(0, 0, .285), parent=r, **A_)
    lz('gw', [(.1578, .278), (.1600, .280), (.1600, .290), (.1578, .292)], G['cyl2'], parent=r, a0=0, a1=math.pi if cut else 2 * math.pi, n=72); lz('gf', [(.118, 0), (.126, 0), (.126, .006), (.122, .052), (.128, .080), (.120, .080), (.114, .052), (.118, .006), (.118, 0)], G['cyl2'], parent=r, a0=0, a1=math.pi if cut else 2 * math.pi, n=72)
    for i in range(3):          # guard ring on three posts
        a = math.pi / 2 + (i - 1) * 2 * math.pi / 3
        if cut and not (0 <= a <= math.pi): continue
        lz('gp', [(.096, .500), (.101, .500), (.104, .600), (.099, .600)], G['cyl2'], a0=a - .42, a1=a + .42, n=16, cap=G['cyl2'], parent=r)
    t = lz('gr', [(.092, .596), (.106, .596), (.109, .602), (.109, .616), (.106, .622), (.092, .622), (.089, .616), (.089, .602), (.092, .596)], G['cyl2'], parent=r, a0=0, a1=math.pi if cut else 2 * math.pi, n=72)
    lz('gv', [(.0001, .512), (.026, .512), (.026, .528), (.019, .531), (.019, .552), (.022, .555), (.022, .566), (.0001, .566)], M['brass'], parent=r, n=48)
    if not reg: return r, V(loc) + V((0, 0, .57))
    e = new_empty('rg', coll, (0, 0, .566)); e.parent = r; lz('r1', [(.0001, 0), (.027, 0), (.030, .004), (.030, .020), (.038, .026), (.041, .031), (.041, .040), (.036, .046), (.020, .049), (.0001, .049)], G['reg'], parent=e, n=72); lz('r1b', [(.0408, .0335), (.0420, .0345), (.0420, .0365), (.0408, .0375)], M['steel'], parent=e, n=72)
    n_ = cyl('r2', .0085, .050, (.052, 0, .024), M['brass'], e, rot=(0, math.pi / 2, 0)); [cyl('r3', .0100, .003, (.060 + .007 * i, 0, .024), M['brass'], e, rot=(0, math.pi / 2, 0)) for i in range(3)]
    kn = new_empty('knb', coll, (0, 0, .049)); kn.parent = e; lz('k1', [(.0001, 0), (.021, 0), (.022, .003), (.022, .014), (.019, .017), (.0001, .017)], G['knob'], parent=kn, n=48); box('k2', (.058, .013, .013), (0, 0, .020), G['knob'], kn, bevel=.004); box('k3', (.010, .0036, .002), (.022, 0, .0272), emit_mat('k_mark', (1, .85, .7), .9), kn, bevel=.0008); [box('k4', (.0022, .0022, .012), (.0218 * math.cos(q), .0218 * math.sin(q), .0085), G['knob'], kn, rot=(0, 0, q)) for q in np.linspace(0, 2 * math.pi, 20, endpoint=False)]; ani(kn, None, rot=lambda f: (0, 0, knob(f)))
    Rz = Matrix.Rotation(yaw, 3, 'Z'); p0 = V(loc) + Rz @ V((.078, 0, .590)); r['knob'] = kn.name
    if hose is not None: tube('hos', [tuple(p0 - Rz @ V((.018, 0, 0))), tuple(p0)] + [tuple(q) for q in hose], .0098, hosem or gm()['hose'], coll, res=8); lz('clp', [(.0102, -.005), (.0116, -.005), (.0116, .005), (.0102, .005)], M['steel'], loc=tuple(p0 - Rz @ V((.004, 0, 0))), n=40).rotation_euler = (0, math.pi / 2, yaw)
    return r, p0
STH = V((.52, -.52, .905))                                   # hose joins the stove here
def crom(P_, n=8):
    """points of a smooth curve that really passes through P_"""
    P_ = [V(p) for p in P_]; Q = [2 * P_[0] - P_[1]] + P_ + [2 * P_[-1] - P_[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return out + [P_[-1]]
def kit_hose(p0=V((1.278, .06, .59))): return crom([p0 + V((.035, 0, -.002)), p0 + V((.095, -.012, -.022)), p0 + V((.145, -.060, -.075)), p0 + V((.145, -.150, -.110)), p0 + V((.070, -.250, -.040)), p0 + V((-.06, -.300, .10)), V((1.08, -.262, .80)), V((.99, -.330, .905)), V((.80, -.44, .892)), V((.62, -.50, .892)), STH])
HK = kit_hose(); HP = HK[10]; HT_ = (HK[11] - HK[9]).normalized(); HN = (V((.10, .10, 1)) - HT_ * HT_.dot(V((.10, .10, 1)))).normalized()          # the crack: place, along the hose, outwards


# ---------------------------------------------------------------- switch board: three rockers + socket, pressed in at the bottom = on
def swboard(on=lambda f: 0.0, p=SW, sc=1.25, spark=None):
    """returns (root, point of the first rocker to press)"""
    G, M = gm(), km(); r = new_empty('swb', coll, p); r.scale = (sc,) * 3; L = [C.box('sp', (.176, .012, .100), (0, -.006, 0), G['plate'], coll, bevel=.005), C.box('si', (.156, .004, .080), (0, -.013, 0), G['plate2'], coll, bevel=.002)]
    for i, x in enumerate((-.052, -.017, .018)):
        k = new_empty('rk%d' % i, coll, (x, -.013, 0)); b = C.box('rb', (.031, .014, .070), (0, -.003, 0), G['plate'], coll, bevel=.003); b.parent = k; d = C.cyl('rd', .0024, .002, (0, -.0100, .024), M['red'], coll, verts=20, rot=(math.pi / 2, 0, 0)); d.parent = k; L.append(k); fn = on if i == 0 else (lambda f: 0.0); ani(k, None, rot=lambda f, fn=fn: (math.radians(8 - 16 * fn(f)), 0, 0))
    s_ = C.box('sk', (.038, .006, .070), (.056, -.014, 0), G['plate'], coll, bevel=.002); L.append(s_)
    for x, z, w in ((.046, -.010, .0036), (.066, -.010, .0036), (.056, .014, .0046)): L.append(C.cyl('sh', w, .003, (x, -.0168, z), M['dark'], coll, verts=24, rot=(math.pi / 2, 0, 0)))
    for o in L: o.parent = r
    return r, V(p) + V((-.052, -.0235, -.020)) * sc


def press(h, pt, f0, gap0=.16, hold=3, away=.12, side='R', push=0.0, stop=None, lift=.02, fd=(-.12, .96, -.10), fref=None):
    """she faces +y: the index finger comes to pt on the wall at frame f0 (stop = stays that far away)"""
    sg = 1 if side == 'R' else -1; fd = V(fd).normalized(); pn = V((-.25 * sg, -.10, -.96)); pn = (pn - fd * pn.dot(fd)).normalized(); OFF = V((0, 0, 0)); p = V(pt); g0 = stop or 0.0
    gap = lambda f: g0 + (gap0 - g0) * (1 - sm((f - f0 + 11) / 11)) + (away - g0) * sm((f - f0 - hold) / 9); T = lambda f: p - fd * (.178 + gap(f)) + OFF + V((0, 0, -lift * gap(f) / max(.01, gap0) - .25 * gap(f)))
    fingers(h, side, {1: (1.0, .75)}, {1: .07}); arm_solve(coll, h, side, T, fd, pn, F, POST, elbow=(.8 * sg, -.25, -.70)); RUN[h.name, side] = POST[-1]; touch(h, side, lambda f: p - fd * gap(f) + V((0, 0, -lift * gap(f) / max(.01, gap0) - .25 * gap(f))), fref or f0, OFF)


def smudge(h, k=.75): return h


# ---------------------------------------------------------------- balls: colour from the object colour
def ball_mat(name='bmt', e=.55, a=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; p = bs(m); oi = nd.new('ShaderNodeObjectInfo'); ln.new(oi.outputs['Color'], p.inputs['Base Color']); ln.new(oi.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e; p.inputs['Roughness'].default_value = .22; p.inputs['Coat Weight'].default_value = .5; return m


def ball_src(name, r=1.0, m=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=(0, 0, -50)); b = bpy.context.object; b.name = name; b.data.materials.append(m or ball_mat(name + 'm')); [setattr(q, 'use_smooth', True) for q in b.data.polygons]; b.hide_render = True; return b


def balls(n, pos, col, r=.01, seed=3, parent=None, src=None, k=lambda i, f: 1.0, e=.55, colk=False, name='bl'):
    """pos(i, f, rr0) -> place; col(i, f) -> colour"""
    b = src or ball_src(name + 's', m=ball_mat(name + 'm', e)); rr = random.Random(seed); O = []
    for i in range(n):
        q = [rr.random() for _ in range(8)]; o = bpy.data.objects.new('%s%d' % (name, i), b.data); coll.objects.link(o); o.parent = parent; w = r * (.75 + .5 * q[7]); O.append(o)
        for f in range(-1, F + 3):
            o.location = pos(i, f, q); o.keyframe_insert('location', frame=f); o.scale = (max(1e-5, w * k(i, f)),) * 3; o.keyframe_insert('scale', frame=f)
            if colk or f == -1: o.color = (*col(i, f, q), 1); (o.keyframe_insert('color', frame=f) if colk else None)
        lin(o)
    return O
tri = lambda t: 1 - abs((t % 2) - 1)
def bounce(q, t, lo, hi, sp=1.0): return V([lo[j] + (hi[j] - lo[j]) * tri(2 * q[j] + sp * t * (.5 + q[3 + j])) for j in range(3)])
BLUE, YEL, CLR, ODO = (.18, .50, 1.0), (.62, .90, .08), (.80, .90, 1.0), (1.0, .62, .02)


# ---------------------------------------------------------------- the house: front wall at y = 0 looks at -y, 6.0 x 5.0 x 3.1
HW, HD, HH = 3.0, 5.0, 3.0
def sky(day_=False):
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nd, ln = w.node_tree.nodes, w.node_tree.links; nd.clear(); o = nd.new('ShaderNodeOutputWorld'); b = nd.new('ShaderNodeBackground'); b.inputs[1].default_value = 1.0 if day_ else .42; ln.new(b.outputs[0], o.inputs[0]); tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sx.inputs[0]); cr = nd.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; A1, A2, A3 = (((.95, .80, .60, 1), (.42, .66, .95, 1), (.12, .34, .78, 1)) if day_ else ((.16, .20, .42, 1), (.045, .085, .25, 1), (.010, .022, .085, 1))); E[0].position = 0; E[0].color = A1; E[1].position = .55; E[1].color = A3; q = E.new(.16); q.color = A2; ln.new(sx.outputs[2], cr.inputs[0]); col = cr.outputs[0]
    if not day_:
        vo = nd.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 70; ln.new(tc.outputs['Generated'], vo.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .055; mr.inputs[2].default_value = .015; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 2.6; ln.new(vo.outputs[0], mr.inputs[0]); ad = nd.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; ln.new(cr.outputs[0], ad.inputs[6]); ln.new(mr.outputs[0], ad.inputs[7]); col = ad.outputs[2]
    ln.new(col, b.inputs[0])


def tree(p, h=3.2, seed=1, m=None):
    rr = random.Random(seed); p = V(p); tk = C.mat('h_trunk', (.12, .07, .04), rough=.9); lf = m or C.mat('h_leaf', (.035, .13, .035), rough=.8); tube('trk', [p, p + V((.05, 0, h * .3)), p + V((-.05, .05, h * .62))], .09, tk, coll)
    for i in range(12): C.sphere('lf', rr.uniform(.42, .72) * h / 3.2, tuple(p + V((rr.gauss(0, .55), rr.gauss(0, .5), h * .72 + rr.gauss(0, .38)))), lf, coll, seg=14, rings=9, scale=(1, 1, .82))


def house(day_=False, blow=None, door=lambda f: 0.0, ruin=False):
    """blow = (frame windows burst, frame the roof goes)"""
    P = C.mat('h_wall', (.12, .42, .46), rough=.85); P2 = C.mat('h_trim', (.85, .62, .24), rough=.7); RF = C.mat('h_roof', (.50, .45, .40), rough=.9); IN = C.mat('h_in', (.60, .40, .28), rough=.9); W_ = km()['door']; ST_ = km()['steel']; GR = C.mat('h_grnd', (.17, .115, .075) if not day_ else (.34, .24, .15), rough=.95); rr = random.Random(12); T_ = .14; D = dict(cells=[], roof=[], win=[], door=None)
    C.box('gr', (120, 120, .2), (0, 20, -.10), GR, coll); C.box('path', (1.3, 7, .03), (0, -3.6, .012), C.mat('h_path', (.42, .36, .30), rough=.9), coll, bevel=.01); C.box('step', (1.5, .55, .14), (0, -.30, .07), RF, coll, bevel=.01)
    op = [(-.50, .50, 0, 2.10), (-2.30, -1.20, .95, 2.05), (1.20, 2.30, .95, 2.05)]; xs = [-3, -2.65, -2.3, -1.75, -1.2, -.85, -.5, 0, .5, .85, 1.2, 1.75, 2.3, 2.65, 3]; zs = [0, .48, .95, 1.5, 2.05, 2.10, 2.55, 3.0]
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            x0, x1, z0, z1 = xs[i], xs[i + 1], zs[j], zs[j + 1]; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            if any(a < cx < b and c < cz < d for a, b, c, d in op): continue
            D['cells'].append(C.box('wc', (x1 - x0, T_, z1 - z0), (cx, T_ / 2, cz), P, coll))
    for x in (-HW + T_ / 2, HW - T_ / 2):
        for i in range(5):
            for j in range(4): y0 = T_ + (HD - T_) * i / 5; D['cells'].append(C.box('wc', (T_, (HD - T_) / 5, HH / 4), (x, y0 + (HD - T_) / 10, HH * (j + .5) / 4), P, coll))
    C.box('bk', (2 * HW, T_, HH), (0, HD - T_ / 2, HH / 2), IN, coll); C.box('fl', (2 * HW - .3, HD - .3, .04), (0, HD / 2, .02), IN, coll)
    for i in range(8):
        for j in range(6): w = 2 * HW / 8; d = (HD + .3) / 6; D['roof'].append(C.box('rf', (w, d, .16), (-HW + w * (i + .5), -.15 + d * (j + .5), HH + .08), RF, coll))
    for i in range(8): w = 2 * HW / 8; D['roof'].append(C.box('pp', (w, .12, .46), (-HW + w * (i + .5), -.06, HH + .39), P2, coll)); D['roof'].append(C.box('pp', (w, .12, .46), (-HW + w * (i + .5), HD - .06, HH + .39), P2, coll))
    for x in (-HW + .06, HW - .06): D['roof'] += [C.box('pp', (.12, 1.2, .46), (x, .6 + 1.22 * j, HH + .39), P2, coll) for j in range(4)]
    tk = new_empty('tank', coll, (1.7, 3.0, HH + .16)); bk = C.mat('h_tank', (.022, .022, .026), rough=.5); lz('tk1', [(.0001, 0), (.55, 0), (.57, .05), (.56, .18), (.58, .22), (.56, .36), (.58, .40), (.56, .55), (.58, .60), (.56, .74), (.50, .90), (.22, 1.02), (.20, 1.08), (.0001, 1.08)], bk, parent=tk, n=64); D['tank'] = tk
    for x0, x1, z0, z1 in op[1:]:
        e = new_empty('win', coll, ((x0 + x1) / 2, .02, (z0 + z1) / 2)); w, h = x1 - x0, z1 - z0; gl = em_mat('h_glass', (.12, .24, .50), .10 if not day_ else 0, base=(.03, .06, .10), rough=.06, coat=1)
        for q in ((w + .10, .10, .07, 0, h / 2), (w + .10, .10, .07, 0, -h / 2), (.07, .10, h, w / 2, 0), (.07, .10, h, -w / 2, 0), (.05, .06, h, 0, 0)): o = C.box('wf', q[:3], (q[3], 0, q[4]), W_, coll); o.parent = e
        for sg in (-1, 1): o = C.box('wg', (w / 2 - .05, .012, h - .06), (sg * w / 4, .02, 0), gl, coll); o.parent = e; o['glass'] = 1
        for i in range(7): o = C.cyl('wb', .008, h, (-w / 2 + w * (i + .5) / 7, -.05, 0), km()['iron'], coll, verts=10); o.parent = e
        D['win'].append(e); D['cells'].append(C.box('chj', (w + .5, .45, .07), ((x0 + x1) / 2, -.20, z1 + .20), P2, coll, bevel=.006))
    D['cells'].append(C.box('chj', (1.5, .55, .07), (0, -.24, 2.36), P2, coll, bevel=.006)); d = new_empty('hdoor', coll, (-.46, .04, 0)); o = C.box('dl', (.92, .05, 2.04), (.46, 0, 1.03), W_, coll, bevel=.005); o.parent = d; D['door'] = d
    for z0, z1 in ((.18, .92), (1.08, 1.86)): o = C.box('dp', (.66, .02, z1 - z0), (.46, -.03, (z0 + z1) / 2), C.mat('k_door2', (.42, .21, .08), rough=.4, coat=.3), coll, bevel=.008); o.parent = d
    o = C.sphere('dk', .035, (.84, -.055, 1.0), km()['brass'], coll); o.parent = d
    for x in (-.50, .50): C.box('df', (.09, .20, 2.12), (x, .05, 1.06), W_, coll, bevel=.008)
    C.box('df', (1.10, .21, .09), (0, .05, 2.12), W_, coll, bevel=.008)
    if not blow: ani(d, None, rot=lambda f: (0, 0, door(f)))
    # yard: low wall, plants, neighbours
    for x in (-4.6, 4.6): C.box('yw', (.16, 9, .9), (x, 1.5, .45), C.mat('h_yw', (.52, .42, .32), rough=.9), coll)
    for i, (x, y, h) in enumerate(((-4.9, 6.5, 5.2), (4.6, 7.8, 6.0), (-9, 11, 5.5), (9.5, 10, 5.0), (0.5, 12, 6.2))): tree((x, y, 0), h, seed=i + 2)
    nb = [C.mat('h_nb%d' % i, c, rough=.9) for i, c in enumerate(((.42, .30, .24), (.30, .34, .30), (.46, .40, .26)))]
    for i, (x, y, w, h) in enumerate(((-13, 17, 7, 3.4), (12, 18, 8, 6.4), (-4, 24, 8, 3.2), (4, 27, 7, 6.2), (-20, 26, 9, 6.0), (21, 25, 8, 3.4))):
        C.box('nb', (w, 6, h), (x, y, h / 2), nb[i % 3], coll); C.box('nbp', (w + .2, 6.2, .3), (x, y, h + .1), RF, coll)
        for k in (-1, 1): C.box('nbw', (1.1, .05, 1.1), (x + k * w / 4, y - 3.02, h - 1.6), emit_mat('h_lit', (1, .62, .26), 1.6) if (i + k) % 3 == 0 and not day_ else gl, coll)
    if blow: blow_house(D, *blow, rr=rr)
    return D


def blow_house(D, f1, f2, rr):
    ctr = V((0, 2.2, 1.0))
    for e in D['win']:                       # frames and glass leave first
        for o in list(e.children):
            m = o.matrix_local.translation + e.location; o.parent = None; o.location = m
            if o.get('glass'):
                o.hide_render = False; o.keyframe_insert('hide_render', frame=f1 - 1); o.hide_render = True; o.keyframe_insert('hide_render', frame=f1)
                for _ in range(34): g = C.box('sh', (rr.uniform(.03, .16), .008, rr.uniform(.03, .16)), tuple(V(m) + V((rr.uniform(-.24, .24), 0, rr.uniform(-.5, .5)))), o.data.materials[0], coll); fling(g, f1, (rr.gauss(0, 2.2) + (m.x * .5), -rr.uniform(4, 11), rr.uniform(-.5, 4)), [rr.uniform(-14, 14) for _ in range(3)], ts=.62, floor=.02, drag=.4)
            else: fling(o, f1, (rr.gauss(0, 1.6), -rr.uniform(3, 7), rr.uniform(.3, 3.4)), [rr.uniform(-9, 9) for _ in range(3)], ts=.62, hide=False, floor=.04, drag=.4)
    d = D['door']; fling(d, f1 + 1, (.6, -8.0, 2.6), (-2.6, .8, 1.4), ts=.62, hide=False, floor=.05, drag=.35)
    for o in D['cells']:
        p = o.location.copy(); q = p - ctr; hi = p.z > 1.45
        if hi or rr.random() < .22: fling(o, f2 + rr.uniform(0, 1.5), (q.x * rr.uniform(.9, 2.0), (q.y * rr.uniform(.8, 1.8)) if p.y > .3 else -rr.uniform(2.0, 6.5), rr.uniform(1.0, 4.5) + (p.z - 1.2)), [rr.uniform(-6, 6) for _ in range(3)], ts=.62, hide=False, floor=.12, drag=.3)
    for o in D['roof']:
        p = o.location.copy(); q = p - ctr; r_ = math.hypot(q.x, q.y); fling(o, f2 + r_ * .25, (q.x * rr.uniform(.7, 1.5), q.y * rr.uniform(.7, 1.4) - .8, rr.uniform(8.5, 13.5) - r_ * 1.1), [rr.uniform(-5, 5) for _ in range(3)], ts=.62, hide=False, floor=.12, drag=.3)
    fling(D['tank'], f2 + 1, (.9, -1.2, 14.5), (2.2, 1.1, .5), ts=.62, hide=False, drag=.25)


# ---------------------------------------------------------------- the switch cut open, about 6 x life size, seen from the side (wall on the right, room on the left)
def xswitch(on, K=1.0):
    """on(f): 0 = open, 1 = contacts touch.  returns the contact point"""
    G, M = gm(), km(); r = new_empty('xsw', coll); wl = C.mat('x_wall', (.36, .17, .11), rough=.95); pl = C.mat('x_plas', (.52, .53, .55), rough=.42, coat=.25); pc = C.mat('x_pcut', (.90, .36, .20), rough=.5)
    def B(sz, p, m, bv=.003, rot=(0, 0, 0)): return box('xb', sz, p, m, r, bevel=bv, rot=rot)
    # wall plate (its cut edge is orange) and the housing: back, top, bottom, far side
    for z0, z1 in ((.128, .30), (-.30, -.128)): B((.030, .24, z1 - z0), (-.150, .02, (z0 + z1) / 2), pl); B((.031, .004, z1 - z0), (-.150, -.1005, (z0 + z1) / 2), pc, .001)
    for z in (-.150, .150): B((.30, .24, .022), (.005, .02, z), pl); B((.30, .004, .022), (.005, -.1005, z), pc, .001)
    B((.022, .24, .322), (.160, .02, 0), pl); B((.022, .004, .322), (.160, -.1005, 0), pc, .001); B((.34, .02, .32), (.005, .148, 0), C.mat('x_far', (.10, .16, .22), rough=.7)); B((.30, .30, .9), (.335, .06, 0), wl, .001)
    # fixed contact with its screw terminal
    B((.120, .060, .014), (.092, -.020, -.112), G['cop']); B((.014, .060, .060), (.040, -.020, -.090), G['cop']); lz('fc', [(.0001, 0), (.017, 0), (.017, .006), (.012, .011), (.0001, .012)], G['sil'], parent=r, loc=(.033, -.020, -.075), n=40).rotation_euler = (0, -math.pi / 2, 0); cyl('tw', .0095, .17, (.150, -.020, -.112), C.mat('x_wr', (.70, .03, .02), rough=.35, coat=.4), r, rot=(0, math.pi / 2, 0))
    # rocker with the moving copper arm, pivot at (-.128, 0)
    k = new_empty('xrk', coll, (-.125, -.010, 0)); k.parent = r; G_ = G['plate']; [setattr(o, 'parent', k) for o in (C.box('rk', (.050, .13, .242), (-.030, 0, 0), G_, coll, bevel=.010), C.box('rk2', (.060, .10, .050), (.022, 0, 0), G_, coll, bevel=.008), C.cyl('pv', .012, .16, (0, 0, 0), M['steel'], coll, verts=32, rot=(math.pi / 2, 0, 0)))]
    a = new_empty('xar', coll, (-.090, -.020, .006)); a.parent = r; [setattr(o, 'parent', a) for o in (C.box('ar', (.012, .050, .110), (.020, 0, -.046), G['cop'], coll, bevel=.003), C.box('ar2', (.050, .050, .012), (.000, 0, .006), G['cop'], coll, bevel=.003))]; c = lz('mc', [(.0001, 0), (.017, 0), (.017, .006), (.012, .011), (.0001, .012)], G['sil'], parent=a, loc=(.026, 0, -.083), n=40); c.rotation_euler = (0, math.pi / 2, 0)
    sp = [(-.075 + .030 * i / 40, -.020 + .013 * math.cos(i * .95), .070 + .013 * math.sin(i * .95)) for i in range(0)]
    ani(k, None, rot=lambda f: (0, math.radians(-9 + 18 * on(f)), 0)); ani(a, lambda f: (-.110 + .0365 * on(f), -.020, .006), rot=lambda f: (0, math.radians(7 * (1 - on(f))), 0)); spn = []
    for i in range(11): spn += [(.012 * math.cos(q) + .0, .012 * math.sin(q), .008 * i + .008 * j / 8) for j, q in enumerate(np.linspace(0, 2 * math.pi, 8, endpoint=False))]
    q = tube('spr', spn, .0026, M['steel'], coll, res=4); q.parent = r; q.location = (-.055, -.020, .040); return V((.0085, -.020, -.0755))


def arc(a, b, f0, f1, n=5, amp=.010, r=.0014, col=(.55, .75, 1.0), e=40, seed=3):
    """crackling little arcs between two points, a new shape on every frame"""
    rr = random.Random(seed); m = emk('arcm', col, e); m2 = emk('arcw', (1, 1, 1), e * 1.4)
    for f in range(f0, f1 + 1):
        for i in range(n):
            P_ = [V(a).lerp(V(b), u) + V([rr.gauss(0, amp) * math.sin(math.pi * u) for _ in range(3)]) for u in np.linspace(0, 1, 9)]; o = tube('arc', P_, r * rr.uniform(.6, 1.2), m2 if i == 0 else m, coll, res=3); o.visible_shadow = False
            o.hide_render = True; o.keyframe_insert('hide_render', frame=f - 1); o.hide_render = False; o.keyframe_insert('hide_render', frame=f); o.hide_render = True; o.keyframe_insert('hide_render', frame=f + 1)
