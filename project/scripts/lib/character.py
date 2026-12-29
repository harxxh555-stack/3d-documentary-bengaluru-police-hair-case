"""3dhub character system.

Builds a skinned human: organic metaball body -> mesh, custom smooth skin weights,
armature with IK arms/legs, modelled head (eyes, lids, brows, lips, ears, hair),
articulated fingers, shoes and clothing detail.  Animation is driven by tracks that
are baked per frame; feet use a procedural stepping solver so they stay planted.
"""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
from . import common as C

# ============================================================ skeleton layout

def joints(sp):
    H = sp.get('height', 1.70) / 1.70
    sw, hw = sp.get('shoulder', 1.0), sp.get('hip', 1.0)
    z = lambda v: v * H
    J = {
        'pelvis': (0, 0.0, z(0.97)), 'spine': (0, 0.0, z(1.10)), 'chest': (0, 0.0, z(1.28)),
        'neck': (0, 0.012, z(1.445)), 'head': (0, 0.0, z(1.535)), 'headtop': (0, 0.0, z(1.74)),
    }
    for s, k in (('L', 1), ('R', -1)):
        sh = Vector((k * 0.175 * sw, 0.012, z(1.41)))
        d = Vector((k * math.sin(math.radians(48)), 0, -math.cos(math.radians(48))))
        el = sh + d * 0.29 * H + Vector((0, 0.015, 0))
        wr = el + d * 0.255 * H + Vector((0, -0.015, 0))
        he = wr + d * 0.085 * H
        J['clav.' + s] = (k * 0.025, 0.0, z(1.43))
        J['shoulder.' + s] = tuple(sh)
        J['elbow.' + s] = tuple(el)
        J['wrist.' + s] = tuple(wr)
        J['handend.' + s] = tuple(he)
        x = k * 0.092 * hw
        J['hip.' + s] = (x, 0.0, z(0.925))
        J['knee.' + s] = (x * 1.02, -0.018, z(0.505))
        J['ankle.' + s] = (x * 1.02, 0.018, 0.085)
        J['toe.' + s] = (x * 1.02, -0.095, 0.022)
        J['toeend.' + s] = (x * 1.02, -0.155, 0.018)
    return {k: Vector(v) for k, v in J.items()}


BONES = [  # name, head, tail, parent, deform
    ('pelvis', 'pelvis', 'spine', None), ('spine', 'spine', 'chest', 'pelvis'),
    ('chest', 'chest', 'neck', 'spine'), ('neck', 'neck', 'head', 'chest'),
    ('head', 'head', 'headtop', 'neck'),
]
for _s in 'LR':
    BONES += [
        ('clavicle.' + _s, 'clav.' + _s, 'shoulder.' + _s, 'chest'),
        ('upperarm.' + _s, 'shoulder.' + _s, 'elbow.' + _s, 'clavicle.' + _s),
        ('forearm.' + _s, 'elbow.' + _s, 'wrist.' + _s, 'upperarm.' + _s),
        ('hand.' + _s, 'wrist.' + _s, 'handend.' + _s, 'forearm.' + _s),
        ('thigh.' + _s, 'hip.' + _s, 'knee.' + _s, 'pelvis'),
        ('shin.' + _s, 'knee.' + _s, 'ankle.' + _s, 'thigh.' + _s),
        ('foot.' + _s, 'ankle.' + _s, 'toe.' + _s, 'shin.' + _s),
        ('toe.' + _s, 'toe.' + _s, 'toeend.' + _s, 'foot.' + _s),
    ]



def bones_for(J):
    out = list(BONES)
    if 'f1a.L' in J:
        for s_ in 'LR':
            for n in range(1, 6):
                out += [('fing%da.%s' % (n, s_), 'f%da.%s' % (n, s_), 'f%db.%s' % (n, s_), 'hand.' + s_),
                        ('fing%db.%s' % (n, s_), 'f%db.%s' % (n, s_), 'f%dc.%s' % (n, s_), 'fing%da.%s' % (n, s_))]
    return out

# ============================================================ body geometry

def _mb_el(mb, kind, co, r, size=(1, 1, 1), rot=None, stiff=2.0):
    e = mb.elements.new()
    e.type = kind
    e.co = co
    e.radius = r / 0.575
    e.stiffness = stiff
    if kind in ('ELLIPSOID',):
        e.size_x, e.size_y, e.size_z = size
    if kind == 'CAPSULE':
        e.size_x = size[0]
    if rot is not None:
        e.rotation = rot
    return e


def _capsule(mb, a, b, r, stiff=2.0):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    d = b - a
    q = Vector((1, 0, 0)).rotation_difference(d.normalized())
    _mb_el(mb, 'CAPSULE', mid, r, size=(d.length / 2, 1, 1), rot=q, stiff=stiff)


def _ell(mb, co, rx, ry, rz, stiff=2.0):
    m = max(rx, ry, rz)
    _mb_el(mb, 'ELLIPSOID', co, m, size=(rx / m, ry / m, rz / m), stiff=stiff)


def build_body_mesh(sp, J, name):
    H = sp.get('height', 1.70) / 1.70
    sw, hw = sp.get('shoulder', 1.0), sp.get('hip', 1.0)
    belly = sp.get('belly', 0.0)
    fem = sp.get('sex', 'm') == 'f'
    lt = sp.get('limb', 1.0)  # limb thickness
    mb = bpy.data.metaballs.new(name + '_mb')
    mb.resolution = 0.0105
    mb.render_resolution = 0.0105
    mb.threshold = 0.6
    z = lambda v: v * H
    # torso
    _ell(mb, (0, 0.005, z(0.955)), 0.150 * hw, 0.108, 0.11)             # pelvis
    _ell(mb, (0, 0.0, z(1.09)), 0.128 * (hw if fem else sw) * (0.92 if fem else 1) + belly * 0.03,
         0.093 + belly * 0.05, 0.12)                                       # waist
    _ell(mb, (0, 0.0, z(1.27)), 0.158 * sw, 0.104 + belly * 0.02, 0.135)  # ribcage
    _ell(mb, (0, 0.012, z(1.36)), 0.18 * sw, 0.088, 0.06)              # upper chest/shoulders
    _ell(mb, (0, 0.03, z(1.405)), 0.105, 0.05, 0.045)                      # trapezius
    if belly > 0:
        _ell(mb, (0, -0.045 - belly * 0.03, z(1.06)), 0.14 + belly * 0.02, 0.10 + belly * 0.04, 0.13)
    if fem:
        for k in (1, -1):
            _ell(mb, (k * 0.062, -0.078, z(1.275)), 0.058, 0.05, 0.055)
    for k in (1, -1):
        _ell(mb, (k * 0.068 * hw, 0.055, z(0.915)), 0.08 * hw, 0.07, 0.085)  # glutes
    _capsule(mb, (0, 0.014, z(1.40)), (0, 0.004, z(1.56)), 0.062 if not fem else 0.050)  # neck
    for s, k in (('L', 1), ('R', -1)):
        sh, el, wr = J['shoulder.' + s], J['elbow.' + s], J['wrist.' + s]
        _ell(mb, sh + Vector((k * -0.005, 0, -0.01)), 0.06 * lt, 0.058 * lt, 0.062 * lt)  # deltoid
        m1 = sh.lerp(el, 0.45)
        _capsule(mb, sh.lerp(el, 0.12), m1, 0.050 * lt)
        _capsule(mb, m1, el, 0.042 * lt)
        m2 = el.lerp(wr, 0.4)
        _capsule(mb, el, m2, 0.040 * lt)
        _capsule(mb, m2, wr.lerp(el, 0.02), 0.030 * lt)
        hp, kn, an = J['hip.' + s], J['knee.' + s], J['ankle.' + s]
        t1 = hp.lerp(kn, 0.45)
        _capsule(mb, hp + Vector((k * 0.01, 0, -0.03)), t1, 0.083 * lt * (1.05 if fem else 1))
        _capsule(mb, t1, kn, 0.060 * lt)
        c1 = kn.lerp(an, 0.35) + Vector((0, 0.018, 0))
        _capsule(mb, kn, c1, 0.054 * lt)
        _capsule(mb, c1, an + Vector((0, 0, 0.03)), 0.037 * lt)
    ob = bpy.data.objects.new(name + '_mbobj', mb)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.metaballs.remove(mb)
    me.name = name + '_body'
    # light smoothing + decimate for speed
    tmp = bpy.data.objects.new('tmp', me)
    bpy.context.scene.collection.objects.link(tmp)
    sm = tmp.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.6; sm.iterations = 4
    dc = tmp.modifiers.new('dc', 'DECIMATE'); dc.ratio = 0.55
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(me)
    me2.name = name + '_body'
    for p in me2.polygons:
        p.use_smooth = True
    return me2

# ============================================================ skin weights

def _seg_dist(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    proj = a + t[:, None] * ab
    return np.linalg.norm(P - proj, axis=1), t


def compute_weights(me, J, side_tol=0.03):
    P = np.array([v.co[:] for v in me.vertices])
    names, segs = [], []
    for n, h, t, par in bones_for(J):
        names.append(n)
        segs.append((np.array(J[h][:]), np.array(J[t][:])))
    nb = len(names)
    D = np.zeros((len(P), nb)); T = np.zeros((len(P), nb))
    for i, (a, b) in enumerate(segs):
        D[:, i], T[:, i] = _seg_dist(P, a, b)
    x = P[:, 0]
    for i, n in enumerate(names):
        if n.endswith('.L'):
            D[x < -side_tol, i] = 9
        if n.endswith('.R'):
            D[x > side_tol, i] = 9
        if n == 'head':
            D[P[:, 2] < J['head'].z - 0.04, i] = 9
        if n.startswith('toe'):
            D[:, i] = 9
    W = 1.0 / np.maximum(D, 0.004) ** 5
    # keep top 3
    idx = np.argsort(-W, axis=1)
    mask = np.zeros_like(W, dtype=bool)
    rows = np.arange(len(P))[:, None]
    mask[rows, idx[:, :3]] = True
    W[~mask] = 0
    W /= W.sum(1, keepdims=True)
    # laplacian smoothing on mesh graph
    E = np.array([e.vertices[:] for e in me.edges])
    deg = np.bincount(E.ravel(), minlength=len(P)).astype(float)
    for _ in range(6):
        acc = np.zeros_like(W)
        np.add.at(acc, E[:, 0], W[E[:, 1]])
        np.add.at(acc, E[:, 1], W[E[:, 0]])
        W = 0.5 * W + 0.5 * acc / np.maximum(deg, 1)[:, None]
    W /= W.sum(1, keepdims=True)
    nearest = np.argmin(D, axis=1)
    return names, W, nearest, T


# ============================================================ armature

def build_armature(name, J):
    ad = bpy.data.armatures.new(name + '_rig')
    ad.display_type = 'STICK'
    arm = C.new_obj(name, ad)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    for n, h, t, par in bones_for(J):
        b = eb.new(n)
        b.head, b.tail = J[h], J[t]
        if par:
            b.parent = eb[par]
            b.use_connect = (n not in ('clavicle.L', 'clavicle.R', 'thigh.L', 'thigh.R', 'neck', 'upperarm.L', 'upperarm.R')
                             and not n.startswith('fing'))
        # consistent roll: Z axis points forward (-Y) for limbs, back for spine
        b.align_roll(Vector((0, -1, 0)) if abs((b.tail - b.head).normalized().y) < 0.9 else Vector((0, 0, 1)))
    for s in 'LR':
        b = eb.new('ik_hand.' + s); b.head = J['wrist.' + s]; b.tail = J['wrist.' + s] + Vector((0, 0, 0.06)); b.use_deform = False
        b = eb.new('pole_elbow.' + s); p = J['elbow.' + s] + Vector((0, 0.45, -0.05)); b.head = p; b.tail = p + Vector((0, 0, 0.05)); b.use_deform = False
        b = eb.new('pole_knee.' + s); p = J['knee.' + s] + Vector((0, -0.6, 0)); b.head = p; b.tail = p + Vector((0, 0, 0.05)); b.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return arm


def _calibrate_pole(arm, bone, target_mid_world, angles=(-90, 0, 90, 180)):
    c = arm.pose.bones[bone].constraints['IK']
    best, bd = 0, 1e9
    for a in angles:
        c.pole_angle = math.radians(a)
        bpy.context.view_layer.update()
        mid = arm.matrix_world @ arm.pose.bones[bone].head
        d = (mid - target_mid_world).length
        if d < bd:
            bd, best = d, a
    c.pole_angle = math.radians(best)
    return best


# ============================================================ head / face

def _gauss_bumps(co, feats):
    out = Vector((0, 0, 0))
    for (c, s, amp, direction) in feats:
        d2 = ((co.x - c[0]) / s[0]) ** 2 + ((co.y - c[1]) / s[1]) ** 2 + ((co.z - c[2]) / s[2]) ** 2
        out += Vector(direction) * amp * math.exp(-d2)
    return out


def build_head(sp, center, M, coll):
    """Return dict of head parts (objects, world space). center = skull centre."""
    fw = sp.get('face_w', 1.0)
    jaw = sp.get('jaw', 1.0)
    fem = sp.get('sex', 'm') == 'f'
    me = bpy.data.meshes.new('head')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=36, radius=1.0)
    rx, ry, rz = 0.081 * fw, 0.102, 0.122
    for v in bm.verts:
        d = v.co.copy()
        x, y, zz = d.x * rx, d.y * ry, d.z * rz
        # jaw taper + chin
        if d.z < 0:
            k = (-d.z) ** 1.6
            x *= 1 - 0.34 * k * (1.15 - 0.3 * jaw)
            if d.y > 0:
                y *= 1 - 0.30 * k  # back of jaw tucked
            else:
                y *= 1 - 0.10 * k
        if d.z < -0.55:
            zz *= 0.97
        # occipital
        if d.y > 0 and d.z > -0.2:
            y *= 1.06
        # flatten face plane
        if d.y < -0.55:
            y *= 0.93 + 0.07 * (1 - min(1, (-d.y - 0.55) / 0.45))
        v.co = Vector((x, y, zz))
    fy = -ry * 0.93
    feats = [
        ((0, fy, -0.012), (0.011, 0.03, 0.026), 0.022 * sp.get('nose', 1.0), (0, -1, 0)),   # nose bridge/tip
        ((0, fy - 0.01, -0.03), (0.016, 0.03, 0.012), 0.010, (0, -1, 0)),                     # nose wings
        ((0, fy, 0.032), (0.045, 0.03, 0.012), 0.006 if fem else 0.010, (0, -1, 0)),          # brow ridge
        ((0.031, fy, 0.012), (0.016, 0.03, 0.013), -0.011, (0, -1, 0)),                       # eye socket L
        ((-0.031, fy, 0.012), (0.016, 0.03, 0.013), -0.011, (0, -1, 0)),
        ((0.048, fy + 0.02, -0.012), (0.02, 0.03, 0.02), 0.006, (0.4, -1, 0)),                # cheekbones
        ((-0.048, fy + 0.02, -0.012), (0.02, 0.03, 0.02), 0.006, (-0.4, -1, 0)),
        ((0, fy + 0.01, -0.098), (0.022, 0.03, 0.016), 0.010 * jaw, (0, -1, -0.3)),          # chin
        ((0, fy, -0.056), (0.022, 0.03, 0.01), 0.004, (0, -1, 0)),                            # lips mound
    ]
    for v in bm.verts:
        v.co += _gauss_bumps(v.co, feats)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    head = C.new_obj(sp['name'] + '_head', me, coll)
    head.location = center
    C.assign(head, M['skin'])
    sd = head.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    parts = {'head': head}
    bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get()) if False else None
    # front surface y at given x,z (ray cast on base mesh in local space)
    bm2 = bmesh.new(); bm2.from_mesh(me); bvh = BVHTree.FromBMesh(bm2)

    def front(x, zz):
        hit = bvh.ray_cast(Vector((x, -0.5, zz)), Vector((0, 1, 0)))
        return hit[0].y if hit[0] else -ry

    eye_z, eye_x = 0.010, 0.031
    er = 0.0124
    for s, k in (('L', 1), ('R', -1)):
        ex = k * eye_x
        fyy = front(ex, eye_z)
        ec = center + Vector((ex, fyy + er * 0.55, eye_z))
        piv = bpy.data.objects.new(sp['name'] + '_eye.' + s, None)
        coll.objects.link(piv); piv.location = ec; piv.empty_display_size = 0.01
        bpy.context.view_layer.update()
        ball = C.sphere('eyeball', er, ec, M['eyewhite'], coll, seg=20, rings=12)
        iris = C.sphere('iris', er * 0.52, ec + Vector((0, -er * 0.93, 0)), M['iris'], coll, scale=(1, 0.28, 1), seg=16, rings=8)
        pup = C.sphere('pupil', er * 0.24, ec + Vector((0, -er * 1.0, 0)), M['pupil'], coll, scale=(1, 0.25, 1), seg=12, rings=6)
        cor = C.sphere('cornea', er * 1.03, ec, M['cornea'], coll, seg=20, rings=12)
        for o in (ball, iris, pup, cor):
            o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
        # eyelids: upper lid shell (skin) pivots about eye centre
        lid = _lid(sp['name'] + '_lid.' + s, ec, er * 1.12, M['skin'], coll, upper=True)
        low = _lid(sp['name'] + '_lowlid.' + s, ec, er * 1.10, M['skin'], coll, upper=False)
        lash = _lid('lash', ec, er * 1.15, M['lash'], coll, upper=True, band=True)
        bpy.context.view_layer.update()
        lash.parent = lid; lash.matrix_parent_inverse = lid.matrix_world.inverted()
        parts['eye.' + s] = piv; parts['lid.' + s] = lid; parts['lowlid.' + s] = low
        # brows
        bz = 0.034
        bw = C.sphere(sp['name'] + '_brow.' + s, 1, center + Vector((k * 0.034, front(k * 0.034, bz) - 0.002, bz)), M['hair'], coll,
                      scale=(0.020, 0.005, 0.0042 if not fem else 0.0032), seg=12, rings=6)
        bw.rotation_euler = (0, k * math.radians(-6), 0)
        parts['brow.' + s] = bw
        # ears
        ear = C.sphere('ear', 1, center + Vector((k * rx * 0.97, 0.008, -0.005)), M['skin'], coll, scale=(0.010, 0.024, 0.032), seg=14, rings=10)
        ear.rotation_euler = (0, 0, k * math.radians(-18))
    # lips + mouth
    lz = -0.056
    ly = front(0, lz)
    ul = C.sphere(sp['name'] + '_ulip', 1, center + Vector((0, ly + 0.003, lz + 0.006)), M['lip'], coll, scale=(0.022, 0.007, 0.0055), seg=16, rings=8)
    ll = C.sphere(sp['name'] + '_llip', 1, center + Vector((0, ly + 0.004, lz - 0.0065)), M['lip'], coll, scale=(0.020, 0.0075, 0.0065), seg=16, rings=8)
    mo = C.sphere(sp['name'] + '_mouth', 1, center + Vector((0, ly + 0.006, lz)), M['mouth'], coll, scale=(0.016, 0.004, 0.0012), seg=14, rings=8)
    parts.update(ulip=ul, llip=ll, mouth=mo)
    # nostrils shading
    for k in (1, -1):
        C.sphere('nostril', 1, center + Vector((k * 0.008, front(k * 0.008, -0.036) + 0.004, -0.036)), M['mouth'], coll, scale=(0.0035, 0.003, 0.002), seg=8, rings=6)
    # facial hair
    if sp.get('moustache'):
        mz = -0.046
        must = C.sphere('moustache', 1, center + Vector((0, front(0, mz) - 0.001, mz)), M['hair'], coll, scale=(0.026, 0.008, 0.0065), seg=16, rings=8)
        must.rotation_euler = (math.radians(-10), 0, 0)
    if sp.get('stubble'):
        st = C.sphere('stubble', 1, center + Vector((0, 0.004, -0.045)), M['stubble'], coll, scale=(rx * 0.93, ry * 0.95, 0.07), seg=32, rings=16)
    _hair(sp, center, rx, ry, rz, M, coll, parts)
    return parts


def _lid(name, c, r, m, coll, upper=True, band=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    kill = []
    for v in bm.verts:
        if upper:
            keep = v.co.z > r * (0.50 if not band else 0.44) and v.co.y < r * 0.3
            if band:
                keep = keep and v.co.z < r * 0.60
        else:
            keep = v.co.z < -r * 0.68 and v.co.y < r * 0.3
        if not keep:
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = C.new_obj(name, me, coll)
    o.location = c
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.0012
    C.assign(o, m)
    return o


def _hair(sp, c, rx, ry, rz, M, coll, parts):
    style = sp.get('hair', 'short')
    me = bpy.data.meshes.new('hair')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=28, radius=1.0)
    vol = {'bun': 1.07, 'short': 1.045, 'neat': 1.06, 'receding': 1.035}[style]
    kill = []
    for v in bm.verts:
        d = v.co.copy()
        # hairline: front higher, sides above ears, back to nape
        front = -d.y
        if style == 'receding':
            line = 0.55 - 0.15 * max(0, front)
        else:
            line = 0.25 + 0.30 * max(0, front) ** 1.5 - (0.45 if d.y > 0.2 else 0)
        if style == 'bun':
            line = 0.18 + 0.28 * max(0, front) ** 1.4 - (0.62 if d.y > 0.1 else 0) - 0.15 * abs(d.x)
        if d.z < line - 0.25 * (abs(d.x) > 0.85) * (style == 'bun'):
            kill.append(v)
            continue
        top = 1.0 + (0.06 if style == 'neat' else 0.0) * max(0, d.z) * max(0, -d.y + 0.3)
        v.co = Vector((d.x * rx * vol, d.y * ry * vol, d.z * rz * vol * top))
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    h = C.new_obj(sp['name'] + '_hair', me, coll)
    h.location = c + Vector((0, 0.004, 0.004))
    sol = h.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.006; sol.offset = -1
    sd = h.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    C.assign(h, M['hairmat'])
    parts['hair'] = h
    if style == 'bun':
        b = C.sphere(sp['name'] + '_bun', 1, c + Vector((0, ry * 1.02, -0.02)), M['hairmat'], coll, scale=(0.040, 0.034, 0.036))
        tie = C.sphere('hairtie', 1, c + Vector((0, ry * 0.93, -0.018)), M['tie_band'], coll, scale=(0.024, 0.012, 0.022))
        parts['bun'] = b

# ============================================================ hands / feet / clothing parts

def _hand(name, arm, side, J, M, coll, glove=None):
    """Palm + 5 articulated fingers built in hand-bone space; returns finger list."""
    k = 1 if side == 'L' else -1
    bone = arm.data.bones['hand.' + side]
    BM = arm.matrix_world @ bone.matrix_local  # x: across palm, y: along, z: forward/back
    parts = []
    m = M.get('glove') if glove else M['skin']
    palm = C.sphere(name + '_palm.' + side, 1, (0, 0, 0), m, coll, scale=(0.040, 0.050, 0.014))
    palm.matrix_world = BM @ Matrix.Translation((0, 0.045, 0))
    palm.matrix_world = palm.matrix_world @ Matrix.Diagonal((0.040, 0.050, 0.014, 1))
    parts.append(palm)
    fingers = []
    for i, (fx, L) in enumerate(((-0.026, 0.040), (-0.009, 0.046), (0.008, 0.044), (0.024, 0.036))):
        piv = bpy.data.objects.new(f'{name}_f{i}.{side}', None); coll.objects.link(piv)
        piv.empty_display_size = 0.005
        piv.matrix_world = BM @ Matrix.Translation((fx * 0.95, 0.088, 0))
        seg = C.sphere('fing', 1, (0, 0, 0), m, coll, scale=(0.0085, L / 2, 0.0085))
        seg.matrix_world = piv.matrix_world @ Matrix.Translation((0, L / 2, 0)) @ Matrix.Diagonal((0.0085, L / 2, 0.0085, 1))
        seg.parent = piv; seg.matrix_parent_inverse = piv.matrix_world.inverted()
        fingers.append(piv); parts.append(piv)
    # thumb
    piv = bpy.data.objects.new(f'{name}_thumb.{side}', None); coll.objects.link(piv)
    piv.matrix_world = BM @ Matrix.Translation((-0.034, 0.020, 0.010)) @ Matrix.Rotation(math.radians(38), 4, 'Z')
    seg = C.sphere('thumb', 1, (0, 0, 0), m, coll, scale=(0.010, 0.026, 0.010))
    seg.matrix_world = piv.matrix_world @ Matrix.Translation((0, 0.026, 0)) @ Matrix.Diagonal((0.010, 0.026, 0.010, 1))
    seg.parent = piv; seg.matrix_parent_inverse = piv.matrix_world.inverted()
    parts.append(piv)
    bpy.context.view_layer.update()
    for o in parts:
        mw = o.matrix_world.copy()
        o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'hand.' + side
        bpy.context.view_layer.update()
        o.matrix_world = mw
    return fingers, piv


def _rigid(obj, arm, bone):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = arm; obj.parent_type = 'BONE'; obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def _shoe(name, J, side, M, coll, kind):
    an, toe = J['ankle.' + side], J['toeend.' + side]
    objs = []
    if kind == 'slide':
        foot = C.sphere(name + '_foot', 1, (an.x, -0.045, 0.040), M['skin'], coll, scale=(0.040, 0.115, 0.032))
        sole = C.box(name + '_sole', (0.085, 0.25, 0.022), (an.x, -0.045, 0.011), M['slide'], coll, bevel=0.008)
        strap = C.box(name + '_strap', (0.092, 0.075, 0.03), (an.x, -0.085, 0.045), M['slide'], coll, bevel=0.012)
        objs = [foot, sole, strap]
    else:
        body = C.sphere(name + '_shoe', 1, (an.x, -0.05, 0.055), M['shoe'], coll, scale=(0.050, 0.135, 0.055))
        sole = C.box(name + '_sole', (0.098, 0.275, 0.022), (an.x, -0.05, 0.011), M['sole'], coll, bevel=0.01)
        objs = [body, sole]
        if kind == 'boot':
            objs.append(C.cyl(name + '_cuff', 0.047, 0.07, (an.x, 0.012, 0.10), M['shoe'], coll))
        lace = C.box(name + '_lace', (0.04, 0.06, 0.008), (an.x, -0.075, 0.103), M['sole'], coll, rot=(math.radians(-25), 0, 0))
        objs.append(lace)
    return objs


def ring(name, center, r, thick, m, coll, rot=(0, 0, 0), scale=(1, 1, 1), h=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=1.0, segments=32)
    bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll)
    o.location = center; o.rotation_euler = rot
    o.scale = (r * scale[0], r * scale[1], 1)
    sk = o.modifiers.new('sol', 'SOLIDIFY')
    # simple band: extrude via screw
    bpy.data.objects.remove(o)
    tor = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segs, ring_n = 40, 8
    verts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        for j in range(ring_n):
            b = 2 * math.pi * j / ring_n
            rr = r + thick * math.cos(b)
            verts.append(bm.verts.new((rr * math.cos(a) * scale[0], rr * math.sin(a) * scale[1], (h + thick) * math.sin(b))))
    bm.verts.ensure_lookup_table()
    for i in range(segs):
        for j in range(ring_n):
            a = i * ring_n + j; b = i * ring_n + (j + 1) % ring_n
            c = ((i + 1) % segs) * ring_n + (j + 1) % ring_n; d = ((i + 1) % segs) * ring_n + j
            bm.faces.new((verts[a], verts[b], verts[c], verts[d]))
    bm.to_mesh(tor); bm.free()
    for p in tor.polygons:
        p.use_smooth = True
    o = C.new_obj(name, tor, coll)
    o.location = center; o.rotation_euler = rot
    C.assign(o, m)
    o['ring_r'] = r; o['ring_t'] = thick; o['ring_s'] = list(scale[:2])
    return o


# ============================================================ materials per character

def char_materials(sp):
    n = sp['name']
    sk = sp.get('skin', (0.42, 0.25, 0.16))
    M = {
        'skin': C.mat(n + '_skin', sk, rough=0.48, sss=0.25, spec=0.45, bump=0.08, bump_scale=900, noise_var=0.18),
        'lip': C.mat(n + '_lip', tuple(c * 0.75 for c in sk[:1]) + (sk[1] * 0.55, sk[2] * 0.55), rough=0.35, sss=0.2),
        'mouth': C.mat('mouth_dark', (0.05, 0.015, 0.015), rough=0.6),
        'eyewhite': C.mat('eyewhite', (0.85, 0.82, 0.78), rough=0.25, sss=0.1),
        'iris': C.mat(n + '_iris', sp.get('iris', (0.10, 0.05, 0.02)), rough=0.3),
        'pupil': C.mat('pupil', (0.01, 0.01, 0.01), rough=0.2),
        'cornea': C.mat('cornea', (1, 1, 1), rough=0.0, transmission=1.0, alpha=1.0, spec=0.9),
        'lash': C.mat('lash', (0.02, 0.015, 0.012), rough=0.6),
        'hair': C.mat(n + '_brow', sp.get('hair_col', (0.018, 0.012, 0.01)), rough=0.6),
        'hairmat': C.mat(n + '_hairmat', sp.get('hair_col', (0.018, 0.012, 0.01)), rough=0.42, sheen=0.1, bump=0.5, bump_scale=520, kind='knit', spec=0.35),
        'stubble': C.mat(n + '_stubble', (0.05, 0.035, 0.03), rough=0.8, alpha=0.35),
        'tie_band': C.mat('tie_band', (0.02, 0.02, 0.02), rough=0.5),
        'shoe': C.mat(n + '_shoe', sp.get('shoe_col', (0.10, 0.05, 0.025)), rough=0.3, coat=0.3, bump=0.05, bump_scale=200),
        'sole': C.mat('sole_dark', (0.03, 0.025, 0.02), rough=0.7),
        'slide': C.mat('slide_red', (0.55, 0.05, 0.10), rough=0.45),
    }
    if sp.get('mh', True):
        from . import mhhead
        M['skin'] = mhhead.skin_mat(n + '_mhskin', sk)
    M['stubble'].blend_method = 'BLEND' if hasattr(M['stubble'], 'blend_method') else None
    for k, v in sp.get('cloth', {}).items():
        M[k] = v
    return M


# ============================================================ the Character

class Character:
    def __init__(self, sp):
        self.sp = sp
        self.name = sp['name']
        self.coll = C.collection('CH_' + self.name)
        self.mhbody = sp.get('mh_body', True)
        if self.mhbody:
            self._build_mh(sp)
        else:
            self._build_proc(sp)
        J, M, arm = self.J, self.M, self.arm
        for k, o in list(self.face.items()):
            if o.parent is None:
                _rigid(o, arm, 'head')
        for o in self.coll.objects:
            if o.parent is None and o is not arm and o.type in ('MESH', 'EMPTY') and o is not self.body:
                _rigid(o, arm, 'head')
        self._eye_rest = {}
        for s in 'LR':
            piv = self.face['eye.' + s]
            piv.rotation_mode = 'QUATERNION'
            bpy.context.view_layer.update()
            piv.matrix_world = piv.matrix_world  # refresh basis
            self._eye_rest[s] = piv.rotation_quaternion.copy()
        self.fingers, self.thumbs = {}, {}
        for s in 'LR':
            if not self.mhbody:
                self.fingers[s], self.thumbs[s] = _hand(self.name, arm, s, J, M, self.coll, glove=sp.get('glove'))
            for o in _shoe(self.name + '_' + s, J, s, M, self.coll, sp.get('shoes', 'shoe')):
                if self.mhbody and o.name.startswith(self.name + '_' + s + '_foot'):
                    bpy.data.objects.remove(o); continue
                _rigid(o, arm, 'foot.' + s)
        # extra clothing details supplied by spec: list of (builder) -> (obj, bone)
        for fn in sp.get('extras', []):
            for o, bone in fn(self):
                if o.parent is None:
                    if self.mhbody and 'ring_r' in o.keys():
                        self._fit_ring(o)
                    elif self.mhbody and bone != 'head' and o.type == 'MESH':
                        self._snap_detail(o)
                    _rigid(o, arm, bone)
        # IK setup
        self.ctrl = {}
        for s in 'LR':
            pb = arm.pose.bones['forearm.' + s]
            c = pb.constraints.new('IK'); c.target = arm; c.subtarget = 'ik_hand.' + s
            c.pole_target = arm; c.pole_subtarget = 'pole_elbow.' + s; c.chain_count = 2
            _calibrate_pole(arm, 'forearm.' + s, arm.matrix_world @ J['elbow.' + s])
            # feet: world-space empties
            fe = bpy.data.objects.new(self.name + '_foot.' + s, None); self.coll.objects.link(fe)
            fe.empty_display_size = 0.05; fe.location = J['ankle.' + s]
            te = bpy.data.objects.new(self.name + '_toe.' + s, None); self.coll.objects.link(te)
            te.location = J['toe.' + s]; bpy.context.view_layer.update(); te.parent = fe; te.matrix_parent_inverse = fe.matrix_world.inverted()
            fe.rotation_mode = 'XYZ'
            pb = arm.pose.bones['shin.' + s]
            c = pb.constraints.new('IK'); c.target = fe; c.pole_target = arm
            c.pole_subtarget = 'pole_knee.' + s; c.chain_count = 2
            _calibrate_pole(arm, 'shin.' + s, arm.matrix_world @ J['knee.' + s])
            pf = arm.pose.bones['foot.' + s]
            dt = pf.constraints.new('DAMPED_TRACK'); dt.target = te; dt.track_axis = 'TRACK_Y'
            self.ctrl['foot.' + s] = fe
        # hide helper display
        self.body.select_set(False)
        self.tracks = {}
        self.rest_hand = {s: J['wrist.' + s].copy() for s in 'LR'}
        self.rng = random.Random(hash(self.name) & 0xffff)

    def _inflate_clothes(self, me, names, nearest, T):
        """Give painted-on garments thickness and drape: offset clothed skin along normals, smooth body detail
        under fabric and flare trouser legs / robes. Applied identically to every shape key."""
        TH = {'sweater': 0.011, 'shorts': 0.013, 'shirt': 0.008, 'trouser': 0.012, 'suit': 0.013, 'robe': 0.022}
        FL = {'trouser': 0.020, 'suit': 0.018, 'robe': 0.060, 'shorts': 0.022}
        nv = len(me.vertices)
        th = np.zeros(nv); fl = np.zeros(nv); cloth = np.zeros(nv)
        inv = {}
        for k_, m_ in self.M.items():
            inv.setdefault(m_.name, k_)
        for f in me.polygons:
            key = inv.get(me.materials[f.material_index].name, '')
            key = 'trouser' if key.startswith('trouser') else key
            if key in TH:
                for vi in f.vertices:
                    th[vi] = max(th[vi], TH[key]); fl[vi] = max(fl[vi], FL.get(key, 0)); cloth[vi] = 1
        E = np.array([e.vertices[:] for e in me.edges])
        deg = np.bincount(E.ravel(), minlength=nv).astype(float)

        def lap(a, it, k=0.5):
            for _ in range(it):
                acc = np.zeros_like(a)
                np.add.at(acc, E[:, 0], a[E[:, 1]]); np.add.at(acc, E[:, 1], a[E[:, 0]])
                a = a + k * (acc / np.maximum(deg, 1)[..., None] if a.ndim > 1 else acc / np.maximum(deg, 1)) - k * a
            return a
        th = lap(th, 4); fl = lap(fl, 4); cm = lap(cloth, 3)
        # flare grows down the leg: shin bones fully, thighs partly
        nb = np.array(names)[nearest]
        Tn = T[np.arange(nv), nearest]
        legf = np.where(np.char.startswith(nb.astype(str), 'shin'), 0.5 + 0.5 * Tn,
                        np.where(np.char.startswith(nb.astype(str), 'thigh'), 0.5 * Tn, 0.0))
        P0 = np.array([v.co[:] for v in me.vertices])
        N = np.array([v.normal[:] for v in me.vertices])
        Ps = lap(P0.copy(), 12)
        delta = (Ps - P0) * cm[:, None] * 0.85 + N * (th + fl * legf)[:, None]
        delta[cm < 0.02] = 0
        keys = me.shape_keys.key_blocks if me.shape_keys else []
        for kb in keys:
            co = np.zeros(nv * 3, np.float32); kb.data.foreach_get('co', co)
            kb.data.foreach_set('co', (co.reshape(-1, 3) + delta).astype(np.float32).ravel())
        co = np.zeros(nv * 3, np.float32); me.vertices.foreach_get('co', co)
        me.vertices.foreach_set('co', (co.reshape(-1, 3) + delta).astype(np.float32).ravel())
        me.update()

    def _snap_detail(self, o):
        """Seat a small garment detail (pocket, strap, badge, button) on the body surface."""
        bpy.context.view_layer.update()
        if not hasattr(self, '_restN'):
            self._restP = np.array([v.co[:] for v in self.body.data.vertices])
            self._restN = np.array([v.normal[:] for v in self.body.data.vertices])
        c = np.array(o.matrix_world.translation[:])
        d = np.linalg.norm(self._restP - c, axis=1)
        i = int(np.argmin(d))
        if d[i] > 0.12:
            return
        n = Vector(self._restN[i].tolist()).normalized()
        dims = list(o.dimensions)
        ax = dims.index(min(dims))
        R = o.matrix_world.to_3x3().normalized()
        cur = R.col[ax].normalized()
        if cur.dot(n) < 0:
            cur = -cur
        q = cur.rotation_difference(n)
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = q @ o.matrix_world.to_quaternion()
        half = min(dims) * 0.5
        o.location = Vector((self._restP[i] + np.array(n[:]) * (half + 0.001)).tolist())

    def _fit_ring(self, o):
        """Resize/re-centre a clothing ring (cuff, hem, belt, collar) to the body cross-section it sits on."""
        bpy.context.view_layer.update()
        if not hasattr(self, '_restP'):
            self._restP = np.array([v.co[:] for v in self.body.data.vertices])
        P = self._restP
        mw = o.matrix_world
        R = mw.to_3x3().normalized()
        ax, u, v = np.array(R.col[2][:]), np.array(R.col[0][:]), np.array(R.col[1][:])
        ctr = np.array(mw.translation[:])
        if o.name.split('.')[0] in ('neckrib', 'collar', 'shirtcollar'):   # sit exactly on the painted neckline
            ctr[2], ctr[1] = self._neck_edge
        r0, th = o['ring_r'], o['ring_t']
        rel = P - ctr
        h = rel @ ax
        rad = np.linalg.norm(rel - np.outer(h, ax), axis=1)
        win = 1.25 * r0 if r0 < 0.075 and abs(ctr[0]) < 0.05 else min(2.2 * r0, 0.30)
        sel = (np.abs(h) < 0.012) & (rad < win)
        if abs(ctr[0]) > 0.05:
            sel &= np.sign(P[:, 0]) == np.sign(ctr[0])
        if sel.sum() < 8:
            return
        pu, pv = rel[sel] @ u, rel[sel] @ v
        u0, u1 = np.percentile(pu, [3, 97]); v0, v1 = np.percentile(pv, [3, 97])
        cu, cv = (u1 + u0) / 2, (v1 + v0) / 2
        ru, rv = (u1 - u0) / 2, (v1 - v0) / 2
        sx, sy = o['ring_s']
        o.location = Vector((ctr + u * cu + v * cv).tolist())
        o.scale = ((ru + th * 0.5) / (r0 * sx), (rv + th * 0.5) / (r0 * sy), 1)

    def _build_mh(self, sp):
        """MakeHuman full body (CC0): realistic male/female anatomy, skinned to this rig incl. finger bones."""
        from . import mhhead
        fr = mhhead.frame(sp)
        self.J = J = fr['J']
        M = self.M = char_materials(sp)
        self.hc = fr['hc']
        self.mh = True
        self.face = mhhead.build(sp, Vector((0, 0, 0)), M, self.coll, fr=fr)
        body = self.body = self.face.pop('head')
        self.face['head'] = body
        me = body.data
        names, W, nearest, T = compute_weights(me, J)
        # the whole skull/face follows the head bone rigidly (eyes, hair and caps are rigid to it too)
        Pb = mhhead.LAST[sp['name']]['Pb']
        yh = np.interp(Pb[:, 2], [-0.6, 0.4, 1.0, 1.6], [6.72, 6.45, 6.12, 6.02])
        wh = mhhead._smooth(Pb[:, 1] - yh, -0.06, 0.10) * (np.abs(Pb[:, 0]) < 1.0)
        hi = names.index('head')
        W = W * (1 - wh)[:, None]; W[:, hi] += wh
        nearest = np.where(wh > 0.5, hi, nearest)
        rule = sp['rule']
        slots = [m_.name for m_ in me.materials]
        for f in me.polygons:
            if f.material_index != 0:
                continue
            vs = list(f.vertices)
            b = names[np.bincount(nearest[vs], minlength=len(names)).argmax()]
            if b.startswith('fing'):
                b = 'hand.' + b[-1]
            bi = names.index(b)
            t = float(np.mean(T[vs, bi]))
            key = rule(b, t, f.center)
            nz_ = J['neck'].z - 0.028 + (0.022 if f.center.y > J['neck'].y else 0.0)
            if b in ('neck', 'head') or (b in ('chest', 'clavicle.L', 'clavicle.R') and f.center.z > nz_ - 0.02):
                near = math.hypot(f.center.x - J['neck'].x, f.center.y - J['neck'].y) < 0.060
                key = 'skin' if (f.center.z > nz_ and (near or b == 'head' or f.center.z > nz_ + 0.035)) else rule('chest', t, f.center)
            if key == 'skin':
                continue
            mat = M[key]
            if mat.name not in slots:
                me.materials.append(mat); slots.append(mat.name)
            f.material_index = slots.index(mat.name)
        # neckline height = where skin meets garment around the neck (used to seat collar/rib rings)
        skin_v, cloth_v = set(), set()
        for f in me.polygons:
            (skin_v if f.material_index == 0 else cloth_v).update(f.vertices) if f.material_index in (0,) or me.materials[f.material_index].name not in ('mh_lash', 'teeth', 'mouth_inner') else None
        bnd = [i for i in (skin_v & cloth_v)
               if math.hypot(me.vertices[i].co.x - J['neck'].x, me.vertices[i].co.y - J['neck'].y) < 0.11
               and abs(me.vertices[i].co.z - J['neck'].z) < 0.12]
        self._neck_edge = (float(np.median([me.vertices[i].co.z for i in bnd])) if bnd else J['neck'].z - 0.03,
                           float(np.median([me.vertices[i].co.y for i in bnd])) if bnd else J['neck'].y)
        self._inflate_clothes(me, names, nearest, T)
        self.arm = arm = build_armature(self.name, J)
        for coll in arm.users_collection:
            coll.objects.unlink(arm)
        self.coll.objects.link(arm)
        for i, n in enumerate(names):
            vg = body.vertex_groups.new(name=n)
            nz = np.nonzero(W[:, i] > 0.002)[0]
            for vi in nz:
                vg.add([int(vi)], float(W[vi, i]), 'REPLACE')
        md = body.modifiers.new('arm', 'ARMATURE'); md.object = arm
        body.modifiers.move(len(body.modifiers) - 1, 0)
        body.parent = arm
        # finger curl axes (rotate each finger toward its natural bend)
        self.finger_bones = {}
        for s_ in 'LR':
            lst = []
            for n in range(1, 6):
                a_, b_, c_ = J['f%da.%s' % (n, s_)], J['f%db.%s' % (n, s_)], J['f%dc.%s' % (n, s_)]
                d1 = (b_ - a_).normalized(); d2 = (c_ - b_)
                bend = d2 - d1 * d2.dot(d1)
                if bend.length < 1e-4:
                    bend = Vector((0, 1, 0))
                ax = d1.cross(bend.normalized()).normalized()
                for seg, mx in (('a', 30 if n == 1 else 62 + 3 * n), ('b', 35 if n == 1 else 85)):
                    bn = 'fing%d%s.%s' % (n, seg, s_)
                    loc_ax = (arm.data.bones[bn].matrix_local.to_3x3().inverted() @ ax).normalized()
                    lst.append((bn, loc_ax, mx))
            self.finger_bones[s_] = lst

    def _build_proc(self, sp):
        self.J = J = joints(sp)
        M = self.M = char_materials(sp)
        # body
        me = build_body_mesh(sp, J, self.name)
        if 'hem_z' in sp:  # clean straight garment seam: cut the mesh along the hem plane
            bm = bmesh.new(); bm.from_mesh(me)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, sp['hem_z']), plane_no=(0, 0, 1))
            bm.to_mesh(me); bm.free()
        if sp.get('mh', True):  # the MakeHuman head replaces the procedural head; keep a short overlap below its neck
            hs = sp.get('head_scale', 0.96)
            from . import mhhead
            zcut = J['head'].z + 0.064 * sp.get('height', 1.7) / 1.7 + (mhhead.NECK_CUT - 8.49) * 0.1 * hs + 0.122 * hs / 0.96 + 0.012
            self.collar_z = min(J['neck'].z - 0.012, zcut - 0.006)
            bm = bmesh.new(); bm.from_mesh(me)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, self.collar_z), plane_no=(0, 0, 1))
            nk = J['neck']
            kill = [f for f in bm.faces if min(v.co.z for v in f.verts) > zcut and
                    math.hypot(f.calc_center_median().x - nk.x, f.calc_center_median().y - nk.y) < 0.085]
            bmesh.ops.delete(bm, geom=kill, context='FACES')
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
            bm.to_mesh(me); bm.free()
        names, W, nearest, T = compute_weights(me, J)
        # clothing material by region
        rule = sp['rule']
        mats = []
        for f in me.polygons:
            vs = list(f.vertices)
            b = names[np.bincount(nearest[vs], minlength=len(names)).argmax()]
            bi = names.index(b)
            t = float(np.mean(T[vs, bi]))
            key = rule(b, t, f.center)
            if getattr(self, 'collar_z', None) is not None and b in ('neck', 'head'):
                key = 'skin' if f.center.z > self.collar_z else rule('chest', t, f.center)
            if key not in mats:
                mats.append(key)
            f.material_index = mats.index(key)
        for k in mats:
            me.materials.append(M[k])
        self.body = C.new_obj(self.name + '_body', me, self.coll)
        sd = self.body.modifiers.new('sub', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
        # armature + weights
        self.arm = arm = build_armature(self.name, J)
        for coll in arm.users_collection:
            coll.objects.unlink(arm)
        self.coll.objects.link(arm)
        for i, n in enumerate(names):
            vg = self.body.vertex_groups.new(name=n)
            nz = np.nonzero(W[:, i] > 0.002)[0]
            for vi in nz:
                vg.add([int(vi)], float(W[vi, i]), 'REPLACE')
        md = self.body.modifiers.new('arm', 'ARMATURE'); md.object = arm
        self.body.modifiers.move(len(self.body.modifiers) - 1, 0)
        self.body.parent = arm
        # head
        hc = self.hc = J['head'] + Vector((0, -0.012, 0.064 * sp.get('height', 1.7) / 1.7))
        self.mh = sp.get('mh', True)
        if self.mh:
            from . import mhhead
            self.face = mhhead.build(sp, hc, M, self.coll)
        else:
            self.face = build_head(sp, hc, M, self.coll)

    # ------------------------------------------------------------ track API
    def key(self, track, frame, value, ease='inout'):
        self.tracks.setdefault(track, []).append((frame, value, ease))

    def _sample(self, track, f, default):
        ks = sorted(self.tracks.get(track, []), key=lambda k: k[0])
        if not ks:
            return default
        if f <= ks[0][0]:
            return ks[0][1]
        if f >= ks[-1][0]:
            return ks[-1][1]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]:
                t = C.ease((f - a[0]) / max(1, b[0] - a[0]), b[2])
                va, vb = a[1], b[1]
                if isinstance(va, (int, float)):
                    return va + (vb - va) * t
                return tuple(x + (y - x) * t for x, y in zip(va, vb))
        return default

    # convenient poses (armature space, character faces -Y)
    def hand_pose(self, side, name):
        k = 1 if side == 'L' else -1
        H = self.sp.get('height', 1.7) / 1.7
        P = {
            'rest': (k * 0.215, 0.015, 0.875 * H),
            'hip': (k * 0.25, 0.02, 0.98 * H),
            'front_low': (k * 0.12, -0.20, 1.00 * H),
            'chest': (k * 0.10, -0.22, 1.22 * H),
            'gesture': (k * 0.22, -0.28, 1.13 * H),
            'gesture_wide': (k * 0.40, -0.20, 1.20 * H),
            'point': (k * 0.18, -0.55, 1.33 * H),
            'up': (k * 0.25, -0.18, 1.62 * H),
            'ear': (k * 0.115, -0.01, 1.58 * H),
            'head': (k * 0.07, -0.03, 1.70 * H),
            'cross': (-k * 0.05, -0.16, 1.18 * H),
            'phone': (k * 0.06, -0.26, 1.18 * H),
            'throw_back': (k * 0.28, 0.25, 1.55 * H),
            'throw_fwd': (k * 0.20, -0.55, 1.30 * H),
            'behind': (k * 0.10, 0.18, 0.98 * H),
        }
        return P[name]

    def pose_hand(self, side, frame, name_or_pos, ease='inout'):
        p = self.hand_pose(side, name_or_pos) if isinstance(name_or_pos, str) else name_or_pos
        self.key('hand.' + side, frame, tuple(p), ease)

    def walk_to(self, f0, f1, path, ease_kind='trap'):
        """Walk along world path [(x,y),...] from frame f0 to f1 with a planned gait."""
        pts = [Vector((p[0], p[1], 0)) for p in path]
        L = [0.0]
        for a, b in zip(pts, pts[1:]):
            L.append(L[-1] + (b - a).length)
        tot = L[-1]
        n = f1 - f0
        ramp = min(0.45 * C.FPS, n / 3)
        vmax = tot / (n - ramp)

        def sdist(f):
            t = f - f0
            if t <= 0: return 0.0
            if t >= n: return tot
            if t < ramp: return 0.5 * vmax * t * t / ramp
            if t > n - ramp:
                u = n - t
                return tot - 0.5 * vmax * u * u / ramp
            return 0.5 * vmax * ramp + vmax * (t - ramp)

        def at(sv):
            sv = max(0, min(tot, sv))
            for i in range(len(L) - 1):
                if L[i] <= sv <= L[i + 1] + 1e-9:
                    t = (sv - L[i]) / max(1e-6, L[i + 1] - L[i])
                    d = pts[i + 1] - pts[i]
                    return pts[i].lerp(pts[i + 1], t), math.degrees(math.atan2(d.x, -d.y))
            d = pts[-1] - pts[-2]
            return pts[-1], math.degrees(math.atan2(d.x, -d.y))
        H = self.sp.get('height', 1.7) / 1.7
        step = 0.62 * H * min(1.0, max(0.6, vmax * C.FPS / 1.3))
        self.walks = getattr(self, 'walks', [])
        self.walks.append(dict(f0=f0, f1=f1, sdist=sdist, at=at, tot=tot, step=step))
        prev = None
        self.key('heading', f0, at(0.0)[1])
        self.key('heading', f1, at(tot)[1])
        for f in range(f0, f1 + 1):
            p, hd = at(sdist(f))
            if prev is not None:
                hd = prev + (((hd - prev + 180) % 360) - 180) * 0.3
            prev = hd
            self.key('pos', f, (p.x, p.y), 'linear')
            self.key('heading_walk', f, hd, 'linear')

    def _gait_feet(self, w, f, stance):
        """Return {side: (pos, heading, pitch, lift)} for a planned walk at frame f."""
        sd, at, tot, step = w['sdist'], w['at'], w['tot'], w['step']
        s = sd(f)
        out = {}
        for side, first in (('L', step), ('R', 2 * step)):
            plants = [0.0]
            p = first
            while p < tot:
                plants.append(p); p += 2 * step
            plants.append(tot)
            res = None
            for a, b in zip(plants, plants[1:]):
                lift = min(a + 0.5 * step, b - 0.05)
                land = min(b - 0.45 * step, tot)
                if b >= tot:
                    land = tot
                    lift = min(lift, tot - 0.08)
                lift = max(lift, a)
                if s < lift:
                    res = (a, b, 0.0); break
                if s <= land:
                    u = (s - lift) / max(1e-6, land - lift)
                    res = (a, b, u); break
            if res is None:
                res = (plants[-2], plants[-1], 1.0)
            a, b, u = res
            pa, ha = at(a); pb, hb = at(b)
            if u >= 1.0 or b == a:
                pp, hh, u = (pb if u >= 1 else pa), (hb if u >= 1 else ha), (1.0 if u >= 1 else 0.0)
            e = C.ease(u, 'inout') if 0 < u < 1 else u
            if 0 < u < 1:
                pp = pa.lerp(pb, e); hh = ha + (((hb - ha + 180) % 360) - 180) * e
            elif u <= 0:
                pp, hh = pa, ha
            R = Matrix.Rotation(math.radians(hh), 3, 'Z')
            pos = pp + R @ Vector((stance[side].x, stance[side].y, 0))
            lift_h = math.sin(math.pi * u) if 0 < u < 1 else 0.0
            pos.z = lift_h * 0.09
            pitch = 0.0
            if 0 < u < 1:
                pitch = -30 * math.sin(math.pi * min(1, u * 2)) if u < 0.5 else 16 * math.sin(math.pi * (u - 0.5) * 2)
            out[side] = (pos, hh, pitch, lift_h)
        return out

    def place(self, frame, pos, heading, ease='inout'):
        self.key('pos', frame, tuple(pos[:2]), ease)
        self.key('heading', frame, heading, ease)

    # ------------------------------------------------------------ bake
    def bake(self, f0, f1, ground=0.0):
        arm = self.arm
        pb = arm.pose.bones
        rng = self.rng
        blinks = set()
        f = f0 + rng.randint(5, 40)
        while f < f1:
            blinks.add(f); f += rng.randint(55, 130)
        for b in self.tracks.get('blink', []):
            blinks.add(b[0])
        # foot stepping state
        feet = {}
        heading_prev = None
        pos_prev = None
        H = self.sp.get('height', 1.7) / 1.7
        stance = {'L': Vector((self.J['ankle.L'].x, 0.018, 0)), 'R': Vector((self.J['ankle.R'].x, 0.018, 0))}
        swing_len = 11
        for f in range(f0, f1 + 1):
            gnd = self._sample('ground', f, ground)
            pos = Vector(self._sample('pos', f, (0, 0)) + (0,))
            hw = self._sample('heading_walk', f, None)
            hd = self._sample('heading', f, 0.0)
            walking_keys = [k[0] for k in self.tracks.get('heading_walk', [])]
            if hw is not None and walking_keys and min(walking_keys) <= f <= max(walking_keys):
                # smooth heading with previous
                if heading_prev is not None:
                    dh = (hw - heading_prev + 180) % 360 - 180
                    hw = heading_prev + dh * 0.25
                hd = hw
            elif heading_prev is not None and hw is not None and walking_keys and f > max(walking_keys) and not self.tracks.get('heading'):
                hd = heading_prev
            heading_prev = hd
            vel = (pos - pos_prev) * C.FPS if pos_prev is not None else Vector((0, 0, 0))
            pos_prev = pos.copy()
            R = Matrix.Rotation(math.radians(hd), 3, 'Z')
            arm.location = (pos.x, pos.y, gnd)
            arm.rotation_euler = (0, 0, math.radians(hd))
            arm.keyframe_insert('location', frame=f)
            arm.keyframe_insert('rotation_euler', frame=f)
            # ---------------- feet
            speed = vel.length
            gw = None
            for w in getattr(self, 'walks', []):
                if w['f0'] <= f <= w['f1']:
                    gw = w
            lift = {}
            if gw is not None:
                g = self._gait_feet(gw, f, stance)
                for s_ in 'LR':
                    p, h, pitch, lh = g[s_]
                    feet[s_] = {'p': Vector((p.x, p.y, 0)), 'h': h, 'swing': None}
                    lift[s_] = lh
                    fe = self.ctrl['foot.' + s_]
                    fe.location = (p.x, p.y, p.z + 0.085 + gnd)
                    fe.rotation_euler = (math.radians(pitch), 0, math.radians(h))
                    fe.keyframe_insert('location', frame=f)
                    fe.keyframe_insert('rotation_euler', frame=f)
            else:
                for s_ in 'LR':
                    if s_ not in feet:
                        q = pos + R @ stance[s_]; q.z = 0
                        feet[s_] = {'p': q, 'h': hd, 'swing': None}
                if not any(feet[k]['swing'] for k in 'LR'):
                    errs = {}
                    for s_ in 'LR':
                        want = pos + R @ stance[s_]; want.z = 0
                        e = (feet[s_]['p'] - want).length + abs(((feet[s_]['h'] - hd + 180) % 360) - 180) / 180 * 0.35
                        errs[s_] = (e, want)
                    s_ = max(errs, key=lambda k: errs[k][0])
                    if errs[s_][0] > 0.09:
                        feet[s_]['swing'] = (f, 12, feet[s_]['p'].copy(), errs[s_][1], feet[s_]['h'], hd)
                for s_ in 'LR':
                    st = feet[s_]; pitch = 0.0
                    if st['swing']:
                        sf, dur, a_, b_, ha, hb = st['swing']
                        u = (f - sf) / dur
                        if u >= 1:
                            st['p'], st['h'], st['swing'] = b_.copy(), hb, None
                            p, h = b_.copy(), hb; lift[s_] = 0
                        else:
                            e = C.ease(u, 'inout')
                            p = a_.lerp(b_, e); p.z = math.sin(math.pi * u) * 0.05
                            h = ha + (((hb - ha + 180) % 360) - 180) * e
                            pitch = -10 * math.sin(math.pi * u)
                            lift[s_] = math.sin(math.pi * u)
                    else:
                        p, h = st['p'], st['h']; lift[s_] = 0
                    fe = self.ctrl['foot.' + s_]
                    fe.location = (p.x, p.y, p.z + 0.085 + gnd)
                    fe.rotation_euler = (math.radians(pitch), 0, math.radians(h))
                    fe.keyframe_insert('location', frame=f)
                    fe.keyframe_insert('rotation_euler', frame=f)
            # ---------------- pelvis / spine
            t = f / C.FPS
            moving = min(1.0, speed / 0.6)
            breathe = math.sin(t * 2 * math.pi / 3.6 + self.rng.random() * 0.0)
            sway = math.sin(t * 2 * math.pi / 7.0 + hash(self.name) % 7)
            bob = (-0.035 + 0.03 * max(lift['L'], lift['R'])) * moving
            crouch = self._sample('crouch', f, 0.0)
            # local foot spread drives pelvis lateral shift
            lfL = R.inverted() @ (feet['L']['p'] - pos)
            lfR = R.inverted() @ (feet['R']['p'] - pos)
            lat = (0.022 * (lift['R'] - lift['L'])) * moving + 0.012 * sway * (1 - moving)
            off = Vector(self._sample('pelvis_off', f, (0, 0, 0))) + Vector((lat, 0, bob - crouch))
            self._set_loc(pb['pelvis'], off)
            stride = (lfL.y - lfR.y)
            prot = Vector(self._sample('pelvis_rot', f, (0, 0, 0))) + Vector((0, 0, -stride * 25 * moving))
            self._set_rot(pb['pelvis'], prot)
            sp_rot = Vector(self._sample('spine_rot', f, (0, 0, 0))) + Vector((breathe * 0.8, 0, stride * 20 * moving))
            self._set_rot(pb['spine'], sp_rot + Vector((crouch * 60, 0, 0)))
            self._set_rot(pb['chest'], Vector(self._sample('chest_rot', f, (0, 0, 0))) + Vector((breathe * 1.2, 0, stride * 12 * moving)))
            self._set_rot(pb['neck'], Vector(self._sample('neck_rot', f, (0, 0, 0))))
            hn = Vector((math.sin(t * 0.9) * 1.5, math.sin(t * 0.6 + 1) * 2.0, math.sin(t * 0.7 + 2) * 1.0))
            self._set_rot(pb['head'], Vector(self._sample('head_rot', f, (0, 0, 0))) + hn * (1 - moving * 0.5))
            for b in ('pelvis', 'spine', 'chest', 'neck', 'head'):
                pb[b].keyframe_insert('location' if b == 'pelvis' else 'rotation_quaternion', frame=f)
                pb[b].keyframe_insert('rotation_quaternion', frame=f)
            # ---------------- hands
            for s in 'LR':
                k = 1 if s == 'L' else -1
                hp = Vector(self._sample('hand.' + s, f, tuple(self.hand_pose(s, 'rest'))))
                swing_amt = max(-0.2, min(0.2, (lfR.y - lfL.y) * (0.35 if s == 'L' else -0.35))) * moving
                hp += Vector((0, swing_amt, 0.03 * abs(swing_amt)))
                hp += Vector((0, 0, breathe * 0.004))
                ik = pb['ik_hand.' + s]
                self._set_loc(ik, hp - self.J['wrist.' + s])
                ik.keyframe_insert('location', frame=f)
                pe = Vector(self._sample('elbow.' + s, f, (0, 0, 0)))
                self._set_loc(pb['pole_elbow.' + s], pe)
                pb['pole_elbow.' + s].keyframe_insert('location', frame=f)
                hr = Vector(self._sample('handrot.' + s, f, (0, 0, 0)))
                self._set_rot(pb['hand.' + s], hr, local=True)
                pb['hand.' + s].keyframe_insert('rotation_quaternion', frame=f)
                curl = self._sample('grip.' + s, f, 0.25)
                if self.mhbody:
                    for bn, lax, mx in self.finger_bones[s]:
                        pb[bn].rotation_quaternion = Quaternion(lax, math.radians(curl * mx))
                        pb[bn].keyframe_insert('rotation_quaternion', frame=f)
                for i, fg in enumerate(self.fingers.get(s, [])):
                    fg.rotation_euler = (math.radians(-curl * (75 + i * 4)), 0, 0)
                    fg.keyframe_insert('rotation_euler', frame=f)
            # ---------------- face
            if self.mh:
                self._bake_face_mh(f, t, blinks)
                continue
            br = self._sample('brows', f, 0.0)  # -1 angry .. +1 raised
            for s in 'LR':
                k = 1 if s == 'L' else -1
                bo = self.face['brow.' + s]
                bo.rotation_euler = (0, k * math.radians(-6 + br * 10), 0)
                bo.keyframe_insert('rotation_euler', frame=f)
                # blink
                bl = 0.0
                for bf in blinks:
                    if 0 <= f - bf < 6:
                        bl = math.sin(math.pi * (f - bf) / 6)
                lidbase = self._sample('lid', f, 0.0)  # 0 open, 1 closed, -0.3 wide
                lid = self.face['lid.' + s]
                lid.rotation_euler = (math.radians(-(max(bl, lidbase)) * 62 + min(0, lidbase) * -20), 0, 0)
                lid.keyframe_insert('rotation_euler', frame=f)
                # gaze
                gz = self._sample('gaze', f, (0, 0))
                ey = self.face['eye.' + s]
                ey.rotation_euler = (math.radians(gz[1]), 0, math.radians(gz[0]))
                ey.keyframe_insert('rotation_euler', frame=f)
            mo = self._sample('mouth', f, 0.0)
            talk = self._sample('talk', f, 0.0)
            if talk > 0:
                mo = max(mo, talk * (0.5 + 0.5 * math.sin(t * 17) * math.sin(t * 5.3 + 1)) ** 2)
            m = self.face['mouth']
            m.scale = (0.016 * (1 - mo * 0.15), 0.004, 0.0012 + mo * 0.009)
            m.keyframe_insert('scale', frame=f)
            ll = self.face['llip']
            if not hasattr(self, '_ll0'):
                self._ll0 = ll.location.copy()
            ll.location = self._ll0 + Vector((0, 0.0, -mo * 0.009))
            ll.keyframe_insert('location', frame=f)

    def _bake_face_mh(self, f, t, blinks):
        kb = self.face['head'].data.shape_keys.key_blocks
        br = self._sample('brows', f, 0.0)
        kb['brow_up'].value = max(0.0, br); kb['brow_down'].value = max(0.0, -br)
        kb['brow_up'].keyframe_insert('value', frame=f); kb['brow_down'].keyframe_insert('value', frame=f)
        bl = 0.0
        for bf in blinks:
            if 0 <= f - bf < 6:
                bl = math.sin(math.pi * (f - bf) / 6)
        lidbase = self._sample('lid', f, 0.0)
        gz = self._sample('gaze', f, (0, 0))
        for s in 'LR':
            k = kb['blink.' + s]
            k.value = min(1.0, max(bl, lidbase, 0.0) + 0.06 * max(0.0, gz[1]) * 0)
            k.keyframe_insert('value', frame=f)
            ey = self.face['eye.' + s]
            ey.rotation_quaternion = self._eye_rest[s] @ Euler((math.radians(gz[1]), 0, math.radians(gz[0]))).to_quaternion()
            ey.keyframe_insert('rotation_quaternion', frame=f)
        mo = self._sample('mouth', f, 0.0)
        talk = self._sample('talk', f, 0.0)
        if talk > 0:
            mo = max(mo, talk * (0.5 + 0.5 * math.sin(t * 17) * math.sin(t * 5.3 + 1)) ** 2)
        kb['jaw'].value = min(1.0, mo * 0.8)
        kb['jaw'].keyframe_insert('value', frame=f)

    def _set_loc(self, pbone, v_arm):
        R = pbone.bone.matrix_local.to_3x3()
        pbone.location = R.inverted() @ Vector(v_arm)

    def _set_rot(self, pbone, deg, local=False):
        e = Euler([math.radians(a) for a in deg], 'XYZ').to_quaternion()
        if local:
            pbone.rotation_quaternion = e
            return
        R = pbone.bone.matrix_local.to_quaternion()
        pbone.rotation_quaternion = R.inverted() @ e @ R


# ============================================================ cast specs

def _khaki(n, col=(0.47, 0.37, 0.22)):
    return C.mat(n, col, rough=0.75, sheen=0.3, bump=0.25, bump_scale=700, kind='weave', noise_var=0.15)


def _detail_police(cap=False, belly=0.0, rank_ribbon=True):
    def fn(ch):
        J, M, coll = ch.J, ch.M, ch.coll
        H = ch.sp.get('height', 1.7) / 1.7
        out = []
        belt = C.mat('police_belt', (0.24, 0.12, 0.05), rough=0.35, coat=0.3)
        brass = C.mat('brass', (0.8, 0.6, 0.25), rough=0.25, metal=1.0)
        r = 0.155 + belly * 0.04
        b = ring('belt', (0, -0.01 - belly * 0.03, 0.965 * H), r, 0.012, belt, coll, scale=(1.0, 0.78 + belly * 0.15, 1), h=0.014)
        out.append((b, 'pelvis'))
        out.append((C.box('buckle', (0.05, 0.012, 0.036), (0, -0.13 - belly * 0.07, 0.965 * H), brass, coll, bevel=0.003), 'pelvis'))
        # chest pockets + buttons + name badge
        for k in (1, -1):
            out.append((C.box('pocket', (0.075, 0.01, 0.085), (k * 0.075, -0.118 - belly * 0.012, 1.285 * H), M['shirt'], coll, bevel=0.006,
                              rot=(math.radians(6), 0, 0)), 'chest'))
            out.append((C.box('flap', (0.08, 0.014, 0.022), (k * 0.075, -0.124 - belly * 0.012, 1.325 * H), M['shirt'], coll, bevel=0.004), 'chest'))
            out.append((C.box('epaulette', (0.10, 0.045, 0.008), (k * 0.13, 0.0, 1.448 * H), M['shirt'], coll, bevel=0.004, rot=(0, k * math.radians(-12), 0)), 'clavicle.' + ('L' if k > 0 else 'R')))
            out.append((C.cyl('star', 0.008, 0.004, (k * 0.15, -0.01, 1.455 * H), brass, coll, verts=5), 'clavicle.' + ('L' if k > 0 else 'R')))
        nb = C.mat('namebadge', (0.03, 0.03, 0.05), rough=0.3)
        out.append((C.box('nametag', (0.06, 0.006, 0.014), (-0.075, -0.127 - belly * 0.012, 1.355 * H), nb, coll), 'chest'))
        for z in (1.36, 1.29, 1.20, 1.11):
            out.append((C.cyl('button', 0.0055, 0.004, (0, -0.122 - (belly * 0.05 if z < 1.2 else 0), z * H), brass, coll, rot=(math.pi / 2, 0, 0)), 'chest' if z > 1.25 else 'spine'))
        # collar
        out.append((ring('collar', (0, 0.012, 1.455 * H), 0.058, 0.010, M['shirt'], coll, scale=(1, 1, 1), h=0.012), 'neck'))
        if rank_ribbon:
            rb = C.mat('ribbon', (0.6, 0.1, 0.1), rough=0.5)
            out.append((C.box('ribbon', (0.045, 0.006, 0.010), (0.075, -0.128 - belly * 0.012, 1.352 * H), rb, coll), 'chest'))
        for s_ in 'LR':
            a_, b_ = ch.J['elbow.' + s_], ch.J['wrist.' + s_]
            cf = ring('sleeve', a_.lerp(b_, 0.25), 0.043 * ch.sp.get('limb', 1), 0.009, M['shirt'], coll, h=0.014)
            cf.rotation_euler = Vector((0, 0, 1)).rotation_difference((b_ - a_).normalized()).to_euler()
            out.append((cf, 'forearm.' + s_))
        # shoulder patch (Karnataka-style blue/red)
        patch = C.mat('patch', (0.08, 0.12, 0.35), rough=0.6)
        for s, k in (('L', 1), ('R', -1)):
            p = ch.J['shoulder.' + s].lerp(ch.J['elbow.' + s], 0.25) + Vector((k * 0.045, -0.0, 0.02))
            out.append((C.sphere('patch', 1, p, patch, coll, scale=(0.006, 0.026, 0.03)), 'upperarm.' + s))
        if cap:
            top = ch.hc
            capm = M['shirt']
            crown = C.cyl('cap_crown', 0.098, 0.06, top + Vector((0, 0.005, 0.085)), capm, coll, r2=0.105)
            band = C.cyl('cap_band', 0.097, 0.03, top + Vector((0, 0.005, 0.063)), C.mat('capband', (0.08, 0.06, 0.04), rough=0.5), coll)
            peak = C.sphere('cap_peak', 1, top + Vector((0, -0.10, 0.058)), C.mat('peak', (0.03, 0.025, 0.02), rough=0.2, coat=0.5), coll, scale=(0.07, 0.045, 0.008))
            peak.rotation_euler = (math.radians(-12), 0, 0)
            emb = C.cyl('cap_badge', 0.016, 0.005, top + Vector((0, -0.1, 0.075)), brass, coll, rot=(math.pi / 2 - 0.15, 0, 0))
            for o in (crown, band, peak, emb):
                out.append((o, 'head'))
            ch.face['hair'].hide_render = False
        return out
    return fn


def _detail_suit(ch):
    J, M, coll = ch.J, ch.M, ch.coll
    H = ch.sp.get('height', 1.7) / 1.7
    tie = C.mat('tie_grey', (0.22, 0.24, 0.27), rough=0.4, sheen=0.3, bump=0.2, bump_scale=300, kind='weave')
    out = []
    t1 = C.box('tie', (0.034, 0.008, 0.20), (0, -0.112, 1.30 * H), tie, coll, bevel=0.004, rot=(math.radians(8), 0, 0))
    t2 = C.box('tieknot', (0.024, 0.014, 0.022), (0, -0.088, 1.415 * H), tie, coll, bevel=0.005)
    out += [(t1, 'chest'), (t2, 'chest')]
    # lapels
    for k in (1, -1):
        lp = C.box('lapel', (0.05, 0.01, 0.22), (k * 0.06, -0.106, 1.33 * H), M['suit'], coll, bevel=0.004,
                   rot=(math.radians(10), 0, k * math.radians(-4)))
        lp.rotation_euler.y = k * math.radians(18)
        out.append((lp, 'chest'))
    out.append((ring('shirtcollar', (0, 0.006, 1.455 * H), 0.054, 0.009, M['shirt'], coll, h=0.012), 'neck'))
    btn = C.mat('btn', (0.02, 0.02, 0.03), rough=0.3)
    out.append((C.cyl('jbutton', 0.007, 0.004, (0, -0.11, 1.12 * H), btn, coll, rot=(math.pi / 2, 0, 0)), 'spine'))
    lan = C.mat('lanyard', (0.7, 0.05, 0.08), rough=0.5)
    out.append((C.box('idcard', (0.05, 0.004, 0.075), (0.085, -0.118, 1.22 * H), C.mat('idcard', (0.9, 0.9, 0.92), rough=0.3), coll, bevel=0.002), 'chest'))
    return out


def _detail_sweater(ch):
    J, M, coll = ch.J, ch.M, ch.coll
    H = ch.sp.get('height', 1.7) / 1.7
    out = [(ring('neckrib', (0, 0.008, 1.445 * H), 0.064, 0.009, M['sweater'], coll, h=0.016), 'neck')]
    for s in 'LR':
        w = J['wrist.' + s].lerp(J['elbow.' + s], 0.08)
        d = (J['wrist.' + s] - J['elbow.' + s]).normalized()
        cf = ring('cuff', w, 0.033, 0.008, M['sweater'], coll, h=0.01)
        cf.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
        out.append((cf, 'forearm.' + s))
        th = J['hip.' + s].lerp(J['knee.' + s], 0.33)
        d2 = (J['knee.' + s] - J['hip.' + s]).normalized()
        hm = ring('hem', th, 0.075, 0.007, M['shorts'], coll, h=0.008)
        hm.rotation_euler = Vector((0, 0, 1)).rotation_difference(d2).to_euler()
        out.append((hm, 'thigh.' + s))
    hm = ring('sweaterhem', (0, 0.01, 0.99 * H), 0.176, 0.011, M['sweater'], coll, scale=(1, 0.80, 1), h=0.014)
    out.append((hm, 'pelvis'))
    return out


def _detail_robe(ch):
    J, M, coll = ch.J, ch.M, ch.coll
    H = ch.sp.get('height', 1.7) / 1.7
    band = C.mat('bands', (0.95, 0.95, 0.95), rough=0.5)
    out = [(C.box('band', (0.035, 0.006, 0.07), (k * 0.02, -0.11, 1.40 * H), band, coll), 'chest') for k in (1, -1)]
    out.append((ring('collar', (0, 0.01, 1.45 * H), 0.058, 0.01, band, coll, h=0.01), 'neck'))
    return out


def CAST():
    skin_f = (0.50, 0.30, 0.20)
    sweater = C.mat('sweater_navy', (0.09, 0.13, 0.36), rough=0.85, sheen=0.6, bump=0.45, bump_scale=160, kind='knit', noise_var=0.2)
    shorts = C.mat('denim_light', (0.22, 0.42, 0.68), rough=0.8, bump=0.3, bump_scale=900, kind='weave', noise_var=0.3)

    def sonu_rule(b, t, c):
        if b in ('head', 'neck'):
            return 'skin'
        if b in ('chest', 'spine', 'clavicle.L', 'clavicle.R', 'upperarm.L', 'upperarm.R'):
            return 'sweater'
        if b.startswith('forearm'):
            return 'sweater' if t < 0.93 else 'skin'
        if b in ('pelvis', 'spine'):
            return 'sweater' if c.z > 0.99 * 1.6 / 1.7 else 'shorts'
        if b.startswith('thigh'):
            if c.z > 0.99 * 1.6 / 1.7:
                return 'sweater'
            return 'shorts' if t < 0.33 else 'skin'
        return 'skin'

    sonu = dict(name='Sonu', sex='f', height=1.60, hem_z=0.99 * 1.6 / 1.7, shoulder=0.86, hip=1.0, limb=0.88, skin=skin_f, face_w=0.95, jaw=0.6,
                nose=0.8, hair='long', hair_col=(0.02, 0.013, 0.01), iris=(0.09, 0.045, 0.02), shoes='slide',
                mh_mix=dict(caucasian=0.62, african=0.18, asian=0.20),
                cloth={'sweater': sweater, 'shorts': shorts}, rule=sonu_rule, extras=[_detail_sweater])

    def police_rule(b, t, c):
        if b in ('head',):
            return 'skin'
        if b == 'neck':
            return 'skin' if t > 0.25 else 'shirt'
        if b.startswith('forearm'):
            return 'shirt' if t < 0.25 else 'skin'
        if b in ('pelvis', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R'):
            return 'trouser' if not (b == 'pelvis' and c.z > 1.0) else 'shirt'
        if b.startswith('hand'):
            return 'skin'
        return 'shirt'

    narayan = dict(name='Narayanappa', sex='m', height=1.70, mh_weight=0.75, mh_mix=dict(caucasian=0.45, african=0.40, asian=0.15), shoulder=1.08, hip=1.12, belly=1.0, limb=1.12,
                   skin=(0.34, 0.19, 0.11), face_w=1.1, jaw=1.3, nose=1.2, hair='receding', hair_col=(0.04, 0.035, 0.03),
                   moustache=True, stubble=False, shoes='boot',
                   cloth={'shirt': _khaki('khaki_shirt_n'), 'trouser': _khaki('khaki_trouser_n', (0.43, 0.34, 0.2))},
                   rule=police_rule, extras=[_detail_police(cap=False, belly=1.0)])
    cop2 = dict(name='Constable', sex='m', height=1.74, mh_weight=0.2, mh_mix=dict(caucasian=0.5, african=0.3, asian=0.2), shoulder=1.0, hip=0.98, belly=0.2, limb=0.98,
                skin=(0.30, 0.17, 0.10), face_w=0.98, jaw=1.1, nose=1.0, hair='short', moustache=True, shoes='boot',
                cloth={'shirt': _khaki('khaki_shirt_c', (0.5, 0.40, 0.24)), 'trouser': _khaki('khaki_trouser_c', (0.45, 0.36, 0.21))},
                rule=police_rule, cap=True, extras=[_detail_police(cap=True, belly=0.2, rank_ribbon=False)])

    def lady_rule(b, t, c):
        return police_rule(b, t, c) if not b.startswith('forearm') else ('shirt' if t < 0.9 else 'skin')

    lady = dict(name='LadyCop', sex='f', height=1.62, shoulder=0.9, hip=1.02, limb=0.92, skin=(0.40, 0.23, 0.14),
                face_w=0.96, jaw=0.7, nose=0.85, hair='bun', shoes='boot',
                cloth={'shirt': _khaki('khaki_shirt_l', (0.49, 0.39, 0.23)), 'trouser': _khaki('khaki_trouser_l', (0.44, 0.35, 0.21))},
                rule=lady_rule, cap=True, extras=[_detail_police(cap=True, belly=0.0, rank_ribbon=False)])

    suit = C.mat('suit_navy', (0.07, 0.09, 0.17), rough=0.55, sheen=0.4, bump=0.15, bump_scale=1200, kind='weave', noise_var=0.1)
    shirt_w = C.mat('shirt_white', (0.85, 0.87, 0.9), rough=0.6, sheen=0.2)

    def suit_rule(b, t, c):
        H = 1.78 / 1.7
        if b == 'head':
            return 'skin'
        if b == 'neck':
            return 'skin' if t > 0.3 else 'shirt'
        if b.startswith('hand'):
            return 'skin'
        if b.startswith('forearm') and t > 0.95:
            return 'shirt'
        if b == 'chest' and c.y < -0.05 and abs(c.x) < 0.012 + max(0, c.z - 1.22 * H) * 0.45 and c.z > 1.22 * H:
            return 'shirt'
        if b in ('pelvis', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R'):
            return 'suit' if not (b == 'pelvis' and c.z > 1.02 * H) else 'suit'
        return 'suit'

    employee = dict(name='Employee', sex='m', height=1.78, mh_weight=0.1, mh_mix=dict(caucasian=0.6, african=0.15, asian=0.25), shoulder=1.02, hip=0.97, limb=0.97, skin=(0.42, 0.26, 0.17),
                    face_w=0.97, jaw=1.15, nose=1.0, hair='neat', hair_col=(0.015, 0.012, 0.012), shoes='shoe',
                    shoe_col=(0.02, 0.02, 0.022),
                    cloth={'suit': suit, 'shirt': shirt_w}, rule=suit_rule, extras=[_detail_suit])
    robe = C.mat('robe_black', (0.012, 0.012, 0.014), rough=0.6, sheen=0.4)

    def robe_rule(b, t, c):
        if b == 'head' or b.startswith('hand') or (b == 'neck' and t > 0.3):
            return 'skin'
        return 'robe'

    judge = dict(name='Judge', sex='m', height=1.72, mh_weight=0.45, mh_mix=dict(caucasian=0.6, african=0.2, asian=0.2), shoulder=1.04, hip=1.05, belly=0.5, limb=1.02, skin=(0.36, 0.21, 0.13),
                 face_w=1.04, jaw=1.0, hair='receding', hair_col=(0.35, 0.34, 0.33), moustache=True, shoes='shoe',
                 shoe_col=(0.02, 0.02, 0.02), cloth={'robe': robe}, rule=robe_rule, extras=[_detail_robe])
    lawyer = dict(judge, name='Lawyer', height=1.75, belly=0.0, mh_weight=0.0, mh_mix=dict(caucasian=0.55, african=0.25, asian=0.2), hair='neat', hair_col=(0.02, 0.015, 0.012), moustache=False,
                  skin=(0.45, 0.28, 0.18), face_w=0.95)
    def casual_rule(b, t, c):
        if b == 'head' or b.startswith('hand') or (b == 'neck' and t > 0.3):
            return 'skin'
        if b.startswith('forearm'):
            return 'shirt' if t < 0.15 else 'skin'
        if b in ('pelvis', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R'):
            return 'trouser' if not (b == 'pelvis' and c.z > 1.0) else 'shirt'
        return 'shirt'
    byst1 = dict(name='Bystander1', sex='m', height=1.68, shoulder=0.98, hip=0.98, limb=0.95, skin=(0.40, 0.24, 0.15),
                 face_w=0.98, jaw=1.0, hair='short', moustache=True, shoes='shoe', shoe_col=(0.25, 0.2, 0.15),
                 cloth={'shirt': C.mat('check_shirt', (0.55, 0.20, 0.18), rough=0.8, bump=0.3, bump_scale=300, kind='weave'),
                        'trouser': C.mat('grey_trouser', (0.30, 0.30, 0.32), rough=0.8, bump=0.2, bump_scale=800, kind='weave')},
                 rule=casual_rule, extras=[])
    byst2 = dict(byst1, name='Bystander2', height=1.75, skin=(0.34, 0.20, 0.12), moustache=False, hair='neat',
                 cloth={'shirt': C.mat('tee_teal', (0.15, 0.45, 0.48), rough=0.85, bump=0.2, bump_scale=600, kind='weave'),
                        'trouser': C.mat('jeans_dark', (0.12, 0.16, 0.28), rough=0.85, bump=0.3, bump_scale=900, kind='weave')})
    return dict(byst1=byst1, byst2=byst2, sonu=sonu, narayan=narayan, cop2=cop2, lady=lady, employee=employee, judge=judge, lawyer=lawyer)


# ============================================================ helpers for scene scripts
def to_local(ch, world, f):
    bpy.context.scene.frame_set(f)
    return tuple(ch.arm.matrix_world.inverted() @ Vector(world))


def key_world_hand(ch, side, f, world, ease='inout'):
    ch.key('hand.' + side, f, to_local(ch, world, f), ease)


def hold_prop(ch, obj, side='R', offset=(0.0, -0.035, 0.0), rot=(0, 0, 0)):
    """Parent prop to hand bone; offset is in bone space relative to bone tail."""
    obj.parent = ch.arm
    obj.parent_type = 'BONE'
    obj.parent_bone = 'hand.' + side
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.location = offset
    obj.rotation_euler = rot
    return obj


def facing(frm, to):
    return math.degrees(math.atan2(to[0] - frm[0], -(to[1] - frm[1])))
