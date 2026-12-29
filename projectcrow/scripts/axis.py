import sys; sys.path.insert(0,'/home/user/projectcrow/scripts')
import bpy,math; from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
from crowrig import *
s=bpy.context.scene; c=s.collection; load()
def tst(name,src,ad):
    cr=Crow('t',c,0); cr.animate(1,lambda f:src,{k:(lambda v:lambda f:v)(v) for k,v in ad.items()}); cr.place((0,0,0)); t=cr.tip(1); s.frame_set(1)
    hb=cr.arm.pose.bones[B('Head_05')]; M=cr.arm.matrix_world@hb.matrix; d=(t-M.translation).normalized()
    if name=='rest': global REF; REF=M.to_3x3().inverted()@Vector((0,0,1))
    up=(M.to_3x3()@REF).normalized()
    fl=cr.arm.matrix_world@cr.arm.pose.bones[B('L Foot')].matrix.translation
    print('A %-12s tip %s dir %s up %s footL %s'%(name,*[[round(x,2) for x in v] for v in (t,d,up)],[round(x,3) for x in fl]))
    for o in (cr.arm,cr.me,cr.root): bpy.data.objects.remove(o)
tst('rest',0,{})
for f in (150,154,157,158,159): tst('src%d'%f,f,{})
for b in ('Neck_04','Head_05'):
    for i,a in enumerate('xyz'): tst(b[:4]+a+'30',0,{b:tuple(30 if j==i else 0 for j in range(3))})
for i,a in enumerate('xyz'):
    for sg in (30,-30):
        tst('pel30th%s%d'%(a,sg),0,{'Pelvis_02':(0,0,30),'L Thigh':tuple(sg if j==i else 0 for j in range(3)),'R Thigh':tuple(sg if j==i else 0 for j in range(3))})
tst('pel30',0,{'Pelvis_02':(0,0,30)})
