import sys; sys.path.insert(0, '/home/user/projectpm/scripts')
from pm_base import *
from pm_people import *
s, car, fogv = base()
P_ = C.collection('PEOPLE')
a1 = attacker(P_, 'att1', (6, 8, 0), 0)
print('FWD', tuple(round(v, 2) for v in a1['fwd']))
fire(a1, P_, [10])
s.frame_set(10)
pm = pm_walker(P_)
pm.place((2, 4, 0), 0)
hips = pm.bone_world('Hips'); toe = pm.bone_world('RightToeBase'); print('PMFWD', tuple(round(v, 2) for v in (toe - hips)))
s.render.resolution_x, s.render.resolution_y = 1080, 1080
for i, (p, t) in enumerate([((6 + 3.5, 8 - 2.0, 1.5), (6, 8, 1.2)), ((6 - 3, 8 - 3, 1.5), (6, 8, 1.2)), ((2, 1.0, 1.3), (2, 4, 0.9))]):
    c = C.camera('c%d' % i, lens=40); c.location = p; c.rotation_euler = look_euler(Vector(p), Vector(t))
    s.camera = c; s.render.resolution_percentage = 40; s.cycles.samples = 12
    s.render.filepath = PM + '/qc/ppl_%d.jpg' % i; bpy.ops.render.render(write_still=True)
