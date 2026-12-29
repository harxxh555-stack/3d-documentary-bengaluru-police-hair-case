"""3dhub 'Lift ki rassi toot jaye toh?' compositor: rendered shots -> graded 1080x1920 frames -> H.264.
Engagement layer: hook title, progress bar, word-pop captions, freeze + NAHI stamp, alarm vignette, speed gauge,
impact flashes/punch-ins, sepia 1854 grade, end CTA + loop.
Usage: python3 lift_compose.py [draft] [to=s] [out=path] [stills=t1,t2]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts'); sys.path.insert(0, '/home/user/projectlift/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from lift_edl import EDL, speed, NSRC as NSRC_
R = '/home/user/projectlift'; FR = R + '/renders/frames/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (90, 230, 120); RD = (255, 64, 56); CYAN = (110, 220, 255); ORG = (255, 150, 40)
TOTAL = int(round(EDL[-1][2] * FPS))
CAPS = [(0.0, 1.02, 'Socho…'), (1.25, 2.37, 'tum lift mein ho,'), (2.55, 3.8, '12th floor pe…'), (3.95, 5.0, 'aur upar se…'), (5.11, 5.83, 'TAK…'), (5.88, 7.24, 'RASSI TOOT GAYI!'), (7.59, 9.62, 'Kya lift seedha neeche gir jaayegi?'), (9.65, 10.46, 'Nahi!'), (10.5, 13.83, 'Aur iska raaz hai… ek chhota sa brake.'), (14.19, 14.96, 'Pehli baat —'), (15.19, 17.42, 'lift ek rassi pe nahi latakti.'), (17.49, 21.03, 'Zyadatar lifts mein 4 se 8 steel ropes hoti hain…'), (21.1, 25.3, 'aur aksar ek-ek rope akeli hi poori lift ka wazan utha sakti hai.'), (25.47, 27.93, 'Par maan lo… saari ropes toot gayi.'), (28.1, 29.6, 'Lift neeche girne lagi…'), (29.63, 31.16, 'speed badhne lagi…'), (31.3, 34.06, 'Upar machine room mein hai ek "Speed Governor".'), (34.09, 36.35, 'Ye lift ki speed pe nazar rakhta hai.'), (36.38, 38.73, 'Jaise hi speed limit se zyada hui…'), (38.76, 39.52, 'KHATAK!'), (39.55, 41.9, 'Governor apni rassi ko jakad leta hai.'), (41.93, 45.66, 'Wo rassi lift ke neeche lage "Safety Gear" ko kheench deti hai…'), (45.69, 49.24, 'aur steel ke jaws… side ki rails ko pakad lete hain!'), (49.32, 51.42, 'Lift kuch hi doori mein ruk jaati hai.'), (51.57, 53.12, 'Aur agar phir bhi kuch hua…'), (53.15, 55.58, 'toh neeche pit mein hote hain buffers.'), (55.64, 57.49, 'Aur ye idea naya nahi hai…'), (57.54, 63.02, '1854 mein Elisha Otis ne logon ke saamne khud apni lift ki rassi katwayi thi…'), (63.05, 64.59, 'aur lift ruk gayi thi!'), (64.69, 66.73, 'Toh agli baar lift mein daro mat…'), (66.86, 68.94, 'bas maintenance check karwate raho!'), (69.03, 69.94, 'Comment karo —'), (69.98, 72.03, 'tum lift mein kabhi phase ho?')]
if 'caps' in ARGS:   # retimed caption file (python literal list) after the VO arrives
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


def with_emoji(im, ch, h=None):
    e = emoji_img(ch, h or int(im.size[1] * 0.62))
    out = Image.new('RGBA', (im.size[0] + e.size[0] + 10, max(im.size[1], e.size[1])), (0, 0, 0, 0))
    out.alpha_composite(im, (0, (out.size[1] - im.size[1]) // 2)); out.alpha_composite(e, (im.size[0] + 4, (out.size[1] - e.size[1]) // 2))
    return out


def title_bar(text, bg=(200, 20, 30), size=56):
    f = font('InterDisplay-Black.otf', size)
    w = int(f.getlength(text)) + 60; h = int(size * 1.65)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=bg + (235,))
    d.text((w / 2, h / 2), text, font=f, fill=(255, 255, 255), anchor='mm')
    return im


def stamp(text, col, size=150, rot=-8):
    f = font('InterDisplay-Black.otf', size)
    w = int(f.getlength(text)) + 80; h = int(size * 1.5)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 7, h - 7), radius=24, outline=col + (255,), width=12, fill=(0, 0, 0, 120))
    d.text((w / 2, h / 2), text, font=f, fill=col + (255,), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 255))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)


PREV = text_img([('PREVIEW', (255, 90, 80)), (' • renders in progress', WHITE)], 30, stroke=0, pad=(16, 8), bg=(0, 0, 0, 170))
LABEL = pill('Simplified 3D explainer  •  designs vary  •  fictional brand')
Y0 = SAFE_TOP + 40


def stack(*ims, gap=-6):
    w = max(i.size[0] for i in ims); h = sum(i.size[1] for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for i in ims:
        out.alpha_composite(i, ((w - i.size[0]) // 2, y)); y += i.size[1] + gap
    return out


HOOK = stack(title_bar('LIFT KI RASSI', size=74), with_emoji(text_img([('TOOT JAYE TOH?', YEL)], 96, stroke=10, pad=(10, 6)), '😨'), gap=8)
INFO = [
    (0.0, 7.5, HOOK, Y0 - 10),
    (7.59, 9.6, with_emoji(text_img([('GIR JAAYEGI?', RD)], 92, stroke=9, pad=(10, 6)), '😱'), Y0),
    (10.5, 13.7, with_emoji(card([('EK CHHOTA SA ', WHITE), ('BRAKE', RD)], 'jo lift ko girne nahi deta', s1=70, s2=40), '🛑'), Y0),
    (14.19, 17.4, text_img([('1 RASSI? ', WHITE), ('NAHI!', GRN)], 84, stroke=8, pad=(10, 6)), Y0),
    (17.49, 21.05, card([('4–8 ', ORG), ('STEEL ROPES', WHITE)], 'zyadatar traction lifts mein', s1=70, s2=40), Y0),
    (21.1, 25.4, with_emoji(card([('1 ROPE ', GRN), ('= POORA WAZAN', WHITE)], 'aksar har rope akeli kaafi hoti hai', s1=62, s2=38), '💪'), Y0),
    (25.47, 31.0, with_emoji(text_img([('SAARI ROPES TOOT GAYI!', RD)], 70, stroke=8, pad=(10, 6)), '⚠️'), Y0),
    (31.3, 36.3, card([('SPEED ', YEL), ('GOVERNOR', WHITE)], 'machine room mein, speed pe nazar', s1=72, s2=40), Y0),
    (36.38, 38.7, text_img([('OVERSPEED!', RD)], 96, stroke=9, pad=(10, 6)), Y0),
    (38.76, 41.6, with_emoji(text_img([('KHATAK! ', YEL), ('LOCK', WHITE)], 92, stroke=9, pad=(10, 6)), '🔒'), Y0),
    (41.93, 45.6, card([('SAFETY ', RD), ('GEAR', WHITE)], 'governor rope lever ko kheenchti hai', s1=76, s2=40), Y0),
    (45.69, 49.1, card([('STEEL JAWS ', YEL), ('→ RAILS', WHITE)], 'wedges rail ko jakad lete hain', s1=66, s2=40), Y0),
    (49.32, 51.5, with_emoji(text_img([('LIFT STOPPED', GRN)], 92, stroke=9, pad=(10, 6)), '✅'), Y0),
    (51.57, 55.45, card([('BUFFERS', ORG)], 'pit mein — last line of safety', s1=80, s2=40), Y0),
    (55.64, 64.55, card([('1854 ', YEL), ('• OTIS DEMO', WHITE)], 'rassi kati… platform ruka', s1=72, s2=40), Y0),
    (64.69, 68.95, with_emoji(text_img([('DARO MAT, ', WHITE), ('CHECK KARWAO', GRN)], 64, stroke=8, pad=(10, 6)), '🛠️'), Y0),
    (69.03, 72.6, with_emoji(text_img([('KABHI PHASE HO?', YEL)], 86, stroke=9, pad=(10, 6)), '👇'), Y0),
]
from lift_edl import t_of, ST
STAMPS = [(9.65, 10.45, stamp('NAHI!', GRN, 170, -8), 0.36), (50.9, 52.0, stamp('STOPPED', GRN, 120, 6), 0.42)]
SHOT_ZOOM = dict(L5=1.32, L6=1.12, L10B=1.12, L12=1.22, L12_2=1.22, TZ=1.15)
HITS = [t_of('L2', 28), t_of('L6', 18), t_of('L8', 24), t_of('TZ', 30), t_of('L10', 30), t_of('L12', 110)]
ALARM = (t_of('L6', 18) - 0.1, t_of('L10', 34))
SEPIA = (ST['L12'], ST['L13'])
FOLLOW_T = 69.03
FOLLOW = pill('Follow karo — aise hi 3D explainers 🔁'.replace('🔁', ''), 30, bg=(200, 20, 30, 230), fg=(255, 255, 255))


def gauge(v, label='SPEED', red=False):
    """semicircle speed gauge, v in 0..1 (>0.8 red zone)."""
    S = 300; im = Image.new('RGBA', (S, S // 2 + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, S - 1, S // 2 + 69), radius=24, fill=(0, 0, 0, 170))
    cx, cy, r = S // 2, S // 2 + 10, S // 2 - 30
    for k in range(41):
        a = math.pi * (1 - k / 40); x0, y0 = cx + math.cos(a) * r, cy - math.sin(a) * r
        x1, y1 = cx + math.cos(a) * (r - (18 if k % 5 == 0 else 9)), cy - math.sin(a) * (r - (18 if k % 5 == 0 else 9))
        d.line((x0, y0, x1, y1), fill=(255, 70, 60, 255) if k >= 32 else (230, 230, 230, 255), width=4 if k % 5 == 0 else 2)
    a = math.pi * (1 - min(1.0, v)); d.line((cx, cy, cx + math.cos(a) * (r - 24), cy - math.sin(a) * (r - 24)), fill=(255, 212, 0, 255), width=7)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(255, 212, 0, 255))
    f = font('InterDisplay-Black.otf', 34)
    d.text((cx, cy + 36), 'OVERSPEED' if red else label, font=f, fill=(255, 70, 60) if red else (255, 255, 255), anchor='mm')
    return im


def speed_v(t):
    a0, sn, g, k, j, e = ST['L6'], t_of('L6', 18), ST['L7'], t_of('L8', 24), t_of('L10', 30), ST['L10B']
    if a0 <= t < sn:
        return 0.35
    if sn <= t < g:
        return 0.35 + 0.5 * (t - sn) / (g - sn)
    if g <= t < k:
        return 0.85 + 0.12 * min(1, (t - g) / (k - g))
    if k <= t < e:
        return max(0.0, 0.97 * (1 - (t - j) / 2.5)) if t > j else 0.97
    return None


def bloom_grain(a, gf, amt=2.4):
    lum = a.mean(2, keepdims=True)
    hi = np.clip((lum - 175) / 70, 0, 1) * a
    sm = Image.fromarray(np.clip(hi, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(12))
    a = a + 0.45 * np.asarray(sm.resize((W, H), Image.BILINEAR)).astype(np.float32)
    g = np.random.default_rng(gf).normal(0, amt, (H // 2, W // 2, 1)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    return a + g


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
RADIAL = np.clip((((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) ** 0.5 - 0.55, 0, 1)[..., None]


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
        k_ = len(pr) - 1 if mode == 'freeze' else min(len(pr) - 1, int(len(pr) * min(0.999, lt / dur)))
        return Image.open(FR + 'probe_' + d + '/' + pr[k_]).convert('RGB').resize((648, 1152), Image.BICUBIC)
    n = nframes(d)
    if n:
        return load(FR + d, min(n, sf))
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
    elif mode == 'hold':
        sf = min(NSRC_[d], f0 + lf)
    else:
        sf = f0
    src = src_frame(d, sf, lt, dur, mode)
    if blend is not None and os.path.exists(FR + d + '/%04d.jpg' % blend[0]) and os.path.exists(FR + d + '/%04d.jpg' % sf):
        src = Image.blend(src, load(FR + d, blend[0]), blend[1])
    zm = 1.02 * SHOT_ZOOM.get(nm, 1.0)
    if mode == 'freeze':
        zm *= 1.0 + 0.14 * math.sin(min(1, lt / dur) * math.pi / 2)
    hit = min([t - h for h in HITS if 0 <= t - h < 0.5], default=None)
    if hit is not None:
        zm *= 1.0 + 0.07 * math.exp(-hit / 0.12)
    dx = 6 * math.sin(t * 0.9 + 1.3) + 2.5 * math.sin(t * 2.3 + 0.4)
    dy = 4 * math.sin(t * 0.7 + 2.1) + 2 * math.sin(t * 1.9 + 1.0)
    if hit is not None:
        k = 18 * math.exp(-hit / 0.15)
        dx += k * math.sin(gf * 2.7); dy += k * math.cos(gf * 3.3)
    a = base_grade(src, gf, zoom=zm, dx=dx, dy=dy)
    if SEPIA[0] <= t < SEPIA[1]:
        a = desat(a, 0.85, (1.12, 0.98, 0.78))
        a = bloom_grain(a, gf, 7.0)
        rnd = np.random.default_rng(gf)
        for _ in range(2):   # film scratches
            x = int(rnd.uniform(0, W)); a[:, x:x + 2] = a[:, x:x + 2] * 0.6 + 120
        a *= (0.93 + 0.07 * math.sin(gf * 1.7))
    else:
        a = bloom_grain(a, gf)
    if mode == 'freeze':
        k = min(1, lt / 0.2)
        a = desat(a, 0.65 * k, (1.0, 0.97, 1.05))
        if lt < 0.08:
            a = a * 0.35 + 255 * 0.65
    if ALARM[0] <= t < ALARM[1]:
        p = 0.5 + 0.5 * math.sin((t - ALARM[0]) * 2 * math.pi * 1.6)
        a = a * (1 - RADIAL * 0.35) + RADIAL * np.array([255, 20, 10], np.float32) * (0.12 + 0.18 * p)
    if hit is not None and hit < 0.1:
        a = a * 0.4 + 255 * 0.6
    if gf >= TOTAL - 8:
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(src_frame('L1', 1, 0, 1, ''), 0, zoom=1.02) * k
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
    for t0, t1, im, yf in STAMPS:
        if t0 <= t < t1:
            u = min(1, (t - t0) / 0.18); sc = 1.6 - 0.6 * u
            im2 = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS)
            im2.putalpha(im2.getchannel('A').point(lambda v: int(v * min(1, u * 1.5))))
            img.alpha_composite(im2, ((W - im2.size[0]) // 2, int(H * yf) - im2.size[1] // 2))
    v = speed_v(t)
    if v is not None:
        red = v > 0.8 and t < t_of('L8', 24)
        g = gauge(v, red=red and int(t * 4) % 2 == 0)
        img.alpha_composite(g, (W - g.size[0] - 30, int(H * 0.47)))
    cap = caption_at(t)
    if cap is not None:
        img.alpha_composite(cap, ((W - cap.size[0]) // 2, int(H * 0.70)))
    if t >= FOLLOW_T:
        img.alpha_composite(FOLLOW, ((W - FOLLOW.size[0]) // 2, H - 228))
    img.alpha_composite(LABEL, ((W - LABEL.size[0]) // 2, H - 150))
    # progress bar (retention)
    d = ImageDraw.Draw(img)
    d.rectangle((0, SAFE_TOP - 12, W, SAFE_TOP - 4), fill=(255, 255, 255, 60))
    d.rectangle((0, SAFE_TOP - 12, int(W * gf / TOTAL), SAFE_TOP - 4), fill=(255, 212, 0, 255))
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
    out = ARGS.get('out', R + '/renders/lift_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
