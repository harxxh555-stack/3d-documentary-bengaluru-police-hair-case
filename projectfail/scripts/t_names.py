import sys; sys.argv=['x','--','shot=D1','nos']
import fail_base; from fail_base import *
def rr(s_,cam,*a,**k):
    for ch in chars:
        print('CH',ch.name,[(m.name,len(m.data.vertices),m.hide_render,[x.name for x in m.data.materials],m is ch.face_mesh,[md.type for md in m.modifiers]) for m in ch.meshes])
    for o in bpy.data.objects:
        if o.type=='MESH' and any(md.type=='ARMATURE' for md in o.modifiers): print('SK',o.name,len(o.data.vertices),o.hide_render)
fail_base.render_shot=rr; fail_base.belt=lambda *a,**k: None
g={'__name__':'x'}; src=open('/home/user/projectfail/scripts/fail_shots.py').read().replace('from fail_base import *','from fail_base import *\nbelt=lambda *a,**k:None'); exec(compile(src,'fs','exec'),g)
