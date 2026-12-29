"""thumbnail still: the geyser swells and splits with orange light, tiles fly.  python3 thumb3d.py -- shot=TH pct=30 spp=16"""
import sys
a_ = dict(x.split('=', 1) for x in sys.argv if '=' in x); PCT = int(a_.get('pct', 100)); SPP = int(a_.get('spp', 96))
src = open('gey_shots.py').read(); src = src[:src.index("if SHOT in ('A1', 'J1', 'B1', 'TH'):")].replace("F = ", "F = "); exec(compile(src, 'gey_shots_head', 'exec'))
sc = bpy.context.scene; bathroom(light=.24); M = mats_(); r = geyser(shake=None, crust=True, temp=lambda f: 141.0); rr = random.Random(21); cam = cam_new(24); f0 = 12
for o in list(r.children):
    if o.name.startswith(('gb', 'gbd')) and o.type == 'MESH' and not o.name.startswith('gbr'): bpy.data.objects.remove(o, do_unlink=True)
for o in list(r.children):
    if o.name.startswith(('gpn', 'gkn', 'gkl', 'gld')): bpy.data.objects.remove(o, do_unlink=True)
# the case, torn along a crooked line at the front; glowing water behind it
def shell(m0, m1, zlo, zhi, tilt, off):
    n, k = 160, 46; G = []
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2; w = .5 + .5 * math.cos(a + math.pi / 2); jag = .030 * mnoise.noise(Vector((i * .33, 2, 0))) + .020 * mnoise.noise(Vector((i * .9, 7, 0))); q = -.085 + .05 * math.sin(a + .6) + jag * 1.3; lo = zlo if zlo is not None else q + .030 * w + .008; hi = zhi if zhi is not None else q - .026 * w - .008; row = []
        for j in range(k):
            z = lo + (hi - lo) * j / (k - 1); c = .055; h = HT - .012; e = max(0, abs(z) - (h - c)); R0 = RT - c + math.sqrt(max(0, c * c - e * e)); d = abs(z - q); R0 += .040 * w * math.exp(-(d / .05) ** 2) + .012 * math.exp(-(d / .10) ** 2); row.append((R0 * math.cos(a), R0 * math.sin(a), z))
        G.append(row)
    o = grid_mesh('gsh', G, [m0], coll, closed_u=False, sub=0) if False else None
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in row] for row in G]
    for i in range(n):
        for j in range(k - 1): f = bm.faces.new((V[i][j], V[(i + 1) % n][j], V[(i + 1) % n][j + 1], V[i][j + 1])); f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('gsh'); bm.to_mesh(me); bm.free(); me.materials.append(m0); o = bpy.data.objects.new('gsh', me); coll.objects.link(o); o.parent = r; o.modifiers.new('so', 'SOLIDIFY').thickness = -.006; return o
shell(M['white'], None, None, HT - .013, 0, 0); shell(M['white'], None, -HT + .013, None, 0, 0)
lq = liquid('th_w', lambda f: .80, scale=9, e=2.0); w_ = lz('thw', rnd_prof(.176, .27, .05, 10), lq); w_.parent = r
for a in np.linspace(-1.2, 1.2, 5): C.area('tg%d' % int(a * 10), gp(.36 * math.sin(a), -.36 * math.cos(a), -.06), .10, 13, color=(1, .20, .02), target=gp(math.sin(a) * 2, -math.cos(a) * 2, -.2))
wt = C.mat('g_wtile', (.30, .58, .66), rough=.10, coat=.7)
for i in range(46):
    a = rr.uniform(0, 2 * math.pi); d = rr.uniform(.36, .85); k = rr.choice((1, .7, .5, .35)); o = C.box('tl%d' % i, (.20 * k, .010, .26 * k * rr.uniform(.5, 1)), (GX + d * math.cos(a), rr.uniform(-.62, -.06), GZ - .05 + d * math.sin(a) * .95), wt, coll, bevel=.0015, rot=[rr.uniform(-1.4, 1.4) for _ in range(3)])
drops(gp(0, -.20, -.08), (0, -.55, -.05), 2, 11, 330, v=1.9, spread=.62, size=(.0012, .0042), life=26, seed=4, grav=1.2, m=em_mat('g_hd', (1, .36, .01), 1.6, base=(1, .45, .02), rough=.05, coat=1))
for q in range(13):
    a = (-1 if q % 2 else 1) * (1.25 + .5 * q / 12); smoke(cam, lambda f, a=a: gp(.22 * math.sin(a), -.22 * math.cos(a), -.07), -4, f0 + 1, per=1.7, vel=lambda f, a=a: Vector((math.sin(a) * 2.6, -math.cos(a) * .7, .25 * math.sin(f * 3 + q))), s0=.03, s1=.40, life=16, alpha=.40, up=.15, spread=.18, mat=STM() if q % 2 else HOT(), seed=40 + q)
C.area('rim', gp(-.9, -.5, .5), .5, 13, color=(.55, .80, 1), target=G0); C.area('kk', gp(.5, -1.0, .7), .3, 8, color=(1, .97, .93), target=gp(0, 0, .1))
cam.location = gp(-.17, -.80, -.36); d = gp(.02, 0, -.10) - cam.location; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(-7)); cam.data.dof.use_dof = False
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = PCT; sc.cycles.samples = SPP; sc.render.use_motion_blur = False; sc.camera = cam; sc.cycles.transparent_max_bounces = 80
[h_() for h_ in globals().get('POST', []) if callable(h_)]
sc.frame_set(f0); im = sc.render.image_settings; im.file_format = 'JPEG'; im.quality = 96; sc.render.filepath = '/home/user/projectgeyser/thumb/bg_%d.jpg' % PCT; bpy.ops.render.render(write_still=True); print('THUMB-OK')
