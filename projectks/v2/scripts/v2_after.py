"""Khan Sir accident v2: aftermath / ambulance / police at dawn / sunrise (dramatised reconstruction, generic people).
mode=night : s09 wreck close (steam, hazards, flickering lamp, slowly spinning wheel, sand), s10a injured passenger on
             the divider holding the right side of his face, s10b driver hurt + passers-by run in, s10c phone '112',
             s12 ambulance arrives through fog.
mode=dawn  : s16 police at the scene (cones, torch, skid marks measured with a tape, photo of the truck).
mode=sunrise: s17 empty foggy highway at sunrise.
No gore: injury shown only by a hand over the eye."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
from ks2lib import *
import rb

A = C.args()
MODE = A.get('mode', 'night')
C.reset()
s = C.setup_render(res_scale=0.6667, samples=10, frame_start=1, frame_end=400)
s.render.motion_blur_shutter = 0.45
s.cycles.volume_bounces = 0
coll = C.collection('SET')
if MODE == 'night':
    hdri_world('rogland_clear_night', 0.02, rot=200)
    s.view_settings.exposure = float(A.get('exp', -0.2))
    FOGV = fog_world(s.world, density=float(A.get('fog', 0.03)), color=(0.55, 0.57, 0.6), anis=0.45)
elif MODE == 'dawn':
    C.sky_world(sun_elev=-0.5, sun_rot=95, strength=float(A.get('sky', 0.9)))
    s.view_settings.exposure = float(A.get('exp', 0.6))
    FOGV = fog_box('fogbox', coll, (0, 0, 15), (260, 140, 30), density=float(A.get('fog', 0.02)), color=(0.85, 0.85, 0.9), anis=0.5)
else:
    C.sky_world(sun_elev=3.0, sun_rot=float(A.get('sunrot', 95)), strength=float(A.get('sky', 0.8)))
    s.view_settings.exposure = float(A.get('exp', 0.2))
    FOGV = fog_box('fogbox', coll, (0, 0, 15), (300, 140, 30), density=float(A.get('fog', 0.02)), color=(1.0, 0.9, 0.78), anis=0.6)
    sun = bpy.data.lights.new('sunrise_sun', 'SUN'); sun.energy = 2.5; sun.color = (1.0, 0.72, 0.45); sun.angle = math.radians(2)
    so = C.new_obj('sunrise_sun', sun, coll); so.rotation_euler = (math.radians(87), 0, math.radians(95 + 180))
highway(coll, length=420, x0=-270, lamps=(-225, 135, 45), trees=True)
side_lamp(coll, 6)
if MODE == 'dawn':
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'POINT' and o.data.energy > 1000:
            o.data.energy *= 0.25
if MODE == 'sunrise':
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type in ('POINT', 'SPOT', 'AREA'):
            o.data.energy = 0.0
LANE = 1.9
divider(coll, -30, 30, y=-3.95, h=0.42)
fx = C.collection('FX')
pc = C.collection('PEOPLE')

# ------------------------------------------------------------------ wreck (rest positions from the drive sim)
if MODE != 'sunrise':
    car = fortuner('suv', C.collection('CAR'))
    tr = sand_truck('truck', C.collection('TRUCK'))
    R = car['root']; T = tr['root']
    R.location = (-1.80, 1.34, 0.01); R.rotation_euler = (0, 0, math.radians(-12))
    T.location = (4.22, LANE, 0)
    crumple2_static(car, 0.61, seed=5)
    car['beams'][1].data.energy = 0
    car['head'][1].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
    br = car['beams'][0]; br.rotation_euler.x += 0.08
    hm = car['head'][-1].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    rnd = random.Random(3)
    f = 1
    while f < 400:                       # damaged lamp flickers
        on = rnd.random() > 0.25
        e = 1300 if on else rnd.choice((0, 150))
        br.data.energy = e; br.data.keyframe_insert('energy', frame=f)
        hm.default_value = 22 if on else 1; hm.keyframe_insert('default_value', frame=f)
        f += rnd.choice((2, 3, 5, 9, 14))
    for fc in C.fcurves(br.data) + C.fcurves(car['head'][-1].node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    if MODE == 'dawn':
        br.data.energy = 0
    # cracked windscreen, deflated airbags visible through the glass
    png = crack_png(V2 + '/assets/crack.png')
    crk = crack_mat('ws_crack_m', png, f_on=None, cx=0.62, cy=0.40, strength=1.0)
    crk.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.3
    windscreen_overlay(car, C.collection('CAR'), crk)
    bag_m = C.mat('airbag_m', (0.92, 0.92, 0.9), rough=0.8, sheen=0.3)
    for nm, loc in (('bag_d', (0.18, -0.42, 1.18)), ('bag_p', (0.45, 0.42, 1.15))):
        b = C.sphere(nm, 0.28, loc, bag_m, C.collection('CAR'), scale=(0.25, 0.9, 0.7), seg=16, rings=10); b.parent = R
    # hazards (both vehicles)
    amber = emit_mat('hazard', (1.0, 0.45, 0.02), 0.0)
    an = amber.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for j in range(0, 400, 20):
        an.default_value = 22.0; an.keyframe_insert('default_value', frame=j + 1)
        an.default_value = 0.0; an.keyframe_insert('default_value', frame=j + 11)
    for fc in C.fcurves(amber.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    hz_l = []
    for nm, loc in (('hz_fl', (2.05, 0.88, 1.0)), ('hz_fr', (2.05, -0.88, 1.0)), ('hz_rl', (-2.40, 0.72, 1.18)), ('hz_rr', (-2.40, -0.72, 1.18))):
        hz = C.box(nm, (0.06, 0.08, 0.05), loc, amber, C.collection('CAR')); hz.parent = R
    for nm, loc in (('thz_l', (-4.15, 1.1, 1.0)), ('thz_r', (-4.15, -1.1, 1.0))):
        hz = C.box(nm, (0.05, 0.12, 0.08), loc, amber, C.collection('TRUCK')); hz.parent = T
    hzl = C.point('hz_light', (-2.6, 0, 1.2), 0.0, color=(1.0, 0.45, 0.05), radius=0.1); hzl.parent = R
    for j in range(0, 400, 20):
        hzl.data.energy = 60; hzl.data.keyframe_insert('energy', frame=j + 1)
        hzl.data.energy = 0; hzl.data.keyframe_insert('energy', frame=j + 11)
    for fc in C.fcurves(hzl.data):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    # front-left wheel turned and still spinning down slowly
    wfl = [w for w in car['wheels'] if w.location.x > 0 and w.location.y > 0][0]
    wfl.rotation_mode = 'XYZ'
    for f_, a_ in ((1, 0.0), (75, 2.2), (150, 3.0), (400, 3.3)):
        wfl.rotation_euler = (0, a_, math.radians(18)); wfl.keyframe_insert('rotation_euler', frame=f_)
    # spilled sand, glass, chips, headlight bits
    mound('sand_m1', fx, (0.1, LANE - 0.1, 0.0), 1.4, 1.2, 0.16, seed=2)
    mound('sand_m2', fx, (0.9, LANE + 0.8, 0.0), 0.9, 0.7, 0.08, seed=3)
    mound('sand_m3', fx, (-0.6, LANE - 1.0, 0.0), 0.8, 0.6, 0.05, seed=4)
    bon = mound('sand_bonnet', fx, (1.5, 0.0, 1.10), 0.45, 0.6, 0.07, seed=5, nx=16, ny=12); bon.parent = R
    sh = scatter_shards('glass_road', fx, (0.2, 1.0), 2.6, 1.8, n=1600, seed=5, size=0.010)
    hb = scatter_shards('hl_road', fx, (0.6, 0.8), 1.2, 0.9, n=90, seed=6, size=0.016)
    hb.data.materials.clear(); hb.data.materials.append(C.mat('hl_glass2', (0.9, 0.92, 0.95), rough=0.05, coat=1))
    if MODE == 'night':
        steam_grey('steam', fx, (-1.80 + 1.30 * math.cos(math.radians(-12)), 1.34 + 1.30 * math.sin(math.radians(-12)), 1.12),
                   size=(1.4, 1.6, 2.4), density=float(A.get('steam', 0.75)), speed=0.5)
    # skid marks: brake start ~10.4 m before the hit, curving right (swerve)
    skid_m = C.mat('skid_m', (0.015, 0.015, 0.015), rough=0.6, alpha=0.75)
    for k_, side in enumerate((-0.80, 0.80)):
        pts = []
        for q in range(25):
            u = q / 24.0
            x = -13.2 + u * (12.0)
            y = 1.9 - 0.38 * (u ** 2) + side
            pts.append((x, y))
        bm = bmesh.new(); prev = None
        for (x, y) in pts:
            a = bm.verts.new((x, y - 0.11, 0.006)); b = bm.verts.new((x, y + 0.11, 0.006))
            if prev:
                bm.faces.new((prev[0], prev[1], b, a))
            prev = (a, b)
        me = bpy.data.meshes.new('skid%d' % k_); bm.to_mesh(me); bm.free()
        so_ = C.new_obj('skid%d' % k_, me, fx); so_.data.materials.append(skid_m)

# ------------------------------------------------------------------ people (night)
P = {}


def arms(ch, f, prefix, defaults, ramp=10, hold=None):
    rots = {}
    for bone, key in (('R UpperArm', 'ua'), ('R Forearm', 'fa'), ('L UpperArm', 'ual'), ('L Forearm', 'fal'), ('Head', 'hd'), ('Spine', 'sp'),
                      ('R Hand', 'ha'), ('L Hand', 'hal')):
        v = A.get(prefix + key, defaults.get(key))
        if v is not None:
            rots[bone] = tuple(float(x) for x in v.split(',')) if isinstance(v, str) else v
    rb.pose_add(ch, f, rots, ramp=ramp, hold=hold)


if MODE == 'night':
    # injured passenger (generic stand-in, plain light shirt, no cap) sitting on the divider, hand over the right eye
    ks = rb.Char('guest', pc, name='ksx'); P['ks'] = ks
    ks.place(1, (-0.6, -4.02), 180, z=float(A.get('ksz', -0.26)))
    ks.play('m_sit_chair_idle_neutral_01', 1, 400)
    arms(ks, 12, 'ks_', dict(ua='-50,0,15', fa='0,0,-115', hd='18,0,-8', sp='12,0,0'), ramp=10, hold=400)
    # driver: standing against the SUV's right side, holding his right forearm
    dv = rb.Char('byst2', pc, name='drv2'); P['dv'] = dv
    dv.place(1, (-2.9, 0.02), 15)
    dv.play('m_idle_nervous_01', 1, 400)
    arms(dv, 12, 'dv_', dict(ua='-10,0,0', fa='0,0,-50', ual='-30,0,-50', fal='0,0,-80', sp='-6,0,0', hd='14,0,0'), ramp=10, hold=400)
    # passers-by run in along the shoulder (one from ahead), then stop
    p1 = rb.Char('judge', pc, name='p1'); P['p1'] = p1
    p1.place(1, (-24.0, 5.8), None)
    p1.play('m_idle_look_around_01', 1, 70)
    p1.walk([(-15.0, 5.2), (-5.5, 3.3)], 70, clip='m_run_fast_01', blend=6)
    p1.play('m_idle_look_around_02', p1.t, 400 - p1.t, blend=8)
    p2 = rb.Char('jeweller', pc, name='p2'); P['p2'] = p2
    p2.place(1, (-27.0, 6.6), None)
    p2.play('m_idle_neutral_01', 1, 50)
    p2.walk([(-16.0, 6.0), (-6.8, 4.4)], 50, clip='m_run_fast_01', blend=6)
    t_arr = p2.t
    p2.play('m_idle_neutral_02', p2.t, 400 - p2.t, blend=8)
    arms(p2, t_arr + 6, 'p2_', dict(ua='-35,0,5', fa='0,0,-60', hd='25,0,0'), ramp=8, hold=400)
    p3 = rb.Char('employee', pc, name='p3'); P['p3'] = p3
    p3.place(1, (16.0, 6.2), None)
    p3.play('m_idle_neutral_01', 1, 95)
    p3.walk([(9.0, 5.4), (3.5, 4.2)], 95, clip='m_run_fast_01', blend=6)
    p3.play('m_idle_look_around_01', p3.t, 400 - p3.t, blend=8)
    # phone with '112' on screen
    from PIL import Image, ImageDraw, ImageFont
    scr = V2 + '/assets/phone112.png'
    im = Image.new('RGB', (360, 720), (12, 14, 20)); d = ImageDraw.Draw(im)
    fB = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 150)
    fS = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 38)
    d.text((180, 190), 'Calling…', font=fS, fill=(190, 200, 210), anchor='mm')
    d.text((180, 330), '112', font=fB, fill=(255, 255, 255), anchor='mm')
    d.text((180, 450), 'Emergency', font=fS, fill=(255, 90, 80), anchor='mm')
    d.ellipse((140, 560, 220, 640), fill=(220, 40, 40))
    im.save(scr)
    ph = C.box('p2_phone', (0.075, 0.009, 0.155), (0, 0, 0), C.mat('phone', (0.02, 0.02, 0.02), rough=0.3), pc, bevel=0.006)
    sm = bpy.data.materials.new('phone_scr'); sm.use_nodes = True
    nd_, ln_ = sm.node_tree.nodes, sm.node_tree.links
    tx = nd_.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(scr)
    em_ = nd_.new('ShaderNodeEmission'); em_.inputs['Strength'].default_value = 2.5
    ln_.new(tx.outputs['Color'], em_.inputs['Color']); ln_.new(em_.outputs['Emission'], nd_['Material Output'].inputs['Surface'])
    scr_o = C.plane('p2_screen', 0.068, 0.145, (0, -0.0048, 0), sm, pc, rot=(math.pi / 2, 0, 0)); scr_o.parent = ph
    hold_off = tuple(float(v) for v in A.get('ph_off', '0.0,0.05,-0.03').split(','))
    hold_rot = tuple(float(v) for v in A.get('ph_rot', '90,0,0').split(','))
    rb.hold(p2, ph, 'R', offset=hold_off, rot=hold_rot)
    lt = C.spot('p2_glow', (0, 0, 0), (0, -1, 0), 1.5, size_deg=90, color=(0.8, 0.85, 1.0)); lt.parent = ph; lt.location = (0, -0.05, 0)
    # torch in p1's hand
    tl_ = bpy.data.lights.new('p1_torch', 'SPOT'); tl_.energy = 50; tl_.spot_size = math.radians(30); tl_.spot_blend = 0.5
    to = C.new_obj('p1_torch', tl_, pc)
    rb.hold(p1, to, 'R', offset=(0.0, 0.06, -0.02), rot=(0, 180, 0))
    for ch in P.values():
        rb.finalize(ch)
    # ambulance arrives through the fog (frames 220-320), lights flashing
    amb = ambulance('amb', C.collection('AMB'))
    drive(amb['root'], amb['wheels'], 0.36, [(220, -95.0, LANE + 0.6, 0), (300, -14.0, LANE + 0.8, 0), (318, -11.0, LANE + 0.8, 0)])
    flash_lightbar(amb, 200, 400, period=10)
    amb['root'].location = (-95.0, LANE + 0.6, 0); amb['root'].keyframe_insert('location', frame=1)
    for pl, col in amb['lights']:
        pl.data.energy = 0.0; pl.data.keyframe_insert('energy', frame=1); pl.data.keyframe_insert('energy', frame=199)
    for sg, m, col in amb['segs']:
        inp = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        inp.default_value = 0.4; inp.keyframe_insert('default_value', frame=1); inp.keyframe_insert('default_value', frame=199)
    for fc in [fc for pl, col in amb['lights'] for fc in C.fcurves(pl.data)]:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'

# ------------------------------------------------------------------ dawn: police
if MODE == 'dawn':
    car['beams'][0].data.energy = 0
    pol = fortuner('pol', C.collection('POL'), color=(0.93, 0.93, 0.92))
    pol['root'].location = (-22.0, LANE + 2.6, 0.01); pol['root'].rotation_euler = (0, 0, math.radians(6))
    blue = paint('pol_blue', (0.05, 0.15, 0.55), rough=0.35, coat=0.6)
    for s_ in (-1, 1):
        st_ = C.box('pol_stripe%d' % s_, (4.0, 0.012, 0.12), (-0.1, s_ * 0.945, 0.80), blue, C.collection('POL')); st_.parent = pol['root']
        t_ = C.text3d('pol_txt%d' % s_, 'POLICE', (-0.5, s_ * 0.952, 1.0), size=0.24, m=blue, coll=C.collection('POL'),
                      rot=(math.pi / 2, 0, 0 if s_ < 0 else math.pi), extrude=0.002, font=FONT_B); t_.parent = pol['root']
    lb = dict(segs=[], lights=[])
    for i in range(4):
        col = (1.0, 0.03, 0.02) if i % 2 == 0 else (0.05, 0.25, 1.0)
        m = C.mat('pol_lb%d' % i, col, rough=0.2, emit=col, emit_strength=0.0)
        sg = C.box('pol_lbs%d' % i, (0.25, 0.22, 0.1), (-0.5, -0.36 + i * 0.24, 1.93), m, C.collection('POL'), bevel=0.02); sg.parent = pol['root']
        lb['segs'].append((sg, m, col))
    for nm, y, col in (('r', 0.4, (1.0, 0.05, 0.03)), ('b', -0.4, (0.1, 0.3, 1.0))):
        pl_ = C.point('pol_pl' + nm, (0, 0, 0), 0.0, color=col, radius=0.15); pl_.parent = pol['root']; pl_.location = (-0.5, y, 2.15)
        lb['lights'].append((pl_, col))
    flash_lightbar(lb, 1, 200, period=14)
    for pl_, col_ in lb['lights']:
        for fc in C.fcurves(pl_.data):
            for kp in fc.keyframe_points:
                kp.co[1] *= 0.25
    for b_ in pol['beams']:
        b_.data.energy = 700
    cone_o = C.mat('cone_o', (1.0, 0.35, 0.02), rough=0.5); cone_w = C.mat('cone_w', (0.95, 0.95, 0.95), rough=0.4, emit=(1, 1, 1), emit_strength=0.2)
    for j, (x, y) in enumerate(((-6.0, 0.6), (-7.0, 2.0), (-8.0, 3.4), (8.5, 1.0), (10.0, 2.4), (-15.5, 1.4), (-17.0, 2.6))):
        C.cyl('cone%d' % j, 0.16, 0.7, (x, y, 0.35), cone_o, fx, verts=16, r2=0.03)
        C.cyl('coneb%d' % j, 0.13, 0.12, (x, y, 0.38), cone_w, fx, verts=16, r2=0.11)
        C.box('conebase%d' % j, (0.42, 0.42, 0.04), (x, y, 0.02), cone_o, fx)
    # measuring tape: reel at the start of the skid, yellow tape pulled along the left skid line
    tape_m = C.mat('tape_m', (0.95, 0.8, 0.05), rough=0.4)
    C.cyl('tape_reel', 0.07, 0.05, (-13.3, 1.9 + 0.8, 0.04), C.mat('reel', (0.9, 0.2, 0.05), rough=0.5), fx, verts=16)
    tape = C.box('tape', (1.0, 0.025, 0.003), (-13.3, 1.9 + 0.8 + 0.05, 0.008), tape_m, fx)
    o1 = rb.Char('narayan', pc, name='off1'); o2 = rb.Char('cop2', pc, name='off2')
    # officer 1 walks slowly along the skid marks pulling the tape
    o1.place(1, (-12.8, 1.9 + 1.25), None)
    o1.play('m_idle_look_around_01', 1, 8)
    o1.walk([(-4.0, 1.9 + 0.75)], 8, clip='m_walk_slow_01', blend=6)
    o1.play('m_idle_look_around_02', o1.t, 200 - o1.t, blend=8)
    arms(o1, 14, 'o1_', dict(ua='-30,0,0', fa='0,0,-20', hd='20,0,0'), ramp=8, hold=200)
    # tape end follows officer 1's hand
    hand_e = rb.bone_empty(o1, 'Bip01 R Hand', 'o1_hand')
    tape.data.vertices.foreach_get
    for f_ in range(1, 201, 2):
        s.frame_set(f_)
        hp = hand_e.matrix_world.translation
        x0 = -13.3; L = max(0.05, hp.x - x0)
        tape.location = (x0 + L / 2, 1.9 + 0.8 + 0.05 + (hp.y - (1.9 + 0.85)) / 2, 0.008)
        tape.scale = (L, 1, 1); tape.rotation_euler = (0, 0, math.atan2(hp.y - (1.9 + 0.85), L) * 0.5)
        tape.keyframe_insert('location', frame=f_); tape.keyframe_insert('scale', frame=f_); tape.keyframe_insert('rotation_euler', frame=f_)
    # officer 2 photographs the truck's rear (camera raised to the face)
    o2.place(1, (-1.0, 4.6), 205)
    o2.play('m_idle_neutral_01', 1, 200)
    arms(o2, 10, 'o2_', dict(ua='-70,0,20', fa='0,0,-95', ual='-70,0,-20', fal='0,0,-95', hd='5,0,0'), ramp=10, hold=200)
    cam_o = C.box('o2_camera', (0.12, 0.07, 0.08), (0, 0, 0), C.mat('camb', (0.03, 0.03, 0.03), rough=0.4), pc, bevel=0.01)
    rb.hold(o2, cam_o, 'R', offset=(0.0, 0.05, -0.03), rot=(0, 0, 0))
    flash = C.point('o2_flash', (0, 0, 0), 0.0, color=(1, 1, 1), radius=0.03); flash.parent = cam_o; flash.location = (0, -0.1, 0.05)
    for ff in (70, 135):
        for df, e in ((-1, 0), (0, 4000), (2, 0)):
            flash.data.energy = e; flash.data.keyframe_insert('energy', frame=ff + df)
    # officer 1 torch (dawn is still dim)
    tl_ = bpy.data.lights.new('off1_torch', 'SPOT'); tl_.energy = 50; tl_.spot_size = math.radians(30); tl_.spot_blend = 0.5
    to = C.new_obj('off1_torch', tl_, pc)
    rb.hold(o1, to, 'L', offset=(0.0, 0.06, -0.02), rot=(0, 180, 0))
    for ch in (o1, o2):
        rb.finalize(ch)

# ------------------------------------------------------------------ cameras
cams = {}
if MODE == 'night':
    c = C.camera('s09', lens=28); cams['s09'] = c
    C.cam_path(c, [(1, (2.4, -1.3, 0.65), (0.0, 0.7, 0.85)), (75, (1.9, -0.95, 0.7), (0.1, 0.7, 0.9))], kind='inout', handheld=0.003, seed=3)
    c = C.camera('s10a', lens=40); cams['s10a'] = c
    C.cam_path(c, [(100, (0.9, -1.6, 0.95), (-0.6, -3.7, 0.95)), (145, (0.6, -1.95, 0.95), (-0.6, -3.7, 0.95))], kind='inout', handheld=0.004, seed=4)
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 2.8; c.data.dof.focus_distance = 2.6
    c = C.camera('s10b', lens=26); cams['s10b'] = c
    C.cam_path(c, [(146, (4.2, -2.6, 1.4), (-5.0, 3.0, 1.0)), (200, (3.6, -2.3, 1.35), (-5.0, 3.4, 1.0))], kind='inout', handheld=0.005, seed=5)
    c = C.camera('s10c', lens=50); cams['s10c'] = c
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 2.0; c.data.dof.focus_distance = 0.45
    c = C.camera('s12', lens=24); cams['s12'] = c
    C.cam_path(c, [(220, (-1.0, 4.4, 0.6), (-25.0, 2.6, 1.2)), (310, (-1.6, 4.0, 0.7), (-12.0, 2.4, 1.3))], kind='inout', handheld=0.004, seed=6)
elif MODE == 'dawn':
    c = C.camera('s16', lens=26); cams['s16'] = c
    C.cam_path(c, [(1, (-15.5, 5.6, 1.5), (-7.0, 2.4, 0.7)), (120, (-12.0, 5.4, 1.6), (-2.0, 2.4, 0.9))], kind='inout', handheld=0.004, seed=7)
else:
    c = C.camera('s17', lens=24); cams['s17'] = c
    C.cam_path(c, [(1, (-30.0, 0.5, 2.2), (60.0, -1.0, 3.5)), (90, (-24.0, 0.3, 2.6), (60.0, -1.0, 4.2))], kind='inout', handheld=0.002, seed=8)
for c_ in cams.values():
    unwrap_rot(c_)

# phone insert: camera follows the phone (over p2's shoulder)
if MODE == 'night':
    c = cams['s10c']
    for f_ in range(203, 228):
        s.frame_set(f_)
        M = ph.matrix_world
        p_ = M @ Vector((0.05, -0.38, 0.12)); tg = M.translation
        c.location = p_; c.rotation_euler = look_euler(p_, tg, c.rotation_euler.copy())
        c.keyframe_insert('location', frame=f_); c.keyframe_insert('rotation_euler', frame=f_)

if 'diag' in A:
    s.render.resolution_percentage = 35; s.cycles.samples = 8
    dc = C.camera('diag', lens=35)
    targets = dict(night=[('ks', (-0.6, -4.0, 0.8), 160), ('dv', (-2.9, -0.1, 1.1), 160), ('p2', None, 215)],
                   dawn=[('o1', None, 100), ('o2', (-1.0, 4.6, 1.3), 100)]).get(MODE, [])
    for nm, tgt, ff in targets:
        s.frame_set(ff)
        ch = P.get(nm) if nm in P else (o1 if nm == 'o1' else o2)
        tp = ch.arm.matrix_world.translation if tgt is None else Vector(tgt)
        hp = Vector((tp.x, tp.y, 1.0))
        fwd = Vector((math.sin(ch.root.rotation_euler.z), -math.cos(ch.root.rotation_euler.z), 0))   # facing (-y rotated)
        p_ = hp + fwd * 2.2 + Vector((0.8, 0, 0.3))
        dc.location = p_; dc.rotation_euler = look_euler(p_, hp)
        s.camera = dc; s.render.filepath = V2 + '/qc/adiag_%s%s.jpg' % (nm, A.get('dtag', ''))
        bpy.ops.render.render(write_still=True)
    raise SystemExit

SEG = dict(night=[('s09', 1, 45), ('s10a', 100, 135), ('s10b', 146, 181), ('s10c', 205, 224), ('s12', 292, 318)],
           dawn=[('s16', 1, 120)], sunrise=[('s17', 1, 90)])[MODE]
only = A.get('only')
if 'probe' in A:
    s.render.resolution_percentage = 30; s.cycles.samples = 8
else:
    s.render.resolution_percentage = int(float(A.get('res', 0.6667)) * 100); s.cycles.samples = int(A.get('spp', 10))
for name, f0, f1 in SEG:
    if only and name not in only.split(','):
        continue
    s.camera = cams[name]
    d = os.path.join(A.get('out', OUT2), ('probe_' if 'probe' in A else '') + name)
    os.makedirs(d, exist_ok=True)
    frames = list(range(f0, f1 + 1))
    if 'probe' in A:
        frames = [frames[int(len(frames) * q)] for q in (0.1, 0.5, 0.9)]
    for n_, f in enumerate(frames):
        pth = os.path.join(d, '%04d.jpg' % (n_ + 1))
        if os.path.exists(pth):
            continue
        s.frame_set(f)
        s.render.filepath = pth
        bpy.ops.render.render(write_still=True)
print('DONE')
