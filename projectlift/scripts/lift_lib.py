"""3dhub 'Lift ki rassi toot jaye toh?' : traction lift shaft, car, ropes, overspeed governor, safety gear, pit buffers, cab interior.
World: Z up, metres. Shaft centre x=y=0. Car rails at x=+-RX (blade toward car). Counterweight behind (+y).
Car floor height is driven per frame by a function zc(f) -> every moving part is keyed per frame."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectatm/scripts')
from atm_lib import *            # C, emit_mat, look_euler, set_interp, path_cam, smooth, rb, parse_args, target, img_mat ...
import atm_lib
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

L = '/home/user/projectlift'
OUT = L + '/renders/frames'
FH = 3.2                    # floor height
Z12 = 12 * FH               # 12th floor level (car floor)
ZMR = 46.2                  # machine room slab top
SHC = Vector((0, 0.475, ZMR + 0.95))   # traction sheave centre (axis x)
SHR = 0.475
GOV = Vector((-1.02, -0.45, ZMR + 0.55))  # governor wheel centre (axis y)
GR = 0.15
GX0, GX1 = GOV.x - GR, GOV.x + GR      # governor rope strands (x); car strand = GX1
GY = GOV.y
ZPIT = -1.6
RX = 1.005                  # rail blade centre x
CABW, CABD, CABH = 1.6, 1.5, 2.4
NROPE = 6
ROPE_X = [(-0.25 + 0.1 * i) for i in range(NROPE)]


def render_shot(s, cam, name, n, args, step=1, f0=1):
    args = dict(args); args.setdefault('out', OUT)
    atm_lib._render_shot(s, cam, name, n, args, step=step, f0=f0)


def setup(res=0.6, spp=10, exp=-0.2, frame_end=300, world=(0.004, 0.006, 0.012)):
    C.reset()
    s = C.setup_render(res_scale=res, samples=spp, frame_start=1, frame_end=frame_end)
    s.render.fps = 30
    s.view_settings.exposure = exp
    s.render.motion_blur_shutter = 0.4
    w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = world + (1,)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    return s


def emit(name, col, st=5.0):
    return emit_mat(name, col, st)


def ghost_mat(name='ghost', col=(0.25, 0.7, 1.0), edge=2.0, body=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    for n in list(nd):
        nd.remove(n)
    out = nd.new('ShaderNodeOutputMaterial')
    lw = nd.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    em = nd.new('ShaderNodeEmission'); em.inputs['Color'].default_value = col + (1,); em.inputs['Strength'].default_value = edge
    tr = nd.new('ShaderNodeBsdfTransparent')
    pw = nd.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
    ln.new(lw.outputs['Facing'], pw.inputs[0])
    mp = nd.new('ShaderNodeMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = 0.5; mp.inputs[2].default_value = body
    ln.new(pw.outputs[0], mp.inputs[0])
    mx = nd.new('ShaderNodeMixShader')
    ln.new(mp.outputs[0], mx.inputs['Fac']); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs['Surface'])
    return m


def text(name, body, loc, size, m, coll, rot=(90, 0, 0), extrude=0.01, font='InterDisplay-Black.otf'):
    return C.text3d(name, body, loc, size=size, m=m, coll=coll, rot=tuple(math.radians(a) for a in rot), extrude=extrude,
                    font='/usr/share/fonts/opentype/inter/' + font)


def empty(name, loc=(0, 0, 0), coll=None):
    o = bpy.data.objects.new(name, None); o.location = loc
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def parent(child, par):
    mw = child.matrix_world.copy(); child.parent = par; child.matrix_parent_inverse = par.matrix_world.inverted(); return child


def key_fn(obj, f0, f1, fn, paths=('location',)):
    """fn(f) sets obj props; keys every frame (linear)."""
    for f in range(f0, f1 + 1):
        fn(f)
        for p in paths:
            obj.keyframe_insert(p, frame=f)
    set_interp(obj, 'LINEAR')


# ------------------------------------------------------------------ materials
def mats():
    M = {}
    M['conc'] = C.mat('conc', (0.30, 0.29, 0.27), rough=0.9, bump=0.6, noise_var=0.25)
    M['conc_d'] = C.mat('conc_d', (0.16, 0.155, 0.15), rough=0.92, bump=0.5, noise_var=0.3)
    M['rail'] = C.mat('rail', (0.42, 0.43, 0.45), rough=0.28, metal=1.0, kind='brushed', bump=0.2)
    M['steel'] = C.mat('steel', (0.55, 0.56, 0.58), rough=0.22, metal=1.0, kind='brushed', bump=0.25)
    M['dark'] = C.mat('darkmetal', (0.05, 0.05, 0.055), rough=0.35, metal=0.9)
    M['rope'] = C.mat('rope', (0.28, 0.27, 0.25), rough=0.35, metal=1.0, bump=1.0, bump_scale=900)
    M['frame'] = C.mat('carframe', (0.06, 0.07, 0.08), rough=0.4, metal=0.6)
    M['red'] = C.mat('safety_red', (0.62, 0.05, 0.03), rough=0.35, metal=0.2, coat=0.4)
    M['yel'] = C.mat('safety_yel', (0.85, 0.55, 0.02), rough=0.35, metal=0.2, coat=0.4)
    M['wedge'] = C.mat('wedge', (0.75, 0.76, 0.78), rough=0.18, metal=1.0, kind='brushed')
    M['cw'] = C.mat('cw', (0.10, 0.10, 0.11), rough=0.6, metal=0.5)
    M['motor'] = C.mat('motor', (0.05, 0.22, 0.38), rough=0.35, metal=0.3, coat=0.5)
    M['cab_out'] = C.mat('cab_out', (0.42, 0.43, 0.45), rough=0.5, metal=0.6)
    M['spring'] = C.mat('spring', (0.85, 0.55, 0.03), rough=0.3, metal=0.5)
    M['oil'] = C.mat('oilbuf', (0.08, 0.09, 0.10), rough=0.25, metal=0.9)
    M['lbl'] = emit('lbl_paint', (0.9, 0.85, 0.75), 0.15)
    M['paint'] = C.mat('wallpaint', (0.85, 0.82, 0.70), rough=0.8)
    M['glow_or'] = emit('glow_or', (1.0, 0.45, 0.08), 8.0)
    M['glow_cy'] = emit('glow_cy', (0.1, 0.75, 1.0), 8.0)
    M['glow_gr'] = emit('glow_gr', (0.2, 1.0, 0.35), 8.0)
    M['glow_rd'] = emit('glow_rd', (1.0, 0.08, 0.05), 10.0)
    return M


# ------------------------------------------------------------------ static shaft
def shaft(coll, M, z0=ZPIT, z1=ZMR, cut=('front', 'left'), floors=True, lights=True):
    """Concrete shaft (walls x=+-1.35, y=-1.05 / +1.35). cut = walls not built (camera side)."""
    H = z1 - z0; zm = (z0 + z1) / 2
    if 'back' not in cut:
        C.box('wall_back', (2.9, 0.2, H), (0, 1.45, zm), M['conc'], coll)
    if 'right' not in cut:
        C.box('wall_right', (0.2, 2.7, H), (1.45, 0.15, zm), M['conc'], coll)
    if 'left' not in cut:
        C.box('wall_left', (0.2, 2.7, H), (-1.45, 0.15, zm), M['conc'], coll)
    if 'front' not in cut:
        # front wall with landing door openings (1.0 w x 2.1 h)
        for k in range(-1, 15):
            zb = k * FH
            if zb + FH < z0 or zb > z1:
                continue
            C.box('fw_top%d' % k, (2.9, 0.2, FH - 2.1), (0, -1.15, zb + 2.1 + (FH - 2.1) / 2), M['conc'], coll)
            for sx in (-1, 1):
                C.box('fw_side%d_%d' % (k, sx), (0.95, 0.2, 2.1), (sx * 0.975, -1.15, zb + 1.05), M['conc'], coll)
            for sx in (-1, 1):
                C.box('ldoor%d_%d' % (k, sx), (0.5, 0.04, 2.1), (sx * 0.25, -1.02, zb + 1.05), M['steel'], coll)
    if floors:
        for k in range(0, 15):
            zb = k * FH
            if zb < z0 or zb > z1:
                continue
            # painted floor number on back wall + slab edge band
            text('fnum%d' % k, str(k) if k else 'G', (0.0, 1.34, zb + 2.55), 0.42, M['lbl'], coll, rot=(90, 0, 180), extrude=0.002)
            C.box('band%d' % k, (2.7, 0.01, 0.08), (0, 1.345, zb + 0.02), M['yel'], coll)
    # pit floor
    C.box('pit_floor', (3.0, 2.9, 0.2), (0, 0.15, z0 - 0.1), M['conc_d'], coll)
    rails(coll, M, z0, z1)
    if lights:
        for k in range(0, 15, 2):
            zz = k * FH + 1.6
            if z0 < zz < z1:
                C.box('slamp%d' % k, (0.04, 0.3, 0.05), (1.33, 1.2, zz), emit('shaft_lamp', (1.0, 0.85, 0.6), 12), coll)
                C.point('shaftL%d' % k, (1.2, 1.1, zz), 70, (1.0, 0.8, 0.55), 0.1)


def rails(coll, M, z0, z1):
    H = z1 - z0; zm = (z0 + z1) / 2
    for sx in (-1, 1):
        C.box('rail_blade%d' % sx, (0.09, 0.016, H), (sx * RX, 0, zm), M['rail'], coll)
        C.box('rail_flange%d' % sx, (0.012, 0.125, H), (sx * (RX + 0.051), 0, zm), M['rail'], coll)
        # brackets every 2.5 m
        z = math.ceil(z0 / 2.5) * 2.5
        while z < z1:
            C.box('rbr%d_%d' % (sx, int(z * 10)), (0.30, 0.10, 0.012), (sx * (RX + 0.2), 0, z), M['dark'], coll)
            z += 2.5
        # counterweight rails
        C.box('cwrail%d' % sx, (0.05, 0.012, H), (sx * 0.62, 0.95, zm), M['rail'], coll)


# ------------------------------------------------------------------ car (moving, parented to CAR empty)
def car(coll, M, interior=False, ghost=None):
    """Returns dict with CAR empty (origin = car floor centre) and parts. ghost: material to override cab shell."""
    root = empty('CAR', (0, 0, Z12), coll)
    P = {}
    shell = ghost or M['cab_out']
    # cab shell (outside): 5 thin walls, front has door gap
    W, D, Hh = CABW, CABD, CABH
    t = 0.04
    parts = [('cab_back', (W, t, Hh), (0, D / 2, Hh / 2)), ('cab_l', (t, D, Hh), (-W / 2, 0, Hh / 2)),
             ('cab_r', (t, D, Hh), (W / 2, 0, Hh / 2)), ('cab_roof', (W, D, t), (0, 0, Hh)),
             ('cab_floor', (W, D, 0.08), (0, 0, -0.04))]
    for n, sz, lc in parts:
        o = C.box(n, sz, lc, shell, coll); parent(o, root); P[n] = o
    for sx in (-1, 1):
        o = C.box('cab_front%d' % sx, (0.3, t, Hh), (sx * (W / 2 - 0.15), -D / 2, Hh / 2), shell, coll); parent(o, root)
        o = C.box('cab_door%d' % sx, (0.52, 0.03, 2.1), (sx * 0.26, -D / 2 - 0.02, 1.05), M['steel'] if not ghost else ghost, coll)
        parent(o, root); P['door%d' % sx] = o
    o = C.box('cab_header', (W, t, Hh - 2.1), (0, -D / 2, 2.1 + (Hh - 2.1) / 2), shell, coll); parent(o, root)
    # sling / frame
    fr = M['frame']
    for sx in (-1, 1):
        o = C.box('stile%d' % sx, (0.08, 0.14, 3.05), (sx * 0.88, 0, 1.3), fr, coll); parent(o, root)
        for zz in (-0.15, 2.72):   # guide shoes
            o = C.box('shoe%d_%d' % (sx, int(zz * 10)), (0.12, 0.10, 0.14), (sx * 0.96, 0, zz), M['dark'], coll); parent(o, root)
    o = C.box('crosshead', (1.95, 0.16, 0.18), (0, 0, 2.85), fr, coll); parent(o, root)
    o = C.box('plank', (1.95, 0.18, 0.16), (0, 0, -0.2), fr, coll); parent(o, root)
    # rope hitch plate + springs
    o = C.box('hitch', (0.7, 0.12, 0.05), (0, 0, 2.97), M['dark'], coll); parent(o, root)
    for i, x in enumerate(ROPE_X):
        o = C.cyl('hitchsp%d' % i, 0.022, 0.12, (x, 0, 3.05), M['spring'], coll, verts=10); parent(o, root)
    # safety gear housings (bottom of stiles, straddling the rail blade)
    P['gear'] = []; P['wedges'] = []
    for sx in (-1, 1):
        h = C.box('sg_house%d' % sx, (0.17, 0.20, 0.26), (sx * 0.985, 0, -0.33), M['red'], coll, bevel=0.01); parent(h, root)
        P['gear'].append(h)
        text('sg_lbl%d' % sx, 'SAFETY', (sx * 0.985, -0.101, -0.30), 0.035, emit('sg_txt', (1, 1, 1), 2.0), coll, extrude=0.001)
        for sy in (-1, 1):
            w = C.box('wedge%d_%d' % (sx, sy), (0.07, 0.022, 0.12), (sx * RX, sy * 0.032, -0.40), M['wedge'], coll)
            parent(w, root); P['wedges'].append((w, sy))
    # linkage: lever on crosshead (left) + pull rods down both stiles + sync shaft under plank
    lev = C.box('sg_lever', (0.36, 0.04, 0.04), (-0.78, -0.12, 2.98), M['yel'], coll); parent(lev, root); P['lever'] = lev
    P['rods'] = []
    for sx in (-1, 1):
        r = C.box('sg_rod%d' % sx, (0.022, 0.022, 3.15), (sx * 0.83, -0.12, 1.33), M['yel'], coll); parent(r, root); P['rods'].append(r)
    o = C.cyl('sg_sync', 0.018, 1.8, (0, -0.12, -0.28), M['yel'], coll, rot=(0, math.pi / 2, 0)); parent(o, root); P['sync'] = o
    # governor rope clamp arm (car strand GX1 at y=GY)
    arm = C.box('gov_arm', (0.12, 0.36, 0.04), (GX1 + 0.04, GY / 2 - 0.06, 2.98), M['yel'], coll); parent(arm, root)
    P['root'] = root
    if interior:
        cab_interior(coll, M, root, P)
    return P


def cab_interior(coll, M, root, P):
    W, D, Hh = CABW, CABD, CABH
    pan = C.mat('cab_panel', (0.62, 0.62, 0.64), rough=0.22, metal=1.0, kind='brushed', bump=0.3)
    wood = C.mat('cab_floor', (0.06, 0.06, 0.065), rough=0.3, coat=0.5, noise_var=0.3)
    o = C.box('in_floor', (W - 0.1, D - 0.1, 0.01), (0, 0, 0.005), wood, coll); parent(o, root)
    # wall panels (inside faces) in 3 vertical strips each
    for sx in (-1, 1):
        for i in range(3):
            o = C.box('pnl%d_%d' % (sx, i), (0.01, D / 3 - 0.012, Hh - 0.12), (sx * (W / 2 - 0.03), -D / 2 + D / 6 + i * D / 3, Hh / 2), pan, coll); parent(o, root)
    for i in range(3):
        o = C.box('pnlb%d' % i, (W / 3 - 0.012, 0.01, Hh - 0.12), (-W / 2 + W / 6 + i * W / 3, D / 2 - 0.03, Hh / 2), pan, coll); parent(o, root)
    # handrails
    hr = C.mat('handrail', (0.8, 0.8, 0.82), rough=0.12, metal=1.0)
    o = C.cyl('rail_in_b', 0.02, W - 0.2, (0, D / 2 - 0.1, 0.95), hr, coll, rot=(0, math.pi / 2, 0)); parent(o, root)
    for sx in (-1, 1):
        o = C.cyl('rail_in_%d' % sx, 0.02, D - 0.4, (sx * (W / 2 - 0.1), 0.1, 0.95), hr, coll, rot=(math.pi / 2, 0, 0)); parent(o, root)
    # ceiling light panel (flickerable)
    P['ceil_m'] = emit('ceil_light', (1.0, 0.96, 0.9), 0.9)
    o = C.box('ceil_panel', (W - 0.3, D - 0.3, 0.02), (0, 0, Hh - 0.03), P['ceil_m'], coll); parent(o, root)
    lt = C.area('cab_light', (0, 0, Hh - 0.08), 1.2, 90, (1.0, 0.95, 0.88), rot=(0, 0, 0)); lt.data.size_y = 1.1
    parent(lt, root); P['cab_light'] = lt
    # COP panel on right wall near front: floor display + buttons
    cop = C.box('cop', (0.012, 0.28, 1.1), (W / 2 - 0.045, -D / 2 + 0.3, 1.3), C.mat('cop_m', (0.03, 0.03, 0.035), rough=0.2, metal=0.8), coll)
    parent(cop, root)
    P['disp_m'] = emit('disp', (1.0, 0.25, 0.08), 7.0)
    d = text('disp_num', '12', (W / 2 - 0.053, -D / 2 + 0.3, 1.70), 0.13, P['disp_m'], coll, rot=(90, 0, -90), extrude=0.001)
    parent(d, root); P['disp'] = d
    arrow = text('disp_arr', '▲', (W / 2 - 0.053, -D / 2 + 0.3, 1.81), 0.06, P['disp_m'], coll, rot=(90, 0, -90), extrude=0.001)
    parent(arrow, root)
    bm = emit('btn_glow', (0.95, 0.9, 0.8), 1.2)
    for r_ in range(5):
        for c_ in range(2):
            o = C.cyl('btn%d_%d' % (r_, c_), 0.018, 0.008, (W / 2 - 0.053, -D / 2 + 0.25 + c_ * 0.1, 1.05 + r_ * 0.1), bm, coll, verts=16, rot=(0, math.pi / 2, 0))
            parent(o, root)
    al = C.cyl('btn_alarm', 0.024, 0.01, (W / 2 - 0.053, -D / 2 + 0.3, 0.92), emit('alarm_btn', (1.0, 0.75, 0.05), 3.0), coll, verts=16, rot=(0, math.pi / 2, 0))
    parent(al, root)


def drive_car(P, zc, f0, f1):
    root = P['root']
    key_fn(root, f0, f1, lambda f: setattr(root, 'location', (0, 0, zc(f))))


def engage_gear(P, f_on, dur=4):
    """Lever rotates, rods lift, wedges rise and close on rail blade."""
    lev = P['lever']
    lev.rotation_euler = (0, 0, 0); lev.keyframe_insert('rotation_euler', frame=f_on - 1)
    lev.rotation_euler = (0, math.radians(-14), 0); lev.keyframe_insert('rotation_euler', frame=f_on + dur)
    for r in P['rods']:
        z = r.location.z
        r.keyframe_insert('location', frame=f_on - 1)
        r.location.z = z + 0.06; r.keyframe_insert('location', frame=f_on + dur)
    for w, sy in P['wedges']:
        loc = w.location.copy()
        w.keyframe_insert('location', frame=f_on - 1)
        w.location = (loc.x, sy * 0.0125 + (0 if True else 0), loc.z + 0.06); w.keyframe_insert('location', frame=f_on + dur)


# ------------------------------------------------------------------ hoist ropes (top fixed at sheave, bottom on car)
def hoist_ropes(coll, M, P, zc, f0, f1, snap=None, mat=None, cut_frac=0.55, mats=None):
    """6 ropes from sheave tangent (y=0, z=SHC.z) down to the car hitch. snap=(f_snap, which[list]) -> those ropes break.
    After the break: upper piece springs up/swings, lower tail whips down with the car."""
    m = mat or M['rope']
    ropes = []
    top = SHC.z
    for i, x in enumerate(ROPE_X):
        m = mats[i] if mats else (mat or M['rope'])
        r = C.cyl('rope%d' % i, 0.009, 1.0, (x, 0, top), m, coll, verts=8)
        # origin at top: shift mesh down by 0.5
        for v in r.data.vertices:
            v.co.z -= 0.5
        ropes.append(r)
        fs = None
        if snap and i in snap[1]:
            fs = snap[0] + snap[1].index(i) * snap[2] if len(snap) > 2 else snap[0]

        def fn(f, r=r, fs=fs, i=i):
            bottom = zc(f) + 3.1
            r.scale = (1, 1, max(0.01, top - bottom))
        for f in range(f0, f1 + 1):
            if fs is not None and f >= fs:
                break
            fn(f); r.keyframe_insert('scale', frame=f)
        if fs is not None:
            bz = zc(fs) + 3.1
            Lr = top - bz
            cut_z = bz + Lr * cut_frac
            # hide original from fs
            C.vis(r, [(f0 - 50, fs - 1)])
            up = C.cyl('ropeU%d' % i, 0.009, 1.0, (x, 0, top), m, coll, verts=8)
            for v in up.data.vertices:
                v.co.z -= 0.5
            lo = C.cyl('ropeL%d' % i, 0.009, 1.0, (x, 0, bz), m, coll, verts=8)
            for v in lo.data.vertices:
                v.co.z += 0.5
            rnd = random.Random(i)
            for f in range(fs, f1 + 1):
                u = f - fs
                # upper piece recoils (shortens quickly then sways)
                up.scale = (1, 1, max(0.3, (top - cut_z) * (1 - min(1, u / 10) * 0.65)))
                up.rotation_euler = (math.sin(u * 0.5 + i) * 0.15 * math.exp(-u / 25), math.cos(u * 0.4 + i) * 0.12 * math.exp(-u / 25), 0)
                up.keyframe_insert('scale', frame=f); up.keyframe_insert('rotation_euler', frame=f)
                b2 = zc(f) + 3.1
                lo.location = (x, 0, b2)
                lo.scale = (1, 1, max(0.2, (cut_z - bz) * (1 - min(1, u / 8) * 0.8)))
                lo.rotation_euler = (math.sin(u * 0.7 + i * 2) * 0.6 * math.exp(-u / 18), math.cos(u * 0.6 + i) * 0.5 * math.exp(-u / 18), 0)
                lo.keyframe_insert('location', frame=f); lo.keyframe_insert('scale', frame=f); lo.keyframe_insert('rotation_euler', frame=f)
            C.vis(up, [(fs, f1 + 10)]); C.vis(lo, [(fs, f1 + 10)])
            pass
        set_interp(r, 'LINEAR')
    return ropes


def counterweight(coll, M, zc, f0, f1, hold_after=None):
    """Counterweight moves opposite to the car (rope length constant). Held still after hold_after."""
    cw = empty('CW', (0, 0, 0), coll)
    C.box('cw_frame', (1.15, 0.2, 2.2), (0, 0.95, 0), M['cw'], coll).parent = cw
    for k in range(10):
        b = C.box('cw_plate%d' % k, (1.05, 0.22, 0.17), (0, 0.95, -0.95 + k * 0.2), M['dark'], coll); b.parent = cw
    const = (SHC.z - (Z12 + 3.1)) + (SHC.z - 8.0)

    def ztop(f):
        ff = f if hold_after is None else min(f, hold_after)
        return SHC.z - (const - (SHC.z - (zc(ff) + 3.1)))
    key_fn(cw, f0, f1, lambda f: setattr(cw, 'location', (0, 0, ztop(f) - 1.1)))
    for i, x in enumerate(ROPE_X):
        r = C.cyl('cwrope%d' % i, 0.0065, 1.0, (x, 0.95, SHC.z), M['rope'], coll, verts=8)
        for v in r.data.vertices:
            v.co.z -= 0.5
        for f in range(f0, f1 + 1):
            r.scale = (1, 1, max(0.01, SHC.z - ztop(f))); r.keyframe_insert('scale', frame=f)
    return cw


# ------------------------------------------------------------------ machine room: traction machine + governor
def machine_room(coll, M, gov_detail=True):
    slab = C.mat('mr_floor', (0.22, 0.22, 0.23), rough=0.7, bump=0.3)
    C.box('mr_slab_a', (3.6, 1.2, 0.3), (0, -1.0, ZMR - 0.15), slab, coll)
    C.box('mr_slab_b', (3.6, 1.0, 0.3), (0, 1.5, ZMR - 0.15), slab, coll)
    C.box('mr_slab_c', (0.8, 1.6, 0.3), (-1.4, 0.4, ZMR - 0.15), slab, coll)
    C.box('mr_slab_d', (0.8, 1.6, 0.3), (1.4, 0.4, ZMR - 0.15), slab, coll)
    C.box('mr_back', (3.6, 0.2, 3.5), (0, 2.1, ZMR + 1.75), C.mat('mr_wall', (0.55, 0.55, 0.52), rough=0.85, bump=0.4), coll)
    # traction sheave (axis x) + grooves
    sh = C.cyl('sheave', SHR, 0.62, SHC, M['dark'], coll, verts=64, rot=(0, math.pi / 2, 0))
    for i, x in enumerate(ROPE_X):
        C.cyl('groove%d' % i, SHR + 0.008, 0.016, (x, SHC.y, SHC.z), M['rope'], coll, verts=64, rot=(0, math.pi / 2, 0))
    C.cyl('motor', 0.36, 0.7, (0.75, SHC.y, SHC.z), M['motor'], coll, verts=48, rot=(0, math.pi / 2, 0))
    C.box('mbase', (0.9, 1.0, 0.35), (0.95, SHC.y, ZMR + 0.18), M['dark'], coll)
    C.box('bed', (0.3, 0.4, 0.6), (0.75, SHC.y, ZMR + 0.55), M['motor'], coll)
    text('mlabel', '3DHUB LIFTS', (0.75, SHC.y - 0.37, SHC.z), 0.06, emit('mlab', (1, 1, 1), 1.5), coll, rot=(90, 0, 0), extrude=0.002)
    # controller cabinet
    C.box('ctrl', (0.6, 0.35, 1.7), (1.35, 1.75, ZMR + 0.85), C.mat('ctrl_m', (0.55, 0.57, 0.6), rough=0.4, metal=0.5), coll)
    G = governor(coll, M) if gov_detail else None
    C.area('mr_key', (1.5, -2.5, ZMR + 3.0), 2.5, 350, (1.0, 0.92, 0.82), target=(0, 0, ZMR + 0.8))
    C.area('mr_rim', (-2.0, 2.0, ZMR + 2.5), 1.5, 220, (0.5, 0.7, 1.0), target=(-1, 0, ZMR + 0.6))
    return sh, G


def governor(coll, M):
    """Overspeed governor: red pulley (axis y) on stand, two flyweights, ratchet ring, pawl, rope jaw."""
    G = {}
    stand = C.box('gov_stand', (0.42, 0.18, 0.45), (GOV.x, GOV.y + 0.12, ZMR + 0.22), M['dark'], coll)
    hub = empty('GOV_HUB', GOV, coll); G['hub'] = hub
    w = C.cyl('gov_wheel', GR, 0.05, (0, 0, 0), M['red'], coll, verts=48, rot=(math.pi / 2, 0, 0)); w.parent = hub
    C.cyl('gov_groove', GR + 0.006, 0.014, (0, 0, 0), M['rope'], coll, verts=48, rot=(math.pi / 2, 0, 0)).parent = hub
    for k in range(4):   # spokes for visible spin
        a = k * math.pi / 2
        sp = C.box('gov_spoke%d' % k, (0.012, 0.055, GR * 1.8), (0, -0.0, 0), M['yel'], coll, rot=(0, a, 0)); sp.parent = hub
    # flyweights (pivot at hub, swing out with speed)
    G['fly'] = []
    for k, sgn in enumerate((-1, 1)):
        piv = empty('fly_piv%d' % k, (0, -0.045, 0), coll); piv.parent = hub; piv.rotation_euler = (0, k * math.pi, 0)
        arm = C.box('fly_arm%d' % k, (0.11, 0.015, 0.02), (0.055, 0, 0), M['steel'], coll); arm.parent = piv
        wt = C.box('fly_wt%d' % k, (0.04, 0.03, 0.05), (0.11, 0, 0), M['yel'], coll); wt.parent = piv
        G['fly'].append(piv)
    # ratchet ring (fixed, teeth) behind wheel
    for t in range(16):
        a = t * 2 * math.pi / 16
        C.box('ratchet%d' % t, (0.03, 0.02, 0.018), (GOV.x + math.cos(a) * (GR + 0.035), GOV.y - 0.05, GOV.z + math.sin(a) * (GR + 0.035)),
              M['steel'], coll, rot=(0, -a, 0))
    # pawl (pivots down to catch) + rope jaw
    pp = empty('pawl_piv', (GOV.x + GR + 0.09, GOV.y - 0.06, GOV.z + 0.12), coll); G['pawl'] = pp
    C.box('pawl', (0.13, 0.02, 0.03), (-0.06, 0, 0), M['yel'], coll).parent = pp
    jaw = C.box('gov_jaw', (0.07, 0.08, 0.1), (GX1 + 0.055, GY, GOV.z - 0.32), M['red'], coll); G['jaw'] = jaw
    C.box('gov_jaw_fix', (0.05, 0.08, 0.1), (GX1 - 0.05, GY, GOV.z - 0.32), M['dark'], coll)
    text('gov_lbl', 'SPEED GOVERNOR', (GOV.x, GOV.y - 0.06, GOV.z - 0.24), 0.03, emit('glab', (1, 1, 1), 2.0), coll, extrude=0.001)
    return G


def gov_spin(G, f0, f1, speed_fn, trip=None):
    """speed_fn(f) -> rad/frame of wheel; flyweights open with speed. trip=frame: pawl drops, wheel stops, jaw clamps."""
    hub = G['hub']; ang = 0.0
    for f in range(f0, f1 + 1):
        sp = speed_fn(f) if (trip is None or f < trip) else 0.0
        ang += sp
        hub.rotation_euler = (0, ang, 0); hub.keyframe_insert('rotation_euler', frame=f)
        op = min(1.0, max(0.0, (abs(sp) - 0.12) / 0.25)) if (trip is None or f < trip) else 1.0
        for k, piv in enumerate(G['fly']):
            piv.rotation_euler = (0, k * math.pi + (0.15 + 0.55 * op) * (1 if k == 0 else 1), 0)
            piv.keyframe_insert('rotation_euler', frame=f)
    set_interp(hub, 'LINEAR')
    if trip:
        pp = G['pawl']
        pp.rotation_euler = (0, math.radians(-25), 0); pp.keyframe_insert('rotation_euler', frame=trip - 1)
        pp.rotation_euler = (0, math.radians(10), 0); pp.keyframe_insert('rotation_euler', frame=trip + 2)
        j = G['jaw']; x = j.location.x
        j.keyframe_insert('location', frame=trip)
        j.location.x = x - 0.03; j.keyframe_insert('location', frame=trip + 3)


def gov_rope(coll, M, zc, f0, f1, mat=None, stop=None):
    """Governor rope loop: free strand GX0 (static), car strand GX1 attached to car arm at zc+2.98.
    Pit tension pulley at ZPIT+0.6."""
    m = mat or M['rope']
    zt = GOV.z; zb = ZPIT + 0.6
    C.cyl('gov_free', 0.0045, zt - zb, (GX0, GY, (zt + zb) / 2), m, coll, verts=8)
    C.cyl('gov_tp', 0.14, 0.04, (GOV.x, GY, zb), M['red'], coll, verts=32, rot=(math.pi / 2, 0, 0))
    C.box('gov_tp_wt', (0.12, 0.06, 0.25), (GOV.x, GY, zb - 0.25), M['dark'], coll)
    C.cyl('gov_car', 0.0045, zt - zb, (GX1, GY, (zt + zb) / 2), m, coll, verts=8)
    # moving marker clamp on rope (shows rope moving with car, then rope stops while car continues)
    return None


# ------------------------------------------------------------------ pit buffers
def buffers(coll, M):
    objs = []
    for x in (-0.45, 0.45):
        C.cyl('buf_base%d' % int(x * 10), 0.16, 0.06, (x, 0, ZPIT + 0.03), M['dark'], coll, verts=24)
        C.cyl('buf_body%d' % int(x * 10), 0.09, 0.55, (x, 0, ZPIT + 0.33), M['oil'], coll, verts=24)
        C.cyl('buf_ram%d' % int(x * 10), 0.05, 0.45, (x, 0, ZPIT + 0.83), M['steel'], coll, verts=20)
        C.cyl('buf_pad%d' % int(x * 10), 0.09, 0.05, (x, 0, ZPIT + 1.08), C.mat('rubber', (0.02, 0.02, 0.02), rough=0.8), coll, verts=24)
    # spring buffer under counterweight
    cu = bpy.data.curves.new('spring_cu', 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); n = 160
    sp.points.add(n - 1)
    for i in range(n):
        a = i / n * 2 * math.pi * 9
        sp.points[i].co = (math.cos(a) * 0.11, math.sin(a) * 0.11, i / n * 0.75, 1)
    cu.bevel_depth = 0.016; cu.bevel_resolution = 3
    o = C.new_obj('cw_spring', cu, coll); o.location = (0, 0.95, ZPIT + 0.05); o.data.materials.append(M['spring'])
    C.cyl('cw_sp_base', 0.16, 0.05, (0, 0.95, ZPIT + 0.03), M['dark'], coll, verts=24)
    text('buf_lbl', 'BUFFERS', (0, -0.25, ZPIT + 0.25), 0.09, emit('buflab', (1, 0.8, 0.2), 2.0), coll, extrude=0.002)
    return objs


def spark_burst(coll, pos, normal, f0, n=28, speed=0.05, life=14, seed=1, grav=0.0025, col=(1.0, 0.6, 0.18), size=0.004, length=0.05):
    rnd = random.Random(seed)
    m = emit_mat('spk_%d' % seed, col, 70.0)
    nrm = Vector(normal).normalized()
    for i in range(n):
        d = (nrm + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1.0))) * 0.9).normalized()
        v = d * speed * rnd.uniform(0.4, 1.3)
        o = C.cyl('spk%d_%d' % (seed, i), size, length * rnd.uniform(0.6, 1.4), (0, 0, -50), m, coll, verts=4)
        o.rotation_mode = 'QUATERNION'
        p = Vector(pos); vv = v.copy(); Lf = int(life * rnd.uniform(0.6, 1.2))
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
        for f in range(f0, f0 + Lf + 1):
            o.location = p; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(vv.normalized())
            sc = 1.0 - (f - f0) / (Lf + 1)
            o.scale = (sc, sc, 1.0 + 2.0 * vv.length / max(speed, 1e-4)) if f < f0 + Lf else (0, 0, 0)
            for dp in ('location', 'rotation_quaternion', 'scale'):
                o.keyframe_insert(dp, frame=f)
            p = p + vv; vv.z -= grav


def flicker(m, f0, f1, base=6.0, seed=1, lamp=None, lamp_base=140):
    rnd = random.Random(seed)
    p = m.node_tree.nodes.get('Emission') or m.node_tree.nodes.get('Principled BSDF')
    inp = p.inputs['Strength'] if 'Strength' in p.inputs else p.inputs['Emission Strength']
    for f in range(f0, f1 + 1):
        k = 1.0 if rnd.random() > 0.35 else rnd.choice([0.05, 0.2, 0.5])
        inp.default_value = base * k; inp.keyframe_insert('default_value', frame=f)
        if lamp:
            lamp.data.energy = lamp_base * k; lamp.data.keyframe_insert('energy', frame=f)
    for fc in C.fcurves(m.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    if lamp:
        for fc in C.fcurves(lamp.data):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def follow_lights(root, key=500, rim=300):
    k = C.area('fol_key', (-1.6, -2.6, 3.2), 1.5, key, (1.0, 0.88, 0.75), target=(0, 0, 1.2)); parent(k, root)
    r = C.area('fol_rim', (1.0, 1.0, 4.5), 1.0, rim, (0.45, 0.65, 1.0), target=(0, 0, 1.0)); parent(r, root)
    return k, r
