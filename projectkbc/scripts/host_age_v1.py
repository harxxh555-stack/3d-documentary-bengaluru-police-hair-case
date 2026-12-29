# Ages the CC-BY host model (sunnykhude/Sketchfab): silver hair, white beard (paint + particle hair), glasses, wrinkles.
import bpy,bmesh,sys,math,numpy as np,mathutils
from mathutils import Vector
SRC='/home/user/projectkbc/assets/host/host_young_orig.glb'
OUT='/home/user/projectkbc/assets/host/host_old.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.data.objects):
  if o.type=='MESH' and not o.data.materials: bpy.data.objects.remove(o)
head=bpy.data.objects['Object_8']; arm=head.parent
rng=np.random.default_rng(7)
def img_np(im):
  a=np.array(im.pixels[:],dtype=np.float32).reshape(im.size[1],im.size[0],4); return a
def np_img(im,a): im.pixels[:]=a.ravel()
def blur(m,r):
  from scipy.ndimage import gaussian_filter; return gaussian_filter(m,r)
# ---------- HEAD TEXTURE ----------
im=bpy.data.images['Image_2']; A=img_np(im)   # rows bottom->top in blender
T=A[::-1].copy()                               # top-down, matches exported png coords
H,W=T.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rgb=T[...,:3]; lum=rgb@np.array([.3,.59,.11],np.float32)
face=((xx-512)/250)**2+((yy-600)/330)**2<1.0
hair=blur(((lum<0.10)&~(((xx-512)/215)**2+((yy-600)/290)**2<1)).astype(np.float32),2.5)
hair=np.clip(hair*1.3,0,1)
# silver hair with strands (strands run along y in this UV)
from scipy.ndimage import gaussian_filter
n=rng.random((H,W)).astype(np.float32); strand=gaussian_filter(n,(14,0.8)); strand=(strand-strand.mean())/strand.std()
silver=np.clip(0.60+0.11*strand,0.32,0.92)
hc=np.stack([silver*1.0,silver*0.985,silver*0.96],-1)
rgb=rgb*(1-hair[...,None])+hc*hair[...,None]
# eyebrows: dark pixels just beyond eyes (y 700-770)
brow=((np.abs(xx-512)>25)&(np.abs(xx-512)<150)&(yy>690)&(yy<780)).astype(np.float32)
bdark=np.clip((0.42-lum)/0.2,0,1)*blur(brow,4)
rgb=rgb*(1-bdark[...,None]*0.85)+np.stack([silver*.95]*3,-1)*bdark[...,None]*0.85
# skin aging: desat + slight dull, wrinkles, under-eye, age spots
skin=np.clip(1-hair-bdark,0,1)[...,None]
g=(rgb@np.array([.3,.59,.11],np.float32))[...,None]
rgb=rgb*(1-0.18*skin)+(g*np.array([1.03,0.97,0.92],np.float32))*0.18*skin
def line_mask(pts,w):
  m=np.zeros((H,W),np.float32)
  for (x0,y0),(x1,y1) in zip(pts[:-1],pts[1:]):
    for t in np.linspace(0,1,60):
      x=x0+(x1-x0)*t; y=y0+(y1-y0)*t; m[int(y)-1:int(y)+2,int(x)-1:int(x)+2]=1
  return blur(m,w)
wr=np.zeros((H,W),np.float32)
for k in range(4):   # forehead lines
  y=790+k*16; wr+=line_mask([(430,y+4),(470,y),(512,y-2),(555,y),(595,y+4)],1.6)*0.9
for s in (-1,1):     # nasolabial folds, crow's feet, under-eye bags
  wr+=line_mask([(512+s*40,580),(512+s*55,535),(512+s*62,490),(512+s*58,455)],2.2)*1.3
  for a in (-14,0,14): wr+=line_mask([(512+s*130,680),(512+s*160,680+a)],1.2)*0.8
  wr+=line_mask([(512+s*60,645),(512+s*88,638),(512+s*115,645)],2.5)*0.9
wr=np.clip(wr/ wr.max()*1.4,0,1)*(1-hair)
rgb=rgb*(1-0.28*wr[...,None])
bag=blur(((((xx-512-88)/45)**2+((yy-648)/14)**2<1)|(((xx-512+88)/45)**2+((yy-648)/14)**2<1)).astype(np.float32),6)
rgb=rgb*(1-0.10*bag[...,None])*np.array([1,0.98,0.99],np.float32)**bag[...,None]
spots=blur((rng.random((H,W))>0.9993).astype(np.float32),2.2)*face*(1-hair); spots=np.clip(spots*12,0,1)
rgb=rgb*(1-0.13*spots[...,None])
# beard paint: moustache + chin goatee, mouth gap kept
bn=gaussian_filter(rng.random((H,W)).astype(np.float32),(0.8,3)); bn=(bn-bn.mean())/bn.std()
mous=(((xx-512)/78)**2+((yy-522)/24)**2<1)&(yy>500)
goat=(((xx-512)/80)**2+((yy-425)/62)**2<1)&(yy<468)
side=(((np.abs(xx-512)-78)/16)**2+((yy-470)/45)**2<1)
bm=blur((mous|goat|side).astype(np.float32),3.0)
bc=np.clip(0.80+0.07*bn,0.6,0.95)
beard=np.stack([bc,bc*0.99,bc*0.97],-1)
rgb=rgb*(1-bm[...,None]*0.92)+beard*bm[...,None]*0.92
T[...,:3]=np.clip(rgb,0,1)
np_img(im,T[::-1].copy()); im.filepath_raw='/home/user/projectkbc/assets/host/tex/head_old.png'; im.file_format='PNG'; im.save()
im.pack()
# hair: less shiny, add slight roughness variation via material
mat=head.data.materials[0]; bs=mat.node_tree.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value=0.55
# ---------- 3D BEARD (particle hair) ----------
me=head.data; mw=head.matrix_world
vg=head.vertex_groups.new(name='beard'); uv=me.uv_layers.active.data
vw={}
for p in me.polygons:
  for li in p.loop_indices:
    u,v=uv[li].uv; px,py=int(u*1023),int((1-v)*1023)
    w=float(bm[py,px]); vi=me.loops[li].vertex_index
    vw[vi]=max(vw.get(vi,0),w)
for vi,w in vw.items():
  if w>0.05: vg.add([vi],min(1,w*1.2),'REPLACE')
ps=head.modifiers.new('beardhair','PARTICLE_SYSTEM'); st=ps.particle_system.settings
st.type='HAIR'; st.count=9000; st.hair_length=0.0075; st.use_advanced_hair=True
st.emit_from='FACE'; st.use_emit_random=True
ps.particle_system.vertex_group_density='beard'; ps.particle_system.vertex_group_length='beard'
st.normal_factor=0.006; st.tangent_factor=0.0; st.factor_random=0.0025
st.child_type='INTERPOLATED'; st.child_percent=4; st.rendered_child_count=4
st.clump_factor=0.3; st.roughness_1=0.0006; st.roughness_endpoint=0.0008
st.root_radius=0.00012 ; st.tip_radius=0.00004; st.radius_scale=1.0
st.display_step=3; st.render_step=3; st.use_hair_bspline=True
hm=bpy.data.materials.new('beard_hair'); hm.use_nodes=True; nt=hm.node_tree
for n in list(nt.nodes):
  if n.type!='OUTPUT_MATERIAL': nt.nodes.remove(n)
hb=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); hb.parametrization='MELANIN'
hb.inputs['Melanin'].default_value=0.12; hb.inputs['Melanin Redness'].default_value=0.3
hb.inputs['Roughness'].default_value=0.35; hb.inputs['Random Color'].default_value=0.25
nt.links.new(hb.outputs[0],nt.nodes['Material Output'].inputs[0])
head.data.materials.append(hm); st.material=len(head.data.materials)
# ---------- GLASSES ----------
gm=bpy.data.materials.new('glasses_frame'); gm.use_nodes=True
b=gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.02,0.02,0.022,1); b.inputs['Roughness'].default_value=0.25; b.inputs['Metallic'].default_value=0.6
lm=bpy.data.materials.new('glasses_lens'); lm.use_nodes=True
b=lm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.9,0.93,0.95,1); b.inputs['Roughness'].default_value=0.02
b.inputs['Transmission Weight'].default_value=1.0; b.inputs['IOR'].default_value=1.12
ex,ey,ez=0.033,-0.123,1.679   # lens centre (front face is -Y)
def rrect(cx,w,h,r,seg=6):
  pts=[]
  for (qx,qz,a0) in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
    for i in range(seg+1):
      a=math.radians(a0+90*i/seg); pts.append((cx+qx+r*math.cos(a),qz+r*math.sin(a)))
  return pts
def curve_obj(name,pts3,closed,bev,mat):
  cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=bev; cu.bevel_resolution=3
  sp=cu.splines.new('POLY'); sp.points.add(len(pts3)-1)
  for i,p in enumerate(pts3): sp.points[i].co=(*p,1)
  sp.use_cyclic_u=closed; ob=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(mat); return ob
parts=[]
for s in (-1,1):
  pts=rrect(s*ex,0.052,0.036,0.008)
  # slight wrap: lenses curve back at outer edge
  p3=[(x,ey+0.010*((abs(x)-0.007)/0.05)**2,ez+z) for x,z in pts]
  parts.append(curve_obj(f'rim{s}',p3,True,0.0016,gm))
  lp=[(x,ey+0.010*((abs(x)-0.007)/0.05)**2+0.0005,ez+z) for x,z in pts]
  bmq=bmesh.new(); vs=[bmq.verts.new(p) for p in lp]; bmq.faces.new(vs); mq=bpy.data.meshes.new(f'lens{s}'); bmq.to_mesh(mq)
  lo=bpy.data.objects.new(f'lens{s}',mq); bpy.context.scene.collection.objects.link(lo); mq.materials.append(lm); parts.append(lo)
  # temple arm to ear
  x0=s*(ex+0.026); parts.append(curve_obj(f'temple{s}',[(x0,ey+0.009,ez+0.012),(s*0.074,ey+0.03,ez+0.012),(s*0.077,ey+0.10,ez+0.004),(s*0.072,ey+0.125,ez-0.018)],False,0.0013,gm))
parts.append(curve_obj('bridge',[(-0.008,ey,ez+0.010),(0,ey-0.002,ez+0.012),(0.008,ey,ez+0.010)],False,0.0014,gm))
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active=parts[0]
for p in parts:
  if p.type=='CURVE':
    bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active=p; bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
gl=[o for o in bpy.context.scene.objects if o.name.startswith(('rim','lens','temple','bridge'))]
for o in gl: o.select_set(True)
bpy.context.view_layer.objects.active=gl[0]; bpy.ops.object.join(); glasses=bpy.context.active_object; glasses.name='host_glasses'
# parent to head bone
hb_name=[b.name for b in arm.data.bones if b.name.startswith('Head_')][0]
mwg=glasses.matrix_world.copy(); glasses.parent=arm; glasses.parent_type='BONE'; glasses.parent_bone=hb_name; glasses.matrix_world=mwg
arm.name='host_rig'; head.name='host_head'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('saved',OUT)
