import sys; sys.path.insert(0, '/home/user/projectpm/scripts')
from pm_base import *
s, car, fogv = base(env=False)
C.color_world((0.5, 0.5, 0.5), 1.0)
s.render.resolution_x, s.render.resolution_y = 1600, 700
for i, (p, t) in enumerate([((0, 9, 0.8), (0, 0, 0.8)), ((7, 4, 2.2), (0, 0, 0.7))]):
    c = C.camera('d%d' % i, lens=50); c.location = p; c.rotation_euler = look_euler(Vector(p), Vector(t))
    if i == 0:
        c.data.type = 'ORTHO'; c.data.ortho_scale = 6.2
    s.camera = c; s.render.resolution_percentage = 50; s.cycles.samples = 12
    s.render.filepath = PM + '/qc/dbg_%d.jpg' % i; bpy.ops.render.render(write_still=True)
