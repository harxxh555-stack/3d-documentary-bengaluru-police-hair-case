"""the cars on the ghat road: the user's Maybach GLS 600 (hero), the Maybach sedan (second car), a see-through x-ray "normal" car.
GLS: 'Mersedes- Benz Maybach GLS 600' by Black Snow (Sketchfab, CC BY 4.0) -> credit in the description.
Maybach: 'Mercedes-Benz Maybach 2022' by Mpgs.studio3DModels (Sketchfab, CC BY 4.0) -> credit in the description.
Both return the same dict: root, susp (body pitch/roll), wheels [front -Y, front +Y, rear -Y, rear +Y], r"""
from fail_sets import *
import subprocess
MB_BLEND = AS + 'maybach_ready.blend'
FA_, RA_, WR_ = 1.81, -1.50, 0.365


def may_paint(m, up, lo, zs=0.80):
    """two-tone Maybach paint: split at height zs in car space (object coordinates = car space)"""
    nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]
    for l in list(p.inputs['Base Color'].links):
        ln.remove(l)
    tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Object'], sx.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = zs - 0.003; mr.inputs[2].default_value = zs + 0.003; ln.new(sx.outputs[2], mr.inputs[0])
    mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*lo, 1); mx.inputs[7].default_value = (*up, 1); ln.new(mr.outputs[0], mx.inputs[0]); ln.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Metallic'].default_value = 0.35; p.inputs['Roughness'].default_value = 0.16; p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.015; p.inputs['Specular IOR Level'].default_value = 0.4


def maybach_car(coll, name='may', up=(0.010, 0.010, 0.012), lo=None):
    """appends the prepared copy (made once by prep_may.py)"""
    with bpy.data.libraries.load(MB_BLEND, link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o]; [coll.objects.link(o) for o in obs]; g = {o.name.split('.0')[0]: o for o in obs}
    root = new_empty(name, coll); susp = new_empty(name + '_susp', coll); susp.parent = root; wh = []
    for i, (x, y) in enumerate(((FA_, -1), (FA_, 1), (RA_, -1), (RA_, 1))):
        e = new_empty(name + '_w%d' % i, coll, (x, 0, WR_)); e.parent = root; wh.append(e)
    for o in obs:
        k = o.get('grp', 'body'); cal = k != 'body' and any(sl.material and sl.material.name.startswith('Material_2125663093') for sl in o.material_slots)
        if cal:                                              # the brake caliper does not turn with the wheel
            i = int(k); o.parent = root; o.location = (FA_ if i < 2 else RA_, 0, WR_); o['fix'] = 1
        else:
            o.parent = susp if k == 'body' else wh[int(k)]
        o.matrix_parent_inverse = Matrix.Identity(4)
    y0 = [o['ty'] for o in obs if o.get('grp') == '1' and 'ty' in o.keys()]; ty = y0[0] if y0 else 0.80
    for i, e in enumerate(wh):                              # pivots to the wheel centres so the front pair can steer
        s = -1 if i % 2 == 0 else 1; e.location.y = s * ty
        for o in e.children:
            o.location.y -= s * ty
    for m in {sl.material for o in obs if o.type == 'MESH' for sl in o.material_slots if sl.material}:
        if m.name.lower().startswith('car_paint'):
            may_paint(m, up, lo or up)
    return dict(root=root, susp=susp, wheels=wh, r=WR_, obs=obs)


# ---------------------------------------------------------------- the user's Maybach GLS 600
GLS_BLEND = AS + 'gls_ready.blend'
GF_, GR_, GW_, GY_ = 1.68, -1.47, 0.425, 0.82


def _bsdf(m):
    return [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]


def _set(m, col=None, met=None, rough=None, coat=None, spec=None, em=None, e=None, alpha=None):
    p = _bsdf(m)
    for l in list(p.inputs['Base Color'].links) if col is not None else []:
        m.node_tree.links.remove(l)
    for k, v in (('Base Color', None if col is None else (*col, 1)), ('Metallic', met), ('Roughness', rough), ('Coat Weight', coat), ('Specular IOR Level', spec), ('Emission Color', None if em is None else (*em, 1)), ('Emission Strength', e), ('Alpha', alpha)):
        if v is not None:
            for l in list(p.inputs[k].links):
                m.node_tree.links.remove(l)
            p.inputs[k].default_value = v
    if coat:
        p.inputs['Coat Roughness'].default_value = 0.02
    return m


def car_glass(m, tint=(0.42, 0.47, 0.50), rough=0.0, refl=1.0):
    """clear car glass: tinted see-through + sky reflection at grazing angles (no caustics needed)"""
    nd, ln = m.node_tree.nodes, m.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); mix = nd.new('ShaderNodeMixShader'); tr = nd.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1); gl = nd.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough; gl.inputs[0].default_value = (0.9, 0.95, 1.0, 1); fr_ = nd.new('ShaderNodeFresnel'); fr_.inputs[0].default_value = 1.5
    kf = nd.new('ShaderNodeMath'); kf.operation = 'MULTIPLY'; kf.inputs[1].default_value = refl; ln.new(fr_.outputs[0], kf.inputs[0]); ln.new(kf.outputs[0], mix.inputs[0]); ln.new(tr.outputs[0], mix.inputs[1]); ln.new(gl.outputs[0], mix.inputs[2]); ln.new(mix.outputs[0], out.inputs[0]); return m


def screen_png(kind):
    """simple instrument / map pictures for the two displays (no brand marks)"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    p = AS + 'scr_%s.png' % kind
    if os.path.exists(p):
        return p
    ft = lambda n, s: ImageFont.truetype('/usr/share/fonts/opentype/inter/' + n, s); W, H = 1320, 600; im = Image.new('RGB', (W, H), (4, 5, 9)); d = ImageDraw.Draw(im)
    if kind == 'gauge':
        for cx in (330, 990):
            for r, w, c in ((250, 10, (40, 60, 110)), (222, 26, (32, 120, 255))):
                d.arc((cx - r, 310 - r, cx + r, 310 + r), 140, 400 if r == 250 else 318, fill=c, width=w)
            for k in range(27):
                a = math.radians(140 + 10 * k); d.line((cx + 200 * math.cos(a), 310 + 200 * math.sin(a), cx + 176 * math.cos(a), 310 + 176 * math.sin(a)), fill=(150, 175, 215), width=4)
        d.text((330, 300), '72', font=ft('InterDisplay-Black.otf', 150), fill=(245, 248, 255), anchor='mm'); d.text((330, 400), 'km/h', font=ft('InterDisplay-Black.otf', 44), fill=(150, 170, 205), anchor='mm'); d.text((990, 300), 'D', font=ft('InterDisplay-Black.otf', 170), fill=(245, 248, 255), anchor='mm')
        d.ellipse((620, 120, 700, 200), outline=(255, 40, 30), width=10); d.line((660, 136, 660, 168), fill=(255, 40, 30), width=10); d.ellipse((654, 176, 666, 188), fill=(255, 40, 30))
    else:
        d.rectangle((0, 0, W, H), fill=(16, 26, 34)); rn = random.Random(4)
        for k in range(26):
            x, y, r = rn.uniform(0, W), rn.uniform(0, H), rn.uniform(60, 190); d.ellipse((x - r, y - r * .6, x + r, y + r * .6), fill=(18 + rn.randint(0, 10), 44 + rn.randint(0, 16), 40))
        im = im.filter(ImageFilter.GaussianBlur(26)); d = ImageDraw.Draw(im); pts = [(W * (0.08 + 0.84 * u), H * (0.52 + 0.30 * math.sin(u * 11) * (1 - 0.35 * u))) for u in [i / 160 for i in range(161)]]
        d.line(pts, fill=(70, 86, 104), width=40, joint='curve'); d.line(pts[:86], fill=(38, 140, 255), width=22, joint='curve'); x, y = pts[85]; d.polygon([(x + 34, y), (x - 24, y - 26), (x - 8, y), (x - 24, y + 26)], fill=(255, 255, 255))
    im.save(p); return p


def _screen(o, png, e=1.3):
    me = o.data; q = [v.co.copy() for v in me.vertices]; y0, y1, z0, z1 = min(v.y for v in q), max(v.y for v in q), min(v.z for v in q), max(v.z for v in q); uv = me.uv_layers.new(name='scr') if len(me.uv_layers) == 0 else me.uv_layers[0]
    for l in me.loops:
        c = me.vertices[l.vertex_index].co; uv.data[l.index].uv = ((y1 - c.y) / (y1 - y0), (c.z - z0) / (z1 - z0))
    o.material_slots[0].material = img_mat('m_' + os.path.basename(png)[:-4], png, emit=e, rough=0.2)


def gls_mats(obs, inside=False):
    ms = {sl.material.name.split('.0')[0] if False else sl.material.name: sl.material for o in obs for sl in o.material_slots if sl.material}
    def f(pre):
        return [m for n, m in ms.items() if n.startswith(pre)]
    [_set(m, (0.79, 0.79, 0.78), 0.0, 0.28, 1.0, 0.5) for m in f('gls_paint.')]                                     # pearl white, as supplied
    [_set(m, (0.90, 0.90, 0.91), 1.0, 0.09) for m in f('gls_kaki') + f('gls_black_chrome.036') + f('gls_torpedka1.118')]; [_set(m, (0.72, 0.72, 0.74), 1.0, 0.13) for m in f('gls_kaki.104') + f('gls_black_chrome.078')]
    [_set(m, (0.010, 0.010, 0.012), 0.0, 0.18, 0.8) for m in f('gls_black_chrome.001') + f('black_chrome')]; [_set(m, (0.016, 0.016, 0.017), 0.0, 0.62, 0.0, 0.35) for m in f('Scene_-_Root')]
    [_set(m, (0.60, 0.47, 0.34), 0.0, 0.46, 0.0, 0.4) for m in f('gls_interior.001')]; [_set(m, (0.70, 0.57, 0.43), 0.0, 0.42) for m in f('gls_interior1')]; [_set(m, (0.030, 0.022, 0.018), 0.0, 0.5, 0.0, 0.4) for m in f('gls_interior.025') + f('gls_leather_niz')]
    [_set(m, (0.060, 0.034, 0.020), 0.0, 0.42, 0.0, 0.4) for m in f('gls_leather_brown')]; [_set(m, (0.46, 0.38, 0.29), 0.0, 0.75) for m in f('gls_leather_black')]; [_set(m, em=(0.42, 0.16, 1.0), e=5.0) for m in f('gls_rgblentaa')]
    [_set(m, (0.010, 0.010, 0.012), 0.0, 0.22, 0.6) for m in f('gls_torpedka1.001') + f('gls_din')]
    for m in f('gls_wood_black'):
        _set(m, (0.10, 0.042, 0.018), 0.0, 0.22, 1.0); nd, ln = m.node_tree.nodes, m.node_tree.links; tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3, 26, 26); w = nd.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 1.6; w.inputs['Detail'].default_value = 8; w.inputs['Distortion'].default_value = 1.2; ln.new(tc.outputs['Object'], mp.inputs[0]); ln.new(mp.outputs[0], w.inputs[0]); mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0.035, 0.012, 0.005, 1); mx.inputs[7].default_value = (0.26, 0.115, 0.045, 1); ln.new(w.outputs[0], mx.inputs[0]); ln.new(mx.outputs[2], _bsdf(m).inputs['Base Color'])
    [car_glass(m, (0.93, 0.95, 0.96), 0.0, 0.05) if inside else car_glass(m) for m in f('gls_glass_1')]; [_set(m, em=(1.0, 0.97, 0.92), e=9.0) for m in f('lsiggls')]; [_set(m, em=(1.0, 0.97, 0.9), e=1.5) for m in f('gls_fara')]
    [_set(m, (0.30, 0.004, 0.004), 0.0, 0.08, 1.0, alpha=0.55) for m in f('etk800_glass')]; [_set(m, (0.4, 0.0, 0.0), 0.0, 0.3, em=(1.0, 0.012, 0.006), e=3.0) for m in f('gls_run') + f('gls_stop')]; [_set(m, (0.35, 0.01, 0.01), 0.0, 0.25, em=(1.0, 0.012, 0.006), e=0.6) for m in f('gls_rear')]
    [_set(m, (0.30, 0.30, 0.31), 0.9, 0.42) for m in f('etk800.009') + f('etk800_interior')]; [_set(m, (0.42, 0.42, 0.44), 1.0, 0.25) for m in f('amdb11_brake')]; [_set(m, (0.55, 0.012, 0.010), 0.1, 0.25, 1.0) for m in f('amdb11_caliper')]


def gls_car(coll, name='gls', rhd=True, cabin=True, engine=False, mech=True, inside=False):
    """returns the usual dict; hubs carry the calipers (steer, no spin); parts = objects by group"""
    with bpy.data.libraries.load(GLS_BLEND, link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o]; root = new_empty(name, coll); susp = new_empty(name + '_susp', coll); susp.parent = root; hub, wh, parts = [], [], {}
    for i, (x, y) in enumerate(((GF_, -1), (GF_, 1), (GR_, -1), (GR_, 1))):
        h = new_empty(name + '_h%d' % i, coll, (x, y * GY_, GW_)); h.parent = root; w = new_empty(name + '_w%d' % i, coll, (x, y * GY_, GW_)); w.parent = root; hub.append(h); wh.append(w)
    keep = []
    for o in obs:
        g = o['grp']
        if (g == 'engine' and not engine) or (g == 'cabin' and not cabin) or (g == 'mech' and not mech):
            bpy.data.objects.remove(o, do_unlink=True); continue
        coll.objects.link(o); keep.append(o); parts.setdefault(g if g in ('body', 'glass', 'cabin', 'engine', 'mech') else g[0], []).append(o); q = o.data
        stalk = g == 'body' and any(k in o.name for k in ('gls_ras', 'gls_torpedka1.001', 'gls_rgblentaa'))
        if rhd and (g == 'cabin' or stalk):                    # India drives on the left: steering wheel on the right
            q.transform(Matrix.Diagonal((1, -1, 1, 1))); q.flip_normals()
        if len(g) == 2 and g[1].isdigit():
            i = int(g[1]); e = hub[i] if g[0] == 'c' else wh[i]; q.transform(Matrix.Translation(-e.location)); o.parent = e
        else:
            o.parent = susp
        if g in ('body', 'w0', 'w1', 'w2', 'w3', 'cabin', 'engine', 'mech') and 'amdb' not in o.name:
            [setattr(pl, 'use_smooth', True) for pl in q.polygons]; md = o.modifiers.new('es', 'EDGE_SPLIT'); md.split_angle = math.radians(36)
    gls_mats(keep, inside)
    for o in keep:
        if 'gauges_screen' in o.name:
            _screen(o, screen_png('gauge'))
        elif 'gps_screen' in o.name:
            _screen(o, screen_png('map'))
    return dict(root=root, susp=susp, wheels=wh, hubs=hub, r=GW_, obs=keep, parts=parts)


# ---------------------------------------------------------------- the see-through "normal" car
def xmat(name, col, e=1.0, a0=0.10, a1=0.92, blend=0.45, gloss=0.0):
    """see-through skin: clear in the middle, bright at the rim, optional sky reflection"""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = ghost(name, col, e, a0, a1, blend)
    if gloss:
        nd, ln = m.node_tree.nodes, m.node_tree.links; out = [n for n in nd if n.type == 'OUTPUT_MATERIAL'][0]; s0 = out.inputs[0].links[0].from_socket; g = nd.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0.04; fr_ = nd.new('ShaderNodeFresnel'); fr_.inputs[0].default_value = 1.45; k = nd.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = gloss; ln.new(fr_.outputs[0], k.inputs[0]); mx = nd.new('ShaderNodeMixShader'); ln.new(k.outputs[0], mx.inputs[0]); ln.new(s0, mx.inputs[1]); ln.new(g.outputs[0], mx.inputs[2]); ln.new(mx.outputs[0], out.inputs[0])
    return m


HFA, HRA, HR_, HYW = 1.27, -1.26, 0.312, 0.745                       # small hatchback: axles, wheel radius, half track
_HT = [(2.02, .50, .43, .60), (1.98, .66, .35, .66), (1.90, .775, .28, .72), (1.72, .84, .245, .785), (1.45, .862, .23, .845), (1.02, .872, .22, .935), (0.5, .874, .22, .955), (-0.5, .874, .22, .975), (-1.2, .868, .23, .995), (-1.6, .85, .25, 1.005), (-1.84, .80, .29, .995), (-1.95, .71, .37, .945), (-2.0, .56, .46, .87)]
_HR = [(1.06, .93), (0.93, 1.005), (0.16, 1.445), (0.02, 1.482), (-0.35, 1.505), (-0.9, 1.485), (-1.42, 1.42), (-1.55, 1.375), (-1.90, 1.02), (-1.95, .97)]


def _st(tab, w=0.07):
    return lambda x: tuple(sum(v) / 9 for v in zip(*[_lt(tab, x + d) for d in np.linspace(-w, w, 9)]))


def _lt(tab, x):
    t = sorted(tab)
    if x <= t[0][0]:
        return t[0][1:]
    for a, b in zip(t, t[1:]):
        if x <= b[0]:
            u = (x - a[0]) / (b[0] - a[0]); return tuple(p + (q - p) * u for p, q in zip(a[1:], b[1:]))
    return t[-1][1:]


def xwheel(coll, name, side, tm, rm, r=HR_, w=0.19):
    """tyre with grooves + five double spokes + drum"""
    e = new_empty(name, coll); h = w / 2; ob = [lathe(name + '_ty', [(-h * .80, r * .70), (-h * .98, r * .78), (-h, r * .88), (-h * .86, r * .965), (-h * .62, r), (-h * .34, r), (-h * .32, r * .975), (-h * .24, r * .975), (-h * .22, r), (h * .22, r), (h * .24, r * .975), (h * .32, r * .975), (h * .34, r), (h * .62, r), (h * .86, r * .965), (h, r * .88), (h * .98, r * .78), (h * .80, r * .70)], tm, coll)]
    y = side * h; ob.append(lathe(name + '_rm', [(y * .86, r * .705), (y * .90, r * .665), (y * .60, r * .64), (-y * .7, r * .64)], rm, coll)); ob.append(C.cyl(name + '_hb', r * .15, 0.03, (0, y * .74, 0), rm, coll, verts=36, rot=(math.pi / 2, 0, 0)))
    for k in range(5):
        a = k * 2 * math.pi / 5
        for d in (-.16, .16):
            ob.append(bar(name + '_s', (r * .10 * math.cos(a), y * .76, r * .10 * math.sin(a)), (r * .66 * math.cos(a + d), y * .86, r * .66 * math.sin(a + d)), 0.020, rm, coll, depth=0.018))
    for o in ob:
        o.parent = e
    return e


def xray_car(coll, name='xc', body=(0.10, 0.48, 1.0), e=1.15, a0=0.20, hot=1.7, inner=True, gloss=0.9):
    """generic small hatchback (own shape) as clear blue glass: seats, engine, exhaust, orange handbrake lever + cable, rear wheels glowing red.
    axles +-, wheels = [front -Y, front +Y, rear -Y, rear +Y]"""
    root = new_empty(name, coll); susp = new_empty(name + '_susp', coll); susp.parent = root; ob = []; T_, R_ = _st(_HT), _st(_HR, 0.045); add = lambda o: (ob.append(o), o)[1]
    sk = xmat('xc_skin', body, e, a0, 0.96, 0.36, gloss); gl = xmat('xc_glass', (0.50, 0.84, 1.0), e * 0.7, a0 * 0.30, 0.70, 0.25, gloss); li = xmat('xc_line', (0.70, 0.93, 1.0), e * 1.35, 0.75, 1.0); it = xmat('xc_in', (0.34, 0.70, 1.0), e * 0.80, 0.10, 0.70, 0.45)
    fw = xmat('xc_front', (0.10, 0.44, 1.0), e * 1.25, 0.30, 1.0); hot_ = xmat('xc_hot', (1.0, 0.020, 0.004), hot, 0.72, 1.0); cab = xmat('xc_cable', (1.0, 0.30, 0.004), hot * 1.6, 0.95, 1.0)

    def az(x):
        return max([0.0] + [HR_ + math.sqrt(max(0, .385 ** 2 - (x - q) ** 2)) * .96 for q in (HFA, HRA) if abs(x - q) < .385])

    def low(x):
        w, zb, zt = T_(x); zb = max(zb, az(x)); return kslib._section(w, w - .045, zb, zt, .08, .13, nc=8, ne=20)

    def gh(x):
        w, zb, zt = T_(x); zr = max(R_(x)[0], zt + .012); k = min(1, (zr - zt) / .5); return kslib._section(w - .05, lerp(w - .06, .60, k), zt - .03, zr, 0.0, .11, nc=7, ne=6)
    lamp, tail = xmat('xc_lamp', (.85, .96, 1.0), e * 2.2, .80, 1.0), xmat('xc_tail', (1.0, .02, .004), hot * 1.3, .85, 1.0)
    gy = lambda x, z: (lambda w, zt, zr: lerp(w - .05, lerp(w - .06, .60, min(1, (zr - zt) / .5)), max(0, min(1, (z - zt + .03) / max(.05, zr - .11 - zt + .03)))))(T_(x)[0], T_(x)[2], max(R_(x)[0], T_(x)[2] + .012))
    add(kslib.loft(name + '_body', [-2.0 + .02 * i for i in range(202)], low, coll, sk)); bo = ob[-1].data; bo.materials.append(lamp); bo.materials.append(tail)
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([v.co.copy() for v in bo.vertices], [tuple(q.vertices) for q in bo.polygons])

    def patch(nm, pts, d, mt):
        """smooth lamp glass lying on the bodywork: rows of (y, z) shot onto the shell along x"""
        V = []
        for r_ in pts:
            row = []
            for y, z in r_:
                h = bv.ray_cast(Vector((-3.2 * d, y, z)), Vector((d, 0, 0)), 4.0); row.append(tuple(h[0] + (h[1] if h[1].x * d < 0 else -h[1]) * .011) if h[0] is not None else None)
            V.append(row)
        if all(p is not None for r_ in V for p in r_):
            add(grid_mesh(name + nm, V, [mt], coll, sub=1))
        else:
            print('LAMP MISSING', nm, flush=True)
    sq = lambda a, e_: abs(math.cos(a)) ** e_ * (1 if math.cos(a) > 0 else -1)
    for sd in (-1, 1):                                                                 # tail lamps: rounded upright; headlamps: slim, rising outwards
        patch('_tl%d' % sd, [[(sd * (.640 + .105 * r_ * sq(a, .5)), .655 + .062 * r_ * sq(a - math.pi / 2, .5)) for a in np.linspace(0, 2 * math.pi, 33)] for r_ in (.02, .2, .4, .6, .8, 1.0)], 1, tail)
        patch('_hl%d' % sd, [[(sd * (.560 + .170 * r_ * sq(a, .6)), .655 + .040 * r_ * sq(a - math.pi / 2, .6) + .10 * (.170 * r_ * sq(a, .6))) for a in np.linspace(0, 2 * math.pi, 33)] for r_ in (.02, .2, .4, .6, .8, 1.0)], -1, lamp)
    add(kslib.loft(name + '_green', [-1.93 + .02 * i for i in range(150)], gh, coll, gl))
    for sd in (-1, 1):                                                                 # window lines, door seams, lamps, mirrors, handles
        xs = [.86 - .04 * i for i in range(66)]; z1 = lambda x: R_(x)[0] - .055; z0 = lambda x: T_(x)[2] + .015
        add(tube(name + '_wt', [(x, sd * (gy(x, z1(x)) + .004), max(z1(x), z0(x))) for x in xs], .0075, li, coll)); add(tube(name + '_wb', [(x, sd * (gy(x, z0(x)) + .008), z0(x)) for x in xs], .0075, li, coll))
        for x, l in ((-.18, 0), (-1.12, .10)):
            add(tube(name + '_pl', [(x - l * u, sd * (gy(x - l * u, lerp(z0(x), z1(x - l), u)) + .004), lerp(z0(x), z1(x - l), u)) for u in (0, .5, 1)], .011, li, coll))
        for x in (.72, -.18, -.98):
            add(tube(name + '_dr', [(x, sd * (lerp(T_(x)[0], T_(x)[0] - .045, u) + .003), lerp(T_(x)[1] + .09, T_(x)[2] - .10, u)) for u in (0, .5, 1)], .0045, li, coll))
        add(tube(name + '_si', [(x, sd * (T_(x)[0] + .002), T_(x)[1] + .085) for x in [.80 - .1 * i for i in range(17)]], .006, li, coll))
        for ax in (HFA, HRA):
            add(tube(name + '_ar', [(ax + .39 * math.cos(a), sd * (T_(ax)[0] + .001), HR_ + .375 * math.sin(a)) for a in np.linspace(.05, math.pi - .05, 22)], .012, li, coll))
        for x in (.02, -.86):
            add(C.box(name + '_hd', (.17, .018, .024), (x, sd * (T_(x)[0] - .030), .86), li, coll, bevel=.008))
        add(C.box(name + '_mi', (.13, .16, .11), (.70, sd * .955, 1.02), sk, coll, bevel=.035))
    add(tube(name + '_ws', [(R_x, y, z) for R_x, y, z in [(.95, -.72, .965), (.99, -.4, .955), (1.0, 0, .952), (.99, .4, .955), (.95, .72, .965)]], .008, li, coll)); add(tube(name + '_gr', [(2.0, y, .56 - .03 * abs(y)) for y in (-.42, -.2, 0, .2, .42)], .012, li, coll))
    lev = new_empty(name + '_lev', coll, (-.12, .0, .47)); lev.parent = susp
    if inner:
        for y in (-.36, .36):                                                          # seats
            V = [[(x, y + w * math.sin(a), z + .04 * abs(math.sin(a)) ** 3) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)] for x, z, w in ((.34, .34, .20), (.36, .43, .23), (.18, .45, .24), (-.05, .42, .24), (-.14, .47, .23))]; add(grid_mesh(name + '_cu', V, [it], coll)); V = [[(x + .05 * abs(math.sin(a)) ** 3, y + w * math.sin(a), z) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)] for z, x, w in ((.44, -.14, .22), (.62, -.18, .24), (.84, -.25, .235), (1.0, -.31, .19), (1.07, -.34, .13))]; add(grid_mesh(name + '_bk', V, [it], coll)); add(C.box(name + '_hr', (.08, .22, .15), (-.36, y, 1.16), it, coll, bevel=.04))
        add(C.box(name + '_rb', (.46, 1.16, .15), (-.88, 0, .47), it, coll, bevel=.05)); add(C.box(name + '_rs', (.12, 1.16, .52), (-1.16, 0, .78), it, coll, bevel=.05, rot=(0, math.radians(-16), 0))); add(C.box(name + '_da', (.34, 1.44, .20), (.86, 0, .88), it, coll, bevel=.07)); sw = add(torus(name + '_sw', .175, .014, (.60, -.36, .92), li, coll)); sw.rotation_euler = (0, math.radians(-64), 0)
        for s_, l, c, b in (((.42, .52, .36), (1.34, -.10, .56), 0, .05), ((.30, .30, .26), (1.30, .30, .44), 0, .06), ((.36, .40, .07), (1.36, -.10, .78), 0, .03), ((.22, .17, .17), (1.66, .50, .66), 0, .02)):
            add(C.box(name + '_en', s_, l, it, coll, bevel=b))
        [add(C.cyl(name + '_cy', .035, .10, (1.22 + .085 * k, -.10, .84), it, coll, verts=24)) for k in range(4)]; add(tube(name + '_ex', [(1.12, .05, .50), (.95, .06, .27), (.4, .06, .24), (-.5, .10, .24), (-.95, .22, .24), (-1.15, .36, .30), (-1.45, .40, .30)], .026, it, coll)); add(C.cyl(name + '_mu', .085, .42, (-1.62, .38, .31), it, coll, verts=36, rot=(0, math.pi / 2, 0)))
        add(tube(name + '_ax', [(HRA, -.62, HR_), (HRA + .10, -.40, .29), (HRA + .14, 0, .28), (HRA + .10, .40, .29), (HRA, .62, HR_)], .034, it, coll)); add(tube(name + '_fs', [(HFA, -.60, HR_), (HFA, 0, .36), (HFA, .60, HR_)], .022, it, coll)); add(C.box(name + '_fl', (2.5, 1.30, .02), (-.1, 0, .25), xmat('xc_floor', (.20, .55, 1.0), e * .5, .06, .4), coll, bevel=.008))
        for sd in (-1, 1):
            add(C.cyl(name + '_sp', .045, .30, (HFA, sd * .56, .66), it, coll, verts=24)); add(C.cyl(name + '_sq', .040, .24, (HRA, sd * .56, .58), it, coll, verts=24))
        for o in (bar(name + '_l1', (0, 0, 0), (.25, 0, .045), .026, cab, coll, depth=.030), C.cyl(name + '_l2', .021, .12, (.215, 0, .039), cab, coll, verts=28, rot=(0, math.pi / 2 - .18, 0))):
            o.parent = lev
        add(tube(name + '_c0', [(-.13, 0, .45), (-.24, 0, .33), (-.55, 0, .285), (-.86, 0, .285)], .0125, cab, coll)); add(C.box(name + '_eq', (.05, .13, .03), (-.87, 0, .285), cab, coll, bevel=.01))
        for sd in (-1, 1):
            add(tube(name + '_c%d' % sd, [(-.88, sd * .05, .285), (-1.02, sd * .22, .285), (-1.16, sd * .44, .30), (HRA, sd * .62, HR_)], .0125, cab, coll)); add(lathe(name + '_dm%d' % sd, [(-.05, 0), (-.05, .135), (.05, .135), (.05, 0)], hot_, coll)).location = (HRA, sd * .66, HR_)
    for o in ob:
        if o.parent is None:
            o.parent = susp
    wh = []
    for i, (x, sd) in enumerate(((HFA, -1), (HFA, 1), (HRA, -1), (HRA, 1))):
        w = xwheel(coll, name + '_w%d' % i, sd, fw if i < 2 else hot_, li if i < 2 else xmat('xc_hot2', (1.0, .16, .03), hot * 1.3, .8, 1.0)); w.parent = root; w.location = (x, sd * HYW, HR_); wh.append(w)
    return dict(root=root, susp=susp, wheels=wh, r=HR_, hot=hot_, front=fw, cable=cab, lever=lev, skin=sk, glass=gl)
