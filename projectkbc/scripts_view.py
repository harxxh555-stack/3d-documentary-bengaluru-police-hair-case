import bpy,sys,math,mathutils
argv=sys.argv[sys.argv.index('--')+1:]; src,out=argv[0],argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ms=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.materials]
for o in bpy.context.scene.objects:
  if o.type=='MESH' and not o.data.materials: o.hide_render=True
for o in ms: print(o.name,len(o.data.vertices),[m.name for m in o.data.materials], o.dimensions[:])
pts=[o.matrix_world@mathutils.Vector(c) for o in ms for c in o.bound_box]
mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
print('bbox',mn,mx)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.device='CPU'
s.render.resolution_x=900; s.render.resolution_y=600
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0.6
H=mx.z-mn.z; head=mathutils.Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mx.z-H*0.07))
ld=bpy.data.lights.new('k','AREA'); ld.energy=300; ld.size=2; lo=bpy.data.objects.new('k',ld); s.collection.objects.link(lo); lo.location=head+mathutils.Vector((1.5,-2,1.5)); lo.rotation_euler=(0.9,0,0.6)
cd=bpy.data.cameras.new('c'); cd.lens=85; c=bpy.data.objects.new('c',cd); s.collection.objects.link(c); s.camera=c
import os
views=[(0,-1),(0.7,-0.7),(1,0)]
from PIL import Image
ims=[]
for i,(dx,dy) in enumerate(views):
  # assume front faces -Y; try both
  c.location=head+mathutils.Vector((dx,dy,0.05))*H*0.55*1.6
  d=head-c.location; c.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
  s.render.filepath=f'/tmp/claude-0/s/085283295325/scratchpad/v{i}.png'; s.render.resolution_x=400
  bpy.ops.render.render(write_still=True); ims.append(s.render.filepath)
c.location=mathutils.Vector(((mn.x+mx.x)/2,mn.y-H*2.2,(mn.z+mx.z)/2)); cd.lens=50
c.rotation_euler=(math.pi/2,0,0); s.render.filepath='/tmp/claude-0/s/085283295325/scratchpad/vfull.png'; bpy.ops.render.render(write_still=True); ims.append(s.render.filepath)
row=Image.new('RGB',(1600,600)); 
for i,p in enumerate(ims): row.paste(Image.open(p).convert('RGB'),(i*400,0))
row.save(out)
