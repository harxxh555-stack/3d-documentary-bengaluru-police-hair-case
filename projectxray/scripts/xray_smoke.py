import sys; sys.path.insert(0, '/home/user/projectxray/scripts')
from xray_lib import *
from atm_lib import look_euler
s = setup_x(res=0.3, spp=8, frame_end=60)
coll = bpy.context.scene.collection
terminal(coll)
lights(coll)
M = xray_machine(coll)
D = desk(coll, 'hook', 60)
lamp_strobe(M['lamp'], 1, 60)
b = suitcase('bag1', coll, loc=(-0.2, 0, BELT_Z))
backpack('bag2', coll, loc=(-2.4, 0, BELT_Z))
tray('tr1', coll, (-3.0, 0, BELT_Z + 0.05))
H = hologram(coll, red_at=(5, 1))
off = officer(coll)
p1 = passenger(coll, 'byst2', 'pass1', (-2.2, -0.9), 0)
p1.face(1, 'shock')
rb.finalize(off); rb.finalize(p1)
cams = {'wide': ((-4.5, -5.5, 2.6), (0, 0, 1.2), 24), 'desk': ((0.9, -3.2, 1.5), (0.2, -1.25, 1.05), 30),
        'holo': ((0.0, -6.5, 2.2), (0, 0, 2.6), 28), 'scr': ((0.2, -1.75, 1.15), (0.2, -1.25, 1.12), 35)}
for nm, (loc, tgt, lens) in cams.items():
    c = C.camera('c_' + nm, lens=lens); c.data.clip_start = 0.02
    c.location = loc; c.rotation_euler = look_euler(Vector(loc), Vector(tgt), c.rotation_euler.copy())
    s.camera = c; s.frame_set(40)
    s.render.filepath = '/home/user/projectxray/qc/smoke/%s.jpg' % nm
    bpy.ops.render.render(write_still=True)
print('SMOKE OK')
