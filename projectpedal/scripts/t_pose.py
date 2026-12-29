import sys; sys.argv=['x','--','shot=P3','probe']; sys.path.insert(0,'.')
src=open('pedal_shots.py').read().split("if SHOT in ('P1'")[0]; exec(src)
ch=person(coll,'pedhero','hero',(HX_,0.0),90,clip='m_sit_chair_idle_neutral_01',f_len=F,z=HZ_); bpy.context.view_layer.update()
for b in ('Pelvis','Head','Neck','L UpperArm','L Hand','L Thigh','L Calf','L Foot','R Foot','L Toe0'):
    print('PP',b,[round(x,3) for x in ch.bone_world('Bip01 '+b,5)])
for m in ch.meshes:
    dg=bpy.context.evaluated_depsgraph_get(); e=m.evaluated_get(dg); P=[e.matrix_world@v.co for v in e.data.vertices]; print('PP',m.name,'z',round(min(p.z for p in P),3),round(max(p.z for p in P),3),'x',round(min(p.x for p in P),3),round(max(p.x for p in P),3))
r,e=steering(coll,F); bpy.context.view_layer.update(); print('PP rim',rim_pt(r,e,52),rim_pt(r,e,0))
