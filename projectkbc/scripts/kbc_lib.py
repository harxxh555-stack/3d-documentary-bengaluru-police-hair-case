"""3dhub 'KBC 1 crore ki reality' : fictional quiz-show set (3DHUB QUIZ), cash props, tax vault.
World: Z up, metres. Stage centre at origin. Cameras mostly from -Y looking +Y.
Hot seat (winner) at WIN, host desk at HOST. Cash pedestal at PED (front), tax vault at VAULT (right)."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectatm/scripts')
from atm_lib import *            # C, emit_mat, look_euler, set_interp, path_cam, smooth, rb, parse_args, target, img_mat ...
import atm_lib
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

K = '/home/user/projectkbc'
OUT = K + '/renders/frames'
TXK = K + '/assets/tex/'
WIN = Vector((1.15, 0.4, 0))      # winner chair
HOST = Vector((-1.15, 0.4, 0))    # host desk
PED = Vector((0.0, -1.9, 0))      # cash pedestal
VAULT = Vector((3.4, -1.2, 0))    # tax vault mouth centre
BS = 3.0                          # cash prop scale (hero props)
BW, BD, BH = 0.066 * BS, 0.150 * BS, 0.022 * BS   # bundle x (short side), y (long), z


def render_shot(s, cam, name, n, args, step=1, f0=1):
    args = dict(args); args.setdefault('out', OUT)
    atm_lib._render_shot(s, cam, name, n, args, step=step, f0=f0)


def setup(res=0.6, spp=10, exp=-0.2, frame_end=300):
    C.reset()
    s = C.setup_render(res_scale=res, samples=spp, frame_start=1, frame_end=frame_end)
    s.render.fps = 30
    s.view_settings.exposure = exp
    s.render.motion_blur_shutter = 0.4
    w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.008, 0.03, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    return s


def emit(name, col, st=5.0):
    return emit_mat(name, col, st)


def text(name, body, loc, size, m, coll, rot=(90, 0, 0), extrude=0.02, font='InterDisplay-Black.otf'):
    o = C.text3d(name, body, loc, size=size, m=m, coll=coll, rot=tuple(math.radians(a) for a in rot), extrude=extrude,
                 font='/usr/share/fonts/opentype/inter/' + font)
    return o


# ------------------------------------------------------------------ set
def stage(coll, screen='scr_win.png', audience=True):
    # floor
    fl = img_mat('floor', TXK + 'floor.png', rough=0.25, coat=0.6)
    p = fl.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (0.05, 0.15, 0.6, 1)
    f = C.cyl('floor', 7.0, 0.05, (0, 0, -0.025), fl, coll, verts=96)
    f.data.uv_layers.new() if not f.data.uv_layers else None
    # planar UV for floor
    me = f.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (co.x / 14 + 0.5, co.y / 14 + 0.5)
    # glowing rings
    cy = emit('ring_cyan', (0.1, 0.75, 1.0), 9.0)
    for r, w in ((2.3, 0.035), (3.15, 0.05), (4.3, 0.03), (5.6, 0.06)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=w, major_segments=160, minor_segments=8, location=(0, 0, 0.005))
        t = bpy.context.active_object; t.scale.z = 0.25; t.data.materials.append(cy)
        for c in t.users_collection: c.objects.unlink(t)
        coll.objects.link(t)
    # inner disc glow under hot seats
    disc = emit('disc', (0.05, 0.3, 0.9), 1.2)
    C.cyl('inner_disc', 2.25, 0.012, (0, 0, 0.006), disc, coll, verts=96)
    # LED back wall (curved panels)
    led = img_mat('led', TXK + 'ledwall.png', emit=2.2, rough=0.4)
    for i in range(-6, 7):
        a = math.radians(90 + i * 13)
        R = 8.5
        x, y = math.cos(a) * R, math.sin(a) * R
        C.plane('led%d' % i, 1.95, 4.2, (x, y, 2.6), led, coll, rot=(math.pi / 2, 0, a - math.pi / 2))
    # frame strips between panels
    st = emit('strip', (0.2, 0.6, 1.0), 6.0)
    for i in range(-6, 8):
        a = math.radians(90 + (i - 0.5) * 13); R = 8.45
        C.box('strip%d' % i, (0.05, 0.05, 4.3), (math.cos(a) * R, math.sin(a) * R, 2.6), st, coll)
    # big screen
    scr = img_mat('bigscr', TXK + screen, emit=3.0, rough=0.3)
    bs = C.plane('bigscreen', 5.2, 2.92, (0, 7.6, 3.1), scr, coll, rot=(math.pi / 2, 0, 0))
    C.box('bigscreen_frame', (5.5, 0.15, 3.2), (0, 7.72, 3.1), C.mat('frame_dark', (0.02, 0.02, 0.03), rough=0.3, metal=0.8), coll)
    # logo discs either side
    lg = img_mat('logo', TXK + 'logo.png', emit=2.0, alpha=True)
    for sx in (-1, 1):
        C.plane('logo%d' % sx, 1.6, 1.6, (sx * 4.6, 6.9, 3.4), lg, coll, rot=(math.pi / 2, 0, -sx * 0.35))
    # audience tiers in darkness with seat lights
    if audience:
        tier = C.mat('tier', (0.015, 0.018, 0.03), rough=0.6)
        seat = C.mat('seat', (0.05, 0.02, 0.06), rough=0.7)
        dot = emit('seatdot', (0.3, 0.5, 1.0), 4.0)
        rnd = random.Random(2)
        for k in range(4):
            R = 9.4 + k * 0.9; z = 0.4 + k * 0.45
            for i in range(-26, 27):
                a = math.radians(-90 + i * 5.2)
                if abs(i) < 7:
                    continue   # gap behind camera side is open (front)
                x, y = math.cos(a) * R, math.sin(a) * R
                if y > 2:
                    continue
                C.box('tier%d_%d' % (k, i), (0.95, 0.9, 0.45 + k * 0.45), (x, y, (0.45 + k * 0.45) / 2), tier, coll, rot=(0, 0, a))
                if rnd.random() < 0.5:
                    C.cyl('sdot%d_%d' % (k, i), 0.025, 0.01, (x, y, z + 0.47), dot, coll, verts=8)
    # truss + beam lights (ceiling)
    tr = C.mat('truss', (0.05, 0.05, 0.06), rough=0.4, metal=0.9)
    beam = bpy.data.materials.new('beam'); beam.use_nodes = True
    nt = beam.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type != 'OUTPUT_MATERIAL']
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.35, 0.7, 1.0, 1)
    tp = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.5
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.10
    nt.links.new(inv.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs[1])
    nt.links.new(tp.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], nt.nodes['Material Output'].inputs[0])
    for i, a in enumerate(range(0, 360, 45)):
        r = 4.6; x, y = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r
        C.box('truss%d' % i, (0.2, 0.2, 0.2), (x, y, 7.0), tr, coll)
        if y < -2.5:
            continue
        top = Vector((x, y, 7.0)); bot = Vector((x * 0.35, y * 0.35, 0))
        d = bot - top
        b = C.cyl('beam%d' % i, 0.05, d.length, ((top + bot) / 2), beam, coll, verts=24, r2=0.55)
        b.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_torus_add(major_radius=4.6, minor_radius=0.08, location=(0, 0, 7.0))
    t = bpy.context.active_object; t.data.materials.append(tr)
    for c in t.users_collection: c.objects.unlink(t)
    coll.objects.link(t)
    # key lights
    C.area('key', (2.5, -4.5, 5.0), 4.0, 900, color=(1.0, 0.92, 0.85), target=(0.5, 0, 1.0))
    C.area('fill', (-4.0, -3.0, 3.0), 4.0, 350, color=(0.55, 0.7, 1.0), target=(0, 0, 1.0))
    C.area('rim', (0, 5.0, 5.0), 3.0, 700, color=(0.3, 0.6, 1.0), target=(0, 0, 1.2))
    return bs


def hot_seat(coll, loc=WIN, yaw=-90):
    """Modern quiz chair + angled console with monitor in front. yaw: direction the sitter faces (deg, 0=-Y)."""
    g = C.mat('chair_leather', (0.012, 0.012, 0.014), rough=0.35, coat=0.4)
    chrome = C.mat('chrome', (0.8, 0.82, 0.85), rough=0.12, metal=1.0)
    red = emit('chair_red', (1.0, 0.25, 0.1), 2.0)
    root = target('hotseat_root', loc, coll); root.rotation_euler = (0, 0, math.radians(yaw))
    parts = [C.cyl('hs_base', 0.32, 0.03, (0, 0, 0.015), chrome, coll, verts=32),
             C.cyl('hs_post', 0.04, 0.42, (0, 0, 0.23), chrome, coll),
             C.box('hs_seat', (0.5, 0.5, 0.09), (0, 0.0, 0.49), g, coll, bevel=0.04),
             C.box('hs_back', (0.5, 0.08, 0.55), (0, 0.24, 0.80), g, coll, bevel=0.04),
             C.box('hs_trim', (0.52, 0.02, 0.02), (0, -0.25, 0.45), red, coll)]
    # console in front (towards -Y local)
    cm = C.mat('console', (0.02, 0.03, 0.08), rough=0.25, metal=0.6, coat=0.5)
    mon = img_mat('console_scr', TXK + 'scr_idle.png', emit=1.5)
    parts += [C.box('cons_col', (0.12, 0.12, 0.85), (0, -0.75, 0.42), cm, coll),
              C.box('cons_top', (0.7, 0.42, 0.05), (0, -0.72, 0.9), cm, coll, rot=(math.radians(-25), 0, 0)),
              C.plane('cons_mon', 0.56, 0.32, (0, -0.70, 0.93), mon, coll, rot=(math.radians(-25 + 90), 0, math.pi)),
              C.box('cons_glow', (0.72, 0.02, 0.02), (0, -0.92, 0.82), emit('cyan2', (0.1, 0.7, 1.0), 8), coll)]
    for p in parts:
        p.parent = root
    return root


def host_desk(coll, loc=HOST, yaw=90):
    cm = C.mat('desk', (0.015, 0.02, 0.06), rough=0.25, metal=0.5, coat=0.6)
    root = target('hostdesk_root', loc, coll); root.rotation_euler = (0, 0, math.radians(yaw))
    lg = img_mat('logo', TXK + 'logo.png', emit=2.0, alpha=True)
    parts = [C.box('desk_body', (0.9, 0.5, 1.02), (0, -0.55, 0.51), cm, coll, bevel=0.03),
             C.box('desk_top', (1.0, 0.6, 0.04), (0, -0.55, 1.04), C.mat('desk_top', (0.6, 0.62, 0.66), rough=0.15, metal=1), coll),
             C.plane('desk_logo', 0.6, 0.6, (0, -0.86, 0.55), lg, coll, rot=(math.pi / 2, 0, 0)),
             C.box('desk_glow', (0.92, 0.02, 0.02), (0, -0.81, 1.0), emit('cyan3', (0.1, 0.7, 1.0), 8), coll)]
    for p in parts:
        p.parent = root
    return root


def host(coll, loc=HOST + Vector((-0.1, 0, 0)), yaw=90):
    """Append the aged host (CC BY 4.0 'Young Amitabh Bachchan 3D model' by sunnykhude, modified). Returns (root, rig)."""
    path = K + '/assets/host/host_old.blend'
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = target('host_root', loc, coll)
    rig = None
    for o in dst.objects:
        if o is None:
            continue
        coll.objects.link(o)
        if o.parent is None:
            o.parent = root
        if o.name.startswith('host_rig'):
            rig = o
    # glTF avatar faces -Y; rotate root so host faces given yaw (0 = faces -Y)
    root.rotation_euler = (0, 0, math.radians(yaw))
    pb = rig.pose.bones
    for b in pb:
        b.rotation_mode = 'XYZ'
    lm = bpy.data.materials.get('glasses_lens')
    if lm:
        nt = lm.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type != 'OUTPUT_MATERIAL']
        tp = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.05
        fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5
        mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(fr.outputs[0], mx.inputs[0])
        nt.links.new(tp.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    return root, rig


def host_pose(rig, f, pose, ramp=10):
    """Simple keyed poses for the host (non-Rocketbox rig). pose: dict bone_prefix -> (x,y,z) deg (local XYZ euler)."""
    pb = rig.pose.bones
    names = {n.split('_')[0]: n for n in pb.keys()}
    for k, r in pose.items():
        b = pb[names[k]]
        b.rotation_euler = [math.radians(a) for a in r]
        b.keyframe_insert('rotation_euler', frame=f)


HOST_REST = {'LeftArm': (0, 0, 0), 'RightArm': (0, 0, 0), 'LeftForeArm': (0, 0, 0), 'RightForeArm': (0, 0, 0), 'Head': (0, 0, 0), 'Spine2': (0, 0, 0)}


def host_arms_down(rig, f):
    """Arms down from T-pose (found by trial: world-Y rotation on upper arms)."""
    host_pose(rig, f, ARMS_DOWN)


ARMS_DOWN = {}   # filled by calibrate_host()


def calibrate_host(rig):
    """Find local euler for arms-down pose by converting a world rotation into each bone's local space."""
    global ARMS_DOWN
    s = bpy.context.scene
    pb = rig.pose.bones
    out = {}
    axis = (rig.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    for side in ('LeftArm', 'RightArm'):
        n = [k for k in pb.keys() if k.startswith(side + '_')][0]
        b = pb[n]
        sg = 1 if b.tail.x > b.head.x else -1          # armature-local
        R = Matrix.Rotation(math.radians(72 * sg), 4, axis)
        Mw = rig.matrix_world @ b.matrix
        loc = Mw.translation.copy()
        M2 = R @ Mw; M2.translation = loc
        b.matrix = rig.matrix_world.inverted() @ M2
        bpy.context.view_layer.update()
        out[side] = tuple(math.degrees(a) for a in b.rotation_euler)
    ARMS_DOWN = out
    return out


# ------------------------------------------------------------------ cash
def _edge_tex():
    p = TXK + 'edge.png'
    if not os.path.exists(p):
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (256, 256), (196, 190, 182)); d = ImageDraw.Draw(im); r = random.Random(1)
        for y in range(256):
            v = r.randint(-26, 12); d.line([(0, y), (255, y)], fill=(196 + v, 190 + v, 184 + v))
        im.save(p)
    return p


def bundle_mesh():
    if 'bundle_me' in bpy.data.meshes:
        return bpy.data.meshes['bundle_me']
    top = img_mat('note_top', TXK + 'note500.png', rough=0.55)
    edge = img_mat('note_edge', _edge_tex(), rough=0.8)
    strap = img_mat('strap', TXK + 'strap.png', rough=0.6)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= BW; v.co.y *= BD; v.co.z *= BH
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.004, segments=2, affect='EDGES')
    uv = bm.loops.layers.uv.new()
    for fc in bm.faces:
        n = fc.normal
        fc.material_index = 0 if abs(n.z) > 0.7 else 1
        for l in fc.loops:
            c = l.vert.co
            if abs(n.z) > 0.7:
                l[uv].uv = (c.y / BD + 0.5, c.x / BW + 0.5)
            else:
                l[uv].uv = ((c.x + c.y) * 3, c.z / BH * 6)
    me = bpy.data.meshes.new('bundle_me'); bm.to_mesh(me); bm.free()
    me.materials.append(top); me.materials.append(edge)
    # strap as separate thin band
    sb = bmesh.new(); bmesh.ops.create_cube(sb, size=1.0)
    for v in sb.verts:
        v.co.x *= BW * 1.02; v.co.y *= 0.035 * BS; v.co.z *= BH * 1.04
    uv2 = sb.loops.layers.uv.new()
    for fc in sb.faces:
        for l in fc.loops:
            c = l.vert.co; l[uv2].uv = (c.x / BW + 0.5, c.z / BH + 0.5) if abs(fc.normal.z) < 0.7 else (c.x / BW + 0.5, c.y / (0.035 * BS) + 0.5)
    sm = bpy.data.meshes.new('strap_me'); sb.to_mesh(sm); sb.free(); sm.materials.append(strap)
    return me


def bundle(name, coll, loc, parent=None, rz=0.0):
    me = bundle_mesh()
    o = C.new_obj(name, me, coll); o.location = loc; o.rotation_euler = (0, 0, rz)
    s = C.new_obj(name + '_strap', bpy.data.meshes['strap_me'], coll); s.parent = o
    if parent:
        o.parent = parent
    return o


def crore_block(name, coll, loc, slices=10, high=10, seed=0):
    """1 crore = 100 bundles of 1 lakh: `slices` slices along X, each slice = `high` bundles stacked.
    Returns (root, [slice_empties]) ; each slice empty parents its bundles (slice i occupies x = i*BW)."""
    rnd = random.Random(seed)
    root = target(name, loc, coll)
    sl = []
    x0 = -(slices - 1) * BW / 2
    for i in range(slices):
        e = target(f'{name}_s{i}', (x0 + i * BW, 0, 0), coll); e.parent = root
        for j in range(high):
            b = bundle(f'{name}_b{i}_{j}', coll, (rnd.uniform(-0.004, 0.004), rnd.uniform(-0.01, 0.01), BH / 2 + j * BH * 1.01), parent=e,
                       rz=rnd.uniform(-0.02, 0.02))
        sl.append(e)
    return root, sl


def pedestal(coll, loc=PED, r=1.25):
    cy = emit('ped_glow', (0.15, 0.85, 1.0), 3.5)
    body = C.mat('ped_body', (0.02, 0.05, 0.12), rough=0.2, metal=0.6, coat=0.6)
    a = C.cyl('ped', r, 0.16, loc + Vector((0, 0, 0.08)), body, coll, verts=96)
    b = C.cyl('ped_top', r * 0.97, 0.012, loc + Vector((0, 0, 0.165)), C.mat('ped_topm', (0.05, 0.4, 0.55), rough=0.15, coat=1.0), coll, verts=96)
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.025, major_segments=128, location=loc + Vector((0, 0, 0.16)))
    t = bpy.context.active_object; t.data.materials.append(cy)
    for c in t.users_collection: c.objects.unlink(t)
    coll.objects.link(t)
    return 0.172


def vault(coll, loc=VAULT, yaw=35, sign=True):
    """Big steel vault: frame + open round door; mouth faces -X rotated by yaw (deg). Returns mouth point (world)."""
    root = target('vault_root', loc, coll); root.rotation_euler = (0, 0, math.radians(yaw))
    steel = C.mat('vault_steel', (0.45, 0.47, 0.5), rough=0.3, metal=1.0, kind='brushed')
    dark = C.mat('vault_dark', (0.01, 0.01, 0.012), rough=0.8)
    gold = emit('vault_gold', (1.0, 0.7, 0.2), 2.5)
    inner = C.mat('vault_inner', (0.10, 0.08, 0.05), rough=0.35, metal=0.8)
    parts = [C.box('v_sideL', (1.6, 0.35, 2.8), (0.8, -1.125, 1.4), steel, coll, bevel=0.03),
             C.box('v_sideR', (1.6, 0.35, 2.8), (0.8, 1.125, 1.4), steel, coll, bevel=0.03),
             C.box('v_top', (1.6, 2.6, 0.7), (0.8, 0, 2.45), steel, coll, bevel=0.03),
             C.box('v_backw', (0.15, 2.6, 2.8), (1.525, 0, 1.4), steel, coll),
             C.box('v_floor', (1.6, 1.9, 0.04), (0.8, 0, 0.02), inner, coll),
             C.box('v_inL', (1.45, 0.02, 2.1), (0.8, -0.94, 1.05), inner, coll),
             C.box('v_inR', (1.45, 0.02, 2.1), (0.8, 0.94, 1.05), inner, coll),
             C.box('v_inB', (0.02, 1.9, 2.1), (1.44, 0, 1.05), inner, coll),
             C.box('v_glow', (0.05, 1.7, 0.08), (0.02, 0, 0.12), gold, coll),
             C.box('v_glow2', (0.04, 1.85, 0.06), (1.42, 0, 2.0), gold, coll)]
    lt = C.point('vault_in_light', (0, 0, 0), 120, color=(1.0, 0.72, 0.35), radius=0.4); lt.parent = root; lt.location = (0.9, 0, 1.6)
    # round door swung open
    door = C.cyl('v_door', 1.0, 0.25, (0, 0, 0), steel, coll, verts=64)
    door.rotation_euler = (0, math.pi / 2, 0)
    hinge = target('v_hinge', (-0.05, -1.0, 1.15), coll); door.parent = hinge; door.location = (-0.15, 1.0 - 0.15, 0)
    hinge.rotation_euler = (0, 0, math.radians(-110))
    for i in range(6):
        a = i * math.pi / 3
        bar = C.cyl('v_bolt%d' % i, 0.05, 0.35, (0, 0, 0), steel, coll); bar.parent = door
        bar.location = (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.2)
    wheel = C.cyl('v_wheel', 0.25, 0.08, (0, 0, -0.18), C.mat('vchrome', (0.9, 0.9, 0.92), rough=0.1, metal=1), coll); wheel.parent = door
    hinge.parent = root
    for p in parts:
        p.parent = root
    if sign:
        sm = img_mat('vault_sign', TXK + 'vault_sign.png', emit=2.0)
        sg = C.plane('v_sign', 2.4, 0.6, (-0.06, 0, 2.55), sm, coll, rot=(math.pi / 2, 0, -math.pi / 2)); sg.parent = root
    bpy.context.view_layer.update()
    return root.matrix_world @ Vector((-0.1, 0, 0.0))


def confetti(coll, center, f0, f1, n=260, radius=2.5, top=4.5, seed=3):
    """Falling confetti (keyframed tumbling squares)."""
    rnd = random.Random(seed)
    cols = [(1, 0.8, 0.1), (0.1, 0.8, 1), (1, 0.2, 0.4), (0.3, 1, 0.4), (1, 1, 1)]
    mats = [C.mat('conf%d' % i, c, rough=0.4, metal=0.3) for i, c in enumerate(cols)]
    me = bpy.data.meshes.new('conf_me'); bm = bmesh.new()
    for v in ((-1, -0.6), (1, -0.6), (1, 0.6), (-1, 0.6)):
        bm.verts.new((v[0] * 0.018, v[1] * 0.018, 0))
    bm.faces.new(bm.verts); bm.to_mesh(me); bm.free()
    for i in range(n):
        m = me.copy(); m.materials.append(rnd.choice(mats))
        o = C.new_obj('conf%d' % i, m, coll)
        x, y = center.x + rnd.uniform(-radius, radius), center.y + rnd.uniform(-radius, radius)
        z0 = top + rnd.uniform(0, 2.5); spd = rnd.uniform(0.7, 1.2)
        t0 = f0 + rnd.uniform(-10, 10)
        for f in range(int(f0) - 12, int(f1) + 1, 6):
            t = (f - t0) / 30.0
            z = max(0.01, z0 - spd * max(0, t) * 1.0)
            o.location = (x + 0.15 * math.sin(t * 2 + i), y + 0.15 * math.cos(t * 1.7 + i), z)
            o.rotation_euler = (t * 5 + i, t * 3.3 + i * 0.5, t * 2.1)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    return None


def key_path(o, keys, interp='BEZIER'):
    """keys: list of (frame, (x,y,z)) location keys."""
    for f, p in keys:
        o.location = p; o.keyframe_insert('location', frame=f)
    set_interp(o, interp)


def glow_pulse(m, f0, f1, base, peak, period=12):
    """Animate emission strength of material m (Principled)."""
    p = m.node_tree.nodes.get('Principled BSDF') or m.node_tree.nodes.get('Emission')
    inp = p.inputs['Emission Strength'] if 'Emission Strength' in p.inputs else p.inputs['Strength']
    f = f0; up = True
    while f <= f1:
        inp.default_value = peak if up else base; inp.keyframe_insert('default_value', frame=f); up = not up; f += period // 2
    inp.default_value = base; inp.keyframe_insert('default_value', frame=f1 + 4)


def swap_screen(plane_mat, img_path, f):
    """Change the image of an img_mat at frame f (keyframed via mix)."""
    pass
