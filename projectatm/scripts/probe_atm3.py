import sys; sys.path.insert(0,'/home/user/projectpm/scripts')
from pm_base import *
C.reset()
bpy.ops.import_scene.gltf(filepath='/home/user/projectatm/assets/src/atm.glb')
dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for z in [x/100 for x in range(250,380,4)]:
    row=''
    for y in [v/100 for v in range(-90,91,5)]:
        hit,loc,n,i,o,m=sc.ray_cast(dg,Vector((3,y,z)),Vector((-1,0,0)))
        row+= ' %4.2f'%loc.x if hit else '  ---'
    print('%.2f'%z,row)
