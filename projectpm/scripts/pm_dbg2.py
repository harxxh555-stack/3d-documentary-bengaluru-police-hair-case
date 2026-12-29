import sys; sys.path.insert(0, '/home/user/projectpm/scripts')
from pm_base import *
s, car, fogv = base()
s.render.resolution_x, s.render.resolution_y = 1080, 1080
for i, (p, t, L) in enumerate([((5.2, 2.6, 1.1), (2.4, 0, 0.7), 40), ((-5.0, 2.2, 1.3), (-2.4, 0, 0.85), 40), ((-1.9, 2.2, 1.25), (-1.85, 0.9, 1.15), 50)]):
    c = C.camera('d%d' % i, lens=L); c.location = p; c.rotation_euler = look_euler(Vector(p), Vector(t))
    s.camera = c; s.render.resolution_percentage = 40; s.cycles.samples = 12
    s.render.filepath = PM + '/qc/dbg2_%d.jpg' % i; bpy.ops.render.render(write_still=True)
