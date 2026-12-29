import sys; sys.argv += ['--','shot=I5']
from gey_base import *
h=man((0,-3.2),0,clip='m_cell_phone_talk_01',offset=0,hair=False)
b=h.arm.pose.bones
print('RANGE',[tuple(a.frame_range) for a in bpy.data.actions][:4])
import itertools
for a in h.arm.animation_data.nla_tracks if h.arm.animation_data else []:
    for st in a.strips: print('ST',st.frame_start,st.frame_end,st.action_frame_start,st.action_frame_end)
for off in (0,20,40,60,80,100,130,160,200):
    k=person(coll,'pedhero','q%d'%off,(0,0),0,clip='m_cell_phone_talk_01',f_len=8,z=0,offset=off); s.frame_set(4); p=k.arm.pose.bones; W=k.arm.matrix_world
    print('OFF',off,{sd:round(((W@p['Bip01 %s Hand'%sd].head)-(W@p['Bip01 Head'].head)).length,2) for sd in 'LR'},flush=True)
