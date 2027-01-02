"""music and every sound effect, synthesised here (no sample files), mixed under the voices -> mix.wav"""
import json, os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; VO = '/home/user/cabwork/v3/vo/vo.wav'; OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/cabwork/v3/mix.wav'
TL = json.load(open(HERE + '/tl.json')); CJ = json.load(open(HERE + '/cuts.json')); T = TL['T']; C = {c[0]: c[1] for c in CJ['cuts']}; E_ = {c[0]: c[2] for c in CJ['cuts']}; N = int(T * SR) + 1; rs = np.random.default_rng(11)
tt = lambda d: np.arange(int(d * SR)) / SR; db = lambda v: 10 ** (v / 20); noise = lambda d: rs.standard_normal(int(d * SR))
def flt(x, lo=None, hi=None, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos') if lo and hi else butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'), x)
def nrm(x, v=1.): return x / (np.abs(x).max() + 1e-9) * v
ex = lambda d, k: np.exp(-tt(d) * k); ph = lambda f: 2 * np.pi * np.cumsum(f) / SR
def fade(x, a=.005, b=.02): n, m = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
ir = flt(noise(1.1) * np.exp(-tt(1.1) * 5.5), 200, 6000); ir /= np.sqrt((ir ** 2).sum()); rev = lambda x, w=.35: np.concatenate([x, np.zeros(len(ir) - 1)]) * (1 - w * .4) + fftconvolve(x, ir) * w
M, S = np.zeros((N, 2)), np.zeros((N, 2))                                  # music bus, effects bus
def put(bus, x, t, g=0., pan=0.):
    a = int(t * SR); x = x[max(0, -a):]; a = max(0, a); x = x[:max(0, N - a)] * db(g); bus[a:a + len(x), 0] += x * np.sqrt(.5 * (1 - pan)) * 1.414; bus[a:a + len(x), 1] += x * np.sqrt(.5 * (1 + pan)) * 1.414
def auto(pts):                                                            # volume line in dB through (time, dB) points
    p = np.array(pts); return db(np.interp(np.arange(N) / SR, p[:, 0], p[:, 1]))
def steps(sh, d=-80, r=.03):                                              # a level per shot
    p = [(0, sh.get('hook', d))]
    for c in CJ['cuts'][1:]: p += [(c[1] - r, p[-1][1]), (c[1] + r, sh.get(c[0], d))]
    return auto(p + [(T, p[-1][1])])
# ---- continuous beds: evening road, people talking, crickets
n = np.arange(N) / SR; RG, TV = CJ['LK']['RG'], CJ['LK']['TV']; W_ = lambda i, k: TL[i]['words'][k][0]
air = nrm(flt(rs.standard_normal(N), None, 240) * (1 + .5 * np.sin(n * .7))) * .8; S += (air * db(3) * steps({**{c[0]: -22 for c in CJ['cuts']}, 'traffic': -18, 'freeze': -34, 'visor': -34, 'bunty': -27}))[:, None]
def murmur(seed, f):                                                      # one far voice: buzzing tone through two moving formants, cut into syllables
    r = np.random.default_rng(seed); k = int(N / SR * 5) + 3; g = np.interp(n * 5, np.arange(k), (r.random(k) > .32) * (.4 + .6 * r.random(k))); p = f * (1 + .12 * np.interp(n * 3, np.arange(k), r.random(k) - .5)); x = 2 * ((np.cumsum(p) / SR) % 1) - 1; return flt(x, 300, 800, 2) * g + .5 * flt(x, 1000, 1900, 2) * np.roll(g, 900)
L_, R_ = nrm(sum(murmur(s, f) for s, f in ((1, 118), (2, 205), (3, 142)))), nrm(sum(murmur(s, f) for s, f in ((4, 131), (5, 228), (6, 105)))); far = {'hook': -25, 'down': -25, 'wall': -23, 'riya1': -26, 'chachu1': -28, 'chachu2': -30, 'choice': -32, 'riya2': -30, 'riya3': -31, 'traffic': -40, 'neck': -38, 'care': -36, 'hand': -38, 'amb': -28, 'ring': -36, 'found': -38, 'showp': -38, 'freeze': -60, 'visor': -70, 'bunty': -50, 'socho': -44, 'end': -32}
S += np.stack([L_, R_], 1) * db(3) * steps({**{c[0]: -29 for c in CJ['cuts']}, **far}, r=.08)[:, None]
cr = np.sin(2 * np.pi * 4300 * n) * (np.sin(2 * np.pi * 31 * n) > 0) * (np.sin(2 * np.pi * 1.3 * n) > .2); S += (flt(cr, 3000, 6000) * db(-43))[:, None] * [1, .5]
# ---- small makers
def whoosh(d=.5, lo=300, hi=3800, pk=.55): x = noise(d); k = np.linspace(0, 1, len(x)); a = np.where(k < pk, (k / pk) ** 2.2, ((1 - k) / (1 - pk)) ** 1.6); return nrm((flt(x, lo, hi * .45) * (1 - k) + flt(x, lo * 1.6, hi) * k) * a)
def boom(d=1.6, f=(95, 34), k=3.2): x = np.sin(ph(f[1] + (f[0] - f[1]) * ex(d, 11))) * ex(d, k); return nrm(np.tanh(1.8 * x) + .25 * flt(noise(d), None, 500) * ex(d, 16))
def hit(d=1.8): return nrm(rev(fade(boom(d), .001, .2) + .35 * flt(noise(d), 200, 5000) * ex(d, 13), .4))
def click(f=2400, d=.05, k=110): return nrm(np.sin(2 * np.pi * f * tt(d)) * ex(d, k) + .7 * flt(noise(d), 1500, 9000) * ex(d, k * 1.4))
def clunk(): d = .34; return nrm(.9 * np.sin(ph(120 + 110 * ex(d, 40))) * ex(d, 20) + .6 * flt(noise(d), 700, 5200) * ex(d, 55) + .35 * np.sin(2 * np.pi * 1860 * tt(d)) * ex(d, 32))
def riser(d, f=(110, 620)): k = np.linspace(0, 1, int(d * SR)); x = sum(np.sin(ph(f[0] * m * (f[1] / f[0]) ** k)) for m in (1, 1.006, 1.5)) + 1.6 * flt(noise(d), 700, 7000) * k; return fade(nrm(x * k ** 2.3), .01, .012)
def tone(fs, d, k=0): return fade(nrm(sum(np.sin(2 * np.pi * f * tt(d)) for f in fs) * ex(d, k)), .004, .012)
def pop(up=1): d = .13; return nrm(np.sin(ph((420 if up else 900) + (620 if up else -500) * np.linspace(0, 1, int(d * SR)))) * ex(d, 22))
def heart(): d = .20; b = np.sin(ph(48 + 46 * ex(d, 26))) * ex(d, 15); x = np.zeros(int(.5 * SR)); x[:len(b)] += b; a = int(.17 * SR); x[a:a + len(b)] += .7 * b; return nrm(np.tanh(2.2 * x))
def horn(fr, d): return fade(nrm(flt(sum(np.sign(np.sin(2 * np.pi * f * tt(d))) for f in fr), 250, 3200)), .01, .05)
def thud(): d = .30; return nrm(np.sin(ph(70 + 60 * ex(d, 30))) * ex(d, 15) + .35 * flt(noise(d), 200, 1800) * ex(d, 30))
def shutter(): return np.concatenate([click(3200, .04, 120), np.zeros(int(.03 * SR)), click(2300, .05, 100) * .8])
def rustle(d=.35, lo=900, hi=6500): k = np.linspace(0, 1, int(d * SR)); return nrm(flt(noise(d), lo, hi) * np.sin(np.pi * k) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 23 * tt(d)) * np.sin(2 * np.pi * 9 * tt(d))))
def ding(a=880, b=1318.5): return rev(tone([a, b], .5, 7), .3)
def no(): return tone([196, 185], .28, 7)
# ---- effects on the picture
import overlay as ov; Q = ov.CUES
put(S, hit(), 0, -9); put(S, whoosh(.5), .02, -14, -.3); put(S, tone([1480], .07), .34, -27, .5); put(S, tone([1480], .07), .80, -29, -.5)
for a, b, r, g in (('hook', 'down', .31, -21), ('down', 'riya1', .36, -23), ('wall', 'chachu1', .27, -20), ('end', 'zz', .8, -22)):
    t = C[a] + .12; z = C.get(b, T - .5)
    while t < z: put(S, shutter(), t, g - 5 * rs.random(), 1.4 * (rs.random() - .5)); t += r * (.6 + .9 * rs.random())
put(S, whoosh(.3), C['down'] - .12, -16); put(S, boom(1.0), C['down'], -12); put(S, whoosh(.3), C['riya1'] - .12, -18); put(S, whoosh(.45, 200, 2600), C['wall'] - .15, -17); put(S, boom(1.2), C['wall'], -14)
put(S, whoosh(.3), C['chachu1'] - .1, -18); [put(S, rustle(.22), C['chachu1'] + .15 + q * .39, -24, -.2) for q in range(4)]; [put(S, click(2600 - 500 * (q % 2), .03, 160), W_('03', 3) + .1 + q * .25, -22) for q in range(6)]
put(S, whoosh(.25), C['chachu2'] - .1, -20); put(S, pop(), Q['Q0'], -14); [put(S, heart(), t, -11) for t in np.arange(C['chachu2'] + .5, C['riya2'] - .25, .66)]; put(S, boom(1.3, (80, 32), 3), C['choice'], -10); put(S, riser(.72), C['riya2'] - .74, -20)
put(S, hit(1.2), C['riya2'] + .02, -13); put(S, no(), Q['NO'], -13); put(S, whoosh(.2, 1500, 7000), Q['NO'], -18); put(S, ding(), Q['OK'], -13); put(S, whoosh(.3), C['riya3'] - .1, -18); put(S, ding(1046.5, 1568), Q['LW'], -16)
put(S, whoosh(.35), C['order'] - .12, -16); put(S, thud(), C['order'] + .30, -15); put(S, whoosh(.25), C['order2'] - .1, -18)
d = .62; k = np.linspace(0, 1, int(d * SR)); sq = nrm(np.sin(ph(1500 - 420 * k + 60 * np.sin(2 * np.pi * 37 * tt(d)))) * .7 + .8 * flt(noise(d), 1100, 3400)) * np.interp(k, [0, .08, .75, 1], [0, 1, .6, 0]); put(S, sq, C['traffic'] - .02, -14); put(S, horn((392, 494), .42), C['traffic'] + .04, -14, .1); put(S, whoosh(.5, 120, 1800, .5), C['traffic'] - .1, -15)
for q, f in enumerate(([697, 1209], [697, 1209], [697, 1336])): put(S, tone(f, .085), C['call'] - .06 + q * .115, -15, .2)
put(S, whoosh(.25), C['call2'] - .1, -20); put(S, pop(), Q['D0'], -16)
put(S, whoosh(.3), C['grab'] - .12, -15); put(S, thud(), C['grab'] + .22, -10); put(S, clunk()[:int(.16 * SR)], C['grab'] + .24, -15); t = W_('08', 3)
while t < C['stop'] - .05: put(S, clunk()[:int(.10 * SR)], t, -21, .2); t += .225
put(S, riser(1.3), C['stop'] - 1.3, -19); put(S, hit(1.5), C['stop'] + .02, -7); put(S, whoosh(.3, 500, 6000), C['stop'] - .05, -14)
[put(S, heart(), C['neck'] + .05 + q * .571, -7) for q in range(3)]; put(S, fade(flt(tone([92, 138, 1850], C['stop2'] - C['neck']), 60, 2400), .1, .1), C['neck'], -26); put(S, no(), Q['X1'], -15); put(S, no(), Q['X2'], -14); put(S, pop(), Q['X0'], -17); put(S, whoosh(.25), C['stop2'] - .1, -19)
put(S, hit(1.1), C['blood'], -12); put(S, pop(), Q['D3'], -19); put(S, boom(1.2, (88, 36), 3), C['leg'], -10); put(S, tone([311, 466, 659], .7, 4), C['leg'], -24); put(S, whoosh(.3), C['cloth'] - .12, -16)
put(S, rustle(.42), C['scarf'] + .08, -12, -.2); put(S, rustle(.3, 600, 5000), C['scarf'] + .48, -14, .2); put(S, thud(), C['press'] + .02, -9); put(S, rustle(.2), C['press'] + .05, -17); [put(S, rustle(.18, 400, 2600), C['press'] + .2 + q * 1.047, -22) for q in range(2)]; put(S, pop(), Q['D2'], -19); put(S, pop(), Q['D1'], -20); put(S, rustle(.25, 500, 3000), C['hand'] + .35, -22)
# siren: rising and falling wail that comes nearer, then stops
a = C['care'] + 1.3; b = C['para'] + .35; d = b - a; x = tt(d); sir = flt(nrm(np.tanh(1.5 * np.sin(ph(960 + 420 * np.sin(2 * np.pi * .62 * x - 1.2))))), 500, 3000); near = np.interp(x + a, [a, C['hand'] + .6, C['amb'], C['amb'] + .9, C['para'] - .1, b], [-54, -42, -29, -15.5, -20, -32]); put(S, fade(sir * db(near), .5, .3), a, 0, -.25); eng = nrm(np.sin(ph(58 + 30 * np.interp(x + a, [C['amb'], C['amb'] + 1.5], [1, 0]))) + .6 * flt(noise(d), 60, 400)); put(S, eng * db(np.interp(x + a, [C['amb'], C['amb'] + .7, C['amb'] + 1.7], [-34, -15, -60])), a, 0, -.2)
d = .4; put(S, fade(nrm(flt(noise(d), 1500, 4200) + .6 * np.sin(2 * np.pi * 2350 * tt(d))), .08, .2), C['amb'] + 1.15, -25); put(S, ding(1046.5, 1568), Q['DA'], -12); put(S, clunk(), C['para'] - .12, -13, -.4)
put(S, whoosh(.3), C['lift'] - .12, -18); put(S, clunk(), C['lift'] + .02, -10); put(S, clunk(), C['lift'] + .20, -14, .3); [put(S, click(1500 + 700 * rs.random(), .03, 130), C['lift'] + .35 + q * .11, -28, -.2) for q in range(9)]
[put(S, click(1900, .03, 140), C['dial'] + .14 + q * .13, -18, .2) for q in range(3)]; [put(S, tone([400, 425], .30), R_t, -22, .3) for R_t in (TL['14']['t1'] - .30, TL['14']['t1'] + .08)]
# the ringtone: our own little marimba tune, with the buzz of the phone on the road
def mar(m, d=.34): f = 440 * 2 ** ((m - 69) / 12); return fade(nrm(np.sin(2 * np.pi * f * tt(d)) * ex(d, 9) + .35 * np.sin(2 * np.pi * 4 * f * tt(d)) * ex(d, 26)), .001, .03)
tune = [81, 88, 85, 88, 83, 88, 85, None, 80, 88, 83, 88, 81, 85, 76, None]; i = 0; t = RG + .03; qt = C['freeze'] + .55
while t < qt + .5:
    g = np.interp(t, [RG, C['found'], C['found'] + .1, C['freeze'], qt, qt + .5], [-8, -8, -19, -20, -21, -36]); m_ = tune[i % 16]
    if m_: y = mar(m_); put(S, rev(y if t < C['freeze'] else flt(y, None, 900), .2), t, g, .15)
    if i % 8 == 0: d = .52; put(S, fade(nrm(flt(np.sign(np.sin(2 * np.pi * 158 * tt(d))), 120, 1500)), .01, .03), t, g - 5, .15)
    t += .125; i += 1
put(S, whoosh(.25), C['ring'] - .1, -18); [put(S, thud(), C['ring'] + .30 + q * .22, -20) for q in range(3)]; put(S, whoosh(.25), C['showp'] - .08, -19)
put(S, boom(2.2, (70, 28), 1.8), C['freeze'] + .12, -7); [put(S, heart(), t, -6) for t in np.arange(C['freeze'] + .35, C['visor'] + .2, .62)]; put(S, fade(tone([3150], 1.5), .5, .6), C['freeze'] + .3, -40); put(S, click(1300, .05, 80), TV + .24, -9); put(S, rustle(.5, 300, 1800), TV + .25, -19); put(S, clunk()[:int(.2 * SR)], TV + .78, -9); put(S, hit(2.4), TV + .62, -9)
put(S, whoosh(.6, 120, 1500), C['socho'] - .2, -22); put(S, pop(), Q['A3'], -13); put(S, tone([1480], .07), C['end'] + .5, -22, .5); put(S, tone([1480], .07), C['end'] + 1.0, -22, .5); put(S, riser(1.3), T - 1.32, -17); put(S, whoosh(1.1, 120, 3200, .92), T - 1.08, -11)
# ---- music
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def pad(ms, d, cut=900, a=.5): x = sum((2 * ((mid(m) * dt * tt(d) + rs.random()) % 1) - 1) for m in ms for dt in (.996, 1, 1.004)); return fade(nrm(flt(x, 60, cut)), min(a, d / 3), min(.6, d / 3))
def bass(m, d=.24): x = tt(d); return fade(nrm(np.tanh(1.6 * (np.sin(2 * np.pi * mid(m) * x) + .35 * np.sin(4 * np.pi * mid(m) * x))) * ex(d, 7)), .003, .03)
def pluck(m, d=.5): return fade(nrm(sum(np.sin(2 * np.pi * mid(m) * h * tt(d)) / h ** 1.3 * ex(d, 6 + 3 * h) for h in (1, 2, 3, 4))), .002, .05)
def pulse(a, b, bpm, roots, gb=-13, gt=-27, arp=None, ga=-24):
    st = 30 / bpm; i = 0; t = a
    while t < b - .05:
        r = roots[(i // 16) % len(roots)]; put(M, bass(r, min(.26, st * 1.1)), t, gb - (0 if i % 4 == 0 else 4)); put(M, click(5200 if i % 2 else 3900, .03, 150), t, gt - (0 if i % 2 == 0 else 5), .4 if i % 2 else -.4)
        if arp: put(M, rev(pluck(r + 24 + arp[i % len(arp)]), .3), t, ga, .35 * (-1) ** i)
        t += st; i += 1
def drum(t, g): put(M, nrm(np.sin(ph(46 + 80 * ex(.25, 30))) * ex(.25, 14)), t, g)
def notes(t, ms, st, g, d=.9): [put(M, rev(pluck(m, d), .5), t + i * st, g, .3 * (-1) ** i) for i, m in enumerate(ms) if m]
# 1 tense: what is going on
pulse(.15, C['choice'] - .02, 112, [38, 38, 34, 33], arp=[0, 3, 7, 12, 7, 3, 7, 3]); t = .1
for ms in ([50, 53, 57], [50, 53, 58], [45, 49, 52], [50, 53, 57], [46, 50, 53]): put(M, pad(ms, 2.3), t, -20); t += 2.0
put(M, pad([38, 39, 50], C['riya2'] - C['choice'] + .3, 420, .1), C['choice'], -15)
# 2 decision and fight against the clock
a = C['riya2']; b = C['grab']; pulse(a, b, 122, [38, 34, 41, 36], -12, -25, [0, 7, 12, 7, 15, 12, 7, 3], -22); [drum(t, -14) for t in np.arange(a, b, 60 / 122)]; L = (b - a) / 5
for i, ms in enumerate(([50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55], [50, 53, 57, 62])): put(M, pad(ms, L + .4, 1100 + 100 * i), a + i * L, -19.5)
put(M, pad([38, 39, 45, 51], C['stop'] - b + .1, 900, .6), b, -16); [drum(t, -15) for t in np.arange(b, C['stop'] - .1, .25)]
put(M, pad([26, 38, 41], C['blood'] - C['stop'] + .2, 420, .2), C['stop'] + .1, -15)
a = C['blood']; b = C['care']; pulse(a, b, 138, [38, 38, 41, 39], -12, -24, [0, 12, 7, 12, 3, 12, 7, 15], -21); [drum(t, -13) for t in np.arange(a, b, 60 / 138)]; put(M, pad([50, 53, 57], (b - a) / 2 + .3, 1300, .2), a, -18); put(M, pad([48, 53, 57, 60], (b - a) / 2 + .3, 1500, .2), (a + b) / 2, -18)
# 3 warm: stay with him, help is here
a = C['care']; b = C['amb']; put(M, pad([46, 53, 58, 62], (b - a) / 2 + .6, 1000, .6), a, -24); put(M, pad([48, 55, 60, 64], (b - a) / 2 + .5, 1300, .5), (a + b) / 2, -24); notes(a + .1, [74, 77, 82, 77, 74, 77, 81, 77], .45, -26)
a = C['amb']; b = C['dial']; put(M, pad([50, 57, 62, 66], 2.2, 1900, .2), a, -15); notes(a + .5, [74, 78, 81, 86, 90], .14, -16); put(M, pad([43, 50, 59, 62], (b - a) / 3 + .5, 1400, .3), a + (b - a) / 3, -18); put(M, pad([45, 52, 61, 64], (b - a) / 3 + .4, 1400, .3), a + 2 * (b - a) / 3, -18); notes(a + 1.9, [81, 78, 74, 78, 83, 79, 74, 79, 85, 81], .36, -22)
# 4 easy walk, then the phone
a = C['dial']; b = C['ring']; i = 0
for t in np.arange(a, b - .05, .26): put(M, bass([38, 45, 43, 45][i % 4], .2), t, -15); put(M, rev(pluck([74, 78, 81, 78, 76, 79, 83, 79][i % 8], .35), .3), t + .13, -20); i += 1
put(M, pad([38, 39], C['freeze'] - C['found'] + .2, 360, .8), C['found'], -19); put(M, pad([26, 38, 39, 45], C['bunty'] - C['freeze'] + .3, 520, .5), C['freeze'] + .1, -13)
# 5 what if we had gone
a = C['bunty']; b = C['socho']; put(M, pad([50, 57, 62, 65], b - a + .5, 1100, .3), a, -23); notes(a + TL['16']['t1'] - TL['16']['t0'] - .1, [81, 86, 84], .30, -23, 1.2); L = (C['end'] - b) / 2
for i, ms in enumerate(([46, 53, 58, 62], [41, 53, 57, 60])): put(M, pad(ms, L + .5, 1200, .4), b + i * L, -21); notes(b + i * L + .05, [[74, 77, 82, 81], [72, 77, 81, 79]][i], .34, -24, 1.2)
a = C['end']; put(M, pad([45, 52, 57, 61], 1.3, 1400, .2), a, -16); pulse(a + .7, T - .05, 150, [38, 39], -13, -24, [0, 3, 7, 12], -21)
# ---- voices on top, music and beds step back while somebody speaks
v, sr = sf.read(VO); v = np.pad(v, (0, max(0, N - len(v))))[:N]
for i, g in {'12': 2, '14': 1.5, '16': 3, '17': 3.5}.items(): v[int((TL[i]['t0'] - .03) * SR):int((TL[i]['t1'] + .05) * SR)] *= db(g)      # soft lines up
e = flt(np.abs(v), None, 6, 1); e = np.clip(e / .05, 0, 1); duck = lambda d: db(-d * e)[:, None]; room = fftconvolve(v, ir)[:N] * .045
mix = (v * 1.0 + room)[:, None] * [1, 1] + M * db(-1.5) * duck(7) + S * db(-1.0) * duck(5); mix = np.tanh(mix * .9) / .9; q = int(.006 * SR); mix[:q] *= np.linspace(0, 1, q)[:, None]; mix[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))[:, None]; sf.write(OUT, mix, SR, subtype='FLOAT'); sf.write(OUT.replace('.wav', '_mus.wav'), M * db(-1.5) * duck(7), SR, subtype='FLOAT'); sf.write(OUT.replace('.wav', '_sfx.wav'), S * db(-1) * duck(5), SR, subtype='FLOAT')
