import sys; sys.path.insert(0, '/home/user/projectpm/scripts')
from pm_base import *
A = C.args()
s, car, fogv = base()
for i, (p, t) in enumerate([((4.2, 3.6, 0.9), (0.3, 0, 0.75)), ((-0.5, 4.8, 0.9), (-0.3, 0, 0.75)), ((-4.6, 2.6, 1.2), (0, 0, 0.8))]):
    c = C.camera('lk%d' % i, lens=30); c.location = p; c.rotation_euler = look_euler(Vector(p), Vector(t))
    s.camera = c; s.render.resolution_percentage = 30; s.cycles.samples = 12
    s.render.filepath = PM + '/qc/look_%d.jpg' % i; bpy.ops.render.render(write_still=True)
