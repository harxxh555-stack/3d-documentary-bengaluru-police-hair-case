"""3dhub airport X-ray (Threat Image Projection) reel: terminal hall, checkpoint X-ray machine with entry belt +
exit rollers + lead curtains, screener desk (monitor with image-sequence screen, keyboard, red THREAT button),
suitcases / backpacks / trays, hologram threat-image grid. Generic people, no real branding.
World: Z up, metres. Belt runs along +X through the machine at the origin; screener sits at y<0 facing +Y."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectcoal/scripts')
from coal_lib import *                 # C, rb, kslib, pbr, emit_mat, path_cam, parse_args, recolor_role, register_role, ...
import coal_lib
import bpy
from mathutils import Vector, Matrix, Euler

P = '/home/user/projectxray'
OUT = P + '/renders/frames'
SCR = P + '/renders/screens/'
ICO = P + '/renders/icons/'
BELT_Z = 0.80
MON = Vector((0.2, -1.25, 1.12))        # monitor screen centre
BTN = Vector((0.46, -1.72, 0.80))       # red button top


def setup_x(res=0.6, spp=10, exp=0.0, frame_end=300):
    s = coal_lib.setup(res=res, spp=spp, exp=exp, frame_end=frame_end, world=(0.02, 0.02, 0.02))
    s.cycles.max_bounces = 5
    return s


def gloss(name, col, rough=0.3, metal=0.0):
    return C.mat(name, col, rough=rough, metal=metal)


# ------------------------------------------------------------------ terminal hall
def terrazzo():
    """Polished light-grey airport floor: large 1.2 m slabs with thin grout, faint speckle, low roughness."""
    m = bpy.data.materials.new('terrazzo'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    bs = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord')
    br = nd.new('ShaderNodeTexBrick'); br.offset = 0.0
    br.inputs['Scale'].default_value = 1.0 / 1.2; br.inputs['Mortar Size'].default_value = 0.004
    br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    br.inputs['Color1'].default_value = (0.62, 0.61, 0.59, 1); br.inputs['Color2'].default_value = (0.58, 0.575, 0.56, 1)
    br.inputs['Mortar'].default_value = (0.32, 0.32, 0.31, 1)
    ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 140.0
    mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.12
    ln.new(tc.outputs['Object'], br.inputs['Vector']); ln.new(tc.outputs['Object'], ns.inputs['Vector'])
    ln.new(br.outputs['Color'], mx.inputs['A']); ln.new(ns.outputs['Color'], mx.inputs['B'])
    ln.new(mx.outputs['Result'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.12
    return m


def terminal(coll, lanes=True):
    floor_m = terrazzo()
    C.plane('floor', 60, 40, (0, 2, 0), floor_m, coll)
    wall_m = gloss('term_wall', (0.78, 0.79, 0.8), rough=0.6)
    C.box('wall_back', (60, 0.3, 7.0), (0, 14.0, 3.5), wall_m, coll)
    C.box('wall_left', (0.3, 40, 7.0), (-18, 2, 3.5), wall_m, coll)
    C.box('wall_right', (0.3, 40, 7.0), (18, 2, 3.5), wall_m, coll)
    C.box('wall_front', (60, 0.3, 7.0), (0, -12, 3.5), wall_m, coll)
    # big glass façade in the back wall (sky HDRI shows through)
    glass = C.mat('term_glass', (0.8, 0.9, 1.0), rough=0.02)
    try:
        bs = glass.node_tree.nodes['Principled BSDF']; bs.inputs['Transmission Weight'].default_value = 1.0
    except Exception:
        pass
    cut = C.box('win_cut', (34, 1.0, 4.6), (0, 14.0, 3.1), None, coll); cut.hide_render = True; cut.hide_viewport = True
    bo = bpy.data.objects['wall_back'].modifiers.new('win', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'
    C.box('win_glass', (34, 0.04, 4.6), (0, 14.0, 3.1), glass, coll)
    frm = gloss('win_frame', (0.15, 0.16, 0.18), rough=0.35, metal=0.6)
    for i in range(18):
        C.box('mull%d' % i, (0.12, 0.2, 4.6), (-17 + i * 2.0, 13.9, 3.1), frm, coll)
    C.box('transom', (34, 0.2, 0.12), (0, 13.9, 3.1), frm, coll)
    # ceiling with long light strips
    C.box('ceiling', (60, 40, 0.2), (0, 2, 6.0), gloss('ceil', (0.85, 0.85, 0.86), rough=0.8), coll)
    lm = emit_mat('strip_m', (1.0, 0.97, 0.92), 6.0)
    for k in range(7):
        C.box('strip%d' % k, (24, 0.16, 0.04), (0, -8 + k * 3.2, 5.88), lm, coll)
    # pillars
    pm = gloss('pillar', (0.86, 0.86, 0.87), rough=0.35)
    for x in (-9, 9):
        for y in (-6, 6):
            C.cyl('pil_%d_%d' % (x, y), 0.45, 6.0, (x, y, 3.0), pm, coll, verts=32)
    # overhead departures board (emissive, generic)
    C.box('board', (3.6, 0.15, 1.1), (-6, 12.8, 4.4), gloss('board_c', (0.03, 0.03, 0.04), rough=0.4), coll)
    C.plane('board_s', 3.4, 0.95, (-6, 12.72, 4.4), emit_mat('board_e', (0.25, 0.55, 1.0), 2.0), coll, rot=(math.pi / 2, 0, 0))
    # signage strip above checkpoint
    C.box('sign', (5.0, 0.12, 0.5), (0, 3.2, 3.6), gloss('sign_c', (0.05, 0.12, 0.35), rough=0.4), coll)
    t = C.text3d('sign_t', 'SECURITY CHECK', (0, 3.13, 3.6), size=0.26, m=emit_mat('sign_e', (1, 1, 1), 3.0), coll=coll)
    t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    # stanchions (queue)
    stan(coll)
    if lanes:
        for k, y in enumerate((4.2, 8.4)):
            xray_machine(coll, 'lane%d' % k, loc=(0.0, y, 0.0), curtains=False)


def stan(coll):
    pm = gloss('stan_m', (0.75, 0.75, 0.78), rough=0.2, metal=1.0)
    tape = gloss('stan_tape', (0.05, 0.12, 0.45), rough=0.6)
    posts = [(-8.0 + 1.6 * i, -2.2) for i in range(4)] + [(-8.0 + 1.6 * i, -3.6) for i in range(4)]
    for i, (x, y) in enumerate(posts):
        C.cyl('stp%d' % i, 0.03, 0.95, (x, y, 0.475), pm, coll, verts=12)
        C.cyl('stb%d' % i, 0.17, 0.03, (x, y, 0.015), pm, coll, verts=24)
    for row in (0, 4):
        for i in range(3):
            x0, y0 = posts[row + i]; x1, _ = posts[row + i + 1]
            C.box('tape%d_%d' % (row, i), (x1 - x0, 0.01, 0.05), ((x0 + x1) / 2, y0, 0.9), tape, coll)


# ------------------------------------------------------------------ X-ray machine + conveyors
def xray_machine(coll, name='xr', loc=(0, 0, 0), curtains=True):
    ox, oy, oz = loc
    body_m = gloss(name + '_body', (0.86, 0.87, 0.88), rough=0.35)
    dark = gloss(name + '_dark', (0.06, 0.06, 0.07), rough=0.5)
    blue = gloss(name + '_blue', (0.05, 0.22, 0.6), rough=0.35)
    body = C.box(name + '_body', (2.2, 1.2, 1.25), (ox, oy, oz + 0.35 + 0.625), body_m, coll, bevel=0.04)
    tun = C.box(name + '_tcut', (2.6, 0.74, 0.52), (ox, oy, oz + BELT_Z + 0.26), None, coll); tun.hide_render = True; tun.hide_viewport = True
    bo = body.modifiers.new('tun', 'BOOLEAN'); bo.object = tun; bo.operation = 'DIFFERENCE'
    C.box(name + '_tin', (2.18, 0.72, 0.5), (ox, oy, oz + BELT_Z + 0.26), dark, coll)           # dark tunnel liner
    bpy.data.objects[name + '_tin'].scale = (1, 1, 1)
    for sx in (-1, 1):                                                                           # blue side stripes
        C.box(name + '_str%d' % sx, (2.21, 0.02, 0.08), (ox, oy + sx * 0.605, oz + 1.45), blue, coll)
    C.box(name + '_base', (2.0, 1.0, 0.35), (ox, oy, oz + 0.175), dark, coll)
    # top status lamp
    C.cyl(name + '_lamp_b', 0.05, 0.08, (ox + 0.8, oy - 0.4, oz + 1.64), dark, coll, verts=16)
    lamp = C.cyl(name + '_lamp', 0.045, 0.1, (ox + 0.8, oy - 0.4, oz + 1.73), emit_mat(name + '_lampm', (0.1, 1.0, 0.2), 4.0), coll, verts=16)
    # label
    t = C.text3d(name + '_lbl', 'X-RAY', (ox - 0.55, oy - 0.61, oz + 1.25), size=0.12, m=blue, coll=coll)
    t.data.align_x = 'CENTER'
    # entry belt
    belt = gloss(name + '_belt', (0.03, 0.03, 0.035), rough=0.75)
    frame = gloss(name + '_frame', (0.55, 0.56, 0.58), rough=0.3, metal=0.8)
    C.box(name + '_inbelt', (2.4, 0.66, 0.04), (ox - 2.3, oy, oz + BELT_Z - 0.02), belt, coll)
    for sy in (-1, 1):
        C.box(name + '_inside%d' % sy, (2.4, 0.05, 0.14), (ox - 2.3, oy + sy * 0.36, oz + BELT_Z - 0.03), frame, coll)
    C.box(name + '_inbase', (2.3, 0.6, BELT_Z - 0.1), (ox - 2.3, oy, oz + (BELT_Z - 0.1) / 2), dark, coll)
    C.box(name + '_bin', (2.4, 0.66, 0.02), (ox + 0.0, oy, oz + BELT_Z - 0.02), belt, coll)             # belt through machine
    # exit rollers
    for i in range(18):
        C.cyl(name + '_rol%d' % i, 0.03, 0.64, (ox + 1.2 + i * 0.12, oy, oz + BELT_Z - 0.03), frame, coll, verts=12, rot=(math.pi / 2, 0, 0))
    for sy in (-1, 1):
        C.box(name + '_outside%d' % sy, (2.2, 0.05, 0.12), (ox + 2.25, oy + sy * 0.36, oz + BELT_Z - 0.02), frame, coll)
    for x in (1.3, 3.2):
        for sy in (-1, 1):
            C.cyl(name + '_leg%.1f%d' % (x, sy), 0.025, BELT_Z - 0.05, (ox + x, oy + sy * 0.3, oz + (BELT_Z - 0.05) / 2), frame, coll, verts=8)
    strips = []
    if curtains:
        cm = gloss(name + '_curt', (0.12, 0.12, 0.13), rough=0.55)
        for side in (-1, 1):
            for k in range(8):
                y = oy - 0.315 + k * 0.09
                piv = bpy.data.objects.new('%s_cp%d_%d' % (name, side, k), None); coll.objects.link(piv)
                piv.location = (ox + side * 1.12, y, oz + BELT_Z + 0.5)
                st = C.box('%s_cs%d_%d' % (name, side, k), (0.008, 0.085, 0.5), (0, 0, -0.25), cm, coll)
                st.parent = piv
                strips.append((piv, side))
    return dict(lamp=lamp, strips=strips)


def curtain_flap(strips, side, f0, dur=18, amp=35):
    """Strips on one side swing (pivot about the top edge, around Y) as a bag pushes through."""
    for piv, sd in strips:
        if sd != side:
            continue
        for f, a in ((f0 - 1, 0), (f0 + 4, amp), (f0 + dur * 0.6, amp * 0.8), (f0 + dur, -8), (f0 + dur + 8, 0)):
            piv.rotation_euler = (0, math.radians(a * side * -1), 0); piv.keyframe_insert('rotation_euler', frame=int(f))


def lamp_strobe(lamp, f0, f1, period=8, col=(1.0, 0.05, 0.03), e=12.0):
    m = lamp.active_material; bs = m.node_tree.nodes['Principled BSDF']
    st = bs.inputs['Emission Strength']
    if f0 > 1:          # keep the green status lamp until the alarm starts
        bs.inputs['Emission Color'].keyframe_insert('default_value', frame=f0 - 1)
        st.keyframe_insert('default_value', frame=f0 - 1)
    bs.inputs['Emission Color'].default_value = col + (1,); bs.inputs['Base Color'].default_value = col + (1,)
    bs.inputs['Emission Color'].keyframe_insert('default_value', frame=f0)
    for f in range(f0, f1 + 1, period // 2):
        on = ((f - f0) // (period // 2)) % 2 == 0
        st.default_value = e if on else 0.3
        st.keyframe_insert('default_value', frame=f)
    fc = m.node_tree.animation_data.action
    try:
        set_interp(m.node_tree, 'CONSTANT')
    except Exception:
        pass


# ------------------------------------------------------------------ screener desk
def seq_mat(name, seq, n, f0=1, strength=1.0, still=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    for x in list(nd):
        if x.type == 'BSDF_PRINCIPLED':
            nd.remove(x)
    out = nd['Material Output']
    tx = nd.new('ShaderNodeTexImage')
    if still:
        tx.image = bpy.data.images.load(still, check_existing=True)
    else:
        img = bpy.data.images.load(SCR + seq + '/0001.png', check_existing=False)
        img.source = 'SEQUENCE'; tx.image = img
        tx.image_user.frame_duration = n; tx.image_user.frame_start = f0; tx.image_user.frame_offset = 0
        tx.image_user.use_auto_refresh = True; tx.image_user.use_cyclic = False
    em = nd.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    ln.new(tx.outputs['Color'], em.inputs['Color']); ln.new(em.outputs['Emission'], out.inputs['Surface'])
    return m


def desk(coll, seq='normal', n=60, f0=1):
    wood = gloss('desk_top', (0.55, 0.56, 0.58), rough=0.4)
    dark = gloss('desk_dark', (0.08, 0.08, 0.09), rough=0.45)
    C.box('desk', (1.3, 0.7, 0.04), (0.25, -1.48, 0.74), wood, coll, bevel=0.01)
    for x in (-0.35, 0.85):
        C.box('desk_leg%.2f' % x, (0.04, 0.62, 0.72), (x, -1.48, 0.36), dark, coll)
    # monitor
    C.box('mon_body', (0.58, 0.04, 0.37), (MON.x, MON.y + 0.025, MON.z), dark, coll, bevel=0.01)
    scr = C.plane('mon_screen', 0.53, 0.32, (MON.x, MON.y - 0.002, MON.z), seq_mat('scr_m', seq, n, f0), coll, rot=(math.pi / 2, 0, 0))
    C.box('mon_neck', (0.05, 0.04, 0.2), (MON.x, MON.y + 0.06, 0.86), dark, coll)
    C.box('mon_foot', (0.25, 0.18, 0.015), (MON.x, MON.y + 0.03, 0.765), dark, coll)
    # screen glow onto the operator's face
    C.area('mon_glow', (MON.x, MON.y - 0.05, MON.z), 0.5, 6.0, color=(0.85, 0.9, 1.0), target=(MON.x, MON.y - 1.0, 1.15), size_y=0.3)
    # keyboard
    C.box('kbd', (0.44, 0.15, 0.02), (0.2, -1.6, 0.77), dark, coll, bevel=0.004)
    km = gloss('keys', (0.18, 0.18, 0.2), rough=0.6)
    for r in range(4):
        C.box('keys%d' % r, (0.4, 0.025, 0.008), (0.2, -1.66 + r * 0.035, 0.785), km, coll)
    # button console + red THREAT mushroom button
    C.box('btn_box', (0.2, 0.16, 0.05), (BTN.x, BTN.y, 0.785), dark, coll, bevel=0.008)
    C.cyl('btn_ring', 0.045, 0.012, (BTN.x, BTN.y, 0.815), gloss('btn_ring_m', (0.85, 0.75, 0.1), rough=0.3), coll, verts=32)
    btn = C.cyl('btn', 0.035, 0.03, (BTN.x, BTN.y, 0.835), emit_mat('btn_m', (1.0, 0.03, 0.02), 0.5), coll, verts=32)
    # chair
    cm = gloss('chair_m', (0.06, 0.06, 0.07), rough=0.6)
    C.box('chair_seat', (0.5, 0.48, 0.07), (0.2, -2.12, 0.47), cm, coll, bevel=0.02)
    C.box('chair_back', (0.46, 0.06, 0.55), (0.2, -2.38, 0.82), cm, coll, bevel=0.02)
    C.cyl('chair_post', 0.03, 0.42, (0.2, -2.12, 0.22), gloss('chair_p', (0.6, 0.6, 0.62), metal=1, rough=0.3), coll, verts=12)
    return dict(screen=scr, btn=btn)


def press(btn, f, depth=0.012):
    z0 = btn.location.z
    for ff, z in ((f - 2, z0), (f, z0 - depth), (f + 6, z0 - depth), (f + 10, z0)):
        btn.location.z = z; btn.keyframe_insert('location', frame=ff)


# ------------------------------------------------------------------ bags
def suitcase(name, coll, col=(0.55, 0.06, 0.08), loc=(0, 0, 0), yaw=0.0, flat=True):
    """Hard-shell spinner suitcase. flat=True lies on the belt (long axis along X)."""
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    m = gloss(name + '_m', col, rough=0.3)
    dk = gloss(name + '_dk', (0.04, 0.04, 0.045), rough=0.5)
    L, Wd, T = 0.62, 0.42, 0.25
    parts = [C.box(name + '_shell', (L, Wd, T), (0, 0, T / 2), m, coll, bevel=0.05)]
    for k in range(4):                                     # ribs
        parts.append(C.box(name + '_rib%d' % k, (0.02, Wd * 0.9, 0.008), (-0.21 + k * 0.14, 0, T + 0.002), m, coll, bevel=0.003))
    parts.append(C.box(name + '_zip', (L * 1.005, Wd * 1.005, 0.012), (0, 0, T / 2), dk, coll))
    parts.append(C.box(name + '_hnd', (0.03, 0.16, 0.03), (L / 2 + 0.01, 0, T / 2), dk, coll, bevel=0.01))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(C.cyl(name + '_wh%d%d' % (sx, sy), 0.025, 0.03, (sx * (L / 2 - 0.04), sy * (Wd / 2 - 0.04), -0.01), dk, coll, verts=12))
    for p in parts:
        p.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(yaw))
    return root


def backpack(name, coll, col=(0.05, 0.12, 0.35), loc=(0, 0, 0), yaw=0.0):
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    m = gloss(name + '_m', col, rough=0.7)
    parts = [C.box(name + '_b', (0.42, 0.3, 0.16), (0, 0, 0.08), m, coll, bevel=0.06),
             C.box(name + '_p', (0.22, 0.24, 0.06), (0.05, 0, 0.17), m, coll, bevel=0.03)]
    for p in parts:
        p.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(yaw))
    return root


def tray(name, coll, loc):
    m = gloss(name + '_m', (0.35, 0.37, 0.4), rough=0.5)
    return C.box(name, (0.6, 0.42, 0.1), loc, m, coll, bevel=0.03)


def move(obj, f0, f1, p0, p1, ease=True):
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / max(1, f1 - f0)
        if ease:
            u = u * u * (3 - 2 * u)
        obj.location = Vector(p0).lerp(Vector(p1), u); obj.keyframe_insert('location', frame=f)


# ------------------------------------------------------------------ hologram
def icon_mat(name, png, strength=3.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    for x in list(nd):
        if x.type == 'BSDF_PRINCIPLED':
            nd.remove(x)
    out = nd['Material Output']
    tx = nd.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(png, check_existing=True)
    tx.image.alpha_mode = 'STRAIGHT'
    em = nd.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    tr = nd.new('ShaderNodeBsdfTransparent'); mx = nd.new('ShaderNodeMixShader')
    vis = nd.new('ShaderNodeValue'); vis.name = 'vis'; vis.outputs[0].default_value = 1.0
    mul = nd.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    ln.new(tx.outputs['Color'], em.inputs['Color'])
    ln.new(tx.outputs['Alpha'], mul.inputs[0]); ln.new(vis.outputs[0], mul.inputs[1])
    ln.new(mul.outputs[0], mx.inputs['Fac']); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs['Surface'])
    return m


def hologram(coll, center=(0.0, 0.0, 2.95), cols=8, rows=4, tile=0.36, gap=0.06, f_in=1, stagger=3, red_at=None):
    """Floating grid of threat-image tiles above the machine + a light cone from the machine top.
    red_at=(col,row): that tile is the red gun (returned separately so it can fly)."""
    names = ['gun', 'knife', 'bomb', 'scissors', 'grenade', 'blade', 'bullet', 'lighter']
    rnd = random.Random(5)
    tiles = []; red = None
    W_ = cols * tile + (cols - 1) * gap; H_ = rows * tile + (rows - 1) * gap
    for r in range(rows):
        for c in range(cols):
            nm = 'gun_red' if red_at == (c, r) else rnd.choice(names)
            m = icon_mat('ico_%d_%d' % (c, r), ICO + nm + '.png', 7.0 if nm == 'gun_red' else 4.5)
            x = center[0] - W_ / 2 + tile / 2 + c * (tile + gap)
            z = center[2] + H_ / 2 - tile / 2 - r * (tile + gap)
            p = C.plane('tile_%d_%d' % (c, r), tile, tile, (x, center[1], z), m, coll, rot=(math.pi / 2, 0, 0))
            v = m.node_tree.nodes['vis']; fi = f_in + (r * cols + c) * stagger // 2
            for f, a in ((fi - 1, 0.0), (fi + 4, 1.0)):
                v.outputs[0].default_value = a; v.outputs[0].keyframe_insert('default_value', frame=f)
            tiles.append(p)
            if red_at == (c, r):
                red = p
    # cone of light from the machine top up to the grid
    zb = center[2] - H_ / 2
    cone = C.cyl('holo_cone', 0.18, zb - 1.62, (center[0], center[1], (zb + 1.62) / 2), None, coll, verts=48, r2=W_ / 2)
    cm = bpy.data.materials.new('cone_m'); cm.use_nodes = True
    nd, ln = cm.node_tree.nodes, cm.node_tree.links
    for x in list(nd):
        if x.type == 'BSDF_PRINCIPLED':
            nd.remove(x)
    em = nd.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.3, 0.7, 1.0, 1); em.inputs['Strength'].default_value = 1.5
    tr = nd.new('ShaderNodeBsdfTransparent'); mx = nd.new('ShaderNodeMixShader')
    lw = nd.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.4
    mul = nd.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.35
    ln.new(lw.outputs['Facing'], mul.inputs[0]); ln.new(mul.outputs[0], mx.inputs['Fac'])
    ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2]); ln.new(mx.outputs[0], nd['Material Output'].inputs['Surface'])
    cone.data.materials.append(cm)
    cone.scale = (1.0, 0.35, 1.0)
    C.point('holo_l', (center[0], center[1] - 0.6, center[2]), 120, color=(0.35, 0.7, 1.0), radius=0.8)
    return dict(tiles=tiles, red=red, cone=cone)


# ------------------------------------------------------------------ people
def officer(coll, name='officer', clip='m_sit_table_idle_neutral_01', f_len=200, xy=(0.2, -2.02), yaw=180.0, z=-0.2):
    """Screener: light-blue uniform shirt, dark trousers ('guest' cast texture)."""
    ch = rb.Char('guest', coll, name=name)
    ch.place(1, xy, yaw_deg=yaw, z=z)
    ch.play(clip, 1, f_len + 10, blend=1)
    ch.blinks(1, f_len)
    return ch


def passenger(coll, role, name, xy, yaw, clip='m_idle_neutral_01', f_len=200, offset=0):
    ch = person(coll, role, name, xy, yaw, clip=clip, f_len=f_len, offset=offset)
    ch.blinks(1, f_len, seed=hash(name) % 97)
    return ch


def lights(coll, k=1.0):
    """Bright, even terminal light: big soft areas under the ceiling + window daylight."""
    for i, (x, y) in enumerate(((-4, -3), (0, -3), (4, -3), (-4, 2), (0, 2), (4, 2), (-2, 7), (3, 7))):
        C.area('ceil_a%d' % i, (x, y, 5.6), 3.0, 260 * k, color=(1.0, 0.97, 0.92), target=(x, y, 0))
    kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky', strength=0.9, rot=200)
