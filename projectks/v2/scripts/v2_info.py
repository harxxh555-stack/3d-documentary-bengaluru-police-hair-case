"""v2 shot 11 injury infographic (45 f): holographic generic head (Rocketbox, MIT), glow marks near the eyebrow and
the nose (reported: injuries to the head and near the eye; no side or count claimed). Stitch icons are 2D in compose."""
import sys, math
sys.path.insert(0, '/home/user/projectks/scripts'); sys.path.insert(0, '/home/user/project/v2/scripts')
from kslib import *
import rb
C.reset()
A = C.args()
s = C.setup_render(res_scale=0.6667, samples=16, frame_start=1, frame_end=60)
s.view_settings.exposure = 0.0
coll = C.collection('INFO')
ch = rb.Char('guest', coll, name='holo'); ch.place(1, (0, 0), 0)
bpy.context.view_layer.update()
ch.play('m_idle_neutral_01', 1, 80)
rb.finalize(ch)
# hologram material
m = bpy.data.materials.new('holo'); m.use_nodes = True
nd, ln = m.node_tree.nodes, m.node_tree.links
for n in list(nd):
    nd.remove(n)
out = nd.new('ShaderNodeOutputMaterial')
lw = nd.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.2
em = nd.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.15, 0.65, 1.0, 1)
tr = nd.new('ShaderNodeBsdfTransparent')
mix = nd.new('ShaderNodeMixShader')
# scanlines: wave on object z
tc = nd.new('ShaderNodeTexCoord'); wv = nd.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
wv.inputs['Scale'].default_value = 60; ln.new(tc.outputs['Object'], wv.inputs['Vector'])
mth = nd.new('ShaderNodeMath'); mth.operation = 'MULTIPLY_ADD'
ln.new(wv.outputs['Fac'], mth.inputs[0]); mth.inputs[1].default_value = 0.25; mth.inputs[2].default_value = 0.0
add = nd.new('ShaderNodeMath'); add.operation = 'ADD'
ln.new(lw.outputs['Facing'], add.inputs[0]); ln.new(mth.outputs[0], add.inputs[1])
st = nd.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 3.0
ln.new(add.outputs[0], st.inputs[0]); ln.new(st.outputs[0], em.inputs['Strength'])
fac = nd.new('ShaderNodeMath'); fac.operation = 'ADD'; fac.inputs[1].default_value = 0.02; fac.use_clamp = True
ln.new(add.outputs[0], fac.inputs[0])
ln.new(fac.outputs[0], mix.inputs['Fac']); ln.new(tr.outputs[0], mix.inputs[1]); ln.new(em.outputs[0], mix.inputs[2])
ln.new(mix.outputs[0], out.inputs['Surface'])
# remove the teeth/tongue/inner mouth so the hologram reads clean (vertices weighted to tongue or teeth-only jaw)
import bmesh as _bm
for o in ch.meshes:
    gi = {g.name: g.index for g in o.vertex_groups}
    kill = set()
    for v in o.data.vertices:
        w = {g.group: g.weight for g in v.groups}
        if w.get(gi.get('Bip01 MTongue'), 0) > 0.05:
            kill.add(v.index)
        pw = o.matrix_world @ v.co
        if abs(pw.x) < 0.038 and 1.522 < pw.z < 1.572 and pw.y > -0.106 and pw.y < 0.0:
            kill.add(v.index)
    bm_ = _bm.new(); bm_.from_mesh(o.data); bm_.verts.ensure_lookup_table()
    _bm.ops.delete(bm_, geom=[bm_.verts[i] for i in kill], context='VERTS'); bm_.to_mesh(o.data); bm_.free()
    print('KILLED', len(kill))
for o in ch.meshes:
    o.data.materials.clear(); o.data.materials.append(m)
    for pg in o.data.polygons:
        pg.material_index = 0
    o.visible_shadow = False
C.color_world((0.0, 0.004, 0.012), 1.0)
# head reference
hb = ch.bone_world('Bip01 Head', 10)
hm = max(ch.meshes, key=lambda o: o.dimensions.z)
print('HEADBONE', tuple(round(v, 3) for v in hb))
# marks: near the eyebrow and near the nose (character faces -y; its right side is -x)
FWD = float(A.get('fwd', -0.095)); EYE = Vector((float(A.get('ex', -0.035)), FWD, float(A.get('ez', 0.108))))
NOSE = Vector((float(A.get('nx', -0.016)), FWD - 0.02, float(A.get('nz', 0.062))))
red = C.mat('mark', (1, 0.1, 0.05), emit=(1.0, 0.12, 0.04), emit_strength=6.0)
for i, (nm, off, f_on) in enumerate((('eye', EYE, 14), ('nose', NOSE, 22))):
    c = hb + off
    dot = C.sphere('dot_' + nm, 0.007, c, red, coll)
    ring = C.cyl('ring_' + nm, 0.02, 0.001, c, red, coll, verts=48, rot=(math.pi / 2, 0, 0))
    k(dot, f_on, scale=(0.01, 0.01, 0.01)); k(dot, f_on + 5, scale=(1.4, 1.4, 1.4)); k(dot, f_on + 8, scale=(1, 1, 1))
    for j in range(3):
        f0 = f_on + j * 14
        k(ring, f0, scale=(0.2, 0.2, 1)); k(ring, f0 + 13, scale=(1.6, 1.6, 1))
    C.vis(ring, [(f_on, 400)])
# grid floor
g = C.plane('grid', 4, 4, (0, 0, hb.z - 0.35), C.mat('gridm', (0, 0, 0), emit=(0.05, 0.25, 0.5), emit_strength=0.0), coll)
cam = C.camera('i_cam', lens=85)
tgt = hb + Vector((-0.01, -0.05, 0.04))
pts = []
for i, f in enumerate((1, 30, 60)):
    a = math.radians(-35 + i * 22)
    pts.append((f, (tgt.x + 0.8 * math.sin(a), tgt.y - 0.8 * math.cos(a), tgt.z + 0.06 - i * 0.02), tuple(tgt)))
C.cam_path(cam, pts, kind='inout')
unwrap_rot(cam)
C.run_segments([('s11', 1, 60, cam)], A.get('out', '/home/user/projectks/v2/renders/frames'))
