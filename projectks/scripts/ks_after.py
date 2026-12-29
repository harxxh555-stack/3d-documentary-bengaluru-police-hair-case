"""Aftermath (dramatised, generic people and vehicles), 30 fps.
k06: the wrecked SUV at rest with hazards blinking, radiator steam, glass and sand on the road; two passers-by run up
     with phone torches. k07: an ambulance arrives with its light bar flashing and stops behind the SUV."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectks/scripts')
sys.path.insert(0, '/home/user/project/v2/scripts')
from kslib import *
import rb

C.reset()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=360)
s.render.motion_blur_shutter = 0.45
s.view_settings.exposure = 0.3
hdri_world('rogland_clear_night', 0.03, rot=200)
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
bl.data.energy = 0; br.data.energy = 1500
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
st = steam('steam', fx, (2.15 + 1.75, LANE - 0.3, 0.95), size=(1.4, 1.6, 2.2), density=1.1, speed=0.5)

# ------------------------------------------------------------------ passers-by (generic)
pc = C.collection('PEOPLE')
b1 = rb.Char('byst1', pc); b2 = rb.Char('byst2', pc)
b1.place(1, (-9.0, 9.5), 160)
b1.play('m_idle_look_around_01', 1, 14)
b1.walk([(-5.0, 6.5), (-0.5, 4.2)], 14, clip='m_run_fast_01', blend=6, ease=8)
b1.play('m_idle_nervous_01', b1.t, 360 - b1.t, blend=10)
b2.place(1, (14.0, 10.5), 200)
b2.walk([(10.0, 7.0), (6.2, 4.4)], 24, clip='m_run_fast_01', blend=6, ease=8)
b2.play('m_cell_phone_talk_01', b2.t + 4, 360 - b2.t, blend=10)
# phone torches (small spot lights in the right hands) + phone bodies
for ch, sd in ((b1, 1), (b2, 2)):
    ph = C.box(ch.name + '_phone', (0.075, 0.01, 0.15), (0, 0, 0), C.mat('phone', (0.02, 0.02, 0.02), rough=0.3), pc)
    rb.hold(ch, ph, 'R', offset=(0.0, 0.03, -0.02), rot=(90, 0, 0))
    lt = bpy.data.lights.new(ch.name + '_torch', 'SPOT'); lt.energy = 25; lt.spot_size = math.radians(55); lt.spot_blend = 0.6
    lt.color = (0.95, 0.97, 1.0); lt.shadow_soft_size = 0.01
    lo = C.new_obj(ch.name + '_torch', lt, pc)
    rb.hold(ch, lo, 'R', offset=(0.0, 0.05, -0.02), rot=(0, 180, 0))
for ch in (b1, b2):
    rb.finalize(ch)

# ------------------------------------------------------------------ ambulance (k07)
amb = ambulance('amb', C.collection('AMB'))
drive(amb['root'], amb['wheels'], amb['r'], [(1, -160, LANE + 0.2, 0), (180, -160, LANE + 0.2, 0), (196, -95, LANE + 0.2, 0),
                                             (300, -9.0, LANE + 0.8, 3), (312, -8.2, LANE + 0.8, 2)])
flash_lightbar(amb, 150, 400)
for b_ in amb['beams']:
    b_.data.energy = 2200

# ------------------------------------------------------------------ cameras
c6 = C.camera('k06_cam', lens=28)
C.cam_path(c6, [(1, (-5.5, 5.4, 1.45), (6.5, 1.8, 1.0)), (180, (-1.8, 4.3, 1.3), (6.0, 1.7, 1.05))], kind='inout', handheld=0.004, seed=3)
c7 = C.camera('k07_cam', lens=35)
C.cam_path(c7, [(181, (7.5, 7.2, 1.15), (-12, 2.4, 1.4)), (360, (6.3, 6.4, 1.2), (-8, 2.4, 1.3))], kind='inout', handheld=0.003, seed=4)
c6b = C.camera('k06b_cam', lens=30)
C.cam_path(c6b, [(200, (7.6, 0.2, 0.55), (3.7, 1.75, 0.95)), (320, (6.6, 0.7, 0.65), (3.6, 1.75, 1.0))], kind='inout', handheld=0.003, seed=5)
# k06b only: hide tree crowns/trunks that intrude into the close-up frame (re-rendered with only=k06b)
if C.args().get('only') == 'k06b':
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.scene.frame_set(260)
    for o in list(bpy.data.objects):
        if o.name.startswith(('crown', 'trunk')):
            v = world_to_camera_view(bpy.context.scene, c6b, o.matrix_world.translation)
            if -0.3 < v.x < 1.3 and -0.3 < v.y < 1.3 and 0 < v.z < 40:
                o.hide_render = True; print('hide', o.name)
c6b.data.dof.use_dof = True; c6b.data.dof.aperture_fstop = 4.0; c6b.data.dof.focus_distance = 3.4
for c_ in (c6, c6b, c7):
    unwrap_rot(c_)
c6.data.dof.use_dof = True; c6.data.dof.aperture_fstop = 5.6; c6.data.dof.focus_distance = 8.0
C.run_segments([('k06', 1, 150, c6), ('k06b', 200, 320, c6b), ('k07', 181, 330, c7)], C.args().get('out', OUT))
