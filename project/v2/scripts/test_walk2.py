import bpy, sys, math, time
sys.path.insert(0, '/home/user/project/v2/scripts')
import rb
from mathutils import Vector
args = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else {}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30; coll = sc.collection
so = rb.Char('sonu', coll); na = rb.Char('narayan', coll)
so.place(1, (-2.5, 0.6), 90); so.play('f_idle_neutral_01', 1, 20)
so.walk([(-0.5, 0.3)], 20)                       # walk in, stop
so.face_dir(so.t, (0.6, 0.0)); so.play('f_gestic_talk_angry_01', so.t, 90); so.face(so.t, 'shout'); so.talk(so.t, so.t + 80)
na.place(1, (0.6, 0.0), 270); na.play('m_idle_angry_01', 1, 60); na.face(1, 'stern')
na.play('m_gestic_talk_angry_01', 70, 100); na.face(70, 'angry')
for c in (so, na): c.blinks(1, 200)
print('end', so.t)
bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object
m = bpy.data.materials.new('floor'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = (0.25, 0.25, 0.26, 1); bs.inputs['Roughness'].default_value = 0.6; fl.data.materials.append(m)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
sky = w.node_tree.nodes.new('ShaderNodeTexSky'); w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = 0.25
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-40))); bpy.context.object.data.energy = 3; bpy.context.object.data.angle = math.radians(6)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); coll.objects.link(cam); sc.camera = cam; cam.data.lens = 40
cam.location = (-0.5, -5.0, 1.45); cam.rotation_euler = (Vector((-0.6, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 360, 640, 100
sc.render.image_settings.file_format = 'JPEG'
for f in [int(x) for x in args.get('frames', '1,15,30,45,60,75,95,120,150,175').split(',')]:
    sc.frame_set(f); sc.render.filepath = f'/home/user/project/v2/qc/walk_{f:03d}.jpg'; bpy.ops.render.render(write_still=True)
