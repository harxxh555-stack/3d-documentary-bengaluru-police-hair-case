"""glue: Part 2 / Part 3 tools (read only) with this reel's edit list, the foggy expressway and a render loop that keeps colour + distance for fogpass.py"""
import sys, os, time
S_ = '/home/user/projectfog/scripts'
for p in ('/home/user/projectfail/scripts', '/home/user/projecttyre/scripts', S_): sys.path.insert(0, p)
import fog_edl; sys.modules['fail_edl'] = fog_edl
if '--' not in sys.argv: sys.argv.append('--')
if not any(a.startswith('out=') for a in sys.argv): sys.argv.append('out=/home/user/projectfog/renders/raw')
import fail_base as FB
from fail_base import *
import tyre_sets; from tyre_sets import *
import fogpass
_gn = FB.grab_new
def grab_new(fn):
    e = _gn(fn)
    for c in bpy.data.collections:
        if c.name.startswith('src_'):
            for o in c.all_objects:
                if o.parent is e: o.parent = None
    return e
FB.grab_new = grab_new
PF = '/home/user/projectfog'; s.view_settings.exposure = float(A.get('exp', 0.15))
AMB = (0.092, 0.125, 0.180)                                              # dawn: dim, blue-grey
FOG = dict(sigma=0.0, near=0.25, amb=AMB, flow=lambda f: (0, 0, 0), patch=1.0, nscale=14.0, sky=.45); LG = []


def fogway(s0=-40, s1=70, **k):
    """the Part 3 expressway without the far hills (nothing is visible past 100 m)"""
    rd = hiway(coll, s0, s1, **k)
    for o in [o for o in bpy.data.objects if o.name.startswith('hw_far')]: bpy.data.objects.remove(o, do_unlink=True)
    return rd


def dawn(e=1.0, sigma=0.055, top=1.35, amb=AMB, **k):
    """light inside the fog: soft from everywhere, a little stronger from above"""
    w = bpy.data.worlds.new('dawn') if not s.world else s.world; s.world = w; w.use_nodes = True; nd, ln = w.node_tree.nodes, w.node_tree.links; nd.clear(); out = nd.new('ShaderNodeOutputWorld'); bg = nd.new('ShaderNodeBackground'); ln.new(bg.outputs[0], out.inputs[0]); tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sx.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.2; mr.inputs[2].default_value = 1.0; ln.new(sx.outputs[2], mr.inputs[0]); mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*[c * .75 for c in amb], 1); mx.inputs[7].default_value = (*[c * top * 1.25 for c in amb], 1); ln.new(mr.outputs[0], mx.inputs[0]); ln.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = e
    FOG.update(sigma=sigma, amb=amb, **k)


def fogride(v=16.0, s0=0.0, vv=0.0, yaw=lambda f: 0.0, S=None, span=(-25, 75), bob=0.004, e=1.0, off=(0, -.35, .42), **k):
    """the foggy road passes the parked cabin (floor 0.42 above the road, wheel at y 0).  S(f) = own distance function"""
    box = {}; dawn(e, **k); mv = grab_new(lambda: box.__setitem__('rd', fogway(s0 + span[0], s0 + span[1]))); rd = box['rd']; mv.rotation_mode = 'QUATERNION'; N = hu.noise(11, 2.4); S = S or (lambda f: s0 + v * f / 30); lq = None
    for f in range(-1, F + 3):
        M = (Matrix.Translation(rd.p(S(f), vv)) @ rd.frame(S(f), yaw(f), 0.006 * N(f), 0.010 * N(f + 40)).to_4x4() @ Matrix.Translation((off[0], off[1], off[2] + bob * N(f * 1.7)))).inverted(); l, q, _ = M.decompose()
        if lq is not None and lq.dot(q) < 0: q.negate()
        lq = q.copy(); mv.location = l; mv.rotation_quaternion = q; mv.keyframe_insert('location', frame=f); mv.keyframe_insert('rotation_quaternion', frame=f)
    lin(mv); FOG['flow'] = lambda f: (-S(f), 0, 0); box['mv'] = mv; box['S'] = S; return box


# ---------------------------------------------------------------- lamps: a lamp in the picture + a light on the road + its beam / halo in the fog
WARM = (1.0, .90, .74); COOL = (.90, .96, 1.0); AMBER = (1.0, .34, .02); REDL = (1.0, .035, .012)
def _spot(name, par, loc, tilt, size, blend, col, E, r=.05):
    l = bpy.data.lights.new(name, 'SPOT'); l.spot_size = math.radians(size); l.spot_blend = blend; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); coll.objects.link(o); o.parent = par; o.location = loc; o.rotation_euler = (0, math.radians(-90 + tilt), 0)
    for f in range(0, F + 2): l.energy = E(f); l.keyframe_insert('energy', frame=f)
    return o


def beam_on(par, loc, kind, I=lambda f: 1.0, col=COOL, yaw=0.0, tilt=0.0, k=1.0, light=True):
    """kind: high / low / fog"""
    e = new_empty('bm_' + kind, coll, loc); e.parent = par; e.rotation_euler = (0, math.radians(tilt), math.radians(yaw)); base = dict(high=900.0, low=560.0, fog=330.0, wide=300.0)[kind] * k; LG.append(dict(type='beam', kind=kind, e=e, I=lambda f: base * I(f), col=col))
    if light: t, sz, bl, w = dict(high=(.8, 46, 1.0, 3400), low=(9.0, 84, 1.0, 1400), fog=(9.0, 95, .8, 700), wide=(0, 80, 1, 1500))[kind]; _spot('sp_' + kind, e, (.45, 0, 0), t, sz, bl, col, lambda f: w * k * I(f))
    return e


def glow_on(par, loc, n, I=lambda f: 1.0, col=REDL, r=.05, k=1.0, light=0.0, name='glow'):
    e = new_empty('gl', coll, loc); e.parent = par; LG.append(dict(type='glow', kind=name, e=e, n=n, I=lambda f: 26.0 * k * I(f), col=col, r=r))
    if light:
        l = C.point('gp', (0, 0, 0), 0.0, color=col, radius=.05); l.parent = e; l.location = Vector(n) * .16 if n else (0, 0, 0)
        for f in range(0, F + 2): l.data.energy = light * I(f); l.data.keyframe_insert('energy', frame=f)
    return e


def readexr(p):
    """uncompressed multi-part scan-line exr written by blender (one part per pass) -> {channel: array}"""
    b = open(p, 'rb').read(); I = lambda j: int.from_bytes(b[j:j + 4], 'little'); assert I(4) & 0x1000; i = 8; parts = []
    while b[i] != 0:
        at_ = {}
        while b[i] != 0:
            q = b.index(b'\0', i); n = b[i:q].decode(); i = b.index(b'\0', q + 1) + 1; L = I(i); i += 4; at_[n] = b[i:i + L]; i += L
        i += 1; assert at_['compression'][0] == 0; v = at_['channels']; j = 0; ch = []
        while v[j] != 0: q = v.index(b'\0', j); ch.append((v[j:q].decode(), int.from_bytes(v[q + 1:q + 5], 'little'))); j = q + 17
        dw = np.frombuffer(at_['dataWindow'], '<i4'); parts.append((ch, int(dw[2] - dw[0] + 1), int(dw[3] - dw[1] + 1), int(dw[1])))
    i += 1 + 8 * sum(q[2] for q in parts); TY = {0: ('<u4', 4), 1: ('<f2', 2), 2: ('<f4', 4)}; out = {}; bufs = [np.zeros((H, W * sum(TY[t][1] for _, t in ch)), np.uint8) for ch, W, H, _ in parts]
    for _ in range(sum(q[2] for q in parts)):
        n, y, L = I(i), int.from_bytes(b[i + 4:i + 8], 'little', signed=True), I(i + 8); bufs[n][y - parts[n][3]] = np.frombuffer(b, np.uint8, L, i + 12); i += 12 + L
    for (ch, W, H, _), a in zip(parts, bufs):
        k = 0
        for n, t in ch: d, z = TY[t]; out[n] = np.ascontiguousarray(a[:, k:k + W * z]).view(d).astype(np.float32); k += W * z
    return out


def fog_render(sc, cam, name, n, args, **k):
    sc.render.use_sequencer = False; sc.camera = cam; vl = sc.view_layers[0]; vl.use_pass_mist = True; vl.use_pass_z = True; vl.use_pass_object_index = True; vl.pass_alpha_threshold = 0.0; [setattr(o, 'pass_index', 1) for o in bpy.data.objects if o.name.startswith(('xc',) if 'inside' in FOG else ('xc', 'gls')) and o.type in ('MESH', 'CURVE')]; vl.update_render_passes(); ms = sc.world.mist_settings; ms.start = 0; ms.depth = fogpass.MD; ms.falloff = 'LINEAR'; sc.cycles.use_light_tree = True; im = sc.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.exr_codec = 'NONE'; im.color_depth = '16'; sc.render.use_persistent_data = True
    probe = 'probe' in args; sc.cycles.samples = int(args.get('spp', 12))
    if probe: sc.render.resolution_percentage = int(100 * float(args.get('pres', .30))); sc.cycles.samples = 8
    d = args['out'] + '/' + ('probe_' if probe else '') + name; os.makedirs(d, exist_ok=True); fr_ = list(range(1, n + 1)); fr_ = [fr_[min(n - 1, int(n * float(q)))] for q in args.get('pq', '0.1,0.5,0.9').split(',')] if probe else fr_
    if 'one' in args: fr_ = [1]
    tmp = '/dev/shm/fog_%s_%d.exr' % (name, os.getpid()); rx, ry = sc.render.resolution_x, sc.render.resolution_y
    for i, f in enumerate(fr_):
        p = d + '/%04d.raw' % (i + 1 if probe else f)
        if os.path.exists(p): continue
        t0 = time.time(); sc.render.motion_blur_position = 'START' if f == 1 else 'CENTER'; sc.frame_set(f); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); e = readexr(tmp); os.remove(tmp); g = lambda q: [v for n_, v in e.items() if n_.endswith(q)][0]
        rgb = np.stack([g('Combined.' + c_) for c_ in 'RGB'], -1); mi = [v for n_, v in e.items() if 'Mist' in n_][0]; di = np.clip([v for n_, v in e.items() if 'Depth' in n_][0], 0, fogpass.MD); ix = [v for n_, v in e.items() if 'ndex' in n_][0] > .5; cm = cam.matrix_world; vf = cam.data.view_frame(scene=sc); tx, ty = max(abs(v.x / v.z) for v in vf), max(abs(v.y / v.z) for v in vf)
        lg = []
        for L in LG:
            M = L['e'].matrix_world; R3 = M.to_3x3().normalized(); q = dict(type=L['type'], kind=L['kind'], p=list(M.translation), I=float(L['I'](f)), col=list(L['col']))
            if L['type'] == 'beam': q['R'] = [list(r) for r in R3]
            else:
                q['r'] = L['r']
                if L['n']: q['n'] = list((R3 @ Vector(L['n'])).normalized())
            lg.append(q)
        fg = {a: (b(f) if callable(b) else b) for a, b in FOG.items()}; fogpass.pack(p, rgb, mi * fogpass.MD, di, ix, dict(cam=[list(r) for r in cm], tan=[tx, ty], fog=fg, lights=lg, f=f, view=[sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure])); print('FR', name, f, round(time.time() - t0, 1), flush=True)
    print('DONE', name)
FB.render_shot = fog_render
