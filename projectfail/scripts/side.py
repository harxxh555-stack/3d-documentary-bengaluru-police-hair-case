"""side-view skin colour test: which lamp bleaches the face.  side.py -- shot=H3 pfr=24"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
import fail_base as B, bpy
def rs(s,cam,name,n,args,**k):
    s.camera=cam; f=int(args.get('pfr',15)); r=s.render; r.image_settings.file_format='JPEG'; r.resolution_percentage=50; s.frame_set(f)
    L={o.name.split('.')[0]:o for o in bpy.data.objects if o.type=='LIGHT'}; E={k:o.data.energy for k,o in L.items()}; print('LAMPS',{k:(round(v,1),tuple(round(x,2) for x in L[k].location)) for k,v in E.items()})
    for tag,ch in (('a',{}),('nofr',{'fr':0}),('noff',{'ff':0}),('nohl',{'hl':0}),('nohr',{'hr':0}),('nofk',{'fk':0})):
        for k_,o in L.items(): o.data.energy=E[k_]*ch.get(k_,1)
        r.filepath='/home/user/projectfail/renders/prof/side_%s_%s'%(name,tag); bpy.ops.render.render(write_still=True); print('SIDE',tag,flush=True)
B.render_shot=rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fail_shots.py','exec'),{'__name__':'__main__'})
