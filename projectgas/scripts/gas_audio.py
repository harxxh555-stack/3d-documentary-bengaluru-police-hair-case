"""GAS LEAK reel soundtrack: licensed recordings (Epidemic Sound, downloaded for this video) + own air/low sounds.  No music, no alarms.   python3 gas_audio.py vo=path"""
_s = open('/home/user/projecttyre/scripts/tyre_audio.py').read(); _i = _s.index('amb, fx = Track(), Track()\nA_, B_'); _j = _s.index('vo = Track()\nVOP')
_f = lambda t: t.replace('/home/user/projecttyre', '/home/user/projectgas').replace('tyre_edl', 'gas_edl').replace('tyre_mix_raw', 'gas_mix_raw')
exec(_f(_s[:_i])); from gas_edl import AT, NCUT
amb, fx = Track(), Track(); A_, B_ = ST, EN; W = WT; UP = 1.7; T = lambda s_, f: ST[s_] + (f - 1) / 30
def cut(shot, g=.06): fx.add(A_[shot] - .20, whoosh(.26, 220, 3000), g)
def thud(t, g=.24): fx.add(t, sub_boom(1.0, 80, 33), g)
def bed(name, s0, s1, at, g, a=.05, b=.08, rate=1.0): t0, t1 = A_[s0], B_[s1]; amb.add(t0 - .03, es(name, at, (t1 - t0 + .08) * rate, a=a, b=b, rate=rate), g * UP)
def one(name, t, at, d, g, a=.003, b=.10, rate=1.0): fx.add(t, es(name, at, d * rate, a=a, b=b, rate=rate), g * UP)
def jet(t, d, g, f0=2600, bw=.5, a=.03, b=.12):
    """soft rush of steam: band of noise, own sound"""
    n = int(d * SR); x = rng.normal(0, 1, n); y = lp(x, f0 * (1 + bw)) - lp(x, f0 * (1 - bw)); y /= np.abs(y).max() + 1e-9; k = np.arange(n) / SR; fx.add(t, y * np.minimum(1, k / a) * np.minimum(1, (d - k) / b), g)
def boom(t, g=1.0): one('explosion', t - .01, 0, 3.2, .62 * g, b=.9); one('firewhoosh', t, .15, 2.2, .34 * g, b=.7); thud(t, .55 * g); fx.add(t, impact_low(58, .5), .45 * g); jet(t + .02, 1.3, .16 * g, 900, .8, .01, 1.0)
night = lambda s0, s1, g=.045: bed('crickets', s0, s1, 6 + 1.7 * len(s0 + s1), g, a=.10, b=.10)
hiss = lambda s0, s1, at, g, b=.08: bed('leak', s0, s1, at, g, a=.04, b=b)
# A  finger on the switch, spark, the house goes up in two steps
night('A1', 'A2', .06); hiss('A1', 'A1', 4, .06); fx.add(A_['A1'] + .10, riser(.85), .10); k = W['switch']; fx.add(k - .25, whoosh(.22, 400, 2600), .05); one('click', T('A2', 1), 0, .5, .60, b=.12); one('spark', T('A2', 8), 0, .45, .34, b=.2); one('ignite', T('A2', 11), 0, .6, .50, b=.2)
k = T('A3', 3); one('ignite', k - .03, 0, .6, .5, b=.2); one('explosion', k, 0, 1.4, .30, b=.6); one('glass', k + .02, 0, 1.6, .34, b=.6); thud(k, .42); k = W['ud'] - .06; boom(k, 1.0); one('rubble', k + .55, .3, 1.6, .20, b=.7)
# B  outside, quiet; then the hose at night
fx.add(A_['B1'] - .05, whoosh(.5, 130, 1500), .07); night('B1', 'B1', .06); one('firewhoosh', A_['B1'] + .05, 2.6, 1.4, .06, a=.3, b=.5); one('rubble', T('B1', 10), 3.0, 1.2, .08, b=.5); night('B2', 'B2', .05); hiss('B2', 'B2', 1, .15); fx.add(T('B2', 14), whoosh(.9, 180, 2600), .12); one('canister', T('B2', 1), .02, .6, .05, b=.3)
# C  the scale; the gas on the floor
fx.add(A_['C1'] - .1, whoosh(.7, 140, 1800), .10); one('canister', W['bhaari'] + .05, .02, .9, .26, b=.4); thud(W['bhaari'] + .05, .34); fx.add(W['bhaari'] - .22, whoosh(.24, 200, 2200), .08); one('valve', T('C1', 20), 1.2, .5, .03, b=.2); night('C2', 'D1', .05); hiss('C2', 'C2', 5, .12); fx.add(A_['C2'], whoosh(1.6, 90, 900), .14)
# D, E  silently it rises; into the switch; tiny spark
hiss('D1', 'D1', 9, .06, .3); fx.add(A_['D1'] + .3, riser(1.8), .10); fx.add(A_['E1'] - .02, whoosh(.95, 200, 3200), .20); hiss('E1', 'E2', 12, .04); one('click', T('E2', 21), 0, .4, .45, b=.12, rate=.75); k = W['ching']; one('spark', k - .02, 0, .60, .46, b=.2, rate=.9); one('ignite', k + .30, 0, .6, .34, b=.2); fx.add(T('E2', 20), riser(.72), .12)
# G  BOOM
boom(W['boom'] - .04, 1.15); one('glass', W['boom'] + .15, .1, 1.0, .16, b=.4)
# F  morning; the smell; inside the cylinder
bed('birds', 'F1', 'F1', 8, .06, a=.12); fx.add(A_['F1'] - .06, whoosh(.5, 150, 1700), .07); one('sniff', T('F1', 6), .1, .75, .26, b=.2); fx.add(A_['F2'] - .1, whoosh(.6, 140, 1800), .12); one('canister', T('F2', 2), 2.0, .6, .05, b=.3)
fm = round((W['milayi'] - ST['F3']) * 30 + 1) + 1
for i, q in enumerate((fm - 16, fm - 10, fm - 4, fm + 4, fm + 12)): one('drop', T('F3', q + 6), 0, .5, .30, b=.15, rate=1 + .07 * i)
fx.add(T('F3', fm - 2), whoosh(.9, 160, 1500), .14); cut('F3'); bed('birds', 'F4', 'F4', 20, .06, a=.12); fx.add(A_['F4'] - .05, whoosh(.5, 220, 2000), .08); one('sniff', T('F4', 6), .1, .8, .22, b=.2)
# H  hands off
bed('birds', 'H1', 'H2', 32, .05, a=.12); hiss('H1', 'H1', 3, .04); fx.add(T('H1', 20), whoosh(.7, 120, 1500), .10); k = W['mat']; thud(k, .30); fx.add(k, whoosh(.30, 400, 3400), .12); cut('H2')
for q in ('na', 'on', 'na2', 'off'): fx.add(W[q] - .05, whoosh(.24, 260, 2200), .06)
# I  regulator, window, out
bed('birds', 'I1', 'I3', 50, .07, a=.10); k = W['band']; amb.add(A_['I1'], es('leak', 2.5, k - A_['I1'] + .02, a=.04, b=.05), .20 * UP); one('valve', k - .28, .10, .55, .30, b=.12); one('click', k + .02, 0, .4, .34, b=.12, rate=.7); cut('I2'); one('window', T('I2', 3), .05, .9, .40, b=.2); jet(T('I2', 8), .65, .07, 1200, .8, .12, .3); fx.add(A_['I3'] - .08, whoosh(.5, 180, 2000), .09)
for f in (3, 18, 33): fx.add(T('I3', f), impact_low(120, .10), .05)
# J  night again
night('J1', 'J1', .06); hiss('J1', 'J1', 4, .06); fx.add(A_['J1'] + .1, whoosh(1.2, 100, 1400), .14); thud(A_['J1'] + .05, .18)
for tr_ in (fx, amb): tr_.L *= 1.35; tr_.R *= 1.35
exec(_f(_s[_j:]))
