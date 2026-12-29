"""3dhub 'last coach X' reel: Indian-style blue coaches, broad-gauge track, station, countryside.  Generic, no real branding.
World: Z up, metres, rail top z=0.  Train runs along +X on track centre y=0.  Platform on the y<0 side."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectcoal/scripts')
from coal_lib import *
import coal_lib
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler
from pm_base import smooth

P = '/home/user/projecttrain'; OUT = P + '/renders/frames'
G = 1.676 / 2; CL = 21.0; GAP = 0.9; W2 = 1.62; PLAT_Z = 0.84; PLAT_Y = -1.95
PITCH = CL + GAP


def setup_t(res=0.6, spp=10, exp=0.0, frame_end=300):
    s = coal_lib.setup(res=res, spp=spp, exp=exp, frame_end=frame_end, world=(0.02, 0.02, 0.02))
    s.cycles.max_bounces = 5
    return s


def painted(name, col, rough=0.35, grime=0.35, metal=0.0, streak=True, dirt=(0.16, 0.12, 0.085)):
    """Coach paint: colour + noise grime, darker/dustier toward the bottom, slight clearcoat."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = C.mat(name, col, rough=rough, metal=metal, coat=0.25)
    nd, ln = m.node_tree.nodes, m.node_tree.links; p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 1.2, 0.25 if streak else 1.2)
    ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3.0; ns.inputs['Detail'].default_value = 8.0; ns.inputs['Roughness'].default_value = 0.7
    ln.new(tc.outputs['Object'], mp.inputs['Vector']); ln.new(mp.outputs['Vector'], ns.inputs['Vector'])
    sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Object'], sx.inputs[0])
    hz = nd.new('ShaderNodeMapRange'); hz.inputs[1].default_value = 0.8; hz.inputs[2].default_value = 2.6; hz.inputs[3].default_value = 0.55; hz.inputs[4].default_value = 0.0
    ln.new(sx.outputs['Z'], hz.inputs[0])
    nr = nd.new('ShaderNodeMapRange'); nr.inputs[1].default_value = 0.42; nr.inputs[2].default_value = 0.75; nr.inputs[3].default_value = 0.0; nr.inputs[4].default_value = 1.0
    ln.new(ns.outputs[0], nr.inputs[0])
    ad = nd.new('ShaderNodeMath'); ad.operation = 'ADD'; ln.new(nr.outputs[0], ad.inputs[0]); ln.new(hz.outputs[0], ad.inputs[1])
    ml = nd.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.use_clamp = True; ml.inputs[1].default_value = grime; ln.new(ad.outputs[0], ml.inputs[0])
    mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = tuple(col) + (1,); mx.inputs[7].default_value = tuple(dirt) + (1,)
    ln.new(ml.outputs[0], mx.inputs['Factor']); ln.new(mx.outputs[2], p.inputs['Base Color'])
    rr = nd.new('ShaderNodeMapRange'); rr.inputs[3].default_value = rough; rr.inputs[4].default_value = 0.85; ln.new(ml.outputs[0], rr.inputs[0]); ln.new(rr.outputs[0], p.inputs['Roughness'])
    return m


def mats():
    return dict(blue=painted('c_blue', (0.018, 0.055, 0.21)), light=painted('c_light', (0.16, 0.34, 0.55)), roof=painted('c_roof', (0.30, 0.30, 0.31), rough=0.6, grime=0.6),
                yel=painted('c_yel', (0.95, 0.62, 0.02), rough=0.4, grime=0.22), wht=painted('c_wht', (0.85, 0.85, 0.82), grime=0.25),
                dark=C.mat('c_dark', (0.02, 0.02, 0.022), rough=0.7), steel=C.mat('c_steel', (0.33, 0.33, 0.34), rough=0.38, metal=0.9),
                glass=C.mat('c_glass', (0.015, 0.02, 0.028), rough=0.06, spec=0.8), red=C.mat('c_red', (0.6, 0.02, 0.015), rough=0.35, coat=0.5),
                under=painted('c_under', (0.02, 0.019, 0.018), rough=0.8, grime=0.8, dirt=(0.075, 0.055, 0.04)), rub=C.mat('c_rub', (0.03, 0.03, 0.03), rough=0.85))


def profile(n=14):
    """Coach cross-section (y,z), counter-clockwise: tumblehome sides, elliptical roof."""
    pts = [(-W2 + 0.06, 1.02), (W2 - 0.06, 1.02), (W2, 1.35), (W2, 2.95)]
    for i in range(1, n):
        a = math.pi * i / n
        pts.append((W2 * math.cos(a) , 2.95 + 1.02 * math.sin(a) ** 0.85))
    pts.append((-W2, 2.95)); pts.append((-W2, 1.35))
    return pts


def _join(objs, name, coll):
    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    for o in objs:
        o.select_set(True)
        for md in list(o.modifiers):
            bpy.context.view_layer.objects.active = o
            try:
                bpy.ops.object.modifier_apply(modifier=md.name)
            except Exception:
                pass
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)
    return o


_MASTER = {}


def coach_mesh(coll, M):
    """One coach, origin at the centre of its underside on the rails; joined to a single mesh for instancing."""
    if 'coach' in _MASTER:
        return _MASTER['coach']
    prof = profile(); L = CL / 2
    me = bpy.data.meshes.new('cbody'); bm = bmesh.new()
    a = [bm.verts.new((-L, y, z)) for y, z in prof]; b = [bm.verts.new((L, y, z)) for y, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((a[i], b[i], b[j], a[j])) ; f.smooth = 3 <= i <= n - 3
        f.material_index = 1 if 3 <= i <= n - 3 else 0
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(M['blue']); me.materials.append(M['roof'])
    body = bpy.data.objects.new('cbody', me); coll.objects.link(body)
    ob = [body]; add = ob.append
    for sy in (-1, 1):
        y = sy * (W2 + 0.004)
        add(C.box('band', (CL - 0.1, 0.012, 0.98), (0, y, 2.36), M['light'], coll))
        add(C.box('lin1', (CL - 0.1, 0.016, 0.035), (0, y, 1.85), M['wht'], coll)); add(C.box('lin2', (CL - 0.1, 0.016, 0.035), (0, y, 2.87), M['wht'], coll))
        add(C.box('gut', (CL, 0.05, 0.04), (0, sy * (W2 + 0.01), 2.98), M['roof'], coll))
        for k in range(9):                                     # window bays
            x = -L + 3.35 + k * 1.79
            for dx in (-0.37, 0.37):
                add(C.box('wf', (0.68, 0.03, 0.74), (x + dx, sy * (W2 + 0.008), 2.34), M['steel'], coll, bevel=0.012))
                add(C.box('wg', (0.58, 0.034, 0.64), (x + dx, sy * (W2 + 0.010), 2.34), M['glass'], coll))
                for q in range(5):
                    add(C.box('wb', (0.58, 0.012, 0.014), (x + dx, sy * (W2 + 0.030), 2.10 + q * 0.12), M['steel'], coll))
        for sx in (-1, 1):                                     # doors, handrails, steps
            x = sx * (L - 0.85)
            add(C.box('df', (0.92, 0.03, 1.98), (x, sy * (W2 + 0.006), 2.02), M['dark'], coll))
            add(C.box('dr', (0.82, 0.035, 1.9), (x, sy * (W2 + 0.010), 2.02), M['blue'], coll, bevel=0.01))
            add(C.box('dw', (0.42, 0.04, 0.55), (x, sy * (W2 + 0.012), 2.45), M['glass'], coll))
            for dx in (-0.52, 0.52):
                add(C.cyl('hr', 0.016, 1.1, (x + dx, sy * (W2 + 0.06), 1.75), M['steel'], coll, verts=8))
            for q in range(3):
                add(C.box('st', (0.7, 0.24, 0.03), (x, sy * (W2 - 0.16), 0.95 - q * 0.24), M['steel'], coll))
            for dx in (-0.36, 0.36):
                add(C.box('stp', (0.03, 0.22, 0.62), (x + dx, sy * (W2 - 0.16), 0.74), M['under'], coll))
        add(C.box('sole', (CL, 0.08, 0.26), (0, sy * (W2 - 0.12), 0.95), M['under'], coll))
    for x in (-L + 4, -L + 8, 0.0, L - 8, L - 4):                # roof vents
        add(C.cyl('vent', 0.17, 0.12, (x, 0.5, 3.93), M['roof'], coll, verts=16)); add(C.cyl('vent', 0.17, 0.12, (x, -0.5, 3.93), M['roof'], coll, verts=16))
    add(C.box('batt', (2.4, 2.2, 0.5), (1.6, 0, 0.62), M['under'], coll, bevel=0.03)); add(C.box('tank', (1.6, 2.0, 0.42), (-2.4, 0, 0.66), M['under'], coll, bevel=0.05))
    for sx in (-1, 1):                                           # bogies
        cx = sx * (L - 3.3)
        for sy in (-1, 1):
            add(C.box('bf', (3.3, 0.13, 0.2), (cx, sy * 1.03, 0.60), M['under'], coll, bevel=0.03))
            for dx in (-1.45, 1.45):
                add(C.cyl('wh', 0.455, 0.12, (cx + dx, sy * 0.80, 0.455), M['steel'], coll, verts=36, rot=(math.pi / 2, 0, 0)))
                add(C.cyl('fl', 0.49, 0.03, (cx + dx, sy * 0.735, 0.455), M['steel'], coll, verts=36, rot=(math.pi / 2, 0, 0)))
                add(C.box('ax', (0.26, 0.2, 0.26), (cx + dx, sy * 1.03, 0.47), M['under'], coll, bevel=0.03))
                add(C.cyl('sp', 0.10, 0.3, (cx + dx * 0.72, sy * 1.03, 0.80), M['under'], coll, verts=14))
        for dx in (-1.45, 1.45):
            add(C.cyl('axl', 0.08, 1.7, (cx + dx, 0, 0.455), M['under'], coll, verts=12, rot=(math.pi / 2, 0, 0)))
        add(C.box('bol', (0.6, 2.0, 0.22), (cx, 0, 0.72), M['under'], coll, bevel=0.03))
        x = sx * L                                               # end: gangway + buffers + coupler
        add(C.box('gw', (0.32, 1.05, 2.15), (x + sx * 0.14, 0, 2.25), M['rub'], coll, bevel=0.05))
    m = _join(ob, 'coach_master', coll)
    _MASTER['coach'] = m.data
    bpy.data.objects.remove(m)
    return _MASTER['coach']


def add_buffers(root, x, sx, coll, M, hook=True):
    for sy in (-0.98, 0.98):
        for o in (C.cyl('bufs', 0.10, 0.45, (x + sx * 0.2, sy, 1.10), M['under'], coll, verts=20, rot=(0, math.pi / 2, 0)),
                  C.cyl('bufh', 0.23, 0.05, (x + sx * 0.44, sy, 1.10), M['steel'], coll, verts=36, rot=(0, math.pi / 2, 0))):
            o.parent = root
    b = C.box('headstock', (0.12, 3.0, 0.34), (x + sx * 0.03, 0, 1.08), M['under'], coll, bevel=0.02); b.parent = root
    if hook:
        for o in coupling(coll, M, x + sx * 0.1, sx, hang=True):
            o.parent = root


def torus(name, R, r, loc, m, coll, rot=(0, 0, 0), sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=28, minor_segments=10, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = sc
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o); o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def coupling(coll, M, x, sx, hang=True):
    """Draw hook + screw-coupling links."""
    out = [C.box('hk', (0.4, 0.09, 0.14), (x + sx * 0.16, 0, 1.08), M['steel'], coll, bevel=0.03), C.box('hk2', (0.08, 0.09, 0.22), (x + sx * 0.36, 0, 1.13), M['steel'], coll, bevel=0.03)]
    if hang:
        out.append(torus('lnk', 0.13, 0.024, (x + sx * 0.27, 0, 0.94), M['steel'], coll, rot=(0, math.pi / 2, 0), sc=(1.5, 0.8, 1)))
        out.append(torus('lnk2', 0.12, 0.024, (x + sx * 0.27, 0, 0.68), M['steel'], coll, rot=(math.pi / 2, 0, 0), sc=(0.8, 1.5, 1)))
    return out


def xmark(root, x, coll, M, sx=-1, show=True):
    """The painted X covering the end wall, tail lamp, LV board, ladder.  x = end-wall plane, sx = outward direction."""
    out = {}
    pl = C.box('endplate', (0.42, 1.25, 2.3), (x + sx * 0.12, 0, 2.2), M['blue'], coll, bevel=0.02); pl.parent = root      # closed gangway shutter
    fx = x + sx * 0.335
    pan = C.box('endpan', (0.40, 3.02, 2.42), (x + sx * 0.12, 0, 2.28), M['blue'], coll, bevel=0.05); pan.parent = root
    for q in range(4):                                         # pressed ribs
        r = C.box('rib', (0.02, 0.03, 2.3), (x + sx * 0.322, -1.2 + q * 0.8, 2.28), M['blue'], coll, bevel=0.008); r.parent = root
    X = []
    if show:
        LN = 3.05; ang = math.atan2(2.1, 2.5)
        for k, s in enumerate((-1, 1)):
            b = C.box('X%d' % k, (0.012, LN, 0.30), (fx + sx * 0.004 * (k + 1), 0, 2.32), M['yel'], coll, rot=(s * ang, 0, 0)); b.parent = root; X.append(b)
    out['X'] = X
    # tail lamp: bracket + housing + red lens
    lx, ly, lz = x + sx * 0.36, 0.0, 1.32
    for o in (C.box('tlb', (0.16, 0.26, 0.05), (lx, ly, lz - 0.17), M['steel'], coll), C.box('tlh', (0.16, 0.26, 0.32), (lx, ly, lz), M['dark'], coll, bevel=0.03),
              C.cyl('tlr', 0.115, 0.05, (lx + sx * 0.09, ly, lz), M['steel'], coll, verts=36, rot=(0, math.pi / 2, 0))):
        o.parent = root
    lm = emit_mat('tail_red', (1.0, 0.02, 0.01), 0.35)
    ln = C.sphere('tll', 0.095, (lx + sx * 0.10, ly, lz), lm, coll, scale=(0.45, 1, 1)); ln.parent = root
    out['lamp'] = ln; out['lamp_m'] = lm; out['lamp_loc'] = Vector((lx + sx * 0.14, ly, lz))
    # LV board, hanging lower right
    by = sx * 1.02
    bd = C.box('lv', (0.03, 0.46, 0.40), (x + sx * 0.37, by, 1.50), M['yel'], coll, bevel=0.01); bd.parent = root
    fr = C.box('lvf', (0.026, 0.50, 0.44), (x + sx * 0.362, by, 1.50), M['dark'], coll, bevel=0.01); fr.parent = root
    t = C.text3d('lvt', 'LV', (x + sx * 0.388, by, 1.50), size=0.34, m=M['dark'], coll=coll, rot=(math.pi / 2, 0, sx * math.pi / 2), extrude=0.002)
    t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.parent = root
    out['lv_loc'] = Vector((x + sx * 0.39, by, 1.50)); out['lv'] = [bd, fr, t]
    for q in range(7):                                         # ladder
        r = C.cyl('rung', 0.013, 0.34, (x + sx * 0.36, -sx * 1.28, 1.5 + q * 0.30), M['steel'], coll, verts=8, rot=(math.pi / 2, 0, 0)); r.parent = root
    for dy in (-0.17, 0.17):
        r = C.cyl('lad', 0.016, 2.1, (x + sx * 0.36, -sx * 1.28 + dy, 2.4), M['steel'], coll, verts=8); r.parent = root
    for sy in (-1, 1):
        r = C.cyl('erail', 0.018, 0.9, (x + sx * 0.39, sy * 0.70, 1.75), M['steel'], coll, verts=8); r.parent = root
    t = C.text3d('cno', '3DH 20481', (x + sx * 0.334, -sx * 0.0, 3.28), size=0.15, m=M['wht'], coll=coll, rot=(math.pi / 2, 0, sx * math.pi / 2), extrude=0.002)
    t.data.align_x = 'CENTER'; t.parent = root
    add_buffers(root, x + sx * 0.12, sx, coll, M)
    return out


def loco(coll, M, x, root):
    """Generic red/cream electric locomotive, 18 m, rear buffer face at x."""
    red = painted('l_red', (0.48, 0.03, 0.025)); cream = painted('l_cream', (0.8, 0.72, 0.52))
    c = x + 9.3; obs = [C.box('lb', (17.6, 3.05, 2.35), (c, 0, 2.25), red, coll, bevel=0.22), C.box('lr', (16.6, 2.6, 0.35), (c, 0, 3.52), M['roof'], coll, bevel=0.12),
                        C.box('lsk', (17.0, 2.7, 0.5), (c, 0, 0.9), M['under'], coll, bevel=0.05), C.box('lw', (0.05, 2.3, 0.75), (c + 8.80, 0, 2.75), M['glass'], coll),
                        C.box('lw2', (0.05, 2.3, 0.75), (c - 8.80, 0, 2.75), M['glass'], coll)]
    for sy in (-1, 1):
        obs.append(C.box('ls', (17.3, 0.02, 0.42), (c, sy * 1.535, 1.9), cream, coll))
        for k in range(6):
            obs.append(C.box('lg', (1.1, 0.03, 0.6), (c - 5 + k * 2, sy * 1.53, 2.75), M['dark'], coll))
        for dx in (-6.5, -4.6, -2.7, 2.7, 4.6, 6.5):
            obs.append(C.cyl('lwh', 0.54, 0.13, (c + dx, sy * 0.80, 0.54), M['steel'], coll, verts=32, rot=(math.pi / 2, 0, 0)))
            obs.append(C.box('lbx', (1.7, 0.14, 0.3), (c + dx, sy * 1.06, 0.62), M['under'], coll, bevel=0.03))
    for k in (-1, 1):                                          # pantograph (raised diamond)
        obs.append(bar('pg', (c + 4.5 + k * 0.9, 0, 3.75), (c + 4.5, 0, 5.45), 0.05, M['steel'], coll))
    obs.append(C.box('pgh', (0.3, 1.7, 0.06), (c + 4.5, 0, 5.48), M['steel'], coll))
    for o in obs:
        o.parent = root


def train(coll, M, n=4, tail_x=0.0, show_x=True, with_loco=False, name='train', detail_tail=True, buffers_rear=False):
    """n coaches; rear end-wall of the last coach at tail_x (train extends to +X).  Returns root empty + tail parts."""
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    me = coach_mesh(coll, M)
    for k in range(n):
        o = bpy.data.objects.new('%s_c%d' % (name, k), me); coll.objects.link(o)
        o.location = (tail_x + CL / 2 + k * PITCH, 0, 0); o.parent = root
        if k:
            add_buffers(root, tail_x + k * PITCH, -1, coll, M, hook=False); add_buffers(root, tail_x + k * PITCH - GAP, 1, coll, M, hook=False)
    T = dict(root=root)
    if detail_tail:
        T.update(xmark(root, tail_x, coll, M, -1, show_x))
    elif buffers_rear:
        add_buffers(root, tail_x, -1, coll, M)
    if with_loco:
        loco(coll, M, tail_x + n * PITCH, root)
    return T


def roll(root, f0, f1, x0, x1, ease=None):
    """Move a train; linear unless ease(u) given."""
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        root.location.x = x0 + (x1 - x0) * (ease(u) if ease else u)
        root.location.z = 0.004 * math.sin(f * 0.9); root.keyframe_insert('location', frame=f)
    set_interp(root, 'LINEAR')


# ------------------------------------------------------------------ track, ground, wires
def inst(name, me, coll, loc, rot=(0, 0, 0), sc=(1, 1, 1)):
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = sc; return o


def rail_mesh(coll, M, L):
    p = [(-0.07, -0.16), (0.07, -0.16), (0.07, -0.14), (0.012, -0.115), (0.012, -0.045), (0.036, -0.03), (0.036, -0.004), (0.028, 0.0), (-0.028, 0.0), (-0.036, -0.004), (-0.036, -0.03), (-0.012, -0.045), (-0.012, -0.115), (-0.07, -0.14)]
    me = bpy.data.meshes.new('rail'); bm = bmesh.new()
    a = [bm.verts.new((-L / 2, y, z)) for y, z in p]; b = [bm.verts.new((L / 2, y, z)) for y, z in p]
    for i in range(len(p)):
        j = (i + 1) % len(p); f = bm.faces.new((a[i], b[i], b[j], a[j])); f.material_index = 1 if i in (6, 7, 8) else 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(rust_rail()); me.materials.append(C.mat('rail_top', (0.72, 0.72, 0.74), rough=0.16, metal=1.0))
    return me


def rust_rail():
    return painted('rail_rust', (0.13, 0.06, 0.03), rough=0.8, grime=0.6)


def ballast_mat():
    return pbr('ballast', 'gravel_stones', scale=0.55, tint=(0.62, 0.58, 0.54), bump=0.9)


def track(coll, M, y=0.0, x0=-120, x1=160, stones=0, seed=1, near=(-12, 12)):
    L = x1 - x0; xc = (x0 + x1) / 2
    me = rail_mesh(coll, M, L)
    for s in (-1, 1):
        inst('rail', me, coll, (xc, y + s * (G + 0.036), 0))
    # ballast bed (trapezoid)
    b = bpy.data.meshes.new('bed'); bm = bmesh.new(); pf = [(-3.1, -0.75), (3.1, -0.75), (1.95, -0.235), (-1.95, -0.235)]
    nx = int(L / 2)
    rnd = random.Random(seed)
    rows = [[bm.verts.new((x0 + L * i / nx, y + yy + (rnd.uniform(-0.05, 0.05) if k > 1 else 0), z + rnd.uniform(-0.02, 0.02))) for k, (yy, z) in enumerate(pf)] for i in range(nx + 1)]
    for i in range(nx):
        for k in range(1, 4):
            q = (k + 1) % 4; bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][q], rows[i][q]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(b); bm.free(); b.materials.append(ballast_mat())
    inst('bed', b, coll, (0, 0, 0))
    sl = C.box('slp0', (0.25, 2.75, 0.2), (0, 0, 0), pbr('sleeper', 'dirty_concrete', scale=0.8, tint=(0.62, 0.60, 0.56), bump=0.4), coll, bevel=0.03)
    sme = sl.data; clip = C.box('clip0', (0.16, 0.12, 0.03), (0, 0, 0), rust_rail(), coll, bevel=0.01); cme = clip.data
    md = [m for m in sl.modifiers]
    bpy.context.view_layer.update()
    n = int(L / 0.62)
    for i in range(n):
        x = x0 + i * 0.62
        o = inst('slp', sme, coll, (x, y, -0.262)); o.scale = sl.scale
        if abs(x) < 26:
            for s in (-1, 1):
                for d in (-0.13, 0.2):
                    inst('clp', cme, coll, (x, y + s * (G + 0.036) + d - 0.035, -0.145)).scale = clip.scale
    sl.hide_render = clip.hide_render = True
    if stones:                                                  # loose 3D ballast near camera
        ms = []
        for k in range(6):
            mm = bpy.data.meshes.new('st%d' % k); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
            r2 = random.Random(k)
            for v in bm.verts:
                v.co *= r2.uniform(0.62, 1.1); v.co.z *= 0.75
            bm.to_mesh(mm); bm.free()
            g = r2.uniform(0.75, 1.25); mt = pbr('stone%d' % k, 'gravel_stones', scale=3.0, tint=(0.42 * g, 0.385 * g, 0.35 * g), bump=0.4); mm.materials.append(mt); ms.append(mm)
        for i in range(stones):
            x = rnd.uniform(*near); yy = rnd.uniform(-2.5, 2.5)
            if abs(abs(yy) - G - 0.036) < 0.11:
                continue
            on_slp = abs(((x - x0) + 0.31) % 0.62 - 0.31) < 0.15 and abs(yy) < 1.4
            if on_slp and rnd.random() < 0.93:
                continue
            z = -0.215 if abs(yy) < 1.95 else -0.235 - (abs(yy) - 1.95) * 0.45
            sc = rnd.uniform(0.022, 0.048)
            inst('stn', rnd.choice(ms), coll, (x, y + yy, z + rnd.uniform(-0.01, 0.015)), (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6)), (sc, sc, sc))


def ohe(coll, M, x0=-120, x1=160, y=3.3, step=45, first=-100, wires=True):
    st = C.mat('ohe', (0.42, 0.43, 0.44), rough=0.5, metal=0.7)
    x = first
    while x < x1:
        C.box('mast', (0.22, 0.22, 7.6), (x, y, 3.2), st, coll)
        bar('arm', (x, y, 6.5), (x, 0.0, 6.3), 0.06, st, coll); bar('arm2', (x, y, 5.5), (x, 0.2, 6.25), 0.05, st, coll)
        x += step
    if wires:
        for z in (5.55, 6.4):
            bar('wire', (x0, 0, z), (x1, 0, z), 0.018, C.mat('wire', (0.05, 0.05, 0.05), rough=0.5), coll)


_TREE = {}


def _gltf_objs(slug, coll):
    if slug not in _TREE:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=PH + 'models/%s/%s.gltf' % (slug, slug))
        new = [o for o in bpy.data.objects if o not in before]
        c = bpy.data.collections.new('src_' + slug)
        for o in new:
            for k in list(o.users_collection):
                k.objects.unlink(o)
            c.objects.link(o)
        _TREE[slug] = c
    return _TREE[slug]


def scatter(slug, coll, pts):
    """Collection instances of a Poly Haven model: pts = [(x,y,z,scale,yaw)]."""
    c = _gltf_objs(slug, coll)
    for x, y, z, sc, yaw in pts:
        e = bpy.data.objects.new('i_' + slug, None); coll.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = c
        e.location = (x, y, z); e.scale = (sc,) * 3; e.rotation_euler = (0, 0, yaw)


def fields(coll, seed=3, trees=26, near_y=9, both=True, grass=True, xr=(-90, 150), ground=True):
    if ground:
        C.plane('ground', 700, 700, (0, 0, -0.76), pbr('grassland', 'leafy_grass', scale=0.22, tint=(0.40, 0.62, 0.24), bump=0.6), coll)
    rnd = random.Random(seed)
    pts = []
    for k in range(trees):
        s = rnd.choice((-1, 1)) if both else 1
        pts.append((rnd.uniform(*xr), s * (near_y + abs(rnd.gauss(0, 22))), -0.76, rnd.uniform(1.0, 1.9), rnd.uniform(0, 6.28)))
    sd = (-1, 1) if both else (1,)
    for k in range(trees * 5):                                  # distant tree line hides the bare horizon
        pts.append((rnd.uniform(xr[0] - 60, xr[1] + 160), rnd.choice(sd) * rnd.uniform(48, 95), -0.9, rnd.uniform(1.9, 3.1), rnd.uniform(0, 6.28)))
    for k in range(trees):                                      # and across the end of the line of sight
        pts.append((xr[1] + rnd.uniform(60, 160), rnd.choice(sd) * rnd.uniform(5, 50), -0.9, rnd.uniform(1.8, 2.8), rnd.uniform(0, 6.28)))
    scatter('tree_small_02', coll, pts)
    if grass:
        scatter('shrub_02', coll, [(rnd.uniform(-25, 45), rnd.choice((-1, 1) if both else (1,)) * rnd.uniform(4.2, 11), -0.76, rnd.uniform(0.7, 1.6), rnd.uniform(0, 6.28)) for _ in range(46)])


# ------------------------------------------------------------------ station
def station(coll, M, x0=-60, x1=90, canopy=(-30, 60), name='3DHUB JN.', people=True, sign_x=6.0, benches=True):
    conc = pbr('plat', 'concrete_floor_worn_001', scale=0.35, tint=(0.8, 0.78, 0.74), bump=0.4)
    wall = pbr('plat_edge', 'dirty_concrete', scale=0.5, tint=(0.75, 0.73, 0.7), bump=0.5)
    L = x1 - x0; xc = (x0 + x1) / 2; D = 9.0
    C.box('plat', (L, D, 1.6), (xc, PLAT_Y - D / 2, PLAT_Z - 0.8), conc, coll)
    C.box('plat_lip', (L, 0.30, 0.10), (xc, PLAT_Y - 0.10, PLAT_Z - 0.045), wall, coll, bevel=0.015)
    yl = painted('plat_y', (0.88, 0.60, 0.03), grime=0.35, streak=False)
    C.box('plat_line', (L, 0.32, 0.012), (xc, PLAT_Y - 0.85, PLAT_Z + 0.004), yl, coll)
    for k in range(int(80 / 0.08)):                              # tactile studs around the hero area only
        pass
    # canopy
    grn = painted('stn_steel', (0.10, 0.20, 0.33), rough=0.45, grime=0.3)
    cx0, cx1 = canopy
    roof = corr_mat('roof_corr', (0.62, 0.64, 0.66))
    for k, (dy, dz, rx) in enumerate(((-1.35, 0.0, 8), (-5.0, 0.0, -8))):
        C.box('can%d' % k, (cx1 - cx0, 3.75, 0.06), ((cx0 + cx1) / 2, PLAT_Y + dy - 0.9, PLAT_Z + 4.25), roof, coll, rot=(math.radians(rx), 0, 0))
    x = cx0 + 2
    lm = emit_mat('tube', (1.0, 0.97, 0.9), 5.0)
    while x < cx1:
        y = PLAT_Y - 4.1
        C.box('pil', (0.28, 0.28, 4.2), (x, y, PLAT_Z + 2.1), grn, coll, bevel=0.02); C.box('pilb', (0.55, 0.55, 0.5), (x, y, PLAT_Z + 0.25), wall, coll, bevel=0.03)
        for s in (-1, 1):
            bar('brk', (x, y, PLAT_Z + 3.3), (x, y + s * 2.6, PLAT_Z + 4.15), 0.10, grn, coll); bar('raf', (x, y, PLAT_Z + 4.0), (x, y + s * 3.4, PLAT_Z + 4.22), 0.12, grn, coll)
        C.box('tb', (1.2, 0.07, 0.06), (x + 3, y + 1.6, PLAT_Z + 3.85), lm, coll)
        x += 6.0
    # building wall behind with doors
    C.box('bldg', (L, 0.4, 5.6), (xc, PLAT_Y - D - 0.2, PLAT_Z + 2.8), pbr('stn_wall', 'painted_plaster_wall', scale=0.3, tint=(0.95, 0.80, 0.55), bump=0.3), coll)
    C.box('bldg_dado', (L, 0.44, 1.1), (xc, PLAT_Y - D - 0.19, PLAT_Z + 0.55), painted('dado', (0.36, 0.10, 0.06), grime=0.3), coll)
    for k in range(int(L / 6)):
        xx = x0 + 3 + k * 6
        C.box('dr', (1.3, 0.5, 2.3), (xx, PLAT_Y - D - 0.17, PLAT_Z + 1.15), C.mat('dr_g', (0.05, 0.16, 0.12), rough=0.5), coll, bevel=0.02)
        C.box('wn', (1.2, 0.5, 1.1), (xx + 3, PLAT_Y - D - 0.17, PLAT_Z + 1.9), M['glass'], coll)
    # name board (yellow, black text)
    if sign_x is not None:
        for d in (-1.35, 1.35):
            C.cyl('sgp', 0.05, 2.6, (sign_x + d, PLAT_Y - 3.0, PLAT_Z + 1.3), grn, coll, verts=12)
        C.box('sgn', (3.4, 0.08, 1.05), (sign_x, PLAT_Y - 3.0, PLAT_Z + 2.3), yl, coll, bevel=0.02)
        t = C.text3d('sgt', name, (sign_x, PLAT_Y - 2.95, PLAT_Z + 2.3), size=0.52, m=M['dark'], coll=coll, rot=(math.pi / 2, 0, math.pi), extrude=0.003)
        t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    for k in range(5):                                          # soft bounce so the shade under the canopy stays readable
        C.area('can_fill%d' % k, (-12 + k * 9, PLAT_Y - 2.6, PLAT_Z + 3.7), 5.0, 130, color=(1.0, 0.95, 0.87), target=(-12 + k * 9, PLAT_Y - 2.2, PLAT_Z))
    if benches:
        scatter('painted_wooden_bench', coll, [(xx, PLAT_Y - 5.6, PLAT_Z, 1.0, 0) for xx in (-14, -3, 12, 24, 36)])


def daylight(strength=0.8, rot=120, sun=3.2, sun_rot=(48, 0, 140), col=(1.0, 0.90, 0.76)):
    kslib.hdri_world('kloofendal_48d_partly_cloudy_puresky', strength=strength, rot=rot)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = 0.02; l.color = col
    o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in sun_rot]
    return o


def night(strength=0.35):
    kslib.hdri_world('qwantani_night_puresky', strength=strength, rot=40)


# ------------------------------------------------------------------ people
def flag(name, coll, col):
    """Signal flag on a stick; cloth ripples (wave + noise keys).  Local: stick along +Z, cloth toward +X."""
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    st = C.cyl(name + '_s', 0.011, 0.78, (0, 0, 0.27), C.mat('stick', (0.42, 0.27, 0.13), rough=0.6), coll, verts=10); st.parent = root
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=28, y_subdivisions=18, size=1.0, location=(0, 0, 0))
    g = bpy.context.object; g.name = name + '_c'
    for c in list(g.users_collection):
        c.objects.unlink(g)
    coll.objects.link(g)
    for v in g.data.vertices:
        x, y = v.co.x + 0.5, v.co.y + 0.5
        v.co = Vector((0.52 * x, 0.0, 0.26 + 0.40 * y - 0.06 * x * x))
    m = C.mat(name + '_m', col, rough=0.75); g.data.materials.append(m)
    m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.0
    for p in g.data.polygons:
        p.use_smooth = True
    g.shape_key_add(name='Basis'); N = 8
    keys = []
    for k in range(N):
        sk = g.shape_key_add(name='w%d' % k); ph = 2 * math.pi * k / N
        for i, v in enumerate(g.data.vertices):
            x = v.co.x / 0.52
            sk.data[i].co = v.co + Vector((-0.03 * x * abs(math.sin(ph)), 0.085 * x * math.sin(5.2 * x - ph + 1.2 * v.co.z) + 0.03 * x * math.sin(11 * x - 2 * ph), 0.02 * x * math.sin(4 * x - ph)))
        keys.append(sk)
    for f in range(1, 200, 2):
        a = (f * 0.42) % N; i = int(a); w = a - i
        for k, sk in enumerate(keys):
            sk.value = (1 - w) if k == i else (w if k == (i + 1) % N else 0.0); sk.keyframe_insert('value', frame=f)
    g.parent = root
    return root


def peaked_cap(name, coll, ch):
    """Station-master style peaked cap (white top, black peak, red band)."""
    r = bpy.data.objects.new(name, None); coll.objects.link(r)
    parts = [C.cyl(name + 'b', 0.103, 0.045, (0, 0, 0.0), C.mat('cap_band', (0.42, 0.02, 0.02), rough=0.6), coll, verts=40),
             C.cyl(name + 't', 0.103, 0.05, (0, 0.004, 0.044), C.mat('cap_top', (0.82, 0.82, 0.8), rough=0.7), coll, verts=40, r2=0.132),
             C.sphere(name + 'd', 0.131, (0, 0.004, 0.068), C.mat('cap_top', (0.82, 0.82, 0.8), rough=0.7), coll, scale=(1, 1, 0.12)),
             C.sphere(name + 'p', 0.10, (0, -0.085, -0.018), C.mat('cap_peak', (0.01, 0.01, 0.012), rough=0.15), coll, scale=(0.86, 0.72, 0.10))]
    for p in parts:
        p.parent = r; p.scale = (p.scale[0] * 1.0, p.scale[1] * 1.14, p.scale[2])
    return r


def look_euler(p, tgt, compat=None):
    q = (Vector(tgt) - Vector(p)).to_track_quat('-Z', 'Y')
    return q.to_euler('XYZ', compat) if compat is not None else q.to_euler('XYZ')
