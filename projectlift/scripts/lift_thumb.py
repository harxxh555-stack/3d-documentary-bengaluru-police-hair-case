"""Vertical cover 1080x1920: scared passenger in red emergency light + circular inset of the safety gear biting the rail."""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/user/projectks/v2/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
R = '/home/user/projectlift/'
W, H = 1080, 1920
RD = (255, 64, 56); GRN = (90, 235, 120); Y = (255, 212, 0)
a = Image.open(R + 'renders/frames/TH/0001.jpg').convert('RGB').resize((W, H), Image.LANCZOS)
a = ImageEnhance.Contrast(a).enhance(1.12); a = ImageEnhance.Color(a).enhance(1.15)
img = a.convert('RGBA')
# inset: safety gear + sparks
ins_src = sys.argv[1] if len(sys.argv) > 1 else R + 'renders/frames/L10/0040.jpg'
b = Image.open(ins_src).convert('RGB')
bw, bh = b.size
D = 450; cx, cy = 800, 660
sq = b.crop((0, int(bh * 0.18), bw, int(bh * 0.18) + bw)).resize((D, D), Image.LANCZOS)
sq = ImageEnhance.Brightness(sq).enhance(1.15).convert('RGBA')
mk = Image.new('L', (D, D), 0); ImageDraw.Draw(mk).ellipse((0, 0, D - 1, D - 1), fill=255)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - D // 2 - 10, cy - D // 2 + 16, cx + D // 2 + 10, cy + D // 2 + 36), fill=(0, 0, 0, 170))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
img.paste(sq, (cx - D // 2, cy - D // 2), mk)
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((cx - D // 2, cy - D // 2, cx + D // 2, cy + D // 2), outline=(255, 170, 60, 255), width=30)
img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
ImageDraw.Draw(img).ellipse((cx - D // 2, cy - D // 2, cx + D // 2, cy + D // 2), outline=(255, 225, 160, 255), width=9)
tg = text_img([('SAFETY BRAKE', WHITE)], 44, stroke=0, pad=(22, 8), bg=(200, 30, 30, 235))
img.alpha_composite(tg, (cx - tg.size[0] // 2, cy + D // 2 - 34))
# dark band behind hook
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
for y in range(H):
    k = max(0, 1 - abs((y - 1240) / 260) ** 2)
    bd.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * k)))
img.alpha_composite(band)


def fit(im, maxw=W - 60):
    return im if im.size[0] <= maxw else im.resize((maxw, int(im.size[1] * maxw / im.size[0])), Image.LANCZOS)


l1 = fit(text_img([('LIFT KI ', WHITE), ('RASSI', Y)], 140, stroke=12, pad=(10, 6)))
l2 = text_img([('TOOT JAYE TOH?', WHITE)], 116, stroke=12, pad=(10, 6))
e = emoji_img('😱', 118)
l2b = Image.new('RGBA', (l2.size[0] + e.size[0] + 10, max(l2.size[1], e.size[1])), (0, 0, 0, 0))
l2b.alpha_composite(l2, (0, (l2b.size[1] - l2.size[1]) // 2)); l2b.alpha_composite(e, (l2.size[0] + 6, (l2b.size[1] - e.size[1]) // 2))
l2 = fit(l2b)
img.alpha_composite(l1, ((W - l1.size[0]) // 2, 1080))
img.alpha_composite(l2, ((W - l2.size[0]) // 2, 1250))
sub = text_img([('Lift girti hai ya ', WHITE), ('nahi?', GRN)], 56, stroke=0, pad=(26, 12), bg=(10, 10, 14, 215))
img.alpha_composite(sub, ((W - sub.size[0]) // 2, 1480))
img.alpha_composite(WMBG, (W - WMBG.size[0] - 30, 230 - WMBG.size[1] - 20))
out = img.convert('RGB'); out.save(R + 'output/3dhub_LIFT_thumbnail.jpg', quality=93)
prev = Image.new('RGB', (1080 + 40 + 540 + 40 + 540, 1920), (30, 30, 30)); prev.paste(out, (0, 0))
prev.paste(out.crop((0, 420, 1080, 1500)).resize((540, 540)), (1120, 0))
prev.paste(out.crop((0, 240, 1080, 1680)).resize((540, 720)), (1700, 0))
prev.resize((prev.size[0] // 2, 960)).save(R + 'qc/thumb_check.jpg')
print('ok')
