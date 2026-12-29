"""time one frame of a shot with different settings.  prof.py -- shot=E4 pfr=15"""
import sys,time; sys.path.insert(0,'/home/user/projectfail/scripts')
import fail_base as B, bpy
def rs(s,cam,name,n,args,**k):
    s.camera=cam; cy=s.cycles; f=int(args.get('pfr',15)); O='/home/user/projectfail/renders/prof/'; s.render.image_settings.file_format='JPEG'
    print('SET',{a:getattr(cy,a) for a in ('samples','use_adaptive_sampling','adaptive_threshold','max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces','transparent_max_bounces','use_light_tree','caustics_reflective','use_fast_gi','device')},s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.use_motion_blur)
    print('LIGHTS',len([o for o in bpy.data.objects if o.type=='LIGHT']),'OBJ',len(bpy.data.objects))
    def go(tag,fr):
        s.frame_set(fr); s.render.filepath=O+'%s_%s'%(name,tag); t=time.time(); bpy.ops.render.render(write_still=True); print('PROF',tag,fr,round(time.time()-t,1),flush=True)
    go('base0',f); go('base',f+1); cy.use_light_tree=False; go('notree',f+1); go('notree2',f+2)
    b=s.render.use_motion_blur; s.render.use_motion_blur=False; go('noblur',f+2); s.render.use_motion_blur=b
    c=cy.samples; cy.samples=1; go('spp1',f+3); cy.samples=c
B.render_shot=rs
src=open('/home/user/projectfail/scripts/fail_shots.py').read(); exec(compile(src,'fail_shots.py','exec'),{'__name__':'__main__'})
