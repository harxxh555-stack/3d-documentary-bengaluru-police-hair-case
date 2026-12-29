"""3dhub 'How does an ATM work?' : shared scene pieces.
World: ATM front faces +X, booth glass front at x=BX, street beyond (+X). Z up, metres."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectpm/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
from pm_base import render_shot as _render_shot, path_cam, smooth
from pmlib import *          # C, tex_mat, look_euler, k, set_interp, emit_mat, FONT_B, hdri_world, suv ...
import rb
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

ATM = '/home/user/projectatm'
OUT = ATM + '/renders/frames'
TX = ATM + '/assets/tex/'
PHH = '/home/user/assets_src/polyhaven/hdris/'
KA = 1.75 / 4.99                 # ATM glb (5 units tall) -> 1.75 m
BX = 2.4                         # booth glass front plane
HY = 0.55                        # hero ATM y; deposit machine at -HY
FPS = 30


def render_shot(s, cam, name, n, args, step=1, f0=1):
    args = dict(args); args.setdefault('out', OUT)
    _render_shot(s, cam, name, n, args, step=step, f0=f0)


def parse_args():
    a = {}
    if '--' in sys.argv:
        for t in sys.argv[sys.argv.index('--') + 1:]:
            if '=' in t:
                kk, v = t.split('=', 1); a[kk] = v
            else:
                a[t] = True
    return a


def img_mat(name, path, emit=0.0, rough=0.4, alpha=False, metal=0.0, coat=0.0, interp='Linear'):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.interpolation = interp
    ln.new(t.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    if emit:
        ln.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    if alpha:
        ln.new(t.outputs['Alpha'], p.inputs['Alpha'])
    return m


def quad(name, w, h, loc, m, coll, rot=(0, 0, 0)):
    return C.plane(name, w, h, loc, m, coll, rot=rot)


def glass_mat(name='glass', tint=(0.85, 0.92, 0.95), rough=0.02):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = C.mat(name, tint, rough=rough, transmission=1.0)
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['IOR'].default_value = 1.45
    return m


# ------------------------------------------------------------------ world
def setup(res=0.6, spp=12, exp=-0.3, sky=True, frame_end=300):
    C.reset()
    s = C.setup_render(res_scale=res, samples=spp, frame_start=1, frame_end=frame_end)
    s.render.fps = FPS
    s.view_settings.exposure = exp
    if sky:
        hdri_world_any('kloofendal_48d_partly_cloudy_puresky', 0.9, rot=60)
        C.sun(energy=3.6, rot=(50, 0, 60), color=(1.0, 0.95, 0.86), angle=1.0)
    return s


def hdri_world_any(name, strength=1.0, rot=0.0):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
    nd, ln = w.node_tree.nodes, w.node_tree.links
    bg = nd['Background']
    env = nd.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(PHH + name + '_2k.hdr', check_existing=True)
    tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(rot)
    ln.new(tc.outputs['Generated'], mp.inputs['Vector']); ln.new(mp.outputs['Vector'], env.inputs['Vector'])
    ln.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    return w


# ------------------------------------------------------------------ ATM (user glb, CC BY AspectStudios)
SCREENS = ['scr_welcome', 'scr_pin', 'scr_amount', 'scr_wait', 'scr_take', 'scr_thanks', 'scr_retract']


def atm(coll, name='atm', loc=(0, 0, 0), yaw=0.0, screens=True, deposit=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ATM + '/assets/src/atm.glb')
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name + '_root', None); coll.objects.link(root)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        if o.parent is None:
            o.parent = root
        o.name = name + '_' + o.name
    root.scale = (KA, KA, KA); root.location = loc; root.rotation_euler = (0, 0, yaw)
    # paint: deeper blue body, satin metal
    for o in new:
        if o.type != 'MESH':
            continue
        for ms in o.material_slots:
            mm = ms.material
            if mm and mm.name in ('material', 'Grey.001'):
                p = mm.node_tree.nodes.get('Principled BSDF')
                if p:
                    p.inputs['Roughness'].default_value = 0.35; p.inputs['Coat Weight'].default_value = 0.3
    d = {'root': root, 'objs': new, 'scr': {}}
    # local helpers (raw glb units, parented to root)
    def child(o, lc, rot=(0, 0, 0)):
        o.parent = root; o.location = lc; o.rotation_euler = rot
        o.scale = (1, 1, 1)
        return o
    if screens:
        tilt = math.radians(19)
        for sn in (SCREENS if not deposit else ['scr_welcome']):
            m = img_mat(sn, TX + sn + '.png', emit=2.2, rough=0.15)
            q = C.plane(name + '_' + sn, 0.86, 0.72, (0, 0, 0), m, coll)
            child(q, (0.486, -0.03, 3.83), (0, math.pi / 2 - tilt, 0))
            q.rotation_mode = 'XYZ'
            q.rotation_euler = (math.pi / 2, 0, math.pi / 2)        # face +X
            q.rotation_euler.rotate(Euler((0, -tilt, 0)))
            d['scr'][sn] = q
    # cash shutter (slides down to open)
    sh = C.box(name + '_shutter', (0.04, 0.80, 0.075), (0, 0, 0), C.mat('shutter', (0.08, 0.09, 0.1), rough=0.3, metal=0.6), coll)
    d['shutter'] = child(sh, (1.0, 0.0, 2.805))
    # lit card-slot bezel (green), raw coords on the sloped panel left of keypad
    cs = C.box(name + '_cardslot', (0.10, 0.30, 0.07), (0, 0, 0), C.mat('cardslot', (0.05, 0.4, 0.15), rough=0.2, emit=(0.1, 1.0, 0.35), emit_strength=3.0), coll)
    d['cardslot'] = child(cs, (0.75, 0.62, 3.22), (0, math.radians(19), 0))
    d['cashslot_w'] = lambda: root.matrix_world @ Vector((1.06, 0, 2.805))
    d['cardslot_w'] = lambda: root.matrix_world @ Vector((0.80, 0.62, 3.22))
    d['keypad_w'] = lambda: root.matrix_world @ Vector((0.78, -0.01, 3.24))
    d['screen_w'] = lambda: root.matrix_world @ Vector((0.50, -0.03, 3.83))
    return d


def show_screen(a, seq):
    """seq: [(screen_name, f_on, f_off)]"""
    for sn, q in a['scr'].items():
        on = [(f0, f1) for (n, f0, f1) in seq if n == sn]
        if on:
            C.vis(q, on)
        else:
            q.hide_render = True; q.hide_viewport = True


def shutter_open(a, f_open, f_close=None, dur=6):
    sh = a['shutter']; z = sh.location.z
    for f, dz in ((f_open, 0), (f_open + dur, -0.09)) + (((f_close, -0.09), (f_close + dur, 0)) if f_close else ()):
        sh.location.z = z + dz; sh.keyframe_insert('location', frame=f)


# ------------------------------------------------------------------ booth + street
def booth(coll, door_open=None, street=True, deposit=True, light=1.0):
    """door_open: list of (f_open_start, f_close_start) for the sliding glass door."""
    tiles = tex_mat('tiles', 'floor_tiles_06', scale=0.6, rough_mul=0.6, bump=0.3)
    wall = tex_mat('plaster', 'painted_plaster_wall', scale=0.5, tint=(0.95, 0.96, 1.0), bump=0.3)
    trim = C.mat('trim_blue', (0.03, 0.16, 0.45), rough=0.35, coat=0.3)
    steel = C.mat('steel', (0.75, 0.76, 0.78), rough=0.25, metal=1.0)
    ceil = C.mat('ceil', (0.85, 0.86, 0.88), rough=0.7)
    D, W2, Hc = BX + 0.5, 1.5, 2.75
    C.box('floor', (D, 2 * W2, 0.1), (BX - D / 2, 0, -0.05), tiles, coll)
    C.box('wall_back', (0.1, 2 * W2, Hc), (-0.55, 0, Hc / 2), wall, coll)
    for sy in (1, -1):
        C.box('wall_side%d' % sy, (D, 0.1, Hc), (BX - D / 2, sy * (W2 + 0.05), Hc / 2), wall, coll)
    C.box('ceiling', (D, 2 * W2, 0.08), (BX - D / 2, 0, Hc + 0.04), ceil, coll)
    # blue dado band + skirting
    for sy in (1, -1):
        C.box('band%d' % sy, (D, 0.02, 0.12), (BX - D / 2, sy * (W2 - 0.005), 1.9), trim, coll)
    C.box('band_b', (0.02, 2 * W2, 0.12), (-0.495, 0, 1.9), trim, coll)
    # ceiling LED panels
    led = C.mat('led', (1, 1, 1), emit=(1.0, 0.98, 0.94), emit_strength=1.2 * light)
    for x in (0.4, 1.6):
        C.box('led%.1f' % x, (0.6, 0.6, 0.02), (x, 0, Hc - 0.01), led, coll)
    for x in (0.4, 1.6):
        l = C.area('ceil_l%.1f' % x, (x, 0, Hc - 0.05), 0.6, 60 * light, (1.0, 0.97, 0.92), rot=(0, 0, 0))
        l.rotation_euler = (math.pi, 0, 0)
    # front: steel frame + glass panels + sliding door (centre, 1.0 m)
    g = glass_mat()
    C.box('front_top', (0.12, 2 * W2, 0.35), (BX, 0, Hc - 0.175), trim, coll)
    sign = img_mat('sign', TX + 'sign.png', emit=1.2, rough=0.3)
    C.plane('sign_q', 2 * W2 * 0.96, 0.6, (BX + 0.07, 0, Hc + 0.32), sign, coll, rot=(math.pi / 2, 0, math.pi / 2))
    C.box('sign_box', (0.12, 2 * W2, 0.66), (BX, 0, Hc + 0.32), trim, coll)
    for sy in (1, -1):
        C.box('post%d' % sy, (0.08, 0.06, Hc), (BX, sy * (W2 - 0.03), Hc / 2), steel, coll)
        C.box('post_in%d' % sy, (0.08, 0.05, Hc - 0.35), (BX, sy * 0.52, (Hc - 0.35) / 2), steel, coll)
        C.box('glass_fix%d' % sy, (0.012, W2 - 0.58, Hc - 0.35), (BX, sy * (0.52 + (W2 - 0.55) / 2), (Hc - 0.35) / 2), g, coll)
    stick = img_mat('sticker', TX + 'sticker.png', emit=0.3, alpha=True)
    for sy in (1, -1):
        C.plane('stick%d' % sy, 0.8, 0.2, (BX + 0.01, sy * 1.0, 1.35), stick, coll, rot=(math.pi / 2, 0, math.pi / 2))
    door = C.box('door', (0.012, 0.98, Hc - 0.37), (BX + 0.05, 0, (Hc - 0.37) / 2 + 0.01), g, coll)
    dfr = C.box('door_rail', (0.03, 0.98, 0.04), (BX + 0.05, 0, Hc - 0.38), steel, coll); dfr.parent = door
    dfr.location = (0, 0, (Hc - 0.37) / 2 - 0.02)
    dh = C.box('door_handle', (0.04, 0.03, 0.5), (0, 0, 0), steel, coll); dh.parent = door; dh.location = (0.03, -0.42, 0)
    if door_open:
        for f_o, f_c in door_open:
            for f, y in ((f_o, 0), (f_o + 12, 0.9)) + (((f_c, 0.9), (f_c + 14, 0)) if f_c else ()):
                door.location.y = y; door.keyframe_insert('location', frame=f)
    # interior props: dustbin, AC, CCTV, PIN poster
    C.cyl('bin', 0.16, 0.5, (BX - 0.35, -1.25, 0.25), C.mat('bin', (0.6, 0.62, 0.64), rough=0.3, metal=0.8), coll, verts=24)
    C.box('ac', (0.25, 0.9, 0.3), (0.9, W2 - 0.14, 2.35), C.mat('ac', (0.93, 0.94, 0.95), rough=0.35), coll)
    C.box('ac_vent', (0.02, 0.8, 0.04), (0.9, W2 - 0.27, 2.22), C.mat('vent', (0.2, 0.2, 0.22)), coll)
    C.sphere('cctv', 0.07, (-0.4, -1.35, 2.62), C.mat('cctv', (0.05, 0.05, 0.06), rough=0.1, coat=1), coll)
    poster(coll)
    a = atm(coll, 'atm', (-0.12, HY, 0))
    dep = atm(coll, 'dep', (-0.12, -HY, 0), screens=True, deposit=True) if deposit else None
    if street:
        streetscape(coll)
    return {'door': door, 'atm': a, 'dep': dep}


def poster(coll):
    from PIL import Image, ImageDraw, ImageFont
    p = TX + 'poster.png'
    if not os.path.exists(p):
        im = Image.new('RGB', (600, 840), (250, 250, 245)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 600, 150), fill=(200, 30, 30))
        fb = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 70)
        fm = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', 46)
        d.text((300, 75), 'ALERT!', font=fb, fill=(255, 255, 255), anchor='mm')
        for i, t in enumerate(['Never share', 'your PIN', 'with anyone', '', 'Cover the keypad', 'while typing']):
            d.text((300, 240 + i * 90), t, font=fm, fill=(30, 30, 30), anchor='mm')
        im.save(p)
    C.plane('poster', 0.42, 0.59, (0.9, 1.44, 1.5), img_mat('poster', p, rough=0.5), coll, rot=(math.pi / 2, 0, math.pi))


def streetscape(coll, seed=4):
    rnd = random.Random(seed)
    pave = tex_mat('pave', 'concrete_floor_worn_001', scale=0.4, bump=0.4)
    asph = tex_mat('asph', 'asphalt_02', scale=0.15, bump=0.4)
    brick = tex_mat('brick', 'brick_wall_001', scale=0.5, bump=0.5)
    wall = tex_mat('plaster_out', 'painted_plaster_wall', scale=0.5, tint=(1.0, 0.86, 0.66))
    C.box('footpath', (4.0, 80, 0.14), (BX + 2.0, 0, 0.07 - 0.07), pave, coll)
    C.box('kerb', (0.18, 80, 0.2), (BX + 4.0, 0, 0.0), C.mat('kerb', (0.55, 0.55, 0.52), rough=0.8), coll)
    C.box('road', (12, 80, 0.1), (BX + 10.1, 0, -0.12), asph, coll)
    lm = C.mat('lane', (0.9, 0.9, 0.85), rough=0.6)
    for y in range(-38, 40, 6):
        C.box('lane%d' % y, (0.15, 3.0, 0.01), (BX + 10.1, y, -0.065), lm, coll)
    # our side facade (booth sits inside it) + neighbour shops
    cols = [(0.88, 0.80, 0.62), (0.80, 0.84, 0.86), (0.92, 0.88, 0.80), (0.75, 0.62, 0.52), (0.86, 0.78, 0.86)]
    C.box('facade_up', (0.4, 80, 7.0), (BX + 0.05 - 0.6, 0, 3.4 + 3.5), wall, coll)
    shop_txt = ['CHAI POINT', 'MOBILE REPAIR', 'MEDICAL STORE', 'SWEETS & SNACKS', 'XEROX & PRINT', 'GENERAL STORE', 'TAILOR']
    fbx = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
    for i, y0 in enumerate([-15.5, -11.5, -7.5, -3.5 + 0.0, 3.6, 7.6, 11.6, 15.6]):
        if -3 < y0 < 3:
            continue
        w = 3.9
        C.box('shopwall%d' % i, (3.0, w, 3.4), (BX - 1.5 - 0.1, y0, 1.7), wall, coll)
        sh = C.mat('rshutter%d' % i, (0.55, 0.57, 0.6), rough=0.4, metal=0.7)
        if i % 3 == 0:
            C.box('shut%d' % i, (0.05, w - 0.3, 2.6), (BX - 0.05, y0, 1.3), sh, coll)
        else:
            C.box('shopin%d' % i, (0.05, w - 0.3, 2.6), (BX - 0.6, y0, 1.3), C.mat('shopin%d' % i, rnd.choice(cols), rough=0.7), coll)
            C.box('counter%d' % i, (0.5, w - 0.6, 0.9), (BX - 0.3, y0, 0.45), C.mat('cnt%d' % i, (0.45, 0.3, 0.18), rough=0.6), coll)
        sm = C.mat('shopsign%d' % i, rnd.choice([(0.8, 0.1, 0.1), (0.1, 0.45, 0.2), (0.95, 0.6, 0.05), (0.1, 0.3, 0.7)]), rough=0.4)
        C.box('ssign%d' % i, (0.1, w - 0.1, 0.6), (BX + 0.02, y0, 3.05), sm, coll)
        t = C.text3d('stxt%d' % i, shop_txt[i % len(shop_txt)], (BX + 0.09, y0, 3.05), size=0.32, m=emit_mat('stw%d' % i, (1, 1, 1), 1.0),
                     coll=coll, rot=(math.pi / 2, 0, math.pi / 2), extrude=0.01)
    # upper floor windows on our facade
    wm = C.mat('win', (0.12, 0.15, 0.18), rough=0.08, spec=0.8)
    for y in range(-20, 21, 3):
        for z in (4.4, 7.4):
            C.box('uwin%d_%d' % (y, z), (0.05, 1.4, 1.5), (BX - 0.33, y, z), wm, coll)
            C.box('ubal%d_%d' % (y, z), (0.5, 1.6, 0.08), (BX - 0.1, y, z - 0.8), C.mat('bal', (0.7, 0.7, 0.68)), coll)
    # opposite side buildings
    x0 = BX + 17
    y = -40
    while y < 40:
        w = rnd.uniform(6, 11); h = rnd.uniform(8, 18)
        m = C.mat('ob%d' % int(y), rnd.choice(cols), rough=0.8)
        C.box('obld%d' % int(y), (8, w, h), (x0 + 4, y + w / 2, h / 2), m, coll)
        for z in range(3, int(h) - 1, 3):
            C.box('obw%d_%d' % (int(y), z), (0.1, w * 0.8, 1.3), (x0 - 0.02, y + w / 2, z + 0.4), wm, coll)
        C.box('obshop%d' % int(y), (0.1, w * 0.85, 2.4), (x0 - 0.02, y + w / 2, 1.2), C.mat('obs%d' % int(y), rnd.choice(cols), rough=0.6), coll)
        y += w + rnd.uniform(0.3, 1.5)
    C.box('opp_path', (3, 80, 0.14), (x0 - 1.5, 0, 0), pave, coll)
    # street lamps + trees on our footpath
    pole = C.mat('pole', (0.25, 0.27, 0.28), rough=0.4, metal=0.7)
    for y in (-12, 9, 22):
        C.cyl('lp%d' % y, 0.07, 6.5, (BX + 3.6, y, 3.25), pole, coll, verts=12)
        C.box('lph%d' % y, (1.2, 0.2, 0.12), (BX + 3.0, y, 6.4), pole, coll)
    leaf = C.mat('leaf', (0.12, 0.28, 0.08), rough=0.8)
    bark = C.mat('bark', (0.22, 0.15, 0.1), rough=0.9)
    for y in (-18, -6.5, 14, 27):
        C.cyl('tr%d' % y, 0.14, 3.2, (BX + 3.3, y, 1.6), bark, coll, verts=10)
        for j in range(5):
            C.sphere('tc%d_%d' % (y, j), rnd.uniform(0.9, 1.4), (BX + 3.3 + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-0.7, 0.7), 3.6 + rnd.uniform(-0.2, 0.9)), leaf, coll)
    # parked SUV across the road for depth
    try:
        car = suv('parked', coll, color=(0.75, 0.08, 0.06))
        car['root'].location = (BX + 13.5, 6, 0); car['root'].rotation_euler = (0, 0, math.pi / 2)
    except Exception as e:
        print('suv skipped', e)


# ------------------------------------------------------------------ props
def note(name, coll, loc=(0, 0, 0)):
    """One prop note (150 x 66 mm), slight bend for paper feel."""
    m = img_mat('note', TX + 'note500.png', rough=0.6)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    nx, ny = 6, 2
    W, H = 0.150, 0.066
    vs = [[bm.verts.new((-W / 2 + W * i / nx, -H / 2 + H * j / ny, 0.0)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x + W / 2) / W, (l.vert.co.y + H / 2) / H)
    bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll); o.data.materials.append(m); o.location = loc
    sd = o.modifiers.new('bend', 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.deform_axis = 'Y'; sd.angle = math.radians(8)
    so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.0003
    return o


def card(name, coll, loc=(0, 0, 0)):
    m = img_mat('cardface', TX + 'card.png', rough=0.25, coat=0.6)
    o = C.plane(name, 0.0856, 0.054, loc, m, coll)
    so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.0008
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.003; bv.segments = 3; bv.affect = 'VERTICES'
    return o


def hero(coll, name='hero'):
    return rb.Char('byst2', coll, name=name)


def guy2(coll, name='guy2'):
    return rb.Char('guest', coll, name=name)


def hum_bob(ch, f0, f1, bpm=112, amp=1.0):
    """Head bob / shoulder groove on top of the walk while humming."""
    beat = FPS * 60.0 / bpm
    f = f0
    i = 0
    while f < f1:
        s = 1 if i % 2 == 0 else -1
        rb.pose_add(ch, int(f + beat / 2), {'Head': (9 * amp, 6 * s * amp, 7 * s * amp), 'Neck': (3 * amp, 2 * s * amp, 0),
                                            'Spine2': (0, 3 * s * amp, 4 * s * amp)}, ramp=int(beat / 2))
        f += beat; i += 1
    rb.pose_add(ch, int(f1 + 6), {'Head': (0, 0, 0), 'Neck': (0, 0, 0), 'Spine2': (0, 0, 0)}, ramp=6)


def target(name, loc, coll=None):
    e = bpy.data.objects.new(name, None); (coll or bpy.context.scene.collection).objects.link(e); e.location = loc
    return e


def hand_pos(ch, side='R'):
    return ch.arm.matrix_world @ ch.arm.pose.bones['Bip01 %s Hand' % side].head


def ik_fix(ch, tgt, want, side='R', iters=20):
    """Rocketbox forearm tail is off the limb: adjust the IK target key at each frame so the wrist lands on `want[f]`."""
    s = bpy.context.scene
    for f in sorted(want):
        w = Vector(want[f])
        for _ in range(iters):
            s.frame_set(f)
            d = w - hand_pos(ch, side)
            if d.length < 0.004:
                break
            fc = tgt.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(tgt.animation_data.action, 'layers') else tgt.animation_data.action.fcurves
            tgt.location = tgt.matrix_world.translation + d
            tgt.keyframe_insert('location', frame=f)


def _vis(obj, frames_on):
    """like C.vis but only the hide_render curve is stepped (keeps motion curves smooth)."""
    from h13lib import C as _C
    objs = [obj] + list(obj.children_recursive)
    for o in objs:
        o.hide_render = True
        o.keyframe_insert('hide_render', frame=0)
        for f0, f1 in frames_on:
            o.hide_render = False; o.keyframe_insert('hide_render', frame=f0)
            o.hide_render = True; o.keyframe_insert('hide_render', frame=f1 + 1)
        for fc in _C.fcurves(o):
            if fc.data_path == 'hide_render':
                for k in fc.keyframe_points:
                    k.interpolation = 'CONSTANT'


C.vis = _vis
