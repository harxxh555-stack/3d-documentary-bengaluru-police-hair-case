"""GEYSER BLAST.  usage: PYTHONHASHSEED=0 python3 gey_shots.py -- shot=A1 [res=..] [spp=..] [probe] [pq=..] [out=..]"""
import sys
sys.path.insert(0, '/home/user/projectgeyser/scripts')
from gey_base import *
G0 = Vector((GX, GY, GZ)); YK = float(A.get('yk', 1)); s.cycles.transparent_max_bounces = {'G2': 80, 'G3': 80, 'A2': 64, 'A3': 80, 'G1': 60, 'H2': 60, 'F1': 48}.get(SHOT, 32)
gp = lambda x, y, z: G0 + Vector((x, y, z))


def hiss(cam, k=1.0, f0=-14, seed=3, per=1.0, a=.38):
    """steam pushing out under the case and at the jammed valve"""
    smoke(cam, lambda f: gp(VPX, -.03, VPZ - .02), f0, F, per=per, vel=lambda f: Vector((.10, -.9 * k, -.25)), s0=.03, s1=.34, life=18, alpha=a, up=.35, spread=.14, mat=STM(), seed=seed)
    smoke(cam, lambda f: gp(.12, -.10, -HT), f0, F, per=per * .8, vel=lambda f: Vector((.7 * k, -.6 * k, .05)), s0=.03, s1=.36, life=18, alpha=a * .9, up=.4, spread=.16, mat=STM(), seed=seed + 1)


def blast_steam(cam, c, f0, n=60, v=7.0, seed=9, s1=1.6, mat=None, life=22, a=.80, up=.4, aim=(0, -.6, .1), per=14, dur=None):
    rr = random.Random(seed); D = {}
    def vel(f):
        k = round(f, 3); D.setdefault(k, Vector(aim) + Vector((rr.gauss(0, .8), rr.gauss(0, .45), rr.gauss(0, .55)))); return D[k].normalized() * v * rr.uniform(.45, 1.15)
    smoke(cam, lambda f: c, f0, f0 + (dur or n / per), per=per, vel=vel, s0=.22, s1=s1, life=life, alpha=a, up=up, spread=.5, mat=mat or STM(), seed=seed, drag=2.6)


def face_l(h, k=1.0):
    """soft key and cool rim for a standing face at h (looking -y)"""
    h = Vector(h); C.area('fk', h + Vector((.7, -.8, .35)), .55, 13 * k, color=(1, .95, .88), target=h); C.area('ff', h + Vector((-.8, -.6, -.1)), .7, 4 * k, color=(.80, .90, 1.0), target=h); q = C.area('fr', h + Vector((-.45, .55, .30)), .25, 8 * k, color=(.6, .82, 1), target=h); q.visible_camera = False


CY = WY - .10                                              # face of the corridor wall
MAN = (.05, CY - .75)                                      # where the man stands in the corridor

if SHOT in ('A1', 'J1', 'B1', 'TH'):      # the geyser on the wall: shaking and hissing / quiet with its red eye / like new
    bathroom(light=.62 if SHOT == 'A1' else 1.0); cam = cam_new(24)
    if SHOT == 'A1':
        geyser(shake=lambda f: .0035 + .010 * sm(f / F), temp=lambda f: 118 + 14 * sm(f / F) + 2.5 * math.sin(f * 2.1)); hiss(cam, per=1.3)
        cam_on(cam, lambda u: (GX - .30 + .22 * sm(u), -1.36 + .58 * sm(u), 1.42 + .14 * u), lambda u: gp(0, -.05, -.20 + .10 * u), shake=.007, hits=[(14, .016), (24, .024), (31, .03)], roll=lambda u: -9 + 11 * sm(u)); C.area('rd', gp(0, -.75, -.30), .25, 13, color=(1, .07, .02), target=gp(0, 0, -.1))
    elif SHOT == 'J1':
        geyser(crust=False, temp=lambda f: 62 + .5 * math.sin(f * .3), on=lambda f: .75 + .5 * (.5 + .5 * math.sin(f * .42))); smoke(cam, lambda f: Vector((GX + .02, -.36, .25)), -20, F, per=.5, vel=lambda f: Vector((0, 0, .3)), s0=.06, s1=.42, life=30, alpha=.16, up=.6, spread=.10, mat=STM(), seed=5)
        k = track_keys({0.0: (GX + .75, -1.75, .95), .55: (GX + .36, -1.02, 1.62), 1.0: (GX + .16, -.70, 1.80)}); t = track_keys({0.0: tuple(gp(-.05, 0, -.28)), .55: tuple(gp(.0, -.1, -.10)), 1.0: tuple(gp(.045, -.18, -.185))}); cam_on(cam, k, t, shake=.005, roll=lambda u: 8 - 9 * sm(u))
    else:
        geyser(crust=False, temp=lambda f: 48.0, on=lambda f: 1.0); C.area('spec', gp(.75, -.65, .35), .20, 7, color=(1, 1, 1), target=G0)
        a = lambda u: math.radians(-52 + 74 * (u * .45 + sm(u) * .55)); cam_on(cam, lambda u: gp(.80 * math.sin(a(u)), -.80 * math.cos(a(u)), -.05 - .16 * u), lambda u: gp(0, 0, -.13), shake=.004, roll=lambda u: 6 - 8 * u)
    go(cam)

elif SHOT == 'A2':     # it goes off: tiles, shell, water and steam straight at the lens
    bathroom(light=.75); cam = cam_new(20); f0 = 2; M = mats_(); r = geyser(shake=lambda f: .016, temp=lambda f: 140.0)
    for o in [r] + list(r.children_recursive):
        if o.name.startswith(('ph', 'pc', 'pw', 'gsock', 'gwire')): continue
        o.hide_render = False; o.keyframe_insert('hide_render', frame=f0 - 1); o.hide_render = True; o.keyframe_insert('hide_render', frame=f0)
    rr = random.Random(12); wt = C.mat('g_wtile', WHT, rough=.12, coat=.6); bk = coal_lib.pbr('g_brick', 'brick_wall_001', scale=.9, dark=.75)
    P_ = [(GX + (.58 + .20 * mnoise.noise(Vector((i * .9, 0, 0)))) * math.cos(i / 40 * 2 * math.pi), -.003, GZ + (.62 + .20 * mnoise.noise(Vector((i * .9, 5, 0)))) * math.sin(i / 40 * 2 * math.pi)) for i in range(40)]; bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in P_]); me = bpy.data.meshes.new('hole'); bm.to_mesh(me); bm.free(); me.materials.append(bk); h = bpy.data.objects.new('hole', me); coll.objects.link(h); show(h, f0)
    for i in range(70):
        k = rr.choice((1.0, 1.0, .6, .45)); o = C.box('tl%d' % i, (.20 * k, .009, .30 * k * rr.uniform(.5, 1)), (GX + rr.uniform(-.62, .62), -.02, GZ + rr.uniform(-.62, .55)), wt, coll, bevel=.0015); d = (o.location - Vector((GX, .35, GZ - .05))).normalized(); fling(o, f0, d * rr.uniform(3.0, 8.5) + Vector((0, -rr.uniform(1.5, 5.5), rr.uniform(-.6, 1.4))), [rr.uniform(-22, 22) for _ in range(3)], ts=.62)
    for i in range(26):
        a = rr.uniform(0, 2 * math.pi); da = rr.uniform(.30, 1.0); z0 = rr.uniform(-.26, .14); dz = rr.uniform(.08, .22); o = grid_mesh('sh%d' % i, [[(RT * math.cos(a + da * (q / 9 - .5)) - RT * math.cos(a), RT * math.sin(a + da * (q / 9 - .5)) - RT * math.sin(a) + .02 * mnoise.noise(Vector((q, w, i))), dz * (w / 5 - .5) + .015 * mnoise.noise(Vector((q * .9, i, 2)))) for w in range(6)] for q in range(10)], [M['white'] if i % 3 else M['steel']], coll, sub=0); o.modifiers.new('so', 'SOLIDIFY').thickness = .003; o.location = gp(RT * math.cos(a), RT * math.sin(a), z0 + dz / 2); fling(o, f0, Vector((math.cos(a) * 1.2, -abs(math.sin(a)) * 1.1 - .55, rr.uniform(-.4, .7))) * rr.uniform(3.0, 7.5), [rr.uniform(-18, 18) for _ in range(3)], ts=.62)
    blast_steam(cam, gp(0, -.05, -.05), f0, n=90, v=8.0, s1=2.1, per=14, dur=8); blast_steam(cam, gp(0, -.05, -.05), f0, n=20, v=5.0, s1=1.1, per=9, dur=2, mat=HOT(), seed=21, a=.9); drops(gp(0, -.1, -.1), (0, -1, -.05), f0, f0 + 4, 130, v=7.5, spread=.42, size=(.004, .013), life=16, seed=4)
    lt = C.area('fl', gp(0, -.45, 0), .4, 0, color=(1, .80, .55), target=(GX, -2.0, 1.2)); ep = lambda f: 0 if f < f0 else 260 * math.exp(-(f - f0) / 2.2)
    for f in range(0, F + 2): lt.data.energy = ep(f); lt.data.keyframe_insert('energy', frame=f)
    lin(lt.data); cam_on(cam, lambda u: (GX - .08 - .25 * sm(u * 1.4), -.92 - 1.05 * sm(max(0, u - .06) * 1.5), 1.38 - .28 * sm(u)), lambda u: gp(0, 0, -.06 - .10 * u), shake=.02, hits=[(f0, .11), (f0 + 5, .06)], roll=lambda u: 2 - 16 * sm(u * 1.3)); go(cam)

elif SHOT == 'A3':     # from the corridor: the door is blown out
    corridor(); wall_door(); d = door_leaf(); cam = cam_new(22); f0 = 1; switchboard(); C.box('bkd', (1.2, .02, 2.4), (0, WY + .35, 1.2), emit_mat('g_fogw', (.80, .88, .95), .85), coll); rr = random.Random(5)
    d.rotation_mode = 'XYZ'; fling(d, f0, (.55, -5.6, 1.9), (-1.5, .5, 1.0), ts=.60, hide=False, drag=.35); blast_steam(cam, Vector((0, WY + .05, 1.0)), f0 - 1, n=110, v=8.5, s1=2.3, per=14, dur=10, aim=(0, -1.4, .15), seed=14, life=20); wt = C.mat('g_wtile', WHT, rough=.12, coat=.6)
    for i in range(46): o = C.box('ck%d' % i, [rr.uniform(.02, .12) for _ in range(3)], (rr.uniform(-.34, .34), WY + .02, rr.uniform(.2, 1.95)), rr.choice((wt, mats_()['wood'], mats_()['wood'], mats_()['paint'])), coll, bevel=.002); fling(o, f0, (rr.gauss(0, 1.3), -rr.uniform(3, 9), rr.uniform(-.2, 2.4)), [rr.uniform(-16, 16) for _ in range(3)], ts=.60, floor=.02)
    lt = C.area('fl', (0, WY - .05, 1.3), .7, 0, color=(1, .86, .66), target=(0, WY - 3, 1.0))
    for f in range(0, F + 2): lt.data.energy = 170 * math.exp(-max(0, f - f0) / 3.0); lt.data.keyframe_insert('energy', frame=f)
    lin(lt.data); cam_on(cam, lambda u: (.42 + .22 * sm(u), CY - 2.05 - .30 * sm(u), 1.05 - .20 * u), lambda u: (.02, CY, 1.12 + .10 * u), shake=.02, hits=[(f0, .10), (f0 + 6, .05)], roll=lambda u: 8 - 14 * sm(u)); go(cam)

elif SHOT in ('B2', 'I1', 'J2', 'K1', 'I5'):      # the man: "no!" / "remember" / YES or NO / looks at the door / calls the mechanic
    corridor(); wall_door(); d = door_leaf(); d.rotation_euler.z = math.radians(14 if SHOT == 'K1' else 0); switchboard(); hz = 1.62; cam = cam_new(36)
    if SHOT == 'I5':
        h = man(MAN, 14, clip='m_cell_phone_talk_01', offset=85); face_l((MAN[0], MAN[1], hz)); act(h, 1, ramp=1, BrowInnerUp=.5, BrowOuterUp=.3, JawOpen=.12)
        for q in range(4, F, 7): act(h, q, ramp=3, JawOpen=.30 if (q // 7) % 2 else .08, BrowInnerUp=.6, BrowOuterUp=.35)
        ph = C.box('phone', (.072, .15, .009), (0, 0, 0), C.mat('g_phone', (.008, .008, .010), rough=.18, coat=.8), coll, bevel=.004); PH_ = ph
        def fix():
            b = h.arm.pose.bones
            for f in range(0, F + 2):
                s.frame_set(f); W_ = h.arm.matrix_world; hd = W_ @ b['Bip01 R Hand'].matrix; f1 = W_ @ b['Bip01 R Finger2'].head; f4 = W_ @ b['Bip01 R Finger1'].head; th = W_ @ b['Bip01 R Finger02'].head; c = (f1 + th) / 2; ax = (W_ @ b['Bip01 Head'].tail - W_ @ b['Bip01 Head'].head).normalized(); fw = (h.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); y = (ax * .80 - fw * .45).normalized(); hc = W_ @ b['Bip01 Head'].head + ax * .08; z = (c - hc); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = c; ph.matrix_world = m; ph.keyframe_insert('location', frame=f); ph.rotation_mode = 'XYZ'; ph.keyframe_insert('rotation_euler', frame=f)
            lin(ph)
        POST2.append(fix); cam_on(cam, lambda u: (MAN[0] - .62 + .30 * sm(u), MAN[1] - 1.05 + .10 * u, 1.60 - .04 * u), lambda u: (MAN[0], MAN[1], 1.52), shake=.004, roll=lambda u: -5 + 7 * u)
    else:
        h = man(MAN, 0); face_l((MAN[0], MAN[1], hz)); hu.look(h, 1, 0, 0, 1)
        if SHOT == 'B2':       # shakes his head
            act(h, 1, ramp=1, BrowDown=.35, BrowOuterUp=.3, JawOpen=.10); act(h, 4, ramp=3, BrowOuterUp=.8, EyeWide=.3, JawOpen=.30, MouthSmile=.3); [rb.pose_add(h, q, {'Head': (0, 0, y)}, ramp=3) for q, y in ((1, 0), (4, 13), (8, -13), (12, 9), (16, 0))]
            cam_on(cam, lambda u: (MAN[0] + .20 - .14 * sm(u), MAN[1] - .78 + .20 * sm(u * 1.8), 1.60), lambda u: (MAN[0], MAN[1], 1.60), shake=.003, hits=[(4, .010)], roll=lambda u: 7 - 9 * sm(u))
        elif SHOT == 'I1':
            act(h, 1, ramp=1, BrowDown=.45, JawOpen=.06); act(h, 7, ramp=4, BrowDown=.3, BrowInnerUp=.5, EyeWide=.35, JawOpen=.22); rb.pose_add(h, 1, {'Head': (0, 0, 0)}, ramp=1); rb.pose_add(h, 9, {'Head': (-7, 0, 5), 'Spine2': (4, 0, 0)}, ramp=8); cam_on(cam, lambda u: (MAN[0] - .30 + .16 * u, MAN[1] - .92 + .30 * sm(u), 1.55 + .04 * u), lambda u: (MAN[0], MAN[1], 1.60), shake=.003, roll=lambda u: -7 + 7 * u)
        elif SHOT == 'J2':
            fy, fn_ = round(at(WT['yes'])), round(at(WT['no'])); act(h, 1, ramp=1, BrowOuterUp=.7, BrowInnerUp=.7, EyeWide=.4, MouthSmile=.25, JawOpen=.10); act(h, fy + 3, ramp=3, BrowOuterUpLeft=1.0, BrowInnerUp=.5, EyeWide=.5, MouthSmile=.45, JawOpen=.14); act(h, fn_ + 2, ramp=3, BrowOuterUp=1.0, BrowInnerUp=1.0, EyeWide=.8, MouthSmile=.10, JawOpen=.30)
            rb.pose_add(h, 1, {'Head': (0, 0, 0)}, ramp=1); rb.pose_add(h, fy + 4, {'Head': (0, 10, -5), 'Spine2': (4, 0, 0)}, ramp=5); rb.pose_add(h, fn_ + 3, {'Head': (0, -10, 5), 'Spine2': (6, 0, 0)}, ramp=6); cam_on(cam, lambda u: (MAN[0] + .16 - .20 * u, MAN[1] - .74 + .12 * sm(u), 1.62), lambda u: (MAN[0], MAN[1], 1.61), shake=.003, hits=[(fy + 1, .007), (fn_ + 1, .009)], roll=lambda u: 6 - 9 * sm(u))
        else:                  # K1: turns to the bathroom door behind him
            act(h, 1, ramp=1, BrowInnerUp=.6, JawOpen=.10); act(h, 8, ramp=5, BrowInnerUp=1.0, BrowOuterUp=.7, EyeWide=.8, JawOpen=.24); hu.look(h, 5, 24, 4, 4); rb.pose_add(h, 1, {'Head': (0, 0, 0)}, ramp=1); rb.pose_add(h, 13, {'Head': (0, 0, YK * 42), 'Spine2': (0, 0, YK * 14), 'Spine1': (0, 0, YK * 8)}, ramp=11)
            smoke(cam, lambda f: Vector((.36, CY - .02, 1.0 + .5 * math.sin(f * 1.7))), -16, F, per=.9, vel=lambda f: Vector((.05, -.6, .1)), s0=.06, s1=.45, life=26, alpha=.30, up=.4, spread=.10, mat=STM(), seed=6); C.area('gap', (.30, WY + .10, 1.3), .30, 10, color=(1, .16, .05), target=(.40, CY - .9, 1.3)); cam_on(cam, lambda u: (MAN[0] - .46 - .10 * u, MAN[1] - .98 + .16 * sm(u), 1.60 + .02 * u), lambda u: (MAN[0] + .06 + .10 * sm(u), MAN[1] + .10, 1.58), shake=.004, roll=lambda u: -6 + 5 * u)
    go(cam)

elif SHOT in ('B3', 'B4', 'I2', 'I3'):      # under the geyser: the small safety valve
    bathroom(props=SHOT != 'B4'); cam = cam_new(26); v0 = gp(VPX, 0, VPZ); nz = v0 + Vector((0, -.027, -.034)); C.area('vk', v0 + Vector((-.35, -.40, .10)), .16, 1.6, color=(1, .97, .92), target=v0); C.area('vr', v0 + Vector((.30, -.10, .12)), .10, .8, color=(.6, .8, 1), target=v0)
    if SHOT == 'B3':
        geyser(crust=True, temp=lambda f: 96.0); k = track_keys({0.0: tuple(gp(.10, -.95, -.10)), .45: tuple(gp(-.02, -.50, -.40)), 1.0: tuple(v0 + Vector((-.075, -.175, -.030)))}); t = track_keys({0.0: tuple(gp(0, 0, -.05)), .45: tuple(gp(VPX * .8, 0, -.36)), 1.0: tuple(v0)}); cam_on(cam, k, t, shake=.002, roll=lambda u: 9 - 11 * sm(u)); cam.data.clip_start = .004
    elif SHOT == 'B4':
        geyser(crust=True, shake=lambda f: .0010 + .0007 * math.sin(f * .7), temp=lambda f: 100.0, vglow=((1.0, .06, .01), lambda f: .10 + .55 * (.5 + .5 * math.sin(f * .50 - 1.2)))); hiss_ = smoke(cam, lambda f: nz + Vector((0, 0, .01)), -6, F, per=.8, vel=lambda f: Vector((-.02, -.10, -.10)), s0=.004, s1=.05, life=14, alpha=.30, up=.05, spread=.03, mat=STM(), seed=2); fj = round(at(WT['jaam'])); cam_on(cam, lambda u: v0 + Vector((-.095 + .18 * (u * .5 + sm(u) * .5), -.150 + .020 * sm(u), -.045 + .055 * u)), lambda u: v0 + Vector((.004, -.010, -.004)), shake=.0008, hits=[(fj, .006)], roll=lambda u: -10 + 14 * u); cam.data.clip_start = .004
    else:
        q = lambda f: 1.0 if SHOT == 'I2' else 1.0; geyser(crust=False, temp=lambda f: 74.0); dm = C.mat('g_drop', (.45, .75, .95), rough=.02, coat=1)      # a bead grows at the nozzle, lets go, falls
        per_ = 11 if SHOT == 'I2' else 13; bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1, location=(0, 0, -50)); b0 = bpy.context.object; b0.data.materials.append(dm); [setattr(p, 'use_smooth', True) for p in b0.data.polygons]
        for j in range(-1, F // per_ + 2):
            o = b0.copy(); coll.objects.link(o); f_ = 1 + j * per_
            for f in range(-1, F + 3):
                a = f - f_
                if a < 0: z, k, st = 0, .0002, 1
                elif a < per_ - 2: g = sm(a / (per_ - 2)); k = .0016 + .0040 * g; z = -k * .9 - .001 * g; st = 1 + .35 * g
                else: g = a - (per_ - 2); k = .0052; z = -.0070 - .0016 * g - .0052 * g * g; st = 1.35 - .3 * min(1, g / 3)
                o.location = nz + Vector((0, 0, z)); o.scale = (k / math.sqrt(st), k / math.sqrt(st), k * st); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
            lin(o)
        b0.hide_render = True
        if SHOT == 'I2':
            k = track_keys({0.0: tuple(v0 + Vector((-.13, -.27, -.02))), .5: tuple(nz + Vector((-.055, -.105, .002))), 1.0: tuple(nz + Vector((.030, -.095, -.020)))}); t = track_keys({0.0: tuple(v0), .5: tuple(nz + Vector((0, 0, .004))), 1.0: tuple(nz + Vector((0, 0, -.008)))}); cam_on(cam, k, t, shake=.0008, roll=lambda u: 8 - 10 * u); cam.data.clip_start = .003
        else:                  # a hand wants to push a cork into the nozzle... no!
            fm = round(at(WT['mat'])); red = em_mat('g_no', (1.0, .04, .01), 0, base=(.55, .34, .18), rough=.8); keyed(bs(red), 'Emission Strength', lambda f: .9 * sm((f - fm + 3) / 4) * (.7 + .3 * math.sin(f * .8)))
            gap = lambda f: .075 * (1 - sm(f / max(2, fm - 5))) + .012 + .14 * sm((f - fm) / 8) + .0012 * math.sin(f * 1.7); ct = lambda f: nz + Vector((0, -.004 * 0, -gap(f))); ck = lz('cork', [(.0005, .012), (.0060, .012), (.0085, -.012), (.0005, -.012)], red); ani(ck, lambda f: ct(f) + Vector((0, 0, -.012)))
            h = man((v0.x + .10, v0.y - .50), 0 + 180, role='pedhero', hair=False); fd = Vector((.10, .62, .78)).normalized(); pn = Vector((-.98, .15, .05)); pn = (pn - fd * pn.dot(fd)).normalized(); tp = lambda f: ct(f) + Vector((0, -.008, -.014)); fingers(h, 'R', {1: (.62, .62)}, {1: .50}); OFF = Vector((0, 0, 0)); arm_solve(coll, h, 'R', lambda f: tp(f) - fd * .150 - pn * .022 + OFF, fd, pn, F, POST, elbow=(.5, -.7, -1.0)); RUN[h.name, 'R'] = POST[-1]; touch(h, 'R', tp, fm - 4, OFF)
            cam_on(cam, lambda u: nz + Vector((-.30 + .05 * u, -.10 - .02 * u, .015 - .02 * u)), lambda u: nz + Vector((0, 0, -.028 - .012 * u)), shake=.0012, hits=[(fm, .008)], roll=lambda u: -6 + 9 * u); cam.data.clip_start = .004
    go(cam)

elif SHOT in ('C1', 'C2', 'C3', 'E1', 'E2', 'D2'):      # see-through: thermostat, element, water that gets hotter and hotter, pressure that keeps it from boiling
    if SHOT != 'D2': xwall()
    cam = cam_new(28)
    if SHOT == 'C1':
        fk = round(at(WT['kharab'])); xray(heat=lambda f: .18 + .10 * f / F, coil=lambda f: .55 + .25 * f / F, thermo=lambda f: 7.0 * sm((f - fk + 6) / 6) * (.6 + .4 * math.sin(f * 1.1))); th = Vector((.030, -.030, -.312))
        spark_stream(coll, lambda f: tuple(th + Vector((0, -.024, 0))), lambda f: (.3 * math.sin(f), -1, .15), fk - 2, F, F, per=3, speed=.9, life=9, size=.0011, length=.016, floor=-9, spread=.7, seed=4); C.area('tl', th + Vector((-.10, -.30, -.02)), .10, 1.0, target=th)
        k = track_keys({0.0: (.40, -1.05, .10), .50: (.18, -.44, -.30), 1.0: (.10, -.245, -.335)}); t = track_keys({0.0: (0, 0, -.06), .50: tuple(th * .9), 1.0: tuple(th)}); cam_on(cam, k, t, shake=.0018, hits=[(fk, .012)], roll=lambda u: -8 + 10 * sm(u)); cam.data.clip_start = .004
    elif SHOT == 'C2':
        xray(heat=lambda f: .22 + .50 * sm(f / F * .95), coil=lambda f: .75 + .35 * sm(f / F), thermo=lambda f: 4 + 2 * math.sin(f * .9))
        a = lambda u: math.radians(-34 + 58 * u); cam_on(cam, lambda u: (.74 * math.sin(a(u)) * (1 - .14 * u), -.74 * math.cos(a(u)) * (1 - .14 * u), -.08 + .16 * u), lambda u: (0, 0, -.09 + .02 * u), shake=.003, roll=lambda u: 7 - 11 * u)
    elif SHOT == 'C3':
        xray(heat=lambda f: .72 + .20 * f / F, coil=lambda f: 1.1 + .25 * math.sin(f * .8), thermo=lambda f: 5.0, shell=False); cam_on(cam, lambda u: (-.26 + .20 * sm(u), -.46 + .13 * sm(u), -.24 + .16 * sm(u)), lambda u: (0, 0, -.15 + .04 * u), shake=.002, roll=lambda u: -9 + 10 * u); cam.data.clip_start = .006
    elif SHOT == 'E1':         # the closed tank squeezes the water from every side
        xray(heat=lambda f: .92, coil=lambda f: 1.1, thermo=lambda f: 4.0, tank_glow=lambda f: .25 + .35 * (.5 + .5 * math.sin(f * .55))); arrows()
        cam_on(cam, lambda u: (.34 - .48 * u, -.76 + .07 * sm(u), .14 - .12 * u), lambda u: (0, 0, -.07), shake=.003, roll=lambda u: 6 - 9 * u)
    elif SHOT == 'E2':         # bubbles try to form on the element and are pressed flat again
        xray(heat=lambda f: .90, coil=lambda f: 1.15 + .2 * math.sin(f * .7), thermo=lambda f: 4.0, shell=False, valve_on=False); bub = ghost('x_bub', (1.0, .90, .70), 1.5, a0=.10, a1=.95, blend=.45); rr = random.Random(3); cp = coil_pts()[2:-4]; bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=(0, 0, -50)); b0 = bpy.context.object; b0.data.materials.append(bub); [setattr(p, 'use_smooth', True) for p in b0.data.polygons]
        for i in range(34):
            o = b0.copy(); coll.objects.link(o); p = Vector(rr.choice([c for c in cp if c[1] < .015])); f_ = rr.uniform(-6, F - 6); R1 = rr.uniform(.006, .013); d = Vector((p.x, p.y, 0)).normalized(); p = p + d * .006
            def S_(f, f_=f_, R1=R1):
                a = f - f_; g = 0 if a < 0 or a > 13 else sm(a / 6) if a < 6 else 1 - sm((a - 6) / 3.2); w = 1 + .22 * math.sin(a * 2.4); return (max(.0001, R1 * g * w), max(.0001, R1 * g * w), max(.0001, R1 * g / w))
            ani(o, lambda f, f_=f_, p=p, d=d: p + d * .004 * sm((f - f_) / 6) + Vector((0, 0, .010 * sm((f - f_) / 6))), sc=S_)
        b0.hide_render = True; cam_on(cam, lambda u: (.20 - .28 * u, -.27 + .035 * sm(u), -.10 - .05 * u), lambda u: (0, 0, -.150 + .02 * u), shake=.0015, hits=[(round(at(WT['rok'])), .008)], roll=lambda u: -7 + 10 * u); cam.data.clip_start = .004
    else:                      # D2: inside the tank, just above the water: over 100 degrees, and dead still
        tm = C.mat('d_tank', (.36, .30, .27), rough=.34, metal=.75); lz('dt', rnd_prof(.158, .272, .065, 12), tm, n=128); w = grid_mesh('dw', [[(x, y, .10) for y in np.linspace(-.17, .17, 60)] for x in np.linspace(-.17, .17, 60)], [C.mat('d_wat', (.55, .13, .02), rough=.03, coat=1)], coll, sub=0); p = bs(bpy.data.materials['d_wat']); p.inputs['Emission Color'].default_value = (1, .22, .03, 1); keyed(p, 'Emission Strength', lambda f: .75 + .12 * math.sin(f * .3))
        nd, ln = bpy.data.materials['d_wat'].node_tree.nodes, bpy.data.materials['d_wat'].node_tree.links; ns = nd.new('ShaderNodeTexNoise'); ns.noise_dimensions = '4D'; ns.inputs['Scale'].default_value = 11; ns.inputs['Detail'].default_value = 1; bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .01; ln.new(ns.outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal'])
        # light patterns in the water + the glow of the element from below, deep orange towards the wall
        def N_(k, **kw):
            q = nd.new(k); [setattr(q, a_, b_) for a_, b_ in kw.items()]; return q
        tc = N_('ShaderNodeTexCoord'); wn = N_('ShaderNodeTexNoise', noise_dimensions='4D'); wn.inputs['Scale'].default_value = 9; wn.inputs['Detail'].default_value = 2; ln.new(tc.outputs['Object'], wn.inputs['Vector'])
        mx = N_('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); mx.inputs[1].default_value = (.035, .035, 0); ln.new(wn.outputs['Color'], mx.inputs[0]); ln.new(tc.outputs['Object'], mx.inputs[2])
        vo = N_('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); vo.inputs['Scale'].default_value = 40; vo.inputs['Smoothness'].default_value = .35; av = N_('ShaderNodeVectorMath', operation='ADD'); ln.new(mx.outputs[0], av.inputs[0]); ln.new(av.outputs[0], vo.inputs['Vector'])
        pw = N_('ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = 2.6; ln.new(vo.outputs['Distance'], pw.inputs[0])
        ds = N_('ShaderNodeVectorMath', operation='DISTANCE'); ds.inputs[1].default_value = (.0, .02, .10); ln.new(tc.outputs['Object'], ds.inputs[0])
        gl = N_('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [gl.inputs[i].__setattr__('default_value', v_) for i, v_ in ((1, .0), (2, .15), (3, .62), (4, .06))]; ln.new(ds.outputs['Value'], gl.inputs[0])
        ad = N_('ShaderNodeMath', operation='MULTIPLY_ADD'); ad.inputs[1].default_value = .80; ln.new(pw.outputs[0], ad.inputs[0]); ln.new(gl.outputs[0], ad.inputs[2])
        cr = N_('ShaderNodeValToRGB'); e_ = cr.color_ramp.elements; e_[0].position = .05; e_[0].color = (.10, .010, .001, 1); e_[1].position = 1.0; e_[1].color = (1, .50, .10, 1); m_ = e_.new(.42); m_.color = (.62, .10, .008, 1); m2 = e_.new(.70); m2.color = (1, .27, .03, 1); ln.new(ad.outputs[0], cr.inputs[0]); ln.new(cr.outputs[0], p.inputs['Emission Color']); p.inputs['Base Color'].default_value = (.16, .03, .005, 1)
        bp.inputs['Strength'].default_value = .30; bp.inputs['Distance'].default_value = .012
        for f in (0, F + 1): wn.inputs['W'].default_value = f * .022; wn.inputs['W'].keyframe_insert('default_value', frame=f); av.inputs[1].default_value = (0, 0, f * .0010); av.inputs[1].keyframe_insert('default_value', frame=f)
        for f in (0, F + 1): ns.inputs['W'].default_value = f * .02; ns.inputs['W'].keyframe_insert('default_value', frame=f)
        tube('dan', [(-.06, .05, .27), (-.06, .05, .0)], .0085, C.mat('x_an', (.45, .47, .50), rough=.6), coll); tube('dho', [(.085, 0, -.1), (.085, 0, .225)], .0075, mats_()['chrome'], coll); C.color_world((.8, .35, .12), .10); L1 = [C.area('d1', (-.05, -.02, .262), .10, .85, color=(1, .80, .55), target=(0, 0, .1)), C.area('d2', (.10, .08, .24), .05, .35, color=(.6, .8, 1), target=(0, .0, .1))]; [setattr(q, 'visible_glossy', False) for q in L1]; C.area('d3', (.02, .11, .235), .018, .10, color=(1, .92, .8), target=(0, 0, .1)); cam.data.lens = 18
        smoke(cam, lambda f: Vector((.04 * math.sin(f * 2), .05 + .03 * math.cos(f * 3), .105)), -20, F, per=.35, vel=lambda f: Vector((0, 0, .01)), s0=.02, s1=.07, life=30, alpha=.10, up=.02, spread=.004, mat=HOT(), seed=3); cam_on(cam, lambda u: (.055 - .10 * u, -.135 + .055 * sm(u), .160 - .030 * sm(u)), lambda u: (-.01, .07, .118), shake=.0008, roll=lambda u: 8 - 10 * u); cam.data.clip_start = .002
    go(cam)

elif SHOT == 'D1':     # the thermometer on the case: past 100, into the red
    bathroom(props=False); fu = at(WT['upar']); val = lambda f: 70 + 30 * sm(f / (fu - 2)) + 26 * sm((f - fu + 2) / 9) + .9 * math.sin(f * 1.9) * (f / F); geyser(temp=val, shake=lambda f: .0004 + .0012 * f / F); c = gp(0, -RT - .004, .085); cam = cam_new(30); C.area('dk', c + Vector((-.25, -.32, .22)), .14, .55, color=(1, .97, .92), target=c); C.area('dr', c + Vector((.22, -.20, -.12)), .10, .35, color=(1, .15, .04), target=c)
    cam_on(cam, lambda u: c + Vector((.17 - .20 * sm(u), -.33 + .185 * sm(u), -.06 + .05 * u)), lambda u: c + Vector((0, 0, .002)), shake=.0012, hits=[(round(fu), .006)], roll=lambda u: -9 + 12 * sm(u)); cam.data.clip_start = .006; go(cam)

elif SHOT in ('F1', 'F2'):      # the safety valve cut open: how it should work / jammed
    C.color_world((.20, .50, .72), .95); C.area('s1', (-.45, -.75, .55), .5, 13, target=(0, 0, .05)); C.area('s2', (.55, -.30, .30), .25, 4, color=(.7, .88, 1), target=(0, 0, .05)); cam = cam_new(32); cam.data.clip_start = .01
    if SHOT == 'F1':
        fn = round(at(WT['nikaal'])); lf = lambda f: .030 * sm((f - 13) / 7) * (1 + .06 * math.sin(f * 1.3)); cut_valve(lift=lf, heat=lambda f: .74 - .10 * sm((f - fn) / 20), flow=lambda f: sm((f - 14) / 5)); st_ = 16
        for sd in range(2): smoke(cam, lambda f: Vector((.150, 0, .040)), st_, F, per=2.4, vel=lambda f: Vector((1.9, -.05, -.08)), s0=.030, s1=.26, life=16, alpha=.60, up=.12, spread=.10, mat=STM(), seed=5 + sd)
        drops(lambda f: Vector((.140, 0, .038)), (1, -.02, -.10), st_, F, 150, v=1.9, spread=.07, size=(.0022, .0060), life=13, seed=7); drops(lambda f: Vector((.026 * math.cos(f * 7), .012, .012)), lambda f: (math.cos(f * 7) + .6, -.1, .5), st_, F, 110, v=.45, spread=.10, size=(.0015, .0036), life=6, seed=8, grav=1)
        cam_on(cam, lambda u: (-.10 + .20 * sm(u), -.43 + .05 * u, .08 + .02 * u), lambda u: (.010 + .045 * sm(u), 0, .030), shake=.002, hits=[(15, .010)], roll=lambda u: -7 + 9 * u)
    else:
        fj = round(at(WT['jaam2'])); cut_valve(jam=True, heat=lambda f: .92, tremble=lambda f: .5 + .5 * sm(f / F)); lt = C.area('rr', (0, -.30, -.12), .12, 0, color=(1, .08, .02), target=(0, 0, .0))
        for f in range(0, F + 2): lt.data.energy = .55 * (.5 + .5 * math.sin(f * .55 - 1)); lt.data.keyframe_insert('energy', frame=f)
        cam_on(cam, lambda u: (.14 - .16 * sm(u), -.38 + .135 * sm(u), .08 - .02 * u), lambda u: (0, 0, .035 - .012 * u), shake=.002, hits=[(fj, .012)], roll=lambda u: 8 - 10 * u)
    go(cam)

elif SHOT in ('G1', 'G2'):      # the bottom weld lets go / the water flashes into steam (very slow motion)
    xwall(); cam = cam_new(26); X = xray(heat=lambda f: 1.0, coil=lambda f: 1.2, tank_glow=lambda f: .8, valve_on=True, water=SHOT == 'G1'); fb = round(at(WT['phata'])) if SHOT == 'G1' else 1
    if SHOT == 'G1':           # seam glows, opens
        em_ = emit_mat('g_seam', (1.0, .55, .16), 14.0); rr = random.Random(2)
        for i in range(30):
            a = -math.pi / 2 + (i / 29 - .5) * 4.6; f1 = 2 + abs(i - 14.5) * .55; o = C.box('sm%d' % i, (.036, .004, .006), (.160 * math.cos(a), .160 * math.sin(a), -.205 + .010 * mnoise.noise(Vector((i * .8, 0, 0)))), em_, coll, rot=(0, rr.uniform(-.5, .5), a + math.pi / 2)); ani(o, None, sc=lambda f, f1=f1: (1, 1, .05 + 1.3 * sm((f - f1) / 4) + 3.2 * sm((f - fb) / 5)))
            if i % 3 == 0: d = Vector((math.cos(a), math.sin(a), -.1)); smoke(cam, lambda f, d=d: Vector((.17 * d.x, .17 * d.y, -.205)), max(f1, fb - 2), F, per=1.6, vel=lambda f, d=d: d * 3.4, s0=.03, s1=.36, life=12, alpha=.75, up=.05, spread=.18, mat=HOT() if i % 2 else STM(), seed=30 + i); drops(Vector((.17 * d.x, .17 * d.y, -.205)), tuple(d), max(f1, fb - 1), F, 26, v=2.8, spread=.16, size=(.002, .006), life=12, seed=60 + i, m=em_mat('g_hd', (1, .35, .05), .8))
        N = [hu.noise(40 + i, 9) for i in range(2)]; ani(X, lambda f: Vector((N[0](f), 0, N[1](f))) * .004 * min(1, f / 6) + Vector((0, 0, .010 * sm((f - fb) / 5)))); cam_on(cam, lambda u: (-.42 + .30 * sm(u), -.78 + .16 * sm(u), -.30 + .06 * u), lambda u: (0, 0, -.16), shake=.003, hits=[(fb, .035)], roll=lambda u: -8 + 11 * u)
    else:                      # tank flies up, its bottom down; between them the glowing water turns white
        for o in list(X.children_recursive): o.hide_render = o.name.startswith(('xt', 'xs', 'xan', 'xho', 'xci', 'xc', 'xf', 'xth', 'v', 'pc0')) and not o.name.startswith('valve')
        tk = C.mat('g_tk', (.55, .57, .60), rough=.25, metal=.9); wh = mats_()['white']; pr = rnd_prof(.158, .272, .065, 12); up = lz('u1', [p for p in pr if p[1] > -.205], tk); up2 = lz('u2', [(a, b) for a, b in rnd_prof(RT, HT - .012, .055, 10) if b > -.25], wh); dn = lz('d1', [p for p in pr if p[1] < -.200], tk); r1 = new_empty('r1', coll); up.parent = r1; up2.parent = r1; [o.modifiers.new('so', 'SOLIDIFY') for o in (up, up2, dn)]; [setattr(o.modifiers['so'], 'thickness', .003) for o in (up, up2, dn)]
        ani(r1, lambda f: (.02 * f / F, 0, .03 + .55 * (max(0, f) / F) ** 1.25), rot=lambda f: (.02 * f / F, .22 * f / F, 0)); ani(dn, lambda f: (-.03 * f / F, -.02, -.02 - .38 * (max(0, f) / F) ** 1.1), rot=lambda f: (.25 * f / F, -.5 * f / F, 0))
        wm = liquid('x_wblob', lambda f: .82, scale=14, e=.6); rr = random.Random(6)
        for i in range(24):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rr.uniform(.035, .085), location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(wm); [setattr(v, 'co', v.co * (1 + .40 * mnoise.noise(v.co * 16 + Vector((i * 3, 0, 0))))) for v in o.data.vertices]; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; p = Vector((rr.uniform(-.10, .10), rr.uniform(-.10, .06), rr.uniform(-.24, .14))); d = Vector((p.x * 7, p.y * 5 - .25, (p.z + .10) * 1.5)); ani(o, lambda f, p=p, d=d: p + d * .55 * (max(0, f) / F) ** .8, sc=lambda f, k=rr.uniform(8, 16): max(.02, 1.25 - f / k))
            for cc in list(o.users_collection): cc.objects.unlink(o)
            coll.objects.link(o)
        blast_steam(cam, Vector((0, -.03, -.12)), -1, n=90, v=2.4, s1=1.0, per=6, dur=F * .8, mat=HOT(), seed=8, life=24, a=.62, aim=(0, -.4, 0)); blast_steam(cam, Vector((0, -.03, -.12)), 5, n=90, v=3.0, s1=1.25, per=5, dur=F * .8, seed=9, life=24, a=.70, aim=(0, -.4, 0)); drops(Vector((0, -.05, -.12)), (0, -1, 0), -1, 8, 120, v=2.0, spread=.8, size=(.003, .010), life=26, seed=11, grav=1, m=em_mat('g_hd', (1, .35, .05), .8))
        cam_on(cam, lambda u: (.32 - .20 * u, -1.05 - .25 * sm(u), -.16 + .10 * u), lambda u: (0, 0, -.08 + .10 * u), shake=.004, hits=[(1, .05)], roll=lambda u: 7 - 10 * u)
    go(cam)

elif SHOT == 'G3':     # the bathroom: the tank leaves through the ceiling, white steam fills everything
    cl = bathroom(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(coll.objects) if o.name.startswith(('twl', 'twr'))]; M = mats_(); cam = cam_new(20); f0 = 2; r = geyser(); keep = ('ph', 'pc', 'pw', 'gsock', 'gwire', 'v', 'pn', 'pr'); rr = random.Random(3); rk = new_empty('rk', coll, G0)
    for o in list(r.children):
        if not o.name.startswith(keep): o.parent = rk
    ani(rk, lambda f: G0 + Vector((-.05 * max(0, f - f0) / F, -.10 * max(0, f - f0) / F, 3.6 * (max(0, f - f0) / 30) ** 1.35)), rot=lambda f: (.25 * max(0, f - f0) / F, .4 * max(0, f - f0) / F, 0)); fc = f0 + 6
    bk = C.mat('g_hole', (.02, .02, .024), rough=1); P_ = [((.30 + .10 * mnoise.noise(Vector((i, 0, 0)))) * math.cos(i / 26 * 2 * math.pi) + GX - .02, (.30 + .10 * mnoise.noise(Vector((i, 7, 0)))) * math.sin(i / 26 * 2 * math.pi) + GY - .08, 2.716) for i in range(26)]; bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in P_]); me = bpy.data.meshes.new('hl'); bm.to_mesh(me); bm.free(); me.materials.append(bk); h = bpy.data.objects.new('hl', me); coll.objects.link(h); show(h, fc); gc = C.mat('g_ceil', (.82, .82, .80), rough=.8)
    for i in range(44): o = C.box('cp%d' % i, (rr.uniform(.03, .16), rr.uniform(.03, .16), rr.uniform(.015, .05)), (GX + rr.gauss(0, .16), GY - .08 + rr.gauss(0, .16), 2.69), gc, coll, bevel=.002); fling(o, fc, (rr.gauss(0, 1.6), rr.gauss(-.9, 1.3), rr.uniform(-2.4, .5)), [rr.uniform(-12, 12) for _ in range(3)], ts=.62, floor=.02)
    smoke(cam, lambda f: gp(0, -.05, -.15) + Vector((0, 0, 1.2 * min(1, f / 10))) * (int(f * 7) % 3 == 0), 0, F, per=5, vel=lambda f: Vector((rr.gauss(0, 3.0), -rr.uniform(.6, 7.0), rr.uniform(-4.5, 1.5))), s0=.20, s1=2.1, life=26, alpha=.70, up=.3, spread=.4, mat=STM(), seed=9, drag=2.4); drops(gp(0, -.1, -.3), (0, -.7, -1), f0, f0 + 12, 130, v=5.0, spread=.45, size=(.004, .012), life=16, seed=4, grav=5); bk_ = [o for o in coll.objects if o.name.startswith('bk') and o.type == 'EMPTY']
    if bk_: fling(bk_[0], f0 + 2, (.7, -2.6, 2.2), (6, 3, 2), ts=.6, hide=False, floor=.10)
    lt = C.area('fl', gp(0, -.3, -.3), .4, 0, color=(1, .84, .62), target=(GX, -2, .8))
    for f in range(0, F + 2): lt.data.energy = 0 if f < f0 else 120 * math.exp(-(f - f0) / 4); lt.data.keyframe_insert('energy', frame=f)
    cam_on(cam, lambda u: (GX - .42 + .10 * u, -1.72 - .12 * sm(u), 1.02 + .08 * u), lambda u: (GX + .02, -.18, 1.80 + .18 * sm(u)), shake=.012, hits=[(f0, .08), (fc, .07)], roll=lambda u: -8 + 11 * u); go(cam)

elif SHOT in ('H1', 'H2'):      # one litre of water, as steam: 1,700 times the room (10 cm cube -> 119 cm cube)
    C.color_world((.20, .50, .72), .95); fl = C.box('hf', (30, 30, .1), (0, 0, -.05), C.mat('h_fl', (.10, .30, .46), rough=.30, coat=.3), coll); C.area('s1', (-1.8, -2.4, 3.0), 1.4, 150, target=(0, 0, .6)); C.area('s2', (2.2, -.6, 2.0), .8, 50, color=(.7, .88, 1), target=(0, 0, .6)); cam = cam_new(28); h = man((.30, 1.02), -6); hu.look(h, 1, 0, 0, 1)
    ed = emit_mat('h_edge', (1, 1, 1), 1.6)
    def frame_cube(name, a, r0, col, e_):
        R3 = new_empty(name, coll, (0, 0, 0)); q = [(-.5, 0), (.5, 0)]; L = []
        for x in (-.5, .5):
            for y in (-.5, .5): L += [((x, y, 0), (x, y, 1))]
        for z in (0, 1):
            for x in (-.5, .5): L += [((x, -.5, z), (x, .5, z)), ((-.5, x, z), (.5, x, z))]
        for i, (p, q_) in enumerate(L): o = tube('%se%d' % (name, i), [p, q_], r0, ed, coll); o.parent = R3
        return R3
    wm = C.mat('h_w', (.01, .16, .55), rough=.03, coat=1); p = bs(wm); p.inputs['Emission Color'].default_value = (.01, .22, .85, 1); p.inputs['Emission Strength'].default_value = .30
    if SHOT == 'H1':
        c = C.box('hc', (.10, .10, .10), (0, 0, .055), wm, coll, bevel=.006); ani(c, lambda f: (0, 0, .052 + .22 * math.exp(-f / 3.0) * abs(math.cos(f * .55))), sc=lambda f: (1 + .10 * math.exp(-f / 5) * math.sin(f * 1.1),) * 2 + (1 - .14 * math.exp(-f / 5) * math.sin(f * 1.1),)); hu.look(h, 1, 0, -22, 1); rb.pose_add(h, 1, {'Head': (0, 0, 0), 'Spine2': (6, 0, 0)}, ramp=1); act(h, 1, ramp=1, BrowInnerUp=.4, JawOpen=.06)
        k = track_keys({0.0: (-.48, -1.70, .70), .45: (-.30, -.90, .42), 1.0: (-.10, -.36, .17)}); cam_on(cam, k, lambda u: (.16 * (1 - sm(u)), .3 * (1 - sm(u)), .70 * (1 - sm(u * 1.5)) + .055), shake=.003, hits=[(3, .012)], roll=lambda u: -8 + 9 * u)
    else:
        S3 = lambda f: lerp(.10, 1.193, sm(max(0, f - 1) / 13)) * (1 + .07 * math.exp(-max(0, f - 14) / 4) * math.sin(max(0, f - 14) * .9)); R3 = frame_cube('hs', 1.193, .0055, None, 0); ani(R3, None, sc=S3); rr = random.Random(4); m = STM()
        for i in range(330):
            u0 = Vector((rr.uniform(-.44, .44), rr.uniform(-.44, .44), rr.uniform(.06, .94))); q = C.plane('pf%d' % i, 1, 1, (0, 0, 0), m, coll); c = q.constraints.new('COPY_ROTATION'); c.target = cam; q.visible_shadow = False; w = rr.uniform(.20, .38); ph = rr.uniform(0, 6)
            for f in range(-1, F + 3, 1): z = S3(f); q.location = (u0 + Vector((.02 * math.sin(f * .12 + ph), 0, .02 * math.cos(f * .10 + ph)))) * z; q.scale = (w * z,) * 3; q.color = (1, 1, 1, .55 * min(1, .25 + f / 8)); q.keyframe_insert('location', frame=f); q.keyframe_insert('scale', frame=f); q.keyframe_insert('color', frame=f)
            lin(q)
        act(h, 1, ramp=1, BrowInnerUp=.5, JawOpen=.08); act(h, 6, ramp=3, BrowOuterUp=1.0, BrowInnerUp=.9, EyeWide=1.0, JawOpen=.55); hu.look(h, 4, 0, -8, 3); rb.pose_add(h, 1, {'Head': (0, 0, 0)}, ramp=1); rb.pose_add(h, 8, {'Head': (0, 0, 0), 'Spine2': (-12, 0, 0), 'Spine1': (-7, 0, 0)}, ramp=5)
        cam_on(cam, lambda u: (-.55 + .15 * u, -.75 - 1.36 * sm(min(1, u * 2.0)) + .08 * u, .30 + .62 * sm(min(1, u * 2.0))), lambda u: (.03, 0, .10 + .58 * sm(min(1, u * 2.0))), shake=.006, hits=[(4, .03), (13, .02)], roll=lambda u: 7 - 9 * sm(u * 1.5))
    go(cam)

elif SHOT == 'I4':     # the geyser switch goes OFF
    corridor(); wall_door(); door_leaf(); fo = round(at(WT['off'])); fo = max(6, fo); on = lambda f: 1 - sm((f - fo + 1) / 2.2); sw = Vector((.72, WY - .10, 1.36)); switchboard(on=on, p=tuple(sw)); cam = cam_new(32); pt = sw + Vector((-.036, -.0215, -.024)); C.area('sk1', sw + Vector((-.30, -.40, .30)), .16, 2.6, color=(1, .96, .90), target=sw); C.area('sk2', sw + Vector((.32, -.22, -.05)), .10, .9, color=(.6, .8, 1), target=sw)
    h = man((sw.x + .16, sw.y - .56), 180, hair=False); fd = Vector((-.20, .94, .26)).normalized(); pn = Vector((-.25, .25, -.93)); pn = (pn - fd * pn.dot(fd)).normalized(); OFF = Vector((0, 0, 0)); gap = lambda f: .060 * (1 - sm(f / (fo - 1))) + .030 * sm((f - fo - 5) / 7); fingers(h, 'R', {1: (1.15, .8)}, {1: .06}); T = lambda f: pt - fd * (.178 + gap(f)) - pn * .008 + OFF; arm_solve(coll, h, 'R', T, fd, pn, F, POST, elbow=(.55, -.35, -1.0)); RUN[h.name, 'R'] = POST[-1]; touch(h, 'R', lambda f: pt, fo + 1, OFF) if 'notouch' not in A else None
    cam_on(cam, lambda u: sw + Vector((-.25 + .08 * sm(u), -.27 + .06 * sm(u), .085 - .04 * u)), lambda u: sw + Vector((-.030, -.02, 0)), shake=.0015, hits=[(fo, .007)], roll=lambda u: -8 + 10 * u); cam.data.clip_start = .006; go(cam)

elif SHOT == 'K2':     # through the door that stands ajar: is it on?  (ends where A1 begins)
    bathroom(light=.62); corridor(.55, ph=False); wall_door(); d = door_leaf(); ani(d, None, rot=lambda f: (0, 0, math.radians(26 + 62 * sm(f / 16)))); cam = cam_new(24); geyser(shake=lambda f: .0012 + .0022 * sm(f / F), temp=lambda f: 104 + 14 * sm(f / F), on=lambda f: 1.0); hiss(cam, k=.9, per=1.2, a=.36, f0=-14); switchboard()
    C.area('rd', gp(0, -.75, -.30), .25, 13, color=(1, .07, .02), target=gp(0, 0, -.1)); e_ = Vector((GX - .30, -1.36, 1.42)); q = lambda u: sm(u) * .55 + u * .45; cam_on(cam, lambda u: Vector((.10, CY - 1.10, 1.42)).lerp(e_, q(u)), lambda u: Vector((.05, 0, 1.55)).lerp(gp(0, -.05, -.20), sm(u)), shake=.006, roll=lambda u: 4 - 13 * sm(u)); go(cam)
