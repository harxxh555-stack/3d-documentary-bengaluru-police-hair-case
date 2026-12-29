"""3dhub 'ATM kaise kaam karta hai?' compositor: rendered shots -> 1080x1920 graded frames -> H.264.
Captions = the VO script (word-by-word yellow inside the safe zone); info cards; chat bubbles; tracked part labels on
the x-ray shots; '3D explainer • simplified' label + 3dhub watermark on every frame. Freeze-frame after the bloom.
Usage: python3 atm_compose.py [draft] [to=s] [out=path] [stills=t1,t2]"""
import os, sys, subprocess, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
R = '/home/user/projectatm'; FR = R + '/renders/frames/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (90, 230, 120); RD = (255, 64, 56); CYAN = (110, 220, 255)

# (name, start_s, end_s, source dir, first source frame, mode)
EDL = [('H1', 0.0, 3.0, 'H1', 1, ''), ('H2', 3.0, 4.9, 'H2', 1, ''), ('H3', 4.9, 5.8, 'H3', 1, 'fast'),
       ('FRZ', 5.8, 9.1, 'H3', 45, 'freeze'),
       ('X1', 9.1, 13.3, 'X1', 1, ''), ('X2', 13.3, 16.5, 'X2', 1, ''), ('X3', 16.5, 21.85, 'X3', 1, ''),
       ('X4', 21.85, 26.5, 'X4', 1, ''), ('X5', 26.5, 30.5, 'X5', 1, ''), ('X6', 30.5, 34.2, 'X6', 1, ''),
       ('X7', 34.2, 37.45, 'X7', 1, ''), ('H5', 37.45, 39.95, 'H5', 18, ''), ('H6', 39.95, 44.45, 'H6', 1, ''),
       ('H7', 44.45, 49.7, 'H7', 1, 'hold')]
TOTAL = int(round(EDL[-1][2] * FPS))
VO_OFF = 1.38          # VO file time + VO_OFF = video time (timings measured from the VO pauses)
CAPS = [(3.30, 4.05, 'Card daala…'), (4.35, 5.4, 'aur paisa haath mein.'), (5.81, 6.6, 'Par ruko…'),
        (6.96, 8.5, 'ye paanch second mein hua kaise?'), (9.20, 11.15, 'ATM asal mein ek computer hai…'),
        (11.36, 13.0, 'jiske neeche ek tijori lagi hai.'), (13.37, 16.0, 'Card ki chip se ATM tumhara account padhta hai.'),
        (16.56, 17.75, 'PIN wahin lock ho jaata hai,'), (17.93, 18.95, 'scrambled code mein.'),
        (19.48, 21.4, 'ATM ko bhi nahi pata tumhara PIN kya hai!'), (21.92, 24.1, 'Phir ATM tumhare bank ko message bhejta hai:'),
        (26.60, 27.6, 'Bank check karta hai,'), (27.82, 28.95, 'aur do second mein jawab:'),
        (30.62, 32.05, 'Andar note-boxes hote hain.'), (32.45, 34.1, 'Machine ek-ek note uthati hai…'),
        (34.28, 37.1, '…aur sensor check karta hai ki do note chipak ke toh nahi aa gaye.'), (37.53, 38.25, 'Note bahar.'),
        (38.43, 39.8, 'Account se paisa minus.'), (40.09, 41.5, 'Aur agar paisa lena bhool gaye?'),
        (41.77, 44.1, 'Kai ATM wapas kheench lete hain!'), (44.57, 45.95, 'Toh agli baar card daalo…'), (46.23, 46.9, 'yaad rakhna,'),
        (47.24, 49.0, 'andar poori duniya chal rahi hai.')]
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


def label2():
    f = font('Inter-SemiBold.otf', 28)
    t = '3D explainer  •  simplified  •  prop notes, fictional bank'
    w = int(f.getlength(t)) + 40
    im = Image.new('RGBA', (w, 52), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 51), radius=26, fill=(0, 0, 0, 175))
    d.text((w / 2, 26), t, font=f, fill=(242, 242, 242), anchor='mm')
    return im


LABEL = label2()
PREV = text_img([('PREVIEW', (255, 90, 80)), (' • renders in progress', WHITE)], 30, stroke=0, pad=(16, 8), bg=(0, 0, 0, 170))


def with_emoji(im, ch, h=None):
    e = emoji_img(ch, h or int(im.size[1] * 0.62))
    out = Image.new('RGBA', (im.size[0] + e.size[0] + 10, max(im.size[1], e.size[1])), (0, 0, 0, 0))
    out.alpha_composite(im, (0, (out.size[1] - im.size[1]) // 2)); out.alpha_composite(e, (im.size[0] + 4, (out.size[1] - e.size[1]) // 2))
    return out


def bubble(text, col_bg, col_fg=(20, 20, 24), left=True, who=None):
    f = font('InterDisplay-Black.otf', 54); fw = font('Inter-SemiBold.otf', 30)
    tw = int(f.getlength(text)); w = tw + 70; h = 112 + (40 if who else 0)
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y0 = 40 if who else 0
    if who:
        d.text((24 if left else w - 10, 18), who, font=fw, fill=(235, 235, 235), anchor='lm' if left else 'rm', stroke_width=3, stroke_fill=(0, 0, 0))
    d.rounded_rectangle((0, y0, w, y0 + 100), radius=38, fill=col_bg)
    tx = 34 if left else w - 34
    d.polygon([(tx - 14, y0 + 92), (tx + 14, y0 + 92), (tx - 22 if left else tx + 22, y0 + 128)], fill=col_bg)
    d.text((w / 2, y0 + 50), text, font=f, fill=col_fg, anchor='mm')
    return im


def tag(text, col=YEL):
    f = font('Inter-Bold.otf', 34)
    w = int(f.getlength(text)) + 36
    im = Image.new('RGBA', (w, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 55), radius=14, fill=(8, 8, 12, 200)); d.rectangle((0, 10, 5, 45), fill=col)
    d.text((w / 2 + 3, 28), text, font=f, fill=(255, 255, 255), anchor='mm')
    return im


INFO = [
    (5.85, 9.05, with_emoji(text_img([('5 SECOND MEIN ', WHITE), ('KAISE?', YEL)], 76, stroke=8, pad=(10, 6)), '🤔'), SAFE_TOP + 40),
    (9.2, 13.25, text_img([('ATM = ', WHITE), ('COMPUTER', CYAN), (' + ', WHITE), ('TIJORI', YEL)], 70, stroke=8, pad=(10, 6)), SAFE_TOP + 40),
    (13.4, 16.45, card('CHIP', 'card ka data padha gaya', c1=YEL, c2=WHITE, s1=66, s2=40), SAFE_TOP + 40),
    (16.6, 21.8, with_emoji(text_img([('PIN ', WHITE), ('ENCRYPTED', GRN)], 76, stroke=8, pad=(10, 6)), '🔒'), SAFE_TOP + 40),
    (21.95, 26.45, text_img([('ATM ', YEL), ('→', WHITE), (' YOUR BANK', GRN)], 76, stroke=8, pad=(10, 6)), SAFE_TOP + 40),
    (26.6, 30.45, card([('BANK SERVER', WHITE)], 'balance check', s1=62, s2=40), SAFE_TOP + 40),
    (30.6, 34.15, card('NOTE CASSETTES', 'ek-ek note pick', c1=YEL, c2=WHITE, s1=62, s2=40), SAFE_TOP + 40),
    (34.3, 37.4, with_emoji(text_img([('DOUBLE NOTE? ', WHITE), ('REJECT', RD)], 72, stroke=8, pad=(10, 6)), '❌'), SAFE_TOP + 40),
    (38.4, 39.9, card([('ACCOUNT: ', WHITE), ('− PAISA', RD)], s1=66), SAFE_TOP + 40),
    (41.7, 44.4, with_emoji(text_img([('PAISA ', WHITE), ('WAPAS ANDAR', YEL)], 76, stroke=8, pad=(10, 6)), '😂'), SAFE_TOP + 40),
]
BUBBLES = [(24.4, 26.4, bubble('Bhai, isme paisa hai kya?', (255, 255, 255), left=True, who='ATM'), 0.07, 0.55),
           (29.2, 30.45, bubble('Haan, de do.', (110, 230, 140), left=False, who='BANK'), 0.40, 0.55)]
LBLS = {}
for k in ('X1', 'X2', 'X4', 'X6', 'X7'):
    p = R + '/renders/labels_%s.json' % k
    if os.path.exists(p):
        LBLS[k] = json.load(open(p))
LBL_SHOW = {'X1': {'COMPUTER': 0.3, 'CARD READER': 0.9, 'PIN PAD': 1.5, 'TIJORI (SAFE)': 2.1, 'CASH CASSETTES': 2.6},
            'X2': {'CHIP': 0.8, 'COMPUTER': 1.6}, 'X4': {'ATM': 0.2, 'YOUR BANK': 0.5, 'PACKET': 1.4},
            'X6': {'PICK ARM': 0.6, 'CASH CASSETTES': 0.3}, 'X7': {'SENSOR': 0.4, 'REJECT BIN': 2.3}}
TAGS = {}
NOTE_F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 70)


def note_img(ch, a):
    im = Image.new('RGBA', (100, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((50, 55), ch, font=NOTE_F, fill=(255, 230, 90, int(255 * a)), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, int(200 * a)))
    return im


def bloom_grain(a, gf):
    """soft highlight glow (lens bloom) + fine film grain"""
    lum = a.mean(2, keepdims=True)
    hi = np.clip((lum - 185) / 70, 0, 1) * a
    sm = Image.fromarray(np.clip(hi, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10))
    a = a + 0.32 * np.asarray(sm.resize((W, H), Image.BILINEAR)).astype(np.float32)
    g = np.random.default_rng(gf).normal(0, 2.6, (H // 2, W // 2, 1)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    return a + g


def shot_at(gf):
    t = gf / FPS
    for nm, a, b, d, f0, mode in EDL:
        if a <= t < b or nm == EDL[-1][0]:
            return nm, d, f0, mode, gf - int(round(a * FPS)), t - a, b - a


def frame_at(gf):
    t = gf / FPS
    nm, d, f0, mode, lf, lt, dur = shot_at(gf)
    nmax = len([x for x in os.listdir(FR + d) if x.endswith('.jpg')]) if os.path.isdir(FR + d) else 1
    sf = f0 if mode == 'freeze' else f0 + lf
    blend = None
    if mode == 'fast':
        fs_ = 1 + lf * 44 / max(1, int(round(dur * FPS)) - 1)
        sf = int(fs_); fr_ = fs_ - sf
        if fr_ > 0.05 and sf + 1 <= nmax:
            blend = (sf + 1, fr_)
    sf = min(max(1, sf), max(1, nmax))
    if DRAFT and not os.path.exists(FR + d + '/%04d.jpg' % sf) and os.path.isdir(FR + 'probe_' + d):
        pr = sorted(x for x in os.listdir(FR + 'probe_' + d) if x.endswith('.jpg'))
        k_ = min(len(pr) - 1, int(len(pr) * (sf - 1) / max(1, (nmax if nmax > 1 else 120))))
        k_ = min(len(pr) - 1, int(len(pr) * min(0.999, lt / dur))) if mode != 'freeze' else len(pr) - 1
        src = Image.open(FR + 'probe_' + d + '/' + pr[k_]).convert('RGB')
    else:
        src = load(FR + d, sf)
    zm = 1.0
    if mode == 'freeze':
        zm = 1.0 + 0.10 * math.sin(min(1, lt / dur) * math.pi / 2)
    if mode == 'hold':
        zm = 1.0 + 0.06 * max(0, lt - 1.9) / (dur - 1.9)
    # handheld feel on the live-action-style booth shots: slow smooth drift + tiny zoom so edges never show
    dx = dy = 0.0
    if d.startswith('H') and mode != 'freeze':
        dx = 7 * math.sin(t * 0.9 + 1.3) + 3 * math.sin(t * 2.3 + 0.4)
        dy = 5 * math.sin(t * 0.7 + 2.1) + 2 * math.sin(t * 1.9 + 1.0)
        zm *= 1.02
    if blend is not None:
        src = Image.blend(src, load(FR + d, blend[0]), blend[1])
    a = base_grade(src, gf, zoom=zm, dx=dx, dy=dy)
    a = bloom_grain(a, gf)
    if mode == 'freeze':
        k = min(1, lt / 0.2)
        a = desat(a, 0.55 * k, (1.0, 0.98, 1.06))
        if lt < 0.08:
            a = a * 0.35 + 255 * 0.65                   # flash on the freeze
    if gf >= TOTAL - 8:                                  # loop: dissolve into the first frame
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(load(FR + 'H1', 1), 0) * k
    img = to_img(a)
    # humming notes while he walks in
    if t < 3.25:
        for j in range(3):
            ph = (t * 0.8 + j * 0.33) % 1.0
            al = math.sin(math.pi * ph) * min(1, t / 0.3, (3.25 - t) / 0.2)
            if al > 0.02:
                x = int(W * (0.62 + 0.05 * (j % 2)) + 40 * math.sin(ph * 6 + j)); y = int(H * 0.30 - 240 * ph)
                img.alpha_composite(note_img('♪' if j % 2 else '♫', al), (x, y))
    # tracked part labels on the x-ray shots
    if nm in LBLS and str(lf + 1) in LBLS[nm]:
        placed = []
        for k_, (u, v) in LBLS[nm][str(lf + 1)].items():
            ts = LBL_SHOW[nm].get(k_, 0)
            if lt < ts or not (0.04 < u < 0.96 and 0.12 < v < 0.95):
                continue
            al = min(1, (lt - ts) / 0.2, (dur - lt) / 0.2)
            tg = TAGS.get(k_) or TAGS.setdefault(k_, tag(k_, CYAN if k_ in ('COMPUTER', 'CHIP', 'PACKET', 'SENSOR') else YEL))
            px, py = int(u * W), int((1 - v) * H)
            dd = ImageDraw.Draw(img)
            dd.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(255, 255, 255, int(255 * al)), outline=(0, 0, 0, int(200 * al)), width=3)
            lx = min(max(20, px - tg.size[0] // 2), W - tg.size[0] - 20); ly = py - 90
            while any(lx < q[2] + 8 and q[0] < lx + tg.size[0] + 8 and ly < q[3] + 6 and q[1] < ly + 56 + 6 for q in placed):
                ly -= 66
            placed.append((lx, ly, lx + tg.size[0], ly + 56))
            dd.line((px, py - 9, px, ly + 56), fill=(255, 255, 255, int(230 * al)), width=3)
            g2 = tg.copy(); g2.putalpha(g2.getchannel('A').point(lambda vv: int(vv * al)))
            img.alpha_composite(g2, (lx, ly))
    for t0, t1, im, y in INFO:
        if t0 <= t < t1:
            k = min(1, (t - t0) / 0.15, (t1 - t) / 0.15)
            sc = 0.85 + 0.15 * min(1, (t - t0) / 0.15)
            im2 = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS) if sc < 1 else im.copy()
            if im2.size[0] > W - 60:
                im2 = im2.resize((W - 60, int(im2.size[1] * (W - 60) / im2.size[0])), Image.LANCZOS)
            im2.putalpha(im2.getchannel('A').point(lambda v: int(v * k)))
            img.alpha_composite(im2, ((W - im2.size[0]) // 2, y))
    for t0, t1, im, xr, yr in BUBBLES:
        if t0 <= t < t1:
            k = min(1, (t - t0) / 0.12, (t1 - t) / 0.15)
            sc = 0.6 + 0.4 * min(1, (t - t0) / 0.12) + 0.05 * math.sin(min(1, (t - t0) / 0.25) * math.pi)
            im2 = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS)
            im2.putalpha(im2.getchannel('A').point(lambda v: int(v * k)))
            x = int(W * xr) if xr < 0.3 else W - im2.size[0] - int(W * 0.05)
            img.alpha_composite(im2, (x, int(H * yr)))
    cap = caption_at(t)
    if cap is not None:
        img.alpha_composite(cap, ((W - cap.size[0]) // 2, int(H * 0.70)))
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
    out = ARGS.get('out', R + '/renders/atm_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
