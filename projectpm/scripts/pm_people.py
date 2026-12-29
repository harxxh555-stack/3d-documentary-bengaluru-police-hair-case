"""People + props for the PM car video (all Sketchfab CC-BY-4.0):
 attacker.glb  'Cs2 Terrorist' by Toast            (mixamo rig, T-pose)
 ak47.glb      'Ak47' by wburton                  (rigged viewmodel, baked to a static mesh here)
 pm.glb        'Narendra Modi - Prime Minister of INDIA' by bhagathartworks (mixamo rig, 'Modi Walking' clip)
Only used: PM walking to the car (intro). Attack scenes show the passenger as a generic suited figure from behind."""
import bpy, math, sys
from mathutils import Vector, Matrix
sys.path.insert(0, '/home/user/projectpm/scripts')
from pmlib import C, empty, emit_mat
P = '/home/user/projectpm/assets/people/'


def _imp(fn, coll):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=P + fn)
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.type == 'MESH' and o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o, do_unlink=True); new.remove(o)
    for o in new:
        for c_ in list(o.users_collection):
            c_.objects.unlink(o)
        coll.objects.link(o)
    return new


def _bounds(objs):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9,) * 3); mx = -mn
    for o in objs:
        if o.type != 'MESH':
            continue
        me = o.evaluated_get(dg).to_mesh()
        for v in me.vertices:
            w = o.matrix_world @ v.co; mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        o.evaluated_get(dg).to_mesh_clear()
    return mn, mx


def ak47(coll, name='ak'):
    """static AK-47: origin at the butt, muzzle along +X, top +Z, length 0.88 m"""
    new = _imp('ak47.glb', coll)
    arm = [o for o in new if o.type == 'ARMATURE'][0]
    arm.data.pose_position = 'REST'
    mesh = [o for o in new if o.type == 'MESH'][0]
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mesh.evaluated_get(dg))
    me.transform(mesh.matrix_world)
    # gun axis: muzzle -Z, top +Y  ->  muzzle +X, top +Z
    me.transform(Matrix(((0, 0, -1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    xs = [v.co.x for v in me.vertices]; L = max(xs) - min(xs)
    k = 0.88 / L
    me.transform(Matrix.Scale(k, 4))
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    me.transform(Matrix.Translation((-min(xs), -(min(ys) + max(ys)) / 2, -sorted(zs)[len(zs) // 2])))
    o = C.new_obj(name, me, coll)
    for x in new:
        bpy.data.objects.remove(x, do_unlink=True)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


class Rigged:
    """an imported mixamo character: root empty (place/yaw), armature, meshes"""
    def __init__(self, fn, coll, name, height=None, keep=None):
        new = _imp(fn, coll)
        self.name = name
        self.arm = [o for o in new if o.type == 'ARMATURE'][0]
        meshes = [o for o in new if o.type == 'MESH']
        if keep is not None:
            for o in list(meshes):
                if o.name.split('.')[0] not in keep:
                    new.remove(o); meshes.remove(o); bpy.data.objects.remove(o, do_unlink=True)
        self.meshes = meshes
        tops = [o for o in new if o.parent is None]
        self.root = empty(name + '_root', (0, 0, 0), coll)
        for t in tops:
            t.parent = self.root
        self.arm.animation_data_create()
        mn, mx = _bounds(self.meshes)
        if height:
            k = height / (mx.z - mn.z)
            self.root.scale = (k, k, k)
            self.root.location.z = -mn.z * k
        self.z0 = self.root.location.z
        self.k = self.root.scale.x

    def pb(self, key):
        for b in self.arm.pose.bones:
            if key in b.name:
                return b
        raise KeyError(key)

    def bone_world(self, key):
        b = self.pb(key); bpy.context.view_layer.update()
        return self.arm.matrix_world @ b.head

    def place(self, loc, yaw_deg):
        self.root.location = (loc[0], loc[1], self.z0 + (loc[2] if len(loc) > 2 else 0))
        self.root.rotation_euler = (0, 0, math.radians(yaw_deg))
        bpy.context.view_layer.update()


def attacker(coll, name, loc, yaw_deg=0, gun_coll=None, target=None):
    """masked gunman aiming an AK-47 along his facing direction (root yaw), or at target (x,y). Returns dict(rig, gun, muzzle)"""
    r = Rigged('attacker.glb', coll, name, height=1.80, keep={'Object_7', 'Object_8', 'Object_9', 'Object_10', 'Object_11'})
    if target is not None:
        r.place(loc, 0)
        h0 = r.bone_world('Hips'); t0 = r.bone_world('RightToeBase')
        a0 = math.atan2(t0.y - h0.y, t0.x - h0.x)
        yaw_deg = math.degrees(math.atan2(target[1] - loc[1], target[0] - loc[0]) - a0)
    r.place(loc, yaw_deg)
    # facing: from hips toward the toes (character's forward)
    hips = r.bone_world('Hips'); toe = r.bone_world('RightToeBase')
    fwd = Vector((toe.x - hips.x, toe.y - hips.y, 0)).normalized()
    right_sh = r.bone_world('RightArm'); left_sh = r.bone_world('LeftArm')
    side = (right_sh - left_sh); side.z = 0; side.normalize()            # points to his right
    up = Vector((0, 0, 1))
    gun = ak47(gun_coll or coll, name + '_ak')
    # butt at the right shoulder pocket, barrel forward, slight downward aim
    butt = right_sh + fwd * 0.06 - side * 0.04 + up * -0.03
    gm = Matrix.Identity(4)
    xa = fwd.copy(); za = up.copy(); ya = za.cross(xa)
    gm.col[0][:3] = xa; gm.col[1][:3] = ya; gm.col[2][:3] = za; gm.col[3][:3] = butt
    gun.matrix_world = gm
    gun.parent = r.root; gun.matrix_parent_inverse = r.root.matrix_world.inverted()
    def gp(d, h=0.0, s=0.0):
        return butt + fwd * d + up * h + side * s
    tR = empty(name + '_tR', gp(0.27, -0.07, 0.02), coll); tL = empty(name + '_tL', gp(0.55, -0.04, -0.02), coll)
    pR = empty(name + '_pR', gp(0.05, -0.6, 0.45), coll); pL = empty(name + '_pL', gp(0.35, -0.6, -0.55), coll)
    for e in (tR, tL, pR, pL):
        e.parent = r.root; e.matrix_parent_inverse = r.root.matrix_world.inverted()
    for sd, t, pole in (('Right', tR, pR), ('Left', tL, pL)):
        c = r.pb(sd + 'ForeArm').constraints.new('IK'); c.target = t; c.chain_count = 2; c.use_tail = True
        c.pole_target = pole; c.pole_angle = math.radians(-90)
    # head tilt down onto the sights
    hb = r.pb('Head'); hb.rotation_mode = 'XYZ'; hb.rotation_euler = (math.radians(12), 0, math.radians(-8))
    mz = empty(name + '_muzzle', gp(0.90, 0.025), coll); mz.parent = r.root; mz.matrix_parent_inverse = r.root.matrix_world.inverted()
    return dict(rig=r, gun=gun, muzzle=mz, fwd=fwd)


def fire(att, coll, frames, recoil=0.025):
    """muzzle flash (emissive star + point light) and recoil kick on the given frames"""
    m = emit_mat('mflash', (1.0, 0.75, 0.3), 120.0)
    fl = C.sphere(att['rig'].name + '_flash', 0.06, (0, 0, 0), m, coll, scale=(2.4, 1, 1), seg=8, rings=6)
    fl.parent = att['muzzle']; fl.location = (0, 0, 0)
    fl.visible_shadow = False
    li = C.point(att['rig'].name + '_flight', (0, 0, 0), 0, color=(1.0, 0.75, 0.4), radius=0.05); li.parent = att['muzzle']
    g = att['gun']; base = g.location.copy(); fwd = att['fwd']
    fl.scale = (0, 0, 0); fl.keyframe_insert('scale', frame=1)
    li.data.energy = 0; li.data.keyframe_insert('energy', frame=1)
    g.keyframe_insert('location', frame=1)
    for f in frames:
        fl.scale = (1, 1, 1); fl.rotation_euler = (f * 1.3, 0, 0)
        fl.keyframe_insert('scale', frame=f); fl.keyframe_insert('rotation_euler', frame=f)
        fl.scale = (0, 0, 0); fl.keyframe_insert('scale', frame=f + 1)
        li.data.energy = 900; li.data.keyframe_insert('energy', frame=f)
        li.data.energy = 0; li.data.keyframe_insert('energy', frame=f + 1)
        g.location = base - g.matrix_parent_inverse.to_3x3() @ (fwd * recoil); g.keyframe_insert('location', frame=f)
        g.location = base; g.keyframe_insert('location', frame=f + 2)
    for idb in (fl, li.data):
        for fc in C.fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def pm_walker(coll, name='pm', height=1.70):
    r = Rigged('pm.glb', coll, name, height=height)
    act = [a for a in bpy.data.actions if 'Modi Walking' in a.name]
    r.walk_action = act[0] if act else None
    return r


def walk_cycle(r, f0, f1, start, end, cycle=34, speed=1.0):
    """root moves start->end over f0..f1; the walk clip loops in the NLA"""
    ad = r.arm.animation_data
    ad.action = None
    tr = ad.nla_tracks.new()
    st = tr.strips.new('walk', f0, r.walk_action)
    st.repeat = max(1, (f1 - f0) / (cycle / speed)); st.scale = 1.0 / speed
    d = Vector(end) - Vector(start)
    yaw = math.degrees(math.atan2(d.y, d.x))
    for f, p in ((f0, start), (f1, end)):
        r.root.location = (p[0], p[1], r.z0); r.root.keyframe_insert('location', frame=f)
    r.root.rotation_euler = (0, 0, math.radians(yaw) + math.pi / 2); r.root.keyframe_insert('rotation_euler', frame=f0)
    for fc in C.fcurves(r.root):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
