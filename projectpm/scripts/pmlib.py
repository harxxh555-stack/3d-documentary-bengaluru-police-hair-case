"""3dhub 'PM ki car pe attack' : generic armoured long-wheelbase luxury sedan (black, no badges/logos) + helpers.
Car local axes: +X forward, +Y left, +Z up, origin on the ground at mid-wheelbase."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectks/v2/scripts')
from ks2lib import *          # kslib + h13lib helpers (C, emit_mat, empty, parent, loft, _section, wheel, fortuner, fog_box...)
from ks2lib import _section, _lerp_table
import bpy, bmesh
from mathutils import Vector, Matrix

PM = '/home/user/projectpm'
OUTPM = PM + '/renders/frames'
SFA, SRA, SWR = 1.66, -1.66, 0.37
TAB = [(2.76, 0.70, 0.40, 0.78), (2.72, 0.84, 0.34, 0.83), (2.64, 0.91, 0.31, 0.87), (2.45, 0.945, 0.30, 0.90), (2.3, 0.955, 0.30, 0.92),
       (1.2, 0.965, 0.30, 0.975), (0.0, 0.965, 0.30, 0.99), (-1.4, 0.965, 0.30, 1.005), (-2.2, 0.95, 0.31, 1.03),
       (-2.55, 0.90, 0.36, 1.04), (-2.72, 0.80, 0.46, 1.01)]
WS0, ROOF, RF0, RF1, RS1 = 1.12, 1.50, -0.30, -0.55, -2.12   # windscreen base x, roof peak z, peak x-range, rear base x
ZWB, ZRB = 0.985, 1.04


def roof_z(x):
    """continuous arched roofline (S-class/Maybach style): raked screen -> peak near the B-pillar -> long C-pillar arc"""
    if x >= RF0:
        u = min(1.0, (x - RF0) / (WS0 - RF0)); return ZWB + (ROOF - ZWB) * (1 - u ** 2.1)
    if x >= RF1:
        return ROOF
    u = min(1.0, (RF1 - x) / (RF1 - RS1)); return ZRB + (ROOF - ZRB) * (1 - u ** 1.9)


def glass_y(z, x=-0.4):
    """half-width of the greenhouse side at height z, station x (linear tumblehome 0.915 -> 0.68)"""
    w, zb, zt = _lerp_table(TAB, x)
    zr = max(roof_z(x), zt + 0.02); z0 = zt - 0.02
    return 0.915 - max(0.0, min(1.0, (z - z0) / max(0.05, zr - z0))) * (0.915 - 0.68)


def sedan(name, coll, color=(0.012, 0.012, 0.014)):
    root = empty(name, (0, 0, 0), coll)
    body_m = paint(name + '_paint', color, rough=0.45, coat=1.0)
    chrome = C.mat('s_chrome', (0.92, 0.92, 0.94), metal=1.0, rough=0.07)
    blk = C.mat('s_black', (0.01, 0.01, 0.012), rough=0.35, coat=0.5)
    plast = C.mat('s_plastic', (0.02, 0.02, 0.022), rough=0.7)
    glass = C.mat('s_glass', (0.006, 0.008, 0.01), rough=0.015, coat=1.0, spec=1.0)

    def arch_z(x):
        z = 0.0
        for ax in (SFA, SRA):
            dx = x - ax
            if abs(dx) < 0.46:
                z = max(z, SWR + math.sqrt(0.46 ** 2 - dx * dx) * 0.92)
        return z

    def lower(x):
        w, zb, zt = _lerp_table(TAB, x)
        zb = max(zb, arch_z(x))
        return _section(w, w - 0.06, zb, zt, 0.10, 0.20, nc=8, ne=6)
    xs = [-2.72 + i * 0.02 for i in range(int(5.46 / 0.02) + 1)]
    body = loft(name + '_body', xs, lower, coll, body_m)

    def gh(x):
        w, zb, zt = _lerp_table(TAB, x)
        zr = max(roof_z(x), zt + 0.02)
        return _section(0.915, 0.68, zt - 0.02, zr, 0.0, 0.10)
    xg = [RS1 + i * 0.02 for i in range(int((WS0 - RS1) / 0.02) + 1)]
    green = loft(name + '_glass', xg, gh, coll, glass)
    green.data.materials.append(body_m)
    for p in green.data.polygons:
        c = p.center
        side = abs(p.normal.y) > 0.40
        if p.normal.z > 0.75 and c.z > roof_z(c.x) - 0.09:
            p.material_index = 1                                   # roof skin
        elif side and (c.z > roof_z(c.x) - 0.075 or c.x > 0.96 or -0.36 < c.x < -0.20 or c.x < -1.62):
            p.material_index = 1                                   # cant rail, A / B / C pillars in body colour
    roof = green.copy(); roof.data = green.data.copy(); roof.name = name + '_roof'
    for c_ in green.users_collection:
        c_.objects.link(roof)
    for ob_, keep in ((green, 0), (roof, 1)):
        bm_ = bmesh.new(); bm_.from_mesh(ob_.data)
        bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if f.material_index != keep], context='FACES')
        bm_.to_mesh(ob_.data); bm_.free()
    for s in (-1, 1):
        # pillars (A, B, C) + chrome window surround
        bar(name + '_belt%d' % s, (0.96, s * 0.922, 0.978), (-1.62, s * 0.922, 1.012), 0.016, chrome, coll, depth=0.02)
        pts = []
        for i in range(61):
            x = -1.62 + i * (0.96 + 1.62) / 60
            z = roof_z(x) - 0.075
            pts.append((x, s * (glass_y(z, x) + 0.006), z))
        poly_curve(name + '_dlo%d' % s, pts, 0.011, chrome, coll)
        for x_, z0_ in ((0.96, 0.0), (-1.62, 0.0)):
            z1_ = roof_z(x_) - 0.075; w_, zb_, zt_ = _lerp_table(TAB, x_)
            poly_curve(name + '_dlov%.2f%d' % (x_, s), [(x_, s * (glass_y(zt_, x_) + 0.006), zt_), (x_, s * (glass_y(z1_, x_) + 0.006), z1_)], 0.011, chrome, coll)
        # front-wing chrome vent behind the front wheel
        C.box(name + '_vent%d' % s, (0.22, 0.012, 0.035), (SFA - 0.62, s * 0.962, 0.70), chrome, coll, bevel=0.008)
        C.box(name + '_rocker%d' % s, (3.6, 0.02, 0.03), (0.0, s * 0.968, 0.42), chrome, coll)
        for ax in (SFA, SRA):
            arc_curve(name + '_arch%.1f_%d' % (ax, s), (ax, SWR), 0.47, 0.08, math.pi - 0.08, s * 0.958, 0.02, plast, coll)
        for dx in (1.05, -0.05, -1.18):
            C.box(name + '_seam%.2f_%d' % (dx, s), (0.006, 0.004, 0.60), (dx, s * 0.968, 0.70), blk, coll)
        for hx in (0.55, -0.62):
            C.box(name + '_hdl%.2f_%d' % (hx, s), (0.19, 0.02, 0.03), (hx, s * 0.972, 0.93), chrome, coll, bevel=0.008)
        C.box(name + '_mirror%d' % s, (0.16, 0.17, 0.11), (0.93, s * 1.0, 1.08), body_m, coll, bevel=0.035)
        C.box(name + '_mirglass%d' % s, (0.01, 0.17, 0.09), (0.90, s * 1.06, 1.08), chrome, coll)
    # front: tall upright chrome grille with vertical slats (generic), slim LED headlamps
    C.box(name + '_grille', (0.05, 0.74, 0.27), (2.765, 0, 0.635), C.mat('s_grillebg', (0.02, 0.02, 0.022), metal=0.5, rough=0.3), coll, bevel=0.05)
    C.box(name + '_gframe', (0.06, 0.80, 0.33), (2.76, 0, 0.635), chrome, coll, bevel=0.07)
    for i in range(29):
        C.box(name + '_slat%d' % i, (0.07, 0.008, 0.25), (2.778, -0.35 + i * 0.025, 0.635), chrome, coll)
    head = {}
    for s in (-1, 1):
        hm = emit_mat('s_head%d' % s, (1.0, 0.98, 0.95), 24.0); head[s] = hm
        rz = s * math.radians(30)
        C.box(name + '_hl%d' % s, (0.10, 0.50, 0.075), (2.70, s * 0.63, 0.80), C.mat('s_hlh', (0.02, 0.02, 0.025), metal=0.7, rough=0.25), coll,
              bevel=0.025, rot=(s * math.radians(-7), 0, rz))
        C.box(name + '_hlin%d' % s, (0.02, 0.42, 0.04), (2.745, s * 0.62, 0.795), chrome, coll, rot=(s * math.radians(-7), 0, rz))
        C.box(name + '_brow%d' % s, (0.02, 0.44, 0.010), (2.752, s * 0.62, 0.822), emit_mat('s_drl', (0.95, 0.97, 1.0), 18.0), coll,
              rot=(s * math.radians(-7), 0, rz))
        for j in range(3):
            C.cyl(name + '_proj%d_%d' % (s, j), 0.022, 0.03, (2.755 - j * 0.05, s * (0.50 + j * 0.10), 0.79 + j * 0.01), hm, coll, verts=16, rot=(0, math.pi / 2, 0))
        # lower bumper intakes with chrome blades
        C.box(name + '_intakef%d' % s, (0.05, 0.42, 0.17), (2.735, s * 0.58, 0.47), chrome, coll, bevel=0.05)
        C.box(name + '_intake%d' % s, (0.05, 0.37, 0.12), (2.745, s * 0.58, 0.47), mesh_mat(), coll, bevel=0.04)
        # mirror stalk
        bar(name + '_mstalk%d' % s, (0.95, s * 0.90, 1.0), (0.94, s * 0.95, 1.06), 0.05, body_m, coll, depth=0.03)
    C.box(name + '_lowgrille', (0.05, 0.62, 0.08), (2.75, 0, 0.45), mesh_mat(), coll, bevel=0.03)
    C.box(name + '_lowtrim', (0.03, 1.66, 0.022), (2.73, 0, 0.375), chrome, coll, bevel=0.008)
    # rear
    tail = emit_mat('s_tail', (1.0, 0.02, 0.01), 7.0)
    for s in (-1, 1):
        C.box(name + '_tl%d' % s, (0.06, 0.42, 0.09), (-2.69, s * 0.62, 0.92), tail, coll, bevel=0.02, rot=(0, 0, -s * math.radians(12)))
    C.box(name + '_rchrome', (0.02, 1.0, 0.025), (-2.735, 0, 0.88), chrome, coll)
    C.box(name + '_rplate', (0.01, 0.52, 0.11), (-2.735, 0, 0.70), C.mat('plate_w', (0.92, 0.92, 0.9), rough=0.4), coll)
    C.box(name + '_rbump', (0.14, 1.78, 0.22), (-2.62, 0, 0.48), body_m, coll, bevel=0.06)
    for s in (-1, 1):
        C.cyl(name + '_exh%d' % s, 0.045, 0.08, (-2.70, s * 0.55, 0.36), chrome, coll, verts=16, rot=(0, math.pi / 2, 0))
    # interior: cream leather lounge seats, dash, headliner
    seat = C.mat('s_seat', (0.55, 0.45, 0.33), rough=0.6)
    for sx in (0.35, -1.0):
        for s in (-1, 1):
            C.box(name + '_seat%.1f_%d' % (sx, s), (0.14, 0.52, 0.60), (sx - 0.38, s * 0.42, 0.98), seat, coll, bevel=0.05)
            C.box(name + '_cush%.1f_%d' % (sx, s), (0.52, 0.52, 0.12), (sx - 0.08, s * 0.42, 0.62), seat, coll, bevel=0.04)
    C.box(name + '_headliner', (0.9, 1.15, 0.02), (-0.42, 0, ROOF - 0.10), C.mat('s_headliner', (0.6, 0.55, 0.48), rough=0.9), coll)
    dash = C.box(name + '_dash', (0.5, 1.75, 0.16), (0.95, 0, 0.88), C.mat('s_dash', (0.04, 0.035, 0.03), rough=0.6), coll, bevel=0.06)
    wheels = []
    for ax in (SFA, SRA):
        for s in (-1, 1):
            wpiv = forged_wheel(name + '_w%.1f_%d' % (ax, s), coll, side=s)
            wpiv.location = (ax, s * 0.82, SWR)
            wheels.append(wpiv)
    beams = []
    for s in (-1, 1):
        beams.append(C.spot(name + '_beam%d' % s, (2.70, s * 0.62, 0.82), (30, s * 0.9, -0.4), 2600, size_deg=46, blend=0.6,
                            color=(1.0, 0.96, 0.9), radius=0.05))
    # badges: stand-up bonnet star, boot star + lettering, Maybach 'MM' on the C-pillars
    hs = star_badge(name + '_hoodstar', coll, chrome, r=0.042)
    hs.location = (2.62, 0, 0.865)
    C.cyl(name + '_hoodbase', 0.022, 0.03, (2.62, 0, 0.84), chrome, coll, verts=16)
    bs = star_badge(name + '_bootstar', coll, chrome, r=0.05, ring=True)
    bs.location = (-2.738, 0, 0.97); bs.rotation_euler = (0, 0, math.pi)
    C.text3d(name + '_bootword', 'MAYBACH', (-2.739, 0.0, 0.83), size=0.05, m=chrome, coll=coll,
             rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.002, font=FONT_B)
    for s in (-1, 1):
        x_, z_ = -1.82, 1.17
        y_ = s * (glass_y(z_, x_) + 0.004)
        tri = C.cyl(name + '_mmtri%d' % s, 0.045, 0.004, (x_, y_, z_), chrome, coll, verts=3, rot=(math.pi / 2, 0, 0))
        C.text3d(name + '_mm%d' % s, 'MM', (x_ + s * 0.0, y_ + s * 0.004, z_ - 0.012), size=0.032, m=C.mat('s_black', (0.01, 0.01, 0.012), rough=0.35, coat=0.5), coll=coll,
                 rot=(math.pi / 2, 0, math.pi if s > 0 else 0), extrude=0.001, font=FONT_B)
    kids = [o for o in coll.objects if o.name.startswith(name + '_') and o.parent is None]
    parent(kids, root)
    return dict(root=root, body=body, glass=green, roof=roof, wheels=wheels, beams=beams, paint=body_m, head=head, r=SWR)


def mesh_mat():
    if 'mb_mesh' in bpy.data.materials:
        return bpy.data.materials['mb_mesh']
    m = bpy.data.materials.new('mb_mesh'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord'); vo = nd.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 55.0
    ln.new(tc.outputs['Object'], vo.inputs['Vector'])
    mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.18; mr.inputs[2].default_value = 0.30
    ln.new(vo.outputs['Distance'], mr.inputs[0])
    p.inputs['Base Color'].default_value = (0.75, 0.75, 0.78, 1)
    inv = nd.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    ln.new(mr.outputs[0], inv.inputs[1]); ln.new(inv.outputs[0], p.inputs['Metallic'])
    mc = nd.new('ShaderNodeMix'); mc.data_type = 'RGBA'
    ln.new(mr.outputs[0], mc.inputs[0]); mc.inputs[6].default_value = (0.8, 0.8, 0.82, 1); mc.inputs[7].default_value = (0.01, 0.01, 0.01, 1)
    ln.new(mc.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.2
    return m


def forged_wheel(name, coll, side=1, r=SWR, w=0.27, rr=0.285, spokes=30):
    """low-profile tyre + bright multi-spoke forged rim (Maybach-classic style, no centre badge)"""
    piv = empty(name, (0, 0, 0), coll)
    tyre = C.mat('tyre', (0.025, 0.025, 0.025), rough=0.75)
    rim = C.mat('rim_forged', (0.85, 0.86, 0.88), metal=1.0, rough=0.12)
    dark = C.mat('rim_dark', (0.02, 0.02, 0.02), rough=0.6)
    parts = []
    t = C.cyl(name + '_tyre', r, w, (0, 0, 0), tyre, coll, verts=56, rot=(math.pi / 2, 0, 0))
    bv = t.modifiers.new('bv', 'BEVEL'); bv.width = 0.035; bv.segments = 4; bv.limit_method = 'ANGLE'
    for p in t.data.polygons:
        p.use_smooth = True
    parts.append(t)
    oy = side * (w * 0.5 - 0.005)
    parts.append(C.cyl(name + '_well', rr, 0.02, (0, oy - side * 0.03, 0), dark, coll, verts=48, rot=(math.pi / 2, 0, 0)))
    bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.012, major_segments=56, minor_segments=8)
    lip = bpy.context.active_object; lip.name = name + '_lip'
    for c_ in lip.users_collection:
        c_.objects.unlink(lip)
    coll.objects.link(lip); lip.location = (0, oy, 0); lip.rotation_euler = (math.pi / 2, 0, 0); C.assign(lip, rim); parts.append(lip)
    for j in range(spokes):
        a = 2 * math.pi * j / spokes
        sp_ = C.box(name + '_sp%d' % j, (rr * 0.78, 0.018, 0.011), (math.cos(a) * rr * 0.52, oy, math.sin(a) * rr * 0.52), rim, coll,
                    rot=(math.radians(side * 18), -a, 0))
        parts.append(sp_)
    parts.append(C.cyl(name + '_hub', rr * 0.20, 0.03, (0, oy + side * 0.005, 0), rim, coll, verts=24, rot=(math.pi / 2, 0, 0)))
    parent(parts, piv)
    return piv


def star_badge(name, coll, m, r=0.045, th=0.006, ring=True):
    """three-pointed star in a ring, lying in the local YZ plane (faces +X)"""
    bm = bmesh.new()
    pts = []
    for i in range(6):
        a = math.pi / 2 + i * math.pi / 3
        rad = r * (0.93 if i % 2 == 0 else 0.16)
        pts.append((0.0, rad * math.cos(a), rad * math.sin(a)))
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.x += th
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll); C.assign(o, m)
    parts = [o]
    if ring:
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.075, major_segments=40, minor_segments=8)
        t = bpy.context.active_object; t.name = name + '_ring'
        for c_ in t.users_collection:
            c_.objects.unlink(t)
        coll.objects.link(t); t.rotation_euler = (0, math.pi / 2, 0); t.location = (th / 2, 0, 0); C.assign(t, m)
        parts.append(t)
    piv = empty(name + '_piv', (0, 0, 0), coll)
    parent(parts, piv)
    return piv


def poly_curve(name, pts, bev, m, coll):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1)
    cu.bevel_depth = bev; cu.bevel_resolution = 2
    o = C.new_obj(name, cu, coll); o.data.materials.append(m)
    return o


def window_quad(name, coll, m, x0, x1, z0, z1, side=1, out=0.012):
    """UV quad on the side-window plane (car-local), for crack overlays"""
    bm = bmesh.new()
    p = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    vs = [bm.verts.new((x, side * (glass_y(z, x) + out), z)) for x, z in p]
    f = bm.faces.new(vs if side > 0 else list(reversed(vs)))
    uv = bm.loops.layers.uv.new()
    for lp, v in zip(f.loops, f.verts):
        lp[uv].uv = ((v.co.x - x0) / (x1 - x0), (v.co.z - z0) / (z1 - z0))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll); o.data.materials.append(m)
    return o


def spark_burst(coll, pos, normal, f0, n=28, speed=0.05, life=14, seed=1, grav=0.0025, col=(1.0, 0.6, 0.18), size=0.004, length=0.05):
    """n emissive streaks keyed frame-by-frame from pos along a cone around normal (units per frame)"""
    rnd = random.Random(seed)
    m = emit_mat('spk_%d' % seed, col, 70.0)
    nrm = Vector(normal).normalized()
    objs = []
    for i in range(n):
        d = (nrm + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1.0))) * 0.9).normalized()
        v = d * speed * rnd.uniform(0.4, 1.3)
        o = C.cyl('spk%d_%d' % (seed, i), size, length * rnd.uniform(0.6, 1.4), (0, 0, -50), m, coll, verts=4)
        o.rotation_mode = 'QUATERNION'
        p = Vector(pos); vv = v.copy(); L = int(life * rnd.uniform(0.6, 1.2))
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
        for f in range(f0, f0 + L + 1):
            o.location = p; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(vv.normalized())
            sc = 1.0 - (f - f0) / (L + 1)
            o.scale = (sc, sc, 1.0 + 2.0 * vv.length / max(speed, 1e-4)) if f < f0 + L else (0, 0, 0)
            for dp in ('location', 'rotation_quaternion', 'scale'):
                o.keyframe_insert(dp, frame=f)
            p = p + vv; vv.z -= grav
        objs.append(o)
    return objs


def slug(coll, name, pos, f0, normal=(0, 1, 0), seed=1, ground=0.0, fall=True):
    """flattened bullet (mushroomed disc) appearing at pos, then dropping down the panel to the ground with small bounces"""
    rnd = random.Random(seed)
    m = C.mat('slug_m', (0.75, 0.55, 0.3), metal=1.0, rough=0.35)
    o = C.cyl(name, 0.009, 0.006, pos, m, coll, verts=14, rot=(math.pi / 2, 0, 0))
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
    o.scale = (1.4, 1.4, 1.0); o.keyframe_insert('scale', frame=f0)
    if not fall:
        return o
    p = Vector(pos) + Vector(normal) * 0.01; v = Vector(normal) * 0.004; spin = 0
    for f in range(f0, f0 + 90):
        o.location = p; o.rotation_euler = (math.pi / 2 + spin, spin * 0.7, 0)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        p = p + v; v.z -= 0.0011; spin += 0.15
        if p.z < ground + 0.006:
            p.z = ground + 0.006; v.z = -v.z * 0.35; v.x *= 0.6; v.y *= 0.6
    return o


def bullet_mark(coll, name, pos, normal, f0, r=0.022):
    """grey scuff + dark centre on the paint (no penetration)"""
    m = C.mat('mark_m', (0.35, 0.35, 0.36), metal=0.9, rough=0.5)
    m2 = C.mat('markc_m', (0.02, 0.02, 0.02), rough=0.8)
    nrm = Vector(normal).normalized()
    q = Vector((0, 0, 1)).rotation_difference(nrm)
    a = C.cyl(name, r, 0.002, Vector(pos) + nrm * 0.001, m, coll, verts=16)
    b = C.cyl(name + 'c', r * 0.4, 0.003, Vector(pos) + nrm * 0.002, m2, coll, verts=12)
    for o in (a, b):
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
        o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f0)
    return a, b


def tracer(coll, name, p0, p1, f0, f1):
    """bright bullet streak flying p0 -> p1 between f0 and f1 (disappears at impact)"""
    m = emit_mat('tracer_m', (1.0, 0.85, 0.5), 80.0)
    d = Vector(p1) - Vector(p0)
    o = C.cyl(name, 0.004, 0.35, p0, m, coll, verts=6)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        o.location = Vector(p0) + d * u - d.normalized() * 0.17
        o.scale = (1, 1, 1); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f1 + 1)
    for fc in C.fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    return o


MB_GLB = PM + '/assets/maybach.glb'
MB_FA, MB_RA, MB_WR = 1.81, -1.50, 0.365      # after the 180 deg turn: front axle +x, rear axle -x


def maybach(name, coll, paint_col=(0.008, 0.008, 0.010)):
    """Sketchfab 'Mercedes-Benz Maybach 2022' by Mpgs.studio3DModels (CC BY 4.0). Front -> +X, wheels on z=0.
    Returns dict like sedan(): root, wheels (axle pivots spinning about local Y), paint, glass objs, beams."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=MB_GLB)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        for c_ in list(o.users_collection):
            c_.objects.unlink(o)
        coll.objects.link(o)
    for o in list(new):
        if o.type == 'MESH' and o.name in ('Object_6', 'Object_7') or (o.type == 'MESH' and len(o.data.polygons) <= 16):
            bpy.data.objects.remove(o, do_unlink=True); new.remove(o)
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == 'MESH']
    # bake world transforms, drop the importer hierarchy
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)
    root = empty(name, (0, 0, 0), coll)
    turn = Matrix.Rotation(math.pi, 4, 'Z')
    for o in meshes:
        o.matrix_world = turn @ o.matrix_world
        o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4)
        for p in o.data.polygons:
            p.use_smooth = True
        o.parent = root
    # wheels: tyre/rim/brake meshes per axle -> pivot at the axle centre
    wheels = []
    for ax in (MB_FA, MB_RA):
        piv = empty(name + '_axle%.2f' % ax, (ax, 0, MB_WR), coll); piv.parent = root
        for o in meshes:
            xs = [v.co.x for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
            cx = (min(xs) + max(xs)) / 2
            if abs(cx - ax) < 0.2 and max(zs) < 0.80 and (max(xs) - min(xs)) < 0.8:
                o.data.transform(Matrix.Translation((-ax, 0, -MB_WR))); o.parent = piv
        wheels.append(piv)
    paint = None
    for m in bpy.data.materials:
        if m.name.lower().startswith('car_paint') and m.use_nodes:
            p = m.node_tree.nodes.get('Principled BSDF')
            if p:
                for l in list(m.node_tree.links):
                    if l.to_socket == p.inputs['Base Color']:
                        m.node_tree.links.remove(l)
                p.inputs['Base Color'].default_value = tuple(paint_col) + (1,)
                p.inputs['Metallic'].default_value = 0.0; p.inputs['Roughness'].default_value = 0.06; p.inputs['Specular IOR Level'].default_value = 0.25
                p.inputs['Coat Weight'].default_value = 0.8; p.inputs['Coat Roughness'].default_value = 0.01
                paint = paint or m
    glass = [o for o in meshes if any(ms.material and ms.material.name == 'Glass' for ms in o.material_slots)]
    beams = []
    for s in (-1, 1):
        sp = C.spot(name + '_beam%d' % s, (2.66, s * 0.62, 0.86), (30, s * 0.9, -0.4), 0, size_deg=46, blend=0.6, color=(1.0, 0.96, 0.9), radius=0.05)
        sp.parent = root; beams.append(sp)
    return dict(root=root, wheels=wheels, paint=paint, glass=glass, meshes=meshes, beams=beams, r=MB_WR)
