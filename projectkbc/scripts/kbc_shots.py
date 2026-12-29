"""KBC tax reality: shots K1..K11.  usage: python3 kbc_shots.py -- shot=K3 [probe] [spp=..]"""
import sys
sys.path.insert(0, '/home/user/projectkbc/scripts')
from kbc_lib import *

A = parse_args()
SHOT = A.get('shot', 'K1')
NF = dict(K1=120, K2=96, K3=126, K4=150, K5=84, K6=300, K7=190, K8=120, K9=282, K10=110, K11=110, TH=60)
s = setup(res=float(A.get('res', 0.6)), spp=int(A.get('spp', 10)), frame_end=NF[SHOT])
coll = bpy.context.scene.collection
RED = emit('lbl_red', (1.0, 0.12, 0.08), 6.0)
YEL = emit('lbl_yel', (1.0, 0.78, 0.15), 6.0)
GRN = emit('lbl_grn', (0.2, 1.0, 0.35), 6.0)
WHT = emit('lbl_wht', (1, 1, 1), 4.0)


def cam_new(lens=28):
    c = C.camera('cam_' + SHOT, lens=lens); s.camera = c
    return c


def billboard(o, cam):
    """make text face camera (track-to)."""
    c = o.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    return o


def pop(o, f, dur=6, sc=1.0):
    """scale-pop in at frame f (hidden before)."""
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f)
    o.scale = (sc * 1.18,) * 3; o.keyframe_insert('scale', frame=f + dur)
    o.scale = (sc,) * 3; o.keyframe_insert('scale', frame=f + dur + 4)


def label(name, body, loc, size, m, cam, f_in, sc=1.0):
    o = text(name, body, loc, size * 1.6, m, coll, extrude=0.03)
    billboard(o, cam); pop(o, f_in, sc=sc)
    return o


def host_setup(f_end, look='win', gestures=()):
    """Aged host at desk. Arms down, idle sway, head turns, optional gestures [(f0,f1,'R'|'L'|'both')]."""
    root, rig = host(coll)
    bpy.context.view_layer.update()
    arms = calibrate_host(rig)
    pb = rig.pose.bones
    nm = {n.split('_')[0]: n for n in pb.keys()}
    for k in ('LeftForeArm', 'RightForeArm', 'Head', 'Spine2', 'Neck'):
        pb[nm[k]].rotation_euler = (0, 0, 0)

    def key(f, extra={}):
        for k in ('LeftArm', 'RightArm'):
            b = pb[nm[k]]; base = arms[k]; e = extra.get(k, (0, 0, 0))
            b.rotation_euler = [math.radians(base[i] + e[i]) for i in range(3)]; b.keyframe_insert('rotation_euler', frame=f)
        for k in ('LeftForeArm', 'RightForeArm', 'Head', 'Spine2', 'Neck'):
            e = extra.get(k, (0, 0, 0)); b = pb[nm[k]]
            b.rotation_euler = [math.radians(a) for a in e]; b.keyframe_insert('rotation_euler', frame=f)
    # head looks toward winner (+X in world = host's forward) by default; 'cam' turns head toward -Y side
    hl = (0, 0, 0) if look == 'win' else (0, -28, 0)
    base = {'LeftForeArm': (-35, 0, 0), 'RightForeArm': (-35, 0, 0), 'Head': hl}
    f = 1; i = 0
    while f <= f_end + 10:
        sw = 2.0 * math.sin(i * 1.3)
        e = dict(base); e['Spine2'] = (0, sw, 0); e['Head'] = (hl[0] + sw * 0.6, hl[1] + sw, hl[2])
        for g0, g1, side in gestures:
            if g0 <= f <= g1:
                if side in ('R', 'both'):
                    e['RightArm'] = (0, 0, 0); e['RightForeArm'] = (-85, 0, 0)
                if side in ('L', 'both'):
                    e['LeftForeArm'] = (-85, 0, 0)
                if side == 'clap':
                    e['LeftForeArm'] = (-95, 0, 25 if (f // 6) % 2 else 10); e['RightForeArm'] = (-95, 0, -25 if (f // 6) % 2 else -10)
        key(f, e); f += 12 if not any(g[2] == 'clap' and g[0] <= f <= g[1] for g in gestures) else 6; i += 1
    return root, rig


def winner(loc=WIN, yaw=-90, sit=False, z=0.0):
    w = rb.Char('guest', coll, name='winner')
    w.place(1, (loc.x, loc.y), yaw_deg=yaw, z=z)
    return w


def set_basic(screen='scr_win.png', vault_on=True, ped=True, seat=True):
    stage(coll, screen=screen)
    if seat:
        hot_seat(coll); host_desk(coll)
    z = pedestal(coll) if ped else 0
    mouth = vault(coll) if vault_on else None
    return z, mouth


def fly(o, f0, f1, p_end, lift=0.8, spin=0.0, hide_after=True):
    """Arc o (world-parented object) from its current location to p_end between f0,f1."""
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = None; o.matrix_world = mw
    p0 = o.location.copy()
    for k in range(0, 9):
        u = k / 8; e = smooth(u)
        p = p0.lerp(Vector(p_end), e) + Vector((0, 0, lift * math.sin(math.pi * e)))
        o.location = p; o.keyframe_insert('location', frame=int(f0 + (f1 - f0) * u))
        o.rotation_euler = (0, 0, spin * e); o.keyframe_insert('rotation_euler', frame=int(f0 + (f1 - f0) * u))
    o.location = p0; o.keyframe_insert('location', frame=f0 - 1)
    if hide_after:
        C.vis(o, [(0, f1 + 2)])


def into_vault(o, f0, f1, mouth, depth=1.2, lift=1.0, scale_end=1.0):
    """slide o into the vault mouth then inside (hidden after)."""
    d = Vector((math.cos(math.radians(35)), math.sin(math.radians(35)), 0))   # vault mouth faces -d ; inside = +d
    m = Vector(mouth) + Vector((0, 0, 0.6))
    fly(o, f0, f1, m - d * 0.3, lift=lift, hide_after=False)
    o.location = m + d * depth; o.keyframe_insert('location', frame=f1 + 8)
    if scale_end != 1.0:
        o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f1)
        o.scale = (scale_end,) * 3; o.keyframe_insert('scale', frame=f1 + 8)
    C.vis(o, [(0, f1 + 7)])


def tint_box(name, loc, dims, f_on, f_off, col=(1.0, 0.1, 0.05)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    [nt.nodes.remove(n) for n in list(nt.nodes) if n.type != 'OUTPUT_MATERIAL']
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = 1.5
    tp = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.35
    nt.links.new(tp.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    b = C.box(name, dims, loc, m, coll)
    mx.inputs[0].default_value = 0.0; mx.inputs[0].keyframe_insert('default_value', frame=f_on)
    mx.inputs[0].default_value = 0.4; mx.inputs[0].keyframe_insert('default_value', frame=f_on + 6)
    mx.inputs[0].default_value = 0.22; mx.inputs[0].keyframe_insert('default_value', frame=f_on + 14)
    mx.inputs[0].default_value = 0.4; mx.inputs[0].keyframe_insert('default_value', frame=f_on + 22)
    C.vis(b, [(f_on, f_off)])
    return b


def screen_swap(f, img2):
    """Overlay a second big screen plane that appears at f."""
    m = img_mat('bigscr2', TXK + img2, emit=3.0, rough=0.3)
    p = C.plane('bigscreen2', 5.2, 2.92, (0, 7.58, 3.1), m, coll, rot=(math.pi / 2, 0, 0))
    C.vis(p, [(f, 9999)])
    return p


# =================================================================== shots
if SHOT == 'K1':
    # WIN! winner cheers next to the hot seat, confetti, big screen
    z, mouth = set_basic('scr_win.png', vault_on=False, ped=False)
    w = winner(loc=WIN + Vector((0.05, -0.62, 0)), yaw=28)
    w.play('m_cheer_01', 1, 130, blend=1)
    w.face(1, 'smile'); w.face(12, 'shout', 0.8); w.face(70, 'smile'); w.blinks(1, 120)
    rb.finalize(w)
    host_setup(130, gestures=[(20, 110, 'clap')])
    confetti(coll, WIN + Vector((-0.4, -0.6, 0)), 1, 125, n=300, radius=2.2)
    cam = cam_new(30)
    path_cam(cam, 1, 120, lambda u: (2.2 - 0.25 * u, -2.55 + 0.45 * u, 0.85 + 0.1 * u), lambda u: (WIN.x - 0.3, WIN.y - 0.5, 1.3))
    render_shot(s, cam, 'K1', 120, A)

elif SHOT == 'K2':
    # host medium shot: turns to camera, raises a hand ("Par ruko")
    set_basic('scr_win.png', vault_on=False, ped=False)
    w = winner(); w.play('m_sit_chair_idle_neutral_01', 1, 100); rb.finalize(w)
    root, rig = host_setup(100, look='cam', gestures=[(26, 90, 'R')])
    cam = cam_new(40)
    hd = HOST + Vector((0, 0, 1.55))
    path_cam(cam, 1, 96, lambda u: (hd.x + 1.15 - 0.12 * u, hd.y - 1.45 + 0.15 * u, 1.62), lambda u: (hd.x + 0.05, hd.y, 1.45))
    render_shot(s, cam, 'K2', 96, A)

elif SHOT in ('K3', 'K4', 'K6'):
    z, mouth = set_basic('scr_win.png')
    w = winner(); w.play('m_sit_chair_idle_nervous_01', 1, NF[SHOT] + 10); rb.finalize(w)
    host_setup(NF[SHOT] + 10)
    blk, sl = crore_block('cr1', coll, PED + Vector((0, 0, z)), seed=1)
    if SHOT == 'K3':
        cam = cam_new(30)
        L1 = label('t_1cr', '₹1 CRORE', PED + Vector((-0.45, -0.25, 1.25)), 0.32, YEL, cam, 8)
        x7 = sl[7].matrix_world.translation.x if False else (sl[7].location.x + PED.x)
        tint_box('tdsbox', PED + Vector((sl[8].location.x, 0, z + 5 * BH)), (3 * BW + 0.02, BD + 0.03, 10 * BH + 0.03), 64, 200)
        label('t_30', '30% TAX', PED + Vector((sl[8].location.x, -0.4, z + 10 * BH + 0.35)), 0.24, RED, cam, 66)
        path_cam(cam, 1, 126, lambda u: (-1.4 + 2.2 * smooth(u), -4.7 + 0.25 * u, 1.75 - 0.15 * u), lambda u: (0.1, -1.8, 0.62), lens_fn=lambda u: 30 + 4 * u)
        render_shot(s, cam, 'K3', 126, A)
    elif SHOT == 'K4':
        cam = cam_new(19)
        for i, sx in enumerate((7, 8, 9)):
            into_vault(sl[sx], 18 + i * 4, 62 + i * 4, mouth, lift=1.2)
        lb = label('t_tds', '30 LAKH • TDS', Vector((0, 0, 0)), 0.22, RED, cam, 18)
        # label rides above the moving slices
        bpy.context.view_layer.update()
        p0 = PED + Vector((sl[8].location.x, -0.2, z + 10 * BH + 0.35)); m = Vector(mouth) + Vector((0, 0, 2.0))
        for k in range(9):
            u = k / 8; e = smooth(u)
            lb.location = p0.lerp(m, e) + Vector((0, 0, 1.2 * math.sin(math.pi * e))); lb.keyframe_insert('location', frame=int(18 + 46 * u))
        lb.location = m; lb.keyframe_insert('location', frame=110)
        C.vis(lb, [(18, 112)])
        label('t_70', '70 LAKH BACHE', PED + Vector((-0.4, -0.25, 1.25)), 0.26, GRN, cam, 96)
        gm = bpy.data.materials['vault_gold']; glow_pulse(gm, 66, 100, 2.5, 12, period=10)
        path_cam(cam, 1, 150, lambda u: (1.35 + 0.15 * u, -5.4 + 0.3 * u, 1.85), lambda u: (1.45, -1.2, 1.25))
        render_shot(s, cam, 'K4', 150, A)
    else:  # K6 surcharge + cess
        for sx in (7, 8, 9):
            C.vis(sl[sx], [(9000, 9001)])
        cam = cam_new(19)
        # surcharge: top 3 bundles of slice 6
        bs = [o for o in sl[6].children if '_strap' not in o.name]
        bs.sort(key=lambda o: o.location.z)
        for i, b in enumerate(bs[-3:]):
            into_vault(b, 22 + i * 5, 62 + i * 5, mouth, lift=0.9, depth=0.8)
        label('t_sur', '+₹3 L SURCHARGE', PED + Vector((0.9, -0.3, 1.85)), 0.13, YEL, cam, 8)
        # cess: one bundle + a thin pack from slice 5
        bc = sorted([o for o in sl[5].children if '_strap' not in o.name], key=lambda o: o.location.z)
        into_vault(bc[-1], 96, 136, mouth, lift=0.9, depth=0.8)
        thin = bundle('cess_thin', coll, Vector((0, 0, 0)))
        thin.scale = (1, 1, 0.32); thin.parent = sl[5]; thin.location = bc[-2].location + Vector((0, 0, BH * 0.66))
        C.vis(thin, [(0, 99)])
        bc[-1].location.z += 0  # (cess bundle on top)
        thin2 = bundle('cess_thin2', coll, Vector((0, 0, 0))); thin2.scale = (1, 1, 0.32)
        thin2.location = PED + Vector((sl[5].location.x, 0, z + 10 * BH + 0.02)); C.vis(thin2, [(0, 100)])
        into_vault(thin2, 100, 140, mouth, lift=0.9, depth=0.8)
        label('t_cess', '+₹1.32 L CESS', PED + Vector((0.9, -0.3, 1.35)), 0.13, YEL, cam, 92)
        gm = bpy.data.materials['vault_gold']; glow_pulse(gm, 60, 280, 2.5, 12, period=10)
        path_cam(cam, 1, 300, lambda u: (1.35 + 0.2 * u, -5.4 + 0.45 * u, 1.85), lambda u: (1.45, -1.2, 1.25 + 0.15 * u))
        render_shot(s, cam, 'K6', 300, A)

elif SHOT == 'K5':
    # winner seated, worried
    set_basic('scr_win.png', vault_on=False, ped=False)
    w = winner(); w.play('m_sit_chair_idle_nervous_01', 1, 100)
    w.face(1, 'worried', 0.9); w.blinks(1, 84)
    rb.finalize(w)
    host_setup(80)
    cam = cam_new(42)
    hd = WIN + Vector((0, 0, 1.2))
    path_cam(cam, 1, 84, lambda u: (hd.x - 1.25 + 0.15 * u, hd.y - 1.0 + 0.1 * u, 1.3), lambda u: (hd.x, hd.y, 1.12))
    render_shot(s, cam, 'K5', 84, A)

elif SHOT == 'K7':
    # big screen: cheque 1 crore -> A/C credit 65.68 lakh; over-the-shoulder of winner
    set_basic('scr_cheque.png', vault_on=False, ped=False, seat=False)
    screen_swap(132, 'scr_credit.png')
    w = winner(loc=Vector((0.55, 3.4, 0)), yaw=180)
    w.play('m_idle_neutral_01', 1, 134); w.play('m_idle_nervous_01', 132, 80)
    rb.pose_add(w, 140, {'Head': (12, 0, 0)}, ramp=8)
    rb.finalize(w)
    cam = cam_new(26)
    path_cam(cam, 1, 190, lambda u: (1.55 - 0.2 * u, 1.55 + 0.45 * u, 1.5), lambda u: (0.0, 7.6, 2.75))
    render_shot(s, cam, 'K7', 190, A)

elif SHOT == 'K8':
    # winner close-up: "65 lakh-pati"
    set_basic('scr_credit.png', vault_on=False, ped=False)
    w = winner(loc=WIN + Vector((0.05, -0.62, 0)), yaw=-38)
    w.play('m_gestic_talk_nervous_01', 1, 130)
    w.face(1, 'sad'); w.blinks(1, 120); w.talk(10, 40, 0.4)
    rb.finalize(w)
    cam = cam_new(48)
    hd = WIN + Vector((0.05, -0.62, 1.5))
    path_cam(cam, 1, 120, lambda u: (hd.x - 1.0 + 0.15 * u, hd.y - 1.3 + 0.2 * u, 1.52), lambda u: (hd.x, hd.y, 1.32))
    render_shot(s, cam, 'K8', 120, A)

elif SHOT == 'K9':
    # 7 crore pile: 4 bottom + 3 top blocks at half scale; 2.7 blocks go to the vault
    z, mouth = set_basic('scr_win.png')
    host_setup(290); w = winner(); w.play('m_sit_chair_idle_nervous_01', 1, 290); rb.finalize(w)
    grp = target('pile', PED + Vector((0, 0, z)), coll); grp.scale = (0.5, 0.5, 0.5)
    blocks = []
    W1 = 10 * BW
    for i in range(4):
        r, sl = crore_block('b%d' % i, coll, (0, 0, 0), seed=i); r.parent = grp; r.location = ((i - 1.5) * (W1 + 0.04), 0, 0); blocks.append((r, sl))
    for i in range(3):
        r, sl = crore_block('t%d' % i, coll, (0, 0, 0), seed=10 + i); r.parent = grp; r.location = ((i - 1.0) * (W1 + 0.04), 0, 10 * BH * 1.01 + 0.01); blocks.append((r, sl))
    cam = cam_new(19)
    label('t_7cr', '₹7 CRORE', PED + Vector((0, -0.3, 1.55)), 0.3, YEL, cam, 6)
    # top-right two blocks whole + 7 slices of top-left
    order = [blocks[6][0], blocks[5][0]] + blocks[4][1][3:]
    for i, o in enumerate(order):
        into_vault(o, 140 + i * 5, 180 + i * 5, mouth, lift=1.4, depth=1.0)
    lb = label('t_27', '₹2.7 CR+ TAX', Vector(mouth) + Vector((-0.7, -0.5, 2.05)), 0.17, RED, cam, 178)
    gm = bpy.data.materials['vault_gold']; glow_pulse(gm, 180, 270, 2.5, 14, period=10)
    path_cam(cam, 1, 282, lambda u: (1.3 + 0.25 * u, -5.5 + 0.4 * u, 1.9), lambda u: (1.45, -1.2, 1.2))
    render_shot(s, cam, 'K9', 282, A)

elif SHOT == 'K10':
    # push into the vault: piles of cash glowing gold -> "asli crorepati = sarkar"
    z, mouth = set_basic('scr_win.png')
    host_setup(120)
    d = Vector((math.cos(math.radians(35)), math.sin(math.radians(35)), 0))
    rnd = random.Random(5)
    for i in range(90):
        p = Vector(mouth) + d * rnd.uniform(0.15, 1.2) + Vector((-d.y, d.x, 0)) * rnd.uniform(-0.8, 0.8)
        bundle('vb%d' % i, coll, p + Vector((0, 0, BH / 2 + rnd.randint(0, 6) * BH)), rz=rnd.uniform(-1, 1))
    C.point('vault_light', Vector(mouth) + d * 0.6 + Vector((0, 0, 1.8)), 400, color=(1.0, 0.75, 0.35), radius=0.3)
    cam = cam_new(24)
    m = Vector(mouth)
    path_cam(cam, 1, 110, lambda u: tuple(m - d * (4.2 - 2.4 * smooth(u)) + Vector((0, -0.6 * (1 - u), 1.6 - 0.2 * u))),
             lambda u: tuple(m + d * 0.6 + Vector((0, 0, 1.1))))
    render_shot(s, cam, 'K10', 110, A)

elif SHOT == 'K11':
    # wide: sad winner in hot seat, host, screen shows A/C credit -> loops back to K1
    z, mouth = set_basic('scr_credit.png')
    blk, sl = crore_block('cr1', coll, PED + Vector((0, 0, z)), seed=1)
    for sx in (7, 8, 9):
        C.vis(sl[sx], [(9000, 9001)])
    for b in sorted([o for o in sl[6].children if '_strap' not in o.name], key=lambda o: o.location.z)[-4:]:
        C.vis(b, [(9000, 9001)])
    w = winner(); w.play('m_sit_chair_idle_neutral_01', 1, 130); w.face(1, 'sad'); rb.finalize(w)
    host_setup(130, gestures=[(30, 100, 'R')])
    cam = cam_new(22)
    path_cam(cam, 1, 110, lambda u: (0.6 - 0.2 * u, -5.3 + 0.4 * u, 2.4 - 0.15 * u), lambda u: (0.2, 0.2, 1.0))
    render_shot(s, cam, 'K11', 110, A)

elif SHOT == 'TH':
    # thumbnail stills: winner cheering, close, confetti, big screen behind
    z, mouth = set_basic('scr_win.png', vault_on=False, ped=False)
    w = winner(loc=WIN + Vector((0.05, -0.62, 0)), yaw=28)
    w.play('m_cheer_01', 1, 130, blend=1)
    w.face(1, 'smile'); w.face(12, 'shout', 1.0); w.blinks(1, 5)
    rb.finalize(w)
    host_setup(130, gestures=[(20, 110, 'clap')])
    confetti(coll, WIN + Vector((-0.4, -0.6, 0)), 1, 125, n=400, radius=2.2)
    cam = cam_new(30)
    wp = WIN + Vector((0.05, -0.62, 0))
    path_cam(cam, 1, 120, lambda u: (wp.x + 0.95, wp.y - 2.2, 1.0), lambda u: (wp.x - 0.15, wp.y, 1.42))
    render_shot(s, cam, 'TH', 24, A, step=6, f0=34)
