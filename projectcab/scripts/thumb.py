"""thumbnail: python thumb.py FRAME.jpg OUT.jpg"""
import sys; from PIL import Image, ImageEnhance; import overlay as o
im = Image.open(sys.argv[1]).convert('RGB'); im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.15)).enhance(1.16)
def dr(g):
    y = 20
    for t, c in (('YEH CAB', '#FFFFFF'), ('KISKI HAI?!', o.YEL)): s = min(190, int(190 * 980 / o.tw(t, 190))); g.text(((o.W - o.tw(t, s)) / 2, y), t, font=o.font(s), fill=c, stroke_width=15, stroke_fill='#0a0b12'); y += int(s * 1.02)
o.put(im, o.soft(dr, size=(o.W, 520), blur=16, k=.95), o.W / 2, 1500); im.save(sys.argv[2], quality=93)
