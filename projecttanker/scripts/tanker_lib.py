"""3dhub 'Tanker palta, log tel lootne daude' : overturned fuel tanker on a night highway, fuel pool,
heavier-than-air vapour cloud (x-ray look), ignition sources, flame front + fireball, crowd with buckets.
World: Z up, metres. Road along +X (kslib.highway): our carriageway y in [-3.75, 3.75], shoulder to y=5.35.
Generic fictional brand '3DHUB FUELS'. Stylised: no gore, people become dark silhouettes in the fire."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectlift/scripts'); sys.path.insert(0, '/home/user/projectks/scripts')
from lift_lib import (C, emit_mat, path_cam, set_interp, rb, parse_args, spark_burst, empty, parent, key_fn,
                      setup as _lift_setup)
import atm_lib
import kslib
from kslib import tex_mat, paint, wheel, bar, highway, empty, parent
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

T = '/home/user/projecttanker'
OUT = T + '/renders/frames'
POOL_C = Vector((-1.2, 0.6, 0.0))      # spill pool centre
IGN = Vector((-9.0, -3.2, 0.3))        # ignition point (bike at the far edge of the cloud)


def render_shot(s, cam, name, n, args, step=1, f0=1):
    args = dict(args); args.setdefault('out', OUT)
    atm_lib._render_shot(s, cam, name, n, args, step=step, f0=f0)


def setup(res=0.6, spp=10, exp=1.2, frame_end=300):
    s = _lift_setup(res=res, spp=spp, exp=exp, frame_end=frame_end, world=(0.006, 0.008, 0.016))
    s.cycles.volume_step_rate = 3.0
    s.cycles.volume_bounces = 0
    s.cycles.max_bounces = 6
    return s


def _nm(nd, ln, op, a, b=None):
    n = nd.new('ShaderNodeMath'); n.operation = op
    for idx, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[idx].default_value = v
        else:
            ln.new(v, n.inputs[idx])
    return n


# ------------------------------------------------------------------ tanker
def tanker(name, coll, tank_col=(0.82, 0.83, 0.84), cab_col=(0.85, 0.42, 0.06)):
    """Generic fuel tanker, built upright (+X forward). Returns dict(root, ...)."""
    root = empty(name, (0, 0, 0), coll)
    tm = paint(name + '_tank', tank_col, rough=0.25, metal=0.6, coat=0.6)
    cab_m = paint(name + '_cab', cab_col, rough=0.35, coat=0.5)
    steel = C.mat('tk_steel', (0.12, 0.12, 0.13), metal=0.7, rough=0.55)
    blk = C.mat('tk_black', (0.03, 0.03, 0.03), rough=0.6)
    glass = C.mat('suv_glass', (0.02, 0.025, 0.03), rough=0.03, coat=1.0, spec=0.8)
    org = C.mat('tk_orange', (0.95, 0.38, 0.03), rough=0.4)
    red = C.mat('tk_red', (0.75, 0.04, 0.03), rough=0.45)
    wht = C.mat('tk_white', (0.92, 0.92, 0.9), rough=0.4)
    X0, X1, R, ZC = -4.4, 1.1, 1.12, 2.05
    C.box(name + '_chassis', (8.6, 1.0, 0.25), (-0.6, 0, 0.95), steel, coll)
    tank = C.cyl(name + '_body', R, X1 - X0, ((X0 + X1) / 2, 0, ZC), tm, coll, verts=48, rot=(0, math.pi / 2, 0))
    tank.scale = (0.92, 1.1, 1.0)                      # elliptical section (taller than wide in local frame)
    for x in (X0, X1):
        C.sphere(name + '_cap%.1f' % x, R, (x, 0, ZC), tm, coll, scale=(0.28, 1.1 * R / R, 0.92), seg=32, rings=16)
    for i, x in enumerate((X0 + 1.4, (X0 + X1) / 2, X1 - 1.4)):
        C.cyl(name + '_hoop%d' % i, R * 1.01, 0.08, (x, 0, ZC), steel, coll, verts=48, rot=(0, math.pi / 2, 0)).scale = (0.92, 1.1, 1)
        C.cyl(name + '_hatch%d' % i, 0.28, 0.12, (x, 0, ZC + R * 0.92 + 0.05), steel, coll, verts=20)
    C.box(name + '_walk', (X1 - X0 - 0.6, 0.5, 0.04), ((X0 + X1) / 2, 0, ZC + R * 0.92 + 0.13), steel, coll)
    # orange band + text on both sides
    for s in (-1, 1):
        band = C.box(name + '_band%d' % s, (X1 - X0 - 0.4, 0.02, 0.32), ((X0 + X1) / 2, s * R * 1.1 * 1.0, ZC - 0.35), org, coll)
        rot = (math.pi / 2, 0, 0 if s < 0 else math.pi)
        C.text3d(name + '_brand%d' % s, '3DHUB FUELS', ((X0 + X1) / 2, s * (R * 1.1 + 0.03), ZC + 0.25), size=0.42, m=red, coll=coll,
                 rot=rot, extrude=0.004, font=kslib.FONT_B)
        C.text3d(name + '_hz%d' % s, 'PETROL  •  HIGHLY INFLAMMABLE', ((X0 + X1) / 2, s * (R * 1.1 + 0.03), ZC - 0.37), size=0.17,
                 m=wht, coll=coll, rot=rot, extrude=0.003, font=kslib.FONT_B)
    # hazard diamond on the rear
    dia = C.box(name + '_dia', (0.02, 0.5, 0.5), (X0 - R * 0.3 - 0.02, 0, ZC - 0.1), red, coll, rot=(math.pi / 4, 0, 0))
    # rear guard, tail lamps
    tl = emit_mat('tk_tail', (1.0, 0.03, 0.01), 4.0)
    C.box(name + '_guard', (0.1, 2.1, 0.14), (X0 - 0.2, 0, 0.62), steel, coll)
    for s in (-1, 1):
        C.box(name + '_tl%d' % s, (0.05, 0.22, 0.12), (X0 - 0.25, s * 0.95, 0.85), tl, coll)
    # cab
    CX0, CX1 = 1.55, 3.85
    C.box(name + '_cabbox', (CX1 - CX0, 2.35, 1.6), ((CX0 + CX1) / 2, 0, 2.05), cab_m, coll, bevel=0.06)
    C.box(name + '_cabws', (0.02, 2.1, 0.7), (CX1 + 0.005, 0, 2.4), glass, coll)
    for s in (-1, 1):
        C.box(name + '_cabwin%d' % s, (0.9, 0.02, 0.55), (3.2, s * 1.18, 2.4), glass, coll)
    C.box(name + '_bumper', (0.2, 2.4, 0.3), (CX1 + 0.1, 0, 1.05), steel, coll)
    hd = emit_mat('tk_head', (1.0, 0.85, 0.55), 10.0)
    haz = emit_mat('tk_haz', (1.0, 0.45, 0.02), 12.0)
    hz = []
    for s in (-1, 1):
        C.box(name + '_hd%d' % s, (0.05, 0.25, 0.18), (CX1 + 0.03, s * 0.85, 1.45), hd, coll)
        hz.append(C.box(name + '_haz%d' % s, (0.06, 0.12, 0.1), (CX1 + 0.03, s * 1.1, 1.45), haz, coll))
        hz.append(C.box(name + '_hazr%d' % s, (0.06, 0.12, 0.1), (X0 - 0.25, s * 1.1, 1.0), haz, coll))
    wheels = []
    for ax, dual in ((3.0, False), (-2.6, True), (-3.7, True)):
        for s in (-1, 1):
            w = wheel(name + '_w%.2f_%d' % (ax, s), 0.53, 0.3, coll, dual=dual, spokes=8, rim_col=(0.6, 0.6, 0.62))
            w.location = (ax, s * (0.95 if dual else 1.02), 0.53)
            wheels.append(w)
    kids = [o for o in coll.objects if o.name.startswith(name + '_') and o.parent is None]
    parent(kids, root)
    return dict(root=root, haz=haz, wheels=wheels, R=R, ZC=ZC, X0=X0, X1=X1)


def overturn(tk, loc=(0.0, 1.55, 1.25), roll=-84.0, yaw=8.0):
    """Lay the tanker on its side (top toward +y, the shoulder)."""
    r = tk['root']
    r.location = loc
    r.rotation_euler = (math.radians(roll), 0, math.radians(yaw))


def blink_hazards(m, f0, f1, period=16, on=14.0):
    p = m.node_tree.nodes['Principled BSDF'] if 'Principled BSDF' in m.node_tree.nodes else m.node_tree.nodes['Emission']
    inp = p.inputs['Emission Strength'] if 'Emission Strength' in p.inputs else p.inputs['Strength']
    for f in range(f0, f1 + 1, period // 2):
        inp.default_value = on if ((f - f0) // (period // 2)) % 2 == 0 else 0.3
        inp.keyframe_insert('default_value', frame=f)
    for fc in C.fcurves(m.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'


# ------------------------------------------------------------------ fuel pool + leak (realistic petrol)
def _time_value(nd, f0=1, f1=601, v1=20.0):
    tv = nd.new('ShaderNodeValue')
    tv.outputs[0].default_value = 0.0; tv.outputs[0].keyframe_insert('default_value', frame=f0)
    tv.outputs[0].default_value = v1; tv.outputs[0].keyframe_insert('default_value', frame=f1)
    return tv


def liquid_mat(impact=(-5.4, 2.4)):
    """Petrol: near-clear, faintly yellow, very glossy liquid (IOR ~1.39) with patchy rainbow thin-film sheen,
    fine surface wobble and expanding ripple rings around the stream's impact point."""
    if 'petrol' in bpy.data.materials:
        return bpy.data.materials['petrol']
    m = bpy.data.materials.new('petrol'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.95, 0.78, 0.45, 1)
    p.inputs['Transmission Weight'].default_value = 0.9
    p.inputs['Roughness'].default_value = 0.012
    p.inputs['IOR'].default_value = 1.39
    p.inputs['Thin Film IOR'].default_value = 1.47
    geo = nd.new('ShaderNodeNewGeometry')
    M = lambda op, a, b=None: _nm(nd, ln, op, a, b).outputs[0]
    # patchy sheen: thickness 0 (no film) in most places, 250-750 nm in drifting patches
    tv = _time_value(nd)
    nzs = nd.new('ShaderNodeTexNoise'); nzs.noise_dimensions = '4D'
    nzs.inputs['Scale'].default_value = 0.55; nzs.inputs['Detail'].default_value = 4
    ln.new(geo.outputs['Position'], nzs.inputs['Vector']); ln.new(M('MULTIPLY', tv.outputs[0], 0.02), nzs.inputs['W'])
    patch = M('MAXIMUM', M('SUBTRACT', nzs.outputs['Fac'], 0.43), 0.0)
    ln.new(M('MULTIPLY', M('MINIMUM', M('MULTIPLY', patch, 5.0), 1.0), M('ADD', 250.0, M('MULTIPLY', nzs.outputs['Fac'], 600.0))),
           p.inputs['Thin Film Thickness'])
    # surface: fine wobble + ripple rings from the impact point
    nzw = nd.new('ShaderNodeTexNoise'); nzw.noise_dimensions = '4D'
    nzw.inputs['Scale'].default_value = 3.5; nzw.inputs['Detail'].default_value = 3
    ln.new(geo.outputs['Position'], nzw.inputs['Vector']); ln.new(M('MULTIPLY', tv.outputs[0], 0.3), nzw.inputs['W'])
    vm = nd.new('ShaderNodeVectorMath'); vm.operation = 'DISTANCE'
    ln.new(geo.outputs['Position'], vm.inputs[0]); vm.inputs[1].default_value = (impact[0], impact[1], 0.0)
    dist = vm.outputs['Value']
    ring = M('SINE', M('SUBTRACT', M('MULTIPLY', dist, 28.0), M('MULTIPLY', tv.outputs[0], 3.0)))
    ring = M('MULTIPLY', ring, M('EXPONENT', M('MULTIPLY', dist, -1.1)))
    h = M('ADD', M('MULTIPLY', nzw.outputs['Fac'], 0.6), M('MULTIPLY', ring, 0.5))
    bump = nd.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.06; bump.inputs['Distance'].default_value = 0.02
    ln.new(h, bump.inputs['Height']); ln.new(bump.outputs['Normal'], p.inputs['Normal'])
    for fc in C.fcurves(m.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return m


def wet_mat():
    """Fuel-soaked asphalt under/around the liquid: darkened, glossy, the asphalt texture still shows through."""
    if 'wetroad' in bpy.data.materials:
        return bpy.data.materials['wetroad']
    m = bpy.data.materials.new('wetroad'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    out = nd['Material Output']; p = nd['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.012, 0.011, 0.01, 1)
    p.inputs['Roughness'].default_value = 0.06
    p.inputs['Coat Weight'].default_value = 1.0
    tr = nd.new('ShaderNodeBsdfTransparent')
    mix = nd.new('ShaderNodeMixShader'); mix.inputs['Fac'].default_value = 0.62
    ln.new(tr.outputs[0], mix.inputs[1]); ln.new(p.outputs[0], mix.inputs[2]); ln.new(mix.outputs[0], out.inputs['Surface'])
    return m


fuel_mat = liquid_mat


def _puddle_mesh(name, rx, ry, seed, nseg=160, fingers=True):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, math.tau) for _ in range(8)]
    bm_ = bmesh.new(); c = bm_.verts.new((0, 0, 0)); ring = []
    for i in range(nseg):
        a = i / nseg * math.tau
        k = 1 + 0.2 * math.sin(3 * a + ph[0]) + 0.11 * math.sin(5 * a + ph[1]) + 0.07 * math.sin(9 * a + ph[2]) \
            + 0.035 * math.sin(17 * a + ph[3]) + 0.02 * math.sin(31 * a + ph[4])
        if fingers:   # runs following the road camber toward the median side (-y)
            k += 0.45 * max(0.0, math.sin(a * 7 + ph[5])) ** 10 * (0.6 + 0.4 * max(0.0, -math.sin(a)))
        ring.append(bm_.verts.new((rx * k * math.cos(a), ry * k * math.sin(a), 0)))
    for i in range(nseg):
        bm_.faces.new((c, ring[i], ring[(i + 1) % nseg]))
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    return me


def pool(name, coll, center=POOL_C, r=5.5, seed=3, nseg=160, grow=None):
    """Petrol spill: wet-stain halo + clear liquid layer + satellite puddles + rivulets. grow=(f0, f1, s0) scales it."""
    root = empty(name + '_root', (center[0], center[1], 0.0), coll)
    rx, ry = r * 1.45, r * 0.8
    parts = []
    st = C.new_obj(name + '_wet', _puddle_mesh(name + '_wet', rx * 1.07, ry * 1.09, seed), coll)
    st.location = (center[0], center[1], 0.006); C.assign(st, wet_mat()); parts.append(st)
    lq = C.new_obj(name, _puddle_mesh(name, rx, ry, seed), coll)
    lq.location = (center[0], center[1], 0.011); C.assign(lq, liquid_mat()); parts.append(lq)
    rnd = random.Random(seed + 9)
    for j in range(9):
        a = rnd.uniform(0, math.tau); d = rnd.uniform(1.05, 1.3)
        pr = rnd.uniform(0.18, 0.6)
        cx, cy = center[0] + rx * d * math.cos(a), center[1] + ry * d * math.sin(a)
        for kind, z, sc in (('wet', 0.006, 1.15), ('lq', 0.011, 1.0)):
            o = C.new_obj('%s_s%d_%s' % (name, j, kind), _puddle_mesh('%s_s%d_%s' % (name, j, kind), pr * sc * 1.3, pr * sc, seed + j, 48, False), coll)
            o.location = (cx, cy, z); o.rotation_euler = (0, 0, rnd.uniform(0, 3.1))
            C.assign(o, wet_mat() if kind == 'wet' else liquid_mat()); parts.append(o)
    for j, (x0, len_) in enumerate(((-4.5, 2.6), (0.8, 3.2), (4.2, 2.2))):     # rivulets toward the kerb
        for kind, z, w in (('wet', 0.006, 0.34), ('lq', 0.011, 0.24)):
            o = C.new_obj('%s_r%d_%s' % (name, j, kind), _puddle_mesh('%s_r%d_%s' % (name, j, kind), w, len_ / 2, seed + 20 + j, 48, False), coll)
            o.location = (center[0] + x0, center[1] - ry * 0.9 - len_ / 2, z); o.rotation_euler = (0, 0, 0.12 * (j - 1))
            C.assign(o, wet_mat() if kind == 'wet' else liquid_mat()); parts.append(o)
    parent(parts, root)
    if grow:
        f0, f1, s0 = grow
        root.scale = (s0, s0, 1); root.keyframe_insert('scale', frame=f0)
        root.scale = (1, 1, 1); root.keyframe_insert('scale', frame=f1)
    return lq


def leak_stream(coll, p0, p1, name='leak', r=0.045, F=300):
    """Clear petrol gushing from a torn hole in the tank: wobbling arc + falling droplets + fuel-wet streak on the shell."""
    a, b = Vector(p0), Vector(p1)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    mid = (a + b) / 2 + Vector((0, -0.35, 0.05))
    for bp_, p in zip(sp.bezier_points, (a, mid, b)):
        bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
    cu.bevel_depth = r; cu.bevel_resolution = 4
    # thinning toward the ground
    sp.bezier_points[0].radius = 1.0; sp.bezier_points[1].radius = 0.75; sp.bezier_points[2].radius = 0.45
    o = C.new_obj(name, cu, coll)
    sm = bpy.data.materials.get('petrol_stream')
    if sm is None:
        sm = bpy.data.materials.new('petrol_stream'); sm.use_nodes = True
        pp = sm.node_tree.nodes['Principled BSDF']
        pp.inputs['Base Color'].default_value = (1.0, 0.8, 0.45, 1); pp.inputs['Transmission Weight'].default_value = 1.0
        pp.inputs['Roughness'].default_value = 0.02; pp.inputs['IOR'].default_value = 1.39
    o.data.materials.append(sm)
    for f in range(1, F + 1, 3):
        w = Vector((0.035 * math.sin(f * 0.9), 0.05 * math.sin(f * 0.53 + 1.0), 0.02 * math.sin(f * 1.3)))
        sp.bezier_points[1].co = mid + w; sp.bezier_points[1].keyframe_insert('co', frame=f)
    # droplets breaking off the stream
    rnd = random.Random(5)
    dm = sm
    for i in range(14):
        d = C.sphere('%s_drop%d' % (name, i), rnd.uniform(0.012, 0.022), (0, 0, -9), dm, coll, seg=10, rings=6)
        ph = rnd.randint(0, 24); per = rnd.randint(16, 26)
        for f in range(1, F + 1):
            u = ((f + ph) % per) / per
            pt = a.lerp(mid, min(1, u * 2)) if u < 0.5 else mid.lerp(b, (u - 0.5) * 2)
            pt = pt + Vector((rnd.uniform(-0.05, 0.05), -0.12 * math.sin(u * math.pi), -0.15 * u * u))
            d.location = pt; d.keyframe_insert('location', frame=f)
    # torn hole + wet streak running down the shell
    hole = C.cyl(name + '_hole', 0.11, 0.03, a + Vector((0, 0.02, 0.02)), C.mat('hole', (0.01, 0.01, 0.01), rough=0.9), coll,
                 verts=9, rot=(math.pi / 2, 0, 0))
    hole.scale = (1.0, 0.6, 1.0)
    hole.rotation_euler = (0, math.pi / 2, 0)
    hole.location = a + Vector((0.02, 0, 0))
    streak = C.box(name + '_streak', (0.02, 0.3, max(0.05, a.z - 0.02)), (a.x + 0.06, a.y, a.z / 2), wet_mat(), coll)
    return o


# ------------------------------------------------------------------ vapour cloud (volume)
def vapour(name, coll, center=POOL_C, size=(30, 18, 1.4), xray=True, density=1.0, grow=None, emit=2.0,
           col=(1.0, 0.45, 0.08)):
    """Low-lying vapour layer. Density: world-space 4D noise x height falloff (heavy, hugs ground) x radial mask
    (generated coords, so scaling the box grows the cloud). xray=True -> glowing orange (explainer look)."""
    o = C.box(name, size, (center[0], center[1], size[2] / 2), None, coll)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    nd.remove(nd['Principled BSDF'])
    out = nd['Material Output']
    vol = nd.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = col + (1,)
    tc = nd.new('ShaderNodeTexCoord'); geo = nd.new('ShaderNodeNewGeometry')
    sep = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nz = nd.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 0.55; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = 0.6
    mp = nd.new('ShaderNodeMapping'); ln.new(geo.outputs['Position'], mp.inputs['Vector']); ln.new(mp.outputs['Vector'], nz.inputs['Vector'])
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=1)
    mp.inputs['Location'].default_value = (-3.0, 1.0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=301)
    nz.inputs['W'].default_value = 0.0; nz.inputs['W'].keyframe_insert('default_value', frame=1)
    nz.inputs['W'].default_value = 3.0; nz.inputs['W'].keyframe_insert('default_value', frame=301)
    for fc in C.fcurves(m.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    M = lambda op, a, b=None: _nm(nd, ln, op, a, b).outputs[0]
    dx = M('SUBTRACT', sep.outputs['X'], 0.5); dy = M('SUBTRACT', sep.outputs['Y'], 0.5)
    r2 = M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dy, dy))         # 0 centre .. 0.25 edge midpoints
    radial = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, M('DIVIDE', r2, 0.2)), 0.0), 0.8)
    z = sep.outputs['Z']
    height = M('MULTIPLY', M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, z), 0.0), 2.6), M('MINIMUM', M('MULTIPLY', z, 30.0), 1.0))
    nzc = M('MAXIMUM', M('SUBTRACT', nz.outputs['Fac'], 0.36), 0.0)
    dens = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', radial, height), nzc), density * 6)
    ln.new(dens, vol.inputs['Density'])
    if xray:
        vol.inputs['Emission Color'].default_value = col + (1,)
        ln.new(M('MULTIPLY', dens, emit), vol.inputs['Emission Strength'])
    ln.new(vol.outputs['Volume'], out.inputs['Volume'])
    o.data.materials.append(m)
    o['dens_node'] = dens.node.name
    if grow:
        f0, f1, s0 = grow
        sx, sy, sz = size
        o.scale = (s0, s0, 1); o.keyframe_insert('scale', frame=f0)
        o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f1)
    return o, m


def fire_cloud(name, coll, center=POOL_C, size=(30, 18, 3.2), ign=IGN, f0=30, f_full=52, seed=0):
    """Flame front racing out from the ignition point through the (now burning) vapour layer.
    Burn mask = smoothstep on (R(t) - dist(P, ign)); R keyed per frame. Behind the front: tall turbulent flames."""
    o = C.box(name, size, (center[0], center[1], size[2] / 2), None, coll)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    nd.remove(nd['Principled BSDF'])
    out = nd['Material Output']
    vol = nd.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (0.05, 0.04, 0.035, 1)
    vol.inputs['Blackbody Intensity'].default_value = 0.0
    tc = nd.new('ShaderNodeTexCoord'); geo = nd.new('ShaderNodeNewGeometry')
    sep = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nz = nd.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 0.7; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.66
    mp = nd.new('ShaderNodeMapping'); ln.new(geo.outputs['Position'], mp.inputs['Vector']); ln.new(mp.outputs['Vector'], nz.inputs['Vector'])
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=1)
    mp.inputs['Location'].default_value = (0, 0, -60.0); mp.inputs['Location'].keyframe_insert('default_value', frame=201)
    nz.inputs['W'].default_value = 0.0; nz.inputs['W'].keyframe_insert('default_value', frame=1)
    nz.inputs['W'].default_value = 12.0; nz.inputs['W'].keyframe_insert('default_value', frame=201)
    M = lambda op, a, b=None: _nm(nd, ln, op, a, b).outputs[0]
    # distance to ignition point (world)
    vm = nd.new('ShaderNodeVectorMath'); vm.operation = 'DISTANCE'
    ln.new(geo.outputs['Position'], vm.inputs[0]); vm.inputs[1].default_value = tuple(ign)
    rnode = _nm(nd, ln, 'SUBTRACT', 0.0, vm.outputs['Value'])          # input0 = R(t) keyed
    burn = M('MINIMUM', M('MAXIMUM', M('DIVIDE', rnode.outputs[0], 2.5), 0.0), 1.0)
    front = M('MULTIPLY', burn, M('MAXIMUM', M('SUBTRACT', 1.0, M('DIVIDE', rnode.outputs[0], 6.0)), 0.25))
    # radial footprint of the cloud + flame height profile (taller where burnt longer)
    dx = M('SUBTRACT', sep.outputs['X'], 0.5); dy = M('SUBTRACT', sep.outputs['Y'], 0.5)
    r2 = M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dy, dy))
    radial = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, M('DIVIDE', r2, 0.21)), 0.0), 0.6)
    z = sep.outputs['Z']
    hlim = M('MULTIPLY', M('ADD', 0.12, M('MULTIPLY', burn, 0.8)), M('ADD', 0.35, M('MULTIPLY', nz.outputs['Fac'], 1.3)))
    height = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, M('DIVIDE', z, hlim)), 0.0), 1.4)
    nzc = M('MAXIMUM', M('SUBTRACT', nz.outputs['Fac'], 0.5), 0.0)
    dens = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', radial, height), M('MULTIPLY', nzc, burn)), 14.0)
    ln.new(dens, vol.inputs['Density'])
    # emission: hot (white-yellow) at the front and low, orange-red higher up
    ramp = nd.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.6, 0.06, 0.0, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (1.0, 0.85, 0.45, 1)
    e = cr.elements.new(0.45); e.color = (1.0, 0.36, 0.02, 1)
    heat = M('MINIMUM', M('ADD', M('MULTIPLY', front, 0.8), M('MULTIPLY', M('SUBTRACT', 1.0, z), 0.35)), 1.0)
    ln.new(heat, ramp.inputs['Fac'])
    ln.new(ramp.outputs['Color'], vol.inputs['Emission Color'])
    ln.new(M('MULTIPLY', dens, M('ADD', 1.5, M('MULTIPLY', front, 8.0))), vol.inputs['Emission Strength'])
    ln.new(vol.outputs['Volume'], out.inputs['Volume'])
    o.data.materials.append(m)
    # key R(t): 0 before f0, races out to cover the cloud by f_full (fast, slight ease-in)
    Rmax = 32.0
    inp = rnode.inputs[0]
    for f in range(1, 201):
        u = 0 if f < f0 else min(1.0, (f - f0) / max(1, f_full - f0))
        inp.default_value = -1.0 if f < f0 else Rmax * (u ** 1.3) + 0.6
        inp.keyframe_insert('default_value', frame=f)
    for fc in C.fcurves(m.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return o, m


def fireball(name, coll, loc, f0, f1, r0=1.5, r1=9.0, rise=10.0):
    """Rising, expanding fireball: sphere-masked turbulent emissive volume that darkens to smoke."""
    o = C.sphere(name, 1.0, loc, None, coll, seg=24, rings=12)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    nd.remove(nd['Principled BSDF'])
    out = nd['Material Output']
    vol = nd.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (0.03, 0.025, 0.02, 1)
    tc = nd.new('ShaderNodeTexCoord')
    nz = nd.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.6
    ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['W'].default_value = 0.0; nz.inputs['W'].keyframe_insert('default_value', frame=f0)
    nz.inputs['W'].default_value = 4.0; nz.inputs['W'].keyframe_insert('default_value', frame=f1)
    M = lambda op, a, b=None: _nm(nd, ln, op, a, b).outputs[0]
    vl = nd.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'; ln.new(tc.outputs['Object'], vl.inputs[0])
    sph = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, vl.outputs['Value']), 0.0), 0.7)
    nzc = M('MAXIMUM', M('SUBTRACT', M('ADD', nz.outputs['Fac'], M('MULTIPLY', sph, 0.35)), 0.55), 0.0)
    dens = M('MULTIPLY', M('MULTIPLY', sph, nzc), 14.0)
    ln.new(dens, vol.inputs['Density'])
    core = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, M('MULTIPLY', vl.outputs['Value'], 1.15)), 0.0), 1.5)
    ramp = nd.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].color = (0.5, 0.05, 0.0, 1); cr.elements[1].color = (1.0, 0.8, 0.4, 1)
    cr.elements.new(0.5).color = (1.0, 0.33, 0.02, 1)
    ln.new(core, ramp.inputs['Fac'])
    ln.new(ramp.outputs['Color'], vol.inputs['Emission Color'])
    hot = nd.new('ShaderNodeValue')
    em = M('MULTIPLY', M('MULTIPLY', dens, M('POWER', core, 1.3)), hot.outputs[0])
    ln.new(em, vol.inputs['Emission Strength'])
    ln.new(vol.outputs['Volume'], out.inputs['Volume'])
    o.data.materials.append(m)
    L0 = Vector(loc)
    for f in range(f0 - 1, f1 + 1):
        u = max(0.0, (f - f0) / max(1, f1 - f0))
        r = 0.001 if f < f0 else r0 + (r1 - r0) * (1 - (1 - u) ** 2.2)
        o.scale = (r, r, r * 0.85); o.location = L0 + Vector((0, 0, rise * u ** 1.2 + r * 0.5))
        o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f)
        hot.outputs[0].default_value = 14.0 * (1 - u) ** 1.4 + 1.2
        hot.outputs[0].keyframe_insert('default_value', frame=f)
    return o, m


# ------------------------------------------------------------------ props
def bucket(name, coll, col=(0.1, 0.35, 0.8), metal=False, r=0.15, h=0.3):
    m = C.mat('bucket_metal', (0.6, 0.6, 0.62), metal=0.9, rough=0.35) if metal else C.mat(name + '_m', col, rough=0.45)
    b = C.cyl(name, r, h, (0, 0, 0), m, coll, verts=24, r2=r * 0.78)
    # open top: inner dark disc
    C.cyl(name + '_in', r * 0.93, 0.005, (0, 0, h / 2 - 0.01), C.mat('bucket_in', (0.02, 0.02, 0.02), rough=0.7), coll, verts=24).parent = b
    hd = bpy.data.curves.new(name + '_hdl', 'CURVE'); hd.dimensions = '3D'
    sp = hd.splines.new('POLY'); sp.points.add(8)
    for i in range(9):
        a = math.pi * i / 8
        sp.points[i].co = (r * math.cos(a), 0, h / 2 + 0.12 * math.sin(a), 1)
    hd.bevel_depth = 0.004
    ho = C.new_obj(name + '_hdl', hd, coll); ho.data.materials.append(C.mat('bucket_metal', (0.6, 0.6, 0.62), metal=0.9, rough=0.35))
    ho.parent = b
    return b


def jerrycan(name, coll, col=(0.9, 0.7, 0.05)):
    m = C.mat(name + '_m', col, rough=0.45)
    b = C.box(name, (0.17, 0.3, 0.36), (0, 0, 0), m, coll, bevel=0.02)
    h = C.box(name + '_h', (0.05, 0.14, 0.04), (0, -0.04, 0.2), m, coll); h.parent = b
    return b


def bike(name, coll, loc, yaw=0.0, col=(0.05, 0.05, 0.06), lit=True):
    """Simple generic commuter motorbike (no brand)."""
    root = empty(name, loc, coll)
    pm = paint(name + '_p', (0.55, 0.03, 0.03), rough=0.3)
    blk = C.mat('bk_black', (0.02, 0.02, 0.02), rough=0.55)
    chrome = C.mat('chrome', (0.8, 0.8, 0.82), metal=1.0, rough=0.12)
    for x in (-0.65, 0.65):
        w = C.cyl(name + '_w%.1f' % x, 0.3, 0.09, (x, 0, 0.3), blk, coll, verts=28, rot=(math.pi / 2, 0, 0))
        C.cyl(name + '_hub%.1f' % x, 0.12, 0.1, (x, 0, 0.3), chrome, coll, verts=16, rot=(math.pi / 2, 0, 0))
    C.box(name + '_tank', (0.5, 0.26, 0.2), (0.15, 0, 0.78), pm, coll, bevel=0.06)
    C.box(name + '_seat', (0.6, 0.24, 0.08), (-0.3, 0, 0.8), blk, coll, bevel=0.03)
    C.box(name + '_eng', (0.38, 0.22, 0.28), (0.0, 0, 0.45), blk, coll, bevel=0.03)
    bar(name + '_fork', (0.65, 0, 0.3), (0.5, 0, 0.95), 0.025, chrome, coll)
    bar(name + '_hbar', (0.5, -0.33, 0.98), (0.5, 0.33, 0.98), 0.015, chrome, coll)
    ex = C.cyl(name + '_exh', 0.045, 0.75, (-0.35, -0.16, 0.32), chrome, coll, verts=16, rot=(0, math.pi / 2 - 0.12, 0))
    hl = emit_mat('bk_head', (1.0, 0.95, 0.85), 15.0 if lit else 0.0)
    C.cyl(name + '_hl', 0.08, 0.06, (0.58, 0, 0.93), hl, coll, verts=16, rot=(0, math.pi / 2, 0))
    kids = [o for o in coll.objects if o.name.startswith(name + '_') and o.parent is None]
    parent(kids, root)
    root.rotation_euler = (0, 0, math.radians(yaw))
    return root


# ------------------------------------------------------------------ crowd
# clothed variants of the towel-only tman/twoman textures (original Rocketbox outfits, MIT)
for _r, _b in (('tman', 'tmanc'), ('twoman', 'twomanc')):
    rb.SRC[_b] = rb.SRC[_r]; rb.BUILD[_b] = rb.BUILD[_r]; rb.GROUND[_b] = rb.GROUND[_r]
    if _r in rb.SEX:
        rb.SEX[_b] = rb.SEX[_r]
CROWD_ROLES = ['byst1', 'byst2', 'guest', 'tmanc', 'jeweller', 'cop2', 'judge', 'twomanc', 'lady', 'cust']


def silhouette(ch_name):
    sil = C.mat('silhouette', (0.015, 0.012, 0.01), rough=0.8)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(ch_name + '_'):
            for i in range(len(o.material_slots)):
                o.material_slots[i].material = sil


def person(coll, role, name, xy, yaw, clip='m_idle_look_around_01', f_len=200, prop=None, z=0.0, offset=0):
    ch = rb.Char(role, coll, name=name)
    ch.place(1, xy, yaw_deg=yaw, z=z)
    if ch.sex == 'f' and clip.startswith('m_'):
        fc = 'f' + clip[1:]
        clip = fc if os.path.exists(rb.RB + 'Animations/' + rb.ANIM_DIRS[1] + '/' + fc + '.max.fbx') or \
            os.path.exists(rb.RB + 'Animations/' + rb.ANIM_DIRS[0] + '/' + fc + '.max.fbx') else clip
    ch.play(clip, 1, f_len + 10, blend=1, offset=offset)
    if prop is not None:
        rb.hold(ch, prop, 'R', offset=(0.0, 0.02, -0.12), rot=(0, 0, 90))
    return ch


def lamps_scale(k):
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.data.energy *= k
