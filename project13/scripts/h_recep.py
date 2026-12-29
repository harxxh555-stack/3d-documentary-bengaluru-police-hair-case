"""h05 (local 1-135): hotel reception. The receptionist slides key-card 1307 across the marble desk; the guest reads it,
recoils and shakes it off; the card slides back; the receptionist shrugs and swaps it for 1407; the guest relaxes.
Camera stays side-on (nobody faces the lens)."""
import sys, math
sys.path.insert(0, '/home/user/project13/scripts')
from h13lib import *
from h13lib import C
import rb

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=135)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.4
s.view_settings.exposure = -0.2
coll = C.collection('SET_recep'); cast = C.collection('CAST')
C.color_world((0.02, 0.018, 0.015), 1.0)
# ------------------------------------------------------------------ set
marble = C.mat('rc_marble', (0.86, 0.84, 0.80), rough=0.15, coat=0.6, kind='weave', bump=0.02)
dmarble = C.mat('rc_dark_marble', (0.08, 0.07, 0.07), rough=0.2, coat=0.6)
wood = C.mat('rc_wood', (0.30, 0.17, 0.08), rough=0.35, coat=0.4, kind='weave', bump=0.05)
brass = C.mat('brass', (0.86, 0.66, 0.30), metal=1.0, rough=0.22)
floor = C.mat('rc_floor', (0.55, 0.50, 0.44), rough=0.2, coat=0.5, kind='weave', bump=0.02)
wall = C.mat('rc_wall', (0.62, 0.55, 0.46), rough=0.7)
C.box('rc_floor', (14, 14, 0.05), (0, 0, -0.025), floor, coll)
C.box('rc_backwall', (10, 0.1, 4.0), (0, 2.2, 2.0), wall, coll)
for i in range(7):
    C.box('rc_panel%d' % i, (1.1, 0.04, 2.6), (-3.6 + i * 1.2, 2.13, 1.6), wood, coll, bevel=0.01)
C.box('rc_sidewall', (0.1, 10, 4.0), (-4.5, 0, 2.0), wall, coll)
C.box('rc_ceiling', (14, 14, 0.05), (0, 0, 3.6), C.mat('rc_ceil', (0.9, 0.88, 0.84), rough=0.8), coll)
# desk: front at y=0.0, guest side y<0, staff side y>0
C.box('rc_desk_body', (3.0, 0.7, 1.05), (0, 0.35, 0.525), dmarble, coll, bevel=0.02)
C.box('rc_desk_top', (3.1, 0.82, 0.05), (0, 0.33, 1.075), marble, coll, bevel=0.01)
C.box('rc_desk_band', (3.02, 0.02, 0.06), (0, -0.01, 0.9), brass, coll)
C.box('rc_desk_low', (3.0, 0.45, 0.05), (0, 0.55, 0.78), marble, coll)
txt = C.text3d('rc_sign', 'RECEPTION', (0, 2.09, 2.75), size=0.26, m=brass, coll=coll, extrude=0.01, font=FONT_B,
               rot=(math.radians(90), 0, 0))
# desk props: bell, monitor (back towards guest), card tray, pen holder, flowers
C.cyl('rc_bell_base', 0.05, 0.012, (-0.9, 0.05, 1.106), brass, coll, verts=24)
C.sphere('rc_bell', 0.045, (-0.9, 0.05, 1.118), brass, coll, scale=(1, 1, 0.75))
C.box('rc_mon', (0.55, 0.03, 0.34), (-0.75, 0.55, 1.36), C.mat('rc_black', (0.02, 0.02, 0.02), rough=0.3), coll, bevel=0.01, rot=(0, 0, math.radians(15)))
C.box('rc_mon_stand', (0.06, 0.06, 0.18), (-0.75, 0.58, 1.19), C.mat('rc_black', (0.02, 0.02, 0.02), rough=0.3), coll)
C.box('rc_tray', (0.22, 0.14, 0.02), (0.35, 0.45, 1.11), wood, coll, bevel=0.005)
vase = C.cyl('rc_vase', 0.07, 0.25, (-1.25, 0.45, 1.225), C.mat('rc_vase', (0.9, 0.9, 0.92), rough=0.1, coat=1.0), coll, verts=24)
for i in range(9):
    a = i * 0.7
    C.sphere('rc_flower%d' % i, 0.045, (-1.25 + 0.08 * math.cos(a), 0.45 + 0.08 * math.sin(a), 1.42 + 0.05 * (i % 3)),
             C.mat('rc_flower%d' % (i % 3), [(0.9, 0.2, 0.3), (0.95, 0.85, 0.9), (0.95, 0.6, 0.1)][i % 3], rough=0.6), coll)
# key-card shelf on back wall
for r in range(3):
    C.box('rc_shelf%d' % r, (1.6, 0.25, 0.03), (1.9, 2.0, 1.2 + r * 0.4), wood, coll)
    for j in range(8):
        C.box('rc_slot%d_%d' % (r, j), (0.09, 0.02, 0.13), (1.3 + j * 0.17, 1.95, 1.29 + r * 0.4), C.mat('rc_cardw', (0.92, 0.92, 0.9), rough=0.4), coll)
# ---- extra lobby detail: world clocks, luggage trolley with bags, desk phone, keyboard, brochures
for i, (city, hh) in enumerate((('NEW YORK', 2), ('LONDON', 7), ('DUBAI', 11), ('MUMBAI', 12))):
    cx = -2.9 + i * 0.75
    C.cyl('rc_clk%d' % i, 0.2, 0.03, (cx, 2.1, 2.55), brass, coll, verts=40, rot=(math.radians(90), 0, 0))
    C.cyl('rc_clkf%d' % i, 0.17, 0.032, (cx, 2.095, 2.55), C.mat('rc_clkface', (0.95, 0.93, 0.88), rough=0.4), coll, verts=40, rot=(math.radians(90), 0, 0))
    _ha = math.radians(hh * 30 + 15); _ma = math.radians(110 + i * 7)
    C.box('rc_hh%d' % i, (0.012, 0.004, 0.09), (cx + 0.045 * math.sin(_ha), 2.075, 2.55 + 0.045 * math.cos(_ha)), C.mat('rc_ink', (0.05, 0.05, 0.05), rough=0.5), coll, rot=(0, _ha, 0))
    C.box('rc_mh%d' % i, (0.008, 0.004, 0.14), (cx + 0.07 * math.sin(_ma), 2.073, 2.55 + 0.07 * math.cos(_ma)), C.mat('rc_ink', (0.05, 0.05, 0.05), rough=0.5), coll, rot=(0, _ma, 0))
    C.text3d('rc_city%d' % i, city, (cx, 2.08, 2.28), size=0.05, m=brass, coll=coll, extrude=0.002, font=FONT_B, rot=(math.radians(90), 0, 0))
LX, LY = -2.2, -0.9                          # brass luggage trolley
for sx in (-1, 1):
    C.cyl('rc_tr_post%d' % sx, 0.015, 1.7, (LX + sx * 0.45, LY, 0.95), brass, coll, verts=12)
C.cyl('rc_tr_arch', 0.015, 0.9, (LX, LY, 1.8), brass, coll, verts=12, rot=(0, math.radians(90), 0))
C.box('rc_tr_deck', (1.0, 0.55, 0.04), (LX, LY, 0.14), C.mat('rc_carpet_red', (0.45, 0.04, 0.05), rough=0.9, kind='knit', bump=0.3), coll)
for _i, (_c, _sz, _z) in enumerate((((0.1, 0.1, 0.12), (0.6, 0.25, 0.4), 0.36), ((0.45, 0.25, 0.1), (0.5, 0.22, 0.32), 0.72), ((0.05, 0.2, 0.3), (0.4, 0.2, 0.26), 1.01))):
    C.box('rc_bag%d' % _i, _sz, (LX + 0.05 * (_i - 1), LY, _z), C.mat('rc_bag%d' % _i, _c, rough=0.4, coat=0.3), coll, bevel=0.03)
C.box('rc_phone', (0.16, 0.2, 0.05), (0.75, 0.5, 1.125), C.mat('rc_black', (0.02, 0.02, 0.02), rough=0.3), coll, bevel=0.01, rot=(0, 0, 0.3))
C.box('rc_kbd', (0.36, 0.12, 0.015), (-0.6, 0.38, 1.108), C.mat('rc_black', (0.02, 0.02, 0.02), rough=0.3), coll, bevel=0.003, rot=(0, 0, math.radians(15)))
for _i in range(3):
    C.box('rc_broch%d' % _i, (0.1, 0.005, 0.18), (1.05 + _i * 0.12, 0.05, 1.19), C.mat('rc_broch%d' % _i, [(0.1, 0.4, 0.6), (0.8, 0.5, 0.1), (0.2, 0.5, 0.25)][_i], rough=0.5), coll, rot=(math.radians(-12), 0, 0))
# lamps & lights
for x in (-2.6, 2.6):
    C.cyl('rc_lampbase%d' % x, 0.12, 1.6, (x, 1.9, 0.8), brass, coll, verts=16)
    C.cyl('rc_shade%d' % x, 0.28, 0.4, (x, 1.9, 1.8), emit_mat('rc_shade', (1.0, 0.8, 0.55), 4), coll, verts=24, r2=0.2)
    C.point('rc_lampl%d' % x, (x, 1.75, 1.8), 120, (1.0, 0.78, 0.5), radius=0.2)
C.area('rc_key', (2.5, -2.5, 3.0), 2.0, 500, (1.0, 0.9, 0.78), target=(0, 0.2, 1.2))
C.area('rc_fill', (-3.0, -1.5, 2.5), 2.5, 220, (0.85, 0.9, 1.0), target=(0, 0.3, 1.3))
C.area('rc_top', (0, 0.4, 3.4), 2.0, 260, (1.0, 0.86, 0.7), target=(0, 0.4, 1.0))
# ------------------------------------------------------------------ key cards
def card(name, label, col):
    root = empty(name, (0, 0, 0), coll)
    b = C.box(name + '_b', (0.10, 0.063, 0.004), (0, 0, 0.002), C.mat(name + '_m', col, rough=0.3, coat=0.6), coll, bevel=0.002)
    t = C.text3d(name + '_t', label, (0, 0, 0.0045), size=0.03, m=emit_mat(name + '_tm', (1, 1, 1), 2.5), coll=coll,
                 rot=(0, 0, 0), extrude=0.0005, font=FONT_B)
    parent([b, t], root)
    return root
TOPZ = 1.1
c13 = card('card1307', '1307', (0.75, 0.05, 0.05))
c14 = card('card1407', '1407', (0.08, 0.18, 0.45))
# cards slide with real Coulomb friction: a flick gives v0, kinetic friction (mu 0.35) decelerates to rest
MU_G = 0.35 * 9.81
def slide(o, f0, p0, p1, r0, r1):
    p0 = Vector(p0); p1 = Vector(p1); d = (p1 - p0).length
    T = math.sqrt(2 * d / MU_G); n = max(2, int(round(T * 30)))
    for j in range(n + 1):
        u = 1 - (1 - j / n) ** 2                     # s(t) = v0 t - a t^2 / 2, normalised
        q = p0.lerp(p1, u); r = r0 + (r1 - r0) * u
        k(o, f0 + j, loc=tuple(q), rot=(0, 0, r))
    set_interp(o, 'LINEAR')
    return f0 + n
k(c13, 1, loc=(0.05, 0.42, TOPZ), rot=(0, 0, 0))
e1 = slide(c13, 10, (0.05, 0.42, TOPZ), (0.02, 0.08, TOPZ), 0, 8)
k(c13, 62, loc=(0.02, 0.08, TOPZ), rot=(0, 0, 8))
e2 = slide(c13, 63, (0.02, 0.08, TOPZ), (0.07, 0.39, TOPZ), 8, -24)          # flicked back, spinning
k(c13, 76, loc=(0.07, 0.39, TOPZ), rot=(0, 0, -24))
k(c13, 84, loc=(0.35, 0.45, TOPZ + 0.08), rot=(0, 0, 0)); k(c13, 90, loc=(0.35, 0.45, TOPZ + 0.02))
k(c14, 1, loc=(0.38, 0.45, TOPZ - 0.05)); k(c14, 88, loc=(0.38, 0.45, TOPZ - 0.05)); k(c14, 96, loc=(0.20, 0.42, TOPZ))
e3 = slide(c14, 97, (0.20, 0.42, TOPZ), (0.02, 0.09, TOPZ), 0, -6)
print('slides end', e1, e2, e3)
# ------------------------------------------------------------------ cast
rc = rb.Char('recep', cast)
rc.place(1, (0.0, 0.85), 0)
rc.play('f_gestic_talk_neutral_01', 1, 60, blend=1)
rc.play('f_gestic_shrug_01', 72, 30, blend=8)
rc.play('f_idle_neutral_01', 100, 36, blend=8)
rc.face(1, 'smile', 0.6); rc.face(64, 'neutral', ramp=4); rc.face(100, 'smile', 0.7, ramp=8)
rc.blinks(1, 135, seed=11)
gu = rb.Char('guest', cast, name='guest_desk')
gu.place(1, (0.02, -0.36), 180)
gu.play('m_idle_neutral_02', 1, 36, blend=1)
gu.play('m_gestic_listen_deny_01', 36, 40, blend=6)      # reads '1307' -> "no, no"
gu.play('m_idle_nervous_01', 76, 30, blend=8)
gu.play('m_idle_neutral_01', 106, 30, blend=10)
gu.face(1, 'neutral'); gu.face(38, 'shock', ramp=4); gu.face(78, 'worried', 0.7, ramp=8); gu.face(112, 'smile', 0.8, ramp=8)
gu.blinks(1, 135, seed=12)
rb.finalize(rc); rb.finalize(gu)
# ------------------------------------------------------------------ cameras (side-on two-shot -> push to the card -> settle)
cA = C.camera('h05_cam', lens=32)
C.cam_path(cA, [(1, (1.35, -1.75, 1.62), (-0.05, 0.3, 1.25), 30),
                (30, (0.45, -0.40, 1.38), (0.0, 0.12, 1.1), 45),
                (60, (0.42, -0.36, 1.36), (0.0, 0.12, 1.1), 47),
                (96, (1.3, -1.7, 1.6), (-0.05, 0.3, 1.25), 30),
                (135, (1.45, -1.85, 1.62), (-0.05, 0.3, 1.25), 30)], kind='smooth')
a = C.args()
C.run_segments([('h05', 1, 135, cA)], a.get('out', OUT))
