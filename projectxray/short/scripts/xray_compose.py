"""3dhub 'Airport X-ray ka secret test (TIP)' compositor: rendered shots -> graded 1080x1920 -> H.264.
Fast cuts, punch-zoom + shake on every hit, RGB-split glitch beats, hook titles, TIP card, TEST/MISS stamps,
US-2024 stat counters, 100-tile prevalence grid, end card. Word-pop captions (no progress bar). Loops to frame 1.
Usage: python3 xray_compose.py [draft] [to=s] [out=path] [stills=t1,t2]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts'); sys.path.insert(0, '/home/user/projectxray/short/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from xray_edl import EDL, speed, NSRC as NSRC_, t_of, ST, EN, W as TW, VO
R = '/home/user/projectxray/short'; FR = '/home/user/projectxray/short/renders/sr/'   # real in-between frames, sharpened to 1080x1920
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (70, 235, 120); RD = (255, 60, 52); ORG = (255, 150, 40); CYAN = (110, 210, 255); GREY = (185, 185, 185)
TOTAL = int(round(EDL[-1][2] * FPS))
CAPS = [(0.05, 1.90, 'Bag mein GUN dikhi… par gun thi hi nahi!'),
        (1.95, 2.95, 'Kyun?'),
        (3.05, 4.75, 'Glitch nahi… machine ne jaan-boojh kar dikhayi!'),
        (4.85, 7.95, 'Machine ke paas gun, chaaku, bomb ki hazaaron NAKLI photos hain…'),
        (8.05, 10.0, '…jo woh asli bag ki X-ray pe chipka deti hai.'),
        (10.1, 12.4, 'Ise kehte hain TIP — officer ka SECRET test!'),
        (12.5, 14.9, 'Pakad liya? Test pass.'),
        (15.0, 16.9, 'Miss kiya? Sab record ho jaata hai!'),
        (17.0, 18.2, 'Par itna drama kyun?'),
        (18.4, 22.2, 'Kyunki America mein lagbhag 1 lakh 35 hazaar passengers pe sirf 1 gun milti hai.'),
        (22.3, 24.0, 'Aur itni rare cheez dimaag miss kar deta hai.'),
        (24.1, 26.1, 'Isliye asli gun se pehle… nakli gun aati hai.'),
        (26.2, 27.9, 'Toh kya pata… kal tumhare hi…')]
if VO:
    CAPS = [(TW(a), TW(b), x) for a, b, x in CAPS]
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


def stamp(text, col, size=130, rot=-8):
    f = font('InterDisplay-Black.otf', size)
    w = int(f.getlength(text)) + 80; h = int(size * 1.5)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 7, h - 7), radius=24, outline=col + (255,), width=12, fill=(0, 0, 0, 130))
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


def big(parts, size=96, stroke=10):
    return text_img(parts, size, stroke=stroke, pad=(10, 4))


PREV = text_img([('PREVIEW', (255, 90, 80)), (' • SFX only, VO pending', WHITE)], 30, stroke=0, pad=(16, 8), bg=(0, 0, 0, 170))
LABEL = pill('3D representation  •  illustrative')
Y0 = SAFE_TOP + 40

# ---------- overlays
HOOK1 = stack(with_emoji(big([('BAG MEIN ', WHITE), ('GUN?!', RD)], 104), '😳'), gap=0)
HOOK2 = stack(big([('PAR GUN THI HI ', WHITE)], 76), big([('NAHI!', YEL)], 120), gap=-18)
GLITCH = stack(big([('GLITCH ', WHITE), ('NAHI', RD)], 84), big([('JAAN-BOOJH KAR', YEL)], 76), gap=-10)
FAKE = card([('HAZAARON ', YEL), ('NAKLI PHOTOS', WHITE)], 'gun  •  chaaku  •  bomb  •  grenade', s1=62, s2=42)
TIP1 = big([('T', YEL), ('.', WHITE), ('I', YEL), ('.', WHITE), ('P', YEL)], 210, stroke=12)
TIP2 = card([('THREAT IMAGE PROJECTION', WHITE)], 'asli bag + nakli khatra', s1=50, s2=40)
TEST = stamp('TEST ✓', GRN, 140, -7)
SAFE = with_emoji(big([('BAG SAFE', GRN)], 80), '✅')
MISS = stamp('MISS ✗', RD, 140, 7)
REC = card([('SAB RECORD HOTA HAI', WHITE)], 'har hit • har miss', s1=54, s2=40)
TRAIN = with_emoji(title_bar('BAAR BAAR MISS = DOBARA TRAINING', bg=(25, 70, 170), size=46), '📚')
WHY = with_emoji(big([('PAR YEH DRAMA ', WHITE), ('KYUN?', YEL)], 80), '🤔')
USA = pill('USA  •  2024  •  TSA data', 34, bg=(25, 70, 170, 230))
PAX_SUB = text_img([('PASSENGERS', WHITE)], 56, stroke=8, pad=(10, 4))
GUN_SUB = text_img([('GUNS PAKDI GAYI', WHITE)], 56, stroke=8, pad=(10, 4))
ONE_IN = stack(big([('1 ', RD), ('in', WHITE)], 110), big([('1,35,000', YEL)], 150, stroke=12), gap=-24)
RARE = with_emoji(big([('RARE = ', WHITE), ('MISS', RD)], 96), '😴')
STUDY = small('(ek study • Wolfe et al., Nature 2005)', 28)
ALERT = card([('NAKLI GUN ', YEL), ('→ OFFICER ALERT', WHITE)], 'roz ki practice', s1=54, s2=40)
REAL = stamp('ASLI GUN 🚨'.replace(' 🚨', ''), RD, 150, -5)
TESTQ = card([('AGLI BAAR…', WHITE)], [('yeh TEST bhi ho sakta hai', YEL)], s1=60, s2=48)
END1 = stack(big([('FOLLOW', WHITE)], 120), big([('3dhub', YEL)], 150, stroke=12), gap=-24)
END2 = with_emoji(title_bar('aur kya jaanna hai? COMMENT karo', bg=(200, 20, 30), size=44), '👇')

HOOK1 = stack(with_emoji(big([('BAG MEIN ', WHITE), ('GUN?!', RD)], 104), '😳'), big([('PAR THI HI ', WHITE), ('NAHI!', YEL)], 84), gap=-6)
KYUN = big([('KYUN?', YEL)], 200, stroke=14)
SECRET = card([('OFFICER KA ', WHITE), ('SECRET TEST', YEL)], 'Threat Image Projection', s1=56, s2=40)
QUIZ = card([('TUMHE PATA THA?', WHITE)], [('YES ya NO', YEL)], s1=64, s2=60)
INFO = [(0.0, 1.95, HOOK1, Y0), (1.95, 3.00, KYUN, Y0 - 20), (3.05, 4.80, GLITCH, Y0),
        (4.90, 7.95, FAKE, Y0), (13.75, 15.00, SAFE, int(H * 0.555)), (15.3, 17.00, REC, int(H * 0.555)),
        (17.05, 18.25, WHY, Y0), (22.35, 24.05, RARE, Y0), (26.25, 27.75, QUIZ, Y0)]
STAMPS = [(13.6, 15.00, TEST, 0.30), (15.0, 17.00, MISS, 0.30), (t_of('X21', 52), 26.20, REAL, 0.30)]
HITS = [0.0, t_of('X2', 12), 1.95, 3.0, 4.8, 8.0, 10.1, t_of('X11', 40), 13.6, 15.0, 17.0, 18.3, 20.6, t_of('X21', 52)]
GLITCHES = [(3.0, 0.30), (3.8, 0.15), (8.0, 0.2), (10.1, 0.25)]
ALARM = [(t_of('X2', 12), 3.0), (t_of('X21', 52), 26.2)]
if VO:
    INFO = [(TW(a), TW(b)) + tuple(r) for a, b, *r in INFO]
    STAMPS = [(TW(a), TW(b)) + tuple(r) for a, b, *r in STAMPS]
    HITS = [TW(h) for h in HITS]; GLITCHES = [(TW(a), d) for a, d in GLITCHES]; ALARM = [(TW(a), TW(b)) for a, b in ALARM]
SHOT_ZOOM = dict(X4=1.04, X15=1.03)


def fade(im, k):
    im2 = im.copy(); im2.putalpha(im2.getchannel('A').point(lambda v: int(v * k))); return im2


def counter_img(v, col, size=170):
    return text_img([(v, col)], size, stroke=12, pad=(10, 0))


def fmt_in(n):
    """Indian digit grouping: 678 / 6,678 / 1,35,000 / 90,00,00,000"""
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head:
        parts.insert(0, head)
    return ','.join(parts + [tail])


# ---------- 100-tile prevalence grid
def grid_frame(lt, dur):
    im = Image.new('RGBA', (W - 140, W - 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = 10; cs = (im.size[0] - 40) / n
    scan = int(lt / (dur * 0.55) * 100)
    for i in range(100):
        r, c = divmod(i, n); x0 = 20 + c * cs; y0 = 20 + r * cs
        hot = (i == 57)
        col = (230, 60, 50, 255) if hot else (70, 160, 230, 235)
        if i <= scan:
            col = (col[0], col[1], col[2], 255) if hot else (120, 210, 255, 255)
        k = 1.0 if i <= int(lt / 0.5 * 100) else 0.0
        if k:
            d.rounded_rectangle((x0 + 5, y0 + 5, x0 + cs - 5, y0 + cs - 5), radius=10, fill=col)
    if lt > dur * 0.62:      # the one we missed
        r, c = divmod(57, n); x0 = 20 + c * cs; y0 = 20 + r * cs
        p = 0.5 + 0.5 * math.sin(lt * 14)
        d.rounded_rectangle((x0 - 4, y0 - 4, x0 + cs + 4, y0 + cs + 4), radius=14, outline=(255, 255, 255, int(255 * p)), width=8)
    return im


GRID_H1 = stack(big([('100 ', YEL), ('mein ', WHITE), ('1', RD)], 100), gap=0)
GRID_H2 = with_emoji(big([('~30% ', RD), ('MISS', WHITE)], 110), '❌')


def shot_at(gf):
    t = gf / FPS
    for nm, a, b, d, f0, mode, *_ in EDL:
        if a <= t < b or nm == EDL[-1][0]:
            return nm, d, f0, mode, gf - int(round(a * FPS)), t - a, b - a


def nframes(d):
    return len([x for x in os.listdir(FR + d) if x.endswith('.jpg')]) if os.path.isdir(FR + d) else 0


def src_frame(d, sf, lt, dur, mode):
    if os.path.exists(FR + d + '/%04d.jpg' % sf):
        return Image.open(FR + d + '/%04d.jpg' % sf).convert('RGB')
    if DRAFT and os.path.isdir(FR + 'probe_' + d):
        pr = sorted(x for x in os.listdir(FR + 'probe_' + d) if x.endswith('.jpg'))
        if pr:
            k_ = min(len(pr) - 1, int(len(pr) * min(0.999, lt / dur)))
            return Image.open(FR + 'probe_' + d + '/' + pr[k_]).convert('RGB').resize((648, 1152), Image.BICUBIC)
    have = sorted(int(x[:4]) for x in os.listdir(FR + d) if x.endswith('.jpg')) if os.path.isdir(FR + d) else []
    if have:
        nb = min(have, key=lambda v: abs(v - sf)); print('MISSING', d, sf, '->', nb, flush=True)
        return Image.open(FR + d + '/%04d.jpg' % nb).convert('RGB')
    return Image.new('RGB', (648, 1152), (5, 6, 8))


def rgb_split(a, k):
    s = int(18 * k)
    if s < 1:
        return a
    out = a.copy()
    out[:, s:, 0] = a[:, :-s, 0]; out[:, :-s, 2] = a[:, s:, 2]
    rows = np.random.default_rng(int(k * 1000)).integers(0, H - 40, 6)
    for r in rows:
        sh = int(60 * k * (1 if r % 2 else -1)); out[r:r + 30] = np.roll(out[r:r + 30], sh, axis=1)
    return out


def danger_vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    return np.clip((r - 0.55) / 0.9, 0, 1)[..., None].astype(np.float32)


RADIAL = danger_vignette()


def frame_at(gf):
    t = gf / FPS
    nm, d, f0, mode, lf, lt, dur = shot_at(gf)
    hit = min([t - h for h in HITS if 0 <= t - h < 0.5], default=None)
    sp = speed(nm); fs_ = f0 + lf * sp; sf = int(fs_); fr_ = fs_ - sf
    nmax = NSRC_[d]
    if sf >= nmax:
        sf = nmax; fr_ = 0
    src = src_frame(d, sf, lt, dur, mode)
    if fr_ > 0.05 and os.path.exists(FR + d + '/%04d.jpg' % (sf + 1)) and os.path.exists(FR + d + '/%04d.jpg' % sf):
        src = Image.blend(src, Image.open(FR + d + '/%04d.jpg' % (sf + 1)).convert('RGB'), fr_)
    zm = 1.02 * SHOT_ZOOM.get(nm, 1.0)
    if mode == 'card':
        zm *= 1.0 + 0.06 * lt / dur
    if hit is not None:
        zm *= 1.0 + 0.08 * math.exp(-hit / 0.12)
    dx = 6 * math.sin(t * 0.9 + 1.3) + 2.5 * math.sin(t * 2.3 + 0.4)
    dy = 4 * math.sin(t * 0.7 + 2.1) + 2 * math.sin(t * 1.9 + 1.0)
    if hit is not None:
        k = 24 * math.exp(-hit / 0.15)
        dx += k * math.sin(gf * 2.7); dy += k * math.cos(gf * 3.3)
    if mode == 'card':
        src = src.filter(ImageFilter.GaussianBlur(9))
    a = base_grade(src, gf, zoom=zm, dx=dx, dy=dy)
    if mode == 'card':
        a = a * 0.32
    for g0, gd in GLITCHES:
        if 0 <= t - g0 < gd:
            a = rgb_split(a, 1 - (t - g0) / gd)
    for a0, a1 in ALARM:
        if a0 <= t < a1:
            p = 1.0 if int((t - a0) * 5.5) % 2 == 0 else 0.0
            a = a * (1 - RADIAL * 0.35 * p) + RADIAL * np.array([255, 30, 20], np.float32) * 0.35 * p
    if hit is not None and hit < 0.06:
        a = a * 0.5 + 255 * 0.5
    if gf >= TOTAL - 8:
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(src_frame('X1', 1, 0, 1, ''), 0, zoom=1.02) * k
    img = to_img(a)
    # ---- per-shot overlays
    if nm == 'X10' and lt > 0.45:
        k = min(1, (lt - 0.45) / 0.2); sc = 1.5 - 0.5 * k
        t1 = TIP1.resize((int(TIP1.size[0] * sc), int(TIP1.size[1] * sc)), Image.LANCZOS)
        img.alpha_composite(fade(t1, k), ((W - t1.size[0]) // 2, Y0 - 10))
        if lt > 0.85:
            img.alpha_composite(fade(SECRET, min(1, (lt - 0.85) / 0.2)), ((W - SECRET.size[0]) // 2, Y0 + 250))
    if nm == 'X17':
        img.alpha_composite(USA, ((W - USA.size[0]) // 2, Y0))
        tp = t - ST['X17']
        u = min(1, tp / 0.9); pax = int(900_000_000 * (1 - (1 - u) ** 3))
        c1 = counter_img('~' + fmt_in(pax), YEL, 120)
        if tp < 2.3:
            img.alpha_composite(stack(c1, PAX_SUB, gap=-14), ((W - max(c1.size[0], PAX_SUB.size[0])) // 2, Y0 + 90))
        if tp >= 1.0 and tp < 2.3:
            u2 = min(1, (tp - 1.0) / 0.7); g = int(6678 * (1 - (1 - u2) ** 3))
            c2 = counter_img(fmt_in(g), RD, 170)
            b = stack(c2, GUN_SUB, gap=-14)
            img.alpha_composite(b, ((W - b.size[0]) // 2, Y0 + 330))
        if tp >= 2.3:
            k = min(1, (tp - 2.3) / 0.15); sc = 1.4 - 0.4 * k
            o = ONE_IN.resize((int(ONE_IN.size[0] * sc), int(ONE_IN.size[1] * sc)), Image.LANCZOS)
            img.alpha_composite(fade(o, k), ((W - o.size[0]) // 2, int(H * 0.30)))
            img.alpha_composite(small('(lagbhag • TSA 2024)', 28), ((W - small('(lagbhag • TSA 2024)', 28).size[0]) // 2, int(H * 0.30) + o.size[1]))
    if nm == 'GRID':
        img.alpha_composite(GRID_H1, ((W - GRID_H1.size[0]) // 2, Y0 - 10))
        gi = grid_frame(lt, dur); img.alpha_composite(gi, ((W - gi.size[0]) // 2, Y0 + 150))
        if lt > dur * 0.62:
            img.alpha_composite(fade(GRID_H2, min(1, (lt - dur * 0.62) / 0.15)), ((W - GRID_H2.size[0]) // 2, Y0 + 150 + gi.size[1] - 10))
        img.alpha_composite(STUDY, ((W - STUDY.size[0]) // 2, int(H * 0.79) - 60))
    if nm == 'END':
        k = min(1, lt / 0.25)
        img.alpha_composite(fade(END1, k), ((W - END1.size[0]) // 2, int(H * 0.30)))
        if lt > 0.6:
            sc = 1.0 + 0.05 * math.sin((lt - 0.6) * 7)
            e2 = END2.resize((int(END2.size[0] * sc), int(END2.size[1] * sc)), Image.LANCZOS)
            img.alpha_composite(e2, ((W - e2.size[0]) // 2, int(H * 0.52)))
    for t0, t1, im, y in INFO:
        if t0 <= t < t1:
            k = min(1, (t - t0) / 0.12, 1 if any(abs(t1 - c) < 0.02 for c in ST.values()) else (t1 - t) / 0.12)   # hold to the cut
            sc = 0.82 + 0.18 * min(1, (t - t0) / 0.12)
            im2 = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS) if sc < 1 else im.copy()
            if im2.size[0] > W - 60:
                im2 = im2.resize((W - 60, int(im2.size[1] * (W - 60) / im2.size[0])), Image.LANCZOS)
            img.alpha_composite(fade(im2, k), ((W - im2.size[0]) // 2, y))
    for t0, t1, im, yf in STAMPS:
        if t0 <= t < t1:
            u = min(1, (t - t0) / 0.16); sc = 1.7 - 0.7 * u
            im2 = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS)
            img.alpha_composite(fade(im2, min(1, u * 1.5)), ((W - im2.size[0]) // 2, int(H * yf) - im2.size[1] // 2))
    if nm not in ('GRID', 'END'):
        cap = caption_at(t)
        if cap is not None:
            img.alpha_composite(cap, ((W - cap.size[0]) // 2, int(H * 0.70)))
    img.alpha_composite(LABEL, ((W - LABEL.size[0]) // 2, H - 150))
    if DRAFT:
        img.alpha_composite(PREV, (30, SAFE_TOP - PREV.size[1] - 24))
    img.alpha_composite(WMBG, (W - WMBG.size[0] - 30, SAFE_TOP - WMBG.size[1] - 24))
    return img.convert('RGB')


def main():
    if 'stills' in ARGS:
        os.makedirs(R + '/qc/stills', exist_ok=True)
        for s_ in ARGS['stills'].split(','):
            frame_at(min(TOTAL - 1, int(float(s_) * FPS))).save(R + '/qc/stills/t%05.2f.jpg' % float(s_), quality=88)
        return
    t_to = float(ARGS.get('to', TOTAL / FPS)); f1 = min(TOTAL, int(round(t_to * FPS)))
    out = ARGS.get('out', R + '/renders/xray_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
