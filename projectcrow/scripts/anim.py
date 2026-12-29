import bpy,sys,math
from mathutils import Vector
f=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); s=bpy.context.scene
for o in list(s.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
m=[o for o in s.objects if o.type=='MESH'][0]; a=[o for o in s.objects if o.type=='ARMATURE'][0]
print('MATS',[(n.type,n.image.name,tuple(n.image.size)) for n in m.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'])
print('LEGS',[b.name+'<'+(b.parent.name if b.parent else '-') for b in a.data.bones if not any(w in b.name for w in('Wing','_end'))])
def box():
    dg=bpy.context.evaluated_depsgraph_get(); e=m.evaluated_get(dg); p=[e.matrix_world@v.co for v in e.data.vertices]
    return Vector([min(q[i] for q in p) for i in range(3)]),Vector([max(q[i] for q in p) for i in range(3)])
s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=300
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.8,.85,.9,1)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=5; l.rotation_euler=(.7,.3,.4); s.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.clip_end=1e5
for fr in range(0,253,21):
    s.frame_set(fr); lo,hi=box(); c=(lo+hi)/2; print('F',fr,[round(x,1) for x in lo],[round(x,1) for x in hi])
    d=Vector((1,-.55,.3)).normalized(); cam.location=c+d*max((hi-lo).length*1.6,60); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    s.render.filepath='/home/user/projectcrow/qc/a_%03d.png'%fr; bpy.ops.render.render(write_still=True)
