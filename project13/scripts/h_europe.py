"""h07 (local 1-210): old-European candle-lit hall. Long banquet table with 13 chairs, slow dolly along it (1-110).
Then a paper wall calendar beside the hearth: pages flip 10, 11, 12 ... and land on a red FRIDAY 13; a draught
blows the candles out one by one."""
import sys, math, random
sys.path.insert(0, '/home/user/project13/scripts')
from h13lib import *
from h13lib import C

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=210)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.4
s.view_settings.exposure = 0.8
coll = C.collection('SET_hall')
C.color_world((0.006, 0.008, 0.014), 1.0)
stone = C.mat('hl_stone', (0.36, 0.33, 0.29), rough=0.9, kind='noise', bump=0.6)
floor = C.mat('hl_floor', (0.24, 0.22, 0.20), rough=0.8, kind='noise', bump=0.4)
beam = C.mat('hl_beam', (0.16, 0.09, 0.05), rough=0.7, kind='weave', bump=0.2)
oak = C.mat('hl_oak', (0.22, 0.12, 0.06), rough=0.45, coat=0.2, kind='weave', bump=0.08)
cloth = C.mat('hl_cloth', (0.80, 0.76, 0.66), rough=0.85, kind='knit', bump=0.15)
pewter = C.mat('hl_pewter', (0.6, 0.6, 0.62), metal=1.0, rough=0.35)
wax = C.mat('hl_wax', (0.92, 0.88, 0.75), rough=0.5, sss=0.3)
flame_m = emit_mat('hl_flame', (1.0, 0.62, 0.25), 25)
# room 8 x 16
C.box('hl_floor', (9, 17, 0.1), (0, 0, -0.05), floor, coll)
for sx in (-1, 1):
    C.box('hl_wall%d' % sx, (0.4, 17, 6), (sx * 4.2, 0, 3), stone, coll)
C.box('hl_wall_end', (9, 0.4, 6), (0, 8.2, 3), stone, coll)
C.box('hl_wall_front', (9, 0.4, 6), (0, -8.2, 3), stone, coll)
for i in range(7):
    C.box('hl_beam%d' % i, (8.4, 0.3, 0.35), (0, -6 + i * 2, 5.0), beam, coll)
C.box('hl_ceil', (9, 17, 0.1), (0, 0, 5.4), beam, coll)
# arched moonlit windows on the left wall
for i in range(4):
    y = -5 + i * 3.2
    C.box('hl_win%d' % i, (0.05, 1.0, 2.0), (-3.98, y, 2.6), emit_mat('hl_moon', (0.45, 0.55, 0.9), 0.6), coll)
    C.cyl('hl_arch%d' % i, 0.5, 0.05, (-3.98, y, 3.6), emit_mat('hl_moon', (0.45, 0.55, 0.9), 0.6), coll, verts=24, rot=(0, math.radians(90), 0))
    C.area('hl_moonl%d' % i, (-3.6, y, 2.8), 1.0, 25, (0.5, 0.6, 1.0), target=(0, y, 0.6))
# long table with 13 chairs (6 + 6 + 1 at the head)
TL, TW, TH = 6.0, 1.2, 0.78
C.box('hl_table', (TW, TL, 0.08), (0, 0, TH), oak, coll, bevel=0.01)
C.box('hl_cloth', (TW + 0.06, TL - 0.4, 0.01), (0, 0, TH + 0.045), cloth, coll)
for sx in (-1, 1):
    for sy in (-1, 1):
        C.box('hl_tleg%d%d' % (sx, sy), (0.12, 0.12, TH), (sx * (TW / 2 - 0.12), sy * (TL / 2 - 0.15), TH / 2), oak, coll)
def chair(name, x, y, yaw):
    r = empty(name, (x, y, 0), coll); r.rotation_euler = (0, 0, math.radians(yaw))
    parts = [C.box(name + '_seat', (0.48, 0.46, 0.06), (0, 0, 0.47), oak, coll, bevel=0.01),
             C.box(name + '_back', (0.48, 0.06, 0.75), (0, 0.22, 0.88), oak, coll, bevel=0.01)]
    for lx in (-0.2, 0.2):
        for ly in (-0.19, 0.19):
            parts.append(C.box(name + '_l%.1f%.1f' % (lx, ly), (0.05, 0.05, 0.46), (lx, ly, 0.23), oak, coll))
    parent(parts, r)
n = 0
for side in (-1, 1):
    for j in range(6):
        y = -TL / 2 + 0.55 + j * (TL - 1.1) / 5
        chair('hl_ch%d' % n, side * (TW / 2 + 0.32), y, -90 * side + 180); n += 1
chair('hl_ch%d' % n, 0, TL / 2 + 0.4, 0); n += 1
# place settings + goblets
for side in (-1, 1):
    for j in range(6):
        y = -TL / 2 + 0.55 + j * (TL - 1.1) / 5
        C.cyl('hl_plate%d%d' % (side, j), 0.13, 0.015, (side * 0.38, y, TH + 0.058), pewter, coll, verts=24)
        C.cyl('hl_gob%d%d' % (side, j), 0.035, 0.14, (side * 0.38 + side * -0.12, y + 0.18, TH + 0.12), pewter, coll, verts=16, r2=0.02)
# candelabras on the table (5) with flames + flickering lights; the draught blows them out 150..186
rng = random.Random(7)
cand = []
for i in range(5):
    y = -2.4 + i * 1.2
    C.cyl('hl_cbase%d' % i, 0.07, 0.35, (0, y, TH + 0.22), pewter, coll, verts=16, r2=0.02)
    for dx in (-0.12, 0, 0.12):
        cz = TH + 0.42 + (0.06 if dx == 0 else 0)
        C.cyl('hl_candle%d%.2f' % (i, dx), 0.02, 0.16, (dx, y, cz), wax, coll, verts=12)
        fl = C.sphere('hl_flame%d%.2f' % (i, dx), 0.014, (dx, y, cz + 0.1), flame_m, coll, scale=(1, 1, 2.2), seg=10, rings=6)
        cand.append((fl, i))
    L = bpy.data.lights.new('hl_cl%d' % i, 'POINT'); L.energy = 30; L.color = (1.0, 0.6, 0.28); L.shadow_soft_size = 0.05
    lo = bpy.data.objects.new('hl_cl%d' % i, L); lo.location = (0, y, TH + 0.62); coll.objects.link(lo)
    out = 150 + i * 8
    for f in range(1, out, 3):
        L.energy = 30 * (0.8 + 0.4 * rng.random()); L.keyframe_insert('energy', frame=f)
    L.energy = 30; L.keyframe_insert('energy', frame=out)
    L.energy = 0.0; L.keyframe_insert('energy', frame=out + 4)
    for fl, ci in cand:
        if ci == i:
            k(fl, out - 2, scale=(1, 1, 2.2)); k(fl, out, scale=(1.4, 0.7, 1.4), loc=None)
            C.vis(fl, [(1, out + 2)])
# ---- hanging iron chandeliers: real pendulums (L = 2.2 m, T = 2.98 s); the draught at 150 kicks them into a swing
iron = C.mat('hl_iron', (0.05, 0.045, 0.04), metal=0.9, rough=0.55)
_Lp, _omega = 2.2, math.sqrt(9.81 / 2.2)
for _ci, _cyy in enumerate((-1.5, 1.5)):
    piv = empty('hl_chpiv%d' % _ci, (0, _cyy, 5.35), coll)
    _parts = [C.cyl('hl_chain%d' % _ci, 0.008, _Lp, (0, 0, -_Lp / 2), iron, coll, verts=8)]
    bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.02, location=(0, 0, -_Lp))
    _ring = bpy.context.active_object; _ring.name = 'hl_chring%d' % _ci
    for c in _ring.users_collection:
        c.objects.unlink(_ring)
    coll.objects.link(_ring); C.assign(_ring, iron); _parts.append(_ring)
    for _j in range(8):
        _a = _j * math.pi / 4
        _parts.append(C.cyl('hl_chc%d_%d' % (_ci, _j), 0.018, 0.12, (0.45 * math.cos(_a), 0.45 * math.sin(_a), -_Lp + 0.07), wax, coll, verts=10))
        _fl = C.sphere('hl_chf%d_%d' % (_ci, _j), 0.012, (0.45 * math.cos(_a), 0.45 * math.sin(_a), -_Lp + 0.15), flame_m, coll, scale=(1, 1, 2.2), seg=8, rings=5)
        _parts.append(_fl); C.vis(_fl, [(1, 152 + _ci * 6)])
    parent(_parts, piv)
    _Lc = bpy.data.lights.new('hl_chl%d' % _ci, 'POINT'); _Lc.energy = 45; _Lc.color = (1.0, 0.6, 0.28); _Lc.shadow_soft_size = 0.3
    _lo = bpy.data.objects.new('hl_chl%d' % _ci, _Lc); _lo.location = (0, 0, -_Lp + 0.2); coll.objects.link(_lo); _lo.parent = piv
    _Lc.keyframe_insert('energy', frame=150 + _ci * 6); _Lc.energy = 0.0; _Lc.keyframe_insert('energy', frame=154 + _ci * 6)
    for _f in range(1, 211, 2):
        _t = (_f - 1) / 30.0
        _th = math.radians(0.8) * math.sin(_omega * _t + _ci)
        if _f >= 150:
            _tg = (_f - 150) / 30.0
            _th += math.radians(4.5) * math.exp(-_tg / 6.0) * math.sin(_omega * _tg)
        piv.rotation_euler = (_th * 0.4, _th, 0); piv.keyframe_insert('rotation_euler', frame=_f)
# hearth on the end wall with fire glow (stays lit, dims)
C.box('hl_hearth', (2.0, 0.5, 1.6), (0, 7.85, 0.8), stone, coll)
C.box('hl_hearth_hole', (1.3, 0.3, 1.0), (0, 7.7, 0.5), C.mat('hl_soot', (0.02, 0.015, 0.01), rough=0.95), coll)
for i in range(5):
    C.sphere('hl_ember%d' % i, 0.09, (-0.4 + i * 0.2, 7.62, 0.12), emit_mat('hl_fire', (1.0, 0.35, 0.08), 12), coll, scale=(1, 0.6, 1.6 + 0.4 * (i % 2)))
FL = bpy.data.lights.new('hl_fire', 'POINT'); FL.energy = 160; FL.color = (1.0, 0.45, 0.15)
flo = bpy.data.objects.new('hl_fire', FL); flo.location = (0, 7.2, 0.6); coll.objects.link(flo)
for f in range(1, 211, 4):
    FL.energy = (160 if f < 150 else 80) * (0.8 + 0.4 * rng.random()); FL.keyframe_insert('energy', frame=f)
# ------------------------------------------------------------------ wall calendar (right wall, near the hearth)
CX, CY, CZ = 3.98, 5.6, 2.0                     # hanging point on the +x wall, faces -x
paper = C.mat('hl_paper', (0.93, 0.90, 0.82), rough=0.8)
ink = C.mat('hl_ink', (0.08, 0.07, 0.06), rough=0.7)
redink = C.mat('hl_red', (0.75, 0.04, 0.03), rough=0.6)
C.box('hl_cal_back', (0.02, 0.62, 0.86), (CX, CY, CZ - 0.43), C.mat('hl_card', (0.35, 0.22, 0.12), rough=0.7), coll)
C.cyl('hl_cal_nail', 0.01, 0.04, (CX - 0.02, CY, CZ + 0.02), pewter, coll, verts=8, rot=(0, math.radians(90), 0))
pages = [('10', 'TUESDAY', ink), ('11', 'WEDNESDAY', ink), ('12', 'THURSDAY', ink), ('13', 'FRIDAY', redink)]
flip0 = 118
for idx, (num, day, m) in enumerate(pages):
    x_pg = CX - 0.025 - 0.002 * (3 - idx)
    if idx == 3:                                   # FRIDAY 13 stays on the wall
        piv = empty('hl_pg%d' % idx, (x_pg, CY, CZ - 0.05), coll)
        pg = C.box('hl_pgb%d' % idx, (0.004, 0.56, 0.74), (0, 0, -0.37), paper, coll)
        t1 = C.text3d('hl_pgn%d' % idx, num, (-0.004, 0, -0.42), size=0.36, m=m, coll=coll, rot=(math.radians(90), 0, math.radians(-90)), extrude=0.001, font=FONT_B)
        t2 = C.text3d('hl_pgd%d' % idx, day, (-0.004, 0, -0.12), size=0.075, m=m, coll=coll, rot=(math.radians(90), 0, math.radians(-90)), extrude=0.001, font=FONT_B)
        t3 = C.text3d('hl_pgm%d' % idx, 'OCTOBER', (-0.004, 0, -0.66), size=0.05, m=ink, coll=coll, rot=(math.radians(90), 0, math.radians(-90)), extrude=0.001, font=FONT_B)
        parent([pg, t1, t2, t3], piv)
        continue
    # torn-off page: a real paper cloth sheet, released at f0 into the draught; flutters down to the floor
    f0 = flip0 + idx * 9
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=18, y_subdivisions=24, size=1.0)
    sh = bpy.context.active_object; sh.name = 'hl_page%d' % idx
    for c in sh.users_collection:
        c.objects.unlink(sh)
    coll.objects.link(sh)
    sh.scale = (0.56, 0.74, 1); sh.rotation_euler = (math.radians(90), 0, math.radians(-90))
    sh.location = (x_pg - 0.003, CY, CZ - 0.05 - 0.37)
    bpy.context.view_layer.objects.active = sh; sh.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); sh.select_set(False)
    pm = bpy.data.materials.new('hl_pagemat%d' % idx); pm.use_nodes = True
    _n = pm.node_tree.nodes; _p = _n['Principled BSDF']
    _ti = _n.new('ShaderNodeTexImage'); _ti.image = bpy.data.images.load('/home/user/project13/assets/tex/cal_%s.png' % num)
    pm.node_tree.links.new(_ti.outputs['Color'], _p.inputs['Base Color']); _p.inputs['Roughness'].default_value = 0.8
    _p.inputs['Subsurface Weight'].default_value = 0.05
    sh.data.materials.append(pm)
    so = sh.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.0015
    cl = sh.modifiers.new('cloth', 'CLOTH'); cl.settings.quality = 8; cl.settings.mass = 0.01
    cl.settings.air_damping = 0.12; cl.settings.bending_stiffness = 0.6; cl.settings.tension_stiffness = 40
    cl.settings.compression_stiffness = 40; cl.settings.shear_stiffness = 20
    sh.modifiers.move(sh.modifiers.find('cloth'), 0)
    cl.point_cache.frame_start = f0; cl.point_cache.frame_end = 210
    # tear: the top edge stays pinned for 2 frames while the page lifts, then rips free (pin group weight 0)
    C.vis(sh, [(1, 210)])
# draught that tears and carries the pages: wind away from the wall + turbulence
bpy.ops.object.effector_add(type='WIND', location=(CX + 0.3, CY, CZ - 0.3), rotation=(0, math.radians(-90), 0))
_wd = bpy.context.active_object; _wd.field.strength = 150.0; _wd.field.flow = 0.6
bpy.ops.object.effector_add(type='TURBULENCE', location=(CX - 0.5, CY, CZ - 0.6))
_tb = bpy.context.active_object; _tb.field.strength = 40.0; _tb.field.size = 0.35; _tb.field.flow = 0.5
for _fo in (_wd, _tb):
    for c in _fo.users_collection:
        c.objects.unlink(_fo)
    coll.objects.link(_fo)
_flo = bpy.data.objects['hl_floor']; _flo.modifiers.new('coll', 'COLLISION'); _flo.collision.cloth_friction = 20
bpy.ops.ptcache.bake_all(bake=True)
for _f in (110, 118, 125, 140, 170):
    bpy.context.scene.frame_set(_f)
    _o = bpy.data.objects['hl_page0'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    _zs = [(_o.matrix_world @ v.co) for v in _o.data.vertices]
    print('page0', _f, round(min(p.z for p in _zs), 3), round(min(p.x for p in _zs), 3))
bpy.context.scene.frame_set(1)
C.spot('hl_calspot', (2.2, 5.0, 3.6), (CX, CY, CZ - 0.4), 90, size_deg=30, blend=0.6, color=(1.0, 0.7, 0.4))
# ------------------------------------------------------------------ cameras
cA = C.camera('h07_cam', lens=28)
C.cam_path(cA, [(1, (-1.6, -5.4, 1.75), (0.0, 1.0, 1.0)),
                (105, (-0.9, 0.6, 1.6), (0.4, 4.6, 1.05), 30),
                (118, (1.5, 3.9, 1.95), (CX, CY, CZ - 0.42), 40),
                (150, (2.1, 4.6, 1.75), (CX, CY, CZ - 0.42), 50),
                (210, (1.9, 4.2, 1.75), (CX - 0.3, CY - 0.6, CZ - 0.6), 34)], kind='smooth')
a = C.args()
C.run_segments([('h07', 1, 210, cA)], a.get('out', OUT))
