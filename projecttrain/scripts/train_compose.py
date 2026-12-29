"""3dhub 'last coach X' compositor: rendered shots -> graded 1080x1920 -> H.264.
Usage: python3 train_compose.py [draft] [to=s] [out=path] [stills=t1,t2]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts'); sys.path.insert(0, '/home/user/projecttrain/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from train_edl import EDL, speed, NSRC as NSRC_, t_of, ST, EN, W as TW, VO, SNAP, SEEN, GONE, SHOCK
R = '/home/user/projecttrain'; FR = R + ('/renders/frames/' if 'draft' in sys.argv else '/renders/sr/')   # real in-between frames, sharpened to 1080x1920
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (70, 235, 120); RD = (255, 60, 52); ORG = (255, 150, 40); CYAN = (110, 210, 255); GREY = (185, 185, 185)
TOTAL = int(round(EDL[-1][2] * FPS))
CAPS = [(0.0, 1.62, 'Train ke peeche ye X nahi dikha…'), (1.95, 2.95, 'toh EMERGENCY!'), (3.22, 4.92, 'Kyunki ye design nahi…'), (5.08, 6.05, 'SAFETY CHECK hai!'),
        (6.32, 7.45, 'Train guzarti hai,'), (7.54, 9.25, 'toh staff last dabba dekhta hai.'), (9.62, 10.30, 'X dikha?'), (10.56, 11.75, 'Matlab train poori hai…'),
        (12.0, 12.95, 'sab dabbe saath!'), (13.1, 14.72, 'Par agar coupling toot jaaye…'), (14.92, 16.85, '…toh kuch dabbe PEECHE chhoot jaate hain!'),
        (17.15, 18.15, 'Aur station pe…'), (18.32, 19.45, 'X nahi dikhega.'), (19.75, 20.25, 'Matlab…'), (20.5, 21.85, 'train shayad ADHOORI hai!'),
        (22.05, 22.8, 'Aur raat mein?'), (23.02, 25.6, 'Yahi kaam karti hai peeche ki LAAL BATTI.'), (25.85, 26.95, 'Toh agli baar dekhna…'), (27.16, 28.5, 'X hai ya nahi?')]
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
HOOK = stack(big([('X ', YEL), ('NAHI DIKHA?', WHITE)], 118, stroke=13), title_bar('TOH EMERGENCY!', bg=(200, 20, 30), size=76), gap=2)
HOOKA = big([('X ', YEL), ('NAHI DIKHA?', WHITE)], 122, stroke=13)
HOOKB = stack(big([('X ', YEL), ('NAHI DIKHA?', WHITE)], 84, stroke=10), title_bar('TOH EMERGENCY!', bg=(200, 20, 30), size=100), gap=0)
DES = big([('DESIGN ', WHITE), ('NAHI', RD)], 120, stroke=13)
SAFE_ = with_emoji(big([('SAFETY CHECK', GRN)], 104, stroke=12), '✅')
ADH = with_emoji(title_bar('TRAIN ADHOORI?!', size=84), '🚩')
SAFETY = stack(big([('DESIGN ', WHITE), ('NAHI', RD)], 84), with_emoji(big([('SAFETY CHECK', GRN)], 92), '✅'), gap=-6)
LVC = card([('LV', YEL), (' = LAST VEHICLE', WHITE)], 'sabse aakhri dabba', s1=58, s2=40)
STAFF = with_emoji(big([('STAFF ', WHITE), ('DEKHTA HAI', YEL)], 84), '👀')
OK = stamp('X DIKHA ✓', GRN, 130, -6)
OK2 = with_emoji(title_bar('TRAIN POORI HAI', bg=(18, 120, 60), size=56), '🚆')
SNAPT = big([('COUPLING ', WHITE), ('TOOTI!', RD)], 104, stroke=12)
LEFT = stack(big([('DABBE PEECHE', WHITE)], 92), big([('CHHOOT GAYE!', RD)], 110), gap=-14)
GONET = stamp('X GAYAB?!', RD, 140, 6)
EMER = with_emoji(title_bar('TURANT EMERGENCY', size=70), '🚩')
NIGHT = with_emoji(big([('RAAT MEIN ', WHITE), ('KYA?', YEL)], 104), '🌙')
LAMP = card([('LAAL BATTI', RD), (' = LAST DABBA', WHITE)], 'tail lamp', s1=56, s2=40)
QUIZ = card([('AAPNE X NOTICE KIYA THA?', WHITE)], [('YES ya NO', YEL)], s1=52, s2=66)
A_, B_ = ST, EN
INFO = [(0.0, B_['T1'], HOOKA, Y0), (B_['T1'], B_['TZ'], HOOKB, Y0), (A_['T2'] + 0.05, B_['T2'], DES, Y0), (A_['T2B'] + 0.05, 5.55, SAFE_, Y0), (5.55, B_['T2B'], LVC, Y0),
        (A_['T3B'] + 0.05, B_['T3B'], STAFF, Y0), (SEEN + 0.35, B_['T4'], OK2, Y0 + 250), (SNAP, B_['T5'], SNAPT, Y0), (A_['T6'] + 0.35, B_['T6'], LEFT, Y0),
        (20.5, B_['T9'], ADH, Y0), (A_['T8'] + 0.03, B_['T8'], NIGHT, Y0), (24.55, B_['T8B'], LAMP, Y0), (A_['T10'] + 0.15, B_['T10'] - 0.27, QUIZ, Y0)]
STAMPS = [(SEEN, B_['T4'], OK, 0.185), (GONE, B_['T7'], GONET, 0.20)]
HITS = [0.0, B_['T1'], A_['T2'], A_['T2B'], A_['T3'], SEEN, SNAP, A_['T6'], GONE, SHOCK, A_['T8'], A_['T10']]
GLITCHES = []
DANGER = [(B_['T1'], B_['TZ']), (SNAP, B_['T5']), (GONE, B_['T7']), (A_['T9'], B_['T9'])]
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
    for a0, a1 in DANGER:                                        # steady red edge, no strobing
        if a0 <= t < a1:
            p = min(1, (t - a0) / 0.25); a = a * (1 - RADIAL * 0.30 * p) + RADIAL * np.array([255, 30, 20], np.float32) * 0.30 * p
    if hit is not None and hit < 0.06:
        a = a * 0.5 + 255 * 0.5
    if gf >= TOTAL - 8:
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(src_frame('T1', 1, 0, 1, ''), 0, zoom=1.02) * k
    img = to_img(a)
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
    if True:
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
    out = ARGS.get('out', R + '/renders/train_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
