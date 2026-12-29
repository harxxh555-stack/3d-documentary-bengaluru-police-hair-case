"""Final compositor: timeline.json + rendered frames -> 1080x1920 frames with grade, captions, tags,
3dhub watermark, S08 phone sequence and S13 logo end card; piped to ffmpeg (H.264) and muxed with audio (AAC).
Usage: python3 compose.py [draft] [from=sec] [to=sec] [out=path] [stills=t1,t2,...]"""
import json, math, os, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

R = '/home/user/project'
TL = json.load(open(R + '/renders/timeline.json'))
FPS = TL['fps']
W, H = 1080, 1920
FD = '/usr/share/fonts/opentype/inter/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS


def font(name, size, _c={}):
    k = (name, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(FD + name, size)
    return _c[k]


YEL = (255, 212, 0)
RED = (230, 30, 36)
WHITE = (255, 255, 255)

# ------------------------------------------------------------------ captions (Hinglish, Roman) aligned with VO lines
# *word* = yellow keyword
CAPS = {
 's01': ["*Bengaluru* mein jis *policewale* ne beech sadak par ek ladki ko *baal pakadkar* jhatka tha...",
         "us case mein sirf *3 dinon* ke andar poora game hi *palat* gaya."],
 's02': ["Dekho, yeh hai Bengaluru ka *Kotak Mahindra Bank*...", "jahan *3 December* ko aati hai yeh ladki, *Sonu Shetty*."],
 's03': ["*Cyber crime alert* ki wajah se Sonu Shetty ka account *freeze* tha.", "Yaani, woh apna hi *paisa* nahi nikaal sakti thi."],
 's04': ["*Bank ke mutabik*, staff ne sirf *10 minute* intezaar karne ko kaha.", "Lekin itne mein hi Sonu Shetty staff par *chillane* lagti hai."],
 's05': ["*Bank ka aarop* hai ki usne *patthar* maarkar bank ka *digital board* tod diya...", "jo bank ke hisaab se *12 lakh rupaye* ka tha."],
 's06': ["*Reports ke mutabik*, staff *112* par call karke police bula leta hai.", "Aur tabhi yahan pahunchte hain *ASI Narayanappa*."],
 's07': ["*Police ke mutabik*, Sonu Shetty Narayanappa ko *gaali* deti hai, aur unke haath par *daant* gada deti hai.",
         "Narayanappa apne saathi se *lady police* bulane ko kehte hain...",
         "lekin lady police ke aane se pehle hi, gusse mein woh Sonu Shetty ke *baal pakadkar* use *jhatak* dete hain."],
 's08': ["Is scene ka video *viral* ho jaata hai...", "aur Narayanappa usi din *suspend* ho jaate hain."],
 's09': ["Lekin kahani yahan *khatam nahi* hoti.", "Apne upar *do FIR* hote hi, reports ke mutabik, Sonu Shetty ka *phone band* aane lagta hai."],
 's10': ["*5 December* ko police Sonu Shetty ko dhoondhkar *pakad* leti hai."],
 's11': ["Aur court use *14 din* ki *judicial custody* mein bhej deta hai."],
 's12': ["Aur jis Narayanappa ko *suspend* kiya gaya tha...", "*reports ke mutabik*, shuruaati jaanch ke baad woh *wapas duty* par aa chuke hain."],
}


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


def build_caption_events():
    ev = []
    for s in TL['scenes']:
        if 'vo' not in s:
            continue
        v = s['vo']
        lines = CAPS[v['key']]
        assert len(lines) == len(v['spans']), v['key']
        for text, (a, b) in zip(lines, v['spans']):
            chunks = chunk_line(text)
            weights = [sum(len(w) for w in c) + 2 for c in chunks]
            tot = sum(weights)
            t = v['start'] + a
            for c, wgt in zip(chunks, weights):
                d = (b - a) * wgt / tot
                ev.append((t, t + d, c))
                t += d
    # extend each caption until the next one if the gap is short
    ev.sort()
    out = []
    for i, (a, b, c) in enumerate(ev):
        nb = ev[i + 1][0] if i + 1 < len(ev) else b + 0.3
        out.append((a, min(nb, b + 0.35) if nb - b < 0.6 else b + 0.1, c))
    return out


CAP_EV = build_caption_events()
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


def name_tag(name, role):
    f1 = font('InterDisplay-Black.otf', 52); f2 = font('Inter-SemiBold.otf', 30)
    w = int(max(f1.getlength(name), f2.getlength(role))) + 70
    img = Image.new('RGBA', (w + 20, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((10, 10, 22, 140), fill=YEL)
    d.rectangle((22, 10, w, 92), fill=(15, 15, 18, 235))
    d.text((44, 51), name, font=f1, fill=WHITE, anchor='lm')
    d.rectangle((22, 92, int(w * 0.8), 140), fill=RED)
    d.text((44, 116), role, font=f2, fill=WHITE, anchor='lm')
    return img


def title_card(lines, sub=None):
    f = font('InterDisplay-Black.otf', 104)
    widths = [f.getlength(t) for t, _ in lines]
    w = int(max(widths)) + 80
    hgt = 120 * len(lines) + (70 if sub else 0) + 40
    img = Image.new('RGBA', (max(w, 600), hgt), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, (t, c) in enumerate(lines):
        d.text((img.size[0] / 2, 70 + i * 120), t, font=f, fill=c, anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
    if sub:
        d.text((img.size[0] / 2, 120 * len(lines) + 40), sub, font=font('Inter-Bold.otf', 40), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    return img


def lock_icon(size=90):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size
    d.arc((s * 0.25, s * 0.05, s * 0.75, s * 0.6), 180, 360, fill=WHITE, width=int(s * 0.1))
    d.line((s * 0.25 + s * 0.05, s * 0.33, s * 0.25 + s * 0.05, s * 0.45), fill=WHITE, width=int(s * 0.1))
    d.line((s * 0.75 - s * 0.05, s * 0.33, s * 0.75 - s * 0.05, s * 0.45), fill=WHITE, width=int(s * 0.1))
    d.rounded_rectangle((s * 0.15, s * 0.42, s * 0.85, s * 0.95), radius=int(s * 0.08), fill=WHITE)
    d.ellipse((s * 0.44, s * 0.58, s * 0.56, s * 0.7), fill=RED)
    return img


# cues: (scene, t0, t1, kind, payload, pos) ; scene-local seconds
def cues():
    C = []
    add = lambda *a: C.append(a)
    add('S01', 0.35, 3.3, 'title', title_card([('GIRL vs', WHITE), ('BENGALURU POLICE', YEL)]), ('c', 330))
    add('S01', 4.6, 9.8, 'pill', pill('3 DEC  →  5 DEC', (15, 15, 18), YEL, 48, border=YEL), ('c', 330))
    add('S02', 1.3, 3.5, 'pill', pill('BENGALURU', RED, WHITE, 52), ('c', 360))
    add('S02', 3.7, 7.4, 'pill', pill('3 DECEMBER', (15, 15, 18), YEL, 46, border=YEL), ('c', 300))
    add('S02', 4.8, 7.4, 'name', name_tag('SONU SHETTY', 'Bank customer (accused)'), ('l', 1120))
    add('S03', 0.4, 3.6, 'pill', pill('CYBER CRIME ALERT', RED, WHITE, 46), ('c', 300))
    add('S03', 3.6, 7.3, 'lockpill', pill('ACCOUNT FREEZE', (15, 15, 18), WHITE, 50, border=RED), ('c', 300))
    add('S04', 0.2, 4.2, 'pill', pill('BANK KE MUTABIK', YEL, (0, 0, 0), 44), ('c', 300))
    add('S04', 1.3, 4.2, 'timer', None, ('c', 400))
    add('S05', 0.2, 4.0, 'pill', pill('BANK KA AAROP', YEL, (0, 0, 0), 44), ('c', 300))
    add('S05', 4.5, 7.7, 'money', None, ('c', 330))
    add('S06', 0.3, 3.6, 'pill', pill('112  •  POLICE CALL', RED, WHITE, 46), ('c', 300))
    add('S06', 0.3, 3.6, 'small', 'Reports ke mutabik', ('c', 395))
    add('S06', 4.4, 7.5, 'name', name_tag('ASI NARAYANAPPA', 'HAL Police Station'), ('l', 1120))
    add('S07', 0.2, 5.2, 'pill', pill('POLICE KA DAAWA', YEL, (0, 0, 0), 44), ('c', 300))
    add('S07', 0.2, 5.2, 'small', 'Aarop — court mein sabit nahi', ('c', 395))
    add('S07', 6.9, 10.2, 'bubble', 'LADY POLICE BULAO!', ('c', 420))
    add('S09', 2.4, 5.6, 'pill', pill('2 FIR', RED, WHITE, 60), ('c', 330))
    add('S09', 4.0, 8.3, 'pill', pill('PHONE OFF', (15, 15, 18), WHITE, 50, border=RED), ('c', 440))
    add('S10', 0.15, 3.9, 'title', title_card([('5 DECEMBER', YEL)], 'Giraftari'), ('c', 330))
    add('S11', 0.2, 4.3, 'title', title_card([('14 DIN', YEL), ('JUDICIAL CUSTODY', WHITE)], 'Custody hai — saza (sentence) nahi'), ('c', 300))
    add('S12', 0.3, 4.1, 'pill', pill('3 DEC: SUSPENDED', RED, WHITE, 44), ('c', 300))
    add('S12', 4.3, 9.6, 'pill', pill('REPORTS KE MUTABIK', YEL, (0, 0, 0), 44), ('c', 300))
    add('S12', 4.6, 9.6, 'pill', pill('BACK ON DUTY?', (15, 15, 18), WHITE, 52, border=YEL), ('c', 400))
    add('S12', 4.6, 9.6, 'small', 'Official confirmation nahi mili', ('c', 500))
    return C


SCN = {s['name']: s for s in TL['scenes']}
CUES = cues()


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


def draw_cue(base, cue, t_local):
    sc, t0, t1, kind, payload, pos = cue
    if not (t0 <= t_local <= t1):
        return
    if kind == 'small':
        f = font('Inter-SemiBold.otf', 32)
        img = Image.new('RGBA', (int(f.getlength(payload)) + 40, 60), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((20, 30), payload, font=f, fill=WHITE, anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))
    elif kind == 'timer':
        el = t_local - t0
        sec = max(0, 600 - int(el * 1))
        txt = '⏱ 10 MIN  •  %02d:%02d' % (sec // 60, sec % 60)
        img = pill('10 MIN  WAIT  •  %02d:%02d' % (sec // 60, sec % 60), (15, 15, 18), WHITE, 40, border=YEL)
    elif kind == 'money':
        u = min(1, (t_local - t0) / 1.2)
        u = 1 - (1 - u) ** 3
        val = 12 * u
        img = Image.new('RGBA', (900, 230), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text((450, 80), '₹%s LAKH' % ('%.1f' % val if u < 1 else '12'), font=font('InterDisplay-Black.otf', 120), fill=YEL, anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0))
        d.text((450, 185), 'Bank ka estimate', font=font('Inter-Bold.otf', 38), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    elif kind == 'bubble':
        f = font('InterDisplay-Black.otf', 50)
        tw = int(f.getlength(payload))
        img = Image.new('RGBA', (tw + 90, 170), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((10, 10, tw + 80, 110), radius=40, fill=WHITE, outline=(0, 0, 0), width=5)
        d.polygon([(tw * 0.55, 105), (tw * 0.5, 160), (tw * 0.68, 105)], fill=WHITE, outline=(0, 0, 0))
        d.line((tw * 0.55 + 3, 106, tw * 0.68 - 3, 106), fill=WHITE, width=8)
        d.text((45, 60), payload, font=f, fill=RED, anchor='lm')
    elif kind == 'lockpill':
        p = payload
        li = lock_icon(70)
        img = Image.new('RGBA', (p.size[0] + 90, max(p.size[1], 80)), (0, 0, 0, 0))
        img.alpha_composite(li, (0, (img.size[1] - 70) // 2))
        img.alpha_composite(p, (90, (img.size[1] - p.size[1]) // 2))
    else:
        img = payload
    img2, dx, dy, a = anim_in(img, t_local, t0, t1, kind)
    if pos[0] == 'c':
        x = (W - img2.size[0]) / 2
    else:
        x = 40
    y = pos[1] - (img2.size[1] - img.size[1]) / 2 if kind == 'title' else pos[1]
    paste(base, img2, x + dx, y + dy, a)


# ------------------------------------------------------------------ source frames
FR = R + '/renders/frames/'
_vign = None


def vignette():
    global _vign
    if _vign is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        v = np.clip(1 - 0.38 * np.clip(r - 0.55, 0, None) ** 1.6 * 2.2, 0.55, 1)
        _vign = v[:, :, None].astype(np.float32)
    return _vign


FR2 = R + '/renders_v2/frames/'
V1_ONLY = set()          # all 3D shots natively re-rendered in v2


def load_src(d, f):
    p = (FR if d in V1_ONLY else FR2) + '%s/%04d.jpg' % (d, f)
    if os.path.exists(p):
        return Image.open(p).convert('RGB')
    if DRAFT:
        im = Image.new('RGB', (486, 864), (25, 25, 30))
        ImageDraw.Draw(im).text((243, 432), '%s #%d\n(rendering)' % (d, f), fill=(200, 200, 200), anchor='mm', align='center', font=font('Inter-Bold.otf', 28))
        return im
    raise FileNotFoundError(p)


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


# ------------------------------------------------------------------ generated scenes
def s08_frame(i, n):
    """Viral phone: fictional generic video app playing the street footage; views rise; SUSPENDED stamp."""
    t = i / FPS
    src_n = 155
    k = min(src_n, 60 + int(i * 0.5) + 1)
    try:
        bg = load_src('s07d', k)
    except FileNotFoundError:
        bg = Image.new('RGB', (486, 864), (40, 40, 45))
    back = bg.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    back = Image.eval(back, lambda v: int(v * 0.45)).convert('RGBA')
    # phone
    pw, ph = 640, 1300
    sc = 0.92 + 0.06 * (1 - math.exp(-t * 2.5))
    ang = 4.0 * math.cos(t * 0.9) - 2
    phone = Image.new('RGBA', (pw + 40, ph + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(phone)
    d.rounded_rectangle((20, 20, pw + 20, ph + 20), radius=78, fill=(18, 18, 20), outline=(70, 70, 76), width=6)
    scr = bg.resize((pw - 44, ph - 44), Image.LANCZOS).convert('RGBA')
    sd = ImageDraw.Draw(scr)
    sd.rectangle((0, 0, scr.size[0], 120), fill=(0, 0, 0, 120))
    sd.text((30, 115), 'Representative graphic', font=font('Inter-Medium.otf', 24), fill=(220, 220, 220), anchor='lm')
    sd.text((30, 70), '●  LIVE CLIP  •  Bengaluru', font=font('Inter-Bold.otf', 30), fill=WHITE, anchor='lm')
    # right action column (generic shapes, no brand marks)
    views = int(12000 * math.exp(t * 1.55))
    def fmt(v):
        return '%.1fM' % (v / 1e6) if v >= 1e6 else '%dK' % (v // 1000)
    x0 = scr.size[0] - 80
    for j, (lab, val) in enumerate((('♥', views * 0.06), ('●', views * 0.004), ('➤', views * 0.011))):
        y = 700 + j * 150
        sd.ellipse((x0 - 38, y - 38, x0 + 38, y + 38), fill=(0, 0, 0, 110))
        sd.text((x0, y), lab, font=font('Inter-Bold.otf', 40), fill=WHITE if j else (255, 70, 80), anchor='mm')
    sd.rectangle((0, scr.size[1] - 180, scr.size[0], scr.size[1]), fill=(0, 0, 0, 130))
    sd.text((30, scr.size[1] - 130), '@citizen_reporter', font=font('Inter-Bold.otf', 32), fill=WHITE, anchor='lm')
    sd.text((30, scr.size[1] - 80), '▶ Tezi se share ho raha hai', font=font('InterDisplay-Black.otf', 40), fill=YEL, anchor='lm')
    pr = min(1.0, (i % 155) / 155)
    sd.rectangle((0, scr.size[1] - 8, int(scr.size[0] * pr), scr.size[1]), fill=RED)
    mask = Image.new('L', scr.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, scr.size[0] - 1, scr.size[1] - 1), radius=60, fill=255)
    phone.paste(scr, (42, 42), mask)
    d.rounded_rectangle((pw // 2 - 70, 50, pw // 2 + 110, 82), radius=16, fill=(10, 10, 10))
    phone = phone.resize((int(phone.size[0] * sc), int(phone.size[1] * sc)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = phone.split()[3].filter(ImageFilter.GaussianBlur(30))
    shadow = Image.new('RGBA', phone.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: int(v * 0.7)))
    base = back
    x, y = (W - phone.size[0]) // 2, (H - phone.size[1]) // 2 + 40
    base.alpha_composite(shadow, (x + 20, y + 30))
    base.alpha_composite(phone, (x, y))
    # VIRAL tag + SUSPENDED stamp
    if t > 0.3:
        draw_cue(base, ('S08', 0.3, 20, 'pill', pill('VIRAL VIDEO', RED, WHITE, 48), ('c', 210)), t)
    if t > 3.5:
        u = min(1, (t - 3.5) / 0.18)
        s = 1.9 - 0.9 * u
        st = Image.new('RGBA', (820, 330), (0, 0, 0, 0))
        sdd = ImageDraw.Draw(st)
        sdd.rounded_rectangle((10, 10, 810, 230), radius=20, outline=RED, width=14)
        sdd.text((410, 120), 'SUSPENDED', font=font('InterDisplay-Black.otf', 128), fill=RED, anchor='mm')
        sdd.text((410, 290), '3 DEC  •  ASI Narayanappa', font=font('InterDisplay-Black.otf', 46), fill=WHITE, anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
        st = st.resize((int(820 * s), int(330 * s)), Image.LANCZOS).rotate(-9, resample=Image.BICUBIC, expand=True)
        paste(base, st, (W - st.size[0]) / 2, 820 - st.size[1] / 2, min(1, u * 1.5))
    return base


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
        dd.text((W / 2, 140), 'real stories • 3D explained', font=font('Inter-SemiBold.otf', 36), fill=YEL, anchor='mm')
        paste(base, img, 0, 920 + int((1 - al) * 30), al)
    if n - i < 8:
        base = Image.blend(base, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (8 - (n - i)) / 8)
    return base


# ------------------------------------------------------------------ main frame function
def frame_at(gf):
    """global frame index -> RGBA image (1080x1920)"""
    for s in TL['scenes']:
        if s['f0'] <= gf < s['f0'] + s['n']:
            break
    lf = gf - s['f0']
    t_local = lf / FPS
    f = 0
    for c in s['clips']:
        L = (c[3] - c[2] + 1) if c[0] == 'seq' else (c[3] if c[0] == 'hold' else c[2])
        if lf < f + L:
            k = lf - f
            if c[0] == 'seq':
                base = grade(load_src(c[1], c[2] + k), 1.0, gf)
            elif c[0] == 'hold':
                z = 1 + (c[4] - 1) * (k / max(1, L - 1))
                base = grade(load_src(c[1], c[2]), z, gf)
            elif c[1] == 's08':
                base = s08_frame(k, L)
            else:
                base = s13_frame(k, L)
            break
        f += L
    # cues
    for cue in CUES:
        if cue[0] == s['name']:
            draw_cue(base, cue, t_local)
    if s['name'] != 'S13':
        # captions
        tg = gf / FPS
        for a, b, words in CAP_EV:
            if a <= tg < b:
                ci = caption_img(words)
                pop = min(1, (tg - a) / 0.08)
                if pop < 1:
                    ci2 = ci.resize((int(ci.size[0] * (0.92 + 0.08 * pop)), int(ci.size[1] * (0.92 + 0.08 * pop))), Image.LANCZOS)
                else:
                    ci2 = ci
                paste(base, ci2, (W - ci2.size[0]) / 2, 1370 - ci2.size[1] / 2 + ci.size[1] / 2 - 40)
                break
        # disclaimer (first 3 s)
        if gf < 3 * FPS:
            fdis = font('Inter-Medium.otf', 26)
            txt = 'Dramatised 3D reconstruction based on news reports. Allegations are unproven.'
            img = Image.new('RGBA', (W, 60), (0, 0, 0, 0))
            ImageDraw.Draw(img).text((W / 2, 30), txt, font=fdis, fill=(235, 235, 235), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
            paste(base, img, 0, 1760, min(1, (3 * FPS - gf) / 10))
        paste(base, WM, 24, 46)
    return base.convert('RGB')


def main():
    t_from = float(ARGS.get('from', 0)); t_to = float(ARGS.get('to', TL['frames'] / FPS))
    if 'stills' in ARGS:
        os.makedirs(R + '/renders_v2/stills', exist_ok=True)
        for ts in ARGS['stills'].split(','):
            gf = min(TL['frames'] - 1, int(float(ts) * FPS))
            frame_at(gf).save(R + '/renders_v2/stills/t%06.2f.jpg' % float(ts), quality=90)
        return
    out = ARGS.get('out', R + '/renders_v2/final_video_noaudio.mp4')
    f0, f1 = int(t_from * FPS), min(TL['frames'], int(t_to * FPS))
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(f0, f1):
        p.stdin.write(frame_at(gf).tobytes())
        if gf % 150 == 0:
            print('frame', gf, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out)


if __name__ == '__main__':
    main()
