"""first look at the Maybach on the mountain road"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
from fail_sets import *
import time
s=setup_ch(res=0.32,spp=8,frame_end=2,exp=0.15); coll=s.collection; s.render.use_motion_blur=False
print('EMPTY', [n for n in ('empty','loft','_section','wheel') if n in globals()])
sys.path.insert(0,'/home/user/projectpm/scripts')
import importlib; pm=importlib.import_module('pmlib'); print('PM ok', pm.SFA, pm.SWR, len(bpy.data.objects))
D=pm.sedan('may',coll); print('KIDS',len(D['root'].children),[o.name for o in D['wheels']])
