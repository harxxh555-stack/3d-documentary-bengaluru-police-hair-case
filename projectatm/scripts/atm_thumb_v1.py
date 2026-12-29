"""Vertical cover (1080x1920) for Reels / Shorts: real booth + cash fan (top-left) vs x-ray ATM (bottom-right),
diagonal glowing seam, big Hinglish hook in the centre safe zone (survives the 1:1 and 3:4 grid crops)."""
import sys, math
sys.argv = ['x']
sys.path.insert(0, '/home/user/projectatm/scripts')
import atm_compose as K
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np
W, H = 1080, 1920
T = '/home/user/projectatm/thumb/'
a = Image.open(T + 'h3_45.png').convert('RGB')
b = Image.open(T + 'x1_70.png').convert('RGB')
# booth: zoom a bit toward the face + notes
a = a.crop((0, 120, 1000, 120 + 1778)).resize((W, H), Image.LANCZOS)
a = ImageEnhance.Contrast(a).enhance(1.08); a = ImageEnhance.Color(a).enhance(1.12)
# x-ray: crop around the machine, shift it right
b = b.crop((180, 260, 1080, 260 + 1600)).resize((W, int(1600 * W / 900)), Image.LANCZOS)
b = ImageEnhance.Brightness(b).enhance(1.15)
xr = Image.new('RGB', (W, H), (2, 6, 14)); xr.paste(b, (180, H - b.size[1] + 60))
# diagonal split: from (W*0.62, 0) to (W*0.30, H)
m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
p0, p1 = (W * 0.70, 0), (W * 0.36, H)
d.polygon([p0, (W, 0), (W, H), p1], fill=255)
m = m.filter(ImageFilter.GaussianBlur(2))
img = Image.composite(xr, a, m).convert('RGBA')
# glowing seam
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
g.line([p0, p1], fill=(255, 212, 0, 255), width=34)
gl = gl.filter(ImageFilter.GaussianBlur(18)); img.alpha_composite(gl)
s2 = ImageDraw.Draw(img); s2.line([p0, p1], fill=(255, 236, 140, 255), width=8)
# darken the middle band for the text
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
for y in range(620, 1250):
    k = 1 - abs((y - 935) / 315) ** 2
    bd.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * max(0, k))))
img.alpha_composite(band)
# hook text
l1 = K.text_img([('ATM ke ', K.WHITE), ('ANDAR', (255, 212, 0))], 132, stroke=12, pad=(10, 6))
l2 = K.text_img([('kya hota hai?', K.WHITE)], 118, stroke=12, pad=(10, 6))
l2 = K.with_emoji(l2, '🤯', 120)
for im, y in ((l1, 690), (l2, 860)):
    if im.size[0] > W - 60:
        im = im.resize((W - 60, int(im.size[1] * (W - 60) / im.size[0])), Image.LANCZOS)
    img.alpha_composite(im, ((W - im.size[0]) // 2, y))
# small sub-hook
sub = K.text_img([('5 second ka ', K.WHITE), ('raaz', (255, 212, 0))], 58, stroke=0, pad=(26, 12), bg=(10, 10, 14, 215))
img.alpha_composite(sub, ((W - sub.size[0]) // 2, 1050))
# corner tags
t1 = K.tag('REAL', (255, 212, 0)); t2 = K.tag('X-RAY', (110, 220, 255))
t1 = t1.resize((int(t1.size[0] * 1.4), int(t1.size[1] * 1.4))); t2 = t2.resize((int(t2.size[0] * 1.4), int(t2.size[1] * 1.4)))
img.alpha_composite(t1, (40, 1330)); img.alpha_composite(t2, (W - t2.size[0] - 40, 1330))
img.alpha_composite(K.WMBG, (W - K.WMBG.size[0] - 30, 230 - K.WMBG.size[1] - 20))
out = img.convert('RGB')
out.save('/home/user/projectatm/output/3dhub_ATM_thumbnail.jpg', quality=93)
# previews of the crops the apps make
prev = Image.new('RGB', (1080 + 40 + 540 + 40 + 540, 1920), (30, 30, 30))
prev.paste(out, (0, 0))
sq = out.crop((0, 420, 1080, 1500)).resize((540, 540)); prev.paste(sq, (1120, 0))
g34 = out.crop((0, 240, 1080, 1680)).resize((540, 720)); prev.paste(g34, (1700, 0))
prev.resize((prev.size[0] // 2, 960)).save('/home/user/projectatm/qc/thumb_check.jpg')
print('ok')
