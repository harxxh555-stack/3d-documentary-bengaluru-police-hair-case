"""Shared helpers for the 3dhub '13th floor' video: keyframing, the cartoon '13' plate with legs,
night hotel tower, simple pawn figurines and a procedural black cat."""
import sys, math, random
sys.path.insert(0, '/home/user/project/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
import bpy
from mathutils import Vector, Euler
from lib import common as C

OUT = '/home/user/project13/renders/frames'
FONT_B = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'


def k(o, f, loc=None, rot=None, scale=None, interp=None):
    """Key object transforms at frame f (rot in degrees)."""
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        o.keyframe_insert('scale', frame=f)
    if interp:
        set_interp(o, interp)


def set_interp(o, interp='BEZIER', easing=None):
    for fc in C.fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            if easing:
                kp.easing = easing


def empty(name, loc=(0, 0, 0), coll=None):
    e = bpy.data.objects.new(name, None)
    (coll or bpy.context.scene.collection).objects.link(e)
    e.location = loc
    return e


def parent(children, p):
    for c in children:
        c.parent = p


def emit_mat(name, col, strength=6.0):
    return C.mat(name, col, emit=col, emit_strength=strength, rough=0.4)


def text(name, body, loc, size, m, coll, rot=(90, 0, 0), extrude=0.02, align='CENTER'):
    return C.text3d(name, body, loc, size=size, m=m, coll=coll, rot=tuple(math.radians(a) for a in rot),
                    extrude=extrude, font=FONT_B, align=align)


# ------------------------------------------------------------------ cartoon number plate with legs

def plate(name, label, coll, w=1.6, h=1.0, col=(0.85, 0.06, 0.05), text_col=(1, 1, 1), eyes=True, legs=True, glow=2.5):
    """A number sign that can come alive. Root empty at the plate's bottom centre, plate faces -Y.
    Returns dict(root, body, legs=[(pivot)], eyes=[...], pupils=[...])."""
    root = empty(name, (0, 0, 0), coll)
    body = C.box(name + '_body', (w, 0.18, h), (0, 0, h / 2 + 0.0), C.mat(name + '_m', col, rough=0.35, coat=0.6,
                 emit=col, emit_strength=glow), coll, bevel=0.06)
    t = text(name + '_txt', label, (0, -0.10, h / 2), h * 0.62, emit_mat(name + '_tm', text_col, 3.0), coll, extrude=0.02)
    parts = [body, t]
    out = dict(root=root, body=body, txt=t, legs=[], eyes=[], pupils=[], arms=[])
    if eyes:
        wm = C.mat('eye_white', (0.96, 0.96, 0.96), rough=0.3, coat=0.5)
        bm = C.mat('eye_black', (0.01, 0.01, 0.01), rough=0.2, coat=0.8)
        for sx in (-1, 1):
            e = C.sphere(name + '_eye%d' % sx, w * 0.11, (sx * w * 0.17, -0.02, h + w * 0.06), wm, coll, seg=20, rings=12)
            p = C.sphere(name + '_pup%d' % sx, w * 0.055, (sx * w * 0.17, -0.12, h + w * 0.06), bm, coll, seg=16, rings=10)
            out['eyes'].append(e); out['pupils'].append(p); parts += [e, p]
    if legs:
        lm = C.mat('leg_black', (0.03, 0.03, 0.035), rough=0.5)
        sm = C.mat('shoe_white', (0.92, 0.92, 0.9), rough=0.5)
        for sx in (-1, 1):
            piv = empty(name + '_hip%d' % sx, (sx * w * 0.2, 0, 0.02), coll)
            leg = C.cyl(name + '_leg%d' % sx, 0.035, h * 0.55, (0, 0, -h * 0.275), lm, coll, verts=10)
            shoe = C.sphere(name + '_shoe%d' % sx, 0.07, (0, -0.05, -h * 0.55), sm, coll, scale=(1, 1.6, 0.7), seg=14, rings=8)
            parent([leg, shoe], piv)
            piv.parent = root
            out['legs'].append(piv)
        for sx in (-1, 1):
            piv = empty(name + '_sh%d' % sx, (sx * w * 0.5, 0, h * 0.55), coll)
            arm = C.cyl(name + '_arm%d' % sx, 0.03, h * 0.45, (sx * h * 0.2, 0, -0.05), lm, coll, verts=10, rot=(0, math.radians(sx * 70), 0))
            hand = C.sphere(name + '_hand%d' % sx, 0.06, (sx * h * 0.42, 0, -0.13), sm, coll, seg=12, rings=8)
            parent([arm, hand], piv)
            piv.parent = root
            out['arms'].append(piv)
    parent(parts, root)
    return out


def limbs_hidden(P, f0, f1):
    """Legs/arms visible only between f0 and f1 (they 'sprout')."""
    for piv in P['legs'] + P['arms']:
        for f, s in ((f0 - 1, 0.001), (f0 + 5, 1.0), (f1, 1.0), (f1 + 5, 0.001)):
            k(piv, f, scale=s)


def run_cycle(P, f0, f1, rate=4.0, amp=45, bob=0.06, base_z=0.0):
    """Swing legs/arms and bob the body each frame between f0..f1 (rate = strides per second)."""
    for f in range(f0, f1 + 1):
        ph = (f - f0) / C.FPS * rate * 2 * math.pi
        for i, piv in enumerate(P['legs']):
            k(piv, f, rot=(amp * math.sin(ph + i * math.pi), 0, 0))
        for i, piv in enumerate(P['arms']):
            k(piv, f, rot=(-amp * 0.8 * math.sin(ph + i * math.pi), 0, 0))
        P['body'].location.z = P['body'].dimensions.z / 2 + abs(math.sin(ph)) * bob
        P['body'].keyframe_insert('location', frame=f)


def blink_eyes(P, frames):
    for f in frames:
        for e in P['eyes'] + P['pupils']:
            for df, sz in ((0, 1.0), (2, 0.1), (4, 1.0)):
                e.scale = (1, 1, sz); e.keyframe_insert('scale', frame=f + df)


def look(P, f, dx=0.0, dz=0.0):
    """Move pupils inside the eyes (cartoon glance)."""
    for e, p in zip(P['eyes'], P['pupils']):
        p.location = (e.location.x + dx, e.location.y - 0.10, e.location.z + dz)
        p.keyframe_insert('location', frame=f)


# ------------------------------------------------------------------ night hotel tower

FLOOR_H = 3.2


def hotel_tower(coll, floors=18, w=18.0, d=14.0, lit_seed=3, name='HOTEL GRAND'):
    """Glass/concrete tower at origin (front face at y=-d/2). Returns dict with per-floor window lists."""
    rnd = random.Random(lit_seed)
    conc = C.mat('tw_conc', (0.62, 0.6, 0.57), rough=0.7, bump=0.2)
    dark = C.mat('tw_dark', (0.05, 0.06, 0.07), rough=0.2, metal=0.3, coat=0.6)
    warm = C.mat('win_warm', (1.0, 0.72, 0.42), emit=(1.0, 0.66, 0.36), emit_strength=1.3, rough=0.3)
    cool = C.mat('win_cool', (0.7, 0.8, 1.0), emit=(0.65, 0.78, 1.0), emit_strength=0.7, rough=0.3)
    warm2 = C.mat('win_warm2', (1.0, 0.80, 0.55), emit=(1.0, 0.80, 0.55), emit_strength=0.6, rough=0.3)
    off = C.mat('win_off', (0.04, 0.05, 0.07), rough=0.1, metal=0.2, coat=0.7)
    C.box('tw_core', (w, d, floors * FLOOR_H), (0, 0, floors * FLOOR_H / 2), dark, coll)
    wins = {}
    cols = 7
    for fl in range(floors):
        z0 = fl * FLOOR_H
        C.box('slab%d' % fl, (w + 0.5, d + 0.5, 0.35), (0, 0, z0 + 0.17), conc, coll)
        wins[fl] = []
        for c in range(cols):
            x = -w / 2 + (c + 0.5) * w / cols
            r = rnd.random()
            m = warm if r < 0.35 else (warm2 if r < 0.55 else (cool if r < 0.65 else off))
            if fl == 0:
                m = warm
            o = C.box('win_%d_%d' % (fl, c), (w / cols - 0.45, 0.12, FLOOR_H - 0.75), (x, -d / 2 - 0.02, z0 + FLOOR_H / 2 + 0.15), m, coll)
            wins[fl].append(o)
            # side face
            if c < 5:
                y = -d / 2 + (c + 0.5) * d / 5
                C.box('wins_%d_%d' % (fl, c), (0.12, d / 5 - 0.45, FLOOR_H - 0.75), (w / 2 + 0.02, y, z0 + FLOOR_H / 2 + 0.15), m, coll)
        # vertical mullions
    for c in range(cols + 1):
        x = -w / 2 + c * w / cols
        C.box('mul%d' % c, (0.22, 0.3, floors * FLOOR_H), (x, -d / 2 - 0.1, floors * FLOOR_H / 2), conc, coll)
    C.box('roof', (w + 0.8, d + 0.8, 0.6), (0, 0, floors * FLOOR_H + 0.3), conc, coll)
    sign = text('hotel_sign', name, (0, -d / 2 - 0.3, floors * FLOOR_H + 1.6), 2.2, emit_mat('sign_red', (1.0, 0.08, 0.05), 9.0), coll, extrude=0.15)
    return dict(windows=wins, mats=dict(warm=warm, cool=cool, off=off), top=floors * FLOOR_H, w=w, d=d)


def night_city(coll, seed=5):
    rnd = random.Random(seed)
    C.color_world((0.010, 0.016, 0.035), 1.0)
    road = C.mat('road', (0.05, 0.05, 0.055), rough=0.55)
    walk = C.mat('pave', (0.25, 0.25, 0.26), rough=0.8)
    C.box('ground', (400, 400, 0.1), (0, 0, -0.05), road, coll)
    C.box('pavement', (60, 6, 0.25), (0, -10.5, 0.12), walk, coll)
    bm = C.mat('bg_bld', (0.03, 0.035, 0.05), rough=0.6)
    wl = C.mat('bg_win', (1.0, 0.75, 0.45), emit=(1.0, 0.72, 0.42), emit_strength=2.5)
    for i in range(14):
        x = rnd.uniform(-90, 90); y = rnd.uniform(40, 120)
        if abs(x) < 15 and y < 50:
            continue
        h = rnd.uniform(18, 70); ww = rnd.uniform(10, 22)
        C.box('bg%d' % i, (ww, 12, h), (x, y, h / 2), bm, coll)
        for j in range(int(h // 6)):
            if rnd.random() < 0.5:
                C.box('bgw%d_%d' % (i, j), (ww * 0.5, 0.2, 1.2), (x + rnd.uniform(-ww * 0.2, ww * 0.2), y - 6.1, 3 + j * 6), wl, coll)
    moon = C.mat('moon', (1, 0.97, 0.9), emit=(1, 0.97, 0.9), emit_strength=6)
    C.sphere('moon', 6, (-70, 260, 120), moon, coll)
    C.sun(0.25, (30, 0, -160), (0.6, 0.7, 1.0), angle=2)


# ------------------------------------------------------------------ pawn figurines (survey diorama)

def pawn(name, loc, m, coll, s=0.06):
    root = empty(name, loc, coll)
    b = C.cyl(name + '_b', s * 0.45, s * 1.0, (0, 0, s * 0.5), m, coll, verts=14, r2=s * 0.3)
    hd = C.sphere(name + '_h', s * 0.32, (0, 0, s * 1.25), m, coll, seg=14, rings=8)
    parent([b, hd], root)
    return root, [b, hd]


# ------------------------------------------------------------------ black cat

def cat(coll, s=1.0):
    fur = C.mat('cat_fur', (0.015, 0.015, 0.018), rough=0.6, sheen=0.6)
    eye = C.mat('cat_eye', (1.0, 0.85, 0.1), emit=(1.0, 0.8, 0.1), emit_strength=6)
    pup = C.mat('cat_pup', (0, 0, 0), rough=0.1)
    root = empty('cat', (0, 0, 0), coll)
    body = C.sphere('cat_body', 0.16 * s, (0, 0, 0.24 * s), fur, coll, scale=(2.0, 0.85, 0.85), seg=24, rings=14)
    headp = empty('cat_headp', (0.3 * s, 0, 0.36 * s), coll)
    head = C.sphere('cat_head', 0.1 * s, (0, 0, 0), fur, coll, seg=20, rings=12)
    ears = [C.cyl('cat_ear%d' % i, 0.045 * s, 0.08 * s, (0.0, sy * 0.055 * s, 0.1 * s), fur, coll, verts=8, r2=0.002) for i, sy in enumerate((-1, 1))]
    eyes = [C.sphere('cat_eye%d' % i, 0.022 * s, (0.08 * s, sy * 0.04 * s, 0.02 * s), eye, coll, seg=12, rings=8) for i, sy in enumerate((-1, 1))]
    pups = [C.sphere('cat_pup%d' % i, 0.01 * s, (0.098 * s, sy * 0.04 * s, 0.02 * s), pup, coll, scale=(0.5, 0.5, 1.6), seg=10, rings=6) for i, sy in enumerate((-1, 1))]
    parent([head] + ears + eyes + pups, headp)
    headp.parent = root
    legs = []
    for i, (lx, ly) in enumerate(((0.18, -0.07), (0.18, 0.07), (-0.18, -0.07), (-0.18, 0.07))):
        piv = empty('cat_hip%d' % i, (lx * s, ly * s, 0.24 * s), coll)
        lg = C.cyl('cat_leg%d' % i, 0.028 * s, 0.24 * s, (0, 0, -0.12 * s), fur, coll, verts=10)
        lg.parent = piv; piv.parent = root; legs.append(piv)
    tail_p = empty('cat_tailp', (-0.3 * s, 0, 0.3 * s), coll)
    tail = C.cyl('cat_tail', 0.022 * s, 0.32 * s, (0, 0, 0.16 * s), fur, coll, verts=10, r2=0.012 * s)
    tail.parent = tail_p; tail_p.parent = root
    body.parent = root
    return dict(root=root, head=headp, legs=legs, tail=tail_p)


def cat_walk(cat_d, f0, f1, rate=1.6, amp=28):
    for f in range(f0, f1 + 1):
        ph = (f - f0) / C.FPS * rate * 2 * math.pi
        for i, piv in enumerate(cat_d['legs']):
            off = (0, math.pi, math.pi, 0)[i]
            k(piv, f, rot=(0, amp * math.sin(ph + off), 0))
        k(cat_d['tail'], f, rot=(10 * math.sin(ph * 0.5), -25 + 8 * math.sin(ph), 0))
