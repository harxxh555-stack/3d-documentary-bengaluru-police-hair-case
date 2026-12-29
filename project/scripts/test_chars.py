import sys, os, math, time
sys.path.insert(0, os.path.dirname(__file__))
from lib import common as C
from lib import character as CH
C.reset()
s = C.setup_render(res_scale=0.4, samples=24, frame_start=1, frame_end=40)
s.render.resolution_x, s.render.resolution_y = 1920, 1080
t=time.time()
cast = CH.CAST()
which = C.args().get('who','sonu,narayan,employee').split(',')
chars=[]
for i,w in enumerate(which):
    ch = CH.Character(cast[w])
    x = (i-(len(which)-1)/2)*0.9
    ch.place(1,(x,0),0)
    ch.pose_hand('L',1,'rest'); ch.pose_hand('R',1,'rest')
    ch.pose_hand('R',20,'gesture'); ch.key('brows',20,-1.0); ch.key('talk',10,1.0)
    ch.bake(1,40)
    chars.append(ch)
print('build', time.time()-t)
C.box('floor',(20,20,0.02),(0,0,-0.01),C.mat('floor',(0.5,0.48,0.45),rough=0.5))
C.box('wall',(20,0.1,6),(0,2,3),C.mat('wall',(0.6,0.6,0.62),rough=0.8))
C.sky_world(40,150,0.4); C.sun(3,(55,0,30))
C.area("key",(2,-3,3),3,150,target=(0,0,1.3))
cam=C.camera(lens=float(C.args().get('lens',40)))
d=float(C.args().get('dist',4.6)); z=float(C.args().get('cz',1.2))
yaw=math.radians(float(C.args().get('yaw',0)))
cam.location=(d*math.sin(yaw),-d*math.cos(yaw),z)
cam.rotation_euler=C.look_rot(cam.location,(0,0,float(C.args().get('tz',1.0))))
s.frame_set(int(C.args().get('f',20)))
s.render.filepath=C.args().get('out','/home/user/project/quality_control/chars_test.jpg')
bpy=C.bpy; bpy.ops.render.render(write_still=True)
print('total', time.time()-t)
