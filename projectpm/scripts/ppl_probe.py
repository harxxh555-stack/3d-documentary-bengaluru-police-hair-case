import bpy, sys, math
sys.path.insert(0, '/home/user/projectpm/scripts')
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
D = '/home/user/projectpm/assets/people/'
for i, f in enumerate(('ak47', 'attacker', 'pm')):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=D + f + '.glb')
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3); mx = -mn
    for o in new:
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    arm = [o for o in new if o.type == 'ARMATURE']
    print('MODEL', f, 'bounds', tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx))
    if arm:
        a = arm[0]; print('  bones', len(a.data.bones), [b.name for b in a.data.bones][:70])
    print('  actions', [(ac.name, tuple(ac.frame_range)) for ac in bpy.data.actions][-10:])
