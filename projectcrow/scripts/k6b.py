# close-up slow motion of K6: anim frames 24..31.67 in thirds, 1.7x closer (rendered closer, not upscaled) -> renders/frames/K6B/0001..0024.jpg
import sys, os
src = open('/home/user/projectcrow/scripts/crow_shots.py').read(); i = src.index("render_shot(s, cam, SHOT, "); j = src.index('\n', i)
src = src[:i] + "SLOW(cam)" + src[j:]
Z, X0, Y0 = 1.7, 0.326, 0.235
def SLOW(cam):
    s.camera = cam; r = s.render; r.resolution_percentage = round(60 * Z); r.use_border = True; r.use_crop_to_border = True
    r.border_min_x = X0; r.border_max_x = X0 + 1 / Z; r.border_max_y = 1 - Y0; r.border_min_y = 1 - Y0 - 1 / Z
    d = '/home/user/projectcrow/renders/frames/K6B'; os.makedirs(d, exist_ok=True)
    for k in range(24):
        p = d + '/%04d.jpg' % (k + 1)
        if os.path.exists(p): continue
        f = 24 + k / 3; s.frame_set(int(f), subframe=f - int(f)); r.filepath = p; bpy.ops.render.render(write_still=True)
sys.argv += ['--', 'shot=K6'] if '--' not in sys.argv else []
exec(compile(src, 'crow_shots', 'exec'))
