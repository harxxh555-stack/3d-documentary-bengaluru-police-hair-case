"""Thumbnail 1080x1920: shocked passenger on top, X-ray screen with the boxed gun below, big hook text."""
import sys
sys.argv = [sys.argv[0]]
exec(open('/home/user/projectxray/scripts/xray_compose.py').read().split('def main():')[0])
from PIL import ImageEnhance
FRD = '/home/user/projectxray/renders/frames/'
top = Image.open(FRD + 'X3/0040.jpg').convert('RGB').resize((1080, 1920), Image.LANCZOS).crop((0, 300, 1080, 1260))
bot = Image.open(FRD + 'X1/0020.jpg').convert('RGB').resize((1080, 1920), Image.LANCZOS).crop((0, 480, 1080, 1440))
top = ImageEnhance.Contrast(ImageEnhance.Color(top).enhance(1.15)).enhance(1.08)
bot = ImageEnhance.Contrast(bot).enhance(1.1)
img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 255))
img.paste(top, (0, 0)); img.paste(bot, (0, 960))
d = ImageDraw.Draw(img)
d.rectangle((0, 952, 1080, 968), fill=(255, 212, 0, 255))
# red circle around the gun on the screen half
pass
a1 = big([('X-RAY MEIN ', WHITE), ('GUN?!', RD)], 118, stroke=12)
a2 = with_emoji(big([('PAR GUN THI HI ', WHITE), ('NAHI', YEL)], 84, stroke=10), '😳')
for im, y in ((a1, 70), (a2, 230)):
    if im.size[0] > 1040:
        im = im.resize((1040, int(im.size[1] * 1040 / im.size[0])), Image.LANCZOS)
    img.alpha_composite(im, ((1080 - im.size[0]) // 2, y))
tag = title_bar('AIRPORT KA SECRET TEST', bg=(200, 20, 30), size=58)
img.alpha_composite(tag, ((1080 - tag.size[0]) // 2, 1700))
img.alpha_composite(WMBG, (1080 - WMBG.size[0] - 30, 1600))
img.convert('RGB').save('/home/user/projectxray/output/3dhub_XRAY_thumbnail.jpg', quality=93)
print('ok')
