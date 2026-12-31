"""BUILDING FIRE reel: tower at night, the flat on the 10th floor, corridor with lift and stairs, lift shaft, fire engine with platform.
Metres.  Flat: x -2.4 .. 2.4, y 0 (window wall) .. 4.2 (front door wall); corridor y 4.3 .. 6.0; the lift and the stair door are in the far corridor wall."""
import sys
S0 = '/home/user/projectfire/scripts'
if '--' not in sys.argv: sys.argv.append('--')
if not any(a.startswith('out=') for a in sys.argv): sys.argv.append('out=/home/user/projectfire/renders/frames')
sys.path.insert(0, S0); import fire_edl, fire_edl_v1, os
_sh = [a[5:] for a in sys.argv if a.startswith('shot=')]
if _sh and _sh[0] in fire_edl.OFF or _sh == ['TH']: fire_edl = fire_edl_v1; sys.modules['fire_edl'] = fire_edl      # rendered before the voice: old timing, entered at OFF
for k in ('gas_edl', 'cook_edl', 'sim_edl'): sys.modules[k] = fire_edl
sys.path.insert(0, '/home/user/projectgas/scripts')
from gas_base import *
import gas_base as GB
s.cycles.transparent_max_bounces = 110          # deep smoke: many thin layers over each other
GB.ROOMY = (); R_ = '/home/user/projectfire'; S_ = S0
OR, BL, WARM = (1.0, .42, .10), (.42, .62, 1.0), (1, .84, .64)
wf = lambda k: at(WT[k]); X0, X1, YD, CZ = -2.4, 2.4, 4.2, 2.70; YC, YW2 = 4.30, 6.0; LX, SX = 2.2, -2.4; DW, DH = .47, 2.08
# ---------------------------------------------------------------- the hero (light skin, short brown hair, blue eyes, yellow shirt)
rb.SRC['hero08'] = 'Adults/Male_Adult_08'; rb.BUILD['hero08'] = (1.78, 1.0); rb.GROUND['hero08'] = rb.GROUND['guest']; _man0 = man
def big_eyes(h, k=.13, r0=.009, r1=.030):
    """slightly larger eyes: everything around each eye bone grows, in every face shape"""
    me = h.face_mesh; W_ = me.matrix_world; sc = W_.to_scale().x; inv = W_.inverted(); kb = me.data.shape_keys.key_blocks; n = len(me.data.vertices); co = np.empty(n * 3); kb[0].data.foreach_get('co', co); B = co.reshape(-1, 3).copy(); s_ = np.ones(n); ce = np.zeros((n, 3))
    for b in ('Bip01 REye', 'Bip01 LEye'):
        c = np.array(inv @ (h.arm.matrix_world @ h.arm.data.bones[b].head_local)); d = np.linalg.norm(B - c, axis=1) * sc; x = np.clip((r1 - d) / (r1 - r0), 0, 1); x = x * x * (3 - 2 * x); w = x > 0; s_[w] = 1 + k * x[w]; ce[w] = c
    print('EYES', int((s_ > 1.01).sum()))
    for b in kb: b.data.foreach_get('co', co); A_ = co.reshape(-1, 3); b.data.foreach_set('co', (ce + (A_ - ce) * s_[:, None]).ravel())
    me.data.vertices.foreach_set('co', (ce + (B - ce) * s_[:, None]).ravel()); me.data.update()
def man(xy=(0, 0), yaw=0, role='hero08', **k):
    h = _man0(xy, yaw, role=role, **k)
    if role == 'hero08':
        big_eyes(h)
        for n in bpy.data.materials['hero08_eye'].node_tree.nodes:
            if n.type == 'MIX' and n.blend_type == 'MULTIPLY': c = n.inputs[7].default_value; n.inputs[7].default_value = (.55, .95, 1.35, 1) if abs(c[2] - .07) < .01 else (.92, .90, .88, 1)
        hm = bpy.data.materials.get('hair_hero08')
        if hm: [setattr(n.inputs['Color'], 'default_value', (.040, .021, .011, 1)) for n in hm.node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED']
    return h


FM = {}
def fm_():
    if FM: return FM
    FM.update(wall=C.mat('f_wall', (.16, .40, .42), rough=.85), wallw=C.mat('f_wallw', (.66, .60, .50), rough=.85), cw=C.mat('f_cw', (.58, .52, .42), rough=.8), dado=C.mat('f_dado', (.34, .12, .07), rough=.45, coat=.2), ceil=C.mat('f_ceil', (.74, .72, .68), rough=.9), door=C.mat('f_door', (.46, .21, .08), rough=.36, coat=.35), door2=C.mat('f_door2', (.34, .15, .055), rough=.4, coat=.3), fr=C.mat('f_fr', (.24, .10, .04), rough=.4, coat=.3), steel=C.mat('f_steel', (.62, .63, .66), rough=.24, metal=1.0), steel2=C.mat('f_steel2', (.34, .35, .38), rough=.35, metal=1.0), brass=km()['brass'], conc=C.mat('f_conc', (.36, .35, .33), rough=.92), cut=C.mat('f_cut', (.80, .30, .13), rough=.7), dark=C.mat('f_dark', (.02, .02, .024), rough=.4), white=C.mat('f_white', (.78, .77, .73), rough=.4), sofa=C.mat('f_sofa', (.42, .10, .07), rough=.85), wood=C.mat('f_wood', (.36, .19, .08), rough=.4, coat=.25), green=C.mat('f_green', (.02, .20, .09), rough=.5), cloth=C.mat('f_cloth', (1.0, .62, .02), rough=.8), wet=C.mat('f_wet', (.10, .26, .42), rough=.30, coat=.55), red=C.mat('f_red', (.62, .03, .02), rough=.28, coat=.6))
    return FM


# ---------------------------------------------------------------- smoke that thins out near walls (no hard cut lines)
def sm_mat(name, lit=(.17, .16, .155), dark=(.045, .042, .042), e=1.0, planes=(), bounce=None):
    """planes = (axis, value where it is gone, value where it is full)"""
    return soften(smoke_mat(name, lit=lit, dark=dark, e=e), planes)
def soften(m, planes):
    if m.get('soft') or not planes: return m
    m['soft'] = 1; nd, ln = m.node_tree.nodes, m.node_tree.links; mx = [n for n in nd if n.type == 'MIX_SHADER'][0]; cur = mx.inputs[0].links[0].from_socket; g = nd.new('ShaderNodeNewGeometry'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(g.outputs['Position'], sx.inputs[0])
    for ax, a0, a1 in planes: mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = a0; mr.inputs[2].default_value = a1; ln.new(sx.outputs[ax], mr.inputs[0]); mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; ln.new(cur, mu.inputs[0]); ln.new(mr.outputs[0], mu.inputs[1]); cur = mu.outputs[0]
    ln.new(cur, mx.inputs[0]); return m
ROOMP = ((0, X0, X0 + .3), (0, X1, X1 - .3), (1, 0, .3), (1, YD, YD - .25), (2, CZ, CZ - .06))
CORP = ((1, YC, YC + .22), (1, YW2, YW2 - .22), (2, CZ, CZ - .06))
def rsmoke(e=1.0, lit=(.20, .185, .175)): return sm_mat('rsm', lit=lit, e=e, planes=ROOMP)
def csmoke(e=1.0, lit=(.24, .20, .17)): return sm_mat('csm', lit=lit, e=e, planes=CORP)


# ---------------------------------------------------------------- small things
def rbox(n, s_, p, m, b=.006, par=None, rot=None):
    o = C.box(n, s_, p, m, coll, bevel=b) if b else C.box(n, s_, p, m, coll)
    if rot: o.rotation_euler = rot
    if par: o.parent = par
    return o


def panel_door(par, w=2 * DW - .02, h=DH - .02, t=.045, m=None):
    """door leaf in local space: hinge at x = 0, leaf along +x, front face at -y; panels, lock, handle, both sides"""
    M = fm_(); L = [rbox('dl', (w, t, h), (w / 2, 0, h / 2), m or M['door'], .004, par)]
    for sg in (-1, 1):
        for z0, z1 in ((.18, .86), (1.02, h - .16)):
            for i in (0, 1): L.append(rbox('dp', (w / 2 - .13, .012, z1 - z0), (w * (.27 + .46 * i), sg * (t / 2 + .003), (z0 + z1) / 2), M['door2'], .010, par))
        L.append(rbox('dk1', (.045, .012, .19), (w - .065, sg * (t / 2 + .006), .98), M['brass'], .004, par)); q = C.cyl('dk2', .011, .055, (w - .065, sg * (t / 2 + .030), 1.02), M['brass'], coll, verts=20, rot=(math.pi / 2, 0, 0)); q.parent = par; L.append(rbox('dk3', (.125, .017, .020), (w - .115, sg * (t / 2 + .058), 1.02), M['brass'], .006, par))
    return L


def flat_door(ang=lambda f: 0.0, m=None):
    """front door of the flat: hinge on the left (x = -DW) seen from the room, opens into the room"""
    r = new_empty('fdoor', coll, (-DW + .01, YD + .02, .012)); panel_door(r, m=m); ani(r, None, rot=lambda f: (0, 0, -ang(f))); return r


# ---------------------------------------------------------------- the flat
def flat(light=1.0, win=True, door=True, cut=False, furn=True, ceil=True, glow=1.0, night_=1.0, walls=True):
    """cut = the door wall is missing left of the door, so that a camera at the side sees both sides of the door"""
    M = fm_(); t = .10; rbox('fl', (X1 - X0, YD + .1, t), (0, YD / 2 + .05, -t / 2), tile_mat('ft', 'xy', lo=(.50, .42, .32), hi=(.50, .42, .32), tw=.60, th=.60, rough=.16, grout=(.22, .18, .14)), 0)
    if ceil: rbox('cl', (X1 - X0, YD, t), (0, YD / 2, CZ + t / 2), M['ceil'], 0)
    if walls: rbox('wl', (t, YD, CZ), (X0 - t / 2, YD / 2, CZ / 2), M['wall'], 0); rbox('wr', (t, YD, CZ), (X1 + t / 2, YD / 2, CZ / 2), M['wall'], 0)
    for x0, x1, z0, z1 in ((X0, -DW, 0, CZ), (DW, X1, 0, CZ), (-DW, DW, DH, CZ)):
        if cut and x0 == X0: continue
        rbox('wd', (x1 - x0, .045, z1 - z0), ((x0 + x1) / 2, YD + .0225, (z0 + z1) / 2), M['wall'], 0)
    for x in (-DW - .02, DW + .02):
        if not (cut and x < 0): rbox('df', (.07, .17, DH + .04), (x, YD + .05, DH / 2), M['fr'], .006)
    rbox('dfh', (2 * DW + .11, .17, .07), (0, YD + .05, DH + .035), M['fr'], .006)
    for x in (X0 + .008, X1 - .008): rbox('sk', (.016, YD, .09), (x, YD / 2, .045), M['fr'], 0)
    if win: window_wall(night_)
    if furn:
        s_ = M['sofa']; rbox('so1', (.86, 1.9, .30), (X0 + .48, 1.75, .25), s_, .05); rbox('so2', (.22, 1.9, .55), (X0 + .16, 1.75, .55), s_, .07); [rbox('so3', (.80, .18, .50), (X0 + .47, y, .38), s_, .06) for y in (.85, 2.65)]; [rbox('so4', (.62, .74, .16), (X0 + .58, y, .46), C.mat('f_cush', (.50, .13, .09), rough=.85), .05) for y in (1.36, 2.14)]
        rbox('tb', (.50, .95, .04), (-.85, 1.75, .40), M['wood'], .008); [rbox('tl', (.04, .04, .38), (-.85 + sx * .20, 1.75 + sy * .42, .19), M['wood'], 0) for sx in (-1, 1) for sy in (-1, 1)]; rbox('rug', (1.3, 1.9, .012), (-.95, 1.75, .006), C.mat('f_rug', (.10, .15, .28), rough=.95), .004)
        rbox('cab', (.42, 1.5, .55), (X1 - .23, 1.7, .275), M['wood'], .008); rbox('tv', (.04, 1.15, .66), (X1 - .10, 1.7, 1.05), M['dark'], .008); rbox('pic', (.03, .55, .42), (X0 + .02, 1.75, 1.62), M['brass'], .006); rbox('pic2', (.034, .47, .34), (X0 + .022, 1.75, 1.62), C.mat('f_pic', (.55, .26, .10), rough=.6), 0)
        rbox('shoe', (.75, .28, .75), (1.35, YD - .16, .375), M['wood'], .008); [C.sphere('pl', .12, (1.55 + .07 * math.cos(q * 1.7), YD - .17 + .05 * math.sin(q * 2.3), .98 + .06 * q), C.mat('f_leaf', (.05, .22, .06), rough=.5), coll, scale=(1, .5, .7)) for q in range(5)]; C.cyl('pt', .09, .16, (1.55, YD - .17, .83), M['cut'], coll)
    if light > 0: C.area('rm', (0, 2.3, CZ - .05), 1.5, 70 * light, color=WARM, target=(0, 2.3, 0)); rbox('led', (1.1, .10, .03), (0, 2.3, CZ - .02), emit_mat('f_led', (1, .92, .80), 3.0 * light), .004)
    if glow > 0: C.area('fg', (0, -.9, .65), 1.4, 95 * glow, color=OR, target=(0, 1.6, 2.3))       # the fire some floors below lights the ceiling through the window
    C.area('mo', (-1.0, -.8, 2.6), 1.2, 26 * night_, color=BL, target=(.4, 2.6, .4)); env(top=(.30, .36, .52), mid=(.20, .20, .24), low=(.06, .05, .05), e=.34)


def window_wall(k=1.0, leaf=lambda f: 1.35, curt=True):
    """window with two shutters that open outwards, and the night city behind it"""
    M = fm_(); t = .12; W, Z0, Z1 = .80, .95, 2.15
    for x0, x1, z0, z1 in ((X0, -W, 0, CZ), (W, X1, 0, CZ), (-W, W, 0, Z0), (-W, W, Z1, CZ)): rbox('ww', (x1 - x0, t, z1 - z0), ((x0 + x1) / 2, -t / 2, (z0 + z1) / 2), M['wall'], 0)
    for x in (-W, W): rbox('wf', (.06, .16, Z1 - Z0), (x, -.05, (Z0 + Z1) / 2), M['white'], .005)
    for z in (Z0, Z1): rbox('wf', (2 * W + .06, .18, .05), (0, -.04, z), M['white'], .005)
    for sg in (-1, 1):
        e = new_empty('shut', coll, (sg * (W - .03), -.10, (Z0 + Z1) / 2)); h, w = Z1 - Z0 - .06, W - .04
        for sz, p in (((.05, .03, h), (0, 0, 0)), ((.05, .03, h), (-sg * w, 0, 0)), ((w, .03, .05), (-sg * w / 2, 0, h / 2)), ((w, .03, .05), (-sg * w / 2, 0, -h / 2))): rbox('sf', sz, p, M['white'], .004, e)
        g = rbox('sg', (w - .04, .006, h - .04), (-sg * w / 2, 0, 0), ghost('wgl', (.6, .8, 1), .5, a0=.08, a1=.5), 0, e); g.visible_shadow = False; ani(e, None, rot=lambda f, sg=sg: (0, 0, sg * leaf(f)))
    if curt:
        cm = C.mat('f_curt', (.68, .34, .10), rough=.9)
        for sg in (-1, 1): grid_mesh('cur', [[(sg * (W + .02 + .42 * u), .07 + .035 * math.sin(u * 26), z) for z in (.35, 1.0, 1.7, 2.32)] for u in np.linspace(0, 1, 40)], [cm], coll, sub=0)
        C.cyl('crd', .012, 2.7, (0, .07, 2.34), M['brass'], coll, rot=(0, math.pi / 2, 0))
    city(k)


def city(k=1.0, z=0.0):
    """far houses with lit windows, seen from the 10th floor"""
    rr = random.Random(21); body = [emit_mat('cb%d' % i, c, .8 * k) for i, c in enumerate(((.020, .030, .060), (.030, .036, .066), (.016, .022, .046)))]; lit = [emit_mat('cl%d' % i, c, 2.0 * k) for i, c in enumerate(((1, .66, .30), (1, .84, .56), (.62, .80, 1.0)))]
    for i in range(16):
        x = -34 + i * 4.6 + rr.uniform(-1, 1); y = -rr.uniform(34, 60); w = rr.uniform(4, 7); h = rr.uniform(8, 38) - 30; o = rbox('cbx', (w, 4, h + 40), (x, y, (h - 40) / 2 + z), body[i % 3], 0)
        for _ in range(16):
            if rr.random() < .75: rbox('cw', (.7, .05, .9), (x + rr.randrange(-2, 3) * w / 6, y + 2.03, z + h - 1.5 - 2.6 * rr.randrange(0, 12)), lit[rr.randrange(3)], 0)
    rbox('csk', (300, .1, 200), (0, -90, z), emit_mat('csky', (.035, .055, .13), 1.0 * k), 0)


# ---------------------------------------------------------------- corridor
def corridor(light=1.0, lift=lambda f: 0.0, stair=lambda f: 0.0, sign=True, near=True, x0=-6.0, x1=6.0, ceil=True, emer=0.0, flatdoor=True, far=True, stairroom=True):
    """light(f) or number; lift / stair = how far the doors are open (0..1)"""
    M = fm_(); t = .10; L = x1 - x0; cx = (x0 + x1) / 2; W_ = YW2 - YC; kf = light if callable(light) else (lambda f: light)
    rbox('cfl', (L, W_, t), (cx, (YC + YW2) / 2, -t / 2), tile_mat('ct', 'xy', lo=(.42, .38, .33), hi=(.42, .38, .33), tw=.60, th=.60, rough=.14, grout=(.18, .16, .14)), 0)
    if ceil: rbox('ccl', (L, W_, t), (cx, (YC + YW2) / 2, CZ + t / 2), M['ceil'], 0)
    for xe, se in ((x0, -1), (x1, 1)): rbox('cwe', (t, W_ + .3, CZ), (xe + se * t / 2, (YC + YW2) / 2, CZ / 2), M['cw'], 0)
    def wall(y, ops, sg):
        t = .10 if sg > 0 else .045          # the near wall shares its place with the wall of the flat
        xs = [x0] + sorted(v for o in ops for v in o[:2]) + [x1]
        for a, b in zip(xs[::2], xs[1::2]):
            rbox('cw_', (b - a, t, CZ), ((a + b) / 2, y + sg * t / 2, CZ / 2), M['cw'], 0); rbox('cdd', (b - a, .014, 1.0), ((a + b) / 2, y - sg * .007, .50), M['dado'], .003)
        for a, b, h in ops: rbox('cwt', (b - a, t, CZ - h), ((a + b) / 2, y + sg * t / 2, (CZ + h) / 2), M['cw'], 0)
    if far:
        wall(YW2, [(LX - .55, LX + .55, 2.12), (SX - .50, SX + .50, 2.10)], 1)
        for x in (LX - .58, LX + .58): rbox('lfr', (.09, .16, 2.16), (x, YW2 + .02, 1.08), M['steel'], .006)
        rbox('lfr', (1.25, .16, .10), (LX, YW2 + .02, 2.16), M['steel'], .006)
        for sg in (-1, 1): d = rbox('ldr', (.545, .03, 2.10), (0, 0, 0), M['steel2'], .003); ani(d, lambda f, sg=sg: (LX + sg * (.274 + .50 * lift(f)), YW2 + .06, 1.05))
        rbox('lcb', (1.5, .05, 2.5), (LX, YW2 + 1.6, 1.25), M['steel'], 0); rbox('lbp', (.11, .014, .20), (LX - .80, YW2 - .007, 1.18), M['steel'], .004); C.cyl('lbb', .022, .012, (LX - .80, YW2 - .018, 1.18), emit_mat('f_btn', (1.0, .45, .08), 3.0), coll, verts=32, rot=(math.pi / 2, 0, 0)); rbox('lds', (.34, .03, .12), (LX, YW2 - .012, 2.36), M['dark'], .004)
        tri_ = [rbox('lda', (.016, .006, .055), (LX + dx, YW2 - .030, 2.36), emit_mat('f_red_e', (1, .10, .03), 6.0), 0, rot=(0, a, 0)) for dx, a in ((-.018, -.7), (.018, .7))]
        r = new_empty('sdoor', coll, (SX - .48, YW2 + .03, .01)); panel_door(r, w=.96, h=2.07, m=C.mat('f_sd', (.10, .24, .20), rough=.45, coat=.2)); ani(r, None, rot=lambda f: (0, 0, 1.75 * stair(f)))
        [rbox('sfr', (.07, .16, 2.12), (x, YW2 + .03, 1.06), M['steel2'], .005) for x in (SX - .52, SX + .52)]; rbox('sfr', (1.1, .16, .07), (SX, YW2 + .03, 2.12), M['steel2'], .005)
        if stairroom: rbox('srb', (2.4, .08, 3), (SX, YW2 + 2.6, 1.5), M['conc'], 0); [rbox('srs', (.08, 2.6, 3), (SX + sx * 1.2, YW2 + 1.37, 1.5), M['conc'], 0) for sx in (-1, 1)]; rbox('srf', (2.4, 1.1, .1), (SX, YW2 + .55, -.05), M['conc'], 0); lamp('srl', (SX, YW2 + 1.0, 2.5), (.80, 1.0, .88), lambda f: 40 + 130 * stair(f), .25)
        if sign: exit_sign((SX, YW2 - .035, 2.38))
    if near:
        wall(YC, [(-DW, DW, DH), (-4.6, -3.66, DH), (3.66, 4.6, DH)] if flatdoor else [(-DW, DW, DH)], -1)
        if flatdoor:
            for x in (-4.13, 4.13): r = new_empty('nd', coll, (x - .46, YC - .03, .01)); panel_door(r); rbox('nm', (.7, .45, .015), (x, YC + .28, .008), C.mat('f_mat', (.30, .12, .06), rough=.95), .004)
    for x in ((-4.2, 0, 4.2) if L > 8 else (cx,)): rbox('cll', (.9, .16, .03), (x, (YC + YW2) / 2, CZ - .02), emit_mat('f_cll', (1, .95, .85), 3.0 * kf(1)), .004); q = lamp('clp', (x, (YC + YW2) / 2, CZ - .22), (1, .90, .74), lambda f: 34 * kf(f), .25)
    if emer: lamp('emg', (SX + .1, YW2 - .35, 2.25), (.10, 1.0, .35), lambda f: 14 * emer, .12)


def exit_sign(p, sc=1.0, e=3.2):
    """green running-man sign, a picture without any words"""
    r = new_empty('exs', coll, p); g = emit_mat('f_exg', (.015, .55, .16), e * .55); w = emit_mat('f_exw', (.85, 1.0, .88), e); rbox('x0', (.62, .05, .30), (0, .012, 0), fm_()['dark'], .006, r); rbox('x1', (.58, .02, .26), (0, -.012, 0), g, .003, r)
    def st(a, b, wd=.026): a, b = V(a), V(b); d = b - a; q = rbox('xs', (d.length + wd * .8, .008, wd), ((a.x + b.x) / 2, -.026, (a.y + b.y) / 2), w, .003, r); q.rotation_euler = (0, -math.atan2(d.y, d.x), 0)
    hd = C.cyl('xh', .019, .008, (-.055, -.026, .083), w, coll, verts=24, rot=(math.pi / 2, 0, 0)); hd.parent = r
    for a, b, wd in (((-.065, .045), (-.090, -.020), .034), ((-.065, .045), (-.115, .020), .018), ((-.115, .020), (-.140, .045), .018), ((-.062, .045), (-.025, .020), .018), ((-.025, .020), (.000, .042), .018), ((-.090, -.025), (-.050, -.055), .022), ((-.050, -.055), (-.060, -.100), .022), ((-.092, -.025), (-.125, -.070), .022), ((-.125, -.070), (-.165, -.070), .022)): st((a[0] - .02, a[1], 0), (b[0] - .02, b[1], 0), wd)
    for a, b in (((.06, -.105), (.06, .10)), ((.06, .10), (.17, .10)), ((.17, .10), (.17, -.105))): st((*a, 0), (*b, 0), .016)
    r.scale = (sc,) * 3; return r


# ---------------------------------------------------------------- the tower
FH, NF, HX = 3.0, 14, 7.6; HZ = 30.0                        # floor height, floors, half width, floor level of the 10th floor
COLX = (-6.0, -3.0, 0.0, 3.0, 6.0)
def tower(fire=((4, 2), (4, 3), (5, 2), (5, 3), (5, 1)), hisroom=True, lit=.35, seed=4, leaf=1.35):
    """front wall at y = 0 looks at -y.  The window at x = 0 on the 10th floor is a real hole with a small lit room behind it"""
    M = fm_(); P = C.mat('t_wall', (.56, .44, .30), rough=.9); P2 = C.mat('t_band', (.30, .13, .08), rough=.85); W_ = C.mat('t_fr', (.72, .70, .66), rough=.5); gl = em_mat('t_gl', (.10, .20, .42), .16, base=(.02, .04, .08), rough=.08, coat=1); gll = [emit_mat('t_l%d' % i, c, 1.3) for i, c in enumerate(((1, .62, .28), (1, .80, .50), (.72, .84, 1.0)))]; fg = emit_mat('t_fire', (1, .34, .05), 7.0); rr = random.Random(seed); w, h = 1.6, 1.2
    for k in range(NF):
        z = k * FH; rbox('tb', (2 * HX, .30, .95), (0, .15, z + .475), P, 0); rbox('tb', (2 * HX, .30, FH - 2.15), (0, .15, z + (2.15 + FH) / 2), P, 0); rbox('tbn', (2 * HX + .16, .20, .20), (0, -.06, z + FH - .06), P2, .01)
        xs = [-HX] + [v for x in COLX for v in (x - w / 2, x + w / 2)] + [HX]
        for a, b in zip(xs[::2], xs[1::2]): rbox('tp', (b - a, .30, h), ((a + b) / 2, .15, z + 1.55), P, 0)
        for j, x in enumerate(COLX):
            his = hisroom and k == 10 and j == 2; on = (k, j) in fire
            for q, p in (((.06, .16, h), (-w / 2, 1.55)), ((.06, .16, h), (w / 2, 1.55)), ((w, .16, .05), (0, .95)), ((w, .16, .05), (0, 2.15))): rbox('tf', q, (x + p[0], .02, z + p[1]), W_, 0)
            rbox('tch', (w + .5, .55, .08), (x, -.24, z + 2.28), P, .006)
            if his: continue
            rbox('tg', (w, .02, h), (x, .14, z + 1.55), fg if on else rr.choice(gll) if rr.random() < lit else gl, 0)
            if not on: rbox('tm', (.05, .06, h), (x, .08, z + 1.55), W_, 0)
            if j in (0, 4): rbox('tbl', (w + .5, .9, .10), (x, -.45, z + .55), P, .006); [C.cyl('tr', .014, .75, (x - w / 2 - .15 + i * (w + .3) / 8, -.86, z + .95), M['steel2'], coll, verts=8) for i in range(9)]; rbox('trt', (w + .4, .05, .05), (x, -.86, z + 1.33), M['steel2'], 0)
            if rr.random() < .3 and not on: rbox('ac', (.75, .32, .52), (x + (1.25 if j != 4 else -1.25), -.17, z + 1.3), W_, .02); C.cyl('acf', .19, .02, (x + (1.25 if j != 4 else -1.25) + .1, -.34, z + 1.3), M['dark'], coll, verts=24, rot=(math.pi / 2, 0, 0))
    for sx in (-1, 1): rbox('ts', (.3, 12, NF * FH), (sx * (HX - .15), 6, NF * FH / 2), P, 0)
    rbox('troof', (2 * HX, 12, .3), (0, 6, NF * FH + .1), M['conc'], 0); rbox('tpar', (2 * HX + .2, .25, 1.1), (0, .1, NF * FH + .6), P2, .01); rbox('tlm', (3.4, 3, 3.2), (2, 5, NF * FH + 1.7), P, 0); C.cyl('ttk', 1.0, 1.6, (-3.6, 3, NF * FH + 1.0), M['dark'], coll, verts=48)
    rbox('tback', (2 * HX, .2, NF * FH), (0, 3.4, NF * FH / 2), M['dark'], 0)
    if hisroom:
        z = HZ; rm = C.mat('t_room', (.42, .56, .52), rough=.9); rbox('hb', (2.6, .05, 2.8), (0, 2.6, z + 1.4), rm, 0); [rbox('hs', (.05, 2.4, 2.8), (sx * 1.3, 1.4, z + 1.4), rm, 0) for sx in (-1, 1)]; rbox('hf', (2.6, 2.4, .05), (0, 1.4, z + .02), M['wood'], 0); rbox('hc', (2.6, 2.4, .05), (0, 1.4, z + 2.75), rm, 0)
        for sg in (-1, 1): e = new_empty('hsh', coll, (sg * .77, -.02, z + 1.55)); [rbox('hq', q, p, W_, 0, e) for q, p in (((.05, .04, 1.14), (0, 0, 0)), ((.05, .04, 1.14), (-sg * .72, 0, 0)), ((.72, .04, .05), (-sg * .36, 0, .55)), ((.72, .04, .05), (-sg * .36, 0, -.55)))]; e.rotation_euler = (0, 0, sg * leaf)


def burn(cam, wins=((4, 0), (4, 3), (5, 0), (5, 3), (5, -3)), per=1.0, seed=1, k=1.0, smk=1.0, drift=.35, top=1.0):
    """flames out of the windows (floor, x) and a column of smoke that goes up past the 10th floor"""
    for i, (fl, x) in enumerate(wins):
        z = fl * FH + 1.6; fire(cam, lambda r, x=x, z=z: (x + r.uniform(-.6, .6), -.15, z + r.uniform(-.3, .4)), -24, int((24 + F) * per), v=(0, -.45, 1), sp=3.4, spread=.24, s=(.8, 2.9), life=26, per=per * 1.15, cool=.95, up=4.2, jit=.14, seed=seed + i, a=.92, k=k)
        lamp('bl%d' % i, (x, -1.6, z + 1.0), (1, .45, .12), lambda f, i=i: 900 * (1 + .22 * math.sin(f * 1.9 + i) + .16 * math.sin(f * 3.4 + 2 * i)), .6)
        if smk: smoke(cam, lambda f, x=x, z=z: V((x, -.5, z + 1.6)), -80, F, per=.30 * smk, vel=lambda f, i=i: V((drift * (1 + .2 * i), -.55, 4.2)), s0=1.6, s1=7.0 * top, life=84, alpha=.80, up=.6, spread=.35, mat=sm_mat('tsm', lit=(.50, .33, .25), dark=(.085, .075, .085), e=1.0), seed=seed + 40 + i, drag=.12, jit=.3)


def ground(n=26):
    M = fm_(); rbox('gr', (160, 160, .2), (0, -20, -.10), C.mat('g_asph', (.060, .062, .068), rough=.75), 0); rbox('gk', (18, 4, .16), (0, -1.6, .06), C.mat('g_pave', (.30, .27, .23), rough=.9), .02); rr = random.Random(8)
    for x in (-13, 13.5): rbox('bw', (.25, 30, 1.6), (x, -12, .8), C.mat('g_bw', (.46, .36, .26), rough=.9), 0)
    for i, (x, y) in enumerate(((-11, -5), (11.4, -6), (-11.5, -15), (11.8, -17))): tree((x, y, 0), 5.0, seed=i + 3)
    cols = [C.mat('g_car%d' % i, c, rough=.25, coat=.8) for i, c in enumerate(((.5, .5, .52), (.35, .03, .02), (.04, .09, .22), (.7, .68, .62)))]
    for i, (x, y) in enumerate(((-9.6, -9.0), (-9.6, -12.0), (9.8, -10.5))): car_low((x, y, 0), cols[i % 4])
    nb = [C.mat('g_nb%d' % i, c, rough=.9) for i, c in enumerate(((.20, .15, .12), (.14, .16, .17), (.22, .19, .13)))]; l_ = [emit_mat('g_l%d' % i, c, 1.6) for i, c in enumerate(((1, .62, .28), (1, .82, .52)))]
    for i, (x, y, w, h) in enumerate(((-24, 6, 12, 30), (25, 9, 13, 36), (-40, 24, 14, 44), (42, 26, 14, 26), (-22, 40, 16, 34), (22, 44, 16, 50), (0, 60, 20, 40))):
        rbox('nb', (w, 8, h), (x, y, h / 2), nb[i % 3], 0)
        for a in range(4):
            for b in range(int(h / 3)):
                if rr.random() < .42: rbox('nw', (1.4, .05, 1.2), (x + (a - 1.5) * w / 4.6, y - 4.03, b * 3 + 1.7), rr.choice(l_), 0)


def car_low(p, m, yaw=1.57):
    M = fm_(); e = new_empty('pcar', coll, p); e.rotation_euler = (0, 0, yaw); rbox('c1', (3.9, 1.65, .62), (0, 0, .62), m, .14, e); rbox('c2', (2.1, 1.5, .55), (-.15, 0, 1.15), M['dark'], .18, e); rbox('c3', (1.7, 1.42, .06), (-.15, 0, 1.44), m, .03, e)
    for x in (-1.2, 1.2):
        for y in (-.78, .78): q = C.cyl('c4', .31, .2, (x, y, .31), M['dark'], coll, verts=28, rot=(math.pi / 2, 0, 0)); q.parent = e


# ---------------------------------------------------------------- fire engine with a hydraulic platform (unbranded)
def engine(p=(0, -10, 0), yaw=0.0, beac=True):
    """length along x, cab at +x"""
    M = fm_(); e = new_empty('eng', coll, p); e.rotation_euler = (0, 0, yaw); R, W_ = M['red'], M['white']; g = em_mat('e_gl', (.10, .16, .26), .10, base=(.02, .03, .05), rough=.06, coat=1); st = C.mat('e_ref', (.95, .80, .10), rough=.3); st2 = M['steel']
    rbox('e1', (2.1, 2.4, 1.95), (3.55, 0, 1.62), R, .12, e); rbox('e1b', (.06, 2.05, .85), (4.60, 0, 2.05), g, .02, e); [rbox('e1c', (1.2, .04, .75), (3.65, sy * 1.21, 2.05), g, .02, e) for sy in (-1, 1)]; rbox('e2', (.12, 2.44, .50), (4.62, 0, .72), W_, .04, e)
    rbox('e3', (6.0, 2.4, 1.20), (-.70, 0, 1.30), R, .05, e); rbox('e4', (6.0, 2.42, .16), (-.70, 0, 1.15), st, 0, e); rbox('e4', (2.12, 2.44, .16), (3.55, 0, 1.15), st, 0, e); rbox('e5', (6.0, 2.44, .10), (-.70, 0, 1.92), st2, .02, e)
    for sy in (-1, 1): [rbox('e6', (1.05, .03, .62), (-2.9 + i * 1.18, sy * 1.21, 1.56), M['steel2'], .01, e) for i in range(5)]
    rbox('ech', (8.2, 1.0, .30), (.3, 0, .62), M['dark'], 0, e)
    for x in (3.6, -1.4, -2.75):
        for sy in (-1, 1): q = C.cyl('ew', .52, .34, (x, sy * 1.04, .52), M['dark'], coll, verts=36, rot=(math.pi / 2, 0, 0)); q.parent = e; q = C.cyl('ewh', .24, .36, (x, sy * 1.05, .52), st2, coll, verts=24, rot=(math.pi / 2, 0, 0)); q.parent = e
    [rbox('hl', (.05, .34, .18), (4.69, sy * .85, .95), emit_mat('e_hl', (1, .93, .78), 14), .02, e) for sy in (-1, 1)]
    if beac:
        for i, (sy, c) in enumerate(((-.62, (1, .05, .03)), (.62, (.05, .22, 1)))):
            m = emit_mat('e_b%d' % i, c, 3.0); rbox('ebc', (.26, .9, .16), (3.7, sy, 2.70), m, .05, e); nd_ = [n for n in m.node_tree.nodes if n.type == 'EMISSION'] or [bs(m)]; ip = nd_[0].inputs['Strength'] if nd_[0].type == 'EMISSION' else nd_[0].inputs['Emission Strength']; bk = lambda f, i=i: 1.0 if (int(f) // 5 + i) % 2 == 0 else .10
            for f in range(0, F + 2): ip.default_value = 12 * bk(f); ip.keyframe_insert('default_value', frame=f)
            q = lamp('ebl', (3.7, sy * 1.4, 3.1), c, lambda f, bk=bk: 260 * bk(f), .2); q.parent = e
    [rbox('eo', (.18, 5.0, .16), (x, 0, .48), st2, .02, e) for x in (.9, -3.5)]; [rbox('eop', (.45, .45, .05), (x, sy * 2.4, .06), M['dark'], .01, e) for x in (.9, -3.5) for sy in (-1, 1)]; q = C.cyl('ett', .75, .45, (-2.6, 0, 2.15), M['steel2'], coll, verts=48); q.parent = e; return e


def boom(a, tip, mid=None):
    """a = turntable point, tip(f) = basket floor (world); two box arms and the basket"""
    M = fm_(); W_ = C.mat('b_arm', (.80, .78, .72), rough=.35, coat=.3); R = M['red']; a = V(a); knee = mid or (lambda f: a.lerp(V(tip(f)), .56) + V((-2.2, -1.2, 1.6))); A1, A2, A3 = (rbox(n, s_, (0, 0, 0), m, .03) for n, s_, m in (('bm1', (.62, .55, 1), W_), ('bm2', (.46, .42, 1), W_), ('bm3', (.36, .34, 1), R)))
    for f in range(-1, F + 3):
        k, t = V(knee(f)), V(tip(f)) + V((0, -.55, .25)); mm = a.lerp(k, .5)
        for o, p, q in ((A1, a, k), (A2, k, k.lerp(t, .62)), (A3, k.lerp(t, .55), t)): d = q - p; o.location = (p + q) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (1, 1, d.length); [o.keyframe_insert(v, frame=f) for v in ('location', 'rotation_quaternion', 'scale')]
    [lin(o) for o in (A1, A2, A3)]; b = new_empty('bskt', coll); y_ = C.mat('b_y', (.95, .72, .05), rough=.35, coat=.3); rbox('bf', (1.9, 1.0, .07), (0, 0, 0), M['steel2'], .01, b)
    for z in (.45, .80, 1.08): [rbox('br', (1.9, .045, .045), (0, y, z), y_, .01, b) for y in (-.5, .5)]; [rbox('br', (.045, 1.0, .045), (x, 0, z), y_, .01, b) for x in (-.95, .95)]
    for x in (-.95, -.3, .3, .95): [rbox('bp', (.045, .045, 1.1), (x, y, .55), y_, .01, b) for y in (-.5, .5)]
    rbox('bpn', (1.86, .03, .36), (0, -.51, .24), R, .004, b); ani(b, lambda f: V(tip(f))); return b


# ---------------------------------------------------------------- people
for r_ in ('guest_rs', 'byst1_rs', 'cop2_rs'): b_ = r_.split('_')[0]; rb.SRC[r_] = rb.SRC[b_]; rb.BUILD[r_] = rb.BUILD[b_]; rb.GROUND[r_] = rb.GROUND[b_]
def attach(ch, obj, bone, offset=(0, 0, 0)): obj.parent = ch.arm; obj.parent_type = 'BONE'; obj.parent_bone = bone; b = ch.arm.data.bones[bone]; k = 1 / ch.arm.scale.x; obj.location = (offset[0] * k, offset[1] * k - b.length, offset[2] * k); obj.scale = (k,) * 3; obj.rotation_euler = Matrix(((0, 0, 1), (0, -1, 0), (1, 0, 0))).to_euler()


def fireman(xy, yaw, role='cop2_rs', name='fm1', **k):
    """orange suit, silver bands, red helmet with a neck guard, air bottle"""
    M = fm_(); h = man(xy, yaw, role=role, name=name, hair=False, **k); r = new_empty(name + 'hat', coll); hm = C.mat('fm_hat', (.72, .04, .02), rough=.25, coat=.6)
    for o in (C.sphere('hd', .108, (0, .004, -.018), hm, coll, scale=(1, 1.18, .92), seg=40, rings=24), rbox('hr', (.030, .23, .026), (0, .004, .072), hm, .010), C.cyl('hb', .120, .009, (0, 0, -.050), hm, coll, verts=48), rbox('hp', (.055, .010, .055), (0, -.126, .012), M['brass'], .006), rbox('hn', (.19, .015, .12), (0, .125, -.105), M['dark'], .006)): o.parent = r; (setattr(o, 'scale', (1, 1.22, 1)) if o.name.startswith('hb') else None)
    attach(h, r, 'Bip01 Head', (.190, -.018, 0)); p = new_empty(name + 'ba', coll); [setattr(o, 'parent', p) for o in (C.cyl('bc', .085, .50, (0, .20, 0), C.mat('fm_cyl', (.85, .72, .10), rough=.3, coat=.4), coll, verts=32), rbox('bk', (.28, .05, .50), (0, .125, 0), M['dark'], .01))]; attach(h, p, 'Bip01 Spine2'); k_ = h.arm.scale.x; m = C.mat('fm_tape', (.85, .86, .80), rough=.25)
    for bone, rr_, fr_ in (('L UpperArm', .060, .60), ('R UpperArm', .060, .60), ('L Forearm', .048, .62), ('R Forearm', .048, .62)):
        b = h.arm.data.bones['Bip01 ' + bone]; bpy.ops.mesh.primitive_torus_add(major_radius=rr_, minor_radius=.010, major_segments=28, minor_segments=8); t = bpy.context.object; t.data.materials.append(m); attach(h, t, 'Bip01 ' + bone, (b.length * k_ * fr_, 0, 0))
    return h


def rootz(h, fn):
    """add fn(f) to the height of the person"""
    r = h.root; z0 = r.location.z; ad = r.animation_data
    if ad and ad.action:
        for fc in list(C.fcurves(r)):
            if fc.data_path == 'location' and fc.array_index == 2: z0 = fc.evaluate(1); [fc.keyframe_points.remove(kp) for kp in list(fc.keyframe_points)[::-1]]
    for f in range(-1, F + 3): r.location.z = z0 + fn(f); r.keyframe_insert('location', index=2, frame=f)


def kneel(h, u=lambda f: 1.0, spine=(26, 0, 0), step=2, wide=6, hip=0):
    """u(f): 0 standing .. 1 kneeling on both knees (thighs upright, lower legs on the floor)"""
    s.frame_set(1); bpy.context.view_layer.update(); W_ = h.arm.matrix_world; hz = lambda b: (W_ @ h.arm.pose.bones['Bip01 L ' + b].head).z; L1, L2 = hz('Thigh') - hz('Calf'), hz('Calf') - .070; print('KNEE', round(L1, 3), round(L2, 3))
    def ang(k): t = 52 * math.sin(math.pi * min(1, k)) * .9; return t, 88 * k + t          # in the end pose the rest pose adds ~20 deg: put right in KN below
    def dz(f): t, c = (math.radians(q) for q in ang(u(f))); return -(L1 * (1 - math.cos(t)) + L2 * (1 - math.cos(c - t)) + KN[3] * u(f))
    rootz(h, dz)
    for f in range(-1, F + 3, step):
        t, c = ang(u(f)); [rb.pose_add(h, f, {'%s Thigh' % q: (0, 0, TS * t + (KN[0] + hip) * u(f)), '%s Calf' % q: (0, 0, CS * c + KN[1] * u(f)), '%s Foot' % q: (0, 0, KN[2] * u(f))}, ramp=step) for q, sg in (('L', 1), ('R', -1))]
        if hip: rb.pose_add(h, f, {'Pelvis': (hip * u(f), 0, 0)}, ramp=step)
        rb.pose_add(h, f, {'Spine': tuple(v * .45 * u(f) for v in spine), 'Spine1': tuple(v * .55 * u(f) for v in spine)}, ramp=step)
TS, CS = 1.0, -1.0; KN = [20, 4, -36, .032]          # thigh, calf, foot (degrees), extra drop (m)


# ---------------------------------------------------------------- cloth that waves: root point moves with fn(f)
def flag(root, d=lambda f: V((0, -1, 0)), w=.62, h=.46, m=None, amp=.09, nm='flag', nu=18, nv=12):
    """a cloth held at one corner; d(f) = where it streams to"""
    m = m or fm_()['cloth']; g0 = [[(0, 0, 0) for _ in range(nv)] for _ in range(nu)]
    def sh(f):
        q = V(d(f)).normalized(); up = V((0, 0, 1)); sd = q.cross(up).normalized() if abs(q.z) < .97 else V((1, 0, 0)); dn = V((0, 0, -1)); r = V(root(f)); out = []
        for i in range(nu):
            u = i / (nu - 1)
            for j in range(nv): v = j / (nv - 1); a = amp * u ** .8; p = r + q * (w * u * (1 - .12 * v)) + dn * (h * v * (.35 + .65 * u) + .10 * u * u) + sd * (a * math.sin(u * 7 - f * .62 + v * 1.2) + .4 * a * math.sin(u * 13 - f * 1.0 + 2 * v)); out.append(tuple(p))
        return out
    P = sh(0); G = [[P[i * nv + j] for j in range(nv)] for i in range(nu)]; o = grid_mesh(nm, G, [m], coll, sub=0); shape_keys(o, {f: sh(f) for f in range(0, F + 2)}); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o


def roll_cloth(p, L=.95, r=.045, m=None, name='roll', seed=2, sq=.7):
    """a wet towel, rolled and pushed along the bottom of the door (along x)"""
    rr = random.Random(seed); n, k = 46, 22; G = []
    for i in range(n):
        u = i / (n - 1); x = (u - .5) * L; R = r * (.82 + .30 * mnoise.noise(V((u * 9, seed, 0))) + .12 * math.sin(u * 40)) * (1 - .55 * abs(2 * u - 1) ** 6); G.append([(x, .012 * math.sin(u * 11) + R * math.cos(a) * (1.1 + .12 * math.sin(3 * a + u * 14)), R * sq * (1 + math.sin(a)) + .004 * math.sin(5 * a + u * 22)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)])
    o = grid_mesh(name, G, [m or fm_()['wet']], coll, closed_u=False, sub=1) if False else grid_mesh(name, [g + [g[0]] for g in G], [m or fm_()['wet']], coll, sub=1); o.location = p; return o


def cloth_held(arm, bone, th, L=.66, W=.46, off=(0, 0, 0), lag=1.5, nu=26, nv=34, nm='cloth_held', out=.10):
    """bright cloth gathered in the fist (it always follows the hand bone): pleats run down from the hand; th(f) = angle from straight down (radians, + = towards +x), the lower part lags behind"""
    m = C.mat('f_clothw', (.93, .93, .90), rough=.75); o_ = V(off)
    def sh(f):
        P = []; c = V((0, 0, 0)); du = 1 / (nu - 1); row = []
        for i in range(nu):                                              # the tail above the fist, then the cloth below it
            u = i * du; a = th(f - lag * 3.2 * u); t_ = V((math.sin(a), -out * u, -math.cos(a))); n_ = V((math.cos(a), 0, math.sin(a)))
            if i: c = c + t_.normalized() * (L * du)
            w = .030 + W * (1 - math.exp(-3.2 * u)) * .98; pl = .012 + .040 * min(1, u * 1.6)
            for j in range(nv):
                v = j / (nv - 1) - .5; fold = math.sin(v * 21 + 1.3 * math.sin(u * 3 + f * .16)) * pl + .035 * u * math.sin(v * 6 - f * .55 + u * 6); row.append(tuple(o_ + c + n_ * (w * v) + V((0, fold, .02 * u * math.sin(v * 9 + f * .4)))))
        return row
    P = sh(0); G = [[P[i * nv + j] for j in range(nv)] for i in range(nu)]; o = grid_mesh(nm, G, [m], coll, sub=0); shape_keys(o, {f: sh(f) for f in range(0, F + 2)}); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    c = o.constraints.new('COPY_LOCATION'); c.target = arm; c.subtarget = bone; return o


# ---------------------------------------------------------------- speed: smoke and fire cards (soft round blobs on square sheets) cost most of the time.  Same picture, less work:
# trimmed to the round blob (the corners are empty), seen only by the camera, no blur of their own (they are soft anyway)
_go0 = go
def go(cam):
    import os
    fast = os.environ.get('FASTSMOKE', '1'); n = 0; RT = .47; K = 14
    if fast != '0':
        for o in bpy.data.objects:
            if o.type != 'MESH' or not any(c.type == 'COPY_ROTATION' and c.target == cam for c in o.constraints) or len(o.data.vertices) != 4 or o.data.users > 1: continue
            uv = o.data.uv_layers[0].data; vs = [o.data.vertices[l.vertex_index].co.copy() for l in o.data.loops]; uvs = [tuple(d.uv) for d in uv]; ma = o.data.materials[0]
            if sorted(uvs) != [(0, 0), (0, 1), (1, 0), (1, 1)]: continue
            c0 = {u: v for u, v in zip(uvs, vs)}; ex_, ey_ = c0[(1, 0)] - c0[(0, 0)], c0[(0, 1)] - c0[(0, 0)]; R = RT / math.cos(math.pi / K); q = [(.5 + R * math.cos(2 * math.pi * (i + .5) / K), .5 + R * math.sin(2 * math.pi * (i + .5) / K)) for i in range(K)]
            me = bpy.data.meshes.new('card'); me.from_pydata([c0[(0, 0)] + ex_ * a + ey_ * b for a, b in q], [], [tuple(range(K))]); me.uv_layers.new(); [setattr(me.uv_layers[0].data[i], 'uv', q[i]) for i in range(K)]; me.materials.append(ma); o.data = me
            if 'c' in fast or fast == '1': o.visible_diffuse = False; o.visible_transmission = False; o.visible_volume_scatter = False
            if 'm' in fast or fast == '1': o.cycles.use_motion_blur = False
            n += 1
    print('SMOKE CARDS', fast, n)
    return _go0(cam)
