def font(name, size, _c={}):
    k = (name, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(FD + name, size)
    return _c[k]


YEL = (255, 212, 0)
RED = (230, 30, 36)
WHITE = (255, 255, 255)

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


def vignette():
    global _vign
    if _vign is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        v = np.clip(1 - 0.38 * np.clip(r - 0.55, 0, None) ** 1.6 * 2.2, 0.55, 1)
        _vign = v[:, :, None].astype(np.float32)
    return _vign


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
        dd.text((W / 2, 140), 'roz ek naya sawaal • 3D explained', font=font('Inter-SemiBold.otf', 36), fill=YEL, anchor='mm')
        paste(base, img, 0, 920 + int((1 - al) * 30), al)
    if n - i < 8:
        base = Image.blend(base, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (8 - (n - i)) / 8)
    return base


