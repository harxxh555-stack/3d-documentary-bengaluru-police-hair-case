"""cover picture: python thumb.py FRAME.jpg OUT.jpg   (FRAME = frame 9000 of shots.js)"""
import sys; from PIL import Image, ImageEnhance; import overlay as o
im = Image.open(sys.argv[1]).convert('RGB').resize((o.W, o.H), Image.LANCZOS); im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.12)).enhance(1.10)
def dr(g):
    y = 20
    for t, c in (('RUKOGE YA', '#FFFFFF'), ('NIKAL JAOGE?', o.YEL)): s = min(190, int(190 * 960 / o.tw(t, 190))); g.text(((o.W - o.tw(t, s)) / 2, y), t, font=o.font(s), fill=c, stroke_width=15, stroke_fill='#0a0b12'); y += int(s * 1.04)
o.put(im, o.soft(dr, size=(o.W, 520), blur=16, k=.95), o.W / 2, 400); im.save(sys.argv[2], quality=93)
