import sys; sys.path.insert(0,'/home/user/projectcrow/scripts')
import bpy,math; from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
from crowrig import *; import crowrig
s=bpy.context.scene; c=s.collection; load()
import numpy as np
keys=[k for k in SRC['cur'] if 'rotation' in k[0]]
V=np.array([[SRC['cur'][k].evaluate(f) for k in keys] for f in range(0,253)])
D=lambda a,b: float(np.sqrt(((V[a]-V[b])**2).sum()))
print('CYC',sorted([(round(D(a,b),3),a,b) for a in range(176,235) for b in range(a+8,min(a+45,250))])[:12])
print('REST',[ (f,round(D(0,f),2)) for f in range(0,253,6)])
print('FOOT',SRC['foot'],'TIP',SRC['tip'])
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.render.resolution_x=420; s.render.resolution_y=420
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.8,.95,1)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=5; l.rotation_euler=(.8,.3,.6); c.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); c.objects.link(cam); s.camera=cam; cam.data.clip_start=.01; cam.data.lens=60
bpy.ops.mesh.primitive_plane_add(size=4)
cr=Crow('k',c); cr.place((0,0,0))
T=[('base',0,{}),('nx',0,{'Neck_04':(30,0,0)}),('ny',0,{'Neck_04':(0,30,0)}),('nz',0,{'Neck_04':(0,0,30)}),('hx',0,{'Head_05':(30,0,0)}),('hy',0,{'Head_05':(0,30,0)}),('hz',0,{'Head_05':(0,0,30)}),
   ('peck52',52,{}),('jx',0,{'Queue de cheval 1_06':(0,0,22)}),('peck_n',52,{'Neck_04':(0,0,-20)}),('peck_n2',52,{'Neck_04':(0,0,20)}),('jx-',0,{'Queue de cheval 1_06':(0,0,-22)})]
F=len(T); adds={}
for b in ('Neck_04','Head_05','Queue de cheval 1_06'): adds[b]=(lambda b: lambda f: T[f-1][2].get(b,(0,0,0)))(b)
cr.animate(F,lambda f:T[f-1][1],adds)
for i,(n,_,_) in enumerate(T):
    t=cr.tip(i+1); print('TIP',n,[round(x,3) for x in t])
    d=Vector((1,-.75,.35)).normalized(); s.camera.location=Vector((0,-.08,.17))+d*1.05; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    s.render.filepath='/home/user/projectcrow/qc/rt_%02d_%s.png'%(i,n); bpy.ops.render.render(write_still=True)
