import sys; sys.argv=['x','--','shot=P10','probe']; sys.path.insert(0,'.')
src=open('pedal_shots.py').read().replace('; go(cam)','; [fn() for fn in POST]'); exec(src)
import collections
me=h.face_mesh; d=me.data; print('PP',[m.name for m in d.materials], len(d.vertices))
s.frame_set(20); hb=h.arm.matrix_world@h.arm.pose.bones['Bip01 Head'].matrix
c=Vector(h.bone_world('Bip01 Head',20)); C.camera
cam.animation_data_clear(); cam.data.animation_data_clear(); cam.data.lens=60; [setattr(x,'mute',True) for x in cam.constraints]
cam.location=c+Vector((0.55,-0.02,-0.02)); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=((c+Vector((0.08,0,0.02)))-cam.location).to_track_quat('-Z','Y'); cam.data.dof.use_dof=False
s.frame_set(20); s.render.resolution_percentage=50; s.render.use_motion_blur=False; s.cycles.samples=24; s.render.image_settings.file_format='JPEG'; s.render.filepath='/home/user/projectpedal/qc/face.jpg'; bpy.ops.render.render(write_still=True)
