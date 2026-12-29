import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from cars import *
s=setup_ch(res=0.3,spp=4,frame_end=2,exp=0.2); coll=s.collection; G=gls_car(coll,inside=True); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
# steering wheel rim: search from the driver's side, polar around (y,z) centre guesses
for cy,cz in ((-0.40,1.10),):
    for a in range(0,360,30):
        hs=[]
        for k in range(60,215,3):
            r=k/1000; y=cy+r*math.sin(math.radians(a)); z=cz+r*math.cos(math.radians(a)); h=s.ray_cast(dg,Vector((0.35,y,z)),Vector((1,0,0)),distance=0.40)
            if h[0]: hs.append((k,round(h[1].x,3),h[4].name[10:28]))
        rim=[q for q in hs if q[1]<0.70]; print('A',a,'rim r',(rim[-1][0] if rim else None),'x',(rim[-1][1] if rim else None),[q for q in rim[-4:]])
print('switch scan')
for z in (1.00,0.98,0.96,0.94,0.92,0.90,0.88):
    print('S',z,[(round(y,3),round(h[1].x,3),h[4].name[10:26]) for y in np.arange(-0.70,-0.54,0.02) for h in [s.ray_cast(dg,Vector((0.45,y,z)),Vector((1,0,0)),distance=1)] if h[0] and 'chrome' in h[4].name or h[0] and 'kaki' in h[4].name])
