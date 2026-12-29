"""3dhub 'Khan Sir accident' (dramatised 3D reconstruction): procedural vehicles and a night highway.
All vehicles are generic (no brand logos). Car local axes: +X forward, +Y left, +Z up, origin on the ground
under the middle of the wheelbase."""
import sys, math, random
sys.path.insert(0, '/home/user/project13/scripts')
from h13lib import k, set_interp, empty, parent, emit_mat, C, FONT_B
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

PH = '/home/user/assets_src/polyhaven/'
OUT = '/home/user/projectks/renders/frames'


# ------------------------------------------------------------------ materials
def tex_mat(name, tex, scale=1.0, rough_mul=1.0, tint=(1, 1, 1), bump=0.6, mapping='OBJECT'):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    ln.new(tc.outputs['Object' if mapping == 'OBJECT' else 'Generated'], mp.inputs['Vector'])
    base = PH + 'textures/%s/%s_' % (tex, tex)

    def img(kind, cs):
        n = nd.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(base + kind + '.jpg', check_existing=True)
        n.image.colorspace_settings.name = cs
        n.projection = 'BOX'; n.projection_blend = 0.3
        ln.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n
    d = img('diff', 'sRGB')
    mix = nd.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    ln.new(d.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = tuple(tint) + (1,)
    ln.new(mix.outputs[2], p.inputs['Base Color'])
    try:
        r = img('rough', 'Non-Color')
        mr = nd.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = rough_mul
        ln.new(r.outputs['Color'], mr.inputs[0]); ln.new(mr.outputs[0], p.inputs['Roughness'])
    except Exception:
        p.inputs['Roughness'].default_value = 0.8
    try:
        nm = img('nor', 'Non-Color')
        nn = nd.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump
        ln.new(nm.outputs['Color'], nn.inputs['Color']); ln.new(nn.outputs['Normal'], p.inputs['Normal'])
    except Exception:
        pass
    return m


def paint(name, col, rough=0.28, metal=0.0, coat=1.0):
    return C.mat(name, col, rough=rough, metal=metal, coat=coat)


def hdri_world(name='qwantani_night_puresky', strength=0.6, rot=0.0):
    w = bpy.data.worlds.new('World'); bpy.context.scene.world = w; w.use_nodes = True
    nd, ln = w.node_tree.nodes, w.node_tree.links
    env = nd.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(PH + 'hdris/%s_2k.hdr' % name, check_existing=True)
    mp = nd.new('ShaderNodeMapping'); tc = nd.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
    ln.new(tc.outputs['Generated'], mp.inputs['Vector']); ln.new(mp.outputs['Vector'], env.inputs['Vector'])
    ln.new(env.outputs['Color'], nd['Background'].inputs['Color'])
    nd['Background'].inputs['Strength'].default_value = strength
    return w


# ------------------------------------------------------------------ geometry helpers
def _lerp_table(tab, x):
    """tab: sorted list of (x, *vals) with x descending or ascending. Linear interpolation of vals."""
    t = sorted(tab, key=lambda r: r[0])
    if x <= t[0][0]:
        return t[0][1:]
    for a, b in zip(t, t[1:]):
        if a[0] <= x <= b[0]:
            u = (x - a[0]) / (b[0] - a[0])
            return tuple(av + (bv - av) * u for av, bv in zip(a[1:], b[1:]))
    return t[-1][1:]


def _section(wb, wt, zb, zt, rb, rt, nc=6, ne=4):
    """Closed loop (y, z) of a rounded trapezoid: bottom half-width wb, top half-width wt."""
    rb = min(rb, (zt - zb) * 0.45, wb * 0.45); rt = min(rt, (zt - zb) * 0.45, wt * 0.45)
    pts = []

    def edge(p0, p1, n):
        for i in range(n):
            u = i / n
            pts.append((p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u))

    def arc(c, r, a0, a1, n):
        for i in range(n):
            a = a0 + (a1 - a0) * i / n
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    # bottom edge (right-to-left is -y..+y): go counter-clockwise seen from +X: start bottom centre-left
    edge((-wb + rb, zb), (wb - rb, zb), ne)
    arc((wb - rb, zb + rb), rb, -math.pi / 2, 0, nc)
    edge((wb, zb + rb), (wt, zt - rt), ne)
    arc((wt - rt, zt - rt), rt, 0, math.pi / 2, nc)
    edge((wt - rt, zt), (-wt + rt, zt), ne)
    arc((-wt + rt, zt - rt), rt, math.pi / 2, math.pi, nc)
    edge((-wt, zt - rt), (-wb, zb + rb), ne)
    arc((-wb + rb, zb + rb), rb, math.pi, 1.5 * math.pi, nc)
    return pts


def loft(name, xs, secfn, coll, m=None, cap=True):
    """Loft closed sections along x. secfn(x) -> list of (y,z). Returns object."""
    bm = bmesh.new()
    rings = []
    for x in xs:
        rings.append([bm.verts.new((x, y, z)) for y, z in secfn(x)])
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap:
        for r in (rings[0], rings[-1]):
            c = bm.verts.new(sum((v.co for v in r), Vector()) / n)
            for i in range(n):
                bm.faces.new((r[i], r[(i + 1) % n], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = C.new_obj(name, me, coll)
    if m:
        C.assign(o, m)
    return o


def bar(name, p0, p1, th, m, coll, depth=None):
    """Box from p0 to p1 with square-ish cross-section th x depth."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = C.box(name, (d.length, th, depth or th), (p0 + p1) / 2, m, coll)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(d.normalized())
    return o


def arc_curve(name, center, r, a0, a1, y, bev, m, coll, n=16):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(n)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        sp.points[i].co = (center[0] + r * math.cos(a), y, center[1] + r * math.sin(a), 1)
    cu.bevel_depth = bev; cu.bevel_resolution = 2
    o = C.new_obj(name, cu, coll)
    if m:
        o.data.materials.append(m)
    return o


def wheel(name, r, w, coll, rim_r=None, dual=False, spokes=6, rim_col=(0.75, 0.76, 0.78)):
    """Wheel pivot empty (spins about local Y). Tyre + rim + spokes."""
    piv = empty(name, (0, 0, 0), coll)
    tyre = C.mat('tyre', (0.025, 0.025, 0.025), rough=0.75)
    rim = C.mat('rim_%s' % '_'.join('%.2f' % c for c in rim_col), rim_col, metal=1.0, rough=0.25)
    parts = []
    offs = (-w * 0.55, w * 0.55) if dual else (0,)
    for i, oy in enumerate(offs):
        t = C.cyl(name + '_tyre%d' % i, r, w, (0, oy, 0), tyre, coll, verts=48, rot=(math.pi / 2, 0, 0))
        bv = t.modifiers.new('bv', 'BEVEL'); bv.width = r * 0.12; bv.segments = 4; bv.limit_method = 'ANGLE'
        for p in t.data.polygons:
            p.use_smooth = True
        parts.append(t)
    rr = rim_r or r * 0.64
    side = w * 0.5 + (w * 0.55 if dual else 0)
    for s in (-1, 1):
        rd = C.cyl(name + '_rim%d' % s, rr, 0.03, (0, s * (side - 0.012), 0), rim, coll, verts=40, rot=(math.pi / 2, 0, 0))
        parts.append(rd)
        hub = C.cyl(name + '_hub%d' % s, rr * 0.22, 0.05, (0, s * (side + 0.0), 0), rim, coll, verts=20, rot=(math.pi / 2, 0, 0))
        parts.append(hub)
        for j in range(spokes):
            a = 2 * math.pi * j / spokes
            sp_ = C.box(name + '_sp%d_%d' % (s, j), (rr * 0.9, 0.03, rr * 0.16),
                        (math.cos(a) * rr * 0.5, s * (side + 0.008), math.sin(a) * rr * 0.5), rim, coll, rot=(0, -a, 0))
            parts.append(sp_)
        dark = C.mat('rim_dark', (0.02, 0.02, 0.02), rough=0.6)
        for j in range(spokes):
            a = 2 * math.pi * (j + 0.5) / spokes
            hole = C.box(name + '_ho%d_%d' % (s, j), (rr * 0.5, 0.031, rr * 0.3),
                         (math.cos(a) * rr * 0.55, s * (side - 0.006), math.sin(a) * rr * 0.55), dark, coll, rot=(0, -a, 0))
            parts.append(hole)
    parent(parts, piv)
    return piv


def spin_wheels(wheels, r, f0, f1, x0, x1, root_curve=None):
    """Roll wheels from travelled distance; called with a list of (frame, x) samples."""
    pass


# ------------------------------------------------------------------ SUV (generic, white, 7-seat style)
SUV_FA, SUV_RA, SUV_WR = 1.42, -1.33, 0.385


def suv(name, coll, color=(0.86, 0.87, 0.86), plate='BR 01 XX 0000'):
    root = empty(name, (0, 0, 0), coll)
    body_m = paint(name + '_paint', color, rough=0.25, coat=1.0)
    blk = C.mat('suv_black', (0.02, 0.02, 0.022), rough=0.45, coat=0.3)
    plast = C.mat('suv_plastic', (0.03, 0.03, 0.032), rough=0.7)
    chrome = C.mat('suv_chrome', (0.85, 0.86, 0.88), metal=1.0, rough=0.12)
    glass = C.mat('suv_glass', (0.02, 0.025, 0.03), rough=0.03, coat=1.0, spec=0.8)
    # lower body stations: x, half width, z bottom, z top (belt / bonnet line)
    tab = [(2.45, 0.78, 0.55, 0.86), (2.41, 0.86, 0.46, 0.93), (2.32, 0.91, 0.40, 0.99), (2.15, 0.93, 0.37, 1.03),
           (1.7, 0.935, 0.36, 1.07), (0.95, 0.935, 0.36, 1.12), (0.0, 0.935, 0.36, 1.135), (-1.5, 0.935, 0.36, 1.15),
           (-2.2, 0.93, 0.38, 1.16), (-2.36, 0.91, 0.43, 1.16), (-2.43, 0.86, 0.52, 1.12)]

    def arch_z(x):
        z = 0.0
        for ax in (SUV_FA, SUV_RA):
            dx = x - ax
            if abs(dx) < 0.47:
                z = max(z, SUV_WR + math.sqrt(0.47 ** 2 - dx * dx) * 0.92)
        return z

    def lower(x):
        w, zb, zt = _lerp_table(tab, x)
        zb = max(zb, arch_z(x))
        return _section(w, w - 0.03, zb, zt, 0.06, 0.13)
    xs = [-2.43 + i * 0.04 for i in range(int(4.88 / 0.04) + 1)]
    body = loft(name + '_body', xs, lower, coll, body_m)
    # greenhouse
    def roof_z(x):
        if x >= 0.05:
            return 1.80 - (x - 0.05) / 0.9 * (1.80 - 1.13)
        if x >= -2.2:
            return 1.80 - 0.05 * (0.05 - x) / 2.25
        return 1.75 - (-2.2 - x) / 0.13 * 0.55

    def gh(x):
        w, zb, zt = _lerp_table(tab, x)
        zr = max(roof_z(x), zt + 0.02)
        return _section(0.90, 0.74, zt - 0.02, zr, 0.0, 0.10)
    xg = [0.95 - i * 0.04 for i in range(int((0.95 + 2.33) / 0.04) + 1)]
    green = loft(name + '_glass', sorted(xg), gh, coll, glass)
    green.data.materials.append(body_m)
    for p in green.data.polygons:
        c = p.center
        if c.z > 1.70 and c.x < 0.06 and c.x > -2.21 and p.normal.z > 0.5:
            p.material_index = 1
    # pillars (blacked-out B/C, body-colour A/D)
    for s in (-1, 1):
        bar(name + '_Apil%d' % s, (0.95, s * 0.905, 1.13), (0.05, s * 0.755, 1.80), 0.07, body_m, coll, depth=0.05)
        bar(name + '_Dpil%d' % s, (-2.33, s * 0.905, 1.17), (-2.2, s * 0.76, 1.75), 0.10, body_m, coll, depth=0.06)
        for px in (-0.62, -1.6):
            bar(name + '_pil%.1f_%d' % (px, s), (px, s * 0.912, 1.15), (px + 0.03, s * 0.765, 1.79), 0.08, blk, coll, depth=0.04)
        C.box(name + '_rail%d' % s, (2.0, 0.05, 0.04), (-1.05, s * 0.62, 1.82), C.mat('suv_rail', (0.15, 0.15, 0.16), metal=0.8, rough=0.3), coll, bevel=0.01)
        # wheel-arch cladding
        for ax in (SUV_FA, SUV_RA):
            arc_curve(name + '_arch%.1f_%d' % (ax, s), (ax, SUV_WR), 0.47, 0.05, math.pi - 0.05, s * 0.93, 0.035, plast, coll)
        # door shut lines + handles + side cladding
        for dx in (0.88, -0.62, -1.62):
            C.box(name + '_seam%.2f_%d' % (dx, s), (0.006, 0.004, 0.62), (dx, s * 0.938, 0.83), blk, coll)
        for hx in (0.15, -0.95):
            C.box(name + '_hdl%.2f_%d' % (hx, s), (0.2, 0.02, 0.035), (hx, s * 0.944, 1.02), chrome, coll, bevel=0.008)
        C.box(name + '_clad%d' % s, (2.1, 0.02, 0.12), (-0.05, s * 0.94, 0.44), plast, coll)
        C.box(name + '_step%d' % s, (1.9, 0.14, 0.04), (-0.05, s * 0.96, 0.36), plast, coll)
        mir = C.box(name + '_mirror%d' % s, (0.16, 0.2, 0.13), (0.78, s * 1.04, 1.24), body_m, coll, bevel=0.03)
        C.box(name + '_mirglass%d' % s, (0.01, 0.17, 0.10), (0.70, s * 1.05, 1.24), chrome, coll)
    # front fascia (these parts are pushed back in the crash)
    front = []
    front.append(C.box(name + '_grille', (0.05, 0.92, 0.30), (2.43, 0, 0.78), C.mat('grille', (0.08, 0.08, 0.09), metal=0.8, rough=0.3), coll, bevel=0.02))
    for i in range(4):
        front.append(C.box(name + '_slat%d' % i, (0.02, 0.9, 0.018), (2.46, 0, 0.67 + i * 0.075), chrome, coll))
    head = emit_mat('suv_head', (1.0, 0.97, 0.9), 22.0)
    drl = emit_mat('suv_drl', (0.85, 0.92, 1.0), 12.0)
    for s in (-1, 1):
        hl = C.box(name + '_hl%d' % s, (0.08, 0.36, 0.11), (2.38, s * 0.62, 0.91), C.mat('hl_glass', (0.9, 0.92, 0.95), rough=0.05, coat=1), coll, bevel=0.02)
        front.append(hl)
        front.append(C.box(name + '_hlbulb%d' % s, (0.03, 0.12, 0.07), (2.41, s * 0.66, 0.91), head, coll))
        front.append(C.box(name + '_drl%d' % s, (0.02, 0.30, 0.018), (2.42, s * 0.6, 0.865), drl, coll))
        front.append(C.box(name + '_fog%d' % s, (0.04, 0.14, 0.06), (2.40, s * 0.7, 0.52), C.mat('fog', (0.8, 0.8, 0.75), rough=0.1), coll))
    front.append(C.box(name + '_bump', (0.16, 1.78, 0.16), (2.40, 0, 0.5), plast, coll, bevel=0.04))
    front.append(C.box(name + '_skid', (0.05, 1.0, 0.06), (2.47, 0, 0.42), C.mat('skid', (0.6, 0.6, 0.62), metal=1, rough=0.35), coll))
    pm = C.mat('plate_w', (0.92, 0.92, 0.9), rough=0.4)
    front.append(C.box(name + '_fplate', (0.01, 0.5, 0.11), (2.48, 0, 0.57), pm, coll))
    # rear
    tail = emit_mat('suv_tail', (1.0, 0.02, 0.01), 5.0)
    for s in (-1, 1):
        C.box(name + '_tl%d' % s, (0.05, 0.2, 0.32), (-2.41, s * 0.8, 1.0), tail, coll, bevel=0.02)
    C.box(name + '_rplate', (0.01, 0.5, 0.11), (-2.45, 0, 0.75), pm, coll)
    C.box(name + '_rbump', (0.14, 1.78, 0.16), (-2.40, 0, 0.5), plast, coll, bevel=0.04)
    # interior hints visible through glass: seats + dashboard
    seat = C.mat('seat', (0.08, 0.06, 0.05), rough=0.7)
    for sx in (0.0, -1.0):
        for s in (-1, 1):
            C.box(name + '_seat%.0f_%d' % (sx, s), (0.12, 0.5, 0.6), (sx - 0.3, s * 0.42, 1.2), seat, coll, bevel=0.04)
    C.box(name + '_dash', (0.45, 1.7, 0.2), (0.75, 0, 1.08), seat, coll, bevel=0.05)
    wheels = []
    for ax in (SUV_FA, SUV_RA):
        for s in (-1, 1):
            wpiv = wheel(name + '_w%.1f_%d' % (ax, s), SUV_WR, 0.26, coll, rim_r=0.25)
            wpiv.location = (ax, s * 0.80, SUV_WR)
            wheels.append(wpiv)
    # headlight beams
    beams = []
    for s in (-1, 1):
        sp = C.spot(name + '_beam%d' % s, (2.5, s * 0.62, 0.92), (30, s * 0.9, -0.6), 2600, size_deg=48, blend=0.6, color=(1.0, 0.95, 0.85), radius=0.05)
        beams.append(sp)
    kids = [o for o in coll.objects if o.name.startswith(name + '_') and o.parent is None]
    parent(kids, root)
    return dict(root=root, body=body, glass=green, front=front, wheels=wheels, beams=beams, paint=body_m, r=SUV_WR)


def crumple_keys(car, f_impact, frames=4, depth=0.75, seed=3, fascia=True):
    """Shape key 'crash' on the SUV body: front 0.9 m crushed by `depth`, bonnet tents up, wings buckle.
    Keyed 0 -> 1 over `frames` frames starting at f_impact (inertial ease-out: fast then stops)."""
    body = car['body']
    rnd = random.Random(seed)
    if not body.data.shape_keys:
        body.shape_key_add(name='Basis')
    sk = body.shape_key_add(name='crash')
    xf = 2.45
    zone = 1.05
    for i, v in enumerate(body.data.vertices):
        co = v.co.copy()
        if co.x > xf - zone:
            u = (co.x - (xf - zone)) / zone          # 0 at back of zone, 1 at nose
            dx = -depth * u ** 1.3
            nz = math.sin(co.x * 23 + co.y * 7) * 0.025 + rnd.uniform(-0.012, 0.012)
            dz = 0.0
            if co.z > 0.95:                          # bonnet tents up into a ridge
                dz = 0.16 * math.sin(math.pi * min(1, u * 1.25)) * (1 - abs(co.y) / 1.0)
            dy = math.copysign(0.05 * u, co.y) * (0.5 + 0.5 * math.sin(co.z * 17))
            sk.data[i].co = (co.x + dx, co.y + dy, co.z + dz + nz * u)
    sk.value = 0.0; sk.keyframe_insert('value', frame=f_impact)
    for j, val in enumerate((0.55, 0.85, 0.97, 1.0)[:frames]):
        sk.value = val; sk.keyframe_insert('value', frame=f_impact + 1 + j)
    # front fascia pieces ride back with the crush and twist
    for o in (car['front'] if fascia else []):
        x0 = o.location.x
        o.keyframe_insert('location', frame=f_impact); o.keyframe_insert('rotation_euler', frame=f_impact)
        o.location.x = x0 - depth * 0.95; o.location.z += rnd.uniform(-0.04, 0.06)
        o.rotation_euler = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3))
        o.keyframe_insert('location', frame=f_impact + frames); o.keyframe_insert('rotation_euler', frame=f_impact + frames)


# ------------------------------------------------------------------ tipper truck with sand (generic Indian style)
TR_LEN = 8.2


def sand_truck(name, coll, body_col=(0.80, 0.30, 0.05), cab_col=(0.12, 0.30, 0.62)):
    root = empty(name, (0, 0, 0), coll)
    bm_ = paint(name + '_tipper', body_col, rough=0.45, coat=0.3)
    cab_m = paint(name + '_cab', cab_col, rough=0.35, coat=0.5)
    steel = C.mat('tr_steel', (0.12, 0.12, 0.13), metal=0.7, rough=0.55)
    blk = C.mat('tr_black', (0.03, 0.03, 0.03), rough=0.6)
    glass = C.mat('suv_glass', (0.02, 0.025, 0.03), rough=0.03, coat=1.0, spec=0.8)
    X0, X1 = -4.1, 0.7             # tipper box x range
    W, Z0, Z1 = 2.45, 1.30, 2.55
    C.box(name + '_chassis', (7.9, 1.0, 0.25), (-0.4, 0, 0.95), steel, coll)
    C.box(name + '_floor', (X1 - X0, W, 0.12), ((X0 + X1) / 2, 0, Z0), bm_, coll)
    for s in (-1, 1):
        C.box(name + '_side%d' % s, (X1 - X0, 0.06, Z1 - Z0), ((X0 + X1) / 2, s * W / 2, (Z0 + Z1) / 2), bm_, coll, bevel=0.01)
        for i in range(7):
            x = X0 + 0.25 + i * (X1 - X0 - 0.5) / 6
            C.box(name + '_rib%d_%d' % (i, s), (0.1, 0.06, Z1 - Z0), (x, s * (W / 2 + 0.05), (Z0 + Z1) / 2), bm_, coll, bevel=0.015)
        C.box(name + '_toprail%d' % s, (X1 - X0, 0.1, 0.1), ((X0 + X1) / 2, s * (W / 2 + 0.03), Z1), steel, coll)
    C.box(name + '_front', (0.06, W, Z1 - Z0 + 0.4), (X1, 0, (Z0 + Z1) / 2 + 0.2), bm_, coll)
    gate = C.box(name + '_gate', (0.08, W, Z1 - Z0), (X0, 0, (Z0 + Z1) / 2), bm_, coll, bevel=0.01)
    for zz in (Z0 + 0.3, Z0 + 0.75):
        C.box(name + '_gaterib%.2f' % zz, (0.06, W, 0.08), (X0 - 0.05, 0, zz), bm_, coll)
    # painted rear: two-tone panel + slogans (generic highway truck art)
    yel = C.mat('tr_paint_y', (0.95, 0.75, 0.1), rough=0.5)
    C.box(name + '_panel', (0.01, W * 0.86, 0.42), (X0 - 0.045, 0, Z0 + 0.53), yel, coll)
    red_t = C.mat('tr_paint_r', (0.7, 0.04, 0.03), rough=0.5)
    for body_t, zt, sz in (('HORN OK PLEASE', Z0 + 0.48, 0.17), ('USE DIPPER AT NIGHT', Z0 + 1.0, 0.11)):
        t = C.text3d(name + '_txt' + body_t[:4], body_t, (X0 - 0.06, 0, zt), size=sz, m=red_t, coll=coll,
                     rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.003, font=FONT_B)
    # tail lamps, reflective tape, under-run guard
    tl = emit_mat('tr_tail', (1.0, 0.03, 0.01), 4.0)
    for s in (-1, 1):
        C.box(name + '_tl%d' % s, (0.05, 0.22, 0.12), (X0 - 0.05, s * 0.95, Z0 - 0.12), tl, coll)
    refl_r = C.mat('tape_r', (0.9, 0.05, 0.02), rough=0.2, emit=(0.9, 0.05, 0.02), emit_strength=0.6)
    refl_w = C.mat('tape_w', (0.95, 0.95, 0.95), rough=0.2, emit=(1, 1, 1), emit_strength=0.5)
    C.box(name + '_guard', (0.1, 2.1, 0.14), (X0 - 0.05, 0, 0.62), steel, coll)
    for i in range(8):
        C.box(name + '_tape%d' % i, (0.012, 2.1 / 8 - 0.01, 0.1), (X0 - 0.105, -1.05 + (i + 0.5) * 2.1 / 8, 0.62),
              refl_r if i % 2 else refl_w, coll)
    for s in (-1, 1):
        C.box(name + '_gpost%d' % s, (0.08, 0.08, 0.45), (X0 + 0.05, s * 0.7, 0.88), steel, coll)
        C.box(name + '_mud%d' % s, (0.02, 0.5, 0.5), (X0 + 0.9, s * 1.0, 0.75), blk, coll)
    # sand heap: domed grid inside the box
    bmh = bmesh.new()
    nx, ny = 40, 16
    vs = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            x = X0 + 0.06 + (X1 - X0 - 0.12) * i / nx
            y = -W / 2 + 0.06 + (W - 0.12) * j / ny
            u = (i / nx) * 2 - 1; v = (j / ny) * 2 - 1
            z = Z1 - 0.12 + 0.62 * max(0, (1 - u * u * 0.85)) * max(0, (1 - v * v)) + 0.03 * math.sin(i * 1.7 + j * 2.3)
            row.append(bmh.verts.new((x, y, z)))
        vs.append(row)
    for i in range(nx):
        for j in range(ny):
            bmh.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new(name + '_sand'); bmh.to_mesh(me); bmh.free()
    for p in me.polygons:
        p.use_smooth = True
    sand = C.new_obj(name + '_sand', me, coll)
    C.assign(sand, tex_mat('sand', 'dense_sand', scale=0.8, tint=(1.25, 1.05, 0.8), bump=1.0))
    # cab
    CX0, CX1 = 0.85, 3.25
    C.box(name + '_cabbox', (CX1 - CX0, 2.35, 1.6), ((CX0 + CX1) / 2, 0, 2.05), cab_m, coll, bevel=0.06)
    C.box(name + '_cabws', (0.02, 2.1, 0.7), (CX1 + 0.005, 0, 2.4), glass, coll)
    for s in (-1, 1):
        C.box(name + '_cabwin%d' % s, (0.9, 0.02, 0.55), (2.6, s * 1.18, 2.4), glass, coll)
    C.box(name + '_bumper', (0.2, 2.4, 0.3), (CX1 + 0.1, 0, 1.05), steel, coll)
    hd = emit_mat('tr_head', (1.0, 0.85, 0.55), 10.0)
    for s in (-1, 1):
        C.box(name + '_hd%d' % s, (0.05, 0.25, 0.18), (CX1 + 0.03, s * 0.85, 1.45), hd, coll)
    wheels = []
    for ax, dual in ((2.35, False), (-2.15, True), (-3.35, True)):
        for s in (-1, 1):
            w = wheel(name + '_w%.2f_%d' % (ax, s), 0.53, 0.3, coll, dual=dual, spokes=8, rim_col=(0.6, 0.6, 0.62))
            w.location = (ax, s * (0.95 if dual else 1.02), 0.53)
            wheels.append(w)
    kids = [o for o in coll.objects if o.name.startswith(name + '_') and o.parent is None]
    parent(kids, root)
    return dict(root=root, sand=sand, gate=gate, wheels=wheels, rear_x=X0, top_z=Z1, width=W)


# ------------------------------------------------------------------ highway (divided NH, night)
def _leafy(o, strength=0.9, size=0.45):
    """Break a sphere into a ragged foliage clump (cloud-noise displacement)."""
    tx = bpy.data.textures.get('leafy') or bpy.data.textures.new('leafy', 'CLOUDS')
    tx.noise_scale = size; tx.noise_depth = 2
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    dp = o.modifiers.new('disp', 'DISPLACE'); dp.texture = tx; dp.strength = strength; dp.mid_level = 0.55
    dp.texture_coords = 'GLOBAL'


def highway(coll, length=900.0, x0=-450.0, seed=7, lamps=(-60, 140, 40), trees=True):
    """Road along +X. Our carriageway: y in [-3.75, 3.75] (two lanes, traffic +X, left-hand traffic: slow lane y=+1.9), paved
    shoulder to y=+5.35, median y in [-6.35, -3.95] (driver's right) with concrete kerb + shrubs, opposite carriageway beyond.
    lamps=(x_from, x_to, spacing) sodium lamps on the median."""
    rnd = random.Random(seed)
    asp = tex_mat('asphalt', 'asphalt_02', scale=0.45, tint=(0.62, 0.62, 0.64), bump=0.5)
    soil = tex_mat('soil', 'farm_soil', scale=0.18, tint=(0.55, 0.5, 0.45), bump=0.8)
    C.plane('road', length, 7.5 + 1.6, (x0 + length / 2, 0.8, 0), asp, coll)
    C.plane('road_opp', length, 7.5, (x0 + length / 2, -(3.75 + 2.6 + 3.75), 0), asp, coll)
    C.plane('fields', length, 300, (x0 + length / 2, 0, -0.05), soil, coll)
    kerb = C.mat('kerb', (0.55, 0.55, 0.52), rough=0.85)
    C.box('median_kerb_a', (length, 0.2, 0.25), (x0 + length / 2, -4.05, 0.12), kerb, coll)
    C.box('median_kerb_b', (length, 0.2, 0.25), (x0 + length / 2, -6.25, 0.12), kerb, coll)
    C.box('median_soil', (length, 2.0, 0.22), (x0 + length / 2, -5.15, 0.11), soil, coll)
    white = C.mat('paint_w', (0.85, 0.85, 0.82), rough=0.5, emit=(1, 1, 1), emit_strength=0.04)
    yel = C.mat('paint_y', (0.9, 0.7, 0.1), rough=0.5)
    C.plane('edge_l', length, 0.15, (x0 + length / 2, -3.6, 0.004), yel, coll)
    C.plane('edge_r', length, 0.15, (x0 + length / 2, 3.6, 0.004), white, coll)
    x = x0
    i = 0
    while x < x0 + length:
        C.plane('dash%d' % i, 3.0, 0.12, (x + 1.5, 0, 0.004), white, coll)
        x += 9.0; i += 1
    # cat-eye studs
    stud = C.mat('stud', (1, 0.8, 0.3), emit=(1, 0.75, 0.25), emit_strength=3.0)
    for j in range(int(length / 18)):
        C.box('stud%d' % j, (0.08, 0.08, 0.02), (x0 + j * 18, -3.55, 0.01), stud, coll)
    # shrubs on median (oleander-like clumps)
    leaf = C.mat('shrub', (0.07, 0.13, 0.05), rough=0.8, sss=0.1)
    for j in range(int(length / 6)):
        xx = x0 + j * 6 + rnd.uniform(-1, 1)
        C.sphere('shrub%d' % j, rnd.uniform(0.5, 0.8), (xx, -5.15, 0.6), leaf, coll, scale=(1.2, 0.8, rnd.uniform(0.8, 1.3)), seg=10, rings=6)
    # sodium lamps on the median
    pole = C.mat('pole', (0.45, 0.46, 0.47), metal=0.8, rough=0.4)
    lampm = emit_mat('sodium', (1.0, 0.62, 0.22), 40.0)
    a, b, sp = lamps
    xl = a
    while xl <= b:
        C.cyl('pole%d' % xl, 0.08, 9.0, (xl, -5.15, 4.5), pole, coll, verts=12)
        for s in (-1, 1):
            bar('arm%d_%d' % (xl, s), (xl, -5.15, 8.8), (xl, -5.15 - s * 2.0, 9.1), 0.07, pole, coll)
            C.box('head%d_%d' % (xl, s), (0.6, 0.25, 0.1), (xl, -5.15 - s * 2.2, 9.05), lampm, coll)
            C.point('lamp%d_%d' % (xl, s), (xl, -5.15 - s * 2.2, 8.85), 1600, color=(1.0, 0.6, 0.25), radius=0.3)
        xl += sp
    # roadside trees (eucalyptus/neem silhouettes)
    if trees:
        bark = C.mat('bark', (0.12, 0.1, 0.08), rough=0.9)
        fol = C.mat('foliage', (0.05, 0.09, 0.04), rough=0.85, sss=0.05)
        for j in range(int(length / 14)):
            xx = x0 + j * 14 + rnd.uniform(-4, 4)
            yy = rnd.uniform(9, 14) * (1 if j % 3 else -2.2)
            h = rnd.uniform(6, 10)
            C.cyl('trunk%d' % j, 0.18, h, (xx, yy, h / 2), bark, coll, verts=8)
            for q in range(5):
                cr = C.sphere('crown%d_%d' % (j, q), rnd.uniform(1.1, 1.9), (xx + rnd.uniform(-1.6, 1.6), yy + rnd.uniform(-1.6, 1.6), h + rnd.uniform(-0.8, 1.2)),
                              fol, coll, seg=16, rings=10, scale=(1, 1, 0.75))
                _leafy(cr)
    return dict(asphalt=asp)


def nh_sign(coll, x, text_l='PATNA', text_r='ARA', y=6.8):
    """Generic green highway direction board (no distances)."""
    g = C.mat('nh_green', (0.0, 0.35, 0.15), rough=0.4, emit=(0.0, 0.35, 0.15), emit_strength=0.25)
    w = C.mat('nh_white', (1, 1, 1), rough=0.3, emit=(1, 1, 1), emit_strength=0.9)
    pole = C.mat('pole', (0.45, 0.46, 0.47), metal=0.8, rough=0.4)
    for dy in (-1.4, 1.4):
        C.cyl('nhpole%.0f' % dy, 0.07, 4.2, (x, y + dy, 2.1), pole, coll, verts=10)
    C.box('nhboard', (0.06, 3.6, 1.5), (x, y, 3.6), g, coll)
    C.box('nhborder', (0.05, 3.45, 1.35), (x - 0.01, y, 3.6), w, coll)
    C.box('nhinner', (0.05, 3.35, 1.25), (x - 0.02, y, 3.6), g, coll)
    C.text3d('nh_t1', '← ' + text_l, (x - 0.06, y, 3.85), size=0.38, m=w, coll=coll,
             rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.005, font=FONT_B)
    C.text3d('nh_t2', text_r + ' →', (x - 0.06, y, 3.25), size=0.38, m=w, coll=coll,
             rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.005, font=FONT_B)


def unwrap_rot(o):
    """Make keyed euler rotation continuous (no +-180 deg flips between keys)."""
    for fc in C.fcurves(o):
        if fc.data_path != 'rotation_euler':
            continue
        kps = sorted(fc.keyframe_points, key=lambda kp: kp.co.x)
        prev = None
        for kp in kps:
            v = kp.co.y
            if prev is not None:
                while v - prev > math.pi:
                    v -= 2 * math.pi
                while v - prev < -math.pi:
                    v += 2 * math.pi
            d = v - kp.co.y
            kp.co.y = v; kp.handle_left.y += d; kp.handle_right.y += d
            prev = v
        fc.update()


def look_euler(p, tgt, compat=None):
    """Camera aim (-Z at target, +Y up) as an euler continuous with `compat`."""
    q = (Vector(tgt) - Vector(p)).to_track_quat('-Z', 'Y')
    return q.to_euler('XYZ', compat) if compat is not None else q.to_euler('XYZ')


def side_lamp(coll, x, y=7.2, h=7.5, energy=2600, col=(0.95, 0.97, 1.0)):
    """Single LED pole lamp on the left shoulder (village/dhaba light)."""
    pole = C.mat('pole', (0.45, 0.46, 0.47), metal=0.8, rough=0.4)
    C.cyl('spole%d' % x, 0.07, h, (x, y, h / 2), pole, coll, verts=10)
    bar('sarm%d' % x, (x, y, h - 0.1), (x, y - 1.6, h + 0.2), 0.06, pole, coll)
    C.box('shead%d' % x, (0.5, 0.25, 0.08), (x, y - 1.75, h + 0.15), emit_mat('led', col, 35.0), coll)
    return C.point('slamp%d' % x, (x, y - 1.75, h - 0.05), energy, color=col, radius=0.25)


# ------------------------------------------------------------------ ambulance (generic white van type, no emblems)
def ambulance(name, coll):
    root = empty(name, (0, 0, 0), coll)
    white = paint(name + '_paint', (0.92, 0.92, 0.9), rough=0.3, coat=0.8)
    red = paint(name + '_red', (0.75, 0.03, 0.03), rough=0.35, coat=0.5)
    glass = C.mat('suv_glass', (0.02, 0.025, 0.03), rough=0.03, coat=1.0, spec=0.8)
    plast = C.mat('suv_plastic', (0.03, 0.03, 0.032), rough=0.7)
    FA, RA, WR = 1.75, -1.6, 0.36
    tab = [(2.75, 0.85, 0.5, 1.0), (2.68, 0.95, 0.42, 1.12), (2.5, 1.0, 0.4, 1.2), (1.9, 1.0, 0.4, 1.28),
           (1.5, 1.0, 0.4, 2.55), (-2.75, 1.0, 0.4, 2.6), (-2.8, 0.98, 0.45, 2.58)]

    def arch_z(x):
        z = 0.0
        for ax in (FA, RA):
            dx = x - ax
            if abs(dx) < 0.44:
                z = max(z, WR + math.sqrt(0.44 ** 2 - dx * dx) * 0.92)
        return z

    def sec(x):
        w, zb, zt = _lerp_table(tab, x)
        return _section(w, w - 0.04, max(zb, arch_z(x)), zt, 0.06, 0.12)
    xs = [-2.8 + i * 0.05 for i in range(int(5.55 / 0.05) + 1)]
    body = loft(name + '_body', xs, sec, coll, white)
    # windscreen + side windows
    ws = C.plane(name + '_ws', 0.62, 1.86, (1.72, 0, 1.78), glass, coll, rot=(0, math.radians(22), 0))
    for s in (-1, 1):
        C.box(name + '_win%d' % s, (0.75, 0.01, 0.55), (1.1, s * 1.0, 1.8), glass, coll)
        C.box(name + '_bwin%d' % s, (1.0, 0.01, 0.45), (-0.6, s * 1.0, 1.95), glass, coll)
        C.box(name + '_stripe%d' % s, (5.4, 0.012, 0.22), (-0.15, s * 1.003, 1.15), red, coll)
        t = C.text3d(name + '_side%d' % s, 'AMBULANCE', (-0.9, s * 1.012, 1.48), size=0.32, m=red, coll=coll,
                     rot=(math.pi / 2, 0, 0 if s < 0 else math.pi), extrude=0.003, font=FONT_B)
        C.box(name + '_mir%d' % s, (0.1, 0.25, 0.3), (1.55, s * 1.12, 1.75), plast, coll)
    # mirrored front lettering above the grille
    tf = C.text3d(name + '_front', 'AMBULANCE', (2.72, 0, 1.08), size=0.15, m=red, coll=coll,
                  rot=(math.pi / 2, 0, math.pi / 2), extrude=0.002, font=FONT_B)
    tf.scale.x = -1
    C.box(name + '_grille', (0.05, 1.1, 0.25), (2.74, 0, 0.75), plast, coll)
    C.box(name + '_bump', (0.15, 1.9, 0.16), (2.74, 0, 0.5), plast, coll, bevel=0.03)
    head = emit_mat('amb_head', (1.0, 0.97, 0.9), 18.0)
    for s in (-1, 1):
        C.box(name + '_hl%d' % s, (0.05, 0.3, 0.14), (2.72, s * 0.7, 0.92), head, coll)
        C.box(name + '_tl%d' % s, (0.05, 0.15, 0.4), (-2.81, s * 0.88, 1.0), emit_mat('suv_tail', (1.0, 0.02, 0.01), 5.0), coll)
    C.box(name + '_rdoorline', (0.01, 0.01, 1.9), (-2.81, 0, 1.45), plast, coll)
    # light bar: alternating red / blue
    bar_base = C.box(name + '_lbar', (0.35, 1.5, 0.1), (1.2, 0, 2.66), plast, coll, bevel=0.02)
    segs = []
    for i in range(6):
        col = (1.0, 0.03, 0.02) if i % 2 == 0 else (0.05, 0.25, 1.0)
        m = C.mat(name + '_lb%d' % i, col, rough=0.2, emit=col, emit_strength=0.0)
        sg = C.box(name + '_lbs%d' % i, (0.3, 0.22, 0.12), (1.2, -0.63 + i * 0.252, 2.75), m, coll, bevel=0.02)
        segs.append((sg, m, col))
    lights = []
    for nm, loc, col in (('r', (1.2, 0.5, 2.9), (1.0, 0.05, 0.03)), ('b', (1.2, -0.5, 2.9), (0.1, 0.3, 1.0))):
        lights.append((C.point(name + '_pl' + nm, loc, 0.0, color=col, radius=0.15), col))
    beams = [C.spot(name + '_beam%d' % s, (2.8, s * 0.7, 0.92), (30, s * 0.9, -0.6), 2200, size_deg=50, blend=0.6, color=(1.0, 0.95, 0.85), radius=0.05) for s in (-1, 1)]
    wheels = []
    for ax in (FA, RA):
        for s in (-1, 1):
            w = wheel(name + '_w%.1f_%d' % (ax, s), WR, 0.24, coll, rim_r=0.2, spokes=5, rim_col=(0.7, 0.7, 0.72))
            w.location = (ax, s * 0.86, WR)
            wheels.append(w)
    kids = [o for o in coll.objects if o.name.startswith(name + '_') and o.parent is None]
    parent(kids, root)
    return dict(root=root, segs=segs, lights=lights, wheels=wheels, beams=beams, r=WR)


def flash_lightbar(amb, f0, f1, period=10):
    """Alternating red/blue flash (double pulse), emission + point lights."""
    for f in range(f0, f1, period):
        for j, (sg, m, col) in enumerate(amb['segs']):
            red = j % 2 == 0
            inp = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
            for df, on in ((0, red), (2, False), (3, red), (5, not red), (7, False), (8, not red)):
                inp.default_value = 30.0 if on else 0.4
                inp.keyframe_insert('default_value', frame=f + df)
        for (pl, col) in amb['lights']:
            red = col[0] > 0.5
            for df, on in ((0, red), (2, False), (3, red), (5, not red), (7, False), (8, not red)):
                pl.data.energy = 900.0 if on else 0.0
                pl.data.keyframe_insert('energy', frame=f + df)
    for sg, m, col in amb['segs']:
        for fc in C.fcurves(m.node_tree):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
    for pl, col in amb['lights']:
        for fc in C.fcurves(pl.data):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def drive(root, wheels, wr, keys, step=1):
    """keys: list of (frame, x, y, yaw_deg). Linear-in-time with smoothstep ease between keys; wheels roll."""
    keys = sorted(keys)
    prev = None; roll = 0.0
    for (fa, xa, ya, ra), (fb, xb, yb, rb) in zip(keys, keys[1:]):
        for f in range(fa, fb + 1, step):
            u = (f - fa) / max(1, fb - fa); u = u * u * (3 - 2 * u)
            x, y, r = xa + (xb - xa) * u, ya + (yb - ya) * u, ra + (rb - ra) * u
            if prev is not None:
                roll += math.hypot(x - prev[0], y - prev[1]) / wr
            prev = (x, y)
            root.location = (x, y, 0.01); root.rotation_euler = (0, 0, math.radians(r))
            root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
            for w in wheels:
                w.rotation_euler = (0, roll, 0); w.keyframe_insert('rotation_euler', frame=f)


def scatter_shards(name, coll, center, rx, ry, n=400, seed=1, size=0.03):
    rnd = random.Random(seed)
    bm_ = bmesh.new()
    for i in range(n):
        cx = center[0] + rnd.gauss(0, rx); cy = center[1] + rnd.gauss(0, ry)
        a = rnd.uniform(0, math.tau); s_ = size * rnd.uniform(0.4, 1.4)
        v = [bm_.verts.new((cx + s_ * math.cos(a + k_ * 2.1 + rnd.uniform(-0.3, 0.3)),
                            cy + s_ * math.sin(a + k_ * 2.1 + rnd.uniform(-0.3, 0.3)), 0.004 + rnd.uniform(0, 0.004))) for k_ in range(3)]
        bm_.faces.new(v)
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    o = C.new_obj(name, me, coll)
    C.assign(o, C.mat('shard', (0.85, 0.9, 0.95), rough=0.02, coat=1.0, spec=1.0, emit=(0.6, 0.7, 0.8), emit_strength=0.15))
    return o


def mound(name, coll, center, rx, ry, h, seed=1, nx=28, ny=20):
    rnd = random.Random(seed)
    bm_ = bmesh.new(); vs = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            u = i / nx * 2 - 1; v = j / ny * 2 - 1
            d = u * u + v * v
            z = h * max(0.0, 1 - d) ** 1.6 * (1 + 0.25 * math.sin(i * 1.3 + j * 0.9 + seed)) + 0.002
            row.append(bm_.verts.new((center[0] + u * rx * (1 + 0.15 * math.sin(j + seed)), center[1] + v * ry, center[2] + z)))
        vs.append(row)
    for i in range(nx):
        for j in range(ny):
            bm_.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    for p in me.polygons:
        p.use_smooth = True
    o = C.new_obj(name, me, coll)
    C.assign(o, bpy.data.materials.get('sand') or tex_mat('sand', 'dense_sand', scale=0.8, tint=(1.25, 1.05, 0.8), bump=1.0))
    return o


def steam(name, coll, loc, size=(1.2, 1.4, 1.8), density=0.6, speed=0.6):
    """Rising radiator steam: a volume box with animated 4D noise, faded by height and radius."""
    o = C.box(name, size, (loc[0], loc[1], loc[2] + size[2] / 2), None, coll)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    nd.remove(nd['Principled BSDF'])
    out = nd['Material Output']
    vol = nd.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (0.75, 0.75, 0.75, 1)
    tc = nd.new('ShaderNodeTexCoord')
    sep = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nz = nd.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6; nz.inputs['Roughness'].default_value = 0.6
    # advect noise upward: offset z by time
    mp = nd.new('ShaderNodeMapping'); ln.new(tc.outputs['Object'], mp.inputs['Vector']); ln.new(mp.outputs['Vector'], nz.inputs['Vector'])
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=1)
    mp.inputs['Location'].default_value = (0, 0, -speed * 20); mp.inputs['Location'].keyframe_insert('default_value', frame=601)
    nz.inputs['W'].default_value = 0.0; nz.inputs['W'].keyframe_insert('default_value', frame=1)
    nz.inputs['W'].default_value = 6.0; nz.inputs['W'].keyframe_insert('default_value', frame=601)
    for fc in C.fcurves(m.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    # radial falloff (generated x,y around 0.5) and height falloff (narrow at bottom, fading top)
    def math_(op, a, b=None):
        n = nd.new('ShaderNodeMath'); n.operation = op
        for idx, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[idx].default_value = v
            else:
                ln.new(v, n.inputs[idx])
        return n.outputs[0]
    dx = math_('SUBTRACT', sep.outputs['X'], 0.5); dy = math_('SUBTRACT', sep.outputs['Y'], 0.5)
    r2 = math_('ADD', math_('MULTIPLY', dx, dx), math_('MULTIPLY', dy, dy))
    z = sep.outputs['Z']
    rad_lim = math_('ADD', 0.008, math_('MULTIPLY', z, 0.07))        # plume widens with height, stays well inside the box
    radial = math_('POWER', math_('MAXIMUM', math_('SUBTRACT', 1.0, math_('DIVIDE', r2, rad_lim)), 0.0), 2.5)
    fade_top = math_('POWER', math_('MAXIMUM', math_('SUBTRACT', 1.0, z), 0.0), 2.0)
    height = math_('MULTIPLY', fade_top, math_('MINIMUM', math_('MULTIPLY', z, 8.0), 1.0))
    nzc = math_('MULTIPLY', math_('MAXIMUM', math_('SUBTRACT', nz.outputs['Fac'], 0.47), 0.0), 2.0)
    dens = math_('MULTIPLY', math_('MULTIPLY', math_('MULTIPLY', radial, height), nzc), density * 12)
    ln.new(dens, vol.inputs['Density'])
    ln.new(vol.outputs['Volume'], out.inputs['Volume'])
    o.data.materials.append(m)
    return o


# cam_path in the shared lib aims with look_rot(); make it gimbal-continuous for every camera built here
_LR_PREV = [None]


def _look_rot_compat(cam_loc, target):
    e = look_euler(cam_loc, target, _LR_PREV[0])
    _LR_PREV[0] = e.copy()
    return e


C.look_rot = _look_rot_compat
