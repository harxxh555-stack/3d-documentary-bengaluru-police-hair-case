import bpy, sys, math
sys.path.insert(0, '/home/user/projectpm/scripts')
from pm_base import *
from mathutils import Vector
D = '/home/user/projectpm/assets/people/'
s, car, fogv = base(env=False, real=False)
C.color_world((0.6, 0.6, 0.62), 1.0)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
C.sun(energy=3.0, rot=(50, 0, 30))
for i, f in enumerate(('ak47', 'attacker', 'pm')):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=D + f + '.glb')
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH':
            print('MESH', f, o.name, len(o.data.polygons), tuple(round(v, 2) for v in o.dimensions), [m.name for m in o.data.materials][:3])
    for o in list(new):
        if o.type == 'MESH' and o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o, do_unlink=True); new.remove(o)
    tops = [o for o in new if o.parent is None]
    if f == 'ak47':
        for o in tops: o.scale = (0.001, 0.001, 0.001)
    for o in tops:
        o.location.x += i * 2.5
bpy.context.view_layer.update()
s.render.resolution_x, s.render.resolution_y = 1500, 800
c = C.camera('c', lens=35); c.location = (2.5, -8, 1.2); c.rotation_euler = look_euler(Vector(c.location), Vector((2.5, 0, 0.9)))
s.camera = c; s.render.resolution_percentage = 50; s.cycles.samples = 12
s.render.filepath = PM + '/qc/ppl.jpg'; bpy.ops.render.render(write_still=True)
