"""Human upgrade for the reel: living skin, wet eyes, strand hair / brows / stubble, breathing, eye darts, spring-loaded head motion."""
import bpy, math, random, os
import numpy as np
from mathutils import Quaternion, Vector
import rb
TX = '/home/user/project/v2/assets/characters/'; MK = '/home/user/projectchain/assets/masks/'; os.makedirs(MK, exist_ok=True)


def _px(p):
    from PIL import Image
    return np.asarray(Image.open(p).convert('RGB'), np.float32) / 255


def skin_mask(role):
    """white where the body texture shows skin (hands, neck, arms)"""
    from PIL import Image, ImageFilter
    out = MK + role + '_skin.png'
    if not os.path.exists(out):
        h, b = _px(TX + role + '/head_color.png'), _px(TX + role + '/body_color.png'); H, W = h.shape[:2]; c = h[int(H * .35):int(H * .65), int(W * .35):int(W * .65)].reshape(-1, 3); c = c[c.sum(1) > 0.5]
        ch = lambda a: a / (a.sum(-1, keepdims=True) + 1e-5); mu = np.median(ch(c), 0); d = np.abs(ch(b) - mu).sum(-1); lum = b.mean(-1); lm = np.median(c.mean(1)); m = np.clip((0.085 - d) / 0.03, 0, 1) * (lum > lm * 0.35) * (lum < min(0.95, lm * 1.8))
        Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(3)).save(out)
    return out


def _pores(nd, ln, p, scale, k):
    """fine pores + uneven oil on top of the existing normal chain"""
    tc = nd.new('ShaderNodeTexCoord'); vo = nd.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale; ln.new(tc.outputs['UV'], vo.inputs['Vector']); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = scale * 0.45; ns.inputs['Detail'].default_value = 6; ln.new(tc.outputs['UV'], ns.inputs['Vector'])
    ad = nd.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.6; ln.new(vo.outputs['Distance'], ad.inputs[0]); ln.new(ns.outputs[0], ad.inputs[2])
    bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = k; bp.inputs['Distance'].default_value = 0.0006; ln.new(ad.outputs[0], bp.inputs['Height'])
    ex = p.inputs['Normal'].links
    if ex:
        ln.new(ex[0].from_socket, bp.inputs['Normal'])
    ln.new(bp.outputs['Normal'], p.inputs['Normal']); return tc


def skin(role):
    for part in ('head', 'body'):
        m = bpy.data.materials.get('%s_%s' % (role, part))
        if m is None or m.get('hd'):
            continue
        m['hd'] = 1; nd, ln = m.node_tree.nodes, m.node_tree.links; [setattr(n, 'image', bpy.data.images.load('/home/user/projectchain/assets/tex/narayan_body_plain.png', check_existing=True)) for n in nd if role == 'narayan' and n.type == 'TEX_IMAGE' and n.image and n.image.filepath.endswith('body_color.png')]; p = nd['Principled BSDF']; p.subsurface_method = 'RANDOM_WALK_SKIN'; p.inputs['Subsurface Radius'].default_value = (1.0, 0.36, 0.17); p.inputs['Subsurface Scale'].default_value = 0.0075; bc = p.inputs['Base Color'].links[0].from_socket; hs = nd.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.80; hs.inputs['Value'].default_value = dict(cop2=0.66, employee=0.80).get(role, 0.94); hs.inputs['Hue'].default_value = 0.512 if role == 'cop2' else 0.5; ln.new(bc, hs.inputs['Color']); ln.new(hs.outputs[0], p.inputs['Base Color'])
        if part == 'head':
            _pores(nd, ln, p, 210, 0.42); p.inputs['Subsurface Weight'].default_value = 0.42; p.inputs['Specular IOR Level'].default_value = 0.42; p.inputs['Coat Weight'].default_value = 0.10; p.inputs['Coat Roughness'].default_value = 0.32
            for n in nd:
                if n.type == 'MAP_RANGE':
                    n.inputs[3].default_value = 0.62; n.inputs[4].default_value = 0.34
        else:                                        # cloth weave everywhere, skin response only on the skin mask
            im = nd.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(skin_mask(role), check_existing=True); im.image.colorspace_settings.name = 'Non-Color'
            ln.new(im.outputs['Color'], hs.inputs['Fac']); a = nd.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = 0.40; ln.new(im.outputs['Color'], a.inputs[0]); ln.new(a.outputs[0], p.inputs['Subsurface Weight'])
            inv = nd.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 0.35; ln.new(im.outputs['Color'], inv.inputs[1]); inv.use_clamp = True; ln.new(inv.outputs[0], p.inputs['Sheen Weight']); p.inputs['Sheen Roughness'].default_value = 0.5
            _pores(nd, ln, p, 330, 0.30)


def eyes(ch):
    """eyeball faces get a wet, sharp corneal highlight"""
    me = ch.face_mesh; gi = {me.vertex_groups[n].index for n in ('Bip01 REye', 'Bip01 LEye') if n in me.vertex_groups}; ev = {v.index for v in me.data.vertices if sum(g.weight for g in v.groups if g.group in gi) > 0.85}
    src = bpy.data.materials.get(ch.role + '_head'); nm = ch.role + '_eye'; m = bpy.data.materials.get(nm)
    if m is None:
        m = src.copy(); m.name = nm; nd, ln = m.node_tree.nodes, m.node_tree.links; p = nd['Principled BSDF']; [ln.remove(l) for s in ('Normal', 'Roughness') for l in list(p.inputs[s].links)]; p.inputs['Roughness'].default_value = 0.22; p.inputs['Subsurface Weight'].default_value = 0.10; p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.015; p.inputs['Coat IOR'].default_value = 1.45
        bc = p.inputs['Base Color'].links[0].from_socket; tc = nd.new('ShaderNodeTexCoord'); vd = nd.new('ShaderNodeVectorMath'); vd.operation = 'DISTANCE'; vd.inputs[1].default_value = (0.2630, 0.0685, 0); ln.new(tc.outputs['UV'], vd.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.0215; mr.inputs[2].default_value = 0.0170; ln.new(vd.outputs['Value'], mr.inputs[0])
        br = nd.new('ShaderNodeMix'); br.data_type = 'RGBA'; br.blend_type = 'MULTIPLY'; br.inputs[0].default_value = 1.0; ln.new(bc, br.inputs[6]); br.inputs[7].default_value = (0.46, 0.19, 0.07, 1); wh = nd.new('ShaderNodeMix'); wh.data_type = 'RGBA'; wh.blend_type = 'MULTIPLY'; wh.inputs[0].default_value = 1.0; ln.new(bc, wh.inputs[6]); wh.inputs[7].default_value = (0.66, 0.62, 0.59, 1)
        mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ln.new(mr.outputs[0], mx.inputs[0]); ln.new(wh.outputs[2], mx.inputs[6]); ln.new(br.outputs[2], mx.inputs[7]); ln.new(mx.outputs[2], p.inputs['Base Color'])
    me.data.materials.append(m); k = len(me.data.materials) - 1; n = 0
    for f in me.data.polygons:
        if all(v in ev for v in f.vertices):
            f.material_index = k; n += 1
    return n


def _hair_mat(name, col, rough=0.30):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name); m.use_nodes = True; nd = m.node_tree.nodes; [nd.remove(n) for n in list(nd) if n.type != 'OUTPUT_MATERIAL']; h = nd.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = tuple(col) + (1,); h.inputs['Roughness'].default_value = rough
        if 'Random Color' in h.inputs:
            h.inputs['Random Color'].default_value = 0.0
        m.node_tree.links.new(h.outputs[0], nd['Material Output'].inputs[0])
    return m


def _strands(ch, tag, w, count, length, kids, mat, normal, align=(0, 0, 0), rnd=0.3, rough=0.10, root=1.0):
    me = ch.face_mesh; vg = me.vertex_groups.new(name=tag); [vg.add([i], x, 'REPLACE') for i, x in w.items() if x > 0.03]
    if not w:
        return
    me.data.materials.append(mat); md = me.modifiers.new(tag, 'PARTICLE_SYSTEM'); ps = md.particle_system; st = ps.settings; st.type = 'HAIR'; st.count = count; st.use_advanced_hair = True; st.emit_from = 'FACE'; st.use_emit_random = True; ps.vertex_group_density = tag; ps.vertex_group_length = tag; ps.seed = 3
    st.hair_length = length; st.normal_factor = normal / 4; st.object_align_factor = align; st.factor_random = rnd; st.child_type = 'INTERPOLATED'; st.child_percent = kids; st.rendered_child_count = kids; st.clump_factor = 0.18; st.roughness_1 = rough * length; st.roughness_endpoint = rough * length
    st.root_radius = 0.00016 * root; st.tip_radius = 0.00005 * root; st.radius_scale = 1.0 / me.matrix_world.to_scale().x; st.display_step = 3; st.render_step = 3; st.use_hair_bspline = True; st.material = len(me.data.materials)


def groom(ch, scalp=True, brows=True, stubble=0.0, length=0.013, col=(0.035, 0.024, 0.018)):
    """strand hair where the head texture is painted as hair; lengths are in metres"""
    me = ch.face_mesh; d = me.data; tex = _px(TX + ch.role + '/head_color.png'); H, W = tex.shape[:2]; lum = tex.mean(-1); uv = d.uv_layers.active.data; hi = [i for i, m in enumerate(d.materials) if m and m.name == ch.role + '_head']; dark, tot = {}, {}
    for f in d.polygons:
        if f.material_index in hi:
            for li in f.loop_indices:
                u, v = uv[li].uv; x, y = int(min(W - 1, max(0, (u % 1) * W))), int(min(H - 1, max(0, (1 - v % 1) * H))); vi = d.loops[li].vertex_index; dark[vi] = min(dark.get(vi, 9), float(lum[max(0, y - 6):y + 7, max(0, x - 6):x + 7].mean()))
    arm = ch.arm; mw = me.matrix_world; g = {n: me.vertex_groups[n].index for n in me.vertex_groups.keys()}; W_ = lambda v, n: next((q.weight for q in d.vertices[v].groups if q.group == g.get(n, -1)), 0.0)
    P = {i: mw @ d.vertices[i].co for i in dark}; e = [arm.matrix_world @ arm.data.bones[n].head_local for n in ('Bip01 REye', 'Bip01 LEye')]; ec = (e[0] + e[1]) / 2; hd = arm.matrix_world @ arm.data.bones['Bip01 Head'].head_local; fw = (ec - hd); fw.z = 0; fw.normalize(); up = Vector((0, 0, 1)); med = float(np.median([x for x in dark.values()])); sc = mw.to_scale().x
    top = max((p - ec).dot(up) for p in P.values()); S, B, J = {}, {}, {}
    for i, p in P.items():
        r = p - ec; z, f_, s_ = r.z, r.dot(fw), abs(r.cross(up).dot(fw)); isd = np.clip((med * 0.78 - dark[i]) / (med * 0.25), 0, 1)
        if z > 0.035 or (f_ < -0.055 and z > -0.045):
            S[i] = float(isd)
        if 0.008 < z < 0.036 and f_ > -0.035:
            B[i] = float(isd) * 0.9
        if z < -0.045 and z > -0.125 and f_ > -0.075:
            J[i] = float(min(1, (-0.045 - z) / 0.02)) * (0.0 if (abs(z + 0.068) < 0.011 and s_ < 0.024) else 1.0)
    print('GROOM', ch.role, 'scalp', sum(x > .1 for x in S.values()), 'brow', sum(x > .1 for x in B.values()), 'jaw', len(J), 'scale', round(sc, 4), 'med', round(med, 2)); q = 1.0; hm = _hair_mat('hair_' + ch.role, col)
    if scalp and S:
        _strands(ch, 'gScalp', S, 5200, length * q, 14, hm, 0.9 * length, rnd=0.06 * length)
    if brows and B:
        _strands(ch, 'gBrow', B, 420, 0.0065, 3, hm, 0.004, rnd=0.0004)
    if stubble and J:
        _strands(ch, 'gStub', J, 3000, 0.0016 * stubble * q, 4, hm, 0.0014 * stubble, rnd=0.0001, root=0.7)


def upgrade(ch, hair=True, sub=1, **k):
    skin(ch.role); n = eyes(ch)
    if hair:
        groom(ch, **k)
    me = ch.face_mesh
    if sub:
        md = me.modifiers.new('sub', 'SUBSURF'); md.levels = 0; md.render_levels = sub; md.boundary_smooth = 'PRESERVE_CORNERS'
        with bpy.context.temp_override(object=me, active_object=me):      # after the armature, before the hair
            bpy.ops.object.modifier_move_to_index(modifier='sub', index=1)
    print('HD', ch.name, 'eye faces', n)


# ------------------------------------------------------------------ motion
def noise(seed, hz=0.8):
    r = random.Random(seed); c = [(hz * r.uniform(0.5, 1.9), r.uniform(0, 6.28), r.uniform(0.5, 1)) for _ in range(4)]; t = sum(a for *_, a in c)
    return lambda f: sum(a * math.sin(2 * math.pi * h * f / 30 + p) for h, p, a in c) / t


def _sample(ks, f):
    K = sorted(ks)
    if f <= K[0]:
        return ks[K[0]].copy()
    for a, b in zip(K, K[1:]):
        if f <= b:
            u = (f - a) / max(1e-6, b - a); return ks[a].slerp(ks[b], u * u * (3 - 2 * u))
    return ks[K[-1]].copy()


def alive(ch, F, seed=1, amp=1.0, breath=1.0, spring=True):
    """head, neck and spine: keyed poses run through an under-damped spring (settle + overshoot), then breathing and sway are layered on"""
    if not hasattr(ch, '_add'):
        ch._add = {}
    rnd = random.Random(seed); bp = rnd.uniform(0, 6.28)
    for bn, a, br in (('Bip01 Head', 1.5, -0.5), ('Bip01 Neck', 0.7, -0.4), ('Bip01 Spine1', 0.5, 1.1), ('Bip01 Spine2', 0.4, 0.9)):
        if bn not in ch.arm.pose.bones:
            continue
        ks = ch._add.get(bn) or {1: Quaternion()}; N = [noise(seed * 31 + i + hash(bn) % 97, 0.55) for i in range(3)]; x = _sample(ks, 1); v = Vector((0, 0, 0)); out = {}
        for f in range(1, F + 1):
            t = _sample(ks, f)
            if spring:
                for _ in range(2):                                   # stiffness 170, damping 15: about 12 % overshoot
                    d = t @ x.inverted(); d = -d if d.w < 0 else d; ax, an = d.to_axis_angle(); v += (Vector(ax) * an * 170 - v * 15) / 60; w = v.length / 60
                    if w > 1e-7:
                        x = Quaternion(v.normalized(), w) @ x
            else:
                x = t
            b = math.sin(2 * math.pi * 0.30 * f / 30 + bp) * br * breath; e = [math.radians(N[i](f) * a * amp) for i in range(3)]; from mathutils import Euler
            out[f] = (x @ Euler((e[0] * 0.7, e[1] * 0.6, e[2] + math.radians(b))).to_quaternion()).normalized()
        ch._add[bn] = out


def look(ch, f, yaw=0.0, pitch=0.0, ramp=2):
    """eyes: yaw +1 = the character's left, pitch +1 = up; saccades are 2 frames"""
    kb = ch.face_mesh.data.shape_keys.key_blocks; v = {'AK_15_EyeLookOutLeft': max(0, yaw), 'AK_14_EyeLookInRight': max(0, yaw), 'AK_13_EyeLookInLeft': max(0, -yaw), 'AK_16_EyeLookOutRight': max(0, -yaw), 'AK_17_EyeLookUpLeft': max(0, pitch), 'AK_18_EyeLookUpRight': max(0, pitch), 'AK_11_EyeLookDownLeft': max(0, -pitch), 'AK_12_EyeLookDownRight': max(0, -pitch)}
    for n, x in v.items():
        if n in kb:
            k = kb[n]; k.keyframe_insert('value', frame=max(0, f - ramp)); k.value = x; k.keyframe_insert('value', frame=f)


def darts(ch, F, seed=1, amp=0.16):
    r = random.Random(seed); f = r.randint(3, 8)
    while f < F:
        look(ch, f, r.uniform(-amp, amp), r.uniform(-amp, amp) * 0.6); f += r.randint(9, 22)


def act(ch, f, ramp=5, **keys):
    """raw face keys by short name: act(ch, 10, BrowInnerUp=.9, JawOpen=.3)  (adds Left/Right automatically)"""
    kb = ch.face_mesh.data.shape_keys.key_blocks
    for s, x in keys.items():
        for k in kb:
            n = k.name
            if n.startswith('AK_') and (n[6:] == s or n[6:] in (s + 'Left', s + 'Right')):
                k.keyframe_insert('value', frame=max(0, f - ramp)); k.value = x * (0.86 if n.endswith('Right') else 1.0); k.keyframe_insert('value', frame=f)
