"""music and every sound effect, synthesised here (no sample files), mixed under the voices -> cab_mix.wav"""
import json, os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; VO = '/home/user/cabwork/vo/el/vo.wav'; OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/cabwork/mix.wav'
TL = json.load(open(HERE + '/tl.json')); CJ = json.load(open(HERE + '/cuts.json')); T = TL['T']; C = {c[0]: c[1] for c in CJ['cuts']}; E_ = {c[0]: c[2] for c in CJ['cuts']}; N = int(T * SR) + 1; rs = np.random.default_rng(5)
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
# ---- continuous beds
n = np.arange(N) / SR; f0 = 52 + 2.2 * np.sin(n * .9) + 1.2 * np.sin(n * 2.3); eng = sum(np.sin(ph(f0 * k)) * a for k, a in ((1, 1), (2, .55), (3, .32), (4.02, .18))); eng = nrm(eng) * .5; air = nrm(flt(rs.standard_normal(N), None, 260)) * .8; road = nrm(flt(rs.standard_normal(N), 350, 2600)) * (1 + .25 * np.sin(n * 7.3)) * .5
ins = {k: -25 for k in ('hook', 'mirror', 'golu_map', 'map', 'golu_lock', 'riya_stop', 'golu_jump', 'riya_no', 'dial', 'call1', 'call2', 'golu_app', 'app', 'riya_police', 'pump_far')}; ins.update(lock=-27, driver1=-26, mirror2=-34, driver2=-31, turn=-22, alone=-27, wheel=-16, brake=-20); car = eng * .55 + air * .8; g = steps(ins); S += ((car * g)[:, None] * [1, 1]); S += ((road * steps(dict(turn=-25, alone=-31, wheel=-15, brake=-20, pump_far=-34))) [:, None] * [1, .95])
chirp = np.sin(2 * np.pi * 4300 * n) * (np.sin(2 * np.pi * 21 * n) > .1) * np.clip(np.sin(2 * np.pi * .85 * n) * 3, 0, 1) + .6 * np.sin(2 * np.pi * 4950 * n) * (np.sin(2 * np.pi * 26 * n + 1) > .2) * np.clip(np.sin(2 * np.pi * .6 * n + 2) * 3, 0, 1); cr = steps(dict(alone=-33, brake=-46, run=-42, safe=-38, ring=-40, listen=-38, real=-36, dolly=-50, golu_point=-40, plate=-37, lights=-44, gone=-35), r=.08); S += (flt(chirp, 2500, 7000) * cr)[:, None] * [.8, 1]
hum = nrm(np.sin(2 * np.pi * 100 * n) + .5 * np.sin(2 * np.pi * 200 * n) + .2 * flt(rs.standard_normal(N), 800, 3000)) * .5; S += (hum * steps(dict(cop1=-30, cop2=-30, safe=-36, ring=-36, listen=-36, golu_point=-38, plate=-36), r=.05))[:, None]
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
# ---- effects on the picture
put(S, hit(), 0, -9); put(S, whoosh(.55), .02, -14, -.3)
for k in range(5): put(S, whoosh(.9, 120, 1400, .5), k * 16 / 14 * 1.0 + .25, -25, .6 - .3 * k)   # lamps passing
put(S, pop(), C['mirror'], -24); put(S, whoosh(.35), C['mirror'] - .12, -19)
for k in range(5): put(S, click(1500 if k % 2 else 1900, .04), C['turn'] + .05 + k * .33, -17)                                      # indicator
d = 1.0; put(S, nrm((flt(noise(d), 900, 2600) * .5 + np.sin(ph(980 + 60 * np.sin(tt(d) * 40)))) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 2), C['turn'] + .75, -27, -.2)
put(S, pop(), C['golu_map'] + .05, -22); put(S, whoosh(.3), C['map'] - .1, -18)
for k in range(3): put(S, tone([880, 660], .11, 6), C['map'] + .28 + k * .42, -23)                                                    # "wrong way"
LK = CJ['LK']; put(S, clunk(), LK, -3); put(S, hit(1.2), LK, -13)
for k in range(5): put(S, clunk()[:int(.16 * SR)], C['golu_lock'] + .09 + k * .37, -15 - k * .8, -.5)                                       # the handle
put(S, whoosh(.32), C['riya_stop'] - .08, -18); put(S, hit(2.2), C['driver1'], -15); put(S, whoosh(.6, 150, 1500), C['alone'] - .2, -19)
import overlay as ov; Q = ov.CUES
put(S, pop(), Q['Q0'], -15); put(S, whoosh(.5, 200, 5000), C['wheel'] - .15, -15, -.5); put(S, whoosh(.35), C['riya_no'] - .12, -18); put(S, tone([196, 185], .30, 7), Q['NO'], -14); put(S, whoosh(.2, 1500, 7000), Q['NO'], -18)
for t, f in zip(CJ['DT'], ([697, 1209], [697, 1209], [697, 1336])): put(S, tone(f, .15), t, -18); put(S, click(900, .03), t, -20)
put(S, rev(tone([880, 1318.5], .5, 7), .3), Q['CALL'], -16); put(S, pop(), Q['C0'], -19); put(S, whoosh(.45, 200, 2500), C['call2'] - .15, -21)
blip = flt(noise(.09), 1200, 4000) * ex(.09, 25); put(S, nrm(blip), C['cop1'] - .02, -17); put(S, tone([1200], .05), C['cop1'] + .07, -24)
for c in ('cop1', 'cop2'):
    t = C[c] + .1
    while t < E_[c] - .1: put(S, click(3100 + 500 * rs.random(), .025, 190), t, -33 + 4 * rs.random(), .35); t += .09 + .12 * rs.random()
for k in range(4): put(S, tone([1046], .07, 20), C['cop1'] + .30 + k * .42, -28)
put(S, pop(), C['golu_app'] + .05, -16); put(S, whoosh(.3), C['app'] - .1, -18)
for w in TL['11']['words'][-4:]: put(S, click(1300, .05, 70), w[0] + .02, -15)
put(S, rev(tone([1046.5, 1568], .45, 6), .35), C['cop2'] + .02, -13); put(S, nrm(blip), C['mirror2'] - .05, -20)
for t in np.arange(C['mirror2'] + .04, C['riya_police'] - .2, .78): put(S, heart(), t, -7.5)
put(S, hit(2.4), C['mirror2'] + .46, -14); put(S, fade(nrm(flt(noise(.5), 300, 900) * np.sin(np.pi * np.linspace(0, 1, int(.5 * SR))) * (1 + np.sin(2 * np.pi * 27 * tt(.5))))), C['driver2'] + .05, -25)
put(S, riser(1.15), C['riya_police'] - 1.15, -19); put(S, hit(), C['riya_police'], -8); put(S, whoosh(.5), C['pump_far'] - .2, -16); ST = CJ['ST']; d = ST - C['brake'] + .22
sq = nrm((sum(np.sin(ph(f + 70 * np.sin(tt(d) * 31) - 160 * np.linspace(0, 1, int(d * SR)))) * a for f, a in ((1240, 1), (1790, .6), (2510, .3))) + 1.1 * flt(noise(d), 900, 4200)) * np.interp(np.linspace(0, 1, int(d * SR)), [0, .08, .8, 1], [0, 1, .9, 0])); put(S, sq, C['brake'] - .02, -12); put(S, boom(.5, (80, 40), 10), ST, -7); put(S, clunk(), ST + .30, -8, -.4); put(S, clunk(), ST + .40, -10, .4)
t, k = C['run'], 0
while t < E_['run'] - .05: put(S, nrm(np.sin(ph(70 + 90 * ex(.11, 50))) * ex(.11, 34) + .55 * flt(noise(.11), 700, 3600) * ex(.11, 45)), t, -13 if k % 2 else -11.5, .3 if k % 2 else -.3); t += .5 / 2.9 / 1.0; k += 1
for r, nn in ((0, 3),):
    for k in range(nn): put(S, nrm(flt(noise(.26), 500, 2600) * np.sin(np.pi * np.linspace(0, 1, int(.26 * SR))) ** 2), C['safe'] + .03 + k * .28, -27 + 2 * (k % 2), -.2)   # out of breath
RG = C['ring']
for k in range(int(RG / .9), int(RG / .9) + 4):                                                                                     # phone: buzz with a small tune, in step with the shake
    a = max(k * .9, RG); b = min(k * .9 + .55, RG + 1.42)
    if b - a > .06: L = b - a; put(S, fade(nrm(flt(np.sign(np.sin(2 * np.pi * 158 * tt(L))), 120, 900))), a, -21); [put(S, rev(tone([f, 2 * f], .12, 14), .2), a + i * .12, -15) for i, f in enumerate((1318.5, 1108.7, 1318.5, 1760)) if i * .12 < L - .05]
put(S, click(1000, .05), RG + 1.45, -15); put(S, nrm(blip), C['listen'] + .02, -20); put(S, whoosh(.5, 200, 2500), C['real'] - .2, -20); put(S, riser(1.2, (60, 190)), C['dolly'] - 1.05, -20); put(S, hit(3.0), C['dolly'] + .15, -6); put(S, whoosh(.3), C['golu_point'] - .1, -17); put(S, whoosh(.9, 150, 3000, .8), C['plate'] + .1, -15)
put(S, pop(), Q['A1'], -12); put(S, hit(1.6), Q['A2'], -4); put(S, tone([155.6, 146.8], .5, 4), Q['A2'], -13); put(S, pop(), Q['A3'], -13); HL = CJ['HL']; put(S, clunk(), HL + .12, -5); put(S, hit(2.6), HL + .22, -6); d = .9; put(S, fade(nrm(sum(np.sin(2 * np.pi * f * tt(d)) for f in (233, 247, 349.2, 370))) * np.linspace(1, .2, int(d * SR))), HL + .22, -19)
d = T - C['gone'] + .1; k = np.linspace(0, 1, int(d * SR)); rv = ph(60 + 120 * k); put(S, fade(nrm((np.sin(rv) + .6 * np.sin(2 * rv) + .5 * np.sin(3 * rv) + .8 * flt(noise(d), 120, 900)) * (1 - .6 * k)), .05, .08), C['gone'] - .1, -13, -.1); put(S, whoosh(.5, 200, 3000, .85), T - .5, -15)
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
pulse(.15, C['driver1'], 104, [38, 38, 34, 33], arp=[0, 3, 7, 12, 7, 3, 7, 3]); t = .1
for ms in ([50, 53, 57], [50, 53, 58], [46, 50, 53], [45, 49, 52]): put(M, pad(ms, 3.7), t, -20); t += 3.33
put(M, pad([38, 39, 50], E_['alone'] - C['driver1'] + .6, 420, 1.), C['driver1'], -15)
for k, t in enumerate(np.arange(C['driver1'] + .2, E_['alone'], .625)): put(M, click(3900, .03, 150), t, -28)
a = C['golu_jump']; pulse(a, C['mirror2'] - .02, 112, [38, 41, 34, 33], arp=[0, 7, 3, 12, 8, 7, 3, 2]); L = (C['mirror2'] - a) / 5
for i, ms in enumerate(([50, 53, 57], [53, 57, 60], [46, 50, 53], [45, 49, 52], [45, 49, 52, 55])): put(M, pad(ms, L + .4, 1100), a + i * L, -19.5 + i * .5)
put(M, pad([26, 38, 39], 3.1, 300, .4), C['mirror2'] + .1, -13)
a = C['riya_police']; pulse(a, ST + .02, 150, [38, 38, 41, 39], -11, -24, [0, 12, 7, 12, 3, 12, 7, 15], -21); put(M, pad([50, 53, 57, 62], ST - a + .2, 1900, .15), a, -17)
def drum(t, g): put(M, nrm(np.sin(ph(46 + 80 * ex(.25, 30))) * ex(.25, 14)), t, g)
for k in range(20):
    t = a + k * .4
    if t < ST: drum(t, -12)
a = C['run']; pulse(a, E_['run'] + .05, 168, [38, 41, 43, 45], -11, -23, [0, 3, 7, 12, 15, 12, 7, 3], -20); put(M, pad([50, 53, 57, 62], E_['run'] - a + .5, 2200, .1), a, -17); [drum(a + k * .357, -11) for k in range(7)]
put(M, pad([50, 54, 57, 62], 3.3, 1300, .7), C['safe'] + .3, -19); [put(M, rev(pluck(m, .9), .5), C['safe'] + .75 + i * .17, -19) for i, m in enumerate((74, 78, 81, 86))]
put(M, pad([38, 50], E_['real'] - C['listen'], 380, 1.4), C['listen'] + .5, -18); [put(M, rev(pluck(m, 1.1), .6), C['listen'] + 1.3 + i * .9, -20) for i, m in enumerate((74, 73, 70, 69, 68))]
put(M, pad([26, 38, 39, 45], E_['dolly'] - C['dolly'], 600, .3), C['dolly'] + .15, -13); a = C['golu_point']; pulse(a, Q['A2'], 126, [38, 39], -12, -24); put(M, pad([38, 45, 51], HL - a, 900, .5), a, -17); put(M, pad([26, 38, 44, 50, 51], T - HL + .1, 1600, .03), HL + .2, -13)
# ---- voices on top, music and beds step back while somebody speaks
v, sr = sf.read(VO); v = np.pad(v, (0, max(0, N - len(v))))[:N]; e = flt(np.abs(v), None, 6, 1); e = np.clip(e / .05, 0, 1); duck = lambda d: db(-d * e)[:, None]; real = (n >= TL['17']['t0'] - .1) & (n < TL['17']['t1'] + .1); room = fftconvolve(v, ir)[:N] * .05 * ~real
mix = (v * 1.0 + room)[:, None] * [1, 1] + M * db(-3.5) * duck(6.5) + S * db(-1.0) * duck(4); mix = np.tanh(mix * .9) / .9; q = int(.006 * SR); mix[:q] *= np.linspace(0, 1, q)[:, None]; mix[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))[:, None]; sf.write(OUT, mix, SR, subtype='FLOAT'); sf.write(OUT.replace('.wav', '_mus.wav'), M * db(-3.5) * duck(6.5), SR, subtype='FLOAT'); sf.write(OUT.replace('.wav', '_sfx.wav'), S * db(-1) * duck(4), SR, subtype='FLOAT')
