"""portrait of one role in the light of the flat"""
import sys
ROLE = sys.argv[1]; HAIR = int(sys.argv[2]) if len(sys.argv) > 2 else 1; OUT_ = sys.argv[3] if len(sys.argv) > 3 else ROLE
sys.argv = ['x', '--', 'shot=S14', 'probe', 'res=.36', 'spp=8']; sys.path.insert(0, '/home/user/projectfire/scripts')
from fire_base import *
def aim(c, e, t, size=.5, col=(1, .95, .88)): return C.area('ar', c, size, e, color=col, target=t)
flat(light=.9, glow=.4); flat_door()
try: h = man((0, 2.6), 0, offset=50, role=ROLE, hair=bool(HAIR))
except Exception as e: print('HAIRFAIL', e); h = chars[-1]
act(h, 1, ramp=1, BrowInnerUp=.6, EyeWide=.3, JawOpen=.08); hu.look(h, 1, 0, 0, 1)
exec(open('/home/user/projectfire/scripts/hero.py').read()) if len(sys.argv) > 99 else None
aim((-.9, 1.5, 2.1), 18, (0, 2.5, 1.55), .5); aim((.9, 3.4, 1.9), 16, (0, 2.6, 1.55), .3, OR)
z = h.arm.matrix_world @ h.arm.pose.bones['Bip01 Head'].head; cam = cam_new(85); cam.location = (-.25, 1.35, z.z + .06); d = V((0, 2.56, z.z + .035)) - cam.location; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')
s.camera = cam; rb.finalize(h); s.frame_set(4); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 420, 520, 100; s.cycles.samples = 24; s.render.use_motion_blur = False
s.render.image_settings.file_format = 'JPEG'; s.render.filepath = '/home/user/projectfire/qc/cast/%s.jpg' % OUT_; bpy.ops.render.render(write_still=True); print('OK', OUT_)
