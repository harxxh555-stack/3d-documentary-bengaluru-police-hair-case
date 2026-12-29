"""3dhub 'Chinakuri mine blast' compositor: rendered shots + 2D India map -> graded 1080x1920 -> H.264.
Engagement layer: hook warning letter, depth counter, death-toll counter, 1958 sepia flashback + calendar, methane cards,
CH4 gauge, dated cards (12 DEC raat / 11 DEC letter / 13 DEC 7 PM), white flash -> 1 s black, CO / rescue cards,
'as per reports' tags, 40 LAAPATA end card + comment CTA, word-pop captions (no progress bar), loop.
Usage: python3 coal_compose.py [draft] [to=s] [out=path] [stills=t1,t2] [caps=file]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts'); sys.path.insert(0, '/home/user/projectcoal/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from coal_edl import EDL, speed, NSRC as NSRC_, t_of, ST, EN, W as TW, VO
R = '/home/user/projectcoal'; FR = R + '/renders/frames/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (90, 230, 120); RD = (255, 64, 56); ORG = (255, 150, 40); CYAN = (110, 200, 255); GREY = (175, 175, 175)
TOTAL = int(round(EDL[-1][2] * FPS))
CAPS = [(0.15, 2.4, 'Blast se sirf 2 din pehle warning mil gayi thi…'),
        (2.6, 5.9, 'phir bhi workers ko zameen ke 340 meter neeche bhej diya gaya.'),
        (6.1, 8.3, 'Ab tak 18 log jaan gawa chuke hain.'), (8.5, 10.9, 'Yeh hai Asansol ki Chinakuri mine.'),
        (11.1, 12.3, 'Aur daraawni baat?'), (12.4, 14.6, 'Yahan yeh pehli baar nahi hua.'),
        (14.8, 18.9, '1958 mein isi mine ke blast mein 175 se zyada miners mare the.'),
        (19.1, 21.0, 'Toh blast hota kyun hai?'), (21.2, 25.9, 'Villain hai methane, ek gas jo karodon saalon se coal ke andar band hai.'),
        (26.1, 27.6, 'Na rang, na smell.'), (27.8, 30.9, 'Coal kat-te hi yeh chupchaap tunnel ki hawa mein ghul jaati hai.'),
        (31.1, 33.6, 'Hawa mein bas 5 percent methane…'), (33.8, 35.9, 'aur ek chhoti si chingaari kaafi hai.'),
        (36.1, 39.2, 'Reports ke mutabik, 12 December ki raat ek worker ne bola tha…'),
        (39.4, 42.9, 'gas badh rahi hai, blasting mat karo.'),
        (43.1, 47.9, 'Union ne bhi 11 December ko letter likh kar safety inspection maangi thi.'),
        (48.1, 50.4, 'Phir 13 December, shaam 7 baje…'), (51.0, 52.55, 'dhamaka.'),
        (53.5, 55.8, 'Blast ne ventilation fan bhi tod diya.'),
        (56.0, 58.5, 'Tunnel zehreeli carbon monoxide se bhar gayi,'), (58.7, 60.9, 'aur rescue teams aage nahi badh paayi.'),
        (61.1, 65.2, 'NDRF, Army, Australia ke expert… sab lage hain.'),
        (65.5, 68.9, 'Company ke ek director aur ek employee arrest ho chuke hain.'),
        (69.1, 71.6, 'Par 40 miners abhi bhi laapata hain.'),
        (71.8, 75.6, 'Sawaal yeh hai… warning ke baad bhi unhe andar bheja kisne?'), (75.8, 77.8, 'Comment mein batao.')]
if VO:
    CAPS = [(TW(a), TW(b), x) for a, b, x in CAPS]
if 'caps' in ARGS:
    CAPS = eval(open(ARGS['caps']).read())
CAP_EVENTS = []
for t0, t1, text in CAPS:
    cs = chunks(text); tot = sum(len(w_) + 2 for c in cs for w_ in c); t = t0
    for c in cs:
        dur = (t1 - t0) * sum(len(w_) + 2 for w_ in c) / tot
        wt = []; tt = t
        for w_ in c:
            wt.append(tt); tt += dur * (len(w_) + 2) / sum(len(x) + 2 for x in c)
        CAP_EVENTS.append((t, t + dur, c, wt)); t += dur
exec('def caption_at(t):' + open('/home/user/projectks/v2/scripts/v2_compose.py').read().split('def caption_at(t):')[1].split('# ------------------------------------------------------------------ info cards')[0])


def pill(t, size=28, bg=(0, 0, 0, 175), fg=(242, 242, 242)):
    f = font('Inter-SemiBold.otf', size)
    w = int(f.getlength(t)) + 40; h = int(size * 1.85)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg)
    d.text((w / 2, h / 2), t, font=f, fill=fg, anchor='mm')
    return im


def with_emoji(im, ch, h=None, left=False):
    e = emoji_img(ch, h or int(im.size[1] * 0.62))
    out = Image.new('RGBA', (im.size[0] + e.size[0] + 10, max(im.size[1], e.size[1])), (0, 0, 0, 0))
    if left:
        out.alpha_composite(e, (0, (out.size[1] - e.size[1]) // 2)); out.alpha_composite(im, (e.size[0] + 10, (out.size[1] - im.size[1]) // 2))
    else:
        out.alpha_composite(im, (0, (out.size[1] - im.size[1]) // 2)); out.alpha_composite(e, (im.size[0] + 4, (out.size[1] - e.size[1]) // 2))
    return out


def title_bar(text, bg=(200, 20, 30), size=56, fg=(255, 255, 255)):
    f = font('InterDisplay-Black.otf', size)
    w = int(f.getlength(text)) + 60; h = int(size * 1.65)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=bg + (235,))
    d.text((w / 2, h / 2), text, font=f, fill=fg, anchor='mm')
    return im


def stamp(text, col, size=150, rot=-8):
    f = font('InterDisplay-Black.otf', size)
    w = int(f.getlength(text)) + 80; h = int(size * 1.5)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 7, h - 7), radius=24, outline=col + (255,), width=12, fill=(0, 0, 0, 120))
    d.text((w / 2, h / 2), text, font=f, fill=col + (255,), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 255))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)


def stack(*ims, gap=-6):
    w = max(i.size[0] for i in ims); h = sum(i.size[1] for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for i in ims:
        out.alpha_composite(i, ((w - i.size[0]) // 2, y)); y += i.size[1] + gap
    return out


def small(t, size=30, col=GREY):
    return text_img([(t, col)], size, fname='InterDisplay-Bold.otf', stroke=4, pad=(10, 4))


PREV = text_img([('PREVIEW', (255, 90, 80)), (' • SFX only, VO pending', WHITE)], 30, stroke=0, pad=(16, 8), bg=(0, 0, 0, 170))
LABEL = pill('3D representation  •  reports ke mutabik (16–17 Dec 2026)')
Y0 = SAFE_TOP + 40


# ---------- hook warning letter (flies in, lands, stamp)
def warn_letter():
    w, h = 520, 330
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=(246, 241, 228, 255), outline=(200, 30, 30, 255), width=10)
    d.text((w / 2, 72), 'WARNING', font=font('InterDisplay-Black.otf', 86), fill=(200, 25, 25), anchor='mm')
    d.text((w / 2, 150), '11 DEC', font=font('InterDisplay-Black.otf', 58), fill=(30, 30, 30), anchor='mm')
    for k in range(4):
        d.line((60, 205 + k * 28, w - 60 - (k % 2) * 80, 205 + k * 28), fill=(150, 150, 150), width=6)
    e = emoji_img('⚠️', 64); im.alpha_composite(e, (24, 30))
    return im


LETTER = warn_letter()
HOOK = stack(title_bar('WARNING MILI THI…', size=66), with_emoji(text_img([('PHIR BHI NEECHE BHEJA', YEL)], 62, stroke=9, pad=(10, 6)), '😨'), gap=8)
DEPTH_HEAD = pill('ZAMEEN KE NEECHE', 34, bg=(0, 0, 0, 190))
DEATH_SUB = text_img([('LOGON KI MAUT', WHITE)], 54, stroke=8, pad=(10, 4))
DEATH_NOTE = small('(ab tak • reports ke mutabik)')
CAL_SEP = None
INFO = [
    (0.0, 2.45, HOOK, Y0 - 10),
    (8.45, 10.95, with_emoji(card([('CHINAKURI ', YEL), ('MINE', WHITE)], 'Asansol • West Bengal', s1=70, s2=42), '⛏️'), Y0),
    (14.6, 18.95, card([('175+ ', RD), ('MINERS', WHITE)], 'isi mine ke 1958 blast mein mare the', s1=84, s2=38), Y0 + 230),
    (19.1, 21.1, with_emoji(text_img([('BLAST KYUN HOTA HAI?', YEL)], 70, stroke=9, pad=(10, 6)), '🤔'), Y0),
    (21.2, 25.95, card([('VILLAIN: ', RD), ('METHANE (CH₄)', WHITE)], 'karodon saal se coal ke andar band', s1=62, s2=40), Y0),
    (33.75, 35.95, with_emoji(card([('5% CH₄ ', ORG), ('+ 1 CHINGAARI', WHITE)], '= DHAMAKA', s1=60, s2=56, c2=RD), '💥'), Y0),
    (36.05, 42.95, title_bar('12 DEC • RAAT', bg=(25, 70, 170), size=52), Y0),
    (39.3, 42.95, card([('“Gas badh rahi hai,', WHITE)], [('blasting mat karo.”', YEL)], s1=56, s2=56), Y0 + 130),
    (39.3, 42.95, small('— worker ki warning (reports ke mutabik)'), Y0 + 330),
    (43.05, 47.95, title_bar('11 DEC • UNION KA LETTER', bg=(25, 70, 170), size=48), Y0),
    (44.0, 47.95, card([('SAFETY INSPECTION ', WHITE), ('MAANGI', YEL)], 'par blast phir bhi hua', s1=52, s2=40), Y0 + 120),
    (43.05, 47.95, small('(letter: representation)'), int(H * 0.62)),
    (48.05, 51.0, title_bar('13 DEC • SHAAM 7 BAJE', bg=(200, 20, 30), size=54), Y0),
    (53.5, 56.15, with_emoji(card([('VENTILATION FAN ', WHITE), ('TOOT GAYA', RD)], 'taazi hawa andar jaana band', s1=54, s2=40), '🌀'), Y0),
    (56.25, 58.55, card([('CARBON MONOXIDE (CO)', RD)], 'zehreeli • na rang, na smell', s1=58, s2=40), Y0),
    (58.65, 60.95, with_emoji(card([('RESCUE ', WHITE), ('RUK GAYA', RD)], 'CO ki wajah se aage nahi badh paaye', s1=62, s2=38), '🚫'), Y0),
    (61.05, 65.35, card([('NDRF • ARMY', YEL)], 'Australia ke experts bhi', s1=70, s2=42), Y0),
    (65.45, 68.95, with_emoji(card([('2 ARREST', RD)], 'company director + 1 employee', s1=84, s2=40), '🚔'), Y0),
    (65.45, 68.95, small('(reports ke mutabik • 3D representation, real logon jaisa nahi)', 26), int(H * 0.60)),
]
STAMPS = [(51.0, 52.6, stamp('DHAMAKA', ORG, 150, -6), 0.42)]
SHOT_ZOOM = dict(K1A=1.03, K2=1.03, K4=1.04, K6B=1.06, K12=1.04)
HITS = [0.55, 6.05, 11.05, 14.6, 33.75, 51.0, 69.05]
DANGER = (49.5, 61.0)
if VO:
    INFO = [(TW(a), TW(b)) + tuple(r) for a, b, *r in INFO]
    STAMPS = [(TW(a), TW(b)) + tuple(r) for a, b, *r in STAMPS]
    HITS = [TW(h) for h in HITS]; DANGER = (TW(DANGER[0]), TW(DANGER[1]))
XRAY_TAG = pill('X-RAY VIEW: methane (asli mein dikhti nahi)', 34, bg=(60, 150, 255, 225), fg=(0, 0, 0))
CO_TAG = pill('X-RAY VIEW: carbon monoxide', 34, bg=(255, 90, 60, 225), fg=(0, 0, 0))
EYE = with_emoji(text_img([('NA RANG', WHITE)], 72, stroke=9, pad=(10, 6)), '👁️', left=True)
NOSE = with_emoji(text_img([('NA SMELL', WHITE)], 72, stroke=9, pad=(10, 6)), '👃', left=True)
XMARK = emoji_img('❌', 80)


# ---------- CH4 gauge (K6A): 1% -> 3% -> 5%
def gauge(lt, dur):
    u = min(1, lt / (dur * 0.85))
    v = 1 + 4.0 * (u ** 1.1)
    col = GRN if v < 2.5 else (ORG if v < 4.4 else RD)
    im = Image.new('RGBA', (W - 160, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=28, fill=(6, 8, 10, 215), outline=col + (255,), width=5)
    d.text((40, 60), 'HAWA MEIN METHANE', font=font('InterDisplay-Black.otf', 40), fill=(230, 230, 230), anchor='lm')
    d.text((im.size[0] - 40, 150), '%.1f%%' % v, font=font('InterDisplay-Black.otf', 120), fill=col, anchor='rm')
    x0, x1, y = 40, im.size[0] - 40, 260
    d.rounded_rectangle((x0, y - 16, x1, y + 16), radius=16, fill=(50, 50, 55))
    xm = x0 + (x1 - x0) * (v / 6.0)
    d.rounded_rectangle((x0, y - 16, xm, y + 16), radius=16, fill=col)
    x5 = x0 + (x1 - x0) * (5 / 6.0)
    d.line((x5, y - 34, x5, y + 34), fill=(255, 255, 255), width=5)
    d.text((x5, y - 50), '5% = KHATRA', font=font('InterDisplay-Black.otf', 28), fill=(255, 255, 255), anchor='mm')
    if v >= 4.4 and int(lt * 6) % 2 == 0:
        d.rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=28, outline=RD + (255,), width=12)
    return im


# ---------- calendar flip to 1958 (K3)
def calendar(year):
    im = Image.new('RGBA', (420, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 419, 329), radius=22, fill=(240, 232, 210, 255))
    d.rounded_rectangle((0, 0, 419, 90), radius=22, fill=(170, 30, 30, 255)); d.rectangle((0, 60, 419, 90), fill=(170, 30, 30, 255))
    d.text((210, 46), 'SAAL', font=font('InterDisplay-Black.otf', 44), fill=(255, 255, 255), anchor='mm')
    d.text((210, 210), str(year), font=font('InterDisplay-Black.otf', 150), fill=(30, 25, 20), anchor='mm')
    for x in (100, 320):
        d.ellipse((x - 14, -10, x + 14, 18), fill=(60, 60, 60))
    return im


CALS = {y: calendar(y) for y in (2026, 2010, 1990, 1975, 1958)}


# ---------- end card
END1 = stack(text_img([('40', RD)], 220, stroke=12, pad=(10, 0)), text_img([('ABHI BHI LAAPATA', WHITE)], 78, stroke=10, pad=(10, 4)), gap=-24)
END2 = card([('WARNING KE BAAD BHI', WHITE)], [('ANDAR KISNE BHEJA?', YEL)], s1=58, s2=66)
END3 = with_emoji(title_bar('COMMENT MEIN BATAO', bg=(200, 20, 30), size=58), '👇')

# ---------- India map (MAP)
IND = Image.open(R + '/renders/2d/india.png'); WB = Image.open(R + '/renders/2d/wb.png')
ASN = (686.8, 557.9)


def map_frame(lt, dur):
    u = min(1, lt / (dur * 0.75)); e_ = u * u * (3 - 2 * u)
    zoom = 1.0 + 2.0 * e_
    bg = Image.new('RGBA', (W, H), (6, 8, 12, 255))
    lay = Image.new('RGBA', IND.size, (0, 0, 0, 0)); lay.alpha_composite(IND)
    k = min(1, lt / 0.6)
    wb = WB.copy(); wb.putalpha(wb.getchannel('A').point(lambda v: int(v * k)))
    lay.alpha_composite(wb)
    cx = IND.size[0] / 2 + (ASN[0] - IND.size[0] / 2) * e_; cy = IND.size[1] / 2 + (ASN[1] - IND.size[1] / 2) * e_
    sz = (int(IND.size[0] * zoom), int(IND.size[1] * zoom))
    big = lay.resize(sz, Image.LANCZOS)
    ox = int(W / 2 - cx * zoom); oy = int(H * 0.46 - cy * zoom)
    bg.alpha_composite(big, (ox, oy)) if ox >= 0 and oy >= 0 else bg.paste(big, (ox, oy), big)
    d = ImageDraw.Draw(bg)
    px, py = W / 2 + (ASN[0] - cx) * zoom, H * 0.46 + (ASN[1] - cy) * zoom
    if lt > 0.7:
        p = min(1, (lt - 0.7) / 0.25)
        r = 16 + 40 * ((lt * 1.2) % 1)
        d.ellipse((px - r, py - r, px + r, py + r), outline=(255, 80, 60, int(255 * (1 - ((lt * 1.2) % 1)))), width=5)
        pin = emoji_img('📍', 90); bg.alpha_composite(pin, (int(px - pin.size[0] / 2), int(py - pin.size[1] - 6 + 30 * (1 - p))))
        lab = text_img([('ASANSOL', YEL)], 64, stroke=9, pad=(10, 4))
        lab.putalpha(lab.getchannel('A').point(lambda v: int(v * p)))
        bg.alpha_composite(lab, (int(px - lab.size[0] / 2), int(py + 20)))
    t1 = text_img([('WEST BENGAL', ORG)], 56, stroke=8, pad=(10, 4))
    bg.alpha_composite(t1, ((W - t1.size[0]) // 2, int(H * 0.17)))
    return bg


# ---------- counters
def counter_img(v, col=RD, size=200):
    return text_img([(str(v), col)], size, stroke=12, pad=(10, 0))


def shot_at(gf):
    t = gf / FPS
    for nm, a, b, d, f0, mode, *_ in EDL:
        if a <= t < b or nm == EDL[-1][0]:
            return nm, d, f0, mode, gf - int(round(a * FPS)), t - a, b - a


def nframes(d):
    return len([x for x in os.listdir(FR + d) if x.endswith('.jpg')]) if os.path.isdir(FR + d) else 0


def src_frame(d, sf, lt, dur, mode):
    if os.path.exists(FR + d + '/%04d.jpg' % sf):
        return load(FR + d, sf)
    if DRAFT and os.path.isdir(FR + 'probe_' + d):
        pr = sorted(x for x in os.listdir(FR + 'probe_' + d) if x.endswith('.jpg'))
        if pr:
            k_ = len(pr) - 1 if mode in ('freeze', 'white') else min(len(pr) - 1, int(len(pr) * min(0.999, lt / dur)))
            return Image.open(FR + 'probe_' + d + '/' + pr[k_]).convert('RGB').resize((648, 1152), Image.BICUBIC)
    n = nframes(d)
    if n:
        return load(FR + d, min(n, sf))
    return Image.new('RGB', (648, 1152), (5, 6, 8))


def sepia(a, k):
    l = a[..., :1] * 0.3 + a[..., 1:2] * 0.59 + a[..., 2:3] * 0.11
    s = np.concatenate([l * 1.08, l * 0.9, l * 0.66], -1)
    return a * (1 - k) + s * k


_rng = np.random.default_rng(3)
GRAIN = [(_rng.standard_normal((H // 2, W // 2, 1)) * 10).astype(np.float32) for _ in range(6)]


def frame_at(gf):
    t = gf / FPS
    nm, d, f0, mode, lf, lt, dur = shot_at(gf)
    hit = min([t - h for h in HITS if 0 <= t - h < 0.5], default=None)
    if mode == 'map':
        img = map_frame(lt, dur)
        a = np.asarray(img.convert('RGB')).astype(np.float32) * vignette()
    elif mode == 'white':
        k = lt / dur
        a = np.full((H, W, 3), 255.0 * max(0.0, 1 - k / 0.35), np.float32)
    else:
        blend = None
        if mode == 'fit':
            sp = speed(nm); fs_ = f0 + lf * sp; sf = int(fs_); fr_ = fs_ - sf
            nmax = NSRC_[d]
            if sf >= nmax:
                sf = nmax; fr_ = 0
            if fr_ > 0.05:
                blend = (sf + 1, fr_)
        elif mode == 'hold':
            sf = min(NSRC_[d], f0 + lf)
        else:
            sf = f0
        src = src_frame(d, sf, lt, dur, mode)
        if blend is not None and os.path.exists(FR + d + '/%04d.jpg' % blend[0]) and os.path.exists(FR + d + '/%04d.jpg' % sf):
            src = Image.blend(src, load(FR + d, blend[0]), blend[1])
        zm = 1.02 * SHOT_ZOOM.get(nm, 1.0)
        if nm == 'K12':
            zm *= 1.0 + 0.10 * lt / dur
        if hit is not None:
            zm *= 1.0 + 0.07 * math.exp(-hit / 0.12)
        dx = 6 * math.sin(t * 0.9 + 1.3) + 2.5 * math.sin(t * 2.3 + 0.4)
        dy = 4 * math.sin(t * 0.7 + 2.1) + 2 * math.sin(t * 1.9 + 1.0)
        if hit is not None:
            k = 22 * math.exp(-hit / 0.15)
            dx += k * math.sin(gf * 2.7); dy += k * math.cos(gf * 3.3)
        if nm == 'K9B' and t > t_of('K9B', 50):
            k = 14 * min(1, (t - t_of('K9B', 50)) / 0.4)
            dx += k * math.sin(gf * 2.1); dy += k * math.cos(gf * 2.9)
        a = base_grade(src, gf, zoom=zm, dx=dx, dy=dy)
        if nm == 'K3':
            a = sepia(a, 0.85) * (0.92 + 0.08 * math.sin(gf * 1.7) * math.sin(gf * 0.37))
            g = GRAIN[gf % 6]; a = a + np.repeat(np.repeat(g, 2, 0), 2, 1)
        if nm == 'K8':
            a = desat(a, 0.25)
        if nm == 'K9B' and t > EN['K9B'] - 0.35:
            k = (t - (EN['K9B'] - 0.35)) / 0.35
            a = a * (1 - k) + 255 * k
    if DANGER[0] <= t < DANGER[1] and mode != 'white':
        p = 0.5 + 0.5 * math.sin((t - DANGER[0]) * 2 * math.pi * 1.1)
        a = a * (1 - RADIAL * 0.3) + RADIAL * np.array([255, 60, 10], np.float32) * (0.08 + 0.12 * p)
    if hit is not None and hit < 0.08:
        a = a * 0.45 + 255 * 0.55
    if gf >= TOTAL - 8:
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(src_frame('K1A', 1, 0, 1, ''), 0, zoom=1.02 * SHOT_ZOOM['K1A']) * k
    img = to_img(a)
    # ---- per-shot overlays
    if nm == 'K1A':
        u = min(1, t / 0.55); e_ = 1 - (1 - u) ** 3
        L = LETTER.rotate(25 * (1 - e_) - 6, resample=Image.BICUBIC, expand=True)
        sc = 0.6 + 0.4 * e_; L = L.resize((int(L.size[0] * sc), int(L.size[1] * sc)), Image.LANCZOS)
        x = int(W / 2 - L.size[0] / 2 + 700 * (1 - e_)); y = int(H * 0.40 - L.size[1] / 2)
        img.alpha_composite(L, (x, y))
    if nm == 'K1B':
        u = min(1, lt / (dur * 0.92)); dep = int(round(340 * u ** 1.9))
        c_ = text_img([('%d m' % dep, YEL if dep < 340 else RD)], 170, stroke=12, pad=(10, 0))
        img.alpha_composite(DEPTH_HEAD, ((W - DEPTH_HEAD.size[0]) // 2, int(H * 0.36)))
        img.alpha_composite(c_, ((W - c_.size[0]) // 2, int(H * 0.36) + 80))
    if nm == 'MAP':
        u = min(1, lt / 1.2); v = int(round(18 * (1 - (1 - u) ** 2)))
        c_ = counter_img(v, RD, 190)
        box = stack(c_, DEATH_SUB, DEATH_NOTE, gap=-10)
        img.alpha_composite(box, ((W - box.size[0]) // 2, int(H * 0.47)))
    if nm == 'K3':
        seq = [2026, 2010, 1990, 1975, 1958]
        i = min(len(seq) - 1, int(lt / 0.22))
        cal = CALS[seq[i]]
        sc = 1.0 + (0.12 * math.exp(-(lt - 0.88) / 0.1) if lt > 0.88 and i == 4 else 0)
        cal2 = cal.resize((int(cal.size[0] * sc), int(cal.size[1] * sc)), Image.LANCZOS)
        if t >= TW(14.35):          # shrink + slide up so the 175+ MINERS card below never overlaps
            k = min(1.0, (t - TW(14.35)) / 0.25); s2_ = 1.0 - 0.38 * k
            cal2 = cal.resize((int(cal.size[0] * s2_), int(cal.size[1] * s2_)), Image.LANCZOS)
            img.alpha_composite(cal2, ((W - cal2.size[0]) // 2, Y0 - int(10 * k)))
        else:
            img.alpha_composite(cal2, ((W - cal2.size[0]) // 2, Y0))
    if nm == 'K5':
        img.alpha_composite(XRAY_TAG, ((W - XRAY_TAG.size[0]) // 2, int(H * 0.60)))
        for k_, (im_, t0_) in enumerate(((EYE, TW(26.1)), (NOSE, TW(26.8)))):
            if t >= t0_:
                y = Y0 + k_ * 120; x = (W - im_.size[0]) // 2
                img.alpha_composite(im_, (x, y))
                if t >= t0_ + 0.25:
                    img.alpha_composite(XMARK, (x + 2, y + (im_.size[1] - XMARK.size[1]) // 2))
    if nm == 'K6B':
        img.alpha_composite(XRAY_TAG, ((W - XRAY_TAG.size[0]) // 2, int(H * 0.60)))
    if nm == 'K6A':
        gi = gauge(lt, dur); img.alpha_composite(gi, ((W - gi.size[0]) // 2, Y0))
    if nm == 'K9A':
        pass
    if nm in ('K10B', 'K10C'):
        img.alpha_composite(CO_TAG, ((W - CO_TAG.size[0]) // 2, int(H * 0.60)))
    if nm == 'K12':
        k = min(1, max(0, (t - TW(69.05)) / 0.3))
        e1 = END1.copy(); e1.putalpha(e1.getchannel('A').point(lambda v: int(v * k)))
        img.alpha_composite(e1, ((W - e1.size[0]) // 2, Y0 - 20))
        if t >= TW(71.8):
            k = min(1, (t - TW(71.8)) / 0.3)
            e2 = END2.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * k)))
            img.alpha_composite(e2, ((W - e2.size[0]) // 2, int(H * 0.47)))
        if t >= TW(75.8):
            sc = 1.0 + 0.06 * math.sin((t - TW(75.8)) * 7)
            e3 = END3.resize((int(END3.size[0] * sc), int(END3.size[1] * sc)), Image.LANCZOS)
            img.alpha_composite(e3, ((W - e3.size[0]) // 2, int(H * 0.60)))
    for t0, t1, im, y in INFO:
        if t0 <= t < t1:
            k = min(1, (t - t0) / 0.15, (t1 - t) / 0.15)
            sc = 0.85 + 0.15 * min(1, (t - t0) / 0.15)
            im2 = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS) if sc < 1 else im.copy()
            if im2.size[0] > W - 60:
                im2 = im2.resize((W - 60, int(im2.size[1] * (W - 60) / im2.size[0])), Image.LANCZOS)
            im2.putalpha(im2.getchannel('A').point(lambda v: int(v * k)))
            img.alpha_composite(im2, ((W - im2.size[0]) // 2, y))
    for t0, t1, im, yf in STAMPS:
        if t0 <= t < t1:
            u = min(1, (t - t0) / 0.18); sc = 1.6 - 0.6 * u
            im2 = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS)
            im2.putalpha(im2.getchannel('A').point(lambda v: int(v * min(1, u * 1.5))))
            img.alpha_composite(im2, ((W - im2.size[0]) // 2, int(H * yf) - im2.size[1] // 2))
    if mode != 'white':
        cap = caption_at(t)
        if cap is not None:
            img.alpha_composite(cap, ((W - cap.size[0]) // 2, int(H * 0.70)))
    img.alpha_composite(LABEL, ((W - LABEL.size[0]) // 2, H - 150))
    if DRAFT:
        img.alpha_composite(PREV, (30, SAFE_TOP - PREV.size[1] - 24))
    img.alpha_composite(WMBG, (W - WMBG.size[0] - 30, SAFE_TOP - WMBG.size[1] - 24))
    return img.convert('RGB')


def danger_vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    return np.clip((r - 0.55) / 0.9, 0, 1)[..., None].astype(np.float32)


RADIAL = danger_vignette()


def main():
    if 'stills' in ARGS:
        os.makedirs(R + '/qc/stills', exist_ok=True)
        for s_ in ARGS['stills'].split(','):
            frame_at(min(TOTAL - 1, int(float(s_) * FPS))).save(R + '/qc/stills/t%05.2f.jpg' % float(s_), quality=88)
        return
    t_to = float(ARGS.get('to', TOTAL / FPS)); f1 = min(TOTAL, int(round(t_to * FPS)))
    out = ARGS.get('out', R + '/renders/coal_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
