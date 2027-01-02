"""Khatra Box channel art: python brand.py LOGO_IN BANNER_IN OUT_DIR     (pictures drawn by brand.js)"""
import sys; from PIL import Image, ImageDraw, ImageFilter, ImageChops; import overlay as o
logo, ban, out = sys.argv[1:4]; YEL, RED, INK = '#FFC21A', '#E8312A', '#140F1E'
def stripes(w, h, k=46):
    a = Image.new('RGB', (w, h), YEL); g = ImageDraw.Draw(a)
    for x in range(-h, w + h, k * 2): g.polygon([(x, h), (x + k, h), (x + k + h, 0), (x + h, 0)], fill=INK)
    return a
def word(t, s, fill, deep, d=16):
    """chunky lettering: dark outline, solid side going down, bright face with a light top"""
    w = int(o.tw(t, s)) + 80; h = int(s * 1.45) + d; a = Image.new('RGBA', (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(a); f = o.font(s)
    for i in range(d, -1, -1): g.text((40, 10 + i), t, font=f, fill=INK, stroke_width=15, stroke_fill=INK)
    for i in range(d, 0, -1): g.text((40, 10 + i), t, font=f, fill=deep)
    g.text((40, 10), t, font=f, fill=fill); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((40, 10), t, font=f, fill=255); hi = ImageChops.subtract(m, ImageChops.offset(m, 0, 7)); a.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), hi.point(lambda v: int(v * .6))); return a
im = Image.open(ban).convert('RGB'); assert im.size == (2560, 1440); im = im.convert('RGBA'); S = 190
a, b = word('KHATRA', S, YEL, '#B8660A'), word('BOX', S, '#FFFFFF', '#B9A9D8'); W = a.width + b.width - 46; x0, x1 = 962, 2040; k = min(1, (x1 - x0) / W); a, b = (z.resize((int(z.width * k), int(z.height * k)), Image.LANCZOS) for z in (a, b)); W = a.width + b.width - int(46 * k); x = x0 + (x1 - x0 - W) // 2; y = 548
L = Image.new('RGBA', im.size, (0, 0, 0, 0)); L.alpha_composite(b, (x + a.width - int(46 * k), y)); L.alpha_composite(a, (x, y)); t = 'CHHOTI GALTI, BADA KHATRA'; s = 54; w = int(o.tw(t, s)); cx = (x0 + x1) // 2; g = ImageDraw.Draw(L); ty = y + a.height + 2
bar = stripes(w + 150, 100, 30); m = Image.new('L', bar.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bar.width - 1, bar.height - 1), 26, fill=255); L.paste(bar.convert('RGBA'), (cx - bar.width // 2, ty), m); g.rounded_rectangle((cx - w // 2 - 46, ty + 9, cx + w // 2 + 46, ty + 91), 20, fill=RED); g.text((cx - w / 2, ty + 11), t, font=o.font(s), fill='#FFFFFF')
sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(L.getchannel('A').filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .7))); im.alpha_composite(sh); im.alpha_composite(L); im = im.convert('RGB'); im.save(out + '/khatrabox_banner.jpg', quality=93, subsampling=0); print('lettering y', y, ty + 100, 'safe area 508..931')
Image.open(logo).convert('RGB').resize((1024, 1024), Image.LANCZOS).save(out + '/khatrabox_logo.png')
