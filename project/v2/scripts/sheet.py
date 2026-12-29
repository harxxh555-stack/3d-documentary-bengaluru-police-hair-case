import sys, glob
from PIL import Image, ImageDraw
pat, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
fs = sorted(glob.glob(pat)); ims = [Image.open(f) for f in fs]; w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols; sh = Image.new('RGB', (w * cols, h * rows))
for i, (f, im) in enumerate(zip(fs, ims)):
    sh.paste(im, ((i % cols) * w, (i // cols) * h)); ImageDraw.Draw(sh).text(((i % cols) * w + 4, (i // cols) * h + 4), f.split('frames/')[-1], fill=(255, 255, 0))
sh.save(out, quality=88)
