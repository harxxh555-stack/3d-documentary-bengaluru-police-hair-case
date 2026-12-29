"""3dhub KAUWA ATM compositor: rendered shots -> graded 1080x1920 -> H.264.
Usage: python3 crow_compose.py [draft] [to=s] [out=path] [stills=t1,t2]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts'); sys.path.insert(0, '/home/user/projectcrow/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from crow_edl import EDL, NEED, speed, NSRC as NSRC_, t_of, ST, EN, W as TW, VO, AT
R = '/home/user/projectcrow'; FR = R + ('/renders/frames/' if 'draft' in sys.argv else '/renders/sr/')   # real in-between frames, sharpened to 1080x1920
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (70, 235, 120); RD = (255, 60, 52); ORG = (255, 150, 40); CYAN = (110, 210, 255); GREY = (185, 185, 185)
TOTAL = int(round(EDL[-1][2] * FPS))
# (start, end) in seconds of the recording; TW() maps them to the reel
CAPS = [(0.0, 1.98, 'Ye kauwa roz ek SIKKA laata hai…'), (2.2, 4.33, 'aur badle mein MOONGFALI le jaata hai!'), (4.72, 5.09, 'Trick?'), (5.53, 7.43, 'Pehle dabbe mein FREE moongfali rakho.'),
        (7.81, 8.92, 'Phir dhakkan BAND…'), (9.1, 10.68, 'aur paas mein sikke chhod do.'), (11.08, 13.7, 'Kauwa GALTI SE ek sikka andar girata hai…'), (13.97, 15.08, 'aur moongfali BAHAR!'),
        (15.29, 16.98, 'Bas! Dimaag mein baith gaya.'), (17.27, 17.95, 'Sikka do,'), (18.1, 18.8, 'moongfali lo!'), (19.14, 20.25, 'Ab sikke HATA do…'), (20.56, 22.34, 'toh woh KHUD sadak se dhoondh ke laayega!'),
        (22.93, 24.94, 'Phir aati hai uski poori GANG!'), (25.29, 25.87, 'Par ek din…'), (26.25, 27.37, 'dabbe mein sikke NAHI,'), (27.71, 28.5, 'AKHBAAR nikla!'), (28.79, 29.51, 'Mazaak nahi!'),
        (29.82, 31.62, '2018 ki ek STUDY mein'), (31.62, 32.9, 'kauwon ne machine ke liye'), (32.9, 34.08, 'SAHI SIZE ka kaagaz'), (34.08, 35.01, 'KHUD phaada tha!'), (35.41, 36.4, 'Toh smart kaun?'), (36.77, 37.04, 'TUM…'), (37.38, 38.08, 'ya KAUWA?')]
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
HOOK = big([('KAUWA ', WHITE), ('KAMATA HAI?!', YEL)], 100, stroke=12); HOOKB = title_bar('ROZ EK SIKKA!', bg=(200, 20, 30), size=70)
DEAL = with_emoji(big([('1 SIKKA = ', WHITE), ('1 MOONGFALI', YEL)], 78), '🥜')
S1 = stack(title_bar('STEP 1', bg=(200, 20, 30), size=52), with_emoji(big([('FREE ', GRN), ('MOONGFALI', WHITE)], 100, stroke=12), '🥜'), gap=2)
_s = stack(title_bar('STEP 1', bg=(200, 20, 30), size=52), with_emoji(big([('FREE!', GRN)], 140, stroke=14), '🥜'), gap=2); S1K = Image.new('RGBA', (980, _s.size[1]), (0, 0, 0, 0)); S1K.alpha_composite(_s, (40, 0))      # left side, clear of the face
S2 = stack(title_bar('STEP 2', bg=(200, 20, 30), size=52), big([('DHAKKAN ', WHITE), ('BAND!', RD)], 104, stroke=12), gap=2)
S2B = stack(title_bar('STEP 2', bg=(200, 20, 30), size=52), big([('SIKKE ', YEL), ('BAAHAR', WHITE)], 104, stroke=12), gap=2)
OOPS = stamp('OOPS!', YEL, 150, -7)
OUT = with_emoji(big([('MOONGFALI ', WHITE), ('BAHAR!', GRN)], 100, stroke=12), '🥜')
BRAIN = with_emoji(big([('SEEKH ', WHITE), ('GAYA!', GRN)], 118, stroke=13), '🧠')
KHUD = with_emoji(big([('KHUD ', YEL), ('DHOONDHA!', WHITE)], 104, stroke=12), '👀')
DELIV = with_emoji(title_bar('HOME DELIVERY', bg=(18, 120, 60), size=72), '💰')
GANG = stamp('POORI GANG!', YEL, 128, -5)
KYA = big([('YE KYA ', WHITE), ('DAALA?!', RD)], 112, stroke=13)
AKH = stamp('AKHBAAR?!', RD, 140, 5)
STUDY = card([('ASLI STUDY', YEL), (' • 2018', WHITE)], 'New Caledonian kauwe', s1=60, s2=40)
SIZE = stack(card([('ASLI STUDY', YEL), (' • 2018', WHITE)], 'New Caledonian kauwe', s1=60, s2=40), with_emoji(title_bar('SAHI SIZE KA KAAGAZ', bg=(18, 120, 60), size=58), '✅'), gap=10)
QUIZ = card([('SMART KAUN?', WHITE)], [('TUM ya KAUWA', YEL)], s1=76, s2=70)
A_, B_ = ST, EN
SHUT = t_of('K5', 16); OOP = t_of('K6B', 13); GRAB = t_of('K2', 27); COINHIT = t_of('K7', 12); LOOK = t_of('K11', 20); SHOCK = t_of('K13', 16); POST_ = t_of('K14', 88); TEAR0 = t_of('K14', 12); PICK = t_of('K9', 36); DROPC = t_of('K1', 22)
INFO = [(0.0, B_['K1'], HOOK, Y0), (0.0, 1.05, HOOKB, Y0 + HOOK.size[1] + 2), (A_['K2'] + 0.05, B_['K2'], DEAL, Y0), (A_['K3'] + 0.05, B_['K3'], S1K, Y0), (A_['K4'] + 0.02, B_['K4'], S1, Y0), (A_['K5'] + 0.1, AT[5], S2, Y0), (AT[5], B_['K5'], S2B, Y0), (AT[7] - 0.05, B_['K7'], OUT, Y0),
        (TW(16.4), B_['K8'], BRAIN, Y0), (A_['K1B'] + 0.03, B_['K2B'], DEAL, Y0), (PICK, B_['K9'], KHUD, int(1920 * 0.615)), (A_['K10'] + 0.05, B_['K10'], DELIV, Y0), (A_['K12'] + 0.05, B_['K12'], KYA, Y0), (A_['K14'] + 0.1, POST_, STUDY, Y0), (POST_, B_['K14B'], SIZE, Y0), (A_['K15'] + 0.15, B_['K15'] - 0.27, QUIZ, Y0)]
STAMPS = [(OOP, B_['K6B'], OOPS, 0.62), (A_['K7'], AT[7] - 0.05, OOPS, 0.165), (LOOK - 0.3, B_['K11'], GANG, 0.175), (SHOCK, B_['K13'], AKH, 0.185)]
HITS = [TW(28.77) - 0.03, A_['K2'], A_['K3'], SHUT, OOP, A_['K7'], A_['K8'], A_['K1B'], A_['K2B'], A_['K9'], A_['K10'], A_['K11'], A_['K12'], SHOCK, A_['K14'], A_['K14B'], A_['K15']]
GLITCHES = []
DANGER = [(SHOCK, B_['K13'])]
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


PUNCH = {'K14': (1.2, 0.56, 0.45), 'K14B': (1.45, 0.47, 0.47), 'K13B': (1.5, 0.5, 0.45)}      # zoom, centre x, centre y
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
    if nm in ('K13', 'K3') and sf == 1:
        src = src_frame(d, 2, lt, dur, mode)      # frame 1 has a motion-blur smear on the arm
    pz = PUNCH.get('K13B' if nm == 'K13' and t >= TW(28.77) - 0.03 else nm)
    if pz:
        z_, cx, cy = pz; w_, h_ = src.size; x0 = min(max(cx - 0.5 / z_, 0), 1 - 1 / z_) * w_; y0 = min(max(cy - 0.5 / z_, 0), 1 - 1 / z_) * h_
        src = src.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w_ / z_, y0 + h_ / z_))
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
        a = a * 0.72 + 255 * 0.28
    if gf >= TOTAL - 8:
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(src_frame('K1', 1, 0, 1, ''), 0, zoom=1.02) * k
    img = to_img(a)
    for t0, t1, im, y in INFO:
        if t0 <= t < t1:
            tq = 1.0 if t0 == 0 else t - t0      # the opening title is complete on frame 1
            k = min(1, tq / 0.12, 1 if any(abs(t1 - c) < 0.02 for c in ST.values()) else (t1 - t) / 0.12)   # hold to the cut
            sc = 0.82 + 0.18 * min(1, tq / 0.12)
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
    out = ARGS.get('out', R + '/renders/crow_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
