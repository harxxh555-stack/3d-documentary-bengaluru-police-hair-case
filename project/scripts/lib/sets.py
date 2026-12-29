"""3dhub environment library (procedural PBR sets)."""
import bpy, math, random, json, os
from mathutils import Vector
from . import common as C

T = os.path.join(C.PROJECT, 'assets', 'textures')
tex = lambda n: os.path.join(T, n)
R = random.Random(7)

# ------------------------------------------------------------------ shared materials

def M():
    g = {}
    g['plaster'] = C.mat('plaster', (0.83, 0.79, 0.70), rough=0.85, bump=0.25, bump_scale=40, noise_var=0.25)
    g['plaster2'] = C.mat('plaster2', (0.78, 0.66, 0.52), rough=0.85, bump=0.25, bump_scale=40, noise_var=0.3)
    g['plaster3'] = C.mat('plaster3', (0.60, 0.70, 0.72), rough=0.85, bump=0.25, bump_scale=40, noise_var=0.3)
    g['plaster4'] = C.mat('plaster4', (0.92, 0.88, 0.80), rough=0.85, bump=0.2, bump_scale=40, noise_var=0.25)
    g['grime'] = C.mat('grime', (0.55, 0.52, 0.47), rough=0.9, bump=0.3, bump_scale=30, noise_var=0.45)
    g['asphalt'] = C.mat('asphalt', (0.17, 0.17, 0.18), rough=0.88, bump=0.35, bump_scale=300, noise_var=0.5)
    g['curb'] = C.mat('curb', (0.62, 0.60, 0.56), rough=0.8, bump=0.3, bump_scale=60, noise_var=0.3)
    g['paver'] = paver_mat()
    g['white_paint'] = C.mat('white_paint', (0.88, 0.88, 0.86), rough=0.7, noise_var=0.3)
    g['yellow_paint'] = C.mat('yellow_paint', (0.92, 0.75, 0.15), rough=0.6, noise_var=0.2)
    g['metal'] = C.mat('metal', (0.55, 0.56, 0.58), rough=0.35, metal=1.0, bump=0.05, bump_scale=200, kind='brushed')
    g['darkmetal'] = C.mat('darkmetal', (0.12, 0.12, 0.13), rough=0.4, metal=0.8)
    g['glass'] = C.mat('glass', (0.75, 0.85, 0.9), rough=0.03, transmission=1.0, spec=0.6)
    g['glass_dark'] = C.mat('glass_dark', (0.06, 0.08, 0.10), rough=0.05, spec=0.8, coat=1.0)
    g['red'] = C.mat('brand_red', (0.80, 0.08, 0.14), rough=0.4, coat=0.2)
    g['wood'] = wood_mat('wood', (0.36, 0.20, 0.10))
    g['wood_dark'] = wood_mat('wood_dark', (0.22, 0.12, 0.06))
    g['black_plastic'] = C.mat('black_plastic', (0.04, 0.04, 0.045), rough=0.35)
    g['grey_plastic'] = C.mat('grey_plastic', (0.55, 0.56, 0.58), rough=0.4)
    g['rubber'] = C.mat('rubber', (0.03, 0.03, 0.03), rough=0.8)
    g['leaf'] = C.mat('leaf', (0.20, 0.36, 0.12), rough=0.7, sss=0.15, noise_var=0.45, bump=0.6, bump_scale=30)
    g['bark'] = C.mat('bark', (0.30, 0.24, 0.18), rough=0.9, bump=0.8, bump_scale=25, noise_var=0.4)
    g['shutter'] = C.mat('shutter', (0.52, 0.54, 0.55), rough=0.5, metal=0.7, bump=0.5, bump_scale=60, kind='knit')
    g['cable'] = C.mat('cable', (0.02, 0.02, 0.02), rough=0.6)
    g['tile_floor'] = tile_mat('tile_floor', (0.86, 0.80, 0.70), 1.6, rough=0.12)
    g['ceiling'] = C.mat('ceiling', (0.92, 0.92, 0.90), rough=0.9, bump=0.1, bump_scale=200)
    g['panel_light'] = C.mat('panel_light', (1, 1, 1), emit=(1.0, 0.97, 0.92), emit_strength=6)
    g['fabric_grey'] = C.mat('fabric_grey', (0.46, 0.45, 0.43), rough=0.95, sheen=0.5, bump=0.4, bump_scale=400, kind='weave', noise_var=0.2)
    g['fabric_blue'] = C.mat('fabric_blue', (0.20, 0.30, 0.45), rough=0.95, sheen=0.4, bump=0.4, bump_scale=400, kind='weave')
    g['marble'] = marble_mat()
    g['paper'] = C.mat('paper', (0.95, 0.94, 0.90), rough=0.8)
    g['file_red'] = C.mat('file_red', (0.65, 0.18, 0.15), rough=0.7)
    g['file_brown'] = C.mat('file_brown', (0.70, 0.55, 0.35), rough=0.8)
    g['steel_green'] = C.mat('steel_green', (0.42, 0.50, 0.44), rough=0.45, metal=0.6, noise_var=0.2)
    return g


def paver_mat():
    m = bpy.data.materials.new('paver')
    m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord')
    b = nd.new('ShaderNodeTexBrick')
    b.inputs['Color1'].default_value = (*C.srgb((0.55, 0.52, 0.48)), 1)
    b.inputs['Color2'].default_value = (*C.srgb((0.45, 0.43, 0.40)), 1)
    b.inputs['Mortar'].default_value = (*C.srgb((0.25, 0.24, 0.22)), 1)
    b.inputs['Scale'].default_value = 3.5
    b.inputs['Mortar Size'].default_value = 0.012
    b.inputs['Brick Width'].default_value = 0.6
    b.inputs['Row Height'].default_value = 0.3
    ln.new(tc.outputs['Object'], b.inputs['Vector'])
    nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 8
    ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.35
    ln.new(b.outputs['Color'], mx.inputs[6]); ln.new(nz.outputs['Color'], mx.inputs[7])
    ln.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.85
    bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5
    ln.new(b.outputs['Fac'], bp.inputs['Height']); ln.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m


def tile_mat(name, col, scale, rough=0.15):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord')
    b = nd.new('ShaderNodeTexBrick')
    c = C.srgb(col)
    b.inputs['Color1'].default_value = (*c, 1)
    b.inputs['Color2'].default_value = (*[v * 0.93 for v in c], 1)
    b.inputs['Mortar'].default_value = (*[v * 0.6 for v in c], 1)
    b.inputs['Scale'].default_value = scale
    b.inputs['Mortar Size'].default_value = 0.004
    b.inputs['Brick Width'].default_value = 1.0
    b.inputs['Row Height'].default_value = 1.0
    b.offset = 0.0
    ln.new(tc.outputs['Object'], b.inputs['Vector'])
    nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 20; nz.inputs['Detail'].default_value = 4
    ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs['Factor'].default_value = 0.15
    ln.new(b.outputs['Color'], mx.inputs[6]); ln.new(nz.outputs['Color'], mx.inputs[7])
    ln.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = 0.3
    bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.2; bp.invert = True
    ln.new(b.outputs['Fac'], bp.inputs['Height']); ln.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m


def wood_mat(name, col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord')
    mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 14)
    ln.new(tc.outputs['Object'], mp.inputs['Vector'])
    w = nd.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 3; w.inputs['Distortion'].default_value = 6
    w.inputs['Detail'].default_value = 4
    ln.new(mp.outputs['Vector'], w.inputs['Vector'])
    rp = nd.new('ShaderNodeValToRGB')
    c = C.srgb(col)
    rp.color_ramp.elements[0].color = (*[v * 0.6 for v in c], 1)
    rp.color_ramp.elements[1].color = (*[min(1, v * 1.3) for v in c], 1)
    ln.new(w.outputs['Fac'], rp.inputs['Fac'])
    ln.new(rp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.35
    p.inputs['Coat Weight'].default_value = 0.4
    p.inputs['Coat Roughness'].default_value = 0.15
    return m


def marble_mat():
    m = bpy.data.materials.new('marble')
    m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord')
    w = nd.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 2.5; w.inputs['Distortion'].default_value = 14
    w.inputs['Detail'].default_value = 8
    ln.new(tc.outputs['Object'], w.inputs['Vector'])
    rp = nd.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].color = (0.45, 0.43, 0.42, 1)
    rp.color_ramp.elements[0].position = 0.0
    rp.color_ramp.elements[1].color = (0.85, 0.84, 0.82, 1)
    rp.color_ramp.elements[1].position = 0.25
    ln.new(w.outputs['Fac'], rp.inputs['Fac'])
    ln.new(rp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.12
    p.inputs['Coat Weight'].default_value = 0.6
    return m


def img(name, file, rough=0.4, emit=0.0):
    return C.image_mat(name, tex(file), rough=rough, emit=emit)

# ------------------------------------------------------------------ props

def tree(loc, h=6.0, coll=None, g=None, seed=0):
    r = random.Random(seed)
    out = []
    tr = C.cyl('trunk', 0.18, h * 0.55, (loc[0], loc[1], h * 0.275), g['bark'], coll, verts=12, r2=0.12)
    out.append(tr)
    for i in range(7):
        a = r.random() * 6.28; d = r.uniform(0.3, 1.6)
        s = r.uniform(1.1, 1.9)
        o = C.sphere('foliage', s, (loc[0] + math.cos(a) * d, loc[1] + math.sin(a) * d, h * 0.62 + r.uniform(-0.2, 1.4)), g['leaf'], coll,
                     scale=(1, 1, 0.7), seg=16, rings=10)
        md = o.modifiers.new('disp', 'DISPLACE')
        t = bpy.data.textures.get('leafnoise') or bpy.data.textures.new('leafnoise', 'VORONOI')
        t.noise_scale = 0.35
        md.texture = t; md.strength = 0.45
        sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
        md2 = o.modifiers.new('disp2', 'DISPLACE')
        t2 = bpy.data.textures.get('leafnoise2') or bpy.data.textures.new('leafnoise2', 'CLOUDS')
        t2.noise_scale = 0.12
        md2.texture = t2; md2.strength = 0.18
        out.append(o)
    return out


def wheel(loc, r, w, g, coll, rot=(0, math.pi / 2, 0)):
    t = C.cyl('tyre', r, w, loc, g['rubber'], coll, verts=24, rot=rot)
    hb = C.cyl('hub', r * 0.55, w * 1.04, loc, g['metal'], coll, verts=16, rot=rot)
    return [t, hb]


def car(loc, heading, color, g, coll, kind='hatch'):
    objs = []
    body_m = C.mat('carpaint_%s' % str(color), color, rough=0.2, coat=1.0, metal=0.3)
    L, W = (3.9, 1.7) if kind == 'hatch' else (4.4, 1.8)
    objs.append(C.box('car_body', (W, L, 0.65), (0, 0, 0.62), body_m, coll, bevel=0.12))
    cab = C.box('car_cab', (W * 0.9, L * 0.55, 0.55), (0, 0.2, 1.18), g['glass_dark'], coll, bevel=0.12)
    objs.append(cab)
    objs.append(C.box('car_roof', (W * 0.88, L * 0.45, 0.06), (0, 0.25, 1.45), body_m, coll, bevel=0.03))
    for x in (-W / 2, W / 2):
        for y in (-L * 0.32, L * 0.32):
            objs += wheel((x * 0.92, y, 0.32), 0.32, 0.22, g, coll)
    hl = C.mat('headlight', (1, 1, 0.95), emit=(1, 0.95, 0.85), emit_strength=2)
    tl = C.mat('taillight', (0.8, 0.05, 0.05), emit=(1, 0.05, 0.05), emit_strength=1.5)
    for x in (-W * 0.35, W * 0.35):
        objs.append(C.box('hl', (0.3, 0.04, 0.12), (x, -L / 2, 0.75), hl, coll, bevel=0.02))
        objs.append(C.box('tl', (0.3, 0.04, 0.12), (x, L / 2, 0.8), tl, coll, bevel=0.02))
    return group(objs, loc, heading, coll, 'car')


def police_suv(loc, heading, g, coll):
    objs = []
    white = C.mat('suv_white', (0.93, 0.93, 0.92), rough=0.25, coat=1.0)
    L, W = 4.0, 1.75
    objs.append(C.box('suv_body', (W, L, 0.9), (0, 0, 0.85), white, coll, bevel=0.06))
    objs.append(C.box('suv_cab', (W * 0.96, L * 0.62, 0.72), (0, 0.45, 1.66), white, coll, bevel=0.06))
    objs.append(C.box('suv_ws', (W * 0.86, 0.05, 0.55), (0, -L * 0.62 / 2 + 0.43, 1.68), g['glass_dark'], coll, rot=(math.radians(-12), 0, 0)))
    for x in (-W / 2 - 0.005, W / 2 + 0.005):
        objs.append(C.box('suv_win', (0.02, L * 0.55, 0.45), (x, 0.45, 1.72), g['glass_dark'], coll))
    objs.append(C.box('suv_bump', (W * 1.02, 0.25, 0.28), (0, -L / 2, 0.45), g['black_plastic'], coll, bevel=0.04))
    objs.append(C.box('suv_grill', (W * 0.7, 0.04, 0.3), (0, -L / 2 - 0.01, 0.95), g['black_plastic'], coll, bevel=0.02))
    blue = C.mat('lb_blue', (0.1, 0.2, 1.0), emit=(0.1, 0.25, 1.0), emit_strength=8)
    redl = C.mat('lb_red', (1.0, 0.1, 0.1), emit=(1.0, 0.08, 0.05), emit_strength=8)
    objs.append(C.box('lightbar_base', (1.2, 0.28, 0.06), (0, 0.1, 2.05), g['black_plastic'], coll, bevel=0.02))
    objs.append(C.box('lb_r', (0.5, 0.24, 0.1), (-0.3, 0.1, 2.12), redl, coll, bevel=0.03))
    objs.append(C.box('lb_b', (0.5, 0.24, 0.1), (0.3, 0.1, 2.12), blue, coll, bevel=0.03))
    hl = C.mat('headlight', (1, 1, 0.95), emit=(1, 0.95, 0.85), emit_strength=2)
    for x in (-0.62, 0.62):
        objs.append(C.box('hl', (0.32, 0.04, 0.18), (x, -L / 2 - 0.02, 1.0), hl, coll, bevel=0.03))
    txt = C.mat('police_text', (0.08, 0.12, 0.55), rough=0.4)
    stripe = C.mat('police_stripe', (0.10, 0.18, 0.60), rough=0.4)
    for k in (1, -1):
        objs.append(C.box('stripe', (0.01, L * 0.95, 0.12), (k * (W / 2 + 0.008), 0, 0.98), stripe, coll))
        t = C.text3d('POLICE', 'POLICE', (k * (W / 2 + 0.012), 0.2, 0.68), 0.34, txt, coll,
                     rot=(math.pi / 2, 0, -k * math.pi / 2), extrude=0.003)
        objs.append(t)
    for x in (-W / 2, W / 2):
        for y in (-L * 0.32, L * 0.30):
            objs += wheel((x * 0.95, y, 0.38), 0.38, 0.26, g, coll)
    objs.append(C.box('spare', (W * 0.5, 0.12, 0.5), (0, L / 2 + 0.06, 1.1), g['black_plastic'], coll, bevel=0.1))
    return group(objs, loc, heading, coll, 'police_suv')


def scooter(loc, heading, color, g, coll):
    objs = []
    pm = C.mat('scoot_%s' % str(color), color, rough=0.25, coat=0.8)
    objs.append(C.box('sc_body', (0.38, 1.0, 0.35), (0, 0.15, 0.5), pm, coll, bevel=0.12))
    objs.append(C.box('sc_seat', (0.30, 0.62, 0.1), (0, 0.25, 0.75), g['black_plastic'], coll, bevel=0.04))
    objs.append(C.box('sc_front', (0.32, 0.18, 0.75), (0, -0.48, 0.65), pm, coll, bevel=0.08, rot=(math.radians(-15), 0, 0)))
    objs.append(C.cyl('sc_bar', 0.015, 0.62, (0, -0.55, 1.05), g['metal'], coll, rot=(0, math.pi / 2, 0)))
    objs += wheel((0, -0.62, 0.22), 0.22, 0.10, g, coll, rot=(0, math.pi / 2, 0))
    objs += wheel((0, 0.55, 0.22), 0.22, 0.10, g, coll, rot=(0, math.pi / 2, 0))
    return group(objs, loc, heading, coll, 'scooter')


def auto_rickshaw(loc, heading, g, coll):
    objs = []
    yel = C.mat('auto_yellow', (0.95, 0.78, 0.10), rough=0.35, coat=0.6)
    grn = C.mat('auto_green', (0.10, 0.42, 0.18), rough=0.35, coat=0.6)
    blk = C.mat('auto_canvas', (0.05, 0.05, 0.05), rough=0.85, bump=0.3, bump_scale=200, kind='weave')
    objs.append(C.box('au_body', (1.3, 2.4, 0.55), (0, 0.2, 0.55), grn, coll, bevel=0.1))
    objs.append(C.box('au_front', (0.9, 0.5, 1.0), (0, -0.95, 0.95), yel, coll, bevel=0.15))
    objs.append(C.box('au_roof', (1.35, 2.3, 0.12), (0, 0.15, 1.78), blk, coll, bevel=0.08))
    for x in (-0.6, 0.6):
        objs.append(C.cyl('au_post', 0.02, 1.0, (x, -0.65, 1.3), g['metal'], coll))
        objs.append(C.cyl('au_post', 0.02, 1.0, (x, 1.2, 1.3), g['metal'], coll))
    objs.append(C.box('au_ws', (0.85, 0.04, 0.55), (0, -0.85, 1.45), g['glass'], coll))
    objs.append(C.box('au_seat', (1.2, 0.5, 0.35), (0, 0.9, 0.95), g['black_plastic'], coll, bevel=0.05))
    objs += wheel((0, -1.15, 0.22), 0.22, 0.12, g, coll)
    objs += wheel((-0.6, 0.85, 0.22), 0.22, 0.12, g, coll)
    objs += wheel((0.6, 0.85, 0.22), 0.22, 0.12, g, coll)
    return group(objs, loc, heading, coll, 'auto')


def group(objs, loc, heading, coll, name):
    e = bpy.data.objects.new(name, None)
    (coll or bpy.context.scene.collection).objects.link(e)
    for o in objs:
        o.parent = e
    e.location = loc
    e.rotation_euler = (0, 0, math.radians(heading))
    return e


def streetlight(x, y, coll, g, face=1):
    objs = [C.cyl('sl_pole', 0.07, 8.0, (x, y, 4.0), g['metal'], coll, verts=12, r2=0.05),
            C.cyl('sl_arm', 0.04, 1.6, (x, y - face * 0.75, 7.8), g['metal'], coll, rot=(math.pi / 2, 0, 0)),
            C.box('sl_head', (0.3, 0.6, 0.12), (x, y - face * 1.5, 7.75), g['darkmetal'], coll, bevel=0.03)]
    lamp = C.mat('sl_lamp', (1, 0.9, 0.7), emit=(1, 0.85, 0.6), emit_strength=3)
    objs.append(C.box('sl_lamp', (0.24, 0.5, 0.02), (x, y - face * 1.5, 7.68), lamp, coll))
    return objs


def cable(p0, p1, sag, coll, g, thick=0.012):
    cu = bpy.data.curves.new('cable', 'CURVE')
    cu.dimensions = '3D'; cu.bevel_depth = thick; cu.bevel_resolution = 2
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(2)
    p0, p1 = Vector(p0), Vector(p1)
    mid = (p0 + p1) / 2 - Vector((0, 0, sag))
    for bp, co in zip(sp.bezier_points, (p0, mid, p1)):
        bp.co = co; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = C.new_obj('cable', cu, coll)
    o.data.materials.append(g['cable'])
    return o


def ac_unit(loc, rot, coll, g):
    return [C.box('ac', (0.8, 0.3, 0.55), loc, g['grey_plastic'], coll, bevel=0.02, rot=rot)]


def shop_building(x0, width, depth, height, y_front, coll, g, sign_i, col_key, floors=3, seed=0, facing=-1):
    """Row building with ground-floor shop (shutter + sign) and upper windows/balconies."""
    r = random.Random(seed)
    objs = []
    cx = x0 + width / 2
    yc = y_front + (-facing) * depth / 2
    objs.append(C.box('bld', (width - 0.08, depth, height), (cx, yc, height / 2), g[col_key], coll))
    sign = img('shop_sign_%d' % sign_i, 'shop_%d.jpg' % (sign_i % 8), rough=0.5)
    fy = y_front + facing * 0.06
    objs.append(C.plane('shop_sign', width * 0.9, 0.7, (cx, fy - facing * 0.0 + facing * 0.12, 3.45), sign, coll, rot=(math.pi / 2, 0, 0 if facing < 0 else math.pi)))
    objs.append(C.box('sign_box', (width * 0.92, 0.2, 0.78), (cx, fy - facing * -0.02, 3.45), g['darkmetal'], coll))
    # open shop or shutter
    if r.random() < 0.6:
        objs.append(C.box('shop_void', (width * 0.8, 0.3, 2.6), (cx, y_front - facing * 0.1, 1.45), C.mat('shopdark', (0.10, 0.08, 0.07), rough=0.9), coll))
        warm = C.mat('shop_glow', (1, 0.9, 0.7), emit=(1, 0.85, 0.65), emit_strength=1.2)
        objs.append(C.box('shop_glow', (width * 0.7, 0.05, 0.05), (cx, y_front - facing * 0.05, 2.7), warm, coll))
        for k in range(3):
            objs.append(C.box('shelf', (width * 0.7, 0.25, 0.03), (cx, y_front - facing * 0.22, 0.8 + k * 0.6),
                              g['wood'], coll))
            for j in range(int(width * 3)):
                cm = C.mat('goods%d' % ((j + k) % 6), [(0.8, 0.2, 0.2), (0.2, 0.5, 0.8), (0.9, 0.8, 0.2), (0.3, 0.7, 0.3), (0.9, 0.5, 0.1), (0.7, 0.7, 0.75)][(j + k) % 6], rough=0.5)
                objs.append(C.box('good', (0.18, 0.15, 0.25), (x0 + 0.45 + j * 0.32, y_front - facing * 0.2, 0.95 + k * 0.6), cm, coll))
    else:
        objs.append(C.box('shutter', (width * 0.85, 0.08, 2.7), (cx, y_front + facing * 0.02, 1.4), g['shutter'], coll))
    # upper floors windows + balconies
    for fl in range(1, floors):
        z = 3.2 * fl + 1.5
        n = max(1, int(width // 2.2))
        for i in range(n):
            wx = x0 + (i + 0.5) * width / n
            objs.append(C.box('win', (1.1, 0.12, 1.3), (wx, y_front + facing * 0.02, z), g['glass_dark'], coll))
            objs.append(C.box('winframe', (1.25, 0.1, 0.08), (wx, y_front + facing * 0.05, z + 0.69), g['white_paint'], coll))
            objs.append(C.box('sunshade', (1.4, 0.45, 0.06), (wx, y_front + facing * 0.25, z + 0.9), g['grime'], coll))
            if r.random() < 0.4:
                objs += ac_unit((wx + 0.9, y_front + facing * 0.2, z - 0.3), (0, 0, 0), coll, g)
        if r.random() < 0.6:
            objs.append(C.box('balcony', (width * 0.7, 1.0, 0.12), (cx, y_front + facing * 0.5, 3.2 * fl), g['grime'], coll))
            objs.append(C.box('rail', (width * 0.7, 0.04, 0.9), (cx, y_front + facing * 1.0, 3.2 * fl + 0.5), g['darkmetal'], coll))
    # parapet + water tank
    objs.append(C.box('parapet', (width, depth, 0.6), (cx, yc, height + 0.3), g['grime'], coll))
    if r.random() < 0.7:
        tank = C.mat('tank_black', (0.05, 0.05, 0.05), rough=0.5)
        objs.append(C.cyl('tank', 0.6, 1.1, (cx + r.uniform(-1, 1), yc, height + 1.15), tank, coll))
    return objs

# ------------------------------------------------------------------ STREET + BANK EXTERIOR

def street_bank(lighting='day'):
    """Bank facade centred at x=0, front face at y=4.0 facing -Y. Road y in [-6, 1.2]."""
    coll = C.collection('SET_street')
    g = M()
    # ground
    C.box('road', (80, 7.4, 0.1), (0, -2.4, -0.05), g['asphalt'], coll)
    C.box('footpath', (80, 2.9, 0.18), (0, 2.65, 0.09), g['paver'], coll)
    C.box('curb', (80, 0.18, 0.2), (0, 1.2, 0.1), g['curb'], coll)
    C.box('footpath_far', (80, 2.6, 0.18), (0, -7.4, 0.09), g['paver'], coll)
    C.box('curb_far', (80, 0.18, 0.2), (0, -6.1, 0.1), g['curb'], coll)
    # road markings
    for i in range(-10, 11):
        C.box('lane', (2.0, 0.12, 0.005), (i * 4.0, -2.4, 0.003), g['white_paint'], coll)
    for i in range(9):
        C.box('zebra', (0.5, 6.4, 0.006), (-9.5 + i * 0.95, -2.45, 0.004), g['white_paint'], coll)
    C.box('edge', (80, 0.1, 0.005), (0, 0.95, 0.003), g['yellow_paint'], coll)
    # ----- bank building
    C.box('bank_core', (10.0, 9.0, 8.0), (0, 8.6, 4.0), g['plaster4'], coll)
    C.box('bank_plinth', (10.4, 1.4, 0.5), (0, 4.6, 0.25), g['curb'], coll)
    C.box('step0', (4.4, 0.35, 0.17), (0, 3.6, 0.265), g['plaster'], coll, bevel=0.01)
    C.box('step1', (4.4, 0.35, 0.33), (0, 3.95, 0.33), g['plaster'], coll, bevel=0.01)
    # ground floor glass shopfront
    C.box('gf_glass', (6.4, 0.06, 2.6), (0, 4.12, 1.82), g['glass'], coll)
    for x in (-3.2, -1.2, 1.2, 3.2):
        C.box('mullion', (0.08, 0.12, 2.7), (x, 4.1, 1.85), g['metal'], coll)
    C.box('door_frame_top', (6.5, 0.14, 0.1), (0, 4.1, 3.16), g['metal'], coll)
    for x in (-0.6, 0.6):
        C.box('door_handle', (0.03, 0.06, 0.6), (x * 0.15, 4.05, 1.6), g['metal'], coll)
    # pillars
    for x in (-4.6, -3.6, 3.6, 4.6):
        C.box('pillar', (0.7 if abs(x) > 4 else 0.25, 0.4, 3.2), (x, 4.15, 2.1), g['plaster'], coll)
    # fascia sign band
    sign = img('bank_sign', 'bank_sign.jpg', rough=0.35, emit=0.6 if lighting != 'day' else 0.15)
    C.box('fascia', (9.6, 0.3, 1.35), (0, 3.98, 3.95), g['red'], coll, bevel=0.03)
    C.plane('fascia_sign', 8.2, 1.36, (0, 3.82, 3.95), sign, coll, rot=(math.pi / 2, 0, 0))
    # upper floor posters + windows
    for i, x in enumerate((-2.6, 2.6)):
        C.box('poster_frame', (2.7, 0.1, 3.4), (x, 4.0, 6.2), g['darkmetal'], coll)
        C.plane('poster', 2.5, 3.2, (x, 3.94, 6.2), img('poster_m%d' % i, 'poster_%d.jpg' % i, rough=0.5), coll, rot=(math.pi / 2, 0, 0))
    C.box('mid_win', (1.6, 0.1, 2.4), (0, 4.02, 6.2), g['glass_dark'], coll)
    C.box('cornice', (10.4, 0.6, 0.3), (0, 4.1, 8.0), g['plaster'], coll)
    C.box('cornice2', (10.4, 0.4, 0.15), (0, 4.05, 4.7), g['plaster'], coll)
    # ATM vestibule glyph on left
    C.box('atm_sign', (1.4, 0.08, 0.4), (-4.0, 3.9, 3.0), g['red'], coll)
    C.text3d('atm_txt', 'ATM', (-4.0, 3.85, 3.0), 0.3, C.mat('white_emit', (1, 1, 1), emit=(1, 1, 1), emit_strength=2), coll, extrude=0.005)
    # interior visible through glass
    C.box('int_floor', (6.2, 4, 0.05), (0, 6.2, 0.52), g['tile_floor'], coll)
    C.box('int_back', (6.2, 0.1, 3.0), (0, 8.0, 2.0), g['plaster4'], coll)
    C.box('int_counter', (4.0, 0.7, 1.05), (0, 6.6, 1.05), g['wood_dark'], coll, bevel=0.02)
    C.box('int_counterface', (4.0, 0.05, 0.4), (0, 6.24, 1.2), g['red'], coll)
    C.plane('int_light', 5, 3, (0, 6.0, 3.25), g['panel_light'], coll, rot=(math.pi, 0, 0))
    C.area('int_area', (0, 6.0, 3.0), 4.0, 900, (1, 0.96, 0.9), rot=(0, 0, 0))
    for i, x in enumerate((-1.8, 1.8)):
        C.plane('int_poster', 0.9, 1.3, (x, 7.94, 1.9), img('int_poster%d' % i, 'poster_%d.jpg' % (i + 2)), coll, rot=(math.pi / 2, 0, 0))
    # CCTV
    for x in (-4.4, 4.4):
        C.sphere('cctv', 0.09, (x, 3.85, 3.35), g['grey_plastic'], coll, scale=(1, 1.4, 0.8))
    # neighbours
    seq = [(-25.0, 5.0), (-20.0, 4.5), (-15.5, 5.2), (-10.3, 5.3), (5.0, 5.4), (10.4, 4.8), (15.2, 5.0), (20.2, 5.0)]
    cols = ['plaster2', 'plaster3', 'plaster', 'grime', 'plaster2', 'plaster3', 'plaster', 'plaster2']
    for i, (x0, w) in enumerate(seq):
        shop_building(x0, w, 8.0, R.choice([9.6, 12.8, 9.6, 6.4]), 4.0, coll, g, i, cols[i], floors=3, seed=i)
    # far side buildings (face +Y)
    for i, x0 in enumerate(range(-26, 26, 5)):
        shop_building(x0, 5.0, 8.0, R.choice([9.6, 12.8, 6.4]), -8.7, coll, g, i + 3, cols[(i + 2) % 8], floors=3, seed=20 + i, facing=1)
    # street furniture
    for x in (-16, -6.5, 6.5, 16):
        streetlight(x, 1.55, coll, g, face=1)
    for x in (-12, 0, 12):
        streetlight(x, -6.8, coll, g, face=-1)
    for x in (-21, 11):
        tree((x, 2.3), 7.0, coll, g, seed=x)
    tree((-3, -7.6), 6.5, coll, g, seed=5)
    tree((19, -7.5), 7.5, coll, g, seed=9)
    # cables between poles & buildings
    for x in (-16, -6.5, 6.5):
        cable((x, 1.55, 7.2), (x + 9.5, 1.55, 7.2), 0.6, coll, g)
        cable((x, 1.55, 6.6), (x + 9.5, 1.55, 6.6), 0.8, coll, g, 0.008)
        cable((x, 1.55, 6.9), (x + 2, -6.8, 6.9), 0.5, coll, g, 0.008)
    for k in range(4):
        cable((-9 + k * 0.3, 1.55, 6.0 - k * 0.15), (-2 + k * 0.4, 4.0, 4.9 - k * 0.1), 0.25, coll, g, 0.007)
    # parked vehicles
    for i, x in enumerate((-8.2, -7.4, -6.6, 7.3, 8.1)):
        scooter((x, 2.0, 0.18), 180 + R.uniform(-15, 15), [(0.8, 0.1, 0.1), (0.9, 0.9, 0.9), (0.1, 0.2, 0.5), (0.1, 0.1, 0.1), (0.6, 0.6, 0.65)][i], g, coll)
    car((-14.0, 0.0, 0), 0, (0.75, 0.76, 0.78), g, coll)
    auto_rickshaw((14.5, -0.3, 0), 180, g, coll)
    car((20.0, -4.5, 0), 180, (0.5, 0.08, 0.08), g, coll, kind='sedan')
    # misc: dustbin, signboard pole, footpath bollards
    for x in (-5.4, 5.4):
        C.cyl('bollard', 0.08, 0.8, (x, 1.6, 0.58), g['curb'], coll, verts=12)
    C.cyl('bin', 0.25, 0.8, (9.4, 3.4, 0.58), C.mat('bin_green', (0.15, 0.45, 0.2), rough=0.5), coll)
    # lighting
    if lighting == 'day':
        C.sky_world(sun_elev=38, sun_rot=210, strength=0.45)
        C.sun(3.2, (46, 0, 35), (1.0, 0.93, 0.82), angle=2.0)
    elif lighting == 'dusk':
        C.sky_world(sun_elev=8, sun_rot=250, strength=0.35)
        C.sun(2.4, (78, 0, 70), (1.0, 0.68, 0.42), angle=2.5)
        for x in (-6.5, 6.5):
            C.point('slfill', (x, 0.05, 7.5), 400, (1, 0.8, 0.55), radius=0.3)
    return coll

# ------------------------------------------------------------------ BANK INTERIOR

def atm_machine(loc, heading, coll, g, screens=('atm_welcome.jpg',)):
    objs = []
    body = C.mat('atm_body', (0.22, 0.23, 0.25), rough=0.35, metal=0.6, bump=0.03, bump_scale=300, kind='brushed')
    objs.append(C.box('atm_cab', (0.80, 0.70, 1.62), (0, 0, 0.81), body, coll, bevel=0.03))
    objs.append(C.box('atm_top', (0.82, 0.72, 0.28), (0, 0, 1.76), g['red'], coll, bevel=0.03))
    objs.append(C.text3d('atm_top_txt', 'ATM', (0, -0.365, 1.76), 0.16, C.mat('white_emit', (1, 1, 1), emit=(1, 1, 1), emit_strength=2), coll, extrude=0.004))
    objs.append(C.box('atm_hood', (0.70, 0.22, 0.06), (0, -0.40, 1.58), body, coll, bevel=0.01))
    objs.append(C.box('atm_bezel', (0.52, 0.05, 0.42), (0, -0.36, 1.32), g['black_plastic'], coll, rot=(math.radians(-12), 0, 0), bevel=0.01))
    scr_objs = []
    for i, s in enumerate(screens):
        sm = img('atm_scr_%s' % s, s, rough=0.2, emit=1.5)
        sc = C.plane('atm_screen_%d' % i, 0.42, 0.315, (0, -0.388 - i * 0.0005, 1.325), sm, coll, rot=(math.radians(90 - 12), 0, 0))
        scr_objs.append(sc)
    objs += scr_objs
    objs.append(C.box('atm_shelf', (0.66, 0.30, 0.04), (0, -0.48, 1.06), body, coll, bevel=0.01, rot=(math.radians(-14), 0, 0)))
    keys = []
    km = C.mat('atm_key', (0.75, 0.76, 0.78), rough=0.3, metal=0.8)
    for r_ in range(4):
        for c_ in range(3):
            keys.append(C.box('key', (0.045, 0.035, 0.012), (-0.10 + c_ * 0.055, -0.56 + r_ * 0.045, 1.09 + r_ * 0.011), km, coll, bevel=0.004,
                              rot=(math.radians(-14), 0, 0)))
    for j, col in enumerate([(0.8, 0.1, 0.1), (0.9, 0.8, 0.1), (0.1, 0.6, 0.2)]):
        keys.append(C.box('fkey', (0.07, 0.035, 0.012), (0.12, -0.56 + j * 0.045, 1.09 + j * 0.011), C.mat('fk%d' % j, col, rough=0.3), coll, bevel=0.004,
                          rot=(math.radians(-14), 0, 0)))
    objs += keys
    objs.append(C.box('atm_cardslot', (0.12, 0.03, 0.03), (0.24, -0.37, 1.18), g['black_plastic'], coll))
    green = C.mat('slot_green', (0.1, 1.0, 0.2), emit=(0.1, 1.0, 0.25), emit_strength=6)
    objs.append(C.box('atm_slotlight', (0.12, 0.031, 0.008), (0.24, -0.372, 1.16), green, coll))
    objs.append(C.box('atm_cash', (0.34, 0.04, 0.05), (0, -0.37, 0.92), g['black_plastic'], coll, bevel=0.01))
    objs.append(C.box('atm_receipt', (0.10, 0.03, 0.015), (-0.24, -0.37, 1.18), g['black_plastic'], coll))
    root = group(objs, loc, heading, coll, 'atm')
    return root, scr_objs


def chair(loc, heading, coll, g, mat=None):
    mat = mat or g['black_plastic']
    objs = [C.box('seat', (0.46, 0.46, 0.07), (0, 0, 0.46), mat, coll, bevel=0.02),
            C.box('back', (0.46, 0.06, 0.5), (0, 0.22, 0.75), mat, coll, bevel=0.02)]
    for x in (-0.2, 0.2):
        for y in (-0.2, 0.2):
            objs.append(C.cyl('leg', 0.015, 0.45, (x, y, 0.22), g['metal'], coll, verts=8))
    return group(objs, loc, heading, coll, 'chair')


def office_chair(loc, heading, coll, g):
    objs = [C.box('oc_seat', (0.5, 0.5, 0.1), (0, 0, 0.48), g['black_plastic'], coll, bevel=0.04),
            C.box('oc_back', (0.46, 0.08, 0.62), (0, 0.26, 0.88), g['black_plastic'], coll, bevel=0.05),
            C.cyl('oc_post', 0.03, 0.4, (0, 0, 0.25), g['metal'], coll),
            C.cyl('oc_base', 0.3, 0.04, (0, 0, 0.06), g['black_plastic'], coll, verts=5)]
    return group(objs, loc, heading, coll, 'ochair')


def monitor(loc, heading, coll, g, scr='monitor_0.jpg'):
    objs = [C.box('mon', (0.55, 0.04, 0.34), (0, 0, 0.32), g['black_plastic'], coll, bevel=0.01),
            C.plane('mon_scr', 0.51, 0.30, (0, -0.021, 0.32), img('mon_' + scr, scr, emit=1.0), coll, rot=(math.pi / 2, 0, 0)),
            C.box('mon_stand', (0.05, 0.05, 0.16), (0, 0.04, 0.08), g['black_plastic'], coll),
            C.box('mon_base', (0.22, 0.16, 0.015), (0, 0.04, 0.008), g['black_plastic'], coll),
            C.box('keyboard', (0.42, 0.14, 0.02), (0, -0.25, 0.01), g['black_plastic'], coll, bevel=0.005)]
    return group(objs, loc, heading, coll, 'monitor')


def plant(loc, coll, g, h=1.1):
    pot = C.cyl('pot', 0.2, 0.4, (loc[0], loc[1], 0.2), C.mat('pot', (0.85, 0.85, 0.82), rough=0.3), coll)
    out = [pot]
    for i in range(9):
        a = i * 0.7
        lf = C.sphere('leafp', 1, (loc[0] + math.cos(a) * 0.12, loc[1] + math.sin(a) * 0.12, 0.4 + h * 0.5 + (i % 3) * 0.12), g['leaf'], coll,
                      scale=(0.06, 0.18, 0.4))
        lf.rotation_euler = (math.radians(25 * math.cos(a)), math.radians(25 * math.sin(a)), a)
        out.append(lf)
    return out


def bank_interior():
    """Room x[-6,6], y[-5,5], z[0,3.2]. Entrance glass on y=-5. Counters along y=+3.
    ATM vestibule at x in [-6,-3.6]; ATM at (-5.2, -1.0) facing +x."""
    coll = C.collection('SET_bank_int')
    g = M()
    C.box('floor', (12, 10, 0.1), (0, 0, -0.05), g['tile_floor'], coll)
    C.box('ceiling', (12, 10, 0.1), (0, 0, 3.25), g['ceiling'], coll)
    wall = C.mat('bank_wall', (0.90, 0.88, 0.84), rough=0.8, bump=0.1, bump_scale=60)
    C.box('wall_back', (12, 0.2, 3.3), (0, 5.1, 1.65), wall, coll)
    C.box('wall_l', (0.2, 10, 3.3), (-6.1, 0, 1.65), wall, coll)
    C.box('wall_r', (0.2, 10, 3.3), (6.1, 0, 1.65), wall, coll)
    C.box('wall_front_l', (4.5, 0.2, 3.3), (-3.85, -5.1, 1.65), wall, coll)
    C.box('wall_front_r', (4.5, 0.2, 3.3), (3.85, -5.1, 1.65), wall, coll)
    C.box('front_glass', (3.2, 0.05, 2.6), (0, -5.05, 1.3), g['glass'], coll)
    C.box('front_glass_top', (3.2, 0.2, 0.7), (0, -5.1, 2.95), wall, coll)
    # red accent stripe + back wall branding
    C.box('stripe_back', (12, 0.02, 0.12), (0, 4.99, 2.4), g['red'], coll)
    C.box('brand_panel', (4.0, 0.06, 0.9), (0, 4.98, 2.55), g['red'], coll)
    C.text3d('brand_txt', 'Kotak Mahindra Bank', (0, 4.94, 2.55), 0.28, C.mat('white_emit', (1, 1, 1), emit=(1, 1, 1), emit_strength=2), coll, extrude=0.005)
    # skirting
    for (s, l) in (((12, 0.03, 0.1), (0, 4.99, 0.05)), ((0.03, 10, 0.1), (-5.99, 0, 0.05)), ((0.03, 10, 0.1), (5.99, 0, 0.05))):
        C.box('skirting', s, l, g['wood_dark'], coll)
    # ceiling LED panels grid
    for x in (-4.5, -1.5, 1.5, 4.5):
        for y in (-3.5, -0.5, 2.5):
            C.box('led_panel', (0.6, 0.6, 0.02), (x, y, 3.195), g['panel_light'], coll)
    # counters
    for i, x in enumerate((-2.4, 0.0, 2.4)):
        C.box('counter', (2.2, 0.8, 1.05), (x, 3.0, 0.525), g['wood_dark'], coll, bevel=0.02)
        C.box('counter_top', (2.3, 0.9, 0.05), (x, 3.0, 1.075), g['marble'], coll, bevel=0.01)
        C.box('counter_front', (2.2, 0.03, 0.35), (x, 2.585, 0.75), g['red'], coll)
        C.box('partition', (2.2, 0.02, 0.75), (x, 2.8, 1.48), g['glass'], coll)
        C.box('counter_num', (0.35, 0.02, 0.2), (x - 0.7, 2.78, 1.75), g['red'], coll)
        C.text3d('cnum', str(i + 1), (x - 0.7, 2.765, 1.75), 0.14, C.mat('white_emit', (1, 1, 1), emit=(1, 1, 1), emit_strength=2), coll, extrude=0.003)
        monitor((x + 0.3, 3.3, 1.1), 180, coll, g, scr='monitor_%d.jpg' % (i % 2))
        office_chair((x, 3.9, 0), 180 + R.uniform(-15, 15), coll, g)
        for k in range(3):
            C.box('papers', (0.21, 0.3, 0.01 + k * 0.003), (x - 0.5 + k * 0.05, 3.25, 1.1 + k * 0.01), g['paper'], coll)
    # waiting chairs
    for j in range(4):
        chair((1.0 + j * 0.55, -1.8, 0), 0, coll, g, mat=C.mat('chair_blue', (0.15, 0.25, 0.45), rough=0.5))
        chair((1.0 + j * 0.55, -0.6, 0), 180, coll, g, mat=C.mat('chair_blue', (0.15, 0.25, 0.45), rough=0.5))
    # manager cabin (glass) right
    C.box('cabin_glass', (0.05, 3.0, 2.4), (4.0, -2.0, 1.2), g['glass'], coll)
    C.box('cabin_desk', (1.4, 0.7, 0.76), (5.0, -2.0, 0.38), g['wood'], coll, bevel=0.01)
    monitor((5.0, -1.8, 0.76), 90, coll, g)
    # ATM vestibule partition
    C.box('atm_part', (0.06, 5.0, 2.5), (-3.6, -2.5, 1.25), g['glass'], coll)
    C.box('atm_part_frame', (0.1, 5.0, 0.08), (-3.6, -2.5, 2.52), g['metal'], coll)
    atm_root, scr = atm_machine((-5.65, -1.2, 0), 90, coll, g, screens=('atm_frozen.jpg', 'atm_pin.jpg', 'atm_welcome.jpg'))
    atm_machine((-5.65, -3.0, 0), 90, coll, g)
    # digital rates board hanging
    board = C.box('board_frame', (1.25, 0.12, 1.6), (1.6, 0.6, 2.15), g['black_plastic'], coll, bevel=0.02)
    board_ok = C.plane('board_screen', 1.12, 1.46, (1.6, 0.535, 2.15), img('board_ok', 'rates_board.jpg', emit=2.0), coll, rot=(math.pi / 2, 0, 0))
    board_broken = C.plane('board_screen_broken', 1.12, 1.46, (1.6, 0.534, 2.15), img('board_broken', 'rates_board_broken.jpg', emit=2.4), coll, rot=(math.pi / 2, 0, 0))
    for x in (1.15, 2.05):
        C.cyl('board_rod', 0.012, 0.3, (x, 0.6, 3.05), g['metal'], coll)
    # token display + notices + cctv + plants + queue posts
    C.plane('token', 1.2, 0.45, (-1.0, 4.98, 1.9), img('token', 'token_display.jpg', emit=1.5), coll, rot=(math.pi / 2, 0, math.pi))
    for i in range(4):
        C.plane('notice', 0.4, 0.52, (5.98, -4.0 + i * 0.6, 1.6), img('notice_b%d' % i, 'notice_%d.jpg' % i), coll, rot=(math.pi / 2, 0, -math.pi / 2))
        C.plane('poster_int', 0.7, 1.05, (-5.98, 2.5 - i * 0.0, 1.5), img('poster_i%d' % i, 'poster_%d.jpg' % (i % 4)), coll, rot=(math.pi / 2, 0, math.pi / 2)) if i == 0 else None
    for p in ((-5.95, 4.6, 3.0), (5.95, -4.6, 3.0), (0, -4.95, 3.0)):
        C.sphere('cctv', 0.08, p, g['grey_plastic'], coll, scale=(1, 1, 0.7))
    plant((5.4, 4.4), coll, g); plant((-3.2, 4.4), coll, g); plant((3.4, -4.5), coll, g)
    post_m = g['metal']
    for x in (-1.5, 0.0, 1.5):
        C.cyl('qpost', 0.03, 0.95, (x, 1.6, 0.48), post_m, coll)
        C.cyl('qbase', 0.15, 0.03, (x, 1.6, 0.015), post_m, coll)
    C.box('qbelt', (3.0, 0.01, 0.06), (-0.75, 1.6, 0.9), g['red'], coll)
    C.box('floor_guide', (0.12, 6.0, 0.003), (-2.0, -1.5, 0.002), g['red'], coll)
    # lights
    for x in (-4.5, -1.5, 1.5, 4.5):
        for y in (-3.5, -0.5, 2.5):
            C.area('ceil', (x, y, 3.15), 0.6, 85, (1.0, 0.96, 0.9), rot=(0, 0, 0))
    C.color_world((0.6, 0.62, 0.65), 0.25)
    return coll, dict(atm_screens=scr, board_ok=board_ok, board_broken=board_broken, atm=atm_root)

# ------------------------------------------------------------------ HOME

def home():
    """Living room x[-3,3], y[-2.5,2.5]. Sofa against back wall y=+2.5 facing -Y."""
    coll = C.collection('SET_home')
    g = M()
    floor = tile_mat('home_floor', (0.80, 0.72, 0.62), 1.2, rough=0.2)
    C.box('floor', (8, 7, 0.1), (0, 0, -0.05), floor, coll)
    wall = C.mat('home_wall', (0.90, 0.82, 0.70), rough=0.85, bump=0.1, bump_scale=40)
    accent = C.mat('home_accent', (0.62, 0.42, 0.32), rough=0.85)
    C.box('wall_b', (8, 0.2, 3.0), (0, 2.6, 1.5), accent, coll)
    C.box('wall_l', (0.2, 7, 3.0), (-3.1, 0, 1.5), wall, coll)
    C.box('wall_r', (0.2, 7, 3.0), (3.1, 0, 1.5), wall, coll)
    C.box('ceiling', (8, 7, 0.1), (0, 0, 3.05), g['ceiling'], coll)
    # L sofa
    fab = g['fabric_grey']
    C.box('sofa_base', (2.6, 0.95, 0.42), (0, 2.0, 0.21), fab, coll, bevel=0.05)
    C.box('sofa_back', (2.6, 0.25, 0.5), (0, 2.42, 0.62), fab, coll, bevel=0.08)
    C.box('sofa_l', (0.95, 1.6, 0.42), (-1.78, 1.25, 0.21), fab, coll, bevel=0.05)
    C.box('sofa_lback', (0.25, 2.2, 0.5), (-2.2, 1.5, 0.62), fab, coll, bevel=0.08)
    for x in (-0.85, 0.0, 0.85):
        C.box('cushion', (0.82, 0.85, 0.14), (x, 1.98, 0.49), fab, coll, bevel=0.06)
        C.box('backcush', (0.8, 0.2, 0.45), (x, 2.25, 0.78), fab, coll, bevel=0.08, rot=(math.radians(-10), 0, 0))
    C.box('arm_r', (0.22, 0.95, 0.62), (1.41, 2.0, 0.31), fab, coll, bevel=0.08)
    for x, c in ((-0.5, (0.75, 0.55, 0.25)), (0.9, (0.35, 0.50, 0.55))):
        C.box('throw', (0.4, 0.14, 0.4), (x, 2.12, 0.75), C.mat('throwp%d' % int(x * 10), c, rough=0.9, sheen=0.4), coll, bevel=0.1,
              rot=(math.radians(-15), 0, math.radians(8)))
    # coffee table (round marble)
    C.cyl('ct_top', 0.55, 0.05, (0.1, 0.75, 0.44), g['marble'], coll, verts=48)
    C.cyl('ct_base', 0.18, 0.4, (0.1, 0.75, 0.2), C.mat('brass_dark', (0.45, 0.35, 0.18), rough=0.3, metal=1.0), coll)
    # FIR papers
    firs = [C.plane('fir_%d' % i, 0.21, 0.297, (0.0 + i * 0.22, 0.72 - i * 0.04, 0.4685 + i * 0.001), img('fir%d' % i, 'fir_%d.jpg' % i, rough=0.8), coll,
                    rot=(0, 0, math.radians(-15 + i * 25))) for i in range(2)]
    # rug
    C.box('rug', (2.8, 2.0, 0.015), (0, 0.7, 0.008), C.mat('rug', (0.55, 0.25, 0.20), rough=0.95, bump=0.6, bump_scale=200, kind='weave', noise_var=0.4), coll)
    # TV unit + TV on front wall? (camera side) – place on right wall
    C.box('tv_unit', (0.45, 2.0, 0.5), (2.75, 0.4, 0.25), g['wood'], coll, bevel=0.01)
    C.box('tv', (0.06, 1.4, 0.8), (2.9, 0.4, 1.4), g['black_plastic'], coll, bevel=0.01)
    # window with curtains on left wall
    C.box('window', (0.05, 1.6, 1.5), (-3.0, -0.6, 1.6), C.mat('win_eve', (0.9, 0.7, 0.5), emit=(1.0, 0.75, 0.5), emit_strength=2.5), coll)
    cur = C.mat('curtain', (0.80, 0.70, 0.55), rough=0.9, sheen=0.5, sss=0.2, bump=0.6, bump_scale=8, kind='knit')
    for y in (-1.55, 0.35):
        C.box('curtain', (0.08, 0.5, 2.4), (-2.92, y, 1.5), cur, coll, bevel=0.03)
    # frames on back wall
    for i, x in enumerate((-0.9, 0.0, 0.9)):
        C.box('frame', (0.5 if i != 1 else 0.7, 0.03, 0.6), (x, 2.48, 1.75), g['wood_dark'], coll)
        C.box('art', (0.42 if i != 1 else 0.62, 0.035, 0.52), (x, 2.475, 1.75), C.mat('art%d' % i, [(0.8, 0.5, 0.3), (0.3, 0.5, 0.6), (0.7, 0.6, 0.3)][i], rough=0.6, noise_var=0.8), coll)
    # floor lamp
    C.cyl('lamp_pole', 0.02, 1.6, (1.9, 2.2, 0.8), g['metal'], coll)
    C.cyl('lamp_shade', 0.22, 0.3, (1.9, 2.2, 1.65), C.mat('shade', (1, 0.9, 0.75), emit=(1, 0.8, 0.55), emit_strength=3, sss=0.3), coll, r2=0.16)
    C.point('lamp', (1.9, 2.2, 1.6), 60, (1, 0.75, 0.5), radius=0.15)
    # ceiling fan
    C.cyl('fan_rod', 0.02, 0.4, (0.3, 0.7, 2.85), g['metal'], coll)
    C.cyl('fan_hub', 0.12, 0.12, (0.3, 0.7, 2.62), C.mat('fan_white', (0.9, 0.9, 0.88), rough=0.4), coll)
    fan = []
    for k in range(3):
        b = C.box('fan_blade', (0.12, 0.65, 0.01), (0.3 + math.sin(k * 2.094) * 0.4, 0.7 + math.cos(k * 2.094) * 0.4, 2.6), C.mat('fan_white', (0.9, 0.9, 0.88)), coll,
                  rot=(0, 0, -k * 2.094))
        fan.append(b)
    fan_g = group(fan, (0, 0, 0), 0, coll, 'fan')
    plant((-2.6, 2.2), coll, g, 1.3)
    # side table + phone charger etc
    C.box('side_table', (0.45, 0.45, 0.55), (1.85, 1.2, 0.275), g['wood'], coll, bevel=0.01)
    # lighting: warm interior evening
    C.area('ceil', (0, 0.6, 2.95), 1.2, 160, (1, 0.85, 0.65), rot=(0, 0, 0))
    C.area('window_light', (-2.8, -0.6, 1.6), 1.4, 120, (1.0, 0.7, 0.45), target=(0, 1, 0.8))
    C.color_world((0.35, 0.33, 0.30), 0.2)
    return coll, dict(firs=firs, fan=fan_g)

# ------------------------------------------------------------------ COURTROOM

def courtroom():
    """Bench along back wall y=+5 facing -Y (judge at (0,4.2) raised 0.9).  Dock at (3.0,1.2)."""
    coll = C.collection('SET_court')
    g = M()
    C.box('floor', (12, 13, 0.1), (0, 0, -0.05), wood_mat('court_floor', (0.45, 0.28, 0.15)), coll)
    wall = C.mat('court_wall', (0.86, 0.80, 0.68), rough=0.85, bump=0.1, bump_scale=40)
    C.box('wall_b', (12, 0.2, 5), (0, 5.6, 2.5), wall, coll)
    C.box('wall_l', (0.2, 13, 5), (-6, 0, 2.5), wall, coll)
    C.box('wall_r', (0.2, 13, 5), (6, 0, 2.5), wall, coll)
    C.box('ceiling', (12, 13, 0.1), (0, 0, 5.0), g['ceiling'], coll)
    # wood panelling
    for x in range(-5, 6):
        C.box('panel', (0.95, 0.06, 2.2), (x, 5.48, 1.1), g['wood'], coll, bevel=0.01)
    # dais + bench
    C.box('dais', (6.0, 2.2, 0.9), (0, 4.4, 0.45), g['wood_dark'], coll, bevel=0.02)
    C.box('bench_front', (4.8, 0.3, 0.8), (0, 3.65, 1.3), g['wood_dark'], coll, bevel=0.02)
    C.box('bench_top', (5.0, 0.8, 0.07), (0, 3.85, 1.72), g['wood'], coll, bevel=0.01)
    C.box('bench_lower', (6.0, 0.3, 0.9), (0, 3.45, 0.45), g['wood_dark'], coll, bevel=0.02)
    for x in (-2.0, -1.0, 0.0, 1.0, 2.0):
        C.box('bench_panel', (0.8, 0.02, 0.6), (x, 3.49, 1.3), g['wood'], coll, bevel=0.01)
    leather = C.mat('leather_maroon', (0.35, 0.06, 0.06), rough=0.45, coat=0.3)
    C.box('judge_seat', (0.75, 0.6, 0.5), (0, 4.75, 1.15), leather, coll, bevel=0.05)
    C.box('judge_back', (0.8, 0.16, 1.5), (0, 5.12, 1.95), leather, coll, bevel=0.06)
    C.plane('motto', 3.2, 0.6, (0, 5.44, 3.6), img('motto', 'court_motto.jpg'), coll, rot=(math.pi / 2, 0, 0))
    for k in range(6):
        C.box('court_file', (0.3, 0.38, 0.03), (-1.4 + k * 0.12, 3.85, 1.77 + k * 0.03), g['file_red'] if k % 2 else g['file_brown'], coll)
    # dock (witness/accused box)
    C.box('dock_floor', (1.3, 1.3, 0.25), (3.2, 1.0, 0.125), g['wood_dark'], coll)
    for (s, l) in (((1.3, 0.08, 1.1), (3.2, 0.35, 0.8)), ((0.08, 1.3, 1.1), (2.55, 1.0, 0.8)), ((0.08, 1.3, 1.1), (3.85, 1.0, 0.8))):
        C.box('dock_wall', s, l, g['wood'], coll, bevel=0.01)
    C.box('dock_rail', (1.4, 0.12, 0.06), (3.2, 0.35, 1.38), g['wood_dark'], coll, bevel=0.01)
    # lawyer tables + benches
    for x in (-2.0, 1.2):
        C.box('ltable', (1.8, 0.8, 0.76), (x, 1.0, 0.38), g['wood'], coll, bevel=0.01)
        for k in range(3):
            C.box('lfile', (0.3, 0.38, 0.04), (x - 0.5 + k * 0.4, 1.0, 0.78 + 0.0), g['file_brown'], coll)
    for r_ in range(3):
        C.box('pew', (4.5, 0.5, 0.45), (-2.2, -2.0 - r_ * 1.2, 0.45), g['wood_dark'], coll, bevel=0.02)
        C.box('pewback', (4.5, 0.08, 0.5), (-2.2, -1.75 - r_ * 1.2, 0.85), g['wood_dark'], coll, bevel=0.02)
        C.box('pew', (3.6, 0.5, 0.45), (3.4, -2.0 - r_ * 1.2, 0.45), g['wood_dark'], coll, bevel=0.02)
        C.box('pewback', (3.6, 0.08, 0.5), (3.4, -1.75 - r_ * 1.2, 0.85), g['wood_dark'], coll, bevel=0.02)
    # windows + fans
    for y in (-3, 0, 3):
        C.box('cwin', (0.05, 1.4, 2.0), (-5.9, y, 2.8), C.mat('cwin', (0.9, 0.95, 1.0), emit=(0.9, 0.95, 1.0), emit_strength=3), coll)
    for (x, y) in ((-2, 0), (2, 0), (0, -3)):
        C.cyl('fan', 0.12, 0.1, (x, y, 4.5), g['fabric_grey'], coll)
        for k in range(3):
            C.box('blade', (0.12, 0.6, 0.01), (x + math.sin(k * 2.09) * 0.35, y + math.cos(k * 2.09) * 0.35, 4.45), C.mat('fan_brown', (0.4, 0.3, 0.2)), coll, rot=(0, 0, -k * 2.09))
    for y in (-3, 0, 3):
        C.box('tube', (2.0, 0.08, 0.06), (0, y, 4.95), g['panel_light'], coll)
        C.area('tube_l', (0, y, 4.8), 2.0, 220, (1, 0.95, 0.88), size_y=0.4, rot=(0, 0, 0))
    C.area('win_fill', (-5.5, 0, 2.8), 3.0, 500, (0.9, 0.95, 1.0), target=(2, 1, 1))
    C.color_world((0.5, 0.48, 0.45), 0.25)
    return coll, {}

# ------------------------------------------------------------------ POLICE STATION

def police_station():
    """Office x[-5,5], y[-4,4]. Narayanappa's desk at (1.0, 1.6) facing -Y (chair behind at y=2.3)."""
    coll = C.collection('SET_police')
    g = M()
    C.box('floor', (10, 9, 0.1), (0, 0, -0.05), tile_mat('ps_floor', (0.62, 0.60, 0.55), 1.7, rough=0.35), coll)
    wall = C.mat('ps_wall', (0.86, 0.84, 0.72), rough=0.9, bump=0.15, bump_scale=40, noise_var=0.2)
    dado = C.mat('ps_dado', (0.50, 0.32, 0.20), rough=0.6)
    for (s, l) in (((10, 0.2, 3.4), (0, 4.5, 1.7)), ((0.2, 9, 3.4), (-5.1, 0, 1.7)), ((0.2, 9, 3.4), (5.1, 0, 1.7))):
        C.box('wall', s, l, wall, coll)
    C.box('dado_b', (10, 0.02, 1.0), (0, 4.39, 0.5), dado, coll)
    C.box('dado_l', (0.02, 9, 1.0), (-4.99, 0, 0.5), dado, coll)
    C.box('ceiling', (10, 9, 0.1), (0, 0, 3.45), g['ceiling'], coll)
    C.plane('ps_sign', 3.0, 0.45, (0, 4.38, 2.75), img('ps_sign', 'police_sign.jpg'), coll, rot=(math.pi / 2, 0, 0))
    # desks
    for (x, y, h) in ((1.0, 1.6, 180), (-2.6, 1.0, 180), (-2.6, -1.8, 0)):
        C.box('desk', (1.6, 0.8, 0.05), (x, y, 0.76), g['wood'], coll, bevel=0.01)
        C.box('desk_body', (0.5, 0.75, 0.72), (x + 0.5, y, 0.37), g['wood'], coll)
        C.box('desk_leg', (0.05, 0.75, 0.72), (x - 0.75, y, 0.37), g['wood'], coll)
        for k in range(5):
            C.box('file', (0.32, 0.4, 0.05), (x - 0.45, y + 0.1, 0.81 + k * 0.05), [g['file_red'], g['file_brown']][k % 2], coll)
        monitor((x + 0.3, y + 0.15, 0.785), h, coll, g, scr='monitor_1.jpg')
    office_chair((1.0, 2.38, 0), 0, coll, g)
    chair((1.0, 0.7, 0), 180, coll, g)
    chair((-2.6, 0.2, 0), 180, coll, g)
    # almirahs
    for x in (-4.4, -3.6, 3.8):
        C.box('almirah', (0.8, 0.5, 1.9), (x, 4.1, 0.95), g['steel_green'], coll, bevel=0.01)
        C.box('almirah_h', (0.02, 0.03, 0.25), (x + 0.05, 3.84, 1.0), g['metal'], coll)
    # notice board
    C.box('nboard', (2.0, 0.05, 1.2), (-3.0, -4.38 + 8.77, 1.7), C.mat('cork', (0.62, 0.45, 0.28), rough=0.95, bump=0.5, bump_scale=300), coll)
    for i in range(5):
        C.plane('np', 0.3, 0.39, (-3.75 + i * 0.37, 4.34, 1.75 + (i % 2) * 0.1), img('ps_n%d' % i, 'notice_%d.jpg' % (i % 6)), coll, rot=(math.pi / 2, 0, math.pi))
    # wall clock
    C.cyl('clock', 0.22, 0.04, (2.5, 4.38, 2.5), C.mat('clockface', (0.95, 0.95, 0.92), rough=0.3), coll, rot=(math.pi / 2, 0, 0))
    # wireless set, flag-less, lathi stand
    C.box('wireless', (0.4, 0.3, 0.2), (-2.2, 1.0, 0.88), g['black_plastic'], coll, bevel=0.01)
    for k in range(3):
        C.cyl('lathi', 0.018, 1.2, (4.6, 3.6 + k * 0.08, 0.6), g['wood'], coll, rot=(math.radians(5), 0, 0))
    # door (front, y=-4.5)
    C.box('wall_f_l', (4.0, 0.2, 3.4), (-3.0, -4.5, 1.7), wall, coll)
    C.box('wall_f_r', (4.0, 0.2, 3.4), (3.0, -4.5, 1.7), wall, coll)
    C.box('door_top', (2.0, 0.2, 1.0), (0, -4.5, 2.9), wall, coll)
    C.area('door_daylight', (0, -5.5, 1.5), 2.0, 900, (1.0, 0.95, 0.85), target=(0, 0, 1))
    # tube lights + fans
    for (x, y) in ((-2.5, 0), (1.5, 0), (-2.5, 3), (1.5, 3)):
        C.box('tube', (1.2, 0.06, 0.05), (x, y, 3.35), g['panel_light'], coll)
        C.area('tube_l', (x, y, 3.3), 1.2, 140, (0.95, 1.0, 0.95), size_y=0.3, rot=(0, 0, 0))
    C.color_world((0.5, 0.5, 0.48), 0.25)
    return coll, {}

# ------------------------------------------------------------------ MAP

def india_map():
    coll = C.collection('SET_map')
    data = json.load(open(os.path.join(C.PROJECT, 'assets', 'props', 'south_asia.json')))
    land = C.mat('map_land', (0.30, 0.32, 0.36), rough=0.6)
    india = C.mat('map_india', (0.85, 0.83, 0.78), rough=0.45, coat=0.2)
    sea = C.mat('map_sea', (0.05, 0.08, 0.13), rough=0.3, coat=0.5)
    C.box('sea', (200, 200, 0.1), (0, 0, -0.06), sea, coll)
    import bmesh
    lon0, lat0 = 78.0, 22.0
    S = 0.25

    def proj(lo, la):
        return ((lo - lon0) * S * math.cos(math.radians(22)), (la - lat0) * S)
    for name, polys in data.items():
        for pi, poly in enumerate(polys):
            me = bpy.data.meshes.new(name)
            bm = bmesh.new()
            vs = [bm.verts.new((*proj(*p), 0)) for p in poly[:-1]]
            try:
                f = bm.faces.new(vs)
            except Exception:
                bm.free(); continue
            bmesh.ops.triangulate(bm, faces=[f])
            bm.to_mesh(me); bm.free()
            o = C.new_obj(name, me, coll)
            sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.35 if name == 'India' else 0.12
            sol.offset = 1
            bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.04; bv.segments = 2
            C.assign(o, india if name == 'India' else land)
    blr = proj(77.59, 12.97)
    return coll, dict(bengaluru=Vector((blr[0], blr[1], 0.35)))
