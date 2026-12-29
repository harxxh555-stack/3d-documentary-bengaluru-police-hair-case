import bpy,sys,math,mathutils
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]; out=argv[0]; spp=int(argv[1]) if len(argv)>1 else 32
bpy.ops.wm.open_mainfile(filepath='/home/user/projectkbc/assets/host/host_old.blend')
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.device='CPU'
s.render.resolution_x=500; s.render.resolution_y=600
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.05,0.07,0.12,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.7
def L(e,loc,size=1.5):
  ld=bpy.data.lights.new('l','AREA'); ld.energy=e; ld.size=size; o=bpy.data.objects.new('l',ld); s.collection.objects.link(o); o.location=loc
  o.rotation_euler=(Vector((0,-0.1,1.65))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
L(120,(0.9,-1.4,2.2)); L(50,(-1.2,-1.0,1.7)); L(80,(0,1.2,2.2),1.0)
cd=bpy.data.cameras.new('c'); cd.lens=85; c=bpy.data.objects.new('c',cd); s.collection.objects.link(c); s.camera=c
head=Vector((0,-0.05,1.665)); ims=[]
from PIL import Image
for i,(dx,dy) in enumerate([(0,-1),(0.75,-0.66),(1,0.05)]):
  c.location=head+Vector((dx,dy,0.03))*0.95; c.rotation_euler=(head-c.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=f'/tmp/claude-0/s/085283295325/scratchpad/o{i}.png'; bpy.ops.render.render(write_still=True); ims.append(s.render.filepath)
row=Image.new('RGB',(1500,600))
for i,p in enumerate(ims): row.paste(Image.open(p).convert('RGB'),(i*500,0))
row.save(out)
