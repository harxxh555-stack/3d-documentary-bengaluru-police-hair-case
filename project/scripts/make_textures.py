"""Generate all 2D texture images used on 3D surfaces (signs, screens, papers)."""
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = '/home/user/project/assets/textures'
os.makedirs(OUT, exist_ok=True)
FD = '/usr/share/fonts/opentype/inter/'
def F(sz, w='Bold'):
    return ImageFont.truetype(FD + f'Inter-{w}.otf', sz)
def FDp(sz, w='Black'):
    return ImageFont.truetype(FD + f'InterDisplay-{w}.otf', sz)
RED = (204, 20, 36)


def ctext(d, xy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f)
    d.text((xy[0] - (b[2] - b[0]) / 2 - b[0], xy[1] - (b[3] - b[1]) / 2 - b[1]), t, font=f, fill=fill)


def save(im, n):
    im.save(os.path.join(OUT, n), quality=95)

# bank fascia sign (plain lettering, no logo)
im = Image.new('RGB', (2400, 400), RED)
d = ImageDraw.Draw(im)
ctext(d, (1200, 165), 'Kotak Mahindra Bank', FDp(210, 'Bold'), (255, 255, 255))
ctext(d, (1200, 330), 'AECS LAYOUT BRANCH', F(64, 'SemiBold'), (255, 220, 220))
save(im, 'bank_sign.jpg')

# promo posters (generic)
posters = [('HOME LOANS', 'Easy EMI', 'Apply at branch'), ('SAVINGS', 'Account', 'Open in 10 minutes'),
           ('GOLD LOAN', 'Instant', 'Low interest*'), ('CAR LOAN', 'Drive home', 'today')]
for i, (a, b, c) in enumerate(posters):
    im = Image.new('RGB', (600, 900), (235, 235, 238))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 600, 540), fill=RED if i % 2 == 0 else (24, 40, 92))
    for k in range(7):
        d.ellipse((380 - k * 30, 60 + k * 40, 700 - k * 30, 380 + k * 40), outline=(255, 255, 255, 40), width=3)
    ctext(d, (300, 200), a, FDp(92), (255, 255, 255))
    ctext(d, (300, 330), b, F(70, 'SemiBold'), (255, 230, 120))
    ctext(d, (300, 660), c, F(52, 'SemiBold'), (30, 30, 40))
    d.rectangle((60, 780, 540, 840), fill=RED)
    ctext(d, (300, 810), 'Visit your nearest branch', F(30, 'SemiBold'), (255, 255, 255))
    save(im, f'poster_{i}.jpg')

# ATM screens
def atm(name, title, lines, col):
    im = Image.new('RGB', (800, 600), (240, 242, 246))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 800, 90), fill=RED)
    ctext(d, (400, 45), 'Welcome', F(40, 'SemiBold'), (255, 255, 255))
    if col:
        d.ellipse((340, 130, 460, 250), fill=col)
        ctext(d, (400, 190), '!', FDp(90), (255, 255, 255))
    ctext(d, (400, 310), title, F(56), (30, 30, 40))
    for i, l in enumerate(lines):
        ctext(d, (400, 400 + i * 56), l, F(36, 'Medium'), (70, 70, 80))
    save(im, name)
atm('atm_welcome.jpg', 'Please insert card', ['Select language: English'], None)
atm('atm_pin.jpg', 'Enter your PIN', ['* * * *'], None)
atm('atm_frozen.jpg', 'Transaction Declined', ['Account under lien', 'Please contact your branch'], (210, 30, 40))

# digital rates board + broken variant
im = Image.new('RGB', (1000, 1300), (8, 14, 40))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1000, 150), fill=RED)
ctext(d, (500, 75), 'DEPOSIT RATES', FDp(80), (255, 255, 255))
rows = [('7 - 45 days', '3.00%'), ('46 - 90 days', '4.00%'), ('91 - 180 days', '5.25%'), ('181 - 364 days', '6.00%'),
        ('1 year', '7.10%'), ('2 years', '7.15%'), ('3 years', '7.00%'), ('5 years', '6.25%')]
for i, (a, b) in enumerate(rows):
    y = 210 + i * 130
    d.rectangle((40, y, 960, y + 110), fill=(18, 30, 80) if i % 2 else (12, 22, 60))
    d.text((80, y + 25), a, font=F(56, 'SemiBold'), fill=(220, 230, 255))
    d.text((700, y + 25), b, font=F(56), fill=(255, 210, 60))
save(im, 'rates_board.jpg')
rnd = random.Random(3)
br = im.copy()
d = ImageDraw.Draw(br)
for i in range(70):
    x = rnd.randint(0, 1000); w = rnd.randint(4, 40)
    d.rectangle((x, 0, x + w, 1300), fill=rnd.choice([(255, 0, 200), (0, 255, 255), (40, 80, 255), (255, 255, 255), (0, 200, 60), (120, 0, 255)]))
br = br.filter(ImageFilter.GaussianBlur(1.5))
d = ImageDraw.Draw(br)
cx, cy = 430, 560
for i in range(26):
    a = rnd.random() * 2 * math.pi
    pts = [(cx, cy)]
    x, y = cx, cy
    for k in range(6):
        a += rnd.uniform(-0.4, 0.4)
        L = rnd.randint(50, 180)
        x += math.cos(a) * L; y += math.sin(a) * L
        pts.append((x, y))
    d.line(pts, fill=(255, 255, 255), width=rnd.randint(2, 5))
for r in (40, 90, 150):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(230, 240, 255), width=3)
d.ellipse((cx - 25, cy - 25, cx + 25, cy + 25), fill=(10, 10, 10))
save(br, 'rates_board_broken.jpg')
# crack mask overlay (white lines on black) for glass
cm = Image.new('L', (1000, 1300), 0)
d = ImageDraw.Draw(cm)
rnd = random.Random(3)
for i in range(26):
    a = rnd.random() * 2 * math.pi; pts = [(cx, cy)]; x, y = cx, cy
    for k in range(6):
        a += rnd.uniform(-0.4, 0.4); L = rnd.randint(50, 180); x += math.cos(a) * L; y += math.sin(a) * L; pts.append((x, y))
    d.line(pts, fill=255, width=4)

# shop signs for street
shops = [('SRI LAKSHMI STORES', (250, 200, 40), (120, 20, 20)), ('UDUPI CAFE', (30, 110, 60), (255, 255, 255)),
         ('APOLLO MEDICALS', (20, 120, 170), (255, 255, 255)), ('MOBILE WORLD', (240, 240, 240), (200, 30, 30)),
         ('BAKERY & SWEETS', (120, 40, 20), (255, 230, 160)), ('XEROX  ·  STATIONERY', (255, 140, 0), (20, 20, 20)),
         ('FRESH JUICE', (60, 160, 60), (255, 255, 255)), ('TAILORS', (40, 40, 120), (255, 220, 100))]
for i, (t, bg, fg) in enumerate(shops):
    im = Image.new('RGB', (1600, 300), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 1590, 290), outline=fg, width=6)
    ctext(d, (800, 150), t, FDp(150, 'Black'), fg)
    save(im, f'shop_{i}.jpg')

# FIR papers
for i in range(2):
    im = Image.new('RGB', (850, 1100), (246, 244, 236))
    d = ImageDraw.Draw(im)
    ctext(d, (425, 70), 'FIRST INFORMATION REPORT', F(38), (20, 20, 30))
    ctext(d, (425, 115), '(Under Section 173 BNSS)', F(24, 'Medium'), (60, 60, 70))
    for k in range(26):
        y = 190 + k * 33
        w = 700 - (k * 37 % 260)
        d.rectangle((70, y, 70 + w, y + 10), fill=(160, 160, 168))
    d.rectangle((300, 380, 790, 560), outline=(200, 20, 30), width=10)
    ctext(d, (545, 470), 'F.I.R.', FDp(140), (200, 20, 30))
    im = im.rotate(-12, expand=False, fillcolor=(246, 244, 236))
    save(im, f'fir_{i}.jpg')

# court / police signage
im = Image.new('RGB', (1600, 300), (90, 50, 25))
d = ImageDraw.Draw(im)
ctext(d, (800, 150), 'SATYAMEVA JAYATE', FDp(130, 'Bold'), (230, 190, 110))
save(im, 'court_motto.jpg')
im = Image.new('RGB', (2000, 300), (20, 40, 110))
d = ImageDraw.Draw(im)
ctext(d, (1000, 120), 'POLICE STATION', FDp(150, 'Black'), (255, 255, 255))
ctext(d, (1000, 245), 'BENGALURU CITY POLICE', F(60, 'SemiBold'), (255, 210, 80))
save(im, 'police_sign.jpg')
# evidence/notice board papers
for i in range(6):
    im = Image.new('RGB', (400, 520), (245, 240, 220) if i % 2 else (230, 236, 245))
    d = ImageDraw.Draw(im)
    d.rectangle((30, 30, 370, 80), fill=(40, 60, 120) if i % 3 else RED)
    for k in range(10):
        d.rectangle((30, 110 + k * 36, 370 - (k * 53 % 140), 122 + k * 36), fill=(150, 150, 160))
    save(im, f'notice_{i}.jpg')
# phone lock/off screens
im = Image.new('RGB', (540, 1170), (8, 8, 12)); save(im, 'phone_off.jpg')
im = Image.new('RGB', (540, 1170), (20, 24, 40))
d = ImageDraw.Draw(im)
ctext(d, (270, 300), '10:42', FDp(150, 'Bold'), (255, 255, 255))
ctext(d, (270, 410), 'Saturday, 5 December', F(34, 'Medium'), (220, 220, 230))
for k in range(3):
    d.rounded_rectangle((40, 560 + k * 150, 500, 690 + k * 150), 24, fill=(60, 64, 84))
    d.text((70, 585 + k * 150), ['Missed call (6)', 'Unknown number', 'News alert'][k], font=F(30), fill=(255, 255, 255))
    d.text((70, 630 + k * 150), ['Tap to call back', 'Calling...', 'Bengaluru bank row: FIR filed'][k], font=F(24, 'Medium'), fill=(200, 200, 210))
save(im, 'phone_lock.jpg')
# monitor screens
for i, c in enumerate([(30, 60, 120), (20, 90, 80)]):
    im = Image.new('RGB', (800, 500), c)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 800, 50), fill=(230, 230, 235))
    for k in range(9):
        d.rectangle((30, 80 + k * 44, 760 - (k * 61 % 300), 104 + k * 44), fill=(200, 210, 230))
    save(im, f'monitor_{i}.jpg')
# token display / queue display
im = Image.new('RGB', (800, 300), (10, 10, 10))
d = ImageDraw.Draw(im)
ctext(d, (400, 150), 'TOKEN  A-047  →  COUNTER 2', F(56), (255, 60, 40))
save(im, 'token_display.jpg')
print('textures done', len(os.listdir(OUT)))
