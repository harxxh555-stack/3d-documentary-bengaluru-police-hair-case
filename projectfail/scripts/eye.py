"""eye close-up of one frame with / without the lens-side fill light mirrored in the eyes"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
import fail_base as B, bpy
def rs(s,cam,name,n,args,**k):
    s.camera=cam; f=int(args.get('pfr',15)); s.render.image_settings.file_format='JPEG'; r=s.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.28,.76,.44,.76; r.resolution_percentage=100; s.frame_set(f)
    print('LAMPS',[o.name for o in bpy.data.objects if o.type=='LIGHT'])
    g=lambda n:[o for o in bpy.data.objects if o.type=='LIGHT' and o.name.startswith(n)]
    for tag,off in (('a',()),('b',('fm',)),('c',('fm','ff'))):
        for o in g('f'): o.visible_glossy = not any(o.name.startswith(x) for x in off)
        r.filepath='/home/user/projectfail/renders/prof/eye_%s_%s'%(name,tag); bpy.ops.render.render(write_still=True); print('EYE',tag,flush=True)
B.render_shot=rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fail_shots.py','exec'),{'__name__':'__main__'})
