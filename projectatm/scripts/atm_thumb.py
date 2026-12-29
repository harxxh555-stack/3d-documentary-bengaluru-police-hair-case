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
# booth: 9:16 crop that keeps the face and the cash fan
a = a.crop((60, 140, 900, 1633)).resize((W, H), Image.LANCZOS)
a = ImageEnhance.Contrast(a).enhance(1.08); a = ImageEnhance.Color(a).enhance(1.12)
img = a.convert('RGBA')
# x-ray lens inset over the ATM
D = 500; cx, cy = 790, 655
sq = b.crop((540 - 470, 940 - 470, 540 + 470, 940 + 470)).resize((D, D), Image.LANCZOS)
sq = ImageEnhance.Brightness(sq).enhance(1.2).convert('RGBA')
mk = Image.new('L', (D, D), 0); ImageDraw.Draw(mk).ellipse((0, 0, D - 1, D - 1), fill=255)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - D // 2 - 10, cy - D // 2 + 16, cx + D // 2 + 10, cy + D // 2 + 36), fill=(0, 0, 0, 170))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
img.paste(sq, (cx - D // 2, cy - D // 2), mk)
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
g.ellipse((cx - D // 2, cy - D // 2, cx + D // 2, cy + D // 2), outline=(110, 220, 255, 255), width=30)
img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
ImageDraw.Draw(img).ellipse((cx - D // 2, cy - D // 2, cx + D // 2, cy + D // 2), outline=(200, 245, 255, 255), width=9)
xt = K.tag('X-RAY', (110, 220, 255)); xt = xt.resize((int(xt.size[0] * 1.5), int(xt.size[1] * 1.5)))
img.alpha_composite(xt, (cx - xt.size[0] // 2, cy + D // 2 - 40))
# glow on the cash fan
cg = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(cg).ellipse((470, 1180, 960, 1540), fill=(255, 220, 120, 55))
img.alpha_composite(cg.filter(ImageFilter.GaussianBlur(60)))
# darken behind the text
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
for y in range(920, 1280):
    k = 1 - abs((y - 1095) / 180) ** 2
    bd.line([(0, y), (W, y)], fill=(0, 0, 0, int(140 * max(0, k))))
img.alpha_composite(band)
# hook text
l1 = K.text_img([('ATM ke ', K.WHITE), ('ANDAR', (255, 212, 0))], 132, stroke=12, pad=(10, 6))
l2 = K.text_img([('kya hota hai?', K.WHITE)], 118, stroke=12, pad=(10, 6))
l2 = K.with_emoji(l2, '🤯', 120)
for im, y in ((l1, 945), (l2, 1100)):
    if im.size[0] > W - 60:
        im = im.resize((W - 60, int(im.size[1] * (W - 60) / im.size[0])), Image.LANCZOS)
    img.alpha_composite(im, ((W - im.size[0]) // 2, y))
# small sub-hook
sub = K.text_img([('5 second ka ', K.WHITE), ('raaz', (255, 212, 0))], 58, stroke=0, pad=(26, 12), bg=(10, 10, 14, 215))
img.alpha_composite(sub, ((W - sub.size[0]) // 2, 1560))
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
