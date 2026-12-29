"""Vertical cover 1080x1920 for Reels/Shorts: winner + '₹1,00,00,000 JEET LIYA' screen, struck-out ₹1 CRORE -> ₹65 LAKH hook."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/user/projectks/v2/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
R = '/home/user/projectkbc/'
W, H = 1080, 1920
RD = (255, 64, 56); GRN = (90, 235, 120); Y = (255, 212, 0)
src = Image.open(R + 'renders/frames/TH/%s.jpg' % (sys.argv[1] if len(sys.argv) > 1 else '0004')).convert('RGB')
# crop around winner + big screen, upscale to 9:16
cx0, cy0, cw = 375, 560, 700
a = src.crop((cx0, cy0, cx0 + cw, cy0 + int(cw * 16 / 9))).resize((W, H), Image.LANCZOS)
a = a.filter(ImageFilter.UnsharpMask(2, 80, 2))
a = ImageEnhance.Contrast(a).enhance(1.1); a = ImageEnhance.Color(a).enhance(1.15)
img = a.convert('RGBA')
# vignette + dark band behind text
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
for y in range(H):
    k = max(0, 1 - abs((y - 1230) / 330) ** 2)
    bd.line([(0, y), (W, y)], fill=(0, 0, 0, int(165 * k)))
img.alpha_composite(band)
def fit(im, maxw=W - 70):
    return im if im.size[0] <= maxw else im.resize((maxw, int(im.size[1] * maxw / im.size[0])), Image.LANCZOS)
# line 1: ₹1 CRORE, struck out in red
l1 = fit(text_img([('₹1 CRORE', WHITE)], 150, stroke=12, pad=(12, 6)))
x1 = (W - l1.size[0]) // 2; y1 = 975
img.alpha_composite(l1, (x1, y1))
st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
sd.line([(x1 + 10, y1 + l1.size[1] * 0.62), (x1 + l1.size[0] - 10, y1 + l1.size[1] * 0.42)], fill=(0, 0, 0, 255), width=34)
sd.line([(x1 + 10, y1 + l1.size[1] * 0.62), (x1 + l1.size[0] - 10, y1 + l1.size[1] * 0.42)], fill=RD + (255,), width=20)
img.alpha_composite(st)
# line 2: haath mein ₹65 LAKH
l2 = text_img([('Haath mein ', WHITE), ('₹65 LAKH', GRN)], 112, stroke=11, pad=(10, 6))
e = emoji_img('😱', 112); l2b = Image.new('RGBA', (l2.size[0] + e.size[0] + 10, max(l2.size[1], e.size[1])), (0, 0, 0, 0))
l2b.alpha_composite(l2, (0, (l2b.size[1] - l2.size[1]) // 2)); l2b.alpha_composite(e, (l2.size[0] + 6, (l2b.size[1] - e.size[1]) // 2)); l2 = fit(l2b)
img.alpha_composite(l2, ((W - l2.size[0]) // 2, 1175))
# red tax tag
tg = text_img([('-₹34 LAKH TAX', WHITE)], 56, stroke=0, pad=(24, 10), bg=(205, 30, 30, 235))
tg = tg.rotate(6, resample=Image.BICUBIC, expand=True)
img.alpha_composite(tg, (W - tg.size[0] - 40, 870))
sub = text_img([('KBC jeet ki ', WHITE), ('asli reality', Y)], 58, stroke=0, pad=(26, 12), bg=(10, 10, 14, 215))
img.alpha_composite(sub, ((W - sub.size[0]) // 2, 1420))
img.alpha_composite(WMBG, (W - WMBG.size[0] - 30, 230 - WMBG.size[1] - 20))
out = img.convert('RGB'); out.save(R + 'output/3dhub_KBC_thumbnail.jpg', quality=93)
prev = Image.new('RGB', (1080 + 40 + 540 + 40 + 540, 1920), (30, 30, 30)); prev.paste(out, (0, 0))
prev.paste(out.crop((0, 420, 1080, 1500)).resize((540, 540)), (1120, 0))
prev.paste(out.crop((0, 240, 1080, 1680)).resize((540, 720)), (1700, 0))
prev.resize((prev.size[0] // 2, 960)).save(R + 'qc/thumb_check.jpg')
print('ok')
