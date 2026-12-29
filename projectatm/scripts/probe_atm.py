import sys; sys.path.insert(0,'/home/user/projectpm/scripts')
from pm_base import *
C.reset(); s = C.setup_render(res_scale=1, samples=8)
s.render.resolution_x, s.render.resolution_y = 600, 800
C.sky_world(sun_elev=40, sun_rot=200, strength=0.8)
bpy.ops.import_scene.gltf(filepath='/home/user/projectatm/assets/src/atm.glb')
for o in bpy.data.objects:
    if o.type=='MESH':
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]; c=sum(bb,Vector())/8
        mn=Vector(map(min,*bb)); mx=Vector(map(max,*bb))
        print('OBJ',o.name, tuple(round(v,2) for v in mn), tuple(round(v,2) for v in mx), [m.name for m in o.data.materials])
cam = C.camera('c', lens=35); s.camera=cam
for i,(x,y) in enumerate([(9,0),(-9,0),(0,9),(0,-9)]):
    cam.location=(x,y,3.2); cam.rotation_euler=look_euler(cam.location, Vector((0,0,2.4)))
    s.render.filepath='/home/user/projectatm/qc/atm_side%d.png'%i; bpy.ops.render.render(write_still=True)
