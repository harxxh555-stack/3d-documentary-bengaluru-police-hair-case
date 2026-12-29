"""phone and laptop screens, drawn from scratch.  python3 sim_ui.py  -> renders/ui/..."""
import os, math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectsim/scripts'); from sim_edl import *
R = '/home/user/projectsim/renders/ui/'; W, H = 648, 1404; S = 2
ft = lambda n, s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf' % n, s)
GRN = (37, 211, 102); DG = (16, 140, 80); sm = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, u)))


def icon(n=1024, bg=True, tile=True):
    """green chat icon: white bubble with a handset"""
    k = 4; N = n * 2; im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = lambda v: v * N
    if tile:
        g = np.zeros((N, N, 4), np.uint8); yy = np.linspace(0, 1, N)[:, None]; g[..., 0] = 92 - 62 * yy; g[..., 1] = 226 - 42 * yy; g[..., 2] = 120 - 44 * yy; g[..., 3] = 255; m = Image.new('L', (N, N), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, N - 1, N - 1), radius=q(.225), fill=255); im = Image.composite(Image.fromarray(g), im, m) if bg else im; d = ImageDraw.Draw(im)
    w = (255, 255, 255, 255); c = (.508, .487); r = .325
    d.ellipse((q(c[0] - r), q(c[1] - r), q(c[0] + r), q(c[1] + r)), fill=w); d.polygon([(q(.165), q(.842)), (q(.222), q(.632)), (q(.372), q(.785))], fill=w)
    ri = .262; gr = (52, 200, 92, 255); d.ellipse((q(c[0] - ri), q(c[1] - ri), q(c[0] + ri), q(c[1] + ri)), fill=gr); d.polygon([(q(.245), q(.762)), (q(.283), q(.622)), (q(.385), q(.722))], fill=gr)
    # handset: a thick bent bar with two pads
    P = [(.405, .372), (.398, .445), (.445, .525), (.520, .590), (.600, .592)]; T = [(1 - t) ** 3 * np.array(P[0]) + 3 * (1 - t) ** 2 * t * np.array((.375, .50)) + 3 * (1 - t) * t ** 2 * np.array((.49, .625)) + t ** 3 * np.array(P[-1]) for t in np.linspace(0, 1, 60)]
    for x, y in T: d.ellipse((q(x - .034), q(y - .034), q(x + .034), q(y + .034)), fill=w)
    for (x, y), a in (((.420, .390), -28), ((.590, .562), 118 - 90 + 0)):
        pad = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ImageDraw.Draw(pad).rounded_rectangle((q(x - .042), q(y - .062), q(x + .042), q(y + .062)), radius=q(.030), fill=w); im.alpha_composite(pad.rotate(a if y < .5 else 62, center=(q(x), q(y)), resample=Image.BICUBIC))
    return im.resize((n, n), Image.LANCZOS)


IC = icon(512)
def wall(seed=0, w=W, h=H, a=((18, 24, 64), (90, 40, 120), (230, 110, 90))):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x /= w; y /= h; t = np.clip(y * .8 + .25 * np.sin(x * 2.6 + y * 3 + seed) + .1, 0, 1)[..., None]; A = [np.array(c, np.float32) for c in a]; c = np.where(t < .5, A[0] + (A[1] - A[0]) * t * 2, A[1] + (A[2] - A[1]) * (t - .5) * 2)
    for k in range(3): c += (np.exp(-((np.sin(x * 3 + k * 1.7 + seed) * .22 + .3 + k * .22 - y) / .035) ** 2) * 26)[..., None]
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).convert('RGBA')


def bar(im, dark=False, sim=False):
    d = ImageDraw.Draw(im); c = (20, 24, 28) if dark else (255, 255, 255); d.text((56, 44), '9:41', font=ft('SemiBold', 30), fill=c, anchor='lm'); d.rounded_rectangle((W - 104, 32, W - 54, 56), 7, outline=c, width=3); d.rounded_rectangle((W - 99, 37, W - 66, 51), 3, fill=c); d.rounded_rectangle((W - 51, 39, W - 47, 49), 2, fill=c)
    for i in range(4): d.rounded_rectangle((W - 172 + i * 11, 56 - 7 - i * 5, W - 165 + i * 11, 56), 2, fill=c if sim else (*c, 80) if False else (c if sim else tuple(int(v * .45 + 60) for v in c)))
    d.ellipse((W / 2 - 15, 30, W / 2 + 15, 60), fill=(0, 0, 0))


COL = [(255, 149, 0), (0, 122, 255), (88, 86, 214), (255, 45, 85), (90, 200, 250), (52, 60, 70), (255, 204, 0), (175, 82, 222), (240, 240, 245), (30, 180, 190), (230, 80, 40), (100, 110, 125)]
def glyph(d, k, x, y, s):
    c = (255, 255, 255) if k % 12 != 8 else (60, 70, 85); a = s * .24
    [lambda: d.ellipse((x - a, y - a, x + a, y + a), outline=c, width=9), lambda: d.polygon([(x - a * .7, y - a), (x + a, y), (x - a * .7, y + a)], fill=c), lambda: d.rounded_rectangle((x - a, y - a * .8, x + a, y + a * .8), 10, outline=c, width=9), lambda: (d.line((x - a, y, x + a, y), fill=c, width=11), d.line((x, y - a, x, y + a), fill=c, width=11)), lambda: d.arc((x - a, y - a, x + a, y + a), 200, 480, fill=c, width=11), lambda: [d.rounded_rectangle((x - a + i * a * .75, y + a - (i + 1) * a * .62, x - a + i * a * .75 + a * .45, y + a), 4, fill=c) for i in range(3)]][k % 6]()


HOME = [(94 + (i % 4) * 153, 250 + (i // 4) * 172) for i in range(20)]; WAI = 10
def home(press=0.0, ripple=0.0):
    im = wall(1); d = ImageDraw.Draw(im); bar(im); rr = random.Random(5)
    for i, (x, y) in enumerate(HOME):
        s = 104
        if i == WAI: continue
        d.rounded_rectangle((x - s / 2, y - s / 2, x + s / 2, y + s / 2), 25, fill=COL[(i * 5 + 1) % 12]); glyph(d, i * 5 + 1, x, y, s); d.rounded_rectangle((x - 30, y + 68, x + 30, y + 76), 4, fill=(235, 235, 245))
    d.rounded_rectangle((34, H - 196, W - 34, H - 40), 46, fill=(110, 90, 130))
    for i in range(4): x, y = HOME[i][0], H - 118; d.rounded_rectangle((x - 52, y - 52, x + 52, y + 52), 25, fill=COL[(i * 3 + 2) % 12]); glyph(d, i * 3 + 2, x, y, 104)
    x, y = HOME[WAI]; n = int(150 * (1 - .13 * press)); gl = Image.new('RGBA', im.size, (60, 255, 130, 0)); ImageDraw.Draw(gl).rounded_rectangle((x - 92, y - 92, x + 92, y + 92), 50, fill=(60, 255, 130, 150)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(26)))
    if ripple > 0: rp = Image.new('RGBA', im.size, (0, 0, 0, 0)); r_ = 60 + 260 * ripple; ImageDraw.Draw(rp).ellipse((x - r_, y - r_, x + r_, y + r_), outline=(255, 255, 255, int(200 * (1 - ripple))), width=14); im.alpha_composite(rp)
    ic = IC.resize((n, n), Image.LANCZOS); im.alpha_composite(ic, (int(x - n / 2), int(y - n / 2))); ImageDraw.Draw(im).text((x, y + 96), 'WhatsApp', font=ft('SemiBold', 25), fill=(255, 255, 255), anchor='mm'); return im


def simicon(d, x, y, s, c, w=12):
    d.line([(x - s * .38, y - s * .5), (x + s * .14, y - s * .5), (x + s * .38, y - s * .24), (x + s * .38, y + s * .5), (x - s * .38, y + s * .5), (x - s * .38, y - s * .5), (x + s * .0, y - s * .5)], fill=c, width=w, joint='curve'); d.rounded_rectangle((x - s * .2, y - s * .06, x + s * .2, y + s * .32), 12, outline=c, width=w); d.line((x - s * .2, y + .13 * s, x + s * .2, y + .13 * s), fill=c, width=w - 3); d.line((x, y - s * .06, x, y + s * .32), fill=c, width=w - 3)


def reg(ang=0.0, err=0.0, frozen=False):
    """sign-up page; err = 0..1 the red error"""
    im = Image.new('RGBA', (W, H), (246, 249, 247, 255)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 330), fill=(12, 128, 92)); bar(im); n = 150; im.alpha_composite(IC.resize((n, n), Image.LANCZOS), (W // 2 - n // 2, 130)); d.text((W / 2, 412), 'Naya account', font=ft('Bold', 50), fill=(20, 30, 34), anchor='mm')
    d.rounded_rectangle((60, 480, W - 60, 588), 24, outline=(16, 150, 90), width=5, fill=(255, 255, 255)); d.text((94, 534), '+91', font=ft('SemiBold', 40), fill=(20, 30, 34), anchor='lm'); [d.ellipse((200 + i * 36, 524, 220 + i * 36, 544), fill=(20, 30, 34)) for i in range(10)]
    if err <= 0:
        x, y, r = W / 2, 790, 74; d.arc((x - r, y - r, x + r, y + r), ang, ang + 270, fill=(20, 180, 95), width=17); return im
    ov = Image.new('RGBA', im.size, (70, 0, 6, int(200 * err))); im.alpha_composite(ov); cd = Image.new('RGBA', im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(cd); k = .72 + .28 * sm(err) ; cx, cy = W / 2, 760; hw, hh = 268 * k, 300 * k
    gl = Image.new('RGBA', im.size, (255, 20, 20, 0)); ImageDraw.Draw(gl).rounded_rectangle((cx - hw - 16, cy - hh - 16, cx + hw + 16, cy + hh + 16), 70, fill=(255, 20, 20, 210)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(44)))
    dd.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 52 * k, fill=(214, 16, 24, 255)); simicon(dd, cx, cy - 78 * k, 250 * k, (255, 255, 255, 255), int(17 * k)); dd.line((cx - 140 * k, cy - 218 * k, cx + 140 * k, cy + 62 * k), fill=(214, 16, 24, 255), width=int(44 * k)); dd.line((cx - 140 * k, cy - 218 * k, cx + 140 * k, cy + 62 * k), fill=(255, 255, 255, 255), width=int(19 * k)); dd.text((cx, cy + 178 * k), 'SIM NAHI MILA', font=ft('Black', max(8, int(58 * k))), fill=(255, 255, 255, 255), anchor='mm'); im.alpha_composite(cd); return im


def glitch(im, k, seed):
    a = np.asarray(im).copy(); rr = np.random.default_rng(seed)
    for _ in range(int(14 * k)): y = rr.integers(0, H - 60); h = rr.integers(8, 60); a[y:y + h] = np.roll(a[y:y + h], int(rr.integers(-120, 120) * k), 1)
    s = int(16 * k); a[:, s:, 0] = a[:, :W - s, 0] if s else a[..., 0]; return Image.fromarray(a)


AV = [(240, 150, 90), (90, 160, 230), (230, 110, 140), (120, 190, 120), (170, 130, 220), (240, 200, 90), (90, 190, 190)]
def chats(op=1.0, n=7, badge=1.0, dark=False):
    im = Image.new('RGBA', (W, H), (255, 255, 255, 255)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 190), fill=(12, 128, 92)); bar(im, sim=True); d.text((44, 136), 'Chats', font=ft('Bold', 50), fill=(255, 255, 255), anchor='lm'); rr = random.Random(3)
    for i in range(n):
        y = 270 + i * 148 + (1 - sm(op * 3 - i * .25)) * 120; c = AV[i % 7]; d.ellipse((40, y - 48, 136, y + 48), fill=c); d.ellipse((70, y - 26, 106, y + 10), fill=(255, 255, 255)); d.pieslice((56, y + 6, 120, y + 70), 180, 360, fill=(255, 255, 255)); d.rounded_rectangle((166, y - 34, 166 + rr.randint(150, 250), y - 12), 11, fill=(52, 62, 68)); d.rounded_rectangle((166, y + 12, 166 + rr.randint(240, 360), y + 30), 9, fill=(190, 198, 203))
        if i < 3: d.ellipse((W - 88, y - 24, W - 40, y + 24), fill=GRN); d.text((W - 64, y), str(3 - i), font=ft('Bold', 28), fill=(255, 255, 255), anchor='mm')
    if badge > 0:
        k = badge; cx, cy = W / 2, 760; r = 170 * k; gl = Image.new('RGBA', im.size, (40, 230, 110, 0)); ImageDraw.Draw(gl).ellipse((cx - r * 1.35, cy - r * 1.35, cx + r * 1.35, cy + r * 1.35), fill=(40, 230, 110, 230)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(50))); d = ImageDraw.Draw(im); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GRN); d.line([(cx - 76 * k, cy + 4 * k), (cx - 22 * k, cy + 60 * k), (cx + 84 * k, cy - 56 * k)], fill=(255, 255, 255), width=int(34 * k), joint='curve')
    return im


MSG = [(0, .62, 2), (1, .50, 1), (0, .40, 1), (1, .66, 2), (0, .55, 1), (1, .44, 1), (0, .60, 2)]
def talk(n):
    """an old account: messages keep coming.  n = how many are in (float)"""
    im = Image.new('RGBA', (W, H), (233, 226, 214, 255)); d = ImageDraw.Draw(im); y = 230
    for i, (me, w, ln) in enumerate(MSG):
        k = sm((n - i) * 3)
        if k <= 0: break
        w_ = W * w; h = 34 + 46 * ln; x0 = W - 34 - w_ if me else 34; x0 += (1 - k) * (60 if me else -60); d.rounded_rectangle((x0, y + 4, x0 + w_, y + h + 4), 26, fill=(205, 198, 186)); d.rounded_rectangle((x0, y, x0 + w_, y + h), 26, fill=(210, 248, 200) if me else (255, 255, 255))
        for j in range(ln): d.rounded_rectangle((x0 + 28, y + 30 + j * 44, x0 + (w_ - 60) * (1 if j < ln - 1 else .72), y + 48 + j * 44), 9, fill=(110, 130, 115) if me else (120, 126, 132))
        if me: X, Y = x0 + w_ - 62, y + h - 30; [d.line([(X + o, Y), (X + 9 + o, Y + 9), (X + 28 + o, Y - 12)], fill=(50, 170, 240), width=5) for o in (0, 12)]
        y += (h + 26) * k
    d.rectangle((0, 0, W, 186), fill=(12, 128, 92)); bar(im, sim=True); d.ellipse((38, 90, 122, 174), fill=AV[0]); d.ellipse((62, 106, 98, 142), fill=(255, 255, 255)); d.pieslice((52, 138, 108, 194), 180, 360, fill=(255, 255, 255)); d.rounded_rectangle((150, 108, 340, 132), 12, fill=(255, 255, 255)); d.rounded_rectangle((150, 146, 270, 160), 7, fill=(120, 240, 170)); d.rounded_rectangle((30, H - 118, W - 150, H - 36), 41, fill=(255, 255, 255)); d.ellipse((W - 124, H - 122, W - 34, H - 32), fill=(12, 160, 100)); return im


def farm(state, seed=8, w=1280, h=800, nx=10, ny=5):
    """many accounts open on one laptop.  state(i) -> 0 green .. 1 red .. 2 off"""
    im = Image.new('RGBA', (w, h), (10, 16, 22, 255)); d = ImageDraw.Draw(im); cw, chh = w / nx, h / ny; rr = random.Random(seed)
    for i in range(nx * ny):
        x, y = (i % nx) * cw + 7, (i // nx) * chh + 7; X, Y = x + cw - 14, y + chh - 14; v = state(i); g, r = np.array((14, 74, 50)), np.array((196, 14, 22)); c = g + (r - g) * min(1, v); k = 1 - .86 * max(0, v - 1); c = tuple(int(q * k) for q in c); wh = tuple(int((235 if v < 1 else 255) * k) for _ in range(3)); d.rounded_rectangle((x, y, X, Y), 14, fill=c); m = (x + X) / 2
        if v < .5: n = 58; ic = IC.resize((n, n), Image.LANCZOS); im.alpha_composite(ic, (int(m - n / 2), int(y + 20)))
        else: q = 23; yy = y + 49; d.line((m - q, yy - q, m + q, yy + q), fill=wh, width=11); d.line((m - q, yy + q, m + q, yy - q), fill=wh, width=11)
        d.text((m, Y - 36), '+91 %d' % rr.randint(60, 99), font=ft('Bold', 23), fill=wh, anchor='mm'); [d.ellipse((m - 38 + j * 13, Y - 17, m - 30 + j * 13, Y - 9), fill=wh) for j in range(6)]
    return im


def seq(name, fn, n):
    os.makedirs(R + name, exist_ok=True); last = None
    for f in range(1, n + 1): fn(f).convert('RGB').save(R + name + '/%04d.png' % f, compress_level=1)
    print(name, n, flush=True)


if __name__ == '__main__':
    os.makedirs(R, exist_ok=True); at = lambda s, t: (t - ST[s]) * FPS + 1; N = NCUT
    icon(1024).save(R + 'icon.png'); icon(1024, tile=False).save(R + 'bubble.png'); reg(0, 1).convert('RGB').save(R + 'err.png'); home().convert('RGB').save(R + 'home.png'); wall(1).convert('RGB').save(R + 'wall.png'); chats().convert('RGB').save(R + 'chats.png')
    tp = 15; seq('A2', lambda f: home(sm((f - tp + 3) / 3) * (1 - sm((f - tp - 3) / 4)), max(0, (f - tp) / 11) if f < tp + 11 else 0), N['A2'] + 2)
    te = round(at('A3', WT['nahi'])) - 2; print('error at frame', te)
    def a3(f):
        if f < 5: z = sm(f / 5); b = home(); r = reg(f * 22); w = int(150 + (W - 150) * z); h = int(150 + (H - 150) * z); x, y = HOME[WAI]; cx, cy = x + (W / 2 - x) * z, y + (H / 2 - y) * z; m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 50, fill=255); b.paste(r.resize((w, h)), (int(cx - w / 2), int(cy - h / 2)), m); return b
        if f < te - 6: return reg(f * 22)
        if f < te: return glitch(reg((te - 6) * 22), .25 + .12 * (f - te + 6), f)
        g = f - te; im = reg(0, sm((g + 1.5) / 4)); return glitch(im, .7 * (1 - g / 5), f) if g < 5 else im
    seq('A3', a3, N['A3'] + 2); seq('F1', lambda f: talk(1.2 + 3.6 * f / N['F1']), N['F1'] + 2); seq('F2', lambda f: talk(4.8 + 2.2 * f / N['F2']), N['F2'] + 2)
    to = 5; seq('G2', lambda f: home() if f < to - 4 else (lambda z: z)(chats(op=(f - to) / 14, badge=(sm((f - to - 2) / 5) * (1 + .12 * math.sin(max(0, min(3.14, (f - to - 6) * .5))))))) if f >= to else Image.blend(home(), chats(op=0, badge=0), (f - to + 4) / 4), N['G2'] + 2)
    rr = random.Random(2); od = list(range(50)); rr.shuffle(od); T0 = {i: k for k, i in enumerate(od)}
    seq('E1', lambda f: farm(lambda i: 0), 1); n2 = N['E2']; seq('E2', lambda f: farm(lambda i: (lambda g: sm(g / 3) + sm((g - 12) / 4))(f - 3 - T0[i] * (n2 - 6) / 50)), n2 + 2); seq('E3', lambda f: farm(lambda i: 1 + sm((f - i * .6) / 4)), N['E3'] + 2)
