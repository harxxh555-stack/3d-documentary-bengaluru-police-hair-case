import sys, glob
from PIL import Image
fs = []
for g in sys.argv[2:]:
    fs += sorted(glob.glob(g))
ims = [Image.open(f).convert('RGB') for f in fs]
h = 640; ims = [im.resize((int(im.width * h / im.height), h)) for im in ims]
W = sum(i.width for i in ims); o = Image.new('RGB', (W, h))
x = 0
for im in ims:
    o.paste(im, (x, 0)); x += im.width
o.save(sys.argv[1], quality=88)
