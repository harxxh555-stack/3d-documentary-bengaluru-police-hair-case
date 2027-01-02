"""2D layer: hook title, word-by-word captions, question card, water-depth counter, end card.
python overlay.py FRAMES_DIR OUT.mp4 a b   draws frames a..b-1 and encodes them;   still:  python overlay.py FRAMES_DIR OUT.jpg t"""
import json, os, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 30; FONT = HERE + '/../../projectcab/assets/nunito-black.ttf'
TL = json.load(open(HERE + '/tl.json')); CJ = json.load(open(HERE + '/cuts.json')); T = TL['T']; CUT = {c[0]: (c[1], c[2]) for c in CJ['cuts']}; LK = CJ['LK']; LEV = CJ['LEV']
YEL, WHITE, INK, CREAM, RED, GREEN = '#FFC93C', '#FFFFFF', '#12131C', '#FFF4DC', '#E8312A', '#14964F'
NAME = {'riya': ('Riya', '#52EBDD'), 'golu': ('Golu', '#8BF07A'), 'chachu': ('Chachu', '#E3A6FF'), 'cop': ('112 Police', '#8FC2FF'), 'uncle': ('Driver', '#FFB98A')}
SPLIT = {'02': [5], '08': [4], '09': [3], '11': [2], '15': [2], '16': [4], '18': [1], '19': [5]}        # a new caption starts at these word numbers
font = lru_cache(None)(lambda s: ImageFont.truetype(FONT, s)); tw = lambda t, s: font(s).getlength(t)
cl = lambda x, a=0., b=1.: max(a, min(b, x)); ease = lambda x: (lambda k: k * k * (3 - 2 * k))(cl(x)); back = lambda x: (lambda k: 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2)(cl(x))
def soft(draw, size=(W, 400), blur=9, k=.85):
    """draws twice: a blurred black copy below, the sharp one above"""
    a = Image.new('RGBA', size, (0, 0, 0, 0)); draw(ImageDraw.Draw(a)); sh = a.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(min(255, v * 1.6) * k)); b = Image.new('RGBA', size, (0, 0, 0, 0)); b.putalpha(sh); b.alpha_composite(a); return b
def lines(words, size, maxw, first=''):
    out, cur, x = [], [], tw(first + ' ', size) if first else 0
    for i, w in enumerate(words):
        ww = tw(w, size)
        if cur and x + ww > maxw: out.append(cur); cur, x = [], 0
        cur.append((i, w)); x += ww + tw(' ', size)
    return out + [cur]
CAP = []
for i, d in TL.items():
    if i == 'T': continue
    cuts = [0] + SPLIT.get(i, []) + [len(d['words'])]
    for a, b in zip(cuts, cuts[1:]): w = d['words'][a:b]; CAP.append(dict(who=d['who'], w=[x[2] for x in w], ts=[x[0] for x in w], t0=w[0][0] - .04, t1=w[-1][1] + .18))
CAP.sort(key=lambda c: c['t0'])
for a, b in zip(CAP, CAP[1:]): a['t1'] = min(a['t1'], b['t0'])
@lru_cache(None)
def cap(n, k):
    c = CAP[n]; S = 68; nm, col = NAME[c['who']]; words = ['“' + c['w'][0]] + c['w'][1:]; words[-1] += '”'; L = lines(words, S, 930, nm + ':')
    if len(L) == 2: al = L[0] + L[1]; wd = lambda q, p='': tw(p + ' '.join(w for _, w in q), S); j = min(range(1, len(al)), key=lambda j: max(wd(al[:j], nm + ': '), wd(al[j:]))); L = [al[:j], al[j:]]
    def dr(g):
        for r, ln in enumerate(L):
            pre = nm + ': ' if r == 0 else ''; x = (W - tw(pre + ' '.join(w for _, w in ln), S)) / 2; y = 30 + r * 84
            if pre: g.text((x, y), pre, font=font(S), fill=col, stroke_width=6, stroke_fill='#0a0b12'); x += tw(pre, S)
            for i, w in ln:
                if i < k: g.text((x, y), w, font=font(S), fill=YEL if i == k - 1 else WHITE, stroke_width=6, stroke_fill='#0a0b12')
                x += tw(w + ' ', S)
    return soft(dr, size=(W, 330))
@lru_cache(None)
def title():
    def dr(g):
        y = 84
        for t, c in (('GAADI PAANI MEIN', WHITE), ('DOOB RAHI HAI!', WHITE), ('DARWAZA YA SHEESHA?', YEL)): s = min(100, int(112 * 960 / tw(t, 112))); g.text(((W - tw(t, s)) / 2, y + (100 - s) * .6), t, font=font(s), fill=c, stroke_width=9, stroke_fill='#0a0b12'); y += 106
        s = 44; t = 'RAAT 11:20'; w = tw(t, s); g.rounded_rectangle(((W - w) / 2 - 28, 10, (W + w) / 2 + 28, 76), 33, fill=RED); g.text(((W - w) / 2, 12), t, font=font(s), fill=WHITE)
    return soft(dr, size=(W, 440), blur=12)
def box(size, fill, edge=None, r=26, ew=7): a = Image.new('RGBA', size, (0, 0, 0, 0)); g = ImageDraw.Draw(a); g.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=fill, outline=edge, width=ew if edge else 0); return a, g
def shadow(a, p=26): b = Image.new('RGBA', (a.width + 2 * p, a.height + 2 * p), (0, 0, 0, 0)); m = Image.new('L', b.size, 0); m.paste(a.getchannel('A'), (p, p + 8)); b.putalpha(m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * .55))); b.alpha_composite(a, (p, p)); return b
@lru_cache(None)
def question(x1, ok):
    a, g = box((470, 262), CREAM); g.text((30, 16), 'KYA KHOLE?', font=font(38), fill='#7a5a2a')
    if ok: g.rounded_rectangle((16, 168, 454, 246), 20, fill=YEL)
    for t, y in (('DARWAZA', 84), ('SHEESHA', 168)): g.text((100, y + 4), t, font=font(56), fill=INK if (t[0] != 'D' or x1 < .5) else '#a59a8c')
    g.ellipse((32, 98, 76, 142), outline=INK if x1 < .5 else RED, width=5); g.ellipse((32, 184, 76, 228), outline=INK if not ok else GREEN, width=5)
    if x1 > 0: w = tw('DARWAZA', 56); g.line((96, 124, 96 + (w + 10) * x1, 120), fill=RED, width=10); g.line((40, 106, 68, 134), fill=RED, width=9); g.line((68, 106, 40, 134), fill=RED, width=9)
    if ok: g.ellipse((32, 184, 76, 228), fill=GREEN); g.line((42, 207, 51, 217, 67, 196), fill=WHITE, width=7, joint='curve')
    return shadow(a)
@lru_cache(None)
def counter(m, hot): a, g = box((330, 142), (18, 19, 28, 240), RED if hot else YEL); t = 'PAANI'; g.text(((330 - tw(t, 40)) / 2, 12), t, font=font(40), fill='#7fe3f2'); t = '%.1f FT' % (m / 10); g.text(((330 - tw(t, 62)) / 2, 54), t, font=font(62), fill=WHITE if not hot else '#ff8a7a'); return shadow(a)
@lru_cache(None)
def share():
    a, g = box((980, 250), (18, 19, 28, 242), YEL, 30, 8); y = 22
    for t, c in (('USKO BHEJO JO BOLTA HAI', WHITE), ('“NIKAL JAYEGI!”', YEL)): s = min(84, int(66 * 900 / tw(t, 66))); g.text(((980 - tw(t, s)) / 2, y), t, font=font(s), fill=c); y += 96
    return shadow(a)
@lru_cache(None)
def pill(t): s = 50; w = int(tw(t, s)); a, g = box((w + 64, 84), (16, 120, 165, 245), WHITE, 42, 5); g.text((32, 8), t, font=font(s), fill=WHITE); return shadow(a)
def put(im, s, cx, cy, k=1., al=1.):
    if k != 1: s = s.resize((max(1, int(s.width * k)), max(1, int(s.height * k))), Image.BICUBIC)
    if al < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * cl(al))))
    x, y = int(cx - s.width / 2), int(cy - s.height / 2); b = (max(0, x), max(0, y), min(W, x + s.width), min(H, y + s.height))
    if b[2] > b[0] and b[3] > b[1]: r = im.crop(b).convert('RGBA'); r.alpha_composite(s.crop((b[0] - x, b[1] - y, b[2] - x, b[3] - y))); im.paste(r.convert('RGB'), b[:2])
def lev(t):
    i = 0
    while i < len(LEV) - 2 and t > LEV[i + 1][0]: i += 1
    (a, p), (b, q) = LEV[i], LEV[i + 1]; return p + (q - p) * ease((t - a) / (b - a))
Q0 = CUT['push'][0] + .15; NO = TL['06']['words'][5][0]; Q1 = CUT['press'][1]; Q2 = CUT['riya3'][0] + .15; OK = CUT['window'][0] + .22; Q3 = CUT['window'][1]; D0 = CUT['riya1'][0] + .15; D1 = CUT['pull'][1]; A3 = TL['20']['t1'] + .02; PR = CUT['press'][0] + .30
CUES = dict(Q0=Q0, NO=NO, Q2=Q2, OK=OK, D0=D0, A3=A3, PR=PR)
def draw(im, t):
    sid = next(c[0] for c in reversed(CJ['cuts']) if t >= c[1] - 1e-6)
    if t < CUT['hook'][1] - 1e-6: put(im, title(), W / 2, 395, 1 + .07 * (1 - ease(t / .22)) + .012 * t)
    for a, b in ((Q0, Q1), (Q2, CUT['riya3'][1]), (CUT['window'][0], Q3)):
        if a <= t < b: pop = max(0, 1 - abs(t - OK - .08) / .12) * .07 + max(0, 1 - abs(t - NO - .08) / .12) * .06; put(im, question(round(cl((t - NO) / .22) * 8) / 8, t >= OK), 290 - 560 * (1 - back((t - a) / .24)) - 560 * ease((t - b + .14) / .14), 300, 1 + pop)
    if D0 <= t < D1 and sid not in ('click', 'belt', 'button'): m = round(lev(t) * 32.81); put(im, counter(m, m >= 30), 868 + 420 * (1 - back((t - D0) / .24)), 236)
    if PR <= t < CUT['press'][1]: put(im, pill('PAANI KA DABAAV'), 330, 1212, back((t - PR) / .22))
    if t >= A3: put(im, share(), W / 2, 1400, back((t - A3) / .24), 1 - ease((t - T + .10) / .08))
    for n, c in enumerate(CAP):
        if c['t0'] <= t < c['t1']: k = max(1, sum(1 for x in c['ts'] if t >= x - .03)); put(im, cap(n, k), W / 2, {'cop': 1560}.get(sid, 1430), 1 + .05 * (1 - ease((t - c['t0']) / .12)))
    return im
if __name__ == '__main__':
    fr, out = sys.argv[1], sys.argv[2]; rd = lambda f: Image.open('%s/%05d.jpg' % (fr, f)).convert('RGB')
    if out.endswith('.jpg'): t = float(sys.argv[3]); draw(rd(int(t * FPS + .5)).resize((W, H)), t).save(out, quality=92); sys.exit()
    a, b = int(sys.argv[3]), int(sys.argv[4]); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-threads', '2', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(draw(rd(f), f / FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
