import sys; sys.path.insert(0,'/home/user/projectcrow/scripts')
from crow_lib import *
which=sys.argv[-1]
s=setup_c(res=.45,spp=12,frame_end=20); c=s.collection; daylight()
terrace(c); 
if which!='box': city(c)
B_=atm_box(c); coins_heap(c,(-0.12,-0.08),40,r=.09,z0=PZ+.02,hmax=.05); nuts_heap(c,TRAY,9,.07,.04)
cr=Crow('k',c); cr.animate(20,lambda f:0); cr.place((-0.05,0.02,PZ+BH+.016),yaw=-60)
coin('c',c,(0.2,-.25,PZ+.004)); paper('p',c,.12,.09).location=(-.4,-.15,PZ+.01)
cam=cam_new({'box':50,'city':28,'back':26}[which])
p,t={'box':((.45,-1.0,1.42),(0,0,1.18)),'city':((.5,-1.9,1.55),(0,1,1.25)),'back':((-1.2,2.4,1.9),(0,-1.5,1.1))}[which]
cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.camera=cam; s.frame_set(5)
s.render.filepath=P+'/qc/set_%s.png'%which
import time; t0=time.time(); bpy.ops.render.render(write_still=True); print('RT',which,time.time()-t0)
