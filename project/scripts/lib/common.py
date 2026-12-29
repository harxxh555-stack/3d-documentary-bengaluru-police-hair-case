"""3dhub shared Blender helpers: scene setup, materials, cameras, lights."""
import bpy, math, os, sys, random
from mathutils import Vector, Euler

PROJECT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FPS = 30


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render(res_scale=0.5, samples=24, frame_start=1, frame_end=30):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.03
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 3
    s.cycles.transmission_bounces = 4
    s.cycles.transparent_max_bounces = 8
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.cycles.blur_glossy = 1.0
    s.cycles.sample_clamp_indirect = 8
    s.render.use_persistent_data = True
    s.render.resolution_x = 1080
    s.render.resolution_y = 1920
    s.render.resolution_percentage = int(res_scale * 100)
    s.render.fps = FPS
    s.frame_start = frame_start
    s.frame_end = frame_end
    s.render.image_settings.file_format = 'JPEG'
    s.render.image_settings.quality = 93
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.film_transparent = False
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.4
    return s


def new_obj(name, data, coll=None):
    o = bpy.data.objects.new(name, data)
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in (parent or bpy.context.scene.collection).children:
        (parent or bpy.context.scene.collection).children.link(c)
    return c

# ------------------------------------------------------------------ materials

def srgb(c):
    """Colours in this project are authored in sRGB; convert to linear."""
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c[:3])


def _nodes(m):
    m.use_nodes = True
    return m.node_tree.nodes, m.node_tree.links


def mat(name, color, rough=0.5, metal=0.0, sss=0.0, spec=0.5, coat=0.0,
        sheen=0.0, bump=0.0, bump_scale=60.0, noise_var=0.0, emit=None,
        emit_strength=0.0, alpha=1.0, transmission=0.0, kind='noise'):
    """Principled PBR material with optional procedural micro-detail.
    kind: noise | knit | weave | brushed  (drives bump pattern)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    nd, ln = _nodes(m)
    p = nd['Principled BSDF']
    color = srgb(color)
    col = tuple(color) + (1,) if len(color) == 3 else tuple(color)
    p.inputs['Base Color'].default_value = col
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    if sss:
        p.inputs['Subsurface Weight'].default_value = sss
        p.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        p.inputs['Subsurface Scale'].default_value = 0.012
    if coat:
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = 0.08
    if sheen:
        p.inputs['Sheen Weight'].default_value = sheen * 0.5
        p.inputs['Sheen Tint'].default_value = tuple(min(1, c * 1.6) for c in col[:3]) + (1,)
    if transmission:
        p.inputs['Transmission Weight'].default_value = transmission
    if emit is not None:
        p.inputs['Emission Color'].default_value = tuple(srgb(emit)) + (1,)
        p.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
    tc = nd.new('ShaderNodeTexCoord')
    if noise_var > 0:
        nz = nd.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 3.0
        nz.inputs['Detail'].default_value = 6
        ln.new(tc.outputs['Object'], nz.inputs['Vector'])
        mix = nd.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = noise_var
        mix.inputs[6].default_value = col
        ramp = nd.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (0.75, 0.75, 0.75, 1)
        ramp.color_ramp.elements[1].color = (1.15, 1.15, 1.15, 1)
        ln.new(nz.outputs['Fac'], ramp.inputs['Fac'])
        ln.new(ramp.outputs['Color'], mix.inputs[7])
        ln.new(mix.outputs[2], p.inputs['Base Color'])
    if bump > 0:
        if kind == 'knit':
            t = nd.new('ShaderNodeTexWave'); t.wave_type = 'BANDS'; t.bands_direction = 'Z'
            t.inputs['Scale'].default_value = bump_scale
            t.inputs['Distortion'].default_value = 2.0
            out = t.outputs['Fac']
        elif kind == 'weave':
            t = nd.new('ShaderNodeTexBrick')
            t.inputs['Scale'].default_value = bump_scale
            t.inputs['Mortar Size'].default_value = 0.002
            out = t.outputs['Fac']
        elif kind == 'brushed':
            t = nd.new('ShaderNodeTexNoise')
            t.inputs['Scale'].default_value = bump_scale
            mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 60)
            ln.new(tc.outputs['Object'], mp.inputs['Vector'])
            ln.new(mp.outputs['Vector'], t.inputs['Vector'])
            out = t.outputs['Fac']
        else:
            t = nd.new('ShaderNodeTexNoise')
            t.inputs['Scale'].default_value = bump_scale
            t.inputs['Detail'].default_value = 8
            out = t.outputs['Fac']
        if kind != 'brushed':
            ln.new(tc.outputs['Object'], t.inputs['Vector'])
        b = nd.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = 0.02
        ln.new(out, b.inputs['Height'])
        ln.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def image_mat(name, path, rough=0.4, emit=0.0, extend='CLIP'):
    """Material from an image file (posters, screens, signs)."""
    m = bpy.data.materials.new(name)
    nd, ln = _nodes(m)
    p = nd['Principled BSDF']
    t = nd.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path)
    t.extension = extend
    ln.new(t.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    if emit:
        ln.new(t.outputs['Color'], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = emit
    return m


def assign(obj, m):
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return obj

# ------------------------------------------------------------------ primitives

def box(name, size, loc, m=None, coll=None, bevel=0.0, rot=(0, 0, 0)):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    o = new_obj(name, me, coll)
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 2
        md.limit_method = 'ANGLE'
    if m:
        assign(o, m)
    for p in me.polygons:
        p.use_smooth = bool(bevel)
    return o


def cyl(name, r, h, loc, m=None, coll=None, verts=24, rot=(0, 0, 0), r2=None):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r,
                          radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free()
    o = new_obj(name, me, coll)
    o.location = loc; o.rotation_euler = rot
    for p in me.polygons:
        p.use_smooth = True
    # flat caps
    for p in me.polygons:
        if len(p.vertices) > 4:
            p.use_smooth = False
    if m:
        assign(o, m)
    return o


def sphere(name, r, loc, m=None, coll=None, scale=(1, 1, 1), seg=24, rings=16):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = new_obj(name, me, coll)
    o.location = loc; o.scale = scale
    if m:
        assign(o, m)
    return o


def plane(name, w, h, loc, m=None, coll=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new()
    uv = me.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv[i].uv = c
    o = new_obj(name, me, coll)
    o.location = loc; o.rotation_euler = rot
    if m:
        assign(o, m)
    return o


def text3d(name, body, loc, size=0.3, m=None, coll=None, rot=(math.pi/2, 0, 0), extrude=0.01,
           font='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = 'CENTER'
    try:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception:
        pass
    o = new_obj(name, cu, coll)
    o.location = loc; o.rotation_euler = rot
    if m:
        o.data.materials.append(m)
    return o

# ------------------------------------------------------------------ camera

def ease(t, kind='inout'):
    t = max(0.0, min(1.0, t))
    if kind == 'linear':
        return t
    if kind == 'in':
        return t * t * t
    if kind == 'out':
        return 1 - (1 - t) ** 3
    return t * t * (3 - 2 * t) if kind == 'smooth' else (4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2)


def camera(name='Cam', lens=35, sensor=36, dof_obj=None, fstop=2.8):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.sensor_fit = 'HORIZONTAL'
    if dof_obj is not None:
        cd.dof.use_dof = True
        cd.dof.focus_object = dof_obj
        cd.dof.aperture_fstop = fstop
    c = new_obj(name, cd)
    bpy.context.scene.camera = c
    return c


def look_rot(cam_loc, target):
    d = Vector(target) - Vector(cam_loc)
    return d.to_track_quat('-Z', 'Y').to_euler()


def cam_path(cam, keys, kind='inout', f0=None, f1=None, handheld=0.0, seed=1):
    """keys: list of (frame, loc, target[, lens]). Bakes every frame with easing
    between consecutive keys (piecewise) so moves stay smooth and controlled."""
    rnd = random.Random(seed)
    ph = [rnd.random() * 10 for _ in range(6)]
    first, last = keys[0][0], keys[-1][0]
    f0 = first if f0 is None else f0
    f1 = last if f1 is None else f1
    for f in range(f0, f1 + 1):
        # find segment
        k0, k1 = keys[0], keys[-1]
        for i in range(len(keys) - 1):
            if keys[i][0] <= f <= keys[i + 1][0]:
                k0, k1 = keys[i], keys[i + 1]
                break
        if f <= keys[0][0]:
            k0 = k1 = keys[0]
        if f >= keys[-1][0]:
            k0 = k1 = keys[-1]
        span = max(1, k1[0] - k0[0])
        t = ease((f - k0[0]) / span, kind) if k0 is not k1 else 0
        loc = Vector(k0[1]).lerp(Vector(k1[1]), t)
        tgt = Vector(k0[2]).lerp(Vector(k1[2]), t)
        if handheld:
            tt = f / FPS
            loc += Vector((math.sin(tt * 1.3 + ph[0]) + .5 * math.sin(tt * 2.9 + ph[1]),
                           math.sin(tt * 1.1 + ph[2]) * .5,
                           math.sin(tt * 1.7 + ph[3]) + .4 * math.sin(tt * 3.3 + ph[4]))) * handheld
        cam.location = loc
        cam.rotation_euler = look_rot(loc, tgt)
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        if len(k0) > 3:
            l1 = k1[3] if len(k1) > 3 else k0[3]
            cam.data.lens = k0[3] + (l1 - k0[3]) * t
            cam.data.keyframe_insert('lens', frame=f)


def focus_empty(name, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    return e

# ------------------------------------------------------------------ world/lights

def sky_world(sun_elev=35, sun_rot=140, strength=0.5, tint=None):
    w = bpy.data.worlds.new('World')
    bpy.context.scene.world = w
    w.use_nodes = True
    nd, ln = w.node_tree.nodes, w.node_tree.links
    bg = nd['Background']
    sky = nd.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'NISHITA'
    except Exception:
        pass
    try:
        sky.sun_elevation = math.radians(sun_elev)
        sky.sun_rotation = math.radians(sun_rot)
        sky.air_density = 1.4
        sky.aerosol_density = 2.5
        sky.sun_disc = False
    except Exception:
        pass
    ln.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w


def color_world(color=(0.05, 0.05, 0.06), strength=1.0):
    w = bpy.data.worlds.new('World')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = tuple(srgb(color)) + (1,)
    bg.inputs['Strength'].default_value = strength
    return w


def sun(energy=3.5, rot=(50, 0, 140), color=(1.0, 0.95, 0.88), angle=1.5):
    l = bpy.data.lights.new('Sun', 'SUN')
    l.energy = energy
    l.color = color
    l.angle = math.radians(angle)
    o = new_obj('Sun', l)
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def area(name, loc, size, energy, color=(1, 1, 1), target=None, shape='RECTANGLE', size_y=None, rot=None):
    l = bpy.data.lights.new(name, 'AREA')
    l.energy = energy
    l.color = color
    l.shape = shape
    l.size = size
    if size_y:
        l.size_y = size_y
    o = new_obj(name, l)
    o.location = loc
    if target is not None:
        o.rotation_euler = look_rot(loc, target)
    elif rot:
        o.rotation_euler = rot
    return o


def point(name, loc, energy, color=(1, 1, 1), radius=0.1):
    l = bpy.data.lights.new(name, 'POINT')
    l.energy = energy; l.color = color; l.shadow_soft_size = radius
    o = new_obj(name, l)
    o.location = loc
    return o


def spot(name, loc, target, energy, size_deg=40, blend=0.5, color=(1, 1, 1), radius=0.1):
    l = bpy.data.lights.new(name, 'SPOT')
    l.energy = energy; l.spot_size = math.radians(size_deg); l.spot_blend = blend
    l.color = color; l.shadow_soft_size = radius
    o = new_obj(name, l)
    o.location = loc
    o.rotation_euler = look_rot(loc, target)
    return o


def render_frames(outdir, f0=None, f1=None, step=1):
    s = bpy.context.scene
    os.makedirs(outdir, exist_ok=True)
    f0 = s.frame_start if f0 is None else f0
    f1 = s.frame_end if f1 is None else f1
    for f in range(f0, f1 + 1, step):
        p = os.path.join(outdir, f'{f:04d}.jpg')
        if os.path.exists(p):
            continue
        s.frame_set(f)
        s.render.filepath = p
        bpy.ops.render.render(write_still=True)


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = {}
    for x in a:
        if '=' in x:
            k, v = x.split('=', 1); out[k] = v
        else:
            out[x] = True
    return out


# ------------------------------------------------------------------ shot runner
def cut(cam, frame):
    """Bind a camera to a timeline marker (camera switch at frame)."""
    m = bpy.context.scene.timeline_markers.new(cam.name + '_%d' % frame, frame=frame)
    m.camera = cam


def vis(obj, frames_on):
    """frames_on: list of (f0,f1) when visible; keyframes hide_render elsewhere."""
    objs = [obj] + list(obj.children_recursive)
    for o in objs:
        o.hide_render = True
        o.keyframe_insert('hide_render', frame=0)
        for f0, f1 in frames_on:
            o.hide_render = False; o.keyframe_insert('hide_render', frame=f0)
            o.hide_render = True; o.keyframe_insert('hide_render', frame=f1 + 1)
        for fc in fcurves(o):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'


def run_segments(segments, outroot):
    """segments: list of (name, f0, f1). Renders each to outroot/name/NNNN.jpg (local numbering).
    CLI: -- preview (quarter res, every 3rd frame) | only=name1,name2 | step=N"""
    a = args()
    s = bpy.context.scene
    only = a.get('only')
    step = int(a.get('step', 3 if 'preview' in a else 1))
    if 'probe' in a:
        s.render.resolution_percentage = 30
        s.cycles.samples = 8
    elif 'preview' in a:
        s.render.resolution_percentage = 25
        s.cycles.samples = 6
    else:
        s.render.resolution_percentage = int(float(a.get('res', 0.5)) * 100)
        s.cycles.samples = int(a.get('spp', 14))
    for seg in segments:
        name, f0, f1 = seg[:3]
        if only and name not in only.split(','):
            continue
        if len(seg) > 3:
            for m in list(s.timeline_markers):
                s.timeline_markers.remove(m)
            s.camera = seg[3]
        d = os.path.join(outroot, ('preview_' if 'preview' in a else 'probe_' if 'probe' in a else '') + name)
        os.makedirs(d, exist_ok=True)
        fr_list = range(f0, f1 + 1, step)
        if 'probe' in a:
            fr_list = [f0 + int((f1 - f0) * q) for q in (0.3, 0.75)]
        for f in fr_list:
            p = os.path.join(d, f'{f - f0 + 1:04d}.jpg')
            if os.path.exists(p):
                continue
            s.frame_set(f)
            s.render.filepath = p
            bpy.ops.render.render(write_still=True)


def fcurves(idblock):
    ad = getattr(idblock, 'animation_data', None)
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, 'fcurves') and len(getattr(act, 'fcurves', [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out
