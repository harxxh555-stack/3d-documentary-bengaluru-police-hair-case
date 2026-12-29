"""Render one frame of a shot at full resolution + high samples for the thumbnail.
python3 thumb_render.py SCRIPT SHOT FRAME OUT.png [spp]"""
import sys, os
script, shot, frame, out = sys.argv[1:5]; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 64
sys.argv = [script, '--', 'shot=' + shot]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atm_lib, bpy
def one(s, cam, name, n, args, step=1, f0=1):
    s.camera = cam; s.render.resolution_percentage = 100; s.cycles.samples = spp
    s.frame_set(f0 + int(frame) - 1); s.render.filepath = out; s.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True); print('THUMB DONE', out)
atm_lib.render_shot = one
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), script)).read())
