"""Realistic human head built from the MakeHuman hm08 base mesh (CC0 1.0, makehumancommunity/makehuman).

The head/neck part of the base mesh is morphed with MakeHuman macro targets (ethnicity mix, sex, weight),
re-scaled into the character's head frame and given shape keys for blinking, jaw/talk and brows.
Eyeballs are procedural (iris/pupil/limbal ring), skin is a procedural SSS shader with pore bump and
vertex-colour masks for lips, flush, under-eye shading, eyebrows, moustache and stubble. Scalp hair is a
fitted shell plus Cycles strand hair.
"""
import os, math
import numpy as np
import bpy
from mathutils import Vector
from . import common as C

MH = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'mh')
_BASE = None
_TGT = {}

# reference landmarks in MakeHuman units (decimetres, Y up, +Z front)
EYE_C = np.array([0.308, 7.284, 1.245])
EYE_R = 0.128
MOUTH_Y = 6.604
TMJ = np.array([0.0, 6.92, 0.30])
Z0 = 0.57          # depth centre of the skull
NECK_CUT = 5.60


def _load():
    global _BASE
    if _BASE is not None:
        return _BASE
    V, VT, F = [], [], []
    g = None
    for l in open(os.path.join(MH, 'base.obj')):
        if l.startswith('v '):
            V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '):
            VT.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '):
            g = l.split()[1]
        elif l.startswith('f '):
            tt = [t.split('/') for t in l.split()[1:]]
            F.append((g, [int(t[0]) - 1 for t in tt], [int(t[1]) - 1 if len(t) > 1 and t[1] else -1 for t in tt]))
    _BASE = (np.array(V), np.array(VT) if VT else None, F)
    return _BASE


def _target(name):
    if name not in _TGT:
        idx, d = [], []
        for l in open(os.path.join(MH, 'targets', name + '.target')):
            if l[0] == '#' or not l.strip():
                continue
            p = l.split()
            idx.append(int(p[0])); d.append([float(x) for x in p[1:4]])
        _TGT[name] = (np.array(idx, int), np.array(d))
    return _TGT[name]


def morph(sp):
    V, _, _ = _load()
    V = V.copy()
    sex = 'female' if sp.get('sex', 'm') == 'f' else 'male'
    mix = sp.get('mh_mix', dict(caucasian=0.55, african=0.25, asian=0.20))
    tot = sum(mix.values())
    for race, w in mix.items():
        i, d = _target('%s-%s-young' % (race, sex))
        V[i] += d * (w / tot)
    wt = sp.get('mh_weight', 0.0)
    if wt:
        i, d = _target(sex + '-maxweight')
        V[i] += d * wt
    # re-register the morphed head onto the base landmarks (targets also change body height)
    B = _load()[0]
    eyes = _eye_idx()
    V += (B[eyes].mean(0) - V[eyes].mean(0)) * np.array([0, 1, 1])
    return V


_EYE_IDX = None


def _eye_idx():
    global _EYE_IDX
    if _EYE_IDX is None:
        _, _, F = _load()
        _EYE_IDX = np.array(sorted({i for g, vi, _ in F if g in ('helper-l-eye', 'helper-r-eye') for i in vi}))
    return _EYE_IDX


_G = None


def groups():
    global _G
    if _G is None:
        _, _, F = _load()
        G = {}
        for g, vi, _ in F:
            G.setdefault(g, set()).update(vi)
        _G = {g: np.array(sorted(v)) for g, v in G.items()}
    return _G


_FR = {}


def frame(sp):
    """Full-body frame: morphed + leg-preposed MakeHuman mesh, metres mapping and rig joints."""
    if sp['name'] in _FR:
        return _FR[sp['name']]
    from mathutils import Vector as V3
    Vm = morph(sp)
    G = groups()
    jc = lambda g: Vm[G[g]].mean(0)
    # bring the A-pose legs closer together (rotate each leg about its hip joint in the frontal plane)
    for side, sg in (('l', 1), ('r', -1)):
        hip = jc('joint-%s-upper-leg' % side); ank = jc('joint-%s-ankle' % side)
        ang = math.atan2(abs(ank[0] - hip[0]), hip[1] - ank[1]) - math.radians(sp.get('stance', 1.5))
        w = _smooth(sg * Vm[:, 0], 0.05, 0.55) * (1 - _smooth(Vm[:, 1], hip[1] - 0.5, hip[1] + 0.6))
        phi = -sg * ang * w
        dx, dy = Vm[:, 0] - hip[0], Vm[:, 1] - hip[1]
        Vm[:, 0] = hip[0] + dx * np.cos(phi) - dy * np.sin(phi)
        Vm[:, 1] = hip[1] + dx * np.sin(phi) + dy * np.cos(phi)
    # clothed figures: smooth away anatomical detail in the groin (and nipples) so clothes read as fabric
    _, _, F = _load()
    E = set()
    for g, vi, _ in F:
        if g == 'body':
            for i in range(len(vi)):
                a_, b_ = vi[i], vi[(i + 1) % len(vi)]
                E.add((min(a_, b_), max(a_, b_)))
    E = np.array(sorted(E))
    B0 = _load()[0]
    xb, yb, zb = B0[:, 0], B0[:, 1], B0[:, 2]
    groin = np.exp(-(xb / 0.55) ** 2 - ((yb - 0.05) / 0.75) ** 2) * (zb > 0.0)
    groin += np.exp(-(xb / 0.6) ** 2 - ((yb + 0.2) / 0.8) ** 2) * (zb <= 0.0) * 0.6
    nip = np.exp(-((np.abs(xb) - 0.55) / 0.22) ** 2 - ((yb - 3.75) / 0.25) ** 2) * (zb > 0.6)
    wsm = np.clip(groin + nip, 0, 1)
    deg = np.bincount(E.ravel(), minlength=len(Vm)).astype(float)
    for _ in range(25):
        acc = np.zeros_like(Vm)
        np.add.at(acc, E[:, 0], Vm[E[:, 1]]); np.add.at(acc, E[:, 1], Vm[E[:, 0]])
        avg = acc / np.maximum(deg, 1)[:, None]
        m_ = deg > 0
        Vm[m_] += (0.5 * wsm[m_])[:, None] * (avg[m_] - Vm[m_])
    body = G['body']
    bottom = Vm[body, 1].min(); top = Vm[body, 1].max()
    k = sp.get('height', 1.7) / (top - bottom)

    def mp(Q):
        Q = np.atleast_2d(Q)
        return np.stack([Q[:, 0] * k, -Q[:, 2] * k, (Q[:, 1] - bottom) * k], 1)

    def J1(g):
        return V3(mp(jc(g))[0])
    J = {'pelvis': J1('joint-pelvis'), 'spine': J1('joint-spine-2'), 'chest': J1('joint-spine-1'),
         'neck': J1('joint-neck'), 'head': J1('joint-head'), 'headtop': J1('joint-head-2')}
    for S, sd in (('L', 'l'), ('R', 'r')):
        J['clav.' + S] = J1('joint-%s-clavicle' % sd)
        J['shoulder.' + S] = J1('joint-%s-shoulder' % sd)
        J['elbow.' + S] = J1('joint-%s-elbow' % sd)
        J['wrist.' + S] = J1('joint-%s-hand' % sd)
        J['handend.' + S] = J1('joint-%s-finger-3-1' % sd)
        J['hip.' + S] = J1('joint-%s-upper-leg' % sd)
        J['knee.' + S] = J1('joint-%s-knee' % sd)
        J['ankle.' + S] = J1('joint-%s-ankle' % sd)
        J['toe.' + S] = J1('joint-%s-toe-3-1' % sd)
        J['toeend.' + S] = J1('joint-%s-foot-2' % sd)
        for n in range(1, 6):
            J['f%da.%s' % (n, S)] = J1('joint-%s-finger-%d-1' % (sd, n))
            J['f%db.%s' % (n, S)] = J1('joint-%s-finger-%d-2' % (sd, n))
            J['f%dc.%s' % (n, S)] = J1('joint-%s-finger-%d-4' % (sd, n))
    headtop = Vm[body][Vm[body, 1] > 7.0, 1].max()
    hc = V3(mp(np.array([0, headtop, Z0]))[0]) + V3((0, 0, -0.122))
    ank_y = {sg: jc('joint-%s-ankle' % sd)[1] for sd, sg in (('l', 1), ('r', -1))}
    fr = dict(V=Vm, k=k, map=mp, J=J, hc=hc, ank_y=ank_y)
    _FR[sp['name']] = fr
    return fr


LAST = {}


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materials
def skin_mat(name, color, rough=0.46):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nd = nt.nodes; ln = nt.links
    p = nd['Principled BSDF']
    v2 = os.environ.get('SKIN_V2', '0') == '1'
    if v2:   # less orange: pull 18% toward luminance, slight cool shift
        l_ = 0.30 * color[0] + 0.59 * color[1] + 0.11 * color[2]
        color = tuple(ci * 0.82 + l_ * 0.18 for ci in color)
        color = (color[0] * 0.97, color[1], color[2] * 1.04)
    base = tuple(C.srgb(color)) + (1,)
    lipc = tuple(C.srgb((color[0] * 0.80, color[1] * 0.52, color[2] * 0.52))) + (1,)
    hairc = tuple(C.srgb((0.022, 0.016, 0.013))) + (1,)
    tc = nd.new('ShaderNodeTexCoord')
    at = nd.new('ShaderNodeAttribute'); at.attribute_name = 'facemask'
    ah = nd.new('ShaderNodeAttribute'); ah.attribute_name = 'hairmask'
    sf = nd.new('ShaderNodeSeparateColor'); ln.new(at.outputs['Color'], sf.inputs[0])
    sh = nd.new('ShaderNodeSeparateColor'); ln.new(ah.outputs['Color'], sh.inputs[0])
    # mottling
    nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 4
    ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    rmp = nd.new('ShaderNodeMapRange'); rmp.inputs[3].default_value = 0.9; rmp.inputs[4].default_value = 1.1
    ln.new(nz.outputs['Fac'], rmp.inputs[0])

    def mix(a, b, fac, blend='MIX'):
        mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend
        for src, dst in ((fac, mx.inputs['Factor']), (a, mx.inputs[6]), (b, mx.inputs[7])):
            if isinstance(src, (tuple, float, int)):
                dst.default_value = src
            else:
                ln.new(src, dst)
        return mx.outputs[2]

    c = mix(base, rmp.outputs[0], 1.0, 'MULTIPLY')
    c = mix(c, (1.04, 0.86, 0.83, 1) if v2 else (1.08, 0.78, 0.74, 1), sf.outputs[1], 'MULTIPLY')        # flush
    c = mix(c, (0.72, 0.64, 0.66, 1), sf.outputs[2], 'MULTIPLY')        # under-eye / lid shading
    c = mix(c, lipc, sf.outputs[0])                                     # lips
    # hair strokes for brows / moustache / stubble
    wv = nd.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.inputs['Scale'].default_value = 260
    wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 3
    ln.new(tc.outputs['Object'], wv.inputs['Vector'])
    strk = nd.new('ShaderNodeMapRange'); strk.inputs[1].default_value = 0.25; strk.inputs[2].default_value = 0.75
    strk.inputs[3].default_value = 0.55; strk.inputs[4].default_value = 1.0
    ln.new(wv.outputs['Fac'], strk.inputs[0])
    bm_ = nd.new('ShaderNodeMath'); bm_.operation = 'MULTIPLY'; ln.new(sh.outputs[0], bm_.inputs[0]); ln.new(strk.outputs[0], bm_.inputs[1])
    mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; ln.new(sh.outputs[1], mu.inputs[0]); ln.new(strk.outputs[0], mu.inputs[1])
    hmask = nd.new('ShaderNodeMath'); hmask.operation = 'MAXIMUM'; ln.new(bm_.outputs[0], hmask.inputs[0]); ln.new(mu.outputs[0], hmask.inputs[1])
    stb = nd.new('ShaderNodeMath'); stb.operation = 'MULTIPLY'; stb.inputs[1].default_value = 0.45; ln.new(sh.outputs[2], stb.inputs[0])
    hm2 = nd.new('ShaderNodeMath'); hm2.operation = 'MAXIMUM'; ln.new(hmask.outputs[0], hm2.inputs[0]); ln.new(stb.outputs[0], hm2.inputs[1])
    c = mix(c, hairc, hm2.outputs[0])
    ln.new(c, p.inputs['Base Color'])
    # roughness: lips glossier, hair rougher
    rr = nd.new('ShaderNodeMapRange'); rr.inputs[3].default_value = rough; rr.inputs[4].default_value = 0.30
    ln.new(sf.outputs[0], rr.inputs[0])
    rr2 = nd.new('ShaderNodeMath'); rr2.operation = 'ADD'; ln.new(rr.outputs[0], rr2.inputs[0])
    hm3 = nd.new('ShaderNodeMath'); hm3.operation = 'MULTIPLY'; hm3.inputs[1].default_value = 0.35; ln.new(hm2.outputs[0], hm3.inputs[0])
    ln.new(hm3.outputs[0], rr2.inputs[1]); ln.new(rr2.outputs[0], p.inputs['Roughness'])
    p.inputs['Subsurface Weight'].default_value = 0.35
    p.inputs['Subsurface Radius'].default_value = (1.0, 0.55, 0.35) if v2 else (1.0, 0.4, 0.22)
    p.inputs['Subsurface Scale'].default_value = 0.006
    p.inputs['Specular IOR Level'].default_value = 0.42
    # pores + fine wrinkles
    vo = nd.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1400
    ln.new(tc.outputs['Object'], vo.inputs['Vector'])
    n2 = nd.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 420; n2.inputs['Detail'].default_value = 6
    ln.new(tc.outputs['Object'], n2.inputs['Vector'])
    hsum = nd.new('ShaderNodeMath'); hsum.operation = 'ADD'; ln.new(vo.outputs['Distance'], hsum.inputs[0]); ln.new(n2.outputs['Fac'], hsum.inputs[1])
    wvm = nd.new('ShaderNodeMath'); wvm.operation = 'MULTIPLY'; ln.new(wv.outputs['Fac'], wvm.inputs[0]); ln.new(hm2.outputs[0], wvm.inputs[1])
    hs2 = nd.new('ShaderNodeMath'); hs2.operation = 'ADD'; ln.new(hsum.outputs[0], hs2.inputs[0]); ln.new(wvm.outputs[0], hs2.inputs[1])
    bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.0004
    ln.new(hs2.outputs[0], bp.inputs['Height']); ln.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m


def eye_mat(name, iris_col):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord')
    sep = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Object'], sep.inputs[0])
    nrm = nd.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; ln.new(tc.outputs['Object'], nrm.inputs[0])
    sn = nd.new('ShaderNodeSeparateXYZ'); ln.new(nrm.outputs[0], sn.inputs[0])
    cy = nd.new('ShaderNodeMath'); cy.operation = 'MULTIPLY'; cy.inputs[1].default_value = -1; ln.new(sn.outputs['Y'], cy.inputs[0])
    ang = nd.new('ShaderNodeMath'); ang.operation = 'ARCTAN2'; ln.new(sep.outputs['X'], ang.inputs[0]); ln.new(sep.outputs['Z'], ang.inputs[1])
    cmb = nd.new('ShaderNodeCombineXYZ'); ln.new(ang.outputs[0], cmb.inputs[0]); ln.new(cy.outputs[0], cmb.inputs[1])
    mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 60, 1); ln.new(cmb.outputs[0], mp.inputs['Vector'])
    nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5; nz.inputs['Detail'].default_value = 8
    ln.new(mp.outputs[0], nz.inputs['Vector'])
    ic = tuple(C.srgb(iris_col))
    ramp_i = nd.new('ShaderNodeValToRGB'); el = ramp_i.color_ramp.elements
    el[0].position = 0.25; el[0].color = tuple(c * 0.8 for c in ic) + (1,)
    el[1].position = 0.8; el[1].color = tuple(min(1, c * 4.0) for c in ic) + (1,)
    ln.new(nz.outputs['Fac'], ramp_i.inputs['Fac'])
    # radial zones by cos(angle from front): sclera | limbus | iris | pupil
    zr = nd.new('ShaderNodeValToRGB'); z = zr.color_ramp; z.interpolation = 'LINEAR'
    e = z.elements
    e[0].position = 0.0; e[0].color = (0.62, 0.42, 0.40, 1)           # sclera edge (pinkish)
    e[1].position = 0.80; e[1].color = (0.68, 0.64, 0.60, 1)          # sclera
    for pos, col in ((0.862, (0.66, 0.62, 0.58, 1)), (0.870, (0.03, 0.02, 0.015, 1)), (0.878, (1, 1, 1, 0.5)),
                     (0.968, (1, 1, 1, 0.5)), (0.972, (0.004, 0.004, 0.004, 1))):
        ne = z.elements.new(pos); ne.color = col
    ln.new(cy.outputs[0], zr.inputs['Fac'])
    # iris mask = alpha==0.5 region -> use second ramp for mask
    mk = nd.new('ShaderNodeValToRGB'); mk.color_ramp.interpolation = 'CONSTANT'
    me_ = mk.color_ramp.elements
    me_[0].position = 0.0; me_[0].color = (0, 0, 0, 1); me_[1].position = 0.874; me_[1].color = (1, 1, 1, 1)
    e3 = mk.color_ramp.elements.new(0.970); e3.color = (0, 0, 0, 1)
    ln.new(cy.outputs[0], mk.inputs['Fac'])
    mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    ln.new(mk.outputs['Color'], mx.inputs['Factor']); ln.new(zr.outputs['Color'], mx.inputs[6]); ln.new(ramp_i.outputs['Color'], mx.inputs[7])
    ln.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.05
    p.inputs['Coat Weight'].default_value = 1.0
    p.inputs['Coat Roughness'].default_value = 0.0
    p.inputs['Subsurface Weight'].default_value = 0.15
    p.inputs['Subsurface Scale'].default_value = 0.002
    return m


def hairshell_mat(name, col, curly=False):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord')
    wv = nd.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 220 if not curly else 90
    wv.inputs['Distortion'].default_value = 5 if not curly else 14
    wv.inputs['Detail'].default_value = 6; wv.inputs['Detail Roughness'].default_value = 0.7
    ln.new(tc.outputs['Object'], wv.inputs['Vector'])
    fine = nd.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 900; fine.inputs['Detail'].default_value = 4
    mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0.08, 0.3)
    ln.new(tc.outputs['Object'], mp.inputs['Vector']); ln.new(mp.outputs[0], fine.inputs['Vector'])
    h = nd.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; ln.new(wv.outputs['Fac'], h.inputs[0]); ln.new(fine.outputs['Fac'], h.inputs[1])
    if curly:
        vo = nd.new('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Scale'].default_value = 520
        ln.new(tc.outputs['Object'], vo.inputs['Vector'])
        h2 = nd.new('ShaderNodeMath'); h2.operation = 'ADD'; ln.new(h.outputs[0], h2.inputs[0]); ln.new(vo.outputs['Distance'], h2.inputs[1]); h = h2
    rmp = nd.new('ShaderNodeValToRGB'); e = rmp.color_ramp.elements
    c = C.srgb(col)
    e[0].color = tuple(v * 0.35 for v in c) + (1,); e[1].color = tuple(min(1, v * 1.4 + 0.004) for v in c) + (1,)
    ln.new(h.outputs[0], rmp.inputs['Fac']); ln.new(rmp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.5
    p.inputs['Specular IOR Level'].default_value = 0.3
    p.inputs['Sheen Weight'].default_value = 0.0
    p.inputs['Sheen Tint'].default_value = tuple(min(1, v * 6 + 0.05) for v in c) + (1,)
    bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6 if not curly else 0.9
    bp.inputs['Distance'].default_value = 0.002
    ln.new(h.outputs[0], bp.inputs['Height']); ln.new(bp.outputs['Normal'], p.inputs['Normal'])
    # wispy hairline: alpha from distance above the hairline, broken up by the strand texture
    ae = nd.new('ShaderNodeAttribute'); ae.attribute_type = 'GEOMETRY'; ae.attribute_name = 'hairedge'
    a1 = nd.new('ShaderNodeMath'); a1.operation = 'MULTIPLY_ADD'
    ln.new(ae.outputs['Fac'], a1.inputs[0]); a1.inputs[1].default_value = 2.2
    w2 = nd.new('ShaderNodeMath'); w2.operation = 'MULTIPLY'; w2.inputs[1].default_value = -0.9; ln.new(wv.outputs['Fac'], w2.inputs[0])
    ln.new(w2.outputs[0], a1.inputs[2])
    cl = nd.new('ShaderNodeMath'); cl.operation = 'ADD'; cl.use_clamp = True; cl.inputs[1].default_value = 0.15
    ln.new(a1.outputs[0], cl.inputs[0]); ln.new(cl.outputs[0], p.inputs['Alpha'])
    return m


def lash_mat():
    if 'mh_lash' in bpy.data.materials:
        return bpy.data.materials['mh_lash']
    m = bpy.data.materials.new('mh_lash'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']; out = nd['Material Output']
    p.inputs['Base Color'].default_value = (0.01, 0.008, 0.007, 1); p.inputs['Roughness'].default_value = 0.5
    tc = nd.new('ShaderNodeTexCoord')
    wv = nd.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 900; wv.inputs['Distortion'].default_value = 1.5
    ln.new(tc.outputs['Object'], wv.inputs['Vector'])
    r = nd.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.55; r.color_ramp.elements[1].position = 0.8
    ln.new(wv.outputs['Fac'], r.inputs['Fac'])
    tr = nd.new('ShaderNodeBsdfTransparent'); mx = nd.new('ShaderNodeMixShader')
    ln.new(r.outputs['Color'], mx.inputs[0]); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(p.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs['Surface'])
    return m


def hair_mat(name, col):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    out = nd['Material Output']
    nd.remove(nd['Principled BSDF'])
    hb = nd.new('ShaderNodeBsdfHairPrincipled')
    hb.parametrization = 'MELANIN'
    lum = sum(col) / 3
    hb.inputs['Melanin'].default_value = 0.97 if lum < 0.1 else 0.3
    if 'Melanin Redness' in hb.inputs:
        hb.inputs['Melanin Redness'].default_value = 0.25
    hb.inputs['Roughness'].default_value = 0.32
    if 'Radial Roughness' in hb.inputs:
        hb.inputs['Radial Roughness'].default_value = 0.4
    if 'Random Roughness' in hb.inputs:
        hb.inputs['Random Roughness'].default_value = 0.2
    ln.new(hb.outputs[0], out.inputs['Surface'])
    return m


# ------------------------------------------------------------------ build
def _parent_inv(o, par):
    bpy.context.view_layer.update()
    o.parent = par; o.matrix_parent_inverse = par.matrix_world.inverted()


def build(sp, center, M, coll, fr=None):
    V, VT, F = _load()
    Vm = fr['V'] if fr else morph(sp)
    fem = sp.get('sex', 'm') == 'f'
    s = fr['k'] if fr else 0.1 * sp.get('head_scale', 0.96)
    closed_shoes = sp.get('shoes', 'shoe') != 'slide'
    groups_keep = ('body', 'helper-l-eyelashes-1', 'helper-l-eyelashes-2', 'helper-r-eyelashes-1', 'helper-r-eyelashes-2',
                   'helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue')
    faces = []
    for g, vi, ti in F:
        if g not in groups_keep:
            continue
        if g == 'body' and fr is None and min(Vm[i, 1] for i in vi) < NECK_CUT:
            continue
        if g == 'body' and fr is not None and closed_shoes:
            if all(Vm[i, 1] < fr['ank_y'][1] + 0.15 for i in vi):
                continue
        faces.append((g, vi, ti))
    used = sorted({i for _, vi, _ in faces for i in vi})
    remap = {o: n for n, o in enumerate(used)}
    P = Vm[used]
    TOP = P[:, 1].max()

    def to_loc(Q):
        Q = np.atleast_2d(Q)
        if fr is not None:
            return fr['map'](Q) - np.array(center[:])
        return np.stack([Q[:, 0] * s, -(Q[:, 2] - Z0) * s, (Q[:, 1] - TOP) * s + 0.122 * sp.get('head_scale', 0.96) / 0.96], 1)

    me = bpy.data.meshes.new(sp['name'] + '_mhhead')
    me.from_pydata([tuple(v) for v in to_loc(P)], [], [[remap[i] for i in vi] for _, vi, _ in faces])
    me.update()
    if VT is not None:
        uv = me.uv_layers.new(name='UVMap')
        k = 0
        for (g, vi, ti) in faces:
            for t in ti:
                if t >= 0:
                    uv.data[k].uv = VT[t]
                k += 1
    mats = {'skin': 0, 'lash': 1, 'teeth': 2, 'mouth': 3}
    teeth = C.mat('teeth', (0.80, 0.76, 0.66), rough=0.25, sss=0.1)
    me.materials.append(skin_mat(sp['name'] + '_mhskin', sp.get('skin', (0.42, 0.25, 0.16))))
    me.materials.append(lash_mat())
    me.materials.append(teeth)
    me.materials.append(C.mat('mouth_inner', (0.18, 0.04, 0.04), rough=0.4, sss=0.2))
    for poly, (g, _, _) in zip(me.polygons, faces):
        poly.use_smooth = True
        poly.material_index = mats['lash'] if 'eyelash' in g else mats['teeth'] if 'teeth' in g else mats['mouth'] if 'tongue' in g else 0
    # --- masks are computed on the un-morphed base mesh so they follow the features exactly
    Pb = V[used]
    x, y, z = Pb[:, 0], Pb[:, 1], Pb[:, 2]
    ax = np.abs(x)

    def ell(cx, cy, cz, rx, ry, rz):
        return np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2))

    lw = 0.25 - 0.9 * np.clip(MOUTH_Y - y, 0, 1) ** 1.0
    lip = np.exp(-((x / np.maximum(lw, 0.05)) ** 6)) * _smooth(y, MOUTH_Y - 0.062, MOUTH_Y - 0.040) * (1 - _smooth(y, MOUTH_Y + 0.07, MOUTH_Y + 0.10))
    lip *= _smooth(z, 1.38, 1.47)
    flush = 0.55 * (ell(0.52, 6.95, 1.15, 0.28, 0.25, 0.5) + ell(-0.52, 6.95, 1.15, 0.28, 0.25, 0.5)) + 0.35 * ell(0, 6.9, 1.65, 0.14, 0.12, 0.3)
    dark = 0.6 * (ell(0.30, 7.17, 1.35, 0.2, 0.07, 0.3) + ell(-0.30, 7.17, 1.35, 0.2, 0.07, 0.3)) + \
        0.45 * (ell(0.30, 7.37, 1.38, 0.2, 0.06, 0.3) + ell(-0.30, 7.37, 1.38, 0.2, 0.06, 0.3)) + \
        0.8 * ((y > 7.0) & (y < 7.5) & (np.abs(ax - 0.308) < 0.2) & (z < 1.28) & (z > 0.9))   # socket interior
    # eyebrows: arched band
    bx = np.clip((ax - 0.10) / 0.50, 0, 1)
    by = 7.53 + 0.045 * np.sin(np.pi * np.clip(bx * 1.15, 0, 1)) - 0.03 * bx
    thick = (0.040 if fem else 0.060) * (1 - 0.6 * bx)
    brow = np.exp(-((y - by) / thick) ** 4) * ((ax > 0.08) & (ax < 0.62)) * (z > 1.0)
    brow *= _smooth(ax, 0.08, 0.13) * (1 - _smooth(ax, 0.55, 0.62)) * (0.62 if fem else 0.9)
    must = np.zeros_like(x); stub = np.zeros_like(x)
    if sp.get('moustache'):
        must = np.exp(-((x / 0.30) ** 4) - ((y - 6.745) / 0.055) ** 2) * (z > 1.35)
        must *= 1 - _smooth(ax, 0.26, 0.34)
    if sp.get('stubble') or (not fem and sp.get('shadow', True)):
        stub = (y < 6.95) * (z > 0.2) * (1 - lip) * (y > 5.95) * 0.5 * (1 - _smooth(y, 6.80, 6.95) * (ax < 0.2))
        stub *= (np.abs(x) < 0.85)
    fm = me.color_attributes.new('facemask', 'FLOAT_COLOR', 'POINT')
    hm = me.color_attributes.new('hairmask', 'FLOAT_COLOR', 'POINT')
    one = np.ones(len(P))
    fm.data.foreach_set('color', np.clip(np.stack([lip, flush, dark, one], 1), 0, 1).astype(np.float32).ravel())
    hm.data.foreach_set('color', np.clip(np.stack([brow, must, stub, one], 1), 0, 1).astype(np.float32).ravel())
    head = C.new_obj(sp['name'] + '_head', me, coll)
    head.location = center
    sd = head.modifiers.new('sub', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
    # --- shape keys
    head.shape_key_add(name='Basis', from_mix=False)

    def add_key(name, Q):
        kb = head.shape_key_add(name=name, from_mix=False)
        kb.data.foreach_set('co', to_loc(Q).astype(np.float32).ravel())
        return kb

    # blink per eye: rotate upper lid about eye centre (around the X axis)
    for sname, sg in (('L', 1), ('R', -1)):
        c = EYE_C * np.array([sg, 1, 1])
        db = Pb - c
        phi = np.degrees(np.arctan2(db[:, 1], db[:, 2]))
        rrb = np.hypot(db[:, 1], db[:, 2])
        c = c + (P - Pb)[np.argmin(np.linalg.norm(Pb - c - np.array([0, 0, 0.17]), axis=1))]
        d = P - c
        rr = np.hypot(d[:, 1], d[:, 2])
        w = (_smooth(phi, 10, 15) * (1 - _smooth(phi, 34, 62)) * (1 - _smooth(rrb, 0.24, 0.33)) *
             (1 - _smooth(np.abs(db[:, 0]), 0.17, 0.27)) * (db[:, 2] > 0.04))
        lashes = np.zeros(len(P), bool)
        for (g, vi, _) in faces:
            if ('eyelashes' in g) and ((g.startswith('helper-l') and sg == 1) or (g.startswith('helper-r') and sg == -1)):
                for i in vi:
                    lashes[remap[i]] = True
        up_l = lashes & (db[:, 1] > -0.01)
        w = np.where(up_l, 1.0, w)
        lo_l = lashes & (db[:, 1] <= -0.01)
        w = np.where(lo_l, 0.0, w)
        ang = np.radians(33.0) * w
        Q = P.copy()
        nphi = np.arctan2(d[:, 1], d[:, 2]) - ang
        Q[:, 1] = c[1] + rr * np.sin(nphi)
        Q[:, 2] = c[2] + rr * np.cos(nphi)
        # lower lid rises a little
        wl = (_smooth(-phi, 8, 13) * (1 - _smooth(-phi, 26, 45)) * (1 - _smooth(rrb, 0.22, 0.3)) *
              (1 - _smooth(np.abs(db[:, 0]), 0.16, 0.25)) * (db[:, 2] > 0.04))
        wl = np.where(lo_l, 1.0, wl)
        nphi2 = np.arctan2(Q[:, 1] - c[1], Q[:, 2] - c[2]) + np.radians(4.0) * wl
        rr2 = np.hypot(Q[:, 1] - c[1], Q[:, 2] - c[2])
        Q[:, 1] = np.where(wl > 0, c[1] + rr2 * np.sin(nphi2), Q[:, 1])
        Q[:, 2] = np.where(wl > 0, c[2] + rr2 * np.cos(nphi2), Q[:, 2])
        add_key('blink.' + sname, Q)
    # jaw open: rotate everything below the lip line about the TMJ axis
    lower = np.zeros(len(P))
    for (g, vi, _) in faces:
        if g in ('helper-lower-teeth', 'helper-tongue'):
            for i in vi:
                lower[remap[i]] = 1
    wj = (1 - _smooth(y, MOUTH_Y - 0.02, MOUTH_Y + 0.004)) * _smooth(z, 0.55, 1.0) * _smooth(y, 5.95, 6.25)
    wj *= 1 - 0.55 * _smooth(ax, 0.35, 0.75)
    wj = np.maximum(wj, lower)
    a = np.radians(13.0) * wj
    tmj = TMJ + (P - Pb)[np.argmin(np.linalg.norm(Pb - TMJ, axis=1))]
    d = P - tmj
    Q = P.copy()
    Q[:, 1] = tmj[1] + d[:, 1] * np.cos(a) - d[:, 2] * np.sin(a)
    Q[:, 2] = tmj[2] + d[:, 1] * np.sin(a) + d[:, 2] * np.cos(a)
    add_key('jaw', Q)
    # mouth corners: smile/press (subtle)
    wb = np.exp(-((ax - 0.40) / 0.32) ** 2 - ((y - 7.53) / 0.13) ** 2) * (z > 1.0) * _smooth(ax, 0.02, 0.12)
    Q = P.copy(); Q[:, 1] += 0.065 * wb
    add_key('brow_up', Q)
    wd = np.exp(-((ax - 0.22) / 0.22) ** 2 - ((y - 7.50) / 0.12) ** 2) * (z > 1.0)
    Q = P.copy(); Q[:, 1] -= 0.045 * wd; Q[:, 0] -= np.sign(x) * 0.035 * wd; Q[:, 2] += 0.015 * wd
    add_key('brow_down', Q)

    parts = {'head': head}
    LAST[sp['name']] = dict(Pb=Pb, P=P)
    # --- eyes
    eyem = eye_mat(sp['name'] + '_eye', sp.get('iris', (0.10, 0.05, 0.02)))
    cor = C.mat('cornea2', (1, 1, 1), rough=0.0, transmission=1.0, spec=0.6)
    er = EYE_R * s
    for sname, sg in (('L', 1), ('R', -1)):
        ids = sorted({i for g, vi, _ in F if g == ('helper-l-eye' if sg == 1 else 'helper-r-eye') for i in vi})
        ec = center + Vector(to_loc(Vm[ids].mean(0))[0])
        piv = bpy.data.objects.new(sp['name'] + '_eye.' + sname, None)
        coll.objects.link(piv); piv.location = ec; piv.empty_display_size = 0.01
        ball = C.sphere('eyeball', er, ec, eyem, coll, seg=32, rings=24)
        _parent_inv(ball, piv)
        parts['eye.' + sname] = piv
    # --- scalp hair
    _hair(sp, head, Pb, to_loc, center, M, coll, parts)
    return parts


def _hair(sp, head, P, to_loc, center, M, coll, parts):
    style = sp.get('hair', 'short')
    x, y, z = P[:, 0], P[:, 1], P[:, 2]   # base-mesh coordinates
    ax = np.abs(x)
    front = {'receding': 8.02, 'bun': 7.80, 'neat': 7.80, 'short': 7.82, 'long': 7.96}[style]
    # hairline height as a function of depth: forehead -> temples -> above ears -> nape
    hl = np.interp(z, [-0.6, 0.15, 0.45, 0.9, 1.25, 1.6], [6.85, 6.95, 7.45, 7.62, front, front])
    if style == 'receding':
        hl = np.where((z > 0.8) & (ax > 0.15), hl + 0.10 * _smooth(ax, 0.15, 0.45), hl)
        hl = np.maximum(hl, np.interp(z, [-0.6, 0.0, 0.6], [6.9, 7.0, 7.2]))
    ear = (ax > 0.62) & (z > 0.05) & (z < 0.85) & (y < 7.45)
    mask = (y > hl) & ~ear
    # soft hairline factor stored on the head mesh, carried into the shell copy
    edge = np.clip((y - hl) / 0.16, 0, 1)
    me = head.data
    at = me.attributes.new('hairedge', 'FLOAT', 'POINT')
    at.data.foreach_set('value', edge.astype(np.float32))
    sel = set(np.nonzero(mask)[0].tolist())
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    kill = [f for f in bm.faces if not all(v.index in sel for v in f.verts) or f.material_index != 0]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    shell_me = bpy.data.meshes.new(sp['name'] + '_hairshell')
    bm.to_mesh(shell_me); bm.free()
    for kname in list(shell_me.color_attributes.keys()):
        shell_me.color_attributes.remove(shell_me.color_attributes[kname])
    if shell_me.shape_keys:
        pass
    shell = C.new_obj(sp['name'] + '_hair', shell_me, coll)
    shell.location = center
    vol = {'bun': 0.004, 'short': 0.005, 'neat': 0.006, 'receding': 0.003, 'long': 0.003}[style]
    if sp.get('curly'):
        vol *= 1.6
    so = shell.modifiers.new('sol', 'SOLIDIFY'); so.thickness = vol; so.offset = 1.0
    sd = shell.modifiers.new('sub', 'SUBSURF'); sd.levels = 0; sd.render_levels = 2
    shell_me.materials.clear()
    shell_me.materials.append(hairshell_mat(sp['name'] + '_hairshell', sp.get('hair_col', (0.018, 0.012, 0.01)), sp.get('curly', False)))
    for poly in shell_me.polygons:
        poly.material_index = 0; poly.use_smooth = True
    parts['hair'] = shell
    if style == 'long':
        _long_hair(sp, P, to_loc, center, shell_me.materials[0], coll, parts)
    try:
        _strands(sp, P, mask, to_loc, center, coll, parts)
    except Exception as e:  # never let hair break a build
        print('strand hair failed:', e)
    if style == 'bun':
        b = C.sphere(sp['name'] + '_bun', 1, center + Vector(to_loc(np.array([0, 7.62, -0.62]))[0]), shell_me.materials[0], coll, scale=(0.036, 0.030, 0.032), seg=32, rings=20)
        tie = C.sphere('hairtie', 1, center + Vector(to_loc(np.array([0, 7.58, -0.20]))[0]), M['tie_band'], coll, scale=(0.022, 0.010, 0.020))
        parts['bun'] = b


def _long_hair(sp, Pb, to_loc, center, mat, coll, parts):
    """Long hair falling behind the shoulders, with side locks framing the face (MH base coordinates)."""
    x, y, z = Pb[:, 0], Pb[:, 1], Pb[:, 2]
    cz = 0.45
    head = (y > 6.9)
    ang_v = np.degrees(np.arctan2(x, -(z - cz)))      # 0 = straight back, +90 = left side
    rad_v = np.hypot(x, z - cz)
    th = np.linspace(-118, 118, 41)
    ys = np.linspace(8.25, 4.55, 34)

    def skull_r(a, yy):
        m = head & (np.abs(ang_v - a) < 9) & (np.abs(y - yy) < 0.12)
        return rad_v[m].max() if m.any() else None

    Pm = LAST[sp['name']]['P']              # morphed (actual) surface for clearance
    bang = np.degrees(np.arctan2(Pm[:, 0], -(Pm[:, 2] - cz)))
    brad = np.hypot(Pm[:, 0], Pm[:, 2] - cz)

    def body_r(a, yy):
        m = (np.abs(bang - a) < 8) & (np.abs(Pm[:, 1] - yy) < 0.15)
        return brad[m].max() if m.any() else 0.0
    rng = np.random.default_rng(7)
    jit = np.convolve(rng.normal(0, 0.12, len(th) + 4), np.ones(5) / 5, 'valid')
    rows = []
    edge = []
    for yy in ys:
        row = []; erow = []
        for j, a in enumerate(th):
            side = abs(a) > 72
            y_end = (5.85 if side else 4.85 + 0.35 * (abs(a) / 72) ** 2) + jit[j]
            yv = max(yy, y_end)
            ref = skull_r(a, min(max(yv, 7.0), 8.2))
            if ref is None:
                ref = 0.85
            r = ref + 0.055
            if yv < 7.0:  # below the skull: hang down close to the neck/back
                r = ref + 0.055 + 0.03 * (7.0 - yv) if not side else ref + 0.09 + 0.02 * (7.0 - yv)
                if not side:
                    r = max(r, 0.86 + 0.04 * (6.4 - yv) if yv < 6.4 else r)
                # strands gather slightly towards the centre at the ends
                r *= 1.0 - 0.04 * max(0.0, 6.0 - yv)
            r = max(r, body_r(a, yv) + 0.22)   # clear the (clothed) neck/back/shoulders
            if yy > 8.0:   # crown: close the top
                r *= max(0.0, (8.25 - yy) / 0.25) * 0.6 + 0.4
            ar = np.radians(a)
            row.append((np.sin(ar) * r, yv, cz - np.cos(ar) * r))
            erow.append(float(np.clip((yv - y_end) / 0.55, 0, 1)))
        rows.append(row); edge.append(erow)
    Q = np.array(rows).reshape(-1, 3)
    LAST[sp['name']]['sheet'] = (np.array(rows), np.array(edge))
    L = to_loc(Q)
    nr, nc = len(ys), len(th)
    faces = [(i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j) for i in range(nr - 1) for j in range(nc - 1)]
    me = bpy.data.meshes.new(sp['name'] + '_longhair')
    me.from_pydata([tuple(v) for v in L], [], faces)
    me.update()
    at = me.attributes.new('hairedge', 'FLOAT', 'POINT')
    at.data.foreach_set('value', np.array(edge, np.float32).ravel())
    for p in me.polygons:
        p.use_smooth = True
    bpy.data.meshes.remove(me)   # the sheet only guides the strands
    grab = bpy.data.objects.new(sp['name'] + '_bun', None)
    coll.objects.link(grab)
    grab.location = center + Vector(to_loc(np.array([0, 7.15, -0.55]))[0])
    parts['bun'] = grab


def _strands(sp, Pb, mask, to_loc, center, coll, parts):
    """Real strand hair (Cycles curves) laid over the hair shell."""
    style = sp.get('hair', 'short')
    rng = np.random.default_rng(abs(hash(sp['name'])) % 9999)
    x, y, z = Pb[:, 0], Pb[:, 1], Pb[:, 2]
    head = y > 6.9
    C0 = np.array([0.0, 7.30, 0.45])
    strands = []

    # radial skull profile lookup R(direction) around C0 from the head surface
    D = Pb[head] - C0
    Rr = np.linalg.norm(D, axis=1); Dn = D / Rr[:, None]

    def skull(dirs):
        dirs = dirs / np.linalg.norm(dirs, axis=1)[:, None]
        out = np.zeros(len(dirs))
        for i0 in range(0, len(dirs), 512):
            dots = dirs[i0:i0 + 512] @ Dn.T
            w = np.exp((dots - 1) * 400)
            out[i0:i0 + 512] = (w * Rr).sum(1) / np.maximum(w.sum(1), 1e-9)
        return out

    def on_surface(pts, lift):
        d = pts - C0
        r = skull(d)
        return C0 + d / np.linalg.norm(d, axis=1)[:, None] * (r + lift)[:, None]

    if style == 'long':
        rows, edge = LAST[sp['name']]['sheet']
        nr, nc, _ = rows.shape
        # 1) back/side strands following the sheet columns
        for _ in range(int(sp.get('strands', 9500))):
            u = rng.uniform(0, nc - 1.001); j = int(u); f = u - j
            col = rows[:, j] * (1 - f) + rows[:, j + 1] * f
            ecol = edge[:, j] * (1 - f) + edge[:, j + 1] * f
            last = max(4, int(np.argmax(ecol < rng.uniform(0.05, 0.6))) if (ecol < 0.6).any() else nr)
            pts = col[:last].copy()
            out = pts - np.array([0, 0, 0.45]); out[:, 1] = 0
            out /= np.maximum(np.linalg.norm(out, axis=1), 1e-6)[:, None]
            pts += out * rng.uniform(-0.04, 0.03)
            ph = rng.uniform(0, 6.28); amp = rng.uniform(0.005, 0.025)
            k = np.arange(len(pts))
            side = np.cross(out, np.array([0, 1, 0]))
            pts += side * (amp * np.sin(k * 0.45 + ph))[:, None]
            strands.append(pts)
        # 2) centre-parted top strands sweeping to each side to frame the face
        for _ in range(int(sp.get('strands_top', 3600))):
            sgn = 1 if rng.random() < 0.5 else -1
            zr = rng.uniform(0.25, 1.36)
            phis = np.radians(np.linspace(rng.uniform(1, 6), rng.uniform(92, 104), 12))
            arc = np.stack([sgn * np.sin(phis), np.cos(phis), np.zeros_like(phis)], 1)
            arc = C0 + arc + np.array([0, 0, zr - C0[2]])
            arc = on_surface(arc, rng.uniform(0.03, 0.08))
            yend = rng.uniform(5.75, 6.25) if zr > 0.8 else rng.uniform(5.0, 5.8)
            tail = np.linspace(arc[-1], arc[-1] + np.array([sgn * 0.02, yend - arc[-1][1], -0.10]), 10)[1:]
            pts = np.vstack([arc, tail])
            pts += rng.normal(0, 0.004, pts.shape)
            strands.append(pts)
    else:
        # short / neat / receding / bun: strands rooted on the scalp, combed back (or to the bun)
        idx = np.nonzero(mask)[0]
        n = {'short': 14000, 'neat': 15000, 'receding': 9000, 'bun': 12000}.get(style, 12000)
        L = {'short': 0.22, 'neat': 0.32, 'receding': 0.16, 'bun': 0.5}.get(style, 0.25)
        bun = np.array([0, 7.62, -0.62])
        roots = Pb[rng.choice(idx, n)] + rng.normal(0, 0.03, (n, 3))
        if sp.get('cap'):   # only the hair that shows below the cap band
            roots = roots[(roots[:, 1] < 7.72) | (roots[:, 2] < -0.1)]
            roots = roots[roots[:, 1] < 7.95]
        for r0 in roots:
            if style == 'bun':
                dvec = bun - r0
                ln = min(np.linalg.norm(dvec) * 0.95, 1.6)
            else:
                dvec = np.array([0.15 * np.sign(r0[0]) * (abs(r0[0]) > 0.45), -0.35 - 0.6 * (abs(r0[0]) > 0.55), -1.0])
                ln = L * rng.uniform(0.6, 1.2)
            dvec = dvec / np.linalg.norm(dvec)
            ts = np.linspace(0, ln, 6 if style != 'bun' else 10)
            pts = r0[None, :] + ts[:, None] * dvec[None, :]
            pts = on_surface(pts, 0.015 + ts * 0.05 + rng.uniform(0, 0.02))
            strands.append(pts)
    # build curves (resample to fixed point counts per strand)
    npt = 12 if style != 'long' else 16
    allp = []
    for pts in strands:
        seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        cl = np.concatenate([[0], np.cumsum(seg)])
        if cl[-1] <= 1e-6:
            continue
        t = np.linspace(0, cl[-1], npt)
        allp.append(np.stack([np.interp(t, cl, pts[:, i]) for i in range(3)], 1))
    allp = np.array(allp)
    cv = bpy.data.hair_curves.new(sp['name'] + '_strands')
    cv.add_curves([npt] * len(allp))
    W = to_loc(allp.reshape(-1, 3))
    cv.position_data.foreach_set('vector', W.astype(np.float32).ravel())
    rad = cv.attributes['radius'] if 'radius' in cv.attributes else cv.attributes.new('radius', 'FLOAT', 'POINT')
    base_r = 0.00022 if style == 'long' else 0.00016
    taper = np.linspace(1.0, 0.35, npt)
    rad.data.foreach_set('value', np.tile(taper * base_r, len(allp)).astype(np.float32))
    cv.materials.append(hair_mat(sp['name'] + '_strandmat', sp.get('hair_col', (0.018, 0.012, 0.01))))
    o = bpy.data.objects.new(sp['name'] + '_strands', cv)
    coll.objects.link(o)
    o.location = center
    parts['strands'] = o
