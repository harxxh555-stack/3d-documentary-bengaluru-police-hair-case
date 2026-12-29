"""1080x1920 thumbnail: impact freeze + KHAN SIR ACCIDENT + Sirf hadsa? (+ reconstruction label)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_compose import text_img, LABEL, WMBG, W, H, YEL, WHITE, paste, emoji_img
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw
import numpy as np
f = int(sys.argv[1]) if len(sys.argv) > 1 else 30
im = Image.open('/home/user/projectks/v2/renders/frames/s01/%04d.jpg' % f).convert('RGB').resize((W, H), Image.LANCZOS)
z = 1.12; cw, ch = W / z, H / z
im = im.crop(((W - cw) / 2 + 40, (H - ch) / 2 + 60, (W + cw) / 2 + 40, (H + ch) / 2 + 60)).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Contrast(im).enhance(1.18); im = ImageEnhance.Color(im).enhance(1.15)
im = im.filter(ImageFilter.UnsharpMask(2, 80, 2))
a = np.asarray(im).astype(np.float32)
yy = np.linspace(0, 1, H)[:, None, None]
a *= np.clip(0.55 + 0.9 * np.abs(yy - 0.55), 0, 1) ** 0.0 * (1 - 0.55 * np.clip((0.42 - yy) / 0.42, 0, 1))  # darken the top for the title
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
# red impact glow
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(glow)
d.ellipse((260, 1000, 1000, 1500), fill=(255, 60, 20, 70)); glow = glow.filter(ImageFilter.GaussianBlur(90))
img.alpha_composite(glow)
t1 = text_img([('KHAN SIR', WHITE)], 170, stroke=12)
t2 = text_img([('ACCIDENT', (255, 45, 35))], 190, stroke=13)
t3 = text_img([('Sirf hadsa?', YEL)], 130, stroke=11)
y = 300
for t_ in (t1, t2):
    sc = min(1, (W - 50) / t_.size[0]); t_ = t_.resize((int(t_.size[0] * sc), int(t_.size[1] * sc)), Image.LANCZOS)
    paste(img, t_, (W - t_.size[0]) / 2, y); y += t_.size[1] - 20
# 'Sirf hadsa?' on a dark slab, lower third (inside the safe zone)
sl = Image.new('RGBA', (t3.size[0] + 40, t3.size[1] + 10), (0, 0, 0, 0))
ImageDraw.Draw(sl).rounded_rectangle((0, 0, sl.size[0] - 1, sl.size[1] - 1), radius=22, fill=(0, 0, 0, 170))
sl.alpha_composite(t3, (20, 5))
sl = sl.rotate(-3, expand=True, resample=Image.BICUBIC)
paste(img, sl, (W - sl.size[0]) / 2, 1330)
paste(img, WMBG, 24, 40)
paste(img, LABEL, (W - LABEL.size[0]) / 2, 128)
out = '/home/user/projectks/output/3dhub_Khan_Sir_Accident_v2_thumbnail.jpg'
img.convert('RGB').save(out, quality=93)
print(out)
