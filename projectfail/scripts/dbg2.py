"""dbg2.py SHOT FRAME px py (fractions of the picture) : what is at that pixel"""
import sys
A_=sys.argv[1:]; sys.argv=['x','--','shot='+A_[0]]
src=open('/home/user/projectfail/scripts/fail_shots.py').read().replace('go(cam)','DBG(cam)')
def DBG(cam):
    import bpy, fail_base; from mathutils import Vector
    s=bpy.context.scene; f=int(A_[1]); s.frame_set(f); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    c=cam.data; fr=c.view_frame(scene=s); tr,br,bl,tl=[Vector(v) for v in fr]
    for q in A_[2:]:
        x,y=[float(v) for v in q.split(',')]; p=tl+(tr-tl)*x+(bl-tl)*y; M=cam.matrix_world; o=M.translation.copy(); d=(M@p-o).normalized()
        for k in range(4):
            r=s.ray_cast(dg,o,d)
            if not r[0]: print('PIX',q,k,'nothing'); break
            m=r[4]; ev=m; mat='-'
            try:
                me=m.evaluated_get(dg).data; mat=me.materials[me.polygons[r[3]].material_index].name if me.materials else '-'
            except Exception as e: mat=str(e)[:40]
            print('PIX',q,k,m.name,mat,'dist',round((r[1]-M.translation).length,2),[round(v,2) for v in r[1]],'n.d',round(r[2].dot(d),2)); o=r[1]+d*0.002
g={'__name__':'x','DBG':DBG}; exec(compile(src,'fs','exec'),g)
