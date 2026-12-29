"""which light settings are faster without changing the picture?   python3 t_perf2.py SHOT FRAME RES  -> times + difference to a clean reference"""
import sys, time, numpy as np
SH, FR, RES = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ONLY = sys.argv[4].split(',') if len(sys.argv) > 4 else None; sys.argv = ['fail_shots.py', '--', 'shot=' + SH]
sys.path.insert(0, '/home/user/projectfail/scripts'); import fail_base, bpy
from PIL import Image
def rs(s, cam, name, n, args, **k):
    c = s.cycles; s.camera = cam; c.volume_bounces = 0; s.render.use_persistent_data = True; s.render.resolution_percentage = RES; s.render.image_settings.file_format = 'PNG'; s.frame_set(FR)
    base = dict(spp=12, max_bounces=c.max_bounces, diffuse_bounces=c.diffuse_bounces, glossy_bounces=c.glossy_bounces, transmission_bounces=c.transmission_bounces, transparent_max_bounces=c.transparent_max_bounces, use_adaptive_sampling=c.use_adaptive_sampling, adaptive_threshold=c.adaptive_threshold, adaptive_min_samples=c.adaptive_min_samples,
                caustics_reflective=c.caustics_reflective, caustics_refractive=c.caustics_refractive, use_light_tree=c.use_light_tree, use_fast_gi=c.use_fast_gi, ao_bounces_render=c.ao_bounces_render, light_sampling_threshold=c.light_sampling_threshold, sample_clamp_indirect=c.sample_clamp_indirect, blur_glossy=c.blur_glossy)
    print('NOW', base, 'denoiser', c.denoiser, c.denoising_input_passes, c.denoising_prefilter, 'world mis', s.world.cycles.sampling_method, s.world.cycles.sample_map_resolution, 'sampling', c.sampling_pattern, 'auto_tile', c.use_auto_tile, flush=True)
    V = [('warm', {}), ('base', {}), ('tb12', dict(transparent_max_bounces=12)), ('tb8', dict(transparent_max_bounces=8)), ('notree', dict(use_light_tree=False)), ('bnc3', dict(max_bounces=3, diffuse_bounces=2, glossy_bounces=3)), ('dif1', dict(diffuse_bounces=1)), ('gi1', dict(use_fast_gi=True, ao_bounces_render=1)), ('gi2', dict(use_fast_gi=True, ao_bounces_render=2)), ('nocau', dict(caustics_reflective=False, caustics_refractive=False)), ('adapt', dict(use_adaptive_sampling=True, adaptive_threshold=0.05, adaptive_min_samples=4))]
    ims = {}
    for nm, ch in V:
        if ONLY and nm not in ONLY + ['warm', 'base']: continue
        st = dict(base); st.update(ch); c.samples = st.pop('spp')
        for k_, v in st.items(): setattr(c, k_, v)
        p = '/home/user/projectfail/qc/p2_%s_%s.png' % (SH, nm); s.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t; im = np.asarray(Image.open(p).convert('RGB'), np.float32); ims[nm] = im
        d = im - ims['base'] if 'base' in ims else im * 0; print('%-8s %.1fs  mean %.2f  dmean %+.2f  rms %.2f' % (nm, dt, im.mean(), d.mean(), (d ** 2).mean() ** .5), flush=True)
fail_base.render_shot = rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(), 'fail_shots.py', 'exec'), {'__name__': '__main__'})
