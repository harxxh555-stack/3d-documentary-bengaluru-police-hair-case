"""first things the lens sees, per frame.  rays.py -- shot=D2"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
import fail_base as B, bpy
from collections import defaultdict
from mathutils import Vector
def rs(s,cam,name,n,args,**k):
    for f in (16,17,18,19,20,21):
      for sub in (-.45,0,.4):
        s.frame_set(f if sub>=0 else f-1, subframe=sub if sub>=0 else 1+sub); dg=bpy.context.evaluated_depsgraph_get(); M=cam.matrix_world; o=M.translation; D=defaultdict(lambda:[0,9])
        for i in range(27):
            for j in range(48):
                t=1/ (2*cam.data.lens/cam.data.sensor_width) if cam.data.sensor_fit!='VERTICAL' else 1/(2*cam.data.lens/cam.data.sensor_height)
                x=(i/26-.5)*2*t*9/16; y=(j/47-.5)*2*t; d=(M.to_3x3()@Vector((x,y,-1))).normalized(); h,p,_,_,ob,_=s.ray_cast(dg,o,d)
                if h: e=D[ob.name]; e[0]+=1; e[1]=min(e[1],(p-o).length)
        print('RAY',f,sub,[(a,b[0],round(b[1],2)) for a,b in sorted(D.items(),key=lambda z:z[1][1])[:9]])
    L=[o for o in bpy.data.objects if o.type=='LIGHT']; print('RAYEND',flush=True)
B.render_shot=rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fail_shots.py','exec'),{'__name__':'__main__'})
