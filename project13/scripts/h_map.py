"""h08a (local 1-66): 3D map of India, a red pin drops on Mumbai, camera dives.
h08b (local 67-162): lobby of a Mumbai residential tower. A brass floor directory reads 15, 14, 12A, 12, 11 (no 13);
'12A' and '14' light up. A resident walks past in the foreground, eyes on her phone."""
import sys, math
sys.path.insert(0, '/home/user/project13/scripts')
sys.path.insert(0, '/home/user/project/scripts')
from h13lib import *
from h13lib import C
from lib import sets as S
import rb

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=162)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.4
s.view_settings.exposure = -0.2
coll, D = S.india_map()
_sea = bpy.data.materials['map_sea'].node_tree.nodes['Principled BSDF']      # no sun glare on the sea
_sea.inputs['Roughness'].default_value = 0.85; _sea.inputs['Coat Weight'].default_value = 0.0
# full India outline (official Survey-of-India boundary, DataMeet india-composite, CC-0), raised 3D, orange
import json, bmesh
for o in [o for o in coll.objects if o.name.startswith('India')]:
    bpy.data.objects.remove(o, do_unlink=True)
_ind = json.load(open('/home/user/project13/assets/props/india_full.json'))['India']
_om = C.mat('map_india_orange', (0.95, 0.42, 0.06), rough=0.38, coat=0.35)
_side = C.mat('map_india_side', (0.62, 0.22, 0.03), rough=0.5)
for _i, _poly in enumerate(_ind):
    _me = bpy.data.meshes.new('IndiaFull%d' % _i); _bm = bmesh.new()
    _vs = [_bm.verts.new(((p[0] - 78.0) * 0.25 * math.cos(math.radians(22)), (p[1] - 22.0) * 0.25, 0)) for p in _poly[:-1]]
    _f = _bm.faces.new(_vs)
    _ex = bmesh.ops.extrude_face_region(_bm, geom=[_f])
    _top = [e for e in _ex['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(_bm, verts=_top, vec=(0, 0, 0.55))
    for _fc in _bm.faces:
        _fc.material_index = 0 if abs(_fc.normal.z) > 0.5 else 1
    bmesh.ops.triangulate(_bm, faces=[fc for fc in _bm.faces if len(fc.verts) > 4])
    bmesh.ops.recalc_face_normals(_bm, faces=_bm.faces)
    _bm.to_mesh(_me); _bm.free()
    _o = C.new_obj('IndiaFull%d' % _i, _me, coll)
    _o.data.materials.append(_om); _o.data.materials.append(_side)
    _bv = _o.modifiers.new('bev', 'BEVEL'); _bv.width = 0.03; _bv.segments = 2; _bv.limit_method = 'ANGLE'
lon0, lat0, SC = 78.0, 22.0, 0.25
MB = Vector(((72.88 - lon0) * SC * math.cos(math.radians(22)), (19.08 - lat0) * SC, 0.55))
C.color_world((0.05, 0.07, 0.11), 0.6)
sunl = C.sun(3.5, (38, 10, -35), (1.0, 0.96, 0.9))
_mf = C.area('map_fill', (MB.x - 4, MB.y - 6, 8), 6, 1500, (0.7, 0.8, 1.0), target=(MB.x, MB.y, 0))
_mf.visible_camera = False; _mf.visible_glossy = False   # no glare blob in frame
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'AREA':
        o.visible_camera = False; o.visible_glossy = False
red = C.mat('pin_red', (0.85, 0.06, 0.05), rough=0.25, coat=0.6, emit=(0.9, 0.05, 0.04), emit_strength=0.6)
white = C.mat('pin_white', (0.95, 0.95, 0.95), rough=0.3)
pin = bpy.data.objects.new('pin', None); coll.objects.link(pin)
parts = [C.sphere('pin_head', 0.16, (0, 0, 0.55), red, coll), C.cyl('pin_cone', 0.13, 0.42, (0, 0, 0.27), red, coll, verts=24, r2=0.005),
         C.sphere('pin_dot', 0.06, (0, -0.13, 0.58), white, coll)]
parts[1].rotation_euler = (math.pi, 0, 0)
for o in parts:
    o.parent = pin
# pin drop with real gravity: free fall from 1.2 m, restitution 0.35 bounces, damped tilt wobble on impact
_g, _e, _z, _v, _fr, _dt = 9.81, 0.35, MB.z + 1.2, 0.0, 16.0, 1 / 240.0
_land = None; _bounces = 0
while _fr < 50:
    _v -= _g * _dt; _z += _v * _dt
    if _z <= MB.z:
        _z = MB.z; _bounces += 1; _land = _land or _fr
        _v = -_v * _e if abs(_v) > 0.3 else 0.0
    _fr += _dt * 30
    if abs(_fr - round(_fr)) < 0.5 * _dt * 30:
        _f = int(round(_fr)); pin.location = (MB.x, MB.y, _z); pin.keyframe_insert('location', frame=_f)
        _tl = 0.0 if _land is None else 14.0 * math.exp(-(_f - _land) / 5.0) * math.sin((_f - _land) * 1.6)
        pin.rotation_euler = (math.radians(_tl), math.radians(_tl * 0.4), 0); pin.keyframe_insert('rotation_euler', frame=_f)
pin.location = (MB.x, MB.y, MB.z + 1.2); pin.keyframe_insert('location', frame=1)
set_interp(pin, 'LINEAR')
print('pin lands at', _land)
C.vis(pin, [(16, 66)])
ring = C.cyl('pulse', 0.5, 0.01, (MB.x, MB.y, MB.z + 0.01), C.mat('pulse', (1, 0.15, 0.1), emit=(1, 0.15, 0.1), emit_strength=4, alpha=0.8), coll, verts=48)
k(ring, 31, scale=(0.2, 0.2, 1)); k(ring, 49, scale=(2.4, 2.4, 1)); C.vis(ring, [(31, 49)])
lab = C.text3d('mb_label', 'MUMBAI', (MB.x + 0.25, MB.y + 0.15, MB.z + 0.05), size=0.32, m=emit_mat('mb_lab', (1, 1, 1), 3), coll=coll,
               rot=(math.radians(60), 0, 0), extrude=0.01, font=FONT_B, align='LEFT')
C.vis(lab, [(33, 66)])
# ------------------------------------------------------------------ Mumbai lobby (offset far away so the map is never seen)
OX, OY = 200.0, 0.0
lb = C.collection('SET_lobby')
granite = C.mat('mb_granite', (0.10, 0.09, 0.09), rough=0.15, coat=0.7, kind='noise', bump=0.05)
marble = C.mat('mb_marble', (0.85, 0.82, 0.76), rough=0.2, coat=0.5, kind='weave', bump=0.02)
brass = C.mat('brass', (0.86, 0.66, 0.30), metal=1.0, rough=0.22)
C.box('mb_floor', (10, 10, 0.05), (OX, OY, -0.025), marble, lb)
C.box('mb_wall', (10, 0.2, 4), (OX, OY + 1.5, 2), granite, lb)
C.box('mb_ceil', (10, 10, 0.05), (OX, OY, 3.4), C.mat('mb_ceil', (0.9, 0.88, 0.84), rough=0.8), lb)
# lift door beside the board
C.box('mb_lift', (1.1, 0.05, 2.2), (OX + 1.6, OY + 1.38, 1.1), C.mat('mb_steel', (0.7, 0.7, 0.72), metal=1.0, rough=0.25), lb)
C.box('mb_liftframe', (1.3, 0.06, 2.35), (OX + 1.6, OY + 1.4, 1.175), brass, lb)
# directory board
C.box('mb_board', (1.2, 0.04, 1.5), (OX - 0.3, OY + 1.38, 1.55), C.mat('mb_board', (0.05, 0.05, 0.06), rough=0.3, coat=0.6), lb, bevel=0.01)
C.box('mb_board_fr', (1.28, 0.03, 1.58), (OX - 0.3, OY + 1.395, 1.55), brass, lb)
C.text3d('mb_bt', 'SEA BREEZE TOWER', (OX - 0.3, OY + 1.355, 2.18), size=0.075, m=brass, coll=lb, extrude=0.002, font=FONT_B)
rows = [('15', 'SKY LOUNGE'), ('14', 'RESIDENCES'), ('12A', 'RESIDENCES'), ('12', 'RESIDENCES'), ('11', 'GYM & POOL')]
glow = {}
for r, (num, what) in enumerate(rows):
    z = 1.95 - r * 0.25
    m_off = C.mat('mb_num%d' % r, (0.86, 0.66, 0.30), metal=0.6, rough=0.3, emit=(1.0, 0.75, 0.3), emit_strength=0.0)
    C.text3d('mb_n%d' % r, num, (OX - 0.75, OY + 1.355, z), size=0.13, m=m_off, coll=lb, extrude=0.003, font=FONT_B, align='LEFT')
    C.text3d('mb_w%d' % r, what, (OX - 0.35, OY + 1.355, z + 0.02), size=0.06, m=C.mat('mb_txt', (0.8, 0.8, 0.78), rough=0.5), coll=lb, extrude=0.001, font=FONT_B, align='LEFT')
    glow[num] = m_off
for num, f0 in (('12A', 100), ('14', 116)):
    bs = glow[num].node_tree.nodes['Principled BSDF']
    inp = bs.inputs['Emission Strength']
    inp.default_value = 0.0; inp.keyframe_insert('default_value', frame=f0)
    inp.default_value = 6.0; inp.keyframe_insert('default_value', frame=f0 + 5)
    inp.default_value = 3.0; inp.keyframe_insert('default_value', frame=f0 + 12)
C.area('mb_top', (OX, OY - 0.5, 3.3), 2.5, 300, (1.0, 0.88, 0.72), target=(OX, OY + 1.2, 1.2))
C.area('mb_key', (OX - 2.5, OY - 2.0, 2.4), 1.5, 200, (1.0, 0.92, 0.82), target=(OX - 0.3, OY + 1.3, 1.5))
for x in (-2.2, 2.9):
    C.box('mb_sconce%d' % x, (0.12, 0.08, 0.4), (OX + x, OY + 1.36, 2.2), emit_mat('mb_sc', (1.0, 0.78, 0.5), 6), lb)
C.cyl('mb_pot', 0.25, 0.5, (OX - 1.6, OY + 1.0, 0.25), C.mat('mb_pot', (0.75, 0.72, 0.65), rough=0.4), lb, verts=24)
for i in range(7):
    C.sphere('mb_leaf%d' % i, 0.22, (OX - 1.6 + 0.12 * math.cos(i), OY + 1.0 + 0.12 * math.sin(i), 0.75 + 0.12 * (i % 3)),
             C.mat('mb_leaf', (0.08, 0.25, 0.08), rough=0.6), lb, scale=(0.6, 0.6, 1.4))
# a resident crosses the foreground on her phone (never looks at the lens)
cast = C.collection('CAST')
rs = rb.Char('cust', cast, name='resident')
rs.place(67, (OX + 2.6, OY - 0.6), 270)
rs.walk([(OX + 1.0, OY - 0.65), (OX - 2.8, OY - 0.7)], 70, clip='f_walk_neutral_01', ease=6)
rs.face(67, 'neutral'); rs.blinks(67, 162, seed=21)
rb.finalize(rs)
# ------------------------------------------------------------------ cameras
cA = C.camera('h08a_cam', lens=30)
C.cam_path(cA, [(1, (1.05, -3.3, 7.6), (1.05, 0.2, 0.0)), (14, (0.95, -3.2, 7.2), (0.95, 0.15, 0.0)), (34, (MB.x + 0.3, MB.y - 3.2, 8.0), (MB.x, MB.y, 0.3)),
                (66, (MB.x + 0.5, MB.y - 1.8, 3.4), (MB.x, MB.y, 0.5))], kind='smooth')
foc = empty('mb_focus', (OX - 0.3, OY + 1.35, 1.6))
cB = C.camera('h08b_cam', lens=35, dof_obj=foc, fstop=2.8)
C.cam_path(cB, [(67, (OX - 0.1, OY - 2.6, 1.55), (OX - 0.3, OY + 1.3, 1.6)), (162, (OX - 0.35, OY - 1.5, 1.6), (OX - 0.4, OY + 1.3, 1.62), 40)], kind='smooth')
a = C.args()
C.run_segments([('h08a', 1, 66, cA), ('h08b', 67, 162, cB)], a.get('out', OUT))
