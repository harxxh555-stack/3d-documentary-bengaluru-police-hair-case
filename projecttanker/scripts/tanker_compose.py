"""3dhub 'Tanker palta, log tel lootne daude' compositor: rendered shots + 2D top-down maps -> graded 1080x1920 -> H.264.
Engagement layer: hook, progress bar, word-pop captions, GALTI stamp, x-ray tint label, danger vignette, FOOOSH flash,
animated vapour/fire maps, Bahawalpur fact card, safety checklist, CTA + loop.
Usage: python3 tanker_compose.py [draft] [to=s] [out=path] [stills=t1,t2] [caps=file]"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/projectks/v2/scripts'); sys.path.insert(0, '/home/user/project13/scripts'); sys.path.insert(0, '/home/user/projecttanker/scripts')
_src = open('/home/user/projectks/v2/scripts/v2_compose.py').read()
_src = _src[:_src.index('CAP_EVENTS = []')].replace('from v2_edl import SHOTS, STARTS, TOTAL, FPS, CAPS, V2, t_of, IMP_IDX', 'FPS = 30; V2 = "/"')
exec(_src)
from tanker_edl import EDL, speed, NSRC as NSRC_, t_of, ST
R = '/home/user/projecttanker'; FR = R + '/renders/frames/'
ARGS = dict(a.split('=', 1) if '=' in a else (a, True) for a in sys.argv[1:])
DRAFT = 'draft' in ARGS
GRN = (90, 230, 120); RD = (255, 64, 56); ORG = (255, 150, 40); CYAN = (110, 220, 255)
TOTAL = int(round(EDL[-1][2] * FPS))
CAPS = [(0.0, 1.45, 'Highway pe tanker palat gaya…'), (1.78, 3.05, 'tel sadak pe beh raha hai…'),
        (3.46, 5.7, 'aur log baltiyan lekar daud pade.'), (6.06, 8.6, 'Ye sabse khatarnak galti hai. Kyun?'),
        (9.02, 10.65, 'Petrol sirf liquid nahi hai…'),
        (10.95, 15.35, 'ye har pal hawa mein bhaap, yaani vapour, chhodta rehta hai — thand mein bhi.'),
        (15.68, 17.65, 'Ye vapour hawa se bhaari hota hai…'), (18.06, 22.3, 'isliye zameen ke paas, chupchaap, door tak phail jaata hai.'),
        (22.76, 26.6, 'Ab socho… is invisible baadal ke andar das-bees log khade hain.'),
        (27.02, 28.1, 'Kisi ne beedi jalayi…'), (28.41, 29.9, 'kisi bike ka garam engine…'), (30.18, 32.25, 'ya metal baalti ki ek chingaari…'),
        (32.56, 33.3, 'FOOOSH!'), (33.58, 37.0, 'Poora vapour cloud ek second mein aag ka gola ban jaata hai.'),
        (37.31, 41.75, 'Aur aag sirf tanker pe nahi — wahan tak jaati hai jahan tak vapour phaila tha.'),
        (42.12, 47.4, 'Isiliye aise haadson mein aksar tanker ke paas khade log hi sabse zyada jhulaste hain.'),
        (47.74, 54.25, '2017 mein Pakistan ke Bahawalpur mein aise hi ek haadse mein 200 se zyada logon ki jaan gayi thi.'),
        (54.66, 56.6, 'Toh agar kabhi tanker palta dikhe:'), (56.75, 58.75, 'door raho — kam se kam sau meter.'),
        (59.02, 60.5, 'Hawa ki ulti disha mein jao.'), (60.79, 63.55, 'Koi aag, cigarette, ya engine start mat karo.'),
        (63.83, 65.75, 'Aur turant 112 pe call karo.'), (66.17, 68.8, 'Thoda sa free tel… zindagi se mehenga nahi hai.'),
        (69.13, 72.9, 'Ye video us dost ko bhejo jo "bas ek baalti" bolta hai.')]
if 'caps' in ARGS:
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


def with_emoji(im, ch, h=None, left=False):
    e = emoji_img(ch, h or int(im.size[1] * 0.62))
    out = Image.new('RGBA', (im.size[0] + e.size[0] + 10, max(im.size[1], e.size[1])), (0, 0, 0, 0))
    if left:
        out.alpha_composite(e, (0, (out.size[1] - e.size[1]) // 2)); out.alpha_composite(im, (e.size[0] + 10, (out.size[1] - im.size[1]) // 2))
    else:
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


def stack(*ims, gap=-6):
    w = max(i.size[0] for i in ims); h = sum(i.size[1] for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for i in ims:
        out.alpha_composite(i, ((w - i.size[0]) // 2, y)); y += i.size[1] + gap
    return out


PREV = text_img([('PREVIEW', (255, 90, 80)), (' • renders in progress', WHITE)], 30, stroke=0, pad=(16, 8), bg=(0, 0, 0, 170))
LABEL = pill('Simplified 3D explainer  •  stylised  •  fictional brand')
Y0 = SAFE_TOP + 40
FOOOSH_T = t_of('T7', 30)

HOOK = stack(title_bar('TANKER PALTA…', size=70), with_emoji(text_img([('LOG TEL LOOTNE DAUDE', YEL)], 70, stroke=9, pad=(10, 6)), '😨'), gap=8)
INFO = [
    (0.0, 5.95, HOOK, Y0 - 10),
    (6.05, 8.9, with_emoji(text_img([('SABSE BADI GALTI', RD)], 84, stroke=9, pad=(10, 6)), '⚠️'), Y0),
    (9.0, 15.45, with_emoji(card([('PETROL ', ORG), ('= BHAAP', WHITE)], 'har pal vapour chhodta hai', s1=72, s2=40), '♨️'), Y0),
    (15.6, 22.45, with_emoji(card([('VAPOUR ', ORG), ('> HAWA', WHITE)], 'bhaari — zameen ke paas phailta', s1=72, s2=40), '⬇️'), Y0),
    (22.6, 26.8, card([('INVISIBLE ', WHITE), ('BAADAL', ORG)], 'log iske andar khade hain', s1=72, s2=40), Y0),
    (26.9, 28.3, with_emoji(text_img([('BEEDI / MACHIS', YEL)], 78, stroke=9, pad=(10, 6)), '🔥'), Y0),
    (28.35, 30.0, with_emoji(text_img([('GARAM ENGINE', YEL)], 82, stroke=9, pad=(10, 6)), '🏍️'), Y0),
    (30.05, 32.4, with_emoji(text_img([('METAL KI CHINGAARI', YEL)], 70, stroke=9, pad=(10, 6)), '✨'), Y0),
    (FOOOSH_T, FOOOSH_T + 1.0, text_img([('FOOOSH!', ORG)], 150, stroke=12, pad=(10, 6)), Y0 + 60),
    (FOOOSH_T + 1.05, 37.2, with_emoji(card([('1 SECOND ', RD), ('MEIN AAG KA GOLA', WHITE)], 'poora vapour cloud jal uthta hai', s1=58, s2=38), '💥'), Y0),
    (37.25, 42.0, card([('AAG ', RD), ('= VAPOUR KA AREA', WHITE)], 'sirf tanker nahi — door tak', s1=64, s2=40), Y0),
    (42.05, 47.55, card([('SABSE ZYADA KHATRA', RD)], 'tanker ke paas khade logon ko', s1=64, s2=40), Y0),
    (66.1, 68.95, with_emoji(text_img([('ZINDAGI ', WHITE), ('> FREE TEL', YEL)], 80, stroke=9, pad=(10, 6)), '🙏'), Y0),
    (69.0, 73.2, with_emoji(text_img([('SHARE KARO', YEL)], 92, stroke=9, pad=(10, 6)), '👇'), Y0),
]
STAMPS = [(6.7, 8.9, stamp('GALTI ❌'.replace(' ❌', ''), RD, 170, -8), 0.40)]
XMARK = emoji_img('❌', 120)
SHOT_ZOOM = dict(T1B=1.03, T1=1.04, T2=1.04, T6B=1.1, T10=1.06, T11=1.05)
HITS = [6.7, FOOOSH_T, 37.2]
DANGER = (FOOOSH_T, 47.6)
FOLLOW_T = 69.0
FOLLOW = pill('Follow karo — aise hi 3D explainers', 30, bg=(200, 20, 30, 230), fg=(255, 255, 255))
XRAY_TAG = pill('X-RAY VIEW: petrol vapour (asli mein dikhta nahi)', 28, bg=(255, 120, 20, 220), fg=(0, 0, 0))

# safety checklist (T10)
CHECK = [(56.75, '📏', '100 m DOOR RAHO'), (59.02, '🌬️', 'HAWA KI ULTI DISHA'), (60.79, '🚭', 'NO AAG / ENGINE'), (63.83, '📞', '112 CALL KARO')]
CHECK_IM = [with_emoji(text_img([(txt, WHITE)], 54, stroke=0, pad=(18, 8)), e, h=60, left=True) for _, e, txt in CHECK]
CHECK_HEAD = title_bar('TANKER PALTA DIKHE TOH:', bg=(20, 140, 60), size=50)


def checklist(t):
    im = Image.new('RGBA', (W - 120, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = sum(1 for t0, _, _ in CHECK if t >= t0)
    hh = 110 + 100 * max(1, n)
    d.rounded_rectangle((0, 0, im.size[0] - 1, hh), radius=26, fill=(6, 10, 12, 200))
    im.alpha_composite(CHECK_HEAD, ((im.size[0] - CHECK_HEAD.size[0]) // 2, 14))
    for i, (t0, _, _) in enumerate(CHECK):
        if t >= t0:
            k = min(1, (t - t0) / 0.2)
            ci = CHECK_IM[i].copy(); ci.putalpha(ci.getchannel('A').point(lambda v: int(v * k)))
            im.alpha_composite(ci, (30 + int(40 * (1 - k)), 110 + 100 * i))
            ok = emoji_img('✅', 50); im.alpha_composite(ok, (im.size[0] - 80, 122 + 100 * i))
    return im


# Bahawalpur fact card
def bhw_card():
    im = Image.new('RGBA', (W - 100, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=30, fill=(10, 8, 6, 215), outline=(255, 120, 40, 255), width=4)
    a = text_img([('25 JUNE 2017', YEL)], 50, stroke=0, pad=(10, 4))
    b = text_img([('BAHAWALPUR, PAKISTAN', WHITE)], 62, stroke=0, pad=(10, 4))
    c = text_img([('tanker palta • log tel bharne pahunche', (220, 220, 220))], 38, fname='InterDisplay-Bold.otf', stroke=0, pad=(10, 4))
    e = text_img([('200+ ', RD), ('JAANEIN GAYI', WHITE)], 92, stroke=0, pad=(10, 4))
    f_ = text_img([('(news reports)', (170, 170, 170))], 30, fname='InterDisplay-Bold.otf', stroke=0, pad=(10, 4))
    y = 40
    for part in (a, b, c, e, f_):
        im.alpha_composite(part, ((im.size[0] - part.size[0]) // 2, y)); y += part.size[1] + (34 if part is c else 14)
    return im


BHW = bhw_card()

# ------------------------------------------------------------------ 2D top-down map (world -> screen)
MS = 44.0
POOL_C = (-1.2, 0.6); IGN = (-9.0, -3.2)
CROWD = [(-4.0, -2.4), (-1.5, -3.0), (1.4, -2.6), (3.6, -1.9), (-6.6, -1.2), (5.9, -0.6), (-2.9, 0.3), (0.4, -0.6),
         (-6.0, -3.3), (-5.2, 0.4), (-8.2, -2.3)]


def w2s(x, y):
    return W / 2 + (y + 0.5) * MS, 1000 - (x + 2.0) * MS


_MAPG = None


def _map_grids():
    global _MAPG
    if _MAPG is None:
        s = 2
        yy, xx = np.mgrid[0:H // s, 0:W // s].astype(np.float32) * s
        wy = (xx - W / 2) / MS - 0.5
        wx = (1000 - yy) / MS - 2.0
        _MAPG = (wx, wy, s)
    return _MAPG


def _blob(wx, wy, cx, cy, rx, ry, t, seed=0):
    a = np.arctan2((wy - cy) / ry, (wx - cx) / rx)
    k = 1 + 0.18 * np.sin(3 * a + seed + 0.6 * t) + 0.1 * np.sin(5 * a + 2 * seed - 0.9 * t) + 0.06 * np.sin(9 * a + t)
    return ((wx - cx) / rx) ** 2 + ((wy - cy) / ry) ** 2 - k ** 2      # <0 inside


def map_base():
    im = Image.new('RGB', (W, H), (24, 26, 20)); d = ImageDraw.Draw(im)
    def band(y0, y1, col):
        x0, _ = w2s(0, y0); x1, _ = w2s(0, y1); d.rectangle((min(x0, x1), 0, max(x0, x1), H), fill=col)
    band(-17.6, -10.1, (52, 52, 54)); band(-6.35, -3.95, (34, 52, 30)); band(-3.75, 3.75, (58, 58, 60)); band(3.75, 5.35, (72, 70, 66))
    for yy, col in ((-3.6, (210, 170, 40)), (3.6, (220, 220, 215))):
        x, _ = w2s(0, yy); d.line((x, 0, x, H), fill=col, width=4)
    for i in range(-10, 10):
        _, sy = w2s(i * 9.0, 0); x, _ = w2s(0, 0)
        d.line((x, sy, x, sy - 3.0 * MS), fill=(220, 220, 215), width=4)
    # pool
    pts = []
    for i in range(96):
        a = i / 96 * math.tau; ph = (1.2, 3.4, 0.7)
        k = 1 + 0.22 * math.sin(3 * a + ph[0]) + 0.12 * math.sin(5 * a + ph[1]) + 0.07 * math.sin(9 * a + ph[2])
        pts.append(w2s(POOL_C[0] + 5.5 * 1.45 * k * math.cos(a), POOL_C[1] + 5.5 * 0.8 * k * math.sin(a)))
    d.polygon(pts, fill=(60, 44, 20))
    # tanker (overturned, along the road)
    cx, cy = 0.0, 3.6
    body = [w2s(cx - 4.6, cy - 1.0), w2s(cx + 1.3, cy - 1.0), w2s(cx + 1.3, cy + 1.0), w2s(cx - 4.6, cy + 1.0)]
    d.polygon(body, fill=(190, 192, 196), outline=(30, 30, 30))
    d.polygon([w2s(cx + 1.5, cy - 1.0), w2s(cx + 3.9, cy - 1.0), w2s(cx + 3.9, cy + 1.0), w2s(cx + 1.5, cy + 1.0)], fill=(230, 110, 20), outline=(30, 30, 30))
    tx, ty = w2s(cx - 1.6, cy + 1.6)
    d.rounded_rectangle((tx - 10, ty - 120, tx + 52, ty + 120), radius=14, fill=(230, 110, 20))
    t_im = Image.new('RGBA', (240, 60), (0, 0, 0, 0))
    ImageDraw.Draw(t_im).text((120, 30), 'TANKER', font=font('InterDisplay-Black.otf', 40), fill=(0, 0, 0), anchor='mm')
    t_im = t_im.rotate(90, expand=True)
    im.paste(t_im, (int(tx + 21 - t_im.size[0] / 2), int(ty - t_im.size[1] / 2)), t_im)
    return im


_rng = np.random.default_rng(7)
NOISE = np.asarray(Image.fromarray((_rng.random((H // 2 + 300, W // 2 + 300)) * 255).astype(np.uint8)).filter(
    ImageFilter.GaussianBlur(14))).astype(np.float32)
NOISE = (NOISE - NOISE.min()) / (NOISE.max() - NOISE.min() + 1e-6)


def noise_at(lt, sp=(40, 25)):
    ox = int(150 + sp[0] * math.sin(lt * 0.5)); oy = int(150 - sp[1] * lt)
    oy = max(0, min(300, oy % 300))
    return NOISE[oy:oy + H // 2, ox:ox + W // 2]


MAPBASE = None


def people(img, t, fire_k=None, bad=False):
    d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(CROWD):
        sx, sy = w2s(x, y)
        col = (255, 255, 255)
        if bad:
            col = (255, 80, 60) if int(t * 4 + i) % 2 == 0 else (255, 255, 255)
        if fire_k is not None and fire_k[i]:
            col = (40, 30, 25)
        d.ellipse((sx - 15, sy - 15, sx + 15, sy + 15), fill=col, outline=(0, 0, 0), width=4)
    bx, by = w2s(*IGN)
    e = emoji_img('🏍️', 64); img.alpha_composite(e, (int(bx - e.size[0] / 2), int(by - e.size[1] / 2)))


def map_frame(kind, lt, dur):
    global MAPBASE
    if MAPBASE is None:
        MAPBASE = map_base()
    wx, wy, s = _map_grids()
    base = np.asarray(MAPBASE).astype(np.float32)
    cx, cy = POOL_C[0] - 2.0, POOL_C[1] - 1.0
    if kind == 'map1':
        u = min(1, lt / (dur * 0.7)); u = 1 - (1 - u) ** 2
        rx, ry = 6 + 9.5 * u, 3.5 + 6.0 * u
        f = _blob(wx, wy, cx, cy, rx, ry, lt * 2)
        m = np.clip(-f * 1.6, 0, 1) ** 0.6
        nz = 0.55 + 0.75 * noise_at(lt)
        a = (m * nz * 0.62)[..., None]
        col = np.array([255, 130, 30], np.float32)
        lay = np.repeat(np.repeat(a, s, 0), s, 1)
        out = base * (1 - lay) + col * lay
        img = to_img(out)
        people(img, lt, bad=lt > dur * 0.45)
        tag = pill('VAPOUR CLOUD  (aankh se nahi dikhta)', 34, bg=(255, 120, 20, 230), fg=(0, 0, 0))
        img.alpha_composite(tag, ((W - tag.size[0]) // 2, int(H * 0.62)))
        return img
    # map2: flame front from the ignition point across the full cloud
    rx, ry = 15.5, 9.5
    f = _blob(wx, wy, cx, cy, rx, ry, 4.0)
    cloud = np.clip(-f * 1.6, 0, 1) ** 0.6
    R = 2 + 26 * min(1, lt / (dur * 0.45)) ** 1.2
    dist = np.sqrt((wx - IGN[0]) ** 2 + (wy - IGN[1]) ** 2)
    burn = np.clip((R - dist) / 2.0, 0, 1)
    fl = np.clip(0.55 + 0.8 * noise_at(lt * 6, (60, 60)), 0, 1)
    a = (cloud * burn * fl)[..., None]
    hot = np.clip(1 - (R - dist) / 6.0, 0, 1)[..., None]
    col = np.array([255, 90, 10], np.float32) * (1 - hot) + np.array([255, 225, 120], np.float32) * hot
    lay_a = np.repeat(np.repeat(a, s, 0), s, 1); lay_c = np.repeat(np.repeat(col, s, 0), s, 1)
    ghost = np.repeat(np.repeat((cloud * 0.25)[..., None], s, 0), s, 1)
    out = base * (1 - ghost) + np.array([255, 130, 30], np.float32) * ghost
    out = out * (1 - lay_a) + lay_c * lay_a
    img = to_img(out)
    fk = [math.hypot(x - IGN[0], y - IGN[1]) < R for x, y in CROWD]
    people(img, lt, fire_k=fk)
    # front ring
    d = ImageDraw.Draw(img)
    bx, by = w2s(*IGN)
    if R < 30:
        d.ellipse((bx - R * MS, by - R * MS, bx + R * MS, by + R * MS), outline=(255, 240, 180, 200), width=5)
    return img


def danger_vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    return np.clip((r - 0.55) / 0.9, 0, 1)[..., None].astype(np.float32)


RADIAL = danger_vignette()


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
        k_ = len(pr) - 1 if mode in ('freeze', 'card', 'map1', 'map2') else min(len(pr) - 1, int(len(pr) * min(0.999, lt / dur)))
        return Image.open(FR + 'probe_' + d + '/' + pr[k_]).convert('RGB').resize((648, 1152), Image.BICUBIC)
    n = nframes(d)
    if n:
        return load(FR + d, min(n, sf))
    return Image.new('RGB', (648, 1152), (5, 8, 25))


def frame_at(gf):
    t = gf / FPS
    nm, d, f0, mode, lf, lt, dur = shot_at(gf)
    hit = min([t - h for h in HITS if 0 <= t - h < 0.5], default=None)
    if mode in ('map1', 'map2'):
        img = map_frame(mode, lt, dur)
        a = np.asarray(img.convert('RGB')).astype(np.float32)
        if lt < 0.12:
            a = a * 0.5 + 255 * 0.5
        a = a * vignette()
    else:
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
        if mode in ('freeze', 'card'):
            zm *= 1.0 + 0.12 * math.sin(min(1, lt / dur) * math.pi / 2)
        if nm == 'SAD':
            zm *= 1.0 + 0.08 * lt / dur
        if hit is not None:
            zm *= 1.0 + 0.07 * math.exp(-hit / 0.12)
        dx = 6 * math.sin(t * 0.9 + 1.3) + 2.5 * math.sin(t * 2.3 + 0.4)
        dy = 4 * math.sin(t * 0.7 + 2.1) + 2 * math.sin(t * 1.9 + 1.0)
        if hit is not None:
            k = 22 * math.exp(-hit / 0.15)
            dx += k * math.sin(gf * 2.7); dy += k * math.cos(gf * 3.3)
        if nm == 'T7' and t > FOOOSH_T:
            k = 9 * math.exp(-(t - FOOOSH_T) / 1.2)
            dx += k * math.sin(gf * 2.1); dy += k * math.cos(gf * 2.9)
        a = base_grade(src, gf, zoom=zm, dx=dx, dy=dy)
        if mode == 'freeze':
            k = min(1, lt / 0.2)
            a = desat(a, 0.7 * k, (1.05, 0.95, 0.95))
            if lt < 0.08:
                a = a * 0.35 + 255 * 0.65
        if nm in ('SAD', 'BHW'):
            a = desat(a, 0.55 if nm == 'SAD' else 0.75, (1.0, 0.9, 0.82)) * (0.75 if nm == 'SAD' else 0.45)
        if mode == 'card':
            a = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32)
    if DANGER[0] <= t < DANGER[1]:
        p = 0.5 + 0.5 * math.sin((t - DANGER[0]) * 2 * math.pi * 1.2)
        a = a * (1 - RADIAL * 0.3) + RADIAL * np.array([255, 60, 10], np.float32) * (0.10 + 0.14 * p)
    if hit is not None and hit < 0.1:
        a = a * 0.4 + 255 * 0.6
    if gf >= TOTAL - 8:
        k = (gf - (TOTAL - 8)) / 8.0
        a = a * (1 - k) + base_grade(src_frame('T1', 1, 0, 1, ''), 0, zoom=1.02 * SHOT_ZOOM['T1']) * k
    img = to_img(a)
    if nm in ('T4', 'T6B'):
        img.alpha_composite(XRAY_TAG, ((W - XRAY_TAG.size[0]) // 2, int(H * 0.60)))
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
            if u >= 1:
                img.alpha_composite(XMARK, ((W + im2.size[0]) // 2 - 70, int(H * yf) - im2.size[1] // 2 - 60))
    if nm == 'BHW':
        k = min(1, lt / 0.3)
        b = BHW.copy(); b.putalpha(b.getchannel('A').point(lambda v: int(v * k)))
        img.alpha_composite(b, ((W - b.size[0]) // 2, int(H * 0.30)))
    if nm == 'T10':
        img.alpha_composite(checklist(t), (60, Y0))
    cap = caption_at(t)
    if cap is not None:
        img.alpha_composite(cap, ((W - cap.size[0]) // 2, int(H * 0.70)))
    if t >= FOLLOW_T:
        img.alpha_composite(FOLLOW, ((W - FOLLOW.size[0]) // 2, H - 228))
    img.alpha_composite(LABEL, ((W - LABEL.size[0]) // 2, H - 150))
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
    out = ARGS.get('out', R + '/renders/tanker_noaudio.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for gf in range(0, f1):
        p.stdin.write(frame_at(gf).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, f1)


if __name__ == '__main__':
    main()
