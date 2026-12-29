from atm_lib import *
s = setup(res=0.6, spp=12)
coll = C.collection('SET')
B = booth(coll)
show_screen(B['atm'], [('scr_welcome', 1, 400)])
h = hero(C.collection('CAST')); h.place(1, (0.75, HY), 90); h.play('m_idle_neutral_01', 1, 60)
cam = C.camera('cam', lens=24); s.camera = cam
s.render.resolution_x, s.render.resolution_y = 1080, 1920
for i, (p, t) in enumerate([((BX + 4.5, -3.0, 1.6), (0.5, 0.3, 1.3)), ((1.9, -1.2, 1.6), (0, 0.5, 1.2)), ((BX + 6, 8, 2.0), (BX, -2, 2.0))]):
    cam.location = p; cam.rotation_euler = look_euler(Vector(p), Vector(t))
    s.frame_set(20); s.render.filepath = ATM + '/qc/set%d.jpg' % i; bpy.ops.render.render(write_still=True)
