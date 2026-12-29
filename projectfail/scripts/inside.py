"""which pieces of the mountain pass through the cabin.  inside.py -- shot=D2"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
import fail_base as B, bpy
from mathutils import Vector
import numpy as np
def rs(s,cam,name,n,args,**k):
    def root(o):
        while o.parent: o=o.parent
        return o
    print('ROOTS',{root(o).name for o in bpy.data.objects})
    for f in (16,17,18,19,20,21):
        s.frame_set(f); c=cam.matrix_world.translation; print('F',f,'cam',tuple(round(x,2) for x in c))
        for o in bpy.data.objects:
            if o.type!='MESH' or o.hide_render or not root(o).animation_data: continue
            e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.data; nv=len(m.vertices)
            if not nv: continue
            v=np.empty(nv*3,'f'); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); w=v@M[:3,:3].T+M[:3,3]
            lo,hi=w.min(0),w.max(0); i=((w>np.array([-1.2,-.7,.05]))&(w<np.array([1.4,1.3,1.6]))).all(1).sum(); d=np.linalg.norm(w-np.array(c),axis=1).min()
            if i or (d<1.0): print('  IN',o.name,'verts',int(i),'near cam',round(float(d),2))
    print('INSIDE-END',flush=True)
B.render_shot=rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fail_shots.py','exec'),{'__name__':'__main__'})
