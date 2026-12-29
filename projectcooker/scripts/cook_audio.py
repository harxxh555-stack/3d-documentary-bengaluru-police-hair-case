"""COOKER reel soundtrack: licensed recordings (Epidemic Sound, downloaded for this video) + own air/low sounds.  No music, no alarms.   python3 cook_audio.py vo=path"""
_s = open('/home/user/projecttyre/scripts/tyre_audio.py').read(); _i = _s.index('amb, fx = Track(), Track()\nA_, B_'); _j = _s.index('vo = Track()\nVOP')
_f = lambda t: t.replace('/home/user/projecttyre', '/home/user/projectcooker').replace('tyre_edl', 'cook_edl').replace('tyre_mix_raw', 'cook_mix_raw')
exec(_f(_s[:_i])); from cook_edl import AT, NCUT
amb, fx = Track(), Track(); A_, B_ = ST, EN; W = WT; UP = 1.7; T = lambda s_, f: ST[s_] + (f - 1) / 30
def cut(shot, g=.06): fx.add(A_[shot] - .20, whoosh(.26, 220, 3000), g)
def thud(t, g=.24): fx.add(t, sub_boom(1.0, 80, 33), g)
def bed(name, s0, s1, at, g, a=.05, b=.08, rate=1.0): t0, t1 = A_[s0], B_[s1]; amb.add(t0 - .03, es(name, at, (t1 - t0 + .08) * rate, a=a, b=b, rate=rate), g * UP)
def one(name, t, at, d, g, a=.003, b=.10, rate=1.0): fx.add(t, es(name, at, d * rate, a=a, b=b, rate=rate), g * UP)
def jet(t, d, g, f0=2600, bw=.5, a=.03, b=.12):
    """soft rush of steam: band of noise, own sound"""
    n = int(d * SR); x = rng.normal(0, 1, n); y = lp(x, f0 * (1 + bw)) - lp(x, f0 * (1 - bw)); y /= np.abs(y).max() + 1e-9; k = np.arange(n) / SR; fx.add(t, y * np.minimum(1, k / a) * np.minimum(1, (d - k) / b), g)
def whistle(t, d, g):
    """the cooker's own seeti: breathy, mostly air"""
    n = int(d * SR); k = np.arange(n) / SR; e = np.minimum(1, k / .05) * np.minimum(1, (d - k) / .10); f = 1720 + 160 * np.minimum(1, k / .15) + 14 * np.sin(2 * np.pi * 23 * k); w = lp(rng.normal(0, 1, n), 60); w = 1 + .5 * w / (np.abs(w).max() + 1e-9); fx.add(t, np.sin(2 * np.pi * np.cumsum(f) / SR) * e * w, g * .35); jet(t, d, g * 1.1, 3400, .6, .04, .10)
def boom(t, g=1.0): one('explosion', t - .01, 0, 2.6, .62 * g, b=.6); one('boom', t, 0, 1.6, .55 * g, b=.5); thud(t, .50 * g); jet(t + .02, 1.1, .22 * g, 2000, .8, .01, .9)
amb.add(0, es('room', 5.0, TOTAL_S, a=.02, b=.02), .035)
# A  trembling, no whistle, then it goes
bed('boil', 'A1', 'A1', 10, .10); 
for f in (9, 18, 27, 36, 42): one('lidrattle', T('A1', f), 0, .5, .10 + .004 * f, b=.2, rate=.95 + .01 * (f % 4))
fx.add(T('A1', 14), riser(1.0), .11); one('creak', T('A1', 24), .75, .70, .12, b=.1); boom(T('A2', 2)); one('lidfall', T('A2', 10), .25, 1.0, .20, b=.3); k = T('A3', 6); one('lidfall', k - .02, 2.25, .9, .60, b=.3); thud(k, .46); one('dust', k + .10, .4, 1.6, .22, b=.6); fx.add(A_['A3'] - .06, whoosh(.26, 260, 3200), .14)
# B  silence after it: drips; to the tiny hole
fx.add(A_['B1'] - .05, whoosh(.5, 130, 1500), .07); one('lidfall', T('B1', 4), 10.6, .9, .10, b=.5); one('dust', T('B1', 14), .5, 1.4, .10, b=.5); k = T('B2', 5); one('lidclose', k, 1.70, .4, .14); fx.add(k + .1, whoosh(.55, 300, 2600), .10); fx.add(T('B2', 34), whoosh(.95, 120, 3000), .22); thud(T('B2', 32), .22)
# C  inside: boil, steam hammers, 300 kilo
bed('boil', 'C1', 'C1', 14, .30); bed('boil', 'C2', 'C2', 22, .26); bed('boil', 'C3', 'C3', 30, .18); fx.add(A_['C1'] - .1, whoosh(.7, 140, 1800), .16); jet(T('C1', 22), 1.0, .05, 3000, .7, .5, .3)
fd = round((W['dhakelti'] - ST['C2']) * 30 + 1)
for i, q in enumerate(range(fd, NCUT['C2'], 7)): fx.add(T('C2', q), impact_low(96 + 5 * i, .24), .36); one('lidrattle', T('C2', q), 0, .25, .09, b=.12, rate=.8)
one('creak', T('C2', 34), 2.75, 1.0, .12, b=.2); cut('C2'); cut('C3')
for i, q in enumerate(('teen', 'sau', 'kilo')): k = W[q] + 1 / 30; one('weight', k - .02, .50, .85, .50 + .05 * i, b=.4, rate=1.0 - .05 * i); thud(k, .34 + .05 * i); fx.add(k - .24, whoosh(.24, 200, 2200), .06)
k = T('C3', round((W['zor'] - ST['C3']) * 30 + 3)); jet(k, .62, .20, 2400, .8, .03, .2); one('creak', k, 4.75, .75, .20, b=.15); thud(k, .30)
# D  the whistle works
whistle(T('D1', 2), .95, .13); bed('boil', 'D1', 'D1', 40, .10)
for q in (1, 10, 19, 28): one('lidrattle', T('D1', q), 0, .16, .08, b=.08, rate=1.5)
cut('D2'); jet(A_['D2'], 1.68, .10, 3200, .7, .05, .2); one('release', A_['D2'], .2, 1.7, .10, b=.2)
# E  the lentil, stuck, shut
bed('boil', 'E1', 'E1', 45, .30); cut('E1'); fx.add(T('E1', 14), whoosh(.8, 220, 2400), .08); jet(A_['E2'], .40, .11, 3200, .7, .02, .08); k = T('E2', round((W['phas'] - ST['E2']) * 30 + 5)); one('lidclose', k - .01, 3.50, .3, .42, rate=1.3); thud(k, .36); k = W['band']; thud(k, .48); fx.add(k, impact_low(88, .3), .42); fx.add(T('E3', 3), riser(1.15), .10); one('creak', T('E3', 14), 3.72, .9, .13, b=.2)
# F  safety valve blows; then the dead one
bed('boil', 'F1', 'F1', 12, .09); cut('F1'); fv = round((W['valve'] - ST['F1']) * 30 + 1) - 6; k = T('F1', fv); fx.add(k - .7, riser(.7), .06); one('lidclose', k - .01, 1.72, .2, .40, rate=1.6); jet(k, .72, .34, 2600, .8, .01, .25); one('burst', k, 0, 1.0, .38, b=.4); thud(k, .30)
bed('boil', 'F2', 'F2', 34, .13); fx.add(A_['F2'] + .1, riser(1.55), .16); one('creak', T('F2', 6), 4.75, 1.9, .20, b=.2)
for i, f in enumerate((20, 27, 33, 38, 42, 45, 48, 50)): one('lidrattle', T('F2', f), 0, .30, .10 + .02 * i, b=.1, rate=.95 + .04 * i)
# G  BOOM
boom(T('G1', 2), 1.12); one('lidfall', T('G1', 22), .25, .9, .10, b=.4)
# H  the fix
fx.add(A_['H1'] - .12, whoosh(.7, 150, 1700), .08); one('lidclose', T('H1', 3), 1.70, .4, .16); k = T('H2', round((W['check'] - ST['H2']) * 30 + 1)); cut('H2'); one('lidclose', k, 3.50, .3, .20, rate=1.7); fx.add(k, whoosh(.5, 500, 4200), .09); cut('H3'); fz = T('H3', round((W['zabardasti'] - ST['H3']) * 30 + 1)); one('creak', fz - .05, 8.9, .75, .13, b=.12); jet(fz - .05, .75, .11, 2800, .7, .06, .2); one('lidrattle', fz + .1, 0, .5, .09, b=.2)
# I  loop: trembling again
cut('I1'); bed('boil', 'I1', 'I1', 8, .09)
for f in (22, 31, 39): one('lidrattle', T('I1', f), 0, .4, .07, b=.2)
for tr_ in (fx, amb): tr_.L *= 1.35; tr_.R *= 1.35
exec(_f(_s[_j:]))
