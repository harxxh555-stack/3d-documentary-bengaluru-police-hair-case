"""BARF PAR BRAKE (Part 5, black ice).  usage: PYTHONHASHSEED=0 python3 ice_shots.py -- shot=A1 [res=..] [spp=..] [probe] [pq=..] [out=..]"""
import sys
sys.path.insert(0, '/home/user/projectice/scripts')
from ice_base import *


def wall_off():
    for o in [o for o in bpy.data.objects if o.name.startswith('fw_r') and not o.name.startswith(('fw_rib', 'fw_rubber'))]: bpy.data.objects.remove(o, do_unlink=True)
    P_ = [(-1.1, 0), (-0.6, 0), (-0.2, 0), (0.2, 0), (0.45, 0.0), (0.58, 0.012), (0.68, 0.06), (0.78, 0.15), (0.86, 0.26), (0.90, 0.42), (0.90, 0.72)]
    grid_mesh('fx_floor', [[(x, y, z) for y in np.linspace(-1.94, -0.34, 29)] for x, z in P_], [bpy.data.materials['fw_carpet']], coll)     # the carpet goes on under the lens


def noscr():
    [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith('cb_scr')]


def bonnet():
    m = bs(bpy.data.materials['cb_body']); m.inputs['Roughness'].default_value = .22
    V = [[(x, .35 + y * w, z - .055 * abs(y) ** 3 - .02 * math.cos(y * 6) * (x < 1.7)) for y in np.linspace(-1, 1, 21)] for x, z, w in ((.93, .555, .74), (1.05, .575, .75), (1.25, .570, .755), (1.45, .545, .75), (1.62, .505, .74), (1.74, .455, .72), (1.80, .38, .70))]; grid_mesh('fb_hood', V, [bpy.data.materials['cb_body']], coll); C.box('fb_cowl', (.20, 1.46, .02), (.93, .35, .56), bpy.data.materials['cb_blk'], coll)
    for y in (-.02, .52): bar('fb_wip', (.96, y, .60), (.80, y + .50, .72), .014, bpy.data.materials['cb_blk'], coll, depth=.014)


def contact(R, col, E, x=(HFA, HRA), sds=(-1, 1)):
    """light under the tyres = grip"""
    m = emit_mat('grip', (0, 1, 0), 1); n = ecol(m); keyed(n, 0, col); keyed(n, 1, E); out = []
    for a in x:
        for sd in sds: o = C.box('grip', (.34, .235, .012), (a, sd * HYW, .010), m, coll, bevel=.005); o.parent = R['root']; o.visible_shadow = False; out.append(o)
    return out


def ring_(R_=(.40, .50), seed=3, N=150):
    out = []
    for i in range(N):
        a = 2 * math.pi * i / N; k = 1 + .20 * mnoise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, seed))) + .08 * mnoise.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, seed + 4))) + .03 * mnoise.noise(Vector((math.cos(a) * 17, math.sin(a) * 17, seed + 8))); out.append((R_[0] * k * math.cos(a), R_[1] * k * math.sin(a)))
    return out


def dry_hole(rd, s0, v0, wet):
    """where the sheet of ice was: the same asphalt, but dry.  wet(f) 0 = dry grey, 1 = black and mirror-wet again"""
    bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); rg = ring_(); c = bm.verts.new(rd.p(s0, v0, .003)); V = [bm.verts.new(rd.p(s0 + x, v0 + y, .003)) for x, y in rg]; uv = {c: (s0, v0)}; uv.update({v: (s0 + x, v0 + y) for v, (x, y) in zip(V, rg)})
    for i in range(len(V)):
        f = bm.faces.new((c, V[i], V[(i + 1) % len(V)]))
        for lp in f.loops: lp[L].uv = uv[lp.vert]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('hole'); bm.to_mesh(me); bm.free(); m = bpy.data.materials.new('hole'); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; p = bs(m); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.32,) * 3; tc = nd.new('ShaderNodeTexCoord'); ln.new(tc.outputs['UV'], mp.inputs[0]); T = {}
    for k, cs in (('diff', 'sRGB'), ('disp', 'Non-Color')): t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(coal_lib.PH + 'textures/asphalt_02/asphalt_02_%s.jpg' % k, check_existing=True); t.image.colorspace_settings.name = cs; ln.new(mp.outputs[0], t.inputs[0]); T[k] = t
    a = nd.new('ShaderNodeMix'); a.data_type = 'RGBA'; a.blend_type = 'MULTIPLY'; a.inputs[0].default_value = 1; ln.new(T['diff'].outputs[0], a.inputs[6]); ln.new(a.outputs[2], p.inputs['Base Color']); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .012; ln.new(T['disp'].outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal'])
    for f in range(0, F + 3):
        w = wet(f); a.inputs[7].default_value = tuple(lerp(x, y, w) for x, y in zip((1.00, 1.06, 1.16), (.34, .36, .42))) + (1,); a.inputs[7].keyframe_insert('default_value', frame=f); p.inputs['Roughness'].default_value = lerp(.9, .10, w); p.inputs['Roughness'].keyframe_insert('default_value', frame=f); bp.inputs['Strength'].default_value = lerp(.5, .055, w); bp.inputs['Strength'].keyframe_insert('default_value', frame=f)
    me.materials.append(m); o = bpy.data.objects.new('hole', me); coll.objects.link(o); return o


def ice_plate(th=.014, tint=(.80, .93, 1.0)):
    """a thin clear sheet of ice with a broken edge, a few white cracks and bubbles, lying in xy round the origin"""
    m = bpy.data.materials.new('iceg'); m.use_nodes = True; p = bs(m); p.inputs['Base Color'].default_value = (*tint, 1); p.inputs['Transmission Weight'].default_value = 1; p.inputs['Roughness'].default_value = .012; p.inputs['IOR'].default_value = 1.31; nd, ln = m.node_tree.nodes, m.node_tree.links; tc = nd.new('ShaderNodeTexCoord'); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 5; ns.inputs['Detail'].default_value = 2; ln.new(tc.outputs['Object'], ns.inputs[0]); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .01; ln.new(ns.outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal'])
    e = C.mat('iceedge', (.80, .93, 1.0), rough=.25); q = bs(e); q.inputs['Emission Color'].default_value = (.62, .88, 1.0, 1); q.inputs['Emission Strength'].default_value = .55; ring = ring_(); N = len(ring); r = random.Random(4); bm = bmesh.new(); t_ = [bm.verts.new((x, y, th / 2)) for x, y in ring]; b_ = [bm.verts.new((x, y, -th / 2)) for x, y in ring]; bm.faces.new(t_); bm.faces.new(list(reversed(b_)))
    for i in range(N): j = (i + 1) % N; f = bm.faces.new((b_[i], b_[j], t_[j], t_[i])); f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('ice'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.materials.append(e); o = bpy.data.objects.new('ice', me); coll.objects.link(o); o.visible_shadow = False
    bm = bmesh.new()
    for a0 in (.5, 1.9, 3.5, 5.1):                          # hairline cracks running in from the edge
        i = int(a0 / 6.283 * N); x, y = ring[i]; d = math.atan2(-y, -x) + r.uniform(-.5, .5); w = .0035; pr = None
        for k in range(12):
            a_, b2 = bm.verts.new((x - w * math.sin(d), y + w * math.cos(d), 0)), bm.verts.new((x + w * math.sin(d), y - w * math.cos(d), 0))
            if pr: bm.faces.new((pr[0], pr[1], b2, a_))
            pr = (a_, b2); d += r.uniform(-.45, .45); x += .026 * math.cos(d); y += .026 * math.sin(d); w *= .84
    for k in range(34): a = r.uniform(0, 6.283); q_ = math.sqrt(r.random()) * .8; bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r.uniform(.0015, .0045), matrix=Matrix.Translation((.40 * q_ * math.cos(a), .50 * q_ * math.sin(a), 0)))
    me = bpy.data.meshes.new('crk'); bm.to_mesh(me); bm.free(); me.materials.append(e); k = bpy.data.objects.new('crk', me); coll.objects.link(k); k.parent = o; k.visible_shadow = False; s.cycles.transmission_bounces = 8; s.cycles.max_bounces = 10; return o


def two_cars(off=0, gap=(38.5, 4.6), s0=-40, s1=105, sun=SUN_F):
    winter(rot=sun); rd = sghat(coll, s0=s0, s1=s1, gap=gap); G = gls_car(coll); gls_lights(13.0); R = blue(); return rd, G, R


FC = dict(shock=lambda h, f, r=2: hu.act(h, f, ramp=r, BrowInnerUp=1.0, EyeWide=1.0, JawOpen=.62, MouthStretch=.8, NoseSneer=.4, MouthLowerDown=.5))
if SHOT in ('A1', 'H4'):      # the brakes are on, the wheels stand still... and both cars keep coming at you   (H4 runs into A1's first frame)
    E_ = SHOT == 'H4'; o_ = -NCUT['H4'] if E_ else 0; rd, G, R = two_cars(s0=-60 if E_ else -40, s1=70, gap=None); g = lambda f: f + o_; b = lambda f: sm((g(f) - 9) / 20)
    GS = lambda f: 1.0 + .45 * g(f) - .0011 * max(0, g(f) - 9) ** 2; RS = lambda f: -3.4 + .475 * g(f) - .0010 * max(0, g(f) - 9) ** 2; roll_ = 1.0
    slide_car(G, rd, GS, lambda f: 1.75 - .35 * b(f), lambda f: math.radians(13 * b(f) + .6 * math.sin(g(f) * .2)), pitch=lambda f: 2.2 * sm((g(f) - 7) / 5) * -1, roll=lambda f: 1.0 * math.sin(g(f) * .3), front=1.0 if E_ else 0, rear=1.0 if E_ else 0, steer=lambda f: -.35 * b(f)); slide_car(R, rd, RS, lambda f: -1.55 + .25 * b(f), lambda f: math.radians(-40 * b(f)), front=1.0 if E_ else 0, rear=1.0 if E_ else 0, steer=lambda f: .3 * b(f)); gls_driver(G); cam = cam_new(25)
    if not E_:
        for x in (-1.65, 1.7):
            for sd in (-1, 1): spray(cam, lambda f, x=x, sd=sd: cpt(rd, GS(f), 1.75 - .35 * b(f), math.radians(13 * b(f)), (x, sd * .85, .07)), 5, F, per=1.4, vel=lambda f: rd.frame(GS(f)) @ Vector((7.0, sd * 1.2, .5)), seed=int(9 + x * 3 + sd), s1=1.0, alpha=.42)
        for sd in (-1, 1): spray(cam, lambda f, sd=sd: cpt(rd, RS(f), -1.55, math.radians(-40 * b(f)), (HRA, sd * HYW, .07)), 5, F, per=1.4, vel=lambda f: rd.frame(RS(f)) @ Vector((6.0, 0, .5)), seed=30 + sd)
    flakes(lambda f: rd.p(GS(f) + 4, .5, 2.4), n=520); P1 = lambda u, f: (GS(f) + 7.9 - 2.0 * sm(u), .10 + .35 * u, .62 - .14 * u); T1 = lambda u, f: (GS(f) + 1.2, .62 + .25 * u, .98)
    if not E_: cam_on(cam, lambda u: rd.p(*P1(u, fr(u))), lambda u: rd.p(*T1(u, fr(u))), shake=.012, roll=lambda u: -5 + 7 * u, hits=[(9, .02), (30, .05)]); go(cam)
    else: w = lambda u: sm(min(1, (fr(u) - 1) / (NC - 1))); cam_on(cam, lambda u: rd.p(*[a + d * (1 - w(u)) for a, d in zip(P1(0, fr(u)), (4.5, -1.6, 4.4))]), lambda u: rd.p(*[a + d * (1 - w(u)) for a, d in zip(T1(0, fr(u)), (-7.0, .3, -.6))]), shake=.012, roll=lambda u: 6 * (1 - w(u)) - 5 * w(u)); go(cam)

elif SHOT == 'A2':     # from behind: brake lamps on, the bend rushes closer, nothing holds
    rd, G, R = two_cars(sun=SUN_B); GS = lambda f: 13.5 + .47 * f - .0012 * f * f; RS = lambda f: 17.0 + .47 * f - .0010 * f * f; gy = lambda f: math.radians(15 + 13 * sm(f / F) + 2 * math.sin(f * .3)); ry = lambda f: math.radians(-42 - 34 * f / F); gv = lambda f: 1.55 + .35 * f / F; rv = lambda f: -1.35 + .55 * f / F
    slide_car(G, rd, GS, gv, gy, pitch=lambda f: -1.6, roll=lambda f: 1.2 * math.sin(f * .35), steer=lambda f: -.4); slide_car(R, rd, RS, rv, ry, pitch=lambda f: -1.4, steer=lambda f: .4); brake_lights(R); cam = cam_new(25)
    for x in (-1.65, 1.7):
        for sd in (-1, 1): spray(cam, lambda f, x=x, sd=sd: cpt(rd, GS(f), gv(f), gy(f), (x, sd * .85, .08)), -5, F, per=1.3, vel=lambda f: rd.frame(GS(f)) @ Vector((8.0, 0, .4)), seed=int(9 + x * 3 + sd), alpha=.40)
    for x in (HRA, HFA):
        for sd in (-1, 1): spray(cam, lambda f, x=x, sd=sd: cpt(rd, RS(f), rv(f), ry(f), (x, sd * HYW, .08)), -5, F, per=1.2, vel=lambda f: rd.frame(RS(f)) @ Vector((8.0, 0, .4)), seed=int(40 + x * 3 + sd), alpha=.40)
    flakes(lambda f: rd.p(GS(f) + 3, 0, 2.5), n=420); cam_on(cam, lambda u: rd.p(GS(fr(u)) - 6.1 - .3 * u, .35 - .2 * u, 2.35 + .9 * sm(u)), lambda u: rd.p(GS(fr(u)) + 4.6 + 1.5 * u, .55, .15 - .3 * u), shake=.03, roll=lambda u: 6 - 11 * u, hits=[(2, .05), (18, .03)]); go(cam)

elif SHOT == 'A3':     # "brake fail?"  the foot stands on the brake
    H0 = 3; pr = lambda f: 1.45 * pb(f, H0, 2.4, .05); fc = foot_set(press_b=pr, glow_b=lambda f: .15 + 2.4 * sm((f - H0 - 1) / 3) * (.75 + .25 * math.cos((f - H0) * .8))); hv = on(fc, 'brk', 0, off=.07, dp=-9, yaw=0); d0 = on(fc, 'brk', H0, yaw=0)
    right_foot(coll, F, lambda f: mix(hv, d0, min(1, max(0, (f + 1) / (H0 + 1))) ** 2) if f <= H0 else on(fc, 'brk', f, yaw=0), knee=lambda f: (0.02 + 0.13 * pr(f) / 1.78, 0.06, 0.80 - 0.05 * pr(f) / 1.78)); lamp('gl', (0.80, YB, 0.10), lambda f: 1.3 * sm((f - H0 - 1) / 3), (1.0, 0.06, 0.02)); C.area('cl', (0.48, 0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.66, 0.09, 0.14))
    cam = cam_new(25); zcam(cam, lambda u: (0.52 + 0.15 * sm(u * 1.6), 0.425, 0.200 - 0.070 * sm(u * 1.6)), lambda u: (0.570 + 0.115 * sm(u * 1.6), 0.08, 0.150 - 0.015 * sm(u * 1.6)), 0.004, [(H0 + 2, 0.040)], roll=lambda u: -8 + 8 * sm(u)); go(cam)

elif SHOT == 'A4':     # "no!  the brake was fine": it bites, the wheel stands still... the ice slides on below
    studio(); kb = round(at(AT[3])) + 8; sp = [0.0]; v = .34
    for f in range(0, F + 3): sp.append(sp[-1] + v / .322 * (1 if f < kb else max(0.0, 1 - (f - kb) / 5)))
    brake_corner(coll, F, spin=lambda f: sp[max(0, min(len(sp) - 1, int(f)))], clamp=lambda f: sm((f - kb + 2) / 4)); GR_ = (.02, .80, .14); m = bs(bpy.data.materials['bd_cal']); cc = lambda f: tuple(lerp(a, b_, sm((f - kb) / 5)) for a, b_ in zip(RED, GR_)); keyed(m, 'Base Color', cc); keyed(bs(bpy.data.materials['bd_cal2']), 'Base Color', lambda f: tuple(lerp(a, b_, sm((f - kb) / 5)) for a, b_ in zip((.5, .012, .01), (.01, .34, .06)))); m.inputs['Emission Color'].default_value = (.03, 1.0, .2, 1); keyed(m, 'Emission Strength', lambda f: .75 * sm((f - kb) / 5) * (.8 + .2 * math.sin(f * .4)))
    al_ = bs(bpy.data.materials['bd_al']); al_.inputs['Metallic'].default_value = .45; al_.inputs['Roughness'].default_value = .42; al_.inputs['Base Color'].default_value = (.60, .61, .63, 1)     # brushed silver: a mirror finish took the colour of the plain sky and looked like a hole
    cap = C.cyl('rcc', .025, .006, (0, -.1055, 0), C.mat('rcap', (.03, .03, .034), rough=.35, coat=.6), coll, verts=40, rot=(math.pi / 2, 0, 0)); cap.parent = bpy.data.objects['hub']
    fl = Road(bend=900, gr=0.0); mv = grab_new(lambda: strip_uv('ic', fl, -14, 32, -3.1, 1.6, 0.0, road_mat(snow=.9), nv=4)); mv.rotation_euler = (0, 0, math.pi)
    for f in range(-1, F + 3): mv.location = (6 + -v * f * (1 if True else 0) + 6, -1.0, -.3225); mv.keyframe_insert('location', frame=f)
    lin(mv); C.area('k', (.45, -1.0, .7), .5, 24, target=(0, 0, 0)); C.area('r', (-.8, .5, .6), .4, 16, color=(.55, .78, 1), target=(0, 0, 0)); cam = cam_new(33)
    for x, y in ((.02, -.07), (.02, .07)): smoke(cam, lambda f, y=y: Vector((-.10, y, -.29)), kb + 1, F, per=1.1, vel=lambda f: Vector((-3.0, 0, .3)), s0=.05, s1=.40, life=15, alpha=.30, up=.5, spread=.35, mat=SPR(), seed=int(50 + y * 100))
    k = track_keys({0.0: (.30, -.74, .14), .30: (.16, -.60, .10), .62: (.40, -.72, -.06), 1.0: (.58, -.80, -.13)}); t = track_keys({0.0: (.02, 0, .03), .30: (.03, 0, .03), .62: (.0, 0, -.12), 1.0: (-.04, 0, -.17)}); zcam(cam, k, t, .003, [(kb + 1, .016)], roll=lambda u: -7 + 11 * u); go(cam)

elif SHOT in ('B1', 'B2'):     # "on the road was... BLACK ICE": down to the surface
    B2 = SHOT == 'B2'; winter(rot=(-66, 0, -84) if B2 else (-60, 0, -70), sun=4.6 if B2 else 3.0); rd = sghat(coll, s0=-20, s1=100); cam = cam_new(24 if not B2 else 32)
    if not B2: flakes(lambda f: rd.p(16, .5, 2.4), n=420); cam_on(cam, lambda u: rd.p(lerp(1.0, 13.6, u ** .9), 1.2 + .3 * u, lerp(1.35, .20, sm(u * 1.05))), lambda u: rd.p(lerp(7.5, 15.6, u ** .9), 1.3, lerp(.35, -.02, sm(u))), shake=.012, roll=lambda u: 9 - 14 * u); go(cam)
    else:
        R = blue(); S = lambda f: 6.3 + .30 * f; drive_road(R, rd, F, S, lambda f: 1.95); c0 = 15.6
        cam_on(cam, lambda u: rd.p(c0 + .9 - .25 * u, .70 + .12 * u, .105 + .05 * sm(u)), lambda u: rd.p(c0 - 3.2, 1.40, .17 + .12 * sm(u)), shake=.004, roll=lambda u: -6 + 7 * u, hits=[(3, .012)]); go(cam)

elif SHOT in ('B3', 'B4', 'B5'):     # the sheet of ice: thin as glass / perfectly clear / laid back on the road it disappears
    winter(rot=(-60, 0, -40) if SHOT != 'B5' else (-52, 0, 60)); rd = sghat(coll, s0=-20, s1=100, road=False); strip_uv('ic_clear', rd, -20, 100, -4.6, 4.6, 0.0, road_mat('ic_clear', snow=0), nv=6); c0, v0 = 12.0, 1.55; O = rd.p(c0, v0, .004); ic = ice_plate(); ic.rotation_mode = 'QUATERNION'; B = rd.frame(c0).to_quaternion(); cam = cam_new(32); wet = lambda f: 0.0
    if SHOT == 'B3': H_ = lambda f: .43 * sm((f - 4) / 26); tl = lambda f: math.radians(72 * sm((f - 6) / 28)); yw = lambda f: math.radians(12 * sm((f - 8) / 34)); wet = lambda f: 1 - sm((f - 5) / 9)
    elif SHOT == 'B4': H_ = lambda f: .43 + .02 * f / F; tl = lambda f: math.radians(72 + 9 * f / F); yw = lambda f: math.radians(12 - 14 * f / F)
    else: H_ = lambda f: .40 * (1 - sm((f - 3) / 19)); tl = lambda f: math.radians(34 * (1 - sm((f - 2) / 18))); yw = lambda f: math.radians(-16 * (1 - sm(f / 21))); wet = lambda f: sm((f - 20) / 5)
    dry_hole(rd, c0, v0, wet)
    for f in range(-1, F + 3): ic.location = O + rd.frame(c0) @ Vector((0, 0, H_(f) + .010)); ic.rotation_quaternion = B @ Quaternion((0, 0, 1), yw(f)) @ Quaternion((0, 1, 0), -tl(f)); ic.keyframe_insert('location', frame=f); ic.keyframe_insert('rotation_quaternion', frame=f)
    if SHOT == 'B5':                                       # lying on the road again, the edge and the cracks can no longer be told from the wet asphalt
        for f in range(18, F + 3): bs(bpy.data.materials['iceedge']).inputs['Alpha'].default_value = 1 - sm((f - 21) / 8); bs(bpy.data.materials['iceedge']).inputs['Alpha'].keyframe_insert('default_value', frame=f)
    lin(ic); PL = lambda x, y, z: rd.p(c0 + x, v0 + y, z)
    if SHOT == 'B3': cam_on(cam, lambda u: PL(-1.55 + .22 * u, -.80 + .38 * sm(u), .82 - .10 * sm(u)), lambda u: PL(.04, .02, .02 + .27 * sm(u)), shake=.002, roll=lambda u: 7 - 9 * u)
    elif SHOT == 'B4': R = blue(); drive_road(R, rd, F, lambda f: 21.0 - .02 * f, lambda f: 1.85, yaw=lambda f: 0.0); cam_on(cam, lambda u: PL(-1.40 + .42 * sm(u), -.16 + .10 * u, .56 - .03 * u), lambda u: PL(.6, .10, .40), shake=.002, roll=lambda u: -4 + 5 * u)
    else: cam_on(cam, lambda u: PL(-1.05 + .22 * u, -.30 + .12 * u, 1.42 - .42 * sm(u)), lambda u: PL(.02, .0, .05), shake=.002, roll=lambda u: 9 - 11 * sm(u), hits=[(22, .004)])
    cam.data.clip_start = .01; go(cam)

elif SHOT == 'C1':     # "the driver thinks..."  relaxed
    ride(v=15, s0=-8, span=(-45, 80)); cab(); h = driver(turn=lambda f: 3 * math.sin(f * .3)); belt(h); face_light(1.05); h.face(1, 'neutral', ramp=1); hu.act(h, 2, ramp=2, MouthSmile=.42, BrowOuterUp=.3, EyeSquint=.15); hu.act(h, 16, ramp=6, MouthSmile=.25, BrowDown=.2, BrowOuterUpLeft=.5, EyeSquint=.35, JawOpen=.06); hu.look(h, 1, .1, .0, 1); hu.look(h, 14, .02, -.22)
    rb.pose_add(h, 1, {'Head': (-4, 0, 6)}, ramp=1); rb.pose_add(h, 14, {'Head': (6, 3, 0), 'Spine2': (4, 0, 0)}, ramp=10); cam = cam_new(40); zcam(cam, lambda u: (.44 - .12 * sm(u), -.15 + .11 * u, 1.08 + .03 * u), lambda u: (-.20, 0.0, 1.08), .003, roll=lambda u: -6 + 8 * sm(u)); go(cam)

elif SHOT == 'C2':     # "...the road is only wet": what the driver sees
    ride(v=15, s0=2, span=(-30, 110), sun=(-62, 0, -100)); cab(); noscr(); bonnet(); h = driver(turn=lambda f: 2.5 * math.sin(f * .3)); no_head(h); C.area('cb_top', (.55, .35, 1.30), .6, 5, color=(.80, .90, 1.0), target=(-.15, .1, .9)).visible_camera = False; cam = cam_new(23); zcam(cam, lambda u: (.02 + .98 * sm(min(1, u * 1.7)) + .10 * u, .02 + .14 * u, 1.14 + .13 * sm(min(1, u * 2.4))), lambda u: (3.2 + .8 * u, .12 + .08 * u, .62 - .18 * sm(u)), .003, roll=lambda u: 4 - 5 * u); go(cam)

elif SHOT in ('C3', 'C4'):     # grip glows green under the tyre... the ice takes it away
    C4 = SHOT == 'C4'; winter(rot=(-54, 0, 20)); rd = sghat(coll, s0=-45, s1=90); R = blue(); v = .40; o_ = NCUT['C3'] if C4 else 0; S = lambda f: -3 + v * (f + o_); kg = 3 if C4 else 999
    y_ = lambda f: math.radians(-11 * sm((f - kg) / 14)) if C4 else 0.0; a = v * o_ / HR_
    for f in range(-1, F + 3): a += v / HR_ * (1 if not C4 else max(0, 1 - max(0, f - kg) / 2)); pose(R, rd, f, S(f), 1.10, y_(f), math.radians(-.9 * sm((f - kg) / 4)), 0.0, .004 * math.sin(f * 1.7)); wheels(R, f, a, a)
    lin(R['root']); lin(R['susp']); [lin(w) for w in R['wheels']]; GN, RD = (.02, 1.0, .18), (1.0, .03, .01); contact(R, lambda f: tuple(lerp(p_, q_, sm((f - kg) / 3)) for p_, q_ in zip(GN, RD)), lambda f: 5.5 * (.85 + .15 * math.sin(f * .7)) if f < kg else 7.0 * math.exp(-max(0, f - kg - 6) / 3.0)); cam = cam_new(26); W0 = lambda f, x, y, z: cpt(rd, S(f), 1.10, 0, (HFA + x, HYW + y, z))
    for sd in (-1, 1): spray(cam, lambda f, sd=sd: cpt(rd, S(f), 1.10, y_(f), (HFA - .12, sd * HYW, .05)), kg if C4 else -4, F, per=2.6 if C4 else .8, vel=lambda f: rd.frame(S(f)) @ Vector((9.0 if C4 else 5.0, .5, .3)), s0=.10, s1=.8, alpha=.45 if C4 else .22, seed=20 + sd)
    if not C4: cam_on(cam, lambda u: W0(fr(u), .95 - .25 * sm(u), 1.02 - .28 * sm(u), .26 - .06 * u), lambda u: W0(fr(u), -.06, -.05, .27 - .06 * u), shake=.008, roll=lambda u: 6 - 6 * u); go(cam)
    else: cam_on(cam, lambda u: W0(fr(u), .62 + .50 * sm(u * 1.4), .66 + .40 * sm(u), .17 + .06 * sm(u)), lambda u: W0(fr(u), -.02 - .15 * u, -.08, .17 + .08 * u), shake=.010, roll=lambda u: -7 + 10 * u, hits=[(kg, .05)]); go(cam)

elif SHOT in ('D1', 'D2', 'D3'):     # same car, same speed, same brake point: dry road / ice road
    winter(rot=(-52, 0, 40)); rd = Road(bend=500, gr=.03); s0, s1 = dict(D1=(-40, 80), D2=(-20, 110), D3=(-30, 170))[SHOT]; sghat(coll, rd, s0=s0, s1=s1, road=False); strip_uv('ic_a', rd, s0, s1, 0, 4.6, 0.0, road_mat('ic_wet'), nv=3); strip_uv('ic_b', rd, s0, s1, -4.6, 0, 0.0, road_mat('ic_dry', dry=True, snow=.55), nv=3); R = blue(); Q = blue(); b0 = 10.0; TS = 1.35; o_ = dict(D1=0, D2=NCUT['D1'], D3=NCUT['D1'] + NCUT['D2'])[SHOT]; tb = 9
    def dist(f, a, v=13.5):
        t = (f + o_ - tb) / 30 * TS; te = v / a; return b0 + (v * t if t < 0 else v * min(t, te) - .5 * a * min(t, te) ** 2)
    SD, SI = (lambda f: dist(f, 7.6)), (lambda f: dist(f, .76) if SHOT != 'D3' else lerp(62, 129.9, 1 - (1 - min(1, max(0, f / (F - 5)))) ** 2)); st_ = tb + 13.5 / 7.6 / TS * 30 - o_; pd = lambda f: -2.4 * sm((f + o_ - tb) / 4) if f < st_ else -2.4 * math.exp(-(f - st_) / 4) * math.cos((f - st_) * .6)
    drive_road(R, rd, F, SD, lambda f: -1.95, yaw=lambda f: 0.0, pitch=pd); yi = lambda f: math.radians(9 * math.sin(max(0, f + o_ - tb) * .10) + (0 if SHOT == 'D1' else 7)); slide_car(Q, rd, SI, lambda f: 1.95, yi, pitch=lambda f: -1.0 * sm((f + o_ - tb) / 4), front=1.0 if SHOT == 'D1' else 0, rear=0); brake_lights(R); cam = cam_new(26)
    if SHOT == 'D1':                                     # the ice car's wheels lock at the braking point
        a = 0
        for f in range(-1, F + 3): a += (SI(f + 1) - SI(f)) / Q['r'] * max(0, 1 - max(0, f - tb) / 3); wheels(Q, f, a, a)
    for v_, col, S_ in ((-1.95, (.02, 1.0, .16), SD), (1.95, (1.0, .03, .01), SI)):           # the stopping distance, drawn on the road behind each car
        m = emit_mat('ln%d' % (v_ > 0), col, 3.2); o = C.box('ln', (1, .30, .010), (0, 0, 0), m, coll); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = rd.frame(b0).to_quaternion(); o.visible_shadow = False
        for f in range(-1, F + 3): L_ = max(.01, S_(f) - 2.2 - b0); o.location = rd.p(b0 + L_ / 2, v_, .014); o.scale = (L_, 1, 1); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        lin(o)
    ba = C.box('lb', (.22, 7.0, .012), rd.p(b0, 0, .010), emit_mat('lbm', (1, 1, 1), 1.5), coll); ba.rotation_mode = 'QUATERNION'; ba.rotation_quaternion = rd.frame(b0).to_quaternion()
    for x in (HRA, HFA):
        for sd in (-1, 1): spray(cam, lambda f, x=x, sd=sd: cpt(rd, SI(f), 1.95, yi(f), (x, sd * HYW, .07)), max(0, tb - o_), F, per=1.0, vel=lambda f: rd.frame(b0) @ Vector((9.0, 0, .4)), seed=int(40 + x * 3 + sd), alpha=.34)
    if SHOT == 'D1': cam_on(cam, lambda u: rd.p(lerp(17.5, 27.5, sm(u)), lerp(-1.2, -.3, u), lerp(3.4, 2.5, sm(u))), lambda u: rd.p(lerp(8.0, 20.0, sm(u)), .1, .35), shake=.012, roll=lambda u: 6 - 7 * u, hits=[(tb, .02)])
    elif SHOT == 'D2': cam_on(cam, lambda u: rd.p(SI(fr(u)) + 5.6 - .8 * u, lerp(3.0, -.6, sm(u)), 1.5 + 1.3 * sm(u)), lambda u: rd.p(SI(fr(u)) - lerp(1.0, 5.0, sm(u)), lerp(1.4, .5, u), .45 - .2 * u), shake=.014, roll=lambda u: -7 + 9 * u)
    else: cam_on(cam, lambda u: rd.p(lerp(2.0, -4.0, sm(u)), lerp(1.0, .2, u), lerp(9.0, 17.5, sm(u))), lambda u: rd.p(lerp(38, 46, sm(u)), .3, 0), shake=.02, roll=lambda u: 5 - 5 * u)
    go(cam)

elif SHOT == 'E1':     # panic
    ride(v=15, s0=4, yaw=lambda f: .10 * sm(f / F), span=(-55, 75)); cab(); h = driver(turn=lambda f: 8 * math.sin(f * .7)); belt(h); face_light(1.05); h.face(1, 'shock', w=.8, ramp=1); FC['shock'](h, 2); hu.act(h, 8, ramp=3, BrowInnerUp=1.0, EyeWide=1.0, JawOpen=.88, MouthStretch=.9, NoseSneer=.7, MouthLowerDown=.7, MouthUpperUp=.5); hu.look(h, 1, 0, 0, 1)
    rb.pose_add(h, 1, {'Head': (2, 0, 6)}, ramp=1); rb.pose_add(h, 6, {'Head': (-12, 5, -3), 'Spine2': (-6, 0, 0)}, ramp=4); cam = cam_new(34); zcam(cam, lambda u: (.46 - .18 * sm(u), .06 - .06 * u, 1.12), lambda u: (-.19, 0.0, 1.085), .007, [(3, .024)], roll=lambda u: 8 - 14 * sm(u)); go(cam)

elif SHOT == 'E2':     # ...the foot jumps from the accelerator and stamps on the brake
    H0 = round(at(WT['brk2'])) - 3; pr = lambda f: 1.78 * pb(f, H0, 2.2, .05); fc = foot_set(press_b=pr, press_a=lambda f: .9 * (1 - sm((f - 1) / 4)), glow_b=lambda f: .15 + 2.6 * sm((f - H0 - 1) / 3) * (.72 + .28 * math.cos((f - H0) * .9))); p0 = on(fc, 'acc', 0); hv = on(fc, 'brk', 0, off=.105, dp=-9, yaw=0); d0 = on(fc, 'brk', H0, yaw=0)
    ps = lambda f: mix(p0, hv, sm((f - 1) / max(2, H0 - 5))) if f < H0 - 3 else mix(hv, d0, ((f - H0 + 3) / 3) ** 2) if f <= H0 else on(fc, 'brk', f, yaw=0)
    right_foot(coll, F, ps, knee=lambda f: (0.02 + 0.13 * pr(f) / 1.78, 0.06, 0.80 - 0.05 * pr(f) / 1.78)); lamp('gl', (0.80, YB, 0.10), lambda f: 1.3 * sm((f - H0 - 1) / 3), (1.0, 0.06, 0.02)); C.area('cl', (0.48, 0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.66, 0.09, 0.14)); cam = cam_new(25); q = lambda u: sm(min(1, fr(u) / (H0 + 3)))
    zcam(cam, lambda u: (0.47 + 0.18 * q(u), 0.43, 0.240 - 0.105 * q(u)), lambda u: (0.545 + 0.125 * q(u), 0.05 + 0.03 * q(u), 0.165 - 0.030 * q(u)), 0.004, [(H0 + 2, 0.050)], roll=lambda u: 9 - 11 * sm(u)); go(cam)

elif SHOT in ('E3', 'F4'):     # the wheel: wrenched round in panic / turned calmly where the car should go
    E3 = SHOT == 'E3'; ride(v=13, s0=6 if E3 else 2, yaw=(lambda f: -.16 * sm(f / F)) if E3 else (lambda f: .22 * (1 - sm(f / F))), span=(-55, 80)); cab(); noscr(); tw = (lambda f: 74 * sm((f - 2) / 13) + 2 * math.sin(f * 1.7)) if E3 else (lambda f: -4 + 26 * sm((f - 2) / 17)); H_ = {}
    for sd, sg in (('L', 1), ('R', -1)):
        fd = Vector((0.72, -0.18 * sg, 0.66)).normalized(); pn = Vector((0.62, -0.30 * sg, -0.72)); pn = (pn - fd * pn.dot(fd)).normalized(); H_[sd] = dict(T=lambda f, sg=sg, fd=fd, pn=pn: Vector(rim_pt(bpy.data.objects['wheel_root'], None, sg * 52 + tw(f))) - fd * .090 - pn * .026, FD=fd, PN=pn, ks={1: (1.10, 1.05)}, el=(-0.15, 0.55 * sg, -1.0))
    h = driver(turn=tw, lh=H_['L'], rh=H_['R']); belt(h); face_light(1.05); hm = bpy.data.materials['cb_leather'].copy(); hm.name = 'sw_g'; [o.data.materials.__setitem__(0, hm) for o in bpy.data.objects if o.name.startswith('sw_rim')]; m = bs(hm); m.inputs['Emission Color'].default_value = (1.0, .03, .008, 1) if E3 else (.03, 1.0, .20, 1); keyed(m, 'Emission Strength', lambda f: .50 * sm((f - 2) / 6) * (.85 + .15 * math.sin(f * .5))); h.face(1, 'neutral', ramp=1)
    if E3: FC['shock'](h, 1, 1); rb.pose_add(h, 1, {'Head': (-6, 0, 0)}, ramp=1); rb.pose_add(h, 14, {'Head': (-8, 16, 6), 'Spine2': (5, 9, 0)}, ramp=10); cam = cam_new(26); zcam(cam, lambda u: (.66 - .10 * sm(u), .34 - .34 * u, 1.10 + .03 * u), lambda u: (.02, .0, .955), .007, [(3, .02), (15, .018)], roll=lambda u: 12 - 22 * sm(u))
    else: hu.act(h, 1, ramp=1, BrowDown=.45, EyeSquint=.25, MouthPress=.3); hu.act(h, 14, ramp=6, BrowDown=.25, BrowOuterUp=.2, MouthSmile=.2); hu.look(h, 1, 0, 0, 1); hu.look(h, 8, .35, .0); rb.pose_add(h, 1, {'Head': (-13, 0, 0), 'Spine2': (3, 0, 0)}, ramp=1); rb.pose_add(h, 12, {'Head': (-12, 0, 9)}, ramp=9); cam = cam_new(27); zcam(cam, lambda u: (.66 - .12 * sm(u), -.30 + .30 * sm(u), 1.13 + .02 * u), lambda u: (.02 - .04 * u, 0.0, .955 + .02 * u), .003, roll=lambda u: -7 + 7 * sm(u))
    go(cam)

elif SHOT == 'E4':     # and the car spins
    winter(rot=(-55, 0, 30)); K = dict(s0=5.0, v0=14.0, a=6.0, y0=1.35, y1=1.85, turn=-330.0, f0=1); es = 24.0; rd = sghat(coll, s0=-50, s1=85, gap=(es, 4.0)); R = blue(); spin_car(R, rd, K); brake_lights(R); cam = cam_new(24); sp = lambda f: spin_path(f, K)
    for x in (HRA, HFA):
        for sd in (-1, 1): spray(cam, rear_pts(rd, sd, K, x=x, h=.10), 0, F - 1, per=2.0, vel=lambda f: rd.frame(8) @ Vector((5, 0, .5)), s0=.30, s1=1.9, life=22, alpha=.55, seed=int(4 + sd + x * 3), up=1.1, spread=1.0)
    flakes(lambda f: rd.p(12, 1, 2.5)); cam_on(cam, lambda u: rd.p(sp(fr(u) - 2)[0] - 4.6 + 1.0 * u, -.9 + 1.0 * u, 2.7 + .7 * sm(u)), lambda u: rd.p(sp(fr(u))[0] + .45, sp(fr(u))[1] * .92, .25), shake=.03, roll=lambda u: 7 - 13 * sm(u), hits=[(3, .05), (16, .04)]); go(cam)

elif SHOT == 'F1':     # "if it slides, remember"
    ride(v=11, s0=-6, span=(-45, 80)); cab(); h = driver(turn=lambda f: 4 * math.sin(f * .3)); belt(h); face_light(1.05); q2 = round(at(WT['yaad'])) - 2; h.face(1, 'worried', w=.6, ramp=1); hu.act(h, 2, ramp=2, BrowInnerUp=.8, EyeWide=.5, JawOpen=.16); hu.act(h, q2 + 2, ramp=4, BrowDown=.35, BrowOuterUpLeft=.8, EyeWide=.35, JawOpen=.20, MouthSmile=.15); hu.look(h, 1, .35, -.05, 1); hu.look(h, 8, 0, 0)
    rb.pose_add(h, 1, {'Head': (-4, 0, 16)}, ramp=1); rb.pose_add(h, 8, {'Head': (-6, 0, 0)}, ramp=6); rb.pose_add(h, q2 + 3, {'Head': (-13, 7, -3), 'Spine2': (6, 0, 0)}, ramp=7); cam = cam_new(42); zcam(cam, lambda u: (.50 - .20 * sm(u), -.12 + .10 * u, 1.08 + .03 * sm(u)), lambda u: (-.20, 0.0, 1.08), .003, [(q2, .008)], roll=lambda u: 7 - 9 * sm(u)); go(cam)

elif SHOT == 'F2':     # foot off the accelerator
    k_ = round(at(WT['chhodo'])); pr = lambda f: .88 * (1 - sm((f - k_ + 12) / 14)); of = lambda f: .085 * sm((f - k_ + 1) / 9); fc = foot_set(press_a=pr, glow_a=lambda f: .35 + 1.4 * sm((f - k_ + 10) / 12)); right_foot(coll, F, lambda f: on(fc, 'acc', f, off=of(f), dp=6 * sm(of(f) / .07)), knee=lambda f: (0.17 - .05 * (1 - pr(f)), -0.02, 0.56 + .05 * (1 - pr(f)))); lamp('gg', (0.74, YA - .06, 0.10), lambda f: .4 + .8 * sm((f - k_ + 10) / 12), (0.08, 1.0, 0.25)); C.area('cl', (0.44, -0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.62, 0.0, 0.14)); cam = cam_new(26)
    wall_off()
    zcam(cam, lambda u: (0.40 + .20 * sm(u), -0.50 + .08 * u, 0.29 - .11 * sm(u)), lambda u: (0.580 + .03 * sm(u), 0.0, 0.160 + .005 * u), 0.003, roll=lambda u: 8 - 10 * sm(u)); cam.data.clip_start = .002; go(cam)

elif SHOT == 'F3':     # do NOT stamp on the brake: the foot jerks towards it... and pulls back
    k_ = round(at(WT['mat'])); fc = foot_set(glow_b=lambda f: .5 + 1.7 * (.5 + .5 * math.sin(f * .55 - 1.2))); gap = lambda f: .115 - .085 * pb(f, 5, 3.0, .10) + .004 * math.sin(f * 1.9) * (f < k_) + .125 * sm((f - k_) / 6); hv = lambda f: on(fc, 'brk', 0, off=gap(f), dp=-9 + 5 * sm((f - k_) / 6), yaw=0)
    right_foot(coll, F, hv, knee=lambda f: (0.02, 0.06, 0.80 + .05 * sm((f - k_) / 6))); lamp('gl', (0.80, YB, 0.10), lambda f: .5 + .8 * (.5 + .5 * math.sin(f * .55 - 1.2)), (1.0, 0.06, 0.02)); C.area('cl', (0.48, 0.40, 0.46), 0.14, 3.4, color=(1, 0.95, 0.88), target=(0.66, 0.09, 0.14)); cam = cam_new(20); zcam(cam, lambda u: (0.62 - 0.12 * sm(u), 0.425, 0.130 + 0.10 * sm(u)), lambda u: (0.590 - 0.045 * sm(u), 0.08, 0.170 + .030 * u), 0.004, [(8, .022), (k_ + 1, .012)], roll=lambda u: -8 + 10 * u); cam.data.clip_start = .002; go(cam)

elif SHOT == 'F5':     # steer where you want to go: the slide dies out, the car follows the green line
    winter(rot=SUN_B); rd = sghat(coll, s0=-50, s1=110); R = blue(); v = 14 / 30; S = lambda f: 6 + v * f; q = lambda f: 1 - sm((f + 2) / 21); V_ = lambda f: 1.40 - 1.4 * q(f) ** 1.5; Y = lambda f: math.radians(34 * q(f)); slide_car(R, rd, S, V_, Y, roll=lambda f: 1.4 * q(f), front=1.0, rear=.7, steer=lambda f: math.radians(-30 * q(f))); m = emit_mat('gp', (.02, 1.0, .20), 2.6); n = 60; V = []
    for i in range(n + 1): u = i / n; c_ = S(0) + 1.0 + 44 * u; vv = lerp(.3, 1.40, sm(u * 3.2)); V.append([tuple(rd.p(c_, vv + d, .013)) for d in (-.16, .16)])
    grid_mesh('gp', V, [m], coll, sub=0); cam = cam_new(25)
    for sd in (-1, 1): spray(cam, lambda f, sd=sd: cpt(rd, S(f), V_(f), Y(f), (HRA, sd * HYW, .07)), -6, 16, per=1.7, vel=lambda f: rd.frame(S(f)) @ Vector((8, 0, .4)), seed=30 + sd)
    flakes(lambda f: rd.p(S(f) + 3, 0, 2.5), n=380); cam_on(cam, lambda u: rd.p(S(fr(u)) - 5.8 + .6 * u, .1 + .9 * sm(u), 2.5 + .5 * u), lambda u: rd.p(S(fr(u)) + 4.2, 0.9, .1), shake=.018, roll=lambda u: -7 + 7 * sm(u)); go(cam)

elif SHOT == 'G1':     # even the 3-crore Maybach...
    winter(rot=SUN_F); rd = sghat(coll, s0=-55, s1=105); G = gls_car(coll); v = 15 / 30; GS = lambda f: 2.0 + v * f; drive_road(G, rd, F, GS, lambda f: 1.00); gls_driver(G); cam = cam_new(26); flakes(lambda f: rd.p(GS(f) + 4, .5, 2.4), n=420)
    for sd in (-1, 1): spray(cam, lambda f, sd=sd: cpt(rd, GS(f), 1.00, 0, (-1.75, sd * .85, .07)), -8, F, per=.8, vel=lambda f: rd.frame(GS(f)) @ Vector((6, 0, .5)), alpha=.26, seed=30 + sd)
    k = track_keys({0.0: (1.05, 2.20, .52), .42: (3.45, 2.30, .62), 1.0: (5.0, .85, .82)}); t = track_keys({0.0: (1.68, .3, .56), .42: (1.75, .1, .78), 1.0: (2.0, 0.0, .93)}); q = lambda u: sm(u) * .6 + u * .4; cam_on(cam, lambda u: cpt(rd, GS(fr(u)), 1.00, 0, k(q(u))), lambda u: cpt(rd, GS(fr(u)), 1.00, 0, t(q(u))), shake=.010, roll=lambda u: -7 + 7 * sm(u)); go(cam)

elif SHOT == 'G2':     # ...is a toy on ice: it waltzes across the road
    winter(rot=(-52, 0, 20)); rd = sghat(coll, s0=-50, s1=85, gap=(22, 4)); G = gls_car(coll); gls_lights(13.0); S = lambda f: 4 + .36 * f; Y = lambda f: math.radians(40 + 13.5 * f); vv = lambda f: .55 + .35 * math.sin(f * .15); slide_car(G, rd, S, vv, Y, roll=lambda f: -2.2, steer=lambda f: .35); cam = cam_new(26)
    for x in (-1.65, 1.7):
        for sd in (-1, 1): spray(cam, lambda f, x=x, sd=sd: cpt(rd, S(f), vv(f), Y(f), (x, sd * .85, .10)), -10, F, per=1.8, vel=lambda f: rd.frame(8) @ Vector((4, 0, .5)), s0=.30, s1=1.8, life=20, alpha=.50, seed=int(4 + sd + x * 3), up=1.0, spread=1.0)
    flakes(lambda f: rd.p(9, 1, 3.5)); cam_on(cam, lambda u: rd.p(S(fr(u)) - 4.9, -.6 + .4 * u, 5.3 + .8 * u), lambda u: rd.p(S(fr(u)) + .5, .65, .4), shake=.016, roll=lambda u: -9 + 18 * u); go(cam)

elif SHOT == 'H1':     # New Year in the mountains: the cars climb into the snow
    winter(rot=(-58, 0, -30)); rd = Road(gr=.10); sghat(coll, rd, s0=-30, s1=150); G = gls_car(coll); R = blue(); v = 9 / 30; GS, RS = (lambda f: 46 - v * f), (lambda f: 56 - v * f); up = lambda D, S, vv: drive_road(D, rd, F, S, lambda f: vv, yaw=lambda f: math.pi); up(G, GS, -1.75); up(R, RS, -1.75); flakes(lambda f: rd.p(30, 9, 5), size=(30, 30, 14), n=900, r=(.012, .030))
    cam = cam_new(27); cam_on(cam, lambda u: rd.p(27.0 + 1.5 * u, 10.5 + 4.5 * sm(u), 4.6 + 3.8 * sm(u)), lambda u: rd.p(41.5 - 3 * u, .4, .6 + .8 * u), shake=.02, roll=lambda u: 6 - 7 * u); go(cam)

elif SHOT in ('H2', 'H3'):     # YES or NO? / leans in: "if you go..."
    ride(v=9, s0=2, span=(-45, 80)); cab(); h = driver(turn=lambda f: 3 * math.sin(f * .25)); belt(h); face_light(1.05); hu.look(h, 1, 0, 0, 1); h.face(1, 'neutral', ramp=1)
    if SHOT == 'H2':
        fy, fn_ = round(at(WT['yes'])), round(at(WT['no'])); hu.act(h, 1, ramp=1, BrowOuterUp=.7, BrowInnerUp=.7, EyeWide=.4, MouthSmile=.25, JawOpen=.10); hu.act(h, fy + 3, ramp=3, BrowOuterUpLeft=1.0, BrowInnerUp=.5, EyeWide=.5, MouthSmile=.45, JawOpen=.14); hu.act(h, fn_ + 2, ramp=3, BrowOuterUp=1.0, BrowInnerUp=1.0, EyeWide=.9, MouthSmile=.10, JawOpen=.30)
        rb.pose_add(h, 1, {'Head': (-6, 0, 0)}, ramp=1); rb.pose_add(h, fy + 4, {'Head': (-9, 9, -3), 'Spine2': (4, 0, 0)}, ramp=5); rb.pose_add(h, fn_ + 3, {'Head': (-10, -9, 3), 'Spine2': (6, 0, 0)}, ramp=6); cam = cam_new(42); zcam(cam, lambda u: (.40 - .10 * sm(u), .055 - .035 * u, 1.115 - .01 * u), lambda u: (-.20, 0.0, 1.085), .003, [(fy + 1, .007), (fn_ + 1, .009)], roll=lambda u: 6 - 9 * sm(u))
    else:
        hu.act(h, 1, ramp=1, BrowOuterUp=.3, BrowDown=.2, EyeSquint=.3, JawOpen=.08); hu.act(h, 9, ramp=5, BrowDown=.55, EyeWide=.35, EyeSquint=.2, JawOpen=.16, MouthPress=.2); rb.pose_add(h, 1, {'Head': (-8, 0, 0)}, ramp=1); rb.pose_add(h, 12, {'Head': (-16, 6, -4), 'Spine2': (10, 0, 0), 'Spine1': (5, 0, 0)}, ramp=11); cam = cam_new(46); zcam(cam, lambda u: (.46 - .08 * sm(u), -.10 + .08 * u, 1.05 + .02 * u), lambda u: (-.17, 0.0, 1.075), .002, roll=lambda u: -6 + 7 * sm(u))
    go(cam)
