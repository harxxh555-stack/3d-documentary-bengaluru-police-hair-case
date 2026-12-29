"""Terry-towel wraps for the towel-only couple. Built around the character's actual bone positions at a frame,
then bone-parented so they follow the body."""
import math, bpy, bmesh
from mathutils import Vector, Matrix
from lib import common as C

_TM = None


def towel_mat():
    global _TM
    if _TM:
        return _TM
    m = C.mat('towel_terry', (0.985, 0.985, 0.975), rough=1.0, sheen=0.35, kind='knit', bump=0.35, bump_scale=900.0, noise_var=0.01, sss=0.05)
    _TM = m
    return m


def _ring_mesh(name, z0, z1, r0, r1, sx=1.15, sy=0.88, seg=40, gap=0.0, coll=None, rows=6):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = []
    for i in range(rows + 1):
        t = i / rows
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * t
        row = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            bulge = 1.0 + 0.04 * math.sin(a * 7 + i)          # soft folds
            row.append(bm.verts.new((math.cos(a) * r * sx * bulge, math.sin(a) * r * sy * bulge, z)))
        verts.append(row)
    for i in range(rows):
        for j in range(seg):
            bm.faces.new((verts[i][j], verts[i][(j + 1) % seg], verts[i + 1][(j + 1) % seg], verts[i + 1][j]))
    bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll)
    for p in me.polygons:
        p.use_smooth = True
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.012
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    C.assign(o, towel_mat())
    return o


def _attach(obj, ch, bone):
    pb = ch.arm.pose.bones[bone]
    par = ch.arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
    w = obj.matrix_world.copy()
    obj.parent = ch.arm; obj.parent_type = 'BONE'; obj.parent_bone = bone
    obj.matrix_parent_inverse = par.inverted()
    obj.matrix_basis = w


def wrap(ch, f, kind, coll=None):
    """kind 'man' (waist to knee) or 'woman' (chest to mid-thigh). Call after all animation is set."""
    sc = bpy.context.scene
    sc.frame_set(f)
    bpy.context.view_layer.update()
    W = ch.arm.matrix_world
    pel = W @ ch.arm.pose.bones['Bip01 Pelvis'].head
    yaw = ch.root.rotation_euler.z
    objs = []
    if kind == 'man':
        o = _ring_mesh(ch.name + '_towel', -0.38, 0.06, 0.178, 0.208, sx=1.0, sy=0.84, coll=coll)
        o.location = (pel.x, pel.y, pel.z); o.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update()
        _attach(o, ch, 'Bip01 Pelvis'); objs.append(o)
        tuck = C.box(ch.name + '_tuck', (0.07, 0.03, 0.06), (0, 0, 0), towel_mat(), coll, bevel=0.01)
        tuck.location = pel + Vector((0.15 * math.sin(yaw) + 0.08 * math.cos(yaw), -0.15 * math.cos(yaw) + 0.08 * math.sin(yaw), 0.02))
        tuck.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update(); _attach(tuck, ch, 'Bip01 Pelvis'); objs.append(tuck)
    else:
        lo = _ring_mesh(ch.name + '_towel_lo', -0.30, 0.10, 0.195, 0.172, sx=1.0, sy=0.80, coll=coll)
        lo.location = (pel.x, pel.y, pel.z); lo.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update(); _attach(lo, ch, 'Bip01 Pelvis'); objs.append(lo)
        hi = _ring_mesh(ch.name + '_towel_hi', 0.04, 0.36, 0.165, 0.160, sx=1.0, sy=0.78, coll=coll)
        hi.location = (pel.x, pel.y, pel.z); hi.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update(); _attach(hi, ch, 'Bip01 Spine1'); objs.append(hi)
        tuck = C.box(ch.name + '_tuck', (0.06, 0.03, 0.07), (0, 0, 0), towel_mat(), coll, bevel=0.01)
        tuck.location = pel + Vector((0.07 * math.cos(yaw) + 0.13 * math.sin(yaw), 0.07 * math.sin(yaw) - 0.13 * math.cos(yaw), 0.32))
        tuck.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update(); _attach(tuck, ch, 'Bip01 Spine1'); objs.append(tuck)
    if kind == 'woman':
        nk = W @ ch.arm.pose.bones['Bip01 Neck'].head
        bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.032, major_segments=32, minor_segments=10,
                                         location=(nk.x, nk.y, nk.z - 0.02))
        ring = bpy.context.active_object; ring.name = ch.name + '_necktowel'
        for c in list(ring.users_collection):
            c.objects.unlink(ring)
        (coll or bpy.context.scene.collection).objects.link(ring)
        ring.scale = (1.15, 0.95, 1.0); ring.rotation_euler = (math.radians(-12), 0, yaw)
        for p in ring.data.polygons:
            p.use_smooth = True
        C.assign(ring, towel_mat())
        bpy.context.view_layer.update(); _attach(ring, ch, 'Bip01 Neck'); objs.append(ring)
    return objs


def _rim(name, z, r, sx, sy, minor=0.016, coll=None):
    """rolled/folded top hem: a fat ring around the top edge"""
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=minor, major_segments=48, minor_segments=10, location=(0, 0, z))
    o = bpy.context.active_object; o.name = name
    for c in list(o.users_collection):
        c.objects.unlink(o)
    (coll or bpy.context.scene.collection).objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.scale = (sx, sy * 0.9, 1.0)
    for p in o.data.polygons:
        p.use_smooth = True
    C.assign(o, towel_mat())
    return o


def _flap(name, h, w=0.13, coll=None):
    """the overlapping end of the towel: a slightly bowed panel with a diagonal lower edge"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rows, cols = 8, 4
    vs = []
    for i in range(rows + 1):
        row = []
        for j in range(cols + 1):
            u = j / cols; t = i / rows
            z = -h + h * t + (0.05 * (1 - u) if i == 0 else 0)       # diagonal hem
            row.append(bm.verts.new((u * w - w / 2, -0.004 * math.sin(math.pi * u), z)))
        vs.append(row)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
    bm.to_mesh(me); bm.free()
    o = C.new_obj(name, me, coll)
    for p in me.polygons:
        p.use_smooth = True
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.012
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    C.assign(o, towel_mat())
    return o


def _place_local(o, pel, yaw, lx, ly, z, rz=0.0):
    """position in the character's frame: lx = to its left(+)/right(-), ly = forward(+)"""
    fx, fy = math.sin(yaw), -math.cos(yaw)          # forward
    rx, ry = math.cos(yaw), math.sin(yaw)           # character's left
    o.location = (pel.x + rx * lx + fx * ly, pel.y + ry * lx + fy * ly, pel.z + z)
    o.rotation_euler = (0, 0, yaw + rz)


# ------------------------------------------------------------------ skinned version (no leg poke-through)
def _body_mesh(ch):
    cands = [m for m in ch.meshes if any('Thigh' in g.name for g in m.vertex_groups)]
    return max(cands, key=lambda m: len(m.data.vertices))


def _skin(towel, ch, body, k=10, pelvis_bias=0.0):
    """Copy armature weights from the nearest body vertices (rest pose) and add an Armature modifier."""
    from mathutils import kdtree
    Mb = body.matrix_world
    verts = body.data.vertices
    gnames = {g.index: g.name for g in body.vertex_groups}
    BAD = ('Arm', 'Hand', 'Finger', 'Clavicle', 'Forearm', 'Head', 'Neck')
    keep = [i for i, v in enumerate(verts)
            if not any(g.weight > 0.02 and any(b in gnames[g.group] for b in BAD) for g in v.groups)]
    kd = kdtree.KDTree(len(keep))
    for i in keep:
        kd.insert(Mb @ verts[i].co, i)
    kd.balance()
    Mt = towel.matrix_world
    acc = []
    for v in towel.data.vertices:
        w = {}
        for co, idx, dist in kd.find_n(Mt @ v.co, k):
            wt = 1.0 / (dist + 0.01)
            for g in verts[idx].groups:
                if g.weight > 0.01:
                    w[gnames[g.group]] = w.get(gnames[g.group], 0.0) + g.weight * wt
        if pelvis_bias > 0:
            tot = sum(w.values()) or 1.0
            w['Bip01 Pelvis'] = w.get('Bip01 Pelvis', 0.0) + pelvis_bias * tot
        tot = sum(w.values()) or 1.0
        acc.append({n: x / tot for n, x in w.items()})
    for i, w in enumerate(acc):
        for n, x in w.items():
            g = towel.vertex_groups.get(n) or towel.vertex_groups.new(name=n)
            g.add([i], x, 'REPLACE')
    w0 = towel.matrix_world.copy()
    towel.parent = ch.arm
    towel.matrix_world = w0
    m = towel.modifiers.new('arm', 'ARMATURE'); m.object = ch.arm
    # armature deform must come before solidify/subsurf
    towel.modifiers.move(towel.modifiers.find('arm'), 0)


def wrap_skinned(ch, f, kind, coll=None, cloth=None, tag=''):
    """Like wrap(), but the towel meshes are skinned to the rig (built in the rest pose)."""
    sc = bpy.context.scene
    sc.frame_set(f)
    ch.arm.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    W = ch.arm.matrix_world
    pel = W @ ch.arm.data.bones['Bip01 Pelvis'].head_local
    yaw = ch.root.rotation_euler.z
    body = _body_mesh(ch)
    objs = []
    if kind == 'man':
        z0, z1, r0, r1, sxx, syy = -0.37, 0.06, 0.232, 0.180, 1.0, 0.88
        o = _ring_mesh(ch.name + '_towel' + tag, z0, z1, r0, r1, sx=sxx, sy=syy, seg=64 if cloth else 48, coll=coll, rows=18 if cloth else 6)
        o.location = pel; o.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update(); _skin(o, ch, body, pelvis_bias=0.6); objs.append(o)
        rim = _rim(ch.name + '_rim' + tag, 0, r1 + 0.004, sxx, syy, 0.017, coll)
        rim.location = (pel.x, pel.y, pel.z + z1 - 0.005); rim.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update(); _skin(rim, ch, body, pelvis_bias=3.0); objs.append(rim)
    else:
        z0, z1, r0, r1, sxx, syy = -0.30, 0.38, 0.212, 0.168, 1.0, 0.84
        o = _ring_mesh(ch.name + '_towel' + tag, z0, z1, r0, r1, sx=sxx, sy=syy, seg=64 if cloth else 48, coll=coll, rows=18 if cloth else 6)
        o.location = pel; o.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update(); _skin(o, ch, body, pelvis_bias=0.3); objs.append(o)
        rim = _rim(ch.name + '_rim' + tag, 0, r1 + 0.004, sxx, syy, 0.016, coll)
        rim.location = (pel.x, pel.y, pel.z + z1 - 0.005); rim.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update(); _skin(rim, ch, body); objs.append(rim)
        if not cloth:
            fl = _flap(ch.name + '_flap', z1 - z0 - 0.02, 0.13, coll)
            _place_local(fl, pel, yaw, 0.06, r1 * syy + 0.014, z1, rz=math.radians(-6))
            bpy.context.view_layer.update(); _skin(fl, ch, body, pelvis_bias=0.3); objs.append(fl)
            tuck = C.box(ch.name + '_tuck', (0.05, 0.03, 0.05), (0, 0, 0), towel_mat(), coll, bevel=0.012)
            _place_local(tuck, pel, yaw, 0.11, r1 * syy + 0.022, z1 - 0.03)
            bpy.context.view_layer.update(); _skin(tuck, ch, body); objs.append(tuck)
    if cloth:
        add_cloth(objs[0], z0, z1, body, cloth)
    ch.arm.data.pose_position = 'POSE'
    bpy.context.view_layer.update()
    return objs


def add_cloth(o, z0, z1, body, rng, pin_lo=0.42, pin_hi=0.78):
    """Real cloth simulation for a skinned towel: top band pinned to the body, the rest
    swings, folds and collides with the legs. rng = (cache_start, cache_end)."""
    g = o.vertex_groups.new(name='pin')
    for v in o.data.vertices:
        t = (v.co.z - z0) / (z1 - z0)
        w = min(1.0, max(0.0, (t - pin_lo) / (pin_hi - pin_lo))); w = w * w * (3 - 2 * w)
        g.add([v.index], w, 'REPLACE')
    cl = o.modifiers.new('cloth', 'CLOTH')
    o.modifiers.move(o.modifiers.find('cloth'), 1)        # after armature, before solidify/subsurf
    st = cl.settings
    st.quality = 10; st.mass = 0.35; st.air_damping = 1.5
    st.tension_stiffness = 25; st.compression_stiffness = 25; st.shear_stiffness = 8; st.bending_stiffness = 1.2
    st.tension_damping = 6; st.bending_damping = 0.8
    st.vertex_group_mass = 'pin'; st.pin_stiffness = 2.0
    cs = cl.collision_settings
    cs.collision_quality = 4; cs.distance_min = 0.006; cs.use_self_collision = False
    cl.point_cache.frame_start = rng[0]; cl.point_cache.frame_end = rng[1]
    if not any(m.type == 'COLLISION' for m in body.modifiers):
        cm = body.modifiers.new('coll', 'COLLISION')
        idx = [i for i, m in enumerate(body.modifiers) if m.type == 'ARMATURE']
        body.modifiers.move(body.modifiers.find('coll'), (idx[0] + 1) if idx else 0)
        body.collision.thickness_outer = 0.008; body.collision.cloth_friction = 8
    return cl
