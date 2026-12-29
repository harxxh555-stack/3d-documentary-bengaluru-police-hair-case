"""still for the thumbnail"""
import sys; sys.argv += ['shot=A1']; sys.path.insert(0, '/home/user/projectsim/scripts')
from sim_base import *
room(); folk_light(1.1, 1.3, 1.2); h = seat(bend=(-6, 0, 0), spine=(-4, 0, 0), offset=60, look_=-.55, face=None); act(h, 1, ramp=1, BrowOuterUp=1.0, BrowInnerUp=.9, EyeWide=1.0, JawOpen=.62)
r = phone('ph', 1.0, screen=ui_mat('scr', UI + 'err.png', 1.7)); P_ = Vector((.010, -.62, 1.325)); r.location = P_; r.rotation_euler = (math.radians(-4), math.radians(7), math.radians(-7)); M = r.rotation_euler.to_matrix()
C.area('fl_', (-.02, -.50, 1.38), .14, 1.7, color=(1, .16, .10), target=(0, -.28, 1.56)); bpy.data.objects['fl_'].visible_glossy = False
for side, sg in (('R', -1), ('L', 1)): hand(h, side, lambda f, sg=sg: P_ + Vector((sg * .088, .070, -.165)), (-sg * .16, -.22, .95), (-sg * .75, -.60, .0), (sg * .9, .2, -.8), curl=(.38, .50))
cam = lens_cam(lambda u: (-.03, -1.03, 1.43), lambda u: (.004, -.45, 1.415), 56, foc=lambda u: (0, -.52, 1.45), fstop=11.0, shake=0, roll=lambda u: -3); go(cam)
