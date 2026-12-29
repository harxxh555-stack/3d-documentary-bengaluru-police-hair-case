# render single full-size frames: one.py -- shot=K13 f=45
import sys,re,time
src=open('/home/user/projectcrow/scripts/crow_shots.py').read()
src=src.replace("render_shot(s, cam, SHOT, int(A.get('n', F)), A)","ONE(cam)")
def ONE(cam):
    s.camera=cam
    for f in A['f'].split(','):
        s.frame_set(int(f)); s.render.filepath='/home/user/projectcrow/qc/one_%s_%03d.jpg'%(SHOT,int(f)); t=time.time(); bpy.ops.render.render(write_still=True); print('ONE',SHOT,f,round(time.time()-t,1))
exec(compile(src,'crow_shots','exec'))
