"""dbg.py SHOT : runs a shot's build without rendering, then lists what stands behind the seat"""
import sys
sys.argv=['x','--','shot='+sys.argv[1]]
src=open('/home/user/projectfail/scripts/fail_shots.py').read().replace('go(cam)','DBG()')
import fail_base
def DBG():
    import bpy; from mathutils import Vector
    s=bpy.context.scene; s.frame_set(10); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type not in ('MESH','CURVE') or o.hide_render: continue
        q=o
        while q.parent: q=q.parent
        if q.name.startswith('mover') or q.name.startswith('gh_'): continue
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=[min(v[i] for v in bb) for i in range(3)]; hi=[max(v[i] for v in bb) for i in range(3)]
        if lo[0]<-0.85 and hi[0]>-6 and (hi[0]-lo[0])<3: print('BEHIND',o.name,q.name,[round(v,2) for v in lo],[round(v,2) for v in hi],[m.name for m in o.data.materials if m][:2])
    print('TOP', len(bpy.data.objects))
fail_base.DBG=DBG; g={'__name__':'x','DBG':DBG}; exec(compile(src,'fs','exec'),g)
