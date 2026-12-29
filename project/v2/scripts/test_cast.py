import bpy, sys, math, time
sys.path.insert(0, '/home/user/project/v2/scripts')
import rb
from mathutils import Vector
args = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else {}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30
coll = sc.collection
t = time.time()
roles = args.get('who', 'sonu,narayan,cop2,lady,employee,judge,byst1,byst2').split(',')
chars = []
for i, r in enumerate(roles):
    ch = rb.Char(r, coll)
    x = (i - (len(roles) - 1) / 2) * 0.75
    ch.place(1, (x, 0), 0)
    ch.play('f_idle_neutral_01' if ch.sex == 'f' else 'm_idle_neutral_01', 1, 120); ch.face(1, args.get('expr','neutral'))
    ch.blinks(1, 120)
    chars.append(ch)
print('build', time.time() - t)
# floor, wall, light
bpy.ops.mesh.primitive_plane_add(size=30); fl = bpy.context.object
m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.35, 0.33, 0.31, 1); fl.data.materials.append(m)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
sky = w.node_tree.nodes.new('ShaderNodeTexSky')
w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(30))); bpy.context.object.data.energy = 3.5; bpy.context.object.data.angle = math.radians(8)
bpy.ops.object.light_add(type='AREA', location=(2, -4, 3)); L = bpy.context.object; L.data.energy = 600; L.data.size = 3
L.rotation_euler = (math.radians(55), 0, math.radians(25))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); coll.objects.link(cam); sc.camera = cam
cam.data.lens = float(args.get('lens', 35))
d = float(args.get('dist', 7)); cz = float(args.get('cz', 1.2)); tz = float(args.get('tz', 1.0)); yaw = math.radians(float(args.get('yaw', 0)))
cam.location = (d * math.sin(yaw), -d * math.cos(yaw), cz)
direction = Vector((0, 0, tz)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(args.get('spp', 24)); sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x = int(args.get('w', 1280)); sc.render.resolution_y = int(args.get('h', 720)); sc.render.resolution_percentage = 100
sc.frame_set(int(args.get('f', 40)))
sc.render.filepath = args.get('out', '/home/user/project/v2/qc/cast.jpg'); sc.render.image_settings.file_format = 'JPEG'
bpy.ops.render.render(write_still=True)
print('total', time.time() - t)
