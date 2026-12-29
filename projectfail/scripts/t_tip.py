"""where is the real finger tip compared with the bone tail?  t_tip.py SHOT FRAME SIDE"""
import sys
A_=sys.argv[1:]; sys.argv=['x','--','shot='+A_[0],'nos']
import fail_base; from fail_base import *
def rr(s_,cam,*a,**k):
    f=int(A_[1]); sd=A_[2]; s_.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for ch in [c for c in fail_base.chars if (c.name,sd) in RUN]:
        W=lambda v: ch.arm.matrix_world @ v; pb=ch.arm.pose.bones; r=lambda v: [round(x,4) for x in v]
        body=max(ch.meshes,key=lambda m: len(m.data.vertices)); ev=body.evaluated_get(dg); me=ev.to_mesh(); same=len(me.vertices)==len(body.data.vertices)
        for m in body.modifiers:
            if m.type in ('SUBSURF','PARTICLE_SYSTEM','MASK'): m.show_viewport=False
        dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); me=ev.to_mesh(); print('SAME',ch.name,same,len(me.vertices),len(body.data.vertices))
        for fg in '01':
            H=[W(pb['Bip01 %s Finger%s%s'%(sd,fg,k)].head) for k in ('','1','2')]; T_=[W(pb['Bip01 %s Finger%s%s'%(sd,fg,k)].tail) for k in ('','1','2')]
            gi={g.index for g in body.vertex_groups if g.name=='Bip01 %s Finger%s2'%(sd,fg)}; pts=[ev.matrix_world@me.vertices[v.index].co for v in body.data.vertices if any(g.group in gi and g.weight>.5 for g in v.groups)]
            d=(H[2]-H[1]).normalized(); far=max(pts,key=lambda p:(p-H[2]).dot(d)); n=[p for p in pts if (p-H[2]).dot(d)>(far-H[2]).dot(d)-.006]; c=sum(n,Vector())/len(n)
            print('TIPS',ch.name,sd,'finger',fg,'heads',[r(h) for h in H],'tails',[r(x) for x in T_],'mesh tip',r(c),'tail-mesh mm',round((T_[2]-c).length*1000,1),'local mesh tip',r(pb['Bip01 %s Finger%s2'%(sd,fg)].matrix.inverted()@(ch.arm.matrix_world.inverted()@c)),'bone len',round(pb['Bip01 %s Finger%s2'%(sd,fg)].length,4),'scale',r(ch.arm.matrix_world.to_scale()))
fail_base.render_shot=rr
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fs','exec'),{'__name__':'x'})
