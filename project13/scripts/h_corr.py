"""Hotel corridor with the towel-only couple (reference-style hook).
h01 (local 1-98): room door opens; the couple steps out in towels, looks down the corridor at the floor sign,
which flickers from '14' to a red '13'; they freeze in shock.
h04 (local 101-180): close on their door; the brass number plate '1407' spins to '1307'; both jump, then
rush back inside and the door slams."""
import sys, math
sys.path.insert(0, '/home/user/project13/scripts')
from h13lib import *
from h13lib import C
import rb, towel

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=180)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.45   # real camera shutter blur
s.view_settings.exposure = 1.1
coll = C.collection('SET_corr'); cast = C.collection('CAST')
# ------------------------------------------------------------------ materials
wallp = C.mat('corr_wallpaper', (0.80, 0.72, 0.58), rough=0.75, kind='weave', bump=0.15)
wain = C.mat('corr_wainscot', (0.22, 0.12, 0.07), rough=0.4, coat=0.4, kind='weave', bump=0.08)
carpet = C.mat('corr_carpet', (0.32, 0.05, 0.07), rough=0.95, kind='knit', bump=0.4)
border = C.mat('corr_border', (0.75, 0.55, 0.22), rough=0.9, kind='knit', bump=0.3)
ceil = C.mat('corr_ceiling', (0.92, 0.90, 0.86), rough=0.85)
doorm = C.mat('door_wood', (0.28, 0.15, 0.08), rough=0.35, coat=0.5, kind='weave', bump=0.06)
brass = C.mat('brass', (0.86, 0.66, 0.30), metal=1.0, rough=0.22)
W = 2.4; L = 22.0                      # corridor width (x) and length (y: -16..6)
Y0, Y1 = -16.0, 6.0
C.box('c_floor', (W, L, 0.05), (0, (Y0 + Y1) / 2, -0.025), carpet, coll)
for sx in (-1, 1):
    C.box('c_border%d' % sx, (0.16, L, 0.006), (sx * 0.95, (Y0 + Y1) / 2, 0.003), border, coll)
    # the +x wall has a real doorway for room 1407 (y -0.55..0.55, 2.25 high); the -x wall is continuous
    spans = [(Y0, Y1)] if sx < 0 else [(Y0, -0.55), (0.55, Y1)]
    for si, (ya, yb) in enumerate(spans):
        C.box('c_wall%d_%d' % (sx, si), (0.1, yb - ya, 2.9), (sx * W / 2, (ya + yb) / 2, 1.45), wallp, coll)
        C.box('c_wain%d_%d' % (sx, si), (0.04, yb - ya, 0.95), (sx * (W / 2 - 0.06), (ya + yb) / 2, 0.475), wain, coll)
        C.box('c_rail%d_%d' % (sx, si), (0.06, yb - ya, 0.05), (sx * (W / 2 - 0.07), (ya + yb) / 2, 0.96), wain, coll)
    if sx > 0:
        C.box('c_lintel', (0.1, 1.1, 0.65), (W / 2, 0, 2.25 + 0.325), wallp, coll)
C.box('c_ceiling', (W, L, 0.05), (0, (Y0 + Y1) / 2, 2.9), ceil, coll)
C.box('c_end', (W, 0.1, 2.9), (0, Y0, 1.45), wallp, coll)
C.box('c_back', (W, 0.1, 2.9), (0, Y1, 1.45), wallp, coll)
# ceiling downlights + wall sconces
for i in range(9):
    y = Y0 + 1.5 + i * 2.5
    C.cyl('dl%d' % i, 0.07, 0.01, (0, y, 2.875), emit_mat('dl', (1.0, 0.85, 0.65), 10), coll, verts=20)
    C.spot('dls%d' % i, (0, y, 2.85), (0, y, 0), 140, size_deg=80, blend=0.8, color=(1.0, 0.82, 0.6))
# doors along both walls (room numbers 1401..1412); the couple's room is 1407 at (+x wall, y=0)
plates = {}
for i in range(6):
    for sx in (-1, 1):
        y = Y0 + 2.5 + i * 3.4 + (0.9 if sx > 0 else 0)
        num = 1401 + i * 2 + (1 if sx > 0 else 0)
        if sx > 0 and abs(y - 0.0) < 1.5:
            continue
        C.box('door%d' % num, (0.06, 0.95, 2.15), (sx * (W / 2 - 0.03), y, 1.075), doorm, coll, bevel=0.01)
        C.box('dframe%d' % num, (0.07, 1.1, 2.25), (sx * (W / 2 - 0.01), y, 1.125), wain, coll)
        C.cyl('knob%d' % num, 0.025, 0.06, (sx * (W / 2 - 0.09), y - 0.35 * sx, 1.0), brass, coll, verts=12, rot=(0, math.radians(90), 0))
        t = C.text3d('dnum%d' % num, str(num), (sx * (W / 2 - 0.08), y, 1.62), size=0.07, m=brass, coll=coll,
                     rot=(math.radians(90), 0, math.radians(90 if sx < 0 else -90)), extrude=0.003, font=FONT_B)
for i in range(4):
    for sx in (-1, 1):
        y = Y0 + 4.2 + i * 4.8
        C.box('art%d_%d' % (i, sx), (0.03, 0.7, 0.5), (sx * (W / 2 - 0.05), y, 1.65), C.mat('art_frame', (0.7, 0.55, 0.25), metal=0.8, rough=0.3), coll)
        C.box('artc%d_%d' % (i, sx), (0.035, 0.6, 0.4), (sx * (W / 2 - 0.05), y, 1.65), C.mat('art_canvas%d' % ((i + sx) % 3), [(0.25, 0.35, 0.45), (0.55, 0.35, 0.2), (0.3, 0.4, 0.3)][(i + sx) % 3], rough=0.8), coll)
        C.box('sconce%d_%d' % (i, sx), (0.08, 0.14, 0.26), (sx * (W / 2 - 0.08), y + 1.4, 1.95), emit_mat('sconce_glow', (1.0, 0.78, 0.5), 5), coll)
        _pl = bpy.data.lights.new('scl%d_%d' % (i, sx), 'POINT'); _pl.energy = 25; _pl.color = (1.0, 0.75, 0.5); _pl.shadow_soft_size = 0.2
        _po = bpy.data.objects.new('scl%d_%d' % (i, sx), _pl); _po.location = (sx * (W / 2 - 0.3), y + 1.4, 1.95); coll.objects.link(_po)
# ---- lived-in detail: room-service tray, housekeeping cart, shoes, plant, skirting
_steel = C.mat('steel', (0.75, 0.75, 0.76), metal=1.0, rough=0.25)
_china = C.mat('china', (0.95, 0.94, 0.92), rough=0.15, coat=0.6)
_glass = C.mat('glass', (0.9, 0.95, 0.95), rough=0.02, transmission=1.0)
_wood2 = C.mat('tray_wood', (0.35, 0.2, 0.1), rough=0.4, coat=0.4, kind='weave', bump=0.05)
TX, TY = -0.92, -2.6
C.box('rs_tray', (0.42, 0.32, 0.025), (TX, TY, 0.0125), _wood2, coll, bevel=0.006)
C.cyl('rs_plate', 0.11, 0.012, (TX + 0.05, TY, 0.032), _china, coll, verts=32)
C.sphere('rs_cloche', 0.095, (TX + 0.05, TY, 0.038), _steel, coll, scale=(1, 1, 0.7))
C.cyl('rs_glass1', 0.03, 0.10, (TX - 0.13, TY + 0.08, 0.075), _glass, coll, verts=20)
C.cyl('rs_glass2', 0.03, 0.10, (TX - 0.13, TY - 0.06, 0.075), _glass, coll, verts=20)
C.box('rs_napkin', (0.12, 0.08, 0.01), (TX - 0.12, TY + 0.0, 0.03), C.mat('napkin', (0.9, 0.9, 0.88), rough=0.9, kind='knit', bump=0.2), coll, rot=(0, 0, 0.4))
HX, HY = 0.78, -8.6                       # housekeeping cart
_cart = C.mat('cart_body', (0.12, 0.12, 0.13), rough=0.5)
C.box('hk_frame', (0.5, 1.0, 0.95), (HX, HY, 0.52), _cart, coll, bevel=0.01)
for _z in (0.25, 0.55, 0.85):
    for _j in range(4):
        C.box('hk_tw%d_%d' % (int(_z * 100), _j), (0.42, 0.2, 0.09), (HX - 0.02, HY - 0.36 + _j * 0.24, _z + 0.13), C.mat('towel_stack', (0.97, 0.97, 0.95), rough=1.0, kind='knit', bump=0.3), coll, bevel=0.02)
C.sphere('hk_bag', 0.28, (HX, HY + 0.68, 0.45), C.mat('laundry_bag', (0.55, 0.55, 0.6), rough=0.9, kind='knit', bump=0.3), coll, scale=(0.8, 0.6, 1.3))
for _w in (-1, 1):
    for _v in (-1, 1):
        C.cyl('hk_wheel%d%d' % (_w, _v), 0.05, 0.03, (HX + _w * 0.2, HY + _v * 0.42, 0.05), _cart, coll, verts=16, rot=(0, math.radians(90), 0))
for _i, _dy in enumerate((-0.07, 0.07)):   # pair of shoes left outside a door
    C.box('shoe%d' % _i, (0.27, 0.10, 0.08), (-1.0, -6.0 + _dy, 0.04), C.mat('shoe_leather', (0.12, 0.07, 0.04), rough=0.3, coat=0.5), coll, bevel=0.03, rot=(0, 0, math.radians(8 * (_i * 2 - 1))))
C.cyl('plant_pot', 0.2, 0.45, (-0.95, Y0 + 0.5, 0.225), C.mat('pot', (0.85, 0.83, 0.78), rough=0.4), coll, verts=24)
for _i in range(9):
    _a = _i * 2.4
    C.sphere('plant_leaf%d' % _i, 0.16, (-0.95 + 0.12 * math.cos(_a), Y0 + 0.5 + 0.12 * math.sin(_a), 0.65 + 0.05 * (_i % 3)), C.mat('leaf', (0.08, 0.28, 0.08), rough=0.5, sss=0.1), coll, scale=(0.45, 0.25, 1.0))
for _sx in (-1, 1):
    C.box('skirting%d' % _sx, (0.02, L, 0.1), (_sx * (W / 2 - 0.085), (Y0 + Y1) / 2, 0.05), C.mat('skirt', (0.15, 0.08, 0.05), rough=0.4, coat=0.4), coll)
# couple's door 1407: hinged at y=-0.5 on the +x wall; room interior beyond (x>1.2)
DX = W / 2 - 0.03
for jy in (-0.53, 0.53):                                   # door jambs + header (open frame, not a slab)
    C.box('djamb1407_%d' % (jy > 0), (0.16, 0.06, 2.25), (DX + 0.03, jy, 1.125), wain, coll)
C.box('dhead1407', (0.16, 1.12, 0.08), (DX + 0.03, 0, 2.27), wain, coll)
C.box('dsill1407', (0.16, 1.0, 0.01), (DX + 0.03, 0, 0.005), wain, coll)
hinge = empty('hinge1407', (DX, -0.47, 0), coll)
dleaf = C.box('door1407', (0.06, 0.95, 2.15), (0, 0.47, 1.075), doorm, coll, bevel=0.01)   # local to the hinge
dknob = C.cyl('knob1407', 0.025, 0.06, (-0.06, 0.82, 1.0), brass, coll, verts=12, rot=(0, math.radians(90), 0))
parent([dleaf, dknob], hinge)
# number plate that spins (front 1407, back 1307), mounted on the wall next to the door
np_root = empty('np1407', (DX - 0.06, 0.78, 1.55), coll)
npb = C.box('np_body', (0.02, 0.30, 0.12), (0, 0, 0), C.mat('np_dark', (0.06, 0.05, 0.04), rough=0.3, coat=0.6), coll, bevel=0.005)
np_a = C.text3d('np_a', '1407', (-0.012, 0, 0), size=0.075, m=brass, coll=coll, rot=(math.radians(90), 0, math.radians(-90)), extrude=0.002, font=FONT_B)
np_b = C.text3d('np_b', '1307', (0.012, 0, 0), size=0.075, m=emit_mat('np_red', (1.0, 0.1, 0.06), 6), coll=coll, rot=(math.radians(90), 0, math.radians(90)), extrude=0.002, font=FONT_B)
parent([npb, np_a, np_b], np_root)
for f, a in ((101, 0), (118, 0), (121, -8), (134, 180 + 12), (139, 180 - 5), (143, 180)):
    k(np_root, f, rot=(0, 0, a))
npl = C.point('np_glow', (DX - 0.35, 0.78, 1.55), 0, (1.0, 0.1, 0.05), radius=0.05)
for f, e in ((132, 0), (138, 14), (180, 14)):
    npl.data.energy = e; npl.data.keyframe_insert('energy', frame=f)
# room interior behind the door
C.box('room_floor', (4, 4, 0.05), (DX + 2.0, 0, -0.02), C.mat('room_floor', (0.35, 0.22, 0.12), rough=0.4, coat=0.3, kind='weave', bump=0.1), coll)
C.box('room_wall', (0.1, 4, 2.9), (DX + 3.5, 0, 1.45), C.mat('room_wall', (0.85, 0.80, 0.72), rough=0.8), coll)
for ry in (-2.0, 2.0):
    C.box('room_side%d' % (ry > 0), (3.6, 0.1, 2.9), (DX + 1.8, ry, 1.45), C.mat('room_wall', (0.85, 0.80, 0.72), rough=0.8), coll)
C.box('room_ceil', (3.6, 4.0, 0.05), (DX + 1.8, 0, 2.9), C.mat('room_ceil', (0.92, 0.9, 0.86), rough=0.8), coll)
C.box('room_lamp', (0.3, 0.3, 0.5), (DX + 1.4, -1.6, 0.85), emit_mat('room_lamp', (1.0, 0.8, 0.55), 3), coll)
C.box('bed', (2.0, 1.8, 0.55), (DX + 2.4, 0.9, 0.28), C.mat('bedsheet', (0.95, 0.95, 0.93), rough=0.9, sheen=0.5), coll, bevel=0.05)
C.area('room_light', (DX + 2.0, 0, 2.6), 1.5, 120, (1.0, 0.8, 0.55), target=(DX + 1.0, 0, 0.8))
C.spot('body_key', (-0.75, 0.35, 2.3), (0.35, -0.85, 1.25), 70, size_deg=35, blend=0.9, color=(1.0, 0.86, 0.68))   # top-side key: muscle modelling
# corridor floor sign at the far end: '14' that flickers to red '13'
sgn = empty('fsign', (0, Y0 + 0.08, 2.35), coll)
C.box('fs_body', (1.2, 0.06, 0.42), (0, Y0 + 0.08, 2.35), C.mat('fs_black', (0.03, 0.03, 0.035), rough=0.25, coat=0.6), coll, bevel=0.01)
fs14 = C.text3d('fs14', 'FLOOR 14', (0, Y0 + 0.12, 2.35), size=0.2, m=emit_mat('fs_gold', (1.0, 0.82, 0.4), 4), coll=coll, rot=(math.radians(90), 0, math.radians(180)), extrude=0.003, font=FONT_B)
fs13 = C.text3d('fs13', 'FLOOR 13', (0, Y0 + 0.125, 2.35), size=0.2, m=emit_mat('fs_red', (1.0, 0.08, 0.05), 9), coll=coll, rot=(math.radians(90), 0, math.radians(180)), extrude=0.003, font=FONT_B)
C.vis(fs14, [(1, 57), (60, 62), (66, 67)]); C.vis(fs13, [(58, 59), (63, 65), (68, 180)])
redl = C.point('fs_redlight', (0, Y0 + 0.6, 2.2), 0, (1.0, 0.08, 0.05), radius=0.2)
for f, e in ((57, 0), (58, 80), (60, 0), (63, 80), (66, 0), (68, 120), (98, 120)):
    redl.data.energy = e; redl.data.keyframe_insert('energy', frame=f)
C.color_world((0.02, 0.018, 0.016), 1.0)

# ------------------------------------------------------------------ the couple
man = rb.Char('tman', cast); wom = rb.Char('twoman', cast)
# door opens 4-20 (swings into the room)
k(hinge, 1, rot=(0, 0, -30)); k(hinge, 9, rot=(0, 0, -100))   # already opening on frame 1 (hook)
man.place(1, (DX + 0.35, 0.0), 270)
man.walk([(0.45, -0.25), (0.2, -0.9)], 1, ease=6)
mt = man.t
man.play('m_idle_neutral_02', mt, 98 - mt, blend=8)
man.face_dir(mt, (0, Y0), 10)
wom.place(1, (DX + 0.95, 0.2), 270)
wom.play('f_idle_neutral_01', 1, 6, blend=1)
wom.walk([(0.75, 0.0), (0.8, -0.75)], 6, ease=8)
wt = wom.t
wom.play('f_idle_neutral_02', wt, 98 - wt, blend=8)
wom.face_dir(wt, (0, Y0), 10)
# shock at the red '13'
# frozen in shock, still facing the sign (no clip that turns them towards the lens)
man.face(1, 'smile', w=0.6); wom.face(1, 'smile', w=0.7)
man.face(68, 'shock', ramp=4); wom.face(69, 'shock', ramp=4)
man.blinks(1, 66, seed=2); wom.blinks(1, 66, seed=3)
man.face_dir(90, (0.2, Y0), 4); wom.face_dir(90, (0.8, Y0), 4)
man.place(98, (0.2, -0.9), None); wom.place(98, (0.8, -0.75), None)   # hold until the cut (h04 keys start at 101)
# ---- h04: they stand at the door looking at the plate, then rush back in
man.place(98.8, (0.2, -0.9), None); wom.place(98.8, (0.8, -0.75), None)     # instant cut: no motion-blur smear on frame 98
man.place(99, (0.15, 0.35), 90); wom.place(99, (0.72, -0.45), 70)    # settle frames for the cloth sim
man.place(101, (0.15, 0.35), 90); wom.place(101, (0.72, -0.45), 70)
man.play('m_idle_neutral_01', 101, 30, blend=1); wom.play('f_idle_neutral_02', 101, 30, blend=1)
man.face(101, 'neutral'); wom.face(101, 'neutral')
man.face(138, 'shock', ramp=3); wom.face(139, 'shock', ramp=3)
man.play('m_idle_nervous_01', 131, 12, blend=4); wom.play('f_idle_nervous_01', 131, 12, blend=4)
man.loc = man.root.location.copy(); man.yaw = math.radians(90)
wom.loc = wom.root.location.copy(); wom.yaw = math.radians(70)
man.place(146, (0.15, 0.35), 90); wom.place(146, (0.72, -0.45), 70)
wom.walk([(0.98, -0.2), (DX + 1.4, 0.1)], 146, clip='m_run_fast_01', ease=6)
man.walk([(0.75, 0.2), (DX + 1.2, -0.15)], 151, clip='m_run_fast_01', ease=6)
k(hinge, 101, rot=(0, 0, -100)); k(hinge, 162, rot=(0, 0, -100))
# ---- door slam: accelerating swing, hits the frame, rebounds (restitution 0.25) under the closer
_fps = 30.0; _phi, _om = -100.0, 0.0; _dt = 1 / 240.0; _t = 0.0; _keys = {}
_acc_push, _acc_closer, _e = 5000.0, 3000.0, 0.25
_fr = 162.0
while _fr <= 180.0:
    if not (_phi >= 0 and abs(_om) < 1e-6):
        _a = _acc_push if (_fr < 168.5 and _om >= 0) else _acc_closer
        _om += _a * _dt; _phi += _om * _dt
        if _phi >= 0:
            _phi = 0.0; _om = -_om * _e if abs(_om) > 20 else 0.0
    _fr += _dt * _fps
    if abs(_fr - round(_fr)) < 0.5 * _dt * _fps:
        _keys[int(round(_fr))] = _phi
for _f, _p in sorted(_keys.items()):
    k(hinge, _f, rot=(0, 0, _p))
set_interp(hinge, 'LINEAR')
print('door keys', {f: round(p, 1) for f, p in sorted(_keys.items())})
# ---- "Do Not Disturb" hanger on the corridor-side knob: pendulum driven by the door's real motion
dnd_piv = empty('dnd_pivot', (-0.075, 0.82, 1.0), coll); parent([dnd_piv], hinge)
_card = C.box('dnd_card', (0.006, 0.085, 0.20), (0, 0, -0.13), C.mat('dnd_card', (0.92, 0.88, 0.80), rough=0.5), coll, bevel=0.003)
_strip = C.box('dnd_strip', (0.007, 0.085, 0.05), (0, 0, -0.16), C.mat('dnd_red', (0.70, 0.05, 0.05), rough=0.5), coll)
_loop = C.box('dnd_loop', (0.006, 0.04, 0.03), (0, 0, -0.02), C.mat('dnd_card', (0.92, 0.88, 0.80), rough=0.5), coll)
parent([_card, _strip, _loop], dnd_piv)
_L, _g, _c = 0.13, 9.81, 1.2
_th, _thd = 0.0, 0.0
def _door_rad(fr):
    bpy.context.scene.frame_set(int(fr), subframe=fr - int(fr)); return hinge.rotation_euler.z
_prev = [_door_rad(1.0), _door_rad(1.0 + 1 / 8)]
_fr = 1.0 + 1 / 8; _sub = 1 / 8; _h = _sub / _fps
while _fr < 180.0:
    _nxt = _door_rad(_fr + _sub)
    _alpha = (_nxt - 2 * _prev[1] + _prev[0]) / (_h * _h)
    _at = _alpha * 0.82                       # tangential acceleration of the knob (m/s^2)
    _thdd = -(_g / _L) * math.sin(_th) + (_at / _L) * math.cos(_th) - _c * _thd
    _thd += _thdd * _h; _th += _thd * _h
    _th = max(-1.2, min(1.2, _th))
    _prev = [_prev[1], _nxt]; _fr += _sub
    if abs(_fr - round(_fr)) < 1e-6:
        dnd_piv.rotation_euler = (0, _th, 0); dnd_piv.keyframe_insert('rotation_euler', frame=int(round(_fr)))
bpy.context.scene.frame_set(1)
man.blinks(101, 136, seed=6); wom.blinks(101, 136, seed=7)
rb.finalize(man); rb.finalize(wom)
import body_fix
body_fix.deshirt(man)      # bare athletic torso/arms instead of the T-shirt shape
# real cloth towels: one simulated set per continuous stretch (h01a+h01b, then h04)
_tw = {}
for _tag, _rng in (('', (1, 98)), ('_b', (99, 180))):
    _objs = towel.wrap_skinned(man, 1, 'man', coll, cloth=_rng, tag=_tag) + towel.wrap_skinned(wom, 1, 'woman', coll, cloth=_rng, tag=_tag)
    for _o in _objs:
        C.vis(_o, [_rng])
    _tw[_tag] = _objs
import time as _t; _t0 = _t.time()
bpy.ops.ptcache.bake_all(bake=True)
print('cloth baked in %.0fs' % (_t.time() - _t0))

# ------------------------------------------------------------------ cameras
cA = C.camera('h01a_cam', lens=30)
C.cam_path(cA, [(1, (-0.85, 2.3, 1.6), (1.0, -0.3, 1.35)), (28, (-0.7, 2.2, 1.6), (0.6, -1.5, 1.4)), (62, (-0.35, 2.3, 1.62), (0.3, -8.0, 1.7), 32)], kind='smooth')
cA2 = C.camera('h01b_cam', lens=38)
C.cam_path(cA2, [(63, (-1.08, -1.95, 1.5), (0.6, -0.65, 1.45)), (98, (-1.05, -1.8, 1.5), (0.6, -0.7, 1.5), 38)], kind='smooth')   # off their eyeline: nobody looks into the lens
cB = C.camera('h04_cam', lens=30)
C.cam_path(cB, [(101, (-0.85, -1.9, 1.5), (0.9, 0.6, 1.4)), (138, (-0.75, -1.7, 1.52), (0.9, 0.7, 1.5), 34),
                (180, (-0.8, -1.9, 1.5), (1.0, 0.3, 1.3), 30)], kind='smooth')
a = C.args()
C.run_segments([('h01a', 1, 62, cA), ('h01b', 63, 98, cA2), ('h04', 101, 180, cB)], a.get('out', OUT))
