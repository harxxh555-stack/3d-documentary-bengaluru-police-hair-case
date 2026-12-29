import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from cars import *
s=setup_ch(res=0.3,spp=4,frame_end=2,exp=0.2); coll=s.collection; G=gls_car(coll); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def hit(p,d,m=2.0):
    r=s.ray_cast(dg,Vector(p),Vector(d).normalized(),distance=m); return (tuple(round(v,3) for v in r[1]),tuple(round(v,2) for v in r[2]),r[4].name[:34]) if r[0] else None
print('DASH right of the wheel, ray +x')
for z in (1.02,0.98,0.94,0.92,0.90,0.88,0.86,0.82,0.78):
    print(z,[ (y,)+(hit((0.45,y,z),(1,0,0)) or (None,)) for y in (-0.60,-0.66,-0.70)])
print('SEAT down'); [print(x,hit((x,-0.41,1.30),(0,0,-1))) for x in (-0.3,-0.15,0,0.15,0.3,0.45,0.6)]
print('BACKREST'); [print(z,hit((0.3,-0.41,z),(-1,0,0))) for z in (0.8,0.95,1.1,1.25,1.4)]
print('ROOF',hit((0.1,-0.41,1.2),(0,0,1))); print('FLOOR',hit((0.55,-0.41,0.70),(0,0,-1)))
w=[o for o in G['parts']['cabin'] if any(k in o.name.lower() for k in ('rul','wheel','steer'))]; print([o.name for o in w][:10])
for o in w:
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]; print(o.name,[round(min(v[i] for v in bb),3) for i in range(3)],[round(max(v[i] for v in bb),3) for i in range(3)])
print('RIM scan'); 
for a in range(0,360,30):
    c=Vector((0.6,-0.40,1.10)); 
print([ (y,hit((0.2,y,1.10),(1,0,0))) for y in (-0.20,-0.215,-0.23,-0.57,-0.585,-0.60)]); print([(z,hit((0.2,-0.405,z),(1,0,0))) for z in (0.88,0.90,0.92,0.94,1.24,1.26,1.28,1.30)])
