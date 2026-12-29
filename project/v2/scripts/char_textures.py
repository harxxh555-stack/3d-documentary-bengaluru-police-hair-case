"""Recolour Microsoft Rocketbox (MIT) character textures into the 3dhub cast.

Writes PNGs to v2/assets/characters/<role>/ . Run with plain python3 (PIL + numpy).
Pixel rules work in HSV: a skin mask (warm hue, mid saturation) is protected / re-toned,
clothing pixels are re-hued while keeping their luminance, so folds and weave survive.
"""
import os, sys, json
import numpy as np
from PIL import Image

RB = '/home/user/assets_src/rocketbox/Assets/Avatars/'
OUT = '/home/user/project/v2/assets/characters/'

CAST = {
    'sonu':     dict(src='Adults/Female_Adult_12', code='f012'),
    'narayan':  dict(src='Professions/Police_Male_01', code='m220'),
    'cop2':     dict(src='Adults/Male_Adult_14', code='m012'),
    'lady':     dict(src='Adults/Female_Adult_09', code='f009'),
    'employee': dict(src='Professions/Business_Male_02', code='m008'),
    'judge':    dict(src='Adults/Male_Adult_03', code='m004'),
    'byst1':    dict(src='Adults/Male_Adult_15', code='m204'),
    'byst2':    dict(src='Adults/Male_Adult_17', code='m022'),
    'lawyer':   dict(src='Professions/Business_Male_01', code='m005'),
    'guest':    dict(src='Adults/Male_Adult_08', code='m014'),
    'recep':    dict(src='Professions/Business_Female_01', code='f014'),
    'jeweller': dict(src='Adults/Male_Adult_05', code='m009'),
    'cust':     dict(src='Adults/Female_Adult_03', code='f003'),
    'tman':     dict(src='Adults/Male_Adult_06', code='m011'),
    'twoman':   dict(src='Adults/Female_Adult_08', code='f008'),
}

KHAKI_H = 38 / 360.0


def rgb2hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    rm = m & (mx == r); gm = m & (mx == g) & ~rm; bm = m & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = (b - r)[gm] / d[gm] + 2
    h[bm] = (r - g)[bm] / d[bm] + 4
    h = h / 6.0
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h, s, mx


def hsv2rgb(h, s, v):
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    p = v * (1 - s); q = v * (1 - f * s); t = v * (1 - (1 - f) * s)
    out = np.zeros(h.shape + (3,))
    for k, (R, G, B) in enumerate(((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))):
        sel = i == k
        out[sel, 0] = R[sel]; out[sel, 1] = G[sel]; out[sel, 2] = B[sel]
    return out


def skin_mask(h, s, v):
    hd = h * 360
    return (hd > 4) & (hd < 42) & (s > 0.22) & (s < 0.75) & (v > 0.25)


def load(p):
    im = Image.open(p)
    a = np.asarray(im.convert('RGBA')).astype(np.float64) / 255.0
    return a


FLAT_MASK = [None]


def save(a, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)).save(p)


def recolour(rgb, mask, hue, sat, vscale=1.0, vadd=0.0, vgamma=1.0):
    h, s, v = rgb2hsv(rgb)
    v2 = np.clip(np.power(np.clip(v, 0, 1), vgamma) * vscale + vadd, 0, 1)
    new = hsv2rgb(np.full_like(h, hue), np.full_like(s, sat) * (0.85 + 0.3 * s), v2)
    out = rgb.copy(); out[mask] = new[mask]
    return out


def tone_skin(rgb, mask, mul):
    out = rgb.copy()
    out[mask] = np.clip(rgb[mask] * np.array(mul), 0, 1)
    return out


def body(role, code, src):
    return load(f'{RB}{src}/Textures/{code}_body_color.tga')


def head(role, code, src):
    return load(f'{RB}{src}/Textures/{code}_head_color.tga')


INDIAN_FROM_LIGHT = (0.74, 0.60, 0.50)   # light-skinned source -> warm medium brown
SLIGHT_WARM = (0.92, 0.84, 0.78)


def process(role):
    FLAT_MASK[0] = None
    c = CAST[role]; code, src = c['code'], c['src']
    out = OUT + role + '/'
    B = body(role, code, src); Hd = head(role, code, src)
    rgbB, rgbH = B[..., :3], Hd[..., :3]
    hB, sB, vB = rgb2hsv(rgbB); hH, sH, vH = rgb2hsv(rgbH)
    skB, skH = skin_mask(hB, sB, vB), skin_mask(hH, sH, vH)
    hd = hB * 360
    if role == 'sonu':
        dark = ~skB & (vB < 0.42)
        green = ~skB & (hd > 80) & (hd < 170) & (sB > 0.25)
        purple = ~skB & (hd > 250) & (hd < 330) & (sB > 0.2)
        denim = ~skB & (hd >= 180) & (hd < 250) & (sB > 0.12) & ~dark
        H, W = vB.shape
        yy = np.arange(H)[:, None] / H
        # sweater: dark hoodie + trims + logo -> navy cable-knit look
        logo = ~skB & (hd >= 180) & (hd < 250) & (sB > 0.12) & (yy < 0.55)
        denim = denim & (yy >= 0.55)
        sweater = (dark | green | purple | logo) & (yy < 0.80)
        hh, ss, vv = rgb2hsv(rgbB)
        flat = rgbB.copy(); flat[sweater] = (rgbB[sweater] * (np.minimum(vv[sweater], 0.30) / np.maximum(vv[sweater], 1e-3))[:, None])
        rgbB = recolour(flat, sweater, 226 / 360, 0.62, vscale=1.05, vadd=0.07, vgamma=0.9)
        # shorts: light-blue denim
        shorts = denim | (~skB & ~sweater & (yy > 0.55) & (yy < 0.80))
        rgbB = recolour(rgbB, shorts, 210 / 360, 0.42, vscale=1.25, vadd=0.18)
        # sneakers at the bottom of the atlas -> red slides colour
        shoes = ~skB & (yy >= 0.80)
        rgbB = recolour(rgbB, shoes, 356 / 360, 0.70, vscale=0.9, vadd=0.10)
        rgbB = tone_skin(rgbB, skB, INDIAN_FROM_LIGHT)
        # head: hair -> near-black brown, skin -> Indian tone
        hairH = ~skH & (vH < 0.75) & ((hH * 360 < 50) | (sH < 0.25))
        rgbH = recolour(rgbH, hairH, 22 / 360, 0.35, vscale=0.42, vadd=0.0)
        rgbH = tone_skin(rgbH, skH, INDIAN_FROM_LIGHT)
    elif role == 'narayan':
        blue = (hd > 175) & (hd < 250) & (sB > 0.10)
        rgbB = recolour(rgbB, blue, KHAKI_H, 0.42, vscale=1.15, vadd=0.04)
        # sleeve patches (flags/emblems): any strongly saturated non-skin, non-khaki colour -> khaki
        patch = ~skB & ~blue & (sB > 0.45) & (vB > 0.15)
        rgbB = recolour(rgbB, patch, KHAKI_H, 0.42, vscale=0.0, vadd=0.55)
        hdH = hH * 360
        capH = (hdH > 175) & (hdH < 250) & (sH > 0.10)
        rgbH = recolour(rgbH, capH, KHAKI_H, 0.42, vscale=1.15, vadd=0.04)
    elif role == 'cop2':
        shirt = ~skB & (sB < 0.16) & (vB > 0.25)
        rgbB = recolour(rgbB, shirt, KHAKI_H, 0.40, vscale=0.95, vadd=0.06)
        trousers = ~skB & ~shirt & (hd > 25) & (hd < 60) & (vB > 0.3)
        rgbB = recolour(rgbB, trousers, KHAKI_H, 0.42, vscale=0.95, vadd=0.0)
        rgbB = tone_skin(rgbB, skB, INDIAN_FROM_LIGHT)
        rgbH = tone_skin(rgbH, skH, INDIAN_FROM_LIGHT)
        hair = ~skH & (vH < 0.6)
        rgbH = recolour(rgbH, hair, 20 / 360, 0.3, vscale=0.45)
    elif role == 'lady':
        skB = skB & (vB > 0.62) & (sB < 0.5)
        cloth = ~skB & (vB > 0.03)
        H, W = vB.shape
        yy = np.arange(H)[:, None] / H
        shoes = cloth & (yy > 0.88)
        rgbB = recolour(rgbB, cloth & ~shoes, KHAKI_H, 0.45, vscale=0.55, vadd=0.24, vgamma=0.8)
        rgbB = tone_skin(rgbB, skB, INDIAN_FROM_LIGHT)
        rgbH = tone_skin(rgbH, skH, INDIAN_FROM_LIGHT)
        hair = ~skH & (vH < 0.7) & (vH > 0.02)
        rgbH = recolour(rgbH, hair, 20 / 360, 0.35, vscale=0.40)
    elif role == 'employee':
        rgbB = tone_skin(rgbB, skB, SLIGHT_WARM)
        rgbH = tone_skin(rgbH, skH, (0.80, 0.68, 0.58))
    elif role == 'judge':
        cloth = ~skB & (vB > 0.03)
        red = cloth & ((hd < 15) | (hd > 330)) & (sB > 0.3)
        rgbB = recolour(rgbB, red, 0.0, 0.0, vscale=0.25, vadd=0.70)       # shirt -> white
        coat = cloth & ~red
        rgbB = recolour(rgbB, coat, 230 / 360, 0.12, vscale=0.35, vadd=0.02)  # coat -> black
        rgbB = tone_skin(rgbB, skB, (0.80, 0.68, 0.58))
        rgbH = tone_skin(rgbH, skH, (0.80, 0.68, 0.58))
    elif role == 'lawyer':
        cloth = ~skB & (vB > 0.03)
        red = cloth & ((hd < 15) | (hd > 330)) & (sB > 0.3)
        rgbB = recolour(rgbB, red, 0.0, 0.0, vscale=0.25, vadd=0.70)       # red tie -> white bands
        rgbB = tone_skin(rgbB, skB, INDIAN_FROM_LIGHT)
        rgbH = tone_skin(rgbH, skH, INDIAN_FROM_LIGHT)
    elif role in ('tman', 'twoman'):
        # towel-only versions: clothing -> bare skin (covered later by a towel mesh); shoes -> white hotel slippers
        from PIL import ImageFilter
        valid = vB > 0.03
        Hh, Ww = vB.shape
        yy = np.arange(Hh)[:, None] / Hh + np.zeros((1, Ww)); xx = np.arange(Ww)[None, :] / Ww + np.zeros((Hh, 1))
        if role == 'tman':
            cloth = valid & ~skB
            shoes = cloth & (sB < 0.18) & (yy > 0.70)
        else:
            hands = valid & (yy < 0.32) & ((xx < 0.13) | (xx > 0.87))
            skB = hands
            cloth = valid & ~hands
            shoes = np.zeros_like(cloth)
        skin_rgb = np.median(rgbB[skB & (vB > 0.3)], axis=0) * np.array(INDIAN_FROM_LIGHT) / np.array((0.95, 0.85, 0.8))
        lum = Image.fromarray((np.clip(vB, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
        lum = np.asarray(lum).astype(np.float64) / 255.0
        ref = np.full(vB.shape, 0.5)
        for band in (yy < 0.5, yy >= 0.5):
            mm = cloth & ~shoes & band
            if mm.any():
                ref[band] = np.median(vB[mm])
        lband = np.asarray(Image.fromarray((np.clip(vB * (cloth & ~shoes), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(np.float64) / 255.0
        shade = np.clip(0.86 + 0.25 * (lum - ref), 0.7, 1.0)[..., None]
        o2 = rgbB.copy()
        bare = cloth & ~shoes
        o2[bare] = np.clip(skin_rgb[None, :] * shade[bare], 0, 1)
        FLAT_MASK[0] = bare
        o2[shoes] = np.array((0.93, 0.93, 0.90)) * (0.75 + 0.25 * vB[shoes, None] / 0.2)
        rgbB = tone_skin(o2, skB, INDIAN_FROM_LIGHT)
        rgbH = tone_skin(rgbH, skH, INDIAN_FROM_LIGHT)
        hair = ~skH & (vH < 0.6) & (vH > 0.02)
        if role == 'twoman':
            Hh2, Ww2 = vH.shape
            y2 = np.arange(Hh2)[:, None] / Hh2 + np.zeros((1, Ww2)); x2 = np.arange(Ww2)[None, :] / Ww2 + np.zeros((Hh2, 1))
            neck = (y2 > 0.52) & (x2 > 0.25) & (vH < 0.15) & (vH > 0.0)
            hair = hair & ~neck
            nsk = np.median(rgbH[skH & (y2 > 0.4) & (vH > 0.3)], axis=0)
            rgbH = rgbH.copy(); rgbH[neck] = nsk * 0.92
        rgbH = recolour(rgbH, hair, 20 / 360, 0.3, vscale=0.45)
    elif role in ('guest', 'jeweller', 'cust'):
        rgbB = tone_skin(rgbB, skB, INDIAN_FROM_LIGHT)
        rgbH = tone_skin(rgbH, skH, INDIAN_FROM_LIGHT)
        if role == 'cust':
            purple = ~skB & (hd > 250) & (hd < 330) & (sB > 0.2)
            rgbB = recolour(rgbB, purple, 340 / 360, 0.70, vscale=1.0, vadd=0.05)   # magenta-pink kurta tone
    if role in ('sonu', 'lady', 'cop2', 'judge', 'employee', 'lawyer', 'guest', 'jeweller', 'cust', 'tman', 'twoman'):
        h2, s2, v2 = rgb2hsv(rgbH)
        eye = (h2 * 360 > 170) & (h2 * 360 < 260) & (s2 > 0.08)
        rgbH = recolour(rgbH, eye, 25 / 360, 0.55, vscale=0.55)
    # bystanders keep their own clothes and (already brown) skin
    B2 = B.copy(); B2[..., :3] = rgbB
    H2 = Hd.copy(); H2[..., :3] = rgbH
    save(B2, out + 'body_color.png'); save(H2, out + 'head_color.png')
    for part in ('body', 'head'):
        for kind in ('normal', 'specular'):
            p = f'{RB}{src}/Textures/{code}_{part}_{kind}.tga'
            if os.path.exists(p):
                im = Image.open(p).convert('RGB')
                if part == 'body' and FLAT_MASK[0] is not None:
                    a = np.asarray(im).copy(); m = FLAT_MASK[0]
                    if m.shape != a.shape[:2]:
                        m = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize(im.size)) > 127
                    a[m] = (128, 128, 255) if kind == 'normal' else (40, 40, 40)
                    im = Image.fromarray(a)
                im.save(out + f'{part}_{kind}.png')
    for extra in os.listdir(f'{RB}{src}/Textures/'):
        if not (extra.startswith(code + '_body') or extra.startswith(code + '_head')):
            Image.open(f'{RB}{src}/Textures/{extra}').save(out + extra.replace(code + '_', '').replace('.tga', '.png'))
    json.dump(dict(src=src, code=code, licence='Microsoft Rocketbox, MIT License'), open(out + 'source.json', 'w'))
    print('ok', role)


if __name__ == '__main__':
    for r in (sys.argv[1:] or CAST):
        process(r)
