"""glue: Part 2's tools (projectfail, read only) with this reel's edit list, output folder and daytime expressway"""
import sys, os
sys.path.insert(0, '/home/user/projectfail/scripts'); sys.path.insert(0, '/home/user/projecttyre/scripts')
import tyre_edl; sys.modules['fail_edl'] = tyre_edl                    # fail_base reads its timing from here
if '--' not in sys.argv: sys.argv.append('--')
if not any(a.startswith('out=') for a in sys.argv): sys.argv.append('out=/home/user/projecttyre/renders/frames')
import fail_base as FB
from fail_base import *
import tyre_sets; from tyre_sets import *
AS3 = '/home/user/projecttyre/assets/'
FB.ghat = lambda coll, s0=-70, s1=130, **k: hiway(coll, s0, s1)          # every "ride" now passes the expressway
_gn = FB.grab_new
def grab_new(fn):
    """the hidden source models of the trees must stay still: when they ride on the mover too, every planted copy moves twice"""
    e = _gn(fn)
    for c in bpy.data.collections:
        if c.name.startswith('src_'):
            for o in c.all_objects:
                if o.parent is e: o.parent = None
    return e
FB.grab_new = grab_new
SIDE = ('F_side',)                                                       # shots that look at the driver from the passenger side: no rim light on the cheek
LTREE = ('A3', 'F1', 'F2', 'B2', 'W1', 'W3', 'T2', 'T3', 'T4', 'T5', 'F3', 'E2')
EXPO = dict(A3=0.25, F1=0.25, F2=0.25, B2=0.25, F3=0.0, T2=0.0, T3=0.0, T4=0.0, T5=0.0, W1=0.0, W3=0.0).get(SHOT, 0.15)
s.view_settings.exposure = float(A.get('exp', EXPO))
_rs = FB.render_shot
def _render(sc, cam, name, n, args, **k):
    sc.cycles.use_light_tree = SHOT in LTREE
    if 'swap' in A: pass
    return _rs(sc, cam, name, n, args, **k)
FB.render_shot = _render


def flight(k=1.0, side=False):
    """face light; seen from the side the cool rim lamp would bleach the cheek, so it is almost off"""
    face_light(k)
    if side:
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.name.startswith('fr'): o.data.energy *= 0.1
