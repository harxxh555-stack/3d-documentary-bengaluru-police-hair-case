"""Thumbnail 1080x1920: crow with the coin on top, KAUWA ATM box below."""
import sys
O = sys.argv[1:]; sys.argv = [sys.argv[0]]
exec(open('/home/user/projectcrow/scripts/crow_compose.py').read().split('def main():')[0])
from PIL import ImageEnhance
TOP, BOT = O[0], O[1]
pop = lambda im, c=1.18, k=1.08: ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(c)).enhance(k)
top = pop(Image.open(TOP).convert('RGB').resize((1080, 1920), Image.LANCZOS).crop((255, 240, 1080, 996)).resize((1080, 990), Image.LANCZOS))
b_ = Image.open(BOT).convert('RGB').resize((1080, 1920), Image.LANCZOS); x0, y0, x1 = [int(v) for v in O[2].split(',')]
bot = pop(b_.crop((x0, y0, x1, y0 + int((x1 - x0) * 930 / 1080))).resize((1080, 930), Image.LANCZOS), k=1.15)
img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 255)); img.paste(top, (0, 0)); img.paste(bot, (0, 990))
d = ImageDraw.Draw(img); d.rectangle((0, 982, 1080, 998), fill=(255, 212, 0, 255))
a1 = big([('KAUWA ', WHITE), ('KAMATA HAI?!', YEL)], 170, stroke=18)
if a1.size[0] > 1040:
    a1 = a1.resize((1040, int(a1.size[1] * 1040 / a1.size[0])), Image.LANCZOS)
img.alpha_composite(a1, ((1080 - a1.size[0]) // 2, 880))
tag = title_bar('ROZ EK SIKKA!', bg=(200, 20, 30), size=92)
img.alpha_composite(tag, ((1080 - tag.size[0]) // 2, 1715)); img.alpha_composite(WMBG, (1080 - WMBG.size[0] - 30, 40))
img.convert('RGB').save(O[3], quality=93); print('ok')
