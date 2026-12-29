"""FOG compositor (captions only, nothing else on screen): rendered shots -> graded 1080x1920 -> H.264.
Usage: python3 fog_compose.py [draft] [to=s] [out=path] [stills=t1,t2]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts'); sys.path.insert(0, '/home/user/projectfog/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from fog_edl import EDL as _E, NSRC as NSRC_, ST, EN
EDL = [(n, a, b, n, 1, 'fit') for n, a, b in _E]
NEED = {n: (1, k) for n, k in NSRC_.items()}; VO = True
def speed(nm): return 1
R = '/home/user/projectfog'; FR = R + ('/renders/frames/' if 'draft' in sys.argv else '/renders/sr/')   # real in-between frames, sharpened to 1080x1920
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
FR = ARGS.get('fr', FR)
GRN = (70, 235, 120); RD = (255, 60, 52); ORG = (255, 150, 40); CYAN = (110, 210, 255); GREY = (185, 185, 185)
TOTAL = int(round(EDL[-1][2] * FPS))
from fog_edl import AT, PIECES, RATE, WT, W as W_t
def _cw():
    """caption = (start, end, text).  Starts come from the recorded words, a caption stays until the next one"""
    A = AT; w = WT; e = lambda i: AT[i] + (PIECES[i][1] - PIECES[i][0]) / RATE
    L = [(A[0], 'Kohre mein'), (w['high'] - .02, 'HIGH BEAM jalaya…'), (A[1], 'aur raasta'), (w['gayab'] - .02, 'GAYAB!'), (A[2], 'Saamne safed'), (w['deewar'] - .02, 'DEEWAR…'), (A[3], 'aur uske peeche…'), (A[4], 'TRUCK!'),
         (A[5], '3 crore ki'), (w['maybach'] - .02, 'Maybach ho…'), (A[6], 'ya normal gaadi…'), (A[7], 'dono ANDHI!'), (A[8], 'Kyunki kohra matlab'), (w['hawa'] - .02, 'hawa mein paani ki'), (A[9], 'chhoti chhoti'), (w['boond'] - .02, 'boondein…'),
         (A[10], 'tez light unse'), (w['takra'] - .02, 'TAKRAATI hai…'), (A[11], 'aur seedha'), (w['aankh'] - .02 - .35, 'tumhari aankhon mein'), (w['wapas'] - .02, 'WAPAS!'), (A[12], 'Doosri galti?'), (A[13], 'Chalti gaadi mein'), (w['hazard'] - .02, 'HAZARD light!'),
         (A[14], 'Peeche wale ko'), (w['lagta'] - .02, 'lagta hai tum'), (w['ruke'] - .02, 'RUKE ho…'), (A[15], 'aur tumhara indicator'), (w['nahi'] - .12, 'bhi NAHI dikhta!'), (A[16], 'Toh karna kya hai?'), (A[17], 'LOW BEAM…'), (A[18], 'aur fog light'), (w['on'] - .02, 'ON!'),
         (A[19], 'Speed'), (w['kam'] - .02, 'KAM…'), (A[20], 'aur aage wali'), (w['lambi'] - .55, 'gaadi se'), (w['lambi'] - .02, 'LAMBI doori!'), (A[21], 'Kuch na dikhe…'), (A[22], 'toh beech road par'), (w['ruko'] - .22, 'mat RUKO…'), (A[23], 'safe jagah'), (w['side'] - .02, 'side mein lo…'), (A[24], 'TAB hazard ON!'),
         (A[25], 'Sach batao…'), (A[26], 'kohre mein hazard'), (w['jalate'] - .02, 'jalate ho?'), (A[27], 'YES'), (A[28], 'ya NO?'), (A[29], 'Save kar lo…'), (A[30], 'kyunki'), (w['agli'] - .02, 'agli subah…')]
    P = sorted(set([e(i) for i in range(len(PIECES))])); out = []
    for k, (a, x) in enumerate(L):
        nx = L[k + 1][0] if k + 1 < len(L) else TOTAL / FPS; q = [p for p in P if p > a + .1]; out.append((round(a, 2), round(min(nx - .04, q[0] + .02 if q else nx), 2), x))
    return out
CW = _cw()
CAPS = CW
_F = ImageFont.truetype('/home/user/projectpedal/assets/font/Nunito_900Black.ttf', 74); _CI = {}


def caption_at(t):
    """small white rounded letters with a thin black outline and soft shadow; quick pop on entry"""
    for i, (a, b, x) in enumerate(CAPS):
        nx = CAPS[i + 1][0] if i + 1 < len(CAPS) else TOTAL / FPS
        if a - 0.02 <= t < min(b + 0.10, nx - 0.02):
            if i not in _CI:
                w = int(_F.getlength(x)) + 60; im = Image.new('RGBA', (w, 130), (0, 0, 0, 0)); sh = im.copy(); ImageDraw.Draw(sh).text((w / 2, 69), x, font=_F, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); im = sh.filter(ImageFilter.GaussianBlur(5)); ImageDraw.Draw(im).text((w / 2, 65), x, font=_F, fill=(255, 255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, 255)); _CI[i] = im
            im = _CI[i]; k = (t - a + 0.02) * FPS; z = {0: 0.86, 1: 1.05}.get(int(k + 0.01), 1.0)
            return im if z == 1.0 else im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS)
    return None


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


HITS = []          # kicks are animated in the shots
DANGER = []; GLITCHES = []
SHOT_ZOOM = {}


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


def shot_at(gf):
    t = gf / FPS
    for nm, a, b, d, f0, mode, *_ in EDL:
        if a <= t < b or nm == EDL[-1][0]:
            return nm, d, f0, mode, gf - int(round(a * FPS)), t - a, b - a


def nframes(d):
    return len([x for x in os.listdir(FR + d) if x.endswith('.jpg')]) if os.path.isdir(FR + d) else 0


def src_frame(d, sf, lt, dur, mode):
    sf = sf - NEED[d][0] + 1            # files are numbered from 0001 = first rendered frame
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


def look(a):
    """clean, bright, slightly richer colour (matches the reference shorts)"""
    x = np.clip(a / 255.0, 0, 1); l = x.mean(-1, keepdims=True); x = l + (x - l) * 1.10; x = np.clip(x, 0, 1) ** 0.93; x = x + 0.05 * (x - 0.5) * (1 - np.abs(2 * x - 1)); return np.clip(x, 0, 1) * 255.0


PUNCH = {}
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
    pz = PUNCH.get(nm)
    if pz:
        z_, cx, cy = pz; w_, h_ = src.size; x0 = min(max(cx - 0.5 / z_, 0), 1 - 1 / z_) * w_; y0 = min(max(cy - 0.5 / z_, 0), 1 - 1 / z_) * h_
        src = src.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w_ / z_, y0 + h_ / z_))
    zm = 1.0 * SHOT_ZOOM.get(nm, 1.0)
    if DRAFT and not os.path.isdir(FR + d): zm *= 1.0 + 0.07 * lt / dur                 # preview only: test pictures get a slow push-in
    if mode == 'card':
        zm *= 1.0 + 0.06 * lt / dur
    if hit is not None:
        zm *= 1.0 + 0.08 * math.exp(-hit / 0.12)
    dx = 0.0
    dy = 0.0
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
    for a0, a1 in DANGER:                                        # steady red edge, no strobing
        if a0 <= t < a1:
            p = min(1, (t - a0) / 0.25); a = a * (1 - RADIAL * 0.30 * p) + RADIAL * np.array([255, 30, 20], np.float32) * 0.30 * p
    if hit is not None and hit < 0.06:
        a = a * 0.72 + 255 * 0.28
    if False:                                                    # E4 runs straight into A1: no blend needed
        k = (gf - (TOTAL - 4)) / 5.0
        a = a * (1 - k) + base_grade(src_frame('H1', 1, 0, 1, ''), 0, zoom=1.0) * k
    a = look(a); g_ = np.random.default_rng(gf).normal(0, 1.5, a.shape[:2] + (1,)).astype(np.float32); img = to_img(np.clip(a + g_, 0, 255))      # fine grain: no bands in the fog
    if True:
        cap = caption_at(t)
        if cap is not None:
            img.alpha_composite(cap, ((W - cap.size[0]) // 2, int(H * 0.765) - cap.size[1] // 2))
    return img.convert('RGB')


def main():
    if 'stills' in ARGS:
        os.makedirs(R + '/qc/stills', exist_ok=True)
        for s_ in ARGS['stills'].split(','):
            frame_at(min(TOTAL - 1, int(float(s_) * FPS))).save(R + '/qc/stills/t%05.2f.jpg' % float(s_), quality=88)
        return
    t_to = float(ARGS.get('to', TOTAL / FPS)); f1 = min(TOTAL, int(round(t_to * FPS)))
    out = ARGS.get('out', R + '/renders/fog_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(int(ARGS.get('f0', 0)), min(f1, int(ARGS.get('f1', f1)))):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
