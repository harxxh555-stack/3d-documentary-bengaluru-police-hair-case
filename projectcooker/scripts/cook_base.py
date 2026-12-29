"""PRESSURE COOKER reel: kitchen, gas stove, cooker (outside, cut open), vent + whistle cut open 10 x, the cook.
Metres.  The cook stands near y = 0 and faces -y; counter y -.28 .. -.88, stove wall at y = -.90, door in the back wall y = 2.1."""
import sys, os
S_ = '/home/user/projectcooker/scripts'; R_ = '/home/user/projectcooker'
for p in ('/home/user/projectsim/scripts', S_): sys.path.insert(0, p)
import cook_edl; sys.modules['sim_edl'] = cook_edl
if '--' not in sys.argv: sys.argv.append('--')
if not any(a.startswith('out=') for a in sys.argv): sys.argv.append('out=/home/user/projectcooker/renders/frames')
from sim_base import *
from cook_edl import AT, WT, ST, EN
import rb
R_ = '/home/user/projectcooker'; S_ = R_ + '/scripts'; rb.SRC['maa'] = rb.SRC['lady']; rb.BUILD['maa'] = rb.BUILD['lady']; rb.GROUND['maa'] = rb.GROUND['lady']; rb.SEX['maa'] = 'f'
at = lambda t: (t - ST.get(SHOT, 0)) * FPS + 1; V = Vector; YW = -.90; CT = .88; SZ = CT + .078                       # stove wall, counter top, top of the pan supports
CX, CY = 0.0, -.56; C0 = V((CX, CY, SZ)); CEIL = 2.62; TOPZ = .188                                      # cooker place, its lid's top above the base
DAL = (.86, .50, .055); HOTR = (1.0, .10, .015)
ex = lambda f, f0, d: math.exp(-(f - f0) / d) if f >= f0 else 0.0
s.cycles.transparent_max_bounces = 40


# ---------------------------------------------------------------- materials
KM = {}
def km():
    if KM: return KM
    KM.update(alu=C.mat('k_alu', (.66, .67, .69), rough=.23, metal=1.0), alu2=C.mat('k_alu2', (.50, .51, .53), rough=.36, metal=1.0), steel=C.mat('k_steel', (.60, .61, .63), rough=.17, metal=1.0), dark=C.mat('k_dark', (.018, .018, .020), rough=.30, coat=.6), bake=C.mat('k_bake', (.014, .013, .013), rough=.26, coat=.8), brass=C.mat('k_brass', (.80, .50, .16), rough=.24, metal=1.0), rub=C.mat('k_rub', (.030, .028, .028), rough=.65), cut=C.mat('k_cut', (.95, .34, .16), rough=.45), iron=C.mat('k_iron', (.055, .058, .065), rough=.42, metal=.75),
              gran=C.mat('k_gran', (.030, .032, .036), rough=.12, coat=.6), door=C.mat('k_door', (.60, .32, .13), rough=.38, coat=.3), wall=C.mat('k_wall', (.13, .36, .40), rough=.8), white=C.mat('k_white', (.80, .79, .75), rough=.35, coat=.3), dal=C.mat('k_dal', DAL, rough=.32, coat=.6), glass=C.mat('k_glass', (.02, .02, .024), rough=.05, coat=1.0), red=C.mat('k_red', (.62, .035, .025), rough=.25, coat=.7))
    return KM


# ---------------------------------------------------------------- gas stove
def flame(c, n=26, r=.043, h=.030, k=1.0, light=1.0, col=(.10, .32, 1.0)):
    """ring of small blue flames under the pot"""
    m = ghost('fl_b', col, 4.5, a0=.05, a1=.75, blend=.55); m2 = ghost('fl_c', (.55, .85, 1.0), 6.0, a0=.10, a1=.7, blend=.6); rr = random.Random(2); b = lz('flm0', [(.0001, 0), (.30, .06), (.42, .22), (.34, .50), (.15, .82), (.0001, 1.0)], m, n=12); b2 = lz('flm1', [(.0001, 0), (.20, .05), (.26, .18), (.16, .38), (.0001, .52)], m2, n=10); b.location = b2.location = (0, 0, -90)
    for i in range(n):
        a = 2 * math.pi * i / n; q = rr.uniform(0, 9)
        for bb in (b, b2):
            o = bpy.data.objects.new('flm', bb.data); coll.objects.link(o); o.location = V(c) + V((r * math.cos(a), r * math.sin(a), 0)); o.rotation_euler = (0, math.radians(38), a); o.visible_shadow = False
            for f in range(0, F + 2): w = h * k * (1 + .16 * math.sin(f * 1.9 + q) + .10 * math.sin(f * 3.1 + q * 2)); o.scale = (h * .42, h * .42, w); o.keyframe_insert('scale', frame=f)
    if light: lamp('fll', V(c) + V((0, 0, .012)), (.25, .5, 1.0), lambda f: .8 * light * (1 + .12 * math.sin(f * 1.7)), .03)


def stove(lit=(True, False), x0=.17):
    """two-burner glass-top stove; left burner under the cooker at (CX, CY)"""
    M = km(); r = new_empty('stv', coll, (CX + x0, CY, CT)); box('sb', (.68, .36, .045), (0, 0, .028), M['steel'], r, bevel=.008); box('sg', (.66, .34, .006), (0, 0, .053), M['glass'], r, bevel=.002)
    for x in (-.22, .22): [cyl('ft', .014, .012, (x, y, .004), M['rub'], r) for y in (-.13, .13)]
    for i, x in enumerate((-x0, x0)):
        lz('bn1', [(.0001, .056), (.058, .056), (.060, .059), (.052, .062), (.0001, .062)], M['steel'], loc=(x, 0, 0), parent=r); lz('bn2', [(.0001, .060), (.036, .060), (.040, .064), (.040, .070), (.034, .073), (.0001, .073)], M['brass'], loc=(x, 0, 0), parent=r)
        for a in range(4): q = a * math.pi / 2 + math.pi / 4; o = box('ps', (.075, .006, .010), (x + .072 * math.cos(q), .072 * math.sin(q), .072), M['iron'], r, bevel=.002, rot=(0, 0, q)); o = box('ps2', (.006, .006, .020), (x + .107 * math.cos(q), .107 * math.sin(q), .063), M['iron'], r, bevel=.001, rot=(0, 0, q))
        cyl('kn', .017, .020, (x, .190, .028), M['bake'], r, rot=(math.pi / 2, 0, 0)); box('kn2', (.005, .006, .030), (x, .203, .028), M['steel'], r, bevel=.001, rot=(0, .5 if lit[i] else 0, 0))
    if lit[0]: flame((CX, CY, CT + .066))
    return r


# ---------------------------------------------------------------- the cooker, outside.  origin = centre of its base
BODY = [(.0001, 0), (.098, 0), (.107, .004), (.112, .014), (.112, .136), (.1135, .142), (.118, .145), (.118, .150), (.114, .152), (.109, .151), (.1088, .140), (.1088, .018), (.104, .008), (.096, .0045), (.0001, .004)]
LIDP = [(.0125, .1905), (.040, .1885), (.075, .1825), (.100, .1745), (.113, .1675), (.1215, .161), (.1245, .154), (.1245, .136), (.1215, .136), (.1212, .152), (.1185, .157), (.110, .1625), (.098, .1700), (.074, .1785), (.040, .1845), (.0125, .1865)]
VAL = V((.030, -.052, .1815))                 # safety valve on the lid (towards the stove wall / cameras there)
HA = math.radians(158)                        # direction of the long handles
def loft(name, S, m, par=None, n=20):
    """S = [(x, half width y, half height z, centre z)]: a rounded bar"""
    Vv = [[(x, w * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), z + h * math.copysign(abs(math.sin(a)) ** .6, math.sin(a))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)] for x, w, h, z in S]; Vv = [[(S[0][0], 0, S[0][3])] * n] + Vv + [[(S[-1][0], 0, S[-1][3])] * n]; o = grid_mesh(name, Vv, [m], coll, closed_u=True, sub=1); o.parent = par; return o


def handle(par, z, L=.175, w=.0135, ang=HA, r0=.120, h=.0095, short=False):
    M = km(); e = new_empty('hd', coll); e.parent = par; e.rotation_euler = (0, 0, ang); L = .055 if short else L
    box('hb', (.030, .016, .010), (r0 + .008, 0, z), M['alu2'], e, bevel=.002); S = [(r0 + .010, w * .75, h * .8, z), (r0 + .020, w, h, z), (r0 + L * .45, w * .82, h * .95, z + .001), (r0 + L * .8, w * 1.06, h, z + .001), (r0 + L * .97, w * .9, h * .8, z), (r0 + L, w * .55, h * .5, z)]; loft('hl', S, M['bake'], e)
    if not short: cyl('hs', .0036, .002, (r0 + .045, 0, z + h * .98), M['steel'], e); cyl('hh', .0050, .0012, (r0 + L * .88, 0, z + h * .98), M['steel'], e)
    return e


def vent(par, lift=None, weight=True, hole=True):
    """nut + little tube in the middle of the lid and the whistle weight on it"""
    M = km(); lz('vn', [(.0125, .186), (.0125, .1935), (.0112, .195), (.0062, .195)], M['steel'], n=6, smooth=False, parent=par); lz('vt', [(.0062, .194), (.0062, .2045), (.0056, .2055), (.0030, .2055), (.0026, .205), (.0026, .185)], M['brass'], parent=par, n=48); lz('vd', [(.0001, .1905), (.0026, .1905)], M['dark'], parent=par, n=24) if hole else None
    if not weight: return None
    w = new_empty('wt', coll); w.parent = par
    lz('w1', [(.0064, .1965), (.0118, .1965), (.0126, .1975), (.0126, .2120), (.0105, .2140), (.0105, .2165), (.0126, .2185), (.0126, .2240), (.0110, .2255), (.0001, .2255)], M['steel'], parent=w, n=64); lz('w2', [(.0108, .2250), (.0118, .2275), (.0112, .2370), (.0088, .2405), (.0001, .2412)], M['bake'], parent=w, n=48); lz('w3', [(.0128, .2020), (.0131, .2026), (.0131, .2064), (.0128, .2070)], M['alu2'], parent=w, n=64)
    if lift: ani(w, lambda f: (0, 0, lift(f)), rot=lambda f: (0, 0, f * .11 if lift(f) > .0008 else 0))
    return w


def svalve(par, p=VAL, core=True, crust=False, glow=None):
    M = km(); e = new_empty('sv', coll, p); e.parent = par; e.rotation_euler = (math.radians(7), math.radians(4), 0); br = M['brass'] if not crust else C.mat('k_vcor', (.22, .24, .16), rough=.85, metal=.3); lz('s1', [(.0001, 0), (.0105, 0), (.0105, .0050), (.0096, .0060), (.0001, .0060)], br, n=6, smooth=False, parent=e); lz('s2', [(.0072, .0055), (.0072, .0088), (.0064, .0098), (.0044, .0098), (.0040, .0092), (.0040, .004)], br, parent=e, n=48); cm = C.mat('k_core', (.50, .51, .54) if not crust else (.10, .085, .06), rough=.35 if not crust else .9, metal=.8 if not crust else 0); c = None
    lz('s4', [(.0001, .0062), (.0041, .0062)], M['dark'], parent=e, n=24)
    if core: c = lz('s3', [(.0001, .0112), (.0020, .0110), (.0036, .0100), (.0041, .0085), (.0041, .0062)], cm, parent=e, n=40)
    if glow: p_ = bs(cm); p_.inputs['Emission Color'].default_value = (*HOTR, 1); keyed(p_, 'Emission Strength', glow)
    if crust:
        rr = random.Random(4); km_ = [C.mat('k_cr%d' % i, q, rough=.95) for i, q in enumerate(((.34, .28, .18), (.16, .20, .15), (.40, .20, .07)))]
        for i in range(46): a = rr.uniform(0, 6.28); q = rr.uniform(.003, .0125); o = C.sphere('cr', rr.uniform(.0007, .0020), (q * math.cos(a), q * math.sin(a), .0100 if q < .0065 else .0058 if q < .0100 else .0006), rr.choice(km_), coll, scale=(1, rr.uniform(.6, 1.3), .55)); o.parent = e
    e['core'] = c.name if c else ''; return e


def cooker(loc=C0, lift=None, shake=None, weight=True, crust=False, vglow=None, bulge=None, lidm=None, valve=True, body=True, lid=True, handles=True):
    """returns root; root['lid'] = name of the lid empty (lid, long handle, whistle, valve)"""
    M = km(); r = new_empty('ck', coll, loc); L = new_empty('lid', coll); L.parent = r; r['lid'] = L.name
    if body:
        lz('cb', BODY, M['alu'], parent=r, n=128); handle(r, .132) if handles else None; handle(r, .122, ang=HA + math.pi, short=True, w=.020)
        for i in range(6): a = i * math.pi / 3 + .3; box('lg', (.006, .034, .007), (.1195 * math.cos(a), .1195 * math.sin(a), .1335), M['alu2'], r, bevel=.002, rot=(0, 0, a))
        lz('bt', [(.1123, .012), (.1126, .013), (.1126, .017), (.1123, .018)], M['alu2'], parent=r, n=96)
    if lid:
        lz('cl', LIDP, lidm or M['alu'], parent=L, n=128, cap=None); lz('cl2', [(.0125, .1865), (.0125, .1905)], M['alu'], parent=L); handle(L, .1555, r0=.121) if handles else None; r['wt'] = (vent(L, lift, weight) or L).name
        for i in range(6): a = i * math.pi / 3 + .3; box('lg2', (.005, .030, .006), (.1250 * math.cos(a), .1250 * math.sin(a), .1385), M['alu2'], L, bevel=.0018, rot=(0, 0, a))
        if valve: r['sv'] = svalve(L, crust=crust, glow=vglow).name
        if bulge: ani(L, lambda f: (0, 0, -.150 * bulge(f)), sc=lambda f: (1, 1, 1 + bulge(f)))
    if shake:
        rr = [hu.noise(41 + i, .8) for i in range(5)]
        for f in range(-1, F + 3): k = shake(f); r.location = V(loc) + V((rr[0](f * 3.1), rr[1](f * 3.3), abs(rr[2](f * 3.7)))) * k; r.rotation_euler = (rr[3](f * 2.9) * k * 7, rr[4](f * 3.4) * k * 7, 0); r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
        lin(r)
    return r


# ---------------------------------------------------------------- kitchen
def dabba(x, y, z, r, h, m, k): lz('db%d' % k, [(.0001, 0), (r, 0), (r, h * .80), (r * 1.05, h * .80), (r * 1.05, h * .95), (r * .9, h), (.0001, h)], m, loc=(x, y, z)); C.sphere('dk', r * .16, (x, y, z + h), m, coll)
def glassj(x, y, z, c, k, r=.034, h=.11): lz('js%d' % k, [(.0001, .004), (r * .92, .004), (r * .92, h * .72), (.0001, h * .74)], C.mat('jsp%d' % k, c, rough=.8), loc=(x, y, z)); g = ghost('jg', (.75, .9, 1.0), .5, a0=.03, a1=.55); o = lz('jg%d' % k, [(r, 0), (r, h * .86), (r * .85, h * .9)], g, loc=(x, y, z)); o.visible_shadow = False; lz('jl%d' % k, [(.0001, h * .88), (r * .95, h * .88), (r * .95, h * 1.04), (.0001, h * 1.05)], km()['red'], loc=(x, y, z))


def kitchen(front=False, door=True, light=1.0, props=True, stv=True, lit=True, ceil=True, shelf=True):
    """front = also build the stove wall (cameras in the room); without it the camera may stand behind the stove"""
    M = km(); X0, X1, Y1 = -1.95, 1.75, 2.10; t = .10; GR, CR = (.015, .17, .155), (.62, .56, .42)
    C.box('fl', (X1 - X0, Y1 - YW, t), ((X0 + X1) / 2, (Y1 + YW) / 2, -t / 2), tile_mat('t_f', 'xy', lo=(.30, .22, .15), hi=(.30, .22, .15), tw=.40, th=.40, rough=.20, grout=(.12, .09, .07)), coll)
    if ceil: C.box('cl', (X1 - X0, Y1 - YW, t), ((X0 + X1) / 2, (Y1 + YW) / 2, CEIL + t / 2), C.mat('k_ceil', (.78, .76, .70), rough=.9), coll)
    if not front: C.box('wfl', (X1 - X0, .02, CT - .02), ((X0 + X1) / 2, YW + .008, CT / 2 - .01), tile_mat('t_x', 'x', lo=GR, hi=CR, split=1.58, tw=.15, th=.15, grout=(.30, .36, .33)), coll)
    if front: C.box('wf', (X1 - X0, t, CEIL), ((X0 + X1) / 2, YW - t / 2, CEIL / 2), tile_mat('t_x', 'x', lo=GR, hi=CR, split=1.58, tw=.15, th=.15, grout=(.30, .36, .33)), coll)
    C.box('wl', (t, Y1 - YW, CEIL), (X0 - t / 2, (Y1 + YW) / 2, CEIL / 2), M['wall'], coll); C.box('wr', (t, Y1 - YW, CEIL), (X1 + t / 2, (Y1 + YW) / 2, CEIL / 2), M['wall'], coll)
    dx0, dx1, dh = .42, 1.22, 2.02                                                                       # doorway in the back wall
    for x0, x1, z0, z1 in ((X0, dx0, 0, CEIL), (dx1, X1, 0, CEIL), (dx0, dx1, dh, CEIL)): C.box('wb', (x1 - x0, t, z1 - z0), ((x0 + x1) / 2, Y1 + t / 2, (z0 + z1) / 2), M['wall'], coll)
    for x in (dx0, dx1): C.box('dfr', (.07, .16, dh + .04), (x, Y1 + .02, dh / 2), M['door'], coll, bevel=.008)
    C.box('dft', (dx1 - dx0 + .078, .168, .078), ((dx0 + dx1) / 2, Y1 + .02, dh), M['door'], coll, bevel=.008); C.box('hal', (3.4, .05, 2.7), (.8, Y1 + 1.8, 1.3), C.mat('k_hall', (.70, .36, .16), rough=.8), coll); C.box('hfl', (3.4, 1.9, .05), (.8, Y1 + .95, -.03), C.mat('k_hfl', (.30, .20, .13), rough=.35), coll); C.area('hla', (.8, Y1 + 1.0, 2.4), .7, 30 * light, color=(1, .76, .48), target=(.8, Y1 + 1.4, .6))
    # counter with cupboards, black granite top
    C.box('ct', (X1 - X0, .62, .04), ((X0 + X1) / 2, -.585, CT - .02), M['gran'], coll, bevel=.006); n = 6; w = (X1 - X0) / n
    for i in range(n): C.box('cd', (w - .012, .018, .76), (X0 + w * (i + .5), -.300, .44), M['door'], coll, bevel=.006); C.box('ch', (.014, .018, .12), (X0 + w * (i + .5) + (.22 if i % 2 else -.22), -.285, .70), M['steel'], coll, bevel=.004)
    if stv: stove(lit=(lit, False))
    if props:
        kd = lz('kad', [(.0001, 0), (.055, .002), (.095, .030), (.115, .062), (.120, .062), (.098, .026), (.056, -.003), (.0001, -.004)], M['iron'], loc=(CX + .34, CY, SZ + .004)); [tube('kh', [(CX + .34 + sg * .112, CY - .025, SZ + .058), (CX + .34 + sg * .150, CY - .018, SZ + .070), (CX + .34 + sg * .150, CY + .018, SZ + .070), (CX + .34 + sg * .112, CY + .025, SZ + .058)], .005, M['iron'], coll) for sg in (-1, 1)]
        C.box('brd', (.34, .22, .018), (-.55, -.50, CT + .010), C.mat('k_brd', (.62, .40, .20), rough=.5), coll, bevel=.005); tm = C.mat('k_tom', (.72, .045, .015), rough=.18, coat=.7); on = C.mat('k_on', (.52, .13, .16), rough=.35, coat=.4); st_ = C.mat('k_stem', (.06, .22, .04), rough=.6)
        for x, y in ((-.62, -.48), (-.55, -.53), (-.51, -.46)): C.sphere('to', .031, (x, y, CT + .048), tm, coll, scale=(1, 1, .86)); C.sphere('ts', .008, (x, y, CT + .074), st_, coll, scale=(1.4, 1.4, .4))
        for x, y in ((-.42, -.70), (-.35, -.73), (-.40, -.77)): lz('oni', [(.0001, 0), (.018, .003), (.031, .020), (.031, .034), (.016, .054), (.005, .062), (.003, .072), (.0001, .073)], on, loc=(x, y, CT))
        for i, (x, c) in enumerate(((.72, (.75, .20, .03)), (.81, (.80, .52, .05)), (.90, (.30, .12, .05)), (.99, (.62, .05, .02)))): glassj(x, -.79, CT, c, i)
        dabba(1.20, -.72, CT, .085, .20, M['steel'], 1); dabba(1.40, -.74, CT, .070, .16, M['steel'], 2); lz('oil', [(.0001, 0), (.036, 0), (.037, .15), (.016, .20), (.014, .24), (.0001, .24)], C.mat('k_oil', (.85, .52, .06), rough=.08, coat=1), loc=(.62, -.80, CT)); lz('lt', [(.0001, 0), (.040, .002), (.052, .040), (.046, .075), (.036, .090), (.046, .102), (.0001, .098)], M['brass'], loc=(-.80, -.72, CT)); lz('gls', [(.030, 0), (.036, .095), (.034, .095), (.028, .004), (.0001, .004)], M['steel'], loc=(-.93, -.62, CT))
    if front and shelf:
        C.box('sh', (1.9, .20, .024), (-.25, YW + .10, 1.68), M['door'], coll, bevel=.004); C.cyl('rl', .006, 1.5, (-.35, YW + .045, 1.50), M['steel'], coll, rot=(0, math.pi / 2, 0)); 
        for i in range(6): dabba(-1.05 + i * .20, YW + .10, 1.692, .062 - .006 * (i % 3), .15 + .03 * ((i + 1) % 3), M['steel'], 10 + i)
        for i in range(4): x = .22 + i * .11; q = lz('pl%d' % i, [(.0001, 0), (.085, .002), (.098, .012), (.100, .012), (.086, -.001), (.0001, -.003)], M['steel'], loc=(x, YW + .07, 1.792)); q.rotation_euler = (math.radians(80), 0, math.radians(35))
        for i in range(6): x = -.95 + i * .17; C.cyl('ld', .0045, .20, (x, YW + .05, 1.39), M['steel'], coll); C.sphere('lb', .032, (x, YW + .058, 1.275), M['steel'], coll, scale=(1, .5, 1))
    # behind the cook: fridge, high shelf, window in the left wall
    C.box('fr', (.62, .60, 1.62), (-1.05, Y1 - .32, .83), M['red'], coll, bevel=.03); C.box('fr1', (.60, .02, .004), (-1.05, Y1 - .625, 1.18), M['dark'], coll); [C.box('frh', (.020, .030, l), (-.80, Y1 - .645, z), M['steel'], coll, bevel=.006) for l, z in ((.22, 1.36), (.34, .92))]; C.box('sh2', (.80, .24, .026), (-.22, Y1 - .12, 1.52), M['door'], coll, bevel=.004)
    for i in range(5): dabba(-.54 + i * .16, Y1 - .12, 1.533, .060, .14 + .04 * (i % 2), M['steel'] if i % 2 == 0 else M['brass'], 30 + i)
    C.box('cal', (.24, .006, .34), (.12, Y1 - .004, 1.62), C.mat('k_cal', (.75, .72, .62), rough=.7), coll); C.box('cal2', (.24, .008, .12), (.12, Y1 - .006, 1.73), C.mat('k_cal2', (.70, .16, .06), rough=.6), coll)
    for z in (1.12, 1.98): C.box('wn', (.06, .95, .05), (X0 + .02, .35, z), M['white'], coll, bevel=.006)
    for y in (-.10, .35, .80): C.box('wn', (.06, .045, .88), (X0 + .02, y, 1.55), M['white'], coll, bevel=.006)
    C.box('wng', (.012, .92, .84), (X0 + .012, .35, 1.55), emit_mat('k_sky', (.75, .88, 1.0), 2.0 * light), coll); C.area('win', (X0 + .10, .35, 1.6), .8, 38 * light, color=(.80, .90, 1.0), target=(.2, -.2, .9)); C.area('cei', (-.1, .35, CEIL - .04), 1.2, 44 * light, color=(1, .88, .70), target=(-.1, .2, 0)); env(top=(1.0, .93, .82), mid=(.30, .24, .18), low=(.05, .045, .04), e=.36 * light)


def cook_light(c=C0, k=1.0, key=(1, .92, .80)):
    """light on the cooker for cameras behind the stove (looking +y)"""
    c = V(c) + V((0, 0, .10)); C.area('k1', c + V((-.75, -.75, .85)), .55, 13 * k, color=key, target=c); q = C.area('k2', c + V((.80, .10, .60)), .35, 9 * k, color=(.55, .80, 1.0), target=c); q = C.area('k3', c + V((.5, -.9, .1)), .5, 3.5 * k, color=(1, .85, .7), target=c)


# ---------------------------------------------------------------- the cook
def maa(xy=(0, 0), yaw=0, clip='f_idle_neutral_01', offset=0, bend=(0, 0, 0), spine=(0, 0, 0), look_=0.0, face=None, name='maa', bindi=True):
    h = man(xy, yaw, clip=clip, name=name, role='maa', offset=offset, hair=False); rb.pose_add(h, 1, {'Head': bend, 'Spine2': spine}, ramp=1); hu.look(h, 1, 0, look_, 1)
    if face: h.face(1, *face)
    hm = bpy.data.materials.get('maa_head')
    for m_ in bpy.data.materials:
        if m_.name.startswith('maa_') and 'opac' in m_.name.lower():
            for n_ in m_.node_tree.nodes:
                if n_.type == 'BSDF_PRINCIPLED':
                    for nm_ in ('Specular IOR Level', 'Coat Weight', 'Sheen Weight'): [m_.node_tree.links.remove(l) for l in list(n_.inputs[nm_].links)]; n_.inputs[nm_].default_value = .05 if nm_.startswith('Spec') else 0
                    [m_.node_tree.links.remove(l) for l in list(n_.inputs['Roughness'].links)]; n_.inputs['Roughness'].default_value = .6
    if hm and not hm.get('dull'):          # hair must not shine like skin
        hm['dull'] = 1; nd, ln = hm.node_tree.nodes, hm.node_tree.links; p = bs(hm); im = nd.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(R_ + '/assets/hair.png'); im.image.colorspace_settings.name = 'Non-Color'; iv = nd.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; ln.new(im.outputs[0], iv.inputs[1])
        for nm_ in ('Specular IOR Level', 'Coat Weight', 'Subsurface Weight', 'Sheen Weight'):
            if p.inputs[nm_].is_linked: continue
            mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = p.inputs[nm_].default_value; ln.new(iv.outputs[0], mu.inputs[0]); ln.new(mu.outputs[0], p.inputs[nm_])
    return h
BIND = []


def emk(name, col, e):
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); o = nd.new('ShaderNodeOutputMaterial'); em = nd.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = e; ln.new(em.outputs[0], o.inputs[0]); return m


# ---------------------------------------------------------------- the cooker cut open: far half stays, y < 0 is taken away
def shape_keys(o, frames):
    """frames = {f: [xyz ...]}: one shape key per frame"""
    o.shape_key_add(name='Basis')
    for f in sorted(frames):
        k = o.shape_key_add(name='f%d' % f); k.data.foreach_set('co', np.asarray(frames[f], np.float32).ravel()); k.value = 0
        for g, v in ((f - 1, 0), (f, 1), (f + 1, 0)): k.value = v; k.keyframe_insert('value', frame=g)
    lin(o.data.shape_keys)


def wmat(name='x_wat', col=(.03, .30, .62), e=.30, col2=(.10, .62, .85)):
    m = C.mat(name, col, rough=.07, coat=1); p = bs(m); nd, ln = m.node_tree.nodes, m.node_tree.links; tc = nd.new('ShaderNodeNewGeometry'); mp = nd.new('ShaderNodeMapping'); ln.new(tc.outputs['Position'], mp.inputs[0]); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 24; ns.inputs['Detail'].default_value = 3; ns.inputs['Distortion'].default_value = 1.4; ln.new(mp.outputs[0], ns.inputs[0]); cr = nd.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .34; cr.color_ramp.elements[0].color = (*col, 1); cr.color_ramp.elements[1].position = .72; cr.color_ramp.elements[1].color = (*col2, 1); ln.new(ns.outputs[0], cr.inputs[0]); ln.new(cr.outputs[0], p.inputs['Base Color']); ln.new(cr.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e
    for f in (0, F + 1): mp.inputs['Location'].default_value = (0, 0, -.16 * f / 30); mp.inputs['Location'].keyframe_insert('default_value', frame=f)
    lin(m.node_tree) if hasattr(m.node_tree, 'animation_data') else None; return m


def boil(WL=.085, amp=lambda f: .0035, R=.1080, m=None, z0=.010, par=None):
    """boiling water, cut flat at y = 0; the surface heaves"""
    na, nr, nx = 40, 16, 81; N_ = [hu.noise(60 + i, 1.0) for i in range(3)]
    def hh(x, y, f): t = f / 30; return WL + amp(f) * (mnoise.noise(V((x * 34, y * 34, t * 5.5))) * 1.5 + mnoise.noise(V((x * 80, y * 80, t * 9 + 7))) * .8)
    top = [(R * i / nr * math.cos(math.pi * j / na), R * i / nr * math.sin(math.pi * j / na)) for i in range(nr + 1) for j in range(na + 1)]; xs = [-R + 2 * R * i / (nx - 1) for i in range(nx)]; bot = lambda x: z0 + max(0, abs(x) - .096) ** 1.4 * 1.2
    def co(f): return [(x, y, hh(x, y, f)) for x, y in top] + [(x, 0, hh(x, 0, f)) for x in xs] + [(x, 0, bot(x)) for x in xs]
    fa = [(i * (na + 1) + j, (i + 1) * (na + 1) + j, (i + 1) * (na + 1) + j + 1, i * (na + 1) + j + 1) for i in range(nr) for j in range(na)]; b = len(top); fa += [(b + i, b + i + 1, b + nx + i + 1, b + nx + i) for i in range(nx - 1)]
    me = bpy.data.meshes.new('wat'); me.from_pydata(co(0), [], fa); me.materials.append(m or wmat()); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('wat', me); coll.objects.link(o); o.parent = par; shape_keys(o, {f: co(f) for f in range(0, F + 2)}); return hh


def bubbles(hh, n=130, R=.100, z0=.012, r=(.0015, .0052), rate=1.0, seed=5, par=None):
    """steam bubbles born on the hot bottom, growing and rising in front of the cut water"""
    rr = random.Random(seed); m = ghost('x_bub', (.80, .95, 1.0), 1.25, a0=.16, a1=.70, blend=.50); bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=(0, 0, -50)); b0 = bpy.context.object; b0.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in b0.data.polygons]; b0.hide_render = True
    for i in range(n):
        o = bpy.data.objects.new('bb%d' % i, b0.data); coll.objects.link(o); o.parent = par; o.visible_shadow = False; x = R * rr.uniform(-1, 1); y = -rr.uniform(.0, .004); k = rr.uniform(*r); L = rr.uniform(11, 20) / rate; o0 = rr.uniform(-L, 0); q = rr.uniform(0, 6)
        for f in range(-1, F + 3):
            u = ((f - o0) % L) / L; top = hh(x, 0, f); z = z0 + (top - z0) * u ** 1.25; w = k * (.25 + .75 * sm(u * 1.6)) * (1 if u < .97 else .3); o.location = (x + .004 * math.sin(u * 9 + q), y, z); o.scale = (w * 1.08, w, w * .92); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
            o.hide_render = u > 1 - 1.3 / L or u < 1.1 / L; o.keyframe_insert('hide_render', frame=f)
        lin(o)


def lidz(r):
    """height of the inside of the lid at radius r"""
    P_ = LIDP[8:][::-1]
    for (a, za), (b, zb) in zip(P_, P_[1:]):
        if r <= b: return za if r <= a else za + (zb - za) * (r - a) / (b - a)
    return .150


HEAT = [(0, (.65, .88, 1.0)), (.40, (.95, .97, 1.0)), (.70, (1.0, .55, .12)), (1.0, (1.0, .10, .015))]
def hcol(u):
    u = max(0, min(1, u))
    for (a, x), (b, y) in zip(HEAT, HEAT[1:]):
        if u <= b: k = (u - a) / (b - a); return tuple(lerp(p, q, k) for p, q in zip(x, y))
    return HEAT[-1][1]


def steam_balls(n, speed, heat, WL=.09, r=.0021, seed=8, par=None, e=2.6, ymax=.085, lift=lambda f: 0.0, grow=lambda f: 1.0):
    """steam as a crowd of tiny balls that race about between the water and the lid.  speed(f) = travels per second, heat(f) = colour"""
    rr = random.Random(seed); m = emk('x_st', (1, 1, 1), e); em = [q for q in m.node_tree.nodes if q.type == 'EMISSION'][0]
    for f in range(0, F + 2): em.inputs[0].default_value = (*hcol(heat(f)), 1); em.inputs[0].keyframe_insert('default_value', frame=f)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1, location=(0, 0, -50)); b0 = bpy.context.object; b0.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in b0.data.polygons]; b0.hide_render = True; ph = [0.0]; tri = lambda t: 1 - abs((t % 2) - 1)
    for f in range(-1, F + 3): ph.append(ph[-1] + speed(f) / 30)
    for i in range(n):
        o = bpy.data.objects.new('st%d' % i, b0.data); coll.objects.link(o); o.parent = par; o.visible_shadow = False; a, b, c = rr.uniform(0, 2), rr.uniform(0, 2), rr.uniform(0, 2); va, vb, vc = rr.uniform(.35, 1.0), rr.uniform(.3, .8), rr.uniform(.7, 1.5); k = r * rr.uniform(.6, 1.3); bi = rr.random()
        for f in range(-1, F + 3):
            t = ph[f + 2]; x = .102 * (2 * tri(a + va * t) - 1); y = .002 + ymax * tri(b + vb * t); q = math.hypot(x, y)
            if q > .102: x *= .102 / q; y *= .102 / q; q = .102
            zt = lidz(q) - .004 + lift(f); z = WL + .004 + (zt - WL - .004) * tri(c + vc * t); o.location = (x, y, z); o.keyframe_insert('location', frame=f); w = k if bi < grow(f) else .00001; o.scale = (w,) * 3; o.keyframe_insert('scale', frame=f)
        lin(o)
    return m


def xcooker(loc=(0, 0, 0), weight=True, lidglow=None, lidlift=None, lidm=None, fl=True, tubeglow=None):
    """far half of the cooker with coloured cut faces; returns root (root['lid'] = lid empty)"""
    M = km(); r = new_empty('xc', coll, loc); L = new_empty('xl', coll); L.parent = r; r['lid'] = L.name; hot = lambda n, k=(.66, .67, .69): em_mat(n, HOTR, 0, base=k, rough=.25, metal=1.0)
    lz('xb', BODY, M['alu'], a0=0, a1=math.pi, n=72, cap=M['cut'], parent=r); lm = hot('x_lid'); keyed(bs(lm), 'Emission Strength', lidglow) if lidglow else None; cm = em_mat('x_cut', (1, .30, .06), 0, base=(.95, .34, .16), rough=.45)
    if lidglow: keyed(bs(cm), 'Emission Strength', lambda f: lidglow(f) * 1.6)
    lz('xld', LIDP, lm, a0=0, a1=math.pi, n=72, cap=cm, parent=L); lz('xg', [(.1100, .1525), (.1180, .1525), (.1180, .1570), (.1100, .1605)], M['rub'], a0=0, a1=math.pi, n=60, cap=M['rub'], parent=L)
    lz('xn', [(.0060, .1830), (.0125, .1830), (.0125, .1935), (.0112, .1950), (.0060, .1950)], M['steel'], a0=0, a1=math.pi, n=24, cap=M['steel'], parent=L); lz('xt', [(.0026, .1790), (.0062, .1790), (.0062, .2045), (.0056, .2055), (.0026, .2055)], M['brass'], a0=0, a1=math.pi, n=24, cap=M['brass'], parent=L)
    if weight: w = new_empty('xw', coll); w.parent = L; r['wt'] = w.name; lz('xw1', [(.0001, .2050), (.0022, .2072), (.0068, .2085), (.0068, .1965), (.0126, .1965), (.0126, .2120), (.0105, .2140), (.0105, .2165), (.0126, .2185), (.0126, .2240), (.0110, .2255), (.0001, .2255)], M['steel'], a0=0, a1=math.pi, n=32, cap=M['alu2'], parent=w); lz('xw2', [(.0001, .2255), (.0112, .2255), (.0118, .2275), (.0112, .2370), (.0088, .2405), (.0001, .2412)], M['bake'], a0=0, a1=math.pi, n=32, cap=M['bake'], parent=w)
    for q, z in ((L, .1555), (r, .132)): handle(q, z, ang=math.radians(180 - 12) if False else math.radians(172), r0=.121)
    if lidlift: ani(L, lambda f: (0, 0, lidlift(f)))
    if fl: lz('xbn', [(.0001, -.034), (.036, -.034), (.040, -.030), (.040, -.024), (.034, -.021), (.0001, -.021)], M['brass'], loc=loc); flame(V(loc) + V((0, 0, -.026)), light=1.0); [box('ps', (.075, .006, .010), V(loc) + V((.072 * math.cos(q), .072 * math.sin(q), -.0055)), M['iron'], None, bevel=.002, rot=(0, 0, q)) for q in [a * math.pi / 2 + math.pi / 4 for a in range(4)]]
    return r


def xset(k=1.0, col=(.035, .20, .25), glow=(.45, .85, 1.0)):
    """dark studio behind the cut cooker"""
    sweep(1.0, -.075, col=col, light=1.5 * k, glow=glow, back=.75, rough=.9, coat=0); soft(1.0, (0, 0, .11), key=.75 * k, rim=1.0 * k, fill=.55 * k); env(e=.42 * k)


# ---------------------------------------------------------------- vent + whistle cut open, 10 x life size, axis z, z = 0 is the top of the lid
def xvent(lift=lambda f: 0.0, plug=False, rg=None, wob=0.0):
    M = km(); r = new_empty('xv', coll); A_ = dict(a0=0, a1=math.pi, n=64); lm = em_mat('v_lid', HOTR, 0, base=(.66, .67, .69), rough=.26, metal=1.0); cm = em_mat('v_cut', (1, .25, .05), 0, base=(.95, .34, .16), rough=.45); tb = em_mat('v_tb', HOTR, 0, base=(.80, .50, .16), rough=.24, metal=1.0)
    if rg: keyed(bs(lm), 'Emission Strength', lambda f: rg(f) * .55); keyed(bs(cm), 'Emission Strength', lambda f: rg(f) * 1.0); keyed(bs(tb), 'Emission Strength', lambda f: rg(f) * .7)
    lz('vl', [(.060, -.036), (.45, -.050), (1.15, -.150), (1.15, -.112), (.45, -.012), (.060, .002)], lm, cap=cm, parent=r, **A_); lz('vnu', [(.060, .0), (.128, .0), (.128, .062), (.112, .078), (.060, .078)], M['steel'], cap=M['alu2'], parent=r, **A_); lz('vnd', [(.060, -.038), (.112, -.038), (.112, -.075), (.060, -.075)], M['steel'], cap=M['alu2'], parent=r, **A_); lz('vtu', [(.027, -.105), (.060, -.105), (.060, .182), (.052, .194), (.027, .194)], tb, cap=tb, parent=r, **A_)
    w = new_empty('vw', coll); w.parent = r; lz('vw1', [(.0002, .176), (.016, .196), (.030, .214), (.074, .226), (.074, .100), (.136, .100), (.140, .110), (.140, .250), (.115, .275), (.115, .300), (.140, .322), (.140, .380), (.122, .398), (.0002, .398)], M['steel'], cap=M['alu2'], parent=w, **A_); lz('vw2', [(.0002, .398), (.116, .398), (.128, .420), (.122, .520), (.096, .556), (.0002, .564)], M['bake'], cap=M['bake'], parent=w, **A_)
    ani(w, lambda f: (0, 0, lift(f)), rot=lambda f: (wob * math.sin(f * 2.1), wob * math.cos(f * 1.7), 0)); return r


def vstream(n, k=lambda f: 1.0, lift=lambda f: .03, heat=lambda f: .3, block=None, seed=3, r=.0062, sp=1.0, e=3.0, zlow=-.62):
    """steam balls that come up under the lid, go through the little tube and out below the lifted weight.  block(f) > .5 = tube closed: they pile up under it"""
    rr = random.Random(seed); m = emk('v_st', (1, 1, 1), e); em = [q for q in m.node_tree.nodes if q.type == 'EMISSION'][0]
    for f in range(0, F + 2): em.inputs[0].default_value = (*hcol(heat(f)), 1); em.inputs[0].keyframe_insert('default_value', frame=f)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1, location=(0, 0, -50)); b0 = bpy.context.object; b0.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in b0.data.polygons]; b0.hide_render = True
    def path(u, a, q, w):          # u 0..1 -> r, z
        if u < .40: v = u / .40; return (lerp(q, .016 * w, v ** 1.5), lerp(zlow, -.10, v))
        if u < .62: v = (u - .40) / .22; return (.017 * w, lerp(-.10, .188, v))
        if u < .70: v = (u - .62) / .08; return (lerp(.017 * w, .066, v), lerp(.188, .205, v))
        if u < .80: v = (u - .70) / .10; return (.066, lerp(.205, .098, v))
        v = (u - .80) / .20; return (.066 + .62 * v, lerp(.098, .10 + .10 * w, v))
    for i in range(n):
        o = bpy.data.objects.new('vs%d' % i, b0.data); coll.objects.link(o); o.visible_shadow = False; a = rr.uniform(.05, math.pi - .05); q = rr.uniform(.0, .55); w = rr.uniform(-.2, 1); p0 = rr.random(); v = rr.uniform(.8, 1.25) * sp / 26; kk = r * rr.uniform(.6, 1.35); jx, jz, jp = rr.uniform(-.62, .62), rr.uniform(-.58, -.13), rr.uniform(0, 6)
        for f in range(-1, F + 3):
            u = (p0 + v * f) % 1; R_a, z = path(u, a, q, w); p = V((R_a * math.cos(a), R_a * math.sin(a) * .8 + .004, z)); sc = kk * (1 if u < .80 else 1 - .8 * (u - .8) / .2)
            if block:
                b = block(f)
                if b > 0: t = f / 30; jb = V((jx + .10 * math.sin(t * 13 + jp), .02 + .25 * abs(math.sin(jp * 3 + t * 5)), max(-.60, min(-.115, jz + .16 * math.sin(t * 17 + jp * 2) + .10 * b)))); p = p.lerp(jb, sm(b)); sc *= 0 if (u > .42 and .02 < b < .97) else 1
            if i / n > k(f): sc = 0
            o.location = p; o.scale = (max(1e-5, sc),) * 3; o.hide_render = ((u < 1.05 * v or u > 1 - 1.05 * v) and not (block and block(f) > .97)) or sc < 1e-4; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f); o.keyframe_insert('hide_render', frame=f)
        lin(o)


def grain(name='gr', k=1.0, glow=.0, m=None):
    """one split lentil"""
    m = m or em_mat('k_gr', (1.0, .52, .04), glow, base=(.90, .50, .04), rough=.30, coat=.6); o = C.sphere(name, 1.0, (0, 0, 0), m, coll); o.scale = (k, k * .92, k * .62); return o


def spill(n, c, R, seed=3, m=None, k=.0036, z=None, dim=(1, 1)):
    """scatter of lentils"""
    rr = random.Random(seed); b = grain('sp', 1.0, m=m or km()['dal']); b.location = (0, 0, -40)
    for i in range(n): a = rr.uniform(0, 6.28); q = R * math.sqrt(rr.random()); o = bpy.data.objects.new('sg', b.data); coll.objects.link(o); w = k * rr.uniform(.8, 1.2); o.scale = (w, w * .92, w * .6); o.location = V(c) + V((q * math.cos(a) * dim[0], q * math.sin(a) * dim[1], w * .5)); o.rotation_euler = (rr.uniform(-.4, .4), rr.uniform(-.4, .4), a * 3)


def smoke(cam, pos, f0, f1, per=2.0, vel=lambda f: Vector((0, 0, 0)), up=.9, spread=.8, s0=.35, s1=2.2, life=26, alpha=.55, seed=1, mat=None, drag=1.6, jit=.004):
    """steam billboards born at pos(f); like fail_base.smoke but the birth place is exact (jit) and every 2nd frame is keyed"""
    r = random.Random(seed); m = mat or STM()
    for i in range(int((f1 - f0) * per)):
        f_ = f0 + i / per; q = C.plane('sm%d_%d' % (seed, i), 1, 1, (0, 0, -900), m, coll); c = q.constraints.new('COPY_ROTATION'); c.target = cam; q.visible_shadow = False; p0 = Vector(pos(f_)) + Vector([r.uniform(-jit, jit) for _ in range(3)]); dv = Vector(vel(f_)) + Vector((r.gauss(0, spread), r.gauss(0, spread), up * r.uniform(.3, 1.5))); k = r.uniform(.75, 1.25); jj = sorted(set(list(range(0, life + 1, 2)) + [life]))
        for j in jj:
            t = j / 30; u = j / life; f = f_ + j; q.location = p0 + dv * (t / (1 + drag * t)); q.keyframe_insert('location', frame=f); z = k * (s0 + (s1 - s0) * u ** .7); q.scale = (z, z, z); q.keyframe_insert('scale', frame=f); q.color = (1, 1, 1, alpha * min(1, j / 3 + .35) * (1 - u) ** 1.1); q.keyframe_insert('color', frame=f)
        if f_ >= 1: q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) - 1)
        q.hide_render = False; q.keyframe_insert('hide_render', frame=int(math.ceil(f_))); q.hide_render = True; q.keyframe_insert('hide_render', frame=int(f_) + life + 1); lin(q)
WST = lambda: smoke_mat('stw', lit=(1.0, 1.0, 1.0), dark=(.74, .78, .84), e=1.15)


def puff(cam, c, f0, f1, per=1.0, v=(0, 0, .3), s=(.02, .20), life=20, a=.4, spread=.12, up=.3, seed=3, hot=False): return smoke(cam, c if callable(c) else (lambda f: V(c)), f0, f1, per=per, vel=v if callable(v) else (lambda f: V(v)), s0=s[0], s1=s[1], life=life, alpha=a, up=up, spread=spread, mat=HOT() if hot else STM(), seed=seed)
