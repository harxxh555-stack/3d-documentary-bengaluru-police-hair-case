"""X-ray monitor image sequences + hologram threat icons for the 3dhub airport X-ray (TIP) reel.
Original drawings (PIL). False-colour convention of dual-energy scanners: orange = organic, green = mixed,
blue/black = metal / dense. Output: renders/screens/<seq>/0001.png ..  and renders/icons/<name>.png
python3 gen_screens.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

R = '/home/user/projectxray/renders'
SW, SH = 960, 576                      # monitor 16:9.6 (0.53 x 0.32 m panel)
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def font(p, s): return ImageFont.truetype(p, s)

ORG = (238, 150, 60); GRN = (90, 170, 80); BLU = (40, 80, 170); DBL = (16, 24, 70)


def layer(size):
    return Image.new('RGB', size, (255, 255, 255))


def absorb(base, mask, col, a):
    """Multiply-blend an 'absorber' of colour col with opacity a where mask is set (transmission look)."""
    m = mask.convert('L').point(lambda v: int(v * a))
    tint = Image.new('RGB', base.size, col)
    mul = ImageChops.multiply(base, Image.composite(tint, Image.new('RGB', base.size, (255, 255, 255)), m))
    return mul


def blob(size, cx, cy, rx, ry, seed, n=14):
    rnd = random.Random(seed)
    im = Image.new('L', size, 0); d = ImageDraw.Draw(im)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n; r = 1 + rnd.uniform(-0.25, 0.25)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    d.polygon(pts, fill=255)
    return im.filter(ImageFilter.GaussianBlur(3))


def gun_mask(size, x, y, s=1.0, ang=0.0):
    """Generic pistol silhouette (slide, grip, trigger guard) — not a specific real model."""
    im = Image.new('L', (int(260 * s) + 40, int(200 * s) + 40), 0); d = ImageDraw.Draw(im)
    k = s
    d.rounded_rectangle([20, 20, 20 + 230 * k, 20 + 46 * k], radius=int(8 * k), fill=255)            # slide + barrel
    d.polygon([(20 + 120 * k, 20 + 40 * k), (20 + 205 * k, 20 + 40 * k), (20 + 222 * k, 20 + 175 * k),
               (20 + 168 * k, 20 + 182 * k), (20 + 150 * k, 20 + 80 * k)], fill=255)                     # grip
    d.arc([20 + 95 * k, 20 + 38 * k, 20 + 160 * k, 20 + 110 * k], 0, 180, fill=255, width=int(8 * k))   # trigger guard
    d.rectangle([20 + 118 * k, 20 + 46 * k, 20 + 128 * k, 20 + 80 * k], fill=200)                       # trigger
    im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    out = Image.new('L', size, 0); out.paste(im, (int(x - im.size[0] / 2), int(y - im.size[1] / 2)))
    return out


def bag_xray(w, h, seed=3, gun=None, variant=0):
    """One suitcase X-ray (w x h). gun: None or (gx, gy, scale, angle, alpha)."""
    rnd = random.Random(seed)
    im = layer((w, h))
    full = Image.new('L', (w, h), 0); dd = ImageDraw.Draw(full)
    # shell (weak organic) + frame
    dd.rounded_rectangle([20, 30, w - 20, h - 30], radius=36, fill=255)
    im = absorb(im, full.filter(ImageFilter.GaussianBlur(2)), (250, 225, 190), 0.55)
    edge = Image.new('L', (w, h), 0); ImageDraw.Draw(edge).rounded_rectangle([20, 30, w - 20, h - 30], radius=36, outline=255, width=7)
    im = absorb(im, edge, BLU, 0.75)
    # trolley rods + handle + wheels (metal)
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    for yy in (int(h * 0.30), int(h * 0.70)):
        d.rectangle([40, yy - 6, w - 70, yy + 6], fill=255)
    d.rounded_rectangle([w - 70, int(h * 0.26), w - 30, int(h * 0.74)], radius=10, outline=255, width=9)
    for (cx, cy) in ((45, 48), (45, h - 48), (w - 45, 48), (w - 45, h - 48)):
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=255)
    im = absorb(im, m.filter(ImageFilter.GaussianBlur(1.2)), DBL, 0.85)
    # clothes (organic blobs, layered)
    for i in range(7 + variant):
        b = blob((w, h), rnd.uniform(90, w - 120), rnd.uniform(70, h - 70), rnd.uniform(60, 140), rnd.uniform(35, 80), seed * 31 + i)
        im = absorb(im, b, ORG, rnd.uniform(0.35, 0.6))
    # shoes
    for i in range(2):
        b = blob((w, h), w * 0.22 + i * 55, h * 0.62, 70, 26, seed + 90 + i, n=10)
        im = absorb(im, b, (190, 110, 40), 0.75)
    # laptop (mixed) with battery + board (metal)
    lp = Image.new('L', (w, h), 0); ImageDraw.Draw(lp).rectangle([int(w * 0.50), int(h * 0.18), int(w * 0.86), int(h * 0.56)], fill=255)
    im = absorb(im, lp, GRN, 0.55)
    lb = Image.new('L', (w, h), 0); dl = ImageDraw.Draw(lb)
    dl.rectangle([int(w * 0.53), int(h * 0.44), int(w * 0.83), int(h * 0.52)], fill=255)
    for k in range(6):
        dl.rectangle([int(w * 0.56 + k * 22), int(h * 0.24), int(w * 0.56 + k * 22 + 12), int(h * 0.30)], fill=200)
    im = absorb(im, lb, BLU, 0.7)
    # charger + cable
    cb = Image.new('L', (w, h), 0); dc = ImageDraw.Draw(cb)
    dc.rectangle([int(w * 0.30), int(h * 0.22), int(w * 0.36), int(h * 0.30)], fill=255)
    pts = [(int(w * 0.33), int(h * 0.30))] + [(int(w * 0.33 + 60 * math.sin(t / 3)), int(h * 0.30 + t * 4)) for t in range(1, 22)]
    dc.line(pts, fill=255, width=4)
    im = absorb(im, cb, BLU, 0.8)
    # bottle (organic liquid)
    bt = Image.new('L', (w, h), 0); ImageDraw.Draw(bt).rounded_rectangle([int(w * 0.12), int(h * 0.18), int(w * 0.36), int(h * 0.30)], radius=16, fill=255)
    im = absorb(im, bt, ORG, 0.7)
    # umbrella / keys (metal lines)
    kk = Image.new('L', (w, h), 0); dk = ImageDraw.Draw(kk)
    dk.line([(int(w * 0.62), int(h * 0.80)), (int(w * 0.90), int(h * 0.66))], fill=255, width=6)
    dk.ellipse([int(w * 0.18), int(h * 0.78), int(w * 0.18) + 18, int(h * 0.78) + 18], outline=255, width=4)
    im = absorb(im, kk, BLU, 0.75)
    if gun:
        gx, gy, gs, ga, galpha = gun
        gm = gun_mask((w, h), gx * w, gy * h, gs, ga)
        im = absorb(im, gm.filter(ImageFilter.GaussianBlur(1.0)), DBL, 0.95 * galpha)
        gedge = gm.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
        im = absorb(im, gedge, (20, 60, 120), 0.6 * galpha)
    # detector noise + slight blur
    a = np.asarray(im).astype(np.float32)
    a += np.random.default_rng(seed).normal(0, 3.0, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))


def ui(img_bag, bag_x, msg=None, msg_col=None, box=None, box_on=True, lane='LANE 3', t='14:32'):
    """Full monitor frame: dark UI chrome, white image area, bag placed at bag_x (px, left edge)."""
    fr = Image.new('RGB', (SW, SH), (18, 22, 30)); d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, SW, 44], fill=(28, 34, 46))
    d.text((16, 10), 'X-RAY  %s' % lane, font=font(FB, 22), fill=(200, 210, 225))
    d.text((SW - 90, 10), t, font=font(FM, 22), fill=(170, 180, 195))
    d.rectangle([12, 54, SW - 12, SH - 64], fill=(250, 250, 248))
    area = Image.new('RGB', (SW - 24, SH - 118), (250, 250, 248))
    area.paste(img_bag, (int(bag_x), int((area.size[1] - img_bag.size[1]) / 2)))
    fr.paste(area, (12, 54))
    for i, lab in enumerate(('ORG', 'INORG', 'B/W', 'ZOOM', 'HI-PEN')):
        x = 14 + i * 120
        d.rounded_rectangle([x, SH - 54, x + 108, SH - 14], radius=6, fill=(40, 48, 62))
        d.text((x + 54, SH - 34), lab, font=font(FB, 18), fill=(185, 195, 210), anchor='mm')
    if box is not None and box_on:
        x0, y0, x1, y1 = box
        d.rectangle([x0 + 12, y0 + 54, x1 + 12, y1 + 54], outline=(235, 30, 30), width=6)
    if msg:
        bw = d.textlength(msg, font=font(FB, 34)) + 50
        d.rounded_rectangle([(SW - bw) / 2, SH * 0.40 - 34, (SW + bw) / 2, SH * 0.40 + 34], radius=10, fill=msg_col)
        d.text((SW / 2, SH * 0.40), msg, font=font(FB, 34), fill=(255, 255, 255), anchor='mm')
    return fr


def seq(name, n, fn):
    d = os.path.join(R, 'screens', name); os.makedirs(d, exist_ok=True)
    for f in range(1, n + 1):
        fn(f).save(os.path.join(d, '%04d.png' % f))
    print(name, n)


BW, BH = 640, 380
AREA_W = SW - 24
REST = (AREA_W - BW) / 2
G = (0.40, 0.58, 0.62, -12)            # gun position inside bag (rel), scale, angle
GBOX = None


def gun_box(bag_x):
    cx = bag_x + G[0] * BW; cy = (SH - 118 - BH) / 2 + G[1] * BH
    return (cx - 105, cy - 80, cx + 105, cy + 80)


def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)


BAG = bag_xray(BW, BH, 3)
BAG_G = bag_xray(BW, BH, 3, gun=(G[0], G[1], G[2], G[3], 1.0))
BAG2 = bag_xray(BW, BH, 11, variant=2)
BAG2_G = bag_xray(BW, BH, 11, gun=(G[0], G[1], G[2], G[3], 1.0), variant=2)
BAG3 = bag_xray(BW, BH, 23, variant=1)


def s_normal(f):            # bag scrolls in from the right and stops (60 f)
    x = AREA_W - (AREA_W - REST) * ease((f - 1) / 34)
    return ui(BAG, x)


def s_hook(f):              # gun bag, red box flashing (60 f)
    return ui(BAG_G, REST, box=gun_box(REST), box_on=(f // 5) % 2 == 0)


def s_tip(f):               # projected gun fades in on a clean bag (60 f)
    a = ease((f - 14) / 10)
    im = bag_xray(BW, BH, 3, gun=(G[0], G[1], G[2], G[3], a)) if 0 < a < 1 else (BAG_G if a >= 1 else BAG)
    return ui(im, REST, box=gun_box(REST) if f > 30 else None, box_on=(f // 5) % 2 == 0)


def s_test(f):              # officer flagged it: TIP message (60 f)
    if f < 12:
        return ui(BAG_G, REST, box=gun_box(REST))
    return ui(BAG, REST, msg='TIP TEST  \u2713  BAG CLEAR', msg_col=(20, 150, 70))


def s_miss(f):              # bag with projected gun scrolls away unflagged -> MISSED (60 f)
    x = REST - (REST + BW + 40) * ease((f - 1) / 30)
    if f <= 32:
        return ui(BAG2_G, x)
    return ui(BAG2_G, -BW - 50, msg='TIP MISSED  \u2717  LOGGED', msg_col=(200, 30, 30))


def s_real(f):              # real gun: red box steady + THREAT (90 f)
    x = AREA_W - (AREA_W - REST) * ease((f - 1) / 24)
    if f < 36:
        return ui(BAG2_G, x)
    return ui(BAG2_G, REST, box=gun_box(REST), msg='THREAT  \u2014  BAG STOP' if f > 52 else None, msg_col=(200, 30, 30))


def s_many(f):              # time-lapse: bags racing past (90 f)
    bags = [BAG, BAG3, BAG2, BAG, BAG3, BAG2, BAG]
    x = AREA_W - (f - 1) * 38
    fr = Image.new('RGB', (AREA_W, SH - 118), (250, 250, 248))
    for i, b in enumerate(bags):
        fr.paste(b, (int(x + i * (BW + 60)), int((SH - 118 - BH) / 2)))
    return ui(fr, 0)


ICONS = ['gun', 'knife', 'bomb', 'scissors', 'grenade', 'blade', 'bullet', 'lighter']


def icon(name, s=256, col=(90, 200, 255)):
    im = Image.new('L', (s, s), 0); d = ImageDraw.Draw(im)
    if name == 'gun':
        g = gun_mask((s, s), s / 2, s / 2, 0.85, -8); im = g
    elif name == 'knife':
        d.polygon([(30, 150), (180, 110), (215, 125), (60, 165)], fill=255); d.rounded_rectangle([170, 112, 240, 140], radius=8, fill=255)
    elif name == 'bomb':
        for k in range(3):
            d.rounded_rectangle([40 + k * 50, 70, 80 + k * 50, 190], radius=12, fill=255)
        d.rectangle([40, 115, 180, 135], fill=0); d.line([(180, 120), (230, 80)], fill=255, width=6)
    elif name == 'scissors':
        d.ellipse([40, 60, 100, 120], outline=255, width=14); d.ellipse([40, 140, 100, 200], outline=255, width=14)
        d.polygon([(95, 105), (230, 140), (95, 150)], fill=255); d.polygon([(95, 155), (230, 120), (95, 110)], fill=255)
    elif name == 'grenade':
        d.ellipse([60, 70, 190, 215], fill=255); d.rectangle([110, 40, 150, 75], fill=255); d.arc([140, 30, 200, 90], 180, 360, fill=255, width=8)
    elif name == 'blade':
        d.polygon([(40, 128), (128, 60), (216, 128), (128, 196)], fill=255); d.ellipse([110, 110, 146, 146], fill=0)
    elif name == 'bullet':
        for k in range(4):
            x = 50 + k * 42; d.rounded_rectangle([x, 80, x + 28, 190], radius=12, fill=255); d.rectangle([x, 160, x + 28, 190], fill=180)
    elif name == 'lighter':
        d.rounded_rectangle([90, 70, 165, 200], radius=10, fill=255); d.rectangle([100, 50, 155, 72], fill=200)
    glow = im.filter(ImageFilter.GaussianBlur(10))
    edge = im.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
    a = np.maximum(np.asarray(im) * 0.55, np.maximum(np.asarray(edge) * 1.0, np.asarray(glow) * 0.6))
    rgba = np.zeros((s, s, 4), np.uint8); rgba[..., :3] = col; rgba[..., 3] = np.clip(a, 0, 255)
    # rounded tile frame
    fr = Image.new('L', (s, s), 0); ImageDraw.Draw(fr).rounded_rectangle([6, 6, s - 6, s - 6], radius=22, outline=255, width=5)
    rgba[..., 3] = np.maximum(rgba[..., 3], np.asarray(fr) * 0.8)
    return Image.fromarray(rgba, 'RGBA')


if __name__ == '__main__':
    os.makedirs(R + '/icons', exist_ok=True)
    for nm in ICONS:
        icon(nm).save(R + '/icons/%s.png' % nm)
    icon('gun', col=(255, 60, 50)).save(R + '/icons/gun_red.png')
    seq('normal', 60, s_normal); seq('hook', 60, s_hook); seq('tip', 60, s_tip); seq('test', 60, s_test)
    seq('miss', 60, s_miss); seq('real', 90, s_real); seq('many', 90, s_many)
    BAG_G.save(R + '/screens/bag_gun.png'); BAG.save(R + '/screens/bag_clean.png')
