"""Shorts thumbnail 1080x1920 for 'PM ki car pe attack'"""
import sys; sys.path.insert(0, '/home/user/projectpm/scripts')
sys.argv = ['x']
from pm_compose import *
from PIL import ImageEnhance, ImageFilter, ImageDraw
F = FR
def ld(d, f):
    return Image.open(F + '%s/%04d.jpg' % (d, f)).convert('RGB')
bg = ld('S7', 46)
w0, h0 = bg.size
cw = int(w0 * 0.98); chh = int(cw * H * 0.62 / W); x0 = int(w0 * 0.01); y0 = int(h0 * 0.56) - chh // 2
bg = bg.crop((x0, y0, x0 + cw, y0 + chh)).resize((W, int(H * 0.62)), Image.LANCZOS)
bg = ImageEnhance.Contrast(bg).enhance(1.25); bg = ImageEnhance.Color(bg).enhance(1.25)
img = Image.new('RGBA', (W, H), (10, 10, 14, 255))
img.paste(bg, (0, int(H * 0.30)))
# dark gradient top for title
g = Image.new('L', (1, H)); 
for y in range(H):
    v = 255 if y < H * 0.30 else max(0, int(255 * (1 - (y - H * 0.30) / (H * 0.12)))) if y < H * 0.42 else 0
    v = max(v, int(255 * max(0, (y - H * 0.86) / (H * 0.14))))
    g.putpixel((0, y), v)
img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 10)] * 3 + [g.resize((W, H))]))
# title
t1 = text_img([('PM KI CAR PE', WHITE)], 118, stroke=10, pad=(10, 4))
t2 = text_img([('ATTACK?', (255, 50, 40))], 230, stroke=14, pad=(10, 0))
img.alpha_composite(t1, ((W - t1.size[0]) // 2, 120)); img.alpha_composite(t2, ((W - t2.size[0]) // 2, 260))
# inset: cracked window, bullet stopped
ins = ld('S4', 60); iw, ih = ins.size
ins = ins.crop((0, int(ih * 0.33), int(iw * 0.75), int(ih * 0.33) + int(iw * 0.75 * 0.75))).resize((470, 352), Image.LANCZOS)
ins = ImageEnhance.Contrast(ins).enhance(1.2).convert('RGBA')
m = Image.new('L', ins.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ins.size[0] - 1, ins.size[1] - 1), radius=28, fill=255); ins.putalpha(m)
fr = Image.new('RGBA', (ins.size[0] + 16, ins.size[1] + 16), (0, 0, 0, 0)); ImageDraw.Draw(fr).rounded_rectangle((0, 0, fr.size[0] - 1, fr.size[1] - 1), radius=34, fill=YEL + (255,))
fr.alpha_composite(ins, (8, 8))
fr = fr.rotate(-3, expand=True, resample=Image.BICUBIC)
img.alpha_composite(fr, (W - fr.size[0] - 20, 590))
tag = text_img([('GOLI ANDAR NAHI GAYI!', (0, 0, 0))], 40, stroke=0, bg=YEL + (255,), pad=(22, 8), radius=22)
img.alpha_composite(tag, (W - tag.size[0] - 40, 590 + fr.size[1] - 20))
# PM figure (user-supplied CC BY model, rendered) bottom-left
pmc = Image.open('/home/user/projectpm/assets/pm_cut_46.png').convert('RGBA'); pmc = pmc.crop(pmc.getbbox())
ph = 1020; pmc = pmc.resize((int(pmc.size[0] * ph / pmc.size[1]), ph), Image.LANCZOS)
pmc = ImageEnhance.Contrast(pmc).enhance(1.12)
al = pmc.split()[3]
glow = Image.new('RGBA', (pmc.size[0] + 80, pmc.size[1] + 80), (0, 0, 0, 0))
ga = Image.new('L', glow.size, 0); ga.paste(al, (40, 40)); ga = ga.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(14))
glow.putalpha(ga.point(lambda v: min(255, int(v * 1.6))))
glow = Image.merge('RGBA', [Image.new('L', glow.size, c) for c in (255, 210, 40)] + [glow.split()[3]])
px, py = -10, 520
img.alpha_composite(glow, (px - 40, py - 40)); img.alpha_composite(pmc, (px, py))
# bottom: verdict row
row = text_img([('GOLI', WHITE), (' • ', YEL), ('BOMB', WHITE), (' • ', YEL), ('GAS', WHITE)], 96, stroke=9, pad=(10, 4))
img.alpha_composite(row, ((W - row.size[0]) // 2, int(H * 0.80)))
fail = text_img([('SAB FAIL!', (255, 255, 255))], 92, stroke=0, bg=(225, 30, 30, 255), pad=(40, 12), radius=30)
img.alpha_composite(fail, ((W - fail.size[0]) // 2, int(H * 0.80) + row.size[1] + 10))
img.alpha_composite(WMBG, (W - WMBG.size[0] - 30, 30))
img.convert('RGB').save('/home/user/projectpm/output/3dhub_PM_car_attack_thumbnail.jpg', quality=93)
img.convert('RGB').resize((540, 960)).save('/home/user/projectpm/qc/thumb_small.jpg')
