"""k10 police at the site at first light (30 fps, 1-180), dramatised, generic officers and vehicles: the wrecked SUV and
the tipper where they came to rest, a police SUV with its light bar on, officers inspecting the front of the car with a torch.
(Reports say police are investigating; no cause is shown or implied.)"""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectks/scripts')
sys.path.insert(0, '/home/user/project/v2/scripts')
from kslib import *
import rb

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=180)
s.render.motion_blur_shutter = 0.45
s.view_settings.exposure = 0.6
C.sky_world(sun_elev=-1.5, sun_rot=95, strength=0.35)
C.sun(0.25, (88, 0, 95), (0.75, 0.82, 1.0))
coll = C.collection('SET')
highway(coll, length=420, x0=-270, lamps=(-225, 135, 45))
nh_sign(coll, -95)
side_lamp(coll, 3)
side_lamp(coll, -120)
LANE = 1.9
car = suv('suv', C.collection('CAR'))
tr = sand_truck('truck', C.collection('TRUCK'))
R = car['root']; T = tr['root']
R.location = (2.15, LANE - 0.22, 0.01); R.rotation_euler = (0, 0, math.radians(-4))
T.location = (17.9, LANE, 0)
crumple_keys(car, -12, frames=4, depth=0.61, seed=5, fascia=True)
# left headlight dead, right one still on (dipped by the crush)
bl, br = car['beams'][1], car['beams'][0]
bl.data.energy = 0; br.data.energy = 0
br.rotation_euler.x += 0.06
bpy.data.objects['suv_hlbulb1'].hide_render = True
# deflated airbags + cracked windscreen
bag_m = C.mat('airbag', (0.92, 0.92, 0.9), rough=0.7, sheen=0.4)
for s_ in (-1, 1):
    b = C.sphere('airbag%d' % s_, 0.3, (0.42, s_ * 0.42, 1.24), bag_m, C.collection('CAR'), scale=(0.45, 0.8, 0.6), seg=16, rings=10)
    b.parent = R
ws_m = bpy.data.materials.new('ws_crack'); ws_m.use_nodes = True
nd, ln = ws_m.node_tree.nodes, ws_m.node_tree.links
p = nd['Principled BSDF']
vor = nd.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 9.0
tc = nd.new('ShaderNodeTexCoord'); ln.new(tc.outputs['Object'], vor.inputs['Vector'])
rmp = nd.new('ShaderNodeMapRange'); rmp.inputs['From Max'].default_value = 0.018
rmp.inputs['To Min'].default_value = 1.0; rmp.inputs['To Max'].default_value = 0.0
ln.new(vor.outputs['Distance'], rmp.inputs['Value']); ln.new(rmp.outputs['Result'], p.inputs['Alpha'])
p.inputs['Base Color'].default_value = (0.9, 0.92, 0.95, 1)
p.inputs['Emission Color'].default_value = (0.8, 0.85, 0.9, 1); p.inputs['Emission Strength'].default_value = 0.04
ang = math.atan2(1.80 - 1.13, 0.95 - 0.05)
ws = C.plane('ws_crack', 1.12, 1.45, ((0.95 + 0.05) / 2 - 0.02, 0, (1.13 + 1.80) / 2 + 0.02), ws_m, C.collection('CAR'), rot=(0, ang, 0))
ws.parent = R
# hazard lights on both vehicles (1.5 Hz)
amber = emit_mat('hazard', (1.0, 0.45, 0.02), 0.0)
amb_in = amber.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f in range(1, 400, 20):
    amb_in.default_value = 18.0; amb_in.keyframe_insert('default_value', frame=f)
    amb_in.default_value = 0.0; amb_in.keyframe_insert('default_value', frame=f + 10)
for fc in C.fcurves(amber.node_tree):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'
for nm, loc, par in (('hz_fl', (1.95, 0.86, 1.0), R), ('hz_fr', (1.95, -0.86, 1.0), R), ('hz_rl', (-2.42, 0.8, 1.18), R),
                     ('hz_rr', (-2.42, -0.8, 1.18), R), ('thz_l', (-4.16, 0.95, 1.36), T), ('thz_r', (-4.16, -0.95, 1.36), T)):
    hz = C.box(nm, (0.06, 0.1, 0.06), loc, amber, C.collection('CAR')); hz.parent = par
hzl = C.point('hz_glow', (2.15 - 2.6, LANE, 1.1), 0.0, color=(1.0, 0.45, 0.05), radius=0.3)
for f in range(1, 400, 20):
    hzl.data.energy = 60.0; hzl.data.keyframe_insert('energy', frame=f)
    hzl.data.energy = 0.0; hzl.data.keyframe_insert('energy', frame=f + 10)
for fc in C.fcurves(hzl.data):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'
# debris on the road: sand spilled from the tipper, windscreen glass, headlight and bumper bits
fx = C.collection('FX')
mound('sand_road', fx, (0.6, LANE, 0.0), 1.9, 1.15, 0.16, seed=3)
mound('sand_road2', fx, (2.6, LANE + 0.9, 0.0), 0.8, 0.5, 0.06, seed=7)
bon = mound('sand_bonnet', fx, (1.55, 0.0, 1.06), 0.45, 0.62, 0.07, seed=5, nx=16, ny=12); bon.parent = R
scatter_shards('glass_road', fx, (5.6, LANE - 0.1), 1.8, 0.9, n=1800, seed=2, size=0.011)
pl = scatter_shards('plastic_road', fx, (4.6, LANE), 1.4, 1.0, n=70, seed=4, size=0.035)
pl.data.materials.clear(); pl.data.materials.append(C.mat('suv_plastic', (0.03, 0.03, 0.032), rough=0.7))
hl_bits = scatter_shards('hl_road', fx, (4.4, LANE + 0.4), 1.0, 0.7, n=60, seed=6, size=0.022)
hl_bits.data.materials.clear(); hl_bits.data.materials.append(C.mat('hl_glass', (0.9, 0.92, 0.95), rough=0.05, coat=1))

# ------------------------------------------------------------------ police vehicle + officers + cones
pol = suv('pol', C.collection('POL'), color=(0.93, 0.93, 0.92))
pol['root'].location = (-9.5, LANE + 1.6, 0.01); pol['root'].rotation_euler = (0, 0, math.radians(8))
blue = paint('pol_blue', (0.05, 0.15, 0.55), rough=0.35, coat=0.6)
for s_ in (-1, 1):
    st_ = C.box('pol_stripe%d' % s_, (4.2, 0.012, 0.12), (0.0, s_ * 0.945, 0.78), blue, C.collection('POL')); st_.parent = pol['root']
    t_ = C.text3d('pol_txt%d' % s_, 'POLICE', (-0.3, s_ * 0.952, 0.98), size=0.24, m=blue, coll=C.collection('POL'),
                  rot=(math.pi / 2, 0, 0 if s_ < 0 else math.pi), extrude=0.002, font=FONT_B); t_.parent = pol['root']
lb = dict(segs=[], lights=[])
for i in range(4):
    col = (1.0, 0.03, 0.02) if i % 2 == 0 else (0.05, 0.25, 1.0)
    m = C.mat('pol_lb%d' % i, col, rough=0.2, emit=col, emit_strength=0.0)
    sg = C.box('pol_lbs%d' % i, (0.25, 0.22, 0.1), (-0.3, -0.36 + i * 0.24, 1.9), m, C.collection('POL'), bevel=0.02); sg.parent = pol['root']
    lb['segs'].append((sg, m, col))
for nm, y, col in (('r', 0.4, (1.0, 0.05, 0.03)), ('b', -0.4, (0.1, 0.3, 1.0))):
    pl_ = C.point('pol_pl' + nm, (0, 0, 0), 0.0, color=col, radius=0.15); pl_.parent = pol['root']; pl_.location = (-0.3, y, 2.1)
    lb['lights'].append((pl_, col))
flash_lightbar(lb, 1, 200, period=14)
for b_ in pol['beams']:
    b_.data.energy = 900
cone_o = C.mat('cone_o', (1.0, 0.35, 0.02), rough=0.5); cone_w = C.mat('cone_w', (0.95, 0.95, 0.95), rough=0.4, emit=(1, 1, 1), emit_strength=0.2)
for j, (x, y) in enumerate(((-4.5, 1.0), (-5.5, 2.4), (-6.5, 3.6), (9.0, 1.2), (10.5, 2.6))):
    C.cyl('cone%d' % j, 0.16, 0.7, (x, y, 0.35), cone_o, fx, verts=16, r2=0.03)
    C.cyl('coneb%d' % j, 0.13, 0.12, (x, y, 0.38), cone_w, fx, verts=16, r2=0.11)
    C.box('conebase%d' % j, (0.42, 0.42, 0.04), (x, y, 0.02), cone_o, fx)
pc = C.collection('PEOPLE')
o1 = rb.Char('narayan', pc, name='off1'); o2 = rb.Char('cop2', pc, name='off2')
o1.place(1, (5.4, 3.2), 120)
o1.play('m_idle_look_around_02', 1, 70); o1.walk([(5.0, 1.0)], 70, blend=8)
o1.play('m_idle_look_around_01', o1.t, 180 - o1.t + 10, blend=8)
o2.place(1, (-1.0, 4.6), 150)
o2.play('m_cell_phone_talk_01', 1, 190, blend=6)
torch_l = bpy.data.lights.new('off1_torch', 'SPOT'); torch_l.energy = 60; torch_l.spot_size = math.radians(30); torch_l.spot_blend = 0.5
torch_l.color = (1.0, 0.95, 0.85); torch_l.shadow_soft_size = 0.02
to = C.new_obj('off1_torch', torch_l, pc)
rb.hold(o1, to, 'R', offset=(0.0, 0.06, -0.02), rot=(0, 180, 0))
tb = C.cyl('off1_torchbody', 0.02, 0.18, (0, 0, 0), C.mat('torchb', (0.05, 0.05, 0.05), metal=0.6, rough=0.4), pc, verts=12)
rb.hold(o1, tb, 'R', offset=(0.0, 0.0, -0.02), rot=(90, 0, 0))
ph = C.box('off2_phone', (0.075, 0.01, 0.15), (0, 0, 0), C.mat('phone', (0.02, 0.02, 0.02), rough=0.3), pc)
rb.hold(o2, ph, 'R', offset=(0.0, 0.03, -0.02), rot=(90, 0, 0))
for ch in (o1, o2):
    rb.finalize(ch)

cam = C.camera('k10_cam', lens=30)
C.cam_path(cam, [(1, (10.0, 6.8, 1.5), (3.5, 1.8, 0.9)), (180, (8.6, 5.2, 1.35), (3.2, 1.9, 0.95))], kind='inout', handheld=0.004, seed=9)
unwrap_rot(cam)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6; cam.data.dof.focus_distance = 6.0
C.run_segments([('k10', 1, 180, cam)], C.args().get('out', OUT))
