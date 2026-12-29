import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
import fail_base as B, bpy
from mathutils import Vector
def rs(s,cam,name,n,args,**k):
    c=cam
    for ob in [bpy.data.objects['drone_rock_02_LOD0'],bpy.data.objects['rock_face_02']]: print('SRC',ob.name,[x.name for x in ob.users_collection],ob.hide_render,tuple(round(x,1) for x in ob.matrix_world.translation), s.objects.get(ob.name) is not None)
    I=[o for o in bpy.data.objects if o.instance_type=='COLLECTION' and o.instance_collection and any('drone' in x.name for x in o.instance_collection.all_objects)]; print('INST',len(I),[o.name for o in I][:20])
    s.frame_set(18,subframe=.55); dg=bpy.context.evaluated_depsgraph_get(); M=cam.matrix_world; o=M.translation; seen={}
    for i in range(15):
        for j in range(27):
            d=(M.to_3x3()@Vector(((i/14-.5)*.6,(j/26-.5)*1.1,-1))).normalized(); h,p,_,_,ob,mt=s.ray_cast(dg,o,d)
            if h and 'drone' in ob.name: seen[tuple(round(x,2) for x in mt.translation)]=round((p-o).length,2)
    print('HIT',seen)
    for x in I: print('POS',x.name,tuple(round(v,2) for v in x.matrix_world.translation),tuple(round(v,2) for v in x.scale))
B.render_shot=rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fail_shots.py','exec'),{'__name__':'__main__'})
