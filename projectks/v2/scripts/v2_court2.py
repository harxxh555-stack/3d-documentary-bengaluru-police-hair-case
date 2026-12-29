"""v2 shot 15 flashback (120 f): empty generic courtroom push (1-40), a file on the bench gets a red
'SECURITY PETITION' stamp (41-80), a desk calendar flips 10 -> 15 DEC (81-120; the reported hearing date).
No people, no case numbers, no names: an illustrative prop only."""
import sys, math
sys.path.insert(0, '/home/user/projectks/scripts'); sys.path.insert(0, '/home/user/project/scripts')
from kslib import *
from lib import sets as S
C.reset()
A = C.args()
s = C.setup_render(res_scale=0.6667, samples=12, frame_start=1, frame_end=120)
s.view_settings.exposure = -0.2
coll, _ = S.courtroom()
AS = '/home/user/projectks/v2/assets/'
TOP = 1.755


def alpha_mat(name, path):
    m = C.image_mat(name, path, rough=0.6)
    nd, ln = m.node_tree.nodes, m.node_tree.links
    t = [n for n in nd if n.type == 'TEX_IMAGE'][0]
    ln.new(t.outputs['Alpha'], nd['Principled BSDF'].inputs['Alpha'])
    return m


# file on the bench
FX, FY = 0.35, 3.85
fb = C.box('pf_back', (0.30, 0.39, 0.012), (FX, FY, TOP + 0.006), C.mat('pf_board', (0.55, 0.42, 0.25), rough=0.7), coll)
cov = C.plane('pf_cover', 0.30, 0.39, (FX, FY, TOP + 0.0135), C.image_mat('pf_cov', AS + 'file_cover.png', rough=0.7), coll)

st = C.plane('pf_stamp', 0.24, 0.08, (FX, FY - 0.04, TOP + 0.0145), alpha_mat('pf_stampm', AS + 'stamp.png'), coll)
st.rotation_euler = (0, 0, math.radians(8))
FS = int(A.get('fs', 52))
C.vis(st, [(FS, 400)])
k(st, FS, scale=(1.5, 1.5, 1)); k(st, FS + 3, scale=(0.97, 0.97, 1)); k(st, FS + 5, scale=(1, 1, 1))
# rubber stamp tool slams down and lifts
tool = empty('stamp_tool', (FX, FY - 0.04, TOP + 0.35), coll)
wood = C.mat('st_wood', (0.35, 0.18, 0.08), rough=0.5, coat=0.3)
parts = [C.box('st_base', (0.29, 0.10, 0.03), (0, 0, 0.015), C.mat('st_rubber', (0.12, 0.02, 0.02), rough=0.6), coll),
         C.box('st_block', (0.29, 0.10, 0.04), (0, 0, 0.05), wood, coll, bevel=0.005),
         C.cyl('st_handle', 0.025, 0.12, (0, 0, 0.13), wood, coll, verts=16),
         C.sphere('st_knob', 0.04, (0, 0, 0.21), wood, coll)]
parent(parts, tool)
tool.rotation_euler = (0, 0, math.radians(8))
for f, z in ((40, 0.45), (FS - 6, 0.18), (FS, 0.0), (FS + 3, 0.0), (FS + 12, 0.30), (FS + 20, 0.6)):
    tool.location = (FX, FY - 0.04, TOP + 0.0145 + z); tool.keyframe_insert('location', frame=f)
C.vis(tool, [(40, FS + 20)])
# desk calendar (A-frame), pages hinge at the top ring and flip over to the back
CX, CY = -0.45, 3.95
cal = empty('cal', (CX, CY, TOP), coll)
tilt = math.radians(18)
stand = C.mat('cal_stand', (0.06, 0.06, 0.07), rough=0.5)
back = C.box('cal_back', (0.27, 0.004, 0.30), (0, 0.045 + 0.0, 0.14), stand, coll); back.rotation_euler = (tilt, 0, 0)
front = C.box('cal_front', (0.27, 0.004, 0.30), (0, -0.045, 0.14), stand, coll); front.rotation_euler = (-tilt, 0, 0)
parent([back, front], cal)
HZ = 0.287  # hinge height
ring = C.cyl('cal_ring', 0.008, 0.25, (CX, CY, TOP + HZ), C.mat('cal_ringm', (0.7, 0.7, 0.72), metal=1, rough=0.3), coll, verts=12, rot=(0, math.pi / 2, 0))
F0 = int(A.get('ff', 86)); DF = 5
for i, n in enumerate(range(10, 16)):
    piv = empty('pg_piv%d' % n, (CX, CY, TOP + HZ), coll)
    yy = -0.004 - (5 - i) * 0.0012
    me = bpy.data.meshes.new('pg%d' % n)
    me.from_pydata([(-0.125, yy, -0.003), (0.125, yy, -0.003), (0.125, yy, -0.283), (-0.125, yy, -0.283)], [], [(0, 3, 2, 1)])
    uvl = me.uv_layers.new(name='UVMap')
    for li, uv in zip(range(4), ((0, 1), (0, 0), (1, 0), (1, 1))):
        uvl.data[li].uv = uv
    pg = C.new_obj('pg%d' % n, me, coll)
    pg.data.materials.append(C.image_mat('pgm%d' % n, AS + 'cal_%d.png' % n, rough=0.8))
    print('PGNORMAL', tuple(round(c, 2) for c in me.polygons[0].normal))
    parent([pg], piv)
    piv.rotation_euler = (-tilt, 0, 0)
    if n < 15:
        f0 = F0 + i * DF
        piv.keyframe_insert('rotation_euler', frame=1); piv.keyframe_insert('rotation_euler', frame=f0)
        piv.rotation_euler = (-tilt - math.radians(float(A.get('flip', 324))), 0, 0); piv.keyframe_insert('rotation_euler', frame=f0 + 7)
# pages order: page 10 on top (closest to camera) -> offset handled by y order above (10 is frontmost)
# extra warm desk lamp on the bench
C.area('bench_key', (0.2, 3.0, 2.6), 1.0, 60, (1.0, 0.9, 0.75), target=(0, 3.9, TOP))
camA = C.camera('c_A', lens=32)
C.cam_path(camA, [(1, (0.6, -3.5, 1.9), (0.0, 3.9, 1.8)), (40, (0.35, -1.2, 1.95), (0.0, 3.9, 1.8))], kind='inout')
camB = C.camera('c_B', lens=50)
C.cam_path(camB, [(41, (FX + 0.05, FY - 0.75, TOP + 0.75), (FX, FY - 0.02, TOP)), (85, (FX - 0.02, FY - 0.6, TOP + 0.62), (FX, FY - 0.02, TOP))], kind='inout')
camC = C.camera('c_C', lens=55)
C.cam_path(camC, [(86, (CX + 0.12, CY - 0.85, TOP + 0.3), (CX, CY, TOP + 0.15)), (120, (CX + 0.05, CY - 0.7, TOP + 0.24), (CX, CY, TOP + 0.15))], kind='inout')
C.run_segments([('s15a', 1, 40, camA), ('s15b', 41, 85, camB), ('s15c', 86, 120, camC)], A.get('out', '/home/user/projectks/v2/renders/frames'))
