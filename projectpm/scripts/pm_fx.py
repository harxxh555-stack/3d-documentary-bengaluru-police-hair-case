"""bullet hits, window crack overlay, blast, gas -- PM car video"""
import sys; sys.path.insert(0, '/home/user/projectpm/scripts')
from pmlib import *
import bmesh
from mathutils import Vector

WX0, WX1 = -1.48, -0.12          # rear-left door window (car-local x), z 1.03..1.47, y ~ +0.87


def ray(origin, target):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    d = (Vector(target) - Vector(origin)).normalized()
    ok, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, Vector(origin), d, distance=60)
    return (loc, nrm, ob) if ok else (None, None, None)


def gun_hit(coll, origin, target, f, seed, sparks=10, mark=True, fly=2):
    """tracer from origin to the first surface toward target, sparks + scuff there. Returns hit point"""
    loc, nrm, ob = ray(origin, target)
    if loc is None:
        return None
    tracer(coll, 'tr%d' % seed, origin, loc, f, f + fly)
    spark_burst(coll, loc + nrm * 0.01, nrm, f + fly + 1, n=sparks, speed=0.06, life=8, seed=seed, size=0.003, length=0.04)
    if mark:
        bullet_mark(coll, 'bm%d' % seed, loc, nrm, f + fly + 1, r=0.018)
    return loc


def crack_png2(path, seed, cx, cy, size=1024, R=0.13):
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(seed)
    im = Image.new('L', (size, size), 0); d = ImageDraw.Draw(im)
    c = (cx * size, (1 - cy) * size)
    rays = []
    for i in range(22):
        a = i / 22 * 2 * math.pi + rnd.uniform(-0.12, 0.12)
        pts = [c]; r = 0; aa = a; Rm = size * R * rnd.uniform(0.5, 1.2)
        while r < Rm:
            r += rnd.uniform(6, 22); aa += rnd.uniform(-0.15, 0.15)
            pts.append((c[0] + r * math.cos(aa), c[1] + r * math.sin(aa)))
        rays.append(pts); d.line(pts, fill=255, width=rnd.choice((2, 2, 3)))
    for ring in range(1, 7):
        prev = None
        for pts in rays:
            k = min(len(pts) - 1, ring * 2)
            if prev and rnd.random() < 0.8:
                d.line([prev, pts[k]], fill=190, width=2)
            prev = pts[k]
    for i in range(260):
        rr = rnd.uniform(0, size * 0.025); aa = rnd.uniform(0, 6.283)
        p = (c[0] + rr * math.cos(aa), c[1] + rr * math.sin(aa))
        d.line([p, (p[0] + rnd.uniform(-7, 7), p[1] + rnd.uniform(-7, 7))], fill=255, width=1)
    im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save(path)
    return path


def window_cracks(car, coll, cracks, x0=WX0, x1=WX1):
    """cracks: list of (frame, x, z, seed). One overlay layer per crack copied from the real rear-left glass surface.
    UV is metric (u=(x-x0)/W, v=(z-0.95)/W)."""
    W = x1 - x0
    src = [o for o in car['meshes'] if o.name.startswith('Object_49')]
    bpy.context.view_layer.update()
    out = []
    for i, (f, cx_, cz_, seed) in enumerate(cracks):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        for o in src:
            mw = o.matrix_world; n3 = mw.to_3x3()
            for p in o.data.polygons:
                c = mw @ p.center; n = (n3 @ p.normal).normalized()
                if c.y > 0.7 and n.y > 0.2 and x0 + 0.02 < c.x < x1 - 0.02 and c.z > 1.0:
                    vs = [bm.verts.new(mw @ o.data.vertices[k].co + n * (0.006 + 0.001 * i)) for k in p.vertices]
                    try:
                        fc = bm.faces.new(vs)
                    except ValueError:
                        continue
                    for lp in fc.loops:
                        lp[uvl].uv = ((lp.vert.co.x - x0) / W, (lp.vert.co.z - 0.95) / W)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        me = bpy.data.meshes.new('crk%d' % i); bm.to_mesh(me); bm.free()
        o = C.new_obj('crk%d' % i, me, coll)
        u, v = (cx_ - x0) / W, (cz_ - 0.95) / W
        png = crack_png2(PM + '/assets/crack_%d.png' % seed, seed, u, v)
        m = crack_mat('crkm%d' % i, png, f_on=f, cx=u, cy=v, spread_frames=5, strength=0.7)
        o.data.materials.append(m)
        o.parent = car['root']; o.matrix_parent_inverse = car['root'].matrix_world.inverted()
        # embedded flattened slug
        sl = slug(coll, 'slg%d' % i, Vector((cx_, 0.0, cz_)), f, fall=False)
        lc, nr, _ = ray((cx_, 3.0, cz_), (cx_, 0, cz_))
        if lc is not None:
            sl.location = lc + nr * 0.008
        sl.rotation_euler = (math.pi / 2, 0, 0)
        out.append(o)
    return out


def puff(coll, name, loc, f0, life=24, r0=0.05, r1=0.6, col=(0.75, 0.73, 0.7), dens=2.0, rise=0.3):
    """expanding smoke ball (volume) that fades"""
    o = C.sphere(name, 1.0, loc, None, coll, seg=16, rings=10)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links; nd.remove(nd['Principled BSDF'])
    pv = nd.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = tuple(col) + (1,)
    nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 4
    tc = nd.new('ShaderNodeTexCoord'); ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    gr = nd.new('ShaderNodeVectorMath'); gr.operation = 'LENGTH'; ln.new(tc.outputs['Object'], gr.inputs[0])
    fall = nd.new('ShaderNodeMapRange'); fall.inputs[1].default_value = 1.0; fall.inputs[2].default_value = 0.3
    ln.new(gr.outputs['Value'], fall.inputs[0])
    mul = nd.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; ln.new(nz.outputs['Fac'], mul.inputs[0]); ln.new(fall.outputs[0], mul.inputs[1])
    dm = nd.new('ShaderNodeMath'); dm.operation = 'MULTIPLY'; ln.new(mul.outputs[0], dm.inputs[0])
    ln.new(dm.outputs[0], pv.inputs['Density'])
    ln.new(pv.outputs[0], nd['Material Output'].inputs['Volume'])
    o.data.materials.append(m)
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
    for f in range(f0, f0 + life + 1, 2):
        u = (f - f0) / life; e = 1 - (1 - u) ** 3
        r = r0 + (r1 - r0) * e
        o.scale = (r, r, r * 0.9); o.location = Vector(loc) + Vector((0, 0, rise * e))
        o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f)
        dm.inputs[1].default_value = dens * (1 - u) ** 1.5; dm.inputs[1].keyframe_insert('default_value', frame=f)
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 + life + 2)
    return o, m, pv


def fireball(coll, name, loc, f0, life=40, r1=2.2):
    """emissive fireball volume that grows fast, cools to dark smoke and rises"""
    o = C.sphere(name, 1.0, loc, None, coll, seg=20, rings=12)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links; nd.remove(nd['Principled BSDF'])
    pv = nd.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (0.22, 0.2, 0.18, 1)
    pv.inputs['Emission Color'].default_value = (1.0, 0.42, 0.08, 1)
    tc = nd.new('ShaderNodeTexCoord')
    nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.8; nz.inputs['Detail'].default_value = 6; nz.inputs['Roughness'].default_value = 0.65
    ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    gr = nd.new('ShaderNodeVectorMath'); gr.operation = 'LENGTH'; ln.new(tc.outputs['Object'], gr.inputs[0])
    fall = nd.new('ShaderNodeMapRange'); fall.inputs[1].default_value = 1.0; fall.inputs[2].default_value = 0.25
    ln.new(gr.outputs['Value'], fall.inputs[0])
    sh = nd.new('ShaderNodeMapRange'); sh.inputs[1].default_value = 0.42; sh.inputs[2].default_value = 0.7
    ln.new(nz.outputs['Fac'], sh.inputs[0])
    den = nd.new('ShaderNodeMath'); den.operation = 'MULTIPLY'; ln.new(sh.outputs[0], den.inputs[0]); ln.new(fall.outputs[0], den.inputs[1])
    dm = nd.new('ShaderNodeMath'); dm.operation = 'MULTIPLY'; ln.new(den.outputs[0], dm.inputs[0]); ln.new(dm.outputs[0], pv.inputs['Density'])
    em = nd.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; ln.new(den.outputs[0], em.inputs[0]); ln.new(em.outputs[0], pv.inputs['Emission Strength'])
    ln.new(pv.outputs[0], nd['Material Output'].inputs['Volume'])
    o.data.materials.append(m)
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
    for f in range(f0, f0 + life + 1):
        u = (f - f0) / life
        e = 1 - (1 - min(1, u * 3.5)) ** 2
        r = 0.15 + (r1 - 0.15) * e + 0.6 * u
        o.scale = (r, r, r * 0.85); o.location = Vector(loc) + Vector((0, 0, 0.3 + r * 0.55 + 1.6 * u * u))
        o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f)
        if f % 2 == 0 or f == f0:
            dm.inputs[1].default_value = 9.0 * (1 - u) ** 0.6 + 1.0; dm.inputs[1].keyframe_insert('default_value', frame=f)
            em.inputs[1].default_value = 60.0 * max(0, 1 - u * 2.2) ** 2; em.inputs[1].keyframe_insert('default_value', frame=f)
    return o


def debris(coll, loc, f0, n=26, seed=5, speed=0.22):
    rnd = random.Random(seed)
    m = C.mat('debris_m', (0.12, 0.11, 0.10), rough=0.9)
    for i in range(n):
        s_ = rnd.uniform(0.02, 0.07)
        o = C.box('deb%d' % i, (s_, s_ * 0.7, s_ * 0.5), loc, m, coll)
        a = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(0.2, 1.2)
        v = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * speed * rnd.uniform(0.5, 1.3)
        p = Vector(loc) + Vector((0, 0, 0.1)); rot = Vector((rnd.uniform(-0.4, 0.4) for _ in range(3)))
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f0)
        for f in range(f0, f0 + 60):
            o.location = p; o.rotation_euler = rot * (f - f0)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            p = p + v; v.z -= 0.012
            if p.z < 0.02:
                p.z = 0.02; v *= 0.25; v.z = abs(v.z) * 0.5


def gas_cloud(coll, name, center, f0, f_full, size=(9, 7, 3.2), col=(0.35, 0.85, 0.25), dens=0.9):
    """green toxic gas volume (box, noise, grows from the ground)"""
    o = C.box(name, size, center, None, coll)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links; nd.remove(nd['Principled BSDF'])
    pv = nd.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = tuple(col) + (1,)
    pv.inputs['Emission Color'].default_value = tuple(col) + (1,); pv.inputs['Emission Strength'].default_value = 0.04
    tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); ln.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 5
    ln.new(mp.outputs['Vector'], nz.inputs['Vector'])
    sep = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sep.inputs['Vector'])
    # height limit (rises over time) and edge falloff
    hz = nd.new('ShaderNodeMapRange'); ln.new(sep.outputs['Z'], hz.inputs[0]); hz.inputs[3].default_value = 1; hz.inputs[4].default_value = 0
    hz.inputs[1].default_value = 0.0
    edge = nd.new('ShaderNodeVectorMath'); edge.operation = 'DISTANCE'; ln.new(tc.outputs['Generated'], edge.inputs[0]); edge.inputs[1].default_value = (0.5, 0.5, 0.0)
    ef = nd.new('ShaderNodeMapRange'); ln.new(edge.outputs['Value'], ef.inputs[0]); ef.inputs[1].default_value = 0.25; ef.inputs[2].default_value = 0.7; ef.inputs[3].default_value = 1; ef.inputs[4].default_value = 0
    sh = nd.new('ShaderNodeMapRange'); ln.new(nz.outputs['Fac'], sh.inputs[0]); sh.inputs[1].default_value = 0.35; sh.inputs[2].default_value = 0.7
    d1 = nd.new('ShaderNodeMath'); d1.operation = 'MULTIPLY'; ln.new(sh.outputs[0], d1.inputs[0]); ln.new(hz.outputs[0], d1.inputs[1])
    d2 = nd.new('ShaderNodeMath'); d2.operation = 'MULTIPLY'; ln.new(d1.outputs[0], d2.inputs[0]); ln.new(ef.outputs[0], d2.inputs[1])
    d3 = nd.new('ShaderNodeMath'); d3.operation = 'MULTIPLY'; ln.new(d2.outputs[0], d3.inputs[0]); d3.inputs[1].default_value = dens
    ln.new(d3.outputs[0], pv.inputs['Density']); ln.new(pv.outputs[0], nd['Material Output'].inputs['Volume'])
    o.data.materials.append(m)
    hz.inputs[2].default_value = 0.02; hz.inputs[2].keyframe_insert('default_value', frame=f0)
    hz.inputs[2].default_value = 1.0; hz.inputs[2].keyframe_insert('default_value', frame=f_full)
    ef.inputs[2].default_value = 0.28; ef.inputs[2].keyframe_insert('default_value', frame=f0)
    ef.inputs[2].default_value = 0.75; ef.inputs[2].keyframe_insert('default_value', frame=f_full)
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f0)
    mp.inputs['Location'].default_value = (0.6, 0.3, -0.9); mp.inputs['Location'].keyframe_insert('default_value', frame=f0 + 200)
    for nd_ in (hz, ef, mp):
        pass
    return o
