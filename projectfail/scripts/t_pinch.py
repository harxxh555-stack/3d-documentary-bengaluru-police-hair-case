"""search the finger curls that give a real thumb / index pinch on the key"""
import sys
sys.argv=['x','--','shot=K1','nos']
import fail_base; from fail_base import *
ns={'__name__':'x'}
def rr(s_,cam,*a,**k):
    ch=[c for c in fail_base.chars if (c.name,'R') in RUN][0]; s_.frame_set(3); pb=ch.arm.pose.bones; side=Vector(ns['side'](3)).normalized(); n=Vector(ns['n']).normalized(); up=n.cross(side)
    N=lambda a,b: 'Bip01 R Finger%s%s'%(a,b); k0={'0':0.75,'1':0.62,'2':0.95,'3':0.95,'4':0.95}
    def g(a,b,k): return Euler([0,0,math.radians((25 if a=='0' else (62 if b=='' else 70 if b=='1' else 45))*k)]).to_quaternion()
    base={(a,b): pb[N(a,b)].rotation_quaternion.copy() @ g(a,b,k0[a]).inverted() for a in '01234' for b in ('','1','2')}
    def setk(K):
        for (a,b),q in base.items(): pb[N(a,b)].rotation_quaternion = q @ g(a,b,K[a])
        bpy.context.view_layer.update()
    tl={a: tip_local(ch,'R',a) for a in '01234'}; tip=lambda a: ch.arm.matrix_world @ (pb[N(a,'2')].matrix @ tl[a]); kn=lambda a: ch.arm.matrix_world @ pb[N(a,'1')].head
    print('PINCH side',[round(x,3) for x in side],'n',[round(x,3) for x in n]); res=[]
    for i in np.arange(0.05,1.0,.09):
        for th in np.arange(-0.6,2.61,.2):
            setk({'0':th,'1':i,'2':1.25,'3':1.3,'4':1.3}); a,b=tip('1'),tip('0'); d=b-a; lead=min((a-kn(q)).dot(-n) for q in '234'); lead2=min((a-tip(q)).dot(-n) for q in '234'); res.append((abs(d.length-.020)*1000+max(0,.012-min(lead,lead2))*400,round(i,2),round(th,2),round(d.length*1000,1),[round(d.dot(x)*1000,1) for x in (side,up,n)],round(lead*1000,1),round(lead2*1000,1)))
    for r in sorted(res)[:14]: print('PINCH',r)
fail_base.render_shot=rr
exec(compile(open('/home/user/projectfail/scripts/fail_shots.py').read(),'fs','exec'),ns)
