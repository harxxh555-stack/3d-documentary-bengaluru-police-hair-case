"""Booth shots on one master timeline.
H1 walk-in humming (master 1-90) | H2 card + keypad (150-194) | H3 cash bloom (195-239) | H5 take cash (240-359)
python3 atm_booth.py -- shot=H1 [probe] [pq=..] [spp=..]"""
from atm_lib import *
from mathutils import Quaternion
A = parse_args()
SHOT = A.get('shot', 'H1')
s = setup(res=0.6, spp=int(A.get('spp', 12)), exp=-0.25, frame_end=400)
s.render.motion_blur_shutter = 0.35; s.render.use_motion_blur = True
coll = C.collection('SET')
DOOR_F = 58
B = booth(coll)
a = B['atm']
show_screen(a, [('scr_welcome', 1, 152), ('scr_pin', 152, 176), ('scr_wait', 176, 196), ('scr_take', 196, 340), ('scr_thanks', 340, 400)])
show_screen(B['dep'], [('scr_welcome', 1, 400)])
shutter_open(a, 196)
cast = C.collection('CAST')
h = hero(cast)
# ---------------- walk in (funny strut) with hum head-bob
h.place(-100, (BX + 1.1, -4.3), 0)
end = h.walk([(BX + 0.95, -0.25), (BX - 0.6, 0.12), (0.62, HY - 0.02)], start=-100, clip='m_walk_funny_01', blend=4, ease=14)
print('walk ends', end)
F_D = None
for fr in range(-100, end):
    s.frame_set(fr)
    if h.root.matrix_world.translation.x < BX + 0.35:
        F_D = fr; break
print('at door', F_D)
door = B['door']
for fr, y in ((F_D - 28, 0), (F_D - 16, 0.9), (F_D + 40, 0.9), (F_D + 54, 0)):
    door.location.y = y; door.keyframe_insert('location', frame=fr)
hum_bob(h, -100, end, bpm=112, amp=1.2)
h.face_dir(end, (-1.0, HY - 0.02), frames=10)
h.play('m_idle_neutral_01', end, 400 - end, blend=10)
h.blinks(1, 400)
h.face(1, 'smile', 0.6)
# ---------------- card insert (right hand) + keypad taps
bpy.context.view_layer.update(); print('KP', a['keypad_w'](), a['cashslot_w']())
cs = a['cardslot_w'](); kp = a['keypad_w'](); cash = a['cashslot_w']()
tr = target('tgt_r', (0, 0, 0), cast)
P0 = Vector((0.38, HY + 0.17, 1.0))           # hand in front of chest
keys = [(150 - 14, P0), (143, cs + Vector((0.17, 0, 0.0))), (148, cs + Vector((0.13, 0, -0.005))), (155, cs + Vector((0.18, -0.03, 0.02)))]
taps = [(-0.02, -0.02), (0.02, 0.0), (0.0, 0.02), (0.02, -0.02)]
f = 160
for i, (dy, dz) in enumerate(taps):
    p = kp + Vector((0.10, dy, dz - 0.01))
    keys += [(f, p + Vector((0.05, 0, 0.02))), (f + 3, p), (f + 5, p + Vector((0.05, 0, 0.02)))]
    f += 5
keys += [(f + 6, P0 + Vector((0, 0.05, 0.05)))]
for fr, p in keys:
    tr.location = p; tr.keyframe_insert('location', frame=fr)
IK1 = (140, f + 4)
# card follows the target, then slides into the slot and disappears
cd = card('card', cast)
rb.hold(h, cd, 'R', offset=(0.0, 0.03, -0.02), rot=(90, 0, 0))
C.vis(cd, [(100, 147)])
cd2 = card('card2', cast); cd2.rotation_euler = (0, math.radians(-19), 0)
for fr, dx in ((147, 0.06), (152, -0.03)):
    cd2.location = cs + Vector((dx, 0, 0)); cd2.keyframe_insert('location', frame=fr)
C.vis(cd2, [(147, 153)])
# shoulder shimmy while typing (still humming)
for fr, sgn in ((160, 1), (165, -1), (170, 1), (175, -1)):
    rb.pose_add(h, fr, {'Spine2': (0, 5 * sgn, 6 * sgn), 'Head': (4, 6 * sgn, 0)}, ramp=3)
rb.pose_add(h, 182, {'Spine2': (0, 0, 0), 'Head': (0, 0, 0)}, ramp=5)
# ---------------- cash bloom (shutter at 196, slow-mo fan 198-232)
N = 13
stack = target('stack', cash + Vector((0.12, 0.03, 0.02)), cast); stack.rotation_euler = (0, 0, math.radians(50))
pivots = []
for i in range(N):
    pv = target('pv%d' % i, (0, 0, 0), cast); pv.parent = stack; pv.rotation_mode = 'QUATERNION'
    nt = note('note%d' % i, cast); nt.parent = pv; nt.location = (0.075, 0, 0.0004 * i)
    phi = math.radians(-84 + 168 * i / (N - 1))
    # start: lying flat, pointing out of the slot (+X) -> end: radial in the YZ plane, face toward +X
    q0 = Quaternion()
    xr = Vector((0, math.sin(phi), math.cos(phi)))
    zr = Vector((1, 0, 0.0)).normalized()
    yr = zr.cross(xr)
    q1 = Matrix((xr, yr, zr)).transposed().to_quaternion()
    tilt = Quaternion(Vector((0, 1, 0)), math.radians(-28))      # lean the fan back toward the screen
    q1 = tilt @ q1
    d = int(i * 1.5)
    pv.rotation_quaternion = q0; pv.location = (-0.06, 0, 0); pv.keyframe_insert('rotation_quaternion', frame=198 + d); pv.keyframe_insert('location', frame=198 + d)
    pv.location = (0.0, 0, 0); pv.keyframe_insert('location', frame=206 + d)
    pv.rotation_quaternion = q0.slerp(q1, 0.25); pv.keyframe_insert('rotation_quaternion', frame=206 + d)
    pv.rotation_quaternion = q1; pv.keyframe_insert('rotation_quaternion', frame=226 + d)
    # unfreeze: fan closes into a neat stack (H5)
    pv.keyframe_insert('rotation_quaternion', frame=250)
    pv.rotation_quaternion = q0; pv.keyframe_insert('rotation_quaternion', frame=262 + d // 3)
    pv.location = (0.03, 0, 0); pv.keyframe_insert('location', frame=262 + d // 3)
    pivots.append(pv)
    C.vis(nt, [(197, 400)])
glow = C.point('bloom_glow', cash + Vector((0.12, 0, 0.12)), 0, (1.0, 0.85, 0.55), radius=0.15)
for fr, e in ((196, 0), (204, 40), (232, 25), (250, 10), (262, 0)):
    glow.data.energy = e; glow.data.keyframe_insert('energy', frame=fr)
# face: shock at the bloom, smile when he grabs it
h.face(204, 'shock', 1.0, ramp=4)
rb.pose_add(h, 208, {'Head': (-10, 0, 0), 'Spine2': (-8, 0, 0)}, ramp=6, hold=248)
# ---------------- H5: grab stack with right hand, lift it, happy
tr2 = tr
GRAB = ((262, P0), (272, cash + Vector((0.19, 0.03, 0.02))), (280, cash + Vector((0.19, 0.03, 0.02))))
for fr, p in GRAB:
    tr2.location = p; tr2.keyframe_insert('location', frame=fr)
for fr, p in ((262, stack.location.copy()), (276, stack.location + Vector((0.08, 0, 0)))):
    stack.location = p; stack.keyframe_insert('location', frame=fr)
stack.keyframe_insert('location', frame=278)
h.face(282, 'smile', 1.0, ramp=6)
h.play('m_cheer_01', 288, 90, blend=10)
h.face_dir(286, (1.6, 1.5), frames=14)
rb.finalize(h)
_c = h.arm.pose.bones['Bip01 R Forearm'].constraints.new('IK'); _c.target = tr; _c.chain_count = 2; _c.use_tail = True
for fr, v in ((IK1[0] - 8, 0), (IK1[0], 1), (IK1[1], 1), (IK1[1] + 8, 0), (260, 0), (268, 1), (280, 1), (292, 0)):
    _c.influence = v; _c.keyframe_insert('influence', frame=fr)
ik_fix(h, tr, dict([(f_, p_) for f_, p_ in keys + list(GRAB) if f_ >= IK1[0] and (f_ <= IK1[1] or f_ >= 268)]))
for fr in range(279, 362):
    s.frame_set(fr)
    stack.location = hand_pos(h) + Vector((-0.06, 0, -0.02)); stack.keyframe_insert('location', frame=fr)
for fr, p_ in keys + list(GRAB):
    s.frame_set(fr); print('HANDCHK', fr, tuple(round(v, 3) for v in hand_pos(h)), tuple(round(v, 3) for v in p_))

# ---------------- cameras
cam = C.camera('cam', lens=28); s.camera = cam
s.render.resolution_x, s.render.resolution_y = 1080, 1920
if SHOT == 'H1':
    # low front tracking on the footpath, he struts toward us then turns into the door
    H0 = F_D - 74
    def hp(u):
        s.frame_set(int(H0 + u * 89)); return h.root.matrix_world.translation.copy()
    path_cam(cam, H0, H0 + 89, lambda u: (BX + 2.3 - 0.3 * u, 1.9 - 0.5 * u, 0.95 + 0.1 * u),
             lambda u: hp(u) + Vector((0, 0, 1.2)), step=3)
    cam.data.lens = 30
    render_shot(s, cam, 'H1', 90, A, f0=H0)
elif SHOT == 'H2':
    # over-the-shoulder, slightly from the left, card slot + keypad + screen
    path_cam(cam, 138, 194, lambda u: (1.05 - 0.1 * u, HY + 0.85 - 0.05 * u, 1.45), lambda u: (0.2, HY + 0.1, 1.12), step=4)
    cam.data.lens = 32
    render_shot(s, cam, 'H2', 57, A, f0=138)
elif SHOT == 'H3':
    # low angle by the cash slot looking up at the fan and his face
    path_cam(cam, 195, 239, lambda u: (0.70 + 0.03 * u, 1.24 - 0.10 * u, 1.22 + 0.03 * u),
             lambda u: (0.38, HY - 0.02, 1.22 + 0.05 * u), step=4)
    cam.data.lens = 24
    render_shot(s, cam, 'H3', 45, A, f0=195)
elif SHOT == 'H5':
    path_cam(cam, 240, 359, lambda u: (1.25 + 0.3 * u, 1.30 - 0.1 * u, 1.35 + 0.05 * u), lambda u: (0.45, HY, 1.15 + 0.2 * smooth(u)), step=6)
    cam.data.lens = 24
    render_shot(s, cam, 'H5', 120, A, f0=240)
