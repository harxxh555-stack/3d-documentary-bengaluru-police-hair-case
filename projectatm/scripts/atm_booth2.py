"""H6: guy2 on phone forgets the cash -> ATM slurps it back, he turns in shock (120 f)
H7: close-up THANK YOU screen, card ejects (60 f)
python3 atm_booth2.py -- shot=H6 [probe]"""
from atm_lib import *
A = parse_args()
SHOT = A.get('shot', 'H6')
s = setup(res=0.6, spp=int(A.get('spp', 12)), exp=-0.25, frame_end=200)
s.render.motion_blur_shutter = 0.35; s.render.use_motion_blur = True
coll = C.collection('SET')
B = booth(coll)
a = B['atm']
cast = C.collection('CAST')
bpy.context.view_layer.update()
cash = a['cashslot_w'](); cs = a['cardslot_w']()
cam = C.camera('cam', lens=28); s.camera = cam
s.render.resolution_x, s.render.resolution_y = 1080, 1920

if SHOT == 'H6':
    show_screen(a, [('scr_take', 1, 58), ('scr_retract', 58, 200)])
    shutter_open(a, -20, f_close=66, dur=5)
    show_screen(B['dep'], [('scr_welcome', 1, 200)])
    g = guy2(cast)
    g.place(1, (0.98, HY + 0.32), 60)                 # back to the ATM, looking out of the glass
    g.play('m_cell_phone_talk_01', 1, 82, blend=1)
    g.face(1, 'smile', 0.5); g.blinks(1, 200)
    ph = C.box('phone', (0.072, 0.15, 0.008), (0, 0, 0), C.mat('phone_black', (0.004, 0.004, 0.005), rough=0.18, coat=0.8), cast)
    rb.hold(g, ph, 'R', offset=(0.0, 0.02, 0.03), rot=(0, 0, 90)); ph.scale = ph.scale * 0.55
    scr_ph = C.box('phone_scr', (0.064, 0.135, 0.002), (0, 0, 0), emit_mat('phone_glow', (0.35, 0.55, 1.0), 2.5), cast)
    scr_ph.parent = ph; scr_ph.location = (0, 0, 0.0046)
    # turns back at the ATM when the shutter clunks
    g.face_dir(72, (0.2, HY), frames=18)
    g.play('m_idle_neutral_01', 80, 120, blend=8)
    g.face(80, 'shock', 1.0, ramp=4)
    rb.pose_add(g, 84, {'Head': (-8, 0, 0), 'Spine2': (-6, 0, 0)}, ramp=5, hold=118)
    # the forgotten stack sticks out of the slot ... then gets pulled in
    stk = target('stk', cash + Vector((0.17, 0.0, -0.002)), cast)
    print('CASH', cash, 'SH', a['shutter'].matrix_world.translation)
    for i in range(12):
        nt = note('n%d' % i, cast); nt.parent = stk; nt.location = (0, (i % 3 - 1) * 0.004, 0.001 * i); nt.scale = (1.25, 1.25, 1.25)
        nt.rotation_euler = (0, math.radians(-i * 1.2), math.radians((i - 5.5) * 2.2))
    for fr, dx in ((1, 0.17), (46, 0.17), (50, 0.18), (60, -0.12)):
        stk.location = cash + Vector((dx, 0, -0.002)); stk.keyframe_insert('location', frame=fr)
    # small wiggle before the slurp
    for fr, rz in ((44, 0), (47, 4), (50, -3), (53, 0)):
        stk.rotation_euler = (0, math.radians(-8), math.radians(rz)); stk.keyframe_insert('rotation_euler', frame=fr)
    C.vis(stk, [(1, 61)])
    for c_ in stk.children: C.vis(c_, [(1, 61)])
    rb.finalize(g)
    # low by the cash slot, stack in the foreground, him behind looking out
    path_cam(cam, 1, 120, lambda u: (1.15 - 0.06 * u, HY - 0.6 + 0.04 * u, 1.5 + 0.02 * u),
             lambda u: (0.6, HY + 0.12, 1.1 + 0.1 * u), step=6)
    cam.data.lens = 21
    render_shot(s, cam, 'H6', 120, A, f0=1)
elif SHOT == 'H7':
    show_screen(a, [('scr_thanks', 1, 200)])
    show_screen(B['dep'], [('scr_welcome', 1, 200)])
    cd = card('card_out', cast); cd.rotation_euler = (0, math.radians(-19), 0)
    for fr, dx in ((1, -0.06), (12, -0.06), (24, 0.06), (60, 0.065)):
        cd.location = cs + Vector((dx, 0, 0.014)); cd.keyframe_insert('location', frame=fr)
    scr = a['screen_w']()
    mid = (scr + cs) / 2
    path_cam(cam, 1, 60, lambda u: mid + Vector((0.62 - 0.14 * smooth(u), 0.05, 0.12)),
             lambda u: mid + Vector((0, 0.02 * u, 0.02)), step=4)
    cam.data.lens = 30
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2
    fe = target('focus7', (scr + cs) / 2 + Vector((0.02, 0.0, -0.02)), cast); cam.data.dof.focus_object = fe
    render_shot(s, cam, 'H7', 60, A, f0=1)
