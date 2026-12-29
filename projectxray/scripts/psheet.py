import sys, os, glob
from PIL import Image, ImageDraw
R = '/home/user/projectxray/renders/frames/'
shots = sys.argv[2:]; out = sys.argv[1]
rows = []
for s in shots:
    fs = sorted(glob.glob(R + 'probe_%s/*.jpg' % s))
    if fs: rows.append((s, [Image.open(f) for f in fs]))
w, h = rows[0][1][0].size
S = Image.new('RGB', (w * 3 * min(2, len(rows)), h * ((len(rows) + 1) // 2)), (30, 30, 30))
d = ImageDraw.Draw(S)
for i, (s, ims) in enumerate(rows):
    ox = (i % 2) * w * 3; oy = (i // 2) * h
    for j, im in enumerate(ims[:3]): S.paste(im, (ox + j * w, oy))
    d.text((ox + 5, oy + 5), s, fill=(255, 255, 0))
S.save(out)
