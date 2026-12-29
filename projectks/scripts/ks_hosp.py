"""k08 hospital arrival (30 fps, 1-180), dramatised: a generic three-storey hospital at night (sign: ESIC HOSPITAL, BIHTA,
as named in reports; the building itself is not a likeness). The ambulance swings in under the emergency canopy with its
light bar flashing; two staff wait with a trolley stretcher."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectks/scripts')
sys.path.insert(0, '/home/user/project/v2/scripts')
from kslib import *
import rb

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=180)
s.render.motion_blur_shutter = 0.45
s.view_settings.exposure = 0.2
hdri_world('rogland_clear_night', 0.03, rot=120)
coll = C.collection('HOSP')
rnd = random.Random(4)
asp = tex_mat('asphalt', 'asphalt_02', scale=0.45, tint=(0.55, 0.55, 0.57), bump=0.5)
C.plane('lot', 120, 80, (0, 0, 0), asp, coll)
wall_m = C.mat('h_wall', (0.86, 0.84, 0.78), rough=0.8)
band_m = C.mat('h_band', (0.25, 0.45, 0.7), rough=0.6)
glass_m = C.mat('h_glass', (0.05, 0.07, 0.09), rough=0.08, coat=1.0)
# main block: 36 m wide, 3 floors, facade faces -Y at y=0
W, FH, NF = 36.0, 3.6, 3
C.box('h_block', (W, 14, FH * NF + 0.6), (0, 7.0, (FH * NF + 0.6) / 2), wall_m, coll)
for fl in range(NF + 1):
    C.box('h_slab%d' % fl, (W + 0.3, 0.35, 0.25), (0, -0.15, fl * FH + 0.05), band_m if fl == NF else wall_m, coll)
win_on = [C.mat('h_win_on%d' % i, c, rough=0.2, emit=c, emit_strength=e) for i, (c, e) in
          enumerate((((1.0, 0.95, 0.85), 3.0), ((0.85, 0.95, 1.0), 2.5), ((1.0, 0.9, 0.7), 1.8)))]
for fl in range(NF):
    for i in range(14):
        x = -W / 2 + 1.5 + i * (W - 3) / 13
        if fl == 0 and abs(x) < 6:
            continue
        m = rnd.choice(win_on) if rnd.random() < 0.55 else glass_m
        C.box('h_win%d_%d' % (fl, i), (1.6, 0.06, 1.6), (x, -0.02, fl * FH + 1.9), m, coll)
        C.box('h_sill%d_%d' % (fl, i), (1.8, 0.2, 0.08), (x, -0.08, fl * FH + 1.05), wall_m, coll)
# glass entrance + emergency canopy
C.box('h_entr', (8, 0.1, 2.9), (0, -0.05, 1.45), C.mat('h_entr_m', (0.9, 0.95, 1.0), rough=0.1, emit=(0.9, 0.95, 1.0), emit_strength=1.2), coll)
for i in range(5):
    C.box('h_mull%d' % i, (0.08, 0.14, 2.9), (-4 + i * 2, -0.1, 1.45), C.mat('h_mull', (0.6, 0.62, 0.65), metal=0.8, rough=0.3), coll)
C.box('h_canopy', (12, 7, 0.4), (0, -3.5, 3.6), wall_m, coll, bevel=0.03)
C.box('h_canband', (12.05, 7.05, 0.18), (0, -3.5, 3.38), band_m, coll)
for x in (-5.5, 5.5):
    C.cyl('h_col%d' % x, 0.22, 3.4, (x, -6.6, 1.7), wall_m, coll, verts=20)
for x in (-3, 0, 3):
    for y in (-2, -5):
        C.box('h_dl%d_%d' % (x, y), (0.6, 0.6, 0.02), (x, y, 3.39), emit_mat('h_downlight', (1.0, 0.97, 0.9), 8.0), coll)
        C.point('h_dlp%d_%d' % (x, y), (x, y, 3.2), 260, color=(1.0, 0.96, 0.9), radius=0.25)
red_led = emit_mat('h_red_led', (1.0, 0.05, 0.04), 9.0)
C.text3d('h_emerg', 'EMERGENCY', (0, -7.04, 3.62), size=0.55, m=red_led, coll=coll, extrude=0.02, font=FONT_B)
# hospital name on the parapet (as reported); white lit letters on blue band
C.box('h_signband', (22, 0.3, 1.5), (0, -0.4, FH * NF + 0.4), band_m, coll)
wl = emit_mat('h_sign_w', (1.0, 1.0, 1.0), 6.0)
C.text3d('h_name', 'ESIC HOSPITAL, BIHTA', (0, -0.58, FH * NF + 0.4), size=0.95, m=wl, coll=coll, extrude=0.03, font=FONT_B)
C.area('h_signwash', (0, -4, FH * NF - 1.0), 6, 900, (1, 1, 1), target=(0, 0, FH * NF + 0.4))
# kerb, ramp, lamp posts, trees, parked cars, boundary wall
kerb = C.mat('kerb', (0.55, 0.55, 0.52), rough=0.85)
C.box('h_kerb', (W, 1.0, 0.15), (0, -1.0, 0.075), kerb, coll)
pole = C.mat('pole', (0.45, 0.46, 0.47), metal=0.8, rough=0.4)
for x in (-14, 14):
    C.cyl('h_lp%d' % x, 0.07, 6.5, (x, -12, 3.25), pole, coll, verts=10)
    C.box('h_lph%d' % x, (0.5, 0.3, 0.1), (x, -12.4, 6.5), emit_mat('led', (0.95, 0.97, 1.0), 35.0), coll)
    C.point('h_lpl%d' % x, (x, -12.4, 6.3), 1300, color=(0.95, 0.97, 1.0), radius=0.25)
fol = C.mat('foliage', (0.05, 0.09, 0.04), rough=0.85, sss=0.05); bark = C.mat('bark', (0.12, 0.1, 0.08), rough=0.9)
for j, (x, y) in enumerate(((-24, -6), (22, -4), (-30, 4), (28, 6))):
    C.cyl('h_tr%d' % j, 0.25, 5, (x, y, 2.5), bark, coll, verts=8)
    for q in range(4):
        C.sphere('h_crown%d_%d' % (j, q), rnd.uniform(1.8, 2.6), (x + rnd.uniform(-1.2, 1.2), y + rnd.uniform(-1.2, 1.2), 5.5 + rnd.uniform(-0.5, 1.2)), fol, coll, seg=10, rings=7)
for j, x in enumerate((-15.5, -12.0, 11.5)):
    pc_ = suv('park%d' % j, C.collection('PARK%d' % j), color=rnd.choice(((0.25, 0.27, 0.3), (0.6, 0.05, 0.05), (0.8, 0.8, 0.8))))
    pc_['root'].location = (x, -5.0, 0.0); pc_['root'].rotation_euler = (0, 0, math.radians(90))
    for b_ in pc_['beams']:
        b_.data.energy = 0
    for nm in ('_hlbulb-1', '_hlbulb1', '_drl-1', '_drl1', '_tl-1', '_tl1'):
        ob = bpy.data.objects.get('park%d%s' % (j, nm))
        if ob:
            ob.hide_render = True
C.box('h_bwall', (90, 0.3, 1.8), (0, -26, 0.9), wall_m, coll)
C.box('h_bwall_top', (90, 0.4, 0.1), (0, -26, 1.85), band_m, coll)

# ------------------------------------------------------------------ ambulance arrives
amb = ambulance('amb', C.collection('AMB'))
drive(amb['root'], amb['wheels'], amb['r'], [(1, 38.0, -17.0, 180), (60, 14.0, -15.5, 172), (105, 3.5, -9.0, 120),
                                             (140, 1.2, -4.6, 92), (152, 1.0, -4.2, 90)])
flash_lightbar(amb, 1, 200)
# staff + trolley stretcher waiting at the doors (generic)
pc = C.collection('PEOPLE')
s1 = rb.Char('employee', pc, name='staff1'); s2 = rb.Char('guest', pc, name='staff2')
s1.place(1, (-1.6, -1.6), 200); s1.play('m_idle_waiting_01', 1, 120); s1.walk([(-0.4, -3.0)], 120, blend=8)
s1.play('m_idle_look_around_01', s1.t, 180 - s1.t + 10, blend=8)
s2.place(1, (2.4, -1.5), 170); s2.play('m_idle_neutral_02', 1, 128); s2.walk([(2.6, -2.9)], 128, blend=8)
s2.play('m_idle_neutral_01', s2.t, 180 - s2.t + 10, blend=8)
for ch in (s1, s2):
    rb.finalize(ch)
st_m = C.mat('stretch_pad', (0.12, 0.35, 0.55), rough=0.6); st_f = C.mat('stretch_frame', (0.75, 0.76, 0.78), metal=0.9, rough=0.3)
C.box('stretch_pad', (1.95, 0.6, 0.1), (1.0, -1.7, 0.85), st_m, coll, bevel=0.03)
C.box('stretch_frame', (2.0, 0.62, 0.04), (1.0, -1.7, 0.78), st_f, coll)
for dx in (-0.85, 0.85):
    for dy in (-0.25, 0.25):
        C.box('stretch_leg%.1f%.1f' % (dx, dy), (0.03, 0.03, 0.7), (1.0 + dx, -1.7 + dy, 0.43), st_f, coll)
        C.cyl('stretch_w%.1f%.1f' % (dx, dy), 0.06, 0.03, (1.0 + dx, -1.7 + dy, 0.06), C.mat('tyre', (0.025, 0.025, 0.025), rough=0.75), coll, verts=12, rot=(math.pi / 2, 0, 0))

cam = C.camera('k08_cam', lens=26)
C.cam_path(cam, [(1, (10.5, -15.5, 1.5), (3.5, -6.0, 2.4)), (110, (7.0, -12.8, 1.5), (1.2, -4.5, 2.1)),
                 (180, (6.0, -11.8, 1.7), (0.6, -1.5, 6.2))], kind='inout', handheld=0.004, seed=8)
unwrap_rot(cam)
C.run_segments([('k08', 1, 180, cam)], C.args().get('out', OUT))
