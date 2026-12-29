"""3dhub 'KBC 1 crore ki reality' compositor: rendered shots -> 1080x1920 graded frames -> H.264.
Captions = VO script (word-by-word), top info cards, '3D parody' label + watermark. Freeze-frame on 'Par ruko'.
Usage: python3 kbc_compose.py [draft] [to=s] [out=path] [stills=t1,t2]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts'); sys.path.insert(0, '/home/user/projectkbc/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from kbc_edl import EDL, speed, NSRC as NSRC_
R = '/home/user/projectkbc'; FR = R + '/renders/frames/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (90, 230, 120); RD = (255, 64, 56); CYAN = (110, 220, 255)
TOTAL = int(round(EDL[-1][2] * FPS))
# planned caption timing (retime to VO)
CAPS = [(0.05, 2.9, 'Bhai ne KBC mein… EK CRORE jeet liya!'), (3.16, 4.3, 'EK CRORE!'),
        (5.01, 5.45, 'Par ruko…'), (6.0, 7.15, 'ghar kitna paisa jaata hai?'), (7.65, 8.75, 'Chalo dekhte hain.'),
        (9.24, 12.0, 'Game show ki jeet pe seedha 30% tax.'), (12.36, 14.09, 'Koi chhoot nahi, koi bahana nahi.'),
        (14.58, 16.84, 'Toh ek crore mein se 30 lakh…'), (17.18, 18.78, 'paise milne se pehle hi kat jaate hain.'),
        (19.39, 20.98, 'Isko kehte hain TDS.'), (21.55, 23.67, 'Aur kahani yahin khatam nahi hoti…'),
        (24.15, 25.56, 'Upar se surcharge…'), (25.9, 26.7, '3 lakh!'), (27.08, 28.47, 'Aur 4% cess…'),
        (28.86, 30.45, '1 lakh 32 hazaar!'), (30.89, 31.6, 'Total tax?'), (31.92, 33.67, 'Lagbhag 34 lakh!'),
        (34.07, 36.6, 'Matlab cheque pe likha "Ek crore"…'), (36.87, 38.13, 'aur account mein aaye sirf…'),
        (38.4, 39.95, '65 lakh 68 hazaar!'), (40.41, 41.16, 'Crorepati?'), (41.46, 42.35, 'Nahi bhai…'),
        (42.63, 43.99, '"65 lakh-pati"!'), (44.44, 46.54, 'Aur agar koi poore 7 crore jeet le?'),
        (47.42, 49.95, 'Toh tax, surcharge, cess milake…'), (50.23, 53.46, '2.7 crore se bhi zyada sarkar ke paas!'),
        (53.91, 55.89, 'Toh asli crorepati kaun bana?'), (56.31, 57.06, 'SARKAR!'),
        (57.54, 60.23, 'Comment karo, tum jeet ke paison ka kya karoge?')]
CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from kbc_edl import EDL, speed, NSRC as NSRC_
R = '/home/user/projectkbc'; FR = R + '/renders/frames/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (90, 230, 120); RD = (255, 64, 56); CYAN = (110, 220, 255)
TOTAL = int(round(EDL[-1][2] * FPS))
# planned caption timing (retime to VO)
CAPS = [(0.15, 2.3, 'Bhai ne KBC mein EK CRORE jeet liya!'), (2.4, 3.9, 'EK CRORE!'),
        (4.05, 5.6, 'Par ruko… ghar kitna paisa jaata hai?'), (5.7, 7.8, 'Chalo dekhte hain.'),
        (7.95, 10.0, 'Game show ki jeet pe seedha 30% tax.'), (10.05, 11.9, 'Koi chhoot nahi, koi bahana nahi.'),
        (12.05, 15.2, 'Ek crore mein se 30 lakh, paise milne se pehle hi kat jaate hain.'), (15.3, 16.9, 'Isko kehte hain TDS.'),
        (17.05, 19.1, 'Aur kahani yahin khatam nahi hoti…'), (19.3, 21.9, 'Upar se surcharge… 3 lakh!'),
        (22.3, 24.9, 'Aur 4% cess… 1 lakh 32 hazaar!'), (25.0, 26.6, 'Total tax? Lagbhag 34 lakh!'),
        (26.8, 29.0, 'Cheque pe likha "Ek crore"…'), (29.2, 32.0, 'aur account mein aaye sirf 65 lakh 68 hazaar!'),
        (32.3, 33.6, 'Crorepati? Nahi bhai…'), (33.7, 35.3, '"65 lakh-pati"!'),
        (35.5, 37.6, 'Aur agar koi poore 7 crore jeet le?'), (37.8, 41.5, 'Tax, surcharge, cess milake… 2.7 crore se bhi zyada sarkar ke paas!'),
        (41.8, 43.6, 'Toh asli crorepati kaun bana?'), (43.7, 45.2, 'SARKAR!'),
        (45.4, 48.7, 'Comment karo, tum jeet ke paison ka kya karoge?')]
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


def pill(t, size=28, bg=(0, 0, 0, 175)):
    f = font('Inter-SemiBold.otf', size)
    w = int(f.getlength(t)) + 40; h = int(size * 1.85)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg)
    d.text((w / 2, h / 2), t, font=f, fill=(242, 242, 242), anchor='mm')
    return im


LABEL = pill('3D parody explainer  •  approx figures  •  prop notes, fictional show')
PREV = text_img([('PREVIEW', (255, 90, 80)), (' • renders in progress', WHITE)], 30, stroke=0, pad=(16, 8), bg=(0, 0, 0, 170))


def with_emoji(im, ch, h=None):
    e = emoji_img(ch, h or int(im.size[1] * 0.62))
    out = Image.new('RGBA', (im.size[0] + e.size[0] + 10, max(im.size[1], e.size[1])), (0, 0, 0, 0))
    out.alpha_composite(im, (0, (out.size[1] - im.size[1]) // 2)); out.alpha_composite(e, (im.size[0] + 4, (out.size[1] - e.size[1]) // 2))
    return out


def title_bar(text, bg=(200, 20, 30)):
    f = font('InterDisplay-Black.otf', 56)
    w = int(f.getlength(text)) + 60
    im = Image.new('RGBA', (w, 92), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 91), radius=14, fill=bg + (235,))
    d.text((w / 2, 46), text, font=f, fill=(255, 255, 255), anchor='mm')
    return im


Y0 = SAFE_TOP + 40
INFO = [
    (0.1, 4.9, with_emoji(title_bar('KBC: 1 CRORE KI REALITY'), '🤔'), Y0),
    (4.95, 9.05, with_emoji(text_img([('GHAR KITNA ', WHITE), ('JAATA HAI?', YEL)], 74, stroke=8, pad=(10, 6)), '🤔'), Y0),
    (10.6, 14.4, text_img([('FLAT ', WHITE), ('30% TAX', RD)], 84, stroke=8, pad=(10, 6)), Y0),
    (15.3, 21.25, card([('₹30 LAKH ', RD), ('= TDS', WHITE)], 'paisa milne se pehle hi kat', s1=70, s2=40), Y0),
    (24.15, 31.8, card([('SURCHARGE ', YEL), ('+ ', WHITE), ('CESS', YEL)], '+₹3 L   +₹1.32 L', s1=66, s2=46), Y0),
    (31.9, 34.0, text_img([('TAX ≈ ', WHITE), ('₹34.32 LAKH', RD)], 78, stroke=8, pad=(10, 6)), Y0),
    (38.4, 40.3, text_img([('HAATH MEIN: ', WHITE), ('₹65.68 L', GRN)], 76, stroke=8, pad=(10, 6)), Y0),
    (42.6, 44.3, with_emoji(text_img([('65 LAKH-PATI', YEL)], 82, stroke=8, pad=(10, 6)), '😂'), Y0),
    (44.45, 53.6, card([('₹7 CRORE ', YEL), ('→ ', WHITE), ('₹2.7 CR+ TAX', RD)], 'surcharge slab badi, tax bhi bada', s1=60, s2=38), Y0),
    (53.9, 57.4, with_emoji(text_img([('ASLI CROREPATI = ', WHITE), ('SARKAR', YEL)], 66, stroke=8, pad=(10, 6)), '😂'), Y0),
    (57.5, 60.9, with_emoji(text_img([('TUM KYA KAROGE?', YEL)], 80, stroke=8, pad=(10, 6)), '👇'), Y0),
]
FOOT = pill('figures approx; actual tax depends on total income & slab', 24)


def bloom_grain(a, gf):
    lum = a.mean(2, keepdims=True)
    hi = np.clip((lum - 175) / 70, 0, 1) * a
    sm = Image.fromarray(np.clip(hi, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(12))
    a = a + 0.45 * np.asarray(sm.resize((W, H), Image.BILINEAR)).astype(np.float32)
    g = np.random.default_rng(gf).normal(0, 2.4, (H // 2, W // 2, 1)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    return a + g


def shot_at(gf):
    t = gf / FPS
    for nm, a, b, d, f0, mode in EDL:
        if a <= t < b or nm == EDL[-1][0]:
            return nm, d, f0, mode, gf - int(round(a * FPS)), t - a, b - a


def nframes(d):
    return len([x for x in os.listdir(FR + d) if x.endswith('.jpg')]) if os.path.isdir(FR + d) else 0


def src_frame(d, sf, lt, dur, mode):
    if os.path.exists(FR + d + '/%04d.jpg' % sf):
        return load(FR + d, sf)
    if DRAFT and os.path.isdir(FR + 'probe_' + d):
        pr = sorted(x for x in os.listdir(FR + 'probe_' + d) if x.endswith('.jpg'))
        k_ = len(pr) - 1 if mode == 'freeze' else min(len(pr) - 1, int(len(pr) * min(0.999, lt / dur)))
        return Image.open(FR + 'probe_' + d + '/' + pr[k_]).convert('RGB').resize((648, 1152), Image.BICUBIC)
    n = nframes(d)
    if n:
        return load(FR + d, n)
    return Image.new('RGB', (648, 1152), (5, 8, 25))


def frame_at(gf):
    t = gf / FPS
    nm, d, f0, mode, lf, lt, dur = shot_at(gf)
    blend = None
    if mode == 'fit':
        sp = speed(nm); fs_ = f0 + lf * sp; sf = int(fs_); fr_ = fs_ - sf
        nmax = NSRC_[d]
        if sf >= nmax:
            sf = nmax; fr_ = 0
        if fr_ > 0.05:
            blend = (sf + 1, fr_)
    else:
        sf = f0 if mode == 'freeze' else f0 + lf
    src = src_frame(d, sf, lt, dur, mode)
    if blend is not None and os.path.exists(FR + d + '/%04d.jpg' % blend[0]) and os.path.exists(FR + d + '/%04d.jpg' % sf):
        src = Image.blend(src, load(FR + d, blend[0]), blend[1])
    zm = 1.0
    if mode == 'freeze':
        zm = 1.0 + 0.12 * math.sin(min(1, lt / dur) * math.pi / 2)
    if mode == 'hold':
        zm = 1.0 + 0.05 * lt / dur
    dx = 6 * math.sin(t * 0.9 + 1.3) + 2.5 * math.sin(t * 2.3 + 0.4)
    dy = 4 * math.sin(t * 0.7 + 2.1) + 2 * math.sin(t * 1.9 + 1.0)
    zm *= 1.02
    # punch-in on number reveals (subtle)
    a = base_grade(src, gf, zoom=zm, dx=dx, dy=dy)
    a = bloom_grain(a, gf)
    if mode == 'freeze':
        k = min(1, lt / 0.2)
        a = desat(a, 0.6 * k, (1.0, 0.98, 1.06))
        if lt < 0.08:
            a = a * 0.35 + 255 * 0.65
    if gf >= TOTAL - 8:
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(src_frame('K1', 1, 0, 1, ''), 0, zoom=1.02) * k
    img = to_img(a)
    for t0, t1, im, y in INFO:
        if t0 <= t < t1:
            k = min(1, (t - t0) / 0.15, (t1 - t) / 0.15)
            sc = 0.85 + 0.15 * min(1, (t - t0) / 0.15)
            im2 = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS) if sc < 1 else im.copy()
            if im2.size[0] > W - 60:
                im2 = im2.resize((W - 60, int(im2.size[1] * (W - 60) / im2.size[0])), Image.LANCZOS)
            im2.putalpha(im2.getchannel('A').point(lambda v: int(v * k)))
            img.alpha_composite(im2, ((W - im2.size[0]) // 2, y))
    cap = caption_at(t)
    if cap is not None:
        img.alpha_composite(cap, ((W - cap.size[0]) // 2, int(H * 0.70)))
    if 9.1 <= t < 44.3:
        img.alpha_composite(FOOT, ((W - FOOT.size[0]) // 2, H - 222))
    img.alpha_composite(LABEL, ((W - LABEL.size[0]) // 2, H - 150))
    if DRAFT:
        img.alpha_composite(PREV, (30, SAFE_TOP - PREV.size[1] - 20))
    img.alpha_composite(WMBG, (W - WMBG.size[0] - 30, SAFE_TOP - WMBG.size[1] - 20))
    return img.convert('RGB')


def main():
    if 'stills' in ARGS:
        os.makedirs(R + '/qc/stills', exist_ok=True)
        for s in ARGS['stills'].split(','):
            frame_at(min(TOTAL - 1, int(float(s) * FPS))).save(R + '/qc/stills/t%05.2f.jpg' % float(s), quality=88)
        return
    t_to = float(ARGS.get('to', TOTAL / FPS)); f1 = min(TOTAL, int(round(t_to * FPS)))
    out = ARGS.get('out', R + '/renders/kbc_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
