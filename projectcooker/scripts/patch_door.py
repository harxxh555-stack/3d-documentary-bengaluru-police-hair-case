"""repair the two top corners of the door frame in finished frames: re-renders only small windows and pastes them in.
PYTHONHASHSEED=0 python3 patch_door.py -- shot=A1 res=.6 spp=12 win=26 [test]      (originals are kept in renders/keep_<SHOT>)"""
import sys, os, shutil; from PIL import Image, ImageDraw, ImageFilter
_t = open('/home/user/projectcooker/scripts/cook_shots.py').read(); i = _t.index("ck = lambda"); exec(_t[:i])
from bpy_extras.object_utils import world_to_camera_view as wcv
R0 = '/home/user/projectcooker/renders/'; SRC = R0 + 'frames/%s/' % SHOT; KEEP = R0 + 'keep_%s/' % SHOT
def patch(s, cam, name, n, args, step=1, f0=1):
    s.camera = cam; s.cycles.samples = int(args.get('spp', 12)); r = s.render; W, H = int(r.resolution_x * r.resolution_percentage / 100), int(r.resolution_y * r.resolution_percentage / 100); hw = int(args.get('win', 26)); print('SIZE', W, H, flush=True)
    os.makedirs(KEEP, exist_ok=True); fr = [int(q) for q in args['only'].split(',')] if 'only' in args else range(1, n + 1); r.use_border = True; r.use_crop_to_border = False; tmp = R0 + 't/patch_%s.png' % SHOT
    for f in fr:
        p = SRC + '%04d.jpg' % f; k = KEEP + '%04d.jpg' % f
        if os.path.exists(k + '.ok'): continue
        if not os.path.exists(k): shutil.copy(p, k)
        s.frame_set(f); im = Image.open(k).convert('RGB')
        for x in (.42, 1.22):
            c = wcv(s, cam, Vector((x, 2.1 - .06, 2.02))); cx, cy = c.x * W, (1 - c.y) * H
            if not (-hw < cx < W + hw and -hw < cy < H + hw): continue
            x0, x1, y0, y1 = max(0, cx - hw), min(W, cx + hw), max(0, cy - hw), min(H, cy + hw); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H; r.image_settings.file_format = 'PNG'; r.filepath = tmp; bpy.ops.render.render(write_still=True)
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((x0 + 5 if x0 > 0 else -20, y0 + 5 if y0 > 0 else -20, x1 - 6 if x1 < W else W + 20, y1 - 6 if y1 < H else H + 20), 8, fill=255); im.paste(Image.open(tmp).convert('RGB'), (0, 0), m.filter(ImageFilter.GaussianBlur(1.6)))
        im.save(p, quality=96); open(k + '.ok', 'w').close(); print('PF', f, flush=True)
    print('PATCHED', name)
go.__globals__['render_shot'] = patch; exec(_t[i:])
