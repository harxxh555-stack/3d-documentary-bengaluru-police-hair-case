import bpy,sys,math
from mathutils import Vector
f,o=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f)
s=bpy.context.scene
ms=[x for x in s.objects if x.type=='MESH']; arm=[x for x in s.objects if x.type=='ARMATURE']
print('INFO',f,'mesh',[(m.name,len(m.data.polygons),[x.name for x in m.data.materials if x],bool(m.data.shape_keys)) for m in ms][:6],'arm',[(a.name,len(a.data.bones)) for a in arm],'act',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
if arm: print('BONES',[b.name for b in arm[0].data.bones])
s.frame_set(1); dg=bpy.context.evaluated_depsgraph_get(); pts=[]
for m in ms:
    e=m.evaluated_get(dg); pts+=[e.matrix_world@v.co for v in e.data.vertices]
lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)]); c=(lo+hi)/2; r=(hi-lo).length; print('BOX',lo,hi)
s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=True; s.render.resolution_x=500; s.render.resolution_y=500
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.7,.3,.4); s.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.lens=60; cam.data.clip_end=1e5; cam.data.clip_start=r/1000
for k,a in enumerate((35,125)):
    d=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),.35)).normalized(); cam.location=c+d*r*1.75; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath=o+'_%d.png'%k; bpy.ops.render.render(write_still=True)
