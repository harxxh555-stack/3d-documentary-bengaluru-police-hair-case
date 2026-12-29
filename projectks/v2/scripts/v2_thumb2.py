"""Thumbnail v2: wreck background + Khan Sir stand-in panel + 112 call + ambulance insets (generic 3D stand-in, no real likeness)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_compose import text_img, LABEL, WMBG, W, H, YEL, WHITE, paste
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw
import numpy as np
F = '/home/user/projectks/v2/renders/frames/%s/%04d.jpg'
RED = (255, 45, 35)
def ld(s, f): return Image.open(F % (s, f)).convert('RGB')
def pop(im, c=1.2, s=1.2, b=1.0):
    im = ImageEnhance.Brightness(im).enhance(b); im = ImageEnhance.Contrast(im).enhance(c)
    return ImageEnhance.Color(im).enhance(s).filter(ImageFilter.UnsharpMask(2, 70, 2))
# background: wreck
bg = pop(ld('s09', 30).resize((W, H), Image.LANCZOS), 1.15, 1.2, 1.1)
a = np.asarray(bg).astype(np.float32); yy = np.linspace(0, 1, H)[:, None, None]
a *= 0.45 + 0.35 * np.clip(np.abs(yy - 0.5) * 0, 0, 1)  # darken whole bg so panels pop
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
def glow(box, col, r=50, al=150, rad=40):
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle(box, radius=rad, fill=col + (al,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r)))
def panel(src, crop, box, border=WHITE, rad=36, circle=False):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    p = src.crop(crop); cw, ch = p.size; sc = max(w / cw, h / ch)
    p = p.resize((int(cw * sc + 1), int(ch * sc + 1)), Image.LANCZOS)
    p = p.crop(((p.size[0] - w) // 2, (p.size[1] - h) // 2, (p.size[0] - w) // 2 + w, (p.size[1] - h) // 2 + h)).convert('RGBA')
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    (d.ellipse if circle else (lambda b, **k: d.rounded_rectangle(b, radius=rad, **k)))((0, 0, w - 1, h - 1), fill=255)
    p.putalpha(m); img.alpha_composite(p, (x0, y0))
    d = ImageDraw.Draw(img)
    if circle: d.ellipse(box, outline=border, width=10)
    else: d.rounded_rectangle(box, radius=rad, outline=border, width=10)
def pill(txt, col, bgc, size, x, y, center=False):
    t = text_img([(txt, col)], size, stroke=0, bg=bgc, pad=(28, 14), radius=30)
    paste(img, t, (W - t.size[0]) / 2 if center else x, y); return t
# Khan Sir stand-in (s10a) big panel, left
P = (40, 770, 610, 1610)
glow(P, (255, 40, 20), 60, 190)
panel(pop(ld('s10a', 30), 1.15, 1.15, 1.25), (140, 360, 460, 930), P, border=RED)
# insets right: 112 call + ambulance
C1 = (660, 790, 1040, 1170); C2 = (660, 1230, 1040, 1610)
glow(C1, (255, 212, 0), 40, 120, 200); glow(C2, (60, 140, 255), 40, 120, 200)
panel(pop(ld('s10c', 15), 1.1, 1.1, 1.2), (220, 330, 520, 760), C1, border=YEL, circle=True)
panel(pop(ld('s12', 20), 1.15, 1.1, 1.3), (190, 420, 520, 750), C2, border=(90, 170, 255), circle=True)
t = text_img([('112 CALL', (0, 0, 0))], 44, stroke=0, bg=YEL + (255,), pad=(24, 10), radius=26); paste(img, t, 850 - t.size[0] / 2, 1140)
t = text_img([('ESIC → PATNA', WHITE)], 40, stroke=0, bg=(30, 90, 200, 255), pad=(22, 10), radius=26); paste(img, t, 850 - t.size[0] / 2, 1580)
# title
y = 215
for parts, s in (([('KHAN SIR', WHITE)], 175), ([('ACCIDENT', RED)], 195)):
    t = text_img(parts, s, stroke=13); sc = min(1, (W - 50) / t.size[0])
    t = t.resize((int(t.size[0] * sc), int(t.size[1] * sc)), Image.LANCZOS); paste(img, t, (W - t.size[0]) / 2, y); y += t.size[1] - 35
pill('SAKADDI TOLL PLAZA • 3 AM • KOHRA', WHITE, (0, 0, 0, 200), 44, 0, y - 5, center=True)
# question slab
t3 = text_img([('Sirf hadsa ', WHITE), ('ya kuch aur?', YEL)], 92, stroke=9)
sl = Image.new('RGBA', (t3.size[0] + 40, t3.size[1] + 10), (0, 0, 0, 0))
ImageDraw.Draw(sl).rounded_rectangle((0, 0, sl.size[0] - 1, sl.size[1] - 1), radius=24, fill=(200, 20, 20, 235))
sl.alpha_composite(t3, (20, 5)); sl = sl.rotate(-2.5, expand=True, resample=Image.BICUBIC)
sc = min(1, (W - 40) / sl.size[0]); sl = sl.resize((int(sl.size[0] * sc), int(sl.size[1] * sc)), Image.LANCZOS)
paste(img, sl, (W - sl.size[0]) / 2, 1650)
paste(img, WMBG, 24, 40); paste(img, LABEL, (W - LABEL.size[0]) / 2, 128)
out = '/home/user/projectks/output/3dhub_Khan_Sir_Accident_v2_thumbnail_v2.jpg'
img.convert('RGB').save(out, quality=94); print(out)
