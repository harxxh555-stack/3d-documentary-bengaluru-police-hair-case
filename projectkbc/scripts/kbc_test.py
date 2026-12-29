import sys; sys.path.insert(0,'/home/user/projectkbc/scripts')
from kbc_lib import *
a=parse_args()
s=setup(res=float(a.get('res',0.35)),spp=int(a.get('spp',8)))
coll=bpy.context.scene.collection
stage(coll); hot_seat(coll); host_desk(coll)
hr,rig=host(coll)
z=pedestal(coll); blk,sl=crore_block('cr1',coll,PED+Vector((0,0,z)))
vault(coll)
w=rb.Char('byst2',coll,name='winner'); w.place(1,(WIN.x,WIN.y),yaw_deg=90); w.play('m_cheer_01',1,120)
rb.finalize(w)
s.frame_set(40)
cam=C.camera('cam',lens=24); s.camera=cam
cam.location=Vector(eval(a.get('cl','(0.6,-6.8,1.7)'))); cam.rotation_euler=look_euler(cam.location,Vector(eval(a.get('ct','(0.4,0,1.1)'))),cam.rotation_euler.copy())
s.render.filepath=a.get('o','/home/user/projectkbc/qc/settest.jpg'); bpy.ops.render.render(write_still=True)
