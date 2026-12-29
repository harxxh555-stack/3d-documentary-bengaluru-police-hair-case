"""X4: ATM -> bank message across an India map | X5: bank server checks, APPROVED, green reply shoots back.
python3 atm_net.py -- shot=X4 [probe]"""
from atm_lib import *
import json, bmesh
from bpy_extras.object_utils import world_to_camera_view
A = parse_args()
SHOT = A.get('shot', 'X4')
s = setup(res=0.6, spp=int(A.get('spp', 12)), exp=-0.2, sky=False, frame_end=200)
s.render.motion_blur_shutter = 0.4; s.render.use_motion_blur = True
coll = C.collection('NET')
cam = C.camera('cam', lens=30); s.camera = cam
s.render.resolution_x, s.render.resolution_y = 1080, 1920
LBL = {}


def em(name, col, st):
    return emit_mat(name, col, st)


def track(names, n, path):
    out = {}
    for f in range(1, n + 1):
        s.frame_set(f)
        out[f] = {k: tuple(world_to_camera_view(s, cam, LBL[k]))[:2] for k in names}
    json.dump(out, open(path, 'w'))


if SHOT == 'X4':
    C.color_world((0.01, 0.02, 0.045), 1.0)
    lon0, lat0, SC = 78.0, 22.0, 0.25
    cl = math.cos(math.radians(22))
    P = lambda lon, lat, z=0.0: Vector(((lon - lon0) * SC * cl, (lat - lat0) * SC, z))
    ind = json.load(open('/home/user/project13/assets/props/india_full.json'))['India']
    top = C.mat('map_top', (0.12, 0.28, 0.6), rough=0.45, coat=0.4, emit=(0.08, 0.2, 0.5), emit_strength=0.6)
    side = C.mat('map_side', (0.05, 0.4, 0.9), emit=(0.1, 0.5, 1.0), emit_strength=1.5)
    for i, poly in enumerate(ind):
        me = bpy.data.meshes.new('ind%d' % i); bm = bmesh.new()
        vs = [bm.verts.new(P(p[0], p[1])) for p in poly[:-1]]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            bm.free(); continue
        ex = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, verts=[e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, 0.25))
        for fc in bm.faces:
            fc.material_index = 0 if abs(fc.normal.z) > 0.5 else 1
        bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 4])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        o = C.new_obj('ind%d' % i, me, coll); o.data.materials.append(top); o.data.materials.append(side)
    # glowing grid floor
    gm = C.mat('gfloor', (0.01, 0.015, 0.03), rough=0.5)
    C.plane('gf', 60, 60, (0, 0, -0.01), gm, coll)
    C.sun(2.5, (40, 0, 30), (0.8, 0.9, 1.0))
    ATMP = P(80.95, 26.85, 0.25); BANK = P(72.88, 19.08, 0.25)
    pin_atm = C.mat('pin_atm', (1.0, 0.75, 0.1), emit=(1.0, 0.7, 0.1), emit_strength=3)
    pin_bank = C.mat('pin_bank', (0.2, 1.0, 0.5), emit=(0.2, 1.0, 0.5), emit_strength=3)
    for nm, p, m in (('patm', ATMP, pin_atm), ('pbank', BANK, pin_bank)):
        C.cyl(nm + '_c', 0.06, 0.5, p + Vector((0, 0, 0.25)), m, coll, verts=16)
        C.sphere(nm + '_s', 0.13, p + Vector((0, 0, 0.55)), m, coll)
    LBL['ATM'] = ATMP + Vector((0, 0, 0.8)); LBL['YOUR BANK'] = BANK + Vector((0, 0, 0.8))
    # arc + travelling packet (envelope-ish glowing box) with trail
    mid = (ATMP + BANK) / 2 + Vector((0, 0, 1.6))
    arc = [ATMP.lerp(mid, t).lerp(mid.lerp(BANK, t), t) + Vector((0, 0, 0.55 * 0)) for t in [i / 40 for i in range(41)]]
    arc = [q + Vector((0, 0, 0.55)) for q in arc]
    cu = bpy.data.curves.new('arc', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012
    sp = cu.splines.new('POLY'); sp.points.add(len(arc) - 1)
    for i, q in enumerate(arc):
        sp.points[i].co = (q.x, q.y, q.z, 1)
    arc_o = C.new_obj('arc', cu, coll); arc_o.data.materials.append(em('arcm', (0.2, 0.7, 1.0), 4))
    cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=18); cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=80)
    pk = C.box('packet', (0.36, 0.5, 0.1), arc[0], em('pk', (1.0, 0.85, 0.3), 8), coll, bevel=0.02)
    for f in range(18, 81, 2):
        u = smooth((f - 18) / 62.0); idx = u * 40; i0 = min(39, int(idx))
        q = arc[i0].lerp(arc[i0 + 1], idx - i0)
        pk.location = q; pk.keyframe_insert('location', frame=f)
        pk.rotation_euler = (0, 0, math.atan2(BANK.y - ATMP.y, BANK.x - ATMP.x) + math.pi / 2); pk.keyframe_insert('rotation_euler', frame=f)
    C.vis(pk, [(16, 84)])
    ring = C.cyl('ring', 0.4, 0.01, BANK + Vector((0, 0, 0.02)), em('ringm', (0.2, 1, 0.5), 6), coll, verts=48)
    for f, sc in ((82, 0.2), (104, 2.2)):
        ring.scale = (sc, sc, 1); ring.keyframe_insert('scale', frame=f)
    C.vis(ring, [(82, 104)])
    LBL['PACKET'] = mid
    CEN = (ATMP + BANK) / 2
    path_cam(cam, 1, 150, lambda u: (CEN.x + 0.8 - 0.5 * u, CEN.y - 3.3 + 0.5 * u, 3.2 - 0.4 * u),
             lambda u: (CEN + Vector((0.1, 0.1, 0.35 - 0.1 * u))), step=4)
    cam.data.lens = 30
    track(['ATM', 'YOUR BANK', 'PACKET'], 150, ATM + '/renders/labels_X4.json')
    render_shot(s, cam, 'X4', 150, A)

elif SHOT == 'X5':
    C.color_world((0.005, 0.008, 0.015), 1.0)
    floor = C.mat('dcfloor', (0.06, 0.065, 0.075), rough=0.25, metal=0.2)
    C.plane('dcf', 30, 30, (0, 0, 0), floor, coll)
    rack = C.mat('rack', (0.03, 0.03, 0.035), rough=0.35, metal=0.5)
    rnd = random.Random(2)
    leds = []
    for side in (-1, 1):
        for i in range(5):
            x = -0.6 - i * 0.75
            C.box('rk%d_%d' % (side, i), (0.7, 1.0, 2.2), (x, side * 1.3, 1.1), rack, coll)
            for j in range(14):
                lm = em('led%d_%d_%d' % (side, i, j), rnd.choice([(0.1, 1, 0.3), (0.1, 0.5, 1.0), (1, 0.6, 0.1)]), rnd.uniform(2, 8))
                C.box('rl%d_%d_%d' % (side, i, j), (0.6, 0.01, 0.012), (x, side * 0.795, 0.3 + j * 0.13), lm, coll)
                leds.append(lm)
    # blink some LEDs
    for lm in leds[::3]:
        pn = lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        ph = rnd.randint(0, 8)
        for f in range(1, 121, 4):
            pn.default_value = rnd.choice([0.5, 8]) if (f + ph) % 8 < 4 else 1.0; pn.keyframe_insert('default_value', frame=f)
        for fc in lm.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'
    # wall screen at the end of the aisle
    scr_c = C.plane('scr_check', 3.2, 1.8, (-4.6, 0, 1.6), img_mat('bank_check', TX + 'bank_check.png', emit=2.5), coll, rot=(math.pi / 2, 0, math.pi / 2))
    scr_o = C.plane('scr_ok', 3.2, 1.8, (-4.59, 0, 1.6), img_mat('bank_ok', TX + 'bank_ok.png', emit=2.5), coll, rot=(math.pi / 2, 0, math.pi / 2))
    C.vis(scr_c, [(1, 52)]); C.vis(scr_o, [(53, 130)])
    C.area('ceil', (-4, 0, 3.2), 3, 400, (0.7, 0.8, 1.0), rot=(math.pi, 0, 0))
    # incoming yellow packet, outgoing green reply
    pk = C.box('pk_in', (0.25, 0.35, 0.07), (0, 0, 1.6), em('pkin', (1, 0.85, 0.3), 8), coll, bevel=0.02)
    for f, x in ((1, 1.5), (30, -4.3)):
        pk.location = (x, 0, 1.6); pk.keyframe_insert('location', frame=f)
    C.vis(pk, [(1, 30)])
    tick = C.text3d('tick', '✓', (-4.3, 0, 1.6), size=0.9, m=em('tickm', (0.2, 1, 0.45), 12), coll=coll, rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.05,
                    font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    for f, x, sc in ((60, -4.4, 0.3), (70, -4.0, 1.0), (84, -3.6, 1.0), (118, 2.0, 0.6)):
        tick.location = (x, 0, 1.6); tick.scale = (sc, sc, sc); tick.keyframe_insert('location', frame=f); tick.keyframe_insert('scale', frame=f)
    C.vis(tick, [(60, 118)])
    gl = C.point('tickl', (-4.0, 0, 1.6), 0, (0.2, 1, 0.45), radius=0.2)
    for f, e in ((60, 0), (70, 80), (118, 40)):
        gl.data.energy = e; gl.data.keyframe_insert('energy', frame=f)
    path_cam(cam, 1, 120, lambda u: (1.6 - 2.6 * smooth(u * 0.8), 0.2, 1.45 + 0.1 * u), lambda u: (-4.6, 0.0, 1.55), step=4)
    cam.data.lens = 26
    render_shot(s, cam, 'X5', 120, A)
