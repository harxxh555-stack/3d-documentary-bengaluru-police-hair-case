import sys, time
sys.argv=['x','--']+sys.argv[1:]; t0=time.time()
import fail_base, bpy
def rr(s,cam,*a,**k):
    out=[]
    for f in (1,9,20,33,45):
        s.frame_set(f); bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type=='ARMATURE':
                for b in o.pose.bones:
                    if any(q in b.name for q in ('Hand','Finger1','Foot','Head','Forearm')): out.append((f,b.name,[round(x,6) for x in (o.matrix_world@b.matrix).translation]))
    import json; json.dump(out,open('/tmp/claude-0/s/085283295325/scratchpad/same_%s.json'%('slow' if 'slowsolve' in fail_base.A else 'fast'),'w')); print('SECS',round(time.time()-t0,1),len(out))
fail_base.render_shot=rr
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fs','exec'),{'__name__':'x'})
