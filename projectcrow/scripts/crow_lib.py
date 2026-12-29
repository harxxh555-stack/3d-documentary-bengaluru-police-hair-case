"""KAUWA ATM reel: Indian rooftop, wooden coin-for-peanut box, props.  Z up, metres.  Terrace floor z=0 (y<0), parapet along X at y=0, city beyond (+y)."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectcoal/scripts'); sys.path.insert(0, '/home/user/projectcrow/scripts')
from coal_lib import *
import coal_lib
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from pm_base import smooth
from crowrig import Crow, SRC, cyc
P = '/home/user/projectcrow'; OUT = P + '/renders/frames'; TX = P + '/assets/tex/'
PZ = 0.95                      # parapet top
BW, BD, BH = 0.50, 0.34, 0.30  # box
GZ = -13.0                     # street level


def setup_c(res=0.6, spp=12, exp=0.0, frame_end=300):
    s = coal_lib.setup(res=res, spp=spp, exp=exp, frame_end=frame_end, world=(0.02, 0.02, 0.02)); s.cycles.max_bounces = 5
    s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.35
    return s


def cam_new(lens=35, dof=None, fstop=2.8):
    c = C.camera('Cam', lens=lens, dof_obj=dof, fstop=fstop); c.data.clip_start = 0.01; c.data.clip_end = 900
    return c


def daylight(strength=0.8, rot=100, sun=3.6, sun_rot=(52, 0, -35), col=(1.0, 0.88, 0.70)):
    kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky', strength=strength, rot=rot)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = 0.015; l.color = col
    o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in sun_rot]
    return o


def img_mat(name, path, rough=0.7, two=False):
    m = C.mat(name, (1, 1, 1), rough=rough); nd, ln = m.node_tree.nodes, m.node_tree.links
    n = nd.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True); ln.new(n.outputs[0], nd['Principled BSDF'].inputs['Base Color'])
    return m


def mesh_obj(name, bm, mats, coll, smooth_=False):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    if smooth_:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll.objects.link(o); return o


def add_box(bm, c, s, mi=0):
    x, y, z = c; a, b, h = s[0] / 2, s[1] / 2, s[2] / 2
    v = [bm.verts.new((x + i * a, y + j * b, z + k * h)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        f = bm.faces.new([v[i] for i in q]); f.material_index = mi


# ------------------------------------------------------------------ city
def plaster(k):
    cols = [(0.86, 0.74, 0.52), (0.80, 0.52, 0.40), (0.62, 0.74, 0.78), (0.88, 0.84, 0.74), (0.84, 0.62, 0.62), (0.66, 0.76, 0.58), (0.90, 0.78, 0.34), (0.72, 0.70, 0.68)]
    return pbr('pl%d' % k, 'painted_plaster_wall', scale=0.25, tint=cols[k % len(cols)], bump=0.25)


def building(coll, x, y, w, d, floors, k, seed, tank=True, detail=True):
    rnd = random.Random(seed); bm = bmesh.new(); fh = 3.1; h = floors * fh
    add_box(bm, (0, 0, h / 2), (w, d, h), 0); add_box(bm, (0, 0, h + 0.45), (w, d, 0.9), 0)
    add_box(bm, (0, 0, h + 0.905), (w - 0.4, d - 0.4, 0.012), 2)
    nx = max(2, int(w / 2.6))
    for fl in range(floors):
        z = fl * fh + 1.55
        add_box(bm, (0, -d / 2 - 0.06, fl * fh), (w + 0.12, 0.16, 0.14), 1)
        for i in range(nx):
            xx = -w / 2 + (i + 0.5) * w / nx; t = rnd.random()
            if t < 0.36 and detail:                              # balcony
                add_box(bm, (xx, -d / 2 - 0.02, z + 0.1), (1.0, 0.1, 2.1), 3); add_box(bm, (xx, -d / 2 - 0.55, z - 1.45), (1.9, 1.1, 0.12), 1)
                for q in range(9):
                    add_box(bm, (xx - 0.9 + q * 0.225, -d / 2 - 1.05, z - 0.95), (0.03, 0.03, 0.95), 4)
                add_box(bm, (xx, -d / 2 - 1.05, z - 0.46), (1.9, 0.06, 0.05), 4)
                if rnd.random() < 0.6:                            # washing
                    for q in range(3):
                        add_box(bm, (xx - 0.6 + q * 0.55, -d / 2 - 1.0, z - 0.75 + 0.1 * rnd.random()), (0.42, 0.02, 0.7), rnd.choice((5, 6, 7)))
            else:
                add_box(bm, (xx, -d / 2 - 0.015, z), (1.15, 0.08, 1.25), 1); add_box(bm, (xx, -d / 2 - 0.03, z), (1.0, 0.09, 1.1), 3); add_box(bm, (xx, -d / 2 - 0.05, z), (0.04, 0.09, 1.1), 1)
                add_box(bm, (xx, -d / 2 - 0.25, z + 0.78), (1.4, 0.5, 0.07), 1)
                if rnd.random() < 0.25:
                    add_box(bm, (xx + 0.75, -d / 2 - 0.22, z - 0.75), (0.75, 0.32, 0.5), 8)
    if tank:
        tx = rnd.uniform(-w / 3, w / 3); add_box(bm, (tx, d * 0.15, h + 1.6), (2.4, 2.4, 1.6), 0)
        for r, z0, z1 in ((0.62, 2.4, 3.6),):
            vs = []
            for zz, rr in ((z0, r), (z1, r), (z1 + 0.18, r * 0.5), (z1 + 0.25, r * 0.5)):
                vs.append([bm.verts.new((tx + rr * math.cos(a * math.pi / 9), d * 0.15 + rr * math.sin(a * math.pi / 9), h + zz)) for a in range(18)])
            for a_, b_ in zip(vs, vs[1:]):
                for i in range(18):
                    f = bm.faces.new((a_[i], a_[(i + 1) % 18], b_[(i + 1) % 18], b_[i])); f.material_index = 9 if seed % 3 else 10
            f = bm.faces.new(vs[-1]); f.material_index = 9
    ms = [plaster(k), pbr('trim', 'grey_plaster_03', scale=0.4, tint=(0.95, 0.92, 0.88), bump=0.2), pbr('roofc', 'concrete_floor_worn_001', scale=0.3, tint=(0.8, 0.74, 0.68)),
          C.mat('b_glass', (0.02, 0.03, 0.04), rough=0.1, spec=0.8), C.mat('b_rail', (0.10, 0.12, 0.14), rough=0.5), C.mat('cl_r', (0.6, 0.06, 0.08), rough=0.9), C.mat('cl_b', (0.08, 0.22, 0.5), rough=0.9),
          C.mat('cl_w', (0.8, 0.8, 0.76), rough=0.9), C.mat('b_ac', (0.7, 0.7, 0.68), rough=0.5), C.mat('tank_k', (0.015, 0.015, 0.017), rough=0.45), C.mat('tank_b', (0.03, 0.13, 0.35), rough=0.45)]
    o = mesh_obj('bld', bm, ms, coll); o.location = (x, y, GZ); return o


def city(coll, seed=7, rows=5, xr=(-46, 46), y0=13):
    rnd = random.Random(seed); y = y0; k = 0
    for r in range(rows):
        x = xr[0] - r * 14
        while x < xr[1] + r * 14:
            w = rnd.uniform(7, 12); d = rnd.uniform(8, 11); fl = rnd.choice((3, 3, 4, 4, 5)) + (1 if r > 2 and rnd.random() < 0.4 else 0)
            building(coll, x + w / 2, y + d / 2 + rnd.uniform(-1, 1), w, d, fl, rnd.randrange(8), seed * 100 + k, detail=r < 3); x += w + rnd.uniform(0.6, 3.0); k += 1
        y += rnd.uniform(15, 19)
    C.plane('ground', 600, 600, (0, 200, GZ), pbr('road', 'asphalt_02', scale=0.25, tint=(0.8, 0.76, 0.7)), coll)
    pts = [(rnd.uniform(*xr), rnd.uniform(y0 - 6, y0 - 2.5), GZ, rnd.uniform(1.7, 2.6), rnd.uniform(0, 6)) for _ in range(9)]
    scatter('tree_small_02', coll, pts)


_TREE = {}


def scatter(slug, coll, pts):
    if slug not in _TREE:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PH + 'models/%s/%s.gltf' % (slug, slug))
        c = bpy.data.collections.new('src_' + slug)
        for o in [o for o in bpy.data.objects if o not in before]:
            for k in list(o.users_collection):
                k.objects.unlink(o)
            c.objects.link(o)
        _TREE[slug] = c
    for x, y, z, sc, yaw in pts:
        e = bpy.data.objects.new('i_' + slug, None); coll.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = _TREE[slug]
        e.location = (x, y, z); e.scale = (sc,) * 3; e.rotation_euler = (0, 0, yaw)


def terrace(coll, props=True):
    wall = pbr('par', 'concrete_wall_008', scale=0.55, tint=(1.0, 0.93, 0.84), bump=0.6); paint_ = pbr('parp', 'painted_plaster_wall', scale=0.4, tint=(0.82, 0.55, 0.36), bump=0.5)
    C.box('parapet', (30, 0.56, PZ - 0.07), (0, 0.03, (PZ - 0.07) / 2), paint_, coll); C.box('coping', (30, 0.66, 0.08), (0, 0.03, PZ - 0.04), wall, coll, bevel=0.012)
    C.box('own_wall', (30, 0.3, 13), (0, 0.15, -6.5), paint_, coll)
    C.box('floor', (30, 14, 0.2), (0, -7.2, -0.1), pbr('tfl', 'floor_tiles_06', scale=0.5, tint=(0.95, 0.72, 0.58), bump=0.4), coll)
    # stair-head room + tank behind the camera side (seen when looking back)
    C.box('room', (5.0, 3.6, 2.7), (3.4, -7.2, 1.35), pbr('roomw', 'painted_plaster_wall', scale=0.35, tint=(0.62, 0.78, 0.80), bump=0.4), coll); C.box('roomtop', (5.5, 4.1, 0.16), (3.4, -7.2, 2.78), wall, coll, bevel=0.01)
    C.box('door', (0.95, 0.08, 2.05), (2.4, -5.40, 1.03), C.mat('door_g', (0.05, 0.22, 0.17), rough=0.5), coll, bevel=0.01); C.box('win', (1.1, 0.08, 0.9), (4.5, -5.40, 1.55), C.mat('b_glass', (0.02, 0.03, 0.04), rough=0.1, spec=0.8), coll)
    C.box('par_l', (0.4, 14, PZ), (-9, -7, PZ / 2), paint_, coll); C.box('par_b', (30, 0.4, PZ), (0, -13, PZ / 2), paint_, coll)
    if props:
        C.cyl('tankw', 0.65, 1.35, (-3.6, -7.4, 1.5), C.mat('tank_k', (0.015, 0.015, 0.017), rough=0.45), coll, verts=48); C.box('tankst', (1.6, 1.6, 0.8), (-3.6, -7.4, 0.4), wall, coll, bevel=0.01)
        for x in (-6.5, 1.0):
            C.cyl('clp', 0.03, 2.1, (x, -4.6, 1.05), C.mat('b_rail', (0.10, 0.12, 0.14), rough=0.5), coll, verts=12)
        bar('rope', (-6.5, -4.6, 2.05), (1.0, -4.6, 2.05), 0.012, C.mat('rope', (0.6, 0.55, 0.4), rough=0.9), coll)
        rnd = random.Random(2)
        for i, col in enumerate(((0.65, 0.08, 0.10), (0.85, 0.82, 0.76), (0.10, 0.26, 0.55), (0.88, 0.55, 0.08), (0.8, 0.8, 0.78))):
            bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=16, size=1); g = bpy.context.object
            for c in list(g.users_collection):
                c.objects.unlink(g)
            coll.objects.link(g); ph = rnd.uniform(0, 6)
            for v in g.data.vertices:
                x, y = v.co.x, v.co.y; v.co = Vector((x * 1.05, 0.05 * math.sin(9 * x + ph) * (0.5 - y), y * 0.95 - 0.475))
            for p in g.data.polygons:
                p.use_smooth = True
            g.data.materials.append(C.mat('clo%d' % i, col, rough=0.9)); g.location = (-5.7 + i * 1.32, -4.6, 2.04)


# ------------------------------------------------------------------ the box
def wood(name='bwood', tint=(0.92, 0.70, 0.48), scale=2.2):
    return pbr(name, 'oak_veneer_01', scale=scale, tint=tint, bump=0.35, rough_mul=1.0)


SLOT = Vector((0.10, 0.03, PZ + BH + 0.012))     # world position of the coin slot (top)
TRAY = Vector((0.13, -BD / 2 - 0.05, PZ + 0.035))  # tray floor centre


def atm_box(coll, z=PZ, front=True, sign=True, tray=True):
    """Origin at the box base centre on the parapet; -Y is the front.  Lid is a separate hinged empty (hinge along the back top edge)."""
    r = bpy.data.objects.new('box', None); coll.objects.link(r); r.location = (0, 0, z); w = wood(); dk = wood('bwood2', (0.62, 0.42, 0.26)); th = 0.014; out = dict(root=r)
    def b(n, s, l, m=w, bev=0.003, par=r):
        o = C.box(n, s, l, m, coll, bevel=bev); o.parent = par; return o
    b('bb', (BW, BD, th), (0, 0, th / 2)); b('bk', (BW, th, BH), (0, BD / 2 - th / 2, BH / 2)); b('bl', (th, BD, BH), (-BW / 2 + th / 2, 0, BH / 2)); b('br', (th, BD, BH), (BW / 2 - th / 2, 0, BH / 2))
    fy = -BD / 2 + th / 2
    if front:                                                     # front with window (left) and tray opening (right)
        b('f_top', (BW - 2 * th, th, 0.115), (0, fy, BH - 0.0575)); b('f_mid', (0.03, th, BH - 0.115), (-0.005, fy, (BH - 0.115) / 2)); b('f_l', (0.022, th, BH - 0.115), (-BW / 2 + th + 0.011, fy, (BH - 0.115) / 2))
        b('f_r', (0.022, th, BH - 0.115), (BW / 2 - th - 0.011, fy, (BH - 0.115) / 2)); b('f_bl', (0.21, th, 0.022), (-0.12, fy, 0.011 + th)); b('f_rt', (0.203, th, 0.085), (0.1125, fy, BH - 0.115 - 0.0425))
        gl = C.mat('winglass', (0.9, 0.95, 0.95), rough=0.03); pp = gl.node_tree.nodes['Principled BSDF']; pp.inputs['Alpha'].default_value = 0.13; pp.inputs['Specular IOR Level'].default_value = 0.8
        b('glass', (0.205, 0.004, 0.16), (-0.12, fy, 0.105), gl, 0)
    b('divider', (th, BD - 2 * th, BH - 0.02), (-0.005, 0, BH / 2 - 0.005), dk)
    if tray:
        tx, ty = 0.12, -BD / 2 - 0.05
        b('t_b', (0.20, 0.13, 0.010), (tx, ty, 0.017), dk); b('t_f', (0.20, 0.010, 0.045), (tx, ty - 0.065, 0.034)); b('t_l', (0.010, 0.13, 0.045), (tx - 0.10, ty, 0.034)); b('t_r', (0.010, 0.13, 0.045), (tx + 0.10, ty, 0.034))
    lid = bpy.data.objects.new('lid', None); coll.objects.link(lid); lid.parent = r; lid.location = (0, BD / 2, BH); out['lid'] = lid
    y0 = -BD / 2                                                 # lid panels around the slot (slot 62 x 9 mm)
    sx, sy = SLOT.x, SLOT.y; ov = 0.012; X0, X1, Y0, Y1 = -BW / 2 - ov, BW / 2 + ov, -BD / 2 - ov, BD / 2 + ov
    def l(n, xa, xb, ya, yb):
        o = C.box(n, (xb - xa, yb - ya, 0.016), ((xa + xb) / 2, (ya + yb) / 2 + y0, 0.008), w, coll, bevel=0); o.parent = lid; return o
    l('l1', X0, sx - 0.031, Y0, Y1); l('l2', sx + 0.031, X1, Y0, Y1); l('l3', sx - 0.031, sx + 0.031, Y0, sy - 0.0055); l('l4', sx - 0.031, sx + 0.031, sy + 0.0055, Y1)
    br = C.mat('brass', (0.80, 0.55, 0.20), rough=0.28, metal=1.0)
    for yy in (sy - 0.010, sy + 0.010):
        o = C.box('sp', (0.078, 0.008, 0.003), (sx, yy + y0, 0.0175), br, coll, bevel=0.001); o.parent = lid
    for xx in (sx - 0.037, sx + 0.037):
        o = C.box('sp2', (0.006, 0.028, 0.003), (xx, sy + y0, 0.0175), br, coll, bevel=0.001); o.parent = lid
    for xx in (-0.17, 0.17):
        o = C.cyl('hinge', 0.007, 0.05, (xx, 0.008, 0.002), br, coll, verts=16, rot=(0, math.pi / 2, 0)); o.parent = lid
    if sign and front:
        bm = bmesh.new(); uv = bm.loops.layers.uv.new('u'); W2, H2 = 0.185, 0.0555
        v = [bm.verts.new((x, 0, z_)) for x, z_ in ((-W2, -H2), (W2, -H2), (W2, H2), (-W2, H2))]; f = bm.faces.new(v)
        for lp, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = u
        o = mesh_obj('sign', bm, [img_mat('signm', TX + 'sign.png', 0.55)], coll); o.parent = r; o.location = (0, -BD / 2 - 0.0075, BH - 0.0585)
        k = b('signb', (0.378, 0.006, 0.117), (0, -BD / 2 - 0.0035, BH - 0.0585), dk, 0.001)
    return out


# ------------------------------------------------------------------ props
_ME = {}


def coin(name, coll, loc=(0, 0, 0), rot=(0, 0, 0), r=0.0165):
    """Generic two-tone coin (made-up design: ring + '10' + dots)."""
    if 'coin' not in _ME:
        g = C.mat('coin_g', (0.85, 0.58, 0.20), rough=0.25, metal=1.0); sv = C.mat('coin_s', (0.72, 0.72, 0.74), rough=0.25, metal=1.0); ob = []
        ob.append(C.cyl('c0', 1.0, 0.13, (0, 0, 0), g, coll, verts=72)); ob.append(C.cyl('c1', 0.66, 0.145, (0, 0, 0), sv, coll, verts=60))
        for s in (-1, 1):
            t = torus_('c2', 0.95, 0.045, (0, 0, s * 0.062), g, coll); ob.append(t); ob.append(torus_('c3', 0.67, 0.022, (0, 0, s * 0.07), g, coll))
            x = C.text3d('ct', '10', (0, 0, s * 0.072), size=0.78, m=sv, coll=coll, rot=(0 if s > 0 else math.pi, 0, 0), extrude=0.018); x.data.align_x = 'CENTER'; x.data.align_y = 'CENTER'
            for o in list(bpy.context.selected_objects):
                o.select_set(False)
            bpy.context.view_layer.objects.active = x; x.select_set(True); bpy.ops.object.convert(target='MESH'); ob.append(bpy.context.view_layer.objects.active)
            for k in range(20):
                a = k * math.pi / 10; ob.append(C.sphere('cd', 0.035, (0.80 * math.cos(a), 0.80 * math.sin(a), s * 0.066), g, coll))
        _ME['coin'] = join(ob)
    o = bpy.data.objects.new(name, _ME['coin']); coll.objects.link(o); o.scale = (r,) * 3; o.location = loc; o.rotation_euler = rot; return o


def torus_(n, R, r, loc, m, coll):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=60, minor_segments=8, location=loc); o = bpy.context.object
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o); o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def join(ob):
    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    for o in ob:
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        o.select_set(True)
    bpy.context.view_layer.objects.active = ob[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); me = o.data; me.use_fake_user = True
    bpy.data.objects.remove(o); return me


def peanut(name, coll, loc=(0, 0, 0), rot=(0, 0, 0), sc=1.0, v=0):
    """Peanut in shell: two lobes, waist, ridged net pattern.  About 38 mm long along X."""
    key = 'pn%d' % (v % 4)
    if key not in _ME:
        rnd = random.Random(v); bm = bmesh.new(); N, K = 64, 48; L = 0.019 * rnd.uniform(0.92, 1.08); w1, w2 = rnd.uniform(0.0070, 0.0082), rnd.uniform(0.0064, 0.0078); bend = rnd.uniform(-0.0018, 0.0018); rows = []
        for i in range(N + 1):
            u = -1 + 2 * i / N; base = max(0.0, 1 - abs(u) ** 3.2) ** 0.5; lob = (w1 if u < 0 else w2) * (1 - w_(u)) + 0.0056 * w_(u); rr = base * lob
            row = []
            for j in range(K):
                a = 2 * math.pi * j / K; ridge = 0.00042 * (abs(math.sin(5 * a)) ** 0.5 - 0.5) + 0.00034 * (abs(math.sin(13 * u + 0.6 * math.sin(5 * a))) ** 0.6 - 0.5)
                q = rr + ridge * min(1, rr / 0.004); row.append(bm.verts.new((L * u, q * math.cos(a), q * math.sin(a) + bend * math.cos(2.2 * u))))
            rows.append(row)
        for a_, b_ in zip(rows, rows[1:]):
            for j in range(K):
                bm.faces.new((a_[j], b_[j], b_[(j + 1) % K], a_[(j + 1) % K]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = C.mat('peanut', (0.62, 0.37, 0.16), rough=0.75); nd, ln = m.node_tree.nodes, m.node_tree.links
        if v == 0 or 'pn_done' not in _ME:
            _ME['pn_done'] = 1; tc = nd.new('ShaderNodeTexCoord'); n = nd.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 260; n.inputs['Detail'].default_value = 5; ln.new(tc.outputs['Object'], n.inputs['Vector'])
            cr = nd.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.33, 0.165, 0.06, 1); cr.color_ramp.elements[1].position = 0.65; cr.color_ramp.elements[1].color = (0.74, 0.48, 0.23, 1); ln.new(n.outputs[0], cr.inputs[0]); ln.new(cr.outputs[0], nd['Principled BSDF'].inputs['Base Color'])
        o = mesh_obj('pnm', bm, [m], coll, True); _ME[key] = o.data; bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, _ME[key]); coll.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3; return o


def w_(u):
    return math.exp(-(u / 0.28) ** 2)


def paper(name, coll, w=0.10, h=0.07, seed=1, crumple=0.004, uvr=(0.05, 0.05, 0.6, 0.4), torn=True):
    rnd = random.Random(seed); bm = bmesh.new(); uv = bm.loops.layers.uv.new('u'); N, M = 22, 16; from mathutils import noise; off = Vector((seed * 3.1, 0, 0)); V = []
    for i in range(N + 1):
        r = []
        for j in range(M + 1):
            x, y = i / N, j / M; ex = 0.0
            px_, py_ = (x - 0.5) * w, (y - 0.5) * h
            if torn and (i in (0, N) or j in (0, M)):
                k = noise.noise(Vector((x * 9, y * 9, 0)) + off) * 0.006; px_ += k * (1 if i in (0, N) else 0.2); py_ += k * (1 if j in (0, M) else 0.2)
            z = crumple * 2.2 * noise.noise(Vector((x * 2.6, y * 2.2, 0)) + off) + crumple * abs(noise.noise(Vector((x * 6, y * 5, 2)) + off))
            r.append((bm.verts.new((px_, py_, z)), (uvr[0] + (uvr[2] - uvr[0]) * x, uvr[1] + (uvr[3] - uvr[1]) * y)))
        V.append(r)
    for i in range(N):
        for j in range(M):
            q = (V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]); f = bm.faces.new([a for a, _ in q])
            for lp, (_, u) in zip(f.loops, q):
                lp[uv].uv = u
    return mesh_obj(name, bm, [img_mat('newsp', TX + 'paper.png', 0.85)], coll, True)


def key(o, f, loc=None, rot=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)


def drop(o, f0, p0, rest, rrot, g=9.81, bounces=((0.32, 0.22), (0.12, 0.05)), spin=(9, 4, 6), F=300, slow=1.0, arc=0.0):
    """Ballistic fall p0->rest starting at frame f0 (30 fps), then small bounces; keyed every frame.  Returns the landing frame."""
    p0, rest = Vector(p0), Vector(rest); g = g * slow * slow; h = p0.z - rest.z; v = arc * slow; T1 = (v + math.sqrt(v * v + 2 * g * max(h, 1e-4))) / g
    segs = [(0.0, T1, p0, None)]; vz = v - g * T1; t = T1; R = Vector(rrot); S = Vector(spin); hit = p0.lerp(rest, 0.80); hit.z = rest.z; ends = [(0, T1, p0, hit, v)]; prev = hit; n = len(bounces)
    for i, (e, _) in enumerate(bounces):
        vv = abs(vz) * e; d = 2 * vv / g; q = hit.lerp(rest, (i + 1) / n); ends.append((t, t + d, prev, q, vv)); t += d; prev = q
    Te = t
    for f in range(max(1, int(f0) - 1), F + 1):
        s_ = (f - f0) / 30.0
        if s_ <= 0:
            p = p0; a = 0
        elif s_ >= Te:
            p = rest; a = 1
        else:
            a = s_ / Te
            for t0, t1, A_, B_, vv in ends:
                if t0 <= s_ <= t1 + 1e-9:
                    q = (s_ - t0) / max(1e-6, t1 - t0); p = A_.lerp(B_, q); p.z = A_.z + vv * (s_ - t0) - 0.5 * g * (s_ - t0) ** 2; break
        key(o, f, p, R + S * (1 - a) ** 1.5)
        if s_ > Te + 0.1:
            break
    set_interp(o, 'LINEAR'); return f0 + T1 * 30


def follow(obj, emp, coll, offset=(0, 0, 0), rot=(0, 0, 0)):
    obj.parent = emp; obj.location = offset; obj.rotation_euler = rot


def vis(o, f_on=None, f_off=None):
    """render visibility window [f_on, f_off)."""
    if f_on is not None:
        o.hide_render = True; o.keyframe_insert('hide_render', frame=1 if f_on > 1 else 0); o.hide_render = False; o.keyframe_insert('hide_render', frame=f_on)
    if f_off is not None:
        if f_on is None:
            o.hide_render = False; o.keyframe_insert('hide_render', frame=0)
        o.hide_render = True; o.keyframe_insert('hide_render', frame=f_off)


def coins_heap(coll, c, n, r=0.05, seed=1, z0=0.0, hmax=0.03, parent=None):
    rnd = random.Random(seed)
    for k in range(n):
        q = rnd.random() ** 0.6 * r; a = rnd.uniform(0, 6.28); z = z0 + 0.002 + hmax * (1 - q / r) * rnd.random()
        o = coin('hc%d' % k, coll, (c[0] + q * math.cos(a), c[1] + q * math.sin(a), z), (rnd.uniform(-0.45, 0.45), rnd.uniform(-0.45, 0.45), rnd.uniform(0, 6)))
        if parent:
            o.parent = parent


def nuts_heap(coll, c, n, rx, ry, seed=1, layers=2):
    rnd = random.Random(seed); out = []
    for k in range(n):
        l = k * layers // n; out.append(peanut('hn%d' % k, coll, (c[0] + rnd.uniform(-rx, rx) * (1 - 0.35 * l), c[1] + rnd.uniform(-ry, ry) * (1 - 0.35 * l), c[2] + 0.008 + 0.012 * l), (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.25, 0.25), rnd.uniform(0, 6.28)), v=k))
    return out
