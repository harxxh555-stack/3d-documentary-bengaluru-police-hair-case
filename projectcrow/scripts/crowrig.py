"""Rigged crow (Sketchfab 'Crow' by alexanders823, CC-BY 4.0): retimed source action + additive neck/head/jaw + beak-held props.
Heading: yaw 0 = facing -Y.  Origin = between the feet.  Metres (body about 0.48 m long)."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion, Euler
GLB = '/home/user/projectcrow/assets/crow/d5a9b0df.glb'
SRC = {}
B = lambda k: [b for b in SRC['bones'] if k in b][0]


def _fcs(act):
    try:
        return list(act.layers[0].strips[0].channelbags[0].fcurves)
    except Exception:
        return list(act.fcurves)


def load():
    if SRC:
        return
    before = set(bpy.data.objects); ab = set(bpy.data.actions)
    f0, f1 = bpy.context.scene.frame_start, bpy.context.scene.frame_end
    bpy.ops.import_scene.gltf(filepath=GLB)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = f0, f1
    new = [o for o in bpy.data.objects if o not in before]
    ico = [o for o in new if o.name.startswith('Icosphere')]
    for o in ico:
        new.remove(o); bpy.data.objects.remove(o)
    arm = [o for o in new if o.type == 'ARMATURE'][0]; me = [o for o in new if o.type == 'MESH'][0]
    act = [a for a in bpy.data.actions if a not in ab][0]
    cur = {}
    for fc in _fcs(act):
        cur[(fc.data_path, fc.array_index)] = fc
    bpy.context.view_layer.update()
    SRC.update(arm=arm, me=me, objs=new, cur=cur, act=act, fs=act.frame_range[1] / 252.48, bones=[b.name for b in arm.data.bones], arm_mw=arm.matrix_world.copy(), me_mw=me.matrix_world.copy())
    m = me.data.materials[0]; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); nd, ln = m.node_tree.nodes, m.node_tree.links
    dif = p.inputs['Base Color'].links[0].from_node if p.inputs['Base Color'].links else None
    # feathers: near-black with a blue-violet sheen; legs/beak keep their texture
    if dif is not None:
        src = p.inputs['Base Color'].links[0].from_socket
        gm = nd.new('ShaderNodeHueSaturation'); gm.inputs['Saturation'].default_value = 0.9; gm.inputs['Value'].default_value = 0.30
        ln.new(src, gm.inputs['Color']); ln.new(gm.outputs[0], p.inputs['Base Color'])
    for l in list(p.inputs['Metallic'].links) + list(p.inputs['Roughness'].links):
        m.node_tree.links.remove(l)
    p.inputs['Metallic'].default_value = 0.0; p.inputs['Roughness'].default_value = 0.56; p.inputs['Specular IOR Level'].default_value = 0.42
    p.inputs['Sheen Weight'].default_value = 0.10; p.inputs['Sheen Tint'].default_value = (0.25, 0.35, 0.95, 1); p.inputs['Sheen Roughness'].default_value = 0.35
    for n in nd:
        if n.type == 'NORMAL_MAP':
            n.inputs['Strength'].default_value = 1.6
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    for f in me.data.polygons:
        f.use_smooth = True
    # reference measurements at source frame 0
    arm.animation_data.action = act
    sc = bpy.context.scene; sc.frame_set(0); print('SRCSCALE', round(SRC['fs'], 3)); dg = bpy.context.evaluated_depsgraph_get(); e = me.evaluated_get(dg)
    P = [e.matrix_world @ v.co for v in e.data.vertices]
    zm = min(v.z for v in P); ft = [v for v in P if v.z < zm + 1.2]
    SRC['foot'] = Vector((sum(v.x for v in ft) / len(ft), sum(v.y for v in ft) / len(ft), zm))
    tip = min(P, key=lambda v: v.y); SRC['tip'] = tip.copy()
    hb = arm.pose.bones[B('Head_05')]; SRC['tip_l'] = (arm.matrix_world @ hb.matrix).inverted() @ tip
    arm.animation_data.action = None
    for o in new:
        o.hide_render = True; o.hide_viewport = True


def cyc(f, a, b):
    """loop source frames a..b"""
    return a + (f % (b - a))


class Crow:
    def __init__(self, name, coll, subdiv=1):
        load(); self.name = name
        self.root = bpy.data.objects.new(name, None); coll.objects.link(self.root)
        self.arm = SRC['arm'].copy(); self.arm.name = name + '_arm'; coll.objects.link(self.arm); self.arm.animation_data_clear()
        self.me = SRC['me'].copy(); self.me.name = name + '_me'; coll.objects.link(self.me)
        for o in (self.arm, self.me):
            o.hide_render = False; o.hide_viewport = False
        for md in self.me.modifiers:
            if md.type == 'ARMATURE':
                md.object = self.arm
        if subdiv:
            sd = self.me.modifiers.new('sd', 'SUBSURF'); sd.levels = 0; sd.render_levels = subdiv
        S = Matrix.Scale(0.01, 4) @ Matrix.Translation(-SRC['foot'])
        self.S = S
        self.arm.parent = self.root; self.arm.matrix_parent_inverse = Matrix(); self.arm.matrix_basis = S @ SRC['arm_mw']
        if SRC['me'].parent is SRC['arm']:
            self.me.parent = self.arm; self.me.matrix_parent_inverse = SRC['me'].matrix_parent_inverse.copy(); self.me.matrix_basis = SRC['me'].matrix_basis.copy()
        else:
            self.me.parent = self.root; self.me.matrix_parent_inverse = Matrix(); self.me.matrix_basis = S @ SRC['me_mw']
        self.root.rotation_mode = 'QUATERNION'

    def animate(self, F, src, adds=None, step=1):
        """src(f)->source frame; adds={'Neck_04': fn(f)->Euler degrees tuple, ...} post-multiplied in bone space."""
        arm = self.arm; adds = adds or {}; adds = {B(k): v for k, v in adds.items()}
        import collections
        paths = collections.defaultdict(dict)
        for (dp, i), fc in SRC['cur'].items():
            paths[dp][i] = fc
        ad = arm.animation_data_create(); act = bpy.data.actions.new(self.name + '_act'); ad.action = act
        fr = list(range(1, F + 1, step))
        if fr[-1] != F:
            fr.append(F)
        out = {}
        for dp, d in paths.items():
            bn = dp.split('"')[1]
            isrot = dp.endswith('rotation_quaternion'); val = [[d[i].evaluate(src(f) * SRC['fs']) for i in sorted(d)] for f in fr]
            if isrot and bn in adds:
                val = [list(Quaternion(v).normalized() @ Euler([math.radians(a) for a in adds[bn](f)]).to_quaternion()) for v, f in zip(val, fr)]
            for k, i in enumerate(sorted(d)):
                out[(dp, i)] = [v[k] for v in val]
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        for bn, fn in adds.items():                              # bones with no source curve
            dp = 'pose.bones["%s"].rotation_quaternion' % bn
            if (dp, 0) not in out:
                q = [Euler([math.radians(a) for a in fn(f)]).to_quaternion() for f in fr]
                for i in range(4):
                    out[(dp, i)] = [x[i] for x in q]
        pb0 = arm.pose.bones[0]; pb0.keyframe_insert('location', frame=1)   # creates slot/layer
        try:
            bag = act.layers[0].strips[0].channelbags[0]; fcs = bag.fcurves
        except Exception:
            fcs = act.fcurves
        for (dp, i), vs in out.items():
            fc = fcs.find(dp, index=i) or fcs.new(dp, index=i)
            n0 = len(fc.keyframe_points)
            fc.keyframe_points.add(len(fr) - n0) if len(fr) > n0 else None
            co = [c for f, v in zip(fr, vs) for c in (f, v)]
            fc.keyframe_points.foreach_set('co', co)
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
            fc.update()

    def place(self, loc, yaw=0.0, pitch=0.0, roll=0.0, f=None):
        self.root.location = loc
        self.root.rotation_quaternion = (Euler((0, 0, math.radians(yaw))).to_quaternion() @ Euler((math.radians(pitch), math.radians(roll), 0)).to_quaternion())
        if f is not None:
            self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_quaternion', frame=f)

    def tip(self, f):
        bpy.context.scene.frame_set(f)
        hb = self.arm.pose.bones[B('Head_05')]
        return self.arm.matrix_world @ hb.matrix @ SRC['tip_l']

    def headp(self, f):
        bpy.context.scene.frame_set(f); hb = self.arm.pose.bones[B('Head_05')]
        return self.arm.matrix_world @ hb.matrix.translation

    def beak_empty(self, coll, F, back=0.012, f0=1):
        """Empty that follows the beak tip (keyed; axes: -Y = beak direction)."""
        e = bpy.data.objects.new(self.name + '_beak', None); coll.objects.link(e); e.rotation_mode = 'QUATERNION'; last = None
        for f in range(f0, F + 1):
            bpy.context.scene.frame_set(f); hb = self.arm.pose.bones[B('Head_05')]; M = self.arm.matrix_world @ hb.matrix
            t = M @ SRC['tip_l']; d = (t - M.translation).normalized(); up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else (self.root.matrix_world.to_3x3() @ Vector((0, -1, 0)))
            y = -d; x = y.cross(up).normalized(); z = x.cross(y)
            q = Matrix((x, y, z)).transposed().to_quaternion()
            if last is not None:
                q.make_compatible(last)
            last = q; e.location = t - d * back; e.rotation_quaternion = q
            e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)
        return e


# ---------------------------------------------------------------- pose helpers
def kf(pts):
    """piecewise smooth interpolation of [(frame, (x,y,z) or scalar), ...]"""
    pts = [(f, (v if isinstance(v, tuple) else (v,))) for f, v in pts]

    def fn(f):
        if f <= pts[0][0]:
            r = pts[0][1]
        elif f >= pts[-1][0]:
            r = pts[-1][1]
        else:
            for (a, u), (b, v) in zip(pts, pts[1:]):
                if a <= f <= b:
                    k = (f - a) / max(1e-6, b - a); k = k * k * (3 - 2 * k); r = tuple(x + (y - x) * k for x, y in zip(u, v)); break
        return r if len(r) > 1 else r[0]
    return fn


NK, HK, PK = 52.0, 30.0, 44.0            # degrees of neck / head bend and body lean at reach k = 1
_CAL = {}
LEAN = lambda k: PK * max(0.0, k - 0.25) / 0.75          # body lean starts after the neck has begun to bend


def _lean(k):
    return {'Pelvis_02': (0, 0, LEAN(k)), 'L Thigh': (0, 0, LEAN(k)), 'R Thigh': (0, 0, LEAN(k))}


def calib(coll):
    """tip position relative to the feet (yaw 0) for reach k in 0..1.6"""
    if not _CAL:
        c = Crow('cal', coll, subdiv=0); ks = [i * 0.1 for i in range(17)]
        ad = {'Neck_04': lambda f: (0, 0, NK * ks[f - 1]), 'Head_05': lambda f: (0, 0, HK * ks[f - 1])}
        for b in ('Pelvis_02', 'L Thigh', 'R Thigh'):
            ad[b] = (lambda b: lambda f: _lean(ks[f - 1])[b])(b)
        c.animate(len(ks), lambda f: 0, ad); c.place((0, 0, 0))
        _CAL['k'] = ks; _CAL['p'] = [c.tip(i + 1).copy() for i in range(len(ks))]; ft = []
        for i in range(len(ks)):
            bpy.context.scene.frame_set(i + 1); ft.append((c.arm.matrix_world @ c.arm.pose.bones[B('L Foot')].matrix.translation).copy())
        print('CAL', [(round(k, 1), [round(x, 3) for x in p]) for k, p in zip(_CAL['k'], _CAL['p'])]); print('FEET', [[round(x, 3) for x in p] for p in ft[::4]])
        for o in (c.arm, c.me, c.root):
            bpy.data.objects.remove(o)
    return _CAL


def reach(coll, target, feet_z, yaw):
    """k and root xy so the beak tip lands on target when the crow stands at height feet_z with this yaw."""
    c = calib(coll); dz = target[2] - feet_z; ks, ps = c['k'], c['p']; best = None
    for i in range(len(ks) - 1):
        a, b = ps[i].z, ps[i + 1].z
        if min(a, b) <= dz <= max(a, b) and a != b:
            u = (dz - a) / (b - a); best = (ks[i] + u * 0.1, ps[i].lerp(ps[i + 1], u)); break
    if best is None:
        j = min(range(len(ks)), key=lambda i: abs(ps[i].z - dz)); best = (ks[j], ps[j]); print('REACH LIMIT', dz, ps[j].z)
    k, p = best; q = Euler((0, 0, math.radians(yaw))).to_matrix() @ Vector((p.x, p.y, 0))
    return k, Vector((target[0] - q.x, target[1] - q.y, feet_z))


def bend(k, neck=None, head=None, jaw=None):
    """adds dict from reach curve k(f); neck/head curves are (tilt, turn, nod) in degrees and are summed."""
    z = lambda f: (0, 0, 0); neck = neck or z; head = head or z
    turn = lambda f: neck(f)[1] + head(f)[1]; tilt = lambda f: neck(f)[0] + head(f)[0]
    # measured axes: pure yaw = 0.80x - 0.63y, pure roll = 0.42x + 0.98y
    d = {'Neck_04': lambda f: (0.40 * turn(f), -0.31 * turn(f), NK * k(f) + neck(f)[2]), 'Head_05': lambda f: (0.45 * turn(f) + 0.42 * tilt(f), -0.35 * turn(f) + 0.98 * tilt(f), HK * k(f) + head(f)[2])}
    for b in ('Pelvis_02', 'L Thigh', 'R Thigh'):
        d[b] = (lambda b: lambda f: _lean(k(f))[b])(b)
    if jaw:
        d['Queue de cheval 1_06'] = lambda f: (0, 0, jaw(f))
    return d
