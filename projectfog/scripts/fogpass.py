"""fog, headlight beams and lamp halos added after the render (single scattering, no noise).
raw/SHOT/0001.npz (scene-linear colour + distance + camera + lamps) -> frames/SHOT/0001.jpg.   python3 fogpass.py SHOT[:f0-f1] ... [out=dir] [raw=dir]
Can be run again with other settings (tune.py) without rendering again."""
import os, sys, json, zlib, numpy as np
from scipy.ndimage import binary_dilation, minimum_filter, maximum_filter, map_coordinates, gaussian_filter, median_filter
R = '/home/user/projectfog/'; MD = 200.0
sys.path.insert(0, R + 'scripts')


def pack(path, rgb, dist, z, ix, meta):
    """half floats, byte planes apart, zlib: about a third of the size.  z = first surface, ix = mask of the see-through car"""
    c = np.clip(rgb, 0, 60000).astype(np.float16); q_ = lambda d: np.clip(np.sqrt(np.clip(d / MD, 0, 1)) * 65535, 0, 65535).astype(np.uint16); d = q_(dist); hz = bool(ix.any()); h = json.dumps(dict(meta, shape=c.shape, hz=hz)).encode()
    pl = lambda a: np.ascontiguousarray(a).reshape(-1).view(np.uint8).reshape(-1, 2).T.tobytes(); z = zlib.compress(pl(c.transpose(2, 0, 1)) + pl(d) + (pl(np.where(ix, np.maximum(q_(z), 1), 0).astype(np.uint16)) if hz else b''), 2)
    with open(path + '.tmp', 'wb') as f: f.write(len(h).to_bytes(4, 'little') + h + z)
    os.replace(path + '.tmp', path)


def unpack(path):
    b = open(path, 'rb').read(); n = int.from_bytes(b[:4], 'little'); m = json.loads(b[4:4 + n]); H, W, _ = m['shape']; q = np.frombuffer(zlib.decompress(b[4 + n:]), np.uint8); k = H * W * 2; g = lambda a, t: np.ascontiguousarray(a.reshape(2, -1).T).reshape(-1).view(t)
    c = g(q[:3 * k], np.float16).reshape(3, H, W).transpose(1, 2, 0).astype(np.float32); d = g(q[3 * k:4 * k], np.uint16).reshape(H, W).astype(np.float32) / 65535; z = None
    if m.get('hz'): z = g(q[4 * k:5 * k], np.uint16).reshape(H, W).astype(np.float32) / 65535; z = z * z * MD
    m['z'] = z; return c, d * d * MD, m


_N = None
def noise3():
    """tiling cloud noise, 64 cells, mean 0.5"""
    global _N
    if _N is None:
        p = R + 'assets/noise64.npy'
        if not os.path.exists(p):
            r = np.random.default_rng(5); a = sum(w * (lambda x: (x - x.mean()) / x.std())(gaussian_filter(r.standard_normal((64, 64, 64)), s, mode='wrap')) for s, w in ((7, 1.0), (3.2, .55), (1.5, .28))); a = (a - a.mean()) / a.std(); np.save(p, np.clip(.5 + .23 * a, 0, 1).astype(np.float32))
        _N = np.load(p)
    return _N


ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
rad = np.radians
def beam(kind, az, el):
    """relative candela of a lamp at azimuth / elevation (radians)"""
    if kind == 'high': return np.exp(-(az / rad(11)) ** 2 - (el / rad(6.5)) ** 2) + .16 * np.exp(-(az / rad(30)) ** 2 - (el / rad(15)) ** 2)
    if kind == 'low': cut = ss((rad(-.2) - el) / rad(1.8)); return cut * np.exp(-(az / rad(24)) ** 2 - (np.minimum(0, el + rad(3.0)) / rad(6.5)) ** 2) * .62 + .010 * np.exp(-(az / rad(45)) ** 2 - (el / rad(22)) ** 2)
    if kind == 'fog': cut = ss((rad(-.6) - el) / rad(1.4)); return cut * np.exp(-(az / rad(44)) ** 2 - (np.minimum(0, el + rad(3.0)) / rad(6.0)) ** 2) * .50 + .008 * np.exp(-(az / rad(50)) ** 2 - (el / rad(20)) ** 2)
    if kind == 'wall': return np.exp(-(az / rad(48)) ** 2 - (el / rad(34)) ** 2)      # light scattered many times: the white wall
    if kind == 'wide': return np.exp(-(az / rad(30)) ** 2 - (el / rad(20)) ** 2)
    raise KeyError(kind)


def bloom(a, k):
    """soft lens glow around everything brighter than white"""
    if k <= 0: return a
    b = np.clip(a - .9, 0, 6.0); w = a.shape[1] / 648; return a + k * sum(q * np.stack([gaussian_filter(b[..., i], s_ * w) for i in range(3)], -1) for q, s_ in ((1.0, 4), (.8, 12), (.5, 34)))


def fogged(c, D, m, g=(108, 192, 56)):
    """c linear colour, D distance along the view ray"""
    fg = m['fog']; H, W = D.shape; sig, near, far = fg['sigma'], fg['near'], fg.get('far', 130.0); amb = np.array(fg['amb'], np.float32); M = np.array(m['cam'], np.float32); tx, ty = m['tan']; o = M[:3, 3]; gw, gh, gn = g
    if sig <= 0: return bloom(c, fg.get('bloom', .10))
    u = (np.arange(gw) / (gw - 1) * 2 - 1) * tx; v = (1 - np.arange(gh) / (gh - 1) * 2) * ty; dx = np.stack(np.broadcast_arrays(u[None, :], v[:, None], np.float32(-1)), -1).astype(np.float32); dx /= np.linalg.norm(dx, axis=-1, keepdims=True); dw = dx @ M[:3, :3].T      # unit rays, world
    e = near + (far - near) * (np.linspace(0, 1, gn + 1) ** 2.6); mid = (e[1:] + e[:-1]) / 2; ds = (e[1:] - e[:-1]).astype(np.float32); P = o + dw[None] * mid[:, None, None, None].astype(np.float32)
    n = noise3(); q = (P - np.array(fg.get('flow', (0, 0, 0)), np.float32)) / fg.get('nscale', 14.0) * 64; q[..., 2] *= 1.7; nz = map_coordinates(n, [q[..., 0] % 64, q[..., 1] % 64, q[..., 2] % 64], order=1, mode='grid-wrap')
    k = fg.get('patch', 1.0); hf = np.exp(-np.maximum(0, P[..., 2] - fg.get('z0', 0)) / fg.get('hfall', 60.0)); de = sig * np.clip(1 + k * 2.2 * (nz - .5), .08, 3) * hf; tau = np.cumsum(de * ds[:, None, None], 0); Tm = np.exp(-(tau - .5 * de * ds[:, None, None])); wt = (1 - np.exp(-de * ds[:, None, None])) * np.exp(-(tau - de * ds[:, None, None]))
    up = (1 + fg.get('sky', .45) * np.clip(dw[..., 2:3], -.5, 1)) * amb; S = wt[..., None] * up[None]
    for L in m['lights']:
        if L['type'] != 'beam' or L['I'] <= 1e-4: continue
        d_ = P - np.array(L['p'], np.float32); r2 = (d_ ** 2).sum(-1); r = np.sqrt(r2) + 1e-4; B = np.array(L['R'], np.float32); lx, ly, lz = [(d_ @ B[:, i]) / r for i in range(3)]; az = np.arctan2(ly, lx); el = np.arcsin(np.clip(lz, -1, 1)); I = beam(L['kind'], az, el) * (lx > 0)
        cs = -(d_ * dw[None]).sum(-1) / r; gg = .55; ph = .055 + .10 * (fg.get('front', .16) + (1 - fg.get('front', .16)) * np.clip(1 - cs, 0, 1)) * (1 - gg * gg) / (1 + gg * gg - 2 * gg * cs) ** 1.5; J = L['I'] * I * ph / (r2 + .10) * np.exp(-sig * r); S = S + (wt / 1.0 * J)[..., None] * np.array(L['col'], np.float32)
    C_ = np.concatenate([np.zeros((1,) + S.shape[1:], np.float32), np.cumsum(S, 0)]).astype(np.float32); T_ = np.concatenate([np.ones((1,) + tau.shape[1:], np.float32), np.exp(-tau)]).astype(np.float32)
    yy = np.broadcast_to(np.linspace(0, gh - 1, H)[:, None], D.shape); xx = np.broadcast_to(np.linspace(0, gw - 1, W)[None], D.shape)
    def look(D, q=None):
        co = [(np.clip((D - near) / (far - near), 0, 1) ** (1 / 2.6)) * gn, yy if q is None else yy[q], xx if q is None else xx[q]]; f_ = lambda a: map_coordinates(a, co, order=1, mode='nearest'); return f_(T_)[..., None], np.stack([f_(C_[..., i]) for i in range(3)], -1)
    z = m.get('z')
    if near > 1.0: md = median_filter(D, 5); D = np.where((md < near) & (D > near), md, D)      # inside the car: stray far samples between hairs
    if z is not None:                                                    # stray near-zero distances on the rim of the cars
        md = median_filter(D, 7); D = np.where((D < .6 * md) & binary_dilation(z > 0, iterations=3) & (z == 0), md, D); md = median_filter(np.where(z > 0, z, maximum_filter(z, 5)), 5); z = np.where((z > 0) & (z < .7 * md), md, z)
    t_, s_ = look(D); d0, d1 = minimum_filter(D, 5), maximum_filter(D, 5); ed = (d1 - d0 > .5 + .35 * d0)
    if z is not None:                                                    # rim of a car: the ground/sky just outside it, never the car's own distance (dark dots)
        rim = binary_dilation(z > 0, iterations=3) & (z == 0); fr = maximum_filter(np.where(z > 0, 0, D), 7); D = np.where(rim & (D < .8 * fr) & (fr > 0), fr, D); t_, s_ = look(D); ed &= (z == 0) & ~rim
    edw = None
    if ed.any():                                                         # rims: near part + far part instead of the fog at a meaningless average distance
        q = ed.nonzero(); near_, far_ = d0[q], d1[q]; wm = np.zeros_like(D); wm[q] = np.clip((far_ - D[q]) / (far_ - near_), 0, 1); en = ed.astype(np.float32); wm = gaussian_filter(wm, .8) / (gaussian_filter(en, .8) + 1e-4); w_ = np.clip(wm[q], 0, 1)[:, None]; edw = (np.where(ed, wm, 1.0), np.where(ed, d0, D), np.where(ed, 1 - wm, 0.0), np.where(ed, d1, D)); (ta, sa), (tb, sb) = look(near_, q), look(far_, q); t_, s_ = t_.copy(), s_.copy(); t_[q] = w_ * ta + (1 - w_) * tb; s_[q] = w_ * sa + (1 - w_) * sb
    if z is not None:                                                    # see-through car: fog up to its skin + a share of the bright fog behind it (the averaged distance is speckled there)
        mk = (z > 0).astype(np.float32); mk = median_filter(mk, 7) if fg.get('solid') else mk; bl = lambda a, r: gaussian_filter(a, r); w = bl(mk, 3.0) + 1e-3; dm = bl(D * mk, 3.0) / w; zq = median_filter(z, 3); zq = np.where(zq > 0, zq, z); zq = np.where(zq > 0, zq, maximum_filter(z, 7)) if fg.get('solid') else zq; zs = bl(zq * mk, 1.6) / (bl(mk, 1.6) + 1e-3); zz = np.where(mk > 0, zs, D); al = np.clip(1 - (dm - zz) / np.maximum(20, 130 - zz), 1.0 if fg.get('solid') else .45, 1)[..., None]; zf = np.where(bl(mk, 1.6) > .02, zs, D); Db = np.where(mk > 0, maximum_filter(np.where(mk > 0, 0, D), 9), D); Db = np.where(Db > 0, Db, zz); t1, s1 = look(np.where(mk > 0, zz, zf)); t2, s2 = look(np.maximum(zz + 4, np.minimum(dm * 1.5, 60))); e_ = bl(mk, .7)[..., None]; ti = al * t1 + (1 - al) * t2; si = al * s1 + (1 - al) * s2; t_ = t_ * (1 - e_) + ti * e_; s_ = s_ * (1 - e_) + si * e_; D = np.where(mk > 0, zz, D)
    out = c * t_ + s_; Dk = ([(1.0, D)] if edw is None else [edw[:2], edw[2:]]) if z is None else [(e_[..., 0], zf)] + ([(1 - e_[..., 0], Db)] if edw is None else [((1 - e_[..., 0]) * edw[0], np.where(ed, d0, Db)), ((1 - e_[..., 0]) * edw[2], np.where(ed, d1, Db))])
    # lamp halos: exact airlight integral of a point lamp along every ray
    U = (np.arange(W) + .5) / W * 2 - 1; V = 1 - (np.arange(H) + .5) / H * 2; rx, ry = U[None] * tx, V[:, None] * ty; ln = np.sqrt(rx ** 2 + ry ** 2 + 1); iv = np.linalg.inv(M)
    for L in m['lights']:
        if L['type'] != 'glow' or L['I'] <= 1e-4: continue
        p = np.array(L['p'], np.float32); vw = o - p; dl = np.linalg.norm(vw); fc = 1.0
        if 'n' in L: fc = float(ss((np.dot(vw / dl, np.array(L['n'])) + .25) / .75))
        if fc <= 0: continue
        lc = iv[:3, :3] @ p + iv[:3, 3]; s0 = (rx * lc[0] + ry * lc[1] - lc[2]) / ln; h = np.sqrt(np.maximum(dl * dl - s0 * s0, 0) + L['r'] ** 2); a0 = np.arctan((near - s0) / h); a = sum(w_ * np.maximum(0, np.arctan((np.minimum(D_, dl + 25.0) - s0) / h) - a0) for w_, D_ in Dk) / h; k_ = L['I'] * fc * sig * .08 * a * np.exp(-sig * np.clip(s0, 0, None) - 1.0 * sig * h); out += k_[..., None] * np.array(L['col'], np.float32)
    if z is not None and (mk > 0).any():                                 # single-pixel dots along the car's outline
        bd = gaussian_filter((binary_dilation(mk > 0, iterations=2) & ~binary_dilation(mk == 0, iterations=2)).astype(np.float32), .7)[..., None]; sm_ = np.stack([gaussian_filter(median_filter(out[..., i], 3), .55) for i in range(3)], -1); out = out * (1 - bd) + sm_ * bd
    return bloom(out, fg.get('bloom', .10))


_sc = None
def save(img, path, m):
    """scene-linear -> the same view transform as the renders -> jpg"""
    import bpy
    global _sc
    if _sc is None:
        bpy.ops.wm.read_factory_settings(use_empty=True); _sc = bpy.context.scene
    s = _sc; s.view_settings.view_transform = m['view'][0]; s.view_settings.look = m['view'][1]; s.view_settings.exposure = m['view'][2]; s.view_settings.gamma = 1; H, W, _ = img.shape; im = bpy.data.images.new('x', W, H, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; a = np.ones((H, W, 4), np.float32); a[..., :3] = img[::-1]; im.pixels.foreach_set(a.reshape(-1)); im.update(); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 96; im.save_render(path + '.tmp.jpg', scene=s); bpy.data.images.remove(im); os.replace(path + '.tmp.jpg', path)


def run(shot, raw, out, fs=None, pre=''):
    import tune, importlib
    d = raw + '/' + pre + shot; od = out + '/' + pre + shot; os.makedirs(od, exist_ok=True); n = 0
    for f in sorted(os.listdir(d)):
        if not f.endswith('.raw') or (fs and not fs[0] <= int(f[:4]) <= fs[1]): continue
        p = od + '/' + f[:4] + '.jpg'
        if os.path.exists(p) and 'force' not in sys.argv: continue
        c, D, m = unpack(d + '/' + f); m = tune.tune(shot, m); save(fogged(c, D, m), p, m); n += 1
    return n


if __name__ == '__main__':
    kv = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
    for a in sys.argv[1:]:
        if '=' in a or a == 'force': continue
        s_, _, r_ = a.partition(':'); fs = [int(x) for x in r_.split('-')] if r_ else None; print(s_, run(s_, kv.get('raw', R + 'renders/raw'), kv.get('out', R + 'renders/frames'), fs, kv.get('pre', '')), flush=True)
