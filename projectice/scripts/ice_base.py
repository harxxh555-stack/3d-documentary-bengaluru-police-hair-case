"""glue: Part 2 / Part 3 tools (read only) with this reel's edit list + the snowed-in mountain road with black ice"""
import sys, os
S_ = '/home/user/projectice/scripts'
for p in ('/home/user/projectfail/scripts', '/home/user/projecttyre/scripts', S_): sys.path.insert(0, p)
import ice_edl; sys.modules['fail_edl'] = ice_edl
if '--' not in sys.argv: sys.argv.append('--')
if not any(a.startswith('out=') for a in sys.argv): sys.argv.append('out=/home/user/projectice/renders/frames')
import fail_base as FB, fail_sets as FS
from fail_base import *
import tyre_sets; from tyre_sets import *
from ice_edl import AT, WT
PI_ = '/home/user/projectice'; s.view_settings.exposure = float(A.get('exp', -.05))
_gn = FB.grab_new
def grab_new(fn):
    e = _gn(fn)
    for c in bpy.data.collections:
        if c.name.startswith('src_'):
            for o in c.all_objects:
                if o.parent is e: o.parent = None
    return e
FB.grab_new = grab_new
SNOWC = (.80, .86, .95)


# ---------------------------------------------------------------- snow on everything that looks up
def _n(nd, t, **k):
    n = nd.new(t)
    for a, b in k.items(): setattr(n, a, b)
    return n


def math_(nd, ln, op, a, b=None, c=None, clamp=False):
    n = nd.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if hasattr(x, 'links'): ln.new(x, n.inputs[i])
        else: n.inputs[i].default_value = x
    return n.outputs[0]


def smap(nd, ln, x, a, b, c=0.0, d=1.0):
    n = nd.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; ln.new(x, n.inputs[0])
    for i, v in zip((1, 2, 3, 4), (a, b, c, d)): n.inputs[i].default_value = v
    return n.outputs[0]


def snowify(m, lo=.35, hi=.62, amp=.45, sc=1.2, col=SNOWC, both=False, mx_=1.0):
    """white where the surface faces up (broken by noise), under whatever haze the material already has"""
    if m is None or not m.use_nodes or m.name.endswith('_sn') or m.get('sn'): return m
    m['sn'] = 1; nd, ln = m.node_tree.nodes, m.node_tree.links; ps = [n for n in nd if n.type == 'BSDF_PRINCIPLED']
    if not ps: return m
    p = ps[0]; g = nd.new('ShaderNodeNewGeometry'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(g.outputs['Normal'], sx.inputs[0]); z = sx.outputs[2]
    if both: z = math_(nd, ln, 'ABSOLUTE', z)
    tc = nd.new('ShaderNodeTexCoord'); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = sc; ns.inputs['Detail'].default_value = 5; ln.new(tc.outputs['Object'], ns.inputs[0]); q = math_(nd, ln, 'MULTIPLY_ADD', math_(nd, ln, 'SUBTRACT', ns.outputs[0], .5), amp * 2, z); k = math_(nd, ln, 'MULTIPLY', smap(nd, ln, q, lo, hi), mx_)
    for nm, w in (('Base Color', (*col, 1)), ('Emission Color', (*col, 1))):
        i = p.inputs[nm]
        if nm == 'Emission Color' and not i.is_linked: continue
        mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ln.new(k, mx.inputs[0]); mx.inputs[7].default_value = w
        if i.is_linked: ln.new(i.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = tuple(i.default_value)
        ln.new(mx.outputs[2], i)
    return m


def cold(m, sat=.28, val=.80):
    """winter rock: the warm stone loses its orange"""
    if m is None or not m.use_nodes or m.get('cd'): return
    m['cd'] = 1; nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED']
    for nm in ('Base Color', 'Emission Color'):
        if p and p[0].inputs[nm].is_linked:
            k = p[0].inputs[nm].links[0].from_socket; h = nd.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; ln.new(k, h.inputs['Color']); ln.new(h.outputs[0], p[0].inputs[nm])


def snow_mat(name='sn_bank', sc=.55, col=(.84, .89, .96), bump=.5, dist=.05):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]; tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sc,) * 3; ln.new(tc.outputs['Object'], mp.inputs[0]); T = {}
    for k, cs in (('diff', 'sRGB'), ('disp', 'Non-Color')):
        t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(coal_lib.PH + 'textures/snow_02/snow_02_%s.jpg' % k, check_existing=True); t.image.colorspace_settings.name = cs; t.projection = 'BOX'; t.projection_blend = .4; ln.new(mp.outputs[0], t.inputs[0]); T[k] = t
    mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = .35; mx.inputs[6].default_value = (*col, 1); ln.new(T['diff'].outputs[0], mx.inputs[7]); ln.new(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .75; p.inputs['Specular IOR Level'].default_value = .25
    gn = nd.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 60; gn.inputs['Detail'].default_value = 3; ln.new(tc.outputs['Object'], gn.inputs[0]); h = math_(nd, ln, 'MULTIPLY_ADD', gn.outputs[0], .10, T['disp'].outputs[0]); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = dist; ln.new(h, bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal']); m['sn'] = 1; return m


def road_mat(name='ice_road', ice=1.0, snow=1.0, dry=False, asp=(.34, .36, .42)):
    """asphalt under a clear film of ice: black, wet-looking, mirror smooth; snow between the wheel tracks.  UV = (metres along, metres across)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]; uv = nd.new('ShaderNodeTexCoord').outputs['UV']; sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(uv, sx.inputs[0]); v = math_(nd, ln, 'ABSOLUTE', sx.outputs[1]); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.32,) * 3; ln.new(uv, mp.inputs[0]); T = {}
    for k, cs in (('diff', 'sRGB'), ('disp', 'Non-Color')):
        t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(coal_lib.PH + 'textures/asphalt_02/asphalt_02_%s.jpg' % k, check_existing=True); t.image.colorspace_settings.name = cs; ln.new(mp.outputs[0], t.inputs[0]); T[k] = t
    a = nd.new('ShaderNodeMix'); a.data_type = 'RGBA'; a.blend_type = 'MULTIPLY'; a.inputs[0].default_value = 1; ln.new(T['diff'].outputs[0], a.inputs[6]); a.inputs[7].default_value = (*(asp if not dry else (.95, .93, .92)), 1)
    st = nd.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (.35, 1.0, 1); ln.new(uv, st.inputs[0]); n1 = nd.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.2; n1.inputs['Detail'].default_value = 8; n1.inputs['Roughness'].default_value = .62; ln.new(st.outputs[0], n1.inputs[0])
    # snow left by the tyres: ridge at the centre line, a thin one between the tracks, full cover towards the banks
    edge = smap(nd, ln, v, 2.75, 3.75, 0, .85); mid = smap(nd, ln, v, .10, .62, .34, 0); w = math_(nd, ln, 'ABSOLUTE', math_(nd, ln, 'SUBTRACT', v, 1.82)); lane = smap(nd, ln, w, .05, .55, .22, 0); f = math_(nd, ln, 'MAXIMUM', math_(nd, ln, 'MAXIMUM', edge, mid), lane); k = smap(nd, ln, math_(nd, ln, 'ADD', f, n1.outputs[0]), .70, .86, 0, snow)
    c = nd.new('ShaderNodeMix'); c.data_type = 'RGBA'; ln.new(k, c.inputs[0]); ln.new(a.outputs[2], c.inputs[6]); c.inputs[7].default_value = (.80, .85, .93, 1); ln.new(c.outputs[2], p.inputs['Base Color'])
    if dry: p.inputs['Roughness'].default_value = .85; p.inputs['Specular IOR Level'].default_value = .25; bs_ = .6
    else:
        n2 = nd.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.1; n2.inputs['Detail'].default_value = 5; ln.new(uv, n2.inputs[0]); r = smap(nd, ln, n2.outputs[0], .40, .66, .045, .20); rr = nd.new('ShaderNodeMix'); ln.new(k, rr.inputs[0]); ln.new(r, rr.inputs[2]); rr.inputs[3].default_value = .8; ln.new(rr.outputs[0], p.inputs['Roughness']); p.inputs['IOR'].default_value = 1.5; p.inputs['Specular IOR Level'].default_value = .75; bs_ = .055
    h = math_(nd, ln, 'MULTIPLY_ADD', k, 2.2 if not dry else 1.0, T['disp'].outputs[0]); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bs_; bp.inputs['Distance'].default_value = .02; ln.new(h, bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal']); m['sn'] = 1; return m


def strip_uv(name, rd, s0, s1, v0, v1, h, m, ds=.8, nv=1):
    n = max(2, int((s1 - s0) / ds)); bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); G = [[bm.verts.new(rd.p(s0 + (s1 - s0) * i / n, v0 + (v1 - v0) * j / nv, h)) for j in range(nv + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(nv):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); f = bm.faces.new([G[a][b] for a, b in q]); f.smooth = True
            for lp, (a, b) in zip(f.loops, q): lp[L].uv = (s0 + (s1 - s0) * a / n, v0 + (v1 - v0) * b / nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if me.polygons[0].normal.z < 0: me.flip_normals()
    me.materials.append(m); o = bpy.data.objects.new(name, me); coll.objects.link(o); return o


# ---------------------------------------------------------------- deodars
def fir_src(k):
    """a conifer 9 m tall: whorls of drooping, saw-toothed branches; registered as an instance source"""
    nm = 'fir%d' % k
    if nm in FS._SRC: return nm
    r = random.Random(40 + k); c = bpy.data.collections.new('src_' + nm); g = C.mat('fir_g', (.030, .085, .040), rough=.8); b = C.mat('fir_b', (.075, .045, .028), rough=.9); snowify(g, .52, .84, .34, 1.6, both=True, mx_=.90); H = 9.0; bm = bmesh.new()
    lv = [34, 30, 32][k]
    for i in range(lv):
        u = i / (lv - 1); z = .9 + (H - 1.0) * u ** .92; R = (2.15 * (1 - u) ** .80 + .10) * r.uniform(.88, 1.1); nb = max(5, int(11 - 5 * u)); a0 = r.uniform(0, 6.28)
        for j in range(nb):
            a = a0 + 6.283 * j / nb + r.uniform(-.2, .2); L = R * r.uniform(.78, 1.12); w = .20 * L + .10; dr = r.uniform(.30, .52) * (1 - .5 * u); d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0)); N = 7; zj = z + r.uniform(-.17, .17) * (1 - u * .6); Pc = []; Pl = []; Pr = []
            for q in range(N + 1):
                x = q / N; c0 = d * (L * x) + Vector((0, 0, zj + .16 * L * math.sin(x * 2.2) - dr * L * x * x)); ww = w * math.sin(math.pi * min(1, x * .82 + .16)) * (1.0 if q % 2 else .52); Pc.append(bm.verts.new(c0 + Vector((0, 0, .06 * (1 - x))))); Pl.append(bm.verts.new(c0 + t * ww - Vector((0, 0, .32 * ww)) + d * .10 * (q % 2))); Pr.append(bm.verts.new(c0 - t * ww - Vector((0, 0, .32 * ww)) + d * .10 * (q % 2)))
            for q in range(N): bm.faces.new((Pc[q], Pc[q + 1], Pl[q + 1], Pl[q])); bm.faces.new((Pc[q], Pr[q], Pr[q + 1], Pc[q + 1]))
    core = bmesh.ops.create_cone(bm, segments=11, radius1=.95, radius2=.03, depth=H - 1.2, matrix=Matrix.Translation((0, 0, .9 + (H - 1.2) / 2)))
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(g); o = bpy.data.objects.new(nm, me); c.objects.link(o); bpy.ops.mesh.primitive_cone_add(vertices=9, radius1=.17, radius2=.015, depth=H - .3, location=(0, 0, (H - .3) / 2)); t = bpy.context.object
    for q in list(t.users_collection): q.objects.unlink(t)
    t.data.materials.append(b); c.objects.link(t); FS._SRC[nm] = c; FS.BB[nm] = (Vector((-2, -2, 0)), Vector((2, 2, H))); return nm


_put = FS.put; _r = random.Random(9)
def put_snow(slug, coll_, p, yaw=0.0, sc=1.0, tilt=(0, 0)):
    if slug in ('tree_small_02', 'island_tree_02'):
        return _put(fir_src(_r.randrange(3)), coll_, p, yaw, sc * _r.uniform(.55, 1.05) if not isinstance(sc, tuple) else sc, tilt)
    if slug.startswith('shrub') and _r.random() < .55: return None
    return _put(slug, coll_, p, yaw, sc, tilt)


def sghat(coll_, rd=None, s0=-70.0, s1=130.0, far=True, bank=True, ice=1.0, road=True, **k):
    """Part 2's mountain road in deep winter"""
    FS.put = put_snow; rd = FS.ghat(coll_, rd, s0=s0, s1=s1, far=far, **k); FS.put = _put
    for o in [o for o in bpy.data.objects if o.name.startswith(('gh_road', 'gh_sh', 'gh_el', 'gh_cl'))]: bpy.data.objects.remove(o, do_unlink=True)
    M = bpy.data.materials
    for nm in ('gh_ground', 'gh_wallm'): cold(M.get(nm))
    snowify(M['gh_ground'], .30, .55, .35, .22); snowify(M.get('gh_guard'), .60, .80, .15, 3.0); snowify(M.get('gh_wallm'), .15, .45, .5, .7)
    if 'gh_farm' in M: snowify(M['gh_farm'], .38, .86, .50, .010, col=(.74, .82, .95))
    for sl, c in FS._SRC.items():
        for o in c.objects:
            if sl in ('mountainside', 'namaqualand_cliff_02', 'boulder_01', 'rock_face_02'): [cold(q.material) for q in o.material_slots]
            for q in o.material_slots: snowify(q.material, *((.18, .50, .45, .8) if sl in ('mountainside', 'namaqualand_cliff_02') else (.35, .6, .3, 2.0)), both=sl.startswith('shrub'))
    sm_ = snow_mat(); L_ = s1 - s0
    if road: strip_uv('ic_road', rd, s0, s1, -4.6, 4.6, 0.0, road_mat(), nv=6)
    if bank:
        for sd in (-1, 1):                                  # ploughed snow along both edges
            V = []; W_ = (3.25, 3.42, 3.60, 3.80, 4.02, 4.25, 4.45, 4.70, 5.0, 5.35, 5.8, 6.4) if sd < 0 else (3.25, 3.42, 3.58, 3.74, 3.92, 4.10, 4.30, 4.55, 4.9, 5.3, 5.8, 6.3); Hh = (-.02, .03, .13, .27, .38, .44, .45, .46, .50, .56, .60, .55) if sd < 0 else (-.02, .025, .09, .18, .26, .29, .27, .22, .16, .10, .0, -1.1)
            for i in range(int(L_ / .35) + 1):
                q = s0 + i * .35; row = []
                for v, h in zip(W_, Hh): w = rd.p(q, sd * v); n = fbm(w.x / 1.7, w.y / 1.7, 3.0 * sd) * .55 + fbm(w.x / .45, w.y / .45, 9.0) * .22; row.append(tuple(rd.p(q, sd * (v + .30 * fbm(q / 2.3, sd * 5, 1.0) * (v < 4)), h * (1 + n) + (.03 * n if h > .02 else 0))))
                V.append(row)
            grid_mesh('ic_bank', V, [sm_], coll_, sub=1)
    return rd


FB.ghat = lambda coll_, s0=-70, s1=130, **k: sghat(coll_, s0=s0, s1=s1, **k)      # every "ride" now passes the snowed-in road


def winter(st=.80, sun=4.6, rot=(-58, 0, 48), col=(1.0, .90, .76), sky=100):
    o = day_m(st, sun, rot, sky); o.data.color = col; o.data.angle = .03; return o


def flakes(c, size=(14, 14, 7), n=520, v=(0, 0, -1.6), r=(.007, .016), seed=2, carry=None):
    """falling snow: one mesh of little octahedra moving as a block (+ carry(f) = extra offset, e.g. the car's own speed)"""
    rr = random.Random(seed); bm = bmesh.new()
    for i in range(n): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(*r), matrix=Matrix.Translation([rr.uniform(-a / 2, a / 2) for a in size]) @ Matrix.Rotation(i, 4, 'X'))
    me = bpy.data.meshes.new('flk'); bm.to_mesh(me); bm.free(); me.materials.append(emit_mat('flk', (.86, .92, 1.0), .95)); o = bpy.data.objects.new('flk', me); coll.objects.link(o); o.visible_shadow = False
    for f in range(-1, F + 3):
        o.location = Vector(c(f) if callable(c) else c) + Vector(v) * f / 30 + (Vector(carry(f)) if carry else Vector()); o.keyframe_insert('location', frame=f)
    lin(o)
    def clear():
        import bmesh as bm_; co = [(s.frame_set(f), s.camera.matrix_world.translation - o.matrix_world.translation)[1].copy() for f in range(0, F + 2, 1)]; b_ = bm_.new(); b_.from_mesh(o.data); b_.verts.ensure_lookup_table(); C_ = np.array(co); X = np.array([v.co[:] for v in b_.verts]); D_ = np.full(len(X), 99.0)
        for q in C_: D_ = np.minimum(D_, np.linalg.norm(X - q, axis=1))
        bm_.ops.delete(b_, geom=[v for v, d in zip(b_.verts, D_) if d < 1.5], context='VERTS'); b_.to_mesh(o.data); b_.free()
    POST.append(clear); return o


SPR = lambda: smoke_mat('spr', (.96, .98, 1.0), (.72, .82, .97), 1.35)
def spray(cam, pos, f0, f1, **k):
    """powder snow thrown up by a sliding tyre"""
    d = dict(per=2.0, s0=.18, s1=1.1, life=17, alpha=.50, up=.9, spread=.8, mat=SPR()); d.update(k); smoke(cam, pos, f0, f1, **d)


def slide_car(D, rd, S, V, Y, roll=lambda f: 0.0, pitch=lambda f: 0.0, front=0.0, rear=0.0, steer=lambda f: 0.0):
    """free slide: S, V, Y functions of the frame; front / rear = share of rolling (0 = wheels locked)"""
    a = 0.0
    for f in range(-1, F + 3):
        mv = rd.p(S(f + 1), V(f + 1)) - rd.p(S(f), V(f)); a += mv.dot(rd.frame(S(f), Y(f)) @ Vector((1, 0, 0))) / D['r']; pose(D, rd, f, S(f), V(f), Y(f), math.radians(pitch(f)), math.radians(roll(f)), 0.0); wheels(D, f, a * front, a * rear, steer(f))
    lin(D['root']); lin(D['susp']); [lin(w) for w in D['wheels']]


DAYX = dict(body=(0.010, 0.17, 0.95), e=1.05, a0=0.52, hot=2.2, gloss=1.0); SUN_B, SUN_F = (-56, 0, 48), (-57, 0, -66)
at = lambda t: (t - ST[SHOT]) * FPS + 1
def blue(**k):
    R = cool(solid(xray_car(coll, **dict(DAYX, **k)))); car_tyre(R, coll)
    for o in [o for o in coll.all_objects if '_mi' in o.name and o.type == 'MESH' and o.name.split('.')[0].endswith('_mi')]:      # the door mirrors hung in the air: closer, a little bigger, and on an arm
        sd = 1 if (sum((o.matrix_basis @ v.co).y for v in o.data.vertices) > 0) else -1; m_ = o.data.materials[0]
        a = tube(o.name + 'arm', [(.78, sd * .62, .90), (.74, sd * .82, .955), (.71, sd * .935, .995)], .045, m_, coll); a.parent = o.parent; a.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        o.location.y -= sd * .025
    return R


_rs = FB.render_shot
def render_shot(sc, cam, name, n, A_):
    """frame 1 opens its shutter on the pose (START), so the pose before the shot never ghosts into it; the others are centred"""
    sc.cycles.use_light_tree = SHOT in ('A3', 'A4', 'E2', 'F2', 'F3')
    if 'one' in A_ or 'probe' in A_:
        if A_.get('pq', '').startswith('0.0'): sc.render.motion_blur_position = 'START'
        return _rs(sc, cam, name, n, A_)
    import os, time
    sc.render.motion_blur_position = 'START'; _rs(sc, cam, name, 1, A_); sc.render.motion_blur_position = 'CENTER'; d = os.path.join(A_['out'], name)
    for f in range(2, n + 1):                              # file number = frame number
        p = os.path.join(d, '%04d.jpg' % f)
        if os.path.exists(p): continue
        if f == n: sc.render.motion_blur_position = 'END'      # no keys after the last frame: look back instead of ahead, so it is as blurred as the others
        t = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FR', f, round(time.time() - t, 1), flush=True)
FB.render_shot = render_shot
