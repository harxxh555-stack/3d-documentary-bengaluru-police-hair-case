"""music and every sound effect, synthesised here (no sample files), mixed under the voices -> mix.wav"""
import json, os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; VO = '/home/user/cabwork/v2/vo/vo.wav'; OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/cabwork/v2/mix.wav'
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
# ---- continuous beds: rain outside, rain on the roof from inside, water, engine, control room
n = np.arange(N) / SR; LK = CJ['LK']; f0 = 54 + 2.2 * np.sin(n * .9) + 1.2 * np.sin(n * 2.3) + 26 * np.clip((n - C['race']) / 1.3, 0, 1) * (n < LK['SPL']); eng = nrm(sum(np.sin(ph(f0 * k)) * a for k, a in ((1, 1), (2, .55), (3, .32), (4.02, .18)))) * .5; air = nrm(flt(rs.standard_normal(N), None, 260)) * .8
S += ((eng * .6 + air * .8) * steps(dict(hook=-24, chachu1=-24, race=-13, splash=-20, stall=-34)))[:, None]; S[int((LK['STL'] + .30) * SR):] *= 1
rain_ = nrm(flt(rs.standard_normal(N), 900, 7500)) * (1 + .12 * np.sin(n * 1.7)) * .55; roof = nrm(flt(rs.standard_normal(N), 180, 1100)) * .6; IN = ('hook', 'chachu1', 'riya1', 'feet', 'golu1', 'push', 'golu2', 'riya2', 'belt', 'riya3', 'button', 'uncle1'); HALF = ('window', 'stuck', 'dive'); OUTD = ('race', 'splash', 'stall', 'press', 'out', 'climb', 'hand', 'pull', 'wide', 'call', 'call2', 'relief', 'sweep', 'ramp', 'shout', 'end')
S += np.stack([rain_, np.roll(rain_, 7001)], 1) * steps({**{k: -36 for k in IN}, **{k: -29 for k in HALF}, **{k: -23 for k in OUTD}})[:, None]; S += np.stack([roof, np.roll(roof, 5003)], 1) * steps({**{k: -22 for k in IN}, **{k: -25 for k in HALF}, **{k: -34 for k in OUTD}})[:, None]
sl = np.sin(2 * np.pi * .47 * n) * .5 + .5; slosh = nrm(flt(rs.standard_normal(N), 220, 900) * (sl ** 3 + .35 * (np.sin(2 * np.pi * .31 * n + 1) * .5 + .5) ** 4)); S += (slosh * steps({**{k: -24 for k in OUTD + HALF}, **{k: -27 for k in IN}, 'hook': -80, 'chachu1': -80, 'race': -80, 'uncle1': -80, 'click': -22}))[:, None] * [1, .8]
pourb = nrm(flt(rs.standard_normal(N), 300, 2600) * (1 + .5 * np.sin(n * 37) * np.sin(n * 23))) * .6; S += (pourb * steps(dict(feet=-17, golu1=-25, push=-27, golu2=-26, riya2=-26, belt=-26, riya3=-25, button=-25, window=-22, out=-25, stuck=-13, dive=-18, pull=-26)))[:, None] * [.9, 1]
uw = nrm(flt(rs.standard_normal(N), None, 210)); S += (uw * steps(dict(click=-11)))[:, None]; hum = nrm(np.sin(2 * np.pi * 100 * n) + .5 * np.sin(2 * np.pi * 200 * n) + .2 * flt(rs.standard_normal(N), 800, 3000)) * .5; S += (hum * steps(dict(cop=-30), r=.05))[:, None]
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
def splashs(d=1.6): x = flt(noise(d), 250, 7000) * np.interp(tt(d), [0, .03, .22, d], [0, 1, .55, 0]) ** 1.5 + .8 * flt(noise(d), 90, 500) * ex(d, 6); return nrm(rev(x, .3))
def drop(f=700): d = .12; return nrm(np.sin(ph(f * (1 + 1.3 * np.linspace(0, 1, int(d * SR)) ** 2))) * ex(d, 30))
def bubble(t0, t1, g, r=14):
    t = t0
    while t < t1: put(S, drop(280 + 620 * rs.random()), t, g - 7 * rs.random(), rs.random() - .5); t += rs.exponential(1 / r)
def thud(): d = .30; return nrm(np.sin(ph(70 + 60 * ex(d, 30))) * ex(d, 15) + .35 * flt(noise(d), 200, 1800) * ex(d, 30))
# ---- effects on the picture
import overlay as ov; Q = ov.CUES
put(S, hit(), 0, -9); put(S, whoosh(.55), .02, -14, -.3)
for k in range(3): t0 = .55 + k * .82; d = .36; y = nrm(flt(noise(d), 500, 2200) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 2); put(S, y, t0, -25, -.3); put(S, thud(), t0 + .36, -28, .3)               # wipers
put(S, whoosh(.35), C['chachu1'] - .12, -19); put(S, whoosh(.9, 150, 2600, .8), C['race'] + .25, -15, .2); put(S, riser(1.2), LK['SPL'] - 1.2, -20)
put(S, splashs(), LK['SPL'] + .02, -3); put(S, hit(1.5), LK['SPL'], -7); put(S, boom(1.0), LK['SPL'] + .02, -9); bubble(LK['SPL'] + .3, LK['STL'] + 1.1, -19, 18); d = 1.0; k = np.linspace(0, 1, int(d * SR)); gt_ = (np.sin(2 * np.pi * (11 - 7 * k) * tt(d)) > 0) * 1.; rv = ph(62 - 34 * k); put(S, fade(nrm((np.sin(rv) + .6 * np.sin(2 * rv) + .5 * np.sin(3 * rv)) * (.35 + .65 * gt_) * (1 - k))), LK['STL'] - .25, -11); put(S, clunk(), LK['STL'] + .66, -13)
for q in range(4): put(S, click(2100, .05), LK['STL'] + .05 + q * .09, -22)                                                                       # lamps flicker
put(S, whoosh(.3), C['feet'] - .1, -18); bubble(C['feet'], C['push'], -21, 9); put(S, splashs(.6), C['feet'] + .35, -19); put(S, splashs(.5), C['feet'] + .60, -21)
t = TL['05']['t0']
for q in range(-1, 7):
    b = t + (np.pi / 2 + 2 * np.pi * q) / 9.5
    if C['push'] + .05 < b < C['golu2'] - .1: put(S, thud(), b - .04, -6 if b < C['press'] else -12, -.5); put(S, clunk()[:int(.14 * SR)], b, -17, -.5)
put(S, pop(), Q['Q0'], -15); put(S, whoosh(.45, 150, 1800, .7), C['press'] - .1, -14); put(S, boom(1.1, (70, 38), 4), C['press'] + .05, -10)
for q in range(3): put(S, pop(), C['press'] + .06 * q + .06, -19 + q)
put(S, pop(), Q['PR'], -14); put(S, tone([196, 185], .30, 7), Q['NO'], -13); put(S, whoosh(.2, 1500, 7000), Q['NO'], -18)
for t, f in zip((.12, .30, .48), ([697, 1209], [697, 1209], [697, 1336])): put(S, tone(f, .13), C['golu2'] + t, -19)
put(S, whoosh(.32), C['riya2'] - .1, -17); put(S, whoosh(.25), C['belt'] - .08, -20); put(S, clunk(), LK['BP'], -4); put(S, click(1700, .06, 60), LK['BP'], -7); put(S, whoosh(.3, 800, 6000), LK['BP'] + .04, -15)
put(S, whoosh(.3), C['riya3'] - .1, -17); put(S, pop(), Q['Q2'], -16)
for t in np.arange(C['riya3'] + .1, LK['BT'] - .2, .62): put(S, heart(), t, -10)
put(S, click(1500, .05, 90), LK['BT'], -7); d = TL['10']['t1'] + .1 - LK['BT']; mot = nrm(sum(np.sin(ph(np.full(int(d * SR), f) + 6 * np.sin(tt(d) * 40))) * a for f, a in ((182, 1), (364, .6), (1092, .18))) + .3 * flt(noise(d), 1200, 5000)); put(S, fade(mot, .03, .06), LK['BT'], -18, -.3); put(S, thud(), LK['BT'] + d, -14, -.3); put(S, rev(tone([880, 1318.5], .5, 7), .3), Q['OK'], -13)
put(S, whoosh(.4), C['out'] - .12, -17); [put(S, thud(), C['out'] + q, -15, .3) for q in (.35, .7, 1.05)]; [put(S, thud(), C['climb'] + q, -13, .2) for q in (.12, .40, .68)]; put(S, splashs(.7), C['out'] + .5, -18)
put(S, splashs(.9), C['hand'] + .05, -15); put(S, click(900, .08, 50), C['hand'] + .96, -12); put(S, whoosh(.4, 300, 3000), C['hand'] + 1.05, -16); put(S, splashs(.9), C['hand'] + 1.3, -15)
put(S, hit(2.0), C['stuck'], -9); t = C['stuck'] + .1
while t < C['click'] - .1: put(S, nrm(flt(noise(.14), 900, 5000) * np.sin(np.pi * np.linspace(0, 1, int(.14 * SR)))), t, -19, .2); t += 2 * np.pi / 13
put(S, splashs(1.0), C['dive'] + .02, -14); [put(S, heart(), t, -8) for t in np.arange(C['dive'] + .1, LK['CK'] - .2, .52)]; bubble(C['click'] - .03, C['pull'], -17, 30); put(S, flt(clunk(), None, 1500), LK['CK'], -6); put(S, flt(hit(1.4), None, 300), LK['CK'], -9); put(S, riser(1.3), C['pull'] - 1.3, -21)
put(S, splashs(1.5), C['pull'] + .02, -14); put(S, hit(1.6), C['pull'], -14); put(S, splashs(1.2), TL['14']['t1'] - .02, -12); put(S, whoosh(.5, 200, 3500), C['pull'] + .2, -20); put(S, thud(), C['pull'] + .85, -9); put(S, thud(), C['pull'] + 1.0, -13); put(S, whoosh(.7, 120, 1500), C['wide'] - .15, -19)
for q in range(2): put(S, tone([440, 480], .5), C['wide'] + .2 + q * .62, -27)                                                                          # ringing
put(S, nrm(flt(noise(.09), 1200, 4000) * ex(.09, 25)), C['call'] - .02, -20); blip = flt(noise(.09), 1200, 4000) * ex(.09, 25); put(S, nrm(blip), C['cop'] - .02, -17); put(S, tone([1200], .05), C['cop'] + .07, -24); put(S, rev(tone([1046.5, 1568], .45, 6), .35), C['cop'] + .03, -14); t = C['cop'] + .1
while t < E_['cop'] - .1: put(S, click(3100 + 500 * rs.random(), .025, 190), t, -33 + 4 * rs.random(), .35); t += .09 + .12 * rs.random()
d = 2.6; sir = np.sin(ph(900 + 330 * np.sin(2 * np.pi * .55 * tt(d)))); put(S, fade(flt(rev(nrm(sir), .6), 500, 1900), .8, .9), C['relief'] - .1, -37, .6)
put(S, whoosh(1.1, 120, 1600, .6), C['sweep'] - .15, -14, -.6); put(S, hit(2.6), C['sweep'] + .35, -10); d = E_['uncle1'] - C['ramp']; k = np.linspace(0, 1, int((E_['end'] - C['ramp']) * SR)); rv = ph(56 + 30 * k); far = nrm(np.sin(rv) + .6 * np.sin(2 * rv) + .4 * np.sin(3 * rv)) * (.25 + .75 * k ** 2); y = np.zeros(N); a = int(C['ramp'] * SR); y[a:a + len(far)] = far[:N - a]; S += (y * steps(dict(ramp=-22, uncle1=-19, shout=-20, end=-9)))[:, None]
put(S, nrm(horn((392, 494), .22)), C['ramp'] + .25, -30); put(S, whoosh(.35), C['uncle1'] - .12, -18); put(S, riser(E_['end'] - C['shout'] - .1), C['shout'], -17); put(S, horn((370, 466), .85), C['end'] + .55, -15); put(S, pop(), Q['A3'], -13); put(S, whoosh(1.2, 120, 3200, .9), T - 1.15, -9); put(S, splashs(.9)[:int(.4 * SR)], T - .36, -6)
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
pulse(.15, LK['SPL'] - .02, 108, [38, 38, 34, 33], arp=[0, 3, 7, 12, 7, 3, 7, 3]); t = .1
for ms in ([50, 53, 57], [50, 53, 58], [45, 49, 52]): put(M, pad(ms, 2.1), t, -20); t += 1.74
put(M, pad([26, 38, 39], C['riya1'] - LK['SPL'] + .8, 300, .2), LK['SPL'] + .1, -14); a = C['riya1']; b = C['riya2']; put(M, pad([38, 39, 50], b - a + .4, 460, .8), a, -16)
for k, t in enumerate(np.arange(a + .1, b, 60 / 92)): put(M, bass(38 if k % 4 < 2 else 37, .3), t, -15); put(M, click(3900, .03, 150), t + 30 / 92, -27)
[put(M, rev(pluck(m, .8), .5), a + .4 + i * 1.3, -22) for i, m in enumerate((74, 73, 69, 74, 73, 69, 68, 69))]
def drum(t, g): put(M, nrm(np.sin(ph(46 + 80 * ex(.25, 30))) * ex(.25, 14)), t, g)
a = C['riya2']; b = C['hand']; pulse(a, b, 124, [38, 41, 34, 33], -12, -25, [0, 7, 3, 12, 8, 7, 3, 2], -22); L = (b - a) / 6
for i, ms in enumerate(([50, 53, 57], [53, 57, 60], [46, 50, 53], [45, 49, 52], [50, 53, 57], [45, 49, 52, 55])): put(M, pad(ms, L + .4, 1100 + 120 * i), a + i * L, -19.5 + i * .4)
[drum(t, -14) for t in np.arange(a, b, 60 / 124)]; put(M, pad([38, 45, 50, 53], C['stuck'] - b + .3, 800, .3), b, -17)
a = C['stuck']; b = C['click']; pulse(a, b, 150, [38, 38, 41, 39], -11, -24, [0, 12, 7, 12, 3, 12, 7, 15], -21); put(M, pad([50, 53, 57, 62], b - a + .2, 1900, .15), a, -17); [drum(t, -12) for t in np.arange(a, b, .4)]
put(M, pad([50, 54, 57, 62, 66], C['call'] - C['pull'] + 1.2, 1700, .15), C['pull'], -15); [put(M, rev(pluck(m, .9), .5), C['pull'] + .1 + i * .15, -17) for i, m in enumerate((74, 78, 81, 86, 90))]
put(M, pad([45, 50, 57], E_['call2'] - C['call'] + .5, 600, 1.0), C['call'], -19); put(M, pad([43, 50, 55, 59], E_['cop'] - C['cop'] + .4, 900, .5), C['cop'], -20); put(M, pad([50, 54, 57, 62], C['sweep'] - C['relief'] + .5, 1300, .4), C['relief'], -24); [put(M, rev(pluck(m, .9), .5), TL['17']['t1'] - .05 + i * .13, -21) for i, m in enumerate((74, 78, 81, 86))]
put(M, pad([26, 38, 39, 45], C['uncle1'] - C['sweep'] + .3, 600, .3), C['sweep'] + .3, -13); put(M, pad([38, 39, 50], C['shout'] - C['uncle1'] + .2, 420, .3), C['uncle1'], -16); a = C['shout']; pulse(a, T - .1, 156, [38, 39, 41, 42], -11, -23, [0, 3, 7, 12, 15, 12, 7, 3], -20); [drum(t, -11) for t in np.arange(a, T - .1, 60 / 156)]; put(M, pad([38, 44, 50, 51], T - a, 1700, .1), a, -15)
# ---- voices on top, music and beds step back while somebody speaks
v, sr = sf.read(VO); v = np.pad(v, (0, max(0, N - len(v))))[:N]; e = flt(np.abs(v), None, 6, 1); e = np.clip(e / .05, 0, 1); duck = lambda d: db(-d * e)[:, None]; real = (n >= TL['16']['t0'] - .1) & (n < TL['16']['t1'] + .1); room = fftconvolve(v, ir)[:N] * .05 * ~real
mix = (v * 1.0 + room)[:, None] * [1, 1] + M * db(-3.5) * duck(6.5) + S * db(-1.0) * duck(4); mix = np.tanh(mix * .9) / .9; q = int(.006 * SR); mix[:q] *= np.linspace(0, 1, q)[:, None]; mix[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))[:, None]; sf.write(OUT, mix, SR, subtype='FLOAT'); sf.write(OUT.replace('.wav', '_mus.wav'), M * db(-3.5) * duck(6.5), SR, subtype='FLOAT'); sf.write(OUT.replace('.wav', '_sfx.wav'), S * db(-1) * duck(4), SR, subtype='FLOAT')
