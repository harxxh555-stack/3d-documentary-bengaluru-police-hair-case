import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/user/projectpm/assets/maybach.glb')
from mathutils import Vector
mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3); n=0
for o in bpy.data.objects:
    if o.type == 'MESH':
        n += 1
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
print('MESHES', n, 'BOUNDS', tuple(round(v,3) for v in mn), tuple(round(v,3) for v in mx))
print('MATS', len(bpy.data.materials), [m.name for m in bpy.data.materials][:60])
print('OBJS', [o.name for o in bpy.data.objects][:80])
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
    a = Vector(map(min, *ws)); b = Vector(map(max, *ws))
    print('OB', o.name, len(o.data.polygons), [m.name for m in o.data.materials][:3], tuple(round(v,2) for v in a), tuple(round(v,2) for v in b))
