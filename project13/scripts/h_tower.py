"""Hotel tower at night, h10 (ending, 201-319): close on the floor-number column; the red 13 sign turns on its
pole to read 14, then 14->15 and 15->16 follow: same floors, new names. Camera pulls back to the whole tower."""
import sys, math
sys.path.insert(0, '/home/user/project13/scripts')
from h13lib import *
from h13lib import C

C.reset()
s = C.setup_render(res_scale=0.6667, samples=8, frame_start=201, frame_end=319)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.4
s.view_settings.exposure = -0.4
coll = C.collection('SET_tower')
night_city(coll)
T = hotel_tower(coll, floors=18)
D = T['d']
FL13 = 13
Z = lambda fl: fl * FLOOR_H + 0.35            # top of the slab of a floor
COLX = 6.9                                    # x of the number column on the front face
LEDGE_Y = -D / 2 - 0.75
conc = bpy.data.materials['tw_conc']
C.box('ledge13', (T['w'] + 3, 1.5, 0.3), (0, LEDGE_Y, Z(FL13) - 0.15), conc, coll)
rail = C.mat('rail', (0.75, 0.76, 0.78), metal=0.9, rough=0.25)
C.box('rail13', (T['w'] + 3, 0.05, 0.05), (0, LEDGE_Y - 0.7, Z(FL13) + 1.0), rail, coll)
for i in range(16):
    C.box('railp%d' % i, (0.05, 0.05, 1.0), (-T['w'] / 2 - 1.4 + i * (T['w'] + 2.8) / 15, LEDGE_Y - 0.7, Z(FL13) + 0.5), rail, coll)
for fl in range(9, 17):
    if fl != FL13:
        C.box('ledge%d' % fl, (2.6, 1.5, 0.3), (COLX, LEDGE_Y, Z(fl) - 0.15), conc, coll)

# number plates on the front column. Floors 13/14/15 carry two-sided signs on a pivot:
# front '13' (red) / '14' / '15', back '14' / '15' / '16'. In the ending they flip one after another -> same floors, new names.
def two_sided(fl, front, back, fcol, ftxt, bcol, btxt, glow_f):
    piv = empty('piv_%d' % fl, (COLX, LEDGE_Y - 0.2, Z(fl)), coll)
    A = plate('pa_%d' % fl, front, coll, w=1.7, h=1.05, col=fcol, text_col=ftxt, eyes=False, legs=False, glow=glow_f)
    B = plate('pb_%d' % fl, back, coll, w=1.7, h=1.05, col=bcol, text_col=btxt, eyes=False, legs=False, glow=0.0)
    A['root'].parent = piv; A['root'].location = (0, -0.1, 0)
    B['root'].parent = piv; B['root'].location = (0, 0.1, 0); B['root'].rotation_euler = (0, 0, math.pi)
    return piv
DARK, GOLD, RED, WHITE = (0.10, 0.12, 0.16), (1.0, 0.85, 0.3), (0.85, 0.06, 0.05), (1, 1, 1)
for fl in (10, 11, 12):
    P = plate('pl_%d' % fl, str(fl), coll, w=1.7, h=1.05, col=DARK, text_col=GOLD, eyes=False, legs=False, glow=0.0)
    P['root'].location = (COLX, LEDGE_Y - 0.2, Z(fl))
flips = {13: two_sided(13, '13', '14', RED, WHITE, DARK, GOLD, 1.2),
         14: two_sided(14, '14', '15', DARK, GOLD, DARK, GOLD, 0.0),
         15: two_sided(15, '15', '16', DARK, GOLD, DARK, GOLD, 0.0),
         16: two_sided(16, '16', '17', DARK, GOLD, DARK, GOLD, 0.0)}
# sequential flips (a sign-board turning on its pole), each with a small overshoot settle
for i, fl in enumerate((13, 14, 15, 16)):
    f0 = 222 + i * 9
    pv = flips[fl]
    k(pv, 201, rot=(0, 0, 0)); k(pv, f0, rot=(0, 0, 0))
    # spun by a gust: pole detent torque -K sin(2 th) + bearing friction; overshoots and settles at 180
    _K, _c, _th, _om, _dt = 60.0, 3.2, 0.0, math.sqrt(2 * 60.0) * 1.35, 1 / 240.0
    for _j in range(1, 8 * (319 - f0) + 1):
        _om += (-_K * math.sin(2 * _th) - _c * _om) * _dt; _th += _om * _dt
        if _j % 8 == 0:
            k(pv, f0 + _j // 8, rot=(0, 0, math.degrees(_th)))
    print('sign', fl, 'settles at', round(math.degrees(_th), 1))
# warm glow lights for the column
C.area('col_light', (COLX - 3, LEDGE_Y - 6, Z(FL13) + 3), 4, 900, (1.0, 0.85, 0.7), target=(COLX, LEDGE_Y, Z(FL13)))
C.area('street_glow', (0, -30, 4), 20, 3000, (1.0, 0.7, 0.45), target=(0, 0, 20))
# ------------------------------------------------------------------ cameras
cB = C.camera('h10_cam', lens=42)
C.cam_path(cB, [(201, (3, -16, Z(14) + 0.5), (COLX, LEDGE_Y, Z(14) + 0.5)),
                (262, (4, -18, Z(14) + 0.8), (COLX, LEDGE_Y, Z(14) + 0.5)),
                (319, (30, -78, 30), (0, 0, 30), 32)], kind='smooth')
a = C.args()
C.run_segments([('h10', 201, 319, cB)], a.get('out', OUT))
