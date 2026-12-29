"""thumbnail still: python3 thumb3d.py -- shot=A1 pct=30 spp=16"""
import sys
a_ = dict(x.split('=', 1) for x in sys.argv if '=' in x); PCT = int(a_.get('pct', 100)); SPP = int(a_.get('spp', 96))
src = open('ice_shots.py').read(); src = src[:src.index("if SHOT in ('A1', 'H4'):")]; exec(compile(src, 'ice_shots_head', 'exec'))
sc = bpy.context.scene; f0 = 24
rd, G, R = two_cars(s0=-40, s1=70, gap=None); GS = lambda f: 1 + .45 * f; Y = math.radians(-27); RS = lambda f: GS(f) - 9.5
slide_car(G, rd, GS, lambda f: .55, lambda f: Y, pitch=lambda f: -2.4, roll=lambda f: 2.0, steer=lambda f: .50)
slide_car(R, rd, RS, lambda f: -1.9, lambda f: math.radians(62), steer=lambda f: -.4); gls_driver(G); cam = cam_new(27)
for x in (-1.65, 1.7):
    for sd in (-1, 1):
        for q in (0, 1): spray(cam, lambda f, x=x, sd=sd: cpt(rd, GS(f), .55, Y, (x, sd * .88, .09)), 5, f0 + 2, per=2.6, vel=lambda f, sd=sd: rd.frame(GS(f)) @ Vector((5.5, 2.6 + 1.6 * q, 1.5 + .9 * q)), seed=int(9 + x * 3 + sd + 20 * q), s1=.85, alpha=.55)
flakes(lambda f: rd.p(GS(f) + 4, .5, 2.0), n=700)
em = emit_mat('crackglow', (.34, .70, 1.0), 1.05); wh = emit_mat('crackcore', (.82, .95, 1.0), 1.9); rg = random.Random(11); c0 = (GS(f0) + 1.70 * math.cos(Y) - .85 * math.sin(Y), .55 + 1.70 * math.sin(Y) + .85 * math.cos(Y))      # road coordinates (along, across) of the front tyre
def crack(x, y, d, L, w, depth=0):
    P = [(x, y)]; n = max(3, int(L / .06))
    for i in range(n):
        dd = d + rg.uniform(-.62, .62); d += rg.uniform(-.10, .10); x += L / n * math.cos(dd); y += L / n * math.sin(dd); P.append((x, y))
        if depth < 2 and rg.random() < .17: crack(x, y, d + rg.choice((-1, 1)) * rg.uniform(.5, 1.0), L * rg.uniform(.25, .5) * (1 - i / n * .5), w * .6, depth + 1)
    for m_, k, h in ((em, 1.0, .004), (wh, .38, .007)):
        bm = bmesh.new(); pr = None
        for i, (a, b) in enumerate(P):
            a1, b1 = P[min(i + 1, len(P) - 1)]; a0, b0 = P[max(i - 1, 0)]; t = math.atan2(b1 - b0, a1 - a0); ww = w * k * (1 - .85 * i / (len(P) - 1)) * rg.uniform(.7, 1.2); q = [bm.verts.new(rd.p(a + sg * ww * math.sin(t), b - sg * ww * math.cos(t), h)) for sg in (-1, 1)]
            if pr: bm.faces.new((pr[0], pr[1], q[1], q[0]))
            pr = q
        me = bpy.data.meshes.new('ck'); bm.to_mesh(me); bm.free(); me.materials.append(m_); coll.objects.link(bpy.data.objects.new('ck', me))
for k in range(13): crack(c0[0], c0[1], 2 * math.pi * k / 13 + rg.uniform(-.2, .2), rg.uniform(1.6, 2.4) * (1.0 + .75 * max(0, math.cos(2 * math.pi * k / 13))), .0135)
cam.location = rd.p(GS(f0) + 4.9, .66, .62); d = Vector(rd.p(GS(f0) + .6, .36, .66)) - cam.location; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(7)); cam.data.dof.use_dof = False
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = PCT; sc.cycles.samples = SPP; sc.render.use_motion_blur = False; sc.camera = cam
[h_() for h_ in globals().get('POST', []) if callable(h_)]
sc.frame_set(f0); im = sc.render.image_settings; im.file_format = 'JPEG'; im.quality = 96; sc.render.filepath = '/home/user/projectice/thumb/bg_%d.jpg' % PCT; bpy.ops.render.render(write_still=True); print('THUMB-OK')
