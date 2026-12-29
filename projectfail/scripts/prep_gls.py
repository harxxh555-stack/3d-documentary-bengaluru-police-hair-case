"""one-off: import the user's 'Mersedes- Benz Maybach GLS 600' by Black Snow (Sketchfab, CC BY 4.0), bake it into car space
(front +x, left +y, ground z=0, metres), merge by group and material, save assets/gls_ready.blend.
groups: w0..w3 = wheels (front -Y, front +Y, rear -Y, rear +Y), d0..d3 = brake discs, c0..c3 = calipers, mech, engine, cabin, glass, body"""
import bpy, bmesh, math, re, sys
from mathutils import Matrix, Vector
S = 5.208 / 5.054; X0 = 0.19
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/user/projectfail/assets/gls_src/scene.gltf'); bpy.context.view_layer.update()
T = Matrix(((0, -S, 0, X0), (S, 0, 0, 0), (0, 0, S, 0.09 * S), (0, 0, 0, 1)))
MECH = ('strut', 'spring', 'lowerarm', 'subframe', 'swaybar', 'halfshaft', 'hub', 'exhaust', 'heatshield', 'dno', 'tubs', 'radiator', 'driveshaft', 'transmission', 'fueltank', 'upperarm', 'steeringbox', 'airbox', 'intercooler'); ENG = ('block_v8', 'gls_engine', 'gls_dvig')
CAB = ('gls_dash', 'gls_steer', 'gls_int', 'gls_seat', 'gls_doorpanel', 'gauge', 'screen', 'pedal', 'gls_shift')
g = {}; names = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    n = o.name.lower(); me = o.data.copy(); me.transform(T @ o.matrix_world); mat = o.data.materials[0].name if len(o.data.materials) else 'none'
    if (T @ o.matrix_world).determinant() < 0: me.flip_normals()
    c = Vector((0, 0, 0)); [c.__iadd__(v.co) for v in me.vertices]; c /= max(1, len(me.vertices)); wi = (0 if c.x > 0 else 2) + (0 if c.y < 0 else 1)
    if n.startswith('object_4') or n.startswith('wheel.'): k = 'w%d' % wi
    elif 'brakedisc' in n: k = ('c%d' if 'caliper' in n else 'd%d') % wi
    elif any(q in n for q in ENG): k = 'engine'
    elif any(q in n for q in MECH): k = 'mech'
    elif any(q in n for q in CAB): k = 'cabin'
    elif 'glass' in mat.lower(): k = 'glass'
    else: k = 'body'
    g.setdefault((k, mat), []).append(me); names.setdefault((k, mat), []).append(o.name)
keep = []
for (k, mat), ms in sorted(g.items()):
    bm = bmesh.new(); [bm.from_mesh(m) for m in ms]; me = bpy.data.meshes.new('gls_%s_%s' % (k, mat)); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials[mat]); o = bpy.data.objects.new(me.name, me); o['grp'] = k; keep.append(o)
    lo = [round(min(v.co[i] for v in me.vertices), 2) for i in range(3)]; hi = [round(max(v.co[i] for v in me.vertices), 2) for i in range(3)]; print(k, mat, len(me.polygons), lo, hi, len(ms), ';'.join(sorted({re.sub(r'\.0\d\d_.*', '', x) for x in names[(k, mat)]}))[:150])
bpy.data.libraries.write('/home/user/projectfail/assets/gls_ready.blend', set(keep), fake_user=True, compress=True); print('SAVED', len(keep), sum(len(o.data.polygons) for o in keep))
