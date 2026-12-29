"""SIM reel soundtrack: licensed recordings (Epidemic Sound, downloaded for this video), own synthesised whooshes, soft bells and an own ambient pad.   python3 sim_audio.py vo=path [nomusic]"""
_s = open('/home/user/projecttyre/scripts/tyre_audio.py').read(); _i = _s.index('amb, fx = Track(), Track()\nA_, B_'); _j = _s.index('vo = Track()\nVOP')
_f = lambda t: t.replace('/home/user/projecttyre', '/home/user/projectsim').replace('tyre_edl', 'sim_edl').replace('tyre_mix_raw', 'sim_mix_raw')
exec(_f(_s[:_i])); from sim_edl import AT
amb, fx, mus = Track(), Track(), Track(); A_, B_ = ST, EN; W = WT; UP = 1.7
def cut(shot, g=0.07): fx.add(A_[shot] - 0.20, whoosh(0.26, 220, 3000), g)
def thud(t, g=0.24): fx.add(t, sub_boom(1.0, 80, 33), g)
def bed(name, s0, s1, at, g, a=0.05, b=0.08): t0, t1 = A_[s0], B_[s1]; amb.add(t0 - 0.03, es(name, at, t1 - t0 + 0.08, a=a, b=b), g * UP)
def one(name, t, at, d, g, a=.003, b=.10, rate=1.0): fx.add(t, es(name, at, d * rate, a=a, b=b, rate=rate), g * UP)
def bell(f, d=.7, k=9.0):
    """soft round bell (own sound)"""
    t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * t) + .30 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 14) + .10 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 26)) * np.exp(-t * k) * np.minimum(1, t / .004)
def yes(t, g=.13): fx.add(t, bell(784), g); fx.add(t + .085, bell(1175, .9, 6), g)
def no(t, g=.15):
    for q in (0, .13): fx.add(t + q, lp(np.sign(np.sin(2 * np.pi * 165 * np.arange(int(.10 * SR)) / SR)) * np.hanning(int(.10 * SR)) ** .35, 700), g)
def zap(t, d, g=.10):
    """light running along a line: airy sweep"""
    fx.add(t, whoosh(d, 500, 6500), g)
amb.add(0, es('room', 20.0, TOTAL_S, a=.02, b=.02), .03)
# A  box, tap, frozen
one('lid', t_of('A1', 4), 0, .74, .34, a=.01, b=.2); fx.add(0, sub_boom(1.0, 80, 33), .26); fx.add(t_of('A1', 20), bell(1046, .9, 6), .07); fx.add(t_of('A1', 20) - .12, whoosh(.4, 400, 4000), .06)
one('tap', t_of('A2', 14), 0, .22, .40); cut('A2'); k = t_of('A3', 41); fx.add(k - .38, riser(.38), .06); no(k + .01, .20); thud(k, .44); one('gasp', t_of('B0', 3), 0, .45, .13); cut('B0', .05)
# B  into the phone, empty slot, snap
fx.add(A_['B1'] - .05, whoosh(1.0, 140, 2600), .20); thud(A_['B2'] + .05, .30); amb.add(A_['B2'], bell(110, 1.0, 2.0), .10); k = t_of('B3', 0) + (round((W['chipak'] - ST['B3']) * 30 + 1) + 5) / 30; fx.add(k - .30, whoosh(.32, 300, 4200), .14); one('magnet', k - .03, 0, .2, .55); thud(k, .32); fx.add(k + .03, bell(880, .8, 7), .06)
# C  SIM, tray, click, lock
fx.add(A_['C1'] - .1, whoosh(.9, 160, 2200), .10); fx.add(t_of('C1', 20), bell(1318, 1.2, 4), .05); fx.add(t_of('C1', 20) + .12, bell(1760, 1.2, 4), .035); one('drop', t_of('C2', 9) - 1.06 + .02, 0, 1.6, .42); cut('C2'); one('slot', t_of('C3', 13), .0, .45, .26, b=.1); k = t_of('C3', 24); one('click', k - .06, 0, .5, .48, b=.2); thud(k, .30); fx.add(k, bell(988, .7, 8), .05)
zap(A_['C4'], .42, .13); k = t_of('C4', 12); one('lock', k - .06, 0, .55, .52, b=.2); thud(k, .40)
# D  mast, servers, yes / no
bed('city', 'D1', 'D1', 10, .06); zap(A_['D1'], 1.25, .17); fx.add(t_of('D1', 36), bell(660, 1.0, 5), .06); bed('server', 'D2', 'D3', 20, .045); fx.add(A_['D2'] - .05, whoosh(1.0, 200, 5200), .20); cut('D3'); fx.add(t_of('D3', 2), whoosh(.45, 700, 5000), .07); yes(t_of('D3', 16)); fx.add(t_of('D3', 26), whoosh(.42, 220, 3000), .10); no(t_of('D3', 39), .16); thud(t_of('D3', 39), .28)
# E  scam desk, red, off
bed('server', 'E1', 'E3', 60, .035); thud(A_['E1'], .28)
for q in range(9): fx.add(t_of('E2', 4 + q * 2.6), lp(np.sign(np.sin(2 * np.pi * (175 - 3 * q) * np.arange(int(.05 * SR)) / SR)) * np.hanning(int(.05 * SR)), 800), .10)
cut('E2'); fx.add(A_['E3'] - .1, whoosh(.5, 170, 2400), .08)
for q in range(9): one('off', t_of('E3', 5 + 4.6 * q) - .02, .33, .15, .24 - .008 * q, b=.05, rate=1.0 - .035 * q); fx.add(t_of('E3', 5 + 4.6 * q), impact_low(120 - 4 * q, .16), .13)
# F  old account: calm
fx.add(A_['F1'] - .1, whoosh(.8, 150, 1800), .07); one('glass', A_['F1'] + .10, 0, .8, .10, b=.3); fx.add(t_of('F1', 30), bell(698, .8, 7), .045); fx.add(t_of('F2', 12), bell(784, .8, 7), .045); fx.add(t_of('F2', 28), bell(880, .8, 7), .04)
# G  SIM in, opens, smile
cut('G1'); one('slot', t_of('G1', 14), .0, .45, .28, b=.1); k = t_of('G1', 33); one('click', k - .06, 0, .5, .50, b=.2); thud(k, .26); one('tap', t_of('G2', 1), 0, .22, .36); yes(t_of('G2', 8), .15); fx.add(A_['G3'] - .1, whoosh(.6, 200, 2600), .07); fx.add(A_['G3'] + .05, bell(1568, 1.2, 4), .035)
fx.add(A_['H1'] - .1, whoosh(1.1, 140, 2300), .13); fx.add(TOTAL_S - .42, riser(.42), .035)

# ---- own ambient pad: four soft chords, slow filter, a few round bell notes; quiet, starts and ends at the same level so the loop is smooth
def pad(fr, d):
    t = np.arange(int(d * SR)) / SR; x = np.zeros(len(t))
    for f in fr:
        for c in (-.0035, 0, .0035): p = rng.uniform(0, 6.28); x += sum(np.sin(2 * np.pi * f * (1 + c) * h * t + p * h) / h ** 1.9 for h in range(1, 7))
    return lp(x, 900) * np.minimum(1, np.minimum(t / 1.1, (d - t) / 1.1)).clip(0, 1) ** .8
CH = [(110, 164.8, 220, 261.6), (87.3, 174.6, 220, 261.6), (130.8, 196, 246.9, 329.6), (98, 146.8, 246.9, 293.7)]; L_ = TOTAL_S / 8
for i in range(9): y = pad(CH[i % 4], L_ + 1.1); mus.add(i * L_ - 1.0 if i else -.55, y / 14, 1.0) if i else mus.add(0, y[int(.55 * SR):] / 14, 1.0)
ARP = [(440, 523.3, 659.3), (440, 523.3, 698.5), (392, 493.9, 659.3), (392, 493.9, 587.3)]
for i in range(8):
    for k, u in enumerate((.12, .37, .62)): mus.add(i * L_ + u * L_, bell(ARP[i % 4][k] * (2 if (i + k) % 3 == 0 else 1), 1.6, 3.2), .10)
if 'nomusic' not in ARGS: [setattr(amb, c, getattr(amb, c) + np.pad(getattr(mus, c), (0, max(0, len(getattr(amb, c)) - len(getattr(mus, c)))))[:len(getattr(amb, c))] * float(ARGS.get('mus', .11))) for c in ('L', 'R')]
exec(_f(_s[_j:]))
