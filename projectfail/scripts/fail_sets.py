"""PAHAAD PAR BRAKE FAIL: mountain (ghat) road with a drop, handbrake, gear lever, ignition key, cut-aways.
Road runs along a path s (metres): straight, then a bend to the RIGHT round a rock spur.  Left (+v) = valley, right (-v) = hill.
It falls GR metres per metre.  Nothing in projectpedal is modified; its libraries are only imported."""
import sys, os
sys.path.insert(0, '/home/user/projectpedal/scripts')
from pedal_sets import *
from mathutils import noise as mnoise, Quaternion
P = '/home/user/projectfail'; OUT = P + '/renders/frames'; AS = P + '/assets/'
GR = 0.13; PHM = '/home/user/assets_src/polyhaven/models/'


class Road:
    """centre line: straight up to s=bend, arc of radius R turning right by ang degrees, straight again"""
    def __init__(self, bend=34.0, R=26.0, ang=95.0, gr=GR):
        self.b, self.R, self.a, self.g = bend, R, math.radians(ang), gr; self.e = bend + R * self.a

    def th(self, s):
        return 0.0 if s <= self.b else -min(self.a, (s - self.b) / self.R)

    def c(self, s):
        """centre point on the ground"""
        if s <= self.b:
            x, y = s, 0.0
        else:
            q = min(self.a, (s - self.b) / self.R); x, y = self.b + self.R * math.sin(q), -self.R + self.R * math.cos(q)
            if s > self.e:
                d = s - self.e; x += d * math.cos(-self.a); y += d * math.sin(-self.a)
        return Vector((x, y, -self.g * s))

    def p(self, s, v=0.0, h=0.0):
        t = self.th(s); return self.c(s) + Vector((-math.sin(t) * v, math.cos(t) * v, h))

    def frame(self, s, yaw=0.0, pitch=0.0, roll=0.0):
        """orientation lying on the road surface, heading yaw (radians) relative to the road direction"""
        t = self.th(s); up = Vector((self.g * math.cos(t), self.g * math.sin(t), 1)).normalized(); f = Vector((math.cos(t + yaw), math.sin(t + yaw), 0)); f = (f - up * f.dot(up)).normalized(); l = up.cross(f)
        return Matrix((f, l, up)).transposed() @ Euler((roll, pitch, 0)).to_matrix()


def fbm(x, y, z=0.0, o=4):
    return mnoise.fractal(Vector((x, y, z)), 1.0, 2.0, o, noise_basis='PERLIN_ORIGINAL')


def prof(v, s, R):
    """ground height relative to the road at lateral distance v"""
    K = ((-60, 62), (-44, 47), (-30, 33), (-21, 23.5), (-15, 16.5), (-12.2, 12.0), (-11.0, 9.0), (-10.0, 4.0), (-9.2, 0.8), (-7.8, -0.02), (-4.4, -0.20), (-3.7, -0.07), (3.7, -0.07), (5.3, -0.16), (6.3, -1.6), (8.0, -5.5), (13, -13), (24, -29), (45, -58), (90, -110), (150, -165))
    for (a, za), (b, zb) in zip(K, K[1:]):
        if v <= b:
            return lerp(za, zb, max(0, (v - a) / (b - a)))
    return K[-1][1]


def haze(m, k=1100.0, col=(0.36, 0.58, 0.95), e=0.80):
    """aerial perspective: fade to the sky colour with distance"""
    nd, ln = m.node_tree.nodes, m.node_tree.links; out = [n for n in nd if n.type == 'OUTPUT_MATERIAL'][0]; src = out.inputs[0].links[0].from_socket; cd = nd.new('ShaderNodeCameraData'); a = nd.new('ShaderNodeMath'); a.operation = 'DIVIDE'; a.inputs[1].default_value = -k; ln.new(cd.outputs['View Distance'], a.inputs[0]); b = nd.new('ShaderNodeMath'); b.operation = 'EXPONENT'; ln.new(a.outputs[0], b.inputs[0]); mx = nd.new('ShaderNodeMixShader'); em = nd.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = e
    ln.new(b.outputs[0], mx.inputs[0]); ln.new(em.outputs[0], mx.inputs[1]); ln.new(src, mx.inputs[2]); ln.new(mx.outputs[0], out.inputs[0]); return m


def ground_mat(name='gh_ground', sc=0.13, gsc=0.10, steep=0.50, hz=1900.0, far=False):
    """rock on the steep parts, grass where it is flatter"""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]; tc = nd.new('ShaderNodeTexCoord')

    def tex(slug, scale, kind, cs):
        mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; ln.new(tc.outputs['Object'], mp.inputs[0]); n = nd.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(coal_lib.PH + 'textures/%s/%s_%s.jpg' % (slug, slug, kind), check_existing=True); n.image.colorspace_settings.name = cs; n.projection = 'BOX'; n.projection_blend = 0.4; ln.new(mp.outputs[0], n.inputs[0]); return n

    def tint(sock, c):
        q = nd.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; ln.new(sock, q.inputs[6]); q.inputs[7].default_value = (*c, 1); return q.outputs[2]
    r = tint(tex('rock_face_03', sc, 'diff', 'sRGB').outputs[0], (1.02, 0.90, 0.76)); g = tint(tex('aerial_grass_rock', gsc, 'diff', 'sRGB').outputs[0], (0.62, 1.20, 0.30)); ge = nd.new('ShaderNodeNewGeometry'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(ge.outputs['Normal'], sx.inputs[0]); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 0.35 if not far else 0.012; ns.inputs['Detail'].default_value = 6; ln.new(tc.outputs['Object'], ns.inputs[0])
    ad = nd.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.55; ln.new(ns.outputs[0], ad.inputs[0]); ln.new(sx.outputs[2], ad.inputs[2]); mr = nd.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = steep + 0.18; mr.inputs[2].default_value = steep + 0.36; ln.new(ad.outputs[0], mr.inputs[0]); mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ln.new(mr.outputs[0], mx.inputs[0]); ln.new(r, mx.inputs[6]); ln.new(g, mx.inputs[7]); ln.new(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.92; p.inputs['Specular IOR Level'].default_value = 0.2
    if far:                                                      # forested hills: tree crowns as a cell pattern (colour + bump), lighter clearings
        vo = nd.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 0.115; vo.inputs['Randomness'].default_value = 1.0; wn = nd.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 0.05; wn.inputs['Detail'].default_value = 4; ln.new(tc.outputs['Object'], wn.inputs[0]); wa = nd.new('ShaderNodeMix'); wa.data_type = 'RGBA'; wa.blend_type = 'LINEAR_LIGHT'; wa.inputs[0].default_value = 14.0; wa.clamp_factor = False; ln.new(tc.outputs['Object'], wa.inputs[6]); ln.new(wn.outputs[1], wa.inputs[7]); ln.new(wa.outputs[2], vo.inputs['Vector'])
        cr = nd.new('ShaderNodeValToRGB'); e_ = cr.color_ramp.elements; e_[0].position = 0.05; e_[0].color = (0.085, 0.175, 0.030, 1); e_[1].position = 0.75; e_[1].color = (0.006, 0.022, 0.006, 1); ln.new(vo.outputs['Distance'], cr.inputs[0]); hv = nd.new('ShaderNodeHueSaturation'); sc_ = nd.new('ShaderNodeSeparateColor'); ln.new(vo.outputs['Color'], sc_.inputs[0]); hm = nd.new('ShaderNodeMapRange'); hm.inputs[3].default_value = 0.462; hm.inputs[4].default_value = 0.525; ln.new(sc_.outputs[0], hm.inputs[0]); ln.new(hm.outputs[0], hv.inputs['Hue']); vm = nd.new('ShaderNodeMapRange'); vm.inputs[3].default_value = 0.50; vm.inputs[4].default_value = 1.45; ln.new(sc_.outputs[1], vm.inputs[0]); bn = nd.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = 0.016; bn.inputs['Detail'].default_value = 7; bn.inputs['Roughness'].default_value = 0.62; ln.new(tc.outputs['Object'], bn.inputs[0]); bm_ = nd.new('ShaderNodeMapRange'); bm_.interpolation_type = 'SMOOTHSTEP'; bm_.inputs[1].default_value = 0.34; bm_.inputs[2].default_value = 0.66; bm_.inputs[3].default_value = 0.38; bm_.inputs[4].default_value = 1.25; ln.new(bn.outputs[0], bm_.inputs[0]); mv = nd.new('ShaderNodeMath'); mv.operation = 'MULTIPLY'; ln.new(vm.outputs[0], mv.inputs[0]); ln.new(bm_.outputs[0], mv.inputs[1]); ln.new(mv.outputs[0], hv.inputs['Value']); hv.inputs['Saturation'].default_value = 0.92; ln.new(cr.outputs[0], hv.inputs['Color']); nl = nd.new('ShaderNodeTexNoise'); nl.inputs['Scale'].default_value = 0.0065; nl.inputs['Detail'].default_value = 5; ln.new(tc.outputs['Object'], nl.inputs[0]); mk = nd.new('ShaderNodeMapRange'); mk.interpolation_type = 'SMOOTHSTEP'; mk.inputs[1].default_value = 0.56; mk.inputs[2].default_value = 0.66; ln.new(nl.outputs[0], mk.inputs[0])
        mm = nd.new('ShaderNodeMix'); mm.data_type = 'RGBA'; ln.new(mk.outputs[0], mm.inputs[0]); ln.new(hv.outputs[0], mm.inputs[6]); ln.new(tint(tex('aerial_grass_rock', gsc, 'diff', 'sRGB').outputs[0], (0.55, 0.95, 0.28)), mm.inputs[7]); ln.new(mm.outputs[2], mx.inputs[7]); bp = nd.new('ShaderNodeBump'); bp.invert = True; bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 6.0; v2 = nd.new('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value = 0.40; v2.inputs['Randomness'].default_value = 1.0; ln.new(wa.outputs[2], v2.inputs['Vector']); hs = nd.new('ShaderNodeMath'); hs.operation = 'MULTIPLY_ADD'; hs.inputs[1].default_value = 0.42; ln.new(v2.outputs['Distance'], hs.inputs[0]); ln.new(vo.outputs['Distance'], hs.inputs[2]); ln.new(hs.outputs[0], bp.inputs['Height']); f2 = nd.new('ShaderNodeMapRange'); f2.inputs[1].default_value = 0.0; f2.inputs[2].default_value = 0.75; f2.inputs[3].default_value = 1.30; f2.inputs[4].default_value = 0.42; ln.new(v2.outputs['Distance'], f2.inputs[0]); m3 = nd.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; ln.new(mv.outputs[0], m3.inputs[0]); ln.new(f2.outputs[0], m3.inputs[1]); ln.new(m3.outputs[0], hv.inputs['Value']); ln.new(bp.outputs[0], p.inputs['Normal'])
    if not far:
        d = tex('rock_face_03', sc, 'disp', 'Non-Color'); bp = nd.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.35; ln.new(d.outputs[0], bp.inputs['Height']); ln.new(bp.outputs[0], p.inputs['Normal'])
    return haze(m, hz)


def stripe_mat():
    """black / yellow painted guard stone, chipped"""
    m = C.mat('gh_guard', (0.85, 0.55, 0.03), rough=0.65); nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED'][0]; tc = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Object'], sx.inputs[0]); a = nd.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 1.0; a.inputs[2].default_value = 100.0; ln.new(sx.outputs[0], a.inputs[0]); f = nd.new('ShaderNodeMath'); f.operation = 'PINGPONG'; f.inputs[1].default_value = 0.42; ln.new(a.outputs[0], f.inputs[0]); g = nd.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = 0.21; ln.new(f.outputs[0], g.inputs[0])
    mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0.90, 0.56, 0.02, 1); mx.inputs[7].default_value = (0.018, 0.018, 0.02, 1); ln.new(g.outputs[0], mx.inputs[0]); ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 9; ns.inputs['Detail'].default_value = 8; ln.new(tc.outputs['Object'], ns.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.60; mr.inputs[2].default_value = 0.66; ln.new(ns.outputs[0], mr.inputs[0]); m2 = nd.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.inputs[7].default_value = (0.42, 0.40, 0.37, 1); ln.new(mr.outputs[0], m2.inputs[0]); ln.new(mx.outputs[2], m2.inputs[6]); ln.new(m2.outputs[2], p.inputs['Base Color']); return m


def strip(coll, rd, name, s0, s1, v0, v1, h, m, ds=0.8):
    n = max(2, int((s1 - s0) / ds)); V = [[tuple(rd.p(s0 + (s1 - s0) * i / n, v, h)) for v in (v0, v1)] for i in range(n + 1)]; return grid_mesh(name, V, [m], coll, sub=0)


def far_range(coll, rd, seed=3):
    """valley floor and layered green mountains out to the horizon"""
    c = rd.p(20, 0); rows = []; NR, NA = 84, 300
    for i in range(NR):
        r = 95 * (3200 / 95) ** (i / (NR - 1)); row = []
        for j in range(NA + 1):
            a = 2 * math.pi * (j % NA) / NA; x, y = r * math.cos(a), r * math.sin(a); k = sm((r - 200) / 1100); big = fbm(x / 760 + seed, y / 760, 1.7, 2); rid = max(0.0, 1 - 1.55 * abs(big)); det = 1 - abs(fbm(x / 210, y / 210, 5.5, 3)) * 1.6; h = -175 + 26 * fbm(x / 190, y / 190, 4.0, 3) + k * (30 + 300 * rid ** 1.35 + 62 * det * rid)
            if y < 0:                                         # behind the hill: keep it high enough to close the view
                h += 110 * sm(-y / max(r, 1) * 1.4) * sm((r - 100) / 220)
            row.append((c.x + x, c.y + y, c.z + h))
        rows.append(row)
    return grid_mesh('gh_far', rows, [ground_mat('gh_farm', sc=0.010, gsc=0.0070, steep=0.40, hz=3000.0, far=True)], coll, sub=1)


_SRC = {}; BB = {}; LEAF = dict(tree_small_02=(0.75, 1.25, 0.55), island_tree_02=(0.70, 1.20, 0.50), shrub_03=(0.65, 1.15, 0.45), shrub_04=(0.60, 1.15, 0.45), mountainside=(1.75, 1.50, 1.25), namaqualand_cliff_02=(1.0, 0.92, 0.82))
def recolor(m, c):
    if m is None or not m.use_nodes or m.name.endswith('_tn'):
        return
    m.name += '_tn'; nd, ln = m.node_tree.nodes, m.node_tree.links; p = [n for n in nd if n.type == 'BSDF_PRINCIPLED']
    if p and p[0].inputs['Base Color'].is_linked:
        l = p[0].inputs['Base Color'].links[0]; s = l.from_socket; x = nd.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*c, 1); ln.new(s, x.inputs[6]); ln.new(x.outputs[2], p[0].inputs['Base Color'])


def cliff(slug, coll, rd, s, vf, zb, w, h, mir=1, yaw=0.0, lean=-0.08):
    """scan with its face at lateral position vf (towards the valley), foot at height zb, w long, h high"""
    if slug not in _SRC:
        inst(slug, coll, Matrix.Translation((0, 0, -999)))
    lo, hi = BB[slug]; d = hi - lo; sx, sz = w / d.x, h / d.z; sy = (sx + sz) / 2 * 0.9; t = rd.th(s) + math.pi + yaw
    L = Matrix.Diagonal((sx * mir, sy, sz, 1)) @ Matrix.Translation((-(lo.x + hi.x) / 2, -lo.y, -lo.z)); return inst(slug, coll, Matrix.Translation(rd.p(s, vf, zb)) @ Euler((lean, 0, t)).to_matrix().to_4x4() @ L)


def inst(slug, coll, M):
    """linked copy of a Poly Haven model with world matrix M"""
    if slug not in _SRC:
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PHM + '%s/%s.gltf' % (slug, slug)); c = bpy.data.collections.new('src_' + slug)
        for o in [o for o in bpy.data.objects if o not in b]:
            for k in list(o.users_collection):
                k.objects.unlink(o)
            c.objects.link(o)
        _SRC[slug] = c
        if slug in LEAF:
            for o in c.objects:
                for sl in o.material_slots:
                    recolor(sl.material, LEAF[slug])
        bpy.context.view_layer.update(); q = [o.matrix_world @ Vector(k) for o in c.objects if o.type == 'MESH' for k in o.bound_box]; BB[slug] = (Vector([min(v[i] for v in q) for i in range(3)]), Vector([max(v[i] for v in q) for i in range(3)]))
    e = bpy.data.objects.new('i_' + slug, None); coll.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = _SRC[slug]; e.matrix_world = M; return e


def put(slug, coll, p, yaw=0.0, sc=1.0, tilt=(0, 0)):
    return inst(slug, coll, Matrix.Translation(p) @ Euler((tilt[0], tilt[1], yaw)).to_matrix().to_4x4() @ Matrix.Diagonal((*((sc,) * 3 if not isinstance(sc, tuple) else sc), 1)))


def ghat(coll, rd=None, s0=-70.0, s1=130.0, seed=5, trees=True, far=True, gap=None, cliffs=True):
    """the whole set.  gap=(s, half length): guard stones missing there"""
    rd = rd or Road(); rn = random.Random(seed)
    ss = sorted(set(np.arange(s0, s1 + 0.01, 1.0)) | set(np.arange(s0 - 130, s0, 5.0)) | set(np.arange(s1, s1 + 90, 5.0))); vv = [-58, -50, -42, -35, -29, -24, -20, -17, -14.5, -13.2, -12.2, -11.5, -11.0, -10.5, -10.0, -9.6, -9.2, -8.6, -7.8, -7.0, -6.2, -5.6, -5.0, -4.7, -4.4, -4.0, -3.7, 0, 3.7, 4.3, 4.9, 5.3, 5.7, 6.1, 6.6, 7.2, 8, 9, 10.2, 11.6, 13.2, 15, 17.5, 20.5, 24, 28.5, 34, 41, 50, 62, 78, 98, 122, 150]; V = []
    for s in ss:
        row = []
        for v in vv:
            q = v
            if v < -(rd.R - 3) and rd.b - 6 < s < rd.e + 6:
                q = -(rd.R - 3) - 0.02 * (-(rd.R - 3) - v)          # inside of the bend: do not fold over the centre
            a = min(1.0, max(0, (abs(v) - 4.9) / 5.0)); w = rd.p(s, q); n1 = fbm(w.x / 9, w.y / 9, seed) * 2.6 + fbm(w.x / 2.6, w.y / 2.6, seed + 7) * 0.75; k = min(1.0, abs(v) / 22) * 1.6; row.append((w.x + fbm(w.x / 5, w.y / 5, 3.3) * 0.9 * a, w.y + fbm(w.x / 5, w.y / 5, 8.1) * 0.9 * a, w.z + prof(v, s, rd.R) + n1 * a * (0.55 + k)))
        V.append(row)
    grid_mesh('gh_land', V, [ground_mat()], coll, sub=1)
    asp = coal_lib.pbr('gh_asp', 'asphalt_02', scale=0.32, tint=(0.86, 0.86, 0.90), bump=0.35); ye = C.mat('gh_ye', (0.90, 0.62, 0.05), rough=0.6); wh = C.mat('gh_wh', (0.80, 0.80, 0.78), rough=0.6); gv = coal_lib.pbr('gh_gv', 'gravel_stones', scale=0.7, tint=(1.05, 0.90, 0.72), bump=0.8)
    strip(coll, rd, 'gh_road', s0, s1, -3.7, 3.7, 0.0, asp); strip(coll, rd, 'gh_sh', s0, s1, 3.7, 5.25, -0.012, gv); strip(coll, rd, 'gh_sh2', s0, s1, -4.5, -3.7, -0.03, gv)
    [strip(coll, rd, 'gh_el', s0, s1, v - 0.06, v + 0.06, 0.006, wh) for v in (-3.42, 3.42)]; [strip(coll, rd, 'gh_cl', s0, s1, v - 0.055, v + 0.055, 0.006, ye) for v in (-0.13, 0.13)]
    gm = stripe_mat(); s = s0 + 1
    while s < s1 - 2:                                                # guard stones on the valley side
        if not (gap and abs(s - gap[0]) < gap[1]):
            o = C.box('gh_guard', (1.68, 0.40, 0.78), (0, 0, 0), gm, coll, bevel=0.035); M = rd.frame(s, rn.uniform(-0.03, 0.03), rn.uniform(-0.02, 0.02), rn.uniform(-0.03, 0.03)).to_4x4(); M.translation = rd.p(s, 4.75 + rn.uniform(-0.04, 0.04), 0.33); o.matrix_world = M
        s += 2.75
    if cliffs:                                                       # rock wall behind the scans: no dark gaps between them
        V = [[tuple(rd.p(s, -6.55 - 0.16 * h + 0.7 * fbm(s / 3.1, h / 2.6, 2.2) + 0.35 * fbm(s / 0.9, h / 0.8, 6.2), h)) for h in np.arange(-1.2, 10.4, 0.55)] for s in np.arange(s0, s1 + 0.01, 0.9)]; wm = coal_lib.pbr('gh_wallm', 'rock_face_03', scale=0.22, tint=(1.02, 0.88, 0.72), bump=1.0); wp = [n for n in wm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; wm.node_tree.links.new(wp.inputs['Base Color'].links[0].from_socket, wp.inputs['Emission Color']); wp.inputs['Emission Strength'].default_value = 0.42; grid_mesh('gh_wall', V, [haze(wm, 1900.0)], coll, sub=1)          # own fill light: hollows stay rock-coloured, never black
    if cliffs:                                                       # scanned rock along the cut face (front of the scan = -Y -> must face the valley)
        s = s0 + 3; k = 0
        while s < s1:
            bend = rd.b - 1 < s < rd.e + 1; w = rn.uniform(8.2, 10.5) * (0.62 if bend else 1); slug = 'namaqualand_cliff_02' if k % 3 == 1 and not bend else 'mountainside'
            cliff(slug, coll, rd, s + w / 2, -5.9 + rn.uniform(-0.35, 0.3), -0.5, w * (1.16 if slug == 'mountainside' else 1.45), rn.uniform(8.2, 11.0), rn.choice((-1, 1)), rn.uniform(-0.05, 0.05)); s += w * (1.25 if slug != 'mountainside' else 1); k += 1
        for i in range(46):                                          # fallen rocks at the foot
            s = rn.uniform(s0, s1); put(rn.choice(('boulder_01', 'boulder_01', 'rock_face_02')), coll, rd.p(s, -rn.uniform(4.75, 5.6), -0.12), rn.uniform(0, 6.3), rn.uniform(0.18, 0.55), (rn.uniform(-.5, .5), rn.uniform(-.5, .5)))
    if trees:
        def zt(s, v):
            return rd.p(s, v, prof(v, s, rd.R) - 0.25)
        for i in range(150):
            s = rn.uniform(s0, s1); u = rn.uniform(12.5, 32)
            if rd.b - 4 < s < rd.e + 4:
                u = rn.uniform(12.5, 19)
            put(rn.choice(('tree_small_02', 'island_tree_02')), coll, zt(s, -u), rn.uniform(0, 6.3), rn.uniform(0.9, 1.7))
        for i in range(190):
            s = rn.uniform(s0, s1); v = 6.6 + 30 * rn.random() ** 1.5; put(rn.choice(('tree_small_02', 'island_tree_02')), coll, zt(s, v) + Vector((0, 0, -0.4)), rn.uniform(0, 6.3), rn.uniform(0.8, 1.5))
        for i in range(240):                                         # shrubs on both edges
            s = rn.uniform(s0, s1); side = rn.random() < 0.6; v = rn.uniform(5.35, 6.4) if side else -rn.uniform(4.7, 5.9); put(rn.choice(('shrub_03', 'shrub_04')), coll, rd.p(s, v, prof(v, s, rd.R) + 0.02), rn.uniform(0, 6.3), rn.uniform(0.9, 2.2))
    if far:
        far_range(coll, rd)
    return rd


def day_m(st=0.85, sun=4.2, rot=(-50, 0, -28), sky=100):
    kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky', strength=st, rot=sky); c = bpy.context.scene.collection; l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = 0.02; l.color = (1.0, 0.92, 0.80); o = bpy.data.objects.new('sun', l); c.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]; return o


def pose(D, rd, f, s, v, yaw=0.0, pitch=0.0, roll=0.0, bob=0.0, last={}):
    """key the car on the road: s along, v across, yaw relative to the road direction"""
    r = D['root']; r.rotation_mode = 'QUATERNION'; q = rd.frame(s, yaw).to_quaternion(); l = last.get(r.name)
    if l is not None and l.dot(q) < 0:
        q.negate()
    last[r.name] = q.copy(); r.location = rd.p(s, v); r.rotation_quaternion = q; r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_quaternion', frame=f); su = D['susp']; su.rotation_euler = (roll, -pitch, 0); su.location = (0, 0, bob); su.keyframe_insert('rotation_euler', frame=f); su.keyframe_insert('location', frame=f)


def wheels(D, f, front, rear, steer=0.0):
    """rolling angle of the front and rear pair, steering of the front pair (radians)"""
    for i, w in enumerate(D['wheels']):
        w.rotation_mode = 'ZYX' if False else 'XYZ'; w.rotation_euler = (0, front if i < 2 else rear, steer if i < 2 else 0); w.keyframe_insert('rotation_euler', frame=f)
    for i, h in enumerate(D.get('hubs', [])[:2]):              # calipers steer but do not spin
        h.rotation_euler = (0, 0, steer); h.keyframe_insert('rotation_euler', frame=f)


def drive_road(D, rd, F, S, V=lambda f: 1.85, yaw=None, pitch=lambda f: 0.0, roll=lambda f: 0.0, steer=lambda f: 0.0, rear=1.0):
    a = 0.0; ps = S(-1)
    for f in range(-1, F + 3):
        s = S(f); a += (s - ps) / D['r']; ps = s; y = yaw(f) if yaw else math.atan2(V(f + 1) - V(f - 1), max(0.05, S(f + 1) - S(f - 1))); pose(D, rd, f, s, V(f), y, math.radians(pitch(f)), math.radians(roll(f)), 0.014 * math.sin(f * 1.7) * min(1, abs(S(f + 1) - s) * 4)); wheels(D, f, a, a * rear, steer(f))
    lin(D['root']); lin(D['susp']); [lin(w) for w in D['wheels']]
