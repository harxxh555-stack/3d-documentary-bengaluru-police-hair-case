"""k09 map (30 fps, 1-200): Bihar in 3D (DataMeet census-2011 district boundaries, CC BY 2.5 IN / state CC BY 4.0).
Bhojpur rises and glows; a red pin drops on the Ara side of the Patna-Ara road (reported crash area), the route grows to
Bihta (ESIC Hospital, first treatment) and on to Patna (reported referral). Pins fall under gravity and bounce."""
import sys, math, json
sys.path.insert(0, '/home/user/projectks/scripts')
from kslib import *

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=200)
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
hi_m = C.mat('dist_hi', (0.95, 0.42, 0.06), rough=0.35, coat=0.4, emit=(0.95, 0.35, 0.03), emit_strength=0.0)
pat_m = C.mat('dist_pat', (0.85, 0.55, 0.15), rough=0.35, coat=0.4)
hi_e = hi_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
hi_e.default_value = 0.0; hi_e.keyframe_insert('default_value', frame=18)
hi_e.default_value = 1.2; hi_e.keyframe_insert('default_value', frame=30)
hi_e.default_value = 0.5; hi_e.keyframe_insert('default_value', frame=60)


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
    k(o, 16, loc=(0, 0, 0)); k(o, 30, loc=(0, 0, 0.16))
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
    C.text3d('lab_' + nm, nm, P(lon, lat, H + 0.17 + 0.02), size=0.16, m=lab, coll=coll, rot=(0, 0, 0), extrude=0.0, font=FONT_B)

# places (well-known coordinates)
ARA, BIHTA, PATNA = (84.663, 25.556), (84.870, 25.562), (85.137, 25.594)
red = C.mat('pin_red', (0.85, 0.06, 0.05), rough=0.25, coat=0.6, emit=(0.9, 0.05, 0.04), emit_strength=0.8)
wht = C.mat('pin_white', (0.95, 0.95, 0.95), rough=0.3, emit=(1, 1, 1), emit_strength=0.3)
org = C.mat('pin_org', (1.0, 0.55, 0.08), rough=0.3, coat=0.5, emit=(1.0, 0.5, 0.05), emit_strength=0.6)


def pin(name, lonlat, m, f_drop, z_top):
    root = empty(name, (0, 0, 0), coll)
    parts = [C.sphere(name + '_head', 0.07, (0, 0, 0.24), m, coll), C.cyl(name + '_cone', 0.055, 0.19, (0, 0, 0.12), m, coll, verts=20, r2=0.003)]
    parts[1].rotation_euler = (math.pi, 0, 0)
    parent(parts, root)
    root.scale = (1.7, 1.7, 1.7)
    base = P(*lonlat, z_top)
    # free fall from 0.9 m above, restitution 0.35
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
        f = f_drop + t_ * 30
        root.location = base + Vector((0, 0, z_)); root.keyframe_insert('location', frame=f)
    set_interp(root, 'LINEAR')
    # ring pulse on landing
    rg = C.cyl(name + '_ring', 0.12, 0.004, base + Vector((0, 0, 0.005)), C.mat(name + '_ringm', (1, 1, 1), emit=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3], emit_strength=4.0), coll, verts=40)
    f_land = f_drop + int(math.sqrt(2 * 0.9 / 9.81) * 30)
    k(rg, f_land, scale=(0.1, 0.1, 1)); k(rg, f_land + 18, scale=(2.2, 2.2, 1))
    C.vis(rg, [(f_land, f_land + 18)])
    return root


z_bh = H + 0.16
for nm, (lon, lat), zz in (('ARA', ARA, z_bh), ('BIHTA', BIHTA, H), ('PATNA', PATNA, H)):
    C.text3d('city_' + nm, nm, P(lon, lat - 0.075, zz + 0.01), size=0.11, m=lab, coll=coll, rot=(0, 0, 0), extrude=0.0, font=FONT_B)
pin('pin_ara', ARA, red, 44, z_bh)
pin('pin_bihta', BIHTA, wht, 112, H)
pin('pin_patna', PATNA, org, 158, H)
# route: Ara -> Bihta -> Patna, grows with bevel_factor_end
cu = bpy.data.curves.new('route', 'CURVE'); cu.dimensions = '3D'
sp = cu.splines.new('POLY')
pts = [P(*ARA, z_bh + 0.02), P(84.76, 25.565, z_bh + 0.02), P(*BIHTA, H + 0.02), P(85.0, 25.585, H + 0.02), P(*PATNA, H + 0.02)]
sp.points.add(len(pts) - 1)
for i, q in enumerate(pts):
    sp.points[i].co = (q.x, q.y, q.z, 1)
cu.bevel_depth = 0.022; cu.bevel_resolution = 3
cu.use_fill_caps = True
ro = C.new_obj('route', cu, coll)
ro.data.materials.append(C.mat('route_m', (1.0, 0.85, 0.2), rough=0.3, emit=(1.0, 0.8, 0.2), emit_strength=3.0))
cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=70)
cu.bevel_factor_end = 0.42; cu.keyframe_insert('bevel_factor_end', frame=110)
cu.keyframe_insert('bevel_factor_end', frame=124)
cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=156)

# camera: whole state -> dive onto the Ara-Patna stretch -> follow the route east
cam = C.camera('k09_cam', lens=32)
mid = P(84.9, 25.57)
A_, B_, P_ = P(*ARA), P(*BIHTA), P(*PATNA)
C.cam_path(cam, [(1, (0.3, -10.5, 9.5), (0.3, 0.8, 0)), (42, (A_.x + 0.1, A_.y - 2.7, 2.1), (A_.x + 0.3, A_.y, 0.2)),
                 (110, (B_.x - 0.1, B_.y - 2.4, 1.8), (B_.x + 0.1, B_.y, 0.2)),
                 (168, (P_.x - 0.45, P_.y - 2.5, 1.9), (P_.x - 0.25, P_.y, 0.2)),
                 (200, (P_.x - 0.42, P_.y - 2.4, 1.85), (P_.x - 0.25, P_.y, 0.2))], kind='inout')
unwrap_rot(cam)
C.run_segments([('k09', 1, 200, cam)], C.args().get('out', OUT))
