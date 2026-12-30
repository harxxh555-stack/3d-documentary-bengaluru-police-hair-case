import sys
sys.argv = ['x', '--', 'shot=' + sys.argv[1], 'probe', 'res=.36', 'spp=8']
sys.path.insert(0, '/home/user/projectfire/scripts')
from fire_base import *
yaw = {'S18': -62, 'S16': 178, 'S15': 0}[SHOT]; h = man((.15, 2.5), yaw, offset=30); u_ = (lambda f: sm((f + 1) / 22)) if SHOT == 'S18' else (lambda f: 1.0)
kneel(h, u_, spine=(50, 0, 0)); rb.finalize(h)
for f in (1, 10, 24, 40):
    s.frame_set(f); bpy.context.view_layer.update(); W_ = h.arm.matrix_world; P = h.arm.pose.bones
    print(f, 'root', round(W_.translation.z, 3), {b: tuple(round(v, 2) for v in W_ @ P['Bip01 ' + b].head) for b in ('Pelvis', 'L Thigh', 'L Calf', 'L Foot', 'L Toe0', 'R Calf', 'R Foot', 'R Toe0', 'Head')}, flush=True)
