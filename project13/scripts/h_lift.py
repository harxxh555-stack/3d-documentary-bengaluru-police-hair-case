"""h02 (local 1-98): inside the lift, the guest's finger slides down the panel: 12 then straight to 14.
No '13' button exists on the panel: 12 is followed directly by 14.
h03 (local 101-240): lift lobby. Doors open, the guest walks out with his bag; the 'FLOOR 14' sign above the
doors spins like a coin and shows '13' on its back; the guest stops and looks up, shocked."""
import sys, math
sys.path.insert(0, '/home/user/project13/scripts')
from h13lib import *
from h13lib import C
import rb

C.reset()
s = C.setup_render(res_scale=0.6667, samples=10, frame_start=1, frame_end=240)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.4
s.view_settings.exposure = -0.1
coll = C.collection('SET_lift')
cast = C.collection('CAST')
steel = C.mat('steel', (0.62, 0.63, 0.65), metal=1.0, rough=0.28, kind='brushed', bump=0.15)
steel_d = C.mat('steel_dark', (0.25, 0.26, 0.28), metal=1.0, rough=0.35)
marble = C.mat('lobby_marble', (0.82, 0.80, 0.76), rough=0.12, coat=0.4, noise_var=0.08)
wood = C.mat('wood_walnut', (0.20, 0.11, 0.06), rough=0.45, coat=0.3, kind='weave', bump=0.1)
carpet = C.mat('carpet', (0.35, 0.06, 0.07), rough=0.9, kind='weave', bump=0.3)
gold = C.mat('brass', (0.85, 0.65, 0.3), metal=1.0, rough=0.25)

# ================================================================== LIFT CAR (centred at x=0,y=0 ; panel on +x wall)
LX = 0.0
C.box('car_floor', (2.0, 2.0, 0.05), (0, 0, -0.025), C.mat('car_floor', (0.12, 0.12, 0.13), rough=0.4), coll)
C.box('car_wall_px', (0.05, 2.0, 2.6), (1.0, 0, 1.3), steel, coll)
C.box('car_wall_nx', (0.05, 2.0, 2.6), (-1.0, 0, 1.3), steel, coll)
C.box('car_wall_py', (2.0, 0.05, 2.6), (0, 1.0, 1.3), C.mat('car_mirror', (0.8, 0.82, 0.85), metal=1.0, rough=0.05), coll)
C.box('car_ceiling', (2.0, 2.0, 0.05), (0, 0, 2.6), steel_d, coll)
for i in range(3):
    C.box('car_light%d' % i, (1.5, 0.12, 0.02), (0, -0.6 + i * 0.6, 2.57), emit_mat('car_led', (1.0, 0.93, 0.82), 12), coll)
C.box('car_rail', (0.04, 1.6, 0.04), (0.93, 0.2, 0.95), steel, coll)
C.box('car_door', (2.0, 0.05, 2.6), (0, -1.0, 1.3), steel_d, coll)
# button panel on the +x wall, facing -x
PX = 0.965
panel = C.box('panel', (0.02, 0.30, 0.85), (PX, -0.55, 1.25), C.mat('panel_black', (0.03, 0.03, 0.035), rough=0.15, coat=0.8), coll)
rows = [('G', '1'), ('2', '3'), ('4', '5'), ('6', '7'), ('8', '9'), ('10', '11'), ('12', '14'), ('15', '16')]
btn_m = C.mat('btn_ring', (0.75, 0.75, 0.78), metal=1.0, rough=0.2)
lab_m = emit_mat('btn_lab', (1.0, 1.0, 1.0), 1.5)
lit_m = C.mat('btn_lit', (1.0, 0.55, 0.1), emit=(1.0, 0.55, 0.1), emit_strength=8)
btn = {}
for r, pair in enumerate(rows):
    z = 0.92 + r * 0.088
    for c, lab in enumerate(pair):
        y = -0.62 + (1 - c) * 0.13
        b = C.cyl('btn_%s' % lab, 0.028, 0.012, (PX - 0.012, y, z), btn_m, coll, verts=24, rot=(0, math.radians(90), 0))
        t = C.text3d('btnt_%s' % lab, lab, (PX - 0.02, y, z), size=0.026, m=lab_m, coll=coll,
                     rot=(math.radians(90), 0, math.radians(-90)), extrude=0.001, font=FONT_B)
        btn[lab] = (b, t, Vector((PX - 0.02, y, z)))
# 14 lights up when pressed
ring14 = C.cyl('btn14_glow', 0.031, 0.006, btn['14'][2] + Vector((0.005, 0, 0)), lit_m, coll, verts=24, rot=(0, math.radians(90), 0))
C.vis(ring14, [(70, 98)])
# button 14 is a real spring button: pushed in 4 mm by the fingertip, springs back with a damped bounce
for _o in btn['14'][:2]:
    _b0 = _o.location.copy()
    for _f in range(58, 84):
        if _f <= 66:
            _d = 0.004 * max(0.0, (_f - 62) / 4.0)
        elif _f <= 70:
            _d = 0.004
        else:
            _d = 0.004 * math.exp(-(_f - 70) / 2.0) * math.cos((_f - 70) * 1.8)
        _o.location = (_b0.x + _d, _b0.y, _b0.z); _o.keyframe_insert('location', frame=_f)
# guest in the lift (faces the panel, +x)
g = rb.Char('guest', cast)
G = (0.50, -0.40)
g.place(1, G, 90)
g.play('m_idle_neutral_02', 1, 98, blend=1)
tgt = empty('press_tgt', (0, 0, 0), coll)
# finger path: hovers at 12 (row 6 col 0) then slides to 14 and presses
p12 = btn['12'][2] + Vector((-0.06, 0, -0.02)); p14 = btn['14'][2] + Vector((-0.06, 0, -0.02))
k(tgt, 1, loc=p12 + Vector((-0.25, 0.05, -0.25))); k(tgt, 30, loc=p12 + Vector((-0.05, 0, 0)))
k(tgt, 44, loc=p12 + Vector((-0.04, 0, 0.0))); k(tgt, 58, loc=p14 + Vector((-0.04, 0, 0)))
k(tgt, 66, loc=p14 + Vector((0.025, 0, 0))); k(tgt, 72, loc=p14 + Vector((-0.06, 0, 0)))
k(tgt, 98, loc=p14 + Vector((-0.30, 0, -0.35)))
# (head turn removed: pose_add axes unreliable)
g.face(1, 'neutral'); g.blinks(1, 98, seed=4)


# ================================================================== LOBBY (offset to x=20) for h03
OX = 20.0
C.box('lb_floor', (8, 9, 0.1), (OX, -2.0, -0.05), marble, coll)
C.box('lb_runner', (1.6, 7.5, 0.012), (OX, -3.0, 0.006), carpet, coll)
# lobby wall with two real lift openings (x = OX-1.3 and OX+1.6, 1.4 wide, 2.3 high)
for i, (xa, xb) in enumerate(((OX - 4.0, OX - 2.0), (OX - 0.6, OX + 0.9), (OX + 2.3, OX + 4.0))):
    C.box('lb_wall%d' % i, (xb - xa, 0.2, 3.4), ((xa + xb) / 2, 0.1, 1.7), wood, coll)
for i, dx in enumerate((-1.3, 1.6)):
    C.box('lb_lintel%d' % i, (1.4, 0.2, 1.1), (OX + dx, 0.1, 2.3 + 0.55), wood, coll)
C.box('lb_wall_l', (0.2, 9, 3.4), (OX - 4.0, -2.5, 1.7), C.mat('lb_plaster', (0.86, 0.82, 0.74), rough=0.8), coll)
C.box('lb_wall_r', (0.2, 9, 3.4), (OX + 4.0, -2.5, 1.7), bpy.data.materials['lb_plaster'], coll)
C.box('lb_ceiling', (8, 9, 0.1), (OX, -2.0, 3.45), C.mat('lb_ceil', (0.9, 0.88, 0.84), rough=0.9), coll)
# two lift doors (left one opens)
for i, dx in enumerate((-1.3, 1.6)):
    for sx in (-1, 1):
        C.box('lb_jamb%d_%d' % (i, sx), (0.1, 0.12, 2.4), (OX + dx + sx * 0.75, -0.04, 1.2), gold, coll)
    C.box('lb_head%d' % i, (1.6, 0.12, 0.1), (OX + dx, -0.04, 2.35), gold, coll)
    car = C.mat('car_in', (0.62, 0.60, 0.56), metal=1.0, rough=0.35)
    C.box('lb_car_back%d' % i, (1.4, 0.05, 2.3), (OX + dx, 1.65, 1.15), car, coll)
    for sx2 in (-1, 1):
        C.box('lb_car_side%d_%d' % (i, sx2), (0.05, 1.5, 2.3), (OX + dx + sx2 * 0.7, 0.9, 1.15), car, coll)
    C.box('lb_car_floor%d' % i, (1.4, 1.5, 0.02), (OX + dx, 0.9, 0.01), C.mat('car_floor', (0.2, 0.18, 0.16), rough=0.5), coll)
    C.box('lb_car_ceil%d' % i, (1.4, 1.5, 0.05), (OX + dx, 0.9, 2.3), emit_mat('car_light', (1.0, 0.95, 0.85), 2.5), coll)
    C.box('lb_car_rail%d' % i, (1.2, 0.04, 0.04), (OX + dx, 1.6, 0.95), C.mat('car_rail', (0.8, 0.8, 0.82), metal=1.0, rough=0.2), coll)
    C.area('lb_car_l%d' % i, (OX + dx, 0.9, 2.2), 1.0, 60, (1.0, 0.95, 0.85), target=(OX + dx, 0.9, 0.0))
doors = []
for sx in (-1, 1):
    d_ = C.box('lb_door%d' % sx, (0.7, 0.05, 2.25), (OX - 1.3 + sx * 0.35, -0.06, 1.13), steel, coll)
    doors.append((d_, sx))
for d_, sx in doors:
    k(d_, 101, loc=(OX - 1.3 + sx * 0.35, -0.06, 1.13)); k(d_, 104, loc=(OX - 1.3 + sx * 0.35, -0.06, 1.13))
    # door operator: accelerate, cruise, decelerate into the stop with a tiny spring bounce
    for _f in range(105, 127):
        _u = min(1.0, (_f - 104) / 18.0); _s = _u * _u * (3 - 2 * _u)
        if _f > 122:
            _s = 1.0 + 0.015 * math.exp(-(_f - 122) / 1.5) * math.sin((_f - 122) * 2.2)
        k(d_, _f, loc=(OX - 1.3 + sx * (0.35 + 0.67 * _s), -0.06, 1.13))
C.box('lb_door_b', (1.4, 0.05, 2.25), (OX + 1.6, -0.06, 1.13), steel, coll)
C.box('lb_callbtn', (0.1, 0.04, 0.18), (OX + 0.15, -0.04, 1.15), gold, coll)
# the sign above the open lift: one plate, '14' on the front, '13' on the back
sg = empty('sign_root', (OX - 1.3, -0.25, 2.72), coll)
sb = C.box('sign_body', (1.25, 0.08, 0.38), (0, 0, 0), C.mat('sign_black', (0.04, 0.04, 0.05), rough=0.25, coat=0.6), coll, bevel=0.02)
st14 = C.text3d('sign14', 'FLOOR 14', (0, -0.045, 0), size=0.2, m=emit_mat('sign_gold', (1.0, 0.8, 0.35), 3.0), coll=coll,
                rot=(math.radians(90), 0, 0), extrude=0.004, font=FONT_B)
st13 = C.text3d('sign13', 'FLOOR 13', (0, 0.045, 0), size=0.2, m=emit_mat('sign_red', (1.0, 0.12, 0.08), 5.0), coll=coll,
                rot=(math.radians(90), 0, math.radians(180)), extrude=0.004, font=FONT_B)
parent([sb, st14, st13], sg)
# coin spin: 0 -> 540 deg about z (ends on the '13' side), with a wobble
for f, a in ((101, 0), (176, 0), (180, -10), (196, 540 + 15), (202, 540 - 6), (207, 540)):
    k(sg, f, rot=(0, 0, a))
red_glow = C.point('red_glow', (OX - 1.3, -0.8, 2.6), 0.0, (1.0, 0.1, 0.05), radius=0.2)
for f, e in ((190, 0.0), (198, 60.0), (240, 60.0)):
    red_glow.data.energy = e; red_glow.data.keyframe_insert('energy', frame=f)
# decor
for i, x in enumerate((-3.4, 3.4)):
    pot = C.cyl('pot%d' % i, 0.25, 0.5, (OX + x, -0.6, 0.25), C.mat('pot', (0.15, 0.15, 0.16), rough=0.3, coat=0.5), coll)
    for j in range(7):
        leaf = C.sphere('leaf%d_%d' % (i, j), 0.22, (OX + x + 0.12 * math.cos(j), -0.6 + 0.12 * math.sin(j), 0.75 + 0.08 * j), C.mat('leaf', (0.10, 0.30, 0.10), rough=0.6, sss=0.2), coll, scale=(0.6, 0.6, 1.4))
for i, x in enumerate((-3.0, 0.2, 3.0)):
    C.box('sconce%d' % i, (0.18, 0.08, 0.3), (OX + x, -0.02, 2.2), emit_mat('sconce', (1.0, 0.75, 0.45), 6), coll)
    C.point('sconce_l%d' % i, (OX + x, -0.4, 2.2), 25, (1.0, 0.72, 0.45))
C.area('lb_fill', (OX, -4.5, 3.2), 3, 160, (1.0, 0.85, 0.7), target=(OX - 1, 0, 1.2))
C.area('car_fill', (0, -0.4, 2.5), 1.2, 60, (1.0, 0.95, 0.85), target=(0.9, -0.5, 1.2))
C.color_world((0.02, 0.02, 0.025), 1.0)

# guest walks out of the lift (lobby copy of the same character)
g2 = rb.Char('guest', cast, name='guest_lobby')
# (bag removed: hold offset floated) bag = C.box('bag', (0.42, 0.18, 0.30), (0, 0, 0), C.mat('bag_leather', (0.16, 0.09, 0.05), rough=0.5, coat=0.3), None, bevel=0.03)
# (bag removed: hold offset floated) rb.hold(g2, bag, 'R', offset=(0.0, -0.2, 0.0), rot=(0, 0, 90))
g2.place(101, (OX - 1.3, 0.75), 0)
g2.play('m_idle_neutral_01', 101, 20, blend=1)
g2.walk([(OX - 1.25, -0.4), (OX - 1.35, -1.4), (OX - 2.4, -2.2), (OX - 4.6, -2.9)], 118, ease=10)   # exits frame left in profile
t_stop = g2.t
g2.play('m_idle_neutral_01', t_stop, 240 - t_stop, blend=10)

g2.face(101, 'neutral'); g2.face(198, 'shock', ramp=5); g2.blinks(101, 196, seed=9)
rb.finalize(g); rb.finalize(g2)
rb.ik_hand(g, 'R', tgt, 42, 78, ramp=12)
# the rig's forearm tail is not the fingertip: iteratively shift each target key so the index fingertip lands where wanted
_want = {44: p12 + Vector((-0.01, 0, 0)), 58: p14 + Vector((-0.01, 0, 0)), 66: p14 + Vector((0.045, 0, 0)), 72: p14 + Vector((-0.03, 0, 0))}
_cur = {}
from scipy.optimize import minimize
import numpy as _np
for f, w in sorted(_want.items()):
    def _err(x, f=f, w=w):
        k(tgt, f, loc=Vector(x)); s.frame_set(f); bpy.context.view_layer.update()
        tip = g.arm.matrix_world @ g.arm.pose.bones['Bip01 R Finger11'].tail
        return (tip - w).length + 0.02 * (Vector(x) - w).length
    x0 = _np.array(w) + _np.array((-0.1, 0.25, 0.0))
    best = None
    for st in (x0, _np.array(w), _np.array(w) + _np.array((0.0, -0.3, 0.2))):
        r = minimize(_err, st, method='Nelder-Mead', options=dict(xatol=0.002, fatol=0.002, maxiter=150))
        if best is None or r.fun < best.fun:
            best = r
    _cur[f] = Vector(best.x); print('IKFIT', f, round(best.fun, 3))
    k(tgt, f, loc=_cur[f])
for f in _want:
    k(tgt, f, loc=_cur[f])
if 'ikchk' in C.args():
    for f in (30, 50, 62):
        s.frame_set(f); bpy.context.view_layer.update(); M = g.arm.matrix_world; P = g.arm.pose.bones
        fing = [b for b in P.keys() if 'R Finger1' in b or 'R Finger11' in b]
        print('IK', f, 'tgt', tuple(round(v, 2) for v in tgt.matrix_world.translation), 'fa_tail', tuple(round(v, 2) for v in M @ P['Bip01 R Forearm'].tail),
              'hand', tuple(round(v, 2) for v in M @ P['Bip01 R Hand'].head), 'fing', [(b, tuple(round(v, 2) for v in M @ P[b].tail)) for b in fing[:2]])
    raise SystemExit


# ================================================================== cameras
cA = C.camera('h02_cam', lens=45)
C.cam_path(cA, [(1, (0.2, -0.95, 1.55), (0.95, -0.52, 1.43)), (40, (0.45, -0.95, 1.5), (0.96, -0.52, 1.47), 55),
                (98, (0.52, -0.92, 1.48), (0.96, -0.52, 1.49), 62)], kind='smooth')
cB = C.camera('h03_cam', lens=30)
C.cam_path(cB, [(101, (OX + 0.9, -4.8, 1.55), (OX - 1.2, 0, 1.6)), (170, (OX + 0.5, -4.2, 1.5), (OX - 1.2, -0.5, 1.75)),
                (200, (OX + 0.2, -3.9, 1.45), (OX - 1.25, -0.3, 2.2), 34), (240, (OX + 0.1, -3.7, 1.45), (OX - 1.2, -0.6, 2.0), 34)], kind='smooth')
a = C.args()
dbg = C.camera('dbg', lens=24)
C.cam_path(dbg, [(1, (-0.8, -0.9, 1.7), (0.9, -0.4, 1.3))])
if 'dbg' in C.args():
    s.camera = dbg; s.frame_set(int(C.args()['dbg'])); s.render.resolution_percentage = 30; s.render.filepath = '/tmp/claude-0/s/085283295325/dbg.jpg'; bpy.ops.render.render(write_still=True); raise SystemExit
C.run_segments([('h02', 1, 98, cA), ('h03', 101, 240, cB)], a.get('out', OUT))
