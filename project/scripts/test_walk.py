import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import common as C
from lib import character as CH
C.reset()
s = C.setup_render(res_scale=0.3, samples=12, frame_start=1, frame_end=110)
cast = CH.CAST()
ch = CH.Character(cast[C.args().get('who','sonu')])
ch.place(1,(-2.0,0),90)
ch.walk_to(5,85,[(-2.0,0),(1.2,0)])
ch.key('heading',85,90); ch.key('heading',100,170)
ch.bake(1,90)
C.box('floor',(20,20,0.02),(0,0,-0.01),C.mat('floor',(0.55,0.5,0.45),rough=0.5,bump=0.2))
C.sky_world(40,150,0.5); C.sun(3,(55,0,30))
cam=C.camera(lens=24); cam.location=(-0.4,-4.2,1.0); cam.rotation_euler=C.look_rot(cam.location,(0,0,0.9))
out='/home/user/project/quality_control/walk'
C.render_frames(out,1,110,step=int(C.args().get('step',6)))
