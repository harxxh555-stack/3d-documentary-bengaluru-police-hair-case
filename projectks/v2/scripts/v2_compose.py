"""3dhub 'Khan Sir Accident' v2 compositor: rendered shots -> 1080x1920 graded frames -> H.264 (ffmpeg pipe).
Every frame: 'Dramatised 3D reconstruction • based on news reports' label + 3dhub watermark (on dark pills, so no 3D
pole can cross them). Captions: bold Hinglish, 2-4 words, word-by-word yellow (#FFD400), inside the safe zone
(never in the top 12% / bottom 20%). No fake CCTV timestamp / REC; no speed HUD. Last frame dissolves into frame 1 (loop).
Usage: python3 v2_compose.py [draft] [from=s] [to=s] [out=path] [stills=t1,t2] [caps=0]"""
import os, sys, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/home/user/project13/scripts')
from compose13 import font, pill, two_line_card, paste, WM, W, H, WHITE, RED
from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX

R = '/home/user/projectks/v2'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
YEL = (255, 212, 0)
SAFE_TOP, SAFE_BOT = int(H * 0.12), int(H * 0.80)          # 230 .. 1536
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
_vig = None


# ------------------------------------------------------------------ helpers
def emoji_img(ch, h):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(im.size[0] * h / im.size[1]), h), Image.LANCZOS)


def text_img(parts, size, fname='InterDisplay-Black.otf', stroke=7, bg=None, pad=(30, 18), radius=18):
    """parts: [(text, color)] on one line; '🙏' handled as an emoji image"""
    f = font(fname, size)
    widths = []
    for t, c in parts:
        widths.append(int(size * 1.05) if t == '🙏' else int(f.getlength(t)))
    w = sum(widths) + 2 * pad[0] + 2 * stroke; h = int(size * 1.25) + 2 * pad[1]
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bg:
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=bg)
    x = pad[0] + stroke
    for (t, c), tw in zip(parts, widths):
        if t == '🙏':
            e = emoji_img('🙏', int(size * 0.95)); im.alpha_composite(e, (x, int(h / 2 - e.size[1] / 2)))
        else:
            d.text((x, h / 2), t, font=f, fill=c, anchor='lm', stroke_width=stroke if not bg else 0, stroke_fill=(0, 0, 0))
        x += tw
    return im


def card(l1, l2=None, c1=WHITE, c2=YEL, s1=62, s2=42, bg=(8, 8, 12, 190)):
    a = text_img(l1 if isinstance(l1, list) else [(l1, c1)], s1, bg=None, stroke=0, pad=(34, 10))
    b = text_img(l2 if isinstance(l2, list) else [(l2, c2)], s2, fname='InterDisplay-Bold.otf', stroke=0, pad=(34, 4)) if l2 else None
    w = max(a.size[0], b.size[0] if b else 0); h = a.size[1] + (b.size[1] if b else 0) + 16
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=20, fill=bg)
    d.rectangle((0, 12, 7, h - 12), fill=YEL)
    im.alpha_composite(a, ((w - a.size[0]) // 2, 8))
    if b:
        im.alpha_composite(b, ((w - b.size[0]) // 2, a.size[1] + 4))
    return im


def label_img():
    f = font('Inter-SemiBold.otf', 28)
    t = 'Dramatised 3D reconstruction  •  based on news reports'
    w = int(f.getlength(t)) + 40
    im = Image.new('RGBA', (w, 52), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 51), radius=26, fill=(0, 0, 0, 175))
    d.text((w / 2, 26), t, font=f, fill=(242, 242, 242), anchor='mm')
    return im


LABEL = label_img()
WMBG = Image.new('RGBA', (WM.size[0] + 24, WM.size[1] + 16), (0, 0, 0, 0))
ImageDraw.Draw(WMBG).rounded_rectangle((0, 0, WMBG.size[0] - 1, WMBG.size[1] - 1), radius=16, fill=(0, 0, 0, 150))
WMBG.alpha_composite(WM, (12, 8))


def vignette(strength=0.35):
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _vig = np.clip(1 - strength * np.maximum(0, r - 0.55) ** 1.6, 0.45, 1)[..., None].astype(np.float32)
    return _vig


def load(d, f):
    p = (d if d.startswith('/') else V2 + d) + '/%04d.jpg' % f
    if os.path.exists(p):
        return Image.open(p).convert('RGB')
    if DRAFT:
        im = Image.new('RGB', (720, 1280), (22, 22, 28))
        ImageDraw.Draw(im).text((360, 640), '%s #%d\n(rendering)' % (os.path.basename(d), f), fill=(200, 200, 200), anchor='mm', align='center', font=font('Inter-Bold.otf', 40))
        return im
    raise FileNotFoundError(p)


def base_grade(im, gf, zoom=1.0, dx=0, dy=0):
    im = im.resize((W, H), Image.LANCZOS)
    if zoom != 1.0 or dx or dy:
        cw, ch = W / zoom, H / zoom
        cx, cy = W / 2 + dx, H / 2 + dy
        im = im.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=22, threshold=4))   # gentle, no added film grain
    a = np.asarray(im).astype(np.float32) * vignette()
    return a


def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def desat(a, k, tint=(1, 1, 1)):
    l = (a[..., :1] * 0.3 + a[..., 1:2] * 0.59 + a[..., 2:3] * 0.11)
    return (a * (1 - k) + l * k) * np.array(tint, np.float32)


# ------------------------------------------------------------------ effects
def fx_vhs(a, i, n):
    rnd = np.random.default_rng(1000 + i)
    a = desat(a, 0.35, (1.02, 1.0, 1.06)) * 0.95
    out = a.copy()
    out[..., 0] = np.roll(a[..., 0], 7, axis=1); out[..., 2] = np.roll(a[..., 2], -7, axis=1)
    out[::3] *= 0.78                                             # scanlines
    for _ in range(2):                                           # tracking bands
        y0 = int(rnd.uniform(0, H - 120)); hh = int(rnd.uniform(30, 110))
        out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], int(rnd.uniform(-60, 60)), axis=1)
        out[y0:y0 + hh] += rnd.normal(0, 35, (hh, W, 1))
    yb = int((i * 61) % H)
    out[yb:yb + 18] = out[yb:yb + 18] * 0.4 + 140
    img = to_img(out)
    t = text_img([('◀◀  REWIND', (255, 255, 255))], 54, fname='InterDisplay-Bold.otf', stroke=4)
    if (i // 8) % 2 == 0:
        paste(img, t, 60, SAFE_TOP + 20)
    return img


def fx_replay(a, i):
    a = desat(a, 0.85, (0.97, 1.0, 1.03))
    a = (a - 128) * 1.12 + 128
    img = to_img(a)
    d = ImageDraw.Draw(img)
    d.rectangle((36, SAFE_TOP + 4, W - 36, SAFE_BOT - 4), outline=(230, 230, 230, 200), width=4)
    p = pill('3D REPLAY', bg=(20, 20, 24), size=46, border=(230, 230, 230))
    paste(img, p, (W - p.size[0]) / 2, SAFE_TOP + 30)
    return img


def fx_flashback(a, i):
    a = desat(a, 0.8, (1.10, 0.98, 0.80))
    a = a * 0.92 + 10
    yy, xx = np.mgrid[0:H:8, 0:W:8]
    return to_img(a)


def hud(img, k, n):
    """location HUD (no speed: it is not known)"""
    w, h = 560, 172
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=(6, 10, 16, 185), outline=(255, 212, 0, 180), width=2)
    pin = emoji_img('📍', 40); im.alpha_composite(pin, (20, 18))
    d.text((72, 40), 'PATNA–ARA ROAD', font=font('InterDisplay-Bold.otf', 34), fill=WHITE, anchor='lm')
    d.text((24, 84), 'BHOJPUR, BIHAR', font=font('Inter-SemiBold.otf', 26), fill=(200, 200, 200), anchor='lm')
    x0, x1, y = 24, w - 24, 146
    d.line((x0, y, x1, y), fill=(90, 90, 90), width=4)
    p = min(1, k / max(1, n - 1)) * 0.25 + 0.05
    d.line((x0, y, x0 + (x1 - x0) * p, y), fill=YEL, width=4)
    d.ellipse((x0 + (x1 - x0) * p - 9, y - 9, x0 + (x1 - x0) * p + 9, y + 9), fill=YEL)
    d.text((x0, y - 18), 'ARA', font=font('Inter-SemiBold.otf', 20), fill=(180, 180, 180), anchor='lb')
    d.text((x1, y - 18), 'PATNA', font=font('Inter-SemiBold.otf', 20), fill=(180, 180, 180), anchor='rb')
    paste(img, im, 40, SAFE_TOP + 20, min(1, k / 6))


def stitch_icon(sz=70):
    im = Image.new('RGBA', (sz * 2, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc((6, -sz * 0.6, sz * 2 - 6, sz * 0.8), 20, 160, fill=(255, 90, 80), width=6)
    for j in range(5):
        x = sz * 0.35 + j * sz * 0.33
        d.line((x - 10, sz * 0.3, x + 10, sz * 0.75), fill=WHITE, width=5)
    return im


# ------------------------------------------------------------------ captions
def chunks(text, maxw=3):
    ws = text.split()
    out = []; cur = []
    for w_ in ws:
        cur.append(w_)
        if len(cur) >= maxw or w_.endswith(('…', ',', '.', '!', '?', ':')) and len(cur) >= 2:
            out.append(cur); cur = []
    if cur:
        if len(cur) == 1 and out and len(out[-1]) < 4:
            out[-1] += cur
        else:
            out.append(cur)
    return out


CAP_EVENTS = []      # (t0, t1, words, word_times)
for t0, t1, text in CAPS:
    cs = chunks(text)
    tot = sum(len(w_) + 2 for c in cs for w_ in c)
    t = t0
    for c in cs:
        dur = (t1 - t0) * sum(len(w_) + 2 for w_ in c) / tot
        wt = []; tt = t
        for w_ in c:
            wt.append(tt); tt += dur * (len(w_) + 2) / sum(len(x) + 2 for x in c)
        CAP_EVENTS.append((t, t + dur, c, wt)); t += dur


def caption_at(t):
    for t0, t1, words, wt in CAP_EVENTS:
        if t0 <= t < t1:
            cur = max(i for i, x in enumerate(wt) if x <= t)
            size = 84 if sum(len(w_) for w_ in words) < 16 else 74
            parts = []
            for i, w_ in enumerate(words):
                parts.append((w_.upper() if w_.upper() == 'DHAAAM!' else w_, YEL if i == cur else WHITE))
                if i < len(words) - 1:
                    parts.append((' ', WHITE))
            im = text_img(parts, size, stroke=8, pad=(10, 6))
            pop = min(1, (t - t0) / 0.1)
            sc = 0.9 + 0.1 * pop
            if im.size[0] > W - 80:
                sc *= (W - 80) / im.size[0]
            return im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS)
    return None


# ------------------------------------------------------------------ info cards per shot: (shot, from_s, to_s, img, y)
def C_(shot, a, b, img, y=SAFE_TOP + 40):
    n = [len(f) for i, f, x in SHOTS if i == shot][0] / FPS
    return (t_of(shot) + min(a, max(0.0, n - 1.0)), t_of(shot) + min(b, n - 0.08), img, y)


INFO = [
    C_('02_vhs', 0.2, 1.5, card('10 DEC  •  TADKE ~3 BAJE', '(reports)', s1=58, s2=34), SAFE_TOP + 300),
    C_('04_toll', 0.2, 1.95, card('SAKADDI TOLL PLAZA', 'Bhojpur, Bihar', c1=YEL, c2=WHITE, s1=62, s2=44)),
    C_('06_tyre', 0.1, 1.75, card([('Achanak saamne… ', WHITE), ('TRUCK', (255, 60, 50))], s1=60)),
    C_('07_impact', 1.0, 3.1, card([('BALU LADA TRUCK', (255, 70, 60))], 'Fortuner ki takkar', s1=64, s2=42)),
    C_('09_after', 0.3, 2.45, card('Fortuner ka agla hissa', 'tabah', c2=(255, 80, 70), s1=56, s2=56)),
    C_('10_people', 0.1, 1.45, card('Sir aur aankh ke paas chot', '(reports)', s1=52, s2=34)),
    C_('10_people', 1.55, 2.85, card('Driver bhi ghayal', '(reports)', s1=58, s2=34)),
    C_('11_info', 0.05, 0.95, card('Taanke lage', '(reports)', c1=YEL, s1=64, s2=36), SAFE_TOP + 40),
    C_('12_amb', 0.4, 2.95, card('Ambulance pahunchi', None, s1=60)),
    C_('13_hosp', 0.15, 2.95, card('ESIC HOSPITAL, BIHTA', 'pehla ilaaj (reports)', c1=YEL, c2=WHITE, s1=60, s2=40)),
    C_('14_map', 0.7, 2.0, card([('Phir ', WHITE), ('PATNA', YEL), (' refer', WHITE)], '(reports)', s1=64, s2=34)),
    C_('15_court', 0.1, 1.1, card('PATNA HIGH COURT', 'FLASHBACK', c1=WHITE, c2=(230, 200, 150), s1=60, s2=36)),
    C_('15_court', 1.2, 3.7, card('Kuch din pehle', 'suraksha maangi thi (reports)', s1=58, s2=40)),
    C_('16_police', 0.15, 1.9, card('Police jaanch jaari', 'police: ghana kohra wajah (reports)', s1=60, s2=34)),
    C_('16_police', 2.0, 4.7, card([('Sirf hadsa ya kuch aur?', YEL)], 'pushti abhi baaki', s1=56, s2=38)),
    C_('17_sunrise', 0.2, 2.95, card([('Haalat ', WHITE), ('STABLE', (90, 230, 120)), (' bataayi gayi ', WHITE), ('🙏', None)], 'Get well soon Khan Sir', s1=54, s2=44)),
]
STITCH = stitch_icon(70)
SOURCES = 'Sources: Brut India, National Herald, Gulf News, The Open Press (10–11 Dec 2026)'


def outro(img, k, n):
    a = min(1, k / 8)
    t1 = text_img([('Comment karo:', WHITE)], 70, stroke=6)
    t2 = text_img([('Get Well Soon ', YEL), ('🙏', None)], 92, stroke=8)
    t3 = text_img([('Follow ', WHITE), ('3dhub', YEL)], 56, fname='InterDisplay-Bold.otf', stroke=5)
    y = 640
    for t_ in (t1, t2, t3):
        paste(img, t_, (W - t_.size[0]) / 2, y, a); y += t_.size[1] + 24
    f = font('Inter-Medium.otf', 27)
    s = Image.new('RGBA', (W, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.text((W / 2, 30), 'Sources: Brut India, National Herald, Gulf News,', font=f, fill=(225, 225, 225), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((W / 2, 70), 'The Open Press (10–11 Dec 2026)  •  dramatised reconstruction', font=f, fill=(225, 225, 225), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    paste(img, s, 0, 1380, a)


# ------------------------------------------------------------------ frame
FIRST = None


def shot_at(gf):
    for sid, fr, fx in SHOTS:
        if STARTS[sid] <= gf < STARTS[sid] + len(fr):
            return sid, fr, fx, gf - STARTS[sid]
    raise IndexError(gf)


def frame_at(gf, overlays=True):
    sid, fr, fx, k = shot_at(gf)
    n = len(fr)
    d, lf = fr[k]
    src = load(d, lf)
    t = gf / FPS
    # slow push on every shot (camera never dead-still), harder punch on the hook freeze
    zoom = 1.0 + 0.03 * k / max(1, n)
    dx = dy = 0
    if fx == 'hook' and 20 <= k < 35:
        zoom = 1.06 + 0.05 * (k - 20) / 15
        rr = random.Random(k); amp = 14 * max(0, 1 - (k - 20) / 10)
        dx, dy = rr.uniform(-amp, amp), rr.uniform(-amp, amp)
    if fx == 'impact' and k in range(IMP_IDX, IMP_IDX + 6):                    # impact shake on the first angle
        rr = random.Random(gf); amp = 18 * (1 - (k - IMP_IDX) / 6); dx, dy = rr.uniform(-amp, amp), rr.uniform(-amp, amp); zoom = 1.05
    if d == 's07a':                                   # wide side angle: crop in on the cars
        zoom *= 1.55; dy += 25; dx += 60
    a = base_grade(src, gf, zoom, dx, dy)
    if d == 's07c':                                   # cabin: lift the shadows
        a = np.clip(255 * (a / 255) ** 0.72 * 1.25, 0, 255)
    if fx == 'vhs':
        img = fx_vhs(a, k, n)
    elif fx == 'replay':
        img = fx_replay(a, k)
    elif fx == 'flashback':
        img = fx_flashback(a, k)
    elif fx == 'outro':
        im0 = to_img(a).filter(ImageFilter.GaussianBlur(14))
        img = Image.blend(im0, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.45)
    else:
        img = to_img(a)
    if not overlays:
        return img
    # white flash at the hook freeze and on the real impact
    for t_f, dur in ((t_of('01_hook', 20), 0.25), (t_of('07_impact', IMP_IDX), 0.12)):
        if t_f <= t < t_f + dur:
            img = Image.blend(img, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.95 * (1 - (t - t_f) / dur))
    if fx == 'hook' and k >= 20:
        rr = random.Random(gf * 7); amp = 16 if k < 40 else 5
        t1 = text_img([('KHAN SIR KA', WHITE)], 104, stroke=9)
        t2 = text_img([('ACCIDENT', (255, 50, 40))], 150, stroke=11)
        sc = 1.25 - 0.25 * min(1, (k - 20) / 4)
        for t_, y in ((t1, 620), (t2, 760)):
            ti = t_.resize((int(t_.size[0] * sc), int(t_.size[1] * sc)), Image.LANCZOS)
            paste(img, ti, (W - ti.size[0]) / 2 + rr.uniform(-amp, amp), y + rr.uniform(-amp, amp))
    if fx == 'hud':
        hud(img, k, n)
    for t0, t1, im, y in INFO:
        if t0 <= t <= t1:
            a_in = min(1, (t - t0) / 0.18); a_out = min(1, (t1 - t) / 0.15)
            e = 1 - (1 - a_in) ** 3
            paste(img, im, (W - im.size[0]) / 2, y + int((1 - e) * 30), max(0, min(a_in, a_out)))
            if sid == '11_info':
                paste(img, STITCH, (W - STITCH.size[0] * 2 - 30) / 2, y + im.size[1] + 20, max(0, min(a_in, a_out)))
                paste(img, STITCH, (W + 30) / 2, y + im.size[1] + 20, max(0, min(a_in, a_out)))
    if fx == 'outro':
        outro(img, k, n)
    if ARGS.get('caps', '1') != '0' and fx != 'outro':
        cimg = caption_at(t)
        if cimg is not None:
            y = 1440 - cimg.size[1] // 2
            assert SAFE_TOP <= y and y + cimg.size[1] <= SAFE_BOT, 'caption outside safe zone'
            paste(img, cimg, (W - cimg.size[0]) / 2, y)
    if sid == '16_police' and k > 80:
        f = font('Inter-Medium.otf', 26)
        s = Image.new('RGBA', (W, 40), (0, 0, 0, 0))
        ImageDraw.Draw(s).text((W / 2, 20), SOURCES, font=f, fill=(225, 225, 225), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
        paste(img, s, 0, SAFE_BOT - 44)
    paste(img, WMBG, 24, 40)
    paste(img, LABEL, (W - LABEL.size[0]) / 2, 128)
    # loop: the last 9 frames dissolve into frame 1 (same label/watermark), so the end flows into the start
    if gf >= TOTAL - 9:
        global FIRST
        if FIRST is None:
            FIRST = frame_at(0)
        img = Image.blend(img, FIRST.convert('RGBA'), (gf - (TOTAL - 9) + 1) / 9)
    return img.convert('RGB')


def main():
    if 'stills' in ARGS:
        os.makedirs(R + '/qc/stills', exist_ok=True)
        for s in ARGS['stills'].split(','):
            gf = min(TOTAL - 1, int(float(s) * FPS))
            frame_at(gf).save(R + '/qc/stills/t%05.2f.jpg' % float(s), quality=88)
        return
    t_from = float(ARGS.get('from', 0)); t_to = float(ARGS.get('to', TOTAL / FPS))
    out = ARGS.get('out', R + '/renders/v2_noaudio.mp4')
    f0, f1 = int(t_from * FPS), min(TOTAL, int(round(t_to * FPS)))
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-tune', 'film', '-vf', 'hqdn3d=1.2:1.2:3:3', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(f0, f1):
        p.stdin.write(frame_at(gf).tobytes())
        if gf % 150 == 0:
            print('frame', gf, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out, f1 - f0, 'frames')


if __name__ == '__main__':
    main()
