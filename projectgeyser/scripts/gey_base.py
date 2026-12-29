"""GEYSER BLAST: bathroom, corridor, storage water heater (outside + see-through), safety valve cut open.  Metres, wall behind the geyser is y = 0, the room is y < 0."""
import sys, os
S_ = '/home/user/projectgeyser/scripts'
for p in ('/home/user/projectfail/scripts', '/home/user/projecttyre/scripts', S_): sys.path.insert(0, p)
import gey_edl; sys.modules['fail_edl'] = gey_edl
if '--' not in sys.argv: sys.argv.append('--')
if not any(a.startswith('out=') for a in sys.argv): sys.argv.append('out=/home/user/projectgeyser/renders/frames')
import fail_base as FB
from fail_base import *
import tyre_sets; from tyre_sets import *
import coal_lib
from mathutils import noise as mnoise
from gey_edl import AT, WT
R_ = '/home/user/projectgeyser'; s.view_settings.exposure = float(A.get('exp', 0.0))
GX, GY, GZ = .15, -.235, 2.02; RT, HT = .195, .31          # geyser centre, body radius, half height
at = lambda t: (t - ST.get(SHOT, 0)) * FPS + 1             # reel time -> frame of this shot
TEAL, WHT = (.012, .085, .16), (.13, .37, .46)


def bs(m): return [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]


def keyed(p, name, fn, step=1):
    for f in range(0, F + 2, step):
        v = fn(f); p.inputs[name].default_value = (*v, 1) if isinstance(v, tuple) else v; p.inputs[name].keyframe_insert('default_value', frame=f)


def em_mat(name, col, e=0.0, rough=.4, base=None, **k):
    m = C.mat(name, base or col, rough=rough, **k); p = bs(m); p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = e; return m


def ani(o, fn, rot=None, sc=None):
    for f in range(-1, F + 3):
        if fn: o.location = fn(f); o.keyframe_insert('location', frame=f)
        if rot: o.rotation_euler = rot(f); o.keyframe_insert('rotation_euler', frame=f)
        if sc: v = sc(f); o.scale = v if isinstance(v, tuple) else (v,) * 3; o.keyframe_insert('scale', frame=f)
    lin(o)


def lz(name, prof, m, a0=0.0, a1=2 * math.pi, n=96, cap=None, loc=(0, 0, 0), smooth=True, parent=None):
    """profile [(r, z)] turned about z; a0..a1 = part of the turn; cap = material of the two cut faces (profile must be a closed ring)"""
    bm = bmesh.new(); full = abs(a1 - a0 - 2 * math.pi) < 1e-6; k = n if full else n + 1; V = [[bm.verts.new((r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n), z)) for r, z in prof] for i in range(k)]; ring = cap is not None; q = len(prof)
    for i in range(n):
        A_, B_ = V[i], V[(i + 1) % k]
        for j in range(q if ring else q - 1):
            f = bm.faces.new((A_[j], B_[j], B_[(j + 1) % q], A_[(j + 1) % q])); f.smooth = smooth
    if ring and not full:
        for r_ in (V[0], V[-1]): f = bm.faces.new([bm.verts.new(v.co) for v in r_]); f.material_index = 1
    bmesh.ops.remove_doubles(bm, verts=[v for r_ in V for v in r_], dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    if cap: me.materials.append(cap)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc; o.parent = parent
    if smooth: e = o.modifiers.new('es', 'EDGE_SPLIT'); e.split_angle = math.radians(40)
    return o


def rnd_prof(r, h, c=.05, k=6):
    """rounded can: from the axis at the bottom to the axis at the top"""
    P_ = [(.0005, -h)] + [(r - c + c * math.sin(math.pi / 2 * i / k), -h + c - c * math.cos(math.pi / 2 * i / k)) for i in range(k + 1)]; return P_ + [(a, -b) for a, b in P_[::-1]]


# ---------------------------------------------------------------- tiles
def tile_mat(name, ax='x', lo=TEAL, hi=WHT, split=1.20, tw=.20, th=.30, grout=(.34, .44, .47), rough=.10, dark=1.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; p = bs(m); g = nd.new('ShaderNodeNewGeometry'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(g.outputs['Position'], sx.inputs[0]); cb = nd.new('ShaderNodeCombineXYZ'); i = dict(x=0, y=1, z=2)
    ln.new(sx.outputs[i[ax[0]]], cb.inputs[0]); ln.new(sx.outputs[1 if ax == 'xy' else 2], cb.inputs[1]); b = nd.new('ShaderNodeTexBrick'); b.offset = 0; b.squash = 1; ln.new(cb.outputs[0], b.inputs['Vector']); b.inputs['Scale'].default_value = 1; b.inputs['Mortar Size'].default_value = .0028; b.inputs['Mortar Smooth'].default_value = .3; b.inputs['Brick Width'].default_value = tw; b.inputs['Row Height'].default_value = th; b.inputs['Color1'].default_value = (.92, .92, .92, 1); b.inputs['Color2'].default_value = (1, 1, 1, 1); b.inputs['Mortar'].default_value = (0, 0, 0, 1)
    c = nd.new('ShaderNodeMix'); c.data_type = 'RGBA'; st = nd.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = split; ln.new(sx.outputs[2], st.inputs[0]); ln.new(st.outputs[0], c.inputs[0]); c.inputs[6].default_value = (*[x * dark for x in lo], 1); c.inputs[7].default_value = (*[x * dark for x in hi], 1)
    mu = nd.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; ln.new(c.outputs[2], mu.inputs[6]); ln.new(b.outputs['Color'], mu.inputs[7]); gm = nd.new('ShaderNodeMix'); gm.data_type = 'RGBA'; ln.new(b.outputs['Fac'], gm.inputs[0]); ln.new(mu.outputs[2], gm.inputs[6]); gm.inputs[7].default_value = (*[x * dark for x in grout], 1); ln.new(gm.outputs[2], p.inputs['Base Color'])
    r = nd.new('ShaderNodeMapRange'); r.inputs[3].default_value = rough; r.inputs[4].default_value = .8; ln.new(b.outputs['Fac'], r.inputs[0]); ln.new(r.outputs[0], p.inputs['Roughness']); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 7; ln.new(g.outputs['Position'], ns.inputs[0]); h = nd.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; ln.new(b.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = -1; ln.new(ns.outputs[0], h.inputs[2]); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .004; ln.new(h.outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal']); return m


def bolt_glass(name='gl_frost', e=1.6, col=(.70, .86, 1.0)): return emit_mat(name, col, e)


MT = {}
def mats_():
    if MT: return MT
    MT.update(white=C.mat('g_white', (.80, .81, .82), rough=.16, coat=.8), grey=C.mat('g_grey', (.20, .22, .25), rough=.35, coat=.3), dark=C.mat('g_dark', (.022, .024, .028), rough=.25, coat=.6), chrome=C.mat('g_chrome', (.72, .74, .77), rough=.14, metal=1.0), brass=C.mat('g_brass', (.72, .46, .16), rough=.26, metal=1.0), steel=C.mat('g_steel', (.42, .44, .47), rough=.32, metal=.8),
              copper=C.mat('g_copper', (.80, .32, .14), rough=.25, metal=1.0), rubber=C.mat('g_rub', (.02, .02, .022), rough=.6), acc=C.mat('g_acc', (.03, .20, .46), rough=.22, coat=.7), wood=C.mat('g_door', (.62, .47, .33), rough=.35, coat=.2), paint=C.mat('g_paint', (.80, .70, .52), rough=.75), blue=C.mat('g_buck', (.015, .13, .55), rough=.28, coat=.3), red=C.mat('g_mug', (.62, .03, .03), rough=.28, coat=.3), cream=C.mat('g_cream', (.74, .72, .66), rough=.4))
    return MT


def bathroom(front=False, props=True, light=1.0, hide_back=False):
    M = mats_(); X0, X1, Y1, H = -1.05, 1.15, -2.35, 2.72; t = .10
    if not hide_back: C.box('wb', (X1 - X0 + .2, t, H), ((X0 + X1) / 2, t / 2, H / 2), tile_mat('t_x', 'x'), coll)
    C.box('wl', (t, -Y1, H), (X0 - t / 2, Y1 / 2, H / 2), tile_mat('t_y', 'y'), coll); C.box('wr', (t, -Y1, H), (X1 + t / 2, Y1 / 2, H / 2), tile_mat('t_y', 'y'), coll)
    C.box('fl', (X1 - X0, -Y1, t), ((X0 + X1) / 2, Y1 / 2, -t / 2), tile_mat('t_f', 'xy', lo=(.16, .20, .22), hi=(.16, .20, .22), tw=.15, th=.15, rough=.22, grout=(.08, .09, .09)), coll); cl = C.box('cl', (X1 - X0, -Y1, t), ((X0 + X1) / 2, Y1 / 2, H + t / 2), C.mat('g_ceil', (.82, .82, .80), rough=.8), coll)
    if front: wall_door(room=True)
    # window on the left wall, frosted, daylight behind it
    for z in (1.62, 2.38): C.box('wf', (.05, .66, .05), (X0 + .01, -1.15, z), M['white'], coll, bevel=.006)
    for y in (-1.48, -1.15, -.82): C.box('wf', (.05, .045, .80), (X0 + .01, y, 2.0), M['white'], coll, bevel=.006)
    C.box('wg', (.012, .62, .74), (X0 + .006, -1.15, 2.0), bolt_glass(e=1.5 * light), coll)
    if props:
        # shower mixer, bucket and mug, shelf, towel, basin, mirror
        for x in (.02, .30): C.cyl('tpb', .030, .012, (x, -.008, .92), M['chrome'], coll, verts=32, rot=(math.pi / 2, 0, 0)); C.cyl('tpk', .021, .055, (x, -.045, .92), M['chrome'], coll, verts=6, rot=(math.pi / 2, 0, 0)); C.cyl('tpk2', .026, .022, (x, -.080, .92), M['chrome'], coll, verts=24, rot=(math.pi / 2, 0, 0))
        C.box('tpm', (.36, .035, .035), (.16, -.030, .92), M['chrome'], coll, bevel=.012); tube('tps', [(.16, -.04, .92), (.16, -.12, .925), (.16, -.17, .91), (.16, -.175, .86)], .013, M['chrome'], coll)
        tube('shr', [(.62, -.01, 2.06), (.62, -.16, 2.10), (.62, -.32, 2.08), (.62, -.36, 2.03)], .011, M['chrome'], coll); lz('shh', [(.0005, .02), (.02, .02), (.060, .0), (.060, -.012), (.0005, -.012)], M['chrome'], loc=(.62, -.365, 2.02))
        bucket((.17, -.36, 0)); mug((.52, -.30, 0.0))
        C.box('shf', (.42, .12, .012), (-.62, -.062, 1.42), C.mat('g_shelf', (.35, .55, .60), rough=.08, coat=1), coll, bevel=.004)
        for i, (x, c, h) in enumerate(((-.76, (.70, .12, .30), .17), (-.68, (.05, .42, .30), .20), (-.60, (.80, .52, .06), .14), (-.50, (.80, .80, .82), .10))): lz('btl%d' % i, [(.0005, 0), (.026, 0), (.027, h * .72), (.012, h * .84), (.012, h), (.0005, h)], C.mat('g_btl%d' % i, c, rough=.25, coat=.4), loc=(x, -.062, 1.427))
        tw = C.mat('g_towel', (.72, .20, .10), rough=.95); tube('twr', [(X1 - .07, -1.55, 1.55), (X1 - .07, -.95, 1.55)], .009, M['chrome'], coll); grid_mesh('twl', [[(X1 - .07 - .012 * (1 if j < 7 else -1) + .010 * math.sin(i * 1.3 + j * .3), -1.48 + .46 * i / 13, 1.555 - abs(j - 7) * .075) for j in range(15)] for i in range(14)], [tw], coll, sub=1).modifiers.new('so', 'SOLIDIFY').thickness = .006
        lz('bas', [(.0005, .0), (.06, .0), (.15, .05), (.215, .14), (.225, .16), (.205, .158), (.14, .07), (.05, .03), (.0005, .028)], M['white'], loc=(X1 - .24, -.62, .74)); lz('basp', [(.075, 0), (.065, .4), (.07, .76)], M['white'], loc=(X1 - .20, -.62, 0)); C.box('mir', (.012, .46, .60), (X1 - .008, -.62, 1.55), C.mat('g_mir', (.80, .84, .86), rough=.02, metal=1.0), coll); C.box('mirf', (.010, .50, .64), (X1 - .004, -.62, 1.55), M['dark'], coll, bevel=.004)
    C.area('ceil', (.05, -1.15, H - .03), 1.1, 34 * light, color=(1, .95, .87), target=(.05, -1.0, 0)); C.area('win', (X0 + .07, -1.15, 2.0), .6, 16 * light, color=(.72, .87, 1.0), target=(.4, -.6, 1.1)); k = C.area('key', (-.55, -1.75, 2.45), .45, 15 * light, color=(1, .97, .92), target=(GX, GY, GZ)); C.color_world((.50, .60, .70), .20 * light); return cl


def bucket(p, col='blue', nm='bk'):
    M = mats_(); r = new_empty(nm, coll, p); lz(nm + 'b', [(.0005, .004), (.105, .004), (.110, .02), (.142, .27), (.152, .275), (.152, .287), (.138, .285), (.104, .022), (.0005, .018)], M[col], parent=r); w = lz(nm + 'w', [(.0005, .205), (.130, .205)], C.mat('g_wat', (.10, .28, .32), rough=.03, coat=1), parent=r); h = tube(nm + 'h', [(-.148, 0, .28), (-.150, -.05, .20), (-.08, -.150, .16), (.08, -.150, .16), (.150, -.05, .20), (.148, 0, .28)], .0035, M['steel'], coll); h.parent = r; return r


def mug(p):
    M = mats_(); r = new_empty('mg', coll, p); lz('mgb', [(.0005, .003), (.047, .003), (.056, .115), (.059, .118), (.053, .118), (.045, .01), (.0005, .008)], M['red'], parent=r); t = tube('mgh', [(.054, 0, .10), (.10, 0, .10), (.098, 0, .03), (.049, 0, .02)], .007, M['red'], coll); t.parent = r; return r


# ---------------------------------------------------------------- corridor side of the bathroom wall, with the door and the switch board
DX0, DX1, DH, WY = -.42, .42, 2.05, -2.35
def wall_door(room=False, door=True, ang=lambda f: 0.0):
    M = mats_(); y = WY - .05; pm = M['paint'] if not room else tile_mat('t_x', 'x')
    for x0, x1, z0, z1 in ((-2.4, DX0, 0, 2.72), (DX1, 2.6, 0, 2.72), (DX0, DX1, DH, 2.72)): C.box('wd', (x1 - x0, .10, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), pm, coll)
    for x in (DX0, DX1): C.box('fr', (.07, .15, DH - .015), (x, y, (DH - .015) / 2), M['cream'], coll, bevel=.006)
    C.box('fr', (DX1 - DX0 + .078, .158, .07), (0, y, DH + .02), M['cream'], coll, bevel=.006)


def door_leaf(hinge=True):
    """panelled door, origin on the hinge line at the floor, closed = along +x"""
    M = mats_(); r = new_empty('door', coll, (DX0 + .035, WY - .085, 0)); w = DX1 - DX0 - .07; h = DH - .03; L = [C.box('dl', (w, .036, h), (w / 2, 0, h / 2 + .012), M['wood'], coll, bevel=.004)]; dk = C.mat('g_door2', (.50, .36, .24), rough=.4, coat=.2)
    for sy in (-1, 1):
        for z0, z1 in ((.14, .92), (1.06, 1.88)): L.append(C.box('dp', (w - .24, .012, z1 - z0), (w / 2, sy * .018, (z0 + z1) / 2), dk, coll, bevel=.005)); L.append(C.box('dp2', (w - .30, .012, z1 - z0 - .06), (w / 2, sy * .022, (z0 + z1) / 2), M['wood'], coll, bevel=.005))
        L.append(C.cyl('dk', .025, .008, (w - .055, sy * .024, 1.0), M['chrome'], coll, verts=32, rot=(math.pi / 2, 0, 0))); L.append(tube('dh', [(w - .055, sy * .024, 1.0), (w - .055, sy * .060, 1.0), (w - .10, sy * .066, 1.0), (w - .165, sy * .064, 1.0)], .008, M['chrome'], coll))
    for o in L: o.parent = r
    return r


def corridor(light=1.0, ph=True):
    M = mats_(); y = WY - .10; C.box('cf', (5.2, 2.6, .1), (0, y - 1.3, -.05), tile_mat('t_cf', 'xy', lo=(.60, .54, .46), hi=(.60, .54, .46), tw=.6, th=.6, rough=.12, grout=(.35, .31, .27)), coll); C.box('cc', (5.2, 2.6, .1), (0, y - 1.3, 2.77), C.mat('g_ceil', (.82, .82, .80), rough=.8), coll); C.box('sk', (1.98, .015, .10), (-1.41, y - .007, .05), M['cream'], coll); C.box('sk', (2.1, .015, .10), (1.51, y - .007, .05), M['cream'], coll)
    if ph:
        C.box('pf', (.40, .02, .52), (-.98, y - .012, 1.62), M['dark'], coll, bevel=.004); C.box('pp', (.34, .006, .46), (-.98, y - .024, 1.62), C.mat('g_pic', (.12, .34, .40), rough=.4), coll); C.cyl('ps', .06, .004, (-.93, y - .029, 1.72), C.mat('g_sun', (.85, .45, .08), rough=.5), coll, verts=48, rot=(math.pi / 2, 0, 0))
        lz('pot', [(.0005, 0), (.11, 0), (.15, .28), (.16, .30), (.13, .30), (.0005, .26)], C.mat('g_pot', (.55, .20, .09), rough=.7), loc=(1.30, y - .30, 0)); lf = C.mat('g_leaf', (.03, .22, .05), rough=.45, coat=.2); rr = random.Random(4)
        for i in range(16):
            a = i * 2.4; l = rr.uniform(.35, .60); e_ = rr.uniform(.5, 1.25); d = Vector((math.cos(a) * math.cos(e_), math.sin(a) * math.cos(e_) * .7, math.sin(e_))); sd = Vector((-math.sin(a), math.cos(a), 0)); P_ = [Vector((1.30, y - .32, .27)) + d * l * u - Vector((0, 0, .30 * u * u * l)) for u in np.linspace(0, 1, 9)]
            grid_mesh('lf%d' % i, [[tuple(p + sd * w * .045 * math.sin(math.pi * min(1, .08 + u * .92)) - Vector((0, 0, abs(w) * .012))) for w in (-1, 0, 1)] for p, u in zip(P_, np.linspace(0, 1, 9))], [lf], coll, sub=1)
    C.area('cor', (.2, y - 1.2, 2.66), 1.0, 30 * light, color=(1, .92, .80), target=(.1, y - .6, 0)); C.area('cork', (1.3, y - 2.0, 2.0), .6, 14 * light, color=(1, .96, .90), target=(0, y, 1.3)); C.color_world((.60, .58, .55), .28 * light)


def switchboard(on=lambda f: 1.0, p=(.72, WY - .10, 1.36), sc=1.0):
    """plate with a big geyser rocker (on = 1: pressed in at the top, its neon lit) and two plain ones"""
    M = mats_(); r = new_empty('sw', coll, p); r.scale = (sc,) * 3; pl = C.mat('g_plate', (.80, .80, .78), rough=.2, coat=.5); L = [C.box('swp', (.170, .012, .098), (0, -.006, 0), pl, coll, bevel=.004), C.box('swi', (.150, .004, .078), (0, -.013, 0), C.mat('g_plate2', (.62, .62, .60), rough=.3), coll, bevel=.001)]
    nm = em_mat('g_neon', (1.0, .05, .01), 0, base=(.25, .02, .01), rough=.2, coat=.6); keyed(bs(nm), 'Emission Strength', lambda f: 4.0 * on(f)); RK = None
    for i, (x, w) in enumerate(((-.036, .058), (.024, .034), (.060, .034))):
        k = new_empty('rk%d' % i, coll, (x, -.013, 0)); b = C.box('rkb%d' % i, (w - .003, .014, .070), (0, -.003, 0), pl, coll, bevel=.003); b.parent = k; L.append(k); an = (lambda f: math.radians(-7 + 14 * on(f))) if i == 0 else (lambda f: math.radians(-7))
        ani(k, None, rot=lambda f, an=an: (an(f), 0, 0))
        if i == 0: RK = k; n = C.box('ne', (.016, .004, .007), (0, -.0095, .022), nm, coll, bevel=.0015); n.parent = k
    for o in L: o.parent = r
    return r


# ---------------------------------------------------------------- the geyser, outside
def dial_png(path=R_ + '/thumb/dial.png'):
    from PIL import Image, ImageDraw, ImageFont
    if os.path.exists(path): return path
    n = 1400; im = Image.new('RGB', (n, n), (238, 240, 240)); d = ImageDraw.Draw(im); c = n / 2; f = ImageFont.truetype('/home/user/projectpedal/assets/font/Nunito_900Black.ttf', 118); an = lambda v: math.radians(225 - 270 * v / 150)
    for v0, v1, col in ((0, 60, (40, 140, 200)), (60, 100, (240, 160, 30)), (100, 150, (215, 30, 25))):
        d.arc((90, 90, n - 90, n - 90), -math.degrees(an(v0)), -math.degrees(an(v1)), fill=col, width=80)
    for v in range(0, 151, 5):
        a = an(v); r0 = 520 if v % 25 == 0 else 560; d.line((c + 610 * math.cos(a), c - 610 * math.sin(a), c + r0 * math.cos(a), c - r0 * math.sin(a)), fill=(20, 20, 24), width=16 if v % 25 == 0 else 7)
        if v % 25 == 0: d.text((c + 415 * math.cos(a), c - 415 * math.sin(a)), str(v), font=f, fill=(190, 15, 12) if v >= 100 else (20, 20, 24), anchor='mm')
    d.text((c, c + 330), '°C', font=ImageFont.truetype('/home/user/projectpedal/assets/font/Nunito_900Black.ttf', 130), fill=(30, 30, 34), anchor='mm'); im.save(path); return path


def dial(par, loc, R, val):
    """round thermometer facing -y"""
    M = mats_(); m = C.mat('g_dial', (1, 1, 1), rough=.35); p = bs(m); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(dial_png()); m.node_tree.links.new(t.outputs[0], p.inputs['Base Color']); r = new_empty('dial', coll, loc); r.parent = par
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); vs = [bm.verts.new((R * math.cos(i / 48 * 2 * math.pi), 0, R * math.sin(i / 48 * 2 * math.pi))) for i in range(48)]; fc = bm.faces.new(vs); fc.normal_update(); [setattr(l[uv], 'uv', (.5 + l.vert.co.x / R / 2, .5 + l.vert.co.z / R / 2)) for l in fc.loops]
    if fc.normal.y > 0: fc.normal_flip()
    me = bpy.data.meshes.new('df'); bm.to_mesh(me); bm.free(); me.materials.append(m); q = bpy.data.objects.new('df', me); coll.objects.link(q); q.location = (0, -.001, 0); q.parent = r; bz = torus('dbz', R * 1.03, R * .075, (0, 0, 0), M['chrome'], coll, rot=(math.pi / 2, 0, 0)); bz.parent = r
    n = new_empty('dn', coll, (0, -R * .06, 0)); n.parent = r; b = bar('dnb', (-R * .16, 0, 0), (R * .74, 0, 0), R * .045, em_mat('g_needle', (.75, .02, .01), .6), coll, depth=R * .02); b.parent = n; k = C.cyl('dnc', R * .09, R * .05, (0, -R * .06, 0), M['dark'], coll, verts=32, rot=(math.pi / 2, 0, 0)); k.parent = r
    ani(n, None, rot=lambda f: (0, -math.radians(225 - 270 * val(f) / 150), 0)); return r


def valve(par, loc, crust=False, sc=1.0, glow=None, drain=True):
    """small brass safety valve on the cold pipe: body, lever, drain nozzle towards the room"""
    M = mats_(); r = new_empty('valve', coll, loc); r.parent = par; r.scale = (sc,) * 3; vm = C.mat('g_vbrass', (.72, .46, .16), rough=.26, metal=1.0); L = [lz('v1', [(.012, .040), (.016, .040), (.016, .030), (.013, .028), (.013, .018), (.019, .016), (.019, -.016), (.013, -.018), (.013, -.028), (.016, -.030), (.016, -.042), (.012, -.042)], vm), C.cyl('v2', .0185, .012, (0, 0, .023), vm, coll, verts=6), C.cyl('v2b', .0185, .012, (0, 0, -.023), vm, coll, verts=6)]
    L += [C.cyl('v3', .0125, .030, (.026, 0, .002), vm, coll, verts=32, rot=(0, math.pi / 2, 0)), C.cyl('v4', .0150, .008, (.040, 0, .002), vm, coll, verts=6, rot=(0, math.pi / 2, 0)), C.box('v5', (.007, .010, .040), (.048, -.004, .016), C.mat('g_lev', (.65, .03, .02), rough=.3, coat=.5), coll, rot=(0, .35, 0), bevel=.002)]
    n = [lz('v6', [(.0045, .002), (.0045, -.030), (.0075, -.030), (.0075, -.012), (.0100, -.010), (.0100, .002)], vm)]
    n[0].location = (0, -.027, -.004); n.append(C.cyl('v7', .0100, .022, (0, -.018, 0), vm, coll, verts=32, rot=(math.pi / 2, 0, 0))); L += n if drain else []
    if glow: vm.node_tree.nodes; p = bs(vm); p.inputs['Emission Color'].default_value = (*glow[0], 1); keyed(p, 'Emission Strength', glow[1])
    if crust:
        nd, ln = vm.node_tree.nodes, vm.node_tree.links; p = bs(vm); g = nd.new('ShaderNodeTexCoord'); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 90; ns.inputs['Detail'].default_value = 6; ln.new(g.outputs['Object'], ns.inputs[0]); cr_ = nd.new('ShaderNodeValToRGB'); ln.new(ns.outputs[0], cr_.inputs[0]); e_ = cr_.color_ramp.elements; e_[0].position = .44; e_[0].color = (.50, .30, .10, 1); e_[1].position = .62; e_[1].color = (.60, .54, .43, 1); x_ = cr_.color_ramp.elements.new(.52); x_.color = (.22, .07, .02, 1); ln.new(cr_.outputs[0], p.inputs['Base Color'])
        mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .46; mr.inputs[2].default_value = .54; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; ln.new(ns.outputs[0], mr.inputs[0]); ln.new(mr.outputs[0], p.inputs['Metallic']); m2 = nd.new('ShaderNodeMapRange'); m2.inputs[1].default_value = .46; m2.inputs[2].default_value = .54; m2.inputs[3].default_value = .32; m2.inputs[4].default_value = .95; ln.new(ns.outputs[0], m2.inputs[0]); ln.new(m2.outputs[0], p.inputs['Roughness']); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .0015; ln.new(ns.outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal'])
        cm = C.mat('g_lime', (.62, .56, .45), rough=.95); cr = C.mat('g_rust', (.26, .085, .025), rough=.95); rr = random.Random(5)
        for i in range(620):
            a = rr.uniform(0, 2 * math.pi) if i % 2 else rr.gauss(-1.4, .9); z = rr.choice((-.030, -.018, .017, .030, -.018, -.030)) + rr.gauss(0, .0022); q = (.0126 if .018 < abs(z) < .0285 else .0184 if abs(z) < .017 else .0155) + rr.uniform(-.0006, .0008); c = Vector((q * math.cos(a), q * math.sin(a), z))
            if i % 3 == 0: c = Vector((.0073 * math.cos(a), -.027 + .0073 * math.sin(a), -.034 + rr.random() ** 1.6 * .020))
            if i % 7 == 0: c = Vector((rr.uniform(.037, .043), .0143 * math.cos(a), .002 + .0143 * math.sin(a)))
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rr.uniform(.0006, .0017) * (1.25 if i % 9 == 0 else 1), location=c); o = bpy.context.object; o.data.materials.append(cm if rr.random() < .55 else cr); o.scale = (rr.uniform(.7, 1.3), rr.uniform(.7, 1.3), rr.uniform(.5, 1.2)); [setattr(v, 'co', v.co * (1 + .30 * mnoise.noise(v.co * 900 + Vector((i, 0, 0))))) for v in o.data.vertices]; L.append(o)
            for cc in list(o.users_collection): cc.objects.unlink(o)
            coll.objects.link(o)
    for o in L: o.parent = r
    return r


VPX, VPZ = -.085, -.455                                      # valve on the cold pipe, relative to the geyser centre
def pipes(par, vk=None):
    M = mats_(); mk = lambda n, P_, r, m: (lambda o: (setattr(o, 'parent', par), o)[1])(tube(n, P_, r, m, coll)); br = C.mat('g_braid', (.50, .52, .55), rough=.35, metal=.9); L = []
    if 'braid' not in br: 
        br['braid'] = 1; nd, ln = br.node_tree.nodes, br.node_tree.links; tc = nd.new('ShaderNodeTexCoord'); w = nd.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 260; w.bands_direction = 'DIAGONAL'; ln.new(tc.outputs['Object'], w.inputs[0]); b = nd.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; b.inputs['Distance'].default_value = .001; ln.new(w.outputs[1], b.inputs['Height']); ln.new(b.outputs[0], bs(br).inputs['Normal'])
    L.append(mk('pc0', [(VPX, 0, -HT - .005), (VPX, 0, VPZ + .035)], .0095, M['chrome'])); L.append(mk('pc1', [(VPX, 0, VPZ - .040), (VPX, 0, VPZ - .11), (VPX - .02, .06, VPZ - .19), (VPX - .02, .17, VPZ - .22), (VPX - .02, .225, VPZ - .22)], .0095, br)); L.append(mk('ph', [(-VPX, 0, -HT - .005), (-VPX, 0, -.52), (-VPX + .02, .05, -.63), (-VPX + .02, .16, -.675), (-VPX + .02, .225, -.675)], .0095, br))
    for x in (VPX, -VPX): L.append(C.cyl('pn', .0165, .026, (x, 0, -HT - .016), M['chrome'], coll, verts=6)); L.append(torus('pr', .0165, .0055, (x, 0, -HT + .001), em_mat('g_ring%d' % (x > 0), (.75, .03, .02) if x > 0 else (.02, .16, .75), .15), coll))
    for x, z in ((VPX - .02, VPZ - .22), (-VPX + .02, -.675)): L.append(C.cyl('pw', .032, .008, (x, .231, z), M['chrome'], coll, verts=40, rot=(math.pi / 2, 0, 0))); L.append(C.cyl('pw2', .014, .04, (x, .215, z), M['chrome'], coll, verts=6, rot=(math.pi / 2, 0, 0)))
    for o in L: o.parent = par
    return L


def led(on, name='g_led'):
    m = em_mat(name, (1.0, .04, .01), 0, base=(.3, .02, .01), rough=.2); keyed(bs(m), 'Emission Strength', lambda f: 5.0 * on(f)); return m


def geyser(loc=(GX, GY, GZ), on=lambda f: 1.0, temp=lambda f: 62.0, crust=True, shake=None, body=True, vglow=None, drain=True):
    """white storage heater with a blue band, a red pilot light and a thermometer; returns its root"""
    M = mats_(); r = new_empty('gey', coll, loc); L = []
    if body:
        L += [lz('gb', rnd_prof(RT, HT - .012, .055, 10), M['white'], n=128), lz('gbd', [(RT + .0006, -.150), (RT + .0022, -.148), (RT + .0022, -.126), (RT + .0006, -.124)], M['acc'], n=128), lz('gcap', [(.0005, -HT), (.120, -HT), (.150, -HT + .010), (.162, -HT + .028), (.1605, -HT + .034)], M['grey'], n=96), lz('gtop', [(.0005, HT), (.120, HT), (.150, HT - .010), (.162, HT - .028), (.1605, HT - .034)], M['grey'], n=96)]
        pn = grid_mesh('gpn', [[((RT + .004) * math.sin(a), -(RT + .004) * math.cos(a), z) for z in np.linspace(-.245, -.165, 6)] for a in np.linspace(-.42, .42, 22)], [M['dark']], coll, sub=0); pn.modifiers.new('so', 'SOLIDIFY').thickness = .006; L.append(pn)
        a = .27; lp = (RT + .009) * math.sin(a), -(RT + .009) * math.cos(a); ld = C.cyl('gld', .0085, .008, (lp[0], lp[1], -.205), led(on), coll, verts=32, rot=(math.pi / 2, 0, a)); L.append(ld); L.append(torus('gldr', .0100, .0022, (lp[0], lp[1] - .002, -.205), M['chrome'], coll, rot=(math.pi / 2, 0, a)))
        kp = (RT + .012) * math.sin(-a), -(RT + .012) * math.cos(a); L.append(C.cyl('gkn', .024, .020, (kp[0], kp[1], -.205), M['chrome'], coll, verts=48, rot=(math.pi / 2, 0, -a))); L.append(C.box('gkl', (.004, .004, .016), (kp[0] + .0028, kp[1] - .0105, -.195), M['dark'], coll, rot=(0, 0, -a)))
        L += [C.box('gbr', (.05, .05, .10), (x, .205, z), M['grey'], coll, bevel=.004) for x in (-.10, .10) for z in (-.16, .18)]
        lt = bpy.data.lights.new('gl', 'POINT'); lt.energy = .10; lt.color = (1, .08, .02); lt.shadow_soft_size = .012; lo = bpy.data.objects.new('gl', lt); coll.objects.link(lo); lo.location = (lp[0] * 1.10, lp[1] - .045, -.205); L.append(lo)
        for o in L: o.parent = r
        dial(r, (0, -RT - .004, .085), .052, temp)
    pipes(r); r['v'] = 1; valve(r, (VPX, 0, VPZ), crust=crust, glow=vglow, drain=drain)
    w = tube('gwire', [(.14, .06, -HT + .01), (.17, .12, -HT - .05), (.27, .20, -.36), (.36, .228, -.30), (.42, .228, -.30)], .0042, M['dark'], coll); w.parent = r; b = C.box('gsock', (.085, .02, .085), (.46, .225, -.30), M['white'], coll, bevel=.004); b.parent = r
    if shake:
        N = [hu.noise(70 + i, 9.0) for i in range(5)]; L0 = Vector(loc); ani(r, lambda f: L0 + Vector((N[0](f), N[1](f) * .5, N[2](f))) * shake(f), rot=lambda f: (N[3](f) * shake(f) * 2.2, N[4](f) * shake(f) * 3.0, 0))
    return r


# ---------------------------------------------------------------- see-through geyser
def vol_mat(name, a0=.20, a1=.60, e=1.0, blend=.35):
    """water you can look through: a glow with a brighter rim (cheap, no refraction); colour can be keyed"""
    return ghost(name, (.10, .45, 1.0), e, a0=a0, a1=a1, blend=blend)


def set_glow(m, col, e=None):
    n = [x for x in m.node_tree.nodes if x.type == 'EMISSION'][0]
    for f in range(0, F + 2):
        n.inputs[0].default_value = (*col(f), 1); n.inputs[0].keyframe_insert('default_value', frame=f)
        if e: n.inputs[1].default_value = e(f); n.inputs[1].keyframe_insert('default_value', frame=f)


def swirl(m, col, scale=7.0, lo=.35, hi=1.35):
    """slow convection streaks in a glowing see-through material (after set_glow: the keyed colour moves to an RGB node)"""
    nd, ln = m.node_tree.nodes, m.node_tree.links; em = [x for x in nd if x.type == 'EMISSION'][0]; mx = nd.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; cb = nd.new('ShaderNodeCombineColor'); act_ = m.node_tree.animation_data.action if m.node_tree.animation_data else None
    vals = []
    vals = [col(f) for f in range(0, F + 2)]
    for f, v in enumerate(vals):
        for i in range(3): cb.inputs[i].default_value = v[i]; cb.inputs[i].keyframe_insert('default_value', frame=f)
    tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .38); ln.new(tc.outputs['Object'], mp.inputs[0]); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = scale; ns.inputs['Detail'].default_value = 3; ns.inputs['Distortion'].default_value = 1.6; ln.new(mp.outputs[0], ns.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .30; mr.inputs[2].default_value = .70; mr.inputs[3].default_value = lo; mr.inputs[4].default_value = hi; ln.new(ns.outputs[0], mr.inputs[0]); ln.new(cb.outputs[0], mx.inputs[0]); ln.new(mr.outputs[0], mx.inputs['Scale']); ln.new(mx.outputs[0], em.inputs[0])
    for f in (0, F + 1): mp.inputs['Location'].default_value = (0, 0, -.10 * f / 30); mp.inputs['Location'].keyframe_insert('default_value', frame=f)


HOTC = [(0.0, (.015, .16, .95)), (.35, (.04, .40, .80)), (.52, (.95, .42, .05)), (.78, (1.0, .20, .008)), (1.0, (1.0, .10, .0))]
def heat_col(u):
    u = max(0, min(1, u))
    for (a, x), (b, y) in zip(HOTC, HOTC[1:]):
        if u <= b: k = (u - a) / (b - a); return tuple(lerp(p, q, k) for p, q in zip(x, y))
    return HOTC[-1][1]


def coil_pts(z0=-.235, turns=5, r=.052, pitch=.040, n=26):
    P_ = [(-.030, .0, -.29), (-.030, .0, z0 - .02)]
    for i in range(turns * n + 1): a = math.pi + 2 * math.pi * i / n; P_.append((r * math.cos(a), r * math.sin(a), z0 + pitch * i / n))
    zt = z0 + pitch * turns; return P_ + [(-.02, 0, zt + .012), (.018, 0, zt), (.018, 0, z0), (.024, 0, -.29)]


def xray(loc=(0, 0, 0), heat=lambda f: 0.0, coil=lambda f: .5, water=True, level=.262, thermo=None, shell=True, tank_glow=None, valve_on=True, crust=True, vglow=None, sw=1.0, bub=False):
    """outer case and foam as a blue ghost, steel tank as a thin line, water that changes colour with the heat, glowing element, thermostat"""
    M = mats_(); r = new_empty('xg', coll, loc); L = []
    if shell: L += [lz('xs', rnd_prof(RT, HT - .012, .055, 10), ghost('x_shell', (.10, .42, 1.0), .60, a0=.015, a1=.45, blend=.30), n=128)]
    tk = ghost('x_tank', (.45, .70, 1.0), .60, a0=.01, a1=.45, blend=.42); L.append(lz('xt', rnd_prof(.158, .272, .065, 12), tk, n=128)); r['tank'] = 'xt'
    if tank_glow: set_glow(tk, lambda f: tuple(lerp(a, b, tank_glow(f)) for a, b in zip((.70, .86, 1.0), (1.0, .16, .04))), lambda f: .75 + .75 * tank_glow(f))
    if water:
        wm = vol_mat('x_water', a0=.42, a1=.74, e=.8, blend=.35); set_glow(wm, lambda f: heat_col(heat(f)), lambda f: .62 + .20 * heat(f)); swirl(wm, lambda f: heat_col(heat(f))); wp = [(a, b) for a, b in rnd_prof(.150, .264, .060, 12) if b <= level]; w = lz('xw', wp + [(wp[-1][0], level), (.0005, level)], wm, n=96); L.append(w)
    cm = em_mat('x_coil', (1.0, .30, .02), 0, base=(.70, .26, .11), rough=.28, metal=.6); keyed(bs(cm), 'Emission Strength', lambda f: 5.5 * coil(f)); L.append(tube('xc', coil_pts(), .0078, cm, coll, res=4)); L.append(C.cyl('xf', .062, .012, (0, 0, -.283), M['steel'], coll, verts=48))
    for i in range(6): a = i * math.pi / 3; L.append(C.cyl('xfb', .0055, .010, (.050 * math.cos(a), .050 * math.sin(a), -.292), M['chrome'], coll, verts=6))
    L.append(C.cyl('xan', .0085, .30, (-.085, .03, .05), C.mat('x_an', (.45, .47, .50), rough=.6), coll, verts=24)); L.append(tube('xho', [(.085, 0, -.31), (.085, 0, .225)], .0075, M['chrome'], coll)); L.append(tube('xci', [(-.085, 0, -.31), (-.085, 0, -.215)], .0095, M['chrome'], coll))
    # thermostat: box under the flange, probe going up beside the element
    tm = em_mat('x_th', (1.0, .025, .005), 0, base=(.55, .10, .06) if thermo else (.10, .10, .11), rough=.3, coat=.4); L.append(C.box('xth', (.052, .044, .040), (.030, -.030, -.312), tm, coll, bevel=.004)); L.append(tube('xtp', [(.030, -.030, -.295), (.034, -.052, -.24), (.034, -.052, -.06)], .0040, M['copper'], coll))
    if thermo: keyed(bs(tm), 'Emission Strength', lambda f: .38 * thermo(f))
    for o in L: o.parent = r
    pipes(r)
    if valve_on: valve(r, (VPX, 0, VPZ), crust=crust, glow=vglow)
    return r


def arrows(pulse=lambda f: math.sin(f * .55)):
    """the tank pressing on the water from all sides"""
    m = emit_mat('x_arr', (.55, .92, 1.0), 3.2); L = []
    for z, n, h in ((-.12, 7, 0), (.06, 7, .45), (.20, 7, 0)):
        for i in range(n): a = 2 * math.pi * i / n + h; L.append((Vector((math.cos(a), math.sin(a), 0)), z))
    L += [(Vector((0, 0, 1)), .24), (Vector((0, 0, -1)), -.27)]
    for i, (d, z) in enumerate(L):
        if d.y > .25 or d.y < -.45: continue
        e = new_empty('ar%d' % i, coll); q = d.to_track_quat('Z', 'Y'); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = q; b = C.cyl('ab', .0055, .050, (0, 0, .055), m, coll, verts=20); bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=.017, radius2=0, depth=.034, location=(0, 0, 0), rotation=(math.pi, 0, 0)); c = bpy.context.object; c.location = (0, 0, .014); c.data.materials.append(m); b.parent = e; c.parent = e; b.visible_shadow = c.visible_shadow = False; r0 = .150 if abs(d.z) < .5 else 0
        ani(e, lambda f, d=d, z=z, r0=r0: d * (r0 + .035 - .020 * (.5 + .5 * pulse(f))) + Vector((0, 0, z)))


def xwall(y=.235, col=(.018, .10, .20), light=1.0):
    """dark blue tiles behind the see-through geyser"""
    C.box('xwl', (6, .1, 6), (0, y + .05, 0), tile_mat('t_dk', 'x', lo=col, hi=col, split=-9, rough=.16, grout=(.012, .05, .09)), coll); C.color_world((.10, .30, .50), .55 * light); C.area('x1', (-.9, -1.3, 1.1), .8, 20 * light, color=(.85, .94, 1), target=(0, 0, 0)); C.area('x2', (1.0, -.9, -.2), .5, 9 * light, color=(.45, .75, 1.0), target=(0, 0, -.1)); C.area('x3', (-.30, -.42, -.40), .10, 1.6, color=(1, .95, .88), target=(VPX, 0, VPZ))


def liquid(name, heat, scale=16, e=.42, flow=(0, 0, .12)):
    """glossy liquid with slow streaks of light in it; colour follows heat(f)"""
    m = C.mat(name, (.5, .5, .5), rough=.05, coat=1); p = bs(m); nd, ln = m.node_tree.nodes, m.node_tree.links; tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); ln.new(tc.outputs['Object'], mp.inputs[0]); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = scale; ns.inputs['Detail'].default_value = 3; ns.inputs['Distortion'].default_value = 1.2; ln.new(mp.outputs[0], ns.inputs[0]); cr = nd.new('ShaderNodeValToRGB'); ln.new(ns.outputs[0], cr.inputs[0]); cr.color_ramp.elements[0].position = .32; cr.color_ramp.elements[1].position = .72; ln.new(cr.outputs[0], p.inputs['Base Color']); ln.new(cr.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e
    for f in range(0, F + 2):
        c = heat_col(heat(f)); mp.inputs['Location'].default_value = [-q * f / 30 for q in flow]; mp.inputs['Location'].keyframe_insert('default_value', frame=f)
        for i, k in ((0, .30), (1, 1.0)): cr.color_ramp.elements[i].color = (*[min(1, x * k + (.10 if i and j < 2 else 0)) for j, x in enumerate(c)], 1); cr.color_ramp.elements[i].keyframe_insert('color', frame=f)
    return m


# ---------------------------------------------------------------- the valve, cut open (10 x life size, axis z)
def cut_valve(lift=lambda f: 0.0, jam=False, heat=lambda f: .2, tremble=lambda f: 0.0, green=None, flow=None):
    M = mats_(); bm_ = C.mat('c_brass', (.74, .48, .17), rough=.28, metal=.9); cf = C.mat('c_face', (.88, .62, .26), rough=.55); r = new_empty('cv', coll, (0, 0, 0)); L = []; a0, a1 = 0, math.pi
    body = [(.024, 0), (.024, -.010), (.030, -.020), (.030, -.150), (.047, -.150), (.047, -.050), (.064, -.034), (.064, .215), (.012, .215), (.012, .195), (.046, .195), (.046, 0)]; L.append(lz('cb', body, bm_, a0, a1, cap=cf, n=72))
    L.append(lz('chx', [(.064, .06), (.074, .06), (.074, .10), (.064, .10)], bm_, a0, a1, cap=cf, n=6, smooth=False))
    # side outlet (+x): a half pipe, its wall cut in the same plane
    q = lz('co', [(.017, .040), (.027, .040), (.027, .145), (.017, .145)], bm_, a0, a1, cap=cf, n=48); q.rotation_euler = (0, math.pi / 2, 0); q.rotation_euler = (math.pi / 2 * 0, math.pi / 2, 0); q.location = (0, .0006, .040); L.append(q)
    N = [hu.noise(90 + i, 11.0) for i in range(2)]; zz = lambda f: lift(f) + tremble(f) * (.5 + .5 * N[0](f)) * .004; pl = new_empty('cp', coll, (0, 0, 0)); pl.parent = r
    pc = C.mat('c_plug', (.55, .57, .60), rough=.24, metal=.9); P_ = [lz('cpd', [(.0005, .008), (.040, .008), (.040, .026), (.026, .030), (.010, .034), (.0005, .034)], pc), lz('cps', [(.0005, .0), (.034, .0), (.036, .008), (.0005, .008)], C.mat('c_seal', (.05, .05, .055), rough=.6)), C.cyl('cst', .0075, .215, (0, 0, .135), pc, coll, verts=32)]
    for o in P_: o.parent = pl
    ani(pl, lambda f: (0, 0, zz(f)))
    # spring as shape keys: squeezed between the plug and the cap
    turns, n = 7, 24; sp = []
    def helix(z0, z1): return [Vector((.028 * math.cos(2 * math.pi * i / n), .028 * math.sin(2 * math.pi * i / n), z0 + (z1 - z0) * i / (turns * n))) for i in range(turns * n + 1)]
    def ring(z0):
        P2 = helix(z0, .192); V = []
        for i, p in enumerate(P2): d = (P2[min(i + 1, len(P2) - 1)] - P2[max(i - 1, 0)]).normalized(); rd_ = Vector((p.x, p.y, 0)).normalized(); up = d.cross(rd_); V.append([tuple(p + (rd_ * math.cos(b) + up * math.sin(b)) * .0042) for b in np.linspace(0, 2 * math.pi, 10, endpoint=False)])
        return V
    so = grid_mesh('csp', ring(.036), [C.mat('c_spr', (.62, .64, .68), rough=.22, metal=.95)], coll, closed_u=True, sub=0); so.shape_key_add(name='b'); k = so.shape_key_add(name='up'); hi = [v for row in ring(.066) for v in row]
    for i, v in enumerate(hi): k.data[i].co = v
    k.slider_max = 1.5; k.slider_min = -.5
    for f in range(-1, F + 3): k.value = zz(f) / .030; k.keyframe_insert('value', frame=f)
    lin(so.data.shape_keys); so.parent = r
    # water pushing from below
    wm = liquid('c_wat', heat, scale=34, flow=(0, 0, .16) if flow else (0, 0, .02))
    if flow:                   # open: it fills the seat and runs out through the side
        fm = liquid('c_flow', heat, scale=30, flow=(.55, 0, 0)); a_ = lz('cfl', [(.0005, 0), (.0160, 0), (.0160, .125), (.0005, .125)], fm, a0, a1, n=40, cap=fm); a_.rotation_euler = (0, math.pi / 2, 0); a_.location = (.022, .0012, .040); ani(a_, None, sc=lambda f: (max(.001, flow(f)), max(.001, flow(f)), max(.001, flow(f)))); a_.parent = r
        b_ = lz('cfs', [(.0005, .0), (.044, .0), (.044, 1.0), (.0005, 1.0)], fm, a0, a1, n=48, cap=fm); b_.location = (0, .0014, .0004); ani(b_, None, sc=lambda f: (1, 1, max(.0001, zz(f) - .0004))); b_.parent = r
        P3 = [(.140 + .60 * u, .004, .040 - .30 * u * u) for u in np.linspace(0, 1, 26)]; j_ = grid_mesh('cfj', [[(x + 0, y + (.0145 + .020 * i / 25) * (1 + .22 * mnoise.noise(Vector((i * .5, k * .9, 3)))) * math.cos(k / 14 * 2 * math.pi), z + (.0145 + .020 * i / 25) * (1 + .22 * mnoise.noise(Vector((i * .5, k * .9, 8)))) * math.sin(k / 14 * 2 * math.pi)) for k in range(14)] for i, (x, y, z) in enumerate(P3)], [fm], coll, closed_u=True, sub=1); j_.location = (0, 0, 0)
        for v in j_.data.vertices: v.co.x -= .140; v.co.z -= .040
        ani(j_, lambda f: (.140, 0, .040), sc=lambda f: max(.001, sm((f - 15) / 5) * flow(f))); j_.parent = r
    w = lz('cw', [(.0005, -.150), (.0295, -.150), (.0295, -.020), (.0235, -.010), (.0235, -.001), (.0005, -.001)], wm, a0, a1, n=48, cap=wm); L.append(w)
    if jam:
        ru = coal_lib.pbr('g_rusty', 'rusty_metal_02', scale=9.0, dark=.45); so.data.materials[0] = ru
        for o in P_: o.data.materials[0] = ru
        cm = C.mat('g_lime', (.66, .60, .50), rough=.95); cr = C.mat('g_rust', (.30, .10, .03), rough=.95); rr = random.Random(8)
        for i in range(520):
            t_ = rr.random(); z = .002 + .034 * rr.random() ** 1.3; sd = rr.choice((-1, 1)); q_ = .0405 + rr.gauss(0, .0022); a = (0 if sd > 0 else math.pi) - sd * abs(rr.gauss(0, .42)); rad = rr.uniform(.0014, .0052) * (1 - .4 * z / .036)
            if i % 4 == 0: z = rr.uniform(.036, .110); q_ = .0290; a = rr.uniform(-math.pi, 0); rad *= .55; z = .036 + (z - .036) * rr.random()
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad, location=(q_ * math.cos(a), q_ * math.sin(a), z)); o = bpy.context.object; o.data.materials.append(cm if rr.random() < .55 else cr); o.scale = (rr.uniform(.7, 1.3), rr.uniform(.6, 1.0), rr.uniform(.5, 1.1))
            for v in o.data.vertices: v.co = v.co * (1 + .35 * mnoise.noise(v.co * 300 + Vector((i, 0, 0))))
            for cc in list(o.users_collection): cc.objects.unlink(o)
            coll.objects.link(o); L.append(o)
        for i in range(300):
            a = rr.uniform(.02, math.pi - .02); z = abs(rr.gauss(0, .020)) + .001 if i % 3 else rr.uniform(.0, .17); q_ = rr.uniform(.037, .046) if z < .06 else .0445; rad = rr.uniform(.0025, .0085) * (1.0 if z < .05 else .6); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad, location=(q_ * math.cos(a), q_ * math.sin(a), z)); o = bpy.context.object; o.data.materials.append(cm if rr.random() < .62 else cr); o.scale = (rr.uniform(.7, 1.3), rr.uniform(.7, 1.3), rr.uniform(.5, 1.1))
            for v in o.data.vertices: v.co = v.co * (1 + .35 * mnoise.noise(v.co * 260 + Vector((i, 0, 0))))
            for cc in list(o.users_collection): cc.objects.unlink(o)
            coll.objects.link(o); L.append(o)
    for o in L: o.parent = r
    return r


def drops(pos, d, f0, f1, n, v=1.6, spread=.12, size=(.002, .006), m=None, grav=2.5, life=14, seed=1, ground=None):
    """beads of water thrown out of pos along d between f0 and f1 (slow-motion gravity)"""
    rr = random.Random(seed); m = m or C.mat('g_drop', (.55, .80, .95), rough=.03, coat=1, ); bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=1, location=(0, 0, -50)); b0 = bpy.context.object; b0.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in b0.data.polygons]; b0.hide_render = True
    for i in range(n):
        f_ = f0 + (f1 - f0) * i / max(1, n - 1); o = bpy.data.objects.new('dr%d_%d' % (seed, i), b0.data); coll.objects.link(o); p = Vector(pos(f_) if callable(pos) else pos); vv = Vector(d(f_) if callable(d) else d).normalized() * v * rr.uniform(.55, 1.25) + Vector([rr.gauss(0, spread * v) for _ in range(3)]); k = rr.uniform(*size); st_ = int(f_)
        for f in range(st_ - 1, min(F + 2, st_ + life) + 1):
            t = max(0, f - f_) / 30; q = p + vv * t + Vector((0, 0, -grav * t * t / 2)); u = max(0, (f - f_) / life)
            if ground is not None and q.z < ground: q.z = ground
            o.location = q; o.scale = (k * (1 - u * .5),) * 3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        o.hide_render = True; o.keyframe_insert('hide_render', frame=-3); o.keyframe_insert('hide_render', frame=st_ - 1) if st_ > 1 else None; o.hide_render = False; o.keyframe_insert('hide_render', frame=max(-2, st_)); o.hide_render = True; o.keyframe_insert('hide_render', frame=st_ + life); lin(o)


def fling(o, f0, v, w, grav=9.8, ts=.5, drag=.5, hide=True, floor=None):
    """ballistic flight of one object from its present place, from frame f0 (ts = slow motion)"""
    p = o.location.copy(); q = Vector(o.rotation_euler); v = Vector(v); w = Vector(w)
    for f in range(-1, F + 3):
        if f > f0:
            for _ in range(4):
                dt = ts / 120; v = v + Vector((0, 0, -grav)) * dt - v * drag * dt; p = p + v * dt; q = q + w * dt
                if floor is not None and p.z < floor and v.z < 0: p.z = floor; v.z *= -.35; v.x *= .7; v.y *= .7; w = w * .6
        o.location = p; o.rotation_euler = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        if hide: o.hide_render = f < f0; o.keyframe_insert('hide_render', frame=f)
    lin(o)


STM = lambda: smoke_mat('stm', lit=(.97, .98, 1.0), dark=(.62, .70, .78), e=.95)
HOT = lambda: smoke_mat('hst', lit=(1.0, .93, .84), dark=(.80, .58, .42), e=1.0)


# ---------------------------------------------------------------- the man of the house (standing)
def man(xy=(0, -3.4), yaw=180, clip='m_idle_neutral_01', name='man', role='pedhero', offset=0, hair=True, blink=4):
    ch = person(coll, role, name, xy, yaw, clip=clip, f_len=F, z=0.0, offset=offset); ch.blinks(1, F, seed=blink); chars.append(ch); LED.add(name); big_face(ch); hu.upgrade(ch, hair=hair, sub=1, scalp=True, stubble=0.0, col=(.012, .009, .008)); return ch


def act(ch, f, ramp=4, **k):
    k = {a: v * (2.1 if a.startswith('EyeWide') else 1.8 if a.startswith('BrowOuterUp') else 1.5 if a in ('BrowInnerUp', 'MouthSmile') else 1.0) for a, v in k.items()}; _act(ch, f, ramp=ramp, **k)


from fail_base import _act
_rs = FB.render_shot
def render_shot(sc, cam, name, n, A_):
    """frame 1 opens its shutter on the pose, the last one closes on it, the others are centred"""
    sc.cycles.use_light_tree = True
    if 'one' in A_ or 'probe' in A_:
        if A_.get('pq', '').startswith('0.0'): sc.render.motion_blur_position = 'START'
        return _rs(sc, cam, name, n, A_)
    import time
    sc.render.motion_blur_position = 'START'; _rs(sc, cam, name, 1, A_); sc.render.motion_blur_position = 'CENTER'; d = os.path.join(A_['out'], name)
    for f in range(2, n + 1):
        p = os.path.join(d, '%04d.jpg' % f)
        if os.path.exists(p): continue
        if f == n: sc.render.motion_blur_position = 'END'
        t = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FR', f, round(time.time() - t, 1), flush=True)
FB.render_shot = render_shot
