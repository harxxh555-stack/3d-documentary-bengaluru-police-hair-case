import sys,time; sys.argv=['x','--','shot=P22']; sys.path.insert(0,'.')
src=open('pedal_shots.py').read().replace('render_shot(s, cam, SHOT, F, A)','globals().__setitem__("CAM",cam)'); exec(src)
s.camera=CAM; s.render.filepath='/tmp/claude-0/s/085283295325/scratchpad/cost.jpg'; s.render.image_settings.file_format='JPEG'; c=s.cycles
print('PP',c.samples,c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces,c.transparent_max_bounces,c.use_adaptive_sampling,c.adaptive_threshold,c.use_light_tree,s.render.use_persistent_data,c.debug_use_spatial_splits,s.render.use_motion_blur,s.render.threads_mode,s.render.threads)
def go_(n,f):
    s.frame_set(f); t=time.time(); bpy.ops.render.render(write_still=True); print('PP',n,round(time.time()-t,1),flush=True)
s.cycles.samples=1; go_('1spp first',10); go_('1spp',11); s.cycles.samples=12; go_('12spp',12); c.use_denoising=False; go_('12spp nodenoise',13); c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=2; go_('12spp 2 diffuse',14)
