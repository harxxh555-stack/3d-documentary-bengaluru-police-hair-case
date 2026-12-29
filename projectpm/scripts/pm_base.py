"""shared scene base: night boulevard (generic), haze, armoured sedan at origin."""
import sys, math, random, os
sys.path.insert(0, '/home/user/projectpm/scripts')
from pmlib import *

FPS = 30


def base(res=0.6, spp=10, fog=0.0015, env=True, exp=-0.5, rig=False, day=True, real=True):
    C.reset()
    s = C.setup_render(res_scale=res, samples=spp, frame_start=1, frame_end=300)
    s.render.fps = FPS
    s.view_settings.exposure = exp
    if env:
        if day:
            C.sky_world(sun_elev=38, sun_rot=215, strength=0.3)
            C.sun(energy=4.2, rot=(52, 0, 215 - 90), color=(1.0, 0.96, 0.9), angle=1.2)
            fogv = None   # world volume would block the sun
        else:
            hdri_world('rogland_clear_night', 0.05, rot=120)
            fogv = fog_world(s.world, density=fog, color=(0.6, 0.62, 0.66), anis=0.4) if fog > 0 else None
        coll = C.collection('SET')
        highway(coll, length=400, x0=-200, lamps=(-195, 195, 32), trees=True)
        # wet sheen strip on our lane (luxury-ad reflections)
        if day:
            rnd = random.Random(11)
            bm_c = [C.mat('bld%d' % i, c, rough=0.8) for i, c in enumerate(((0.78, 0.74, 0.66), (0.70, 0.70, 0.72), (0.82, 0.78, 0.70), (0.62, 0.58, 0.52)))]
            win = C.mat('bld_win', (0.10, 0.13, 0.16), rough=0.1, spec=0.8)
            for side in (1, -1):
                x = -190
                while x < 190:
                    w_ = rnd.uniform(14, 30); h_ = rnd.uniform(10, 34); d_ = rnd.uniform(12, 20)
                    y_ = side * rnd.uniform(34, 60)
                    C.box('bld%d_%d' % (x, side), (w_, d_, h_), (x + w_ / 2, y_, h_ / 2), rnd.choice(bm_c), coll)
                    for fl in range(int(h_ / 3.4) - 1):
                        C.box('bw%d_%d_%d' % (x, side, fl), (w_ * 0.86, d_ + 0.1, 1.3), (x + w_ / 2, y_, 2.4 + fl * 3.4), win, coll)
                    x += w_ + rnd.uniform(3, 10)
            for o in bpy.data.objects:
                if o.type == 'LIGHT' and o.name.startswith('lamp'):
                    o.data.energy = 0
            bpy.data.materials['sodium'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.0
        else:
            wet = C.mat('wet', (0.035, 0.035, 0.038), rough=0.22, coat=0.0, spec=0.7)
            C.plane('wet', 400, 6.8, (0, 0.2, 0.003), wet, coll)
            for x in (-60, -10, 40):
                side_lamp(coll, x, y=7.6, energy=1800)
    else:
        C.color_world((0, 0, 0), 0.0); fogv = None
    car = maybach('pm', C.collection('CAR')) if real else sedan('pm', C.collection('CAR'))
    if day:
        for bm_ in car['beams']:
            bm_.data.energy = 0
    if rig:
        L = C.collection('RIG')
        top = C.area('key_top', (0, 0, 4.2), 5.5, 900, color=(0.9, 0.95, 1.0), size_y=1.6)
        top.visible_camera = False
        for sx, sy, e in ((4.5, 4.0, 500), (-4.5, 4.0, 400), (4.5, -4.0, 300), (-4.5, -4.0, 300)):
            a = C.area('rim%.0f%.0f' % (sx, sy), (sx, sy, 2.2), 2.5, e, color=(0.85, 0.9, 1.0), target=(0, 0, 0.7))
            a.visible_camera = False; a.visible_glossy = True
        for o in (top,):
            o.parent = car['root']
    return s, car, fogv


def render_shot(s, cam, name, n, args, step=1, f0=1):
    s.camera = cam
    s.cycles.volume_step_rate = 4.0; s.cycles.volume_max_steps = 96; s.cycles.volume_bounces = 0
    s.cycles.samples = int(args.get('spp', s.cycles.samples))
    probe = 'probe' in args
    if probe:
        s.render.resolution_percentage = 30; s.cycles.samples = 8
    d = os.path.join(args.get('out', OUTPM), ('probe_' if probe else '') + name)
    os.makedirs(d, exist_ok=True)
    frames = list(range(f0, f0 + n, step))
    if probe:
        frames = [frames[int(len(frames) * float(q))] for q in args.get('pq', '0.1,0.5,0.9').split(',')]
    for i, f in enumerate(frames):
        pth = os.path.join(d, '%04d.jpg' % (frames.index(f) + 1 if probe else i + 1))
        if os.path.exists(pth):
            continue
        s.frame_set(f); s.render.filepath = pth
        bpy.ops.render.render(write_still=True)
    print('DONE', name)


def path_cam(cam, f0, f1, pos_fn, tgt_fn, step=1, shake=0.0, seed=1, lens_fn=None):
    rnd = random.Random(seed)
    for f in range(f0, f1 + 1, step):
        u = (f - f0) / max(1, f1 - f0)
        p = Vector(pos_fn(u))
        if shake:
            p += Vector((rnd.gauss(0, shake), rnd.gauss(0, shake), rnd.gauss(0, shake)))
        cam.location = p
        cam.rotation_euler = look_euler(p, Vector(tgt_fn(u)), cam.rotation_euler.copy())
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        if lens_fn:
            cam.data.lens = lens_fn(u); cam.data.keyframe_insert('lens', frame=f)
    set_interp(cam, 'BEZIER'); unwrap_rot(cam)


def smooth(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
