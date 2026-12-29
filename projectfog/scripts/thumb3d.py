"""thumbnail stills: python3 thumb3d.py -- shot=A3 part=face|truck pct=30 spp=16"""
import sys
a_=dict(x.split('=',1) for x in sys.argv if '=' in x); PART=a_['part']; PCT=int(a_.get('pct',100)); SPP=int(a_.get('spp',96))
src=open('fog_shots.py').read(); src=src[:src.index("if SHOT in ('A1', 'E5'):")]; exec(compile(src,'fog_shots_head','exec'))
sc=bpy.context.scene; F=20
def size():
    sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=PCT; sc.cycles.samples=SPP
if PART=='face':
    fogride(v=0.1, s0=20, sigma=.055, near=2.5); cab(); noscr(); h=driver(turn=lambda f: 0); belt(h)
    h.face(1,'shock',ramp=1); hu.act(h,1,ramp=1,EyeSquint=0,EyeWide=1.0,BrowInnerUp=1.0,BrowDown=0,JawOpen=.78,MouthStretch=.75,CheekSquint=0,NoseSneer=.35); hu.look(h,1,0.0,0.0,1); rb.pose_add(h,1,{'Head':(-10,-4,-7),'Spine2':(5,0,0)},ramp=1)
    keep=set(); print('OBJ',sorted({o.name[:14] for o in bpy.data.objects if o.type in('MESH','CURVE')}))
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE'):
            n=o.name.lower(); ok=('wheel' in n or n.startswith(('cb_st','cb_wh','cb_sw')) ) and not n.startswith(('hw','xc','gls')) or any(m.type=='ARMATURE' for m in o.modifiers) or (o.parent and o.parent.type=='ARMATURE') or 'belt' in n or 'hair' in n
            if not ok: o.hide_render=True
    for l in [o for o in bpy.data.objects if o.type=='LIGHT']: l.hide_render=True
    def ar(n,p,sz,e,c,t):
        l=C.area(n,p,sz,e,color=c,target=t); l.visible_camera=False; return l
    ar('k',(1.2,.35,.80),.7,40,(.93,.97,1),(-.1,.05,1.05)); ar('f',(.9,-.9,1.5),.8,16,(.6,.78,1),(-.1,0,1.05)); ar('r1',(-.60,-1.05,1.15),.5,40,(1,.05,.02),(-.1,0,1.1)); ar('r2',(-.60,1.10,1.15),.5,40,(1,.05,.02),(-.1,0,1.1))
    cam=cam_new(94); cam.location=(.85,.13,1.02); bpy.context.view_layer.update(); d=Vector((-.12,.005,1.135))-cam.location; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=d.to_track_quat('-Z','Y'); cam.data.dof.use_dof=False
    size(); sc.render.film_transparent=True; sc.render.use_motion_blur=False; sc.camera=cam; sc.frame_set(8); sc.view_settings.exposure=.2; im=sc.render.image_settings; im.file_format='PNG'; im.color_mode='RGBA'; sc.render.filepath='/home/user/projectfog/thumb/face_%d.png'%PCT; bpy.ops.render.render(write_still=True)
else:
    dawn(sigma=.034); rd=fogway(-40,60); T=truck((6.6,0)); hd=new_empty('hd',coll); FOG['near']=.2; hd.location=(-1.2,0,.6); [beam_on(hd,(0,y,0),'high',lambda f:.10,COOL) for y in (-.7,.7)]
    cam=cam_new(22.5); cam.location=(0,-.75,.50); d=Vector((6.6,.10,-.62))-cam.location; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=d.to_track_quat('-Z','Y') @ Quaternion((0,0,1),math.radians(-7)); size(); sc.render.use_motion_blur=False
    args=dict(A); args.update(out='/home/user/projectfog/thumb/raw%d'%PCT,spp=str(SPP),one='1'); fog_render(sc,cam,'T',1,args)
