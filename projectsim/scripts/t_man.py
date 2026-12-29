import sys; sys.path.insert(0,'/home/user/projectsim/scripts')
from sim_base import *
roles=['pedhero','judge','tmanc']; 
h=[man((x,0),0,clip='m_sit_chair_idle_neutral_01',name='m%d'%i,role=r,hair=(i==0)) for i,(x,r) in enumerate(zip((-.9,0,.9),roles))]
C.box('fl',(8,8,.02),(0,0,-.01),C.mat('fl',(.3,.3,.3)),coll); C.area('k',(-1.5,-2.5,2.6),1.5,120,target=(0,0,1)); env()
s.frame_set(1)
for b in ('Head','Pelvis','R Hand','Spine2'): print('BONE',b,(h[0].arm.matrix_world@h[0].arm.pose.bones['Bip01 '+b if b!='Pelvis' else 'Bip01 Pelvis'].head)[:])
cam=cam_new(35); cam_on(cam,lambda u:(0,-4.6,1.15),lambda u:(0,0,.75)); go(cam)
