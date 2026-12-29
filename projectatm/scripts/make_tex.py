"""Original textures: stylised prop rupee note (not a real-currency copy), debit card, ATM screens, booth sign."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
T = '/home/user/projectatm/assets/tex/'
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FM = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FR = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
f = lambda p, s: ImageFont.truetype(p, s)

# ---- note 1500x660, stone-grey/olive, guilloche, big 500 + ₹, 'PROP NOTE'
W, H = 1500, 660
im = Image.new('RGB', (W, H), (196, 196, 182)); d = ImageDraw.Draw(im)
rnd = random.Random(3)
for y in range(H):
    for x in range(0, W, 3):
        pass
# soft colour wash
wash = Image.new('RGB', (W, H)); wd = ImageDraw.Draw(wash)
for x in range(W):
    t = x / W
    c = (int(190 + 20 * math.sin(t * 3.1)), int(192 + 12 * math.sin(t * 2.3 + 1)), int(170 + 18 * math.cos(t * 2.7)))
    wd.line([(x, 0), (x, H)], fill=c)
im = wash; d = ImageDraw.Draw(im)
# guilloche rosettes
def rosette(cx, cy, R, n, col, w=2):
    for k in range(n):
        pts = []
        for i in range(361):
            a = math.radians(i)
            r = R * (0.72 + 0.28 * math.sin(7 * a + k * 0.5))
            pts.append((cx + r * math.cos(a + k * 0.09), cy + r * math.sin(a + k * 0.09)))
        d.line(pts, fill=col, width=w)
rosette(1080, 330, 210, 14, (120, 130, 110))
rosette(1080, 330, 120, 10, (150, 110, 120))
# wave bands
for j in range(18):
    pts = [(x, 80 + j * 4 + 14 * math.sin(x / 40 + j * 0.4)) for x in range(0, W, 6)]
    d.line(pts, fill=(130, 140, 120), width=1)
    pts = [(x, H - 90 + j * 4 + 14 * math.sin(x / 33 + j * 0.3)) for x in range(0, W, 6)]
    d.line(pts, fill=(140, 125, 130), width=1)
d.rectangle((18, 18, W - 19, H - 19), outline=(90, 100, 85), width=6)
d.rectangle((34, 34, W - 35, H - 35), outline=(120, 125, 110), width=2)
d.text((90, 150), '₹', font=f(FB, 250), fill=(70, 75, 65))
d.text((260, 170), '500', font=f(FB, 240), fill=(70, 75, 65))
d.text((1080, 330), '500', font=f(FB, 120), fill=(95, 90, 85), anchor='mm')
d.text((90, 470), '3DHUB PROP NOTE', font=f(FM, 54), fill=(80, 85, 75))
d.text((W - 90, 560), '₹500', font=f(FB, 70), fill=(70, 75, 65), anchor='rs')
d.rectangle((760, 60, 790, H - 60), fill=(150, 160, 150))   # security-thread look
im = im.filter(ImageFilter.GaussianBlur(0.6))
im.save(T + 'note500.png')

# ---- debit card 1712x1080 (85.6x54mm)
W, H = 1712, 1080
im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
for y in range(H):
    for x in range(0, W, 4):
        pass
for x in range(W):
    t = x / W
    d.line([(x, 0), (x, H)], fill=(int(10 + 30 * t), int(40 + 70 * t), int(110 + 90 * t)))
for i in range(6):
    d.ellipse((900 + i * 60, -300 + i * 40, 2200 + i * 60, 900 + i * 40), outline=(90, 150, 230), width=3)
# chip
d.rounded_rectangle((170, 380, 420, 580), radius=34, fill=(214, 178, 92), outline=(150, 115, 40), width=6)
for x in (253, 337): d.line([(x, 380), (x, 580)], fill=(150, 115, 40), width=5)
for y in (447, 513): d.line([(170, y), (420, y)], fill=(150, 115, 40), width=5)
d.text((140, 110), '3DHUB BANK', font=f(FB, 110), fill=(255, 255, 255))
d.text((W - 140, 130), 'DEBIT', font=f(FM, 80), fill=(220, 235, 255), anchor='ra')
d.text((150, 700), 'XXXX  XXXX  XXXX  2048', font=f(FM, 96), fill=(235, 240, 255))
d.text((150, 880), 'MR. CUSTOMER', font=f(FR, 64), fill=(220, 230, 250))
[d.arc((W - 420 - r, 900 - r, W - 420 + r, 900 + r), -45, 45, fill=(235, 240, 255), width=12) for r in (40, 75, 110, 145)]
im.save(T + 'card.png')

# ---- ATM screens 1000x800
def screen(name, title, body, sub=None, col=(20, 70, 150), accent=(255, 200, 40)):
    W, H = 1000, 800
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(col[0] + 20 * t), int(col[1] + 40 * t), int(col[2] + 60 * t)))
    d.rectangle((0, 0, W, 120), fill=(8, 30, 80))
    d.text((40, 60), '3DHUB BANK', font=f(FB, 64), fill=(255, 255, 255), anchor='lm')
    d.text((W - 40, 60), 'ATM', font=f(FB, 64), fill=accent, anchor='rm')
    d.text((W // 2, 330), title, font=f(FB, 92), fill=(255, 255, 255), anchor='mm')
    if body:
        d.text((W // 2, 480), body, font=f(FM, 64), fill=accent, anchor='mm')
    if sub:
        d.text((W // 2, 640), sub, font=f(FR, 44), fill=(200, 220, 255), anchor='mm')
    im.save(T + name + '.png')
screen('scr_welcome', 'WELCOME', 'Insert your card', 'Namaste 🙏'.replace('🙏', ''))
screen('scr_pin', 'ENTER PIN', '* * * *', 'Cover the keypad')
screen('scr_amount', 'WITHDRAW', '₹ 2,000', 'Processing...')
screen('scr_wait', 'PLEASE WAIT', 'Contacting your bank...', None)
screen('scr_take', 'TAKE CASH', '₹ 2,000', 'Please collect your cash', col=(10, 100, 60))
screen('scr_thanks', 'THANK YOU', 'Take your card', 'Visit again', col=(10, 100, 60))
screen('scr_retract', 'CASH RETRACTED', 'Not collected in time', None, col=(140, 30, 30))

# ---- booth sign 2400x500
W, H = 2400, 500
im = Image.new('RGB', (W, H), (12, 60, 150)); d = ImageDraw.Draw(im)
d.rectangle((0, H - 60, W, H), fill=(250, 190, 30))
d.text((120, 220), '3DHUB BANK', font=f(FB, 230), fill=(255, 255, 255), anchor='lm')
d.rounded_rectangle((W - 700, 70, W - 110, 380), radius=40, fill=(250, 190, 30))
d.text((W - 405, 225), 'ATM', font=f(FB, 230), fill=(12, 40, 110), anchor='mm')
d.text((W // 2, H - 30), '24 x 7  •  CASH  •  BALANCE  •  MINI STATEMENT', font=f(FM, 40), fill=(12, 40, 110), anchor='mm')
im.save(T + 'sign.png')
# glass sticker
im = Image.new('RGBA', (1200, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, 1199, 299), radius=40, fill=(12, 60, 150, 230))
d.text((600, 150), '3DHUB BANK  ATM', font=f(FB, 120), fill=(255, 255, 255), anchor='mm')
im.save(T + 'sticker.png')
print('ok')
