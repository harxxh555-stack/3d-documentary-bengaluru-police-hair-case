import bpy, sys, math
from mathutils import Vector
f = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
if f.endswith('.glb'): bpy.ops.import_scene.gltf(filepath=f)
else: bpy.ops.import_scene.fbx(filepath=f)
obs = [o for o in bpy.data.objects if o.type == 'MESH']
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE']
print('MESHES', len(obs), [o.name for o in obs][:30])
print('ARM', [(a.name, len(a.data.bones)) for a in arm], 'ACTIONS', [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
mn = Vector((1e9,)*3); mx = -mn
for o in obs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
print('BBOX', tuple(round(v,3) for v in mn), tuple(round(v,3) for v in mx))
print('POLYS', sum(len(o.data.polygons) for o in obs))
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.device = 'CPU'
s.render.resolution_x, s.render.resolution_y = 1000, 700
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.0; w.node_tree.nodes['Background'].inputs[0].default_value=(0.6,0.62,0.65,1); s.world = w
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3; sun.rotation_euler = (0.8, 0.2, 0.6); s.collection.objects.link(sun)
c = (mn + mx) / 2; d = (mx - mn).length
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam
cam.location = c + Vector((d*0.55, -d*0.85, d*0.35))
cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.clip_end = d * 20
s.render.filepath = '/home/user/projectatm/qc/inspect_' + f.split('/')[-1].split('.')[0] + '.png'
bpy.ops.render.render(write_still=True)
