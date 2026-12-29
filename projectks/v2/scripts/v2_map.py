"""v2 shot 14 map: Sakaddi toll plaza (Bhojpur) -> ESIC Bihta -> Patna. Labels 3x v1. Based on ks_map.py (v1)."""

import sys, math, json
sys.path.insert(0, '/home/user/projectks/scripts')
from kslib import *

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=120)
s.render.motion_blur_shutter = 0.4
s.view_settings.exposure = -0.1
coll = C.collection('MAP')
D = json.load(open('/home/user/projectks/assets/bihar.json'))
LON0, LAT0, SC = 85.0, 25.75, 3.0
CL = math.cos(math.radians(25.7))
P = lambda lon, lat, z=0.0: Vector(((lon - LON0) * SC * CL, (lat - LAT0) * SC, z))
H = 0.18
base_m = C.mat('dist_top', (0.16, 0.19, 0.24), rough=0.55, coat=0.2)
side_m = C.mat('dist_side', (0.07, 0.08, 0.1), rough=0.6)
hi_m = C.mat('dist_hi', (0.55, 0.22, 0.05), rough=0.35, coat=0.4, emit=(0.95, 0.35, 0.03), emit_strength=0.0)
pat_m = C.mat('dist_pat', (0.45, 0.3, 0.12), rough=0.35, coat=0.4)
hi_e = hi_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
hi_e.default_value = 0.0; hi_e.keyframe_insert('default_value', frame=-20)
hi_e.default_value = 1.2; hi_e.keyframe_insert('default_value', frame=-10)
hi_e.default_value = 0.5; hi_e.keyframe_insert('default_value', frame=20)


def polys(geo):
    if geo['type'] == 'Polygon':
        return [geo['coordinates'][0]]
    return [p[0] for p in geo['coordinates']]


def extrude(name, ring, h, mtop, mside, shrink=0.985, z0=0.0):
    cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring)
    bm_ = bmesh.new()
    vs = []
    for p in ring[:-1]:
        q = P(cx + (p[0] - cx) * shrink, cy + (p[1] - cy) * shrink, z0)
        vs.append(bm_.verts.new(q))
    try:
        f = bm_.faces.new(vs)
    except ValueError:
        bm_.free(); return None
    ex = bmesh.ops.extrude_face_region(bm_, geom=[f])
    top = [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm_, verts=top, vec=(0, 0, h))
    for fc in bm_.faces:
        fc.material_index = 0 if abs(fc.normal.z) > 0.5 else 1
    bmesh.ops.triangulate(bm_, faces=[fc for fc in bm_.faces if len(fc.verts) > 4])
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    o = C.new_obj(name, me, coll)
    o.data.materials.append(mtop); o.data.materials.append(mside)
    return o


dist_objs = {}
for nm, geo in D['districts'].items():
    for i, ring in enumerate(polys(geo)):
        if len(ring) < 4:
            continue
        m = hi_m if nm == 'Bhojpur' else pat_m if nm == 'Patna' else base_m
        o = extrude('d_%s_%d' % (nm, i), ring, H, m, side_m, shrink=0.992)
        if o:
            dist_objs.setdefault(nm, []).append(o)
# Bhojpur rises out of the state when it is introduced
for o in dist_objs.get('Bhojpur', []):
    k(o, 1, loc=(0, 0, 0.16))
    set_interp(o, 'BEZIER')
# ground plane: dark land beyond the state + soft fog
C.plane('ground', 80, 80, (0, 0, -0.01), C.mat('ground', (0.03, 0.035, 0.045), rough=0.9), coll)
C.color_world((0.02, 0.025, 0.04), 0.6)
C.sun(3.0, (40, 8, -30), (1.0, 0.95, 0.88))
fill = C.area('fill', (-3, -9, 12), 8, 2500, (0.65, 0.75, 1.0), target=(0, 0, 0))
fill.visible_camera = False; fill.visible_glossy = False
# district labels (small, flat)
lab = C.mat('lab', (0.9, 0.9, 0.88), rough=0.5, emit=(1, 1, 1), emit_strength=0.4)
for nm, lon, lat in (('BHOJPUR', 84.45, 25.38), ('PATNA', 85.35, 25.35)):
    C.text3d('lab_' + nm, nm, P(lon, lat, H + 0.17 + 0.02), size=0.26, m=lab, coll=coll, rot=(0, 0, 0), extrude=0.0, font=FONT_B)


SAK, BIHTA, PATNA = (84.79, 25.562), (84.870, 25.562), (85.137, 25.594)
red = C.mat('pin_red', (0.85, 0.06, 0.05), rough=0.25, coat=0.6, emit=(0.9, 0.05, 0.04), emit_strength=0.8)
wht = C.mat('pin_white', (0.95, 0.95, 0.95), rough=0.3, emit=(1, 1, 1), emit_strength=0.3)
org = C.mat('pin_org', (1.0, 0.55, 0.08), rough=0.3, coat=0.5, emit=(1.0, 0.5, 0.05), emit_strength=0.6)
labb = C.mat('labb', (1, 1, 1), rough=0.5, emit=(1, 1, 1), emit_strength=1.6)
laby = C.mat('laby', (1, 0.83, 0), rough=0.5, emit=(1, 0.83, 0), emit_strength=1.6)
pl = C.mat('plate', (0.0, 0.0, 0.0), rough=0.6)


def pin(name, lonlat, m, f_drop, z_top):
    root = empty(name, (0, 0, 0), coll)
    parts = [C.sphere(name + '_head', 0.07, (0, 0, 0.24), m, coll), C.cyl(name + '_cone', 0.055, 0.19, (0, 0, 0.12), m, coll, verts=20, r2=0.003)]
    parts[1].rotation_euler = (math.pi, 0, 0)
    parent(parts, root)
    root.scale = (2.0, 2.0, 2.0)
    base = P(*lonlat, z_top)
    g, e, z, v, dt = 9.81, 0.35, 0.9, 0.0, 1 / 240.0
    t = 0.0; keys = []
    while t < 1.6:
        v -= g * dt; z += v * dt
        if z <= 0:
            z = 0; v = -v * e
            if abs(v) < 0.15:
                v = 0
        t += dt
        keys.append((t, z))
    root.location = base + Vector((0, 0, 0.9)); root.keyframe_insert('location', frame=f_drop)
    C.vis(root, [(f_drop, 400)])
    for t_, z_ in keys[::8]:
        root.location = base + Vector((0, 0, z_)); root.keyframe_insert('location', frame=f_drop + t_ * 30)
    set_interp(root, 'LINEAR')
    rg = C.cyl(name + '_ring', 0.12, 0.004, base + Vector((0, 0, 0.005)), C.mat(name + '_ringm', (1, 1, 1), emit=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3], emit_strength=4.0), coll, verts=40)
    f_land = f_drop + int(math.sqrt(2 * 0.9 / 9.81) * 30)
    k(rg, f_land, scale=(0.1, 0.1, 1)); k(rg, f_land + 18, scale=(2.2, 2.2, 1))
    C.vis(rg, [(f_land, f_land + 18)])
    return root


def label(nm, txt, sub, lonlat, hz, z, m, f_on, dx=0.0):
    base = P(lonlat[0], lonlat[1], z)
    w = max(len(txt) * 0.235, len(sub) * 0.135) + 0.2
    root = empty('lab_' + nm, base + Vector((0, 0, hz)), coll)
    pl_ = C.box('plate_' + nm, (w, 0.02, 0.56), (0, 0.03, -0.03), C.mat('platem', (0.01, 0.012, 0.02), rough=0.6), coll, bevel=0.03)
    bar = C.box('bar_' + nm, (w, 0.025, 0.035), (0, 0.02, 0.27), C.mat('barm_' + nm, (1, 1, 1), emit=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3], emit_strength=3.0), coll)
    o = C.text3d('city_' + nm, txt, (0, 0, 0.06), size=0.33, m=m, coll=coll, extrude=0.008, font=FONT_B)
    o2 = C.text3d('sub_' + nm, sub, (0, 0, -0.17), size=0.17, m=labb, coll=coll, extrude=0.0, font=FONT_B)
    parent([pl_, bar, o, o2], root)
    for c_ in (pl_, bar, o, o2):
        c_.location.x += dx * (w / 2 - 0.08)
    stick = C.cyl('stick_' + nm, 0.008, hz - 0.31, base + Vector((0, 0, (hz - 0.31) / 2)), labb, coll, verts=8)
    k(root, f_on, scale=(0.01, 0.01, 0.01)); k(root, f_on + 8, scale=(1.08, 1.08, 1.08)); k(root, f_on + 12, scale=(1, 1, 1))
    k(stick, f_on - 4, scale=(1, 1, 0.01)); k(stick, f_on + 2, scale=(1, 1, 1))
    C.vis(root, [(f_on, 400)]); C.vis(stick, [(f_on - 4, 400)])


z_bh = H + 0.16
label('SAK', 'SAKADDI', 'TOLL PLAZA • HADSA', SAK, 2.15, z_bh, laby, 14)
label('BIH', 'BIHTA', 'ESIC HOSPITAL', BIHTA, 1.3, H, labb, 50, dx=1)
label('PAT', 'PATNA', 'REFER', PATNA, 1.3, H, labb, 88)
pin('pin_sak', SAK, red, 6, z_bh)
pin('pin_bihta', BIHTA, wht, 42, H)
pin('pin_patna', PATNA, org, 80, H)
cu = bpy.data.curves.new('route', 'CURVE'); cu.dimensions = '3D'
sp = cu.splines.new('POLY')
pts = [P(*SAK, z_bh + 0.02), P(*BIHTA, H + 0.02), P(85.0, 25.585, H + 0.02), P(*PATNA, H + 0.02)]
sp.points.add(len(pts) - 1)
for i, q in enumerate(pts):
    sp.points[i].co = (q.x, q.y, q.z, 1)
cu.bevel_depth = 0.03; cu.bevel_resolution = 3; cu.use_fill_caps = True
ro = C.new_obj('route', cu, coll)
ro.data.materials.append(C.mat('route_m', (1.0, 0.85, 0.2), rough=0.3, emit=(1.0, 0.8, 0.2), emit_strength=3.0))
cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=24)
cu.bevel_factor_end = 0.21; cu.keyframe_insert('bevel_factor_end', frame=44)
cu.keyframe_insert('bevel_factor_end', frame=56)
cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=84)
cam = C.camera('m_cam', lens=32)
S_, B_, P_ = P(*SAK), P(*BIHTA), P(*PATNA)
C.cam_path(cam, [(1, (S_.x - 0.1, S_.y - 3.0, 3.0), (S_.x + 0.1, S_.y + 0.2, 0.85)),
                 (50, (B_.x - 0.05, B_.y - 3.6, 3.3), (B_.x + 0.1, B_.y + 0.2, 0.8)),
                 (120, (P_.x - 0.55, P_.y - 4.4, 3.9), (P_.x - 0.5, P_.y + 0.2, 0.75))], kind='inout')
unwrap_rot(cam)
C.run_segments([('s14', 1, 120, cam)], C.args().get('out', '/home/user/projectks/v2/renders/frames'))
