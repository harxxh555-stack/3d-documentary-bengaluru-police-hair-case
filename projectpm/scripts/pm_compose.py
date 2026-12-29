"""3dhub 'PM ki car pe attack' compositor: rendered shots -> 1080x1920 frames -> H.264, + mix muxed & loudnormed.
Every frame: 'Dramatised 3D reconstruction • based on news reports' label + 3dhub watermark. Captions word-by-word yellow
inside the safe zone. Usage: python3 pm_compose.py [draft] [to=s] [out=path] [stills=t1,t2]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
R = '/home/user/projectpm'; FR = R + '/renders/frames/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (90, 230, 120); RD = (255, 64, 56)
# (name, start_s, end_s, source dir, first source frame)
EDL = [('S1', 0.0, 3.5, 'S1', 1), ('S2', 3.5, 7.1, 'S2', 1), ('S3', 7.1, 9.2, 'S3', 1), ('S4', 9.2, 11.4, 'S4', 1),
       ('S5', 11.4, 12.667, 'S5', 1), ('S6', 12.667, 17.9, 'S6', 1), ('S7', 17.9, 23.2, 'S7', 1), ('S8', 23.2, 28.4, 'S8', 1),
       ('S9', 28.4, 33.6, 'S9', 1), ('F3', 33.6, 34.5, 'S3', 37), ('F7', 34.5, 35.4, 'S7', 39), ('F9', 35.4, 36.2, 'S9', 96),
       ('S10', 36.2, 40.333, 'S10', 1)]
TOTAL = int(round(EDL[-1][2] * FPS))
CAPS = [(0.1, 1.9, 'PM ki car pe attack ho jaaye…'), (2.23, 3.3, 'toh kya hoga?'), (3.5, 6.9, 'Ye hai Mercedes-Maybach S650 Guard'),
        (7.16, 8.2, 'Pehla attack…'), (8.32, 9.1, 'goliyan.'), (9.2, 10.3, 'Sheesha crack…'), (10.47, 11.3, 'par andar?'),
        (11.46, 12.0, 'Kuch nahi.'), (12.16, 15.3, 'Steel, aramid aur bulletproof glass.'), (15.5, 17.8, 'Reports kehti hain: VR10 suraksha.'),
        (18.27, 19.0, 'Doosra…'), (19.12, 19.9, 'bomb.'), (20.1, 23.1, 'Do metre door ka blast bhi… gaadi khadi rehti hai.'),
        (23.34, 24.3, 'Teesra…'), (24.47, 25.3, 'tyre phaad do.'), (25.5, 28.3, 'Run-flat tyres. Gaadi phir bhi bhaagti hai.'),
        (28.62, 29.5, 'Aur chautha…'), (29.7, 33.5, 'zehreeli gas. Cabin seal… andar apni oxygen.'),
        (36.37, 37.3, 'Sab fail.'), (37.55, 38.6, 'Ye car nahi…'), (38.72, 40.2, 'chalta-phirta kila hai!')]
CAP_EVENTS = []
for t0, t1, text in CAPS:
    cs = chunks(text); tot = sum(len(w_) + 2 for c in cs for w_ in c); t = t0
    for c in cs:
        dur = (t1 - t0) * sum(len(w_) + 2 for w_ in c) / tot
        wt = []; tt = t
        for w_ in c:
            wt.append(tt); tt += dur * (len(w_) + 2) / sum(len(x) + 2 for x in c)
        CAP_EVENTS.append((t, t + dur, c, wt)); t += dur
_cap_src = _src  # caption_at needs CAP_EVENTS defined above
exec(open('/home/user/projectks/v2/scripts/v2_compose.py').read().split('def caption_at(t):')[1].split('# ------------------------------------------------------------------ info cards')[0].join(['def caption_at(t):', '']) if False else 'def caption_at(t):' + open('/home/user/projectks/v2/scripts/v2_compose.py').read().split('def caption_at(t):')[1].split('# ------------------------------------------------------------------ info cards')[0])


def big(text, col, size=150):
    return text_img([(text, col)], size, stroke=10, pad=(10, 6))


INFO = [
    (0.15, 3.4, text_img([('PM KI CAR PE ', WHITE), ('ATTACK?', YEL)], 76, stroke=8, pad=(10, 6)), SAFE_TOP + 20),
    (3.6, 7.0, card('MERCEDES-MAYBACH', 'S650 GUARD', c1=WHITE, c2=YEL, s1=62, s2=58), SAFE_TOP + 40),
    (7.15, 9.15, card([('ATTACK 1: ', WHITE), ('GOLIYAN', RD)], s1=60), SAFE_TOP + 40),
    (11.45, 12.6, card([('Andar: ', WHITE), ('SAFE', GRN)], s1=64), SAFE_TOP + 40),
    (12.25, 17.85, 'layers', SAFE_TOP + 40),
    (17.95, 19.9, card([('ATTACK 2: ', WHITE), ('BOMB', RD)], s1=60), SAFE_TOP + 40),
    (20.1, 23.15, card('2 METRE DOOR BLAST', 'gaadi khadi rehti hai', c1=YEL, c2=WHITE, s1=58, s2=42), SAFE_TOP + 40),
    (23.25, 25.4, card([('ATTACK 3: ', WHITE), ('TYRE', RD)], s1=60), SAFE_TOP + 40),
    (25.5, 28.35, card('RUN-FLAT TYRES', 'phir bhi bhaagti hai', c1=YEL, c2=WHITE, s1=60, s2=42), SAFE_TOP + 40),
    (28.45, 30.6, card([('ATTACK 4: ', WHITE), ('ZEHREELI GAS', RD)], s1=56), SAFE_TOP + 40),
    (30.8, 33.55, card('CABIN SEAL', '+ andar apni oxygen (reports)', c1=(120, 190, 255), c2=WHITE, s1=62, s2=38), SAFE_TOP + 40),
    (37.5, 40.3, card([('CHALTA-PHIRTA ', WHITE), ('KILA', YEL)], s1=64), SAFE_TOP + 40),
]
LAYERS = [(12.2, 'STEEL', (200, 205, 215)), (13.25, 'ARAMID', (240, 190, 70)), (14.3, 'BULLETPROOF GLASS', (150, 235, 215))]
VR10 = card([('VR10', YEL), (' suraksha', WHITE)], '(reports)', s1=66, s2=34)
FLASH = {'F3': ('GOLI', 33.87), 'F7': ('BOMB', 34.64), 'F9': ('GAS', 35.45)}
NOTE_F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)


def note_img(ch, a):
    im = Image.new('RGBA', (90, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((45, 50), ch, font=NOTE_F, fill=(255, 255, 255, int(255 * a)), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, int(200 * a)))
    return im


def shot_at(gf):
    t = gf / FPS
    for nm, a, b, d, f0 in EDL:
        if a <= t < b or nm == EDL[-1][0]:
            return nm, d, f0 + gf - int(round(a * FPS)), t - a


def layers_img(t):
    rows = [(n, c) for t0, n, c in LAYERS if t >= t0]
    ims = [text_img([('✓ ' if False else '', WHITE), (n, c)], 54, stroke=0, pad=(30, 6)) for n, c in rows]
    w = max(i.size[0] for i in ims) + 20; h = sum(i.size[1] for i in ims) + 24
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, w - 1, h - 1), radius=20, fill=(8, 8, 12, 190)); dd.rectangle((0, 12, 7, h - 12), fill=YEL)
    y = 12
    for i_ in ims:
        im.alpha_composite(i_, (14, y)); y += i_.size[1]
    return im


def frame_at(gf):
    t = gf / FPS
    nm, d, sf, lt = shot_at(gf)
    nmax = len([x for x in os.listdir(FR + d) if x.endswith('.jpg')]) if os.path.isdir(FR + d) else 1
    sf = min(max(1, sf), nmax)
    src = load(FR + d, sf)
    zm, dx, dy = 1.0, 0, 0
    if nm == 'S8' and 48 <= sf < 60:            # tyre burst jolt
        e = math.exp(-(sf - 48) / 3.0); zm = 1.0 + 0.06 * e; dx = 14 * e * (1 if sf % 2 else -1); dy = 10 * e * (1 if sf % 3 else -1)
    a = base_grade(src, gf, zoom=zm, dx=dx, dy=dy)
    if nm.startswith('F') and lt < 0.07:
        a = a * 0.4 + 255 * 0.6
    if gf >= TOTAL - 8:                        # loop: dissolve into the first frame
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(load(FR + 'S1', 1), 0) * k
    img = to_img(a)
    # whistle notes floating up from the PM's head (until the whistle stops)
    if False:
        for j in range(4):
            ph = (t * 0.9 + j * 0.25) % 1.0
            al = math.sin(math.pi * ph) * min(1, (2.08 - t) / 0.15)
            if al > 0.02:
                x = int(W * (0.60 + 0.03 * j % 2) + 40 * math.sin(ph * 6 + j)) ; y = int(H * 0.36 - 260 * ph)
                ni = note_img('♪' if j % 2 else '♫', al); img.alpha_composite(ni, (x, y))
    for t0, t1, im, y in INFO:
        if t0 <= t < t1:
            if im == 'layers':
                im = layers_img(t) if t < 15.5 else VR10
            k = min(1, (t - t0) / 0.15, (t1 - t) / 0.15)
            im2 = im.copy(); im2.putalpha(im2.getchannel('A').point(lambda v: int(v * k)))
            img.alpha_composite(im2, ((W - im.size[0]) // 2, y))
    if nm in FLASH:
        w_, tw = FLASH[nm]
        if t >= tw - 0.1:
            bi = text_img([(w_ + ' ', WHITE), ('FAIL', RD)], 120, stroke=10, pad=(10, 6))
            sc = min(1, 0.85 + (t - tw + 0.1) * 1.5)
            bi = bi.resize((int(bi.size[0] * sc), int(bi.size[1] * sc)))
            img.alpha_composite(bi, ((W - bi.size[0]) // 2, int(H * 0.42)))
    cap = caption_at(t)
    if cap is not None:
        img.alpha_composite(cap, ((W - cap.size[0]) // 2, int(H * 0.70)))
    img.alpha_composite(LABEL, ((W - LABEL.size[0]) // 2, H - 150))
    img.alpha_composite(WMBG, (W - WMBG.size[0] - 30, SAFE_TOP - WMBG.size[1] - 20))
    return img.convert('RGB')


def main():
    if 'stills' in ARGS:
        os.makedirs(R + '/qc/stills', exist_ok=True)
        for s in ARGS['stills'].split(','):
            frame_at(min(TOTAL - 1, int(float(s) * FPS))).save(R + '/qc/stills/t%05.2f.jpg' % float(s), quality=88)
        return
    t_to = float(ARGS.get('to', TOTAL / FPS)); f1 = min(TOTAL, int(round(t_to * FPS)))
    out = ARGS.get('out', R + '/renders/pm_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
