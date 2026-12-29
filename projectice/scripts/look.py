import sys
sys.path.insert(0, '/home/user/projectice/scripts')
from ice_base import *
winter(rot=SUN_B); rd = sghat(coll, s0=-30, s1=110); G = gls_car(coll); gls_lights(13.0); drive_road(G, rd, F, lambda f: 8 + .8 * f, lambda f: 1.9); cam = cam_new(26); flakes(lambda f: rd.p(6, 0, 3))
w = A.get('w', 'b')
if w == 'b': cam_on(cam, lambda u: rd.p(1.0, .3, 2.5), lambda u: rd.p(12, 1.0, .2))
else: cam_on(cam, lambda u: rd.p(17.5, .4, .45), lambda u: rd.p(8, 1.7, 1.0))
go(cam)
