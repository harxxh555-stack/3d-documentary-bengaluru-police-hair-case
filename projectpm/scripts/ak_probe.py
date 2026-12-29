import bpy, sys, math
sys.path.insert(0, '/home/user/projectpm/scripts')
from pm_base import *
from mathutils import Vector
s, car, fogv = base(env=False, real=False)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
C.color_world((0.6, 0.6, 0.62), 1.0); C.sun(energy=3.0, rot=(50, 0, 30))
bpy.ops.import_scene.gltf(filepath='/home/user/projectpm/assets/people/ak47.glb')
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o, do_unlink=True)
bpy.data.objects['Object_5'].data.pose_position = 'REST'
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type == 'MESH':
        me = o.evaluated_get(dg).to_mesh()
        ws = [o.matrix_world @ v.co for v in me.vertices]
        mn = Vector(map(min, *ws)); mx = Vector(map(max, *ws))
        print('AKMESH', o.name, tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx))
    print('OBJ', o.name, o.type, tuple(round(v,3) for v in o.scale), o.parent.name if o.parent else None)

o = bpy.data.objects['0']
c = C.camera('c', lens=50); 
import mathutils
mn = Vector(map(min, *[o.matrix_world @ v.co for v in o.evaluated_get(dg).to_mesh().vertices])); mx = Vector(map(max, *[o.matrix_world @ v.co for v in o.evaluated_get(dg).to_mesh().vertices]))
ctr = (mn + mx) / 2; L = (mx - mn).length
s.render.resolution_x, s.render.resolution_y = 1200, 600; s.render.resolution_percentage = 50; s.cycles.samples = 8
for i, d in enumerate((Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)))):
    c.location = ctr + d * L * 1.2; c.rotation_euler = look_euler(c.location, ctr); s.camera = c
    s.render.filepath = PM + '/qc/ak_%d.jpg' % i; bpy.ops.render.render(write_still=True)
me = o.evaluated_get(dg).to_mesh()
ws = [o.matrix_world @ v.co for v in me.vertices]
import statistics
for ax in range(3):
    vals = sorted(w[ax] for w in ws); n = len(vals)
    print('AX', ax, [round(vals[int(n*q)], 1) for q in (0, 0.02, 0.1, 0.5, 0.9, 0.98)], round(vals[-1], 1))
# islands
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen = set(); isl = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; cur = []
    while st:
        x = st.pop()
        if x.index in seen: continue
        seen.add(x.index); cur.append(x.index)
        st.extend(e.other_vert(x) for e in x.link_edges)
    isl.append(cur)
for c_ in sorted(isl, key=len, reverse=True)[:12]:
    pts = [ws[i] for i in c_]; a = Vector(map(min, *pts)); b = Vector(map(max, *pts))
    print('ISL', len(c_), tuple(round(x, 1) for x in a), tuple(round(x, 1) for x in b))
print('NISL', len(isl))
for lo, hi in ((-480, -400), (-400, -200), (-200, 0), (0, 200), (200, 400), (400, 470)):
    sel = [w for w in ws if lo <= w[2] < hi]
    if sel:
        print('SEC', lo, hi, len(sel), 'y', round(min(w[1] for w in sel)), round(max(w[1] for w in sel)), 'x', round(min(w[0] for w in sel)), round(max(w[0] for w in sel)))
