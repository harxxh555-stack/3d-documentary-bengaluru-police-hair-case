import bpy,math
from mathutils import Vector,Euler
bpy.ops.wm.open_mainfile(filepath='/home/user/projectkbc/assets/host/host_old.blend')
s=bpy.context.scene; arm=bpy.data.objects['host_rig']
pb=arm.pose.bones; print([b.name for b in pb if 'Arm' in b.name or 'Fore' in b.name])
def rot(n,axis,deg):
  b=pb[n]; b.rotation_mode='XYZ'
  # rotate in world space about axis
  M=arm.matrix_world@b.matrix; R=Euler([math.radians(deg) if a==axis else 0 for a in 'XYZ']).to_matrix().to_4x4()
  loc=M.translation.copy(); M2=R@M; M2.translation=loc; b.matrix=arm.matrix_world.inverted()@M2; bpy.context.view_layer.update()
la=[n for n in pb.keys() if n.startswith('LeftArm_')][0]; ra=[n for n in pb.keys() if n.startswith('RightArm_')][0]
lf=[n for n in pb.keys() if n.startswith('LeftForeArm_')][0]; rf=[n for n in pb.keys() if n.startswith('RightForeArm_')][0]
# figure side: left arm points +x or -x?
xl=(arm.matrix_world@pb[la].tail).x
sgn=1 if xl>0 else -1
rot(la,'Y',72*sgn); rot(ra,'Y',-72*sgn)
rot(lf,'X',-40); rot(rf,'X',-40)
s.render.engine='CYCLES'; s.cycles.samples=48; s.cycles.device='CPU'; s.render.resolution_x=720; s.render.resolution_y=1080
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.02,0.05,0.14,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.8
def L(e,loc,size=1.5,col=(1,1,1)):
  ld=bpy.data.lights.new('l','AREA'); ld.energy=e; ld.size=size; ld.color=col; o=bpy.data.objects.new('l',ld); s.collection.objects.link(o); o.location=loc
  o.rotation_euler=(Vector((0,0,1.4))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
L(260,(1.3,-2.0,2.4)); L(90,(-1.6,-1.4,1.8),col=(0.6,0.8,1)); L(200,(0,1.5,2.4),1.0,(0.5,0.8,1))
cd=bpy.data.cameras.new('c'); cd.lens=50; c=bpy.data.objects.new('c',cd); s.collection.objects.link(c); s.camera=c
tgt=Vector((0,0,1.38)); c.location=Vector((0.55,-2.1,1.55)); c.rotation_euler=(tgt-c.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath='/home/user/projectkbc/assets/host/host_old_mid.png'; bpy.ops.render.render(write_still=True)
