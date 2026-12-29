"""Explainer shots inside the ATM (x-ray look).
X1 reveal + parts | X2 chip read | X3 PIN encrypted | X6 cassettes + pick | X7 double-note sensor
python3 atm_xray.py -- shot=X1 [probe]"""
from atm_lib import *
import json
from bpy_extras.object_utils import world_to_camera_view
A = parse_args()
SHOT = A.get('shot', 'X1')
s = setup(res=0.6, spp=int(A.get('spp', 12)), exp=-0.2, sky=False, frame_end=200)
s.render.motion_blur_shutter = 0.4; s.render.use_motion_blur = True
C.color_world((0.008, 0.014, 0.03), 1.0)
coll = C.collection('XR')
CY = (0.1, 0.75, 1.0)


def emat(name, col, st=6.0):
    return emit_mat(name, col, st)


def ghost_mat(name='ghost', col=(0.25, 0.7, 1.0), edge=2.0, body=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    for n in list(nd):
        nd.remove(n)
    out = nd.new('ShaderNodeOutputMaterial')
    lw = nd.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    em = nd.new('ShaderNodeEmission'); em.inputs['Color'].default_value = col + (1,); em.inputs['Strength'].default_value = edge
    tr = nd.new('ShaderNodeBsdfTransparent')
    pw = nd.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
    ln.new(lw.outputs['Facing'], pw.inputs[0])
    mp = nd.new('ShaderNodeMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = 0.5; mp.inputs[2].default_value = body
    ln.new(pw.outputs[0], mp.inputs[0])
    mx = nd.new('ShaderNodeMixShader')
    ln.new(mp.outputs[0], mx.inputs['Fac']); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs['Surface'])
    return m


# ---------------- stage: dark floor with glowing grid
grid = bpy.data.materials.new('grid'); grid.use_nodes = True
nd, ln = grid.node_tree.nodes, grid.node_tree.links
p = nd['Principled BSDF']; p.inputs['Base Color'].default_value = (0.01, 0.015, 0.025, 1); p.inputs['Roughness'].default_value = 0.35
br = nd.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 8.0; br.inputs['Mortar Size'].default_value = 0.01
br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (0, 0, 0, 1); br.inputs['Mortar'].default_value = (0.1, 0.5, 1.0, 1)
br.offset = 0.0; br.squash = 1.0
tc = nd.new('ShaderNodeTexCoord'); ln.new(tc.outputs['Object'], br.inputs['Vector'])
ln.new(br.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.2
C.plane('floor', 30, 30, (0, 0, 0), grid, coll)

# ---------------- ATM shell as ghost
a = atm(coll, 'atm', (0, 0, 0), screens=False)
gm = ghost_mat()
for o in a['objs']:
    if o.type == 'MESH':
        for i in range(len(o.material_slots)):
            o.material_slots[i].material = gm
a['cardslot'].data.materials[0] = emat('slot_glow', (0.1, 1.0, 0.35), 4)
a['shutter'].hide_render = True
R = a['root']; bpy.context.view_layer.update()
W = lambda raw: R.matrix_world @ Vector(raw)     # raw glb coords -> world
CARD_SLOT = W((0.80, 0.62, 3.22)); KEYPAD = W((0.78, -0.01, 3.24)); CASH = W((1.06, 0, 2.805))

# ---------------- parts (world coords, ATM centre at origin, front +X)
metal = C.mat('pmetal', (0.6, 0.62, 0.66), rough=0.3, metal=1.0)
dark = C.mat('pdark', (0.05, 0.055, 0.06), rough=0.4)
pcb = C.mat('pcb', (0.02, 0.32, 0.12), rough=0.35, coat=0.6)
gold = C.mat('gold', (0.95, 0.72, 0.3), rough=0.2, metal=1.0)
steel = C.mat('safe_steel', (0.32, 0.34, 0.37), rough=0.35, metal=1.0)
LBL = {}
# computer
pc = C.box('pc', (0.32, 0.36, 0.22), (-0.12, -0.05, 1.38), dark, coll, bevel=0.01)
C.box('pc_board', (0.26, 0.30, 0.01), (-0.12, -0.05, 1.495), pcb, coll)
C.box('cpu', (0.07, 0.07, 0.015), (-0.12, -0.05, 1.505), metal, coll)
for i in range(4):
    C.box('ram%d' % i, (0.012, 0.13, 0.03), (-0.2 + i * 0.022, -0.12, 1.515), C.mat('ram', (0.05, 0.2, 0.08), rough=0.3), coll)
led_pc = C.box('pc_led', (0.01, 0.02, 0.01), (0.04, 0.1, 1.38), emat('pcled', (0.1, 1, 0.3), 8), coll)
LBL['COMPUTER'] = Vector((-0.12, -0.05, 1.55))
# card reader behind the card slot
crd = C.box('reader', (0.26, 0.12, 0.06), (CARD_SLOT.x - 0.15, CARD_SLOT.y, CARD_SLOT.z - 0.01), ghost_mat('ghost_reader', (1.0, 0.8, 0.3), edge=1.4), coll)
for i in range(3):
    C.cyl('roll%d' % i, 0.012, 0.1, (CARD_SLOT.x - 0.06 - i * 0.07, CARD_SLOT.y, CARD_SLOT.z + 0.018), dark, coll, verts=12, rot=(math.pi / 2, 0, 0))
pins = [C.box('pin%d' % i, (0.006, 0.006, 0.01), (CARD_SLOT.x - 0.13 + (i % 4) * 0.008, CARD_SLOT.y - 0.012 + (i // 4) * 0.012, CARD_SLOT.z + 0.012), gold, coll) for i in range(8)]
LBL['CARD READER'] = CARD_SLOT + Vector((-0.12, 0.0, 0.06))
# encrypting PIN pad box behind keypad
epp = C.box('epp', (0.1, 0.16, 0.08), (KEYPAD.x - 0.08, KEYPAD.y, KEYPAD.z - 0.02), C.mat('epp', (0.6, 0.5, 0.1), rough=0.3, metal=0.8), coll, bevel=0.005)
LBL['PIN PAD'] = KEYPAD + Vector((-0.08, 0, 0.07))
# safe (lower cabinet) with 4 cassettes
SZ0, SZ1 = 0.06, 0.86
for nm, sz, lc in [('safe_b', (0.03, 0.62, SZ1 - SZ0), (-0.3, 0, (SZ0 + SZ1) / 2)), ('safe_t', (0.62, 0.62, 0.03), (0.0, 0, SZ1)),
                   ('safe_l', (0.62, 0.03, SZ1 - SZ0), (0, -0.3, (SZ0 + SZ1) / 2)), ('safe_r', (0.62, 0.03, SZ1 - SZ0), (0, 0.3, (SZ0 + SZ1) / 2))]:
    C.box(nm, sz, lc, ghost_mat('ghost_safe', (1.0, 0.55, 0.1), edge=1.6), coll)
cass = []
cm = ghost_mat('ghost_cass', (0.3, 1.0, 0.6), edge=1.5, body=0.04)
nm_ = img_mat('note', TX + 'note500.png', rough=0.6)
for i in range(4):
    z = 0.12 + i * 0.18
    cbox = C.box('cass%d' % i, (0.44, 0.22, 0.14), (-0.06, 0, z), cm, coll)
    stk = C.box('cstack%d' % i, (0.32, 0.15, 0.09), (-0.06, 0, z), nm_, coll)
    stk.scale = (1, 1, 1)
    cass.append(cbox)
LBL['CASH CASSETTES'] = Vector((-0.06, 0, 0.45))
LBL['TIJORI (SAFE)'] = Vector((0.0, 0, 0.9))
# dispenser path: rollers from top cassette to cash slot
belt = C.mat('belt', (0.03, 0.03, 0.03), rough=0.6)
for i in range(6):
    C.cyl('droll%d' % i, 0.014, 0.2, (0.22, 0, 0.72 + i * 0.05), metal, coll, verts=12, rot=(math.pi / 2, 0, 0))
LBL['DISPENSER'] = Vector((0.24, 0, 0.88))
# network cable from PC out of the back
cab_m = emat('cable_core', (0.05, 0.5, 1.0), 1.5)


def tube(name, pts, r=0.008, m=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, q in enumerate(pts):
        sp.points[i].co = (q[0], q[1], q[2], 1)
    o = C.new_obj(name, cu, coll); o.data.materials.append(m or cab_m)
    return o


P_CARD = [CARD_SLOT + Vector((-0.28, 0, 0)), Vector((0.0, 0.2, 1.2)), Vector((-0.05, 0.12, 1.3)), Vector((0.0, 0.05, 1.38))]
P_PIN = [KEYPAD + Vector((-0.13, 0, -0.02)), Vector((0.0, 0.0, 1.2)), Vector((0.0, -0.02, 1.33)), Vector((0.03, -0.05, 1.38))]
P_NET = [Vector((-0.28, -0.05, 1.38)), Vector((-0.36, -0.05, 1.38)), Vector((-0.6, -0.05, 1.2)), Vector((-1.2, -0.05, 0.02)), Vector((-4, -0.05, 0.02))]
tube('cab_card', P_CARD); tube('cab_pin', P_PIN); tube('cab_net', P_NET, r=0.012)


def along(pts, u):
    L = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]; T = sum(L); d = u * T
    for i, l in enumerate(L):
        if d <= l or i == len(L) - 1:
            return pts[i].lerp(pts[i + 1], min(1, d / max(l, 1e-6)))
        d -= l


def pulses(name, pts, f0, f1, n=6, gap=4, col=CY, r=0.012, st=30):
    m = emat(name + '_m', col, st)
    for j in range(n):
        o = C.sphere('%s%d' % (name, j), r, pts[0], m, coll)
        a0 = f0 + j * gap
        for f in range(a0, a0 + (f1 - f0) + 1, 2):
            u = (f - a0) / max(1, f1 - f0)
            o.location = along(pts, smooth(u) * 0.3 + u * 0.7); o.keyframe_insert('location', frame=f)
        C.vis(o, [(a0, a0 + f1 - f0)])


# key lights
C.point('in_hi', (0.15, 0.0, 1.25), 12, (0.8, 0.9, 1.0), radius=0.05)
C.point('in_lo', (0.2, 0.0, 0.5), 14, (1.0, 0.9, 0.75), radius=0.05)
C.area('xk', (2.0, -1.5, 2.6), 2.0, 260, (0.8, 0.9, 1.0), target=(0, 0, 1.0))
C.area('xr', (-1.5, 1.8, 2.0), 1.5, 160, (0.3, 0.6, 1.0), target=(0, 0, 1.0))
C.area('xf', (1.5, 1.5, 0.5), 1.0, 80, (1.0, 0.8, 0.6), target=(0, 0, 0.6))
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'AREA':
        o.visible_camera = False; o.visible_glossy = False

cam = C.camera('cam', lens=30); s.camera = cam
s.render.resolution_x, s.render.resolution_y = 1080, 1920
LABELS = {}


def track_labels(names, f0, n, path):
    """project label anchors to screen space for the compositor"""
    out = {}
    for f in range(f0, f0 + n):
        s.frame_set(f)
        out[f - f0 + 1] = {k: tuple(world_to_camera_view(s, cam, LBL[k]))[:2] for k in names}
    json.dump(out, open(path, 'w'))


if SHOT == 'X1':
    # parts light up one by one while the camera arcs around
    for i, nm in enumerate(['pc', 'reader', 'epp', 'cass0', 'cass1', 'cass2', 'cass3']):
        pass
    path_cam(cam, 1, 120, lambda u: (1.6 * math.cos(math.radians(-40 + 60 * smooth(u))), 1.6 * math.sin(math.radians(-40 + 60 * smooth(u))), 1.5 - 0.25 * u),
             lambda u: (0, 0, 0.88), step=4)
    cam.data.lens = 31
    pulses('netp', P_NET[::-1], 20, 80, n=8, gap=8, r=0.014)
    track_labels(['COMPUTER', 'CARD READER', 'PIN PAD', 'TIJORI (SAFE)', 'CASH CASSETTES'], 1, 120, ATM + '/renders/labels_X1.json')
    render_shot(s, cam, 'X1', 120, A)
elif SHOT == 'X2':
    # card slides into the reader, pins touch the chip, data pulses run to the computer
    cdx = card('xcard', coll); cdx.rotation_euler = (0, 0, 0)
    for f, dx in ((1, 0.12), (24, -0.1), (90, -0.1)):
        cdx.location = CARD_SLOT + Vector((dx, 0, 0.004)); cdx.keyframe_insert('location', frame=f)
    for pn in pins:
        z = pn.location.z
        for f, dz in ((26, 0.004), (30, -0.004)):
            pn.location.z = z + dz; pn.keyframe_insert('location', frame=f)
    chip_glow = C.point('chip_glow', CARD_SLOT + Vector((-0.12, 0, 0.04)), 0, (1, 0.8, 0.3), radius=0.02)
    for f, e in ((28, 0), (32, 3), (60, 1.5), (90, 0.8)):
        chip_glow.data.energy = e; chip_glow.data.keyframe_insert('energy', frame=f)
    pulses('cardp', P_CARD, 34, 70, n=10, gap=4, col=(1.0, 0.8, 0.25), r=0.008, st=40)
    for o in a['objs']:
        o.hide_render = True
    a['cardslot'].hide_render = True
    path_cam(cam, 1, 90, lambda u: CARD_SLOT + Vector((0.13 - 0.02 * u, 0.09 - 0.03 * u, 0.11 + 0.04 * smooth(u))), lambda u: CARD_SLOT + Vector((-0.05 - 0.12 * smooth(u), -0.005, 0.0 + 0.08 * smooth(u))), step=3)
    cam.data.lens = 26
    LBL['CHIP'] = CARD_SLOT + Vector((-0.12, 0, 0.0))
    track_labels(['CHIP', 'COMPUTER'], 1, 90, ATM + '/renders/labels_X2.json')
    render_shot(s, cam, 'X2', 90, A)
elif SHOT == 'X3':
    # 4 key presses -> glowing dots into the PIN-pad box -> lock closes -> scrambled code flies to the computer
    keys = []
    km = C.mat('xkey', (0.75, 0.76, 0.78), rough=0.3, metal=0.6)
    kc = KEYPAD + Vector((0.03, 0, 0))
    for r_ in range(4):
        for c_ in range(3):
            kk = C.box('xk%d%d' % (r_, c_), (0.01, 0.022, 0.016), kc + Vector((0, (c_ - 1) * 0.028, (1.5 - r_) * 0.022)), km, coll)
            keys.append(kk)
    press = [keys[1], keys[6], keys[3], keys[8]]
    for i, kk in enumerate(press):
        f = 12 + i * 12
        x = kk.location.x
        for ff, dx in ((f - 2, 0), (f, -0.004), (f + 3, 0)):
            kk.location.x = x + dx; kk.keyframe_insert('location', frame=ff)
        dot = C.sphere('pdot%d' % i, 0.006, kk.location, emat('pdot', CY, 40), coll)
        for ff, pp in ((f, kk.location + Vector((0.01, 0, 0))), (f + 4, kk.location + Vector((0.03, 0, 0.02))), (f + 14, epp.location + Vector((0.02, 0, 0)))):
            dot.location = pp; dot.keyframe_insert('location', frame=ff)
        C.vis(dot, [(f, f + 14)])
    # padlock on the EPP box
    lk = C.collection('LOCK', coll)
    lock = target('lock', epp.location + Vector((0.0, 0, 0.09)), coll)
    body = C.box('lock_body', (0.03, 0.07, 0.05), (0, 0, 0), C.mat('lockg', (1.0, 0.75, 0.2), rough=0.25, metal=1.0, emit=(1, 0.6, 0.1), emit_strength=0.4), coll, bevel=0.006)
    body.parent = lock
    sh = bpy.data.curves.new('shackle', 'CURVE'); sh.dimensions = '3D'; sh.bevel_depth = 0.006
    spn = sh.splines.new('POLY'); pts = [(0, -0.022, 0.0), (0, -0.022, 0.035)] + [(0, 0.022 * math.cos(math.pi - t * math.pi / 8), 0.035 + 0.022 * math.sin(t * math.pi / 8)) for t in range(1, 8)] + [(0, 0.022, 0.035), (0, 0.022, 0.0)]
    spn.points.add(len(pts) - 1)
    for i, q in enumerate(pts):
        spn.points[i].co = q + (1,)
    sho = C.new_obj('shackle', sh, coll); sho.data.materials.append(metal); sho.parent = lock; sho.location = (0, 0, 0.02)
    for f, z in ((1, 0.045), (60, 0.045), (66, 0.02)):
        sho.location.z = z; sho.keyframe_insert('location', frame=f)
    C.vis(lock, [(4, 150)])
    lock.scale = (0.01, 0.01, 0.01); lock.keyframe_insert('scale', frame=4); lock.scale = (1, 1, 1); lock.keyframe_insert('scale', frame=12)
    # scrambled code
    code = '7F3A·9C1E·B04D'
    txt = C.text3d('code', code, epp.location + Vector((0.0, 0, 0.17)), size=0.035, m=emat('codem', (0.2, 1.0, 0.5), 8), coll=coll, rot=(math.pi / 2, 0, math.pi / 2), extrude=0.002, font=FONT_B)
    for f, sc in ((70, 0.01), (78, 1.0)):
        txt.scale = (sc, sc, sc); txt.keyframe_insert('scale', frame=f)
    for f, pp in ((80, txt.location.copy()), (110, Vector((-0.02, -0.03, 1.47))), (130, Vector((-0.12, -0.05, 1.52)))):
        txt.location = pp; txt.keyframe_insert('location', frame=f)
    for f, sc in ((118, 1.0), (130, 0.2)):
        txt.scale = (sc, sc, sc); txt.keyframe_insert('scale', frame=f)
    C.vis(txt, [(70, 131)])
    pulses('pinp', P_PIN, 96, 128, n=8, gap=3, col=(0.2, 1.0, 0.5), r=0.007, st=40)
    path_cam(cam, 1, 150, lambda u: KEYPAD + Vector((0.42 - 0.12 * smooth(u), -0.28 + 0.38 * smooth(u), 0.16 + 0.12 * smooth(u))),
             lambda u: KEYPAD + Vector((-0.02 - 0.1 * smooth(u), 0.0, 0.05 + 0.08 * smooth(u))), step=3)
    cam.data.lens = 30
    render_shot(s, cam, 'X3', 150, A)
elif SHOT == 'X6':
    # pick module: suction arm lifts the top note of the top cassette onto the rollers, 3 notes in a row
    top = cass[3]; tz = top.location.z
    arm_m = C.mat('arm', (0.85, 0.35, 0.05), rough=0.35, metal=0.3)
    armp = target('armp', (0.12, 0, tz + 0.2), coll)
    rod = C.box('rod', (0.02, 0.02, 0.18), (0, 0, 0.09), arm_m, coll); rod.parent = armp
    cup = C.cyl('cup', 0.02, 0.015, (0, 0, -0.005), C.mat('cup', (0.1, 0.1, 0.1), rough=0.5), coll, verts=16); cup.parent = armp
    for k in range(3):
        f = 10 + k * 40
        nt = note('pn%d' % k, coll); nt.location = (-0.06, 0, tz + 0.08)
        for ff, pos, rot in ((f, (-0.06, 0, tz + 0.08), 0), (f + 10, (-0.06, 0, tz + 0.16), 0), (f + 20, (0.16, 0, tz + 0.2), 60),
                             (f + 30, (0.22, 0, tz + 0.4), 90), (f + 38, CASH + Vector((0.0, 0, 0)), 90)):
            nt.location = pos; nt.rotation_euler = (0, -math.radians(rot), 0)
            nt.keyframe_insert('location', frame=ff); nt.keyframe_insert('rotation_euler', frame=ff)
        C.vis(nt, [(f, f + 38)])
        for ff, pos in ((f - 6, (0.12, 0, tz + 0.2)), (f, (-0.06, 0, tz + 0.1)), (f + 10, (-0.06, 0, tz + 0.18)), (f + 20, (0.14, 0, tz + 0.22)), (f + 28, (0.12, 0, tz + 0.2))):
            armp.location = pos; armp.keyframe_insert('location', frame=ff)
    LBL['PICK ARM'] = Vector((0.0, 0, tz + 0.3))
    path_cam(cam, 1, 150, lambda u: (0.62 - 0.05 * u, 0.62 - 0.08 * u, tz + 0.3 + 0.05 * u), lambda u: (0.06, 0, tz + 0.15 + 0.06 * u), step=3)
    cam.data.lens = 36
    track_labels(['PICK ARM', 'CASH CASSETTES'], 1, 150, ATM + '/renders/labels_X6.json')
    render_shot(s, cam, 'X6', 150, A)
elif SHOT == 'X7':
    # stand-alone belt (outside the ATM, enlarged): sensor gate checks thickness, double notes go to REJECT
    for o in list(coll.objects):
        if o.name != 'floor':
            o.hide_render = True
    bz = 0.6
    C.box('belt', (1.6, 0.2, 0.02), (0, 0, bz), belt, coll)
    for i in range(9):
        C.cyl('br%d' % i, 0.018, 0.22, (-0.8 + i * 0.2, 0, bz - 0.01), metal, coll, verts=16, rot=(math.pi / 2, 0, 0))
    gate = C.mat('gate', (0.3, 0.32, 0.36), rough=0.3, metal=0.8)
    for sy in (1, -1):
        C.box('gpost%d' % sy, (0.05, 0.03, 0.2), (0, sy * 0.13, bz + 0.1), gate, coll)
    C.box('gtop', (0.08, 0.29, 0.04), (0, 0, bz + 0.2), gate, coll)
    las = C.box('laser', (0.004, 0.24, 0.004), (0, 0, bz + 0.05), emat('las', (1, 0.1, 0.05), 20), coll)
    led = C.sphere('gled', 0.015, (0.04, 0, bz + 0.225), emat('gled_g', (0.1, 1, 0.3), 0), coll)
    lm = led.data.materials[0].node_tree.nodes['Principled BSDF']
    bin_m = C.mat('bin', (0.6, 0.08, 0.05), rough=0.4)
    C.box('rbin', (0.3, 0.3, 0.25), (0.55, 0.32, 0.12), bin_m, coll)
    t = C.text3d('rtxt', 'REJECT', (0.55, 0.32 - 0.155, 0.16), size=0.06, m=emat('rt', (1, 1, 1), 3), coll=coll, rot=(math.pi / 2, 0, 0), extrude=0.003, font=FONT_B)
    flap = C.box('flap', (0.25, 0.18, 0.01), (0.5, 0, bz + 0.012), gate, coll)
    # notes: single, single, DOUBLE
    seq = [(1, False), (36, False), (72, True)]
    for i, (f0, dbl) in enumerate(seq):
        layers = 2 if dbl else 1
        for L in range(layers):
            nt = note('bn%d_%d' % (i, L), coll); nt.rotation_euler = (0, 0, 0)
            nt.scale = (2.2, 2.2, 2.2)
            for ff, x in ((f0, -0.9), (f0 + 30, 0.35)):
                nt.location = (x + L * 0.02, 0.0 + L * 0.01, bz + 0.02 + L * 0.004); nt.keyframe_insert('location', frame=ff)
            if dbl:
                for ff, pos in ((f0 + 30, (0.35 + L * 0.02, 0.01 * L, bz + 0.02)), (f0 + 40, (0.55, 0.3, bz - 0.1)), (f0 + 48, (0.55, 0.32, 0.22 + L * 0.01))):
                    nt.location = pos; nt.keyframe_insert('location', frame=ff)
            else:
                nt.keyframe_insert('location', frame=f0 + 30)
                nt.location = (0.9, 0, bz + 0.02); nt.keyframe_insert('location', frame=f0 + 42)
            set_interp(nt, 'LINEAR')
            C.vis(nt, [(f0, f0 + (60 if dbl else 42))])
    # sensor flashes: green for singles (~f15, f51), red for the double (~f87)
    lm.inputs['Emission Strength'].default_value = 0; lm.inputs['Emission Strength'].keyframe_insert('default_value', frame=1)
    for fc, col in ((15, (0.1, 1, 0.3)), (51, (0.1, 1, 0.3)), (87, (1, 0.05, 0.03))):
        lm.inputs['Emission Color'].default_value = col + (1,); lm.inputs['Emission Color'].keyframe_insert('default_value', frame=fc - 1)
        for ff, v in ((fc - 1, 0), (fc, 30), (fc + 8, 30), (fc + 10, 0)):
            lm.inputs['Emission Strength'].default_value = v; lm.inputs['Emission Strength'].keyframe_insert('default_value', frame=ff)
    alarm = C.point('alarm', (0.1, -0.3, bz + 0.4), 0, (1, 0.1, 0.05), radius=0.1)
    for ff, e in ((86, 0), (88, 60), (96, 60), (100, 0)):
        alarm.data.energy = e; alarm.data.keyframe_insert('energy', frame=ff)
    for ff, r in ((98, 0), (101, -35), (112, -35), (116, 0)):
        flap.rotation_euler = (math.radians(r), 0, 0); flap.keyframe_insert('rotation_euler', frame=ff)
    LBL['SENSOR'] = Vector((0, 0, bz + 0.26)); LBL['REJECT BIN'] = Vector((0.55, 0.32, 0.3))
    path_cam(cam, 1, 120, lambda u: (0.30 + 0.2 * u, -0.72 + 0.05 * u, bz + 0.42), lambda u: (0.12 + 0.2 * u, 0.08, bz - 0.02), step=4)
    cam.data.lens = 24
    track_labels(['SENSOR', 'REJECT BIN'], 1, 120, ATM + '/renders/labels_X7.json')
    render_shot(s, cam, 'X7', 120, A)
