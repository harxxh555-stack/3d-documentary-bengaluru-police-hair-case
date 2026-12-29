"""brake disc, speedometer, see-through body, street"""
from pedal_lib import *
sys.path.insert(0, '/home/user/projectcrow/scripts'); sys.path.insert(0, '/home/user/projectks/v2/scripts')
import crow_lib, ks2lib
crow_lib.GZ = 0.0


# ---------------------------------------------------------------- brake corner: wheel axis = Y, outer face toward -Y
def brake_corner(coll, F, spin=lambda f: 0.0, clamp=lambda f: 0.0, hot=lambda f: 0.0, tyre=True):
    st = C.mat('bd_iron', (0.50, 0.50, 0.51), rough=0.4, metal=0.5); hat = C.mat('bd_hat', (0.17, 0.18, 0.20), rough=0.5, metal=0.6); al = C.mat('bd_al', (0.72, 0.73, 0.75), rough=0.22, metal=1.0); red = C.mat('bd_cal', RED, rough=0.28, coat=0.9); pad = C.mat('bd_pad', (0.16, 0.135, 0.11), rough=0.9); pl = C.mat('bd_plate', (0.62, 0.50, 0.16), rough=0.35, metal=0.8); rub = C.mat('bd_rub', (0.022, 0.022, 0.024), rough=0.75); drk = C.mat('bd_dk', (0.004, 0.004, 0.005), rough=0.9)
    dm = C.mat('bd_face', (0.66, 0.66, 0.67), rough=0.34, metal=0.65); p = [n for n in dm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; p.inputs['Emission Color'].default_value = (1.0, 0.16, 0.02, 1); r = new_empty('hub', coll, (0, 0, 0)); ob = []
    ob += [lathe('bd_o', [(-0.0145, 0.083), (-0.0145, 0.150), (-0.0060, 0.150), (-0.0060, 0.083)], dm, coll), lathe('bd_i', [(0.0145, 0.083), (0.0145, 0.150), (0.0060, 0.150), (0.0060, 0.083)], dm, coll), lathe('bd_h', [(-0.0145, 0.088), (-0.045, 0.084), (-0.047, 0.078), (-0.047, 0.0)], hat, coll)]
    for k in range(40):
        a = k * 2 * math.pi / 40; ob.append(C.box('bd_v', (0.060, 0.012, 0.004), (0.116 * math.cos(a), 0, 0.116 * math.sin(a)), st, coll, rot=(0, -a, 0)))
    for k in range(48):                                                     # cross-drilled holes in swept rows
        a = (k // 4) * 2 * math.pi / 12 + (k % 4) * 0.075; q = 0.097 + (k % 4) * 0.0145; ob.append(C.cyl('bd_ho', 0.0036, 0.0302, (q * math.cos(a), 0, q * math.sin(a)), drk, coll, verts=14, rot=(math.pi / 2, 0, 0)))
    for k in range(5):
        a = k * 2 * math.pi / 5 + .3; ob.append(C.cyl('bd_n', 0.0095, 0.022, (0.050 * math.cos(a), -0.055, 0.050 * math.sin(a)), al, coll, verts=6, rot=(math.pi / 2, 0, 0)))
    if tyre:                                                                 # open 5-spoke alloy + tyre
        ob.append(lathe('ty', [(-0.085, 0.215), (-0.105, 0.235), (-0.108, 0.275), (-0.092, 0.312), (-0.06, 0.322), (0.06, 0.322), (0.092, 0.312), (0.108, 0.275), (0.10, 0.22)], rub, coll)); ob.append(lathe('rm', [(-0.092, 0.222), (-0.088, 0.206), (-0.06, 0.196), (0.09, 0.196), (0.095, 0.215)], al, coll)); ob.append(C.cyl('rc', 0.040, 0.03, (0, -0.088, 0), al, coll, verts=40, rot=(math.pi / 2, 0, 0)))
        for k in range(5):
            a = k * 2 * math.pi / 5
            for d in (-0.13, 0.13):
                ob.append(bar('sp', (0.028 * math.cos(a), -0.090, 0.028 * math.sin(a)), (0.202 * math.cos(a + d), -0.078, 0.202 * math.sin(a + d)), 0.019, al, coll, depth=0.020))
    for o in ob:
        o.parent = r
    for f in range(0, F + 2):
        r.rotation_euler = (0, spin(f), 0); r.keyframe_insert('rotation_euler', frame=f); p.inputs['Emission Strength'].default_value = hot(f); p.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    lin(r); q = new_empty('cal', coll); q.rotation_euler = (0, math.radians(-32), 0); parts = []      # caliper sits front-top
    for sy in (-1, 1):
        parts.append(C.box('cl_s', (0.082, 0.026, 0.150), (0.132, sy * 0.054, 0), red, coll, bevel=0.012)); [parts.append(C.cyl('cl_p', 0.020, 0.012, (0.122, sy * 0.065, z), C.mat('bd_cal2', (0.5, 0.012, 0.01), rough=0.4), coll, verts=28, rot=(math.pi / 2, 0, 0))) for z in (-0.036, 0.036)]
        e = new_empty('pd%d' % sy, coll); e.parent = q; a = C.box('pdm', (0.052, 0.010, 0.118), (0.118, 0, 0), pad, coll, bevel=0.003); b = C.box('pdp', (0.060, 0.005, 0.130), (0.118, sy * 0.0075, 0), pl, coll, bevel=0.002); a.parent = b.parent = e
        for f in range(0, F + 2):
            e.location = (0, sy * lerp(0.0265, 0.0197, clamp(f)), 0); e.keyframe_insert('location', frame=f)
    parts += [C.box('cl_b', (0.020, 0.110, 0.030), (0.166, 0, 0.060), red, coll, bevel=0.008), C.box('cl_b', (0.020, 0.110, 0.030), (0.166, 0, -0.060), red, coll, bevel=0.008), C.cyl('cl_pin', 0.0045, 0.11, (0.158, 0, 0.028), al, coll, verts=16, rot=(math.pi / 2, 0, 0)), C.cyl('cl_pin', 0.0045, 0.11, (0.158, 0, -0.028), al, coll, verts=16, rot=(math.pi / 2, 0, 0)), C.cyl('cl_bl', 0.005, 0.03, (0.16, 0.075, 0.06), al, coll, verts=16), tube('cl_h', [(0.14, 0.07, 0.03), (0.15, 0.13, 0.05), (0.10, 0.20, 0.12), (0.0, 0.26, 0.2)], 0.007, rub, coll)]
    for o in parts:
        o.parent = q
    C.cyl('axl', 0.022, 0.4, (0, 0.24, 0), hat, coll, verts=24, rot=(math.pi / 2, 0, 0)); C.box('knk', (0.10, 0.05, 0.22), (0, 0.085, 0), hat, coll, bevel=0.02); return r


# ---------------------------------------------------------------- speedometer
def speedo_png():
    from PIL import Image, ImageDraw, ImageFont
    p = AS + 'speedo.png'
    if os.path.exists(p):
        return p
    ft = lambda n, s: ImageFont.truetype('/usr/share/fonts/opentype/inter/' + n, s); S = 1600; im = Image.new('RGB', (S, S), (7, 8, 11)); d = ImageDraw.Draw(im); c = S / 2; ang = lambda v: math.radians(225 - 270 * v / 180)
    d.arc((60, 60, S - 60, S - 60), 135, 405, fill=(60, 66, 76), width=8); d.arc((74, 74, S - 74, S - 74), 135 + 270 * 120 / 180, 405, fill=(225, 24, 18), width=42)
    for v in range(0, 181, 5):
        a = ang(v); M = v % 20 == 0; r1 = 700; r0 = r1 - (92 if M else 44); col = (255, 80, 60) if v >= 120 else (240, 244, 250); d.line((c + r0 * math.cos(a), c - r0 * math.sin(a), c + r1 * math.cos(a), c - r1 * math.sin(a)), fill=col, width=15 if M else 7)
        if M:
            d.text((c + 505 * math.cos(a), c - 505 * math.sin(a)), str(v), font=ft('InterDisplay-Black.otf', 118), fill=col, anchor='mm')
    d.text((c, c + 330), 'km/h', font=ft('InterDisplay-Black.otf', 92), fill=(170, 178, 190), anchor='mm'); im.save(p); return p


def speedo(coll, loc, R=0.075, F=1, val=lambda f: 0.0, rot=(math.pi / 2, 0, 0)):
    m = img_mat('speedo', speedo_png(), emit=1.6, rough=0.3); r = new_empty('sd', coll, loc); r.rotation_euler = rot; bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); vs = [bm.verts.new((R * math.cos(2 * math.pi * k / 96), R * math.sin(2 * math.pi * k / 96), 0)) for k in range(96)]; fc = bm.faces.new(vs)
    for l in fc.loops:
        l[uvl].uv = (0.5 + l.vert.co.x / (2 * R), 0.5 + l.vert.co.y / (2 * R))
    me = bpy.data.meshes.new('sd'); bm.to_mesh(me); bm.free(); me.materials.append(m); q = bpy.data.objects.new('sd_d', me); coll.objects.link(q); slv = C.mat('sd_slv', (0.7, 0.72, 0.75), rough=0.18, metal=1.0); bz = torus('sd_bz', R * 1.02, R * 0.045, (0, 0, 0.002), slv, coll); n = new_empty('sd_n', coll, (0, 0, 0.004)); nb = bar('sd_nb', (-R * 0.10, 0, 0), (R * 0.80, 0, 0), R * 0.030, emit_mat('sd_red', (1.0, 0.06, 0.02), 7.0), coll, depth=0.0016); nb.parent = n; cp = C.cyl('sd_cp', R * 0.105, 0.008, (0, 0, 0.006), C.mat('sd_c', (0.03, 0.03, 0.035), rough=0.25, coat=0.6), coll, verts=48)
    for o in (q, bz, n, cp):
        o.parent = r
    for f in range(0, F + 2):
        n.rotation_euler = (0, 0, math.radians(225 - 270 * val(f) / 180)); n.keyframe_insert('rotation_euler', frame=f)
    return r


# ---------------------------------------------------------------- see-through body
def ghost(name, col=(0.10, 0.45, 1.0), e=1.0, a0=0.035, a1=0.85, blend=0.35):
    m = glow_tube_mat(name, col, e, a0); nd = m.node_tree.nodes
    for n in nd:
        if n.type == 'LAYER_WEIGHT':
            n.inputs[0].default_value = blend
        if n.type == 'MAP_RANGE':
            n.interpolation_type = 'SMOOTHSTEP'; n.inputs[4].default_value = a1
    return m


def brain(coll, c, s=1.0):
    """two folded hemispheres + cerebellum + stem, faces +X"""
    import mathutils
    m = C.mat('brain', (0.95, 0.36, 0.42), rough=0.35, coat=0.35, sss=0.3); p = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; p.inputs['Emission Color'].default_value = (1.0, 0.16, 0.22, 1); N = mathutils.noise; root = new_empty('brain', coll, c); root.scale = (s,) * 3
    for sy in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0)
        for v in bm.verts:
            d = v.co.normalized(); w = d * 2.1 + Vector((sy * 7.3, 3.1, 1.7)); w += Vector((N.noise(w * 1.1), N.noise(w * 1.1 + Vector((5, 0, 0))), N.noise(w * 1.1 + Vector((0, 9, 0))))) * 0.9; g = abs(N.noise(w * 1.55)) ; g2 = abs(N.noise(w * 3.1 + Vector((2, 2, 2)))); fold = min(1.0, g * 5.0) ** 0.55 * 0.13 + min(1, g2 * 5) ** .6 * 0.035
            x, y, z = d.x * 0.088, d.y * 0.036, d.z * 0.062; z *= 1.0 if z > 0 else 0.72; x *= 1.0 + 0.05 * d.z; k = 0.86 + fold; y2 = y * k + sy * 0.0335; y2 = sy * max(0.0015, sy * y2); v.co = (x * k, y2, z * k + 0.004)
        me = bpy.data.meshes.new('hemi'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(f, 'use_smooth', True) for f in me.polygons]; o = bpy.data.objects.new('hemi', me); coll.objects.link(o); o.parent = root
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        for v in bm.verts:
            d = v.co.copy(); k = 1 + 0.07 * math.sin(d.z * 34); v.co = (d.x * 0.030 * k - 0.052, d.y * 0.026 * k + sy * 0.021, d.z * 0.021 * k - 0.045)
        me = bpy.data.meshes.new('cereb'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(f, 'use_smooth', True) for f in me.polygons]; o = bpy.data.objects.new('cereb', me); coll.objects.link(o); o.parent = root
    st = tube('bstem', [(-0.02, 0, -0.03), (-0.03, 0, -0.06), (-0.042, 0, -0.095)], 0.011, m, coll); st.parent = root; return root, p


# ---------------------------------------------------------------- street (road along X, driving +X, traffic keeps left)
def street(coll, x0=-60, x1=200, seed=4, trees=True, lamps=True, zebra=None, detail=True):
    rn = random.Random(seed); asp = coal_lib.pbr('st_asp', 'asphalt_02', scale=0.35, tint=(0.62, 0.64, 0.70), bump=0.35); wh = C.mat('st_wh', (0.82, 0.82, 0.80), rough=0.6); ye = C.mat('st_ye', (0.85, 0.55, 0.04), rough=0.6); pav = coal_lib.pbr('st_pav', 'floor_tiles_06', scale=0.6, tint=(1.0, 0.82, 0.70), bump=0.5); L = x1 - x0; cx = (x0 + x1) / 2
    C.box('st_r', (L, 9.0, 0.1), (cx, 0, -0.05), asp, coll)
    for sy in (-1, 1):
        C.box('st_p', (L, 3.4, 0.17), (cx, sy * 6.2, 0.035), pav, coll); C.box('st_e', (L, 0.10, 0.006), (cx, sy * 4.2, 0.003), wh, coll)
        k = 0; x = x0
        while x < x1:
            C.box('st_k', (0.98, 0.18, 0.19), (x + 0.5, sy * 4.55, 0.045), ye if k % 2 else C.mat('st_bk', (0.03, 0.03, 0.032), rough=0.6), coll, bevel=0.012 if abs(x) < 25 else 0); x += 1.0; k += 1
    x = x0
    while x < x1:
        if zebra is None or abs(x + 1 - zebra) > 3.2:
            C.box('st_d', (2.0, 0.13, 0.006), (x + 1, 0, 0.003), wh, coll)
        x += 5.0
    if zebra is not None:
        [C.box('st_z', (3.0, 0.48, 0.007), (zebra, -4.0 + k * 0.95, 0.0035), wh, coll) for k in range(9)]; C.box('st_zl', (0.30, 4.1, 0.007), (zebra - 2.4, 2.1, 0.0035), wh, coll)
    C.box('st_g', (L + 200, 300, 0.1), (cx, 0, -0.14), coal_lib.pbr('st_gr', 'concrete_floor_worn_001', scale=0.2, tint=(0.8, 0.74, 0.66)), coll)
    src = [crow_lib.building(coll, 0, 0, w, 9, fl, k, seed * 50 + k, detail=detail) for k, (w, fl) in enumerate(((9, 3), (8, 4), (10, 3), (8.5, 2), (9.5, 4), (8, 3)))]
    [setattr(o, 'location', (0, -500, 0)) for o in src]; cols = [(0.80, 0.05, 0.04), (0.02, 0.32, 0.62), (0.92, 0.52, 0.03), (0.03, 0.42, 0.25), (0.55, 0.05, 0.35)]
    for sy in (-1, 1):
        x = x0
        while x < x1:
            k = rn.randrange(6); o = src[k]; w = o.dimensions.x; n = bpy.data.objects.new('bldi', o.data); coll.objects.link(n); n.location = (x + w / 2, sy * 13.2, 0); n.rotation_euler = (0, 0, 0 if sy > 0 else math.pi)
            yf = sy * 8.55; nm = max(1, int(w / 3)); aw = cols[rn.randrange(5)]
            for q in range(nm):                                        # shops at street level
                xx = x + (q + 0.5) * w / nm; C.box('sh_o', (w / nm - 0.5, 0.12, 2.35), (xx, yf, 1.25), C.mat('sh_in', (0.20, 0.155, 0.11), rough=0.5) if rn.random() < .6 else pbr_shut(), coll); aw = cols[rn.randrange(5)]; a = C.box('sh_a', (w / nm - 0.25, 1.25, 0.05), (xx, yf - sy * 0.6, 2.72), C.mat('aw%.2f' % aw[0], aw, rough=0.6), coll, rot=(sy * math.radians(16), 0, 0)); C.box('sh_s', (w / nm - 0.4, 0.10, 0.5), (xx, yf - sy * 0.02, 3.1), C.mat('aw%.2f' % cols[(k + q) % 5][0], cols[(k + q) % 5], rough=0.5), coll)
            x += w + rn.uniform(0.1, 0.8)
    if trees:
        crow_lib.scatter('tree_small_02', coll, [(x + rn.uniform(-2, 2), sy * 6.6, 0.1, rn.uniform(1.0, 1.5), rn.uniform(0, 6)) for sy in (-1, 1) for x in np.arange(x0 + 5, x1, 13)])
    if lamps:
        ir = C.mat('st_ir', (0.10, 0.11, 0.13), rough=0.4, metal=0.6)
        for i, x in enumerate(np.arange(x0 + 11, x1, 26)):
            sy = 1 if i % 2 else -1; C.cyl('lp', 0.07, 6.4, (x, sy * 5.0, 3.2), ir, coll, verts=12); C.box('lpa', (0.08, 1.7, 0.07), (x, sy * 4.2, 6.4), ir, coll); C.box('lph', (0.22, 0.6, 0.08), (x, sy * 3.4, 6.38), ir, coll, bevel=0.02)


def pbr_shut():
    return coal_lib.pbr('shut', 'corrugated_iron', scale=0.7, tint=(0.75, 0.82, 0.88), bump=0.6)


def car(coll, name='car', col=(0.80, 0.012, 0.010), kind='fort'):
    """generic SUV, no badges; beams off for daylight.  D['root'] moves it, D['wheels'] spin about Y"""
    D = ks2lib.fortuner(name, coll, color=col) if kind == 'fort' else kslib.suv(name, coll, color=col, plate='')
    for b in D['beams']:
        b.data.energy = 0; b.hide_render = True
    for o in list(D['root'].children) + list(coll.objects):
        if o.name.startswith(name + '_headliner'):
            o.hide_render = True
    body = new_empty(name + '_susp', coll); body.parent = D['root']
    for o in list(D['root'].children):
        if o not in D['wheels'] and o is not body:
            o.parent = body
    D['susp'] = body; return D


def drive(D, F, X, Y=lambda f: 0.0, pitch=lambda f: 0.0, roll=lambda f: 0.0, slip=lambda f: 1.0):
    a = 0; px = X(-2)
    for f in range(-1, F + 3):
        x = X(f); yaw = math.atan2(Y(f + 1) - Y(f - 1), max(0.05, X(f + 1) - X(f - 1))) if X(f + 1) - X(f - 1) > 0.02 else 0.0; D['root'].location = (x, Y(f), 0); D['root'].rotation_euler = (0, 0, yaw); a += (x - px) / D['r'] * slip(f); px = x
        [D['root'].keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler')]; D['susp'].rotation_euler = (math.radians(roll(f)), -math.radians(pitch(f)), 0); D['susp'].location = (0, 0, 0.02 * math.sin(f * 1.3) * min(1, abs(X(f + 1) - x) * 3)); D['susp'].keyframe_insert('rotation_euler', frame=f); D['susp'].keyframe_insert('location', frame=f)
        for w in D['wheels']:
            w.rotation_euler = (w.rotation_euler.x, a, w.rotation_euler.z); w.keyframe_insert('rotation_euler', frame=f)
    lin(D['root']); [lin(w) for w in D['wheels']]
