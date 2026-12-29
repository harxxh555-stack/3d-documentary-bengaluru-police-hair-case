"""Chinakuri mine blast explainer shots.  usage: python3 coal_shots.py -- shot=K1A [probe] [spp=..] [res=..]"""
import sys
sys.path.insert(0, '/home/user/projectcoal/scripts')
from coal_lib import *

A = parse_args()
SHOT = A.get('shot', 'K5')
NF = dict(K1A=75, K1B=100, K2=80, K3=210, K4=200, K5=150, K6A=80, K6B=70, K7=200, K8=150, K9A=45, K9B=96,
          K10A=90, K10B=90, K10C=75, K11A=130, K11B=110, K12=240, TH=60)
_ovr = P + '/renders/spp_override'
if os.path.exists(_ovr) and 'probe' not in A and SHOT != 'TH':
    A['spp'] = open(_ovr).read().strip()
F = NF[SHOT]
_st = P + '/renders/step2'
if os.path.exists(_st) and 'probe' not in A and SHOT in open(_st).read().split():
    A['step'] = 2
UNDER0 = SHOT in ('K3', 'K5', 'K6A', 'K6B', 'K7', 'K9B', 'K10B', 'K10C', 'K12', 'TH')
s = setup(res=float(A.get('res', 1.0 if SHOT == 'TH' else 0.6)), spp=int(A.get('spp', 10)) if SHOT != 'TH' else 40, frame_end=F, exp=float(A.get('exp', 1.0 if UNDER0 else 0.8)))
coll = bpy.context.scene.collection
UNDER = SHOT in ('K3', 'K5', 'K6A', 'K6B', 'K7', 'K9B', 'K10B', 'K10C', 'K12', 'TH')
SURF = SHOT in ('K1A', 'K2', 'K10A', 'K11A', 'K11B')


def cam_new(lens=30, dof=None, fstop=2.8):
    c = C.camera('Cam', lens=lens, dof_obj=dof, fstop=fstop)
    c.data.clip_start = 0.02; c.data.clip_end = 900
    return c


def fin(chars):
    for ch in chars:
        rb.finalize(ch)


# ------------------------------------------------------------------ surface base
if SURF:
    kslib.hdri_world('qwantani_night_puresky', strength=0.15, rot=40)
    yard(coll)
    # shaft collar hole in the yard + concrete collar
    cut = C.cyl('collar_cut', 3.0, 3.0, (0, 0, 0), None, coll, verts=48); cut.hide_render = True; cut.hide_viewport = True
    bo = bpy.data.objects['yard'].modifiers.new('hole', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'
    C.cyl('collar', 3.6, 0.5, (0, 0, 0.15), concrete_mat('collar_m', (0.5, 0.48, 0.45)), coll, verts=48, r2=None)
    C.cyl('collar_in', 3.0, 0.6, (0, 0, 0.15), C.mat('collar_dark', (0.01, 0.01, 0.01), rough=0.9), coll, verts=48)
    wheels = headframe(coll, 0, 0, h=24.0)
    gate(coll, loc=(0.0, -22.0))
    C.sun(energy=0.05, rot=(40, 0, 210), color=(0.55, 0.65, 1.0), angle=3.0)

if UNDER:
    style = 'timber' if SHOT == 'K3' else 'steel'
    GL = dict(K3=40.0, K5=26.0, K6A=26.0, K6B=26.0, K7=40.0, K9B=50.0, K10B=40.0, K10C=36.0, K12=24.0, TH=50.0)[SHOT]
    G = gallery(coll, L=GL, style=style, lamp_e=0.0 if SHOT == 'K3' else 60.0)
    C.point('amb_fill', (0.0, GL * 0.4, 2.9), 8 if SHOT != 'K3' else 2, color=(0.6, 0.7, 1.0), radius=1.0)
    if SHOT in ('K5', 'K6A', 'K6B', 'K7'):      # battery work light standing near the face
        wl = C.cyl('worklight_pole', 0.02, 1.6, (1.75, GL - 3.6, 0.8), C.mat('wl_pole', (0.1, 0.1, 0.1), rough=0.4, metal=0.7), coll, verts=8)
        C.box('worklight_head', (0.3, 0.12, 0.22), (1.75, GL - 3.55, 1.65), C.mat('wl_head', (0.9, 0.6, 0.05), rough=0.4), coll, bevel=0.02)
        C.box('worklight_lens', (0.24, 0.01, 0.16), (1.75, GL - 3.48, 1.65), emit_mat('wl_lens', (1.0, 0.92, 0.8), 30.0), coll)
        C.spot('worklight', (1.75, GL - 3.45, 1.65), (0.0, GL, 1.2), 900, size_deg=70, blend=0.7, color=(1.0, 0.9, 0.75), radius=0.1)

chars = []
# ================================================================== shots
if SHOT == 'K1A':      # night headframe, sheaves turning, camera cranes up then tips down toward the shaft collar
    for w in wheels:
        spin(w, 1, F, 0.25, 0.25, axis=0)
    C.spot('hf_key', (-12.0, -12.0, 16.0), (0.0, 0.0, 12.0), 60000, size_deg=40, blend=0.6, color=(1.0, 0.62, 0.3), radius=0.5)
    C.spot('hf_rim', (9.0, 10.0, 20.0), (0.0, 0.0, 14.0), 40000, size_deg=40, blend=0.6, color=(0.55, 0.7, 1.0), radius=0.5)
    C.spot('collar_l', (0.0, -2.0, 9.0), (0.0, 0.0, 0.0), 6000, size_deg=60, blend=0.7, color=(1.0, 0.7, 0.4), radius=0.2)
    C.point('deck_l', (0.0, -1.5, 23.0), 1500, color=(1.0, 0.75, 0.45), radius=0.2)
    cam = cam_new(24)
    path_cam(cam, 1, F, lambda u: (6.0 - 3.0 * u, -19.0 + 11.0 * u, 2.0 + 8.0 * u),
             lambda u: (0.0, 0.0, 20.0 - 19.5 * (u ** 1.3)))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K1B':    # plunge down the shaft (camera looks down, accelerating), depth counter added in compose
    kslib.hdri_world('rogland_clear_night', strength=0.05)
    shaft(coll, depth=110.0, r=3.0)
    cage = C.box('cage', (2.0, 1.5, 3.0), (0, 0, -104), rust_mat('cage_m', (0.5, 0.45, 0.4)), coll)
    cam = cam_new(16)
    for f in range(1, F + 1):
        u = (f - 1) / (F - 1)
        z = 1.0 - 96.0 * (u ** 1.8)
        cam.location = (0.12 * math.sin(u * 7), 0.1 * math.cos(u * 6), z)
        cam.rotation_euler = (math.radians(32 - 10 * u), 0, math.radians(-30 + 140 * u))
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    for j in range(16):
        z = -3.0 - j * 6.0
        a = j * 1.3
        C.box('slampx%d' % j, (0.12, 0.12, 0.3), (2.85 * math.cos(a), 2.85 * math.sin(a), z), emit_mat('shaft_lamp2', (1.0, 0.8, 0.5), 30.0), coll)
        C.point('slpx%d' % j, (2.3 * math.cos(a), 2.3 * math.sin(a), z), 90, color=(1.0, 0.75, 0.45), radius=0.1)
    C.point('cam_lamp', (0, 0, 0), 20, color=(1.0, 0.9, 0.75), radius=0.2).parent = cam
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K2':     # dolly toward the gate sign
    cam = cam_new(32)
    C.spot('gate_key', (-6.0, -30.0, 7.0), (0.0, -22.0, 4.0), 8000, size_deg=40, blend=0.6, color=(1.0, 0.75, 0.5), radius=0.3)
    path_cam(cam, 1, F, lambda u: (1.4 - 0.9 * u, -33.5 + 4.0 * u, 1.7 + 0.4 * u), lambda u: (0.0, -22.0, 4.1 + 0.6 * u))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K3':     # 1958: miners with oil lamps walk into a timber-propped roadway; dust cloud bursts back at the end
    lamp_e = []
    for j, (role, x, d) in enumerate((('byst2', -0.7, 0), ('jeweller', 0.55, 8), ('judge', -0.2, 16))):
        y0 = 3.0 + j * 1.6
        ch = worker(coll, role, 'old%d' % j, (x, y0), 180, 'old', walk=dict(pts=[(x, y0 + 26.0)], f=1 + d, clip='m_walk_slow_01'))
        lr = gltf('vintage_oil_lamp', coll, scale=0.9)
        rb.hold(ch, lr, 'R', offset=(0.0, 0.02, -0.18), rot=(0, 0, 0))
        lt = C.point('oil%d' % j, (0, 0, 0), 45, color=(1.0, 0.62, 0.25), radius=0.05); lt.parent = lr; lt.location = (0, 0, 0.18 / lr.scale.x)
        lamp_e.append(lt)
        chars.append(ch)
    rnd = random.Random(3)
    for lt in lamp_e:
        for f in range(1, F + 1, 3):
            lt.data.energy = 45 * rnd.uniform(0.75, 1.15); lt.data.keyframe_insert('energy', frame=f)
    mine_tub('tub_old', coll, 14.0, coal=True)
    for k in range(5):
        C.point('k3_fill%d' % k, (0.0, 4.0 + k * 7.0, 2.6), 25, color=(1.0, 0.7, 0.4), radius=0.4)
    C.area('k3_cam', (0.3, -0.5, 2.0), 1.5, 40, color=(1.0, 0.8, 0.6), target=(0.0, 8.0, 1.2))
    tunnel_volume('dust', coll, 0.0, GL, f0=168, f1=205, kind='dust', y_start=GL - 2)
    fl = C.point('blast_flash', (0, GL - 3, 1.5), 0, color=(1.0, 0.7, 0.4), radius=1.0)
    for f, e in ((164, 0), (168, 60000), (178, 15000), (205, 5000)):
        fl.data.energy = e; fl.data.keyframe_insert('energy', frame=f)
    fin(chars)
    cam = cam_new(30)
    path_cam(cam, 1, F, lambda u: (0.25, 0.4 + 8.0 * u, 1.55), lambda u: (0.0, 18.0 + 8.0 * u, 1.3))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K4':     # coal seam cutaway with methane molecules trapped in pores, a few escaping upward
    w = bpy.data.worlds.new('W4'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.005, 0.008, 1)
    seam_block(coll, (0, 0, 0), (3.2, 2.0, 2.4))
    rnd = random.Random(5)
    mols = []
    for k in range(16):
        p = Vector((rnd.uniform(-1.4, 1.4), -1.06, rnd.uniform(0.85, 1.55)))
        mo = methane('ch4_%d' % k, coll, p, scale=0.55, glow=2.5)
        esc = k < 5
        for f in range(1, F + 1, 2):
            t = f / 30.0
            off = Vector((0.02 * math.sin(t * 3 + k), 0.0, 0.02 * math.cos(t * 2.3 + k)))
            if esc and f > 60 + k * 18:
                v = (f - 60 - k * 18) / 30.0
                off += Vector((0.1 * math.sin(v * 2), -0.25 * v, 0.55 * v))
            mo.location = p + off
            mo.rotation_euler = (t * 0.7 + k, t * 0.5, t * 0.9)
            mo.keyframe_insert('location', frame=f); mo.keyframe_insert('rotation_euler', frame=f)
        mols.append(mo)
    C.area('key4', (-3.0, -4.0, 4.0), 3.0, 400, color=(0.9, 0.92, 1.0)).rotation_euler = C.look_rot((-3, -4, 4), (0, 0, 1.2))
    C.point('rim4', (2.5, 2.5, 3.0), 300, color=(0.4, 0.6, 1.0), radius=0.5)
    C.point('blue4', (0, -1.6, 1.2), 40, color=(0.3, 0.6, 1.0), radius=0.4)
    cam = cam_new(40, dof=C.focus_empty('f4', (0, -1.06, 1.2)), fstop=4.0)
    path_cam(cam, 1, F, lambda u: (-3.4 + 3.0 * u, -5.6 + 1.2 * u, 1.9 - 0.3 * u), lambda u: (0.0, -0.9, 1.25))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K5':     # miner drills the coal face; blue x-ray methane seeps out and spreads along the roof
    ch = worker(coll, 'byst1', 'dr', (0.35, GL - 1.05), 180, 'miner', clip='m_idle_neutral_01', f_len=F)
    drill = empty('drill', (0, 0, 0), coll)
    dm = C.mat('drill_m', (0.25, 0.25, 0.27), rough=0.35, metal=0.8)
    parent([C.cyl('drill_body', 0.06, 0.55, (0, 0, 0), dm, coll, verts=16, rot=(math.pi / 2, 0, 0)),
            C.cyl('drill_bit', 0.018, 0.7, (0, -0.6, 0), C.mat('bit', (0.5, 0.5, 0.5), rough=0.3, metal=1.0), coll, verts=8,
                  rot=(math.pi / 2, 0, 0))], drill)
    drill.location = (0.3, GL - 0.55, 1.25); drill.rotation_euler = (0, 0, math.pi)
    rnd = random.Random(2)
    for f in range(1, F + 1):
        drill.location = (0.3 + rnd.uniform(-0.006, 0.006), GL - 0.55 + rnd.uniform(-0.006, 0.006), 1.25 + rnd.uniform(-0.006, 0.006))
        drill.keyframe_insert('location', frame=f)
    for side, dx in (('R', 0.12), ('L', -0.12)):
        t = empty('grip_' + side, (0.3 + dx * 0.3, GL - 0.85 + (0.0 if side == 'R' else 0.25), 1.22), coll); t.parent = drill
        t.location = (dx * 0.3, 0.3 if side == 'R' else 0.05, -0.03)
        rb.ik_hand(ch, side, t, 2, F + 10, ramp=1)
    rb.pose_add(ch, 1, {'Spine': (14, 0, 0)}, ramp=1)
    chars.append(ch)
    ch2 = worker(coll, 'tmanc', 'dr2', (1.25, GL - 5.6), 200, 'miner', clip='m_idle_look_around_01', f_len=F, offset=30)
    chars.append(ch2)
    for k in range(4):
        spark_burst(coll, (0.3, GL - 0.02, 1.25), (0, -1, 0.3), 10 + k * 33, n=10, speed=0.04, life=10, seed=20 + k,
                    col=(1.0, 0.75, 0.4), size=0.003, length=0.04)
    gas_shimmer('ch4_gas', coll, center=(0.0, GL - 8.0, G['top'] - 0.85), size=(4.6, 16.0, 1.7), f0=10, f1=F, emit=1.2, density=0.45)
    mine_tub('tub5', coll, GL - 8.0)
    fin(chars)
    cam = cam_new(28)
    path_cam(cam, 1, F, lambda u: (-1.5 + 0.2 * u, GL - 2.3 - 3.5 * u ** 1.3, 1.45 + 0.35 * u), lambda u: (0.3, GL - 0.7, 1.3 + 0.9 * u ** 1.5))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K6A':    # fixed methane sensor on a roof arch; screen colour green -> red (digits overlaid in compose)
    det = detector('det', coll, (0.95, 8.0, 2.15), rot=(math.radians(-12), 0, math.radians(-15)))
    C.box('det_bracket', (0.05, 0.05, 0.55), (0.95, 8.04, 2.5), C.mat('brk', (0.2, 0.2, 0.2), rough=0.5, metal=0.7), coll)
    C.cyl('det_cable', 0.008, 1.2, (1.05, 8.06, 2.75), C.mat('cbl', (0.03, 0.03, 0.03), rough=0.5), coll, verts=8, rot=(0, math.pi / 2, 0))
    scr = bpy.data.materials['det_scr']; emn = scr.node_tree.nodes['Principled BSDF'].inputs['Emission Color']
    for f, col in ((1, (0.2, 1.0, 0.4)), (35, (1.0, 0.8, 0.1)), (60, (1.0, 0.1, 0.05))):
        emn.default_value = col + (1,); emn.keyframe_insert('default_value', frame=f)
    led = bpy.data.materials['det_led'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f in range(1, F + 1, 4):
        led.default_value = 0.0 if f < 58 else (30.0 if (f // 4) % 2 else 0.0); led.keyframe_insert('default_value', frame=f)
    gas_shimmer('ch4_gas', coll, center=(0.0, 14.0, G['top'] - 0.85), size=(4.6, 18.0, 1.7), f0=1, f1=2, emit=0.6, density=0.3)
    chars.append(worker(coll, 'byst1', 'm6', (-0.6, 12.5), 180, 'miner', clip='m_idle_look_around_01', f_len=F))
    C.point('det_fill', (0.6, 7.4, 2.0), 6, color=(1.0, 0.9, 0.8), radius=0.2)
    fin(chars)
    foc = C.focus_empty('f6', (0.95, 7.98, 2.17))
    cam = cam_new(50, dof=foc, fstop=2.0)
    path_cam(cam, 1, F, lambda u: (0.62 - 0.04 * u, 7.22 + 0.18 * u, 2.05 + 0.02 * u), lambda u: (0.95, 8.0, 2.15))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K6B':    # one spark, slow motion, drifts up into the (x-ray blue) methane layer under the roof
    gas_shimmer('ch4_gas', coll, center=(0.0, 12.0, G['top'] - 0.7), size=(4.6, 20.0, 1.4), f0=1, f1=2, emit=0.7, density=0.28)
    sp = C.sphere('spark', 0.008, (0.2, 9.0, 1.3), emit_mat('spark_m', (1.0, 0.42, 0.06), 18.0), coll)
    lt = C.point('spark_l', (0, 0, 0), 6.0, color=(1.0, 0.5, 0.15), radius=0.01); lt.parent = sp
    for f in range(1, F + 1):
        u = (f - 1) / (F - 1)
        sp.location = (0.2 + 0.15 * math.sin(u * 5), 9.0 + 0.4 * u, 1.3 + 1.25 * u ** 0.8)
        sp.keyframe_insert('location', frame=f)
    spark_burst(coll, (0.2, 9.0, 1.28), (0, 0, 1), 1, n=10, speed=0.012, life=30, seed=3, col=(1.0, 0.4, 0.08), size=0.0015, length=0.012)
    foc = C.focus_empty('f6b', (0.2, 9.0, 1.6))
    cam = cam_new(70, dof=foc, fstop=2.2)
    path_cam(cam, 1, F, lambda u: (-0.6, 7.0, 1.4 + 0.6 * u), lambda u: (0.2, 9.1, 1.35 + 1.1 * u))
    s.frame_set(1)
    foc.location = (0.2, 9.0, 1.35)
    for f in range(1, F + 1):
        u = (f - 1) / (F - 1); foc.location = (0.2, 9.0 + 0.4 * u, 1.3 + 1.25 * u ** 0.8); foc.keyframe_insert('location', frame=f)
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K7':     # a worker (respirator pulled down) warns the supervisor, pointing back into the roadway
    wk = worker(coll, 'tmanc', 'wk', (0.55, 8.4), 270, 'miner', clip='m_gestic_talk_excited_01', f_len=F)
    sv = worker(coll, 'guest', 'sv', (-0.6, 8.2), 90, 'super', clip='m_gestic_talk_nervous_01', f_len=F, offset=20)
    resp = C.box('resp', (0.12, 0.06, 0.07), (0, 0, 0), C.mat('resp_m', (0.85, 0.85, 0.82), rough=0.5), coll, bevel=0.02)
    attach(wk, resp, 'Bip01 Neck', offset=(0.02, 0.08, 0.0))
    chars += [wk, sv]
    mine_tub('tub7', coll, 13.0)
    C.area('k7_fill', (1.0, 6.0, 2.3), 1.2, 60, color=(1.0, 0.9, 0.8), target=(0.0, 8.3, 1.5))
    fin(chars)
    cam = cam_new(35)
    path_cam(cam, 1, F, lambda u: (1.0 - 0.25 * u, 5.5 + 0.5 * u, 1.6), lambda u: (0.0, 8.3, 1.5))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K8':     # union letter signed + stamped, then slid across the desk under a pile of files
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new('RGB', (840, 1180), (244, 240, 228)); d = ImageDraw.Draw(img)
    fb = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', 42)
    fr = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 30) if os.path.exists(
        '/usr/share/fonts/opentype/inter/Inter-Regular.otf') else fb
    d.text((70, 80), 'MINE WORKERS\' UNION', font=fb, fill=(20, 20, 30))
    d.text((70, 150), 'Date: 11.12.2026', font=fr, fill=(30, 30, 40))
    d.text((70, 230), 'To: The Management', font=fr, fill=(30, 30, 40))
    d.text((70, 320), 'Subject: Request for urgent', font=fb, fill=(20, 20, 30))
    d.text((70, 375), 'safety inspection', font=fb, fill=(20, 20, 30))
    for k in range(9):
        d.line((70, 480 + k * 48, 770 - (k % 3) * 60, 480 + k * 48), fill=(150, 150, 160), width=6)
    d.text((70, 1010), '(representation)', font=fr, fill=(120, 120, 130))
    lp = P + '/renders/letter.png'; img.save(lp)
    w = bpy.data.worlds.new('W8'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.01, 0.012, 1)
    desk = gltf('metal_office_desk', coll)
    s.frame_set(1)
    top_z = max((o.matrix_world @ Vector(c)).z for o in desk.children_recursive if o.type == 'MESH' for c in o.bound_box)
    lm = C.image_mat('letter_m', lp, rough=0.7)
    letter = C.plane('letter', 0.21, 0.297, (0, 0, top_z + 0.002), lm, coll)
    # stamp mark (fades in when the stamp lifts)
    sm = C.mat('stamp_ink', (0.75, 0.05, 0.05), rough=0.6)
    sm.blend_method = 'BLEND' if hasattr(sm, 'blend_method') else None
    mark = C.cyl('stamp_mark', 0.026, 0.0005, (0.05, -0.09, top_z + 0.003), sm, coll, verts=32)
    C.cyl('stamp_in', 0.02, 0.0006, (0, 0, 0.0002), C.mat('paper_w', (0.93, 0.91, 0.86), rough=0.8), coll, verts=32).parent = mark
    mark.parent = letter; mark.location = (0.05, -0.09, 0.001)
    mark.scale = (0.001, 0.001, 1); mark.keyframe_insert('scale', frame=72)
    mark.scale = (1, 1, 1); mark.keyframe_insert('scale', frame=73)
    stamp = empty('stamp', (0.05, -0.09 + 0.0, top_z + 0.25), coll)
    parent([C.cyl('st_base', 0.032, 0.03, (0, 0, 0.015), C.mat('st_b', (0.1, 0.1, 0.1), rough=0.5), coll, verts=24),
            C.cyl('st_h', 0.012, 0.08, (0, 0, 0.07), C.mat('st_hd', (0.5, 0.3, 0.15), rough=0.5), coll, verts=12),
            C.sphere('st_k', 0.022, (0, 0, 0.12), C.mat('st_hd', (0.5, 0.3, 0.15), rough=0.5), coll)], stamp)
    for f, z in ((55, 0.25), (68, 0.0), (72, 0.0), (82, 0.3)):
        stamp.location = (0.05, -0.09, top_z + z); stamp.keyframe_insert('location', frame=f)
    pen = C.cyl('pen', 0.005, 0.14, (0, 0, 0), C.mat('pen_m', (0.05, 0.08, 0.25), rough=0.3, metal=0.4), coll, verts=12)
    for f in range(1, 50):
        u = f / 49.0
        pen.location = (-0.05 + 0.09 * u + 0.008 * math.sin(f * 1.7), -0.1 + 0.006 * math.cos(f * 2.3), top_z + 0.07)
        pen.rotation_euler = (math.radians(30), 0, math.radians(20)); pen.keyframe_insert('location', frame=f)
        pen.keyframe_insert('rotation_euler', frame=f)
    pen.location = (0.15, 0.2, top_z + 0.01); pen.keyframe_insert('location', frame=56)
    files = empty('files', (0.42, 0.05, top_z), coll)
    fcol = [(0.75, 0.6, 0.35), (0.3, 0.45, 0.7), (0.8, 0.75, 0.6), (0.65, 0.3, 0.25), (0.7, 0.68, 0.6)]
    for k in range(9):
        C.box('file%d' % k, (0.25, 0.33, 0.022), (random.uniform(-0.01, 0.01), 0, 0.012 + k * 0.024), C.mat('fm%d' % (k % 5), fcol[k % 5], rough=0.7),
              coll, rot=(0, 0, random.uniform(-0.12, 0.12))).parent = files
    for f, (x, z, rz) in ((90, (0.0, 0.002, 0.0)), (118, (0.36, 0.002, 0.25)), (132, (0.42, 0.11, 0.1))):
        letter.location = (x, 0.05 * (x / 0.42), top_z + z); letter.rotation_euler = (0, 0, rz)
        letter.keyframe_insert('location', frame=f); letter.keyframe_insert('rotation_euler', frame=f)
    # top files drop back on it
    for k in range(5, 9):
        o = bpy.data.objects['file%d' % k]
        o.keyframe_insert('location', frame=128); o.location.z += 0.03; o.keyframe_insert('location', frame=134)
    C.spot('desk_lamp', (-0.4, -0.3, top_z + 0.8), (0.1, 0.0, top_z), 120, size_deg=60, blend=0.7, color=(1.0, 0.82, 0.6))
    C.point('desk_fill', (0.6, -0.8, top_z + 0.6), 10, color=(0.6, 0.7, 1.0), radius=0.3)
    foc = C.focus_empty('f8', (0.05, -0.05, top_z))
    for f, p in ((1, (0.0, -0.05, top_z)), (85, (0.03, -0.05, top_z)), (125, (0.38, 0.03, top_z))):
        foc.location = p; foc.keyframe_insert('location', frame=f)
    cam = cam_new(45, dof=foc, fstop=3.2)
    path_cam(cam, 1, F, lambda u: (-0.25 + 0.55 * u ** 1.5, -0.55 + 0.1 * u, top_z + 0.45 - 0.05 * u),
             lambda u: (0.0 + 0.4 * u ** 1.5, -0.03 + 0.08 * u, top_z))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K9A':    # wall clock at 7:00
    w = bpy.data.worlds.new('W9'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.01, 0.012, 1)
    C.box('wall9', (3, 0.1, 3), (0, 0.08, 0), concrete_mat('wall9_m', (0.45, 0.45, 0.43)), coll)
    face = C.cyl('clk_face', 0.3, 0.02, (0, 0, 0), C.mat('clk_w', (0.92, 0.9, 0.85), rough=0.4), coll, verts=64, rot=(math.pi / 2, 0, 0))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.31, minor_radius=0.025, location=(0, -0.01, 0), rotation=(math.pi / 2, 0, 0))
    rim = bpy.context.active_object; rim.data.materials.append(C.mat('clk_rim', (0.08, 0.08, 0.08), rough=0.3, metal=0.7))
    km = C.mat('clk_k', (0.03, 0.03, 0.03), rough=0.4)
    for h_ in range(12):
        a = h_ * math.pi / 6
        C.text3d('clk_n%d' % h_, str(12 if h_ == 0 else h_), (0.23 * math.sin(a), -0.013, 0.23 * math.cos(a)), size=0.06, m=km, coll=coll,
                 rot=(math.pi / 2, 0, 0))
    hh = empty('hh', (0, -0.016, 0), coll); C.box('hhand', (0.016, 0.004, 0.14), (0, 0, 0.06), km, coll).parent = hh
    mh = empty('mh', (0, -0.018, 0), coll); C.box('mhand', (0.01, 0.004, 0.21), (0, 0, 0.095), km, coll).parent = mh
    sh = empty('sh', (0, -0.02, 0), coll); C.box('shand', (0.004, 0.003, 0.24), (0, 0, 0.1), C.mat('clk_r', (0.8, 0.05, 0.05), rough=0.4), coll).parent = sh
    for f in range(1, F + 1):
        minute = -1.2 + (f - 1) / 30.0 * 0.6        # minutes relative to 7:00 (lands on 7:00:00 ~frame 60 -> cut earlier)
        mh.rotation_euler = (0, math.radians(6 * minute), 0)
        hh.rotation_euler = (0, math.radians(210 + 0.5 * minute), 0)
        sh.rotation_euler = (0, math.radians(6 * int(48 + (f - 1) / 30.0 * 12 / 1.0) % 360), 0)
        for o in (mh, hh, sh):
            o.keyframe_insert('rotation_euler', frame=f)
    set_interp(sh, 'CONSTANT')
    C.spot('clk_key', (-0.6, -1.2, 0.9), (0, 0, 0), 150, size_deg=40, blend=0.6, color=(1.0, 0.85, 0.65))
    cam = cam_new(50)
    path_cam(cam, 1, F, lambda u: (0.15 - 0.1 * u, -1.3 + 0.25 * u, -0.05), lambda u: (0, 0, 0))
    render_shot(s, cam, SHOT, F, A)

elif SHOT in ('K9B', 'TH'):   # 7 PM deep in the gallery: lamps flicker, then the blast front races toward camera
    for j, (role, x, y, yaw, clip) in enumerate((('byst1', 0.8, 14.0, 180, 'm_idle_neutral_01'), ('tmanc', -0.9, 16.5, 150, 'm_idle_look_around_01'),
                                                ('guest', 0.6, 20.5, 200, 'm_idle_neutral_01'), ('jeweller', -0.5, 11.0, 20, 'm_idle_look_around_02'))):
        chars.append(worker(coll, role, 'mw%d' % j, (x, y), yaw, 'miner', clip=clip, f_len=F, offset=j * 25))
    mine_tub('tub9', coll, 24.0)
    flicker_lamps(G['lamps'], 18, 52, seed=5)
    tunnel_volume('blast', coll, 0.0, GL, f0=50, f1=100, kind='fire', y_start=GL - 6.0, density=1.4)
    fl = C.point('blast_l', (0, GL - 6, 1.6), 0, color=(1.0, 0.6, 0.25), radius=1.0)
    for f, e in ((49, 0), (52, 25000), (70, 6000), (100, 8000)):
        fl.data.energy = e; fl.data.keyframe_insert('energy', frame=f)
    fl2 = C.point('blast_l2', (0, 10, 2.0), 0, color=(1.0, 0.55, 0.2), radius=1.0)
    for f, e in ((70, 0), (95, 5000), (110, 9000)):
        fl2.data.energy = e; fl2.data.keyframe_insert('energy', frame=f)
    fin(chars)
    if SHOT == 'TH':
        s.frame_set(76)
        cam = cam_new(26)
        cam.location = (0.9, 6.0, 1.3); cam.rotation_euler = C.look_rot((0.9, 6.0, 1.3), (-0.2, 30.0, 1.7))
        A2 = dict(A); A2['spp'] = 40; s.frame_start = 76; s.frame_end = 76
        render_shot(s, cam, SHOT, 1, A2, f0=76)
        raise SystemExit
    cam = cam_new(26)
    path_cam(cam, 1, F, lambda u: (0.9, 5.0 - 2.0 * u, 1.45), lambda u: (-0.1, 20.0, 1.5), shake=0.0)
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K10A':   # main fan at the surface: sparks at the motor, blades spin down and stop
    br, motor = fan_house(coll, loc=(6.0, -10.0), face_rot=math.radians(-20))
    spin(br, 1, 32, 3.0, 3.0, axis=1)
    spin_obj = br
    ang0 = br.rotation_euler[1]
    ang = ang0
    for f in range(33, F + 1):
        u = (f - 33) / max(1, (F - 33))
        wv = 3.0 * max(0.0, 1 - u * 1.15) ** 1.6
        ang += 2 * math.pi * wv / 30.0
        br.rotation_euler = (0, ang, 0); br.keyframe_insert('rotation_euler', frame=f)
    set_interp(br, 'LINEAR')
    s.frame_set(1)
    mp_ = motor.matrix_world.translation
    for k in range(3):
        spark_burst(coll, (mp_.x, mp_.y - 0.42, mp_.z + 0.2), (0, -1, 0.4), 30 + k * 5, n=30, speed=0.07, life=18, seed=40 + k,
                    col=(1.0, 0.75, 0.35), size=0.006, length=0.08)
    mf = C.point('motor_flash', (mp_.x, mp_.y - 1.0, mp_.z + 0.3), 0, color=(0.7, 0.8, 1.0), radius=0.1)
    for f, e in ((29, 0), (30, 3000), (33, 200), (36, 2500), (40, 0)):
        mf.data.energy = e; mf.data.keyframe_insert('energy', frame=f)
    fh = bpy.data.objects['fanhouse'].matrix_world.translation
    C.spot('fan_flood', (fh.x - 6, fh.y - 12, 9), (fh.x, fh.y, 3.5), 9000, size_deg=50, blend=0.6, color=(1.0, 0.65, 0.35))
    cam = cam_new(28)
    path_cam(cam, 1, F, lambda u: (fh.x - 4.0 + 1.0 * u, fh.y - 13.0 + 2.0 * u, 2.2 + 0.2 * u), lambda u: (fh.x + 0.5, fh.y, 3.4))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K10B':   # after the blast: smoke + CO creeps along the roadway, lamps dim
    tunnel_volume('co', coll, 0.0, GL, f0=1, f1=F, kind='gas', y_start=GL - 2.0, density=1.0)
    tb = mine_tub('tub10', coll, 12.0); tb.rotation_euler = (0, math.radians(70), math.radians(12)); tb.location.z = 0.35
    rnd = random.Random(9)
    for k in range(30):
        C.box('deb%d' % k, (rnd.uniform(0.1, 0.5), rnd.uniform(0.1, 0.5), rnd.uniform(0.05, 0.2)), (rnd.uniform(-1.8, 1.8), rnd.uniform(6, GL - 3), 0.05),
              rock_mat(), coll, rot=(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 3)))
    for lt in G['lamps']:
        lt.data.energy = 25.0
    flicker_lamps(G['lamps'][2:], 1, F, seed=8, base=20.0)
    cam = cam_new(26)
    path_cam(cam, 1, F, lambda u: (0.6, 2.0 + 1.2 * u, 1.5), lambda u: (0.0, 25.0, 1.5))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K10C':   # rescue team in breathing sets reaches the LEVEL 13 board; CO wall ahead, they stop
    tunnel_volume('co', coll, 15.0, GL, f0=1, f1=2, kind='gas', y_start=15.0, density=1.6)
    for j, (role, x, d) in enumerate((('cop2', 0.6, 0), ('guest', -0.7, 6), ('byst1', 0.0, 12))):
        y0 = 2.0 - j * 1.2
        ch = worker(coll, role, 'rs%d' % j, (x, y0), 180, 'rescue', lamp_e=90.0,
                    walk=dict(pts=[(x, 11.5 - j * 1.1)], f=1 + d, clip='m_walk_slow_01'))
        chars.append(ch)
    bd = C.box('lvl_board', (1.1, 0.04, 0.45), (-1.2, 12.9, 2.2), C.mat('lvl_b', (0.95, 0.85, 0.1), rough=0.5), coll)
    C.text3d('lvl_t', 'LEVEL 13', (-1.2, 12.87, 2.2), size=0.22, m=C.mat('lvl_k', (0.03, 0.03, 0.03), rough=0.5), coll=coll,
             rot=(math.pi / 2, 0, math.pi))
    C.text3d('lvl_t2', 'LEVEL 13', (-1.2, 12.93, 2.2), size=0.22, m=C.mat('lvl_k', (0.03, 0.03, 0.03), rough=0.5), coll=coll,
             rot=(math.pi / 2, 0, 0))
    for lt in G['lamps']:
        lt.data.energy = 18.0
    C.area('k10c_fill', (0.5, -3.5, 2.6), 2.0, 120, color=(0.85, 0.9, 1.0), target=(0.0, 8.0, 1.2))
    C.point('lvl_l', (-0.6, 12.2, 2.6), 30, color=(1.0, 0.9, 0.7), radius=0.2)
    C.box('x_tape', (3.6, 0.02, 0.08), (0, 14.5, 1.2), C.mat('xtape', (0.95, 0.15, 0.05), rough=0.5), coll)
    fin(chars)
    cam = cam_new(24)
    path_cam(cam, 1, F, lambda u: (0.9, -2.5 + 6.5 * u ** 0.9, 1.7), lambda u: (-0.3, 14.0, 1.6))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K11A':   # rescue teams at the shaft top, helicopter passes overhead with its searchlight
    for j, (role, kind, x, y, yaw, clip) in enumerate((
            ('cop2', 'rescue', -4.5, -6.0, 20, 'm_idle_look_around_01'), ('guest', 'rescue', -3.2, -6.8, 0, 'm_idle_neutral_01'),
            ('byst1', 'army', 3.5, -6.5, -10, 'm_idle_look_around_02'), ('jeweller', 'army', 4.6, -5.2, -40, 'm_idle_neutral_01'),
            ('judge', 'rescue', -1.0, -7.5, 10, 'm_gestic_talk_neutral_01'), ('byst2', 'army', 1.8, -7.8, 0, 'm_idle_look_around_01'))):
        chars.append(worker(coll, role, 'sq%d' % j, (x, y), yaw, kind, clip=clip, f_len=F, offset=j * 17, lamp=kind == 'rescue', lamp_e=30))
    hc, rotor = helicopter('heli', coll, (-40.0, 10.0, 34.0), yaw=-70)
    for f in range(1, F + 1):
        u = (f - 1) / (F - 1)
        hc.location = (-40.0 + 70.0 * u, 10.0 - 12.0 * u, 34.0 - 4.0 * u); hc.keyframe_insert('location', frame=f)
        rotor.rotation_euler = (0, 0, f * 1.1); rotor.keyframe_insert('rotation_euler', frame=f)
    set_interp(rotor, 'LINEAR')
    haze = C.box('haze', (160, 160, 50), (0, 0, 25), None, coll)
    hm = bpy.data.materials.new('haze_m'); hm.use_nodes = True
    hm.node_tree.nodes.remove(hm.node_tree.nodes['Principled BSDF'])
    vs = hm.node_tree.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value = 0.004
    hm.node_tree.links.new(vs.outputs[0], hm.node_tree.nodes['Material Output'].inputs['Volume']); haze.data.materials.append(hm)
    fin(chars)
    cam = cam_new(22)
    path_cam(cam, 1, F, lambda u: (-1.0 + 1.5 * u, -17.0 + 1.5 * u, 1.3), lambda u: (0.0 + 2 * u, 0.0, 9.0 + 4.0 * u))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K11B':   # two men in suits walked away by police (from behind, faces never shown)
    for j, (role, kind, x) in enumerate((('lawyer', None, -0.45), ('employee', None, 0.55))):
        ch = rb.Char(role, coll, name='acc%d' % j)
        ch.place(1, (x, -8.0), yaw_deg=180)
        ch.walk([(x * 1.1, 4.0)], 1 + j * 3, clip='m_walk_slow_01', ease=6)
        rb.pose_add(ch, 1, {'L UpperArm': (25, 0, 10), 'R UpperArm': (25, 0, -10), 'L Forearm': (0, 0, -40), 'R Forearm': (0, 0, -40)}, ramp=1)
        cuff = C.cyl('cuff%d' % j, 0.035, 0.02, (0, 0, 0), C.mat('cuff_m', (0.7, 0.7, 0.72), rough=0.25, metal=1.0), coll, verts=16)
        rb.hold(ch, cuff, 'R', offset=(0.0, 0.0, 0.05), rot=(90, 0, 0))
        chars.append(ch)
    for j, x in enumerate((-1.3, 1.4)):
        ch = rb.Char('narayan', coll, name='cop%d' % j)
        ch.place(1, (x, -8.6), yaw_deg=180)
        ch.walk([(x, 3.4)], 1 + j * 4, clip='m_walk_neutral_01', ease=6)
        chars.append(ch)
    fin(chars)
    jeep = C.box('jeep', (2.0, 4.2, 1.6), (0.0, 9.0, 1.0), C.mat('jeep_m', (0.85, 0.85, 0.85), rough=0.3, metal=0.4), coll, bevel=0.1)
    for k, (cx, col) in enumerate(((-0.5, (1, 0.05, 0.05)), (0.5, (0.1, 0.3, 1.0)))):
        lb = C.box('jlb%d' % k, (0.5, 0.25, 0.15), (cx, 9.0, 1.9), emit_mat('jlb_m%d' % k, col, 0.0), coll)
        em = bpy.data.materials['jlb_m%d' % k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        lt = C.point('jl%d' % k, (cx, 8.5, 2.2), 0, color=col, radius=0.1)
        for f in range(1, F + 1, 6):
            on = ((f // 6) + k) % 2 == 0
            em.default_value = 40.0 if on else 0.0; em.keyframe_insert('default_value', frame=f)
            lt.data.energy = 400 if on else 0; lt.data.keyframe_insert('energy', frame=f)
    cam = cam_new(35)
    path_cam(cam, 1, F, lambda u: (0.3, -13.5 + 5.0 * u, 1.65), lambda u: (0.1, -4.0 + 6.0 * u, 1.3))
    render_shot(s, cam, SHOT, F, A)

elif SHOT == 'K12':    # a lone helmet on the rails, cap lamp on... it flickers and dies
    hr, spot = helmet('lone_hat', coll, col=(0.95, 0.78, 0.08), lamp=True, lamp_e=25.0)
    hr.location = (-0.15, 6.0, 0.2); hr.rotation_euler = (math.radians(-12), math.radians(15), math.radians(25))
    glow = bpy.data.materials['caplamp_glow'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    rnd = random.Random(12)
    for f in range(1, F + 1, 2):
        on = 1.0 if f < 150 else (rnd.choice((0.0, 0.2, 1.0, 0.6)) if f < 200 else 0.0)
        glow.default_value = 25.0 * on; glow.keyframe_insert('default_value', frame=f)
        spot.data.energy = 25.0 * on; spot.data.keyframe_insert('energy', frame=f)
    set_interp(spot.data, 'CONSTANT')
    for lt in G['lamps']:
        lt.data.energy = 0.0
    tunnel_volume('smoke', coll, 0.0, GL, f0=1, f1=2, kind='dust', y_start=0.0, density=0.25)
    C.point('k12_fill', (0.5, 3.0, 2.5), 6, color=(0.5, 0.6, 0.9), radius=0.5)
    foc = C.focus_empty('f12', (-0.15, 6.0, 0.25))
    cam = cam_new(50, dof=foc, fstop=2.4)
    C.area('k12_key', (0.4, 5.6, 1.7), 1.0, 18, color=(0.75, 0.82, 1.0), target=(-0.15, 6.0, 0.2))
    path_cam(cam, 1, F, lambda u: (0.55 - 0.15 * u, 4.55 + 0.5 * u, 0.48 - 0.06 * u), lambda u: (-0.15, 6.05, 0.22))
    render_shot(s, cam, SHOT, F, A)
