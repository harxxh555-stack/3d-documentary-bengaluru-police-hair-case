"""3dhub '13th floor' compositor: rendered shots -> 1080x1920 frames with grade, Hinglish captions (yellow keywords)
timed to the user's VO, fact labels, 3dhub watermark and end logo; piped to ffmpeg (H.264).
Usage: python3 compose13.py [draft] [from=sec] [to=sec] [out=path] [stills=t1,t2,...]
No presenter: every frame is a rendered 3D shot or a graphic card."""
import json, math, os, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

R = '/home/user/project13'
FR = R + '/renders/frames/'
FPS = 30
W, H = 1080, 1920
FD = '/usr/share/fonts/opentype/inter/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
YEL = (255, 212, 0)
RED = (230, 30, 36)
WHITE = (255, 255, 255)
_vign = None
def font(name, size, _c={}):
    k = (name, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(FD + name, size)
    return _c[k]


YEL = (255, 212, 0)
RED = (230, 30, 36)
WHITE = (255, 255, 255)

def chunk_line(text, maxw=4):
    words = text.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w.endswith((',', '.', '...', '!', '?')):
            out.append(cur); cur = []
    if cur:
        if out and len(cur) == 1:
            out[-1] += cur
        else:
            out.append(cur)
    return out


_cap_cache = {}


def caption_img(words):
    key = ' '.join(words)
    if key in _cap_cache:
        return _cap_cache[key]
    f = font('InterDisplay-Black.otf', 66)
    toks = []
    for w in words:
        hl = w.startswith('*') or w.endswith('*') or w.strip('.,!?').endswith('*') or w.startswith('*')
        clean = w.replace('*', '')
        toks.append((clean, hl))
    # keyword runs: mark words between *...* spanning multiple words
    inside = False
    toks2 = []
    for w in words:
        st = w.startswith('*')
        if st:
            inside = True
        hl = inside
        if w.rstrip('.,!?').endswith('*'):
            inside = False
        toks2.append((w.replace('*', ''), hl))
    sp = f.getlength(' ') + 14
    # wrap into max 2 lines of width 940
    lines, cur, cw = [], [], 0
    for t, hl in toks2:
        tw = f.getlength(t)
        if cur and cw + sp + tw > 940:
            lines.append(cur); cur, cw = [], 0
        cur.append((t, hl, tw)); cw += (sp if cw else 0) + tw
    if cur:
        lines.append(cur)
    lh = 84
    img = Image.new('RGBA', (W, lh * len(lines) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for li, ln in enumerate(lines):
        lw = sum(x[2] for x in ln) + sp * (len(ln) - 1)
        x = (W - lw) / 2
        y = 20 + li * lh
        for t, hl, tw in ln:
            d.text((x, y), t, font=f, fill=YEL if hl else WHITE, stroke_width=7, stroke_fill=(0, 0, 0))
            x += tw + sp
    sh = img.split()[3].filter(ImageFilter.GaussianBlur(10))
    shadow = Image.new('RGBA', img.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: v * 0.55))
    out = Image.alpha_composite(shadow, img)
    _cap_cache[key] = out
    return out


# ------------------------------------------------------------------ watermark: red play symbol + white "3dhub"
def logo_img(scale=1.0, alpha=1.0, text_reveal=1.0):
    s = scale
    bw, bh = int(64 * s), int(46 * s)
    f = font('InterDisplay-Black.otf', int(44 * s))
    tw = int(f.getlength('3dhub')) + 4
    img = Image.new('RGBA', (bw + int(14 * s) + tw + 10, bh + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 4, 2 + bw, 4 + bh), radius=int(13 * s), fill=RED)
    cx, cy = 2 + bw / 2 + 2 * s, 4 + bh / 2
    tri = [(cx - 9 * s, cy - 12 * s), (cx - 9 * s, cy + 12 * s), (cx + 13 * s, cy)]
    d.polygon(tri, fill=WHITE)
    if text_reveal > 0:
        timg = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(timg).text((bw + int(14 * s), 4 + bh / 2), '3dhub', font=f, fill=WHITE, anchor='lm')
        if text_reveal < 1:
            m = Image.new('L', img.size, 0)
            ImageDraw.Draw(m).rectangle((0, 0, int(bw + 14 * s + tw * text_reveal), img.size[1]), fill=255)
            timg.putalpha(ImageChops.multiply(timg.split()[3], m))
        img = Image.alpha_composite(img, timg)
    sh = img.split()[3].filter(ImageFilter.GaussianBlur(4))
    shadow = Image.new('RGBA', img.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: v * 0.5))
    out = Image.alpha_composite(shadow, img)
    if alpha < 1:
        out.putalpha(out.split()[3].point(lambda v: int(v * alpha)))
    return out


def wm_img():
    """Watermark on a soft dark pill so it stays readable over red signage and bright skies."""
    lg = logo_img(1.0, 1.0)
    pad = 12
    base = Image.new('RGBA', (lg.width + 2 * pad, lg.height + 2 * pad - 6), (0, 0, 0, 0))
    ImageDraw.Draw(base).rounded_rectangle((0, 0, base.width - 1, base.height - 1), radius=base.height // 2, fill=(8, 8, 10, 120))
    base = base.filter(ImageFilter.GaussianBlur(1.2))
    base.alpha_composite(lg, (pad, pad - 3))
    base.putalpha(base.split()[3].point(lambda v: int(v * 0.94)))
    return base


WM = wm_img()


# ------------------------------------------------------------------ tags / cards
def pill(text, bg=RED, fg=WHITE, size=40, pad=(26, 14), fontname='InterDisplay-Black.otf', radius=14, border=None):
    f = font(fontname, size)
    tw = f.getlength(text)
    bb = f.getbbox(text)
    th = bb[3] - bb[1]
    img = Image.new('RGBA', (int(tw + 2 * pad[0]) + 12, int(th + 2 * pad[1]) + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((6, 6, img.size[0] - 6, img.size[1] - 6), radius=radius, fill=bg, outline=border, width=3 if border else 0)
    d.text((6 + pad[0], 6 + pad[1] - bb[1]), text, font=f, fill=fg)
    return img


def anim_in(img, t, t0, t1, kind):
    """returns (img, dx, dy, alpha) for pop/slide in-out"""
    a_in = min(1, (t - t0) / 0.22)
    a_out = min(1, (t1 - t) / 0.2)
    a = max(0, min(a_in, a_out))
    e = 1 - (1 - a_in) ** 3
    if kind in ('title',):
        sc = 0.85 + 0.15 * (1 - (1 - min(1, (t - t0) / 0.3)) ** 3) + 0.02 * (t - t0)
        return img.resize((max(1, int(img.size[0] * sc)), max(1, int(img.size[1] * sc))), Image.LANCZOS), 0, 0, a
    if kind == 'name':
        return img, int(-(1 - e) * 500), 0, a
    return img, 0, int((1 - e) * 30), a


def paste(base, img, x, y, alpha=1.0):
    if alpha <= 0:
        return
    if alpha < 1:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    base.alpha_composite(img, (int(x), int(y)))


def vignette():
    global _vign
    if _vign is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        v = np.clip(1 - 0.38 * np.clip(r - 0.55, 0, None) ** 1.6 * 2.2, 0.55, 1)
        _vign = v[:, :, None].astype(np.float32)
    return _vign


def grade(im, zoom=1.0, seed=0):
    im = im.resize((W, H), Image.LANCZOS)
    if zoom != 1.0:
        cw, ch = W / zoom, H / zoom
        im = im.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
    a = np.asarray(im).astype(np.float32)
    a *= vignette()
    g = np.random.default_rng(seed).normal(0, 3.0, (H // 2, W // 2, 1)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    a = np.clip(a + g, 0, 255)
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')


def s13_frame(i, n):
    t = i / FPS
    a = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    a[:] = (np.array([14, 14, 18]) * (1 - yy) + np.array([40, 8, 10]) * yy)
    base = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    # light sweep
    sx = int(-400 + (W + 800) * min(1, max(0, (t - 0.9) / 0.8)))
    sweep = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sweep).polygon([(sx, 0), (sx + 160, 0), (sx - 240, H), (sx - 400, H)], fill=40)
    sweep = sweep.filter(ImageFilter.GaussianBlur(40))
    base = Image.composite(Image.new('RGBA', (W, H), (255, 255, 255, 255)), base, sweep)
    # logo: play button pops with overshoot, text reveals
    u = min(1, max(0, t / 0.45))
    over = 1 + 0.18 * math.sin(math.pi * u) * (1 - u) * 2
    s = 3.2 * (1 - (1 - u) ** 3) * over
    rev = min(1, max(0, (t - 0.45) / 0.5))
    if s > 0.05:
        lg = logo_img(max(0.05, s), 1.0, rev)
        paste(base, lg, (W - lg.size[0]) / 2, 760 - lg.size[1] / 2)
    if t > 1.2:
        al = min(1, (t - 1.2) / 0.4)
        f = font('InterDisplay-Black.otf', 58)
        img = Image.new('RGBA', (W, 200), (0, 0, 0, 0))
        dd = ImageDraw.Draw(img)
        dd.text((W / 2, 60), 'Follow for more', font=f, fill=WHITE, anchor='mm')
        dd.text((W / 2, 140), 'roz ek naya sawaal • 3D explained', font=font('Inter-SemiBold.otf', 36), fill=YEL, anchor='mm')
        paste(base, img, 0, 920 + int((1 - al) * 30), al)
    if n - i < 8:
        base = Image.blend(base, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (8 - (n - i)) / 8)
    return base



# ------------------------------------------------------------------ edit list (shot dir, frames); logo card last
EDL = [('h01a', 62), ('h01b', 36), ('h02', 98), ('h03', 140), ('h04', 80), ('h05', 135), ('h06', 231), ('h07', 210),
       ('h08a', 66), ('h08b', 96), ('h09', 219), ('h10', 119), ('LOGO', 69)]
STARTS = {}
_f = 0
for d, n in EDL:
    STARTS[d] = _f; _f += n
TOTAL = _f
VO_OFFSET = 1.06            # audio time - video time (the VO file starts with 1.26 s of silence; first word lands at 0.20 s)

# ------------------------------------------------------------------ captions: (audio_start, audio_end, text); *word* = yellow
CAPS = [
    (1.26, 2.45, "Kabhi *notice* kiya?"), (2.61, 4.06, "Zyadatar hotels mein *13th floor* hota hi nahi!"),
    (4.46, 6.11, "Lift mein *12* ke baad"), (6.27, 7.34, "seedha *14.*"),
    (7.66, 9.52, "Par asal mein jo *14* likha hai..."), (10.44, 12.86, "wahi *13th floor* hai."),
    (13.04, 14.59, "Matlab aap *13th floor* par hi so rahe the!"),
    (15.04, 16.54, "Hotel ye isliye karte hain,"), (16.77, 19.18, "kyunki *guests* ko *13 se darr* lagta hai."),
    (19.58, 20.93, "America ke ek *survey* mein,"), (21.12, 22.94, "100 mein se *13 logon* ko"),
    (23.10, 24.77, "13th floor par *ajeeb* lagta..."), (25.05, 26.97, "aur *9* toh *room hi badalwa* lete!"),
    (27.39, 28.12, "Ye darr"), (28.35, 30.44, "*Europe* ki purani *manyataon* se aaya..."),
    (30.70, 33.97, "aur *Friday the 13th* ne ise aur mashhoor kar diya."),
    (34.30, 38.04, "Ab *Mumbai* ki bhi kai buildings mein 13th floor ko"), (38.16, 39.33, "*12A* ya *14* likh dete hain."),
    (39.63, 40.54, "Par mazedaar baat?"), (40.78, 43.97, "Hamare yahan *13vi tithi* par hi *Dhanteras* aata hai..."),
    (44.12, 46.57, "jis din *sona kharidna shubh* maana jaata hai!"),
    (47.00, 48.73, "Toh 13th floor *gayab nahi* hua..."), (48.98, 50.43, "bas uska *naam badal* gaya!"),
]


def build_caption_events():
    ev = []
    for a, b, text in CAPS:
        a -= VO_OFFSET; b -= VO_OFFSET
        chunks = chunk_line(text)
        weights = [sum(len(w) for w in c) + 2 for c in chunks]
        tot = sum(weights); t = a
        for c, wgt in zip(chunks, weights):
            d = (b - a) * wgt / tot
            ev.append((t, t + d, c)); t += d
    ev.sort()
    out = []
    for i, (a, b, c) in enumerate(ev):
        nb = ev[i + 1][0] if i + 1 < len(ev) else b + 0.3
        out.append((a, min(nb, b + 0.35) if nb - b < 0.6 else b + 0.1, c))
    return out


CAP_EV = build_caption_events()


def wm_img():
    lg = logo_img(1.0, 1.0)
    pad = 12
    base = Image.new('RGBA', (lg.width + 2 * pad, lg.height + 2 * pad - 6), (0, 0, 0, 0))
    ImageDraw.Draw(base).rounded_rectangle((0, 0, base.width - 1, base.height - 1), radius=base.height // 2, fill=(8, 8, 10, 120))
    base = base.filter(ImageFilter.GaussianBlur(1.2))
    base.alpha_composite(lg, (pad, pad - 3))
    base.putalpha(base.split()[3].point(lambda v: int(v * 0.94)))
    return base


WM = wm_img()


def two_line_card(l1, l2, c1=WHITE, c2=YEL, s1=64, s2=40, bg=(10, 10, 14, 185)):
    f1 = font('InterDisplay-Black.otf', s1); f2 = font('Inter-SemiBold.otf', s2)
    w = int(max(f1.getlength(l1), f2.getlength(l2) if l2 else 0)) + 80
    h = s1 + (s2 + 26 if l2 else 0) + 56
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=bg)
    d.text((w / 2, 28 + s1 / 2), l1, font=f1, fill=c1, anchor='mm')
    if l2:
        d.text((w / 2, 28 + s1 + 18 + s2 / 2), l2, font=f2, fill=c2, anchor='mm')
    return img


# cues: (video t0, t1, image, y, kind)
def V(a):
    return a - VO_OFFSET


CUES = [
    (0.15, 3.1, two_line_card('13th FLOOR', 'kahan gayab ho gaya?', c1=YEL, c2=WHITE, s1=96, s2=48), 250, 'title'),
    (V(10.3), V(12.9), pill('FLOOR 14  =  ASLI 13th', bg=RED, size=46), 300, 'pop'),
    (V(19.6), V(27.0), pill('USA HOTEL SURVEY', bg=(20, 60, 140), size=42), 250, 'pop'),
    (V(21.3), V(25.0), two_line_card('13 / 100', 'ko 13th floor ajeeb lagta', c1=(255, 80, 80)), 360, 'pop'),
    (V(25.05), V(27.0), two_line_card('9 / 100', 'room hi badalwa lete', c1=(255, 80, 80)), 360, 'pop'),
    (V(28.35), V(30.6), pill('EUROPE  •  PURANI MANYATA', bg=(60, 40, 20), size=42), 250, 'pop'),
    (V(31.0), V(34.0), pill('FRIDAY THE 13th', bg=RED, size=46), 250, 'pop'),
    (V(37.9), V(39.5), two_line_card('12A  /  14', '13 ki jagah', c1=YEL), 300, 'pop'),
    (V(41.0), V(46.6), two_line_card('DHANTERAS', '= Trayodashi (13vi tithi)', c1=YEL), 280, 'pop'),
    (V(48.98), V(50.5), pill('SIRF NAAM BADLA', bg=RED, size=48), 300, 'pop'),
]
SRC_NOTE = (V(19.6), V(27.0), 'Source: Gallup poll (USA), 2007')


def load_src(d, f):
    p = FR + '%s/%04d.jpg' % (d, f)
    if os.path.exists(p):
        return Image.open(p).convert('RGB')
    if DRAFT:
        # nearest existing probe/preview frame if available, else a slate
        im = Image.new('RGB', (486, 864), (25, 25, 30))
        ImageDraw.Draw(im).text((243, 432), '%s #%d\n(rendering)' % (d, f), fill=(200, 200, 200), anchor='mm', align='center', font=font('Inter-Bold.otf', 28))
        return im
    raise FileNotFoundError(p)


def frame_at(gf):
    for d, n in EDL:
        if STARTS[d] <= gf < STARTS[d] + n:
            break
    k = gf - STARTS[d]
    if d == 'LOGO':
        return s13_frame(k, n).convert('RGB')
    base = grade(load_src(d, k + 1), 1.0, gf)
    t = gf / FPS
    for t0, t1, img, y, kind in CUES:
        if t0 <= t <= t1:
            im2, dx, dy, al = anim_in(img, t, t0, t1, 'title' if kind == 'title' else 'pop')
            paste(base, im2, (W - im2.size[0]) / 2 + dx, y + dy, al)
    if SRC_NOTE[0] <= t <= SRC_NOTE[1]:
        f = font('Inter-Medium.otf', 28)
        img = Image.new('RGBA', (W, 50), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((W / 2, 25), SRC_NOTE[2], font=f, fill=(235, 235, 235), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
        paste(base, img, 0, 1770)
    for a, b, words in CAP_EV:
        if a <= t < b:
            ci = caption_img(words)
            pop = min(1, (t - a) / 0.08)
            ci2 = ci.resize((int(ci.size[0] * (0.92 + 0.08 * pop)), int(ci.size[1] * (0.92 + 0.08 * pop))), Image.LANCZOS) if pop < 1 else ci
            paste(base, ci2, (W - ci2.size[0]) / 2, 1370 - ci2.size[1] / 2 + ci.size[1] / 2 - 40)
            break
    paste(base, WM, 24, 46)
    return base.convert('RGB')


def main():
    if 'stills' in ARGS:
        os.makedirs(R + '/renders/stills', exist_ok=True)
        for ts in ARGS['stills'].split(','):
            gf = min(TOTAL - 1, int(float(ts) * FPS))
            frame_at(gf).save(R + '/renders/stills/t%06.2f.jpg' % float(ts), quality=90)
        return
    t_from = float(ARGS.get('from', 0)); t_to = float(ARGS.get('to', TOTAL / FPS))
    out = ARGS.get('out', R + '/renders/final_noaudio.mp4')
    f0, f1 = int(t_from * FPS), min(TOTAL, int(t_to * FPS))
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(f0, f1):
        p.stdin.write(frame_at(gf).tobytes())
        if gf % 150 == 0:
            print('frame', gf, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out, TOTAL, 'frames')


if __name__ == '__main__':
    main()
