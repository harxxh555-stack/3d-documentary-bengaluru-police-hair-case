import sys; sys.path.insert(0,'/home/user/projectks/scripts')
from kslib import *
C.reset()
s=C.setup_render(res_scale=0.4, samples=16, frame_start=1, frame_end=1)
hdri_world('qwantani_night_puresky', 0.035)
coll=C.collection('SET')
highway(coll, length=400, x0=-200, lamps=(-40,60,40))
car=suv('suv', C.collection('CAR'))
car['root'].location=(0,-1.9,0)
tr=sand_truck('truck', C.collection('TRUCK'))
tr['root'].location=(14,-1.9,0)
nh_sign(coll, 30)
cam=C.camera('cam', lens=30); cam.location=(6,-7.5,1.6); cam.rotation_euler=C.look_rot((6,-7.5,1.6),(3,-1.5,0.9))
s.camera=cam
s.render.filepath='/tmp/claude-0/s/085283295325/scratchpad/veh3.jpg'
bpy.ops.render.render(write_still=True)
cam.location=(5,-0.8,1.5); cam.rotation_euler=C.look_rot((5,-0.8,1.5),(14,-1.9,1.6))
s.render.filepath='/tmp/claude-0/s/085283295325/scratchpad/veh4.jpg'
bpy.ops.render.render(write_still=True)
