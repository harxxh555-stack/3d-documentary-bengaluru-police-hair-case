"""3dhub 'Chinakuri mine blast' explainer: underground coal gallery (rock walls, steel arches, lagging, rails, lamps,
vent duct), shaft, surface yard with headframe + ventilation fan, miners (navy coveralls, helmets with cap lamps),
rescuers (orange suits + breathing sets), methane molecules, coal seam cutaway.
World: Z up, metres. Gallery runs along +Y from y=0 (camera end) to y=L (coal face).
Stylised explainer: no gore, generic people (no real likeness), fictional props; real place name only on the gate sign."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projecttanker/scripts')
from tanker_lib import *          # C, emit_mat, path_cam, rb, parse_args, spark_burst, empty, parent, key_fn, tex_mat, paint,
                                  # bar, vapour, fire_cloud, fireball, person, silhouette, _nm, setup (volumes), ...
import tanker_lib
from tanker_lib import _nm, _time_value
import atm_lib
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

P = '/home/user/projectcoal'
OUT = P + '/renders/frames'
PH = '/home/user/assets_src/polyhaven/'
GAUGE = 0.62


def render_shot(s, cam, name, n, args, step=1, f0=1):
    """Like pm_base.render_shot, but volume shots get a coarser volume step (much faster, little visible change)."""
    args = dict(args); args.setdefault('out', OUT)
    step = int(args.get('step', step))
    if step > 1:
        name = name + '_s%d' % step          # every Nth frame; fill_steps.py blends the in-betweens
    s.camera = cam
    has_vol = any(o.type == 'MESH' and o.active_material and o.active_material.node_tree and
                  o.active_material.node_tree.nodes['Material Output'].inputs['Volume'].is_linked
                  for o in s.objects if o.active_material is not None and o.active_material.use_nodes)
    s.cycles.volume_step_rate = 8.0 if has_vol else 4.0
    s.cycles.volume_max_steps = 48 if has_vol else 96
    s.cycles.volume_bounces = 0
    s.cycles.samples = int(args.get('spp', s.cycles.samples))
    if has_vol and 'probe' not in args:
        s.cycles.samples = min(s.cycles.samples, 8) if not name.startswith('TH') else s.cycles.samples
    probe = 'probe' in args
    if probe:
        s.render.resolution_percentage = 30; s.cycles.samples = 8
    d = os.path.join(args['out'], ('probe_' if probe else '') + name)
    os.makedirs(d, exist_ok=True)
    frames = list(range(f0, f0 + n, step))
    if probe:
        frames = [frames[int(len(frames) * float(q))] for q in args.get('pq', '0.1,0.5,0.9').split(',')]
    print('VOLUME', has_vol, 'step', s.cycles.volume_step_rate, 'spp', s.cycles.samples)
    for i, f in enumerate(frames):
        pth = os.path.join(d, '%04d.jpg' % (frames.index(f) + 1 if probe else i + 1))
        if os.path.exists(pth):
            continue
        s.frame_set(f); s.render.filepath = pth
        bpy.ops.render.render(write_still=True)
    print('DONE', name)


def setup(res=0.6, spp=10, exp=0.0, frame_end=300, world=(0.0015, 0.0018, 0.0025)):
    s = tanker_lib._lift_setup(res=res, spp=spp, exp=exp, frame_end=frame_end, world=world)
    s.cycles.volume_step_rate = 3.0
    s.cycles.volume_bounces = 0
    s.cycles.max_bounces = 6
    s.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [
        i.name for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['look'].enum_items] else s.view_settings.look
    return s


# ------------------------------------------------------------------ materials
def pbr(name, tex, scale=1.0, tint=(1, 1, 1), rough_mul=1.0, bump=0.5, box=True, dark=1.0, spec=0.5):
    """Box-projected Poly Haven PBR (object coords) so walls/arches don't streak."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    p = nd['Principled BSDF']
    tc = nd.new('ShaderNodeTexCoord'); mp = nd.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    ln.new(tc.outputs['Object'], mp.inputs['Vector'])
    base = PH + 'textures/%s/%s_' % (tex, tex)

    def img(kind, cs):
        fn = base + kind + '.jpg'
        if not os.path.exists(fn):
            return None
        n = nd.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(fn, check_existing=True)
        n.image.colorspace_settings.name = cs
        if box:
            n.projection = 'BOX'; n.projection_blend = 0.35
        ln.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n
    d = img('diff', 'sRGB')
    if d:
        mx = nd.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = tuple(t * dark for t in tint) + (1,)
        ln.new(d.outputs['Color'], mx.inputs[6]); ln.new(mx.outputs[2], p.inputs['Base Color'])
    r = img('rough', 'Non-Color')
    if r:
        mr = nd.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = rough_mul
        ln.new(r.outputs['Color'], mr.inputs[0]); ln.new(mr.outputs[0], p.inputs['Roughness'])
    nm = img('nor', 'Non-Color')
    if nm:
        nn = nd.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump * 2
        ln.new(nm.outputs['Color'], nn.inputs['Color']); ln.new(nn.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Specular IOR Level'].default_value = spec
    return m


def plain(name, col, rough=0.5, metal=0.0, emit=None):
    return C.mat(name, col, rough=rough, metal=metal) if emit is None else emit_mat(name, col, emit)


def rock_mat():
    return pbr('rock', 'rock_wall_08', scale=0.35, tint=(0.55, 0.5, 0.46), bump=0.8, dark=0.9)


def coal_mat():
    """Coal face: near-black, glassy glints (bright specks of high spec / low roughness)."""
    if 'coal' in bpy.data.materials:
        return bpy.data.materials['coal']
    m = pbr('coal', 'dark_rock', scale=0.6, tint=(0.06, 0.06, 0.065), rough_mul=0.8, bump=1.0, spec=0.6)
    return m


def gravel_mat():
    return pbr('gravel', 'gravel_floor', scale=0.5, tint=(0.32, 0.3, 0.28), bump=0.7)


def plank_mat():
    return pbr('plank', 'old_planks_02', scale=0.6, tint=(0.55, 0.45, 0.35), bump=0.6)


def rust_mat(name='rust', tint=(0.6, 0.55, 0.5)):
    return pbr(name, 'green_metal_rust', scale=1.2, tint=tint, bump=0.4)


def concrete_mat(name='conc', tint=(0.6, 0.6, 0.58)):
    return pbr(name, 'dirty_concrete', scale=0.4, tint=tint, bump=0.5)


def corr_mat(name='corr', tint=(0.55, 0.55, 0.55)):
    return pbr(name, 'corrugated_iron', scale=0.5, tint=tint, bump=0.8)


# ------------------------------------------------------------------ gallery
def profile_pts(w=4.6, wall_h=1.9, top=3.3, n=18):
    """Cross-section (x, z) of a steel-arched roadway: straight sides + elliptic crown."""
    hw = w / 2
    pts = [(-hw, 0.0), (-hw, wall_h)]
    for i in range(1, n):
        a = math.pi - math.pi * i / n
        pts.append((hw * math.cos(a), wall_h + (top - wall_h) * math.sin(a)))
    pts += [(hw, wall_h), (hw, 0.0)]
    return pts


def gallery(coll, L=60.0, w=4.6, top=3.3, seed=2, face=True, arch_step=1.4, lamps=6.0, duct=True, rails=True,
            lamp_col=(1.0, 0.78, 0.5), lamp_e=60.0, style='steel'):
    """Underground roadway along +Y.  Returns dict with lamp objects (for flicker) and the root."""
    rnd = random.Random(seed)
    root = empty('gal', (0, 0, 0), coll)
    # rock skin: profile pushed out 0.35 m, irregular via displace
    prof = [(x * 1.12, z * 1.1) for x, z in profile_pts(w, 1.9, top)]
    bm = bmesh.new()
    ny = int(L / 0.5) + 1
    rows = []
    for j in range(ny):
        y = -2.0 + j * (L + 4.0) / (ny - 1)
        rows.append([bm.verts.new((x, y, z)) for x, z in prof])
    for j in range(ny - 1):
        for i in range(len(prof) - 1):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new('gal_rock'); bm.to_mesh(me); bm.free()
    rock = bpy.data.objects.new('gal_rock', me); coll.objects.link(rock)
    for p in me.polygons:
        p.use_smooth = True
    sd = rock.modifiers.new('sub', 'SUBSURF'); sd.levels = 2; sd.render_levels = 2; sd.subdivision_type = 'SIMPLE'
    tx = bpy.data.textures.new('gal_disp', 'CLOUDS'); tx.noise_scale = 0.55; tx.noise_depth = 3
    dp = rock.modifiers.new('disp', 'DISPLACE'); dp.texture = tx; dp.strength = -0.28; dp.texture_coords = 'GLOBAL'
    rock.data.materials.append(rock_mat())
    # floor
    fl = C.box('gal_floor', (w * 1.2, L + 4, 0.1), (0, L / 2, -0.05), gravel_mat(), coll)
    # coal face at the end
    if face:
        bmf = bmesh.new()
        n = 24
        vs = [[bmf.verts.new((x * 1.15, L + 0.15 * math.sin(x * 3 + z * 2), z * 1.12)) for x in [(-w * 0.62) + w * 1.24 * i / n for i in range(n + 1)]]
              for z in [3.8 * k / n for k in range(n + 1)]]
        for k in range(n):
            for i in range(n):
                bmf.faces.new((vs[k][i], vs[k][i + 1], vs[k + 1][i + 1], vs[k + 1][i]))
        mf = bpy.data.meshes.new('coalface'); bmf.to_mesh(mf); bmf.free()
        cf = bpy.data.objects.new('coalface', mf); coll.objects.link(cf)
        s2 = cf.modifiers.new('sub', 'SUBSURF'); s2.levels = 1; s2.render_levels = 2
        t2 = bpy.data.textures.new('cf_disp', 'VORONOI'); t2.noise_scale = 0.3
        d2 = cf.modifiers.new('disp', 'DISPLACE'); d2.texture = t2; d2.strength = 0.35; d2.direction = 'Y'; d2.texture_coords = 'GLOBAL'
        cf.data.materials.append(coal_mat())
    # steel arches (I-beam profile swept along the arch) + lagging boards
    ib = bpy.data.curves.new('ibeam_prof', 'CURVE'); ib.dimensions = '2D'
    sp = ib.splines.new('POLY')
    pr = [(-0.06, -0.05), (0.06, -0.05), (0.06, -0.035), (0.012, -0.035), (0.012, 0.035), (0.06, 0.035), (0.06, 0.05),
          (-0.06, 0.05), (-0.06, 0.035), (-0.012, 0.035), (-0.012, -0.035), (-0.06, -0.035)]
    sp.points.add(len(pr) - 1)
    for i, (a, b) in enumerate(pr):
        sp.points[i].co = (a, b, 0, 1)
    sp.use_cyclic_u = True
    ibo = bpy.data.objects.new('ibeam_prof', ib); coll.objects.link(ibo); ibo.hide_render = True; ibo.hide_viewport = True
    am = rust_mat('arch_steel', (0.38, 0.36, 0.34))
    apr = [(x * 1.0, z) for x, z in profile_pts(w, 1.9, top)]
    na = int(L / arch_step)
    pm = plank_mat()
    for k in range(na):
        y = 0.6 + k * arch_step
        if style == 'timber':      # 1958: timber sets (two raking posts + cap) with plank lagging overhead
            tm = pbr('timber', 'old_planks_02', scale=1.4, tint=(0.42, 0.33, 0.24))
            for sx in (-1, 1):
                bar('post%d_%d' % (k, sx), (sx * (w / 2 - 0.1), y, 0), (sx * (w / 2 - 0.3), y, 2.45), 0.2, tm, coll)
            bar('cap%d' % k, (-(w / 2 - 0.1), y, 2.55), ((w / 2 - 0.1), y, 2.55), 0.22, tm, coll)
            for i in range(5):
                C.box('tlag%d_%d' % (k, i), (0.3, arch_step * 1.02, 0.05), (-w / 2 + 0.5 + i * (w - 1.0) / 4, y + arch_step / 2, 2.7),
                      pm, coll, rot=(0, rnd.uniform(-0.06, 0.06), rnd.uniform(-0.03, 0.03)))
            continue
        cu = bpy.data.curves.new('arch%d' % k, 'CURVE'); cu.dimensions = '3D'
        s3 = cu.splines.new('POLY'); s3.points.add(len(apr) - 1)
        for i, (x, z) in enumerate(apr):
            s3.points[i].co = (x, y, z, 1)
        cu.bevel_mode = 'OBJECT'; cu.bevel_object = ibo; cu.use_fill_caps = True
        o = bpy.data.objects.new('arch%d' % k, cu); coll.objects.link(o); o.data.materials.append(am)
        # lagging boards between this arch and the next (crown + upper walls)
        if k < na - 1:
            for i in range(2, len(apr) - 3, 2):
                (x0, z0), (x1, z1) = apr[i], apr[i + 1]
                mx_, mz = (x0 + x1) / 2, (z0 + z1) / 2
                ang = math.atan2(z1 - z0, x1 - x0)
                nx, nz = -math.sin(ang), math.cos(ang)
                b = C.box('lag%d_%d' % (k, i), (math.hypot(x1 - x0, z1 - z0) * 0.95, arch_step * 1.02, 0.04),
                          (mx_ + nx * 0.09, y + arch_step / 2, mz + nz * 0.09), pm, coll, rot=(0, -ang, 0))
                b.rotation_euler = (rnd.uniform(-0.03, 0.03), -ang + rnd.uniform(-0.05, 0.05), 0)
    # rails + sleepers
    if rails:
        rm = C.mat('rail', (0.22, 0.2, 0.19), rough=0.35, metal=0.9)
        for sx in (-GAUGE / 2, GAUGE / 2):
            C.box('rail_%s' % sx, (0.05, L + 4, 0.08), (sx - 0.4, L / 2, 0.06), rm, coll)
        sm = pbr('sleeper', 'old_planks_02', scale=1.0, tint=(0.3, 0.25, 0.2))
        for k in range(int(L / 0.7)):
            C.box('slp%d' % k, (1.0, 0.16, 0.06), (-0.4 + rnd.uniform(-0.03, 0.03), 0.3 + k * 0.7, 0.02), sm, coll,
                  rot=(0, 0, rnd.uniform(-0.04, 0.04)))
    # vent duct (flexible, yellow) along upper right
    if duct and style != 'timber':
        dm = C.mat('duct', (0.75, 0.55, 0.06), rough=0.6)
        d = C.cyl('duct', 0.32, L + 2, (w * 0.32, L / 2, top - 0.55), dm, coll, verts=24, rot=(math.pi / 2, 0, 0))
        rm2 = C.mat('duct_ring', (0.12, 0.1, 0.05), rough=0.6)
        for k in range(int(L / 0.5)):
            C.cyl('dr%d' % k, 0.335, 0.03, (w * 0.32, 0.25 + k * 0.5, top - 0.55), rm2, coll, verts=24, rot=(math.pi / 2, 0, 0))
        # cables along left wall
        cm = C.mat('cable', (0.02, 0.02, 0.02), rough=0.5)
        for k, z in enumerate((1.55, 1.7, 1.82)):
            cu = bpy.data.curves.new('cab%d' % k, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.018 - 0.004 * k
            s4 = cu.splines.new('POLY'); npt = int(L / arch_step) * 4 + 1; s4.points.add(npt - 1)
            for i in range(npt):
                y = i * arch_step / 4; ph = (i % 4) / 4.0
                s4.points[i].co = (-w / 2 + 0.12, y, z - 0.08 * math.sin(ph * math.pi), 1)
            o = bpy.data.objects.new('cab%d' % k, cu); coll.objects.link(o); o.data.materials.append(cm)
    # lamps: caged bulkheads on the left wall + warm point lights
    lamp_objs = []
    lm_on = emit_mat('lamp_glow', lamp_col, 12.0)
    hm = C.mat('lamp_body', (0.05, 0.05, 0.05), rough=0.5, metal=0.6)
    y = 2.0 if style != 'timber' else L + 10
    while y < L - 2:
        body = C.box('lb_%d' % int(y), (0.08, 0.2, 0.28), (-w / 2 + 0.12, y, 2.15), hm, coll)
        g = C.cyl('lg_%d' % int(y), 0.07, 0.16, (-w / 2 + 0.2, y, 2.15), lm_on, coll, verts=12, rot=(0, 0, 0))
        lt = C.point('lp_%d' % int(y), (-w / 2 + 0.45, y, 2.15), lamp_e, color=lamp_col, radius=0.08)
        lamp_objs.append(lt)
        y += lamps
    return dict(root=root, lamps=lamp_objs, L=L, w=w, top=top)


def flicker_lamps(lamps, f0, f1, seed=4, base=None, off_after=None):
    """Random brownout flicker between f0 and f1; optionally all off from off_after."""
    rnd = random.Random(seed)
    for lt in lamps:
        e = lt.data.energy if base is None else base
        lt.data.energy = e; lt.data.keyframe_insert('energy', frame=f0)
        for f in range(f0, f1 + 1, 2):
            lt.data.energy = e * (rnd.choice((0.05, 0.3, 1.0, 1.0, 0.6))); lt.data.keyframe_insert('energy', frame=f)
        if off_after is not None:
            lt.data.energy = 0.0; lt.data.keyframe_insert('energy', frame=off_after)
        set_interp(lt.data, 'CONSTANT')


def mine_tub(name, coll, y, x=-0.4, coal=True):
    """Small coal tub (mine car) on the rails."""
    root = empty(name, (x, y, 0.0), coll)
    rm = rust_mat('tub_steel', (0.4, 0.33, 0.28))
    kids = [C.box(name + '_b', (0.85, 1.3, 0.62), (0, 0, 0.55), rm, coll, bevel=0.03)]
    wm = C.mat('tub_wheel', (0.08, 0.08, 0.08), rough=0.4, metal=0.8)
    for sx in (-GAUGE / 2, GAUGE / 2):
        for sy in (-0.42, 0.42):
            kids.append(C.cyl(name + '_w%s%s' % (sx, sy), 0.14, 0.05, (sx, sy, 0.15), wm, coll, verts=16, rot=(0, math.pi / 2, 0)))
    if coal:
        kids.append(C.sphere(name + '_coal', 0.4, (0, 0, 0.82), coal_mat(), coll, scale=(1.0, 1.5, 0.35)))
    parent(kids, root)
    return root


# ------------------------------------------------------------------ people
ROLES_MINER = ['byst1', 'byst2', 'guest', 'jeweller', 'cop2', 'tmanc', 'judge']


def attach(ch, obj, bone, offset=(0, 0, 0), rot=(0, 0, 0)):
    """Parent a prop to any Rocketbox bone (offset in metres, bone space)."""
    obj.parent = ch.arm; obj.parent_type = 'BONE'; obj.parent_bone = bone
    b = ch.arm.data.bones[bone]
    s = 1.0 / ch.arm.scale.x
    obj.location = (offset[0] * s, offset[1] * s - b.length, offset[2] * s)
    obj.rotation_euler = [math.radians(a) for a in rot]
    obj.scale = (s, s, s)


def helmet(name, coll, col=(0.95, 0.85, 0.1), lamp=True, lamp_e=40.0):
    """Hard hat with cap lamp; built around origin = top of skull, brim forward -Y. Returns (root, spot)."""
    root = empty(name, (0, 0, 0), coll)
    hm = C.mat(name + '_m', col, rough=0.35)
    # real hard-hat proportions: shell ~21 x 25 cm, short brim, slightly longer front peak
    dome = C.sphere(name + '_dome', 0.105, (0, 0, -0.02), hm, coll, scale=(1.0, 1.18, 0.85))
    brim = C.cyl(name + '_brim', 0.116, 0.008, (0, -0.006, -0.052), hm, coll, verts=32)
    brim.scale = (1.0, 1.22, 1.0)
    peak = C.cyl(name + '_peak', 0.06, 0.008, (0, -0.118, -0.054), hm, coll, verts=24)
    peak.scale = (1.4, 0.7, 1.0)
    ridge = C.box(name + '_ridge', (0.022, 0.2, 0.02), (0, 0.0, 0.066), hm, coll, bevel=0.008)
    kids = [dome, brim, peak, ridge]
    spot = None
    if lamp:
        bm_ = C.mat('caplamp_body', (0.05, 0.05, 0.05), rough=0.4)
        kids.append(C.cyl(name + '_lb', 0.024, 0.035, (0, -0.122, -0.004), bm_, coll, verts=16, rot=(math.pi / 2, 0, 0)))
        kids.append(C.cyl(name + '_lg', 0.019, 0.006, (0, -0.141, -0.004), emit_mat('caplamp_glow', (1.0, 0.97, 0.9), 25.0), coll,
                          verts=16, rot=(math.pi / 2, 0, 0)))
        sd = bpy.data.lights.new(name + '_beam', 'SPOT'); sd.energy = lamp_e; sd.spot_size = math.radians(38)
        sd.spot_blend = 0.6; sd.shadow_soft_size = 0.02; sd.color = (1.0, 0.96, 0.9)
        spot = bpy.data.objects.new(name + '_beam', sd); coll.objects.link(spot)
        spot.location = (0, -0.15, -0.004); spot.rotation_euler = (math.radians(100), 0, 0)
        kids.append(spot)
    parent(kids, root)
    return root, spot


def recolor_role(role, new_role, cloth_hue, sat=0.75, vmul=0.8, skin_keep=True):
    """Clothing pixels of an existing cast texture -> uniform coverall colour (keeps folds). Writes TEX/new_role."""
    import numpy as np
    from PIL import Image
    sys.path.insert(0, '/home/user/project/v2/scripts')
    import char_textures as ct
    src = rb.TEX + role + '/'; dst = rb.TEX + new_role + '/'
    if os.path.exists(dst + 'body_color.png'):
        return
    os.makedirs(dst, exist_ok=True)
    B = np.asarray(Image.open(src + 'body_color.png').convert('RGBA')).astype(np.float64) / 255
    rgb = B[..., :3]
    h, s, v = ct.rgb2hsv(rgb)
    sk = ct.skin_mask(h, s, v)
    cloth = ~sk & (v > 0.03)
    lum = np.clip(v / max(1e-3, np.median(v[cloth])), 0.35, 1.6) * vmul
    out = rgb.copy()
    hc = np.full(h.shape, cloth_hue)
    o2 = ct.hsv2rgb(hc, np.full(h.shape, sat), np.clip(0.5 * lum, 0, 1))
    out[cloth] = o2[cloth]
    B2 = B.copy(); B2[..., :3] = out
    Image.fromarray((np.clip(B2, 0, 1) * 255).astype(np.uint8)).save(dst + 'body_color.png')
    import shutil
    for f in os.listdir(src):
        if f != 'body_color.png' and not os.path.exists(dst + f):
            shutil.copy(src + f, dst + f)
    rb.SRC[new_role] = rb.SRC[role]; rb.BUILD[new_role] = rb.BUILD[role]; rb.GROUND[new_role] = rb.GROUND[role]
    if role in rb.SEX:
        rb.SEX[new_role] = rb.SEX[role]


def register_role(role, new_role):
    rb.SRC[new_role] = rb.SRC[role]; rb.BUILD[new_role] = rb.BUILD[role]; rb.GROUND[new_role] = rb.GROUND[role]
    if role in rb.SEX:
        rb.SEX[new_role] = rb.SEX[role]


def worker(coll, role, name, xy, yaw, kind='miner', clip='m_idle_neutral_01', f_len=200, z=0.0, offset=0, lamp=True,
           hcol=None, lamp_e=40.0, walk=None, tape=False):
    """kind: miner (navy coverall, yellow hat, cap lamp), super (khaki, white hat), rescue (orange, red hat, breathing set),
    old (1958: grey-brown, cloth cap, no lamp)."""
    tag = dict(miner='_mn', super='_sv', rescue='_rs', old='_od', army='_ar')[kind]
    hue = dict(miner=0.62, super=0.11, rescue=0.06, old=0.08, army=0.22)[kind]
    sat = dict(miner=0.7, super=0.35, rescue=0.95, old=0.25, army=0.45)[kind]
    vm = dict(miner=0.55, super=1.0, rescue=1.25, old=0.75, army=0.6)[kind]
    nr = role + tag
    recolor_role(role, nr, hue, sat, vm)
    register_role(role, nr)
    if walk:
        ch = rb.Char(nr, coll, name=name)
        ch.place(1, xy, yaw_deg=yaw, z=z)
        ch.walk(walk['pts'], walk.get('f', 1), clip=walk.get('clip', 'm_walk_neutral_01'), ease=walk.get('ease', 8))
    else:
        ch = person(coll, nr, name, xy, yaw, clip=clip, f_len=f_len, z=z, offset=offset)
    if tape and kind in ('miner', 'rescue'):
        bands(ch, coll, col=(0.95, 0.75, 0.2) if kind == 'miner' else (0.9, 0.9, 0.85))
    hc = hcol or dict(miner=(0.95, 0.78, 0.08), super=(0.92, 0.92, 0.9), rescue=(0.8, 0.1, 0.06), old=(0.3, 0.25, 0.2),
                      army=(0.2, 0.26, 0.15))[kind]
    spot = None
    if kind != 'old':
        hr, spot = helmet(name + '_hat', coll, col=hc, lamp=lamp and kind in ('miner', 'super', 'rescue'), lamp_e=lamp_e)
        attach(ch, hr, 'Bip01 Head', offset=(0.198, -0.022, 0.0))
        # Rocketbox head bone: +X = up, +Y = face forward, +Z = side  -> helmet +Z up, -Y forward
        hr.rotation_euler = Matrix(((0, 0, 1), (0, -1, 0), (1, 0, 0))).to_euler()
        ch.hat = hr
    if kind == 'rescue':
        bp_ = C.mat('ba_cyl', (0.85, 0.85, 0.82), rough=0.3, metal=0.6)
        pack = empty(name + '_ba', (0, 0, 0), coll)
        cy_ = C.cyl(name + '_bac', 0.09, 0.55, (0, 0.17, 0.0), bp_, coll, verts=20)
        fr = C.box(name + '_baf', (0.3, 0.06, 0.55), (0, 0.11, 0.0), C.mat('ba_frame', (0.05, 0.05, 0.05), rough=0.5), coll)
        parent([cy_, fr], pack)
        attach(ch, pack, 'Bip01 Spine2', offset=(0.0, 0.0, 0.0))
        pack.rotation_euler = Matrix(((0, 0, 1), (0, -1, 0), (1, 0, 0))).to_euler()
        ch.pack = pack
    ch.spot = spot
    return ch


def bands(ch, coll, col=(1.0, 0.55, 0.05)):
    """Reflective tape rings on upper arms, calves and waist (readable silhouettes in the dark)."""
    m = emit_mat('reflect_tape', col, 0.6) if False else C.mat('reflect_tape', col, rough=0.25)
    s = ch.arm.scale.x
    for bone, r, fr in (('Bip01 L UpperArm', 0.062, 0.55), ('Bip01 R UpperArm', 0.062, 0.55), ('Bip01 L Calf', 0.07, 0.55),
                        ('Bip01 R Calf', 0.07, 0.55), ('Bip01 Spine', 0.17, 0.3)):
        b = ch.arm.data.bones[bone]
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.012, major_segments=24, minor_segments=6)
        t = bpy.context.active_object; t.name = ch.name + '_band_' + bone[-6:]
        for c_ in t.users_collection:
            c_.objects.unlink(t)
        coll.objects.link(t); t.data.materials.append(m)
        t.parent = ch.arm; t.parent_type = 'BONE'; t.parent_bone = bone
        t.location = (0, -b.length * (1 - fr), 0)
        t.rotation_euler = (math.radians(90), 0, 0)
        t.scale = (1 / s, 1 / s, 1 / s)


# ------------------------------------------------------------------ shaft + surface
def shaft(coll, depth=90.0, r=3.0, top=0.0):
    """Vertical concrete-lined shaft (axis Z, collar at z=top). Buntons every 3 m, guides, pipes, cable."""
    bm = bmesh.new(); n = 40; rows = []
    nz = int(depth / 1.0) + 1
    for j in range(nz):
        z = top - j * depth / (nz - 1)
        rows.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    for j in range(nz - 1):
        for i in range(n):
            bm.faces.new((rows[j][i], rows[j][(i + 1) % n], rows[j + 1][(i + 1) % n], rows[j + 1][i]))
    me = bpy.data.meshes.new('shaft'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('shaft', me); coll.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    o.data.materials.append(concrete_mat('shaft_conc', (0.42, 0.4, 0.38)))
    st = rust_mat('shaft_steel', (0.35, 0.3, 0.27))
    ringm = C.mat('shaft_ring', (0.15, 0.14, 0.13), rough=0.7)
    for j in range(int(depth / 3)):
        z = top - 1.5 - j * 3.0
        bar('bun%d' % j, (-r, -0.9, z), (r, -0.9, z), 0.14, st, coll)
        bar('bunb%d' % j, (-r, 0.9, z), (r, 0.9, z), 0.14, st, coll)
        bpy.ops.mesh.primitive_torus_add(major_radius=r - 0.06, minor_radius=0.06, location=(0, 0, z - 0.6), major_segments=48, minor_segments=8)
        tr = bpy.context.active_object; tr.name = 'sr%d' % j; tr.data.materials.append(ringm)
        for c_ in list(tr.users_collection):
            c_.objects.unlink(tr)
        coll.objects.link(tr)
    for x in (-1.1, 1.1):
        for y in (-0.82, 0.82):
            C.box('guide_%s_%s' % (x, y), (0.1, 0.08, depth), (x, y, top - depth / 2), st, coll)
    pm = C.mat('pipe_blk', (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    for k, a in enumerate((0.3, 0.45, 2.4)):
        C.cyl('spipe%d' % k, 0.09 - 0.02 * k, depth, (r * 0.88 * math.cos(a), r * 0.88 * math.sin(a), top - depth / 2), pm, coll, verts=12)
    lm = emit_mat('shaft_lamp', (1.0, 0.8, 0.5), 14.0)
    for j in range(int(depth / 12)):
        z = top - 6 - j * 12
        C.box('slamp%d' % j, (0.12, 0.12, 0.3), (-r + 0.1, 1.6, z), lm, coll)
        C.point('slp%d' % j, (-r + 0.6, 1.6, z), 45, color=(1.0, 0.78, 0.5), radius=0.1)
    return o


def headframe(coll, x=0.0, y=0.0, h=24.0, foot=3.6):
    """Steel lattice headframe over the shaft with two sheave wheels, back legs toward +Y."""
    st = rust_mat('hf_steel', (0.32, 0.3, 0.3))
    tw = foot * 0.45
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p0 = Vector((x + sx * foot, y + sy * foot, 0)); p1 = Vector((x + sx * tw, y + sy * tw, h))
            legs.append((p0, p1)); bar('hfl_%d%d' % (sx, sy), p0, p1, 0.32, st, coll)
    nb = 8
    for k in range(nb):
        u0, u1 = k / nb, (k + 1) / nb
        for i in range(4):
            a0, a1 = legs[i], legs[(i + 1) % 4] if i < 3 else legs[0]
            pa0 = a0[0].lerp(a0[1], u0); pb1 = legs[[1, 3, 0, 2][i]][0].lerp(legs[[1, 3, 0, 2][i]][1], u1)
            pa1 = a0[0].lerp(a0[1], u1); pb0 = legs[[1, 3, 0, 2][i]][0].lerp(legs[[1, 3, 0, 2][i]][1], u0)
            bar('hfx_%d_%d' % (k, i), pa0, pb1, 0.1, st, coll)
            bar('hfy_%d_%d' % (k, i), pb0, pa1, 0.1, st, coll)
            bar('hfh_%d_%d' % (k, i), pa1, pb1, 0.14, st, coll)
    # back struts
    for sx in (-1, 1):
        bar('hfb_%d' % sx, (x + sx * tw, y + tw, h * 0.92), (x + sx * foot * 1.2, y + h * 0.62, 0), 0.4, st, coll)
    C.box('hf_deck', (foot * 1.3, foot * 1.3, 0.3), (x, y, h + 0.15), st, coll)
    wm = C.mat('sheave', (0.55, 0.12, 0.08), rough=0.45, metal=0.5)
    wheels = []
    for k, sx in enumerate((-0.8, 0.8)):
        wr = empty('sheave%d' % k, (x + sx, y + 0.2, h + 2.4), coll)
        rim = bpy.ops.mesh.primitive_torus_add(major_radius=2.1, minor_radius=0.09, major_segments=48, minor_segments=8,
                                               location=(0, 0, 0), rotation=(0, math.pi / 2, 0))
        rim = bpy.context.active_object; rim.name = 'sheave_rim%d' % k
        for c_ in rim.users_collection:
            c_.objects.unlink(rim)
        coll.objects.link(rim); rim.data.materials.append(wm)
        kids = [rim, C.cyl('sheave_hub%d' % k, 0.25, 0.3, (0, 0, 0), wm, coll, verts=16, rot=(0, math.pi / 2, 0))]
        for i in range(8):
            a = i * math.pi / 4
            kids.append(bar('sp%d_%d' % (k, i), (0, 0, 0), (0, 2.05 * math.cos(a), 2.05 * math.sin(a)), 0.07, wm, coll))
        parent(kids, wr); wheels.append(wr)
        rope = C.mat('rope', (0.1, 0.1, 0.1), rough=0.4, metal=0.7)
        bar('rope_dn%d' % k, (x + sx, y - 1.9, h + 2.4), (x + sx, y - 1.9, -2), 0.04, rope, coll)
        bar('rope_bk%d' % k, (x + sx, y + 0.2 + 2.1, h + 2.4), (x + sx, y + 38, 6), 0.04, rope, coll)
    # warning beacon on top
    C.cyl('hf_beacon', 0.15, 0.25, (x, y, h + 0.45), emit_mat('beacon_red', (1.0, 0.08, 0.04), 30.0), coll, verts=12)
    C.point('hf_beacon_l', (x, y, h + 0.8), 60, color=(1.0, 0.1, 0.05), radius=0.2)
    return wheels


def shed(name, coll, loc, size, rot=0.0, col=(0.45, 0.45, 0.45)):
    w, d, h = size
    m = corr_mat(name + '_m', col)
    b = C.box(name, size, (loc[0], loc[1], h / 2), m, coll, rot=(0, 0, rot))
    rf = C.box(name + '_roof', (w + 0.4, d + 0.4, 0.15), (loc[0], loc[1], h + 0.07), corr_mat('roof_m', (0.35, 0.3, 0.28)), coll,
               rot=(0.06, 0, rot))
    return b


def fan_house(coll, loc=(14.0, -6.0), face_rot=0.0, blades_name='fan_blades'):
    """Concrete fan house with a big round opening, steel grille and a 6-blade axial fan (spins about local Y).
    Opening faces -Y (toward the yard).  Returns (blade_root, motor_box)."""
    x, y = loc
    cm = concrete_mat('fh_conc', (0.52, 0.5, 0.47))
    root = empty('fanhouse', (x, y, 0), coll)
    wall = C.box('fh_wall', (9.0, 1.2, 7.0), (0, 0, 3.5), cm, coll)
    # opening: boolean cylinder
    cut = C.cyl('fh_cut', 2.6, 3.0, (0, 0, 3.6), None, coll, verts=48, rot=(math.pi / 2, 0, 0))
    bo = wall.modifiers.new('hole', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; cut.hide_render = True; cut.hide_viewport = True
    sm = rust_mat('fh_steel', (0.4, 0.38, 0.36))
    bpy.ops.mesh.primitive_torus_add(major_radius=2.65, minor_radius=0.14, major_segments=64, minor_segments=8, location=(0, -0.62, 3.6),
                                     rotation=(math.pi / 2, 0, 0))
    ring = bpy.context.active_object; ring.name = 'fh_ring'
    for c_ in ring.users_collection:
        c_.objects.unlink(ring)
    coll.objects.link(ring); ring.data.materials.append(sm)
    kids = [wall, cut, ring]
    # drum behind (dark interior)
    kids.append(C.cyl('fh_drum', 2.62, 4.0, (0, 2.6, 3.6), C.mat('fh_dark', (0.03, 0.03, 0.03), rough=0.8), coll, verts=48, rot=(math.pi / 2, 0, 0)))
    # fan blades
    br = empty(blades_name, (0, 0.2, 3.6), coll)
    bm_ = C.mat('blade', (0.55, 0.55, 0.52), rough=0.35, metal=0.8)
    bl = [C.cyl('fan_hub', 0.55, 0.5, (0, 0, 0), C.mat('hub', (0.6, 0.1, 0.06), rough=0.4, metal=0.4), coll, verts=24, rot=(math.pi / 2, 0, 0))]
    for i in range(6):
        a = i * math.pi / 3
        b = C.box('blade%d' % i, (0.62, 0.06, 2.0), (1.25 * math.sin(a), 0, 1.25 * math.cos(a)), bm_, coll, bevel=0.03)
        b.rotation_euler = (0, a, 0)
        tw = b.modifiers.new('tw', 'SIMPLE_DEFORM'); tw.deform_method = 'TWIST'; tw.angle = math.radians(25); tw.deform_axis = 'Z'
        bl.append(b)
    parent(bl, br)
    br.parent = None
    # grille
    gm = C.mat('grille', (0.12, 0.12, 0.12), rough=0.5, metal=0.8)
    for k in range(-6, 7):
        bar('gv%d' % k, (k * 0.4, -0.75, 3.6 - math.sqrt(max(0, 2.6 ** 2 - (k * 0.4) ** 2))),
            (k * 0.4, -0.75, 3.6 + math.sqrt(max(0, 2.6 ** 2 - (k * 0.4) ** 2))), 0.03, gm, coll)
    # motor box + warning sign
    motor = C.box('fh_motor', (1.2, 0.8, 1.0), (3.6, -1.1, 0.8), C.mat('motor', (0.15, 0.3, 0.45), rough=0.4, metal=0.5), coll, bevel=0.05)
    C.text3d('fh_sign', 'MAIN FAN', (-3.3, -0.62, 6.3), size=0.45, m=C.mat('sign_w', (0.9, 0.9, 0.85), rough=0.5), coll=coll,
             rot=(math.pi / 2, 0, 0))
    # hazard stripes on wall base
    for k in range(8):
        C.box('hz%d' % k, (0.5, 0.05, 1.2), (-4.2 + k * 1.2, -0.62, 0.6), C.mat('hz_y' if k % 2 == 0 else 'hz_k',
                                                                                  (0.9, 0.7, 0.05) if k % 2 == 0 else (0.03, 0.03, 0.03), rough=0.5), coll,
              rot=(0, math.radians(30), 0))
    allk = [o for o in coll.objects if o.name.startswith(('fh_', 'gv', 'hz')) and o.parent is None]
    parent(allk + [br], root)
    root.rotation_euler = (0, 0, face_rot)
    return br, motor


def spin(obj, f0, f1, rps0, rps1, axis=1, fps=30):
    """Key rotation about local axis with angular speed ramping rps0 -> rps1 (revolutions/s)."""
    ang = 0.0
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        w = rps0 + (rps1 - rps0) * (1 - (1 - u) ** 2)
        ang += 2 * math.pi * w / fps
        r = list(obj.rotation_euler); r[axis] = ang; obj.rotation_euler = r
        obj.keyframe_insert('rotation_euler', frame=f)
    set_interp(obj, 'LINEAR')


def gate(coll, loc=(0.0, -22.0), text='CHINAKURI NO. 3'):
    """Mine gate: two brick pillars, arch sign board with the colliery name, safety board."""
    x, y = loc
    bm_ = pbr('gate_brick', 'brick_wall_001', scale=0.8, tint=(0.75, 0.6, 0.55))
    for sx in (-4.2, 4.2):
        C.box('gp_%s' % sx, (0.9, 0.9, 4.2), (x + sx, y, 2.1), bm_, coll)
    st = rust_mat('gate_steel', (0.3, 0.3, 0.3))
    board = C.box('gate_board', (8.0, 0.12, 1.3), (x, y, 4.9), C.mat('gate_board_m', (0.05, 0.2, 0.45), rough=0.5), coll)
    C.text3d('gate_txt', text, (x, y - 0.08, 4.95), size=0.62, m=C.mat('gate_txt_m', (0.95, 0.95, 0.9), rough=0.4), coll=coll,
             rot=(math.pi / 2, 0, 0))
    C.text3d('gate_sub', 'COLLIERY', (x, y - 0.08, 4.45), size=0.3, m=C.mat('gate_sub_m', (0.95, 0.8, 0.2), rough=0.4), coll=coll,
             rot=(math.pi / 2, 0, 0))
    for sx in (-4.2, 4.2):
        bar('gb_%s' % sx, (x + sx, y, 4.2), (x + sx, y, 5.6), 0.12, st, coll)
    # sliding gate leaves (open)
    for k in range(10):
        bar('gl%d' % k, (x - 3.7 + k * 0.3, y + 0.2, 0.1), (x - 3.7 + k * 0.3, y + 0.2, 2.2), 0.04, st, coll)
    sb = C.box('safety_board', (1.6, 0.06, 1.0), (x + 6.0, y, 1.8), C.mat('sb_m', (0.9, 0.85, 0.2), rough=0.5), coll)
    C.text3d('sb_t', 'SAFETY FIRST', (x + 6.0, y - 0.05, 1.85), size=0.2, m=C.mat('sb_t', (0.05, 0.05, 0.05), rough=0.5), coll=coll,
             rot=(math.pi / 2, 0, 0))
    bar('sb_leg', (x + 6.0, y + 0.05, 0), (x + 6.0, y + 0.05, 1.3), 0.08, st, coll)
    lm = emit_mat('gate_lamp', (1.0, 0.75, 0.4), 25.0)
    for sx in (-4.2, 4.2):
        C.sphere('glamp_%s' % sx, 0.22, (x + sx, y, 4.45), lm, coll)
        C.point('glp_%s' % sx, (x + sx, y - 0.6, 4.2), 180, color=(1.0, 0.72, 0.4), radius=0.2)


def yard(coll, size=120.0):
    """Ground, coal heaps, sheds, sodium floodlights (night)."""
    g = C.box('yard', (size, size, 0.2), (0, 0, -0.1), pbr('yard_m', 'gravel_floor', scale=0.15, tint=(0.25, 0.23, 0.21)), coll)
    cm = coal_mat()
    rnd = random.Random(7)
    for k, (x, y, r) in enumerate(((-16, 14, 6), (-24, 4, 5), (20, 18, 7))):
        C.sphere('heap%d' % k, r, (x, y, -r * 0.55), cm, coll, scale=(1.4, 1.0, 1.0))
    shed('shed1', coll, (-13, -4), (8, 6, 4.5))
    shed('shed2', coll, (0, 34), (16, 10, 8), col=(0.4, 0.38, 0.36))     # winding house
    shed('shed3', coll, (24, 2), (6, 10, 4), col=(0.5, 0.45, 0.4))
    for k, (x, y) in enumerate(((-13, -7), (13, -9), (-20, 20), (18, 26))):
        bar('flp%d' % k, (x, y, 0), (x, y, 10), 0.15, rust_mat('pole', (0.3, 0.3, 0.3)), coll)
        C.box('fll%d' % k, (0.6, 0.3, 0.4), (x, y, 10.1), emit_mat('sodium', (1.0, 0.6, 0.22), 18.0), coll)
        C.spot('fls%d' % k, (x, y, 10.0), (x * 0.3, y * 0.3, 0), 9000, size_deg=75, blend=0.6, color=(1.0, 0.62, 0.3))


# ------------------------------------------------------------------ explainer props
def methane(name, coll, loc, scale=1.0, glow=0.0, col=(0.25, 0.6, 1.0)):
    """CH4: carbon (dark) + 4 hydrogens (white) at tetrahedral positions + bonds."""
    root = empty(name, loc, coll)
    cm = C.mat('c_atom', (0.08, 0.08, 0.09), rough=0.3) if glow == 0 else emit_mat('c_atom_g', col, glow * 0.4)
    hm = C.mat('h_atom', (0.9, 0.92, 0.95), rough=0.25) if glow == 0 else emit_mat('h_atom_g', (0.8, 0.92, 1.0), glow)
    bm_ = C.mat('bond', (0.6, 0.6, 0.62), rough=0.4)
    kids = [C.sphere(name + '_c', 0.11 * scale, (0, 0, 0), cm, coll)]
    for i, d in enumerate(((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))):
        v = Vector(d).normalized() * 0.2 * scale
        kids.append(C.sphere(name + '_h%d' % i, 0.07 * scale, v, hm, coll))
        kids.append(bar(name + '_b%d' % i, Vector((0, 0, 0)), v * 0.75, 0.025 * scale, bm_, coll))
    parent(kids, root)
    return root


def seam_block(coll, loc=(0, 0, 0), size=(3.0, 2.0, 2.4)):
    """Cutaway block: sandstone above/below, black coal seam in the middle with tiny gas pockets."""
    x, y, z = loc
    w, d, h = size
    sm = pbr('sandstone', 'dark_rock', scale=0.6, tint=(1.6, 1.25, 0.9), box=True)
    C.box('blk_top', (w, d, h * 0.3), (x, y, z + h * 0.85), sm, coll)
    C.box('blk_bot', (w, d, h * 0.3), (x, y, z + h * 0.15), sm, coll)
    seam = C.box('blk_seam', (w, d, h * 0.4), (x, y, z + h * 0.5), coal_mat(), coll)
    return seam


def detector(name, coll, loc, rot=(0, 0, 0)):
    """Handheld methane detector body; screen is a separate plane named name+'_scr' (2D digits overlaid in compose)."""
    root = empty(name, loc, coll)
    b = C.box(name + '_b', (0.09, 0.03, 0.16), (0, 0, 0), C.mat('det_body', (0.95, 0.65, 0.05), rough=0.4), coll, bevel=0.01)
    scr = C.box(name + '_scr', (0.065, 0.004, 0.05), (0, -0.016, 0.035), emit_mat('det_scr', (0.2, 1.0, 0.4), 1.0), coll)
    led = C.sphere(name + '_led', 0.008, (0.03, -0.016, 0.07), emit_mat('det_led', (1.0, 0.1, 0.05), 0.0), coll)
    parent([b, scr, led], root)
    root.rotation_euler = rot
    return root


def gltf(slug, coll, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Import a Poly Haven glTF; returns a root empty parenting the imported top-level objects."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=PH + 'models/%s/%s.gltf' % (slug, slug))
    new = [o for o in bpy.data.objects if o not in before]
    root = empty(slug + '_root', (0, 0, 0), coll)
    for o in new:
        for c_ in list(o.users_collection):
            c_.objects.unlink(o)
        coll.objects.link(o)
        if o.parent is None:
            o.parent = root
    root.location = loc; root.rotation_euler = [math.radians(a) for a in rot]; root.scale = (scale,) * 3
    return root


def helicopter(name, coll, loc, yaw=0.0):
    root = empty(name, loc, coll)
    bm_ = C.mat('heli_body', (0.12, 0.14, 0.12), rough=0.4, metal=0.3)
    kids = [C.sphere(name + '_f', 1.3, (0, 0, 0), bm_, coll, scale=(1.0, 2.2, 1.0)),
            bar(name + '_tail', (0, 2.0, 0.3), (0, 8.5, 0.9), 0.35, bm_, coll),
            C.box(name + '_fin', (0.1, 1.0, 1.4), (0, 8.4, 1.4), bm_, coll),
            C.box(name + '_sk1', (0.08, 3.2, 0.08), (-1.0, 0, -1.6), bm_, coll), C.box(name + '_sk2', (0.08, 3.2, 0.08), (1.0, 0, -1.6), bm_, coll),
            C.sphere(name + '_nav_r', 0.1, (-1.25, -0.5, 0.1), emit_mat('nav_r', (1, 0.05, 0.05), 40), coll),
            C.sphere(name + '_nav_g', 0.1, (1.25, -0.5, 0.1), emit_mat('nav_g', (0.05, 1, 0.2), 40), coll),
            C.sphere(name + '_strobe', 0.12, (0, 1.0, 1.4), emit_mat('strobe', (1, 1, 1), 80), coll)]
    rotor = empty(name + '_rotor', (0, 0, 1.55), coll)
    rm = C.mat('rotor', (0.05, 0.05, 0.05), rough=0.5)
    rk = [C.box(name + '_bl%d' % i, (0.3, 6.5, 0.04), (0, 0, 1.55), rm, coll, rot=(0, 0, i * math.pi / 2)) for i in range(2)]
    parent(rk, rotor)
    kids.append(rotor)
    sl = C.spot(name + '_search', (0, -2.0, -1.2), (0, -2.0, -40), 40000, size_deg=14, blend=0.3, color=(1.0, 0.97, 0.9))
    kids.append(sl)
    parent(kids, root)
    root.rotation_euler = (0, 0, math.radians(yaw))
    return root, rotor


def tunnel_volume(name, coll, y0, y1, f0, f1, w=4.6, h=3.4, kind='fire', y_start=None, seed=0, density=1.0, front_soft=2.5):
    """Volume filling the roadway between y0 (camera end) and y1 (far end). A front travels from y_start (default y1)
    toward y0 between f0 and f1; behind it the volume is 'on'.
    kind: fire (turbulent emissive flame, hottest at the front), gas (green-grey CO, faint x-ray glow), dust (brown)."""
    L = y1 - y0
    o = C.box(name, (w, L, h), (0, (y0 + y1) / 2, h / 2), None, coll)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    nd.remove(nd['Principled BSDF'])
    out = nd['Material Output']
    vol = nd.new('ShaderNodeVolumePrincipled')
    geo = nd.new('ShaderNodeNewGeometry'); tc = nd.new('ShaderNodeTexCoord')
    sep = nd.new('ShaderNodeSeparateXYZ'); ln.new(geo.outputs['Position'], sep.inputs['Vector'])
    gsep = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], gsep.inputs['Vector'])
    nz = nd.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 0.9 if kind == 'fire' else 0.45
    nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.62
    mp = nd.new('ShaderNodeMapping'); ln.new(geo.outputs['Position'], mp.inputs['Vector']); ln.new(mp.outputs['Vector'], nz.inputs['Vector'])
    flow = (0, -25.0, 4.0) if kind == 'fire' else (0, -6.0, 1.0)
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=1)
    mp.inputs['Location'].default_value = flow; mp.inputs['Location'].keyframe_insert('default_value', frame=241)
    nz.inputs['W'].default_value = seed; nz.inputs['W'].keyframe_insert('default_value', frame=1)
    nz.inputs['W'].default_value = seed + (10.0 if kind == 'fire' else 3.0); nz.inputs['W'].keyframe_insert('default_value', frame=241)
    M = lambda op, a, b=None: _nm(nd, ln, op, a, b).outputs[0]
    fr = _nm(nd, ln, 'SUBTRACT', sep.outputs['Y'], 0.0)            # input1 = front y (keyed): >0 behind the front
    behind = M('MINIMUM', M('MAXIMUM', M('DIVIDE', fr.outputs[0], front_soft), 0.0), 1.0)
    near_front = M('MAXIMUM', M('SUBTRACT', 1.0, M('DIVIDE', fr.outputs[0], 5.0)), 0.0)
    gx = M('SUBTRACT', gsep.outputs['X'], 0.5); gz = gsep.outputs['Z']
    side = M('MAXIMUM', M('SUBTRACT', 1.0, M('MULTIPLY', M('MULTIPLY', gx, gx), 3.2)), 0.0)
    if kind == 'gas':
        vert = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, M('MULTIPLY', gz, 0.6)), 0.0), 1.2)
        thr = 0.38
    elif kind == 'dust':
        vert = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, gz), 0.0), 0.8)
        thr = 0.42
    else:
        vert = M('POWER', M('MAXIMUM', M('SUBTRACT', 1.0, M('MULTIPLY', gz, 0.85)), 0.0), 0.7)
        thr = 0.46
    nzc = M('MAXIMUM', M('SUBTRACT', nz.outputs['Fac'], thr), 0.0)
    k = dict(fire=16.0, gas=3.2, dust=6.0)[kind] * density
    dens = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', behind, side), M('MULTIPLY', vert, nzc)), k)
    ln.new(dens, vol.inputs['Density'])
    if kind == 'fire':
        vol.inputs['Color'].default_value = (0.04, 0.03, 0.025, 1)
        ramp = nd.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
        cr.elements[0].position = 0.0; cr.elements[0].color = (0.55, 0.05, 0.0, 1)
        cr.elements[1].position = 1.0; cr.elements[1].color = (1.0, 0.85, 0.5, 1)
        cr.elements.new(0.45).color = (1.0, 0.38, 0.03, 1)
        heat = M('MINIMUM', M('ADD', M('MULTIPLY', near_front, 0.85), M('MULTIPLY', nz.outputs['Fac'], 0.4)), 1.0)
        ln.new(heat, ramp.inputs['Fac'])
        ln.new(ramp.outputs['Color'], vol.inputs['Emission Color'])
        ln.new(M('MULTIPLY', dens, M('ADD', 2.0, M('MULTIPLY', near_front, 10.0))), vol.inputs['Emission Strength'])
    elif kind == 'gas':
        vol.inputs['Color'].default_value = (0.55, 0.65, 0.5, 1)
        vol.inputs['Emission Color'].default_value = (0.45, 0.75, 0.35, 1)
        ln.new(M('MULTIPLY', dens, 0.18), vol.inputs['Emission Strength'])
    else:
        vol.inputs['Color'].default_value = (0.55, 0.45, 0.35, 1)
    ln.new(vol.outputs['Volume'], out.inputs['Volume'])
    o.data.materials.append(m)
    ys = y1 + 1.0 if y_start is None else y_start
    inp = fr.inputs[1]
    for f in range(1, max(f1 + 40, 241)):
        u = 0.0 if f < f0 else min(1.0, (f - f0) / max(1, f1 - f0))
        yv = ys + 50.0 if f < f0 else ys - (ys - (y0 - 4.0)) * (u ** (1.6 if kind == 'fire' else 0.8))
        inp.default_value = yv; inp.keyframe_insert('default_value', frame=f)
    for fc in C.fcurves(m.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return o, m


def gas_shimmer(name, coll, center, size, f0, f1, col=(0.3, 0.65, 1.0), emit=0.9, density=0.5):
    """Explainer 'x-ray' methane: faint blue glowing wisps that grow out from the coal face (reuses tanker vapour)."""
    o, m = vapour(name, coll, center=center, size=size, xray=True, density=density, grow=(f0, f1, 0.08), emit=emit, col=col)
    o.rotation_euler.x = math.pi          # methane is lighter than air: density profile flipped to hug the roof
    o.location.z = center[2]
    return o, m
