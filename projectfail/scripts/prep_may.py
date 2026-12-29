"""one-off: load the big Sketchfab file, bake it into car space, split the axles into four wheels, save a light .blend"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts'); sys.path.insert(0,'/home/user/projectpm/scripts')
from fail_sets import *
import pmlib as pm
s=setup_ch(res=0.3,spp=4,frame_end=2); coll=s.collection; D=pm.maybach('mm',coll)
pol=sum(len(o.data.polygons) for o in D['meshes'] if o.name in bpy.data.objects); print('POLYS',pol,'MESHES',len(D['meshes']))
ax={w:i for i,w in enumerate(D['wheels'])}; keep=[]
def bb(o): return [(round(min(v.co[k] for v in o.data.vertices),2),round(max(v.co[k] for v in o.data.vertices),2)) for k in range(3)]
for o in D['meshes']:
    if o.parent in ax:
        a=ax[o.parent]; ys=[v.co.y for v in o.data.vertices]; print('WHEEL',a,o.name,[m.material.name if m.material else None for m in o.material_slots],bb(o),len(o.data.polygons))
        for s_,q in ((-1,0),(1,1)):
            c=o.copy(); c.data=o.data.copy(); coll.objects.link(c); bm=bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y*s_<0],context='VERTS'); bm.to_mesh(c.data); bm.free(); c.parent=None; c.matrix_world=Matrix.Identity(4); c.name='mb_w%d_%s'%(a*2+q,o.name)
            if len(c.data.polygons)==0: bpy.data.objects.remove(c,do_unlink=True); continue
            c['grp']=str(a*2+q); yy=[v.co.y for v in c.data.vertices]; c['yc']=(min(yy)+max(yy))/2; keep.append(c)
    else:
        o.parent=None; o.matrix_basis=Matrix.Identity(4); o.name='mb_b_'+o.name; o['grp']='body'; keep.append(o)
ty=[c for c in keep if c['grp']=='1']; big=max(ty,key=lambda c:max(v.co.z for v in c.data.vertices)); yy=[v.co.y for v in big.data.vertices]; print('TYRE y',min(yy),max(yy)); big['ty']=(min(yy)+max(yy))/2
allv=[(o,bb(o)) for o in keep if o['grp']=='body']; print('BODY x',min(b[0][0] for _,b in allv),max(b[0][1] for _,b in allv),'y',min(b[1][0] for _,b in allv),max(b[1][1] for _,b in allv),'z',min(b[2][0] for _,b in allv),max(b[2][1] for _,b in allv))
print('MATS',sorted({m.material.name for o in keep for m in o.material_slots if m.material}))
for im in bpy.data.images:
    if im.size[0]>2048: print('IMG',im.name,im.size[:]); im.scale(2048,int(2048*im.size[1]/im.size[0]))
    if not im.packed_file and im.size[0]: im.pack()
bpy.data.libraries.write(AS+'maybach_ready.blend',set(keep),fake_user=True,compress=True); print('SAVED')
