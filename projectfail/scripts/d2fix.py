"""D2 frames 17-20 again without the roadside cliff piece that swept through the cabin.  d2fix.py -- shot=D2"""
import sys; sys.path.insert(0,'/home/user/projectfail/scripts')
import fail_base as B, bpy
def rs(s,cam,name,n,args,**k):
    s.camera=cam; r=s.render; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; print('RES',r.resolution_x,r.resolution_y,r.resolution_percentage,r.use_motion_blur)
    bpy.data.objects['i_namaqualand_cliff_02.002'].hide_render=True
    for f in (17,18,19,20):
        s.frame_set(f); r.filepath='/home/user/projectfail/renders/prof/d2/%04d'%f; bpy.ops.render.render(write_still=True); print('DONE',f,flush=True)
B.render_shot=rs
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fail_shots.py','exec'),{'__name__':'__main__'})
